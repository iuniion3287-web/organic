# 유기합성 AI 모델 예측 보고서

## 1. 표적 물질 선정

보르티옥세틴(Vortioxetine)은 2013년 미국 FDA 승인을 받은 주요우울장애 치료제다. 세로토닌 재흡수를 막는 동시에 여러 세로토닌 수용체에 각각 다르게 작용하는 다중모드(multimodal) 약물로, 재흡수만 막는 기존 SSRI 계열과 작용 방식이 다르다. 우울증 환자에서 흔히 함께 나타나는 인지기능 저하에 대한 효과가 따로 보고되어 왔다(targets.json, background).

이 물질에 관심을 갖게 된 계기는 단순한 구조였다. 황 하나가 두 벤젠 고리를 잇고 거기에 피페라진이 붙은 모양인데, 그렇게 단순한 구조가 여러 수용체에 다르게 작용한다는 점이 궁금했다(targets.json, what_drew_interest). 만드느라 핵심 결합은 두 가지다. 하나는 두 벤젠 고리를 잇는 C–S 싸이오에터 결합이고, 다른 하나는 벤젠과 피페라진을 잇는 C–N 결합이다(targets.json, key_bonds). 벤젠 고리 2개와 피페라진 고리 1개로 이루어져 있으며 싸이오펜 고리는 없다(targets.json, rings).

보르티옥세틴을 주 표적으로 고른 이유는 공개된 공정 경로가 2단계이고 그 중 한 단계가 아릴할라이드+아민 C–N 커플링(Buchwald-Hartwig)이라, 수율 모델(Yield-BERT / DRFP)의 학습 반응군 안에 들어오기 때문이다(targets.json, why_selected). 경로·조건·수율 세 가지를 모두 모델 출력으로 채울 수 있는 표적이다.

셀레콕시브(Celecoxib)는 1998년 FDA 승인을 받은 선택적 COX-2 억제제로, 골관절염·류마티스관절염 등의 염증과 통증을 다룬다(targets.json, indication, approval). COX-1과 COX-2 중 COX-2만 골라 막는 약으로, 기존 소염진통제가 COX-1까지 막아 위장관 부작용을 일으키던 문제를 피하려는 설계였다. 같은 계열인 로페콕시브가 심혈관 위험 때문에 2004년 시장에서 내려간 뒤에도 셀레콕시브는 남아 쓰이고 있다(targets.json, background).

이 물질을 고른 이유는 보르티옥세틴과 대비하려는 의도다. 공개 경로의 핵심 단계가 1,3-디케톤 + 아릴하이드라진의 피라졸 고리화라 수율 모델의 학습 반응군 밖이다(targets.json, why_selected). 보르티옥세틴과 비교해 '모델이 쓰이는 경우'와 '쓰이지 못하는 경우'를 같은 절차로 비교할 수 있다. 또한 1,5-와 1,3-위치이성체가 생기는 위치선택성 문제가 있어 구조 예측 모델의 한계를 드러낸다. 고리는 벤젠 2개와 피라졸 1개로 모두 세 개이며, 한쪽 벤젠에 설폰아마이드가, 다른 쪽에 메틸이 붙어 있다(targets.json, rings). 핵심은 가운데 피라졸 고리를 닫는 고리화다. 아릴 할라이드와 아민이 만나는 C–N 커플링은 이 경로에 없다(targets.json, key_bonds).

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)
![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

## 2. 합성경로

### 보르티옥세틴

AiZynthFinder 4.4.1로 500회 반복, 600초 제한, 시드 42로 경로를 탐색했다. 총 766개 경로가 발견되었고 그중 351개가 해결되었다. 탐색에는 46.5초가 걸렸다(route_reactions.json, search).

경로 선택 규칙은 cn_coupling이다. 아릴 할라이드 + 아민 C–N 커플링 단계를 포함하는 경로 중, 단계 수가 가장 적고 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로를 골랐다(route_reactions.json, route_selection). 정책 확률은 템플릿 우선순위 점수이며 수율이 아니다. 이 규칙을 고른 이유는 수율 모델(Yield-BERT, DRFP)의 학습 반응군이 바로 그 반응이라, 이 경로를 골라야 수율까지 비교할 수 있기 때문이다.

선택된 경로는 2단계다.

**1단계**: 2-브로모벤젠싸이올(Sc1ccccc1Br)과 4-아이오도-m-자일렌(Cc1ccc(I)c(C)c1)이 반응해 1-((2-브로모페닐)thio)-2,4-다이메틸벤젠(Cc1ccc(Sc2ccccc2Br)c(C)c1)을 만든다(route_reactions.json, steps[0]). 두 출발물질 모두 ZINC 구입 가능 목록에 있다. 정책 확률은 0.9335다.

**2단계**: 피페라진(C1CNCCN1)과 1단계 생성물이 반응해 보르티옥세틴(Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1)을 만든다(route_reactions.json, steps[1]). 1단계 생성물은 구입 가능 목록에 없지만 1단계에서 만들어지므로 문제가 없다. 정책 확률은 0.0932다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)
![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

SynthEx는 같은 설정으로 4회 돌렸으나 쓸 수 있는 경로를 내놓지 못했다. 전략 단계는 매번 통과했지만, SynthEx의 검사를 통과한 경로가 나온 것은 2회, 그중 표적 구조와 대조해도 걸리는 것이 없는 경로는 0회다(summary.json, synthex). SynthEx가 내놓은 경로는 표적에 없는 싸이오펜이나 피리딘 고리를 다루었다. 예를 들어 한 경로는 "Form the biaryl C-C bond between the thiophene and phenyl rings using a Suzuki-Miyaura cross-coupling reaction"이라고 적었는데, 보르티옥세틴에는 싸이펜 고리가 없다(synthex_summary_1.json). LLM이 경로를 짜므로 회차마다 결과가 다르다. 한 회차만 보고 결론 내지 않는다.

다루지 않은 후보 경로는 route_alternatives.json에 저장되어 있다. 선택 규칙으로 가려지지 않은 경로들이다.

### 셀레콕시브

AiZynthFinder 4.4.1로 동일한 설정으로 탐색했다. 총 447개 경로가 발견되었고 66개가 해결되었다. 탐색에는 70.8초가 걸렸다(route_reactions.json, search).

셀레콕시브는 C–N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다(route_reactions.json, route_selection). 이로 인해 이 표적은 수율 모델 적용 밖이다. 경로 선택 규칙으로 가려지지 않았으므로 선택된 경로는 가장 먼저 발견된 1개다. 5개 경로가 저장되었다.

선택된 경로는 1단계다.

**1단계**: p-하이드라지노벤젠설폰아마이드(NNc1ccc(S(N)(=O)=O)cc1)와 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온(Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1)이 축합해 셀레콕시브(Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1)를 만든다(route_reactions.json, steps[0]). 두 출발물질 모두 ZINC 구입 가능 목록에 있다. 정책 확률은 0.8285다. 이 반응은 1,3-다이케톤과 아릴하이드라진의 피라졸 고리화다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

SynthEx는 4회 모두 전략 단계에서 멈췄다. 경로를 내놓지 못했다. 전략 문장은 나왔지만, 예를 들어 "Forming the 6-membered heterocyclic core via a [3+3] cyclocondensation between a substituted benzaldehyde and a fluorinated hydrazonoyl salt" 같은 제안은 실제 실행 가능한 경로로 이어지지 않았다(summary.json, synthex).

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다](experiment/vortioxetine/figures/route_overview.png)
![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다](experiment/celecoxib/figures/route_overview.png)

## 3. 반응조건

### 보르티옥세틴

조건 예측은 ASKCOS v2 context_recommender와 Parrot 두 모델로 진행했다. ASKCOS 서비스는 마지막 실행에서 연결되지 않았으나, 조건은 앞선 실행에서 받아 두었다(conditions.json, models).

**1단계 조건 (ASKCOS v2, 1순위)**:

| 성분 | 역할 | 양(상대) | 이름 |
|---|---|---|---|
| Cc1ccccc1 | 용매 | 15.71 | 톨루엔 |
| [Pd] | 촉매 | 0.0093 | 팔라듐 |
| CC(C)(C)O[Na] | 염기 | 3.21 | 소듐 tert-뷰톡사이드 |
| 포스핀 리간드 | 리간드 | 0.0198 | 포스핀 계열 리간드 (구체적 이름은 단정하지 않는다) |

온도는 303.87 K로, 섭씨 30.7°C다. 온도는 켈빈 값에서 273.15를 빼서 얻었다. ASKCOS 점수는 0.0750으로, 시약별 점수의 곱이며 수율이 아니다(conditions.json, steps[0].askcos.conditions[0]).

**1단계 조건 (Parrot, top-1)**: 촉매는 구리([Cu]), 용매는 DMF(CN(C)C=O), 시약은 수산화칼륨([K+].[OH-])이다. 점수는 -2.6892로, 빔서치 순위 점수이며 ASKCOS 점수와 견주지 않는다. 공개 USPTO 설정은 온도를 예측하지 않는다(conditions.json, steps[0].parrot).

**2단계 조건 (ASKCOS v2, 1순위)**:

| 성분 | 역할 | 양(상대) | 이름 |
|---|---|---|---|
| Cc1ccccc1 | 용매 | 14.16 | 톨루엔 |
| [Pd] | 촉매 | 0.0313 | 팔라듐 |
| 포스핀 리간드 | 리간드 | 0.0505 | 포스핀 계열 리간드 (구체적 이름은 단정하지 않는다) |

온도는 327.05 K로, 섭씨 53.9°C다. ASKCOS 점수는 0.0783이다(conditions.json, steps[1].askcos.conditions[0]).

**2단계 조건 (Parrot, top-1)**: 용매는 물(O), 촉매와 시약은 없다. 점수는 -2.2461이다(conditions.json, steps[1].parrot).

두 모델의 답이 갈린다. ASKCOS는 1단계에서 팔라듐을, Parrot은 구리를 촉매로 제시했다. 2단계에서도 ASKCOS는 팔라듐, Parrot은 아무것도 제시하지 않았다. 어느 쪽이 맞는지는 이 보고서에서 단정하지 않는다. Parrot은 촉매·용매·시약의 종류만 돌려주며 양이나 농도, 당량은 돌려주지 않는다. Parrot 조건에 몰 농도나 당량을 적으면 그것은 지어낸 수치다(conditions.json, models.parrot).

### 셀레콕시브

**1단계 조건 (ASKCOS v2, 1순위)**:

| 성분 | 역할 | 양(상대) | 이름 |
|---|---|---|---|
| CCO | 용매 | 30.46 | 에탄올 |

온도는 299.85 K로, 섭씨 26.7°C다. ASKCOS 점수는 0.1168이다(conditions.json, steps[0].askcos.conditions[0]).

**1단계 조건 (Parrot, top-1)**: 용매는 에탄올(CCO), 시약은 염화수소(Cl)다. 점수는 -0.9133이다(conditions.json, steps[0].parrot).

셀레콕시브의 반응에는 ASKCOS가 제시한 촉매나 염기가 없다. 용매만 에탄올로 권고했다.

## 4. 산출율

### 보르티옥세틴

수율 예측에는 Yield-BERT와 DRFP 두 모델을 썼다. 두 모델의 학습 반응군은 아릴 할라이드 + 아민 → C–N 결합(Buchwald-Hartwig)이다(yield_results.json, applicability_rule).

**단계별 적용 여부**:

| 단계 | 반응 유형 | 적용 범위 |
|---|---|---|
| 1단계 | C–S 싸이오에터 형성 | 적용 범위 밖 |
| 2단계 | C–N 커플링 (Buchwald-Hartwig) | 적용 가능 (외삽) |

1단계는 학습 반응군이 아니므로 실행하지 않았다. 반응물에 N–H 아민이 없고, 아릴–N 결합이 새로 생기지 않았으며, 생성물에 아릴 할라이드가 그대로 남아 있다(yield_results.json, steps[0].domain_check). applicable_as_yield_prediction은 false다. raw_model_output_percent는 없다.

2단계는 적용 가능하지만 외삽이다. C–N 커플링은 맞지만 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 다르다. 피페라진은 이차 아민이므로 수치의 신뢰도가 낮다(yield_results.json, steps[1].domain_check.notes).

**2단계 수율 예측값**:

| 모델 | 예측값 (%) | 근거 |
|---|---|---|
| Yield-BERT | 60.58 | raw_model_output_percent |
| DRFP | 76.05 | raw_model_output_percent |

적용 여부(applicable_as_yield_prediction)는 true다.

**조건 민감도**: 같은 반응식에 조건 성분만 바꿔 넣은 결과다(yield_results.json, steps[1].condition_sensitivity).

| 조건 구성 | Yield-BERT (%) | DRFP (%) |
|---|---|---|
| 예측 조건 (ASKCOS 1순위 + 학습 기본값 혼합) | 60.58 | 76.05 |
| 학습 기본 조건 전부 | 28.89 | 27.01 |
| 차이 (퍼센트 포인트) | 31.69 | 49.04 |

차이가 크다. Yield-BERT는 31.69%p, DRFP는 49.04%p 움직였다. 이 숫자는 반응의 성질이라기보다 넣어 준 조건의 함수다. 특히 DRFP의 움직임(49.04%p)이 커서, 이 반응의 예측값이 조건에 민감함을 보여준다.

조건 성분의 출처: 팔라듐 촉매와 리간드는 ASKCOS 1순위(askcos_top1), 염기와 첨가제는 학습 기본값(training_defaults)이다(yield_results.json, steps[1].condition_components_used.source_by_component). 조건 전부를 모델이 고른 것이 아니다.

**수율 모델 검증 결과**:

| 모델 | R² | RMSE | MAE | 평가 건수 |
|---|---|---|---|---|
| Yield-BERT | 0.8606 | 10.295 | 6.522 | 1188 |
| DRFP | 0.9852 | 3.356 | 2.277 | 1188 |

평가 구간은 학습 스크립트가 df.iloc[:split-1]로 학습 구간을 잘랐기 때문에, 그 뒤쪽인 2767..3954 행이다. 학습 구간은 쓰지 않았다(yield_validation.json, design).

### 셀레콕시브

셀레콕시브의 1단계는 학습 반응군이 아니다(yield_results.json, steps[0].domain_check). 반응물에 아릴 할라이드가 없고, 아릴–N 결합이 새로 생기지 않았다. applicable_as_yield_prediction은 false다. Yield-BERT와 DRFP 모두 실행하지 않았다. raw_model_output_percent는 없다.

## 5. 모델의 성능과 한계

### AiZynthFinder

AiZynthFinder 4.4.1은 USPTO 확장 정책과 ZINC 재고 목록을 썼다(route_reactions.json, model). 보르티옥세틴에서 500회 반복으로 766개 경로를 찾고 351개를 해결했으며, 셀레콕시브에서는 447개 발견, 66개 해결이었다. 경로는 찾았지만, 정책 확률은 템플릿 우선순위 점수일 뿐 수율이나 실험 성공확률이 아니다. in_stock은 ZINC 목록에 있다는 뜻이며 실시간 재고도, 실험 성공의 보증도 아니다(route_reactions.json, caveats).

### SynthEx

SynthEx(schwallergroup/synthex, submission 브랜치)는 같은 설정으로 4회 돌렸으나 두 표적 모두에서 경로를 내놓지 못했다(summary.json, synthex).

보르티옥세틴: 4회 중 2회가 경로 단계까지 도달했고, 그중 SynthEx의 검사를 통과한 경로가 2개 나왔으나, 그중 표적 구조와 대조해 걸리는 것이 없는 경로는 0개였다. 통과한 경로들은 표적에 없는 싸이오펜이나 피리딘 고리를 다루었다(synthex_summary_1.json, synthex_summary_3.json).

셀레콕시브: 4회 모두 전략 단계에서 멈췄다. 경로를 내놓지 못했다(synthex_summary_1.json~3.json).

SynthEx가 경로를 내놓았더라도, 그 경로가 말하는 작용기가 표적 분자에 실제로 있는지 직접 확인해야 한다. SynthEx는 결합 조작이 그래프에서 유효한지만 볼 뿐이고 화학적 타당성을 보증하지 않는다(summary.json, synthex.routes_caveat).

### ASKCOS

ASKCOS v2 context_recommender(gitlab.com/mlpds_mit/askcosv2/context_recommender)는 시약별 점수의 곱으로 점수를 낸다. v2가 서버가 500을 내면 v1으로 내려간다. v2는 단계마다 수 GB를 올려서, 메모리가 모자란 기기에서는 가중치 복원이 끊긴다(conditions.json, models.askcos_context_recommender). 이 실행에서는 마지막 재실행에서 서비스에 연결되지 않았으나, 조건은 앞선 실행에서 받아 두었다.

**한계**: v1과 v2 응답의 형식이 다르다. v1 cleaned 응답에는 점수가 없고 순서가 순위다(conditions.json, models.askcos_context_recommender.score_meaning). 단계마다 어느 판의 답인지 밝혀야 한다. 이 보고서에서는 모두 v2 응답을 썼다.

### Parrot

Parrot(wangxr0526/Parrot)은 촉매·용매·시약의 종류만 돌려준다. 양도 농도도 당량도 돌려주지 않는다. Parrot 조건에 몰 농도나 당량을 적으면 그것은 지어낸 수치다(conditions.json, models.parrot.output_fields).

공개 USPTO 설정은 온도를 예측하지 않는다. 없는 온도를 지어내지 않는다(conditions.json, models.parrot.temperature).

ASKCOS score와 Parrot scores는 정의가 다르므로 크기를 견주지 않는다(conditions.json, comparison_rule).

### Yield-BERT

Yield-BERT(rxn4chemistry/rxn_yields)는 Buchwald-Hartwig 반응의 수율을 예측한다. 이 저장소의 재구현은 같은 평가 구간(1188개, 2767..3954 행)에서 R² 0.8606, RMSE 10.295, MAE 6.522를 얻었다(yield_validation.json, models.yield_bert).

그러나 체크포인트에 함께 저장된 eval_results.txt는 같은 구간에서 R² 0.9485를 적어 두었다. 이 저장소의 재구현은 그보다 낮다. 차이를 없애지 못했으므로 그대로 적는다(yield_validation.json, reproduction_gap).

제외해 본 항목들: 토크나이저(규칙식으로 쪼갠 토큰을 다시 이으면 원문과 정확히 같고, 어휘에 없는 토큰이 0개), 가중치 적재(missing_keys와 unexpected_keys가 모두 비어 있음), 패딩(300으로 채운 경우와 채우지 않은 경우의 예측이 같음), 데이터(rxn_yields와 drfp 저장소의 Dreher & Doyle 엑셀이 같은 파일), 라벨 환원(학습 스크립트와 같은 구간의 평균·표준편차를 썼고, R²는 1차 변환에 불변이라 이 상수가 틀려도 R²는 달라지지 않음), 활성함수(gelu/gelu_new/gelu_pytorch_tanh가 모두 같은 값을 냄), 분할 경계(학습 스크립트의 df.iloc[:split-1] 규칙을 그대로 따름)(yield_validation.json, reproduction_gap.ruled_out).

남은 가설: 원래 추론 경로는 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이다. 이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러오므로, 그 조합에서만 생기는 차이가 남아 있을 수 있다. 확인하지 못했다(yield_validation.json, reproduction_gap.remaining_hypothesis).

그래서 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준(R² 0.9852)을 재현했다(yield_validation.json, reproduction_gap.how_it_is_used).

### DRFP

DRFP(reymond-group/drfp)는 반응 지문이다. 수율은 그 위의 XGBoost 회귀가 낸다. DRFP 2048/3/rings + 공개 XGBoost 모델로, 같은 평가 구간에서 R² 0.9852, RMSE 3.356, MAE 2.277을 얻었다(yield_validation.json, models.drfp_xgboost). 평가 건수는 1188이다.

### MOPAC 설치 검증

MOPAC(openmopac/mopac)의 pKa 계산 검증은 아세트산으로 진행했다. 아세트산의 pKa는 원자 8(카복실산 O–H)에서 4.906으로 예측되었고, 기대값 4.96과 0.15 이하 차이로 통과(passed: true)했다(mopac_validation.json, validation). 기준: 수업자료 week4-2 'ACTUAL .out · pKa table'.

## 6. 추가 분석

### (1) MOPAC 양자계산

MOPAC PM6 반경험적 계산으로 생성열, HOMO-LUMO 간격, 쌍극자, 이온화 퍼텐셜을 구했다. 모든 값은 추정치이며 실험값이 아니다.

**보르티옥세틴(vortioxetine)**:

| 값 | 수치 |
|---|---|
| 생성열 (kcal/mol) | 28.50 |
| HOMO (eV) | -8.67 |
| LUMO (eV) | -0.351 |
| HOMO-LUMO 간격 (eV) | 8.319 |
| 쌍극자 (Debye) | 4.891 |
| 이온화 퍼텐셜 (eV) | 8.670 |
| 분자량 | 298.45 |

**셀레콕시브(celecoxib)**:

| 값 | 수치 |
|---|---|
| 생성열 (kcal/mol) | -172.94 |
| HOMO (eV) | -9.552 |
| LUMO (eV) | -1.322 |
| HOMO-LUMO 간격 (eV) | 8.230 |
| 쌍극자 (Debye) | 9.898 |
| 이온화 퍼텐셜 (eV) | 9.552 |
| 분자량 | 381.37 |

셀레콕시브의 생성열이 보르티옥세틴보다 크게 낮다(-172.94 대 28.50 kcal/mol). 셀레콕시브는 분자 안에 설폰아마이드(S(=O)(=O)N)와 트라이플루오로메틸(C(F)(F)F) 같은 강한 전기음성 작용기가 있어 분극이 크고, 그래서 생성열이 낮은 것으로 이해할 수 있다. 쌍극자도 셀레콕시브(9.898 Debye)가 보르티옥세틴(4.891 Debye)보다 두 배 이상 크다. HOMO-LUMO 간격은 둘 다 8.2~8.3 eV로 비슷해, 광학적 성질은 크게 다르지 않을 것으로 추정된다.

MOPAC의 pKa는 O–H 수소에 대해서만 계산한다. 보르티옥세틴과 셀레콕시브 모두 산소에 붙은 수소가 없어 pKa가 계산되지 않았다(mopac_results.json의 pka.not_applicable: true). 'JOB ENDED NORMALLY'가 찍혀도 계산된 pKa는 없다.

### (2) EPI Suite 물성과 상태

EPI Suite(episuite.dev)의 MPBPVP 모듈로 녹는점, 끓는점, 25°C 증기압을 추정했다. 실측값이 있으면 실측값을 우선한다. EPI Suite의 추정값은 이 과제 물질에서 크게 빗나갈 수 있다. 피페라진은 추정 7.3°C, 실측 106°C로 99도 차이가 났고, 그 차이가 반응 온도에서 고체인지 액체인지를 뒤집는다(episuite.json, value_priority).

**보르티옥세틴 관련 물질의 물성**:

| 물질 | 녹는점 (°C) | 끓는점 (°C) | 25°C 증기압 (mmHg) | 실측 여부 |
|---|---|---|---|---|
| 2-Bromobenzenethiol | 19.58 (추정) | 228.45 (추정) | 0.08 | 추정만 |
| 4-Iodo-m-xylene | 19.51 (추정) | 233.62 (추정) | 0.06 | 추정만 |
| 1단계 생성물 | 116.5 (추정) | 357.81 (추정) | 0.0 | 추정만 |
| Piperazine | 106.0 (실측) | 146.0 (실측) | 2.1 | 실측 (PubChem CID 4837). 추정 7.3°C |
| 보르티옥세틴 | 174.64 (추정) | 425.93 (추정) | 0.0 | 추정만 |

녹는점 출처(mp_source)를 보면 2-Bromobenzenethiol, 4-Iodo-m-xylene, 1단계 생성물, 보르티옥세틴은 모두 EPI Suite 추정이다. Piperazine만 PubChem 실측값이다. 추정 녹는점이 실측과 다른 대표 사례가 Piperazine으로, 추정 7.3°C와 실측 106.0°C의 차이가 98.7°C다. 추정만 보고 판단했다면 Piperazine이 반응 온도(53.9°C)에서 액체라고 잘못 결론 내렸을 것이다.

**반응 단계별 상태 분석 (보르티옥세틴)**:

*1단계 (반응 온도 30.7°C)*: 2-Bromobenzenethiol(mp 19.58°C, 여유 11.1°C)과 4-Iodo-m-xylene(mp 19.51°C, 여유 11.2°C) 모두 반응 온도보다 녹는점이 낮아 액체 또는 용해 상태다. 1단계 생성물은 mp 116.5°C로 반응 온도보다 85.8°C 높아 고체이며, 반응 중 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다. 증기압은 두 반응물 모두 0.06~0.08 mmHg로 낮고, 끓는점 여유도 197~203°C로 커서 기화로 잃는 것은 없다(episuite.json, molecules, per_step_reading[0]).

*2단계 (반응 온도 53.9°C)*: Piperazine은 실측 mp 106.0°C로 반응 온도보다 52.1°C 높다. 고체 반응물이므로 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다. 2단계 생성물(보르티옥세틴)도 mp 174.64°C로 반응 온도보다 120.7°C 높아 고체이며 반응 중 석출될 수 있다. 증기압은 Piperazine 2.1 mmHg로 다소 높지만 끓는점(146.0°C) 여유가 92.1°C라 급격한 기화는 없다(episuite.json, molecules, per_step_reading[1]).

**셀레콕시브 관련 물질의 물성**:

| 물질 | 녹는점 (°C) | 끓는점 (°C) | 25°C 증기압 (mmHg) | 실측 여부 |
|---|---|---|---|---|
| p-Hydrazinobenzenesulphonamide | 131.93 (추정) | 351.92 (추정) | 0.0 | 추정만 |
| 4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione | 56.47 (추정) | 268.17 (추정) | 0.01 | 추정만 |
| 셀레콕시브 | 158.0 (실측) | 500.04 (추정) | 0.0 | 실측 (PubChem CID 2662). 추정 212.62°C |

셀레콕시브는 실측 mp 158.0°C이고 EPI Suite 추정값은 212.62°C로 54.6°C 차이가 난다. 실측을 기준으로 삼는다.

**반응 단계별 상태 분석 (셀레콕시브)**:

*1단계 (반응 온도 26.7°C)*: p-Hydrazinobenzenesulphonamide(mp 131.93°C, 여유 -105.2°C)와 4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione(mp 56.47°C, 여유 -29.8°C) 모두 반응 온도보다 녹는점이 높아 고체다. 둘 다 용매에 녹이거나 잘게 흩어 넣어야 한다. 셀레콕시브 생성물도 mp 158.0°C(실측)로 반응 온도보다 131.3°C 높아 고체이며 반응 중 석출될 수 있다. 증기압은 모두 0.0~0.01 mmHg로 낮고, 끓는점 여유도 241~473°C로 커서 기화 문제는 없다(episuite.json, molecules, per_step_reading[0]).

**기화 쪽으로 걸리는 것이 있는가**: 보르티옥세틴과 셀레콕시브 모두 증기압이 0.0~2.1 mmHg 범위로 낮고, 끓는점 여유가 모든 물질에서 92°C 이상이라 끓어 날아갈 위험은 없다. 기화 쪽 문제는 없다. 근거로 증기압 수치와 끓는점 여유를 들었다(episuite.json, analysis_rules).

### (3) 하네스 비교

같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)으로 하네스만 달리해 비교했다. 하네스는 opencode(1.18.32), pi(1.10.0), feynman(0.5.85) 세 가지다(harness_comparison.json).

| 하네스 | 회차 | 보고서 생산 | 그림 포함 | 글자 수 범위 | 규칙 위반 |
|---|---|---|---|---|---|
| opencode | 2 | 2 | 2회 모두 7장 | 25,706~35,151 | 없음 |
| pi | 2 | 2 | 1회만 7장, 1회 0장 | 11,378~25,354 | 없음 |
| feynman | 1 | 1 | 0장 | 14,328 | 없음 (단, 8절 구성을 따르지 않고 12절로 편성) |

opencode는 두 회차 모두 그림 7장을 넣고 25,000자 이상을 썼다. pi는 두 번째 회차에서 그림 7장을 넣었으나 첫 번째 회차는 그림을 하나도 넣지 못했다. feynman은 그림 없이 14,328자를 썼고, 스킬이 정한 8절 구성 대신 12절로 제 나름의 짜임을 만들었다(harness_comparison.json, per_harness.feynman.note).

같은 스킬 파일과 같은 LLM을 썼는데 결과가 갈린 까닭은 하네스가 모델의 행동을 얼마나 제약하느냐에 있다. opencode는 프롬프트에 스킬 지침을 그대로 전달해 그림 삽입 규칙을 지켰고, pi는 첫 회차에서 그 전달이 약했던 것으로 보인다. feynman은 구성 자체를 바꿔 버렸다. 하네스가 생성한 마크다운을 보고서에 옮겨 적지 않는다. 거기에는 지난 실행 때의 사정이 적혀 있어서, 베끼면 지금과 맞지 않는 말을 옮기게 된다(harness_comparison.json).

## 7. 재현 방법

### 환경

두 환경이 필요하다. 경로 탐색(s1_route.py)은 AizynthFinder 환경이 필요하고, 나머지 분석(s2~s7)은 분석용 환경이 필요하다.

**경로 탐색 환경(aizynth)**:
- Python 3.12, aizynthfinder 4.4.1, rdkit 2023.9.6
- onnxruntime 설치 필요
- mopac.exe 경로: C:/Users/JSD/miniconda3/envs/mopac/Library/bin/mopac.exe

**분석 환경(organic)**:
- Python 3.11, rdkit 2023.9.6, torch 2.15.0+cpu, transformers 5.27.0, xgboost 3.2.0, drfp 0.3.7, python-docx 1.2.0
- rxn_yields 저장소: C:/Users/JSD/Desktop/유기합성학/rxn_yields
- drfp 모델: C:/Users/JSD/Desktop/유기합성학/drfp/models/buchwald-hartwig-xgb-model.json
- Dreher & Doyle 데이터: C:/Users/JSD/Desktop/유기합성학/drfp/data/Dreher_and_Doyle_input_data.xlsx
- Parrot 저장소: C:/Users/JSD/Desktop/유기합성학/Parrot
- context_recommender 저장소: C:/Users/JSD/Desktop/유기합성학/context_recommender
- Synthex 저장소: C:/Users/JSD/Desktop/organic/synthex

### 실행 순서

저장소 루트에서 다음 순서로 실행한다. s1_route.py만 경로 탐색용 환경에서, 나머지는 분석용 환경에서 돈다.

```
python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py <표적키>
python skill/synthesis-report/scripts/s3_yield.py <표적키>
python skill/synthesis-report/scripts/s4_depict.py <표적키>
python skill/synthesis-report/scripts/s5_mopac.py <표적키>
python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion
```

s6_episuite.py는 사람이 웹에서 값을 채워야 하므로 별도로 진행한다. s8_harness.py는 하네스 비교용이며 보고서를 쓰는 중에는 부르지 않는다.

ASKCOS 조건 추천 서비스는 context_recommender 저장소에서 컨테이너를 먼저 띄워야 한다(scripts/download_trained_models.sh → scripts/serve_cpu_in_docker.sh). 연결되지 않으면 조건이 비어 있을 수 있다. 이 실행에서는 마지막 재실행에서 서비스에 연결되지 않았으나, 조건은 앞선 실행에서 받아 두었다.

### 보고서 변환

보고서.md를 작성한 뒤 아래 두 스크립트로 PDF를 만든다. 워드를 거치므로 한글이 제대로 나온다.

```
python skill/synthesis-report/scripts/s10_docx.py
python skill/synthesis-report/scripts/s11_pages.py
```

쪽수는 s11_pages.py가 내보낸 PDF를 세어 정한다. 워드로 열면 글꼴과 프린터 설정에 따라 실제 PDF와 다를 수 있다.

## 8. 합성 실험에 대한 결론

### 보르티옥세틴

보르티옥세틴은 2단계 합성 경로가 제안되었다. 1단계는 2-브로모벤젠싸이올과 4-아이오도-m-자일렌의 C–S 싸이오에터 형성, 2단계는 1단계 생성물과 피페라진의 C–N 커플링(Buchwald-Hartwig)이다.

각 단계에 붙은 조건: 1단계는 ASKCOS v2가 톨루엔 용매, 팔라듐 촉매, 소듐 tert-뷰톡사이드 염기, 포스핀 리간드를 권고했고 온도는 30.7°C다. Parrot은 구리 촉매, DMF 용매, 수산화칼륨을 제시했다. 2단계는 ASKCOS v2가 톨루엔, 팔라듐, 포스핀 리간드를 권고했고 온도는 53.9°C다. Parrot은 물 용매만 제시했다. 두 모델이 촉매 금속에서 갈린다(팔라듐 대 구리). 문헌을 확인하지 않았으므로 어느 쪽이 맞는지 단정하지 않는다.

수율에 대해 말할 수 있는 것과 없는 것: 1단계는 학습 반응군이 아니므로 수율을 예측할 수 없다. 2단계는 적용 가능하지만 외삽이며, 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 피페라진(이차 아민)의 종류가 다르다. Yield-BERT가 60.58%, DRFP가 76.05%를 예측했지만, 조건 민감도가 커서(Yield-BERT 31.69%p, DRFP 49.04%p 차이) 이 숫자는 조건에 민감하다. 숫자를 믿을 수 있는 정도는 제한적이다.

실제로 실험한다면 걸릴 지점: 1단계에서는 생성물(mp 116.5°C 추정)이 반응 온도 30.7°C에서 고체라 반응 중 석출될 수 있다. 2단계에서는 Piperazine(mp 106.0°C 실측)이 반응 온도 53.9°C에서 고체라 용매에 녹이거나 잘게 흩어 넣어야 한다. 보르티옥세틴 생성물도 mp 174.64°C 추정으로 반응 온도보다 120.7°C 높아 석출된다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다. 증기압은 모두 낮아 기화 손실은 없다(episuite.json, per_step_reading).

이 경로를 실험실에서 시도할 만한가: 조건 모델을 신뢰한다면 시도해 볼 수 있다. 다만 2단계의 조건 민감도가 크므로, ASKCOS가 권고한 팔라듐 조건과 Parrot이 제시한 구리 조건 중 어느 쪽이 나은지는 실험으로 확인해야 한다. Piperazine의 용해와 생성물 석출 관리, 1단계 생성물의 석출 관리가 실제 실험에서 걸릴 점이다. 근거가 모자라는 부분은 1단계 수율 예측 불가, 촉매 금속 선택 불확실, Piperazine 실측 mp와 추정 mp의 큰 차이(7.3°C 대 106.0°C)로 인한 상태 판정 오류 가능성이다. 무엇을 더 알아야 판단할 수 있는지: Piperazine의 실제 용해 거동, 1단계 생성물의 실측 녹는점, 팔라듐 대비 구리 촉매의 이 반응에서의 활성이다.

### 셀레콕시브

셀레콕시브는 1단계 합성 경로가 제안되었다. p-하이드라지노벤젠설폰아마이드와 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온의 피라졸 고리화다.

조건: ASKCOS v2가 에탄올 용매, 26.7°C를 권고했다. 촉매나 염기는 제시하지 않았다. Parrot은 에탄올 용매와 염화수소 시약을 제시했다.

수율에 대해 말할 수 있는 것과 없는 것: 이 반응은 학습 반응군(아릴 할라이드 + 아민 C–N 커플링)이 아니다. 반응물에 아릴 할라이드가 없고, 아릴–N 결합이 새로 생기지 않았다. Yield-BERT와 DRFP 모두 적용 범위 밖이므로 수율 예측값이 없다. '모른다'가 정확한 답이다.

실제로 실험한다면 걸릴 지점: 두 반응물 모두 반응 온도 26.7°C에서 고체다. p-Hydrazinobenzenesulphonamide(mp 131.93°C 추정, 여유 -105.2°C)와 다이온(mp 56.47°C 추정, 여유 -29.8°C) 모두 solvent에 녹이거나 잘게 흩어 넣어야 한다. 셀레콕시브 생성물도 mp 158.0°C(실측)로 반응 온도보다 131.3°C 높아 반응 중 석출된다. 기화 손실은 없다(증기압 0.0~0.01 mmHg, 끓는점 여유 241~473°C). 셀레콕시브의 실측 mp(158.0°C)와 EPI Suite 추정 mp(212.62°C)가 54.6°C 차이나므로, 추정만 보고 판단했다면 녹는점을 과대평가했을 것이다(episuite.json).

이 경로를 실험실에서 시도할 만한가: 1단계 고리화 반응 자체는 문헌에 알려진 반응 유형이므로 시도 가능하다. 다만 이 보고서에서 조건 모델이 내놓은 조건은 에탄올 용매뿐이고 촉매나 산·염기 조건이 없다. 실제 반응에는 산 촉매나 반응 촉진 조건이 필요할 수 있는데, 이 모델의 출력만으로는 충분하지 않다. 수율 예측도 불가능하므로 반응 성공 여부를 예측할 근거가 없다. 무엇을 더 알아야 판단할 수 있는지: 이 고리화 반응의 문헌 조건(촉매, 온도, 시간), 두 고체 반응물의 용해 거동, 위치선택성(1,3-대 1,5-피라졸) 제어 방법이다.

### 두 표적의 비교

같은 도구(AiZynthFinder, ASKCOS, Parrot, Yield-BERT, DRFP, MOPAC, EPI Suite)를 썼는데, 보르티옥세틴은 수율 예측까지 갔고 셀레콕시브는 적용 범위 밖이었다. 차이는 반응 유형에 있다. 보르티옥세틴의 2단계는 Buchwald-Hartwig C–N 커플링으로 수율 모델의 학습 반응군 안에 들어온다. 셀레콕시브의 1단계는 피라졸 고리화로 학습 반응군 밖이다. 이 대비가 이 보고서의 핵심 메시지다. 모델은 쓰이는 곳에서만 쓸 수 있고, 학습 반응군 밖에서는 '모른다'가 정확한 답이다.

## 9. 참고문헌

1. AiZynthFinder — 합성경로 탐색. https://github.com/MolecularAI/aizynthfinder. 이 보고서에서 보르티옥세틴과 셀레콕시브의 역합성 경로를 찾는 데 사용했다. 버전 4.4.1, USPTO 확장 정책과 ZINC 재고 목록을 썼다.

2. SynthEx (submission 브랜치) — 합성경로 전략 제안. https://github.com/schwallergroup/synthex. 이 보고서에서 SynthEx의 전략 제안과 경로 검사를 확인하는 데 사용했다. 경로를 내놓지 못했으므로, 전략 문장만 참고했다.

3. ASKCOS v2 context_recommender — 반응조건 추천. https://gitlab.com/mlpds_mit/askcosv2/context_recommender. 이 보고서에서 보르티옥세틴과 셀레콕시브의 반응조건(용매, 촉매, 염기, 리간드, 온도)을 권고받는 데 사용했다. v2 응답을 주로 썼다.

4. Parrot — 반응조건 추천(종류만). https://github.com/wangxr0526/Parrot. 이 보고서에서 ASKCOS와 다른 관점의 조건을 확인하는 데 사용했다. 촉매·용매·시약의 종류만 제공한다.

5. Yield-BERT (rxn_yields) — Buchwald-Hartwig 반응 수율 예측. https://github.com/rxn4chemistry/rxn_yields. 이 보고서에서 보르티옥세틴 2단계의 수율을 예측하는 데 사용했다. 체크포인트: FullCV_01_split_2768/checkpoint-1730-epoch-10. 학습 데이터: Dreher & Doyle Buchwald-Hartwig HTE.

6. DRFP — 반응 지문 기반 수율 예측. https://github.com/reymond-group/drfp. 이 보고서에서 보르티옥세틴 2단계의 수율을 예측하는 데 사용했다. DRFP 2048/3/rings + 공개 XGBoost 모델.

7. MOPAC — 양자화학 계산. https://github.com/openmopac/mopac. 이 보고서에서 보르티옥세틴과 셀레콕시브 및 각 단계 분자의 PM6 생성열, HOMO-LUMO 간격, 쌍극자, 이온화 퍼텐셜을 계산하는 데 사용했다. 아세트산으로 pKa 계산을 검증했다(기대 4.96, 관찰 4.906, 통과).

8. EPI Suite — 물성·상태 추정. https://episuite.dev. 이 보고서에서 녹는점, 끓는점, 25°C 증기압을 추정하고 반응 온도에서의 물질 상태를 판정하는 데 사용했다. 실측값은 PubChem에서 따로 조회해 우선했다.

9. PubChem — 구조·CAS·실측 물성 조회. https://pubchem.ncbi.nlm.nih.gov. 이 보고서에서 표적과 중간체의 CAS 번호, 실측 녹는점·끓는점을 확인하는 데 사용했다. 보르티옥세틴 CID 9966051, 셀레콕시브 CID 2662, Piperazine CID 4837.

10. ZINC — AiZynthFinder의 구입 가능 목록. https://zinc.docking.org. 이 보고서에서 출발물질의 in_stock 판정에 사용했다. 실시간 재고가 아니라 목록 기준이다.

11. USPTO — ASKCOS와 Parrot의 학습 자료. 이 보고서에서 두 모델의 반응조건 예측 근거로 쓰였다.

12. Dreher & Doyle HTE 데이터 — 수율 모델의 학습·검증 자료. 이 보고서에서 Yield-BERT와 DRFP의 학습(Dreher_and_Doyle_input_data.xlsx, 행 0..2766)과 검증(행 2767..3954, 1188개)에 사용했다.

13. 하네스 — opencode 1.18.32, pi 1.10.0, feynman 0.5.85. 이 보고서에서 하네스 비교에 사용했다.

14. 이 저장소 — github.com/iuniion3287-web/organic. 실행 결과와 코드가 들어 있는 자리다. config.json, experiment/ 아래 결과 파일, skill/synthesis-report/ 아래 스크립트와 SKILL.md가 여기에 있다.
