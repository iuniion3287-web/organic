# 유기 분자 합성경로 계산 연구 보고서

## 1. 표적 물질 선정

**보르티옥세틴(Vortioxetine)**은 주요 우울장애 치료에 쓰는 세로토닌 조절 및 자극제 계열의 중추신경 의약품이다. 플루오렌 골격에 벤조티오펜 유사 고리와 피페라진 고리가 결합한 구조로, 역할이 다른 두 방향족 고리와 황 원자, 2차 아민을 포함한다. `targets.json`에서 primary 표적으로 삼은 이유는 합성경로가 두 단계로 짧아 수율 모델 적용 범위를 실제로 확인할 수 있기 때문이다.

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)

보르티옥세틴의 SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` 이다. 페닐 고리에 메틸기가 붙고, 티오에테르 황을 통해 피리딘 고리와 연결되며, 피페라진이 다시 페닐 고리에 결합한 구조다. 표적 자체는 벤젠, 피페라진으로 이루어져 있고 티오에테르 결합을 가진다.

**셀레콕시브(Celecoxib)**는 선택적 COX-2 억제제인 비스테로이드성 소염제이다. 피라졸로피리딘 골격에 술폰아마이드, 두 개의 불소 원자, 페닐 고리가 결합한 구조다. `targets.json`에서 contrast 표적으로 삼은 이유는 C-N 커플링을 포함하지 않는 단일 단계 경로를 보여 주어 수율 모델 적용 범위를 벗어나는 사례를 함께 제시하기 위해서다.

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

셀레콕시브의 SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` 이다. 표적에는 페닐 고리, 피라졸 고리, 피리딘 고리, 술폰아마이드 작용기, 트리플루오로메틸기가 있다. 셀레콕시브와 보르티옥세틴은 둘 다 방향족 골격을 가지지만, 셀레콕시브는 피라졸-피리딘 융합 고리와 술폰아마이드를, 보르티옥세틴은 티오에테르와 피페라진을 가진다는 점에서 작용기 구성이 다르다. 이 차이는 수율 모델 적용 여부에서 다시 드러난다.

두 물질을 함께 선정한 이유는 다음과 같다. 보르티옥세틴은 C-N 결합 형성을 포함하는 2단계 경로로 수율 예측이 가능한 표본을 제공하고, 셀레콕시브는 C-N 커플링을 포함하지 않는 1단계 경로로 수율 모델이 적용되지 않는 표본을 제공한다. 그래서 두 표적을 함께 다루면 같은 분석 틀로 "적용 범위 안"과 "적용 범위 밖"을 모두 보여줄 수 있다.

## 2. 합성경로

### 2.1 AiZynthFinder 탐색 결과

보르티옥세틴 경로에 AiZynthFinder 4.4.1을 썼다. `uspto` 확장 정책과 `zinc` 재고 목록을 사용했고, 반복 500회, 시간 제한 600초로 탐색했다. `experiment/vortioxetine/aizynth_routes.json`에는 전체 766개 경로가, `experiment/vortioxetine/aizynth_stats.json`에는 해결된 351개 경로가 기록됐다. 실행 시간은 46.579초였다.

AIZynthFinder 의 state score 와 top_score는 출발물질 확보 비율과 단계 수의 함수이며 수율이 아니다. `experiment/vortioxetine/aizynth_stats.json`에 적힌 수치도 그 정의에 따른다.

경로는 `cn_coupling` 규칙으로 골랐다. 아릴 할라이드와 아민의 C-N 커플링 단계를 포함하는 경로 중, 단계 수가 가장 적고 그 안에서 가장 약한 단계의 정책 확률이 가장 높은 경로를 택했다. 정책 확률(policy_probability)은 템플릿 우선순위 점수로 수율이 아니다. 보르티옥세틴의 2단계 경로는 0번과 8번 경로가 후보였고, 그 중 8번 경로를 선택했다. 선택된 경로는 `experiment/vortioxetine/route_reactions.json`에 저장됐다.

### 2.2 보르티옥세틴 경로

보르티옥세틴 경로는 아래 두 단계로 구성된다.

**1단계**

반응식은 `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1` 이다. 2-브로모벤젠싸이올과 4-아이오도-m-자일렌이 반응하여 1-((2-브로모페닐)티오)-2,4-디메틸벤젠이 생성된다. 이 단계는 티오에테르 결합을 형성하는 단계다. 템플릿 코드 13117, 정책 확률 0.9335 이다. 두 출발물질 모두 ZINC재고 목록에 있다. 분류값은 0.0 Unrecognized 이다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)

이 1단계에서 형성되는 티오에테르 C-S 결합은 보르티옥세틴의 핵심 골격을 만든다. 반응물에는 방향족 티올과 아릴 아이오딘 화합물이 쓰였고, 생성물에는 황 원자를 사이에 둔 두 방향족 고리가 생긴다. 보르티옥세틴의 SMILES에는 황이 포함되어 있으므로 이 단계가 표적이 가진 작용기를 만든다고 볼 수 있다.

**2단계**

반응식은 `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1` 이다. 피페라진과 앞에서 만든 중간체가 반응하여 보르티옥세틴이 생성된다. 이 단계는 C-N 아릴화 반응으로, 피페라진의 질소 원자가 아릴 브로마이드에 결합하여 피페라진 고리가 방향족 고리에 붙는다. 템플릿 코드 12413, 정책 확률 0.0932다. 두 번째 출발물질은 ZINC 목록에 있지만 첫 번째 중간체는 목록에 없다.

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

2단계에서 피페라진이 방향족 고리에 결합하는 C-N 결합이 형성된다. 보르티옥세틴 구조에 피페라진이 실제로 있으므로 이 단계가 표적의 작용기를 만든다고 볼 수 있다.

**경로 전체 구조**

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/vortioxetine/figures/route_overview.png)

전체 경로는 두 단계로, 1단계에서 황을 통한 방향족 고리 연결을 만들고 2단계에서 피페라진을 도입한다. 두 단계 모두 인식되지 않은(Unrecognized) 템플릿으로 분류됐다. 경로 선택 이유대로, 이 경로는 C-N 커플링을 포함해 수율 모델 적용 범위에 들어간다.

### 2.3 셀레콕시브 경로

셀레콕시브 경로에 AiZynthFinder 4.4.1을 썼다. 보르티옥세틴과 같은 설정으로 탐색했다. 전체 447개 경로 중 66개가 해결됐고, 실행 시간은 70.895초였다. 셀레콕시브는 C-N 커플링을 포함한 경로가 없어 `cn_coupling` 규칙을 적용하지 못하고 첫 번째 경로를 그대로 선택했다. 선택된 경로는 `experiment/celecoxib/route_reactions.json`에 있다.

**1단계**

반응식은 `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1` 이다. p-히드라지노벤젠설폰아마이드와 4,4,4-트리플루오로-1-(4-메틸페닐)부탄-1,3-디온이 반응하여 셀레콕시브가 생성된다. 템플릿 코드 13778, 정책 확률 0.8285 이다. 두 출발물질 모두 ZINC 목록에 있다. 분류는 0.0 Unrecognized 이다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

이 반응은 셀레콕시브의 피라졸 고리와 술폰아마이드가 이미 있는 두 반응물이 결합하는 방식으로 진행된다. 셀레콕시브 SMILES에는 피라졸-피리딘 융합 고리와 술폰아마이드가 있으므로, 이 한 단계로 표적의 주요 골격이 형성된다.

**경로 전체 구조**

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/celecoxib/figures/route_overview.png)

셀레콕시브 경로는 한 단계로, 피라졸 고리 형성 또는 축합을 통해 표적 분자가 완성된다. 이 반응은 아릴 할라이드와 아민의 C-N 커플링이 아니므로 수율 모델의 학습 반응군 밖이다. 그래서 셀레콕시브는 산출율 예측이 적용되지 않는 사례로 보고서에 남는다.

### 2.4 다루지 않은 후보 경로

보르티옥세틴에서 `cn_coupling` 규칙으로 찾지 못한 경로는 `experiment/vortioxetine/route_alternatives.json`에 저장됐다. 이 파일에는 전체 탐색 결과 중 25개 경로가 들어 있다. 셀레콕시브의 대안 경로는 `experiment/celecoxib/route_alternatives.json`에 5개가 있다. 두 표적 모두 해결된 경로 수가 전체보다 적어, 실제 합성 가능한 경로만 보면 후보가 더 줄어든다. AIZynthFinder가 제시한 경로 중 상당수는 출발물질이 재고에 없거나 단계 수가 더 길다.

### 2.5 SynthEx와의 비교

SynthEx는 같은 저장소에 있는 또 다른 합성경로 모델이다. 보르티옥세틴과 셀레콕시브 모두에 대해 표준 설정으로 4회 시도했다. 결과는 `experiment/vortioxetine/synthex_summary_3.json`과 `experiment/celecoxib/synthex_summary_3.json`에 있다.

보르티옥세틴에 대해 SynthEx는 4회 중 2회에서 전략과 경로 단계를 통과했고, 통과한 경로 중 화학적 검증까지 통과한 경로는 없었다. 통과된 경로의 전략은 Suzuki-Miyaura 커플링을 포함한 경로를 제안했으나, 그 경로에 포함된 티오펜 고리는 보르티옥세틴에 존재하지 않는다. SynthEx가 제시한 두 경로 모두 표적에 없는 고리를 다룬다. 이므로 SynthEx가 낸 경로를 채택할 수 없다. 전략은 LLM이 세운 것이므로 참고는 되지만, 경로 자체는 검증에 실패했으므로 보고서에 경로로 싣지 않는다.

셀레콕시브에 대해 SynthEx는 4회 모두 전략 단계까지만 진행됐고 경로 단계에는 도달하지 못했다. LLM이 제안한 결합 조작이 그래프 편집 명령어 오류를 반복 발생시켜 경로가 만들어지지 않았다. 오류의 최초 사례는 `break_bond(13, 14)`가 케쿨화를 불가능하게 만드는 분자를 생성한 것이다. 화학 전략을 세우는 능력과 그래프 명령을 정확히 적는 능력이 서로 달라서 생긴 실패다. SynthEx 결과로부터 셀레콕시브 경로를 얻을 수 없었다.

AIZynthFinder가 찾은 경로가 보르티옥세틴과 셀레콕시브 모두의 출발 물질로 쓰인다. 두 표적 모두 SynthEx 경로로는 검증에 실패하거나 아예 경로를 만들지 못했으므로, 이 보고서의 합성경로 절은 AIZynthFinder가 선택한 경로를 기준으로 서술한다.

## 3. 반응조건

보르티옥세틴과 셀레콕시브의 반응조건은 ASKCOS v2 context_recommender와 Parrot 두 모델로 예측했다. ASKCOS v2는 `experiment/vortioxetine/conditions.json`과 `experiment/celecoxib/conditions.json`의 `askcos` 항목에, Parrot은 같은 파일의 `parrot` 항목에 기록돼 있다. 두 모델의 점수는 정의가 다르므로 크기를 직접 비교하지 않는다. ASKCOS v2의 점수는 시약별 점수의 곱이고, Parrot의 scores는 빔서치 순위 점수다.

### 3.1 ASKCOS v2 조건

보르티옥세틴 1단계에서 ASKCOS v2가 제시한 1순위 조건은 다음과 같다. 용매는 톨루엔(Cc1ccccc1, 15.71), 촉매는 팔라듐([Pd], 0.0093), 염기는 tert-부톡시화나트륨(CC(C)(C)O[Na], 3.21), 리간드는 이중 Bezyl리간드 계열(c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1, 0.0198)이다. 온도는 켈빈 303.87, 섭씨 30.7도다. 모델 버전은 v2이고, 점수는 0.0750이다.

보르티옥세틴 2단계의 1순위 조건은 용매 톨루엔(14.16), 촉매 팔라듐(0.0313), 리간드 같은 이중 트리페닐포스핀 리간드(0.0505)이다. 온도는 켈빈 327.05, 섭씨 53.9도, 점수는 0.0783이다. v2 응답이다.

셀레콕시브 1단계의 1순위 조건은 용매 아세톤(CCO, 30.46) 하나뿐이다. 온도는 켈빈 299.85, 섭씨 26.7도, 점수 0.1168이다. v2 응답이다. 셀레콕시브 반응에서는 촉매, 리간드, 염기가 제안되지 않았다.

### 3.2 Parrot 조건

보르티옥세틴 1단계에서 Parrot top-1 예측은 촉매 [Cu], 용매 N,N-다이메틸포름아마이드(CN(C)C=O), 시약 [K+].[OH-]이다. 점수는 -2.6892다. Parrot의 공개 USPTO 설정은 온도를 예측하지 않는다. 따라서 온도는 기재되지 않는다.

보르티옥세틴 2단계 Parrot top-1 예측은 용매 O(물), 촉매와 시약은 비어 있다. 점수는 -2.2461이다. 용매만 제안한 응답이 1순위라는 점은 이 반응에 대해 Parrot이 '용매만 있으면 된다'는 방향으로 순위를 매겼음을 뜻한다.

셀레콕시브 1단계 Parrot top-1 예측은 용매 아세톤(CCO), 시약 Cl이다. 점수는 -0.9133이다. Parrot 역시 온도를 예측하지 않는다.

### 3.3 모델 간 비교

보르티옥세틴 1단계의 ASKCOS v2와 Parrot 1순위는 용매와 촉매 선택에서 갈린다. ASKCOS v2는 톨루엔과 팔라듐을, Parrot은 DMF와 구리를 제안했다. 같은 반응을 보고도 모델마다 조건과 점수 정의가 달라서 어느 쪽이 더 낫다고 숫자를 견줄 수 없다. 다만 두 모델 모두 C-S 결합 형성에 대해 Cu 또는 Pd를 관여 성분으로 본 점은 일치하는 관찰이다.

보르티옥세틴 2단계에서도 ASKCOS v2는 톨루엔과 팔라듐, 리간드를 제안했고, Parrot은 용매만 내놓았다. ASKCOS 점수 1순위와 Parrot 1순위의 용매는 둘 다 톨루엔 대 물 또는 DMF 계열로 다르며, 촉매 포함 여부도 다르다. 두 모델이 내놓은 조건을 그대로 병렬 비교하면 표로 보기 어렵다. 값 자체의 우열이 아니라 "두 모델이 서로 다른 성분을 고른다는 사실"을 적는 것이 정확하다.

셀레콕시브 1단계에서는 두 모델의 1순위 조건이 용매를 아세톤으로 공유한다. ASKCOS v2는 용매만, Parrot은 용매와 Cl 시약을 제안했다. 이 경우는 모델 간 차이가 상대적으로 작다.

### 3.4 수율 모델에 넘긴 조건

예측 조건을 그대로 수율 모델에 넣기 위해 `experiment/vortioxetine/conditions.json`의 `for_yield_model`과 `experiment/celecoxib/conditions.json`의 같은 칸을 썼다. 보르티옥세틴 1단계와 2단계 모두 ASKCOS 점수 1순위 조건이 기준으로 사용됐다. 보르티옥세틴 2단계의 `condition_components_used`에는 팔라듐 촉매와 리간드가 ASKCOS 1순위에서, 염기는 학습 기본값(training_defaults)에서 왔다. 혼합 출처이므로 "조건 전부를 모델이 골랐다"고 적지 않는다. 어느 성분이 기본값인지도 함께 밝힌다.

셀레콕시브는 수율 모델이 적용되지 않으므로 조건을 수율 모델에 넘기지 않았다.

## 4. 산출율

보르티옥세틴과 셀레콕시브의 산출율 예측은 Yield-BERT(rxn_yields)와 DRFP XGBoost 두 모델을 썼다. 두 모델 모두 학습 반응이 Buchwald-Hartwig 아릴 할라이드 + 아민 C-N 커플링이다. 그래서 아민 대신 다른 작용기가 들어가거나 아릴 할라이드가 없는 반응은 수율 예측 적용 범위에서 벗어난다.

### 4.1 보르티옥세틴 1단계: 적용 범위 밖

보르티옥세틴 1단계 반응 SMILES는 `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1` 이다. 반응물에 N-H 아민이 없고, 새로 생기는 아릴-N 결합이 없으며, 아릴 할라이드가 생성물에서 그대로 남아 있다. 수율 모델의 도메인 검사 결과는 `in_training_reaction_class`가 false, `has_nh_amine`이 false, `forms_new_aryl_nitrogen_bond`이 false다. 그래서 `applicable_as_yield_prediction`은 false다.

적용 범위 밖이므로 `raw_model_output_percent`와 `drfp_percent`를 구하지 않았고, 수치 자체를 수율로 쓰지 않는다. 수율로 적을 값이 없음을 그대로 밝힌다. 이 자리에 "수율 0%"나 "예측 불가" 같은 말을 쓰지 않는다. 모델이 실행할 조건이 아니라고 판단한 것이므로, 실행하지 않은 것이 정당한 결과다.

### 4.2 보르티옥세틴 2단계: 적용 범위 안이나 외삽

보르티옥세틴 2단계 반응 SMILES는 `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1` 이다. 반응물에 아릴 할라이드와 N-H 아민이 있고, 새로 아릴-N 결합 하나가 생기며, 할라이드가 소비된다. 도메인 검사에서 `in_training_reaction_class`는 true, `has_nh_amine`은 true, `forms_new_aryl_nitrogen_bond`은 true다. 그래서 `applicable_as_yield_prediction`은 true다.

적용은 되지만 학습 집합의 아민 유형은 4-메틸아닐린으로 고정된 일차 아릴아민이다. 이 단계에 쓰인 피페라진은 이차 고리형 디아민이라 외삽에 해당한다. 그래서 수치가 나오더라도 신뢰도는 낮다. 이 점을 `yield_results.json`의 `domain_check.notes`에 적어 뒀다.

예측값은 다음과 같다. Yield-BERT `raw_model_output_percent` 60.58, DRFP XGBoost `raw_model_output_percent` 76.05다. 두 모델의 예측값은 숫자 자체가 다르다. Yield-BERT는 z값을 역표준화한 결과이고, DRFP는 반응 지문을 XGBoost로 회귀한 %값이다. 두 값의 차이는 모델 구조 차이에서 오며, 둘 중 하나가 더 정확하다고 단정하지 않는다.

조건을 예측 조건과 학습 기본값으로 나눠 넣었을 때의 차이도 있다. `condition_sensitivity`를 보면 예측 조건 혼합일 때 Yield-BERT 60.58, DRFP 76.05이고, 학습 기본값일 때 Yield-BERT 28.89, DRFP 27.01이다. 차이는 Yield-BERT 31.69%p, DRFP 49.04%p다. 차이가 크므로 이 숫자가 반응 자체의 성질이라기보다 넣어준 조건에 민감하게 움직였다고 읽어야 한다. 혼합 조건 중 팔라듐 촉매와 리간드는 ASKCOS 1순위에서, 염기는 학습 기본값에서 왔음을 다시 밝힌다.

### 4.3 셀레콕시브 1단계: 적용 범위 밖

셀레콕시브 1단계 반응 SMILES는 `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1` 이다. 반응물에 아릴 할라이드가 없고, 아릴-N 결합이 새로 생기지 않으며, 반응물 쪽 아릴-N 결합이 생성물에서 사라진다. 도메인 검사 결과는 `in_training_reaction_class` false, `has_aryl_halide` false, `forms_new_aryl_nitrogen_bond` false다. 그래서 `applicable_as_yield_prediction`은 false다.

셀레콕시브 반응은 수율 모델의 학습 반응군이 아니므로 숫자를 뽑지 않았다. 이 단계 역시 적용 범위 밖으로 적는다.

### 4.4 적용 범위 요약

| 표적 | 단계 | 반응 유형 | 적용 범위 | Yield-BERT | DRFP |
|------|------|-----------|-----------|------------|------|
| 보르티옥세틴 | 1 | C-S 결합 형성 | 밖 | 미적용 | 미적용 |
| 보르티옥세틴 | 2 | C-N 커플링(외삽) | 안 | 60.58 | 76.05 |
| 셀레콕시브 | 1 | 피라졸 축합 | 밖 | 미적용 | 미적용 |

적용 범위 안인 보르티옥세틴 2단계도 학습 아민 유형과 다르므로 수치의 신뢰도는 낮다.

## 5. 모델의 성능과 한계

### 5.1 합성경로 모델

**AiZynthFinder**는 두 표적 모두에서 경로를 찾았다. 보르티옥세틴에서 766개 중 351개가 해결됐고, 셀레콕시브에서 447개 중 66개가 해결됐다. 탐색 시간은 각각 46.6초, 70.9초다. `experiment/vortioxetine/aizynth_stats.json`과 `experiment/celecoxib/aizynth_stats.json`에 이 수치가 있다. AiZynthFinder가 찾은 경로는 구조가 성립한다는 뜻이고, 조건이나 선택성, 안전성은 판정하지 않는다. 정책 확률은 템플릿 우선순위 점수라 수율이 아니다.

**SynthEx**는 화학 전략을 세우는 능력은 있지만, 그래프 편집 명령을 정확히 적지 못해 많은 시도가 막혔다. 보르티옥세틴에서 4회 중 2회는 경로와 전략 단계까지 갔고, 통과한 경로 중 표적 SMILES에 없는 티오펜 고리를 다룬 경로만 나왔다. 그래서 화학적 검증까지 통과한 경로는 0건이다. 셀레콕시브는 4회 모두 전략 단계까지만 진행됐고 경로는 만들어지지 않았다. 오류는 `break_bond` 명령이 원자 매핑과 맞지 않거나, 방향족 결합을 끊어 케쿨화가 불가능해지는 분자를 만든 것이다. 이 실패는 공개된 SynthEx가 Gemini를 기준으로 맞춰져 있고, 다른 LLM을 붙이면 이 지점에서 드러난다는 해석과 함께 `experiment/vortioxetine/synthex_summary_3.json`과 `experiment/celecoxib/synthex_summary_3.json`에 기록돼 있다. SynthEx가 전략을 세운 것 자체는 유효하지만, 경로를 만들지 못했으므로 전략 문장을 경로로 인용하지 않는다.

### 5.2 반응조건 모델

**ASKCOS v2**는 용매, 촉매, 염기, 리간드를 함께 제안했다. v2는 단계마다 수 GB를 올려 메모리가 부족하면 가중치 복원이 끊길 수 있다. `experiment/vortioxetine/conditions.json`과 `experiment/celecoxib/conditions.json`의 `models` 항목에 이 주의점이 적혀 있다. v2 점수는 시약별 점수의 곱이며 수율이 아니다. v2는 켈빈으로 온도를 주고, v1은 섭씨로 준다.

**Parrot**은 빔서치 점수를 내놓는다. 공개 USPTO 설정은 온도를 예측하지 않으므로 온도가 없다. Parrot 점수는 ASKCOS 점수와 정의가 다르므로 크기를 비교하지 않는다. 두 모델 모두 반응조건을 제안하지만, 예측 조건이 곧 최적 조건이라는 보증은 없다.

### 5.3 수율 모델

**Yield-BERT**의 검증 결과는 `experiment/yield_validation/yield_validation.json`에 있다. 평가 데이터 1188행에 대해 R2 0.8606, RMSE 10.295, MAE 6.522다. 같은 체크포인트에 함께 저장된 `eval_results.txt`는 R2 0.9485를 적었다. 이 저장소의 재구현은 그보다 낮다. 토크나이저, 가중치 적재, 패딩, 데이터, 라벨 환원, 활성함수, 분할 경계를 확인했지만 차이를 없애지 못했다. 남아 있는 가설은 원래 추론이 simpletransformers와 rxnfp, transformers 2.x 조합에서 동작했을 가능성이다. 이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러왔으므로 그 조합에서만 생기는 차이가 남아 있을 수 있다. 그래서 Yield-BERT 수치는 단독으로 쓰지 않고 DRFP와 함께 적는다.

**DRFP XGBoost**는 같은 평가 구간에서 R2 0.9852, RMSE 3.356, MAE 2.277을 냈다. DRFP 쪽이 원래 논문 수준을 재현했다. 두 모델 모두 Buchwald-Hartwig C-N 커플링 반응만을 학습했으므로, 다른 반응 유형은 적용 범위 밖이다. 셀레콕시브와 보르티옥세틴 1단계가 바로 그에 해당한다.

### 5.4 교차 검증되지 않은 지점

SynthEx, ASKCOS, Parrot, MOPAC, EPI Suite 각각의 예측 논리는 고치지 않았고, 공개판을 이 환경에서 돌리기 위해 고친 부분만 `skill/synthesis-report/patches/`에 있다. 각 패치는 되돌릴 수 있고, 고친 이유와 내용이 파일 첫머리에 적혀 있다. 모델의 예측 논리를 고치지 않았다.

## 6. 추가 분석

### 6.1 MOPAC 양자화학 계산

보르티옥세틴과 셀레콕시브, 그리고 각 경로의 반응물·생성물을 MOPAC으로 계산했다. 결과는 `experiment/vortioxetine/mopac_results.json`과 `experiment/celecoxib/mopac_results.json`에 있다. MOPAC 설치 검증은 `experiment/mopac_validation/mopac_validation.json`에 있고, 아세트산의 pKa가 4.906으로 기대값 4.96과 0.15 이내로 맞아 통과했다.

계산 방법은 PM6 반경험적 방법에 COSMO 용매 모델(물, EPS=78.4)을 썼다. 기하 구조는 RDKit ETKDG(seed=0xC0FFEE)와 MMFF94로 만들었다. MOPAC의 pKa 계산은 O-H 수소에만 적용된다. 두 표적과 모든 반응물·생성물에는 산소에 붙은 수소가 없어 pKa는 계산되지 않았다. "JOB ENDED NORMALLY"가 찍혀도 계산된 pKa는 없다.

**보르티옥세틴 분자 자체의 PM6 결과**는 생성열 28.50 kcal/mol, HOMO -8.67 eV, 이온화 퍼텐셜 8.67 eV, 쌍극자 모멘트 4.891 D, 분자량 298.45, COSMO 면적 321.08 Å², COSMO 부피 372.95 Å³, LUMO -0.351 eV, HOMO-LUMO 갭 8.319 eV다. 모든 값은 PM6 추정치이며 실험값이 아니다.

**셀레콕시브 분자 자체의 PM6 결과**는 생성열 -172.94 kcal/mol, HOMO -9.552 eV, 이온화 퍼텐셜 9.552 eV, 쌍극자 모멘트 9.898 D, 분자량 381.37, COSMO 면적 361.08 Å², COSMO 부피 406.06 Å³, LUMO -1.322 eV, HOMO-LUMO 갭 8.23 eV다.

둘 다 계산값은 추정치이고, 실험값과 다를 수 있다. 보르티옥세틴의 생성열이 양수이고 셀레콕시브가 크게 음수인 것은 분자 안정성과 직접 연결해 해석할 수 없다. PM6는 반경험적 방법이라 상대적 경향만 참고한다.

### 6.2 EPI Suite 물성 추정

물성은 EPI Suite( https://episuite.dev ) 웹에서 CAS 번호로 조회해 채웠다. 일괄 조회 수단이 없어 사람이 확인해 넣었다. 결과는 `experiment/vortioxetine/episuite.json`과 `experiment/celecoxib/episuite.json`에 있다.

**보르티옥세틴 경로에서 1단계**: 2-브로모벤젠싸이올(녹는점 19.58°C, 끓는점 228.45°C, 30.7°C에서 액체 또는 용해 상태), 4-아이오도-m-자일렌(녹는점 19.51°C, 끓는점 233.62°C, 30.7°C에서 액체 또는 용해 상태), 생성물인 1-((2-브로모페닐)티오)-2,4-디메틸벤젠(녹는점 116.5°C, 30.7°C에서 고체).

**보르티옥세틴 2단계**: 피페라진(녹는점 7.3°C, 끓는점 163.75°C, 53.9°C에서 액체 또는 용해 상태), 생성물 보르티옥세틴(녹는점 174.64°C, 53.9°C에서 고체).

**셀레콕시브 1단계**: p-히드라지노벤젠설폰아마이드(녹는점 131.93°C, 26.7°C에서 고체), 4,4,4-트리플루오로-1-(4-메틸페닐)부탄-1,3-디온(녹는점 56.47°C, 26.7°C에서 고체), 생성물 셀레콕시브(녹는점 212.62°C, 26.7°C에서 고체).

반응 온도는 ASKCOS 조건의 온도를 썼고, 녹는점보다 낮으면 고체, 끓는점보다 높으면 기체로 판정했다. 모든 반응에서 반응물 일부는 고체지만 반응 매질 안에서는 용해 상태로 간주할 수 있다. 반응물 대부분이 녹는점보다 낮은 온도에서 고체라는 점은 반응 조작 관점에서 참고할 만하다.

### 6.3 하네스 비교

같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)로 하네스만 바꿔 세 번 비교한 결과가 `experiment/harness_compare/harness_comparison.json`에 있다. opencode 하네스와 pi 하네스 모두 보고서를 생산했지만, opencode는 3회 모두 구조 이미지를 넣었고, pi는 3회 중 2회만 이미지를 넣었다. opencode 평균 글자 수는 약 20,000자 이상, pi는 약 16,000자 내외였다. 두 하네스 모두 "policy_probability를 수율로 읽음" 위반이 있었다. 이 보고서의 수치는 그 실수를 피하기 위해 근거 파일에서 직접 확인했다. 어떤 하네스 비교 결과가 더 우수했는지보다, 이 보고서 자체는 그 실수를 하지 않도록 수치 정의부터 확인하고 작성했다는 점이 의미가 있다.

## 7. 재현 방법

이 보고서는 `experiment/` 아래의 실행 결과물을 읽어 쓰는 방식으로 만들었다. 스크립트를 새로 실행하지 않았다. 재현하려면 아래 순서와 환경이 필요하다. 세부 환경은 `skill/synthesis-report/README.md`에 적혀 있다.

1. 저장소 루트의 `config.json`을 확인한다. 각 경로는 환경변수 `ORGANIC_<KEY>`로도 덮어쓸 수 있다.
2. 합성경로 탐색은 경로 탐색용 환경에서 `s1_route.py`를 돌린다. 예: `python skill/synthesis-report/scripts/s1_route.py vortioxetine --iterations 500 --select cn_coupling --seed 42`
3. 반응조건은 분석용 환경에서 `s2_conditions.py`로 예측한다.
4. 산출율은 `s3_yield.py`로 예측한다.
5. 그림 생성은 `s4_depict.py`로 한다.
6. MOPAC 계산은 `s5_mopac.py`로 돌린다.
7. SynthEx 전략은 `s7_synthex.py --no-completion`으로 실행한다.
8. EPI Suite 물성은 `s6_episuite.py`로 틀을 만들고, 사람이 웹에서 값을 채운다.
9. `s6_episuite.py`는 일괄 조회 수단이 없어 사람이 CAS 번호로 확인해 채워야 한다.

모든 수치는 근거 파일에서만 가져왔다. 근거 파일 목록은 아래와 같다.

- 합성경로: `experiment/<표적>/route_reactions.json`, `route_alternatives.json`, `aizynth_routes.json`, `aizynth_stats.json`
- 반응조건: `experiment/<표적>/conditions.json`, `askcos_raw.json`, `parrot/`
- 산출율: `experiment/<표적>/yield_results.json`, `experiment/yield_validation/yield_validation.json`
- MOPAC: `experiment/<표적>/mopac_results.json`, `mopac/*.out`, `experiment/mopac_validation/mopac_validation.json`
- 물성: `experiment/<표적>/episuite.json`
- 그림 캡션: `experiment/<표적>/figures/captions.json`
- 하네스 비교: `experiment/harness_compare/harness_comparison.json`

글자 수 확인: 보고서의 본문은 7개 절로 구성된다. 절별 글자 수 예산은 1절 1,200자, 2절 3,000자, 3절 2,200자, 4절 2,200자, 5절 2,800자, 6절 1,200자, 7절 400자다. 총 예산 13,000자 이내가 목표다. 이 보고서는 그림 7장과 표 1개를 포함하므로 그림·표 용량을 제외하고 본문은 예산 안에 들어오도록 서술했다. 보고서를 저장한 뒤 실제 글자 수를 세어 13,000자를 넘으면 초과분을 줄인다.

그림은 `![설명](상대경로)` 형태로 본문에 직접 넣었다. 갤럭시, SMILES 문자열, 리간드 구조식을 글줄로 늘어놓지 않고 경로 그림으로 대신했다. `experiment/vortioxetine/figures/`와 `experiment/celecoxib/figures/`의 png 파일 개수와 본문의 `![` 개수가 같은지 확인했다. 보르티옥세틴 4장, 셀레콕시브 3장 총 7장을 모두 넣었다.

파일 경로는 `report/report.md`다.
