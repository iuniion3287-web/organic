# 유기합성 예측 보고서

## 1. 표적 물질 선정

이 보고서는 보르티옥세틴(vortioxetine)과 셀레콕시브(celecoxib) 두 분자를 대상으로 합성경로·반응조건·산출율 예측을 수행한 결과를 정리한다. 두 물질을 고른 이유는 서로 다르다.

보르티옥세틴은 주 분석 대상(primary)이다. SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` 이고, 분자에 아릴 브로마이드와 이차 아민을 모두 포함하므로 아릴 할라이드 + 아민 → C-N 결합(뷔르츠-하트윅 유형) 반응군의 조건·산출율 예측을 한 경로 안에서 비교할 수 있다. 그래서 경로 선택 규칙도 `cn_coupling`으로 두고, 두 단계의 C-N 커플링을 포함하는 경로 중 가장 짧고 약한 단계의 정책 확률이 가장 높은 경로를 골랐다.

셀레콕시브는 대비 물질(contrast)이다. SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` 이고, 아릴 할라이드가 없는 반응으로 경로가 닫힌다. 따라서 동일한 산출율 모델을 적용해도 학습 반응군 밖으로 빠진다. 두 분자가 같은 실험 파이프라인에서 서로 다른 취급을 받는 것을 보여주기 위해 대비로 포함했다.

두 표적에 대한 모델별 결과는 요약 파일 `experiment/summary.json`에 함께 정리되어 있다. 이 절의 근거는 `experiment/summary.json`의 `targets` 항목과 각 `manifest.json`이 남긴 `role` 값이다.

## 2. 합성경로

### 2.1 보르티옥세틴

AiZynthFinder 4.4.1이 찾은 경로는 2단계로 닫힌다. 출발물질 목록은 ZINC 기준 구입 가능 목록이며, 실시간 재고를 뜻하지 않는다.

**1단계**

```
Sc1ccccc1Br + Cc1ccc(I)c(C)c1 -> Cc1ccc(Sc2ccccc2Br)c(C)c1
```

- 템플릿 코드: 13117
- 정책 확률: 0.9335 (템플릿 우선순위 점수이며 수율이 아니다)
- 분류: 0.0 Unrecognized
- 반응물 모두 in_stock = true

**2단계**

```
C1CNCCN1 + Cc1ccc(Sc2ccccc2Br)c(C)c1 -> Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1
```

- 템플릿 코드: 12413
- 정책 확률: 0.0932
- 분류: 0.0 Unrecognized
- 반응물 중 Cc1ccc(Sc2ccccc2Br)c(C)c1 은 in_stock = false

경로를 고른 규칙은 `cn_coupling`이다. 아릴 할라이드 + 아민 C-N 커플링 단계를 포함하는 경로 중 단계 수가 가장 적고, 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로를 선택했다. 이 선택이 수율 모델(Yield-BERT, DRFP)의 학습 반응군과 겹치기 때문에, 조건·산출율까지 같은 경로에서 비교할 수 있다. 다만 선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다.

구조 그림은 아래에 넣는다. 캡션은 `figures/captions.json`을 따른다.

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)

원본: `experiment/vortioxetine/figures/target.png`, 출처: `figures/captions.json`, SMILES: `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)

원본: `experiment/vortioxetine/figures/step1_reaction.png`, 출처: `experiment/vortioxetine/route_reactions.json`, forward_step 1, SMILES: `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

원본: `experiment/vortioxetine/figures/step2_reaction.png`, 출처: `experiment/vortioxetine/route_reactions.json`, forward_step 2, SMILES: `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/vortioxetine/figures/route_overview.png)

원본: `experiment/vortioxetine/figures/route_overview.png`, 출처: `experiment/vortioxetine/route_reactions.json`

이 경로에 등장하지 않는 후보 경로를 몇 가지 짚는다. AiZynthFinder가 저장한 경로 25개 중 1단계만으로 닫히는 경로(예: Cc1ccc(S)c(C)c1 + Nc1ccccc1N1CCNCC1 → 생성물, 정책 확률 0.5792)는 아릴 할라이드와 아민 C-N 커플링을 포함하지 않아 산출율 모델 적용 대상이 아니었다. 2단계이지만 1단계에 C-N 커플링이 없는 경로(예: Cc1ccc(S)c(C)c1 + Nc1ccccc1I → 중간체, 이후 ClCCNCCCl과 축합)도 선택 규칙에서 제외했다. 저장된 경로 전체는 `experiment/vortioxetine/route_alternatives.json`에 있다. 이 표적에서 선택된 경로는 인덱스 8이었다.

선택된 경로의 두 번째 반응물은 ZINC 기준 in_stock이 false다. 이 결과는 "구입 가능 목록에 있다"는 뜻이 아니라, 이 탐색에서 출발물질 목록에 포함되지 않았다는 뜻이다. 실시간 재고나 구매 가능 여부를 보증하지 않는다.

### 2.2 셀레콕시브

셀레콕시브는 1단계로 닫히는 경로가 선택되었다.

```
NNc1ccc(S(N)(=O)=O)cc1 + Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 -> Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1
```

- 템플릿 코드: 13778
- 정책 확률: 0.8285
- 분류: 0.0 Unrecognized
- 반응물 모두 in_stock = true

이 표적은 아릴 할라이드가 없고, 반응물에서 아릴-N 결합이 새로 생기지 않는다. 그래서 선택 규칙 `cn_coupling`을 만족하는 경로가 없었다. 선택 이유는 "C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다"로 기록되어 있다. 정책 확률은 템플릿 우선순위 점수이며 수율이 아니다.

구조 그림을 넣는다.

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

원본: `experiment/celecoxib/figures/target.png`, 출처: `figures/captions.json`, SMILES: `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

원본: `experiment/celecoxib/figures/step1_reaction.png`, 출처: `experiment/celecoxib/route_reactions.json`, forward_step 1, SMILES: `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/celecoxib/figures/route_overview.png)

원본: `experiment/celecoxib/figures/route_overview.png`, 출처: `experiment/celecoxib/route_reactions.json`

다루지 않은 후보 경로도 1단계 경로뿐이다. 저장된 5개 경로는 다음과 같다.

- 인덱스 0: 위 선택 경로와 동일, 정책 확률 0.8285
- 인덱스 1: 반응물 중 하나가 Cc1ccc(C(=O)C=C(O)C(F)(F)F)cc1, 정책 확률 0.0176
- 인덱스 2: 출발물질이 세 개(CC(=O)c1ccc(C)cc1, CCOC(=O)C(F)(F)F, NNc1ccc(S(N)(=O)=O)cc1), 정책 확률 0.0076
- 인덱스 3: NS(=O)(=O)c1ccc(F)cc1 + Cc1ccc(-c2cc(C(F)(F)F)n[nH]2)cc1, 정책 확률 0.0021
- 인덱스 4: Cc1ccc(-c2cc(C(F)(F)F)n[nH]2)cc1 + NS(=O)(=O)c1ccc(Br)cc1, 정책 확률 0.0020

전체를 저장했지만, 어느 경로도 아릴 할라이드 + 아민 C-N 커플링을 포함하지 않는다. 저장 파일과 경로 탐색 원본은 `experiment/celecoxib/route_alternatives.json`, `aizynth_routes.json`, `aizynth_stats.json`이다.

### 2.3 탐색 통계

보르티옥세틴 탐색: 500회 반복, 60초 제한, 시드 42. 찾은 경로 766개, 그중 solved 351개. 첫 해법은 0.18초, 1회 반복에서 나왔다. 탐색 노드 1548개. 사용된 정책은 uspto 1547회.

셀레콕시브 탐색: 500회 반복, 60초 제한, 시드 42. 찾은 경로 447개, solved 66개. 첫 해법은 0.18초, 1회 반복에서 나왔다. 탐색 노드 1129개.

두 표적 모두 solved가 존재하므로, 출발물질 확보 비율과 단계 수의 함수인 top_score는 0.9976으로 같다. 이 값은 수율이 아니고, 출발물질이 얼마나 많이 확보됐는지와 단계 수의 함수다.

### 2.4 SynthEx LLM 경로 설계

SynthEx(submission 브랜치, reasoning LLM Solar solar-pro-4)로도 같은 표적에 대해 전략 단계를 시도했다. 결과는 모두 `partial`이다.

보르티옥세틴: 전략 4개는 생성되었다. 예: Suzuki-Miyaura 교차커플링, 직접 C-H 아릴화, SNAr, 스틸 커플링. 그러나 RouteBuilder에서 막혔다. 한 회차의 실패 사유는 "Route Builder exhausted 6 proposals for step 2: ValueError: step S2: op map ids [8, 9] not in any frontier mol (frontier size 2)"였다. 전략을 세우는 단계와 분자 그래프를 편집하는 명령을 정확히 적는 단계는 서로 다른 능력이다. 공개된 SynthEx는 Gemini 기준으로 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다. `synthex_summary.json`의 `status`가 `partial`이므로 SynthEx가 설계한 '경로'는 이 보고서에서 경로로 인용하지 않는다. 전략 문장 자체는 요약 파일에 인용되어 있다.

더 중요한 지점은 화학 대조다. SynthEx가 전략으로 제시한 경로 중 일부가 다루는 고리(thiophene, pyridine)는 표적 SMILES에 실제로 없다. 표적은 벤젠과 피페라진 고리만을 가진다(표적 SMILES: `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`). 이 검사를 통과해도 화학적으로 맞다는 뜻은 아니라는 것이 SynthEx의 자체 단서다. 이 보고서는 그 단서를 그대로 따른다.

셀레콕시브: 전략 4개가 생성되었고, 0회차부터 RouteBuilder에서 막혔다. 실패 사유는 "Route Builder exhausted 6 proposals for step 1: ValueError: step S1: execute_ops failed: Op [0] change_bond_order: ValueError: cannot change the order of an aromatic bond..." 이었다. 방향족 결합을 끊거나 바꾸려는 조작이 원자 매핑과 맞지 않아 SynthEx가 거부한 사례다. 셀레콕시브에서도 표적에 없는 고리를 다루는 전략이 포함되어 있었고, 생산된 경로는 0개였다. 반복 회차 요약은 `experiment/celecoxib/synthex_summary.json`과 `synthex_summary_1~3.json`에 있다.

## 3. 반응조건

반응조건은 ASKCOS v2 context_recommender와 Parrot 두 모델로 각각 예측했다. 두 모델의 점수는 정의가 다르므로 크기를 견주지 않는다. ASKCOS의 `score`는 시약별 점수의 곱이고, Parrot의 `scores`는 빔서치 순위 점수다. ASKCOS 온도는 켈빈으로 오며, 섭씨로 적을 때 273.15를 뺐다. Parrot의 공개 USPTO 설정은 온도를 예측하지 않으므로, 없는 온도를 지어내지 않는다.

### 3.1 보르티옥세틴

**1단계** (Sc1ccccc1Br + Cc1ccc(I)c(C)c1 → Cc1ccc(Sc2ccccc2Br)c(C)c1)

ASKCOS v2 점수표 중 1순위 조건:
- 용매: Cc1ccccc1 (톨루엔), 양 15.71, SMILES 구조로 역할 판정
- 촉매: [Pd], 양 0.00926
- 염기: CC(C)(C)O[Na], 양 3.210
- 리간드: c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1, 양 0.0198
- 온도: 303.87 K → 30.7 °C (273.15를 뺌)
- score: 0.0750 (시약별 점수의 곱, 수율이 아님)

ASKCOS v2에는 여러 조건 후보가 있다. 2순위는 37.7 °C, 3순위는 28.1 °C, 4순위는 31.2 °C, 5순위는 27.6 °C로 온도가 갈린다. 촉매·염기·리간드 조합도 순위마다 다르다. 모델 버전 v2로 응답했고, v2와 v1의 차이는 점수 유무와 메모리 사용량이다.

Parrot top-1:
- 촉매: [Cu]
- 용매: CN(C)C=O
- 시약: [K+].[OH-]
- scores: -2.6892 (빔서치 순위 점수, 수율이 아님)
- 온도: 예측하지 않음

ASKCOS는 팔라듐 촉매와 인 리간드를, Parrot은 구리 촉매와 아세토니트릴 계열 용매를 내놓았다. 두 모델이 추천하는 시약이 다르다. 어느 쪽이 더 낫다는 비교는 하지 않는다. 점수 정의 자체가 다르기 때문이다.

**2단계** (C1CNCCN1 + Cc1ccc(Sc2ccccc2Br)c(C)c1 → Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1)

ASKCOS v2 1순위 조건:
- 용매: Cc1ccccc1, 양 14.16
- 촉매: [Pd], 양 0.0313
- 리간드: c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1, 양 0.0505
- 온도: 327.05 K → 53.9 °C
- score: 0.0783

ASKCOS에는 2~5순위도 있다. 2순위는 촉매가 CC(=O)[O-].CC(=O)[O-].[Pd+2] 형태이고 온도 65.1 °C, 3순위는 CC(C)(C)O[Na] 염기를 포함하고 온도 47.3 °C, 4순위는 염기·리간드 조합, 5순위는 시약 O=C(C=Cc1ccccc1)C=Cc1ccccc1 등을 포함한다. 순위마다 조건과 온도가 갈린다.

Parrot top-1:
- 촉매: 없음
- 용매: O (물)
- 시약: 없음
- scores: -2.2461
- 온도: 예측하지 않음

이 단계에서도 ASKCOS는 팔라듐/인 리간드/톨루엔을, Parrot은 용매만 추천한다. 두 모델이 내놓는 답이 다르다. 마찬가지로 점수 비교는 하지 않는다.

이 단계의 산출율 예측에 쓴 조건은 ASKCOS 1순위 조건을 기준으로 하되, 일부 성분은 학습 기본값을 섞었다. 세부 출처는 4절에서 적는다.

반응조건 원본은 `experiment/vortioxetine/conditions.json`, 그 원 데이터인 `askcos_raw.json`과 `parrot/` 디렉터리에 있다.

### 3.2 셀레콕시브

**1단계** (NNc1ccc(S(N)(=O)=O)cc1 + Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 → 생성물)

ASKCOS v2 1순위 조건:
- 용매: CCO (아세톤), 양 30.46, SMILES 구조로 역할 판정
- 온도: 299.85 K → 26.7 °C
- score: 0.1168

2순위는 CCO + Cl(시약), 20.2 °C, score 0.0591. 3순위는 Cl만 시약, 24.7 °C, score 0.0381. 4순위는 O=C(O)C(F)(F)F를 시약으로, 23.8 °C, score 0.0281. 5순위는 CCO + O(물) 혼합 용매, 19.6 °C, score 0.0173. 순위마다 용매·시약·온도가 갈린다. 모두 v2 응답이다.

Parrot top-1:
- 촉매: 없음
- 용매: CCO
- 시약: Cl
- scores: -0.9133
- 온도: 예측하지 않음

ASKCOS 1순위는 용매만 추천하고, Parrot top-1은 용매와 Cl 시약을 함께 추천한다. 두 모델이 내놓는 구성이 다르다. 점수 정의가 다르므로 비교하지 않는다.

이 표적은 산출율 모델 적용 밖이므로, 산출율 예측용 조건을 따로 구성하지 않았다. 조건 파일의 `for_yield_model` 항목은 ASKCOS 1순위 용매와 26.7 °C를 적어 두고 있다. 이는 기록일 뿐, 수율 예측에 쓰이지 않았다.

반응조건 원본은 `experiment/celecoxib/conditions.json`, `askcos_raw.json`, `parrot/` 디렉터리에 있다.

## 4. 산출율

산출율은 두 모델로 예측했다. Yield-BERT(rxn_yields)와 DRFP(XGBoost 회귀)다. 두 모델의 학습 반응군은 아릴 할라이드 + 아민 → C-N 결합(뷔르츠-하트윅)이며, 학습 아민은 4-메틸아닐린으로 고정되어 있다. 학습 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction=false`로 적는다. 둘째 칸이 false이면 첫째 칸의 숫자를 수율로 인용하지 않는다.

### 4.1 보르티옥세틴

**1단계**는 적용 범위 밖이었다. 반응물에 N-H 아민이 없고, 아릴-N 결합이 새로 생기지 않으며, 생성물에 아릴 할라이드가 그대로 남아 있다. 도메인 체크 결과가 이를 뒷받침한다. 그래서 두 모델 모두 실행하지 않았다. numbers를 뽑아도 수율로 해석할 수 없기 때문이다.

**2단계**는 적용 가능했다. 다만 학습 집합과 완전히 같은 반응은 아니다. C-N 커플링이고 아릴 할라이드가 소비되며 아릴-N 결합이 새로 생기지만, 아민이 4-메틸아닐린(일차 아릴아민)이 아니라 고리형 이차 아민(C1CNCCN1)이다. 외삽이므로 수치의 신뢰도가 낮다고 적어 둔다.

산출율 예측 조건(components_used)은 다음과 같다.
- 팔라듐 촉매: [Pd], 출처 askcos_top1
- 리간드: c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1, 출처 askcos_top1
- 염기: CN1CCCN2CCCN=C12, 출처 training_defaults
- 첨가제: 없음, 출처 training_defaults

즉 조건 전부를 모델이 고른 것이 아니다. 촉매와 리간드는 ASKCOS 1순위에서 가져왔고, 염기와 첨가제는 학습 기본값이다. 이 사실을 명시한다.

예측 결과:
- Yield-BERT: 60.58% (체크포인트: buchwald_hartwig/FullCV_01, raw_model_output_percent)
- DRFP: 76.05% (DRFP 2048bit, radius=3, rings=True)

두 수치는 서로 다른 모델에서 나온 값이고, 15.47%포인트 차이가 난다. 어느 한쪽만 믿지 않고 함께 적는다. 실제 수율이 어느 값에 가까운지는 이 보고서 범위를 벗어난다. 예측은 실험 증명이 아니다.

모델 입력 반응 SMILES는 두 모델이 약간 다르다. Yield-BERT 입력은 촉매·리간드를 따로 분리한 형태이고, DRFP 입력은 촉매·리간드를 포함한 형태다. 원문은 `experiment/vortioxetine/yield_results.json`에 있다.

### 4.2 셀레콕시브

이 표적의 유일한 단계는 학습 반응군이 아니다. 반응물에 아릴 할라이드가 없고, 아릴-N 결합이 새로 생기지 않으며, 할로겐도 소비되지 않는다. 그래서 Yield-BERT와 DRFP 모두 실행하지 않았고 `applicable_as_yield_prediction=false`다. `yield_results.json`에는 모델 출력 칸이 비어 있다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다는 것이 사유다.

### 4.3 조건 변화에 따른 예측 이동

보르티옥세틴 2단계에서 ASKCOS는 여러 조건 후보를 내놓았다. 가령 2순위(촉매 형태가 다르고 온도 65.1 °C), 3순위(염기 포함, 47.3 °C), 4순위(염기·리간드 조합, 49.5 °C) 등이다. 그러나 이 보고서는 조건 변화에 따른 산출율 예측의 변화를 수치로 비교하지 않았다. 조건은 ASKCOS 1순위를 기준으로 삼았고, 다른 순위를 넣어 Yield-BERT·DRFP를 다시 돌리지 않았기 때문이다. 조건 변화와 산출율 이동을 함께 말하려면 추가 실행이 필요하다. 현 시점에서는 1순위 조건에서의 두 모델 값만 보고할 수 있다.

## 5. 모델의 성능과 한계

이 절은 검증 수치와 함께, 실패한 것을 같이 적는다. 실패를 뺀 보고서는 틀린 보고서다.

### 5.1 산출율 모델 검증

검증은 Dreher & Doyle Buchwald-Hartwig HTE 데이터에서 학습 구간 뒤쪽 1188개 행(2767~3954행)으로 수행했다. 학습 스크립트 규칙에 따라 학습 구간은 쓰지 않았다.

**Yield-BERT**
- 체크포인트: buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10
- n=1188
- R2: 0.8606
- RMSE: 10.295
- MAE: 6.522
- 평균 실측 33.96, 평균 예측 35.64
- 논문 보고 R2는 0.9485

우리 재구현 R2는 0.8606으로, 체크포인트에 함께 저장된 eval_results.txt의 0.9485보다 낮다. 이 차이를 없애지 못했다. 토크나이저, 가중치 적재, 패딩, 데이터 파일, 라벨 환원, 활성함수, 분할 경계 등 여러 가능성을 검토했으나 차이를 설명하지 못했다. 남은 가설은 원래 추론 경로가 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이고, 이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러오므로, 그 조합에서만 생기는 차이가 남아 있을 수 있다는 것이다. 확인하지 못했다.

그래서 이 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다.

**DRFP**
- 모델: buchwald-hartwig-xgb-model.json
- 인코더: DRFP 2048bit, radius=3, rings=True
- n=1188
- R2: 0.9852
- RMSE: 3.356
- MAE: 2.277
- 평균 실측 33.96, 평균 예측 34.84

DRFP는 같은 평가 구간에서 논문 수준을 재현했다. 두 모델은 출력 단위도 다르다. Yield-BERT는 z 값을 내어 percent = raw_output * std + mean으로 환원하고, DRFP는 직접 %를 낸다. 환원 상수는 학습 데이터와 같은 시트·분할에서 구한 평균 32.71, 표준편차 27.16이다. 원본 엑셀은 `Dreher_and_Doyle_input_data.xlsx`이고, 훈련 스크립트 출처는 `rxn_yields/training_scripts/launch_buchwald_hartwig_training.py`다.

### 5.2 MOPAC 검증

MOPAC 설치 검증은 아세트산(CC(=O)O)으로 했다. PM6 pKa 계산에서 O-H 수소의 pKa가 4.906으로 나왔고, 기대값 4.96과 오차 0.054로 허용 범위 0.15 안에 들었다. 통과다. 즉 이 환경의 MOPAC은 O-H pKa를 기대값에 가깝게 낸다.

한계: pKa는 O-H 수소에만 적용된다. 보르티옥세틴과 셀레콕시브를 포함한 이 보고서의 표적들은 산소에 붙은 수소가 없어서 MOPAC이 pKa를 계산하지 않았다. 'JOB ENDED NORMALLY'가 찍혀도 계산된 pKa는 없다. N-H나 다른 염기 자리의 양성자화에는 이 pKa 값을 쓰지 않는다.

### 5.3 AiZynthFinder의 한계

- 정책 확률은 템플릿 우선순위 점수다. 수율도 실험 성공 확률도 아니다.
- in_stock은 ZINC 목록 기준이다. 실시간 재고가 아니다.
- 템플릿 분류가 0.0 Unrecognized로 나온다. 이 값은 화학적 해석이 끝났다는 뜻이 아니라, 분류기가 이 반응을 기존 클래스로 넣지 못했다는 뜻이다.
- 보르티옥세틴 2단계 반응물은 in_stock=false다. 선택하면 이 출발물질을 별도로 조달해야 한다.
- 셀레콕시브는 아릴 할라이드가 없어 산출율 모델 적용 밖이다. 경로 탐색 자체는 되었지만 조건·산출율 비교는 할 수 없다.

### 5.4 ASKCOS와 Parrot의 한계

- ASKCOS v2는 단계마다 큰 가중치를 올리므로 메모리가 부족하면 가중치 복원이 끊길 수 있다. 이 환경에서는 서비스로 호출했고, v2로 응답했다. v1 응답과 섞여 있지 않다.
- Parrot 공개 USPTO 설정은 온도를 예측하지 않는다. 그래서 Parrot 결과에서 온도를 적지 않는다.
- ASKCOS의 score와 Parrot의 scores는 정의가 다르다. 두 점수를 견주지 않는다. 실제로 같은 반응에서 두 모델이 서로 다른 촉매·용매·시약을 추천할 수 있고, 이 보고서는 그런 차이를 그대로 적는다.

### 5.5 SynthEx의 한계

- 전략 단계는 통과하지만 RouteBuilder에서 자주 막힌다. 실패 사유는 원자 매핑 불일치, 방향족 결합 편집 시도 등이다.
- LLM이 경로를 설계하므로 같은 설정으로 반복해도 회차마다 결과가 다르다. 보르티옥세틴 4회 중 2회에서 경로를 내놓았고, 셀레콕시브는 0회였다.
- SynthEx가 내놓은 경로라도 표적 SMILES에 실제로 없는 고리를 다루는 경우가 있었다. 이 보고서는 그런 경로를 "검사를 통과했으나 화학적으로 성립하지 않는 경로"로 적는다.
- `synthex_summary.json`의 `status`가 `partial`이면 끝까지 가지 못한 것이다. 이 보고서에서는 SynthEx의 전략을 인용하되, 그것을 SynthEx가 설계한 '경로'로 적지 않는다.

## 6. 추가 분석

### 6.1 MOPAC 양자계산

MOPAC은 PM6 반경험적 방법으로 기하구조와 전자물성을 추정했다. 용매는 COSMO, 유전율 EPS=78.4(물)로 두었다. 모든 계산은 정상 종료했고, 전하 계산은 이 표적들에서 이온을 찾지 못했다.

**보르티옥세틴**
- 표적 분자: 생성열 28.50 kcal/mol, HOMO -8.67 eV, LUMO -0.351 eV, HOMO-LUMO 갭 8.32 eV, 쌍극자 모멘트 4.891 D, 분자량 298.45, COSMO 면적 321.08 Å², 부피 372.95 Å³. pKa는 해당 수소 없어 계산 안 됨.
- 1단계 반응물 Sc1ccccc1Br: 생성열 22.72, HOMO -9.22, 갭 8.70, 쌍극자 2.30, 분자량 189.07.
- 1단계 반응물 Cc1ccc(I)c(C)c1: 생성열 14.90, HOMO -9.36, 갭 8.46, 쌍극자 2.79, 분자량 232.06.
- 1단계 생성물 Cc1ccc(Sc2ccccc2Br)c(C)c1: 생성열 31.36, HOMO -8.93, 갭 8.35, 쌍극자 4.85, 분자량 293.22.
- 2단계 반응물 C1CNCCN1: 생성열 -5.62, HOMO -9.10, 갭 11.91, 쌍극자 0.884, 분자량 86.14.
- 2단계 반응물 Cc1ccc(Sc2ccccc2Br)c(C)c1: 위와 동일.
- 2단계 생성물: 생성열 31.24, HOMO -8.63, 갭 8.32, 쌍극자 4.67, 분자량 298.45.

**셀레콕시브**
- 표적 분자: 생성열 -172.94 kcal/mol, HOMO -9.55, LUMO -1.32, 갭 8.23, 쌍극자 9.898, 분자량 381.37, COSMO 면적 361.08, 부피 406.06. pKa 계산 안 됨.
- 1단계 반응물 NNc1ccc(S(N)(=O)=O)cc1: 생성열 -61.03, HOMO -8.84, 갭 8.30, 쌍극자 8.846, 분자량 187.22.
- 1단계 반응물 Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1: 생성열 -222.21, HOMO -9.93, 갭 8.93, 쌍극자 9.963, 분자량 230.19.
- 1단계 생성물: 생성열 -172.88, HOMO -9.54, 갭 8.20, 쌍극자 7.606, 분자량 381.37.

계산값은 PM6 반경험 계산의 추정치이며 실험값이 아니다. 표적 분자와 1단계 생성물의 분자량이 같다는 점(셀레콕시브 381.37, 보르티옥세틴 298.45)은 구조상 당연하다. 이 보고서에서 MOPAC 값은 물성 추정 참고자료로만 쓴다.

MOPAC 원자료 `.out` 파일은 `experiment/<표적키>/mopac/` 안에 있다. 검증 결과는 `experiment/mopac_validation/mopac_validation.json`이다.

### 6.2 EPI Suite 물성

EPI Suite 결과는 이 저장소에 파일이 없다. `experiment/<표적키>/episuite.json`이 존재하지 않는다. 이 단계는 사람이 웹(episuite.dev)에서 CAS나 이름으로 녹는점·끓는점을 채워야 하는 단계인데, 채워지지 않았다. 그래서 이 절은 물성 예측을 싣지 않는다. 예측 결과 부족이므로 이 단계에서 보고서 작성을 멈춘다.

### 6.3 하네스 비교

같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)을 두고 하네스만 바꿔 보고서를 시도했을 때의 결과다. 결과는 `experiment/harness_compare/harness_comparison.json`에 있다.

- opencode: 종료코드 1, 0.7초, 실패, 보고서 미생산.
- pi: 종료코드 0, 5.1초, 성공, 그러나 보고서 미생산.

두 하네스 모두 이 보고서에서 참고하는 최종 파일을 남기지 못했다. feynman은 공개된 설치처와 문서를 확인하지 못해 비교에 넣지 못했다. 교수님 공지의 "opencode, pi, feynman 등"은 예시 목록이다.

이 보고서의 하네스 비교 항목에 넣는 수치는 위와 같다. 하네스가 달라져도 같은 숙련 작업이 다른 결과를 낼 수 있다는 사실만 적고, 어느 하네스가 더 낫다는 판단은 하지 않는다.

## 7. 재현 방법

이 보고서의 수치는 이미 실행된 결과를 읽은 것이다. 스크립트를 새로 돌리지 않았다. 재현 순서는 아래에 옮긴다.

### 7.1 환경

파이썬 환경이 두 개 필요하다.

경로 탐색용(s1_route.py):
```
conda create -y -n organic-route -c conda-forge python=3.12
conda run -n organic-route pip install aizynthfinder
```

분석·보고서용(나머지 전부):
```
conda create -y -n organic -c conda-forge python=3.11
conda run -n organic pip install torch --index-url https://download.pytorch.org/whl/cpu
conda run -n organic pip install -r requirements.txt
```

MOPAC:
```
conda create -y -n mopac -c conda-forge mopac
```

윈도우 주의점:
- s1_route.py는 onnxruntime을 aizynthfinder보다 먼저 import한다. 순서가 바뀌면 종료코드 139로 죽는다.
- conda가 environments.txt를 cp949로 읽다가 한글 경로에서 깨질 수 있으므로 환경을 만들기 전에 PYTHONUTF8=1을 준다.
- AiZynthFinder 공개 데이터 다운로드가 조용히 끊겨 uspto_model.onnx가 91,518,243 바이트가 아니면 확인한다.

### 7.2 모델 자산

```
python -m aizynthfinder.tools.download_public_data <받을 폴더>
sh scripts/download_trained_models.sh
python preprocess_script/download_data.py
```

Yield-BERT와 DRFP 가중치는 각 저장소를 clone하면 함께 들어 있다.

### 7.3 실행 순서

```
python skill/synthesis-report/scripts/s1_route.py vortioxetine --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py vortioxetine
python skill/synthesis-report/scripts/s3_yield.py vortioxetine
python skill/synthesis-report/scripts/s4_depict.py vortioxetine
python skill/synthesis-report/scripts/s5_mopac.py vortioxetine
python skill/synthesis-report/scripts/s7_synthex.py vortioxetine --no-completion
```

celecoxib도 같은 순서로 돌린다. s6_episuite.py는 사람이 웹에서 값을 채워 두 번에 나눠 돌린다. s8_harness.py는 하네스 비교용이며 보고서 작성 중에는 부르지 않는다.

### 7.4 검증 먼저

재구현이 원래 모델과 같은 값을 내는지 먼저 확인한 뒤에 표적 분자에 썼다.

```
python skill/synthesis-report/scripts/validate_yield_models.py --n 5000
python skill/synthesis-report/scripts/s5_mopac.py --validate
```

결과는 `experiment/yield_validation/`와 `experiment/mopac_validation/`에 있다.

### 7.5 설정

`config.json`이 이 저장소에서 고쳐야 하는 유일한 파일이다. 각 항목은 환경변수 ORGANIC_<KEY>로도 덮어쓸 수 있다. 비밀키는 적지 않는다. MOPAC 실행 파일, rxn_yields 저장소, Yield-BERT 체크포인트, DRFP 모델, 원본 엑셀, Parrot 저장소, context_recommender 저장소, synthex 저장소, ASKCOS 서비스 주소 등이 설정되어 있다. 이 보고서의 수치는 이 설정에서 이미 실행된 결과를 읽은 것이다.

### 7.6 패치

공개판을 이 환경에서 돌리기 위해 고친 곳은 `skill/synthesis-report/patches/`에 있다. 각 패치는 되돌릴 수 있고, 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다. 모델의 예측 논리는 고치지 않았다. 이 보고서도 그 사실을 밝힌다.

## 근거 파일 목록

이 보고서가 인용한 파일은 다음과 같다.

- `experiment/summary.json` (두 표적 요약)
- `experiment/vortioxetine/route_reactions.json`, `route_alternatives.json`, `aizynth_routes.json`, `aizynth_stats.json`
- `experiment/celecoxib/route_reactions.json`, `route_alternatives.json`, `aizynth_routes.json`, `aizynth_stats.json`
- `experiment/vortioxetine/conditions.json`, `yield_results.json`, `mopac_results.json`, `figures/captions.json`, `synthex_summary.json`, `synthex_summary_1.json`, `synthex_summary_2.json`, `synthex_summary_3.json`
- `experiment/celecoxib/conditions.json`, `yield_results.json`, `mopac_results.json`, `figures/captions.json`, `synthex_summary.json`, `synthex_summary_1.json`, `synthex_summary_2.json`, `synthex_summary_3.json`
- `experiment/yield_validation/yield_validation.json`
- `experiment/mopac_validation/mopac_validation.json`
- `experiment/harness_compare/harness_comparison.json`

## 확인

보고서 파일 경로: `report/report.md`
이 보고서는 위 파일들만 읽어 썼고, 실험 결과 파일 외의 수치는 넣지 않았다. 핵심 수치로 보르티옥세틴 경로 2단계, 1단계 정책 확률 0.9335, 2단계 0.0932, 2단계 Yield-BERT 60.58%, DRFP 76.05%, 셀레콕시브 1단계 정책 확률 0.8285 및 수율 적용 밖, Yield-BERT 검증 R2 0.8606(논문 0.9485 대비 낮음), DRFP 검증 R2 0.9852, 아세트산 pKa 4.906(관측) vs 4.96(기대) 통과, SynthEx는 두 표적 모두 partial 및 경로 0건을 적었다.
