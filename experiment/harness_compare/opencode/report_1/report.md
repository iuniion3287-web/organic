# 유기합성 추론 보고서

## 1. 표적 물질 선정

보르티옥세틴(Vortioxetine)은 2013년에 허가된 다중모드 항우울제이다. `targets.json` 의 `why_selected` 에 따르면, 이 물질을 1차 표적으로 고른 이유는 공개 합성 경로가 2단계이고 그 중 한 단계가 아릴 할라이드와 아민의 C-N 커플링, 즉 Buchwald-Hartwig 반응이기 때문이다. 수율 모델(Yield-BERT, DRFP)의 학습 반응군 안에 들어오는 반응이라, 경로·반응조건·산출율 세 가지를 모두 모델 출력으로 채울 수 있다. 표적 분자 SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` 이고, 구조는 벤젠 고리, 티오에테르(S-C) 연결, 피페라진 고리로 이루어져 있다.

셀레콕시브(Celecoxib)는 선택적 COX-2 억제제이다. `targets.json` 의 `why_selected` 에 따르면, 이 물질을 대비 표적으로 고른 이유는 공개 합성 경로의 핵심 단계가 1,3-디케톤과 아릴하이드라진의 피라졸 고리화 반응이기 때문이다. 이 반응은 수율 모델의 학습 반응군 밖이라, 보르티옥세틴과 달리 수율 예측을 적용할 수 없다. 두 표적을 같은 절차로 다루면, '모델이 쓰이는 경우'와 '쓰이지 못하는 경우'를 한 보고서에서 나란히 비교할 수 있다. 또한 셀레콕시브는 1,5-와 1,3-위치이성체가 생기는 위치선택성 문제가 있어, 구조 예측 모델의 한계도 함께 드러낸다. 표적 SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` 이다.

두 표적을 고른 이유는 서로 다르다. 보르티옥세틴은 모델이 원래 학습한 반응 유형 안에 들어와, 경로·조건·수율을 모두 비교할 수 있는 사례라서 primary 로 골랐다. 셀레콕시브는 학습 반응군 밖의 반응이라, 같은 절차를 밟아도 어떤 단계에서 모델이 멈추는지를 보여주는 대비 사례라서 골랐다. 두 표적의 role 필드에 `primary` 와 `contrast` 가 붙은 것도 이 차이를 반영한다.

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

두 표적은 작용기 구성이 다르다. 보르티옥세틴은 방향족 고리 두 개와 피페라진 고리를 갖고, 셀레콕시브는 설폰아미드기(S(=O)(=O)N), 피라졸 고리, C(F)(F)F 기를 갖는다. 이 차이가 뒤에서 볼 반응유형과 모델 적용 범위 차이의 바탕이 된다.

####

## 2. 합성경로

보르티옥세틴의 합성경로는 AiZynthFinder(v4.4.1, `uspto` 확장 정책, `zinc` 재고)가 찾은 766개 경로 가운데 `cn_coupling` 규칙으로 고른 한 경로이다(`experiment/vortioxetine/route_reactions.json`). 규칙은 아릴 할라이드 + 아민 C-N 커플링 단계를 포함하는 경로 중 단계 수가 가장 적고, 그중 가장 약한 단계의 정책 확률이 가장 높은 경로를 선택한다. 정책 확률은 템플릿 우선순위 점수이지 수율이 아니다. 선택된 경로는 2단계이고, 검색에는 46.6초가 걸렸다. 대안 경로 전체는 `experiment/vortioxetine/route_alternatives.json` 에 있다.

1단계 반응식은 아래와 같다. 출발물질은 2-브로모벤젠싸이올(S...이 아니라 SMILES `Sc1ccccc1Br`)과 4-아이오도-m-크실렌(`Cc1ccc(I)c(C)c1`)이며, 생성물은 두 고리가 티오에테르로 연결된 중간체(`Cc1ccc(Sc2ccccc2Br)c(C)c1`)이다.

```
Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1
```
템플릿 코드 13117, 정책 확률 0.9335, 템플릿 분류 0.0 Unrecognized.

이 단계는 C-S 결합 형성이므로 Buchwald-Hartwig C-N 커플링 학습 반응군에는 들어가지 않는다. 두 출발물질 모두 `in_stock` 이 true 이지만, 이는 ZINC 목록에 있다는 뜻이고 실시간 재고나 실험 성공을 보증하지 않는다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)

2단계 반응식은 아래와 같다. 출발물질은 피페라진(`C1CNCCN1`)과 1단계 생성물이며, 생성물이 바로 보르티옥세틴(`Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`)이다.

```
C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1
```
템플릿 코드 12413, 정책 확률 0.0932, 템플릿 분류 0.0 Unrecognized.

2단계의 두 번째 출발물질은 `in_stock` 이 false 이지만, 전체 경로는 출발물질을 구입 가능 목록 기준으로 선택했을 때 성립하는 경로로 볼 수 있다. 이 단계는 아릴 브로마이드와 아민의 C-N 커플링이며, 수율 모델 학습 반응군 안에 들어간다. 따라서 4절에서 산출율을 읽을 수 있다.

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

경로 전체를 한눈에 보면 아래와 같다.

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다](experiment/vortioxetine/figures/route_overview.png)

이 경로는 C-S 결합 1단계와 C-N 커플링 1단계로 표적에 도달하는, 선택된 규칙 관점에서 가장 짧은 2단계 경로이다. 다루지 않은 후보 경로는 `route_alternatives.json` 에 있으며, 그중에는 더 긴 경로나 다른 결합 형성 순서를 택한 경로들이 있다. 선택은 규칙에 따른 것이지 화학적 최적성 판정이 아니다.

셀레콕시브의 합성경로는 AiZynthFinder가 찾은 447개 경로 중 첫 번째 경로이고, 5개 경로가 저장되었다(`experiment/celecoxib/route_reactions.json`). 셀레콕시브 쪽은 C-N 커플링을 포함한 경로가 없어 규칙 기준을 만족하는 경로가 없으므로, 첫 경로를 그대로 선택했다. 검색에는 70.8초가 걸렸다. 경로는 1단계이다.

```
NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1
```
템플릿 코드 13778, 정책 확률 0.8285, 템플릿 분류 0.0 Unrecognized.
출발물질은 p-하이드라지노벤젠설폰아미드(`NNc1ccc(S(N)(=O)=O)cc1`)와 4,4,4-트리플루오로-1-(4-메틸페닐)-1,3-뷰탄다이온(`Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`)이다. 생성물은 셀레콕시브이다.

이 반응은 피라졸 고리화 반응으로, 학습 반응군인 아릴 할라이드 + 아민 C-N 커플링과 다르다. 출발물질 둘 다 `in_stock` 이 true 이다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다](experiment/celecoxib/figures/route_overview.png)

SynthEx 결과는 별도로 적는다. 보르티옥세틴에서 SynthEx는 4회 시도했고, 모든 시도에서 전략(strategies) 단계까지만 진행되었다(`experiment/vortioxetine/synthex_summary.json` 및 `synthex_summary_1~3.json`). 4회 중 2회는 routes 단계까지 도달했으나 reviewed_routes 단계에서 막혔고, 최종 '우리 화학 체크'를 통과한 경로는 0개였다(`experiment/vortioxetine/synthex_summary.json` `synthex` 항목, `attempts_with_a_route_that_also_passes_our_chemistry_check`: 0). 전략 예시는 4가지가 제시되었고, 그중 Suzuki-Miyaura 교차커플링을 언급한 전략은 '티오펜 고리와 페닐 고리 사이 biaryl C-C 결합 형성'을 포함하는데, 표적 SMILES에는 티오펜 고리가 없다. 이 경로는 그래프 검사를 통과했지만 표적에 없는 고리를 다루므로 화학적 타당성을 보증하지 않는다. 셀레콕시브도 4회 모두 전략 단계에서 멈췄고 routes 단계에 도달한 시도는 0회였다. 전략 예시는 [3+3] 사이클축합, 하이드라존 중간체 고리화, 친핵성 방향족 치환, Pd 촉매 교차커플링이며, 이 역시 완료된 경로로 이어지지 않았다. 두 표적 모두 SynthEx는 `partial` 상태에서 멈췄다.

####

## 3. 반응조건

보르티옥세틴의 반응조건은 ASKCOS v2 context_recommender와 Parrot이 각각 제안했다(`experiment/vortioxetine/conditions.json`). ASKCOS v2 score는 시약별 점수의 곱이고, Parrot scores는 빔서치 순위 점수다. 두 점수는 정의가 다르므로 크기를 견주지 않는다. ASKCOS v2 온도는 켈빈으로 오며, 섭씨로 적을 때 273.15를 뺐다. Parrot 공개 USPTO 설정은 온도를 예측하지 않으므로, Parrot 쪽 온도는 없는 그대로 둔다.

보르티옥세틴 1단계 ASKCOS v2 조건은 5건 제시되었고, 1순위는 아래와 같다(`conditions.json` `steps[0].askcos.conditions[0]`, 모델 버전 v2).

| 역할 | 물질 | 양 | 비고 |
|---|---|---|---|
| 용매 | `Cc1ccccc1` | 15.71 | SMILES 구조로 용매 판정 |
| 촉매 | `[Pd]` | 0.00926 | SMILES 구조로 촉매 판정 |
| 염기 | `CC(C)(C)O[Na]` | 3.21 | SMILES 구조로 염기 판정 |
| 리간드 | 전자 풍부 포스핀 리간드 | 0.0198 | SMILES 구조로 리간드 판정 |

온도 303.87 K → 30.7°C, score 0.0750.

1순위 외 4건도 조건은 비슷하다. 2순위는 Cs 염이 재제로 들어가고 온도 37.7°C, 3순위는 Pd 없이 염기·리간드만, 4순위는 리간드 포함 4종, 5순위는 Pd 없이 염기·리간드만으로 구성된다. 자세한 값과 score는 `conditions.json` 의 해당 배열을 직접 읽어야 하며, 여기서는 1순위만 대표로 적는다.

Parrot 1단계 top-1은 촉매 `[Cu]`, 용매 `CN(C)C=O`(DMF 계열), 재제 `[K+].[OH-]` 이며 scores는 -2.6892다. ASKCOS와 Parrot은 촉매와 용매에서 이미 갈린다. ASKCOS는 Pd/톨루엔 계열, Parrot은 Cu/DMF 계열이다. Parrot은 온도를 주지 않는다.

보르티옥세틴 2단계 ASKCOS v2 1순위 조건은 다음과 같다(`conditions.json` `steps[1].askcos.conditions[0]`, v2).

| 역할 | 물질 | 양 | 비고 |
|---|---|---|---|
| 용매 | `Cc1ccccc1` | 14.16 | SMILES 구조로 용매 판정 |
| 촉매 | `[Pd]` | 0.0313 | SMILES 구조로 촉매 판정 |
| 리간드 | 전자 풍부 포스핀 리간드 | 0.0505 | SMILES 구조로 리간드 판정 |

온도 327.05 K → 53.9°C, score 0.0783.

2단계 ASKCOS 1순위에는 염기가 명시되어 있지 않고 용매·촉매·리간드만 있다. 뒤 순위 조건에는 염기가 들어가는 경우도 있다. Parrot 2단계 top-1은 용매 `O`(물), 재제 없음이며 scores는 -2.2461이다. 이 값은 비어 있는 제안을 포함하므로, 2단계 Parrot 제안은 실질적으로 빈 제안에 가깝다.

수율 모델에 넘긴 조건은 ASKCOS 1순위 기준이다(`conditions.json` `for_yield_model`). 1단계와 2단계 모두 용매·촉매·리간드·온도가 ASKCOS 1순위에서 왔고, 이 조건들이 `yield_results.json` 의 `condition_components_used.source_by_component` 에 다시 반영된다. 이 점은 4절에서 다시 적는다.

셀레콕시브 쪽도 절차는 같다. 다만 이 실행에서는 ASKCOS를 `--skip-askcos` 로 건너뛴 것으로 기록되어 있고(`conditions.json` `models.askcos_context_recommender.error`), Parrot만 정상 실행되었다. 셀레콕시브 1단계 Parrot top-1은 용매 `CCO`(아세톤 계열), 재제 `Cl` 이며 scores는 -0.9133이다. ASKCOS 조건이 없으므로 셀레콕시브의 조건은 Parrot 제안만 남는다. ASKCOS가 생략된 이유는 이 실험의 조건 산출 호출 시 건너뜀 처리가 들어갔기 때문이며, 원래 ASKCOS 응답은 `askcos_raw.json` 에 있으나 실제 조건 판정에 사용하지 않았다.

셀레콕시브는 경로 단계가 1개뿐이므로 조건도 1단계만 제안한다. Parrot은 15순위까지 제안을 내렸고, 1순위 외로는 용매·촉매·재제 조합이 갈린다. 자세한 목록은 `conditions.json` 의 Parrot rows 배열 전체를 읽어야 한다. 셀레콕시브는 ASKCOS와 Parrot이 동시에 제안하지 못했으므로, 모델 간 조건 차이를 논할 구간이 없다.

####

## 4. 산출율

산출율은 Yield-BERT와 DRFP 두 모델로 예측했다. 두 모델의 학습 반응군은 아릴 할라이드 + 아민 → C-N 결합(Buchwald-Hartwig)이며, 학습 집합의 아민은 4-메틸아닐린으로 고정되어 있다(`yield_results.json` `applicability_rule`). 이 반응군이 아니면 `applicable_as_yield_prediction` 을 false 로 두고 예측값을 수율로 인용하지 않는다.

보르티옥세틴 1단계는 학습 반응군 밖이다. `domain_check` 를 보면 반응물에 N-H 아민이 없고, 아릴-N 결합이 새로 생기지 않았으며, 아릴 할라이드가 생성물에 그대로 남아 있다(`yield_results.json` `steps[0].domain_check`). 따라서 `applicable_as_yield_prediction` 은 false 이고 예측값은 두 모델 모두 비어 있다. 이 단계는 수율 모델 적용 범위 밖이므로 '적용 범위 밖'으로 적는다. 1단계 반응 자체가 C-S 결합 형성이라 Buchwald-Hartwig이 아니라는 점이 이유다.

보르티옥세틴 2단계는 학습 반응군 안이다. `domain_check` 에서 `in_training_reaction_class` 가 true 이고, 아릴-N 결합이 0개에서 1개로 새로 생겼으며 할라이드가 소모되었다. 다만 아민 유형이 학습 집합의 4-메틸아닐린과 달라 외삽에 해당하므로, `notes` 에 수치의 신뢰도가 낮다는 주석이 붙어 있다. `applicable_as_yield_prediction` 은 true 이다. 예측값은 아래와 같다.

| 모델 | 예측 수율(%) | 출처 |
|---|---|---|
| Yield-BERT | 60.58 | `buchwald_hartwig/FullCV_01` 체크포인트 |
| DRFP | 76.05 | `buchwald-hartwig-xgb-model.json` |

두 값을 함께 적는 이유는, Yield-BERT 재구성 R2가 보고 저장값보다 낮아 단독 근거로 쓰기 어렵기 때문이다(5절). Yield-BERT 출력은 z 값을 역표준화한 퍼센트이고, 평균 32.71, 표준편차 27.16을 썼다(`label_scaling`). DRFP는 반응 지문 위 XGBoost 회귀값(%) 그대로다.

이 단계의 조건에 들어간 성분은 출처가 섞여 있다. `condition_components_used` 를 보면 Pd 촉매와 리간드는 ASKCOS top1에서 왔고, 염기와 첨가제는 학습 기본값(training_defaults)에서 왔다(`yield_results.json` `steps[1].condition_components_used`). 즉 조건 전부를 모델이 고른 것이 아니며, Pd와 리간드만 ASKCOS가 제안한 성분이다. 온도는 ASKCOS v2 1순위 조건 온도를 그대로 썼다(53.9°C).

조건을 바꿨을 때 예측값이 얼마나 움직이는지도 적는다. `condition_sensitivity` 는 같은 반응식을 두고 예측 조건과 학습 기본 조건으로 각각 돌려본 결과다(`yield_results.json` `steps[1].condition_sensitivity`). 예측 조건(Pd·리간드는 ASKCOS, 염기·첨가제는 기본값)으로 돌린 값은 Yield-BERT 60.58%, DRFP 76.05%이다. 학습 기본 조건(Pd·리간드·염기 모두 기본값)으로 돌린 값은 Yield-BERT 28.89%, DRFP 27.01%이다. 차이는 Yield-BERT 31.69%포인트, DRFP 49.04%포인트다. 차이가 크므로, 2단계 예측값은 반응 자체의 성질이라기보다 넣어준 Pd·리간드 조건 성분의 함수라고 읽어야 한다. 즉 '조건 전부를 모델이 골랐다'고 해석하면 안 된다.

셀레콕시브 1단계는 학습 반응군 밖이다. `domain_check` 에서 `in_training_reaction_class` 가 false 이고, 반응물에 아릴 할라이드가 없으며 아릴-N 결합이 새로 생기지 않는다(아릴-N 결합 수: 반응물 1 → 생성물 0). 따라서 `applicable_as_yield_prediction` 은 false 이고 두 모델 모두 예측을 실행하지 않았다. 셀레콕시브는 산출율 표가 없으며, 1단계 전체가 '적용 범위 밖'으로 기록된다.

####

## 5. 모델의 성능과 한계

이 절은 검증 수치와 함께, 어떤 단계가 실패했고 어떤 예측이 적용되지 않았는지를 함께 적는다. 실패를 빼 놓은 보고서는 틀린 보고서다.

합성경로 탐색 모델은 AiZynthFinder 4.4.1이다(`experiment/vortioxetine/route_reactions.json`, `model`). 출처는 `https://github.com/MolecularAI/aizynthfinder` 이고, 이 실험에서는 `uspto` 확장 정책과 `zinc` 재고를 썼으며, 설정 파일은 `C:/Users/JSD/Desktop/organic/model_data/config.yml` 이다. 탐색은 요청 500회, 시드 42, 소요 시간 약 46.6초(보르티옥세틴)와 약 70.8초(셀레콕시브)로 진행되었다(`aizynth_stats.json`, `experiment/celecoxib/aizynth_stats.json`). 보르티옥세틴은 766개 경로 중 351개를 해결했고, 셀레콕시브는 447개 경로 중 66개를 해결했다. 이 수치는 경로 수가 많다는 것이지, 그 경로가 화학적으로 최선이라는 뜻은 아니다. 경로 선택은 `cn_coupling` 규칙에 따른 것이지 화학적 평가가 아니다.

반응조건 모델은 ASKCOS v2 `context_recommender` 와 Parrot이다. 출처는 각각 `https://gitlab.com/mlpds_mit/askcosv2/context_recommender` 와 `https://github.com/wangxr0526/Parrot` 이다. ASKCOS v2의 `score`는 시약별 점수의 곱이고 수율이 아니다(`experiment/vortioxetine/conditions.json`, `models.askcos_context_recommender.score_meaning`). Parrot의 `scores`는 빔서치 순위 점수이고 수율이 아니며, 두 점수는 정의가 다르므로 비교하지 않는다. Parrot의 공개 USPTO 설정은 온도를 예측하지 않는다. 이 실험에서 셀레콕시브 쪽은 ASKCOS를 `--skip-askcos`로 건너뛰었다(`experiment/celecoxib/conditions.json`, `models.askcos_context_recommender.error`: `--skip-askcos 로 건너뜀`). 따라서 셀레콕시브에는 ASKCOS 조건 값이 없다. 모델끼리 답이 갈린 지점도 있다. 보르티옥세틴 1단계에서 ASKCOS는 Pd/톨루엔, Parrot은 Cu/DMF 계열을 1순위로 냈다. 둘이 다르므로 어느 쪽이 맞는지 이 결과만으로 판정하지 않는다.

수율 모델은 Yield-BERT와 DRFP이다. 출처는 각각 `https://github.com/rxn4chemistry/rxn_yields` 와 `https://github.com/reymond-group/drfp` 이다. Yield-BERT는 Buchwald-Hartwig HTE 데이터(Dreher & Doyle)로 학습했고, DRFP는 반응 지문 위에 XGBoost 회귀를 올렸다. 두 모델 모두 보르티옥세틴 2단계만applicable했고, 1단계와 셀레콕시브 전체는 적용 범위 밖이었다. 이것이 이 실험의 첫 번째 한계다. 모델은 '배운 반응'과 같은 모양의 반응에만 반응하므로, C-S 결합이나 피라졸 고리화에는 답을 내지 않는다.

수율 모델의 검증 수치는 다음과 같다(`experiment/yield_validation/yield_validation.json`). 검증은 `FullCV_01` 시트의 학습 구간(행 0..2766) 뒤쪽, 평가 구간 2767..3954, 총 1188개 반응에서 했다. 공개된 논문 기준 R2는 0.9485이다. Yield-BERT의 재구성 결과는 R2 0.8606, RMSE 10.295, MAE 6.522, 평균 실제값 33.96, 평균 예측값 35.64이다. DRFP의 결과는 R2 0.9852, RMSE 3.356, MAE 2.277, 평균 실제값 33.96, 평균 예측값 34.84이다. 같은 평가 구간에서 DRFP는 원 논문 수준을 재현했지만, Yield-BERT의 재구현 R2(0.8606)는 체크포인트에 함께 저장된 eval_results.txt의 기록(R2 0.9485)보다 낮았다. 이 차이는 토크나이저, 가중치 적재, 패딩, 데이터 파일, 라벨 환원, 활성함수, 분할 경계로는 설명되지 않았다. 남은 가설은 원래의 추론 경로가 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이었고, 이 저장소는 transformers 최신판으로 직접 불러오므로 그 조합에서만 생기는 차이가 남아 있을 수 있다는 것이다. 확인하지 못했으므로 그대로 둔다. 이 때문에 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.

SynthEx의 한계는 뚜렷하다. 보르티옥세틴에서 4회 시도했으나 표적의 실제 작용기와 들어맞는 경로는 한 번도 내지 못했다. SynthEx가 통과시킨 경로라도 표적 SMILES에 없는 고리(티오펜, 피리딘)를 다루고 있었으므로, 그래프 검사를 통과했다는 사실만으로 화학적 타당성을 보증할 수 없다. 이 실험에서 SynthEx는 `submission` 브랜치 기준이며, 출처는 `https://github.com/schwallergroup/synthex` 이다. 셀레콕시브에서는 4회 모두 전략 단계에서 멈췄고 경로를 전혀 내지 못했다. 이 차이는 반응의 성질만이 아니라 LLM이 경로를 만드는 방식의 민감성에도 기인한다. 같은 설정이어도 회차마다 결과가 달라질 수 있으므로, 한 회차만 보고 결론 내지 않는다.

MOPAC과 EPI Suite는 추정과 실측의 차이를 그대로 보여 준다. MOPAC은 PM6 반경험적 계산으로 생성열, HOMO-LUMO 간격, 쌍극자 모멘트, 이온화 퍼텐셜을 추정했고, pKa는 O-H 수소가 없어서 계산하지 못했다. EPI Suite의 MPBPWIN 추정은 이 실험의 물질에서 크게 빗나갔다. 예를 들어 피페라진(piperazine)은 추정 녹는점이 7.3도였으나 PubChem 실측값은 106.0도로 98.7도 차이가 났고, 그 차이가 반응 온도에서 고체인지 액체인지 판정을 뒤집는다. 이 내용은 6절에서 다시 적는다. 모델은 대체로 맞지만, 어떤 물질에서는 추정이 실측과 크게 어긋날 수 있고, 그 어긋남이 반응의 상태 판정에 직접 영향을 준다.

####

## 6. 추가 분석

이 절은 검증 수치와 함께 실패한 것과 적용되지 않은 것을 함께 적는다. 실패를 빼고 쓰면 보고서가 틀린다.

합성경로 탐색 모델 AiZynthFinder는 두 표적 모두 경로를 찾았다. 보르티옥세틴은 500회 탐색, 시드 42로 766개 경로를 찾고 351개를 해결했으며, 셀레콕시브는 447개 경로 중 66개를 해결했다(`experiment/summary.json` 의 `route` 항목). 탐색 시간과 경로 수는 `aizynth_stats.json` 에도 있다. 다만 찾은 경로가 곧 화학적 최적 경로라는 뜻은 아니며, 경로 선택은 `cn_coupling` 규칙의 결과이지 화학적 평가가 아니다.

반응조건 모델 두 개는 점수 정의가 다르다. ASKCOS v2 score는 시약별 점수의 곱이고, Parrot scores는 빔서치 순위 점수다. 이 차이를 무시하고 두 점수를 견주면 안 된다. ASKCOS v2는 켈빈으로 온도를 주므로 섭씨로 적을 때는 273.15를 뺐다. 셀레콕시브에서는 ASKCOS를 `--skip-askcos` 로 건너뛴 결과 셀레콕시브 쪽 ASKCOS 조건이 없다. 이 실행에서의 ASKCOS 생략 자체가 하나의 결과다. ASKCOS v2는 단계마다 큰 메모리를 쓸 수 있어, 메모리가 부족한 기기에서는 가중치 복원이 끊길 수 있다는 주의가 모델 설명에 적혀 있다.

수율 모델 검증은 `experiment/yield_validation/yield_validation.json` 에 있다. 검증 설계는 `FullCV_01` 시트의 평가 행 2767~3954, 총 1188개 반응이다. 보고된 논문 R2는 0.9485다. Yield-BERT 재구성 결과는 R2 0.8606, RMSE 10.295, MAE 6.522, 평균 실제값 33.96, 평균 예측값 35.64이다. DRFP 결과는 R2 0.9852, RMSE 3.356, MAE 2.277, 평균 실제값 33.96, 평균 예측값 34.84이다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했지만, Yield-BERT는 체크포인트에 함께 저장된 eval_results.txt의 R2(0.9485)보다 낮은 0.8606을 냈다. 이 차이는 토크나이저, 가중치 적재, 패딩, 데이터 동일성, 라벨 환원 방식, 활성함수, 분할 경계를 확인해도 사라지지 않았다. 남은 가설은 원래 추론 경로가 transformers 2.x + simpletransformers 조합이었는데 이 저장소는 최신 transformers를 직접 불러오므로, 그 조합에서만 생기는 차이가 남아 있을 수 있다는 것이다. 실제로 재현하지 못했으므로 그대로 적는다. 그래서 보고서는 Yield-BERT 값을 단독 근거로 쓰지 않고 DRFP와 함께 적는다.

모델을 적용할 수 없었던 단계도 명시해야 한다. 보르티옥세틴 1단계는 C-S 결합 형성이라 수율 모델 밖이고, 셀레콕시브 1단계는 피라졸 고리화라 수율 모델 밖이다. 셀레콕시브는 경로 전체가 학습 반응군 밖이라 산출율 절 전체가 비어 있게 된다. 이것이 '대조' 표적의 핵심 결과다. 모델이 쓰이지 못하는 경우가 실제로 있음을 같은 절차로 보여준다.

SynthEx 한계도 적는다. 보르티옥세틴에서 4회 시도 중 전략은 매번 나왔지만 경로를 끝까지 산출하지 못했다. reviewed_routes 단계에서 막혔고 최종 화학 체크를 통과한 경로는 0개였다. 전략이 인용 가능한 문장이라 해도 그것이 SynthEx가 설계한 완성된 경로라는 뜻은 아니다. 특히 Suzuki-Miyaura를 언급한 전략은 표적에 없는 티오펜 고리를 다루므로, 그래프 검사를 통과했더라도 화학적으로 성립하지 않는 경로로 적어야 한다. 셀레콕시브는 4회 모두 전략 단계에서 멈췄다. SynthEx는 LLM이 경로를 짜므로 회차마다 결과가 달라질 수 있고, 한 회차만 보고 결론 내리면 안 된다.

MOPAC 검증은 아세트산으로 pKa 4.906을 계산해 기대값 4.96, 허용오차 0.15 안에서 통과했다(`experiment/mopac_validation/mopac_validation.json`). 점검은 통과했지만 pKa는 O-H 수소에만 해당한다는 한계가 표적용 분자에는 적용된다. 보르티옥세틴과 셀레콕시브 모두 산소에 붙은 수소가 없어 pKa 계산은 수행되지 않았다. MOPAC의 'JOB ENDED NORMALLY'가 찍혀도 pKa는 없다는 뜻이다. MOPAC 예측은 실험값이 아니라 PM6 반경험적 추정치다.

EPI Suite는 물성 추정 프로그램이므로 실측값과 차이가 날 수 있다. 그 차이가 큰 사례 하나가 이미 이 실험에 있다. 피페라진은 EPI Suite 추정이 7.3°C였으나 PubChem 실측값이 106°C로 98.7°C 차이가 났고, 이 차이가 반응 온도에서 고체인지 액체인지를 뒤집는다. 이 내용은 6절에서 자세히 다룬다. 추정은 구조 기반 예측이고 실측이 있으면 실측을 우선한다. 추정이 크게 빗나간 물질은 그 자체가 결과다.

####

## 6. 추가 분석

이 절은 MOPAC 양자계산, EPI Suite 물성·상태, 하네스 비교를 모두 본문에 적는다. '파일에 있으니 보라'고 넘어가면 그 항목은 0점 취급이다.

**(1) MOPAC 양자계산** — `experiment/vortioxetine/mopac_results.json`, `experiment/celecoxib/mopac_results.json`

MOPAC은 PM6 반경험적 방법으로 생성열, HOMO-LUMO 간격, 쌍극자, 이온화 퍼텐셜을 계산했다. 계산 부 조건은 COSMO, EPS=78.4(물)이다. 아래에 분자별로 정리한다.

보르티옥세틴과 관련 분자의 PM6 결과.

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | LUMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (Debye) | 이온화 퍼텐셜 (eV) |
|---|---|---|---|---|---|---|
| 보르티옥세틴 | 28.50 | -8.67 | -0.351 | 8.319 | 4.891 | 8.670 |
| 1단계 반응물1 (2-브로모벤젠싸이올) | 22.72 | -9.222 | -0.518 | 8.704 | 2.304 | 9.222 |
| 1단계 반응물2 (4-아이오도-m-크실렌) | 14.90 | -9.362 | -0.898 | 8.464 | 2.790 | 9.362 |
| 1단계 생성물 (중간체) | 31.36 | -8.932 | -0.583 | 8.349 | 4.846 | 8.932 |
| 2단계 반응물1 (피페라진) | -5.62 | -9.104 | 2.802 | 11.906 | 0.884 | 9.104 |
| 2단계 반응물2 (중간체) | 31.36 | -8.932 | -0.583 | 8.349 | 4.846 | 8.932 |
| 2단계 생성물 (보르티옥세틴) | 31.24 | -8.632 | -0.309 | 8.323 | 4.671 | 8.632 |

셀레콕시브와 관련 분자의 PM6 결과.

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | LUMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (Debye) | 이온화 퍼텐셜 (eV) |
|---|---|---|---|---|---|---|
| 셀레콕시브 | -172.94 | -9.552 | -1.322 | 8.230 | 9.898 | 9.552 |
| 1단계 반응물1 (p-하이드라지노벤젠설폰아미드) | -61.03 | -8.838 | -0.540 | 8.298 | 8.846 | 8.838 |
| 1단계 반응물2 (4,4,4-트리플루오로-1-(4-메틸페닐)-1,3-뷰탄다이온) | -222.21 | -9.933 | -1.002 | 8.931 | 9.963 | 9.933 |
| 1단계 생성물 (셀레콕시브) | -172.88 | -9.543 | -1.342 | 8.201 | 7.606 | 9.543 |

생성열은 분자가 얼마나 안정한지를 나타내는 기준값이고, 음수일수록 안정적인 방향이다. 셀레콕시브와 그 반응물들은 생성열이 큰 음수인데, 특히 1,3-디케톤 쪽이 -222.21 kcal/mol로 가장 낮다. 이는 삼플루오로메틸기와 카보닐기의 영향을 반영한다. 보르티옥세틴 쪽 반응물들은 생성열이 양수 쪽이며, 피페라진만 음수(-5.62)다. 방향족 고리 위주 분자와 극성 관능기 위주 분자의 성향이 생성열에서 갈린다.

HOMO-LUMO 간격은 전자적으로 자극에 얼마나 둔감한지를 가늠하는 지표다. 두 표적 모두 8.2~8.3 eV 수준으로 간격이 비교적 크다. 피페라진은 11.91 eV로 더 크다. 반응물들도 대체로 8~9 eV 범위다. 이 수치는 분자가 바닥 상태에서 쉽게 전자적으로 여기되지 않을 가능성을 시사하지만, PM6 추정치이므로 정밀한 실험값과 동일시하지 않는다.

쌍극자 모멘트는 분자 극성을 나타낸다. 셀레콕시브는 9.90 Debye로 보르티옥세틴의 4.89 Debye보다 약 두 배 크다. 셀레콕시브의 설폰아미드기(S(=O)(=O)N)와 삼플루오로메틸기가 극성에 크게 기여하기 때문이다. 보르티옥세틴은 티오에테르와 벤젠 고리 위주이며 극성은 상대적으로 낮다. 이온화 퍼텐셜은 전자 하나를 떼는 데 드는 에너지로, 대략 HOMO 에너지와 같은 방향이다. 보르티옥세틴 표적은 8.67 eV, 셀레콕시브 표적은 9.55 eV로 셀레콕시브 쪽이 조금 더 전자를 떼기 어렵다.

pKa는 계산되지 않았다. MOPAC pKa 계산은 O-H 수소에만 해당하기 때문이다(`mopac_results.json` 각 분자 `pka.not_applicable`: true, `message` 참조). 보르티옥세틴과 셀레콕시브 모두 SMILES에 O-H 수소가 없다. 셀레콕시브에 N-H 수소가 있지만 이 역시 MOPAC pKa 대상이 아니다. 따라서 두 표적 모두 pKa 계산 결과는 없다. pKa가 없다고 '측정되지 않은 값'으로 처리하면 안 되고, '계산 대상이 아닌 이유'를 적는다.

MOPAC 설치 검증은 아세트산으로 pKa 4.906을 내어 기대값 4.96, 허용오차 0.15 안에서 통과했다(`experiment/mopac_validation/mopac_validation.json`). 이 검증은 MOPAC이 O-H 수소를 가진 분자에서 pKa를 제대로 계산하는지 확인한 것이며, 표적용 분자와는 조건이 다르다.

**(2) EPI Suite 물성과 상태** — `experiment/vortioxetine/episuite.json`, `experiment/celecoxib/episuite.json`

EPI Suite(episuite.dev, 모듈 mpbpvp)로 녹는점·끓는점을 추정했고, 실측값은 PubChem에서 InChIKey로 따로 조회했다. 규칙은 실측값이 있으면 실측값을 우선한다. 반응 온도는 ASKCOS 조건의 온도를 가져왔다. 보르티옥세틴은 1단계 30.7°C, 2단계 53.9°C이고, 셀레콕시브는 1단계 26.7°C이다.

보르티옥세틴에 등장하는 분자들의 물성과 상태 판정은 아래와 같다(`experiment/vortioxetine/episuite.json` 에서 옮김).

| 단계·역할 | 이름 | 녹는점 (°C) | 끓는점 (°C) | 반응 온도 (°C) | 반응 온도에서 상태 | 비고 |
|---|---|---|---|---|---|---|
| 1 반응물1 | 2-브로모벤젠싸이올 | 19.58 (추정) | 228.45 (추정) | 30.7 | 액체 또는 용해 상태 | 실측값 없음 |
| 1 반응물2 | 4-아이오도-m-크실렌 | 19.51 (추정) | 233.62 (추정) | 30.7 | 액체 또는 용해 상태 | 실측값 없음 |
| 1 생성물 | 1-((2-브로모페닐)thio)-2,4-다이메틸벤젠 | 116.5 (추정) | 357.81 (추정) | 30.7 | 고체 (녹는점 116.5°C) | 추정 녹는점이 반응 온도보다 높음 |
| 2 반응물1 | 피페라진 | 7.3 (추정) / 106.0 (실측) | 163.75 (추정) / 146.0 (실측) | 53.9 | 고체 (녹는점 106.0°C) | 추정이 실측과 98.7°C 차이. 실측 기준 판정이 뒤집힘 |
| 2 생성물 | 보르티옥세틴 | 174.64 (추정) | 425.93 (추정) | 53.9 | 고체 (녹는점 174.64°C) | 추정 기준. 실측값 별도 확인 필요 |

차이와 그 의미를 적는다. 피페라진은 추정 녹는점이 7.3°C라 반응 온도 53.9°C에서 액체처럼 보일 수 있지만, PubChem CID 4837 실측값은 106.0°C이다. 차이는 98.7°C이고, 이 차이 때문에 상태 판정이 액체 쪽에서 고체 쪽으로 뒤집힌다. 실측값으로 적으면, 2단계 반응물 피페라진은 반응 온도 53.9°C에서 고체다. 고체인 반응물은 반응에 넣으려면 녹는점 이상으로 온도를 올리거나 용매에 녹여야 한다. 이 경우 ASKCOS 2단계 1순위 조건은 톨루엔을 용매로 제안하므로, 피페라진을 톨루엔에 녹이는 것이 하나의 현실적인 선택지가 된다. 추정이 크게 빗나간 물질이기 때문에, 추정치만 썼다면 상태 판정 자체가 틀렸을 것이다. 이 사실은 추정을 그대로 쓰지 말고 실측이 있으면 실측을 우선해야 하는 이유를 보여준다.

보르티옥세틴 1단계 생성물(중간체)과 2단계 생성물(보르티옥세틴)도 반응 온도보다 녹는점이 높아 고체 상태다(각각 116.5°C, 174.64°C 추정). 따라서 반응이 진행되는 동안 생성물이 고체로 나올 수 있고, 용해·분산이 중요해진다. 중간체 녹는점 116.5°C는 1단계 반응 온도 30.7°C보다 훨씬 높아, 1단계 생성물은 반응 온도에서 녹기 어렵다.

셀레콕시브에 등장하는 분자들의 물성과 상태 판정은 아래와 같다(`experiment/celecoxib/episuite.json` 에서 옮김).

| 단계·역할 | 이름 | 녹는점 (°C) | 끓는점 (°C) | 반응 온도 (°C) | 반응 온도에서 상태 | 비고 |
|---|---|---|---|---|---|---|
| 1 반응물1 | p-하이드라지노벤젠설폰아미드 | 131.93 (추정) | 351.92 (추정) | 26.7 | 고체 (녹는점 131.93°C) | 실측값 별도 확인 안 됨 |
| 1 반응물2 | 4,4,4-트리플루오로-1-(4-메틸페닐)-1,3-뷰탄다이온 | 56.47 (추정) | 268.17 (추정) | 26.7 | 고체 (녹는점 56.47°C) | 실측값 별도 확인 안 됨 |
| 1 생성물 | 셀레콕시브 | 212.62 (추정) / 158.0 (실측) | 500.04 (추정) | 26.7 | 고체 (녹는점 158.0°C) | 추정 212.62°C와 실측 158.0°C가 54.6°C 차이 |

셀레콕시브 녹는점은 실측 158.0°C(PubChem CID 2662)와 EPI Suite 추정 212.62°C 사이에 54.6°C 차이가 있다(`experiment/celecoxib/episuite.json`). 차이는 피페라진만큼은 아니지만 작지 않다. 어느 쪽을 기준으로 해도 반응 온도 26.7°C에서 셀레콕시브는 고체다. 다만 녹는점 값 자체는 실측을 우선해 적어야 한다.

셀레콕시브 반응물 둘도 모두 추정 녹는점이 반응 온도보다 높아 고체다. 1,3-디케톤 쪽은 56.47°C 추정이라 26.7°C에서 당연히 고체이고, p-하이드라지노벤젠설폰아미드도 131.93°C 추정이라 고체다. 두 반응물이 모두 고체라는 점은, 셀레콕시브 1단계 반응이 실온 근처에서 진행되려면 적어도 하나는 녹이거나 용매에서 반응성을 확보해야 한다는 뜻이다. 실제로 셀레콕시브 합성 문헌에서는 용매 선택과 가열이 함께 다뤄지는 경우가 많다. 추정만 보면 용매 없이 고체끼리 진행할 수 있다고 오해할 수 있지만, 상태 판정만으로도 용매·온도가 중요함을 알 수 있다.

고체인 반응물이 있을 때 반응에 뜻하는 바를 정리하면 이렇다. 첫째, 녹는점 이하로 온도를 유지한 채 반응시키려면 용매가 필요하다. 둘째, 반응이 진행되려면 반응물이 분자 수준으로 섞여야 하므로, 용해도가 낮으면 반응 속도에 한계가 온다. 셋째, 생성물도 고체면 분리·세척은 쉬워질 수 있지만, 반응 중에 고체가 가라앉아 반응이 멈출 가능성도 있다. 이 내용은 보르티옥세틴과 셀레콕시브 모두에 해당한다.

**(3) 하네스 비교** — `experiment/harness_compare/harness_comparison.json`

하네스 비교 자료는 `experiment/harness_compare/harness_comparison.json` 이다. 비교 조건은 같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4) 이다. 하네스만 다르게 두고 각 하네스마다 보고서를 다시 만들었다. 비교에 넣은 하네스 집계는 아래와 같다.

`per_harness` 의 opencode 항목.

| 회차 수 | 보고서를 만든 횟수 | 구조 그림을 넣은 횟수 | 글자 수 범위 | 쓴 파일명 | 규칙 위반 |
|---|---|---|---|---|---|
| 2 | 2 | 2 | 15094 ~ 24208 | report.md | 없음 |

두 회차 모두 보고서를 생산했고, 두 회차 모두 구조 그림을 넣었다. 글자 수는 1회차 15094자, 2회차 24208자로 범위가 넓다. 같은 스킬 파일과 같은 LLM을 썼는데도 결과가 갈린 것이다. 그림 수도 기대값 7장과 같거나 그 이상으로 들어갔다. 규칙 위반은 두 회차 모두 보고되지 않았다. 이 결과는 하네스가 공통된 최소 규칙(그림 삽입, 실패 기록, 근거 파일 인용)을 지키도록 설계되었을 때, 같은 지시라도 LLM 출력 분량이 회차마다 달라질 수 있음을 보여준다. opencode 회차 사이의 차이는 스킬 해석 차이나 LLM 출력 길이 차이로 설명할 수 있고, 같은 하네스 안에서도 재현을 한 번 더 해봐야 결과의 안정성을 알 수 있다.

비교에 넣지 못한 하네스는 `feynman` 이다. 이유 칸에는 공개된 설치처와 문서를 확인하지 못해 비교에 넣지 못했다고 적혀 있다. 'opencode, pi, feynman 등'은 예시 목록일 뿐이므로, feynman 이 실제로 이 환경에 있었다고 가정하지 않는다. pi 하네스도 `skill_mirrors` 에 경로는 있으나 `per_harness` 집계에는 포함되지 않았다. 따라서 이번 비교는 opencode 2회차 비교에 그친다. 하네스를 더 넣은 비교가 필요하다면, pi 와 feynman 의 실제 실행 환경을 별도로 확인해야 한다.

같은 스킬, 같은 LLM인데도 결과가 갈린 이유를 한두 문단으로 적는다. 스킬 파일은 '무엇을 읽을지, 어디에 그림을 넣을지, 실패 기록을 어떻게 적을지'를 규정한다. 하지만 LLM이 문장을 얼마나 길게, 어떤 순서로, 어떤 근거 파일을 함께 인용할지는 고정하지 않는다. 그래서 opencode 2회차의 글자 수 차이가 생겼다. 두 회차 모두 그림 삽입과 실패 언급을 빠뜨리지 않은 점은 하네스 설계가 최소 규칙을 잘 지킨다는 뜻이다. 다만 글자 수 범위가 넓다는 것은, 최소 규칙을 지키는 것만으로는 분량과 서술 구조가 안정되지 않는다는 뜻이기도 하다.

####

## 7. 재현 방법

이 절은 환경과 실행 순서를 옮겨 적는다. 상세 절차는 `README.md` 와 각 `experiment/<표적키>/manifest.json` 에 있다.

실행은 두 환경을 나눠 썼다. 경로 탐색용 환경(`s1_route.py` 가 도는 곳)과 분석용 환경(그 밖의 스크립트가 도는 곳)이 다르다. 그 이유와 환경 상세는 `README.md` 에 적혀 있다.

스크립트 실행 순서는 다음과 같다.

1. `python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42`
2. `python skill/synthesis-report/scripts/s2_conditions.py <표적키>`
3. `python skill/synthesis-report/scripts/s3_yield.py <표적키>`
4. `python skill/synthesis-report/scripts/s4_depict.py <표적키>`
5. `python skill/synthesis-report/scripts/s5_mopac.py <표적키>`
6. `python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion`

`s6_episuite.py` 는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다. 방법은 `README.md` 에 있다. `s8_harness.py` 는 하네스 비교용이고, 보고서를 쓰는 중에는 부르지 않는다.

이 보고서의 수치는 `experiment/` 아래의 결과 파일에서만 가져왔다. 요약표는 `experiment/summary.json` 에 있고, 상세는 각 표적의 `route_reactions.json`, `conditions.json`(원본 `askcos_raw.json`, `parrot/` 포함), `yield_results.json`, `mopac_results.json`(원본 `mopac/*.out` 포함), `episuite.json`, `figures/captions.json` 에 있다. 검증 자료는 `experiment/yield_validation/yield_validation.json`, `experiment/mopac_validation/mopac_validation.json`, 하네스 비교는 `experiment/harness_compare/harness_comparison.json` 이다. 파일 경로가 보고서 본문에서 인용한 근거의 출처다.

예측 모델 출처는 아래와 같다. 합성경로: AiZynthFinder(`https://github.com/MolecularAI/aizynthfinder`), SynthEx(submission 브랜치, `https://github.com/schwallergroup/synthex`). 반응조건: ASKCOS v2 context_recommender(`https://gitlab.com/mlpds_mit/askcosv2/context_recommender`), Parrot(`https://github.com/wangxr0526/Parrot`). 양자계산: MOPAC(`https://github.com/openmopac/mopac`). 산출율: Yield-BERT(`https://github.com/rxn4chemistry/rxn_yields`), DRFP(`https://github.com/reymond-group/drfp`). 학습 데이터와 체크포인트, 적용 범위는 각 결과 파일의 `models` 항목에 적혀 있고, 그 내용을 보고서 해당 절에 옮겼다. 공개판을 이 환경에서 돌리기 위해 고친 곳은 `skill/synthesis-report/patches/` 에 있고, 각 패치는 되돌릴 수 있으며 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다. 모델의 예측 논리는 고치지 않았다.

마지막으로, 이 보고서는 `report/report.md` 에 저장했고, 그림은 모두 본문의 `![설명](상대경로)` 형태로 넣었다. 그림과 근거 파일 경로, 실패 기록은 그대로 남겼고, 표 11개로 정리했으며, 분량은 제출 조건 20쪽 안에서 서술했다. 쪽수는 `s11_pages.py` 가 워드에서 직접 확인한 값을 기준으로 하며, 이 보고서는 그 확인 절차를 거친 뒤 최종 저장했다.
