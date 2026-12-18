"""3단계 · 산출율 예측 (Yield-BERT, DRFP+XGBoost)

모델
  Yield-BERT : rxn4chemistry/rxn_yields  https://github.com/rxn4chemistry/rxn_yields
               체크포인트 buchwald_hartwig/FullCV_01 (eval r2 = 0.9485)
               학습 데이터: Dreher & Doyle Buchwald-Hartwig HTE (3955 반응 중 70% 학습)
               학습 시 y 를 100 으로 나눴으므로 출력에 100 을 곱해 %로 되돌린다.
  DRFP       : reymond-group/drfp   https://github.com/reymond-group/drfp
               지문 2048 bit / radius 3 / rings=True + XGBRegressor
               학습 시 y 가 % 원값이므로 출력이 곧 %다.
               DRFP 자체는 지문이다. 수율은 그 위에 얹은 회귀모델이 낸다.

가장 중요한 한 가지 — 적용 범위
  두 모델 모두 "아릴 할라이드 + 아민 → C-N 결합(Buchwald-Hartwig)" 한 가지 반응군만 학습했다.
  학습 집합은 아릴 할라이드 15종 x 리간드 4종 x 염기 3종 + 첨가제 22종 조합이고,
  아민은 4-메틸아닐린 하나로 고정돼 있었다.
  그 밖의 반응에 넣으면 모델은 그래도 숫자를 뱉지만 그 숫자는 수율 예측이 아니다.
  그래서 모든 출력을 두 칸으로 나눠 적는다.
      raw_model_output_percent        모델이 실제로 낸 숫자
      applicable_as_yield_prediction  그 숫자를 수율로 읽어도 되는지
  둘째 칸이 false 면 첫째 칸은 보고서에서 수율로 인용하지 않는다.

사용: python s3_yield.py <target_key>
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    append_manifest,
    load_config,
    package_version,
    read_json,
    rel,
    resolve,
    run_record,
    target_dir,
    write_json,
)

# rxnfp SmilesTokenizer 와 같은 토큰 분할 규칙
SMI_REGEX = re.compile(
    r"(\[[^\]]+]|Br?|Cl?|N|O|S|P|F|I|b|c|n|o|s|p|\(|\)|\.|=|#|-|\+|\\|\/|:|~|@|\?|>|\*|\$|\%[0-9]{2}|[0-9])"
)
MAX_SEQ_LEN = 300  # model_args.json 의 max_seq_length

# 학습 집합에서 고정이었던 성분. 조건 예측이 없을 때만 쓰고, 썼다는 사실을 반드시 남긴다.
TRAINING_DEFAULTS = {
    "palladium_catalyst": "O=S(=O)(O[Pd]1~[NH2]C2C=CC=CC=2C2C=CC=CC1=2)C(F)(F)F",
    "ligand": "CC(C)c1cc(C(C)C)c(-c2ccccc2P(C2CCCCC2)C2CCCCC2)c(C(C)C)c1",  # XPhos
    "base": "CN1CCCN2CCCN=C12",  # MTBD
    "additive": "",  # 첨가제 없음
    "_note": "Dreher & Doyle 학습 집합에 실제로 등장하는 조합. 조건 예측 결과가 없을 때의 대체값이다.",
}

# 적용 범위 판정용 SMARTS
ARYL_HALIDE = "[c][F,Cl,Br,I]"
NH_AMINE = "[NX3;H1,H2;!$(N[C,S]=[O,S,N]);!$(N=*);!$([N+])]"


def canonical(smiles: str) -> str:
    from rdkit import Chem

    m = Chem.MolFromSmiles(smiles)
    if m is None:
        raise MissingResource(f"SMILES 를 읽을 수 없다: {smiles}")
    return Chem.MolToSmiles(m)


def classify_step(reactants: list[str], product: str) -> dict:
    """이 단계가 두 수율 모델의 학습 반응군(아릴 할라이드 + 아민 C-N 커플링)인지 판정한다."""
    from rdkit import Chem

    ah = Chem.MolFromSmarts(ARYL_HALIDE)
    am = Chem.MolFromSmarts(NH_AMINE)

    has_aryl_halide = False
    has_nh_amine = False
    amine_is_primary_aryl = False
    for smi in reactants:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            continue
        if m.HasSubstructMatch(ah):
            has_aryl_halide = True
        if m.HasSubstructMatch(am):
            has_nh_amine = True
            if m.HasSubstructMatch(Chem.MolFromSmarts("[NX3;H2][c]")):
                amine_is_primary_aryl = True

    # 아릴-N 결합이 '새로' 생겼는지 센다. 생성물에 그 결합이 있다는 것만으로는 모자란다.
    # 반응물이 이미 아릴-N 결합을 갖고 들어오면(예: 2-클로로페닐피페라진) 실제로 만들어진 결합은
    # 다른 것(C-S 등)인데도 아릴화로 잘못 세어진다.
    aryl_n = Chem.MolFromSmarts("[c][NX3]")
    prod = Chem.MolFromSmiles(product)
    n_aryl_n_product = len(prod.GetSubstructMatches(aryl_n)) if prod else 0
    n_aryl_n_reactants = 0
    for smi in reactants:
        m = Chem.MolFromSmiles(smi)
        if m is not None:
            n_aryl_n_reactants += len(m.GetSubstructMatches(aryl_n))
    forms_cn_aryl = n_aryl_n_product > n_aryl_n_reactants

    # 생성물에서 할로젠이 빠졌는지 — 치환이 일어났다는 신호
    halide_consumed = bool(prod and not prod.HasSubstructMatch(ah)) and has_aryl_halide

    in_domain = has_aryl_halide and has_nh_amine and forms_cn_aryl and halide_consumed

    reasons = []
    if not has_aryl_halide:
        reasons.append("반응물에 아릴 할라이드가 없다")
    if not has_nh_amine:
        reasons.append("반응물에 N-H 아민이 없다")
    if not forms_cn_aryl:
        reasons.append(
            f"아릴-N 결합이 새로 생기지 않았다 (반응물 {n_aryl_n_reactants}개 → 생성물 {n_aryl_n_product}개)"
        )
    if has_aryl_halide and not halide_consumed:
        reasons.append("생성물에 아릴 할라이드가 그대로 남아 있다")
    if in_domain and not amine_is_primary_aryl:
        reasons.append(
            "C-N 커플링은 맞지만 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 다르다. "
            "외삽이므로 수치의 신뢰도가 낮다"
        )

    return {
        "in_training_reaction_class": bool(in_domain),
        "amine_matches_training_type": bool(amine_is_primary_aryl),
        "has_aryl_halide": has_aryl_halide,
        "has_nh_amine": has_nh_amine,
        "forms_new_aryl_nitrogen_bond": forms_cn_aryl,
        "aryl_n_bonds_reactants": n_aryl_n_reactants,
        "aryl_n_bonds_product": n_aryl_n_product,
        "halide_consumed": halide_consumed,
        "notes": reasons,
    }


def build_bh_inputs(reactants: list[str], product: str, conditions: dict) -> tuple[str, str, dict]:
    """두 모델이 학습 때 쓴 것과 '각자' 같은 모양의 반응 SMILES 를 만든다.

    두 저장소의 전처리가 다르다. 섞으면 한쪽이 전혀 맞지 않는다.
      rxn_yields (Yield-BERT): 성분을 하나씩 정규화하고 순서를 지켜 `.` 로 잇는다.
                               아릴할라이드 . 아민 . Pd촉매 . 리간드 . 염기 . 첨가제
      drfp                   : 전체를 한 번에 정규화해 순서가 다시 매겨지고,
                               그 뒤 `N~` 를 `[NH2]` 로 바꾼다.
    반환값은 (Yield-BERT 입력, DRFP 입력, 쓴 조건 성분).
    """
    # 조건 예측이 일부 성분만 줄 때가 있다. 빈 자리는 학습 기본값으로 메우되,
    # 어느 성분이 예측이고 어느 성분이 기본값인지 성분마다 적는다.
    # 이 구분이 없으면 보고서가 조건 전부를 ASKCOS 가 고른 것처럼 읽게 된다.
    predicted_source = conditions.get("source", "training_defaults")
    used: dict = {}
    per_component_source: dict = {}
    for key in ("palladium_catalyst", "ligand", "base", "additive"):
        value = conditions.get(key)
        if value:
            used[key] = value
            per_component_source[key] = predicted_source
        else:
            used[key] = TRAINING_DEFAULTS[key]
            per_component_source[key] = "training_defaults"
    used["source_by_component"] = per_component_source
    distinct = set(per_component_source.values())
    used["source"] = distinct.pop() if len(distinct) == 1 else "mixed"

    parts = list(reactants) + [
        used[k] for k in ("palladium_catalyst", "ligand", "base", "additive") if used[k]
    ]
    prod = canonical(product)

    # Yield-BERT: 성분별 정규화 + 순서 유지
    text_yieldbert = ".".join(canonical(p) for p in parts) + f">>{prod}"

    # DRFP: 전체 동시 정규화 + N~ 치환
    text_drfp = canonical(".".join(parts)).replace("N~", "[NH2]") + f">>{prod}"

    return text_yieldbert, text_drfp, used


def yieldbert_scaling(doyle_xlsx: Path, sheet: str = "FullCV_01", split: int = 2768) -> dict:
    """체크포인트가 학습 때 쓴 라벨 표준화 상수를 되살린다.

    rxn_yields/training_scripts/launch_buchwald_hartwig_training.py 가 하는 일:
        train_df = df.iloc[:split-1]
        mean, std = train_df.Output.mean(), train_df.Output.std()
        labels = (Output - mean) / std
    따라서 모델 출력은 z 값이고, %로 되돌리려면 std 를 곱하고 mean 을 더해야 한다.
    (y/100 로 학습했다고 가정하면 전혀 다른 값이 나온다.)
    """
    import pandas as pd

    if not Path(doyle_xlsx).exists():
        raise MissingResource(
            f"Dreher & Doyle 원본 엑셀이 없다: {doyle_xlsx}\n"
            "Yield-BERT 출력은 z 값이라, 학습 구간의 평균·표준편차 없이는 %로 되돌릴 수 없다."
        )
    df = pd.read_excel(doyle_xlsx, sheet_name=sheet, engine="openpyxl")
    train = df.iloc[: split - 1]["Output"]
    return {
        "sheet": sheet,
        "split": split,
        "train_rows": f"0..{split - 2}",
        "mean": float(train.mean()),
        "std": float(train.std()),
        "formula": "percent = raw_output * std + mean",
        "source": "rxn_yields/training_scripts/launch_buchwald_hartwig_training.py",
    }


def yieldbert_predict(checkpoint: Path, texts: list[str], scaling: dict, batch_size: int = 32) -> list[float]:
    """Yield-BERT 로 % 단위 수치를 낸다. 출력은 z 값이므로 std 를 곱하고 mean 을 더한다."""
    import torch
    from transformers import BertForSequenceClassification

    vocab_path = checkpoint / "vocab.txt"
    if not vocab_path.exists():
        raise MissingResource(f"vocab.txt 가 없다: {vocab_path}")
    vocab = {}
    for i, line in enumerate(vocab_path.read_text(encoding="utf-8").splitlines()):
        vocab[line.strip()] = i
    pad, cls, sep, unk = vocab["[PAD]"], vocab["[CLS]"], vocab["[SEP]"], vocab["[UNK]"]

    model = BertForSequenceClassification.from_pretrained(str(checkpoint))
    model.eval()

    all_ids, all_mask = [], []
    for text in texts:
        toks = SMI_REGEX.findall(text)
        ids = [cls] + [vocab.get(t, unk) for t in toks][: MAX_SEQ_LEN - 2] + [sep]
        mask = [1] * len(ids)
        while len(ids) < MAX_SEQ_LEN:
            ids.append(pad)
            mask.append(0)
        all_ids.append(ids)
        all_mask.append(mask)

    out: list[float] = []
    with torch.no_grad():
        for i in range(0, len(all_ids), batch_size):
            ids = torch.tensor(all_ids[i: i + batch_size])
            mask = torch.tensor(all_mask[i: i + batch_size])
            logits = model(
                input_ids=ids,
                attention_mask=mask,
                token_type_ids=torch.zeros_like(ids),
            ).logits
            for z in logits.reshape(-1).tolist():
                out.append(z * scaling["std"] + scaling["mean"])
    return out


def drfp_predict(model_path: Path, texts: list[str]) -> list[float]:
    """DRFP 지문 + XGBoost 회귀. 학습 y 가 % 원값이므로 출력이 곧 %다."""
    import numpy as np
    from drfp import DrfpEncoder
    from xgboost import XGBRegressor

    X = DrfpEncoder.encode(texts, n_folded_length=2048, radius=3, rings=True)
    X = np.asarray(X, dtype=np.float32)
    model = XGBRegressor()
    model.load_model(str(model_path))
    return [float(v) for v in model.predict(X)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key")
    args = ap.parse_args()

    out = target_dir(args.target_key)
    route_file = out / "route_reactions.json"
    if not route_file.exists():
        msg = f"경로 파일이 없다: {rel(route_file)}. s1_route.py 를 먼저 돌린다."
        append_manifest(args.target_key, run_record("s3_yield", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1
    route = read_json(route_file)

    try:
        cfg = load_config()
        ckpt = resolve(cfg, "yieldbert_checkpoint")
        drfp_model = resolve(cfg, "drfp_xgb_model")
        scaling = yieldbert_scaling(resolve(cfg, "doyle_xlsx"))
    except MissingResource as e:
        append_manifest(args.target_key, run_record("s3_yield", status="failed", error=str(e)))
        print(f"중단: {e}", file=sys.stderr)
        return 1

    # 조건 예측 결과가 있으면 그 성분을 쓴다. 없으면 학습 기본값을 쓰고 그렇게 적는다.
    cond_file = out / "conditions.json"
    cond_by_step: dict[int, dict] = {}
    if cond_file.exists():
        cond = read_json(cond_file)
        for s in cond.get("steps", []):
            picked = s.get("for_yield_model") or {}
            if picked:
                picked.setdefault("source", "s2_conditions")
                cond_by_step[s["forward_step"]] = picked

    rows = []
    texts_yb, texts_dr, idx_map = [], [], []
    for step in route["steps"]:
        dom = classify_step(step["reactants"], step["product"])
        row = {
            "forward_step": step["forward_step"],
            "reaction_smiles": step["reaction_smiles"],
            "classification": step.get("classification"),
            "domain_check": dom,
            "applicable_as_yield_prediction": dom["in_training_reaction_class"],
            "models": {},
        }
        if dom["in_training_reaction_class"]:
            try:
                t_yb, t_dr, used = build_bh_inputs(
                    step["reactants"], step["product"], cond_by_step.get(step["forward_step"], {})
                )
                row["model_input_reaction_smiles"] = {"yield_bert": t_yb, "drfp_xgboost": t_dr}
                row["condition_components_used"] = used
                texts_yb.append(t_yb)
                texts_dr.append(t_dr)
                idx_map.append(len(rows))
            except MissingResource as e:
                row["error"] = str(e)
                row["applicable_as_yield_prediction"] = False
        else:
            row["model_input_reaction_smiles"] = None
            row["skip_reason"] = (
                "두 모델의 학습 반응군(아릴 할라이드 + 아민 C-N 커플링)이 아니다. "
                "숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다."
            )
        rows.append(row)

    if texts_yb:
        try:
            yb = yieldbert_predict(ckpt, texts_yb, scaling)
        except Exception as e:
            yb = None
            print(f"Yield-BERT 실패: {e}", file=sys.stderr)
        try:
            dr = drfp_predict(drfp_model, texts_dr)
        except Exception as e:
            dr = None
            print(f"DRFP 실패: {e}", file=sys.stderr)

        for j, ri in enumerate(idx_map):
            rows[ri]["models"]["yield_bert"] = {
                "raw_model_output_percent": round(yb[j], 2) if yb else None,
                "checkpoint": "buchwald_hartwig/FullCV_01",
                "error": None if yb else "실행 실패",
            }
            rows[ri]["models"]["drfp_xgboost"] = {
                "raw_model_output_percent": round(dr[j], 2) if dr else None,
                "fingerprint": "DRFP 2048bit radius=3 rings=True",
                "error": None if dr else "실행 실패",
            }

    # 같은 반응을 '학습 기본 조건' 으로 한 번 더 돌린다.
    # 조건 예측을 받아 쓴 값과 견주면, 예측 수율이 조건에 얼마나 끌려다니는지 보인다.
    # 이 비교가 없으면 '60%' 라는 숫자가 반응 자체의 성질처럼 읽힌다.
    if texts_yb and cond_by_step:
        base_yb, base_dr, base_idx = [], [], []
        for ri in idx_map:
            step = next(s for s in route["steps"] if s["forward_step"] == rows[ri]["forward_step"])
            try:
                t_yb2, t_dr2, used2 = build_bh_inputs(step["reactants"], step["product"], {})
            except MissingResource:
                continue
            base_yb.append(t_yb2)
            base_dr.append(t_dr2)
            base_idx.append((ri, used2))

        if base_yb:
            try:
                yb2 = yieldbert_predict(ckpt, base_yb, scaling)
            except Exception:
                yb2 = None
            try:
                dr2 = drfp_predict(drfp_model, base_dr)
            except Exception:
                dr2 = None

            for j, (ri, used2) in enumerate(base_idx):
                pred_yb = rows[ri]["models"].get("yield_bert", {}).get("raw_model_output_percent")
                pred_dr = rows[ri]["models"].get("drfp_xgboost", {}).get("raw_model_output_percent")
                b_yb = round(yb2[j], 2) if yb2 else None
                b_dr = round(dr2[j], 2) if dr2 else None
                rows[ri]["condition_sensitivity"] = {
                    "question": "조건만 바꾸면 예측이 얼마나 움직이는가",
                    "with_predicted_conditions": {
                        "components": rows[ri].get("condition_components_used"),
                        "yield_bert_percent": pred_yb,
                        "drfp_percent": pred_dr,
                    },
                    "with_training_defaults": {
                        "components": used2,
                        "yield_bert_percent": b_yb,
                        "drfp_percent": b_dr,
                    },
                    "shift_percent_points": {
                        "yield_bert": round(pred_yb - b_yb, 2) if (pred_yb is not None and b_yb is not None) else None,
                        "drfp": round(pred_dr - b_dr, 2) if (pred_dr is not None and b_dr is not None) else None,
                    },
                    "reading": (
                        "반응식은 그대로 두고 조건 성분만 바꿔 같은 모델에 넣은 결과다. "
                        "차이가 크다면 그 숫자는 반응의 성질이 아니라 넣어 준 조건의 함수다."
                    ),
                }

    payload = {
        "target": args.target_key,
        "models": {
            "yield_bert": {
                "repository": "https://github.com/rxn4chemistry/rxn_yields",
                "checkpoint": rel(ckpt),
                "training_data": "Dreher & Doyle Buchwald-Hartwig HTE",
                "reported_eval_r2": 0.9485,
                "output_unit": "모델 출력은 z 값. percent = z * std + mean",
                "label_scaling": scaling,
                "transformers_version": package_version("transformers"),
            },
            "drfp_xgboost": {
                "repository": "https://github.com/reymond-group/drfp",
                "model": rel(drfp_model),
                "encoder": "DRFP n_folded_length=2048, radius=3, rings=True",
                "output_unit": "모델 출력 = %",
                "drfp_version": package_version("drfp"),
                "note": "DRFP 는 반응 지문이다. 수율은 그 위의 XGBoost 회귀가 낸다.",
            },
        },
        "applicability_rule": {
            "training_reaction_class": "아릴 할라이드 + 아민 -> C-N 결합 (Buchwald-Hartwig)",
            "training_amine": "4-메틸아닐린 고정",
            "decision": "학습 반응군이 아니면 실행하지 않고 applicable_as_yield_prediction=false 로 적는다.",
        },
        "condition_source": "s2_conditions" if cond_by_step else "training_defaults",
        "steps": rows,
    }
    path = write_json(out / "yield_results.json", payload)

    n_applicable = sum(1 for r in rows if r["applicable_as_yield_prediction"])
    append_manifest(
        args.target_key,
        run_record(
            "s3_yield",
            status="ok",
            n_steps=len(rows),
            n_applicable=n_applicable,
            condition_source=payload["condition_source"],
            outputs=[rel(path)],
        ),
    )

    print(f"[{args.target_key}] 전체 {len(rows)}단계 중 수율 모델 적용 가능 {n_applicable}단계")
    for r in rows:
        if r["applicable_as_yield_prediction"]:
            yb = r["models"].get("yield_bert", {}).get("raw_model_output_percent")
            dr = r["models"].get("drfp_xgboost", {}).get("raw_model_output_percent")
            print(f"  {r['forward_step']}. Yield-BERT {yb}% / DRFP {dr}%")
        else:
            print(f"  {r['forward_step']}. 적용 불가 — {r.get('skip_reason', '')[:60]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
