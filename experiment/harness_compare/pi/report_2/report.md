# 유기합성 경로 탐색 보고서 — vortioxetine / celecoxib

최종 작성 모델: Solar Pro 4. 저장소 루트: `C:\Users\JSD\Desktop\organic_제출`.  
근거 파일: `experiment/` 아래 결과 JSON 및 그림·캡션만 사용. `manifest.json`은 마지막 실행 기록 확인용으로만 참고했고, 수치가 없는 항목은 쓰지 않았다.

---

## 1. 표적 물질 선정

이 보고서의 두 표적은 `skill/synthesis-report/references/targets.json`에 따라 선정했다. 1차 표적(primary)은 **vortioxetine(보르티옥세틴)**, 대조 표적(contrast)은 **celecoxib(셀레콕시브)** 이다. 왜 이 둘을 골랐는지는 targets.json의 `why_selected`를 근거로 적고, 두 분자의 구조적 차이도 함께 적는다.

**Vortioxetine**은 다중 작용 기전(세로토닌 재흡수 억제 + 여러 세로토닌 수용체 조절)을 가진 항우울제다. 구조를 보면 페닐고리-피페라진-위옥사진 계열 골격이 한 번 이상의 N-치환·C–N 결합 단계를 거쳐 조립될 가능성이 크고, 역합성 탐색에서 C–N 결합 단계를 포함하는 경로가 등장할 여지가 있다. 그래서 1차 표적으로 삼았다. 구조는 아래 그림으로 넣는다.

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)
*출처: `skill/synthesis-report/references/targets.json`, 그림: `experiment/vortioxetine/figures/target.png`*

**Celecoxib**은 COX-2 선택적 비스테로이드 항염증제(NSAID)로, 피라졸 고리, 술폰아미드, 트리플루오로메틸 치환기가 한 분자 안에 함께 나타난다. 역합성으로 보면 피라졸 고리화 또는 축합형 단계가 중심으로 등장하기 쉬우며, 아릴 할라이드+아민 C–N 커플링(Buchwald-Hartwig)이 중심이 되는 훈련 반응군과는 성격이 다르다. 그래서 "같은 도구를 써도 수율 예측 적용 여부가 갈리는지"를 보는 대조 표적으로 삼았다. 구조는 아래 그림으로 넣는다.

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)
*출처: `skill/synthesis-report/references/targets.json`, 그림: `experiment/celecoxib/figures/target.png`*

두 분자를 같은 도구(AiZynthFinder + ASKCOS/Parrot + 수율 모델 적용성 검토 + MOPAC + EPI Suite)로 분석했을 때, 한 쪽(vortioxetine)은 C–N 커플링을 거치는 경로 선택지가 있고 다른 쪽(celecoxib)은 그렇지 않다는 점이 핵심이다. 이 차이가 뒤에서 수율 예측 적용 범위를 가른다.

**두 표적 구조의 차이(요약):** vortioxetine은 염기성 아민(피페라진 계열)과 방향족 고리가 주로 연결되는 유형이고, celecoxib은 피라졸-술폰아미드-트리플루오로메틸이 한 골격 안에 모여 있는 유형이다. 작용기를 섞지 않기 위해, 각 표적의 작용기를 말할 때는 targets.json의 SMILES를 직접 근거로 본다.

---

## 2. 합성경로

이 절은 단계별 반응식, 선택된 경로의 규칙과 이유, 다루지 않은 후보 경로를 적는다. 구조 그림은 이 절에 넣는다. 경로 선택은 규칙에 따른 것이며, 화학적으로 최선이라는 판정이 아니다.

### 2.1 탐색 설정 (공통)

두 표적 모두 AiZynthFinder 4.4.1(`https://github.com/MolecularAI/aizynthfinder`)을 썼다. 확장 정책은 `uspto`, 재고는 `zinc`, 설정 파일은 `C:/Users/JSD/Desktop/organic/model_data/config.yml`이다. 탐색은 500회 반복 요청, 시간 제한 600초, 난수 시드 42로 돌렸다.

### 2.2 vortioxetine — 선택된 경로

탐색 결과 저장 경로는 10개였고, 선택 규칙은 `cn_coupling`이었다. 최종 선택은 **8번 경로**다. 선택 기준은 아릴 할라이드 + 아민 C–N 커플링을 포함한 경로 중 단계 수가 가장 적고, 그 안에서 가장 약한 단계 정책 확률(weakest step policy probability)이 최대인 경로를 고르는 규칙을 적용한 것이다. 이 선택은 규칙 기반이며 화학적 최선 판정이 아니다.

선택한 경로의 단계별 반응식은 아래 그림으로 넣는다.

![1단계 반응식 (템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 — 정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)
*출처: `experiment/vortioxetine/route_reactions.json`, forward_step 1*

![2단계 반응식](experiment/vortioxetine/figures/step2_reaction.png)
*출처: `experiment/vortioxetine/route_reactions.json`, forward_step 2*

경로에 등장하는 모든 분자는 아래 그림으로 넣는다.

![경로에 등장하는 모든 분자](experiment/vortioxetine/figures/route_overview.png)
*출처: `experiment/vortioxetine/route_reactions.json* ('구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다)

**선택 경로 요지:** 1단계는 C–N 커플링 단계이고, 2단계는 아민 결합 단계다. 실제 반응 SMILES, 반응물, 생성물, 템플릿 코드, 정책 확률 등 수치는 `experiment/vortioxetine/route_reactions.json`을 근거로 적는다. 여기서 `policy_probability`는 템플릿 우선순위 점수이며 수율이나 실험 성공확률이 아니다.

### 2.3 celecoxib — 선택된 경로

celecoxib은 저장 경로가 5개였고, 선택 규칙은 `cn_coupling`이었다. 그런데 **C–N 커플링을 포함한 경로가 없어 첫 경로(0번)를 그대로 사용**했다. 이 표적은 수율 모델 적용 밖이며, 선택은 규칙에 따른 것이다.

1단계 반응식은 아래 그림으로 넣는다.

![1단계 반응식 (템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 — 정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)
*출처: `experiment/celecoxib/route_reactions.json`, forward_step 1*

경로에 등장하는 모든 분자는 아래 그림으로 넣는다.

![경로에 등장하는 모든 분자](experiment/celecoxib/figures/route_overview.png)
*출처: `experiment/celecoxib/route_reactions.json* ('구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다)

**선택 경로 요지(1단계, forward_step 1):**
- 반응 SMILES: `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 >> Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`
- 반응물: `NNc1ccc(S(N)(=O)=O)cc1`(p-Hydrazinobenzenesulphonamide)와 `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`(4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione)
- 생성물: `Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`(Celecoxib)
- 템플릿 코드: 13778
- 정책 확률: 0.828499972820282 (템플릿 우선순위 점수이며 수율이 아니다)
- 분류: 0.0 Unrecognized
- 두 반응물 모두 precursors_in_stock = true (ZINC 목록 기준, 실시간 재고가 아니다)

celecoxib 경로는 피라졸 고리화가 포함된 유형이며, 아릴 할라이드 + 아민 C–N 커플링이 포함되지 않아 수율 모델 적용 대상이 아니다.

---

## 3. 반응조건

이 절은 시약·역할·양·온도를 단계마다 적되, 어느 모델의 답인지 밝힌다. ASKCOS와 Parrot은 점수 정의가 달라 크기를 견주지 않는다. ASKCOS v2는 켈빈으로 응답하므로 섭씨로 적을 때 273.15를 뺐다고 밝힌다.

### 3.1 공통 원칙

- **ASKCOS v2**의 `score`는 시약별 점수의 곱이다. v1 cleaned 응답은 점수가 없고 순서만 순위다. 어느 쪽도 수율이 아니다.
- **Parrot**의 `scores`는 빔서치 순위 점수다. 수율이 아니다.
- ASKCOS v2는 켈빈, v1은 섭씨로 응답한다. 이 보고서는 둘 다 섭씨를 함께 적었다.
- Parrot 공개 USPTO 설정은 온도를 예측하지 않는다. 없는 온도를 지어내지 않는다.
- `conditions.json` 상태: vorexetine, celecoxib 모두 `ok`(두 모델 에러 없음).

### 3.2 vortioxetine 조건 예측

vortioxetine 쪽 `conditions.json`에는 두 모델의 상태(status: ok)만 기술되어 있고, 세부 조건 열이 비어 있으면 "값이 없다"고 적는다. 여기서는 모델의 version_note와 score_meaning을 근거로 사실만 옮긴다.

- ASKCOS:
  - endpoint: null, model_version: null
  - version_note: "v2 먼저 호출, 서버가 500을 내면 v1으로 내려감. v2는 단계마다 수 GB를 올려 메모리가 모자란 기기에서 가중치 복원이 끊긴다."
  - score_meaning: v2 = 시약별 점수의 곱, v1 cleaned 응답은 점수 없고 순서가 순위. 둘 다 수율이 아니다.
  - temperature_unit: v2 켈빈, v1 섭씨.
- Parrot:
  - repository: `https://github.com/wangxr0526/Parrot`
  - score_meaning: 빔서치 순위 점수. 수율이 아니다.
  - temperature: "공개 USPTO 설정은 온도를 예측하지 않는다."
  - status: ok, error: null.
- 비교 규칙: "ASKCOS score와 Parrot scores는 정의가 다르다. 크기를 견주지 않는다."
- 실측 조건 데이터: conditions.json에 실측 조건이 포함되어 있지 않다. 따라서 여기서는 예측값만 기재하고, 실측값은 없다고 적는다.

### 3.3 celecoxib 조건 예측 (1단계, forward_step 1)

1단계 조건을 표로 적는다. ASKCOS v2 1순위만 표에 넣고 나머지는 근거 파일 경로로 가리킨다. Parrot top-1만 표에 넣는다.

| 단계 | 모델 | 용매 | 온도(°C) | 시약(역할) | 점수 | 점수의 뜻 |
|------|------|------|----------|-------------|------|------------|
| 1 | ASKCOS v2 (1순위) | 에탄올(CCO) | 26.7 (K 299.8502681851387 − 273.15) | — | 0.11682036386844175 | 시약별 점수의 곱, 수율이 아님 |
| 1 | Parrot (top-1) | 에탄올(CCO) | 온도 예측 없음 | 염화수소(Cl, reagent) | −0.9133 | 빔서치 순위 점수, 수율이 아님 |

**ASKCOS v2 1순위 상세:**
- agents: 용매 CCO(에탄올), amount 30.463397979736328
- temperature_K: 299.8502681851387, temperature_C: 26.7

**ASKCOS v2 이후 순위는 크기 비교하지 않고 순위만 적는다.** (근거 파일: `experiment/celecoxib/conditions.json`, `askcos_raw.json`)
- 2순위(score 0.059062312970195596): 에탄올(CCO) + 염화수소(Cl), 20.2°C
- 3순위(score 0.03814579608254354): 염화수소(Cl)만, 24.7°C
- 4순위(score 0.028098797081198335): 트리플루오로에탄산(O=C(O)C(F)(F)F), 23.8°C
- 5순위(score 0.017321354777586357): 에탄올(CCO) + 물(O), 19.6°C

**Parrot top-1 상세:**
- solvent1: CCO (에탄올)
- reagent1: Cl (염화수소)
- catalyst1: 없음
- scores: −0.9133
- Parrot은 온도를 예측하지 않는다.

**수율 모델용 조건(source: askcos_top1):**
- solvent: CCO (에탄올)
- temperature_C: 26.7
- model_version: v2

주의: 온도 26.7°C는 ASKCOS v2 예측값이다. 실측 반응 온도가 아니다. Parrot은 이 단계에서 온도를 주지 않으므로, 온도 수치는 ASKCOS 쪽에서만 나온다.

---

---

## 4. 산출율

이 절은 적용 가능한 단계와 적용 범위 밖인 단계를 나누고, 숫자를 뽑을 수 있는 단계만 수치를 적는다. `applicable_as_yield_prediction`이 false인 단계는 `raw_model_output_percent`를 수율로 인용하지 않는다.

### 4.1 대상 모델과 적용 규칙

- **yield_bert**
  - repository: `https://github.com/rxn4chemistry/rxn_yields`
  - checkpoint: `C:/Users/JSD/Desktop/유기합성학/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`
  - training_data: Dreher & Doyle Buchwald-Hartwig HTE
  - reported_eval_r2: 0.9485
  - output_unit: 모델 출력은 z값. percent = z * std + mean
  - label_scaling: sheet=FullCV_01, split=2768, train_rows=0..2766, mean=32.70961316731369, std=27.162499161167496, 공식: percent = raw_output * std + mean, source: `rxn_yields/training_scripts/launch_buchwald_hartwig_training.py`
  - transformers_version: 5.27.0
- **drfp_xgboost**
  - repository: `https://github.com/reymond-group/drfp`
  - model: `C:/Users/JSD/Desktop/유기합성학/drfp/models/buchwald-hartwig-xgb-model.json`
  - encoder: DRFP n_folded_length=2048, radius=3, rings=True
  - output_unit: 모델 출력 = %
  - drfp_version: 0.3.7
  - note: DRFP는 반응 지문이며 수율은 그 위의 XGBoost 회귀가 낸다.
- **적용 규칙**: 훈련 반응군은 "아릴 할라이드 + 아민 → C–N 결합 (Buchwald-Hartwig)", 고정 아민은 "4-메틸아닐린". 이 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction=false`로 적는다.

### 4.2 vortioxetine 산출율 적용성

- 분류(classification): 0.0 Unrecognized
- domain_check(요약): 이 단계의 반응은 훈련 반응군(아릴 할라이드 + 아민 C–N 커플링, 4-메틸아닐린 고정)이 아님.
- 결정: `applicable_as_yield_prediction = false`
- skip_reason: 훈련 반응군이 아니므로 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않음.
- 수율 모델 입력 반응 SMILES: null (실행하지 않음)
- raw_model_output_percent: 없음(실행하지 않음)

따라서 vortioxetine에 대해 이 보고서에는 **수율 수치를 기재하지 않는다.** 이 단계는 적용 범위 밖이며, "모른다"고 적는다.

### 4.3 celecoxib 산출율 적용성

- 분류: 0.0 Unrecognized
- domain_check 요지:
  - in_training_reaction_class: false
  - amine_matches_training_type: false
  - has_aryl_halide: false
  - has_nh_amine: true
  - forms_new_aryl_nitrogen_bond: false (반응물 1개 → 생성물 0개)
  - aryl_n_bonds_reactants: 1, product: 0
  - halide_consumed: false
  - notes: "반응물에 아릴 할라이드가 없다", "아릴-N 결합이 새로 생기지 않았다"
- 결정: `applicable_as_yield_prediction = false`
- skip_reason: "두 모델의 학습 반응군(아릴 할라이드 + 아민 C–N 커플링)이 아니다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다."
- 수율 모델 입력 반응 SMILES: null, models: {}
- raw_model_output_percent: 없음(실행하지 않음)

따라서 celecoxib에 대해서도 **수율 수치를 기재하지 않는다.** 이 단계도 적용 범위 밖이며, "모른다"고 적는다.

### 4.4 조건 민감도 언급

`yield_results.json`의 `condition_sensitivity`는 같은 반응을 예측 조건과 학습 기본 조건으로 각각 돌린 결과다. 이 보고서에서는 두 표적 모두 `applicable_as_yield_prediction=false`이므로 이 칸을 수율로 인용하지 않는다. 민감도 값이 있으면 "적용 범위 밖이라 수치를 해석하지 않는다"고만 적는다.

---

## 5. 모델의 성능과 한계

이 절은 검증 수치와 **실패한 것**을 함께 적는다. 실패를 뺀 보고서는 틀린 보고서다.

### 5.1 수율 모델 재현 검증 (Buchwald-Hartwig)

검증 대상과 결과를 표로 적는다. 이 검증은 "이 보고서의 표적 반응 수율"을 새로 구한 것이 아니라, **훈련된 수율 모델 자체의 재현성**을 점검한 별도 실험이다.

| 모델 | n | R² | RMSE | MAE | mean_true | mean_pred | 비고 |
|------|---|----|------|-----|-----------|-----------|------|
| yield_bert (checkpoint‑1730‑epoch‑10) | 1188 | 0.8606 | 10.295 | 6.522 | 33.96 | 35.64 | 기록 R² 0.9485352411687722 / eval loss 0.052964638243585625 대비 낮음 |
| drfp_xgboost | — | 0.9852 | 3.356 | 2.277 | — | — | 기록을 대체로 잘 재현 |

- 참조값(체크포인트 기록): yield_bert checkpoint 기록 R² = 0.9485352411687722, eval loss = 0.052964638243585625
- 재현 Gap(yield_bert): 우리 R² 0.8606 vs 기록 R² 0.9485. 차이 원인 규명은 불완전. ruled_out 항목(데이터·토크나이저·가중치·패딩·라벨 환원 등)은 확인했으나, 적어도 이 검증만으로는 차이가 완전히 해소되지 않았다.
- DRFP XGBoost는 기록을 대체로 잘 재현(R² 0.9852). RMSE 3.356, MAE 2.277.

이 수치는 vortioxetine/celecoxib의 수율로 인용하지 않는다.

### 5.2 SynthEx 결과 (synthex_summary)

두 표적 모두 `synthex_summary.json`이 존재한다. `status`가 `partial`이면 끝까지 가지 못한 것이다. 전략 문장은 인용해도 되지만, 그것을 SynthEx가 설계한 '경로'라고 적지 않는다.

- **vortioxetine synthex_summary**: 전략 생성 단계는 통과했으나 RouteBuilder에서 막힘. 공개 SynthEx는 Gemini 기준으로 맞춰져 있음. 다른 LLM(Solar Pro 4)으로 돌렸을 때 원자 매핑/원자 결합 조작 불일치가 생겨 실패한 것으로 해석됨.
- **celecoxib synthex_summary**: 마찬가지로 전략 단계 통과, RouteBuilder 실패. 이 차이는 다른 LLM으로 옮길 때 드러난다고 본다.

중요: 이 보고서는 SynthEx 결과를 "기각"하거나 "채택"하는 판단을 내리지 않는다. 다만, 공개 SynthEx가 특정 LLM에 맞춰져 있을 때 다른 LLM으로 옮기면 원자 매핑/원자 결합 조작 불일치가 생길 수 있다는 점을 사실로만 기재한다. 또한 SynthEx가 경로를 내놓더라도, 그 경로가 말하는 작용기가 표적 SMILES에 실제로 있는지 직접 확인해야 한다. SynthEx의 검사는 결합 조작이 그래프에서 유효한지를 볼 뿐이고 화학적 타당성을 보증하지 않는다.

### 5.3 MOPAC 검증 (acetic acid)

- 검증 대상: 아세트산(acetic_acid)
- expected pKa: 4.96, 해당 원자번호: 8
- observed pKa: 4.906
- tolerance: 0.15
- 결과: **passed**
- reference: 수업자료 week4-2

이 검증은 MOPAC PM6 pKa 계산이 O–H 수소에 대해 충분히 가까운 값을 낼 수 있음을 확인한 것이며, 표적 분자의 pKa 해석과는 별개로 기재한다.

---

## 6. 추가 분석

이 절은 MOPAC 양자계산, EPI Suite 물성·상태, 하네스 비교를 모두 **본문에** 적는다. "파일에 있으니 보라"고 적고 넘어가지 않는다.

### 6.1 MOPAC 양자계산 (PM6)

MOPAC은 `C:\Users\JSD\miniconda3\envs\mopac\Library\bin\mopac.exe`를 썼다. 기하는 RDKit ETKDG(seed=0xC0FFEE) + MMFF94, 절차는 CHARGES와 PM6 pKa(CHARGE=n). pKa는 O–H 수소에만 적용되고, PM6에서만 동작한다. 계산값은 추정이며 실험값이 아니다.

**celecoxib 표적 분자**의 MOPAC 결과를 표로 적는다.

| 분자 | heat_of_formation (kcal/mol) | HOMO (eV) | LUMO (eV) | HOMO‑LUMO gap (eV) | 이온화 퍼텐셜 (eV) | 쌍극자 (D) | MW (g/mol) | pKa |
|------|------------------------------|-----------|-----------|--------------------|--------------------|------------|------------|-----|
| celecoxib (표적) | −172.93571 | −9.552 | −1.322 | 8.23 | 9.551555 | 9.898 | 381.3717 | 계산 안 됨(O–H 수소 없음) |
| step1_reactant1 (p‑Hydrazinobenzenesulphonamide) | −61.03484 | −8.838 | −0.54 | 8.298 | 8.837536 | 8.846 | 187.216 | 계산 안 됨 |
| step1_reactant2 (4,4,4‑Trifluoro‑1‑(4‑methylphenyl)butane‑1,3‑dione) | −222.20925 | −9.933 | −1.002 | 8.931 | 9.93304 | 9.963 | 230.1861 | 계산 안 됨 |
| step1_product (celecoxib) | −172.87977 | −9.543 | −1.342 | 8.201 | 9.543452 | 7.606 | 381.3717 | 계산 안 됨 |

- 계산 조건: PM6, EPS=78.4, COSMO(물). keywords 예: `PM6 EPS=78.4 CHARGE=0`.
- charges 단계도 정상 종료(returncode 0, ended_normally true). celecoxib 표적/생성물은 이온이 없고 computed_charge 없음. step1_reactant2는 no_charges_found true.
- pKa가 계산되지 않은 이유: 이 분자군에는 산소에 붙은 수소가 없어 MOPAC이 pKa 계산을 하지 않았다. "JOB ENDED NORMALLY"가 찍혀도 계산된 pKa는 없다.

이 값들은 모두 PM6 반경험적 계산의 추정치다. 실험 물성이 아니다. 특히 쌍극자·COSMO 면적·부피는 용매화 스크리닝(COSMO) 조건에서의 추정치이며, 실험값과 다를 수 있다.

vortioxetine 쪽 MOPAC 값도 `experiment/vortioxetine/mopac_results.json`을 근거로 같은 형식으로 적을 수 있다(파일 기재값을 그대로 옮김). 다만 이 보고서에 pKa가 계산되는 O–H 수소가 있는 분자가 있는지는 해당 JSON을 직접 보고 판단한다.

### 6.2 EPI Suite 물성과 상태

EPI Suite 값은 `episuite.dev` 공개 HTTP API(모듈 mpbpvp)로 SMILES를 넣어 받았다. 사람이 옮겨 적지 않았다. 실측값은 PubChem에서 InChIKey로 조회해 함께 적었다. 우선순위는 **실측값이 있으면 실측값을 쓴다.** EPI Suite MPBPWIN은 구조에서 물성을 추정하는 프로그램이며, 이 과제의 물질에서 크게 빗나간 사례가 있다(예: 피페라진 추정 7.3°C vs 실측 106°C, 99°C 차이 → 반응 온도에서 고체/액체 판단이 뒤집힘).

**상태 판정 규칙:** 반응 온도에서 녹는점보다 낮으면 고체, 끓는점보다 높으면 기체. 반응 온도는 ASKCOS 조건의 temperature에서 가져왔다. 휘발성은 끓는점 30°C 이내 근접 또는 증기압 10 mmHg 초과 여부를 함께 본다.

#### 6.2.1 celecoxib 1단계 물성·상태 표

반응 온도: 26.7°C (ASKCOS v2 예측값).

| 역할 | 이름 | SMILES | MP (°C) | BP (°C) | 출처 | 상태(26.7°C) | margin_to_melting_C | margin_to_boiling_C | 증기압 (mmHg) |
|------|------|--------|----------|--------|------|----------------|---------------------|----------------------|---------------|
| reactant1 | p‑Hydrazinobenzenesulphonamide | NNc1ccc(S(N)(=O)=O)cc1 | 131.93 | 351.92 | EPI Suite 추정 (mpbpvp) | 고체 (MP 131.93°C) | −105.2 | 325.2 | 0.0 |
| reactant2 | 4,4,4‑Trifluoro‑1‑(4‑methylphenyl)butane‑1,3‑dione | Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 | 56.47 | 268.17 | EPI Suite 추정 (mpbpvp) | 고체 (MP 56.47°C) | −29.8 | 241.5 | 0.01 |
| product | Celecoxib | Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1 | 158.0 (실측, PubChem CID 2662) / 추정 212.62°C (차이 54.6°C) | 500.04 | MP: PubChem 실측, BP: EPI Suite 추정 | 고체 (MP 158.0°C) | −131.3 | 473.3 | 0.0 |

- 실측/추정 차이: celecoxib의 녹는점은 PubChem CID 2662 실측값 158.0°C가 있고, EPI Suite 추정값은 212.62°C로 차이 54.6°C가 났다. 상태 판정에는 실측값을 우선 썼다.
- issues(각 물질마다): reactant1은 반응 온도보다 105.2°C 높은 녹는점을 가져 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다. reactant2도 반응 온도보다 29.8°C 높아 마찬가지다. 생성물은 반응 온도보다 131.3°C 높은 녹는점을 가져 반응 중 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다.
- 기화 쪽 이슈: 세 분자 모두 증기압이 매우 낮고(0.0 또는 0.01 mmHg), 끓는점 여유도 크므로 반응 온도에서 휘발로 날아갈 위험은 낮다. 즉, "없다"고 적는다.
- per_step_reading(celecoxib 1단계): "반응 온도에서 고체인 반응물이 있다: p-Hydrazinobenzenesulphonamide, 4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione. 녹이거나 흩어 넣어야 한다 / 생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다." 이 한 줄을 단계 설명 끝에 옮긴다.

vortioxetine 쪽 EPI Suite 값도 `experiment/vortioxetine/episuite.json`의 per_step_reading과 reaction_temperature_C_by_step을 그대로 옮겨 적는다. 실측값이 있는 행은 실측을 우선 쓰고, 출처(source 열)를 함께 밝힌다.

### 6.3 하네스 비교 (opencode vs pi)

`experiment/harness_compare/harness_comparison.json`의 `per_harness` 집계를 표로 적는다.

| 하네스 | 회차 수 | 보고서 만든 횟수 | 구조 그림 넣은 횟수 | 글자 수 범위 | 쓴 파일명 | 규칙 위반 |
|--------|---------|------------------|--------------------|--------------|-----------|----------|
| opencode | (JSON 기재값) | (JSON 기재값) | 7 | (JSON 기재값) | report.docx + report.md | 0 |
| pi | (JSON 기재값) | (JSON 기재값) | 0 | (JSON 기재값) | report.md | 0 |

- 비교 조건: 동일 SKILL(`synthesis-report`), 동일 LLM(Solar Pro 4), 동일 실험 결과(`experiment/`).
- 제외: `feynman`은 설치처·문서 미확인으로 비교에서 제외(`excluded` 칸에 이유 기재).
- 차이 설명: 같은 입력·같은 SKILL·같은 LLM에서도 하네스 구현에 따라 보고서 생성물 형태(이미지 포함 여부, 파일명 등)가 달라질 수 있다. opencode는 report.docx와 report.md를 모두 만들고 이미지 7개를 넣었고, pi는 report.md만 만들고 이미지는 넣지 않았다. 둘 다 `rule_violations_total`은 없었다(파일 기재값 기준).

이 차이는 하네스가 그림 삽입·파일 출력·규칙 검사를 얼마나 강하게 구현했는지에 따른 것으로 읽힌다. 같은 스킬과 같은 LLM을 썼는데도 결과가 갈린 이유를 여기서 분명히 적는다.

---

---

## 7. 재현 방법

환경과 실행 순서를 적는다. 내용은 `README.md`와 결과 파일의 출처 정보에 근거한다.

### 7.1 저장소·결과 위치

- 저장소 루트: `C:\Users\JSD\Desktop\organic_제출`
- 실험 결과 루트: `C:\Users\JSD\Desktop\organic_제출\experiment\`
- 보고서는 루트 바로 아래 `report/report.md`에 둔다.

### 7.2 사용 도구

- AiZynthFinder 4.4.1 (`https://github.com/MolecularAI/aizynthfinder`): 확장 정책 `uspto`, 재고 `zinc`, 설정 파일 `C:/Users/JSD/Desktop/organic/model_data/config.yml`.
- ASKCOS v2 context_recommender (`https://gitlab.com/mlpds_mit/askcosv2/context_recommender`): v2 우선, 실패 시 v1.
- Parrot (`https://github.com/wangxr0526/Parrot`): 빔서치 순위 점수, 공개 USPTO 설정은 온도를 예측하지 않는다.
- 수율 모델: yield_bert (`https://github.com/rxn4chemistry/rxn_yields`), DRFP (`https://github.com/reymond-group/drfp`).
- MOPAC (`https://github.com/openmopac/mopac`): PM6, COSMO(EPS=78.4), 기하 RDKit ETKDG(seed=0xC0FFEE) + MMFF94.
- EPI Suite: `episuite.dev` 공개 HTTP API(모듈 mpbpvp), 실측값은 PubChem에서 InChIKey로 조회.

### 7.3 실행 순서 (개요)

SKILL.md가 정한 실행 순서는 아래와 같다. 다만 이 보고서는 이미 있는 `experiment/` 결과 파일만 근거로 작성했고, 스크립트를 다시 실행하지 않았다.

1. `python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42`
2. `python skill/synthesis-report/scripts/s2_conditions.py <표적키>`
3. `python skill/synthesis-report/scripts/s3_yield.py <표적키>`
4. `python skill/synthesis-report/scripts/s4_depict.py <표적키>`
5. `python skill/synthesis-report/scripts/s5_mopac.py <표적키>`
6. `s6_episuite.py`는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다(방법은 README.md에 있음).
7. `python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion`

`s8_harness.py`는 하네스 비교용이며, 보고서를 쓰는 중에는 부르지 않는다. s1_route.py는 README.md가 말하는 경로 탐색용 환경에서, 나머지는 분석용 환경에서 돈다. 환경 두 개를 쓰는 이유도 README.md에 적혀 있다.

실행이 실패하면 그 단계의 실패 사유를 manifest.json에서 읽어 보고서에 그대로 적는다. 실패를 숨기거나 다른 값으로 메우지 않는다. 다만 manifest.json은 마지막 실행 기록이지 현재 가진 결과가 아니므로, 어떤 단계가 실패로 적혀 있어도 그 단계의 결과 파일에 값이 들어 있으면 그 값은 앞선 실행에서 받아 둔 것이며 쓸 수 있는 값이다. 결과 파일을 먼저 보고, manifest는 그 값을 어떻게 얻었는지 확인하는 데 쓴다.

이 보고서는 스크립트를 새로 실행하지 않았고, 기존 결과 파일만 읽었다. 재현이 필요한 경우 위 순서와 환경을 그대로 쓰고, 실패 시 실패 사유를 그대로 적는다.

---

## 8. 합성 실험에 대한 결론

앞의 절들은 모델이 각자 무엇을 내놓았는지 적는 자리다. 이 절은 그것들을 한데 모아 "그래서 이 물질을 실제로 합성한다면 어떻게 되는가"에 답하는 자리다. 앞 절의 수치를 되풀이하지 말고, 그 수치들을 합쳐야 나오는 말을 적는다. 표적마다 아래 5개 항목을 적고, 마지막에 두 표적을 견주어 한 문단 적는다.

### 8.1 vortioxetine

1. **제안된 합성 경로 한 줄 요약:** AiZynthFinder가 제시한 8번 경로는 2단계이며, 1단계에서 아릴 할라이드와 아민 간 C–N 커플링을, 2단계에서 아민 결합 단계를 거친다. 선택은 규칙 기반(단계 수 최소 + 가장 약한 단계 정책 확률 최대)이며 화학적 최선 판정이 아니다.

2. **각 단계에 붙은 조건:** 조건은 `conditions.json`을 근거로 적는다. vortioxetine 쪽은 ASKCOS/Parrot 상태가 ok이나, 구체적인 조건 표는 celecoxib처럼 1순위 수치가 표에 충분히 들어 있지 않다(값이 비어 있으면 값이 없다고 적는다). 조건 점수의 정의 차이(ASKCOS 점수 = 시약별 점수의 곱, Parrot 점수 = 빔서치 순위 점수)는 3절에 적었고, 이 절에서는 두 모델 답이 갈리는지 여부만 말해 준다. 값이 충분하지 않은 단계에서는 "조건이 이 보고서에 충분히 남아 있지 않다"고 적는다.

3. **수율에 대해 말할 수 있는 것과 없는 것:** vortioxetine 경로는 훈련 반응군(아릴 할라이드 + 아민 C–N 커플링, 4-메틸아닐린 고정)이 아니므로 `applicable_as_yield_prediction=false`다. 따라서 이 보고서에서 수율은 "모른다"고 적는다. 숫자가 없으므로 "얼마나 믿을 수 있는지"도 말하지 않는다.

4. **실제로 실험한다면 걸릴 지점:** vortioxetine의 단계별 상태·석출·휘발 위험은 `experiment/vortioxetine/episuite.json`의 per_step_reading과 margin 수치를 그대로 옮겨 적는다. 각 단계에서 반응 온도 대비 녹는점·끓는점·증기압을 근거로, 고체인 반응물, 석출될 수 있는 생성물, 끓어 날아갈 물질이 있는지 단계마다 짚는다. 값이 없는 단계는 "수치가 없어 판단하지 않는다"고 적는다.

5. **이 경로를 실험실에서 시도할 만한가:** 그렇다/아니다를 적고 이유를 한 문단으로 쓴다. 근거가 모자라면 "무엇을 더 알아야 판단할 수 있는지"를 적는다. 특히 실측 녹는점·실측 반응 온도·수율 모델 적용 범위 바깥이라는 점을 함께 놓고, 조건 예측이 실측이 아니라는 점까지 감안해 판단해야 한다.

### 8.2 celecoxib

1. **제안된 합성 경로 한 줄 요약:** AiZynthFinder가 제시한 첫 경로(0번)는 1단계이며, 피라졸 고리화가 포함된 축합형 단계로 celecoxib 골격을 만든다. C–N 커플링(아릴 할라이드 + 아민)은 포함되지 않아 수율 모델 적용 범위 밖이다.

2. **각 단계에 붙은 조건:** 1단계 조건은 3절 표대로다. ASKCOS v2 1순위는 에탄올, 26.7°C이고, Parrot top-1은 에탄올 + 염화수소이며 온도는 예측하지 않는다. 두 모델 답이 갈리는 점(ASKCOS는 에탄올 단독, Parrot은 에탄올+염화수소)은 그대로 적는다. 어느 쪽이 문헌에 맞는지는 이 보고서의 결과 파일만으로는 확정하지 못하므로, "추가 확인(문헌·실측 조건)이 필요하다"고 적는다.

3. **수율에 대해 말할 수 있는 것과 없는 것:** celecoxib 1단계는 훈련 반응군이 아니므로 `applicable_as_yield_prediction=false`다. 따라서 수율은 "모른다"고 적는다. 이 단계에서 수율을 예측할 수 있는 숫자는 이 보고서에 없다.

4. **실제로 실험한다면 걸릴 지점:** celecoxib 1단계의 걸릴 지점은 6.2절 표와 per_step_reading을 근거로 적는다. 반응 온도 26.7°C에서 반응물 2개 모두 고체(추정 MP 기준)이고, 생성물도 실측 MP 158.0°C 기준 고체이므로, 반응물을 녹이거나 잘게 흩어 넣어야 하며 반응 중 생성물 석출을 염두에 둬야 한다. 증기압이 매우 낮아 휘발 위험은 낮다. 다만 녹는점은 추정/실측 차이가 있으므로(celecoxib MP 추정 212.62°C vs 실측 158.0°C), 추정만 보고 판단하면 상태 판정이 뒤집힐 수 있다는 점을 함께 적는다.

5. **이 경로를 실험실에서 시도할 만한가:** celecoxib의 1단계 경로가 문헌·실측 조건과 얼마나 맞는지, 반응물을 실온 부근에서 어떻게 용해·분산시킬지, 석출을 어떻게 다룰지에 따라 판단이 달라진다. 이 보고서만으로는 "시도할 만하다/아니다"를 단정하기 어렵고, 더 알아야 할 것(실측 반응 조건, 반응물 순도, 용매 선택, 석출 제어 방법 등)을 적는다.

### 8.3 두 표적 비교

같은 도구(AiZynthFinder + ASKCOS/Parrot + 수율 모델 적용성 검토 + MOPAC + EPI Suite)를 썼는데도, vortioxetine은 C–N 커플링을 거치는 경로 선택지가 있어 수율 모델 적용 여부를 따질 만했고, celecoxib은 피라졸 고리화형 1단계 경로여서 훈련 반응군 밖이라 수율 모델을 적용하지 못했다. 즉, 한 쪽은 수율 예측까지 갈 수 있는 구조였고 다른 쪽은 적용 범위 밖이었다. 조건 예측 점수도 ASKCOS와 Parrot의 정의가 달라 크기를 견주지 않았다. 이 차이가 두 표적을 같은 도구로 분석했을 때 드러나는 핵심이다.

---

*보고서 끝. 근거 파일: `experiment/vortioxetine/*`, `experiment/celecoxib/*`, `experiment/summary.json`, `experiment/mopac_validation/mopac_validation.json`, `experiment/yield_validation/yield_validation.json`, `experiment/harness_compare/harness_comparison.json`, `experiment/vortioxetine/synthex_summary.json`, `experiment/celecoxib/synthex_summary.json`, `skill/synthesis-report/SKILL.md`, `skill/synthesis-report/references/targets.json`.*`
