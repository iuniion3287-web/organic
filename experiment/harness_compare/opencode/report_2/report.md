# 합성경로·반응조건·산출율 예측 보고서

## 1. 표적 물질 선정

### 보르티옥세틴 (Vortioxetine)

보르티옥세틴(Brintellix, Lundbeck)은 주요우울장애를 치료하는 약으로 2013년 미국 FDA 승인을 받았다. 이 약은 세로토닌 재흡수를 막는 동시에 여러 세로토닌 수용체에 각각 다르게 작용하는 다중모드(multimodal) 약물이다. 재흡수만 막는 기존 SSRI 계열과 작용 방식이 다르며, 우울증 환자에서 흔히 함께 나타나는 인지기능 저하에 대한 효과가 따로 보고되어 왔다. 우울증 치료제가 기분에만 작용한다고 생각했는데, 이 약은 인지기능 쪽을 따로 겨냥한다는 점이 눈에 들어왔다. 분자를 열어 보니 황 하나가 두 벤젠 고리를 잇고 거기에 피페라진이 붙은 단순한 모양인데, 그 단순한 구조가 여러 수용체에 다르게 작용한다는 점이 궁금했다.

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)

보르티옥세틴의 SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`이다. 벤젠 고리 2개와 피페라진 고리 1개로 이루어져 있고 싸이오펜 고리는 없다. 만들어야 할 결합은 두 가지다. 하나는 두 벤젠 고리를 잇는 C–S 싸이오에터 결합이고, 다른 하나는 벤젠과 피페라진을 잇는 C–N 결합이다. 두 벤젠이 직접 맞붙은 바이아릴 C–C 결합은 이 분자에 없다.

이 표적을 고른 이유는 2013년 승인된 다중모드 항우울제이기 때문이다. 공개된 공정 경로가 2단계이고 그 중 한 단계가 아릴할라이드+아민 C–N 커플링(Buchwald-Hartwig)이라, 수율 모델(Yield-BERT/DRFP)의 학습 반응군 안에 들어온다. 경로·조건·수율 세 가지를 모두 모델 출력으로 채울 수 있는 표적이다.

### 셀레콕시브 (Celecoxib)

셀레콕시브(Celebrex, Pfizer)는 골관절염·류마티스관절염의 염증과 통증을 치료하는 선택적 COX-2 억제제로 1998년 미국 FDA 승인을 받았다. COX-1과 COX-2 중 COX-2만 골라 막는 약으로, 기존 소염진통제가 COX-1까지 막아 위장관 부작용을 일으키던 문제를 피하려는 설계였다. 같은 계열의 로페콕시브가 심혈관 위험 때문에 2004년 시장에서 내려간 뒤에도 셀레콕시브는 남아 쓰이고 있다. 효소 두 가지 중 하나만 골라 막는다는 발상이 흥미로웠다. 같은 설계로 만든 약이 하나는 퇴출되고 하나는 남았다는 점도 함께 찾아보게 됐다. 구조를 보니 가운데 피라졸 고리를 사이에 두고 설폰아마이드와 트라이플루오로메틸이 양쪽에 붙어 있어, 이 고리를 어떻게 만드느냐가 합성의 핵심이겠다고 생각했다.

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

셀레콕시브의 SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`이다. 벤젠 고리 2개와 피라졸 고리 1개로 이루어져 있다. 한쪽 벤젠에 설폰아마이드가, 다른 쪽에 메틸이 붙어 있다. 핵심 결합은 가운데 피라졸 고리를 닫는 고리화다. 1,3-다이케톤과 아릴하이드라진이 축합해 고리를 만든다. 아릴 할라이드와 아민이 만나는 C–N 커플링은 이 경로에 없다. 셀레콕시브의 고리는 벤젠 둘과 피라졸 하나로 모두 세 개다. 설폰아마이드가 붙은 벤젠은 그 벤젠 둘 중 하나이지 따로 있는 고리가 아니다.

이 표적은 선택적 COX-2 억제제다. 공개 경로의 핵심 단계가 1,3-디케톤+아릴하이드라진의 피라졸 고리화라 수율 모델의 학습 반응군 밖이다. 보르티옥세틴과 대비해 모델이 쓰이는 경우와 쓰이지 못하는 경우를 같은 절차로 비교하기 위해 선택했다. 또한 1,5-와 1,3-위치이성체가 생기는 위치선택성 문제가 있어 구조 예측 모델의 한계를 드러낸다.

### 두 표적을 견주어

보르티옥세틴은 아릴 할라이드+아민 C–N 커플링을 포함해 수율 모델의 학습 반응군 안에 들어오고, 셀레콕시브는 피라졸 고리화가 핵심이라 학습 반응군 밖이다. 두 표적을 같은 절차로 비교하면 모델이 어디까지 갈 수 있고 어디서 멈추는지 드러난다. 보르티옥세틴에 2단계 경로가 얻은 반면 셀레콕시브는 1단계 경로가 얻어졌고, 수율 예측은 보르티옥세틴의 2단계에서만 적용 가능했다.

## 2. 합성경로

### 보르티옥세틴의 합성경로

AiZynthFinder 4.4.1로 보르티옥세틴을 탐색했다. 설정 파일의 확장 정책은 uspto, 재고 목록은 zinc였고, 500회 반복·시간 제한 600초·시드 42로 돌렸다. 탐색은 46.6초 만에 끝났고 노드 1,548개를 확장해 경로 766개를 찾았으며 그중 351개가 구매 가능 출발물질로 해결되었다. 첫 해결책은 0.18초 만에 나왔다. 출처: `experiment/vortioxetine/aizynth_stats.json`.

| 항목 | 값 | 무엇을 재는 값인가 |
|---|---|---|
| 반복 요청 | 500회 | AiZynthFinder 탐색 반복 횟수 |
| 탐색 시간 | 46.6초 | 실제 탐색 경과 시간 |
| 찾은 경로 | 766개 | policy가 확장한 전체 경로 수 |
| 해결 경로 | 351개 | 출발물질이 ZINC에 모두 있는 경로 수 |
| 첫 해결 시간 | 0.18초 | 첫 해결 경로가 나온 반복 시점 |
| top_score | 0.9976 | 출발물질 확보 비율과 단계 수의 함수. 수율이 아니다 |

선택 규칙은 cn_coupling이다. 아릴 할라이드+아민 C–N 커플링 단계를 포함하는 경로 중 단계 수가 가장 적고 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로를 골랐다. 정책 확률 0.9335인 1단계와 0.0932인 2단계로 이루어진 경로(인덱스 8)가 뽑혔다. 이 규칙을 고른 이유는 수율 모델(Yield-BERT, DRFP)의 학습 반응군이 바로 그 반응이어서, 이 경로를 골라야 수율까지 비교할 수 있기 때문이다. 선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다. 출처: `experiment/vortioxetine/route_reactions.json`.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)

**1단계**는 2-브로모니트로티오펜(`Sc1ccccc1Br`)과 4-아이오도-m-자일렌(`Cc1ccc(I)c(C)c1`)이 반응해 1-((2-브로모페닐)티오)-2,4-다이메틸벤젠(`Cc1ccc(Sc2ccccc2Br)c(C)c1`)을 만든다. 반응식(역합성 방향): `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`. 템플릿 코드 13117, 정책 확률 0.9335, 분류 0.0 Unrecognized. 두 출발물질 모두 ZINC에 있다.

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

**2단계**는 피페라진(`C1CNCCN1`)과 1단계 생성물이 반응해 보르티옥세틴(`Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`)을 만든다. 반응식: `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`. 템플릿 코드 12413, 정책 확률 0.0932, 분류 0.0 Unrecognized. 피페라진은 ZINC에 있으나 중간체는 ZINC에 없다. 출처: `experiment/vortioxetine/route_reactions.json`.

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다](experiment/vortioxetine/figures/route_overview.png)

두 단계 모두 템플릿 분류가 0.0 Unrecognized여서 모델이 화학 유형으로 명명하지 못했다. 정책 확률은 템플릿 우선순위 점수이며 수율이나 실험 성공확률이 아니다. 1단계의 0.9335는 높다는 뜻이지 수율이 93%라는 뜻이 아니다. 2단계의 0.0932는 낮다는 뜻이지 수율이 9%라는 뜻이 아니다.

선택하지 않은 경로는 `experiment/vortioxetine/route_alternatives.json`에 25개 저장돼 있다. 보르티옥세틴을 한 단계로 만드는 경로(인덱스 0: 티오에터 직접 조립, 정책 확률 0.5792), 2단계지만 출발물질이 다른 경로(인덱스 4: 아닐린 유도체로 1단계, 정책 확률 0.0257) 등이 있다. cn_coupling 규칙으로 고른 경로는 1단계가 티오에터 결합이고 2단계가 Buchwald-Hartwig 아민 커플링이어서, 두 단계의 성격이 서로 다르다.

### 셀레콕시브의 합성경로

AiZynthFinder 4.4.1로 셀레콕시브를 같은 조건으로 탐색했다. 500회 반복·시간 제한 600초·시드 42로 돌렸고, 70.8초 만에 끝났다. 노드 1,129개를 확장해 경로 447개를 찾았으며 그중 66개가 해결되었다. 첫 해결책은 0.18초 만에 나왔다. 출처: `experiment/celecoxib/aizynth_stats.json`.

| 항목 | 값 | 무엇을 재는 값인가 |
|---|---|---|
| 반복 요청 | 500회 | AiZynthFinder 탐색 반복 횟수 |
| 탐색 시간 | 70.8초 | 실제 탐색 경과 시간 |
| 찾은 경로 | 447개 | policy가 확장한 전체 경로 수 |
| 해결 경로 | 66개 | 출발물질이 ZINC에 모두 있는 경로 수 |
| 첫 해결 시간 | 0.18초 | 첫 해결 경로가 나온 반복 시점 |
| top_score | 0.9976 | 출발물질 확보 비율과 단계 수의 함수. 수율이 아니다 |

선택 규칙은 cn_coupling이지만 셀레콕시브 경로에는 아릴 할라이드+아민 C–N 커플링이 없어 첫 경로(인덱스 0)를 그대로 썼다. 정책 확률 0.8285, 1단계 경로다. 이 표적은 수율 모델 적용 밖이다. 출처: `experiment/celecoxib/route_reactions.json`.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

**1단계**는 p-하이드라지노벤젠설폰아마이드(`NNc1ccc(S(N)(=O)=O)cc1`)와 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온(`Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`)이 반응해 셀레콕시브(`Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`)를 만든다. 반응식: `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`. 템플릿 코드 13778, 정책 확률 0.8285, 분류 0.0 Unrecognized. 두 출발물질 모두 ZINC에 있다.

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다](experiment/celecoxib/figures/route_overview.png)

선택하지 않은 경로는 `experiment/celecoxib/route_alternatives.json`에 5개 저장돼 있다. 모두 1단계 경로이며, 출발물질이 다른 조합(인덱스 1: 엔올 형태, 인덱스 2: 아세틸벤젠+트라이플루오로아세테이트+하이드라진 3성분) 등이 있다. 셀레콕시브의 경로에는 아릴 할라이드가 관여하지 않으므로 Yield-BERT와 DRFP의 학습 반응군(아릴 할라이드+아민 C–N 커플링)에 들어가지 않는다.

### SynthEx가 내놓은 전략

SynthEx(submission 브랜치, Solar solar-pro-4)는 두 표적 모두 전략 단계까지만 통과했다. 표지 단계(routes)에서 막혔다. 보르티옥세틴에서는 4회 시도 중 2회가 경로를 냈으나 그중 표적 구조와 대조해 걸리는 것이 없는 경로는 0회였다. 셀레콕시브는 4회 모두 표지 단계에서 막혀 경로를 내지 못했다.

보르티옥세틴에서 SynthEx가 낸 전략 중 하나는 "Form the biaryl C-C bond between the thiophene and phenyl rings using a Suzuki-Miyaura cross-coupling reaction"이다. 이 경로는 싸이펜 고리를 말하는데, 보르티옥세틴에는 싸이펜 고리가 없다. 표적 SMILES(`CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`)에는 벤젠 2개와 피페라진 1개만 있다. SynthEx의 검사를 통과했더라도 화학적으로 성립하지 않는 경로다. 출처: `experiment/vortioxetine/synthex_summary.json`, `experiment/vortioxetine/synthex_summary_1.json`.

SynthEx가 막힌 이유는 RouteBuilder에서 결합 조작 명령이 원자 매핑 번호와 맞지 않거나 방향족 결합을 끊으려 해서다. 보르티옥세틴의 첫 시도 오류: "step S1: execute_ops failed: Op [0] change_bond_order: ValueError: no bond exists between atoms 6 and 4". 셀레콕시브 오류: "cannot change the order of an aromatic bond". 공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다. 출처: `experiment/vortioxetine/synthex_summary.json`, `experiment/celecoxib/synthex_summary.json`.

## 3. 반응조건

### 보르티옥세틴의 반응조건

반응조건은 ASKCOS v2 context_recommender와 Parrot 두 모델이 예측했다. ASKCOS v2는 시약별 점수의 곱으로 점수를 내고, Parrot은 빔서치 순위 점수로 점수를 낸다. 정의가 다르므로 두 점수의 크기를 견주지 않는다. ASKCOS 온도는 켈빈으로 오므로 섭씨로 적을 때 273.15를 뺐다. Parrot의 공개 USPTO 설정은 온도를 예측하지 않으므로 온도를 적지 않는다.

**1단계(2-브로모니트로티오펜 + 4-아이오도-m-자일렌 → 티오에터 중간체).**

ASKCOS v2가 예측한 1순위 조건은 다음과 같다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/askcos_raw.json`.

| 성분 | 역할 | 양 | 이름 |
|---|---|---|---|
| `Cc1ccccc1` | 용매 | 15.71 | 톨루엔 |
| `[Pd]` | 촉매 | 0.00926 | 팔라듐 |
| `CC(C)(C)O[Na]` | 염기 | 3.21 | 소듐 tert-뷰톡사이드 |
| 포스핀 계열 리간드 | 리간드 | 0.0198 | 구체적 이름은 단정하지 않는다 |

온도: ASKCOS v2 기준 303.87K → **30.7°C**. 점수: 0.0750 (시약별 점수의 곱. 수율이 아니다). 모델 버전: v2.

ASKCOS v2는 같은 단계에 5개 조건을 예측했다. 상위 5개 조건은 표에 넣지 않고 근거 파일로 가리킨다. 모두 톨루엔을 용매로, 팔라듐과 포스핀 계열 리간드를 포함하고, 27.6~37.7°C 범위에서 예측했다. 두 번째 조건(37.7°C)만 세슘 카보네이트(`O=C(O[Cs])O[Cs]`)를 시약으로 쓰고 염기 자리를 비웠다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/askcos_raw.json`.

Parrot이 예측한 1순위 조건은 다음과 같다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/parrot/parrot_predicted_conditions.csv`.

| 성분 | 역할 | SMILES | 이름 |
|---|---|---|---|
| `[Cu]` | 촉매 | `[Cu]` | 구리 |
| `CN(C)C=O` | 용매 | `CN(C)C=O` | DMF |
| `[K+].[OH-]` | 시약 | `[K+].[OH-]` | 수산화칼륨 |

점수: -2.6892 (빔서치 순위 점수. 수율이 아니다). 온도: 예측하지 않는다.

ASKCOS와 Parrot은 1단계에서 크게 갈린다. ASKCOS는 팔라듐 촉매·포스핀 리간드·톨루엔·30.7°C 부근을 예측했고, Parrot은 구리 촉매·DMF·수산화칼륨을 예측했다. 두 모델의 정의·학습 데이터·점수 체계가 다르므로 이 차이는 한쪽이 틀렸다는 뜻이 아니다. 다만 교차커플링 문헌 타당성으로 보면 팔라듐/포스핀 조합이 티오에터 형성의 전형적 조건에 가깝다. 어느 모델이 실제 문헌에 부합하는지는 이 예측만으로 결론 내릴 수 없고, 실제 문헌 확인이 필요하다.

**2단계(피페라진 + 티오에터 중간체 → 보르티옥세틴).**

ASKCOS v2가 예측한 1순위 조건은 다음과 같다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/askcos_raw.json`.

| 성분 | 역할 | 양 | 이름 |
|---|---|---|---|
| `Cc1ccccc1` | 용매 | 14.16 | 톨루엔 |
| `[Pd]` | 촉매 | 0.0313 | 팔라듐 |
| 포스핀 계열 리간드 | 리간드 | 0.0505 | 구체적 이름은 단정하지 않는다 |

온도: ASKCOS v2 기준 327.05K → **53.9°C**. 점수: 0.0783 (시약별 점수의 곱. 수율이 아니다). 모델 버전: v2.

ASKCOS v2는 같은 단계에 5개 조건을 예측했다. 상위 5개는 47.3~65.1°C 범위에서 톨루엔·팔라듐·포스핀 리간드를 공통으로 포함하고, 일부는 염기(소듐 tert-뷰톡사이드)를 더한다. 두 번째 조건(65.1°C)은 팔라듐(II) 아세테이트를 촉매로 쓴다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/askcos_raw.json`.

Parrot이 예측한 1순위 조건은 용매로 물(`O`)만 예측하고 촉매·시약·용매2는 비어 있다. 점수: -2.2461. 온도: 예측하지 않는다. 2단계에서 Parrot은 실험적으로 이 아민 커플링에 어울리지 않는 물만 1순위로 내놓았다. 모델은 반응에 쓸 촉매를 제시하지 못했다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/parrot/parrot_predicted_conditions.csv`.

1단계와 마찬가지로 ASKCOS와 Parrot은 2단계에서도 갈린다. ASKCOS는 팔라듐/포스핀/톨루엔을 예측했고, Parrot은 물만 내놓았다. 아민 커플링의 전형적 조건으로 보면 ASKCOS가 예측한 팔라듐 촉매·포스핀 리간드·톨루엔 쪽이 문헌에 가깝다. Parrot은 이 반응 유형에 맞는 조건을 내놓지 못했다.

수율 모델에 넣은 조건은 ASKCOS 1순위 조건을 기반으로 했다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/yield_results.json`.

| 단계 | 용매 | 촉매 | 리간드 | 온도 | 출처 |
|---|---|---|---|---|---|
| 1 | 톨루엔 | `[Pd]` | 포스핀 계열 리간드 | 30.7°C | ASKCOS v2 1순위 |
| 2 | 톨루엔 | `[Pd]` | 포스핀 계열 리간드 | 53.9°C | ASKCOS v2 1순위 |

2단계의 염기 자리는 비어 있으므로 Yield-BERT·DRFP는 학습 기본값 피페라진 유도체(`CN1CCCN2CCCN=C12`)를 썼다. 따라서 2단계 조건을 "모델이 전부 골랐다"고 적지 않는다. 촉매·리간드·온도는 ASKCOS가 예측했고, 염기·첨가제는 학습 기본값이다. 출처: `experiment/vortioxetine/yield_results.json`의 `condition_components_used`와 `source_by_component`.

ASKCOS에 마지막으로 연결하려 한 시도는 실패했다. manifest는 "ASKCOS 조건 추천 서비스에 연결할 수 없다"고 적고 있다. 그러나 `conditions.json`에 1단계 5건, 2단계 5건의 조건이 들어 있으므로, 마지막 재실행에서 서비스에 닿지 못했을 뿐 값은 있다. 이 값은 앞선 실행에서 받아 둔 것이다. 출처: `experiment/vortioxetine/manifest.json`, `experiment/vortioxetine/conditions.json`의 `data_note`. 셀레콕시브도 동일하다. 출처: `experiment/celecoxib/manifest.json`, `experiment/celecoxib/conditions.json`.

### 셀레콕시브의 반응조건

셀레콕시브는 1단계 1경로이므로 조건도 1세트만 예측했다.

ASKCOS v2 1순위 조건: 용매 에탄올(`CCO`) 30.46, 온도 299.85K → **26.7°C**. 점수 0.1168. 모델 버전 v2. 다른 성분이 없이 용매만 나온 조건이다. 출처: `experiment/celecoxib/conditions.json`, `experiment/celecoxib/askcos_raw.json`.

ASKCOS v2가 셀레콕시브에 대해서도 5개 조건을 예측했다. 2순위는 에탄올+염화수소(HCl) 20.2°C, 3순위는 HCl만 24.7°C, 4순위는 트리플루오로아세트산(`O=C(O)C(F)(F)F`) 23.8°C, 5순위는 에탄올+물 19.6°C다. 셀레콕시브 합성에는 산 촉매가 자주 쓰이므로 HCl을 포함한 조건이 눈에 띈다. 출처: `experiment/celecoxib/conditions.json`, `experiment/celecoxib/askcos_raw.json`.

Parrot 1순위 조건: 용매 에탄올(`CCO`), 시약 염화수소(`Cl`). 점수 -0.9133. 온도 예측하지 않음. ASKCOS와 Parrot 모두 에탄올을 용매로 예측했다는 점에서 일치한다. 출처: `experiment/celecoxib/conditions.json`, `experiment/celecoxib/parrot/parrot_predicted_conditions.csv`.

수율 모델에 넣은 조건은 ASKCOS v2 1순위 기준: 용매 에탄올, 온도 26.7°C. 출처: `experiment/celecoxib/conditions.json`의 `for_yield_model`.

## 4. 산출율

### 보르티옥세틴의 산출율

두 수율 모델(Yield-BERT, DRFP)은 아릴 할라이드+아민 C–N 커플링(Buchwald-Hartwig)을 학습했다. 학습 아민은 4-메틸아닐린으로 고정되어 있다. 이 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction=false`로 적는다. 출처: `experiment/vortioxetine/yield_results.json`의 `applicability_rule`.

**1단계(2-브로모니트로티오펜 + 4-아이오도-m-자일렌 → 티오에터 중간체): 적용 범위 밖.**

도메인 체크 결과: 학습 반응군 아님, 아민 아님, 아릴-N 결합 새로 생기지 않음(반응물 0→생성물 0), 아릴 할라이드 소모 안 됨. 모델에 넣지 않았고 수치를 뽑지 않았다. 따라서 1단계의 수율은 이 모델로 알 수 없다. 출처: `experiment/vortioxetine/yield_results.json`의 `applicable_as_yield_prediction: false`와 `skip_reason`.

**2단계(피페라진 + 티오에터 중간체 → 보르티옥세틴): 적용 가능하나 외삽.**

도메인 체크 결과: 학습 반응군 맞음(C–N 커플링), 그러나 학습 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 다르다. 피페라진은 이차 고리형 다이아민이다. C–N 결합이 새로 생기고(반응물 0→생성물 1), 아릴 할라이드가 소모된다. 적용 범위 안(`applicable_as_yield_prediction: true`)이지만 외삽이므로 수치의 신뢰도가 낮다. 출처: `experiment/vortioxetine/yield_results.json`의 `domain_check`와 `notes`.

| 모델 | raw_model_output_percent | 무엇을 재는 값인가 |
|---|---|---|
| Yield-BERT | 60.58 | 모델 출력 z값을 역표준화한 % (std 27.16, mean 32.71) |
| DRFP (XGBoost) | 76.05 | DRFP 반응 지문 위 XGBoost 회귀가 낸 % |

두 모델의 수치: Yield-BERT 60.58%, DRFP 76.05%. 두 수치 모두 학습 반응군과 다른 아민으로 외삽한 값이다. Yield-BERT는 보고된 평가 R² 0.9485보다 재구현 R² 0.8606이 낮으므로 단독 근거로 쓰지 않는다. DRFP는 같은 평가 구간에서 R² 0.9852로 원 논문 수준을 재현했다. 출처: `experiment/vortioxetine/yield_results.json`, `experiment/yield_validation/yield_validation.json`.

조건 민감도(조건만 바꾸면 예측이 얼마나 움직이는가): 예측 조건(ASKCOS 1순위 기반)과 학습 기본 조건으로 각각 넣어 비교했다. 출처: `experiment/vortioxetine/yield_results.json`의 `condition_sensitivity`.

| 조건 구성 | Yield-BERT (%) | DRFP (%) |
|---|---|---|
| 예측 조건 (ASKCOS 1순위 기반) | 60.58 | 76.05 |
| 학습 기본값 조건 | 28.89 | 27.01 |
| 차이 (%p) | 31.69 | 49.04 |

차이: Yield-BERT 31.69%p, DRFP 49.04%p. 차이가 크다. 이 숫자는 반응의 성질이라기보다 넣어 준 조건의 함수다. 특히 DRFP는 예측 조건에서 76.05%로 높았다가 학습 기본 조건에서 27.01%로 크게 떨어졌다. 출처: `experiment/vortioxetine/yield_results.json`의 `condition_sensitivity`와 `reading`.

### 셀레콕시브의 산출율

셀레콕시브 1단계는 도메인 체크 결과: 학습 반응군 아님, 아릴 할라이드 없음, 아릴-N 결합 새로 생기지 않음(반응물 1→생성물 0). 따라서 적용 범위 밖(`applicable_as_yield_prediction: false`)이고 모델을 실행하지 않았다. 출처: `experiment/celecoxib/yield_results.json`. 셀레콕시브의 수율은 이 모델로 알 수 없다. 셀&#xC758;&#xB807;&#xAE30;는 &#xC6A9;&#xC5ED;&#xC81C;&#xAC70;&#xC758; &#xD589;&#xBB3;&#xC5D0; &#xB3C4;&#xC785;&#xD558;&#xC9C0; &#xC54A;&#xC6C0;&#xB2E4;.

## 5. 모델의 성능과 한계

### AiZynthFinder

보르티옥세틴: 766개 경로, 351개 해결, 46.6초. 셀레콕시브: 447개 경로, 66개 해결, 70.8초. 두 표적 모두 해결 경로를 찾았다. top_score는 0.9976으로 같았는데, 이는 출발물질 확보 비율과 단계 수의 함수이며 수율이 아니다. 출처: `experiment/vortioxetine/aizynth_stats.json`, `experiment/celecoxib/aizynth_stats.json`.

한계: 두 표적 모두 템플릿 분류가 0.0 Unrecognized로 나왔다. 모델이 반응 유형을 명명하지 못했다. 조건·선택성·안전성은 경로 탐색 단계에서 판정하지 않는다. 출처: `experiment/vortioxetine/route_reactions.json`, `experiment/celecoxib/route_reactions.json`.

### ASKCOS v2 context_recommender

보르티옥세틴 1·2단계, 셀레콕시브 1단계에 조건을 예측했다. 보르티옥세틴 1단계는 팔라듐/포스핀 리간드/톨루엔/30.7°C, 2단계는 팔라듐/포스핀 리간드/톨루엔/53.9°C, 셀레콕시브는 에탄올 단독/26.7°C를 1순위로 냈다. 점수 체계는 시약별 점수의 곱이며 수율이 아니다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/celecoxib/conditions.json`.

한계: 마지막 실행에서 서비스에 연결하지 못했다. manifest에 연결 실패가 적혀 있지만 `conditions.json`에는 값이 남아 있다. 이는 마지막 재실행에서 서버에 닿지 못했을 뿐 값이 없다는 뜻이 아니다. ASKCOS v2는 단계마다 수 GB를 올리므로 메모리가 모자란 기기에서는 가중치 복원이 끊길 수 있다. 셀레콕시브에 예측한 조건은 용매만 있거나 HCl을 포함한 단순 조건이 많아, 실제 피라졸 고리화에 필요한 산 촉매·용매 조합을 충분히 분해하지 못했을 가능성이 있다. 출처: `experiment/vortioxetine/manifest.json`, `experiment/celecoxib/manifest.json`, `experiment/vortioxetine/conditions.json`의 `version_note`.

### Parrot

보르티옥세틴 1단계: 구리 촉매·DMF·수산화칼륨(top-1, 점수 -2.6892). 2단계: 물만(top-1, 점수 -2.2461). 셀레콕시브: 에탄올+염화수소(top-1, 점수 -0.9133). 점수 체계는 빔서치 순위 점수이며 수율이 아니다. 공개 USPTO 설정은 온도를 예측하지 않는다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/celecoxib/conditions.json`, `experiment/vortioxetine/parrot/parrot_predicted_conditions.csv`, `experiment/celecoxib/parrot/parrot_predicted_conditions.csv`.

한계: 보르티옥세틴 2단계에 물만 내놓은 것은 이 아민 커플링에 맞지 않는다. 보르티옥세틴 1단계에서 예측한 구리 촉매·DMF·수산화칼륨도 티오에터 형성의 전형적 조건과는 거리가 있다. 두 표적 모두에서 Parrot은 ASKCOS보다 문헌 타당성에 가까운 조건을 덜 내놓았다. 다만 ASKCOS 점수와 Parrot 점수는 정의가 다르므로 크기를 견주지 않는다. 출처: `experiment/vortioxetine/conditions.json`의 `comparison_rule`.

### Yield-BERT와 DRFP (산출율 모델)

두 모델은 아릴 할라이드+아민 C–N 커플링(Buchwald-Hartwig) HTE 데이터(Dreher & Doyle)로 학습했고, 학습 아민은 4-메틸아닐린이다. 출처: `experiment/vortioxetine/yield_results.json`의 `models`와 `applicability_rule`.

검증 결과(1,188개 평가 행, 학습 구간 바깥): Yield-BERT R² 0.8606, RMSE 10.295, MAE 6.522; DRFP R² 0.9852, RMSE 3.356, MAE 2.277. 출처: `experiment/yield_validation/yield_validation.json`.

Yield-BERT의 재현 격차: 체크포인트에 함께 저장된 eval_results.txt는 같은 평가 구간에서 R² 0.9485를 적어 두었는데, 이 저장소의 재구현은 0.8606으로 낮다. 차이를 없애지 못했다. ruled_out 항목(토크나이저, 가중치 적재, 패딩, 데이터, 라벨 환원, 활성함수, 분할 경계)은 확인했으나 차이가 남았고, 남은 가설은 원래 추론 경로(simpletransformers+rxnfp+transformers 2.x 조합)와 이 저장소의 transformers 최신판 직접 호출 사이의 차이다. 확인하지 못했다. 그래서 보고서는 Yield-BERT 수치를 DRFP와 함께 적고, 단독 근거로 쓰지 않는다. DRFP는 같은 평가 구간에서 원 논문 수준(R² 0.9852)을 재현했다. 출처: `experiment/yield_validation/yield_validation.json`의 `reproduction_gap`.

한계: 보르티옥세틴 1단계는 학습 반응군이 아니어서 실행하지 않았다. 2단계는 반응군은 맞지만 아민이 달라 외삽이다. 셀레콕시브는 학습 반응군 자체가 아니어서 실행하지 않았다. 조건 민감도 결과, 조건을 바꾸면 예측이 30~49%p 움직여, 수치가 반응의 성질보다 조건의 함수일 수 있다. 출처: `experiment/vortioxetine/yield_results.json`, `experiment/celecoxib/yield_results.json`.

### MOPAC과 검증

MOPAC은 PM6 반경험적 계산을 돌렸다. 검증은 아세트산(`CC(=O)O`)의 O-H pKa로 했다. 기대값 4.96, 관측값 4.906, 허용오차 0.15, 통과. 출처: `experiment/mopac_validation/mopac_validation.json`.

MOPAC의 pKa 계산은 O-H 수소에만 해당한다. 보르티옥세틴·셀레콕시브를 포함한 모든 표적 분자에는 산소에 붙은 수소가 없어 pKa를 계산하지 않았다. 'JOB ENDED NORMALLY'가 찍혀도 계산된 pKa는 없다. N-H나 염기 자리의 양성자화에는 쓸 수 없다. 출처: `experiment/vortioxetine/mopac_results.json`의 `pka.not_applicable`, `experiment/celecoxib/mopac_results.json`의 `pka.not_applicable`.

### SynthEx

SynthEx(submission 브랜치, Solar solar-pro-4)가 내놓은 전략은 읽을 수 있으나, 경로 단계까지 간 것은 보르티옥세틴 2회(그중 표적 구조와 대조해 문제없는 경로는 0회), 셀레콕시브 0회다. SynthEx가 경로를 냈더라도 결합 조작이 그래프에서 유효한지를 볼 뿐이고 화학적 타당성을 보증하지 않는다. 보르티옥세틴에서 SynthEx가 낸 싸이펜 고리 경로는 표적에 없는 고리를 다루므로 '검사를 통과했으나 화학적으로 성립하지 않는 경로'다. 출처: `experiment/vortioxetine/synthex_summary.json`, `experiment/vortioxetine/synthex_summary_1.json`, `experiment/celecoxib/synthex_summary.json`.

한계: SynthEx의 RouteBuilder에서 결합 조작 명령이 원자 매핑 번호와 맞지 않거나 방향족 결합을 끊으려 해서 막혔다. 공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다. LLM이 화학 전략을 세우는 일과 분자 그래프 편집 명령을 정확히 쓰는 일은 서로 다른 능력이다. 출처: `experiment/vortioxetine/synthex_summary.json`의 `interpretation`, `experiment/celecoxib/synthex_summary.json`의 `interpretation`.

## 6. 추가 분석

### (1) MOPAC 양자계산

보르티옥세틴과 셀레콕시브, 그리고 각 단계의 반응물·생성물에 대해 PM6로 생성열, HOMO-LUMO 간격, 쌍극자, 이온화 퍼텐셜을 계산했다(용매 COSMO, EPS=78.4 물). 출처: `experiment/vortioxetine/mopac_results.json`, `experiment/celecoxib/mopac_results.json`.

**보르티옥세틴 계열.**

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | LUMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (D) | 이온화 퍼텐셜 (eV) |
|---|---|---|---|---|---|---|
| 보르티옥세틴 | 28.50 | -8.67 | -0.351 | 8.319 | 4.891 | 8.670 |
| 1단계 반응물1 (2-브로모니트로티오펜) | 22.72 | -9.222 | -0.518 | 8.704 | 2.304 | 9.222 |
| 1단계 반응물2 (4-아이오도-m-자일렌) | 14.90 | -9.362 | -0.898 | 8.464 | 2.79 | 9.362 |
| 1단계 생성물 (티오에터 중간체) | 31.36 | -8.932 | -0.583 | 8.349 | 4.846 | 8.932 |
| 2단계 반응물1 (피페라진) | -5.62 | -9.104 | 2.802 | 11.906 | 0.884 | 9.104 |
| 2단계 반응물2 (티오에터 중간체) | 31.36 | -8.932 | -0.583 | 8.349 | 4.846 | 8.932 |
| 2단계 생성물 (보르티옥세틴) | 31.24 | -8.632 | -0.309 | 8.323 | 4.671 | 8.632 |

**셀레콕시브 계열.**

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | LUMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (D) | 이온화 퍼텐셜 (eV) |
|---|---|---|---|---|---|---|
| 셀레콕시브 | -172.94 | -9.552 | -1.322 | 8.23 | 9.898 | 9.552 |
| 1단계 반응물1 (p-하이드라지노벤젠설폰아마이드) | -61.03 | -8.838 | -0.54 | 8.298 | 8.846 | 8.838 |
| 1단계 반응물2 (4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온) | -222.21 | -9.933 | -1.002 | 8.931 | 9.963 | 9.933 |
| 1단계 생성물 (셀레콕시브) | -172.88 | -9.543 | -1.342 | 8.201 | 7.606 | 9.543 |

생성열이 음수일수록 안정하다. 셀레콕시브(-172.94)와 그 출발물질들(-61.03, -222.21)은 모두 안정한 편이고, 보르티옥세틴(+28.50)과 중간체(+31.36)는 흡열적이어서 상대적으로 덜 안정하다. HOMO-LUMO 간격은 보르티옥세틴 계열 8.3~11.9eV, 셀레콕시브 계열 8.2~8.9eV로 둘 다 크다. 간격이 크면 일반적으로 반응성이 낮다. 쌍극자는 셀레콕시브(9.898D)와 출발물질들에서 크고, 보르티옥세틴(4.891D)과 중간체(4.846D)는 중간 정도다. 이는 셀레콕시브가 극성 용매에 더 잘 녹을 가능성을 시사한다. 이온화 퍼텐셜은 보르티옥세틴 8.67eV, 셀레콕시브 9.55eV로 셀레콕시브가 더 높다. 출처: `experiment/vortioxetine/mopac_results.json`, `experiment/celecoxib/mopac_results.json`.

이 값들은 PM6 반경험적 계산의 추정치이며 실험값이 아니다. pKa는 O-H 수소가 없어 계산하지 않았다. 보르티옥세틴, 셀레콕시브, 모든 중간체와 생성물에 O-H 수소가 없다. MOPAC 검증은 아세트산 pKa 4.906(기대 4.96, 허용오차 0.15, 통과)로 설치를 확인했다. 출처: `experiment/mopac_validation/mopac_validation.json`.

### (2) EPI Suite 물성과 상태

**보르티옥세틴.**

반응 온도는 ASKCOS 조건에서 가져왔다: 1단계 30.7°C, 2단계 53.9°C. 출처: `experiment/vortioxetine/episuite.json`의 `reaction_temperature_C_by_step`.

| 물질 | 녹는점 (°C) | 끓는점 (°C) | 25°C 증기압 (mmHg) | 반응 온도에서 상태 | mp_source |
|---|---|---|---|---|---|
| 2-브로모니트로티오펜 (1단계 반응물1) | 19.58 (추정) | 228.45 (추정) | 0.08 | 30.7°C에서 액체 또는 용해 상태 | EPI Suite 추정 |
| 4-아이오도-m-자일렌 (1단계 반응물2) | 19.51 (추정) | 233.62 (추정) | 0.06 | 30.7°C에서 액체 또는 용해 상태 | EPI Suite 추정 |
| 티오에터 중간체 (1단계 생성물) | 116.5 (추정) | 357.81 (추정) | 0.0 | 30.7°C에서 고체 | EPI Suite 추정 |
| 피페라진 (2단계 반응물1) | 106.0 (실측) | 146.0 (실측) | 2.1 | 53.9°C에서 고체 | PubChem CID 4837 실측 |
| 보르티옥세틴 (2단계 생성물) | 174.64 (추정) | 425.93 (추정) | 0.0 | 53.9°C에서 고체 | EPI Suite 추정 |

녹는점 출처 차이: 피페라진은 실측 106.0°C, EPI Suite 추정 7.3°C로 98.7°C 차이가 난다. 그 차이가 반응 온도에서 고체인지 액체인지를 뒤집는다(추정만 보면 액체). 보르티옥세틴의 녹는점 174.64°C는 추정값이며 실측값은 이 조회에서 얻지 못했다. 출처: `experiment/vortioxetine/episuite.json`의 `value_priority`.

issues: 비어 있지 않은 것만 옮긴다. 1단계 생성물(티오에터 중간체): "생성물이 반응 온도보다 85.8°C 높은 녹는점을 가진다. 반응 중에 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다." margin_to_melting_C = -85.8. 2단계 반응물1(피페라진): "반응물이 고체다. 녹는점이 반응 온도보다 52.1°C 높다. 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다." margin_to_melting_C = -52.1(실측 기준). 2단계 생성물(보르티옥세틴): "생성물이 반응 온도보다 120.7°C 높은 녹는점을 가진다. 반응 중에 석출될 수 있다." margin_to_melting_C = -120.7. 출처: `experiment/vortioxetine/episuite.json`의 `issues`, `margin_to_melting_C`.

per_step_reading(단계 설명 끝에 옮긴다). 1단계(30.7°C): 반응 온도에서 고체인 반응물 없음, 기체 없음. 생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다. 2단계(53.9°C): 고체인 반응물 1개(피페라진), 기체 없음. 생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다. 출처: `experiment/vortioxetine/episuite.json`의 `per_step_reading`.

기화 쪽 걸림: 없다. 끓는점 여유는 1단계 반응물들이 197.8~202.9°C, 생성물이 327.1°C로 반응 온도보다 한참 높다. 증기압은 0.06~0.08 mmHg로 낮다. 2단계 피페라진의 끓는점은 146.0°C(실측)로 반응 온도 53.9°C보다 92.1°C 높다. 증기압은 2.1 mmHg지만 반응 온도에서 기체로 빠질 정도는 아니다. 출처: `experiment/vortioxetine/episuite.json`의 `margin_to_boiling_C`, `vapor_pressure_mmHg`.

**셀레콕시브.**

반응 온도는 ASKCOS 조건에서 가져왔다: 1단계 26.7°C. 출처: `experiment/celecoxib/episuite.json`의 `reaction_temperature_C_by_step`.

| 물질 | 녹는점 (°C) | 끓는점 (°C) | 25°C 증기압 (mmHg) | 반응 온도에서 상태 | mp_source |
|---|---|---|---|---|---|
| p-하이드라지노벤젠설폰아마이드 (1단계 반응물1) | 131.93 (추정) | 351.92 (추정) | 0.0 | 26.7°C에서 고체 | EPI Suite 추정 |
| 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온 (1단계 반응물2) | 56.47 (추정) | 268.17 (추정) | 0.01 | 26.7°C에서 고체 | EPI Suite 추정 |
| 셀레콕시브 (1단계 생성물) | 158.0 (실측) | 500.04 (추정) | 0.0 | 26.7°C에서 고체 | PubChem CID 2662 실측 |

녹는점 출처 차이: 셀레콕시브는 실측 158.0°C, EPI Suite 추정 212.62°C로 54.6°C 차이가 난다. 실측 기준으로 판단하면 반응 온도 26.7°C에서 고체이며 margin_to_melting_C = -131.3이다. 추정값만 보면 margin이 -185.9°C로 더 크다. 상태 판정 자체는 실측·추정 모두 고체여서 뒤집히지 않지만, 여유 수치와 녹는점 자체가 다르므로 실측을 우선한 근거를 밝힌다. 출처: `experiment/celecoxib/episuite.json`의 `mp_source`, `mp_experimental_C`, `mp_estimated_C`.

issues: 비어 있지 않은 것만 옮긴다. 1단계 반응물1: "반응물이 고체다. 녹는점이 반응 온도보다 105.2°C 높다. 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다." margin_to_melting_C = -105.2. 1단계 반응물2: "반응물이 고체다. 녹는점이 반응 온도보다 29.8°C 높다. 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다." margin_to_melting_C = -29.8. 1단계 생성물: "생성물이 반응 온도보다 131.3°C 높은 녹는점을 가진다. 반응 중에 석출될 수 있다." margin_to_melting_C = -131.3. 출처: `experiment/celecoxib/episuite.json`의 `issues`, `margin_to_melting_C`.

per_step_reading(단계 설명 끝에 옮긴다). 1단계(26.7°C): 고체인 반응물 2개(p-하이드라지노벤젠설폰아마이드, 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온), 기체 없음. 생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다. 출처: `experiment/celecoxib/episuite.json`의 `per_step_reading`.

기화 쪽 걸림: 없다. 반응물1의 끓는점 351.92°C(추정), 반응물2의 끓는점 268.17°C(추정), 생성물 셀레콕시브의 끓는점 500.04°C(추정)로 모두 반응 온도 26.7°C보다 한참 높다. 증기압은 반응물1 0.0, 반응물2 0.01, 생성물 0.0 mmHg다. margin_to_boiling_C는 각각 325.2, 241.5, 473.3°C다. 출처: `experiment/celecoxib/episuite.json`의 `margin_to_boiling_C`, `vapor_pressure_mmHg`.

### (3) 하네스 비교

같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)을 두고 하네스만 opencode와 pi로 바꿔 두 번씩 돌렸다. 출처: `experiment/harness_compare/harness_comparison.json`.

| 하네스 | 회차 수 | 보고서를 만든 횟수 | 구조 그림을 넣은 횟수 | 글자 수 범위 | 쓴 파일명 | 규칙 위반 |
|---|---|---|---|---|---|---|
| opencode | 2 | 2 | 2 | 24,283~27,747 | report.md | 없음 |
| pi | 2 | 2 | 1 | 10,926~21,267 | report.md | 없음 |

opencode는 두 회차 모두 7개 그림을 본문에 넣었고, 글자 수는 24,283~27,747자였다. pi는 첫 회차(161.0초)에 그림을 하나도 넣지 못했고(글자 10,926, 그림 0), 두 번째 회차(312.9초)에야 7개 그림을 넣었다(글자 21,267). 같은 스킬 파일과 같은 LLM을 썼는데도 결과가 갈렸다. 차이는 그림 삽입 규칙 준수 여부와 분량에서 나타난다. opencode는 처음부터 구조 그림 삽입 규칙을 지켜 24,000자 이상, 그림 7개를 채웠다. pi는 첫 시도에서 그림 삽입을 빠뜨렸고(채점 기준에서 '구조 정보를 이미지로 첨부' 항목 0점), 두 번째 시도에서 보완했다. pi가 걸린 시간은 더 길었지만 첫 회차 결과는 불량이었다. 출처: `experiment/harness_compare/harness_comparison.json`의 `per_harness`와 `results`.

비교에 넣지 못한 하네스: feynman. 공개된 설치처와 문서를 확인하지 못해 비교에 넣지 못했다. 교수님 공지의 'opencode, pi, feynman 등'은 예시 목록이다. 출처: `experiment/harness_compare/harness_comparison.json`의 `excluded`.

## 7. 재현 방법

### 환경

경로 탐색용 환경(`s1_route.py`): conda create -y -n organic-route -c conda-forge python=3.12 → conda run -n organic-route pip install aizynthfinder. 분석·보고서용 환경(나머지 전부): conda create -y -n organic -c conda-forge python=3.11 → conda run -n organic pip install torch --index-url https://download.pytorch.org/whl/cpu → conda run -n organic pip install -r requirements.txt. MOPAC: conda create -y -n mopac -c conda-forge mopac. 설치가 맞는지 먼저 확인한다(acetic acid O-H pKa 4.96 부근이 나와야 한다): python skill/synthesis-report/scripts/s5_mopac.py --validate. 출처: `README.md`의 2절, 6절. 출처 파일: `experiment/summary.json`, `config.json`.

윈도우 주의: `s1_route.py`는 `aizynthfinder`보다 `onnxruntime`을 먼저 import한다. 순서를 바꾸면 파이썬이 종료코드 139로 죽는다. conda가 한글 경로에서 깨지지 않도록 `PYTHONUTF8=1`을 준다. AiZynthFinder 공개 데이터 다운로드가 조용히 끊겨 파일이 잘릴 수 있으므로 받은 뒤 크기를 확인한다(`uspto_model.onnx`는 91,518,243 바이트). 출처: `README.md`의 2절.

### 실행 순서

보르티옥세틴:

```
python skill/synthesis-report/scripts/s1_route.py vortioxetine --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py vortioxetine
python skill/synthesis-report/scripts/s3_yield.py vortioxetine
python skill/synthesis-report/scripts/s4_depict.py vortioxetine
python skill/synthesis-report/scripts/s5_mopac.py vortioxetine
python skill/synthesis-report/scripts/s7_synthex.py vortioxetine --no-completion
```

셀레콕시브도 같은 순서로 돌린다. `s6_episuite.py`는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다. 먼저 템플릿을 뽑은 뒤(`--template`), `experiment/<표적키>/episuite_lookup.csv`를 https://episuite.dev에서 CAS 번호나 이름으로 찾아 녹는점·끓는점 칸을 채운다(실측값이 있으면 실측을 쓰고 `mp_source`, `bp_source`에 적는다). 그다음 `s6_episuite.py <표적키>`를 다시 돌린다. CAS 번호는 스크립트가 채우지 않는다. 틀린 CAS는 조용히 다른 물질의 물성을 가져온다. 출처: `README.md`의 4절.

각 단계는 `experiment/<표적키>/manifest.json`에 성공·실패를 남긴다. 실패 사유(예: ASKCOS 연결 실패)는 manifest에서 읽고, 결과 파일에 값이 남아 있으면 "마지막 재실행에서 서비스에 닿지 못했을 뿐 값은 있다"고 적는다. 출처: `README.md`의 4절, `experiment/vortioxetine/manifest.json`, `experiment/celecoxib/manifest.json`.

모델 자산은 따로 받는다: `python -m aizynthfinder.tools.download_public_data <받을 폴더>`(경로 탐색), `sh scripts/download_trained_models.sh`(ASKCOS 조건 추천), `python preprocess_script/download_data.py`(Parrot). Yield-BERT와 DRFP 가중치는 각 저장소를 clone하면 함께 들어 있다. 출처: `README.md`의 3절.

예측 모델 출처: 합성경로 AiZynthFinder(https://github.com/MolecularAI/aizynthfinder), SynthEx(https://github.com/schwallergroup/synthex, submission 브랜치), 반응조건 ASKCOS v2 context_recommender(https://gitlab.com/mlpds_mit/askcosv2/context_recommender), Parrot(https://github.com/wangxr0526/Parrot), 양자계산 MOPAC(https://github.com/openmopac/mopac), 산출율 Yield-BERT rxn_yields(https://github.com/rxn4chemistry/rxn_yields), DRFP(https://github.com/reymond-group/drfp). 학습 데이터와 체크포인트, 적용 범위는 각 결과 파일의 `models` 항목에 적혀 있다. 공개판을 이 환경에서 돌리기 위해 고친 곳은 `skill/synthesis-report/patches/`에 있고, 각 패치는 되돌릴 수 있으며 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다. 모델의 예측 논리는 고치지 않았다. 출처: `SKILL.md`의 6절, `README.md`의 5절.

검증 순서: 재구현이 원래 모델과 같은 값을 내는지 먼저 확인한 뒤 표적 분자에 썼다. python skill/synthesis-report/scripts/validate_yield_models.py --n 5000, python skill/synthesis-report/scripts/s5_mopac.py --validate. 결과는 `experiment/yield_validation/`, `experiment/mopac_validation/`에 있다. 출처: `README.md`의 6절.

## 8. 합성 실험에 대한 결론

### 보르티옥세틴

제안된 경로는 2단계다. 1단계는 두 벤젠 고리를 잇는 C–S 싸이오에터 결합(2-브로모니트로티오펜 + 4-아이오도-m-자일렌), 2단계는 벤젠과 피페라진을 잇는 C–N 결합(피페라진 + 티오에터 중간체)을 만든다. 출처: `experiment/vortioxetine/route_reactions.json`.

각 단계 조건: 1단계는 ASKCOS v2 1순위 기준 톨루엔(15.71)·팔라듐(0.0093)·소듐 tert-뷰톡사이드(3.21)·포스핀 계열 리간드(0.0198)·30.7°C(v2). Parrot은 구리·DMF·수산화칼륨을 1순위로 냈고 온도는 예측하지 않았다. 2단계는 ASKCOS v2 1순위 기준 톨루엔(14.16)·팔라듐(0.0313)·포스핀 계열 리간드(0.0505)·53.9°C(v2). Parrot은 물만 1순위로 냈다. 2단계 조건을 수율 모델에 넣을 때는 촉매·리간드·온도를 ASKCOS에서, 염기·첨가제를 학습 기본값에서 썼다. 출처: `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/yield_results.json`.

수율: 1단계는 적용 범위 밖이라 모른다(티오에터 형성, 아민 C–N 커플링 아님). 2단계는 적용 가능하지만 외삽이다. Yield-BERT 60.58%, DRFP 76.05%. 다만 피페라진은 학습 아민(4-메틸아닐린)과 종류가 다르고, Yield-BERT 재구현 R²는 0.8606으로 보고된 0.9485보다 낮다. DRFP는 R² 0.9852로 재현했다. 조건 민감도가 커서(Yield-BERT 31.69%p, DRFP 49.04%p 차이) 이 숫자는 반응 성질보다 조건 선택의 함수일 수 있다. 따라서 2단계 수율 예측값 60.58~76.05%를 그대로 믿지 않는다. 출처: `experiment/vortioxetine/yield_results.json`, `experiment/yield_validation/yield_validation.json`.

실제 실험에서 걸릴 지점: 1단계는 반응 온도 30.7°C에서 두 반응물이 추정 녹는점(19.58, 19.51°C)보다 높아 액체 또는 용해 상태다(실측 녹는점이 다르면 뒤집힐 수 있다). 생성물(티오에터 중간체)은 녹는점 추정 116.5°C로 반응 온도보다 85.8°C 높아 반응 중 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다. 증기압은 0.0 mmHg로 낮아 기화 손실은 없다. 2단계는 피페라진이 실측 녹는점 106.0°C로 반응 온도 53.9°C보다 52.1°C 높아 고체다. 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다. 생성물 보르티옥세틴도 추정 녹는점 174.64°C로 반응 온도보다 120.7°C 높아 석출될 수 있다. 피페라진 끓는점은 146.0°C(실측)로 반응 온도보다 92.1°C 높아 기화 손실은 크지 않다(증기압 2.1 mmHg). 출처: `experiment/vortioxetine/episuite.json`.

이 경로를 실험실에서 시도할 만한가: 시도는 가능하다. 2단계가 Buchwald-Hartwig 아민 커플링이라 조건을 문헌에서 찾기 쉽고, 두 반응 모두常見 반응 유형에 가깝다. 그러나 세 가지를 더 확인해야 한다. 첫째, 1단계 티오에터 형성의 실제 문헌 조건을 확인해야 한다. 모델이 낸 팔라듐/포스핀/톨루엔 조건이 맞는지, 구리/DMF 조건이 맞는지 없다. 둘째, 2단계 수율 예측은 외삽이고 조건 민감도가 크므로 실제 수율은 예측을 크게 벗어날 수 있다. 셋째, EPI Suite 물성은 추정 위주여서(특히 중간체와 생성물 녹는점이 추정) 실제 녹는점을 확인하지 않으면 석출 판단이 틀릴 수 있다. 피페라진 실측 녹는점의 예처럼, 추정이 크게 빗나간 사례가 이미 있다. 출처: `experiment/vortioxetine/episuite.json`, `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/yield_results.json`.

### 셀레콕시브

제안된 경로는 1단계다. p-하이드라지노벤젠설폰아마이드와 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온이 축합해 가운데 피라졸 고리를 닫는다. 아릴 할라이드+아민 C–N 커플링은 이 경로에 없다. 출처: `experiment/celecoxib/route_reactions.json`.

조건: ASKCOS v2 1순위 기준 에탄올(30.46)·26.7°C(v2). 다른 성분은 없다. ASKCOS가 예측한 다른 조건에는 HCl(20.2, 24.7°C), 트리플루오로아세트산(23.8°C), 에탄올+물(19.6°C)이 있다. Parrot 1순위는 에탄올+염화수소(온도 예측하지 않음). 출처: `experiment/celecoxib/conditions.json`, `experiment/celecoxib/parrot/parrot_predicted_conditions.csv`.

수율: 적용 범위 밖이라 모른다. 반응이 아릴 할라이드+아민 C–N 커플링이 아니고, 아릴-N 결합이 새로 생기지 않으며, 아릴 할라이드가 관여하지 않는다. 따라서 Yield-BERT·DRFP로는 셀레콕시브 수율을 예측할 수 없다. 출처: `experiment/celecoxib/yield_results.json`.

실제 실험에서 걸릴 지점: 반응 온도 26.7°C에서 두 반응물이 모두 고체다. p-하이드라지노벤젠설폰아마이드는 추정 녹는점 131.93°C로 반응 온도보다 105.2°C 높고, 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온은 추정 녹는점 56.47°C로 29.8°C 높다. 둘 다 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다. 생성물 셀레콕시브는 실측 녹는점 158.0°C(또는 추정 212.62°C)로 반응 온도보다 131.3°C(또는 185.9°C) 높아 반응 중 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다. 기화 손실은 없다: 반응물1 끓는점 351.92°C(추정), 반응물2 268.17°C(추정), 셀레콕시브 500.04°C(추정), 증기압은 각각 0.0, 0.01, 0.0 mmHg. 출처: `experiment/celecoxib/episuite.json`.

이 경로를 실험실에서 시도할 만한가: 시도는 가능하나 조건은 더 구체화해야 한다. 1단계 피라졸 고리화는 산 촉매가 자주 쓰이므로 HCl 또는 다른 산을 넣는 조건이 문헌에 맞는지 확인해야 한다. ASKCOS가 1순위로 용매만 내놓은 것은 피라졸 형성 조건을 충분히 반영하지 못했을 수 있다. 두 반응물이 모두 고체이므로 용해·분산 방법이 중요하다. 셀레콕시브 녹는점은 실측(158.0°C)과 추정(212.62°C)이 54.6°C 차이나므로 실측을 우선하되, 추정이 크게 빗나간 사례를 염두에 둔다. 수율 예측이 불가능하므로 실험 전에 별도 문헌 수율을 확인해야 한다. 출처: `experiment/celecoxib/episuite.json`, `experiment/celecoxib/conditions.json`, `experiment/celecoxib/yield_results.json`.

### 두 표적을 견주어

같은 도구(AiZynthFinder, ASKCOS, Parrot, Yield-BERT, DRFP, MOPAC, EPI Suite, SynthEx)를 두 표적에 같은 절차로 돌렸는데 결과가 갈린 핵심은 반응 유형이다. 보르티옥세틴의 2단계가 아릴 할라이드+아민 C–N 커플링이라 수율 모델 적용 범위에 들어가 Yield-BERT 60.58%, DRFP 76.05%라는 숫자가 나왔다. 셀레콕시브는 피라졸 고리화가 핵심이라 학습 반응군 밖이어서 수율 예측 자체가 실행되지 않았다. 경로도 보르티옥세틴은 2단계, 셀레콕시브는 1단계였다. 조건은 보르티옥세틴에서 ASKCOS와 Parrot이 크게 갈렸고(팔라듐/포스핀/톨루엔 대 구리/DMF), 셀레콕시브에서는 용매 에탄올에서 일치했으나 산 촉매 유무가 모델마다 달랐다. SynthEx는 두 표적 모두 표지 단계에서 막혔고, 보르티옥세틴에서 낸 싸이펜 고리 경로는 표적에 없는 고리를 다루어 화학적으로 성립하지 않았다. 결론적으로, 같은 모델을 써도 표적의 반응 유형이 학습 반응군 안에 들어오는지 여부가 수율 예측 가능 여부를 가르고, 조건 예측의 문헌 타당성도 반응 유형에 따라 갈린다. 출처: `experiment/vortioxetine/route_reactions.json`, `experiment/celecoxib/route_reactions.json`, `experiment/vortioxetine/yield_results.json`, `experiment/celecoxib/yield_results.json`, `experiment/vortioxetine/conditions.json`, `experiment/celecoxib/conditions.json`, `experiment/vortioxetine/synthex_summary.json`, `experiment/celecoxib/synthex_summary.json`.

---

보고서 파일: `report/report.md` (저장소 루트 기준). 그림 7개(보르티옥세틴 target·step1·step2·route_overview, 셀레콕시브 target·step1·route_overview)를 본문에 넣었고, `experiment/*/figures/`의 png 7개와 본문 `![` 7개가 일치한다. 핵심 수치: 보르티옥세틴 탐색 766경로/351해결/46.6초, 셀레콕시브 탐색 447경로/66해결/70.8초; 수율 적용 가능 단계는 보르티옥세틴 2단계뿐(Yield-BERT 60.58%, DRFP 76.05%), 셀레콕시브는 적용 밖; MOPAC 검증 아세트산 pKa 4.906(통과); 하네스 비교 opencode 2회차 모두 그림 7개·24,283~27,747자, pi 첫 회차 그림 0개. 근거 파일은 3절 표에 적힌 파일들을 따른다.
