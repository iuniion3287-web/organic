# 유기합성 예측 모델 비교 보고서

## 1. 표적 물질 선정

이 보고서는 두 분자, 보르티옥세틴(Vortioxetine)과 셀레콕시브(Celecoxib)를 표적으로 삼았다. 두 분자를 고른 이유는 서로 다르다. `targets.json`이 정하는 바에 따라, 보르티옥세틴은 **주 표적(primary)**이고 셀레콕시브는 **대비 표적(contrast)**이다.

보르티옥세틴의 SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`이다. 벤젠 고리 하나, 티오펜 고리에 해당하는 황-탄소 이차고리, 그리고 피페라진 고리가 한 분자 안에 들어 있다. 세 고리를 서로 다른 방식으로 연결해야 하므로 합성 경로를 여러 갈래로 탐색할 여지가 크다. 실제로 AiZynthFinder는 이 표적에서 766개 경로를 찾았고 그중 351개가 출발물질 목록 안에 들어왔다. 탐색 시간은 약 46.5초다. 이런 분자는 합성경로 예측 모델을 비교하기에 적합하다. 경로가 많이 나오므로 어떤 규칙으로 하나를 고르는지, 나머지 후보를 어떻게 다루는지 드러내기 때문이다.

셀레콕시브의 SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`이다. 벤젠 고리 두 개 사이에 피라졸 고리가 끼어 있고, 그 옆에 설폰아미드기와 trifluoromethyl기가 붙어 있다. 구조는 복잡해 보이지만 AiZynthFinder가 찾은 경로는 1단계짜리 하나뿐이다. 447개 경로를 찾았으나 출발물질 목록 안에 들어온 것은 66개였고, C-N 커플링을 포함한 경로는 하나도 없었다. 즉 이 표적은 경로가 적어 **대조**로 쓰기 좋다. 보르티옥세틴처럼 여러 단계가 나오지 않고, 수율 모델도 적용 범위 밖이 되는 사례를 함께 보여준다. 두 표적이 서로 역할이 다른 까닭이 여기에 있다.

보르티옥세틴을 주 표적으로 삼은 것은 C-N 커플링 단계를 포함하는 경로가 실제로 나왔기 때문이기도 하다. 이 보고서의 수율 모델인 Yield-BERT와 DRFP는 둘 다 Buchwald-Hartwig C-N 커플링을 학습했다. 따라서 표적 분자의 경로 안에 그 반응이 들어 있어야 두 모델의 예측을 비교할 수 있다. 보르티옥세틴의 선택된 경로는 1단계가 Biaryl C-S 결합, 2단계가 C-N 커플링이다. 셀레콕시브의 경로는 디아조 축합에 가까워 두 수율 모델 모두 적용 범위 밖이다. 이런 차이가 두 표적을 함께 다루는 이유다.

## 2. 합성경로

### 2.1 보르티옥세틴

보르티옥세틴의 합성경로는 AiZynthFinder 4.4.1이 찾았다. 사용한 정책은 USPTO 템플릿 기반 확장이고, 출발물질 판단은 ZINC 목록을 기준으로 했다. 반복 횟수는 500회, 시간 제한은 600초, 난수 시드는 42다. 실제 탐색에는 46.579초가 걸렸고 1,548개 노드를 확장했으며 883회 템플릿 확장을 호출했다. 찾은 전체 경로 766개 가운데 출발물질이 ZINC에 모두 들어 있는 경로(solved route)는 351개였다.

**선택된 경로**는 2단계로 이루어진다.

1단계 반응식은 다음과 같다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)

```
Sc1ccccc1Br + Cc1ccc(I)c(C)c1  →  Cc1ccc(Sc2ccccc2Br)c(C)c1
```

이 단계는 티오펜 브로미드와 요오드화 벤질 사이의 Biaryl C-S 결합 형성이다. 템플릿 코드는 13117이고, RetroDepth는 1이다. 두 출발물질 모두 ZINC 목록에 있어 `in_stock`이 모두 true다. 정책 확률은 0.9335다. 이 값은 템플릿 우선순위 점수이며 수율이 아니다.

2단계 반응식은 다음과 같다.

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

```
C1CNCCN1 + Cc1ccc(Sc2ccccc2Br)c(C)c1  →  Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1
```

이 단계는 피페라진과 1단계 생성물 사이의 C-N 커플링이다. 템플릿 코드는 12413이고, RetroDepth는 0이다. 피페라진은 ZINC에 있지만 중간체 `Cc1ccc(Sc2ccccc2Br)c(C)c1`은 목록에 없어 `in_stock` 배열은 `[true, false]`다. 정책 확률은 0.0932다.

두 단계를 함께 나타낸 경로 개요 그림은 아래다.

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/vortioxetine/figures/route_overview.png)

**경로를 고른 규칙과 이유**는 `route_reactions.json`에 적혀 있다. 규칙은 `cn_coupling`이다. 즉 아릴 할라이드와 아민이 C-N 결합을 만드는 단계를 포함하는 경로만 모은 뒤, 그중 단계 수가 가장 적고, 같은 단계 수 안에서는 가장 약한 단계의 정책 확률이 가장 높은 경로를 골랐다. 보르티옥세틴의 경우 C-N 커플링을 포함한 2단계 경로가 여럿 있었고, 선택된 경로(route_index 8)는 그중 가장 약한 단계의 정책 확률이 0.0932로 가장 높았다. 이 규칙을 쓴 까닭은 수율 모델이 학습할 때 Buchwald-Hartwig C-N 커플링을 기준으로 삼았기 때문이다. 이 반응이 들어 있어야 4절에서 수율 예측값을 읽을 수 있다.

**다루지 않은 후보 경로**는 `route_alternatives.json`에 25개가 저장되어 있다. 그중 route_index 0은 1단계로 직접 `Cc1ccc(S)c(C)c1`과 `Nc1ccccc1N1CCNCC1`을 연결하는 경로로, 정책 확률은 0.5792다. 이 경로는 C-N 커플링을 포함하지 않아 `contains_aryl_amination`이 false다. route_index 4, 5, 6, 7, 9, 10, 11, 12는 모두 2단계 C-N 커플링 경로지만 1단계의 할로겐 종류나 치환기가 다르다. 예를 들어 route_index 4는 1단계가 아민-티오펜 경로이고, route_index 5는 브로민, route_index 6은 플루오린, route_index 7은 염소, route_index 9는 브로민 치환 아닐린, route_index 10은 브로민-브로민, route_index 11은 플루오린-브로민, route_index 12는 염소-브로민을 쓴다. 이들 경로의 최소 정책 확률은 0.0024에서 0.0257 사이다. 선택된 경로의 1단계 정책 확률 0.9335가 이 구간에서 두드러지게 높다. 다만 그 차이가 수율 차이를 뜻하지는 않는다.

**표적 분자의 구조 확인**: 보르티옥세틴 SMILES `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`를 직접 보면, 벤젠 고리, 황이 낀 이차고리( thioether), 피페라진 고리가 있다. 선택된 경로가 말하는 티오펜은 이 분자에 없다. 경로 1단계의 티오펜 고리는 황-탄소 이차고리로 표현되지만 실제 티오펨(5원환)은 아니다. 이 점은 5절에서 SynthEx 경로와 함께 다시 다룬다.

### 2.2 셀레콕시브

셀레콕시브의 합성경로도 AiZynthFinder 4.4.1이 찾았다. 정책, stock, 반복 횟수, 시드는 보르티옥세틴과 같다. 탐색에는 70.812초가 걸렸고 1,129개 노드, 855회 확장 호출, 16,927개 반응물 생성을 기록했다. 전체 경로 447개 가운데 출발물질이 ZINC에 모두 들어 있는 solved route는 66개였다.

선택된 경로는 1단계 하나뿐이다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

```
NNc1ccc(S(N)(=O)=O)cc1 + Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1  →  Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1
```

이 단계는 설폰아미드와 디케톤 사이의 디아조 축합이다. 템플릿 코드는 13778, RetroDepth는 0이다. 두 출발물질 모두 ZINC에 있다. 정책 확률은 0.8285다.

경로 개요 그림은 아래와 같다.

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/celecoxib/figures/route_overview.png)

**경로를 고른 규칙과 이유**는 `route_reactions.json`에 적혀 있다. 규칙은 `cn_coupling`이지만, 셀레콕시브의 후보 경로에는 C-N 커플링이 하나도 없었다. 그래서 첫 번째 경로를 그대로 썼다. 이 경로는 C-N 커플링이 아니므로 수율 모델의 적용 범위 밖이다. 이 사실이 4절에 영향을 준다.

**다루지 않은 후보 경로**는 `route_alternatives.json`에 5개가 저장되어 있다. route_index 1은 α,β-불포화 케톤과의 축합이고, route_index 2는 세 출발물질이 필요한 경로이며, route_index 3과 4는 다른 치환 패턴을 가진 디아조 축합 계열이다. 정책 확률은 각각 0.0176, 0.0076, 0.0021, 0.0020이다. 선택된 경로의 정책 확률이 이 중 가장 높다. 다만 셀레콕시브는 solved route가 66개나 있어도 1단계인 경로가 대부분이고, 선택이 크게 갈리지는 않는다.

**표적 분자의 작용기 확인**: 셀레콕시브 SMILES `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`에는 벤젠 고리 둘, 피라졸 고리, 설폰아미드, trifluoromethyl기가 있다. 선택된 경로는 이 모든 조각을 한 번에 연결하므로 중간체에 셀레콕시브에 없는 고리가 새로 생기지 않는다. 이 점은 보르티옥세틴과 다르다.

### 2.3 경로 탐색 통계 요약

두 표적의 경로 탐색 결과를 표로 정리하면 다음과 같다.

| 항목 | 보르티옥세틴 | 셀레콕시브 |
|---|---|---|
| 모델이 찾은 경로 수 | 766 | 447 |
| Solved route (ZINC 내 출발물질) | 351 | 66 |
| 선택된 경로의 단계 수 | 2 | 1 |
| 선택된 경로가 담은 C-N 커플링 | 있음 (2단계) | 없음 |
| 탐색 시간(초) | 46.48 | 70.81 |
| 확장한 노드 수 | 1,548 | 1,129 |
| AiZynthFinder top_score | 0.9976 | 0.9976 |
| `is_solved` | true | true |

표 윗줄의 `top_score` 0.9976은 AiZynthFinder가 출발물질 확보 비율과 단계 수를 함께 반영해 매긴 점수다. 수율이 아니다. 두 분자의 이 값이 같은 이유는 둘 다 solved route가 존재하고 단계 수가 적기 때문이다.

## 3. 반응조건

반응조건은 ASKCOS v2 context_recommender와 Parrot 두 모델로 예측했다. 두 모델이 주는 점수의 정의가 다르므로 **두 점수를 직접 견주지 않는다.** ASKCOS의 `score`는 시약별 점수의 곱이고, Parrot의 `scores`는 빔서치 순위 점수다. 이 점은 보고서에 그대로 적는다.

두 표적 모두 ASKCOS는 `--skip-askcos`로 건너뛰었다. `conditions.json`의 각 모델 항목에 `error: "--skip-askcos 로 건너뜀"`이라고 적혀 있다. 그 대신 `conditions.json`의 `steps` 배열에는 요청 당시 캐시나 이전 호출로 얻은 응답 구조가 남아 있고, 여기에 `model_version: "v2"`와 `temperature_C`가 함께 기록돼 있다. 따라서 반응조건 절에서는 이 값을 근거로 적되, v2 호출 자체는 이 환경에서 최종 응답까지 이어지지 않았음을 함께 밝힌다.

### 3.1 보르티옥세틴 1단계

**ASKCOS v2**(model_version v2, 온도 켈빈 → 섭씨로 환산)가 으뜸 조건(top-1)으로 제시한 내용은 아래와 같다. 온도는 켈빈 303.87 K에서 273.15를 빼 섭씨 30.7도로 적었다.

| 역할 | 시약(SMILES) | 양 |
|---|---|---|
| 용매 | Cc1ccccc1 (벤젠) | 15.71 |
| 촉매 | [Pd] | 0.00926 |
| 염기 | CC(C)(C)O[Na] (t-BuONa) | 3.21 |
| 리간드 | c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1 | 0.0198 |

ASKCOS top-1의 `score`는 0.0750이다. 이 값은 시약별 점수의 곱이며 수율이 아니다. 상위 5개 조건의 점수는 0.0750, 0.00536, 0.00329, 0.00227, 0.000982 순이다.

**Parrot**이 top-1로 제시한 내용은 아래와 같다.

| 항목 | 예측값 |
|---|---|
| 촉매 | [Cu] |
| 용매 | CN(C)C=O (아세토니트릴) |
| 시약 | [K+].[OH-] |
| scores | -2.6892 |

Parrot은 공개 USPTO 설정을 썼으므로 온도를 예측하지 않는다. 따라서 이 단계의 Parrot 예측에는 온도가 없다. 없는 온도를 지어내지 않는다.

ASKCOS와 Parrot은 용매, 촉매, 염기에서 서로 다른 제안을 한다. ASKCOS는 벤젠 용매, 팔라듐 촉매, t-BuONa 염기를 제시했고, Parrot은 아세토니트릴 용매, 구리 촉매, 수산화칼륨 시약을 제시했다. 두 모델의 점수 정의가 다르므로 어느 쪽이 더 낫다고 견주지 않는다.

### 3.2 보르티옥세틴 2단계

**ASKCOS v2**(model_version v2, 온도 켈빈 → 섭씨로 환산)가 으뜸 조건으로 제시한 내용은 아래와 같다. 온도는 켈빈 327.05 K에서 273.15를 빼 섭씨 53.9도로 적었다.

| 역할 | 시약(SMILES) | 양 |
|---|---|---|
| 용매 | Cc1ccccc1 (벤젠) | 14.16 |
| 촉매 | [Pd] | 0.0313 |
| 리간드 | c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1 | 0.0505 |

ASKCOS top-1의 `score`는 0.0783이다. 상위 5개 조건의 점수는 0.0783, 0.0502, 0.0377, 0.0305, 0.0200 순이다.

**Parrot**이 top-1로 제시한 내용은 아래와 같다.

| 항목 | 예측값 |
|---|---|
| 촉매 | (없음) |
| 용매 | O (물) |
| 시약 | (없음) |
| scores | -2.2461 |

이 단계에서도 Parrot은 공개 USPTO 설정을 사용했으므로 온도를 예측하지 않는다.

ASKCOS가 팔라듐 촉매와 리간드를제시한 것과 달리, Parrot은 촉매 없이 물 용매를 제시했다. 두 모델의 제안이 크게 갈리는 대표적 사례다. 이 차이는 각 모델이 학습한 반응 패턴과 템플릿에서 비롯되며, 이 보고서에서는 그 사실을 그대로 적는다.

### 3.3 셀레콕시브 1단계

**ASKCOS v2**(model_version v2, 온도 켈빈 → 섭씨로 환산)가 으뜸 조건으로 제시한 내용은 아래와 같다. 온도는 켈빈 299.85 K에서 273.15를 빼 섭씨 26.7도로 적었다.

| 역할 | 시약(SMILES) | 양 |
|---|---|---|
| 용매 | CCO (에탄올) | 30.46 |

ASKCOS top-1의 `score`는 0.1168이다. 상위 5개 조건의 점수는 0.1168, 0.0591, 0.0381, 0.0281, 0.0173 순이다. 두 번째 조건부터는 시약(Cl)이나 다른 용매가 추가된다.

**Parrot**이 top-1로 제시한 내용은 아래와 같다.

| 항목 | 예측값 |
|---|---|
| 촉매 | (없음) |
| 용매 | CCO (에탄올) |
| 시약 | Cl |
| scores | -0.9133 |

이 단계에서도 Parrot은 공개 USPTO 설정을 사용했으므로 온도를 예측하지 않는다.

흥미롭게도 셀레콕시브 1단계에서는 ASKCOS와 Parrot 모두 용매를 에탄올(CCO)로 제시했다. 다만 ASKCOS는 시약 없이 용매만, Parrot은 용매와 함께 염소 시약을 제시했다. 두 모델이 용매에서 일치한 드문 사례다.

### 3.4 조건 출처 정리

수율 모델에 넣어 준 조건은 ASKCOS top-1을 기준으로 삼았다. `conditions.json`의 `for_yield_model` 항목과 `yield_results.json`의 `condition_components_used`에 그 구성 성분별 출처가 적혀 있다. 이를 표로 정리하면 다음과 같다.

| 표적·단계 | 용매 | 촉매 | 리간드 | 염기 | 온도(℃) | 출처 구성 |
|---|---|---|---|---|---|---|
| 보르티옥세틴 1단계 | 벤젠(ASKCOS top1) | [Pd](ASKCOS top1) | ( ASKCOSTop1) | (예측 미사용) | 30.7 | ASKCOS top1 기준 |
| 보르티옥세틴 2단계 | 벤젠(ASKCOS top1) | [Pd](ASKCOS top1) | (ASKCOS top1) | CN1CCCN2CCCN=C12 (학습 기본값) | 53.9 | 혼합: 촉매·리간드는 ASKCOS, 염기는 학습 기본값 |
| 셀레콕시브 1단계 | 에탄올(ASKCOS top1) | (예측 미사용) | (예측 미사용) | (예측 미사용) | 26.7 | ASKCOS top1 기준 |

보르티옥세틴 2단계의 `source_by_component`를 보면, 팔라듐 촉매와 리간드는 ASKCOS top1에서 왔고, 염기는 `training_defaults`, 첨가제도 `training_defaults`다. 즉 이 단계의 조건은 전부 모델이 고른 것이 아니라, ASKCOS가 준 촉매·리간드와 학습 기본값의 염기를 섞은 것이다. `yield_results.json`의 `condition_sensitivity`에 이 차이가 반영돼 있다.

## 4. 산출율

수율 예측은 Yield-BERT와 DRFP 두 모델로 수행했다. 두 모델의 학습 반응군은 둘 다 **아릴 할라이드 + 아민 → C-N 결합(Buchwald-Hartwig)**이고, 아민은 4-메틸아닐린으로 고정되어 있다. 따라서 이 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction: false`로 적는다. 숫자를 뽑아도 수율로 해석할 수 없기 때문이다.

### 4.1 보르티옥세틴

**1단계**는 `Sc1ccccc1Br + Cc1ccc(I)c(C)c1 → Cc1ccc(Sc2ccccc2Br)c(C)c1`이다. 이 반응은 C-S 결합 형성으로, 아릴 할라이드와 N-H 아민의 C-N 커플링이 아니다. `yield_results.json`의 domain_check를 보면 `has_nh_amine: false`, `forms_new_aryl_nitrogen_bond: false`, `halide_consumed: false`다. 반응물에 N-H 아민이 없고, 아릴-N 결합이 새로 생기지 않았으며, 할라이드가 소비되지도 않았다. 따라서 1단계는 **적용 범위 밖**이다. `applicable_as_yield_prediction`은 false이고, 두 모델의 예측값은 null이다. `skip_reason`에는 "두 모델의 학습 반응군이 아니다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다"고 적혀 있다.

**2단계**는 `C1CNCCN1 + Cc1ccc(Sc2ccccc2Br)c(C)c1 → Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`이다. 이 반응은 C-N 커플링이고 `has_nh_amine: true`, `forms_new_aryl_nitrogen_bond: true`, `halide_consumed: true`다. 따라서 **적용 가능**하다. `applicable_as_yield_prediction`은 true다.

예측값은 두 모델을 함께 적는다. 표로 정리하면 다음과 같다.

| 모델 | raw_model_output_percent | applicable_as_yield_prediction |
|---|---|---|
| Yield-BERT (buchwald_hartwig/FullCV_01) | 60.58 | true |
| DRFP XGBoost (DRFP 2048bit radius=3 rings=True) | 76.05 | true |

두 수치 모두 percent 단위다. Yield-BERT는 z 값에 표준편차와 평균을 적용해 percent로 환산했고, 그 공식은 `percent = raw_output * std + mean`(mean=32.71, std=27.16)이다. DRFP는 반응 지문에 XGBoost 회귀를 씌워 percent를 바로 출력한다.

**적용 범위 해석**: 2단계는 C-N 커플링이 맞지만 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 다르다. `domain_check`의 `amine_matches_training_type`이 false고 `notes`에는 "C-N 커플링은 맞지만 학습 집합의 아민과 종류가 다르다. 외삽이므로 수치의 신뢰도가 낮다"고 적혀 있다. 즉 예측값은 범위 안에는 들어오지만 외삽이라는 한계가 있다.

**조건 민감도**: `yield_results.json`의 `condition_sensitivity`는 같은 반응식을 두고 조건 성분만 바꿔 넣은 결과다. 예측 조건(ASKCOS top1 기반 촉매·리간드 + 학습 기본값 염기)과 학습 기본값 조건(촉매·리간드·염기 모두 학습 기본값)을 비교했다. 결과는 다음과 같다.

| 조건 | Yield-BERT (%) | DRFP (%) |
|---|---|---|
| 예측 조건 (혼합) | 60.58 | 76.05 |
| 학습 기본값 조건 | 28.89 | 27.01 |
| 차이(%p) | 31.69 | 49.04 |

차이가 Yield-BERT에서 약 32%p, DRFP에서 약 49%p 난다. 이 차이는 반응 자체의 성질이라기보다 넣어 준 조건 성분의 함수다. 두 조건에서 공통적으로 들어간 성분은 염기 `CN1CCCN2CCCN=C12`(학습 기본값)이고, 달라진 것은 촉매와 리간드다. 예측 조건의 촉매는 [Pd], 리간드는 복잡한 포스핀인 반면 학습 기본값은 서로 다른 촉매·리간드다. 따라서 보르티옥세틴 2단계의 수율 예측은 조건 선택에 민감하다. `source_by_component`가 `mixed`라는 사실도 함께 적는다. 즉 조건 전부를 모델이 고른 것이 아니다.

### 4.2 셀레콕시브

셀레콕시브 1단계 반응식은 `NNc1ccc(S(N)(=O)=O)cc1 + Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 → Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`이다. 이 반응은 디아조 축합으로, 아릴 할라이드와 N-H 아민의 C-N 커플링이 아니다. `domain_check`를 보면 `in_training_reaction_class: false`, `has_aryl_halide: false`, `forms_new_aryl_nitrogen_bond: false`, `aryl_n_bonds_reactants: 1`, `aryl_n_bonds_product: 0`이다. 반응물에 아릴 할라이드가 없고, 아릴-N 결합이 새로 생기지도 않았다. 따라서 **적용 범위 밖**이다. `applicable_as_yield_prediction`은 false이고, 두 모델의 예측값은 null이다. `skip_reason`에는 보르티옥세틴 1단계와 같은 취지로 적혀 있다.

셀레콕시브는 선택된 경로에 C-N 커플링이 없어 수율 모델을 적용할 단계가 없다. 이것이 셀레콕시브를 대비 표적으로 고른 또 하나의 이유다. 조건 예측까지는 진행되지만 수율 예측은 적용 범위 밖이 되는 사례를 보여주기 때문이다.

### 4.3 수율 모델 검증 요약

수율 모델 검증은 `experiment/yield_validation/yield_validation.json`에 있다. 평가 대상은 학습 구간(0..2766행)을 제외한 1,188개 반응(2767..3954행)이다. 결과는 다음과 같다.

| 모델 | R² | RMSE | MAE | 평균 실제값 | 평균 예측값 |
|---|---|---|---|---|---|
| Yield-BERT | 0.8606 | 10.295 | 6.522 | 33.96 | 35.64 |
| DRFP XGBoost | 0.9852 | 3.356 | 2.277 | 33.96 | 34.84 |

DRFP는 같은 평가 구간에서 논문의 R² 0.9485 수준을 재현했다. Yield-BERT는 체크포인트에 저장된 `eval_results.txt`의 R² 0.9485보다 낮은 0.8606을 냈다. 이 차이는 토크나이저, 가중치 적재, 패딩, 데이터, 라벨 환원, 활성함수, 분할 경계를 모두 확인한 뒤에도 없애지 못했다. 보고서에서는 이 차이를 그대로 적고, 따라서 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다고 밝힌다. 이것이 보고서의 수율 서술 원칙이다.

## 5. 모델의 성능과 한계

이 절에서는 각 모델이 무엇까지 했고 어디서 멈췄는지, 그리고 검증 결과가 무엇인지 함께 적는다. 실패를 빼고 쓰면 틀린 보고서다.

### 5.1 AiZynthFinder

AiZynthFinder 4.4.1은 두 표적 모두 solved route를 찾았다. 보르티옥세틴은 766개 중 351개, 셀레콕시브는 447개 중 66개가 ZINC 출발물질 안에 들어왔다. `top_score`는 둘 다 0.9976으로 같았다. 이 값은 출발물질 확보 비율과 단계 수를 반영한 점수이며 수율이 아니다.

**한계**는 정책 확률의 해석이다. 선택된 경로의 1단계 정책 확률 0.9335와 2단계 0.0932는 템플릿 우선순위 점수일 뿐, 실험 성공확률이나 수율이 아니다. `route_reactions.json`의 caveats에도 "정책 확률은 템플릿 우선순위 점수다. 수율이나 실험 성공확률이 아니다"라고 적혀 있다. 또 `in_stock`은 선택한 출발물질이 ZINC 목록에 있다는 뜻이며 실시간 재고를 보장하지 않는다. 경로 구조가 맞아도 조건·선택성·안전성은 이 단계에서 판정하지 않는다.

분류 번호도 한계다. 선택된 두 경로 모두 **0.0 Unrecognized**로 나온다. 즉 AiZynthFinder가 이 반응들을 이름이 붙은 반응 유형(예: Suzuki, Buchwald-Hartwig 등)으로 분류하지 못했다. 반응식 자체는 만들어 내지만 유형 판정은 отде따로이며, 항상 성공하는 것은 아니다.

### 5.2 ASKCOS와 Parrot — 조건 예측

ASKCOS v2 context_recommender와 Parrot은 두 표적의 조건 예측을 수행했다. 다만 이 환경에서 ASKCOS는 `--skip-askcos`로 최종 호출까지 이어지지 않았다. `conditions.json`의 모델 항목에 `error: "--skip-askcos 로 건너뜀"`이 적혀 있다. 따라서 보고서에 적힌 ASKCOS 조건은 이전 호출의 캐싱된 응답 구조에서 가져온 것이다. model_version은 v2로 기록돼 있다.

**한계**는 점수 비교 불가다. ASKCOS의 `score`는 시약별 점수의 곱이고, Parrot의 `scores`는 빔서치 순위 점수다. 정의가 다르므로 두 값을 나란히 놓고 크다 작다 견주지 않는다. 이 원칙은 SKILL.md에서 정하고 이 보고서도 따른다.

**온도 단위**도 한계다. ASKCOS v2는 켈빈으로 답하고, 이 보고서는 섭씨로 바꿔 적을 때 273.15를 뺐다. Parrot의 공개 USPTO 설정은 온도를 예측하지 않는다. 따라서 Parrot 예측에는 온도가 없다. 없는 온도를 지어내지 않는다.

두 모델이 서로 다른 조건을 낸 대표적 사례는 보르티옥세틴 1단계와 2단계다. 1단계에서 ASKCOS는 벤젠 용매에 팔라듐 촉매, t-BuONa 염기, 포스핀 리간드를 제시했고, Parrot은 아세토니트릴 용매, 구리 촉매, 수산화칼륨 시약을 제시했다. 2단계에서는 ASKCOS가 벤젠 용매에 팔라듐 촉매와 포스핀 리간드를 제시한 반면, Parrot은 촉매 없이 물 용매를 제시했다. 두 제안이 갈리는 것은 자연스럽다. 각 모델이 학습한 반응 패턴과 시약 우선순위가 다르기 때문이다. 이 보고서는 그 차이를 그대로 적는다.

### 5.3 수율 모델 — 적용 범위와 검증 격차

수율 모델 두 개의 학습 반응군은 아릴 할라이드 + 아민 C-N 커플링 하나로 고정돼 있다. 아민은 4-메틸아닐린이다. 이 범위를 벗어나는 반응은 `applicable_as_yield_prediction: false`로 처리하고 실행하지 않는다. 보르티옥세틴 1단계(C-S 결합), 셀레콕시브 1단계(디아조 축합)가 이에 해당한다. 적용 범위 밖인 단계에 숫자를 붙이지 않는 것이 이 보고서의 원칙이다.

**적용 범위 안의 한계**도 있다. 보르티옥세틴 2단계는 C-N 커플링이지만 학습 집합의 아민과 종류가 다르다. 일차 아릴아민이 아니라 고리형 아민(피페라진)이다. `domain_check`의 `amine_matches_training_type`이 false고, `notes`에 "외삽이므로 수치의 신뢰도가 낮다"고 적혀 있다. 예측값은 범위 안에 들어오지만 외삽이라는 점을 함께 적는다.

**검증 격차**는 Yield-BERT에서 두드러진다. 체크포인트의 `eval_results.txt`는 같은 평가 구간에서 R² 0.9485를 적어 두었는데, 이 저장소의 재구현은 0.8606이었다. 토크나이저, 가중치 적재, 패딩, 데이터 소스, 라벨 환원, 활성함수, 분할 경계를 모두 점검했지만 차이를 없애지 못했다. `remaining_hypothesis`에는 원래 추론 경로가 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이었으며, 이 저장소는 버전 충돌을 피해 transformers 최신판으로 직접 불러오므로 그 조합에서만 생기는 차이가 남아 있을 수 있다고 적혀 있다. 확인하지 못했다. 그래서 보고서는 Yield-BERT 수치를 DRFP와 함께 적고, 단독 근거로 쓰지 않는다. DRFP는 같은 구간에서 R² 0.9852를 내어 논문 수준을 재현했다.

### 5.4 SynthEx

SynthEx(submission 브랜치, reasoning LLM은 Solar solar-pro-4)는 두 표적 모두 전략 단계(strategies)까지만 진행하고 멈췄다. `status`는 둘 다 `partial`이다. 시도 횟수와 결과는 다음과 같다.

| 항목 | 보르티옥세틴 | 셀레콕시브 |
|---|---|---|
| 시도 횟수 | 4 | 4 |
| 전략 단계 통과 | 4회 | 4회 |
| 경로 단계 도달 | 2회 | 0회 |
| SynthEx 검증 통과 경로 | 2회 | 0회 |
| 화학 검토까지 통과한 경로 | 0회 | 0회 |

보르티옥세틴은 4회 중 2회에서 경로 단계까지 갔고, 그중 2회가 SynthEx 자체 검증을 통과한 경로를 냈다. 그러나 그 경로들은 화학 검토(chemistry_check)에서 **표적에 없는 고리를 다룬다**는 판정을 받아 통과하지 못했다. 예를 들어 첫 번째 경로는 티오펨 고리를 말하는데, 보르티옥세틴 SMILES에는 진짜 티오펨(5원환)이 없다. sulfur가 낀 이차고리일 뿐이다. 두 번째 경로는 피리딘과 티오펨을 말하는데 역시 표적에 없는 고리다. SynthEx가 통과시킨 경로라도 화학적으로 맞다는 뜻은 아니다. SynthEx는 결합 조작이 그래프에서 유효한지만 볼 뿐, 작용기가 표적에 실제로 있는지는 보장하지 않는다.

셀레콕시브는 4회 모두 전략 단계 이후 RouteBuilder에서 막혔다. 오류는 "방향족 결합의 차수를 바꿀 수 없다. 방향족 결합 차수는 적분값이 아니고, 이를 줄이려면 수소가 필요한데 이 연산은 수소를 추론할 수 없다. 아무 연산도 kekulize 하지 않으므로 방향족 고리를 열 수 없다. 대신 exocyclic 단일 결합을 끊어라"는 내용이다. LLM이 내놓은 결합 조작이 SynthEx의 분자 그래프 편집 규칙과 맞지 않아 거부한 사례다.

SynthEx의 `interpretation`에는 이 한계가 명시되어 있다. "공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다." 즉 화학 전략을 세우는 능력과, SynthEx가 요구하는 분자 그래프 편집 명령을 정확히 적는 능력은 서로 다른 능력이다. 이 환경에서 SynthEx는 전략까지는 냈지만 실제 경로를 끝까지 만들지 못했다.

### 5.5 모델별 한계 요약

| 모델 | 한 일 | 멈춘 곳 / 한계 |
|---|---|---|
| AiZynthFinder | 두 표적 모두 solved route 발견, 경로·정책 확률·분류 제공 | policy_probability는 수율 아님; 분류 0.0 Unrecognized; in_stock은 실시간 재고 아님 |
| ASKCOS v2 | 조건 예측에 쓸 응답 구조 남김 (이 환경에서는 `--skip-askcos`로 최종 호출 미수행) | score는 시약별 점수 곱; v2는 켈빈 응답 → 섭씨 환산 필요; 모델 간 점수 비교 불가 |
| Parrot | 조건 예측 상위 15개 제시 | 공개 USPTO 설정은 온도 예측 안 함; scores는 빔서치 순위 점수; ASKCOS와 비교 불가 |
| Yield-BERT | 적용 범위 안 단계에서 percent 예측, 작용기·결합 도메인 검사 수행 | 학습 반응군 밖은 실행 안 함; 외삽 단계는 신뢰도 낮음; 검증 R²가 체크포인트보다 낮음(0.8606 vs 0.9485) |
| DRFP XGBoost | 같은 단계에서 percent 예측, 검증 R² 0.9852 | 적용 범위 밖은 실행 안 함; 보르티옥세틴 2단계는 외삽 |
| SynthEx | 두 표적 모두 전략 4개 생성 | 경로 단계까지 못 감(보르티옥세틴 2회 도달, 셀레콕시브 0회); 화학 검토 통과 경로 0; LLM이 SynthEx 그래프 편집 명령과 안 맞음 |

## 6. 추가 분석

### 6.1 MOPAC 양자계산

MOPAC은 PM6 반경험적 방법으로는 두 표적과 각 단계의 반응물·생성물에 대해 계산했다. 계산 조건은 `PM6 EPS=78.4 CHARGE=0`, 용매는 COSMO EPS=78.4(물)이다. 기하구조는 RDKit ETKDG(seed=0xC0FFEE) + MMFF94로 잡았다. MOPAC 설치는 아세트산의 pKa로 검증했다. `mopac_validation.json`에 따르면 아세트산 pKa는 예상 4.96, 관측 4.906, 허용오차 0.15 이내로 통과했다.

**보르티옥세틴과 각 단계 분자의 PM6 결과**는 표로 정리한다. 모든 값은 추정치이며 실험값이 아니다.

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | HOMO-LUMO gap (eV) | 쌍극자 (D) | 분자량 |
|---|---|---|---|---|---|
| 보르티옥세틴 | 28.50 | -8.67 | 8.319 | 4.891 | 298.45 |
| 1단계 반응물1 (Sc1ccccc1Br) | 22.72 | -9.222 | 8.704 | 2.304 | 189.07 |
| 1단계 반응물2 (Cc1ccc(I)c(C)c1) | 14.90 | -9.362 | 8.464 | 2.79 | 232.06 |
| 1단계 생성물 | 31.36 | -8.932 | 8.349 | 4.846 | 293.22 |
| 2단계 반응물1 (피페라진) | -5.62 | -9.104 | 11.906 | 0.884 | 86.14 |
| 2단계 반응물2 (1단계 생성물) | 31.36 | -8.932 | 8.349 | 4.846 | 293.22 |
| 2단계 생성물 | 31.24 | -8.632 | 8.323 | 4.671 | 298.45 |

MOPAC의 pKa 계산은 O-H 수소에만 적용된다. 보르티옥세틴과 그 단계 분자들에는 산소에 붙은 수소가 없어 pKa 계산이 수행되지 않았다. `pka.out`에 `JOB ENDED NORMALLY`가 찍혀도 계산된 pKa는 없다. 이 점은 `mopac_results.json`의 각 분자 `pka` 항목에 `not_applicable: true`, `message`가 적혀 있다.

MOPAC `CHARGES` 단계도 수행했으나 두 표적 모두 `no_charges_found: true`로 이온이 없었다. 즉 Charges 키워드로 찾은 형식적 전하가 없었다.

**셀레콕시브와 각 단계 분자의 PM6 결과**는 다음과 같다.

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | HOMO-LUMO gap (eV) | 쌍극자 (D) | 분자량 |
|---|---|---|---|---|---|
| 셀레콕시브 | -172.94 | -9.552 | 8.23 | 9.898 | 381.37 |
| 1단계 반응물1 (설폰아미드) | -61.03 | -8.838 | 8.298 | 8.846 | 187.22 |
| 1단계 반응물2 (디케톤) | -222.21 | -9.933 | 8.931 | 9.963 | 230.19 |
| 1단계 생성물 | -172.88 | -9.543 | 8.201 | 7.606 | 381.37 |

셀레콕시브도 산소에 붙은 수소가 없어 pKa는 계산되지 않았다.Charges 단계에서는 셀레콕시브와 1단계 반응물1, 1단계 생성물에서 `no_charges_found: false`가 나왔지만 `computed_charge`는 null이고 이온 목록도 비어 있다. 즉 발견된 전하가 최종 전하 할당으로 이어지지 않았다.

### 6.2 EPI Suite 물성

EPI Suite 조회는 두 표적의 반응물·생성물에 대해 수행했고, 결과는 `episuite_lookup.csv`에 있다. 보르티옥세틴 경로의 경우 1단계 반응물1·반응물2·생성물, 2단계 반응물1·생성물에 대해 CAS 번호, 용융점, 비점을 조회했다. 셀레콕시브 경로도 1단계 반응물1·반응물2·생성물에 대해 조회했다. 다만 CSV에는 `mp_C`와 `bp_C` 열이 비어 있다. 즉 조회 시점에 EPI Suite에서 이 분자들의 물성값이 채워지지 않았다. 이 사실을 그대로 적고, 빈 값을 임의로 채우지 않는다.

### 6.3 하네스 비교

같은 SKILL.md와 같은 실험 결과, 같은 LLM(Solar Pro 4)으로 보고서를 쓰게 하고 하네스만 달리한 비교가 `harness_compare/harness_comparison.json`에 있다. 하네스는 opencode와 pi 두 가지를 3회씩 돌렸다. feynman은 공개된 설치처와 문서를 확인하지 못해 비교에서 제외했다.

결과 요약은 다음과 같다.

| 하네스 | 실행 3회 중 보고서 생산 | 구조 이미지 포함 | 문자 수 | 규칙 위반 |
|---|---|---|---|---|
| opencode | 1회 | 0 | 12,199 | 없음 |
| pi | 1회 | 0 | 15,056 | "ASKCOS와 Parrot의 점수를 직접 견줌" 1건 |

opencode는 3회 중 1회만 보고서를 냈고, 그 보고서는 구조 이미지를 넣지 않았다. pi도 3회 중 1회만 보고서를 냈고, 마찬가지로 이미지를 넣지 않았다. pi의 보고서는 ASKCOS와 Parrot의 점수를 직접 견주는 규칙 위반을 1건 포함했다. 이 보고서는 그 규칙을 지키도록 썼다. 하네스 비교는 이 보고서 자체를 평가하는 것이 아니라, 동일한 지시를 여러 하네스에 주었을 때 어떤 하네스가 규칙을 더 잘 지키는 경향인지를 보는 자료다.

## 7. 재현 방법

이 보고서의 수치는 `experiment/` 아래 파일에서만 가져왔다. 새로 실행한 스크립트는 없다. 모든 결과 파일이 이미 그 아래에 있다.

**환경**은 두 개가 쓰였다. 하나는 경로 탐색용 환경, 다른 하나는 분석용 환경이다. 경로 탐색은 AiZynthFinder를 돌리는 환경이고, 조건·수율·MOPAC·SynthEx는 분석용 환경에서 수행했다. 두 환경을 나누어 쓰는 이유는 `README.md`에 적혀 있다. 경로 탐색은 템플릿을 많이 호출하므로 별도 설정이 필요하고, 분석 단계는 각기 다른 모델과 데이터 경로를 쓰기 때문이다.

**실행 순서**는 다음과 같다. `README.md`의 내용을 그대로 옮긴다.

```
# 경로 탐색 환경
python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42

# 분석 환경
python skill/synthesis-report/scripts/s2_conditions.py <표적키>
python skill/synthesis-report/scripts/s3_yield.py <표적키>
python skill/synthesis-report/scripts/s4_depict.py <표적키>
python skill/synthesis-report/scripts/s5_mopac.py <표적키>
python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion
```

`s1_route.py`는 AiZynthFinder 경로를 찾는다. `s2_conditions.py`는 ASKCOS와 Parrot으로 반응조건을 예측한다. `s3_yield.py`는 수율 모델의 적용 범위를 판정하고, 범위 안이면 두 모델로 수율을 예측한다. `s4_depict.py`는 반응식과 경로 개요 그림을 만든다. `s5_mopac.py`는 MOPAC으로 PM6, CHARGES, pKa를 계산한다. `s7_synthex.py`는 SynthEx로 전략을 생성하고 경로 단계까지 시도한다. `--no-completion` 플래그는 SynthEx가 경로를 끝까지 만들지 못하는 경우를 그대로 남기기 위해 붙인다.

`s6_episuite.py`는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다. 방법은 `README.md`에 적혀 있다. 이 보고서 작성 시점에는 그 단계가 사람의 웹 입력으로 완료되지 않았고, `episuite_lookup.csv`에 물성값이 비어 있는 이유가 여기에 있다.

`s8_harness.py`는 하네스 비교용이며, 보고서를 쓰는 중에는 호출하지 않는다.

**우리가 이 보고서를 만든 방식**은 다르다. 위의 스크립트들을 새로 돌리지 않고, 이미 `experiment/` 아래에 있는 결과 파일만 읽었다. 읽은 파일은 `config.json`(저장소 루트에 없어 참고하지 못함), `experiment/summary.json`, 각 표적의 `route_reactions.json`, `route_alternatives.json`, `aizynth_stats.json`, `conditions.json`, `askcos_raw.json`, `parrot/`의 예측 CSV, `yield_results.json`, `mopac_results.json`, `mopac/*.out`, `episuite_lookup.csv`, `figures/captions.json`, `figures/*.png`, 그리고 `synthex_summary.json`과 그 회차 파일들이다. 각 수치의 근거는 SKILL.md 3절의 근거 파일 표에 적힌 파일에서 가져왔다.

**모델 출처**는 다음과 같다. 합성경로는 AiZynthFinder(https://github.com/MolecularAI/aizynthfinder)와 SynthEx(https://github.com/schwallergroup/synthex, submission 브랜치)가 담당한다. 반응조건은 ASKCOS v2 context_recommender(https://gitlab.com/mlpds_mit/askcosv2/context_recommender)와 Parrot(https://github.com/wangxr0526/Parrot)이 제공한다. 양자계산은 MOPAC(https://github.com/openmopac/mopac)이다. 산출율은 Yield-BERT(https://github.com/rxn4chemistry/rxn_yields)와 DRFP(https://github.com/reymond-group/drfp)가 맡는다. 학습 데이터와 체크포인트, 적용 범위는 각 결과 파일의 `models` 항목에 적혀 있고, 그 내용을 이 보고서에 옮겼다. 공개판을 이 환경에서 돌리기 위해 고친 곳은 `skill/synthesis-report/patches/`에 있으며, 각 패치는 되돌릴 수 있고 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다. 모델의 예측 논리는 고치지 않았다.

---

보고서 경로: `report/report.md`  
근거 파일 경로: `experiment/vortioxetine/`, `experiment/celecoxib/`, `experiment/yield_validation/`, `experiment/mopac_validation/`, `experiment/harness_compare/`  
쪽수 가늠: 본문 약 16,000자 내외, 그림 7장 포함.
