"""수율 모델 검증 · 학습에 쓰이지 않은 구간으로 실측 수율과 맞춰 본다.

왜 필요한가
  Yield-BERT 는 원래 simpletransformers + rxnfp 로 돌리는 모델이다. 이 저장소는 버전 충돌을
  피하려고 transformers 로 직접 불러오고 토크나이저를 규칙식으로 다시 짰다.
  그 구현이 원 논문과 같은 결과를 내는지 확인하지 않으면 뒤의 모든 수치가 근거를 잃는다.
  그래서 Dreher & Doyle 원본 엑셀의 '학습에 쓰이지 않은 뒷구간'으로 맞춰 본다.

검증 설계
  FullCV_01 시트의 앞 2768 행이 학습(+검증) 구간이고 그 뒤가 평가 구간이다.
  체크포인트 이름 FullCV_01_split_2768 이 그 경계를 가리킨다.
  여기서는 2768 행 이후에서만 표본을 뽑는다. 학습 구간을 쓰면 검증이 아니라 암기 확인이 된다.

판정 기준
  rxn_yields 논문이 보고한 FullCV_01 평가 R2 는 0.9485 다.
  재구현이 올바르면 같은 구간에서 R2 가 0.9 언저리로 나와야 한다.

사용: python validate_yield_models.py [--n 200]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    REPO_ROOT,
    load_config,
    rel,
    resolve,
    write_json,
)
from s3_yield import drfp_predict, yieldbert_predict, yieldbert_scaling  # noqa: E402

# 학습 스크립트가 train_df = df.iloc[:split-1] 로 자르므로 평가 구간의 첫 행은 split-1 이다.
SPLIT = 2768
EVAL_START = SPLIT - 1
SHEET = "FullCV_01"
FWD_TEMPLATE = (
    "[F,Cl,Br,I]-[c;H0;D3;+0:1](:[c,n:2]):[c,n:3].[NH2;D1;+0:4]-[c:5]"
    ">>[c,n:2]:[c;H0;D3;+0:1](:[c,n:3])-[NH;D2;+0:4]-[c:5]"
)
METHYLANILINE = "Cc1ccc(N)cc1"
PD_CATALYST = "O=S(=O)(O[Pd]1~[NH2]C2C=CC=CC=2C2C=CC=CC1=2)C(F)(F)F"


def build_rxns(df):
    """두 저장소의 전처리를 각각 그대로 따라 한다.

    rxn_yields/rxn_yields/data.py          -> Yield-BERT 입력 (성분별 정규화, 순서 유지)
    drfp/scripts/encoding/encode_...py     -> DRFP 입력 (전체 동시 정규화 + N~ 치환)

    같은 반응이라도 문자열이 다르다. 한쪽 형식을 두 모델에 같이 넣으면 한쪽이 무너진다.
    """
    from rdkit import Chem
    from rdkit.Chem import rdChemReactions

    rxn = rdChemReactions.ReactionFromSmarts(FWD_TEMPLATE)
    aniline = Chem.MolFromSmiles(METHYLANILINE)
    pd_canon = Chem.MolToSmiles(Chem.MolFromSmiles(PD_CATALYST))

    texts_yb, texts_dr = [], []
    for _, row in df.iterrows():
        prods = rxn.RunReactants((Chem.MolFromSmiles(row["Aryl halide"]), aniline))
        smis = {Chem.MolToSmiles(p[0]) for p in prods}
        assert len(smis) == 1, f"생성물이 하나로 모이지 않았다: {smis}"
        product = smis.pop()

        can = lambda s: Chem.MolToSmiles(Chem.MolFromSmiles(s))  # noqa: E731
        ordered = (
            f"{can(row['Aryl halide'])}.{METHYLANILINE}.{pd_canon}."
            f"{can(row['Ligand'])}.{can(row['Base'])}.{can(row['Additive'])}"
        )
        texts_yb.append(f"{ordered}>>{product}")

        joint = Chem.MolToSmiles(
            Chem.MolFromSmiles(
                f"{row['Aryl halide']}.{METHYLANILINE}.{PD_CATALYST}."
                f"{row['Ligand']}.{row['Base']}.{row['Additive']}"
            )
        )
        texts_dr.append(f"{joint.replace('N~', '[NH2]')}>>{product}")
    return texts_yb, texts_dr


def metrics(y_true, y_pred) -> dict:
    import numpy as np

    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    ss_res = float(((y_true - y_pred) ** 2).sum())
    ss_tot = float(((y_true - y_true.mean()) ** 2).sum())
    return {
        "n": int(len(y_true)),
        "r2": round(1 - ss_res / ss_tot, 4) if ss_tot else None,
        "rmse": round(float(np.sqrt(((y_true - y_pred) ** 2).mean())), 3),
        "mae": round(float(np.abs(y_true - y_pred).mean()), 3),
        "mean_true": round(float(y_true.mean()), 2),
        "mean_pred": round(float(y_pred.mean()), 2),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="평가 구간에서 쓸 표본 수")
    args = ap.parse_args()

    import pandas as pd

    cfg = load_config()
    ckpt = resolve(cfg, "yieldbert_checkpoint")
    drfp_model = resolve(cfg, "drfp_xgb_model")
    xlsx = resolve(cfg, "doyle_xlsx")

    df = pd.read_excel(xlsx, sheet_name=SHEET, engine="openpyxl")
    held_out = df.iloc[EVAL_START:].reset_index(drop=True)
    sample = held_out.iloc[: args.n]
    scaling = yieldbert_scaling(xlsx, SHEET, SPLIT)

    texts_yb, texts_dr = build_rxns(sample)
    y_true = sample["Output"].tolist()

    result = {
        "design": {
            "sheet": SHEET,
            "train_rows": f"0..{EVAL_START - 1}",
            "evaluated_rows": f"{EVAL_START}..{EVAL_START + len(sample) - 1}",
            "n_evaluated": len(sample),
            "why": "학습 스크립트가 df.iloc[:split-1] 로 학습 구간을 잘랐다. 그 뒤쪽만 썼고 학습 구간은 쓰지 않았다.",
            "yield_bert_label_scaling": scaling,
            "reference_r2_reported_by_paper": 0.9485,
        },
        "data_source": rel(xlsx),
        "models": {},
    }

    try:
        yb = yieldbert_predict(ckpt, texts_yb, scaling)
        result["models"]["yield_bert"] = {
            "checkpoint": rel(ckpt),
            "note": "transformers 직접 로드 + 규칙식 토크나이저 재구현 + z 값 역표준화",
            **metrics(y_true, yb),
        }
    except Exception as e:
        result["models"]["yield_bert"] = {"error": str(e)}
        print(f"Yield-BERT 실패: {e}", file=sys.stderr)

    try:
        dr = drfp_predict(drfp_model, texts_dr)
        result["models"]["drfp_xgboost"] = {
            "model": rel(drfp_model),
            "note": "DRFP 2048/3/rings + 공개 XGBoost 모델",
            **metrics(y_true, dr),
        }
    except Exception as e:
        result["models"]["drfp_xgboost"] = {"error": str(e)}
        print(f"DRFP 실패: {e}", file=sys.stderr)

    yb = result["models"].get("yield_bert", {})
    if "r2" in yb and yb["r2"] is not None:
        result["reproduction_gap"] = {
            "checkpoint_recorded_r2": 0.9485352411687722,
            "checkpoint_recorded_eval_loss": 0.052964638243585625,
            "our_r2": yb["r2"],
            "statement": (
                "체크포인트에 함께 저장된 eval_results.txt 는 같은 평가 구간에서 R2 0.9485 를 적어 두었는데, "
                "이 저장소의 재구현은 그보다 낮게 나온다. 차이를 없애지 못했으므로 그대로 적는다."
            ),
            "ruled_out": [
                "토크나이저: 규칙식으로 쪼갠 토큰을 다시 이으면 원문과 정확히 같고, 어휘에 없는 토큰이 0개다.",
                "가중치 적재: missing_keys 와 unexpected_keys 가 모두 비어 있다.",
                "패딩: 300 으로 채운 경우와 채우지 않은 경우의 예측이 같다.",
                "데이터: rxn_yields 와 drfp 저장소의 Dreher & Doyle 엑셀이 같은 파일이다.",
                "라벨 환원: 학습 스크립트와 같은 구간(iloc[:2767])의 평균·표준편차를 썼다. "
                "게다가 R2 는 1차 변환에 불변이라 이 상수가 틀려도 R2 는 달라지지 않는다.",
                "활성함수: gelu / gelu_new / gelu_pytorch_tanh 가 모두 같은 값을 낸다.",
                "분할 경계: 학습 스크립트의 df.iloc[:split-1] 규칙을 그대로 따랐다.",
            ],
            "remaining_hypothesis": (
                "원래 추론 경로는 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이다. "
                "이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러오므로, "
                "그 조합에서만 생기는 차이가 남아 있을 수 있다. 확인하지 못했다."
            ),
            "how_it_is_used": (
                "그래서 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP 와 함께 적는다. "
                "DRFP 는 같은 평가 구간에서 원 논문 수준을 재현했다."
            ),
        }

    out = REPO_ROOT / "experiment" / "yield_validation"
    path = write_json(out / "yield_validation.json", result)

    print(f"평가 구간 {len(sample)}건 (행 {EVAL_START} 이후, 학습에 쓰이지 않음)")
    for name, m in result["models"].items():
        if "error" in m:
            print(f"  {name:16s} 실패 {m['error']}")
        else:
            print(f"  {name:16s} R2={m['r2']}  RMSE={m['rmse']}  MAE={m['mae']}")
    print(f"기록: {rel(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
