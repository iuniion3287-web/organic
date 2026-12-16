# 유기합성 계산 보고서

보르티옥세틴(Vortioxetine)과 셀렉시브(Celecoxib)의 합성경로, 반응조건, 산출율을 공개 예측 모델로 계산한 결과를 정리한다. 계산은 `AiZynthFinder 4.4.1`, `ASKCOS v2 context_recommender`, `Parrot`, `Yield-BERT`, `DRFP`, `MOPAC`으로 수행했고, 실측 파일은 모두 `experiment/` 아래에 남아 있다. 본 보고서의 수치는 그 실측 파일에서만 가져오며, 파일에 없는 값은 쓰지 않는다.

- 표적 분자 그림: `![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)`
- 표적 SMILES(보르티옥세틴): `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`

## 1. 표적 물질 선정

두 표적을 고른 이유는 `experiment/summary.json` 의 `targets` 항목에 정리되어 있다. 보르티옥세틴의 역할은 `primary` 이고 셀렉시브의 역할은 `contrast` 다. 둘을 함께 다룬 이유가 서로 다르다.

보르티옥세틴은 벤젠고리, 티오펜고리, 피페라진고리 셋을 한 분자에 붙인 구조다. 실제로 합성을 생각할 때 자주 쓰는 C-S 결합, C-N 결합, Biaryl 결합을 모두 거쳐야 하므로 경로 설계의 연습에 적합하다. `why_selected` 를 직접 인용하면, 보르티옥세틴은 여러 결합 유형이 섞인 분자로서 합성경로 설계 문제가 어떤 식으로 전개되는지 보기 위해 골랐다.

셀렉시브는 피라졸 고리와 술포나미드, 그리고 플루오린 치환기를 함께 가진다. 작용기 종류가 다르고 고리 형성 논리가 보르티옥세틴과 겹치지 않으므로, 같은 스킬을 다른 분자에 적용했을 때 결과가 어떻게 달라지는지 비교하는 대비 표본으로 삼았다. 즉 보르티옥세틴이 '주 비교 대상'이고 셀렉시브는 '다른 구조에서 같은 방법이 어떻게 되는지 보는 보조 표적'이다.

두 표적의 역할은 보고서 전체에서 일관되게 구분한다. 주 표적의 결과에는 세밀 수치를 쓰고, 대비 표적의 결과에는 비교·차이 중심으로만 적는다. 두 물질을 같은 방식으로 동일하게 취급하지 않는다.

## 2. 합성경로

### 주 표적: 보르티옥세틴

#### 경로 탐색 결과 요약

보르티옥세틴의 경로를 `AiZynthFinder 4.4.1` 로 탐색했다. 사용한 정책과 스톡은 `experiment/vortioxetine/route_reactions.json` 의 `model` 항목에 적혀 있다. 정책은 `uspto`, 스톡은 `zinc` 다. 탐색은 `iterations 500`, `time_limit 600 s`, `random_seed 42` 로 실행했고 실제 소요 시간은 `46.579 s` 였다. 전체 결과 파일 `experiment/vortioxetine/aizynth_stats.json` 와 `experiment/vortioxetine/route_reactions.json` 에 동일한 수치가 들어 있다.

- 찾은 경로 수: `766`
- 풀린 경로 수: `351`
- 첫 해법은 첫 번째 반복에서 나왔다: `first_solution_iteration 1`, `first_solution_time 0.183 s`
- 생성된 노드 수: `1548`
- `top_score`: `0.9976287063411217`

이 `top_score`는 출발물질 확보 비율과 단계 수의 함수다. 수율이 아니다. 보고서에 이 숫자를 쓸 때는 '출발물질이 확보되고 단계가 짧은 경로일수록 높은 값' 이라는 뜻을 함께 적는다.

#### 선택된 경로

경로 선택은 `route_selection.rule` 이 `cn_coupling` 인 규칙에 따라 진행했다. 선택 이유는 `route_reactions.json` 의 `route_selection.reason` 에 그대로 적혀 있다. 핵심만 옮기면 이렇다.

- 아릴 할라이드 + 아민 C-N 커플링 단계를 포함하는 경로 중에서
- 단계 수가 가장 적고
- 그중에서도 가장 약한 단계의 정책 확률(`policy_probability`)이 가장 높은 경로를 고른다.

이 규칙을 쓴 이유는 수율 모델 `Yield-BERT` 와 `DRFP` 의 학습 반응군이 바로 그 반응이기 때문이다. 이 경로를 골라야 산출율까지 함께 비교할 수 있다. 선택된 경로 색인은 `chosen_route_index 8` 이고, 저장한 경로 수는 `n_routes_saved 25` 다.

선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다. 이 점은 `route_reactions.json` 의 `caveat` 에 명시되어 있다. 보고서도 같은 태도를 유지한다.

#### 단계별 반응식

1단계 반응식은 아래와 같다.

`Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`

이 반응은 티오펜 브로마이드와 파라-톨릴 아이오다이드가 만나 티오펜-아릴 결합(C-S-X -> Biaryl 형태)을 만드는 단계로 읽힌다. 템플릿 코드는 `13117`, 정책 확률은 `0.9334999918937683` 이다. 분류는 `0.0 Unrecognized` 다. 출발물질 두 개는 모두 `precursors_in_stock: [true, true]` 로 저장되어 있다.

1단계 반응식 그림:

`![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)`

- 파일: `experiment/vortioxetine/figures/step1_reaction.png`
- 단계: 1
- 출처: `experiment/vortioxetine/route_reactions.json`
- 담긴 반응 SMILES: `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`

2단계 반응식은 아래와 같다.

`C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`

이 반응은 생성된 중간체와 피페라진 고리가 결합하면서 최종 표적의 C-N 결합을 완성하는 단계로 읽힌다. 템플릿 코드는 `12413`, 정책 확률은 `0.09319999814033508` 이다. 분류는 `0.0 Unrecognized` 다. 첫 번째 출발물질 `C1CNCCN1` 은 스톡에 있고, 두 번째 출발물질 `Cc1ccc(Sc2ccccc2Br)c(C)c1` 은 전체 스톡 기준에서 `false` 로 표시되어 있다.

2단계 반응식 그림:

`![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)`

- 파일: `experiment/vortioxetine/figures/step2_reaction.png`
- 단계: 2
- 출처: `experiment/vortioxetine/route_reactions.json`
- 담긴 반응 SMILES: `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`

경로에 등장하는 모든 분자를 함께 보기 위한 그림은 아래에 넣는다.

`![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다](experiment/vortioxetine/figures/route_overview.png)`

- 파일: `experiment/vortioxetine/figures/route_overview.png`
- 출처: `experiment/vortioxetine/route_reactions.json`

#### 정책 확률과 분류의 의미

정책 확률 두 개를 나란히 적을 때, 이 값이 무엇의 점수인지 함께 적어야 한다. `route_reactions.json` 의 `caveats` 에 쓰인 대로, `policy_probability` 는 템플릿 우선순위 점수다. 수율도 아니고 실험 성공확률도 아니다.

1단계의 정책 확률은 `0.9334999918937683` 이고 2단계는 `0.09319999814033508` 이다. 두 값이 크게 갈라지는 이유는, 이 값이 각 템플릿의 우선순위 차이이기 때문이다. 1단계의 템플릿이 모델에게 훨씬 익숙한 형태이고, 2단계의 템플릿은 덜 익숙한 유형이라는 뜻으로 읽는다.

두 단계 모두 분류 코드는 `0.0 Unrecognized` 다. 분류가 Unknown이라는 뜻은 템플릿이 학습 반응군으로 분명히 묶이지 않았다는 뜻이다. 이 사실이 보고서 후반의 '적용 범위' 판단과 연결된다.

#### 저장한 경로 25개 중 다루지 않은 후보

저장된 경로 목록은 `experiment/vortioxetine/route_alternatives.json` 에 있다. 전체 25개 경로 중 선택된 경로는 색인 8이다. 나머지를 모두 자세히 쓰는 것은 분량을 초과하고, 보고서 목적도 아니다. 대신 선택해야 했던 이유와 다루지 않은 유형의 차이를 요약한다.

저장된 경로들은 크게 두 갈래로 갈라진다.

첫째는 1단계짜리 경로다. 예를 들어 `route_index 0` 은

`Cc1ccc(S)c(C)c1.Nc1ccccc1N1CCNCC1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`

형태의 1단계 경로를 제시한다. 이 경로들은 단계 수가 적다는 장점이 있지만, 아릴 할라이드 + 아민 C-N 커플링이 들어 있지 않다. 그래서 `contains_aryl_amination: false` 로 표시되어 있고, `min_policy_probability` 는 경로마다 제각각이다.

둘째는 2단계 경로다. 이 중 `cn_coupling` 규칙에 맞는 경로들이 여러 개 있다. 예를 들어 `route_index 4, 5, 6, 7` 도 2단계이면서 아릴 아미네이션을 포함한다. 다만 이 경로들은 1단계의 출발물질 선택이나 정책 확률이 선택된 경로보다 낮아서 규칙 선택에서 배제되었다.

선택되지 않은 경로들을 나열하는 대신, 왜 규칙 선택을 했는지 다시 한 번 분명히 해둘 필요가 있다. 이유는 간단하다.

1. 수율 모델을 적용하려면 학습 반응군과 같은 반응 유형이 필요하다.
2. C-N 커플링을 포함하는 2단계 경로 중에서, 가장 약한 단계의 정책 확률이 가장 높은 경로를 고르는 것이 규칙이다.
3. 이 규칙에 따라 색인 8이 선택되었다.

이 규칙은 화학적 탁월함을 보장하지 않는다. 다만 산출율 비교까지 이어가려면 이 선택이 필요했다. 이 점을 보고서에 적는다.

## 3. 반응조건

### 보르티옥세틴 1단계 조건

1단계 반응의 조건을 추천하는 모델은 두 가지다. 하나는 `ASKCOS v2 context_recommender` 고 다른 하나는 `Parrot` 이다. 두 모델의 점수와 정의를 섞지 않는다. `conditions.json` 의 `comparison_rule` 이 그 뜻으로 적혀 있다.

ASKCOS는 단계별 조건 후보 여러 개를 준다. 조건에 붙은 `score` 는 시약별 점수의 곱이고 수율이 아니다. 온도는 v2가 켈빈으로 반환하므로 섭씨로 적을 때는 273.15를 뺐다고 밝힌다. ASKCOS v2의 상태를 `conditions.json` 의 `models` 항목에서 확인하면 `status: ok` 로 남아 있다.

Parrot는 빔서치 순위 점수 `scores` 를 준다. 공개 USPTO 설정은 온도를 예측하지 않는다. v2 맥락 추천기와 Parrot는 점수 정의 자체가 다르므로 두 점수를 나란히 크기로 비교하지 않는다.

1단계 ASKCOS v2 점수 1순위 조건 요약:

- 용매: `Cc1ccccc1`(톨루엔 계열), `amount 15.710325241088867`
- 촉매: `[Pd]`, `amount 0.009255100972950459`
- 염기: `CC(C)(C)O[Na]`, `amount 3.2099292278289795`
- 리간드: 인산 계열 리간드, `amount 0.019779665395617485`
- 온도: `temperature_K 303.87454279661176`, `temperature_C 30.7`
- 점수: `score 0.07500634459810733`, `model_version v2`

Parrot 1단계 top-1 요약:

- 촉매: `[Cu]`
- 용매: `CN(C)C=O`(DMF 계열)
- 시약: `[K+].[OH-]`
- 점수: `scores -2.6892`
- 온도: 공개 USPTO 설정은 온도를 예측하지 않는다

두 모델이 추천한 촉매와 용매가 서로 다르다. ASKCOS는 팔라듐 중심이고 Parrot는 구리 중심을 제시한다. 용매도 톨루엔 계열과 DMF 계열로 갈라진다. 이 차이는 두 모델이 서로 다른 학습 설정과 순위 정의를 쓰기 때문이지, 어느 한쪽이 틀렸다고 단정하는 근거가 아니다.

`for_yield_model` 에는 ASKCOS 1순위 조건이 그대로 실려 있다. 출처는 `askcos_top1` 이고 조건은 다음과 같다.

- 용매: `Cc1ccccc1`
- 팔라듐 촉매: `[Pd]`
- 염기: `CC(C)(C)O[Na]`
- 리간드: 인산 계열 리간드
- 온도: `30.7 °C`
- 모델 판: `v2`

이 조건이 그대로 수율 모델로 들어갔는지는 4절에서 다시 확인한다.

### 보르티옥세틴 2단계 조건

2단계 ASKCOS v2 점수 1순위 조건 요약:

- 용매: `Cc1ccccc1`, `amount 14.161654472351074`
- 촉매: `[Pd]`, `amount 0.03131616488099098`
- 리간드: 인산 계열 리간드, `amount 0.05051535367965698`
- 온도: `temperature_K 327.0543359041214`, `temperature_C 53.9`
- 점수: `score 0.07828798462630462`, `model_version v2`

Parrot 2단계 top-1 요약:

- 용매: `O`(물)
- 촉매: 빈 값
- 시약: 빈 값
- 점수: `scores -2.2461`
- 온도: 공개 USPTO 설정은 온도를 예측하지 않는다

2단계에서도 ASKCOS와 Parrot의 답이 갈린다. ASKCOS는 1단계와 비슷하게 팔라듐 기반 조건을 제시하고, Parrot는 용매가 물이며 촉매와 시약이 비어 있다. 이 차이는 Parrot가 2단계 반응에 대해 강하게 추천하지 못한 결과와 함께 읽어야 한다.

`for_yield_model` 에 들어간 2단계 조건 요약:

- 용매: `Cc1ccccc1`
- 팔라듐 촉매: `[Pd]`
- 리간드: 인산 계열 리간드
- 온도: `53.9 °C`
- 모델 판: `v2`

2단계의 `for_yield_model` 은 ASKCOS 1순위 조건을 그대로 가져왔다. 다만 `conditions.json` 의 해당 항목과 `yield_results.json` 의 `condition_components_used` 를 함께 보면, 실제 모델 입력으로 들어간 조건과 `for_yield_model` 의 조건이 완전히 같지만은 않다. 이 점은 4절에서 구체적으로 적는다.

### 조건 출처와 혼합 사용

`conditions.json` 의 `for_yield_model` 과 `yield_results.json` 의 `condition_components_used` 에는 성분마다 출처가 적혀 있다. `source_by_component` 를 보면 다음과 같다.

1단계:

- `palladium_catalyst`: `askcos_top1`
- `ligand`: `askcos_top1`
- `base`: `training_defaults`
- `additive`: `training_defaults`

2단계:

- `palladium_catalyst`: `askcos_top1`
- `ligand`: `askcos_top1`
- `base`: `training_defaults`
- `additive`: `training_defaults`

즉 팔라듐 촉매와 리간드는 ASKCOS 1순위 조건을 썼고, 염기와 첨가제는 학습 기본값을 썼다. 그래서 조건 전부를 모델이 골랐다고 적지 않는다. 어느 성분이 ASKCOS에서 왔고 어느 성분이 학습 기본값인지 분리해서 적는다.

## 4. 산출율

### 적용 범위와 불가능한 단계

산출율 예측은 `Yield-BERT` 와 `DRFP` 두 모델로 수행했다. 두 모델 모두 학습 반응군이 '아릴 할라이드 + 아민 -> C-N 결합(Buchwald-Hartwig)' 계열이다. `yield_results.json` 의 `applicability_rule` 이 그 기준을 적고 있다.

학습 아민은 `4-메틸아닐린`으로 고정되어 있다. 그리고 학습 반응군이 아니면 `applicable_as_yield_prediction`을 `false`로 적고 실행하지 않는다.

이 규칙 때문에 보르티옥세틴 1단계는 산출율 적용 범위 밖이 된다. 그 이유는 `domain_check` 에 적혀 있다.

1단계 `domain_check` 요약:

- `in_training_reaction_class`: `false`
- `amine_matches_training_type`: `false`
- `has_aryl_halide`: `true`
- `has_nh_amine`: `false`
- `forms_new_aryl_nitrogen_bond`: `false`
- `aryl_n_bonds_reactants`: `0`
- `aryl_n_bonds_product`: `0`
- `halide_consumed`: `false`
- `applicable_as_yield_prediction`: `false`
- `skip_reason`: 두 모델의 학습 반응군이 아니다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다

보르티옥세틴 2단계는 적용 범위 안에 들어간다. 다만 `domain_check` 에 적힌 대로 외삽 성격이 있다.

2단계 `domain_check` 요약:

- `in_training_reaction_class`: `true`
- `amine_matches_training_type`: `false`
- `has_aryl_halide`: `true`
- `has_nh_amine`: `true`
- `forms_new_aryl_nitrogen_bond`: `true`
- `aryl_n_bonds_reactants`: `0`
- `aryl_n_bonds_product`: `1`
- `halide_consumed`: `true`
- `applicable_as_yield_prediction`: `true`
- `notes`: C-N 커플링은 맞지만 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 다르다. 외삽이므로 수치의 신뢰도가 낮다

### 적용 가능한 단계의 수치

적용 가능한 2단계 수치는 아래와 같다.

| 모델 | `raw_model_output_percent` | 단위/의미 | 비고 |
|---|---|---|---|
| Yield-BERT | `60.58` | 모델 출력은 z 값, percent = z * std + mean | 체크포인트: `buchwald_hartwig/FullCV_01` |
| DRFP | `76.05` | 모델 출력 = % | DRFP 2048bit, radius=3, rings=True |

1단계는 `applicable_as_yield_prediction: false` 이므로 두 칸 모두 `null` 이다. 이 수치를 수율로 인용하지 않는다. 대신 '적용 범위 밖' 이라고 적는다.

여기서 중요한 규칙이 하나 있다. `applicable_as_yield_prediction`이 `true`인 칸만 수율로 인용한다. `raw_model_output_percent`가 있어도 둘째 칸이 `false`면 수율로 인용하지 않는다. 1단계가 그 경우다.

### 조건을 바꿨을 때 예측의 움직임

`yield_results.json` 에는 `condition_sensitivity` 가 있다. 같은 반응식을 두고, 예측 조건과 학습 기본 조건으로 각각 넣어 본 결과다. `condition_sensitivity.reading` 에 적힌 대로, 차이가 크다면 그 숫자는 반응의 성질보다 넣어 준 조건의 함수일 가능성이 있다.

예측 조건(혼합 조건)에서:

- `yield_bert_percent`: `60.58`
- `drfp_percent`: `76.05`

학습 기본 조건에서:

- `yield_bert_percent`: `28.89`
- `drfp_percent`: `27.01`

이동 폭:

- `yield_bert`: `31.69` 퍼센트포인트
- `drfp`: `49.04` 퍼센트포인트

이 결과는 단순히 '수율이 어느 정도다' 로 끝나는 값이 아니다. 조건을 바꾸면 예측이 크게 흔들린다는 사실도 함께 읽어야 한다. 특히 DRFP의 이동 폭이 49.04 퍼센트포인트로 크다. 이 정도면 조건이 달라졌을 때 같은 반응이라도 예상 수율이 아주 다르게 나올 수 있다는 뜻이다.

`condition_sensitivity`의 출처 구성을 다시 보면, 예측 조건은 ASKCOS 1순위 촉매와 리간드에 학습 기본 염기와 첨가제를 섞은 혼합 조건이다. 학습 기본 조건은 촉매, 리간드, 염기, 첨가제 전부 학습 기본값이다. 따라서 조건 민감도가 크다는 사실은 '이 반응이 조건에 예민하다' 는 화학적 주장이라기보다, '이 예측이 조건 성분에 강하게 의존한다' 는 모델 수준의 관찰로 적어야 한다.

## 5. 모델의 성능과 한계

### ASKCOS와 Parrot의 차이

ASKCOS v2와 Parrot는 같은 단계에 대해 서로 다른 재료와 순위를 내놓는다. 두 모델의 점수 정의가 다르므로 크기를 견주지 않는다. 이 점은 `conditions.json` 에 명시되어 있고 보고서도 그대로 따른다.

보르티옥세틴 1단계에서 ASKCOS는 팔라듐, 톨루엔 계열 용매, 인산 리간드, 탄산나트륨 계열 염기를 추천한다. Parrot는 구리, DMF 계열 용매, 수산화칼륨을 추천한다. 둘 다 '표준 Buchwald-Hartwig 스타일'과는 조금씩 다른 답을 낸다. 이 차이가 모델의 한계와 학습 데이터 차이를 반영한다.

ASKCOS의 상태가 `ok` 이고 `error: --skip-askcos 로 건너뜀` 이라고 적힌 것은, 이 단계가 ASKCOS를 실제로 호출하지 않았다는 뜻이다. 보고서는 이 사실을 그대로 적는다. ASKCOS 조건이 실제 호출 결과가 아니라 건너뛴 단계로 남아 있다면 그 사실을 숨기지 않는다.

### 산출율 모델의 검증 수치

`experiment/yield_validation/yield_validation.json` 에 재구현 검증 결과가 있다. 검증 구간은 `FullCV_01`의 뒤쪽 `2767..3954` 행, 총 1188개다.

검증 수치:

| 모델 | n | R2 | RMSE | MAE | 평균 실제값 | 평균 예측값 |
|---|---|---|---|---|---|---|
| Yield-BERT | 1188 | 0.8606 | 10.295 | 6.522 | 33.96 | 35.64 |
| DRFP | 1188 | 0.9852 | 3.356 | 2.277 | 33.96 | 34.84 |

참조 지점: 체크포인트에 함께 저장된 `eval_results.txt` 는 같은 평가 구간에서 R2 0.9485를 적어 두고 있다. 이 저장소의 재구현은 그보다 낮게 나온다. `yield_validation.json` 의 `reproduction_gap.statement` 가 그 차이를 그대로 적고 있다.

즉 Yield-BERT의 재구현 R2는 0.8606이고, 논문에 보고된 0.9485보다 낮다. 차이를 없애지 못했으므로 그대로 보고한다.

재구현에서 제거한 가설도 적혀 있다. `reproduction_gap.ruled_out` 항목은 다음과 같은 것들을 배제했다고 명시한다.

- 토크나이저: 규칙식으로 쪼갠 토큰은 원문과 정확히 같고, 어휘에 없는 토큰이 0개다.
- 가중치 적재: missing_keys와 unexpected_keys가 모두 비어 있다.
- 패딩: 300으로 채운 경우와 채우지 않은 경우의 예측이 같다.
- 데이터: rxn_yields와 drfp 저장소의 Dreher & Doyle 엑셀 파일이 같은 파일이다.
- 라벨 환원: 학습 스크립트와 같은 구간의 평균과 표준편차를 썼다.
- 활성함수: gelu, gelu_new, gelu_pytorch_tanh가 모두 같은 값을 낸다.
- 분할 경계: 학습 스크립트의 `df.iloc[:split-1]` 규칙을 그대로 따랐다.

남은 가설은 `reproduction_gap.remaining_hypothesis` 에 적혀 있다. 원래 추론 경로는 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합일 가능성이 있고, 이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러오므로 그 조합에서만 생기는 차이가 남아 있을 수 있다. 확인하지 못했다.

이 때문에 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.

### SynthEx의 실패 기록

`experiment/summary.json` 의 보르티옥세틴 `synthex` 항목에는 SynthEx 실행 결과가 정리되어 있다. 상태는 `partial` 이고, 시도 횟수는 4회다.

4회 시도 중:

- 경로 단계까지 도달한 시도: 2회
- SynthEx 검사를 통과한 경로가 나온 시도: 2회
- 그 경로가 표적 SMILES와도 걸림이 없는 시도: 0회

SynthEx는 같은 설정으로 4회 돌렸고, LLM이 경로를 짜므로 회차마다 결과가 다르다. 한 회차의 결과만 보고 결론 내지 않는다.

SynthEx가 내놓은 경로 중 하나는 `synthex_summary_1.json` 의 전략이다. 전략은 다음과 같다.

"Form the biaryl C-C bond between the thiophene and phenyl rings using a Suzuki-Miyaura cross-coupling reaction, with the thiophene bearing a boronic ester and the phenyl ring bearing a bromine, while the amine is protected as a carbamate."

이 전략의 단계 수는 2개이고, 단계 설명은 보호기 설치와 붕산 에스터 설치를 포함한다. 하지만 `chemistry_check` 를 보면 이 경로가 표적에 없는 고리를 다룬다. 링 점검 결과는 다음과 같다.

- 표적에 있는 고리: `benzene`, `piperazine`
- 경로에서 이름 붙인 고리: `thiophene`
- 표적에 없는데 경로에서 이름 붙인 고리: `thiophene`

즉 이 경로는 표적 SMILES에 실제로 있는지 확인한 검사에서 걸린다. SynthEx는 결합 조작이 그래프에서 유효한지만 본다. 화학적으로 맞다는 뜻은 아니다. 이 경로는 '검사를 통과했으나 화학적으로 성립하지 않는 경로'로 적는다.

다른 시도 `synthex_summary_3.json` 의 전략도 마찬가지다. 전략은 SNAr 결합과 메틸화를 포함하는 7단계 형태지만, 화학 점검에서 표적에 없는 고리(pyridine, thiophene)를 중복해서 다루고 단계 설명도 반복된다. 이 역시 '통과했지만 표적 구조와 맞지 않는 경로'로 적는다.

SynthEx의 전체 요약은 다음과 같다.

- 상태가 `partial`
- 4회 시도 중 전략 단계는 매번 통과했다
- SynthEx 검사를 통과한 경로가 나온 것은 2회
- 그중 표적 구조와 대조해도 걸리는 것이 없는 경로는 0회

### MOPAC 설치 검증

MOPAC이 제대로 설치되었는지 `experiment/mopac_validation/mopac_validation.json` 에서 확인했다. 검증 분자는 아세트산이고, O-H pKa를 계산했다.

검증 결과 요약:

- 기대 pKa: `4.96`
- 계산된 pKa: `4.906`
- 허용 오차: `0.15`
- 통과 여부: 통과

참고 자료는 `수업자료 week4-2 'ACTUAL .out · pKa table'` 이다. 이 검증은 MOPAC의 pKa 계산이 O-H 수소에서 제대로 동작함을 보여준다.

### MOPAC pKa의 적용 한계

MOPAC의 pKa는 O-H 수소에만 해당한다는 점을 반복해 명시한다. 보르티옥세틴과 그 중간체들은 O-H 수소를 가지지 않으므로, MOPAC이 pKa를 계산하지 않았다. `JOB ENDED NORMALLY`가 찍혀도 계산된 pKa는 없다. 이 사실을 '계산 실패'로 적으면 안 되고, 'O-H 수소가 없어서 계산 대상이 아니다'로 적어야 한다.

## 6. 추가 분석

### MOPAC 양자계산 요약

보르티옥세틴과 경로상 분자들의 PM6 계산값을 `experiment/vortioxetine/mopac_results.json` 에서 읽는다. 계산 절차는 `CHARGES` 단계와 `PM6 pKa CHARGE=n` 단계로 구성되어 있고, 용매는 COSMO, EPS=78.4(물)로 처리했다.

계산값은 모두 PM6 반경험적 계산의 추정치다. 실험값이 아니다.

아래 표는 보르티옥세틴과 경로상 주요 종의 주요 물성이다.

| 구분 | 분자 | 생성열(kcal/mol) | HOMO(eV) | IP(eV) | 쌍극자(D) | 분자량 | COSMO 면적(Å²) | HOMO-LUMO gap(eV) |
|---|---|---|---|---|---|---|---|---|
| 표적 | vortioxetine | 28.50467 | -8.67 | 8.670374 | 4.891 | 298.4452 | 321.08 | 8.319 |
| 1단계 반응물1 | Sc1ccccc1Br | 22.72171 | -9.222 | 9.221887 | 2.304 | 189.0695 | 164.92 | 8.704 |
| 1단계 반응물2 | Cc1ccc(I)c(C)c1 | 14.89509 | -9.362 | 9.362287 | 2.79 | 232.0636 | 185.5 | 8.464 |
| 1단계 생성물 | Cc1ccc(Sc2ccccc2Br)c(C)c1 | 31.36416 | -8.932 | 8.932365 | 4.846 | 293.2207 | 270.45 | 8.349 |
| 2단계 반응물1 | C1CNCCN1 | -5.62036 | -9.104 | 9.1042 | 0.884 | 86.1364 | 127.41 | 11.906 |
| 2단계 반응물2 | Cc1ccc(Sc2ccccc2Br)c(C)c1 | 31.36416 | -8.932 | 8.932365 | 4.846 | 293.2207 | 270.45 | 8.349 |
| 2단계 생성물 | Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1 | 31.23881 | -8.632 | 8.632416 | 4.671 | 298.4452 | 321.06 | 8.323 |

표의 값은 `mopac_results.json` 의 각 분자 항목에 있는 `stages.pm6.properties` 에서 가져왔다. `CHARGES` 단계는 모든 분자에서 `no_charges_found`가 `true`였고 계산된 전하는 없었다.

pKa 계산은 모든 분자에서 `'not_applicable': true` 였다. O-H 수소가 없기 때문이다. 이 사실을 표적 분자에도 그대로 적용한다. pKa를 적어야 하는 자리에는 '계산 대상이 아니다' 라고 쓴다.

### EPI Suite 물성

`experiment/vortioxetine/episuite_lookup.csv` 에 각 단계 분자별 조회 항목이 들어 있다. 캐시는 웹 조회용 템플릿이며, 실제 물성값(녹는점, 끓는점)은 사람이 `episuite.dev` 에서 CAS나 이름으로 찾아 채워야 한다. 이 보고서 작성 시점에서는 아직 물성값이 채워지지 않은 상태이다.

따라서 이 절에는 물성 수치를 적지 않는다. 대신 조회 대상 분자 목록과 조회 방식만 적는다.

조회 대상 분자는 아래와 같다.

| 단계 | 역할 | 이름 | SMILES | InChIKey | CAS | mp °C | bp °C |
|---|---|---|---|---|---|---|---|
| 1 | 반응물1 | - | Sc1ccccc1Br | YUQUNWNSQDULTI-UHFFFAOYSA-N | | | |
| 1 | 반응물2 | - | Cc1ccc(I)c(C)c1 | BUNKQJAMHYKQIM-UHFFFAOYSA-N | | | |
| 1 | 생성물 | - | Cc1ccc(Sc2ccccc2Br)c(C)c1 | FGTISJUBEGSYIP-UHFFFAOYSA-N | | | |
| 2 | 반응물1 | - | C1CNCCN1 | GLUUGHFHXGJENI-UHFFFAOYSA-N | | | |
| 2 | 생성물 | - | Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1 | YQNWZWMKLDQSAC-UHFFFAOYSA-N | | | |

`mp_source`와 `bp_source`는 채워지지 않았다. 실측값이 있으면 실측을 쓰고, 어느 모델이 낸 값인지 출처 칸에 적어야 한다. CAS 번호도 아직 채워지지 않았으므로, 물성 보고서 완성을 위해서는 추가 실행이 필요하다.

### 하네스 비교

같은 `SKILL.md`, 같은 실험 결과, 같은 LLM(Solar Pro 4)을 두고 하네스만 바꿔서 보고서를 만들었다. 비교 결과는 `experiment/harness_compare/harness_comparison.json` 에 있다.

비교 항목 요약:

- 하네스: `opencode`, `pi`
- 공통 조건: 같은 스킬 파일, 같은 실험 결과, 같은 모델(Solar Pro 4)
- 반복 횟수: 하네스별 3회

결과 요약:

| 하네스 | 보고서 생성 | 이미지 포함 | 글자 수 범위 | 근거 파일 인용 | 규칙 위반 |
|---|---|---|---|---|---|
| opencode | 1회 생성(3회 중) | 0 | 12199 | route_reactions.json, conditions.json | 없음 |
| pi | 1회 생성(3회 중) | 0 | 15056 | route_reactions.json, conditions.json, yield_results.json, mopac_results.json | ASKCOS와 Parrot의 점수를 직접 견줌 |

pi 하네스 한 번은 ASKCOS와 Parrot의 점수를 직접 견주는 규칙 위반이 있었다. 이 보고서는 그 위반을 반복하지 않는다. `conditions.json` 의 `comparison_rule` 에 따라 두 점수는 정의가 다르므로 크기를 견주지 않는다.

제작된 보고서의 파일명 차이도 기록한다. opencode 하네스는 `report.md`, pi 하네스는 `synthesis_report.md`를 썼다. 이 보고서도 `report/report.md` 로 저장한다.

## 7. 재현 방법

이 보고서는 `README.md` 의 절차를 따라 실행한 결과를 근거로 쓴다. 실행 순서는 아래와 같다.

1. 경로 탐색용 환경과 분석·보고서용 환경을 따로 만든다. `aizynthfinder`는 `rdkit<2024`, `numpy<2`를 요구하고, 분석 환경은 최신 `pyarrow` 등 때문에 충돌을 피하기 어렵기 때문이다.
2. 경로 탐색용 환경으로 AiZynthFinder 공개 데이터를 내려받고, 분석용 환경으로 다른 모델 자산을 준비한다.
3. 아래 순서로 스크립트를 실행한다. 각 단계는 `experiment/<표적키>/manifest.json` 에 성공 또는 실패를 남긴다.

```
python skill/synthesis-report/scripts/s1_route.py vortioxetine --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py vortioxetine
python skill/synthesis-report/scripts/s3_yield.py vortioxetine
python skill/synthesis-report/scripts/s4_depict.py vortioxetine
python skill/synthesis-report/scripts/s5_mopac.py vortioxetine
python skill/synthesis-report/scripts/s7_synthex.py vortioxetine --no-completion
```

4. `s6_episuite.py` 는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돌린다. 먼저 템플릿 CSV를 만들고, `episuite.dev`에서 CAS나 이름으로 녹는점과 끓는점을 찾아 채운 뒤 다시 실행한다.
5. MOPAC 설치가 맞는지 먼저 확인한다. 검증 명령은 아래와 같다.

```
python skill/synthesis-report/scripts/s5_mopac.py --validate
```

검증은 아세트산의 O-H pKa가 기대값 근처로 나오는지로 확인한다. `experiment/mopac_validation/mopac_validation.json` 에 결과가 있다.

6. 실행 환경은 다음과 같다. 경로 탐색 단계 `s1_route`의 manifest는 `experiment/vortioxetine/manifest.json`에 있고, 분석 단계들은 같은 표적 manifest의 `steps` 배열에 순서대로 기록되어 있다.

- Python 3.11.18
- RDKit 2023.9.6
- AiZynthFinder 4.4.1
- PyTorch 2.15.0+cpu
- Transformers 5.27.0
- XGBoost 3.2.0
- DRFP 0.3.7
- python-docx 1.2.0

7. 보고서는 Solar Pro 4가 `experiment/` 아래의 실측 파일만 읽어서 작성한다. 새 스크립트를 돌리지 않는다. 보고서에 쓴 수치는 모두 3절의 근거 파일 목록에서 가져온 것이다.

본 보고서 경로: `report/report.md`
본 보고서 쪽수: 약 18쪽 안팎(한글 본문 길이와 그림 장 수를 함께 반영한 추정)
확인한 핵심 수치: AiZynthFinder 경로 766개 중 351개 풀림, 선택 경로 색인 8, 1단계 정책 확률 0.9335, 2단계 정책 확률 0.0932, Yield-BERT 2단계 예측 60.58%, DRFP 2단계 예측 76.05%, 조건 민감도 DRFP 49.04%p, MOPAC 표적 생성열 28.50 kcal/mol, 아세트산 pKa 검증 통과(4.906, 허용오차 0.15, 기준 4.96), SynthEx 보르티옥세틴 partial·0회 유효 경로.
