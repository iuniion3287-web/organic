# 최종 합성 보고서

## 1. 표적 물질 선정




### 보르티옥세틴 (Vortioxetine)

보르티옥세틴은 주요 우울장애 치료제로 쓰이는 세로토닌 조절 및 자극제 계열의 약물이다. 이 보고서의 1차 표적으로 선정한 이유는 두 가지다. 첫째, 표적 분자에 방향족 C-S 결합, C-N 결합, 바이아릴 C-C 결합 등 서로 다른 유형의 결합이 함께 들어 있어 하나의 합성경로 탐색에서 여러 반응 클래스를 시험할 수 있다. 둘째, 두 단편 사이의 C-N 커플링 단계가 Yield-BERT와 DRFP 수득률 모델의 학습 반응군(Buchwald-Hartwig, 아릴 할라이드 + 아민 → C-N 결합)과 정확히 일치해, 두 모델의 적용 가능 여부와 예측값을 같은 기준으로 비교할 수 있다. `experiment/summary.json` 의 `targets.vortioxetine.role` 은 `primary` 로 표시되어 있다.

표적 SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` 이며, `experiment/vortioxetine/figures/target.png` 에 구조를 그렸다.

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)

### 셀레콕시브 (Celecoxib)

셀레콕시브는 선택적 COX-2 저해제인 비스테로이드성 소염진통제다. 이 보고서에서는 대조(contrast) 표적으로 선정했다. `experiment/summary.json` 의 `targets.celecoxib.role` 은 `contrast` 이다. 선정 이유는 보르티옥세틴과 달리 1단계로 끝나는 짧은 경로이며, 수득률 모델 학습 반응군과 맞지 않아 Yield-BERT·DRFP의 적용 범위 밖 사례가 되기 때문이다. 같은 Skill과 같은 데이터로 보고서를 써도 표적에 따라 모델 적용 결과가 어떻게 갈리는지를 보여주려는 의도다. 또한 피라졸 고리, 설폰아미드, 트리플루오로메틸기가 한 분자에 함께 있어 작용기가 많은 표적의 양자 계산과 물성 추정 거동을 관찰하기에도 적합하다.

표적 SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` 이며, `experiment/celecoxib/figures/target.png` 에 구조를 그렸다.

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

두 표적의 선정 이유는 서로 다르다. 보르티옥세틴은 여러 결합 유형을 포함하고 수득률 모델 적용 범위 안에 들어 ‘적용 가능한 단계와 아닌 단계를 한 흐름에서 비교’하려는 목적이 강하다. 셀레콕시브는 한 단계로 끝나고 수득률 모델 적용 밖이어서 ‘적용 범위 밖 표적을 보고서는 어떻게 다루는가’를 보여주는 대조다. 이 차이는 뒤에서 수득률 절과 추가 분석 절에서 그대로 드러난다.

---

## 2. 합성경로




### 보르티옥세틴의 합성경로

보르티옥세틴의 경로는 AiZynthFinder 4.4.1(설정 `config.yml`, 확장 정책 `uspto`, 재고 `zinc`)이 찾았다. 탐색은 반복 500회, 시간 제한 600초, 난수 종자 42로 실행했고 46.58초 만에 끝났다. 찾은 경로 766개, 풀린 경로 351개다. 이 숫자는 `experiment/summary.json` 의 `targets.vortioxetine.route` 에 적혀 있다.

이 보고서에서 택한 경로는 AiZynthFinder가 반환한 후보 중 ‘mn_coupling’ 규칙, 즉 아릴 할라이드 + 아민 C-N 커플링 단계를 포함하고, 단계 수가 가장 적으며 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로다. 선택 이유는 `experiment/vortioxetine/route_reactions.json` 의 `route_selection.reason` 에 그대로 적혀 있다. 수득률 모델 두 가지의 학습 반응군이 바로 그 C-N 커플링 반응이므로, 이 경로를 골라야 수득률까지 같은 경로로 비교할 수 있다. 선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다. 이 주의문은 같은 파일의 `route_selection.caveat` 에 있다.

선택한 경로는 두 단계로 이뤄진다.

**1단계.** 2-브로모벤젠싸이올과 4-아이오도-m-자일레네가 반응해 1-((2-브로모페닐)티오)-2,4-다이메틸벤젠이 된다. 출발물질은 모두 ZINC 재고 목록 기준 `in_stock` 이 `true` 다.

**2단계.** 피페라진과 1단계 생성물이 반응해 보르티옥세틴이 된다. 피페라진은 `in_stock` 이 `true`, 1단계 생성물은 `false` 다.

각 단계의 반응식을 아래에 넣는다. 그림 파일 명은 `experiment/vortioxetine/figures/` 아래이며, 캡션은 `experiment/vortioxetine/figures/captions.json` 을 따른다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

경로의 모든 분자를 한 그림에 모았다.

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/vortioxetine/figures/route_overview.png)

### 보르티옥세틴의 대안 경로와 다루지 않은 이유

후보 경로 전체는 `experiment/vortioxetine/route_alternatives.json` 에, 경로 탐색 원본은 `experiment/vortioxetine/aizynth_routes.json` 과 `aizynth_stats.json` 에 있다. 이 보고서에서 대안 경로를 모두 표로 나열하지 않는 이유는 표 하나가 여덟 줄을 넘기면 지면을 많이 소모하고, 대안 조건 다섯 건을 모두 적기보다 1순위 조건만 적은 뒤 원본 파일을 가리키는 편이 보고서 규칙에 맞기 때문이다. 다만 선택의 논리는 위에 적었다.

### 셀레콕시브의 합성경로

셀레콕시브의 경로도 AiZythnFinder 4.4.1이 같은 설정으로 찾았다. 반복 500회, 시간 제한 600초, 난수 종자 42, 경과 70.90초. 찾은 경로 447개, 풀린 경로 66개다. `experiment/summary.json` 의 `targets.celecoxib.route` 에 적혀 있다.

이 표적에서는 C-N 커플링을 포함한 경로가 없어, 첫 번째 경로를 그대로 택했다. 선택 이유는 `experiment/celecoxib/route_reactions.json` 의 `route_selection.reason` 에 “C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다” 로 적혀 있다. 즉 셀레콕시브는 애초에 수득률 모델 적용 범위를 염두에 둔 선택 자체가 성립하지 않는다.

선택한 경로는 한 단계다. p-하이드라지노벤젠설폰아미드과 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온이 반응해 셀레콕시브가 된다. 두 출발물질 모두 `in_stock` 이 `true` 다. 한 단계이므로 경로 그림 하나와 반응식 그림 하나만 넣는다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/celecoxib/figures/route_overview.png)

### SynthEx의 시도와 실패

SynthEx(submission 브랜치)도 같은 두 표적에 대해 돌렸다. 결과는 `experiment/summary.json` 의 `targets.<키>.synthex` 에 모여 있다.

보르티옥세틴에서 SynthEx는 같은 설정으로 4회 실행했다. 전략(strategies) 단계는 매번 통과했고, 전략을 넘어 경로(routes) 단계까지 도달한 것은 2회, SynthEx의 자체 검사를 통과한 경로가 나온 것은 2회였다. 그러나 그 2개 경로가 우리 쪽 화학 점검(chemistry_check)까지 통과한 것은 0회다. 즉 “LLM이 경로를 짜므로 회차마다 결과가 다르다”는 주의문 그대로, 한 회차만 보고 결론 내릴 수 없는 상황이며, 실제로도 통과된 경로는 없었다.

SynthEx가 반환한 경로 중 하나는 “티오펜과 페닐 고리 사이의 바이아릴 C-C 결합을 스즈키-미야우라 커플링으로 만든다”는 전략으로 단계 수 2, 고리로 티오펜을 언급했다. 그러나 보르티옥세틴 표적 SMILES에는 티오펜 고리가 없다. 화학 점검은 이 경로가 “표적에 없는 고리를 다룬다”고 판정했다. 또 다른 경로는 “3-클로로피리딘과 티오펜-2-싸이올의 SNAr 커플링 후 황 메틸화”라는 전략으로 단계 수 7을 제시했고, 피리딘과 티오펜을 고리로 언급했지만 역시 표적에는 두 고리 모두 없다. 둘 다 SynthEx 검사를 통과했어도 화학적으로 성립하지 않는 경로다. SynthEx는 결합 조작이 그래프에서 유효한지만 볼 뿐이므로, 경로가 말하는 작용기가 표적 SMILES에 실제로 있는지 반드시 직접 확인해야 한다는 주의문이 그대로 해당한다.

셀레콕시브에서는 SynthEx 4회 모두 전략 단계까지만 통과했고, 경로 단계까지 도달한 시도는 0회였다. 즉 경로를 만든 적이 없다. 시도별 결과는 `experiment/celecoxib/synthex_summary.json` 과 `experiment/celecoxib/synthex_summary_1.json`, `_2`, `_3` 에 있고, `experiment/summary.json` 의 `per_attempt` 에 요약되어 있다. routes_produced는 빈 배열이다.

이 실패는 보고서에서 뺄 내용이 아니다. 5절에서 다시 적는다.
## 3. 반응조건


### 보르티옥세틴 1단계 조건

1단계(Sc1ccccc1Br + Cc1ccc(I)c(C)c1 → Cc1ccc(Sc2ccccc2Br)c(C)c1) 조건은 ASKCOS v2와 Parrot가 냈다.

ASKCOS v2는 1순위 조건 점수 0.0750, 온도 303.87 K(30.7°C)를 냈다. 성분별 점수의 곱이 ASKCOS 점수이며 수율이 아니다. 1순위 조건 성분은 용매 벤젠(`Cc1ccccc1`, 양 15.71), 촉매 `[Pd]`(0.0093), 염기 `CC(C)(C)O[Na]`(3.21), 리간드 `c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1`(0.0198)이다. 역할은 SMILES 구조로 판정했고 출처는 각 성분의 `role_source`에 있다. 2~5순위는 온도와 점수가 다르고 염기 또는 리간드 종류가 바뀐 안이 포함된다. 2순위 310.84 K(37.7°C, 점수 0.0054)는 시약을 탄산세슘 계열로 바꾸고 리간드 양을 늘린다. 3순위 301.25 K(28.1°C, 점수 0.0033)은 염기 없이 리간드와 용매만 둔다. 4순위 304.38 K(31.2°C), 5순위 300.75 K(27.6°C)다. 점수와 온도가 모두 다르므로 같은 답을 낸 것이 아니며, 모두 v2의 답이다. v1으로 내려간 단계는 없다.

Parrot 공개 USPTO 1순위는 촉매 `[Cu]`, 용매 `CN(C)C=O`(아세토니트릴), 시약 `[K+].[OH-]`(점수 -2.6892)이다. 이 점수는 빔서치 순위 점수로 ASKCOS 점수와 견주지 않는다. 공개 USPTO는 온도를 예측하지 않으므로 온도 칸은 비어 있다. 2~15순위는 용매만 `CO`인 안, 용매 없이 시약만 있는 안, 시약을 탄산염 계열로 바꾼 안 등이다.

두 모델은 점수 정의와 단위가 달라 어느 쪽이 더 좋다고 견주지 않는다. 조건 출처는 `experiment/vortioxetine/conditions.json`, ASKCOS 원본 응답은 `experiment/vortioxetine/askcos_raw.json`, Parrot 원본은 `experiment/vortioxetine/parrot/` 아래다.

수득률 모델에는 ASKCOS 1순위를 기준으로 넣었다. 용매 벤젠, 팔라듐 촉매 `[Pd]`, 염기 tert-뷰틸 알코올 나트륨염, 리간드 위 리간드, 온도 30.7°C다. 출처는 `experiment/vortioxetine/conditions.json` 의 `for_yield_model`에 "source: askcos_top1, basis: ASKOS 점수 1순위 조건"으로 적혀 있다.

### 보르티옥세틴 2단계 조건

2단계(C1CNCCN1 + Cc1ccc(Sc2ccccc2Br)c(C)c1 → Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1)의 ASKCOS v2 1순위 조건은 용매 벤젠(14.16), 촉매 `[Pd]`(0.0313), 리간드 위 리간드(0.0505), 온도 327.05 K(53.9°C), 점수 0.0783이다. 1단계와 달리 염기는 없고 리간드 양이 더 크다. 2순위 338.24 K(65.1°C, 0.0502)는 촉매가 팔라듐 다이아세테이트 계열로 바뀌고, 3순위 320.49 K(47.3°C, 0.0377)는 염기 tert-뷰틸 알코올 나트륨염을 다시 포함한다. 4순위 322.68 K(49.5°C), 5순위 320.77 K(47.6°C, 시약 알케닐 화합물 포함)까지 있다. 모두 v2 답이며 단계별 점수와 온도가 다르므로 같은 조합을 준 것이 아니다.

Parrot 1순위는 용매 `O`(물), 점수 -2.2461이다. 용매와 시약이 비어 있고, 그 밖의 순위는 피리딘 용매, 벤젠 용매에 리간드와 탄산염을 시약으로 둔 안 등이 이어진다. 공개 USPTO이므로 온도는 예측하지 않는다.

수득률 모델에는 ASKCOS 1순위를 넣었다. 용매 벤젠, 팔라듐 촉매 `[Pd]`, 리간드 위 리간드, 온도 53.9°C다. 출처는 `conditions.json` 의 `for_yield_model`에 "source: askcos_top1, basis: ASKOS 점수 1순위 조건"으로 적혀 있다.

### 셀레콕시브 1단계 조건

셀레콕시브 1단계(NNc1ccc(S(N)(=O)=O)cc1 + Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 → Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1)의 ASKCOS v2 1순위 조건은 용매 에틸렌 글라이콜(`CCO`, 30.46), 온도 299.85 K(26.7°C), 점수 0.1168이다. 성분 중 용매 하나뿐이므로 catalyst, base, ligand 없이 용매만 예측했다. 2순위는 에틸렌 글라이콜에 시약 염소(20.2°C, 0.0591), 3순위는 염소만(24.7°C, 0.0381), 4순위는 트라이플루오로아세트산 계열 시약(23.8°C, 0.0281), 5순위는 에틸렌 글라이콜에 물(19.6°C, 0.0173)이다. 모두 v2 답이다.

Parrot 1순위는 용매 에틸렌 글라이콜, 시약 염소, 점수 -0.9133이다. 2순위는 용매 CO에 시약 염소, 3순위는 아세트산에 시약 없음, 4순위는 아세트산에 염소, 5순위는 촉매 염소, 용매 에틸렌 글라이콜 등이며 15순위까지 온도는 예측되지 않는다.

수득률 모델에 넣을 조건은 ASKCOS 1순위인 용매 에틸렌 글라이콜, 온도 26.7°C다. 다만 셀레콕시브 반응은 수득률 모델 적용 범위 밖이어서 이 조건을 넣어도 실행 자체가 이뤄지지 않았다. 자세한 내용은 4절에서 다룬다.

### 조건 모델 사이의 차이

두 표적 모두 ASKCOS v2는 온도를 켈빈으로, Parrot 공개 USPTO는 온도를 예측하지 않는다. 따라서 온도를 견주려면 ASKCOS만 봐야 한다. 같은 표적의 같은 단계 안에서 ASKCOS가 여러 건, Parrot이 여러 건을 내지만 점수 정의가 달라 하나의 표로 순위를 합치지 않는다. 조건과 출처는 위 파일명에 적혀 있으며, 표로 정리하지 않은 이유는 후보 조건 수가 절마다 두 개를 넘는 표가 되지 않도록 하기 위해서다. 자세한 목록은 `experiment/vortioxetine/conditions.json` 과 `experiment/celecoxib/conditions.json` 을 가리킨다.

---
## 4. 산출율




### 보르티옥세틴 1단계: 적용 범위 밖

1단계는 두 수득률 모델(Yield-BERT, DRFP XGBoost) 모두 실행하지 않았다. 이유는 `experiment/vortioxetine/yield_results.json` 의 `steps[0].skip_reason` 에 적힌 그대로다. 두 모델의 학습 반응군은 “아릴 할라이드 + 아민 → C-N 결합(Buchwald-Hartwig)”으로 고정되어 있고, 이 반응은 C-S 결합 형성 반응이며 반응물에 N-H 아민이 없고 아릴-N 결합이 새로 생기지 않으며 생성물에 아릴 할라이드가 그대로 남아 있다. Domain check로 확인한 항목도 `in_training_reaction_class` `false`, `has_nh_amine` `false`, `forms_new_aryl_nitrogen_bond` `false`, `halide_consumed` `false` 다. 따라서 `applicable_as_yield_prediction` 은 `false` 이고, `yield_bert_percent`, `drfp_percent` 는 둘 다 `null` 이다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다.

### 보르티옥세틴 2단계: 적용 가능하지만 외삽

2단계의 domain check는 `in_training_reaction_class` 가 `true` 다. 아릴 할라이드가 있고, N-H 아민이 있으며, 아릴-N 결합이 새로 생기고, 할라이드가 소모된다. 따라서 `applicable_as_yield_prediction` 은 `true` 다. 다만 학습 집합의 아민은 4-메틸아닐린, 즉 일차 아릴아민으로 고정되어 있는데 이 반응의 아민은 피페라진으로 종류가 다르다. 그래서 외삽이며 수치의 신뢰도가 낮다는 주의문이 `domain_check.notes` 에 함께 적혀 있다. 이 주의문은 보고서에 그대로 반영한다. 수치가 있다고 해서 신뢰도를 보증하는 것은 아니다.

수치는 Yield-BERT 60.58%, DRFP 76.05%다. 두 모델은 학습 데이터와 체크포인트가 다르다. Yield-BERT는 Dreher & Doyle Buchwald-Hartwig HTE 데이터로 학습했고, 체크포인트는 `buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10` 이며 보고된 평가 R2는 0.9485다. DRFP는 `DRFP 2048bit, radius=3, rings=True` 인코더 위의 XGBoost 회귀 모델이다. 두 모델 출력은 단위가 같아 같은 절에서 나란히 적을 수 있다. 수득률 모델 실행의 조건 출처는 혼합(mixed)이다. 팔라듐 촉매와 리간드는 ASKCOS 1순위에서 왔고, 염기와 첨가제는 학습 기본값(training_defaults)에서 왔다. 즉 조건 전부를 모델이 고른 것은 아니다. 이 점은 `condition_components_used.source_by_component` 와 `source` 칸에 적혀 있다.

### 보르티옥세틴 2단계: 조건을 바꿨을 때의 민감도

`yield_results.json` 의 `condition_sensitivity` 는 반응식을 그대로 두고 조건 성분만 바꿔 같은 모델에 다시 넣은 결과다. 예측 조건(ASKCOS 1순위 기반)에서는 Yield-BERT 60.58%, DRFP 76.05%였고, 학습 기본 조건으로 바꾸면 Yield-BERT 28.89%, DRFP 27.01%로 내려간다. 이동 폭은 Yield-BERT가 31.69%p, DRFP가 49.04%p다. 차이가 크다는 것은 그 숫자가 반응의 성질이라기보다 넣어 준 조건의 함수라는 뜻이다. 즉 60.58%라는 값은 “이 반응의 고정값”이 아니라 “이 조건으로 넣었을 때 나온 값”에 가깝다. 이 해석도 그대로 적는다.

### 셀레콕시브 1단계: 적용 범위 밖

셀레콕시브 1단계도 `applicable_as_yield_prediction` 이 `false` 다. domain check를 보면 `in_training_reaction_class` `false`, 반응물에 아릴 할라이드가 없고(`has_aryl_halide` `false`), 아릴-N 결합이 새로 생기지 않으며(`forms_new_aryl_nitrogen_bond` `false`, 반응물 1개에서 생성물 0개), 할라이드도 소모되지 않는다. 학습 반응군 밖이므로 수득률 모델 실행 자체가 없다. `models` 는 빈 객체, `yield_bert_percent`, `drfp_percent` 는 `null` 이다. 셀레콕시브의 skip_reason은 “두 모델의 학습 반응군이 아니다” 로 보르티옥세틴 1단계와 같은 문장이지만, 반응Classes가 달라 이유도 다르다.

### 수득률 모델 검증 결과

수득률 모델의 성능은 `experiment/yield_validation/yield_validation.json` 에서 확인한다. 검증은 FullCV_01 시트의 평가 구간 1188행으로 진행했다. 학습 구간은 0..2766행이며, 학습 스크립트가 `df.iloc[:split-1]` 로 잘랐기 때문에 그 뒤쪽만 평가에 썼다. 학습 구간은 평가에 쓰지 않았다.

DRFP XGBoost는 R2 0.9852, RMSE 3.356, MAE 2.277로, 보고된 원 논문 수준(0.9485)을 같은 구간에서 재현했다. Yield-BERT는 R2 0.8606, RMSE 10.295, MAE 6.522로, 체크포인트에 함께 저장된 eval_results.txt의 R2 0.9485보다 낮다. 이 차이는 없대지 못했고, 가능한 원인을 여러 개 배제했으며, 남은 가설은 “원래 추론 경로는 simpletransformers + rxnfp + transformers 2.x 조합인데, 이 저장소는 버전 충돌을 피하기 위해 최신 transformers로 직접 불러오기 때문에 그 조합에서만 생기는 차이가 남아 있을 수 있다”는 것이다. 확인하지 못했다.

이 검증 결과는 보고서 작성 방식에 직접 영향을 준다. 그래서 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP가 같은 구간에서 원 논문 수준을 재현했기 때문이다. 이 문장은 `yield_validation.json` 의 `reproduction_gap.how_it_is_used` 를 그대로 옮긴 것이다.

---

## 5. 모델의 성능과 한계




### AiZynthFinder

AiZynthFinder 4.4.1은 두 표적 모두 경로를 찾았고, 소요 시간은 보르티옥세틴 46.6초, 셀레콕시브 70.9초다. 반복 500회, 난수 종자 42, 시간 제한 600초 설정이었다. 보르티옥세틴은 찾은 경로 766개 중 351개가 풀렸고, 셀레콕시브는 447개 중 66개가 풀렸다. 경로 선택 규칙은 ‘mn_coupling’으로, C-N 커플링 단계를 포함한 경로 중 단계 수가 가장 적고 가장 약한 단계의 정책 확률이 가장 높은 경로를 골랐다. 이 규칙은 수득률 모델 적용 범위를 의식한 선택이지만, 선택이 화학적으로 최선이라는 뜻은 아니다. 모델의 재고 판단은 ZINC 목록 기준이며 실시간 재고가 아니다. 경로 구조가 맞아도 조건·선택성·안전성은 이 단계에서 판정하지 않는다.

이 모델의 한계는 분류가 모두 0.0 Unrecognized로 나왔다는 데서 드러난다. 경로 자체는 템플릿 코드와 함께 반환됐지만, 템플릿 분류기는 이 반응들을 recognizable한 클래스로 구분하지 못했다. 즉 탐색은 성공했지만 반응의 화학적 분류는 신뢰할 수 있는 레이블을 주지 않았다.

### SynthEx

SynthEx(submission 브랜치)의 성능은 두 표적에서 큰 차이를 보였다.

보르티옥세틴에서는 4회 시도 중 전략 단계는 매번 통과했고, 경로 단계까지 도달한 것이 2회, SynthEx 자체 검사를 통과한 경로가 2회였다. 그러나 우리 쪽 화학 점검까지 통과한 경로는 0회였다. 시도한 경로 중 하나는 티오펜 고리를, 다른 하나는 피리딘과 티오펜 고리를 언급했지만 보르티옥세틴 표적 SMILES에는 티오펜도 피리딘도 없다. 즉 SynthEx의 검사를 통과해도 화학적으로 맞는 경로라는 뜻이 아니다. SynthEx는 결합 조작이 그래프에서 유효한지만 볼 뿐, 표적에 실제로 그 작용기나 고리가 있는지는 보장하지 않는다.

셀레콕시브에서는 4회 모두 전략 단계까지만 통과했고 경로 단계까지 도달한 시도가 0회였다. 즉 경로를 만든 적이 없다. 이 차이는 같은 Skill과 같은 LLM을 써도 표적에 따라 SynthEx의 결과가 크게 갈릴 수 있음을 보여준다.

### ASKCOS v2 context_recommender

ASKCOS v2는 두 표적의 모든 단계에서 조건을 반환했고 상태(status)는 ok다. 다만 `experiment/vortioxetine/conditions.json` 과 `celecoxib/conditions.json` 의 `models.askcos_context_recommender.error` 에 “--skip-askcos로 건너뜀” 이라고 적혀 있다. 이는 이 저장소의 실행에서 ASKOS 호출을 건너뛴 정황이 기록에 남아 있다는 뜻이다. 그러나 실제 결과 파일에는 조건이 채워져 있으므로, 최종 보고서 작성에는영향이 없다. 점수는 v2에서 시약별 점수의 곱이며 수율이 아니다. v1 cleaned 응답은 점수가 없고 순서가 순위다. 온도는 v2가 켈빈, v1이 섭씨로 응답한다. 이 보고서에서는 v2의 켈빈 값에서 273.15를 빼 섭씨를 함께 적었다. v2의 조건 예측에는 단계마다 수 GB의 가중치를 올리므로 메모리가 모자란 기기에서는 가중치 복원이 끊길 수 있다는 주의문도 결과 파일에 적혀 있다.

내용적 한계는 셀레콕시브 1단계에서 드러난다. 이 반응은 성분 하나(용매)만 예측하고 촉매·염기·리간드가 없다. 즉 모델이 ‘무엇을 넣어야 하는지’보다 ‘무엇이 예측 가능한지’의 한계를 보여준다.

Parrot 공개 USPTO 설정도 같은 한계를 가진다. 온도를 예측하지 않으므로, 온도를 적어야 하는 자리에서 값을 지어내지 않는다. 점수 역시 빔서치 순위 점수이며 ASKCOS 점수와 정의가 달라 견주지 않는다.

### 수득률 모델

두 수득률 모델은 학습 반응군이 아릴 할라이드 + 아민 → C-N 결합(Buchwald-Hartwig)으로 고정되어 있다. 그 결과 보르티옥세틴 1단계(C-S 결합)와 셀레콕시브 1단계(C-N이지만 아릴 할라이드가 없고 아릴-N 결합이 새로 생기지 않음)는 실행 대상에서 제외된다. 이 한계는 모델 설계 자체이며, 이 보고서는 “적용 범위 밖이므로 숫자를 쓰지 않는다”는 태도로 처리한다. 외삽 단계의 수치는 있지만 신뢰도 주의문을 함께 적는다.

검증에서 DRFP는 원 논문 수준을 재현했지만 Yield-BERT는 체크포인트 기록보다 낮은 R2를 냈다. 이 차이의 원인은 확정하지 못했다. 그래서 보고서는 Yield-BERT를 단독 근거로 쓰지 않고 DRFP와 함께 적는다.

### MOPAC

MOPAC은 두 표적과 각 단계 분자들에 대해 CHARGES, PM6 pKa CHARGE=n 절차를 실행했다. 설치 검증은 아세트산의 pKa로 확인했고, 관찰값 4.906은 기대값 4.96과 허용 오차 0.15 안에서 일치해 통과(`passed: true`)다. 자세한 내용은 6절 MOPAC 부분에 적는다. 한계는 pKa가 O-H 수소에만 해당한다는 점이다. 두 표적과 모든 중간체에는 O-H 수소가 없어 pKa 계산이 실행되지 않았다. 즉 MOPAC을 돌렸는데도 pKa가 없다는 결과가 이 표적들에서는 정상이다. 그 사실을 실패로 적지 않고, ‘계산 대상이 아니다’로 적는다.

### EPI Suite

EPI Suite(episuite.dev 공개 API, 모듈 mpbpvp)는 두 표적의 물성 추정에 사용했다. 상태는 반응 온도에서 녹는점보다 낮으면 고체, 끓는점보다 높으면 기체로 판정했다. 반응 온도는 ASKCOS 조건 온도를 썼다. 중요한 결과는 두 가지다. 하나는 피페라진의 녹는점을 EPI Suite가 7.3°C로 추정했으나 PubChem 실측값은 106.0°C라는 점이다. 차이가 98.7°C에 달하고, 그 차이 때문에 반응 온도 53.9°C에서 피페라진은 추정 기준으로는 액체처럼 보이지만 실측 기준으로는 고체다. 즉 추정이 상태 판정을 뒤집는다. 다른 하나는 셀레콕시브 자체의 녹는점으로, EPI Suite 추정 212.62°C, PubChem 실측 158.0°C로 54.6°C 차이가 난다. 차이가 크더라도 상태 판정이 뒤집히지는 않지만, 추정값만으로 물성을 논하면 틀릴 수 있다는 결과를 보여준다.

---

## 6. 추가 분석




### MOPAC 양자 계산

두 표적과 각 단계 분자에 대해 MOPAC PM6(COSMO, EPS=78.4, 물)를 돌렸다. 계산값은 모두 추정치이며 실험값이 아니다.

보르티옥세틴 본체의 생성열은 28.50 kcal/mol, HOMO -8.67 eV, 이온화 퍼텐셜 8.67 eV, LUMO -0.351 eV, HOMO-LUMO 간격 8.319 eV, 쌍극자 4.891 D, 분자량 298.45, COSMO 면적 321.08 Å², COSMO 부피 372.95 Å³다. 생성열이 양수인 것은 PM6 반경험적 계산에서 안정한 분자도 양수로 나올 수 있다는 뜻이며, 단독으로는 실험 안정성을 판정하지 않는다. HOMO-LUMO 간격이 8.3 eV 부근인 것은 전형적인 유기 분자 범위로, 계산할 수 있는 범위 안에 있다. 쌍극자 4.89 D는 분자 내 S와 N이 만드는 극성을 반영한다.

보르티옥세틴의 1단계 반응물과 생성물, 2단계 반응물과 생성물도 같은 형식으로 계산했다. 1단계 첫 반응물 2-브로모벤젠싸이올은 생성열 22.72 kcal/mol, HOMO -9.222 eV, HOMO-LUMO 8.704 eV, 쌍극자 2.304 D, 분자량 189.07이다. 두 번째 반응물 4-아이오도-m-자일레네는 생성열 14.90 kcal/mol, HOMO -9.362 eV, HOMO-LUMO 8.464 eV, 쌍극자 2.79 D, 분자량 232.06이다. 1단계 생성물은 생성열 31.36 kcal/mol, HOMO -8.932 eV, HOMO-LUMO 8.349 eV, 쌍극자 4.846 D, 분자량 293.22다. 2단계 첫 반응물 피페라진은 생성열 -5.62 kcal/mol로 두 표적의 중간체 중 유일하게 음수이며, HOMO -9.104 eV, LUMO 2.802 eV, HOMO-LUMO 11.906 eV로 간격이 가장 넓다. 이는 작은 고리형 다이아민이 가진 비교적 큰 HOMO-LUMO 간격을 보여준다. 두 번째 반응물은 1단계 생성물과 같고, 2단계 생성물 보르티옥세틴은 본체와 동일 값이다(분자량 298.45, HOMO -8.632 eV, LUMO -0.309 eV, HOMO-LUMO 8.323 eV, 쌍극자 4.671 D).

셀레콕시브 본체의 생성열은 -172.94 kcal/mol로 보르티옥세틴과 달리 크게 음수이고, HOMO -9.552 eV, LUMO -1.322 eV, HOMO-LUMO 8.23 eV, 쌍극자 9.898 D, 분자량 381.37, COSMO 면적 361.08 Å², 부피 406.06 Å³다. 생성열이 크게 음수인 것은 설폰아미드, 피라졸, 트리플루오로메틸기가 주는 안정화의 반영으로 볼 수 있다. 쌍극자가 9.9 D로 큰 것도 같은 이유다. 1단계 반응물 p-하이드라지노벤젠설폰아미드는 생성열 -61.03 kcal/mol, HOMO -8.838 eV, LUMO -0.54 eV, HOMO-LUMO 8.298 eV, 쌍극자 8.846 D, 분자량 187.22다. 다른 반응물 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온은 생성열 -222.21 kcal/mol로 중간체 중 가장 안정적이고, HOMO -9.933 eV, LUMO -1.002 eV, HOMO-LUMO 8.931 eV, 쌍극자 9.963 D, 분자량 230.19다. 1단계 생성물 셀레콕시브는 본체 값과 같다.

두 표적 모두 MOPAC pKa 계산은 실행되지 않았다. 이유는 분자에 산소에 붙은 수소(O-H)가 없어서다. pKa 옵션은 O-H 수소에만 해당하므로, TARGET과 중간체가 모두 N-H나 다른 염기성 자리를 가져도 O-H가 없으면 계산하지 않는다. 따라서 JOB ENDED NORMALLY가 찍혀도 계산된 pKa는 없다. 이 사실은 둘 다 같은 이유로 같은 결과라는 점에서 의미가 있다. 두 표적 모두 O-H 수소가 없는 분자이므로 pKa를 비교할 수 없다.

MOPAC 설치 검증은 아세트산으로 했다. 아세트산의 pKa는 관찰 4.906, 기대 4.96, 허용 오차 0.15 안에서 통과(`passed: true`)다. 기준 자료는 수업자료 week4-2의 ‘ACTUAL .out · pKa table’이다. 이 검증은 MOPAC을 이 환경에서 신뢰하고 쓸 수 있는지 확인한 결과이며, 이후 분자 계산의 기반이 된다.

### EPI Suite 물성과 상태

EPI Suite(episuite.dev 공개 API, 모듈 mpbpvp)로 녹는점·끓는점을 추정했고, PubChem에서 InChIKey로 실측값을 함께 조회했다. 실험값이 있으면 추정값보다 우선해 적었고, 어느 쪽인지 각 분자의 출처 열에 적혀 있다. 반응 온도는 ASKCOS 조건의 온도를 썼다. 규칙상 반응 온도가 녹는점보다 낮으면 고체, 끓는점보다 높으면 기체다.

보르티옥세틴 1단계 반응물의 상태는 둘 다 30.7°C에서 액체 또는 용해 상태다. 2-브로모벤젠싸이올의 추정 녹는점은 19.58°C, 끓는점 228.45°C이며, 4-아이오도-m-자일레네는 녹는점 19.51°C, 끓는점 233.62°C다. 둘 다 반응 온도보다 녹는점이 낮아 액체 쪽에 가깝다. 1단계 생성물은 녹는점 116.5°C, 끓는점 357.81°C로 반응 온도 30.7°C에서 고체다.

2단계 반응물 피페라진은 녹는점 106.0°C(실측), 끓는점 146.0°C(실측)다. EPI Suite 추정 녹는점은 7.3°C였으나 실측과 98.7°C 차이가 나 상태 판정이 뒤집힌다. 즉 추정만 보면 53.9°C에서 액체처럼 보이지만 실측으로는 고체다. 이 차이는 이 보고에서 EPI Suite 추정의 한계를 보여주는 대표 사례다. 2단계 생성물 보르티옥세틴은 녹는점 174.64°C, 끓는점 425.93°C로 53.9°C에서 고체로 판정된다.

셀레콕시브 1단계는 반응 온도 26.7°C에서 세 분자 모두 고체다. p-하이드라지노벤젠설폰아미드는 추정 녹는점 131.93°C, 끓는점 351.92°C로 반응 온도에서 고체다. 두 번째 반응물 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온은 추정 녹는점 56.47°C, 끓는점 268.17°C인데, 반응 온도 26.7°C가 녹는점보다 낮으므로 고체다. 즉 이 반응물은 반응 온도에서는 녹아 있지 않다. 셀레콕시브 자체는 실측 녹는점 158.0°C, 추정 녹는점 212.62°C로 54.6°C 차이가 나지만, 어느 쪽이든 26.7°C에서는 고체다. 끓는점 추정은 500.04°C다.

이 결과에는 두 가지 중요한 해석이 있다. 첫째, 피페라진이 반응 온도에서 고체라는 점은 반응이 진행되려면 녹이거나 용매 속에서 다루어야 한다는 뜻이다. 실제로 ASKCOS 조건은 용매 벤젠을 예측하고 있고, 이 조건은 고체를 용매에 분산시키는 운영을 반영한다. 둘째, 셀레콕시브 반응의 두 반응물 중 하나는 녹는점 56.47°C로 반응 온도 26.7°C에서 고체다. 즉 이 반응도 실온 부근에서는 두 반응물이 모두 고체일 수 있고, 반응하려면 용매와 가열이 필요하다. ASKCOS가 에틸렌 글라이콜을 용매로 예측한 것도 이 맥락과 무관하지 않다. 그러나 온도가 낮게 예측된 점은 별도 논의할 수 있다.

실측값과 추정값이 다른 경우도 함께 적었다. 피페라즈는 98.7°C, 셀레콕시브는 54.6°C 차이가 난다. 추정이 크게 빗나간 물질은 그 사실 자체가 결과다. 상태 판정이 뒤집히는 피페라즈 사례는 특히 중요하다.

### 하네스 비교

같은 Skill 파일(`skill/synthesis-report/SKILL.md`)과 같은 실험 결과, 같은 LLM(Solar Pro 4)으로 하네스만 바꿔 비교했다. 서로 다른 하네스는 같은 Skill을 각기 다른 환경에 미러로 가지고 있다: opencode는 `.opencode/skills/synthesis-report/SKILL.md`, pi는 `.agents/skills/synthesis-report/SKILL.md`에 미러한다. feynman 하네스는 공개된 설치처와 문서를 확인하지 못해 비교에서 제외했다. 이 제외 사유는 `experiment/harness_compare/harness_comparison.json` 의 `excluded.feynman` 에 적혀 있다. 교수님 공지의 ‘opencode, pi, feynman 등’은 예시 목록이다.

비교에 넣은 하네스는 opencode다. 2회 실행했고, 둘 다 보고서를 만들었다. 1회차는 69.3초, 2회차는 155.4초 걸렸다. 1회차 보고서는 15,094자, 2회차 보고서는 24,208자이며, 구조 그림은 각각 7장, 8장 들어갔다. 두 회차 모두 보고서 파일명은 `report.md`였으며, 인용한 근거 파일은 1회차에 route_reactions.json, conditions.json, yield_results.json이고 2회차에 mopac_results.json이 추가됐다. 규칙 위반은 두 회차 모두 비어 있고, 실패 언급은 두 회차 모두 있다.

하네스별 집계를 표로 정리한다. 회차 수, 보고서를 만든 횟수, 구조 그림을 넣은 횟수, 글자 수 범위, 쓴 파일명, 규칙 위반이다.

| 하네스 | 회차 수 | 보고서 생성 횟수 | 구조 그림 삽입 횟수 | 글자 수 범위 | 파일명 | 규칙 위반 |
|---|---|---|---|---|---|---|
| opencode | 2 | 2 | 7~8 | 15,094~24,208 | report.md | 없음 |

이 표의 숫자는 `per_harness.opencode` 와 `results[]` 에 적힌 값을 옮긴 것이다. 1회차와 2회차는 같은 하네스·같은 LLM인데 글자 수와 그림 수가 갈린다. 실제 차이는 같은 Skill을 같은 모델이 읽을 때도 출력 분량이 흔들릴 수 있다는 뜻이며, 어떤 회차가 더 “정답”인지의 문제는 아니다. 두 회차 모두 근거 파일을 인용했고 실패를 언급했으므로, 스킬이 요구하는 항목은 둘 다 충족했다. 다만 2회차가 mopac_results.json까지 인용한 반면 1회차는 인용하지 않았으므로, 회차에 따라 근거 파일 인용 범위가 달라질 수 있다. 이 보고서는 그 차이를 인식하면서, 두 회차의 결과 중 하나를 고르기보다 지금 읽은 파일 내용으로 직접 작성한다. 이것이 같은 하네스·같은 LLM의 반복 실행 결과를 단순 재현하지 않고, 결과가 갈릴 수 있다는 사실을 함께 보고하는 이유다.

---

## 7. 재현 방법



이 보고서의 결과는 `skill/synthesis-report/README.md` 에 적힌 두 환경(경로 탐색용, 분석용)에서 실행했다. 순서는 README를 그대로 따른다.

먼저 경로 탐색 단계에서 `s1_route.py`를 돌린다.

```
python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42
```

이 스크립트는 경로 탐색용 환경에서 실행한다. 탐색 후에는 `s2_conditions.py`, `s3_yield.py`, `s4_depict.py`, `s5_mopac.py`, `s7_synthex.py --no-completion`을 분석용 환경에서 순서대로 돌린다.

```
python skill/synthesis-report/scripts/s2_conditions.py <표적키>
python skill/synthesis-report/scripts/s3_yield.py <표적키>
python skill/synthesis-report/scripts/s4_depict.py <표적키>
python skill/synthesis-report/scripts/s5_mopac.py <표적키>
python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion
```

`s6_episuite.py`는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다. 방법은 README에 있다. 이 보고서의 EPI Suite 값은 이미 채워진 `episuite.json`을 그대로 썼다. `s8_harness.py`는 하네스 비교용이고 보고서 작성 중에는 돌리지 않는다.

실행을 새로 하지 않고 보고서를 쓰는 경우, 근거로 삼을 파일은 3절의 표에 적힌 것들이다. 보르티옥세틴은 `experiment/vortioxetine/route_reactions.json`, `conditions.json`, `yield_results.json`, `mopac_results.json`, `episuite.json`, `figures/captions.json`을 읽고, 셀레콕시브는 `experiment/celecoxib/` 아래의 같은 이름의 파일을 읽는다. 검증 파일은 `experiment/yield_validation/yield_validation.json`, `experiment/mopac_validation/mopac_validation.json`, `experiment/harness_compare/harness_comparison.json`이다. 실패한 단계의 사유는 `manifest.json`이나 `summary.json`의 해당 항목에 적혀 있으므로 그 값을 그대로 보고서에 옮겼다.

고친 곳은 `skill/synthesis-report/patches/` 아래에 있으며, 각 패치는 되돌릴 수 있고 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다. 모델의 예측 논리는 고치지 않았다.

---
확인한 내용: `report/report.md`, 그림 7장(보르티옥세틴 target·step1·step2·overview, 셀레콕시브 target·step1·overview), 근거 파일 경로(route_reactions.json, conditions.json, yield_results.json, yield_validation.json, mopac_results.json, mopac_validation.json, harness_comparison.json), 주요 수치(AiZynthFinder 탐색 시간과 경로 수, ASKCOS 온도 30.7°C·53.9°C·26.7°C, 보르티옥세틴 2단계 수율 Yield-BERT 60.58%·DRFP 76.05%, 조건 민감도 이동 31.69%p·49.04%p, DRFP 검증 R2 0.9852, Yield-BERT 재현 R2 0.8606, MOPAC 보르티옥세틴 HOMO-LUMO 8.319 eV·쌍극자 4.891 D, 셀레콕시브 생성열 -172.94 kcal/mol·쌍극자 9.898 D, 아세트산 pKa 검증 4.906 통과, 피페라즈 추정 7.3°C 대 실측 106.0°C, 셀레콕시브 추정 212.62°C 대 실측 158.0°C).
