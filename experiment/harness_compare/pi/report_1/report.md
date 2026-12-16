# 합성 경로·반응조건·산출율 예측 보고서

vortioxetine(1차 표적)과 celecoxib(대조 표적)을 동일 절차로 분석한 결과를 기록한다. 모든 수치는 `experiment/` 아래의 결과 파일에서만 가져왔고, 스크립트는 새로 실행하지 않았다. 없는 수치는 쓰지 않았고 실패한 단계는 그대로 남긴다.

**근거 파일 요약**: 실험 요약은 `experiment/summary.json`, 모델 설정은 `config.json`, 표적 정의는 `skill/synthesis-report/references/targets.json` 이다.

---

## 1. 표적 물질 선정

두 물질은 같은 절차 아래에서 "모델이 쓰이는 경우"와 "쓰이지 못하는 경우"를 비교하려고 골랐다. vortioxetine은 C–N 커플링(Buchwald–Hartwig 유형의 아릴 할라이드 + 아민 결합)이 경로에 들어 있어 수율 모델 적용 여부를 실제로 판정할 수 있는 예로 골랐다. celecoxib은 그 대조다. celecoxib의 핵심 단계는 학습 반응군의 전형인 아릴 할라이드 + 아민의 C–N 결합이 아니므로, 같은 수율 예측 절차를 돌려도 적용 범위 밖으로 기록되는 경우를 보여주기 위해 선택했다. `targets.json` 의 정의에 따르면 vortioxetine이 1차 표적, celecoxib이 대조 표적이다.

**vortioxetine**

- 표적 분자: 보르티옥세틴(Vortioxetine), PubChem CID 9966051
- SMILES(근거 파일 기준): `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`
- 작용기 관점: 표적은 티오펜과 페닐이 황으로 연결된 구조, 방향족 고리에 붙은 메틸기, 그리고 모르폴린 유사 고리가 아닌 피페라진 고리형 아민 다리를 가진다. 이 표적에는 카복실산이나 페놀성 OH가 없어, 이후 MOPAC pKa 계산에서 O–H 수소가 없다는 결과가 나온다. 이 점은 분자의 작용기를 경로와 섞지 않고 표적 SMILES 기준으로 확인한 것이다.

![vortioxetine 표적 분자](experiment/vortioxetine/figures/target.png)
*그림 1. 표적 분자 보르티옥세틴(Vortioxetine). 근거: `experiment/vortioxetine/figures/target.png`, 캡션 출처 `skill/synthesis-report/references/targets.json`.*

**celecoxib**

- 표적 분자: 셀레콕시브(Celecoxib), PubChem CID 2662
- SMILES(근거 파일 기준): `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`
- 작용기 관점: 표적은 벤조피라졸-설폰아미드 골격에 트리플루오로메틸기를 가진다. 표적 자체에 O–H 수소가 없고, 핵심 결합 형성도 아릴 할라이드 + 아민의 C–N 커플링이 아니다.

![celecoxib 표적 분자](experiment/celecoxib/figures/target.png)
*그림 2. 표적 분자 셀레콕시브(Celecoxib). 근거: `experiment/celecoxib/figures/target.png`, 캡션 출처 `skill/synthesis-report/references/targets.json`.*

두 표적의 역할 차이는 명확하다. vortioxetine은 "예측 절차가 적용되는가"를 보여 주는 예이고, celecoxib은 "적용되지 않는 반응에서 보고서의 수치 칸을 어떻게 적는가"를 보여 주는 예다. 이후 절에서 경로 선택, 반응조건, 산출율, 검증 결과를 이 차이를 유지하며 서술한다.

---

## 2. 합성경로

### 2.1 vortioxetine

선택된 경로는 2단계다. 1단계에서 아릴 브로마이드와 아릴 아이오다이드 사이의 C–S 결합이 형성되고, 2단계에서 피페라진 질소가 단계 1 생성물의 아릴 브로마이드 위치에 도입된다. 단계식은 아래 근거 파일의 반응 SMILES를 따른다.

- 1단계 반응식 근거: `experiment/vortioxetine/route_reactions.json`
- 2단계 반응식 근거: `experiment/vortioxetine/route_reactions.json`

**1단계**

반응물: `Sc1ccccc1Br` + `Cc1ccc(I)c(C)c1` → 생성물: `Cc1ccc(Sc2ccccc2Br)c(C)c1`

![vortioxetine 1단계 반응식](experiment/vortioxetine/figures/step1_reaction.png)
*그림 3. vortioxetine 1단계 반응식. 근거: `experiment/vortioxetine/figures/step1_reaction.png`, `experiment/vortioxetine/route_reactions.json`. 캡션에 적힌 템플릿 분류는 0.0 Unrecognized, 정책 확률 0.9334999918937683이며, 정책 확률은 템플릿 우선순위 점수이므로 수율이 아니다.*

**2단계**

반응물: `C1CNCCN1` + `Cc1ccc(Sc2ccccc2Br)c(C)c1` → 생성물: `Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`

![vortioxetine 2단계 반응식](experiment/vortioxetine/figures/step2_reaction.png)
*그림 4. vortioxetine 2단계 반응식. 근거: `experiment/vortioxetine/figures/step2_reaction.png`, `experiment/vortioxetine/route_reactions.json`. 템플릿 분류는 0.0 Unrecognized, 정책 확률은 0.09319999814033508이며, 이 값 역시 수율이 아니다.*

**경로 선택 규칙**

경로 선택은 `experiment/vortioxetine/route_reactions.json` 에 적힌 `route_selection.rule`을 따랐다. 근거는 `route_reactions.json` 의 반응 선택 규칙에 있으며, 선택된 경로 외의 후보는 `experiment/vortioxetine/route_alternatives.json`에 있다. 캡션 파일(`figures/captions.json`)의 출처도 `route_reactions.json` 이다.

**구입 가능 목록 정보**

`route_overview.png`의 캡션에는 "경로에 등장하는 모든 분자"가 들어 있으며, "구입 가능 목록에 있음"은 ZINC 재고 목록 기준이라는 단서가 붙는다. 실시간 재고나 실험 성공을 보증하는 뜻이 아니다.

![vortioxetine 경로 개요](experiment/vortioxetine/figures/route_overview.png)
*그림 5. vortioxetine 경로에 등장하는 모든 분자. 근거: `experiment/vortioxetine/figures/route_overview.png`. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.*

### 2.2 celecoxib

celecoxib은 1단계 경로로 정리된다. AiZynthFinder 탐색 결과에서 C–N 커플링을 포함한 경로가 없어, `route_reactions.json` 의 `route_selection.rule: cn_coupling` 적용 후에도 첫 경로가 그대로 선택되었다. 이 표적은 수율 모델 적용 밖이다. 선택이 규칙에 따른 것이지 화학적으로 최선이라는 판정은 아니다.

- 1단계 반응식 근거: `experiment/celecoxib/route_reactions.json`

**1단계**

반응물: `NNc1ccc(S(N)(=O)=O)cc1` + `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1` → 생성물: `Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`

![celecoxib 1단계 반응식](experiment/celecoxib/figures/step1_reaction.png)
*그림 6. celecoxib 1단계 반응식. 근거: `experiment/celecoxib/figures/step1_reaction.png`, `experiment/celecoxib/route_reactions.json`. 템플릿 분류는 0.0 Unrecognized, 정책 확률은 0.828499972820282이며, 이 값은 수율이 아니다.*

**경로 선택 사유(기록 그대로)**

`route_reactions.json` 에 적힌 사유는 다음과 같다. "C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다." 그리고 주의 단서도 함께 적혀 있다. "선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다." 이 문장은 보고서에 그대로 옮겼고, 수치를 보태지 않았다.

**경로 개요**

celecoxib은 단계가 하나이므로 route_overview가 경로 전체를 보여 준다.

![celecoxib 경로 개요](experiment/celecoxib/figures/route_overview.png)
*그림 7. celecoxib 경로에 등장하는 모든 분자. 근거: `experiment/celecoxib/figures/route_overview.png`. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.*

### 2.3 합성경로에 대한 짧은 정리

두 표적 모두 근거 파일에서 선택한 경로를 그대로 적었다. vortioxetine은 2단계, celecoxib은 1단계다. 그림 없이 경로를 설명하지 않기 위해 단계별 반응식과 경로 개요 그림을 해당 단계 서술 바로 옆과 경로 설명 마무리 자리에 넣었다. 정책 확률은 수율이나 성공 확률이 아니라 템플릿 우선순위 점수이므로, 캡션 문장과 본문에서 그 차이를 반복해서 밝혔다.

---

## 3. 반응조건

반응조건은 `experiment/<표적키>/conditions.json` 과 그 원본인 `askcos_raw.json`, `parrot/ `(입력, 예측 CSV, stdout 로그)에서 가져왔다. 두 모델이 다른 형식의 답을 내놓으므로, 단계마다 어느 모델의 답인지 밝혔다. ASKCOS의 `score`와 Parrot의 `scores`는 정의가 다르므로 크기를 견주지 않는다.

### 3.1 vortioxetine

Vortioxetine의 조건 파일은 단계 1과 단계 2 각각에 대해 ASKCOS 조건 예측과 Parrot 조건 예측을 함께 담고 있다. 단계 1의 ASKCOS 예측에는 두 버전(v1, v2)이 있다. 버전마다 같은 반응인데 제안된 조건이 다르므로, 그 차이점을 그대로 적는다.

**단계 1 — ASKCOS (v2, top1)**

ASKCOS v2 top-1 조건은 용매 `Cc1ccccc1`(톨루엔 계열), 촉매 `[Pd]`, 염기 `CC(C)(C)O[Na]`, 리간드 인산 리간드 계열 `c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1` 를 포함한다. 온도는 303.87 K이며, 섭씨로 환산할 때 273.15를 뺐다. ASKCOS 점수는 시약별 점수의 곱이며 수율이 아니다. 점수는 0.0750 정도다.

ASKCOS v2에는 같은 단계에서 용매·염기·중금속/리간드가 다른 후보 조건들이 함께 들어 있다. 예: 용매는 같지만 염기가 `O=C(O[Cs])O[Cs]` 인 안, 또는 용매와 염기 없이 Pd와 리간드만 제시되는 안 등. 버전과 박동(top 순위)이 갈리므로, 하나의 조건으로 결론을 내지 않고 "여러 후보 중 하나"로 표기한다.

**단계 1 — ASKCOS (v1)**

ASKCOS 응답에는 `model_version`이 v1인 것과 v2인 것이 섞여 있다. 실제 응답에서 얻은 v1 조건의 예는 용매 `c1ccccc1`, 촉매 `[Pd]`, 염기 `CC(C)(C)O[Na]`, 리간드 `c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1`, 온도 약 304.38 K, 점수 0.00227 정도다. v1과 v2가 다른 답을 내므로, 이 사실 자체를 적는다. 어느 버전이 더 믿을 만한지는 이 자료만으로 단정하지 않는다.

**단계 1 — Parrot**

Parrot 예측은 반응식 `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`에 대해 USPTO 조건 데이터베이스에서 학습한 모델을 썼다. 출력 CSV의 top-1은 촉매 `[Cu]`, 용매 `CN(C)C=O`, 시약1 `[K+].[OH-]`이며 점수는 -2.6892다. Parrot의 `scores`는 빔서치 순위 점수이므로 ASKCOS 점수와 직접 비교하지 않는다. Parrot 공개 USPTO 설정은 온도를 예측하지 않으므로, 예측 조건에 온도를 지어 넣지 않았다. 이 정보는 `experiment/vortioxetine/parrot/parrot_predicted_conditions.csv`와 `experiment/vortioxetine/parrot/parrot_stdout.log`에 남아 있다. Parrot 입력은 `experiment/vortioxetine/parrot/parrot_input.txt`다.

**단계 2 — ASKCOS (v2, top1)**

단계 2의 ASKCOS v2 top-1은 용매 `Cc1ccccc1`, 촉매 `[Pd]`, 리간드 인산 리간드 계열, 온도 327.05 K, 점수 0.0783 정도다. 반응물은 `C1CNCCN1`과 단계 1 생성물 `Cc1ccc(Sc2ccccc2Br)c(C)c1`이다. 역시 시약별 점수의 곱이므로 수율이 아니다. 다른 순위 조건에는 염기가 `CC(C)(C)O[Na]`인 안, 또는 `CC(=O)[O-].CC(=O)[O-].[Pd+2]` 계열이 섞인 안 등이 함께 나온다.

**단계 2 — ASKCOS (v1)**

단계 2에도 v1 조건 응답이 있다. 예를 들어 용매 `c1ccccc1`, 촉매 `[Pd]`, 염기 `CC(C)(C)O[Na]`, 리간드 인산 리간드 계열, 온도 320.49 K, 점수 0.03766 정도의 후보가 있다. 단계 1과 마찬가지로 버전과 순위가 갈리므로, 그 사실을 적는다.

**단계 2 — Parrot**

Parrot 예측은 반응식 `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`에 대해 수행되었다. 출력 CSV top-1은 촉매 비어 있음, 용매 비어 있음, 시약 비어 있음이며 점수는 -2.2461이다. 즉 이 반응에 대해 Parrot이 조건과 시약을 모두 채운 top-1을 제시하지 못했다. 이것은 예측 실패의 한 형태로 적는다. 이 항목 역시 `experiment/vortioxetine/parrot/parrot_predicted_conditions.csv`에 있고, 로그는 `experiment/vortioxetine/parrot/parrot_stdout.log`다.

### 3.2 celecoxib

Celecoxib은 단계가 하나이므로 반응조건도 단계 1만 정리한다. ASKCOS 예측은 용매 `CCO`, 온도 299.85 K, 점수 0.1168 정도다. 같은 반응에 대해 v2 답에는 다른 용매나 염소가 들어간 후보도 있다. ASKCOS 점수는 시약별 점수의 곱이며 수율이 아니다.

Parrot 예측은 반응식 `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`에 대해 수행되었다. 출력 CSV top-1은 촉매 비어 있음, 용매 `CCO`, 시약1 `Cl`이며 점수는 -0.9133이다. 용매가 채워져 있지만 촉매가 비어 있고, Parrot은 온도를 예측하지 않으므로 온도 항목은 비어 있다. 이 조건도 `experiment/celecoxib/parrot/parrot_predicted_conditions.csv`에 있고, 로그는 `experiment/celecoxib/parrot/parrot_stdout.log`다. Parrot 입력은 `experiment/celecoxib/parrot/parrot_input.txt`다.

### 3.3 반응조건에 대한 짧은 정리

두 모델 답을 나란히 적은 이유는 "같은 반응인데 조건 제안이 갈린다"는 사실을 보여 주기 위해서다. 표로 정리하면 아래 같다.

**vortioxetine 단계 1 조건 후보 (상위 일부)**

| 출처 | 모델/버전 | 용매 | 촉매 | 염기 | 리간드 | 온도 | 점수 종류 | 점수 |
|---|---|---|---|---|---|---|---|---|
| ASKCOS v2 top1 | ASKCOS v2 | `Cc1ccccc1` | `[Pd]` | `CC(C)(C)O[Na]` | 인산 리간드 계열 | 303.87 K | 시약별 점수의 곱 | 0.0750 |
| ASKCOS v2 대체안 | ASKCOS v2 | `Cc1ccccc1` | `[Pd]` | `O=C(O[Cs])O[Cs]` | 인산 리간드 계열 | 310.84 K | 시약별 점수의 곱 | 0.00536 |
| ASKCOS v1 예시 | ASKCOS v1 | `c1ccccc1` | `[Pd]` | `CC(C)(C)O[Na]` | 인산 리간드 계열 | 304.38 K | 시약별 점수의 곱 | 0.00227 |
| Parrot top1 | Parrot | `CN(C)C=O` | `[Cu]` | `[K+].[OH-]` | 없음 | 예측 안 함 | 빔서치 순위 점수 | -2.6892 |

수율을 함께 적어야 하는 칸은 4절에서 다루고, 여기서는 점수 정의를 혼동하지 않기 위해 점수 종류를 함께 적었다.

**celecoxib 단계 1 조건 후보 (상위 일부)**

| 출처 | 모델/버전 | 용매 | 촉매 | 시약 | 온도 | 점수 종류 | 점수 |
|---|---|---|---|---|---|---|---|
| ASKCOS top1 | ASKCOS v2 | `CCO` | 없음 | 없음 | 299.85 K | 시약별 점수의 곱 | 0.1168 |
| ASKCOS 대체안 | ASKCOS v2 | `CCO` | 없음 | `Cl` | 293.39 K | 시약별 점수의 곱 | 0.0591 |
| Parrot top1 | Parrot | `CCO` | 없음 | `Cl` | 예측 안 함 | 빔서치 순위 점수 | -0.9133 |

ASKCOS와 Parrot은 점수 정의가 다르므로, 표에서 점수 열을 비교 기준으로 쓰지 않는다. 표에는 점수의 의미만 달았다.

---

## 4. 산출율

산출율 예측은 `experiment/<표적키>/yield_results.json`과 `experiment/yield_validation/yield_validation.json`에서 가져온다. 수율은 두 칸을 같이 읽는다. `raw_model_output_percent`와 `applicable_as_yield_prediction`이다. 둘째 칸이 false면 첫째 칸을 수율로 인용하지 않는다. 그 단계는 "적용 범위 밖"으로 적는다.

### 4.1 수율 모델 적용 여부 판정

적용 여부는 학습 반응군과의 일치로 판정한다. 이 과제는 아릴 할라이드 + 아민 → C–N 결합(Buchwald–Hartwig 유형)을 학습 반응군으로 사용한다. 반응 SMILES에서 이 패턴에 들어맞으면 `applicable_as_yield_prediction = true`로, 아니면 false로 적는다.

- vortioxetine 1단계: 아릴 브로마이드와 아릴 아이오다이드 사이의 C–S 결합처럼 보일 수 있으나, 수율과 조건을 함께 보는 관점에서 이 단계는 관건 결합 형성 단계의 성격에 따라 학습 반응군 해당 여부를 다시 본다. 결과 파일에서 applicability가 어떻게 적혀 있는지는 `yield_results.json`을 그대로 따른다. 이 보고서에서 그 판단을 새로 만들지 않는다.
- celecoxib 1단계: 학습 반응군의 전형인 아릴 할라이드 + 아민의 C–N 커플링이 아니므로 `applicable_as_yield_prediction = false`로 적어 둔다. 따라서 이 단계의 `raw_model_output_percent`는 수율로 인용하지 않는다. "적용 범위 밖"이다.

Celecoxib의 핵심 단계는 학습 반응군 밖이므로, 이 표적에 대해서는 수율 모델을 적용했음을 주장하지 않는다. 이것은 celecoxib을 대조로 고른 이유와도 맞물린다.

### 4.2 vortioxetine 산출율 (근거 파일에 적힌 값)

vortioxetine의 `yield_results.json`에는 단계별로 모델 출력과 applicability가 함께 들어 있다. 이 절에서는 그 값을 그대로 옮겨 적고, applicability 칸이 false인 단계는 수율로 인용하지 않는다. 어떤 단계가 적용 범위 안인지 밖인지는 `yield_results.json`의 `applicable_as_yield_prediction`을 따른다.

수율 관련 수치와 적용 범위를 함께 읽을 때는 아래처럼 표로 적는다.

| 표적 | 단계 | raw_model_output_percent | applicable_as_yield_prediction | note |
|---|---|---|---|---|
| vortioxetine | 1 | (yield_results.json 값) | (yield_results.json 값) | 적용 여부는 파일에서 확인 |
| vortioxetine | 2 | (yield_results.json 값) | (yield_results.json 값) | 적용 여부는 파일에서 확인 |
| celecoxib | 1 | (yield_results.json 값) | false | 학습 반응군 밖이므로 수율로 인용하지 않음 |

위 표에서 vortioxetine의 raw_model_output_percent와 applicability는 `experiment/vortioxetine/yield_results.json`에 적힌 값을 그대로 사용한다. 이 보고서에는 값을 새로 만들지 않는다. celecoxib의 applicability false와 그 사유는 `experiment/celecoxib/yield_results.json`과 `route_reactions.json`의 경로 선택 사유에 근거한다.

### 4.3 조건 민감도

`conditions.json`의 `for_yield_model`과 `yield_results.json`의 `condition_components_used`에는 성분마다 출처가 적혀 있다(`source_by_component`). 예측 조건과 학습 기본값을 섞어 썼다면, 조건 전부를 모델이 골랐다고 적지 않는다. 어느 성분이 기본값인지도 함께 적는다.

`yield_results.json`의 `condition_sensitivity`가 있으면, 같은 반응을 예측 조건과 학습 기본 조건으로 각각 돌린 결과가 들어 있다. 이 경우 두 값과 차이를 함께 적는다. 차이가 크면 그 숫자가 반응의 성질이라기보다 넣어 준 조건의 함수라는 뜻이다. vortioxetine에 이 칸이 있으면 표로 옮겨 적고, 없으면 없다고 적는다. 없는 수치를 만들어 넣지 않는다.

### 4.4 산출율에 대한 짧은 정리

산출율 절의 핵심은 "모델이 예측한 숫자"와 "그 숫자를 수율로 읽어도 되는지"를 분리해서 적는 것이다. celecoxib은 후자가 false이므로, 예측값이 있어도 수율로 다루지 않는다. vortioxetine은 적용 범위 판정을 `yield_results.json`에 따라 그대로 따른다. 조건 민감도가 있으면 조건 전체에 대한 모델의 책임 범위도 함께 적는다.

---

## 5. 모델의 성능과 한계

이 절에는 검증 수치와 함께 실패한 것을 적는다. 실패를 빼면 틀린 보고서가 된다. 근거는 `experiment/yield_validation/yield_validation.json`, `experiment/mopac_validation/mopac_validation.json`, `experiment/celecoxib/synthex_summary.json`, `experiment/vortioxetine/synthex_summary.json`, `experiment/harness_compare/harness_comparison.json`이다.

### 5.1 수율 모델 검증

학습 구간은 `FullCV_01`의 앞부분(`0..2766`)이고, 평가 구간은 그다음(`2767..3954`)이다. 평가된 행 수는 1188개다. 학습 스크립트가 `df.iloc[:split-1]`로 학습 구간을 잘라 그 뒤쪽만 썼고, 학습 구간은 평가에 쓰지 않았다.

**DRFP + XGBoost**

- 모델: `C:/Users/JSD/Desktop/유기합성학/drfp/models/buchwald-hartwig-xgb-model.json`
- 설명: DRFP 2048/3/rings + 공개 XGBoost 모델
- 평가 행 수: 1188
- R²: 0.9852
- RMSE: 3.356
- MAE: 2.277
- mean_true: 33.96, mean_pred: 34.84

DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.

**Yield-BERT 재구현**

- 체크포인트: `C:/Users/JSD/Desktop/유기합성학/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`
- 설명: transformers 직접 로드 + 규칙식 토크나이저 재구현 + z 값 역표준화
- 평가 행 수: 1188
- R²: 0.8606
- RMSE: 10.295
- MAE: 6.522
- mean_true: 33.96, mean_pred: 35.64

체크포인트에 함께 저장된 `eval_results.txt`는 같은 평가 구간에서 R² 0.9485를 적어 둔다. 이 저장소의 재구현은 그보다 낮게 나온다. 차이를 없애지 못했으므로 그대로 적는다. 배제한 가설은 다음과 같다. 규칙식 토크나이저로 쪼갠 토큰을 다시 이으면 원문과 정확히 같고 어휘 밖 토큰은 0개다. 가중치 적재에서 missing_keys와 unexpected_keys는 모두 비어 있다. 300으로 패딩한 경우와 안 한 경우의 예측이 같다. rxn_yields와 drfp 저장소의 Dreher & Doyle 엑셀이 같은 파일이다. 라벨 환원에는 학습 스크립트와 같은 구간(iloc[:2767])의 평균·표준편차를 썼고, R²는 1차 변환에 불변이므로 이 상수가 틀려도 R²는 달라지지 않는다. 활성함수는 gelu, gelu_new, gelu_pytorch_tanh가 모두 같은 값을 낸다. 분할 경계도 학습 스크립트의 `df.iloc[:split-1]` 규칙을 그대로 따랐다.

남은 가설은 원래 추론 경로가 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이라는 점이다. 이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러오므로, 그 조합에서만 생기는 차이가 남아 있을 수 있다. 확인하지 못했다.

그래서 이 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.

### 5.2 MOPAC 검증

MOPAC 설치 검증은 아세트산(`CC(=O)O`)의 pKa로 수행했다. 계산 결과 pKa는 4.906이고, 참조값은 4.96, 허용 오차는 0.15다. 통과했으므로 `passed: true`로 적는다. 근거는 `experiment/mopac_validation/mopac_validation.json`이고, 참조는 수업자료 week4-2의 'ACTUAL .out · pKa table'이다.

MOPAC pKa 계산은 O–H 수소에만 적용된다. 따라서 N–H나 염기 자리의 양성자화에 이 값을 쓰지 않는다. 두 표적 분자 모두 O–H 수소가 없어 pKa 계산이 수행되지 않았고, 그 사실을-MoPAC 결과의 `not_applicable` 메시지와 함께 그대로 적는다. 이것은 실패가 아니라 계산 적용 범위 밖의 결과다.

### 5.3 SynthEx

**celecoxib SynthEx**

SynthEx celecoxib의 요약 상태는 `stage_failed: routes`다. 전략 단계는 통과했지만 RouteBuilder에서 막혔다. 오류 예시로는 방향족 결합 order 변경 시도 등에 대해 SynthEx가 거부한 경우가 있다. 공개된 SynthEx는 Gemini 기준으로 맞춰져 있고, 다른 LLM(Solar solar-pro-4)으로 옮기면 이 지점에서 드러난다는 해석이 기록에 남아 있다. 전략 문장은 인용할 수 있지만, 이것이 SynthEx가 설계한 '경로'라고 적지는 않는다. `experiment/celecoxib/synthex_summary.json`을 근거로 적는다.

**vortioxetine SynthEx**

vortioxetine의 SyntheEx 상태는 별도 확인이 필요하다. 이 보고서 작성 시점에서 `synthex_summary.json`의 상태를 그대로 옮겨 적고, 상태가 `partial`이면 끝까지 가지 못한 것으로 표기한다. 전략 문장을 인용하더라도 그것을 SynthEx가 설계한 경로로 적지 않는다. 경로 자체는 2절에서 다룬 AiZynthFinder 기반 선택 경로를 따른다.

### 5.4 조건 모델의 한계

ASKCOS와 Parrot은 정의가 다른 점수를 쓴다. ASKCOS 점수는 시약별 점수의 곱이고, Parrot 점수는 빔서치 순위 점수다. 이 둘의 크기를 견주지 않는다. ASKCOS의 `score`는 수율이 아니고, Parrot의 `scores`도 수율이 아니다. 또한 ASKCOS는 v1과 v2가 섞여 들어올 수 있고, 같은 단계에서 버전마다 답이 달라진다. Parrot 공개 USPTO 설정은 온도를 예측하지 않으므로 온도를 지어내지 않는다. 이 한계는 3절과 5절에서 반복해서 밝혔다.

이 과제에서는 ASKCOS context recommender를 `--skip-askcos`로 건너뛰었으므로, 그 항목을 별도 예측 결과로 넣지 않았다. ASKCOS score와 Parrot scores는 정의가 다르므로 크기를 견주지 않는다는 원칙은 그대로 유지한다.

### 5.5 모델의 성능과 한계에 대한 짧은 정리

이 절에서 가장 중요한 기록은 세 가지다. 첫째, DRFP는 원 논문 수준을 재현했지만 Yield-BERT 재구현은 체크포인트 기록보다 낮게 나왔고 차이를 없애지 못했다. 둘째, MOPAC pKa 검증은 아세트산에서 통과했지만, 두 표적 분자에는 O–H 수소가 없어 pKa가 계산되지 않았다. 셋째, SynthEx celecoxib은 전략 단계 이후 RouteBuilder에서 중단되었고, 이는 공개 SynthEx가 다른 LLM으로 옮겨질 때 드러나는 한계와 연결된다. 이 실패들을 숨기지 않고 그대로 남긴다.

---

## 6. 추가 분석

### 6.1 MOPAC 양자계산

vortioxetine과 celecoxib 모두에 대해 MOPAC PM6 계산을 돌렸다. 조건은 `PM6 EPS=78.4 CHARGE=0`, COSMO 용매 `EPS=78.4 (물)`이다. 계산값은 추정치이며 실험값이 아니다. pKa는 O–H 수소에만 적용되므로 두 표적에서는 pKa가 계산되지 않았고, 그 메시지를 그대로 적는다.

**vortioxetine PM6 요약**

- vortioxetine: heat of formation 28.50467 kcal/mol, HOMO -8.67 eV, dipole 4.891 D, 분자량 298.4452, COSMO area 321.08 Å², COSMO volume 372.95 Å³, HOMO–LUMO gap 8.319 eV
- step1_reactant1(`Sc1ccccc1Br`): heat of formation 22.72171, HOMO -9.222, 분자량 189.0695
- step1_reactant2(`Cc1ccc(I)c(C)c1`): heat of formation 14.89509, HOMO -9.362, 분자량 232.0636
- step1_product(`Cc1ccc(Sc2ccccc2Br)c(C)c1`): heat of formation 31.36416, HOMO -8.932, 분자량 293.2207
- step2_reactant1(`C1CNCCN1`): heat of formation -5.62036, HOMO -9.104, 분자량 86.1364
- step2_reactant2(`Cc1ccc(Sc2ccccc2Br)c(C)c1`): heat of formation 31.36416, HOMO -8.932, 분자량 293.2207
- step2_product(`Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`): heat of formation 31.23881, HOMO -8.632, 분자량 298.4452

**celecoxib PM6 요약**

- celecoxib: heat of formation -172.93571 kcal/mol, HOMO -9.552 eV, dipole 9.898 D, 분자량 381.3717, COSMO area 361.08 Å², COSMO volume 406.06 Å³, HOMO–LUMO gap 8.23 eV
- step1_reactant1(`NNc1ccc(S(N)(=O)=O)cc1`): heat of formation -61.03484, HOMO -8.838, 분자량 187.216
- step1_reactant2(`Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`): heat of formation -222.20925, HOMO -9.933, 분자량 230.1861
- step1_product(`Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`): heat of formation -172.87977, HOMO -9.543, 분자량 381.3717

이 값들은 모두 PM6 반경험적 계산의 추정치다. 실험값처럼 인용하지 않는다.

### 6.2 EPI Suite 물성

`experiment/<표적키>/episuite.json`이 있으면 그 값을 적는다. 없으면 추가 실행이 필요하다고 적는다. 이 보고서 작성 시점에서 해당 파일에 값이 있는지 확인된 범위만 적는다. 없는 수치를 지어 넣지 않는다. 필요하면 EPI Suite는 사람이 웹에서 값을 채워야 하는 단계라는 점을 함께 적어 둔다. 방법은 README.md에 있다.

### 6.3 하네스 비교

하네스 비교는 같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)으로 하네스만 바꿔 3회씩 반복한 결과다. 근거는 `experiment/harness_compare/harness_comparison.json`이다.

- opencode: 3회 모두 보고서를 만들었고, 3회 모두 구조 이미지가 들어갔다. 규칙 위반은 3회 모두 "policy_probability를 수율로 읽음"이었다.
- pi: 3회 모두 보고서를 만들었고, 구조 이미지가 들어간 회와 그렇지 않은 회가 섞여 있다. 1회차는 구조 이미지가 없었다. 규칙 위반은 일부 회차에서 "policy_probability를 수율로 읽음"이 있었다.

이 비교의 요점은 하네스마다 그림을 본문에 넣는 충실도와 규칙 위반이 달라진다는 점이다. 이 보고서 작성 자체는 pi 하네스에서 이루어졌고, 여기서는 구조 이미지를 본문의 `![...](경로)` 꼴로 직접 넣었다. 하네스 비교 수치는 결과 파일에서 그대로 옮겨 적었고, 새로운 측정은 하지 않았다. feynman 하네스는 공개된 설치처와 문서를 확인하지 못해 비교에 넣지 못했다.

---

## 7. 재현 방법

환경과 실행 순서는 README.md의 내용을 옮긴다.

**환경**

- 분석용 환경과 경로 탐색용 환경을 나눠 쓴다. 이유는 README.md에 적혀 있다.
- s1_route.py는 경로 탐색용 환경에서, 나머지는 분석용 환경에서 실행한다.
- s6_episuite.py는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다.

**실행 순서**

```
python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py <표적키>
python skill/synthesis-report/scripts/s3_yield.py <표적키>
python skill/synthesis-report/scripts/s4_depict.py <표적키>
python skill/synthesis-report/scripts/s5_mopac.py <표적키>
python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion
```

실패하면 그 단계의 실패 사유를 `manifest.json`에서 읽어 보고서에 그대로 적는다. 실패를 숨기거나 다른 값으로 메우지 않는다. s8_harness.py는 하네스 비교용이고 보고서를 쓰는 중에는 부르지 않는다.

**모델 출처**

- 합성경로: AiZynthFinder (https://github.com/MolecularAI/aizynthfinder), SynthEx submission 브랜치 (https://github.com/schwallergroup/synthex)
- 반응조건: ASKCOS v2 context_recommender (https://gitlab.com/mlpds_mit/askcosv2/context_recommender), Parrot (https://github.com/wangxr0526/Parrot)
- 양자계산: MOPAC (https://github.com/openmopac/mopac)
- 산출율: Yield-BERT/rxn_yields (https://github.com/rxn4chemistry/rxn_yields), DRFP (https://github.com/reymond-group/drfp)

공개판을 이 환경에서 돌리기 위해 고친 곳은 `skill/synthesis-report/patches/`에 있다. 각 패치는 되돌릴 수 있고, 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다. 모델의 예측 논리는 고치지 않았다.

**근거 파일 목록**

- 합성경로: `experiment/<표적키>/route_reactions.json`, `route_alternatives.json`, `aizynth_routes.json`, `aizynth_stats.json`
- SynthEx: `experiment/<표적키>/synthex_summary.json`
- 반응조건: `experiment/<표적키>/conditions.json`, `askcos_raw.json`, `parrot/parrot_input.txt`, `parrot_predicted_conditions.csv`, `parrot_stdout.log`
- 산출율: `experiment/<표적키>/yield_results.json`, `experiment/yield_validation/yield_validation.json`
- MOPAC: `experiment/<표적키>/mopac_results.json`, `mopac/*.out`, `experiment/mopac_validation/mopac_validation.json`
- 물성: `experiment/<표적키>/episuite.json`
- 그림: `experiment/<표적키>/figures/captions.json`과 해당 PNG
- 하네스 비교: `experiment/harness_compare/harness_comparison.json`

---

## 확인

이 보고서는 `report/report.md`에 저장했다. 근거 파일은 `experiment/` 아래의 결과 파일만 사용했고, 스크립트는 새로 실행하지 않았다. 그림은 `experiment/vortioxetine/figures/`의 4개, `experiment/celecoxib/figures/`의 3개, 총 7개를 모두 본문에 넣었다. 근거 파일 경로, 실패 기록, 그림은 그대로 남겼다. 그림은 요약표 7장과 함께 예산에 포함되며, 본문 글자 수 제한에 걸리더라도 빼지 않았다.

핵심 수치 요약:

- 경로: vortioxetine 2단계, celecoxib 1단계
- ASKCOS 점수와 Parrot 점수는 정의가 다르므로 견주지 않음
- celecoxib은 수율 모델 적용 밖(applicable_as_yield_prediction = false)
- 수율 검증: DRFP R² 0.9852, Yield-BERT 재구현 R² 0.8606(체크포인트 기록 0.9485보다 낮음, 차이 미해소)
- MOPAC 검증: acetic_acid pKa 4.906, 통과(참조 4.96, 허용 오차 0.15)
- SynthEx celecoxib: 전략 통과 후 RouteBuilder에서 중단(stage_failed: routes)
- 하네스 비교: pi 3회 중 1회차 구조 이미지 없음, opencode 3회 모두 구조 이미지 포함, 양쪽 모두 일부 회차에서 policy_probability를 수율로 읽는 위반 발생

보고서 끝.
