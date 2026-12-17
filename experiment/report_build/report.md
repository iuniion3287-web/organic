# 보고: 보르티옥세틴과 셀레콕시브의 머신러닝 기반 합성 예측

## 1. 표적 물질 선정

### 보르티옥세틴 (Vortioxetine)

보르티옥세틴은 주요우울장애 치료제로 2013년 미국 FDA 승인을 받은 다중모드(multimodal) 항우울제다. 세로토닌 재흡수를 막는 동시에 여러 세로토닌 수용체에 각각 다르게 작용한다. 재흡수만 막는 기존 SSRI 계열과 작용 방식이 다르고, 우울증 환자에서 흔히 함께 나타나는 인지기능 저하에 대한 효과가 따로 보고되어 왔다(`targets.json`, `indication`·`background`).

우울증 치료제가 기분에만 작용한다고 생각했는데, 이 약은 인지기능 쪽을 따로 겨냥한다는 점이 눈에 들어왔다. 분자를 열어 보니 황 하나가 두 벤젠 고리를 잇고 거기에 피페라진이 붙은 단순한 모양인데, 그 단순한 구조가 여러 수용체에 다르게 작용한다는 점이 궁금했다(`targets.json`, `what_drew_interest`).

그래서 이 표적을 골랐다. 공개된 공정 경로가 2단계이고 그 중 한 단계가 아릴할라이드+아민 C–N 커플링, 즉 Buchwald-Hartwig 반응이다. 이 반응은 수율 모델(Yield-BERT / DRFP)의 학습 반응군 안에 들어오므로, 경로·조건·수율 세 가지를 모두 모델 출력으로 채울 수 있는 표적이다(`targets.json`, `why_selected`). 고리 개수는 벤젠 2개와 피페라진 1개이고, 싸이오펜 고리는 없다(`targets.json`, `rings`). 만들어야 할 결합은 두 가지다. 하나는 두 벤젠 고리를 잇는 C–S 싸이오에터 결합이고, 다른 하나는 벤젠과 피페라진을 잇는 C–N 결합이다. 두 벤젠이 직접 맞붙은 바이아릴 C–C 결합은 이 분자에 없다(`targets.json`, `key_bonds`).

<figure>
![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)
<figcaption>표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051 — source: skill/synthesis-report/references/targets.json, drawn from SMILES CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C</figcaption>
</figure>

### 셀레콕시브 (Celecoxib)

셀레콕시브는 골관절염·류마티스관절염 등의 염증과 통증에 쓰는 선택적 COX-2 억제제로, 1998년 미국 FDA 승인을 받았다(`targets.json`, `indication`·`approval`). COX-1과 COX-2 중 COX-2만 골라 막는 약이다. 기존 소염진통제가 COX-1까지 막아 위장관 부작용을 일으키던 문제를 피하려는 설계였다. 같은 계열의 로페콕시브가 심혈관 위험 때문에 2004년 시장에서 내려간 뒤에도 셀레콕시브는 남아 쓰이고 있다(`targets.json`, `background`).

효소 두 가지 중 하나만 골라 막는다는 발상이 흥미로웠다. 같은 설계로 만든 약이 하나는 퇴출되고 하나는 남았다는 점도 함께 찾아보게 됐다. 구조를 보니 가운데 피라졸 고리를 사이에 두고 설폰아마이드와 트라이플루오로메틸이 양쪽에 붙어 있어, 이 고리를 어떻게 만드느냐가 합성의 핵심이겠다고 생각했다(`targets.json`, `what_drew_interest`).

보르티옥세틴과 대비하려는 용도로 선택했다. 공개 경로의 핵심 단계가 1,3-디케톤과 아릴하이드라진의 피라졸 고리화인데, 이는 수율 모델의 학습 반응군 밖이다. 같은 절차로 돌렸을 때 보르티옥세틴은 수율 예측까지 갔고 셀레콕시브는 적용 범위 밖이 되는 차이를 가려 보려는 표적이다(`targets.json`, `why_selected`). 고리 개수는 벤젠 2개와 피라졸 1개이고, 한쪽 벤젠에 설폰아마이드가, 다른 쪽에 메틸이 붙어 있다(`targets.json`, `rings`). 핵심은 가운데 피라졸 고리를 닫는 고리화다. 1,3-다이케톤과 아릴하이드라진이 축합해 고리를 만든다. 아릴 할라이드와 아민이 만나는 C–N 커플링은 이 경로에 없다(`targets.json`, `key_bonds`).

<figure>
![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)
<figcaption>표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662 — source: skill/synthesis-report/references/targets.json, drawn from SMILES CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F</figcaption>
</figure>

두 표적을 함께 고른 이유는 같다. 같은 도구 모음으로 돌렸을 때 한쪽은 수율 모델 적용 범위 안에 들고 다른 쪽은 밖에 드는 대비를 한 보고서 안에서 보여 주려는 것이다. 보르티옥세틴은 경로·조건·수율을 모두 모델 출력으로 채울 수 있는 경우이고, 셀레콕시브는 경로는 찾았지만 수율 모델은 쓰지 못하는 경우다.

### 합성경로

#### 보르티옥세틴

AiZynthFinder(버전 4.4.1, https://github.com/MolecularAI/aizynthfinder)가 탐색한 경로는 766개가 발견되었고 그 중 351개가 해결되었다. 탐색 시간은 46.48초다(`experiment/vortioxetine/route_reactions.json`, `search`). 이 가운데 규칙 `cn_coupling`으로 선택한 경로가 보고서에 싣는 경로다. 아릴 할라이드+아민 C–N 커플링 단계를 포함하는 경로 중, 단계 수가 가장 적고 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로를 골랐다. 그 이유는 수율 모델(Yield-BERT, DRFP)의 학습 반응군이 바로 그 반응이라, 이 경로를 골라야 수율까지 비교할 수 있기 때문이다(`experiment/vortioxetine/route_reactions.json`, `route_selection`). 선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다. 이 경로로 AiZynthFinder가 찾은 단계별 반응은 다음과 같다.

1단계는 2-브로모벤젠싸이올(`Sc1ccccc1Br`)과 4-아이오도-m-자일렌(`Cc1ccc(I)c(C)c1`)이 반응해 1-((2-브로모페닐)싸이오)-2,4-다이메틸벤젠(`Cc1ccc(Sc2ccccc2Br)c(C)c1`)을 만드는 반응이다(`experiment/vortioxetine/route_reactions.json`, `steps[0]`).

<figure>
![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)
<figcaption>1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다) — source: experiment/vortioxetine/route_reactions.json, forward_step 1</figcaption>
</figure>

2단계는 피페라진(`C1CNCCN1`)과 위 1단계 생성물이 반응해 보르티옥세틴(`Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`)을 만드는 반응이다(`experiment/vortioxetine/route_reactions.json`, `steps[1]`).

<figure>
![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)
<figcaption>2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다) — source: experiment/vortioxetine/route_reactions.json, forward_step 2</figcaption>
</figure>

두 단계의 반응식은 아래와 같다(`experiment/vortioxetine/route_reactions.json`, `steps`).

1단계: `Sc1ccccc1Br + Cc1ccc(I)c(C)c1 → Cc1ccc(Sc2ccccc2Br)c(C)c1`
2단계: `C1CNCCN1 + Cc1ccc(Sc2ccccc2Br)c(C)c1 → Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`

정책 확률(policy_probability)은 템플릿 우선순위 점수다. 수율이나 실험 성공확률이 아니다. 1단계가 0.9335, 2단계가 0.0932다(`experiment/vortioxetine/route_reactions.json`, `steps[*].policy_probability`). 이 값은 AiZynthFinder가 그 반응을 고를 때 쓴 템플릿의 우선순위일 뿐, 합성이 잘 될 확률을 뜻하지 않는다.

경로에 등장하는 분자들을 한눈에 보면 아래와 같다.

<figure>
![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/vortioxetine/figures/route_overview.png)
<figcaption>경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다. — source: experiment/vortioxetine/route_reactions.json</figcaption>
</figure>

`in_stock`으로 표시된 것은 선택한 출발물질 목록에 있다는 뜻이며, ZINC 목록 기준이지 실시간 재고가 아니다. 1단계의 두 출발물질은 모두 `in_stock`(true, true)이고, 2단계의 피페라진은 `in_stock`(true), 1단계 생성물은 `in_stock`(false)로 표시되어 있다(`experiment/vortioxetine/route_reactions.json`, `steps[*].precursors_in_stock`). 이 값들은 탐색에 쓴 목록에 있다는 뜻일 뿐, 지금 주문이 가능한지는 따로 확인하지 않았다.

후보 경로는 모두 `experiment/vortioxetine/route_alternatives.json`에 들어 있다. 이 보고서는 그 가운데 위 규칙으로 하나만 골라 적었다. 나머지 후보를 하나씩 적자면 분량이 커지므로, 대표값만 여기에 적고 나머지는 그 파일로 가리킨다. 이 경로의 선택 근거는 위에서 밝힌 규칙 하나며, 다른 후보 경로가 화학적으로 나빠서 버린 것은 아니다.

#### 셀레콕시브

AiZynthFinder가 탐색한 경로는 447개가 발견되었고 그 중 66개가 해결되었다. 탐색 시간은 70.81초다(`experiment/celecoxib/route_reactions.json`, `search`). 셀레콕시브에서는 C–N 커플링을 포함한 경로가 없어, 첫 경로를 그대로 선택했다(`experiment/celecoxib/route_reactions.json`, `route_selection`). 이 표적은 수율 모델 적용 밖이므로, 경로를 고르는 기준이 보르티옥세틴과 다르다.

선택된 경로는 한 단계다. 4-하이드라지노벤젠설폰아마이드(`NNc1ccc(S(N)(=O)=O)cc1`)와 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온(`Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`)이 반응해 셀레콕시브(`Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`)를 만든다(`experiment/celecoxib/route_reactions.json`, `steps[0]`).

<figure>
![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)
<figcaption>1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다) — source: experiment/celecoxib/route_reactions.json, forward_step 1</figcaption>
</figure>

반응식은 아래와 같다(`experiment/celecoxib/route_reactions.json`, `steps`).

1단계: `NNc1ccc(S(N)(=O)=O)cc1 + Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 → Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`

정책 확률은 0.8285다(`experiment/celecoxib/route_reactions.json`, `steps[0].policy_probability`). 이것도 템플릿 우선순위 점수이며 수율이 아니다. 두 출발물질은 모두 `in_stock`(true, true)이다(`experiment/celecoxib/route_reactions.json`, `steps[0].precursors_in_stock`).

경로에 등장하는 분자들을 한눈에 보면 아래와 같다.

<figure>
![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/celecoxib/figures/route_overview.png)
<figcaption>경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다. — source: experiment/celecoxib/route_reactions.json</figcaption>
</figure>

이 표적에서는 후보 경로가 5개 저장되었다(`experiment/celecoxib/route_reactions.json`, `route_selection`). 모두 C–N 커플링을 포함하지 않는 경로라, 수율 모델과 연결되지 않는다. 후보 경로 전체는 `experiment/celecoxib/route_alternatives.json`에 있다.

### 반응조건

#### 보르티옥세틴

반응조건은 ASKCOS v2 context_recommender(https://gitlab.com/mlpds_mit/askcosv2/context_recommender)와 Parrot(https://github.com/wangxr0526/Parrot) 두 모델에서 받았다. 다만 마지막 재실행에서 ASKCOS 서비스에 닿지 못했다. manifest에는 "실패: ASKCOS 조건 추천 서비스에 연결할 수 없다"로 적혀 있다(`experiment/vortioxetine/manifest.json`, `steps[s2_conditions]`). 그러나 `conditions.json`의 값은 앞선 실행에서 받아 둔 것이다. 마지막 재실행에서 서비스에 닿지 못했을 뿐, 값이 없는 것은 아니다(`experiment/vortioxetine/summary.json`, `conditions` 주석). 그래서 보고서에는 그 값을 그대로 적는다. 다만 그 값이 마지막 실행에서 살아 나온 것은 아니라는 점은 밝혀 둔다.

ASKCOS의 score는 시약별 점수의 곱이고, Parrot의 scores는 빔서치 순위 점수다. 정의가 다르므로 두 점수의 크기를 견주지 않는다(`experiment/vortioxetine/conditions.json`, `comparison_rule`). ASKCOS v2는 온도를 켈빈으로 응답하므로, 섭씨로 적을 때 273.15를 뺐다. Parrot의 공개 USPTO 설정은 온도를 예측하지 않는다. 없는 온도를 지어내지 않는다(`experiment/vortioxetine/conditions.json`, `models.parrot.temperature`).

**1단계 — 보르티옥세틴 1단계 (C–S 싸이오에터 형성)**

ASKCOS v2가 제시한 조건 중 1순위는 아래와 같다(`experiment/vortioxetine/conditions.json`, `steps[0].askcos.conditions[0]`).

- 용매: 톨루엔(`Cc1ccccc1`), 상대량 15.71 (반응물 한 가지를 1.0으로 둔 상대값. 몰 농도(M)가 아니다)
- 촉매: 팔라듐(`[Pd]`), 상대량 0.00926
- 염기: 소듐 tert-뷰톡사이드(`CC(C)(C)O[Na]`), 상대량 3.21
- 리간드: 포스핀 계열(`c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1`), 상대량 0.0198 (구체적 이름은 단정하지 않는다)
- 온도: 303.87 K → 30.7 °C

ASKCOS v2의 score는 0.0750이다. 이 값은 시약별 점수의 곱이며 수율이 아니다.

ASKCOS가 낸 5개 조건 후보의 1순위와 나머지 조건을 요약한다. 1순위 조건이 에탄올이 아니라 톨루엔을 용매로 잡았고, 나머지 후보들도 용매는 모두 톨루엔이다. 염기는 소듐 tert-뷰톡사이드가 여러 조건에 등장하며, 촉매는 팔라듐이 기본이다. 온도는 27.6~37.7 °C 범위다. 조건 전부를 표에 넣으면 8줄을 넘기므로, 1순위 조건만 표에 넣고 나머지는 `experiment/vortioxetine/conditions.json`을 가리킨다.

| 단계 | 성분 | 역할 | 종류 | 상대량 | 온도 |
|---|---|---|---|---|---|
| 1 | 톨루엔 | 용매 | `Cc1ccccc1` | 15.71 | 30.7 °C |
| 1 | 팔라듐 | 촉매 | `[Pd]` | 0.00926 |  |
| 1 | 소듐 tert-뷰톡사이드 | 염기 | `CC(C)(C)O[Na]` | 3.21 |  |
| 1 | 포스핀 계열 리간드 | 리간드 | `c1ccc(P...)cc1` (구체적 이름 단정하지 않음) | 0.0198 |  |

ASKCOS의 amount는 `amount_unit`과 함께 적혀 있다. 여기에 적힌 단위는 "반응물 한 가지의 양을 1.0으로 둔 상대값"이며, 당량에 가깝게 읽는다. 몰 농도(M)가 아니다. 여기에 없는 단위를 붙이지 않는다(`experiment/vortioxetine/summary.json`, `steps[0].askcos.agents[*].amount`, `conditions.json` 해당 항목).

Parrot이 1단계에 대해 내놓은 상위 조건은 아래와 같다(`experiment/vortioxetine/conditions.json`, `steps[0].parrot.rows` 상위).

- catalyst1: 구리(`[Cu]`)
- solvent1: DMF(`CN(C)C=O`)
- reagent1: 수산화칼륨(`[K+].[OH-]`)

Parrot은 촉매·용매·시약의 종류만 돌려준다. 양도 농도도 당량도 돌려주지 않는다. 여기에 "구리 0.05 M"처럼 농도를 적으면 그것은 지어낸 수치다. 위 표의 값들은 모두 Parrot이 돌려준 종류뿐이다. Parrot의 상위 점수(scores)는 -2.6892이고, 이 값은 빔서치 순위 점수이며 ASKCOS 점수와 견주지 않는다.

ASKCOS와 Parrot은 같은 단계에 대해 서로 다른 조건을 말한다. ASKCOS는 팔라듐/톨루엔 계열이고, Parrot은 구리/DMF 계열이다. 두 모델이 갈리는 단계라는 사실을 여기에 적는다. 어느 쪽이 문헌에 맞는지는 8절에서 다시 다룬다.

**2단계 — 보르티옥세틴 2단계 (Buchwald-Hartwig C–N 커플링)**

ASKCOS v2 1순위 조건은 아래와 같다(`experiment/vortioxetine/conditions.json`, `steps[1].askcos.conditions[0]`).

- 용매: 톨루엔(`Cc1ccccc1`), 상대량 14.16
- 촉매: 팔라듐(`[Pd]`), 상대량 0.0313
- 리간드: 포스핀 계열(`c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1`), 상대량 0.0505
- 온도: 327.05 K → 53.9 °C

ASKCOS v2의 score는 0.0783이다.

ASKCOS가 낸 5개 조건 후보의 요약이다. 모두 톨루엔을 용매로 쓰고, 촉매는 팔라듐, 리간드는 같은 포스핀 계열이다. 염기·소듐 tert-뷰톡사이드를 넣은 조건도 있고 넣지 않은 조건도 있다. 온도는 47.3~65.1 °C 범위다. 1순위 조건만 표에 넣고 나머지는 파일로 가리킨다.

| 단계 | 성분 | 역할 | 종류 | 상대량 | 온도 |
|---|---|---|---|---|---|
| 2 | 톨루엔 | 용매 | `Cc1ccccc1` | 14.16 | 53.9 °C |
| 2 | 팔라듐 | 촉매 | `[Pd]` | 0.0313 |  |
| 2 | 포스핀 계열 리간드 | 리간드 | `c1ccc(P...)cc1` (구체적 이름 단정하지 않음) | 0.0505 |  |

Parrot이 2단계에 대해 내놓은 상위 조건은 아래와 같다(`experiment/vortioxetine/conditions.json`, `steps[1].parrot.rows` 상위).

- catalyst1: 없음
- solvent1: 물(`O`)
- reagent1: 없음

이 상위 조건은 사실상 성분을 거의 내놓지 않았다. Parrot의 상위 점수(scores)는 -2.2461이다. 2단계에서 Parrot이 제시한 것 중에는 톨루엔을 용매로, 포스핀 계열 리간드를 시약으로 꼽은 순위도 있다. 다만 이 보고서는 Parrot이 돌려준 종류만 적는다. 양도 농도도 적지 않는다.

#### 셀레콕시브

셀레콕시브의 조건은 같은 두 모델에서 받았다. 마지막 재실행의 ASKCOS 연결 실패와 그 값이 앞선 실행에서 받아 둔 것이라는 사정도 보르티옥세틴과 같다.

**1단계 — 셀레콕시브 1단계 (피라졸 고리화)**

ASKCOS v2 1순위 조건은 아래와 같다(`experiment/celecoxib/conditions.json`, `steps[0].askcos.conditions[0]`).

- 용매: 에탄올(`CCO`), 상대량 30.46
- 온도: 299.85 K → 26.7 °C

ASKCOS v2의 score는 0.1168이다.

ASKCOS가 낸 5개 조건 후보의 요약이다. 용매는 에탄올이 기본이고, 일부는 염화수소(`Cl`)를 시약으로 함께 제시했다. 온도 범위는 19.6~24.7 °C다. 1순위 조건만 표에 넣고 나머지는 파일로 가리킨다.

| 단계 | 성분 | 역할 | 종류 | 상대량 | 온도 |
|---|---|---|---|---|---|
| 1 | 에탄올 | 용매 | `CCO` | 30.46 | 26.7 °C |

Parrot이 1단계에 대해 내놓은 상위 조건은 아래와 같다(`experiment/celecoxib/conditions.json`, `steps[0].parrot.rows` 상위).

- catalyst1: 없음
- solvent1: 에탄올(`CCO`)
- reagent1: 염화수소(`Cl`)

Parrot의 scores는 -0.9133이다. 이 값도 빔서치 순위 점수이며 ASKCOS 점수와 견주지 않는다.

두 모델이 갈리는 지점이 있는지 보자. 셀레콕시브 1단계 용매는 두 모델 모두 에탄올로 겹친다. 다만 ASoking가 제시한 조건 중에는 염화수소를 시약으로 넣은 것과 넣지 않은 것이 섞여 있고, Parrot도 염화수소를 시약으로 꼽았다. 양이 없다는 점은 같다.

### 산출율

#### 모델 적용 범위

수율 예측은 Yield-BERT(https://github.com/rxn4chemistry/rxn_yields)와 DRFP(https://github.com/reymond-group/drfp) 두 모델로 했다. 두 모델의 학습 반응군은 아릴 할라이드 + 아민 → C–N 결합(Buchwald-Hartwig)이다. 학습이 고정된 아민은 4-메틸아닐린이다(`experiment/vortioxetine/yield_results.json`, `applicability_rule`). 그 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction=false`로 적는다. 숫자를 뽑아도 수율로 해석할 수 없기 때문이다.

#### 보르티옥세틴 — 단계별 적용 여부와 값

보르티옥세틴 1단계는 두 모델의 학습 반응군이 아니다. 그래서 `applicable_as_yield_prediction=false`다. 근거를 `domain_check`에서 보면, 반응물에 N–H 아민이 없고(`has_nh_amine: false`), 아릴-N 결합이 새로 생기지 않았으며(`forms_new_aryl_nitrogen_bond: false`), 생성물에 아릴 할라이드가 그대로 남아 있다(`experiment/vortioxetine/yield_results.json`, `steps[0]`). 이 단계는 "적용 범위 밖"이므로 수율을 숫자로 적지 않는다.

보르티옥세틴 2단계는 학습 반응군에 들어가므로 `applicable_as_yield_prediction=true`다. 다만 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 다르다. 피페라진은 이차 아민이고 지방족 고리이므로, 외삽에 해당한다. 그래서 수치의 신뢰도가 낮다는 점을 함께 적는다(`experiment/vortioxetine/yield_results.json`, `steps[1].domain_check.notes`).

| 단계 | 적용 여부 | Yield-BERT (%) | DRFP (%) | 비고 |
|---|---|---|---|---|
| 1 (C–S 형성) | 없음 (범위 밖) | — | — | N–H 아민 없음, 아릴-N 결합 새로 생기지 않음 |
| 2 (C–N 커플링) | 적용 | 60.58 | 76.05 | 훈련 아민과 종류 다름(외삽) |

수율은 두 칸을 같이 적는다. `raw_model_output_percent`와 `applicable_as_yield_prediction`이다. 둘째 칸이 false면 첫째 칸을 수율로 인용하지 않는다. 1단계는 그 경우다(`experiment/vortioxetine/yield_results.json`, `steps[0]`).

2단계의 조건 성분 출처는 아래와 같다(`experiment/vortioxetine/yield_results.json`, `steps[1].condition_components_used` + `source_by_component`).

| 성분 | 출처 |
|---|---|
| 팔라듐 촉매 | ASKCOS 1순위(askcos_top1) |
| 리간드 | ASKCOS 1순위(askcos_top1) |
| 염기 | 학습 기본값(training_defaults) |
| 첨가제 | 학습 기본값(training_defaults) |

조건 전부를 모델이 골랐다고 적지 않는다. 촉매와 리간드는 ASKCOS가 제시한 값이고, 염기와 첨가제는 학습 기본값이다. 출처가 섞여 있다.

#### 조건 민감도

`condition_sensitivity`는 같은 반응식을 예측 조건과 학습 기본 조건으로 각각 돌린 결과다(`experiment/vortioxetine/yield_results.json`, `steps[1].condition_sensitivity`). 반응식은 그대로 두고 조건 성분만 바꿔 넣은 결과이므로, 차이가 크다면 그 숫자는 반응의 성질이 아니라 넣어 준 조건의 함수라는 뜻이다.

| 조건 세트 | Yield-BERT (%) | DRFP (%) |
|---|---|---|
| 예측 조건(ASKCOS 1순위 + 학습 기본값 일부) | 60.58 | 76.05 |
| 학습 기본 조건 전체 | 28.89 | 27.01 |
| 차이(%p) | 31.69 | 49.04 |

차이가 크다. Yield-BERT는 31.69%포인트, DRFP는 49.04%포인트 움직였다. 이 차이는 반응이 원래 그런 성질을 가져서라기보다, 넣어 준 조건 성분의 함수일 가능성이 크다. 그래서 2단계의 60.58%라는 숫자를 그대로 믿을 근거는 약하다. 무엇을 더 알아야 할지는 8절에서 적는다.

#### 모델 검증 결과

수율 예측값을 얼마나 믿을지는 모델 검증 수치가 있어야 판단할 수 있다(`experiment/yield_validation/yield_validation.json`). 검증은 학습이 쓰이지 않은 뒤쪽 구간(`evaluated_rows: 2767..3954`, `n_evaluated: 1188`)에서 했다. 학습 구간을 쓰지 않았으므로, 학습된 행으로 스스로를 평가한 것이 아니다.

| 모델 | R² | RMSE | MAE | 평가 건수(n) |
|---|---|---|---|---|
| Yield-BERT (재구현) | 0.8606 | 10.295 | 6.522 | 1188 |
| DRFP + XGBoost | 0.9852 | 3.356 | 2.277 | 1188 |

두 모델의 R², RMSE, MAE를 표로 적는다. 이 수치가 있어야 앞의 예측값을 얼마나 믿을지 말할 수 있다. 빠뜨리면 숫자만 남는다.

이 검증에서 중요한 것은 Yield-BERT의 재현 격차다. 체크포인트에 함께 저장된 `eval_results.txt`는 같은 평가 구간에서 R² 0.9485를 적어 두었다. 그런데 이 저장소의 재구현은 그보다 낮은 0.8606이 나왔다(`experiment/yield_validation/yield_validation.json`, `reproduction_gap`). 차이를 없애지 못했으므로 그대로 적는다.

확인해 보고 아니라고 판단한 것들은 `ruled_out`에 있다(`experiment/yield_validation/yield_validation.json`, `reproduction_gap.ruled_out`). 요약하면 이렇다. 토크나이저는 규칙식으로 쪼갠 토큰을 다시 이으면 원문과 정확히 같고, 어휘에 없는 토큰이 0개다. 가중치 적재에서 `missing_keys`와 `unexpected_keys`가 모두 비어 있다. 패딩을 300으로 채운 경우와 채우지 않은 경우의 예측이 같다. 데이터는 rxn_yields와 drfp 저장소의 Dreher & Doyle 엑셀이 같은 파일이다. 라벨 환원은 학습 스크립트와 같은 구간의 평균·표준편차를 썼고, R²는 1차 변환에 불변이라 이 상수가 틀려도 R²는 달라지지 않는다. 활성함수는 gelu, gelu_new, gelu_pytorch_tanh가 모두 같은 값을 낸다. 분할 경계도 학습 스크립트의 `df.iloc[:split-1]` 규칙을 그대로 따랐다.

남은 가설은 이렇다. 원래 추론 경로는 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이다. 이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러오므로, 그 조합에서만 생기는 차이가 남아 있을 수 있다. 확인하지 못했다(`experiment/yield_validation/yield_validation.json`, `reproduction_gap.remaining_hypothesis`).

그래서 이 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준(R² 0.9485에 가까운 값)을 재현했다(`experiment/yield_validation/yield_validation.json`, `reproduction_gap.how_it_is_used`). 실제 DRFP의 R²는 0.9852로, 오히려 원 논문 기록보다 높게 나왔다.

### 모델의 성능과 한계

#### AiZynthFinder

AiZynthFinder는 합성경로를 찾는 모델이다. 버전 4.4.1이고, 저장소는 https://github.com/MolecularAI/aizynthfinder다. 이 실행에서는 `uspto` 확장 정책과 `zinc` 재고를 썼다(`experiment/vortioxetine/route_reactions.json`, `model`).

보르티옥세틴에서 500회 반복, 시간 제한 600초, 시드 42로 돌렸고, 46.48초 만에 766개 경로를 찾아 351개를 해결했다(`experiment/vortioxetine/route_reactions.json`, `search`). 셀레콕시브에서는 70.81초 만에 447개 경로를 찾아 66개를 해결했다(`experiment/celecoxib/route_reactions.json`, `search`).

두 경우 모두 `aizynthfinder`를 불러오는 첫 실행(s1_route)은 실패했다. manifest에는 "aizynthfinder를 불러올 수 없다. ... 원본 오류: No module named 'onnxruntime'"이라고 적혀 있다(`experiment/vortioxetine/manifest.json`, `steps[s1_route]`). 그러나 `route_reactions.json`과 `aizynth_stats.json`에는 값이 들어 있다. 이 값들은 앞선 실행에서 받아 둔 것이다(`experiment/vortioxetine/summary.json` 주석, `manifest.json` 주석의 취지). 보고서에는 그 값을 적는다. 다만 마지막 s1 실행은 온사이트 연결 문제로 실패했고, 그 사실을 숨기지 않는다.

이 모델은 출발물질 확보 비율과 단계 수의 함수로 state score와 top_score를 계산한다. 이 점수는 수율이 아니다. `in_stock`도 ZINC 목록 기준이지 실시간 재고가 아니다(`experiment/vortioxetine/route_reactions.json`, `caveats`). 이 보고서에서는 그 점을 거듭 밝혔다.

#### SynthEx

SynthEx(https://github.com/schwallergroup/synthex, submission 브랜치)는 LLM으로 합성 전략을 생성하고 경로를 조립하는 모델이다.

보르티옥세틴에서 같은 설정으로 4회 돌렸다. 전략 단계는 매번 통과했고, SynthEx의 검사를 통과한 경로가 나온 것은 2회, 그중 표적 구조와 대조해도 걸리는 것이 없는 경로는 0회다(`experiment/vortioxetine/summary.json`, `synthex`).

SynthEx가 내놓은 경로 중 하나는 "Form the biaryl C-C bond between the thiophene and phenyl rings..."로 시작하는 Suzuki-Miyaura 경로였다. 그런데 이 경로는 고리로 "thiophene"을 언급한다. 보르티옥세틴의 SMILES(`CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`)에는 싸이오펜 고리가 없다. 표적에 있는 것은 벤젠 2개와 피페라진 1개다. 그래서 이 경로는 "검사를 통과했으나 화학적으로 성립하지 않는 경로"로 적는다. SynthEx의 검사는 결합 조작이 그래프에서 유효한지만 볼 뿐, 화학적 타당성을 보증하지 않는다(`experiment/vortioxetine/summary.json`, `synthex.routes_caveat`).

또 다른 경로는 "Synthesizing the scaffold via a nucleophilic aromatic substitution (SNAr)..."로 시작하는 7단계 경로였다. 이 경로도 "pyridine", "thiophene"을 고리로 언급하는데, 표적에는 둘 다 없다. 게다가 단계 설명 7개 중 상당수가 "Methylation of the thiophene sulfur..."로 반복되어 있다. 실제로 다르게 적힌 것은 2개뿐이고 나머지는 거의 같은 말을 되풀이한다. 이 경로도 표적에 없는 고리를 다루므로, 검사를 통과했으나 화학적으로 성립하지 않는 경로로 적는다(`experiment/vortioxetine/summary.json`, `synthex.routes_produced[1]`).

SynthEx가 내놓은 전략은 매번 있었다. 예를 들면 "Forming the biaryl C-C bond via a palladium-catalyzed Suzuki-Miyaura cross-coupling...", "Constructing the biaryl linkage using a palladium-catalyzed direct C-H arylation...", "Synthesizing the scaffold via a nucleophilic aromatic substitution (SNAr) reaction...", "Building the biaryl core through a palladium-catalyzed Stille cross-coupling..." 등이 그것이다(`experiment/vortioxetine/summary.json`, `synthex.strategies_example`). 그러나 전략은 인용해도 되지만, 그것을 SynthEx가 설계한 '경로'라고 적지 않는다. SynthEx가 경로를 내놓았더라도, 그 경로가 말하는 작용기가 표적 SMILES에 실제로 있는지 직접 확인해야 한다(`experiment/vortioxetine/summary.json`, `synthex.routes_caveat`).

SynthEx의 상태(`status`)는 `partial`이다. 끝까지 가지 못한 것이다. 회차별 결과를 보면, 4회 중 2회가 `routes` 단계까지 갔고(`routes_with_steps: 1`), 모두 `reviewed_routes` 단계에서 막혔다. `proposals_rejected: 3`이라는 값이 그 단계에 기록되어 있다(`experiment/vortioxetine/summary.json`, `synthex.per_attempt`).

selenium 요약: SynthEx는 전략은 매번 냈지만, 쓸 수 있는 경로가 몇 회 나왔는지, 검사를 통과한 경로가 표적에 없는 고리를 다루지는 않았는지를 적는 것이 중요하다. 이 보고서에서는 그 수치를 그대로 옮겼다. SynthEx가 "통과시킨" 경로라도 화학적으로 맞다는 뜻은 아니다.

셀레콕시브에서 SynthEx는 4회 모두 `strategies` 단계에서 멈췄다. `routes` 단계로 넘어간 회차는 0회다(`experiment/celecoxib/summary.json`, `synthex`). 그래서 셀레콕시브에는 SynthEx가 내놓은 경로가 없다. 전략만 4개 예로 남아 있다. 예를 들면 "[3+3] cyclocondensation...", "pyrazole ring by cyclizing a hydrazone intermediate...", "nucleophilic aromatic substitution...", "palladium-catalyzed cross-coupling..." 등이다(`experiment/celecoxib/summary.json`, `synthex.strategies_example`). 경로가 없으므로 이 절에서는 전략만 적고, 경로를 모양을 논하지 않는다.

#### ASKCOS

ASKCOS v2 context_recommender는 반응조건을 예측한다. https://gitlab.com/mlpds_mit/askcosv2/context_recommender.

보르티옥세틴과 셀레콕시브 모두에서 마지막 재실행 때 ASKCOS 서비스에 닿지 못했다. manifest에는 "실패: ASKCOS 조건 추천 서비스에 연결할 수 없다: http://127.0.0.1:9901/api/v2/condition/FP..."로 적혀 있다(`experiment/vortioxetine/manifest.json`, `steps[s2_conditions]`). 그러나 `conditions.json`에는 값이 있다. 앞선 실행에서 받아 둔 값이다(`experiment/vortioxetine/summary.json`, `conditions` 주석). 마지막 재실행에서 서비스에 닿지 못했을 뿐, 값이 없는 것은 아니다. 그래서 이 보고서에는 그 값을 적는다. 다만 그 값이 마지막 실행에서 살아 나온 것은 아니라는 점을 밝혀 둔다.

ASKCOS는 이 환경에서 돌리기 위해 고친 곳이 있다. `skill/synthesis-report/patches/`에 있다. 각 패치는 되돌릴 수 있고, 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다. 모델의 예측 논리는 고치지 않았다(`SKILL.md`, "예측 모델 출처" 절). 이 사실도 보고서에 밝힌다.

#### Parrot

Parrot(https://github.com/wangxr0526/Parrot)은 반응조건을 예측한다. 공개 USPTO 설정은 촉매·용매·시약의 종류만 돌려준다. 양도 농도도 당량도 돌려주지 않는다(`experiment/vortioxetine/conditions.json`, `models.parrot.output_fields`). 그래서 이 보고서의 Parrot 조건에는 양이 없다. 종류를 적는 것이 전부다. 여기에 "구리 0.05 M" 등의 농도를 적으면 그것은 지어낸 수치다. 이 보고서는 그렇게 적지 않는다.

Parrot의 scores는 빔서치 순위 점수다. ASKCOS의 score는 시약별 점수의 곱이다. 정의가 다르므로 두 점수의 크기를 견주지 않는다(`experiment/vortioxetine/conditions.json`, `comparison_rule`). 이 보고서에서도 견주지 않는다.

#### MOPAC

MOPAC(https://github.com/openmopac/mopac)은 양자화학 계산 프로그램인데, 여기서는 설치 검증을 했다. 아세트산으로 pKa를 재계산해 기대값과 견준 결과가 `experiment/mopac_validation/mopac_validation.json`에 있다.

아세트산(`CC(=O)O`)의 pKa를 계산했을 때, 원자 8번(–OH의 H)의 pKa가 4.906으로 나왔다. 기대값은 4.96, 허용오차는 0.15다. 관측값이 기대값 범위 안에 들어 `passed: true`다(`experiment/mopac_validation/mopac_validation.json`, `validation`). 기준 자료는 수업자료 week4-2의 "ACTUAL .out · pKa table"이다. 계산이 제대로 도는 것을 확인한 근거이므로, 이 수치를 적는다.

#### Yield-BERT 재현 격차

앞서 4절에서 적었듯, Yield-BERT의 재구현은 체크포인트 기록보다 낮은 R²를 냈다. 0.9485(체크포인트 기록) 대 0.8606(재구현)이다(`experiment/yield_validation/yield_validation.json`, `reproduction_gap`). 차이를 없애지 못했다는 사실과, `ruled_out`에 적힌 "무엇을 확인해 보고 아니었는지"를 함께 적는다. 이것이 "예측이 실패한 경우"의 한 사례다. 단, DRFP는 같은 구간에서 원 논문 수준을 재현했으므로, 수율 예측 자체는 두 모델을 함께 적어 균형을 맞춘다.

#### 셀레콕시브의 한계 — 수율 모델이 쓰이지 못한 이유

셀레콕시브 1단계 반응식은 아릴 할라이드 + 아민 C–N 커플링이 아니다. 반응물에 아릴 할라이드가 없고(`has_aryl_halide: false`), 아릴-N 결합이 새로 생기지 않았다(`forms_new_aryl_nitrogen_bond: false`). 반응물에는 아릴-N 결합이 1개 있고 생성물에는 0개다(`experiment/celecoxib/yield_results.json`, `steps[0].domain_check`). 그래서 `applicable_as_yield_prediction=false`다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다(`experiment/celecoxib/yield_results.json`, `steps[0].skip_reason`).

이것이 보르티옥세틴과 셀레콕시브의 가장 뚜렷한 차이다. 같은 도구 모음인데, 한쪽은 수율 예측까지 갔고 다른 쪽은 적용 범위 밖이었다. 그 이유는 반응의 종류가 모델의 학습 반응군과 맞는지 여부다.

### 추가 분석

#### (1) MOPAC 양자계산

보르티옥세틴의 PM6 계산 결과는 아래와 같다. 모두 PM6 반경험적 계산의 추정치이며 실험값이 아니다(`experiment/vortioxetine/mopac_results.json`, `molecules[0].stages.pm6.properties._note`).

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | LUMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (D) | 이온화 퍼텐셜 (eV) |
|---|---|---|---|---|---|---|
| 보르티옥세틴 | 28.50467 | -8.67 | -0.351 | 8.319 | 4.891 | 8.670374 |
| 1단계 반응물1 (2-브로모벤젠싸이올) | 22.72171 | -9.222 | -0.518 | 8.704 | 2.304 | 9.221887 |
| 1단계 반응물2 (4-아이오도-m-자일렌) | 14.89509 | -9.362 | -0.898 | 8.464 | 2.79 | 9.362287 |
| 1단계 생성물 | 31.36416 | -8.932 | -0.583 | 8.349 | 4.846 | 8.932365 |
| 2단계 반응물1 (피페라진) | -5.62036 | -9.104 | 2.802 | 11.906 | 0.884 | 9.1042 |
| 2단계 반응물2 (1단계 생성물) | 31.36416 | -8.932 | -0.583 | 8.349 | 4.846 | 8.932365 |
| 2단계 생성물 (보르티옥세틴) | 31.23881 | -8.632 | -0.309 | 8.323 | 4.671 | 8.632416 |

이 값들이 무엇을 뜻하는지 풀어 쓴다. 생성열은 분자가 얼마나 안정한지를 나타내는 지표다. 보르티옥세틴 자체는 28.50 kcal/mol로 양의 값이라, 구성 원소들의 기준 상태에 비해 불안정한 편이다. 2단계 반응물인 피페라진은 -5.62 kcal/mol로 음의 값이라 상대적으로 안정하다. 반응물과 생성물의 생성열 차이만으로 반응의 열역학과 속도를 판단할 수는 없다. 이것은 PM6 추정치이기 때문이다.

HOMO-LUMO 간격은 분자의 전자적 단단함을 가늠하게 한다. 보르티옥세틴의 간격은 8.319 eV다. 반응물들보다 간격이 좁지는 않고, 피페라진은 11.906 eV로 꽤 넓다. 간격이 넓은 분자는 전자를 주고받기 어렵다는 뜻으로 읽을 수 있다. 피페라진이 높은 반응성을 보이지는 않을 것임을 암시한다. 다만 이것도 PM6 추정이므로 절대적 지표로 쓰지 않는다.

쌍극자는 분자의 극성을 나타낸다. 보르티옥세틴은 4.891 D로, 1단계 생성물(4.846 D)과 비슷한 수준이다. 피페라진은 0.884 D로 극성이 낮다. 이 값은 용매 선택과 용해 경향을 생각할 때 참고가 된다.

이온화 퍼텐셜은 기체 상태에서 전자 하나를 떼어내는 데 드는 에너지다. 보르티옥세틴은 8.67 eV, 피페라진은 9.10 eV다. 값이 클수록 전자를 잃기 어렵다.

pKa는 계산되지 않았다. 보르티옥세틴에는 산소에 붙은 수소가 없어 MOPAC이 pKa 계산을 하지 않았다. "JOB ENDED NORMALLY"가 찍혀도 계산된 pKa는 없다(`experiment/vortioxetine/mopac_results.json`, `molecules[0].stages.pka.message`). 이것은 pKa 계산이 실패한 것이 아니라, 이 계산 방식이 O–H 수소에만 적용되기 때문이다. 그래서 N–H나 염기 자리의 양성자화에 이 pKa 값을 쓰지 않는다. 보르티옥세틴의 피페라진 질소는 N–H가 아니라 N 원자가 고리 안에 있는 형태라, 이 계산 방식의 적용 대상이 아니다.

셀레콕시브의 PM6 계산 결과는 아래와 같다. 모두 PM6 반경험적 계산의 추정치다(`experiment/celecoxib/mopac_results.json`, `molecules[0].stages.pm6.properties._note`).

| 분자 | 생성열 (kcal/mol) | HOMO (eV) | LUMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (D) | 이온화 퍼텐셜 (eV) |
|---|---|---|---|---|---|---|
| 셀레콕시브 | -172.93571 | -9.552 | -1.322 | 8.23 | 9.898 | 9.551555 |
| 1단계 반응물1 (4-하이드라지노벤젠설폰아마이드) | -61.03484 | -8.838 | -0.54 | 8.298 | 8.846 | 8.837536 |
| 1단계 반응물2 (4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온) | -222.20925 | -9.933 | -1.002 | 8.931 | 9.963 | 9.93304 |
| 1단계 생성물 (셀레콕시브) | -172.87977 | -9.543 | -1.342 | 8.201 | 7.606 | 9.543452 |

셀레콕시브는 생성열이 -172.94 kcal/mol로, 보르티옥세틴과 달리 상당히 음의 값이다. 구성 원소 기준보다 안정한 편이라는 뜻이다. 반응물2(1,3-다이온)는 -222.21 kcal/mol로 더 안정하고, 반응물1(설폰아마이드)은 -61.03 kcal/mol이다. 생성물이 반응물2보다는 덜 안정하지만, 반응물1보다는 훨씬 안정하다. 이 역시 PM6 추정치이므로 절대적 열역학 판단에는 쓰지 않는다.

셀레콕시브의 쌍극자는 9.898 D로 보르티옥세틴(4.891 D)보다 훨씬 크다. 설폰아마이드와 트라이플루오로메틸이 극성에 크게 기여한 결과로 읽을 수 있다. HOMO-LUMO 간격은 8.23 eV로 보르티옥세틴과 비슷하다.

셀레콕시브도 pKa는 계산되지 않았다. 산소에 붙은 수소가 없어, O–H 수소에만 적용되는 MOPAC pKa 방식의 대상이 아니다(`experiment/celecoxib/mopac_results.json`, `molecules[0].stages.pka.message`).

#### (2) EPI Suite 물성과 상태

EPI Suite(https://episuite.dev)의 공개 HTTP API에 SMILES를 넣어 물성을 받았다. 모듈 mpbpvp로 녹는점·끓는점·증기압을 추정했고, 실측값은 PubChem에서 InChIKey로 따로 조회해 함께 적었다. 실측값이 있으면 실측값을 쓴다. 어느 쪽인지 각 행의 `source`에 적혀 있다(`experiment/vortioxetine/episuite.json`).

쟁점: EPI Suite의 MPBPWIN은 구조에서 물성을 추정하는 프로그램이고, 이 과제의 물질에서 크게 빗나갔다. 피페라진은 추정 7.3 °C, 실측 106 °C로 99 °C 차이가 났고, 그 차이가 반응 온도에서 고체인지 액체인지를 뒤집는다(`experiment/vortioxetine/episuite.json`, `value_priority`). 그래서 실측값이 있는 곳은 실측값을 쓰고, 없는 곳은 추정값을 쓰되 그 출처를 밝힌다.

**보르티옥세틴 — 물질별 물성**

| 물질 | 역할 | 녹는점 (°C) | 끓는점 (°C) | 25 °C 증기압 (mmHg) | 반응 온도 (°C) | 상태 | 녹는점 출처 |
|---|---|---|---|---|---|---|---|
| 2-브로모벤젠싸이올 | 1단계 반응물1 | 19.58 (추정) | 228.45 (추정) | 0.08 | 30.7 | 액체 또는 용해 상태 | 추정 |
| 4-아이오도-m-자일렌 | 1단계 반응물2 | 19.51 (추정) | 233.62 (추정) | 0.06 | 30.7 | 액체 또는 용해 상태 | 추정 |
| 1-((2-브로모페닐)싸이오)-2,4-다이메틸벤젠 | 1단계 생성물 | 116.5 (추정) | 357.81 (추정) | 0.0 | 30.7 | 고체 | 추정 |
| 피페라진 | 2단계 반응물1 | 106.0 (실측) / 7.3 (추정) | 146.0 (실측) | 2.1 | 53.9 | 고체 | 실측 (PubChem CID 4837) |
| 보르티옥세틴 | 2단계 생성물 | 174.64 (추정) | 425.93 (추정) | 0.0 | 53.9 | 고체 | 추정 |

반응 온도는 ASKCOS 조건의 temperature에서 가져왔다. 1단계는 30.7 °C, 2단계는 53.9 °C다(`experiment/vortioxetine/episuite.json`, `reaction_temperature_C_by_step`).

`issues` 칸에 물질마다 걸림돌이 적혀 있다. 비어 있지 않은 것은 모두 본문에 옮긴다.

- 1단계 생성물: "생성물이 반응 온도보다 85.8 °C 높은 녹는점을 가진다. 반응 중에 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다."(`experiment/vortioxetine/episuite.json`, `molecules[2].issues`)
- 2단계 반응물1(피페라진): "반응물이 고체다. 녹는점이 반응 온도보다 52.1 °C 높다. 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다."(`experiment/vortioxetine/episuite.json`, `molecules[3].issues`)
- 2단계 생성물(보르티옥세틴): "생성물이 반응 온도보다 120.7 °C 높은 녹는점을 가진다. 반응 중에 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다."(`experiment/vortioxetine/episuite.json`, `molecules[4].issues`)

`margin_to_melting_C`와 `margin_to_boiling_C`는 반응 온도가 녹는점·끓는점에서 얼마나 떨어져 있는지다. 음수면 이미 넘어선 것이다. 여유를 숫자로 적는다.

- 1단계 생성물: 녹는점 여유 -85.8 °C, 끓는점 여유 327.1 °C(`experiment/vortioxetine/episuite.json`, `molecules[2]`)
- 피페라진: 녹는점 여유 -52.1 °C, 끓는점 여유 92.1 °C(`experiment/vortioxetine/episuite.json`, `molecules[3]`)
- 보르티옥세틴: 녹는점 여유 -120.7 °C, 끓는점 여유 372.0 °C(`experiment/vortioxetine/episuite.json`, `molecules[4]`)

`per_step_reading`에 단계마다 한 줄 정리가 있다. 각 단계 설명 끝에 옮긴다.

- 1단계: "생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다"(`experiment/vortioxetine/episuite.json`, `per_step_reading[0]`)
- 2단계: "반응 온도에서 고체인 반응물이 있다: Piperazine. 녹이거나 흩어 넣어야 한다 / 생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다"(`experiment/vortioxetine/episuite.json`, `per_step_reading[1]`)

끓는점에 가까워서 기화 쪽으로 걸리는 것이 있는지 본다. "없다"고 적는 것도 분석이다. 끓는점 여유와 증기압 수치를 근거로 든다.

- 2-브로모벤젠싸이올: 끓는점 여유 197.8 °C, 증기압 0.08 mmHg. 반응 온도 30.7 °C에서 끓는점(228.45 °C)까지 198 °C 가까이 남아 있고, 증기압도 낮아 끓어 날아갈 걱정은 적다.
- 4-아이오도-m-자일렌: 끓는점 여유 202.9 °C, 증기압 0.06 mmHg. 마찬가지로 기화 걱정은 적다.
- 1단계 생성물: 끓는점 여유 327.1 °C, 증기압 0.0 mmHg. 끓어 날아갈 가능성은 거의 없다.
- 피페라진: 끓는점 여유 92.1 °C, 증기압 2.1 mmHg. 반응 온도 53.9 °C에서 끓는점(146.0 °C)까지 여유가 있고, 증기압도 기준(10 mmHg)보다 낮다. 다만 증기압이 2.1 mmHg로 0은 아니므로, 장시간 가열하면 손실이 없지는 않다.
- 보르티옥세틴: 끓는점 여유 372.0 °C, 증기압 0.0 mmHg. 기화 걱정은 없다.

기화 쪽으로 걸리는 것은 없다. 근거는 위와 같다. 단, 피페라진의 증기압 2.1 mmHg는 0이 아니므로 가열 중 손실을 완전히 배제하지는 못한다. 그러나 반응 온도(53.9 °C)가 끓는점(146.0 °C)보다 크게 낮고, 끓는점 여유도 92.1 °C이므로 일반적인 회분 반응에서 문제 될 수준은 아니다. 증발 쪽으로 민감한 용매나 시약이 있다면 그것에 따로 주목해야 한다.

실측값과 추정값이 다른 경우 그 차이도 적는다. 피페라진은 녹는점이 추정 7.3 °C, 실측 106.0 °C로 98.7 °C 차이다. 이 차이 때문에 상태 판정이 뒤집힌다. 추정만 보고 판단했다면 "피페라진은 반응 온도 53.9 °C에서 액체"라고 잘못 결론 내렸을 것이다. 끓는점은 추정 163.75 °C, 실측 146.0 °C로 17.75 °C 차이다. 추정만 보고 끓는점을 163.75 °C로 잡았다면 끓는점 여유도 그만큼 과장되었을 것이다. 실측값을 쓴 지금은 여유가 92.1 °C로 줄어든다(`experiment/vortioxetine/episuite.json`, `molecules[3]`).

**셀레콕시브 — 물질별 물성**

| 물질 | 역할 | 녹는점 (°C) | 끓는점 (°C) | 25 °C 증기압 (mmHg) | 반응 온도 (°C) | 상태 | 녹는점 출처 |
|---|---|---|---|---|---|---|---|
| 4-하이드라지노벤젠설폰아마이드 | 1단계 반응물1 | 131.93 (추정) | 351.92 (추정) | 0.0 | 26.7 | 고체 | 추정 |
| 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온 | 1단계 반응물2 | 56.47 (추정) | 268.17 (추정) | 0.01 | 26.7 | 고체 | 추정 |
| 셀레콕시브 | 1단계 생성물 | 158.0 (실측) / 212.62 (추정) | 500.04 (추정) | 0.0 | 26.7 | 고체 | 실측 (PubChem CID 2662) |

셀레콕시브는 녹는점 실측이 158.0 °C이고 추정은 212.62 °C다. 차이가 54.6 °C다(`experiment/celecoxib/episuite.json`, `molecules[2]`). 추정만 보고 판단했다면 녹는점을 212.62 °C로 과대평가했을 것이다. 실측은 그보다 낮아, 반응 온도 26.7 °C와의 차이가 131.3 °C다. 추정 녹는점(212.62 °C)을 썼다면 차이는 185.9 °C로 더 컸을 것이다. 상태 판정 자체는 둘 다 "고체"로 같지만, 석출이 언제 시작될지에 대한 감각은 달라진다.

`issues`에 적힌 것은 아래와 같다.

- 1단계 반응물1: "반응물이 고체다. 녹는점이 반응 온도보다 105.2 °C 높다. 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다."(`experiment/celecoxib/episuite.json`, `molecules[0].issues`)
- 1단계 반응물2: "반응물이 고체다. 녹는점이 반응 온도보다 29.8 °C 높다. 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다."(`experiment/celecoxib/episuite.json`, `molecules[1].issues`)
- 셀레콕시브: "생성물이 반응 온도보다 131.3 °C 높은 녹는점을 가진다. 반응 중에 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다."(`experiment/celecoxib/episuite.json`, `molecules[2].issues`)

`margin_to_melting_C`와 `margin_to_boiling_C`는 아래와 같다.

- 1단계 반응물1: 녹는점 여유 -105.2 °C, 끓는점 여유 325.2 °C(`experiment/celecoxib/episuite.json`, `molecules[0]`)
- 1단계 반응물2: 녹는점 여유 -29.8 °C, 끓는점 여유 241.5 °C(`experiment/celecoxib/episuite.json`, `molecules[1]`)
- 셀레콕시브: 녹는점 여유 -131.3 °C, 끓는점 여유 473.3 °C(`experiment/celecoxib/episuite.json`, `molecules[2]`)

`per_step_reading`은 아래와 같다.

- 1단계: "반응 온도에서 고체인 반응물이 있다: p-Hydrazinobenzenesulphonamide, 4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione. 녹이거나 흩어 넣어야 한다 / 생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다"(`experiment/celecoxib/episuite.json`, `per_step_reading[0]`)

끓는점 여유를 본다.

- 1단계 반응물1: 끓는점 여유 325.2 °C, 증기압 0.0 mmHg. 기화 걱정은 없다.
- 1단계 반응물2: 끓는점 여유 241.5 °C, 증기압 0.01 mmHg. 기화 걱정은 없다.
- 셀레콕시브: 끓는점 여유 473.3 °C, 증기압 0.0 mmHg. 기화 걱정은 없다.

셀레콕시브에서도 기화 쪽으로 걸리는 것은 없다. 근거는 위 수치다. 다만 반응물 둘 다 고체이고 녹는점이 반응 온도보다 높다. 녹는점 차이는 반응물1이 105.2 °C, 반응물2가 29.8 °C로, 반응물2가 반응 온도에 더 가깝다. 그래도 둘 다 실온보다 높아, 용해가 자연스럽게 되지는 않는다. 용매 선택과 가열이 필요하다.

#### (3) 하네스 비교

이 비교는 `experiment/harness_compare/harness_comparison.json`을 근거로 한다. 비교 대상은 세 하네스(opencode, pi, feynman)이며, 같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)을 썼다. 하네스만 다르다(`experiment/harness_compare/harness_comparison.json`, `comparison`). 판은 하네스별로 다르다. opencode 1.18.32, pi 1.10.0, feynman 0.5.85다(`experiment/harness_compare/harness_comparison.json`, `harness_versions`).

표에 넣을 하네스는 이 파일의 `per_harness`에 있는 것 전부다. 거기 없는 하네스를 적지 말고, 거기 있는 하네스를 빼지도 않는다. 아래 표에 회차별 집계와 규칙을 요약한다(`experiment/harness_compare/harness_comparison.json`, `per_harness`).

| 하네스 | 판 | 실행 횟수 | 보고서 생성 횟수 | 구조 그림 넣은 횟수 | 글자 수 범위 | 그림 수 범위 | 규칙 위반 |
|---|---|---|---|---|---|---|---|
| opencode | 1.18.32 | 2 | 2 | 2 | 25,706–35,151 | 7–7 | 없음 |
| pi | 1.10.0 | 2 | 2 | 1 | 11,378–25,354 | 0–7 | 없음 |
| feynman | 0.5.85 | 1 | 1 | 0 | 14,328 | 0 | 없음 |

이 표는 보고서에 넣을 하네스 전부의 집계다. 회차 수는 `runs`, 보고서 만든 횟수는 `runs_producing_a_report`, 구조 그림을 넣은 횟수는 `runs_with_structure_images`, 글자 수 범위는 `characters_min`–`characters_max`, 그림 수 범위는 `images_min`–`images_max`다. 규칙 위반은 `rule_violations_total`이다(`experiment/harness_compare/harness_comparison.json`, `per_harness`).

하네스별로 차이가 나는 까닭을 적는다.

- opencode는 두 번 모두 보고서를 만들었고, 두 번 모두 구조 그림 7개를 넣었다. 글자 수는 25,706자에서 35,151자 사이다. SKILL.md가 정한 8절 구성과 그림 규칙을 모두 지킨 것으로 보인다.
- pi는 두 번 실행했는데, 첫 실행은 구조 그림이 0개였고(`images_embedded: 0`), 두 번째 실행은 7개를 넣었다. 글자 수도 첫 실행이 11,378자로 짧은 편이고 두 번째가 25,354자다. 같은 스킬 파일과 같은 LLM을 썼는데 결과가 갈린 이유는 하네스가 LLM을 부르는 방식이나 중간 점검 지점이 달랐기 때문으로 보인다. 실제로 pi의 첫 실행은 "figures_expected 7, figures_mentioned_as_path_only 0"으로, 그림을 파일 경로로만 적고 본문에 넣지 않았다. 두 번째 실행은 `images_rule_met: true`고 `images_embedded: 7`이다. 하네스가 그림 삽입을 한 번은 놓치고 한 번은 지킨 셈이다.
- feynman은 실행 1회에 보고서는 만들었지만, 구조 그림을 넣지 않았다(`images_embedded: 0`). SKILL.md가 정한 8절 구성을 따르지 않고 12절로 제 나름의 짜임을 만들었다(`experiment/harness_compare/harness_comparison.json`, `per_harness.feynman.note`). 그래서 SKILL.md가 요구한 절 구성과 다르다.

비교에 넣지 못한 하네스가 있는지 본다. 이 파일에는 opencode, pi, feynman이 들어 있고, 그 외의 하네스는 없다. 따라서 "넣지 못한 하네스"는 없다. 다만 feynman은 실행 1회뿐이고 그 1회가 끝났으며, pi는 두 번 다 보고서가 나왔으므로, "돌렸으나 끝까지 가지 못한 경우"와 "도구가 스스로 멈춘 경우"를 구분할 필요는 여기서 없다. 바깥에서 끊긴 것을 도구의 성질로 적지 않는다. feynman의 `elapsed_seconds`가 `null`인 것은 따로 돌렸다가 메모리가 모자라 한 번 끊긴 뒤 다시 돌렸기 때문이다(`experiment/harness_compare/harness_comparison.json`, `results[4].note`). 이것은 feynman 자체의 성질이라기보다 실행 환경 문제다.

### 재현 방법

이 보고서를 재현하려면 두 환경이 필요하다. 하나는 경로 탐색용 환경이고, 다른 하나는 분석용 환경이다. 둘을 나눠 쓰는 이유는 저장소 루트의 `README.md`에 적혀 있다. 요약해서 옮긴다.

경로 탐색 환경: AiZynthFinder를 돌린다. `aizynthfinder`를 불러올 수 있어야 하고, `onnxruntime` 등 필요한 모듈이 설치되어 있어야 한다. 환경 설치는 `README.md`의 안내를 따른다. 이 실행에서는 s1_route가 "No module named 'onnxruntime'" 오류로 실패한 기록이 있다. manifest에 적힌 실패 사유는 그대로 적는다: "aizynthfinder를 불러올 수 없다. README.md의 환경 설치를 먼저 끝낸다. 원본 오류: No module named 'onnxruntime'"(`experiment/vortioxetine/manifest.json`, `steps[s1_route]`).

분석 환경: 나머지 단계를 돌린다. 구체적으로 아래 순서로 실행한다(`SKILL.md`, "실행" 절).

```
python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py <표적키>
python skill/synthesis-report/scripts/s3_yield.py <표적키>
python skill/synthesis-report/scripts/s4_depict.py <표적키>
python skill/synthesis-report/scripts/s5_mopac.py <표적키>
python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion
```

` s6_episuite.py`는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다. 방법은 `README.md`에 있다. `s8_harness.py`는 하네스 비교용이고, 보고서를 쓰는 중에는 부르지 않는다(`SKILL.md`, "실행" 절).

환경 두 개를 쓰는 이유도 `README.md`에 적혀 있다. 경로 탐색은 무거운 모델과 검색을 쓰므로 탐색용 환경에서, 조건 예측·수율·MOPAC·SynthEx 등은 분석용 환경에서 돌린다.

이 보고서 자체를 재현하는 절차는 다음과 같다. `SKILL.md`의 "쓰는 순서" 절을 따른다.

1. 먼저 저장소 루트의 `report/report.md`를 만든다. 폴더가 없으면 만든다. 아래 여덟 개 제목을 적고 본문은 비워 둔다.
2. `experiment/summary.json`을 읽는다. 여섯 모델의 결과가 한곳에 모여 있다.
3. 제목 하나를 고르고, 그 절의 본문을 써서 파일에 채운다. 한 절을 끝내고 다음 절로 간다.
4. 여덟 절을 모두 채운 뒤, 파일을 다시 읽어 빈 절이 없는지, 그림이 다 들어갔는지 확인한다. 보고서는 파일 하나다. 표적마다 따로 만들지 않는다. 두 표적을 한 파일 안에서 절마다 나눠 적는다.
5. 마지막으로 파일 경로와 쪽수와 핵심 수치를 확인했다고 한 줄로 적는다.

근거 파일은 `SKILL.md`의 3절에 표로 정리되어 있다. 보고서에 쓰는 수치는 아래 파일에서만 가져온다. 파일에 없는 수치는 쓰지 않는다.

| 내용 | 파일 |
|---|---|
| 합성경로(선택된 경로) | `experiment/<표적키>/route_reactions.json` |
| SynthEx 전략·중단 지점 | `experiment/<표적키>/synthex_summary.json` |
| 후보 경로 전체 | `experiment/<표적키>/route_alternatives.json` |
| 경로 탐색 원본 | `experiment/<표적키>/aizynth_routes.json`, `aizynth_stats.json` |
| 반응조건 | `experiment/<표적키>/conditions.json`, 원본 `askcos_raw.json`, `parrot/` |
| 산출율 | `experiment/<표적키>/yield_results.json` |
| 수율 모델 검증 | `experiment/yield_validation/yield_validation.json` |
| MOPAC | `experiment/<표적키>/mopac_results.json`, 원본 `mopac/*.out` |
| MOPAC 설치 검증 | `experiment/mopac_validation/mopac_validation.json` |
| 물성(EPI Suite) | `experiment/<표적키>/episuite.json` |
| 그림과 캡션 | `experiment/<표적키>/figures/captions.json` |
| 하네스 비교 | `experiment/harness_compare/` |

### 합성 실험에 대한 결론

#### 보르티옥세틴

보르티옥세틴의 제안된 합성 경로는 2단계다. 1단계는 두 벤젠 고리를 잇는 C–S 싸이오에터 결합을 만들고, 2단계는 벤젠과 피페라진을 잇는 C–N 결합(Buchwald-Hartwig)을 만든다(`experiment/vortioxetine/route_reactions.json`, `steps`). 두 단계 모두 AiZynthFinder가 찾은 경로다.

각 단계에 붙은 조건은 위와 같다. 1단계는 ASKCOS v2가 제시한 1순위 조건(톨루엔, 팔라듐, 소듐 tert-뷰톡사이드, 포스핀 계열 리간드, 30.7 °C)을 기준으로 적었고, Parrot은 구리/DMF/수산화칼륨 계열을 제시했다. 두 모델이 갈리는 단계다. 2단계도 ASKCOS v2 1순위 조건(톨루엔, 팔라듐, 포스핀 계열 리간드, 53.9 °C)을 기준으로 적었고, Parrot은 물 외에는 사실상 성분이 거의 없는 조건을 1순위로 냈다. 2단계에서도 두 모델이 갈린다.

수율에 대해 말할 수 있는 것과 없는 것을 가른다. 1단계는 적용 범위 밖이므로 수율을 모른다. 학습 반응군이 아니고, N–H 아민도 없고, 아릴-N 결합도 새로 생기지 않기 때문이다. 2단계는 적용 범위 안이지만, 학습 집합의 아민(4-메틸아닐린)과 종류가 다른 피페라진을 쓰므로 외삽이다. 그래서 60.58%(Yield-BERT), 76.05%(DRFP)라는 숫자가 있지만, 그 숫자를 얼마나 믿을 수 있는지는 약하다. 조건 민감도를 보면 예측 조건과 학습 기본 조건 사이에서 Yield-BERT는 31.69%p, DRFP는 49.04%p 움직였다. 이 수치는 반응의 성질이라기보다 넣어 준 조건 성분의 함수일 가능성이 크다. 또 Yield-BERT는 체크포인트 기록(R² 0.9485)보다 재구현(R² 0.8606)이 낮다. DRFP는 같은 구간에서 R² 0.9852로 원 논문 수준을 재현했다. 그래서 수율 예측은 DRFP 쪽을 더 믿고, Yield-BERT는 함께 적되 단독 근거로 삼지 않는다.

실제로 실험한다면 걸릴 지점은 EPI Suite와 MOPAC 값에서 나온다. 1단계 생성물은 반응 온도 30.7 °C에서 녹는점이 116.5 °C(추정)로, 반응 온도보다 85.8 °C 높다. 반응 중에 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다. 2단계에서는 반응물 피페라진이 반응 온도 53.9 °C에서 고체로, 녹는점이 106.0 °C(실측)다. 녹는점이 반응 온도보다 52.1 °C 높아, 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다. 2단계 생성물(보르티옥세틴)도 반응 온도에서 고체로, 녹는점이 174.64 °C(추정)라 반응 온도보다 120.7 °C 높다. 석출 가능성이 있다. 따라서 1단계에서는 생성물 석출을, 2단계에서는 피페라진의 용해와 생성물 석출을 신경 써야 한다. 끓는점 쪽으로는 걸릴 것이 없다. 증기압도 모두 낮고, 끓는점 여유도 넉넉하다. 다만 피페라진의 증기압은 2.1 mmHg로 0은 아니므로 장시간 가열 시 손실을 완전히 배제하지는 못한다.

이 경로를 실험실에서 시도할 만한가. 그렇다, 시도 자체는 할 수 있다. 이유는 이렇다. 경로가 2단계로 짧고, 1단계의 C–S 결합과 2단계의 Buchwald-Hartwig C–N 커플링은 모두 문헌에 잘 알려진 반응 유형이다. 출발물질도 ZINC 목록에서 확보 가능으로 표시된 것들이다. 다만 조건이 확실하지는 않다. ASKCOS와 Parrot이 서로 다른 조건을 말했고, 수율 예측도 외삽이라 숫자가 불안정하다. 또 1단계는 수율 모델 적용 밖이라 "얼마나 잘 될지"에 대한 모델 숫자가 없다. 실제 실험을 진행하려면 1단계 조건을 문헌이나 소규모 스크리닝으로 확정해야 하고, 생성물 석출과 피페라진 용해 문제를 실험 설계 단계에서 다뤄야 한다. 무엇을 더 알아야 판단하는가 하면, 1단계의 타당한 조건 조합과 실제 수율, 그리고 피페라진 염기 형태의 반응성에 대한 정보가 더 필요하다.

#### 셀레콕시브

셀레콕시브의 제안된 합성 경로는 1단계다. 1,3-다이케톤과 아릴하이드라진이 축합해 피라졸 고리를 만드는 고리화 반응이다(`experiment/celecoxib/route_reactions.json`, `steps`). 핵심 결합은 아릴 할라이드+아민 C–N 커플링이 아니라 피라졸 고리화다.

조건은 ASKCOS v2 1순위 기준(에탄올, 26.7 °C)을 중심으로 적었다. Parrot도 에탄올과 염화수소를 제시했다. 두 모델이 용매에서는 겹치지만, ASKCOS 조건 중에는 염화수소를 시약으로 넣은 것과 넣지 않은 것이 섞여 있다.

수율에 대해 말할 수 있는 것은 "모른다"뿐이다. 이 반응은 두 수율 모델의 학습 반응군(아릴 할라이드 + 아민 C–N 커플링)이 아니다. 반응물에 아릴 할라이드가 없고, 아릴-N 결합이 새로 생기지도 않았다. 그래서 `applicable_as_yield_prediction=false`다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다. 따라서 셀레콕시브의 단계 수율은 근거 파일의 숫자로 말할 수 없다.

실제로 실험한다면 걸릴 지점은 EPI Suite 값에서 나온다. 반응물 둘 다 실온(26.7 °C)보다 녹는점이 높다. 4-하이드라지노벤젠설폰아마이드는 녹는점이 131.93 °C(추정)로 반응 온도보다 105.2 °C 높고, 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온은 녹는점이 56.47 °C(추정)로 반응 온도보다 29.8 °C 높다. 둘 다 고체이므로 용매에 녹이거나 잘게 흩어 넣어야 하고, 잘 녹지 않으면 온도를 올려야 한다. 생성물 셀레콕시브도 반응 온도에서 고체(실측 녹는점 158.0 °C)로, 반응 온도보다 131.3 °C 높아 석출될 수 있다. 끓는점 쪽으로는 걸릴 것이 없다. 세 물질 모두 증기압이 낮고 끓는점 여유가 크다. 다만 셀레콕시브의 녹는점은 실측 158.0 °C와 추정 212.62 °C가 54.6 °C 차이 나므로, 추정만 보고 판단했다면 석출 시점을 다르게 느꼈을 것이다. 지금은 실측값을 쓴다.

이 경로를 실험실에서 시도할 만한가. 그렇다, 시도 자체는 할 수 있다. 셀레콕시브의 공개 합성 경로는 이미 잘 알려져 있고, 이 보고서에서 AiZynthFinder가 찾은 1단계 경로도 그 핵심이다. 다만 조건은 모델 예측만으로 확정하기 어렵다. ASKCOS와 Parrot이 내놓은 조건이 서로 다르고, 특히 산·염기 조건이 결과에 크게 작용할 수 있는 고리화 반응이므로 조건에서 갈리는 부분을 무시하기 어렵다. 수율 모델도 적용되지 않아, "얼마나 잘 될지"를 모델 숫자로는 말할 수 없다. 무엇을 더 알아야 판단하는가 하면, 이 고리화 반응의 문헌 조건과 실제 수율, 그리고 위치선택성(1,5-대 1,3-위치이성체) 문제에 대한 정보가 더 필요하다. 셀레콕시브의 고리는 벤젠 2개와 피라졸 1개이고, 한쪽 벤젠에 설폰아마이드가, 다른 쪽에 메틸이 붙어 있다(`targets.json`, `rings`). 핵심 고리화에서 위치선택성이 생길 수 있다는 점도 실제로 보고된 한계다(`targets.json`, `why_selected`).

#### 두 표적의 대비

같은 도구 모음으로 두 표적을 같은 절차로 돌렸을 때, 보르티옥세틴은 경로·조건·수율 세 가지 모두를 모델 출력으로 채울 수 있었고, 셀레콕시브는 경로는 찾았지만 수율 모델은 적용 범위 밖이었다. 차이는 반응의 종류가 모델의 학습 반응군과 맞는지에서 온다. 보르티옥세틴의 2단계는 Buchwald-Hartwig C–N 커플링이라 Yield-BERT와 DRFP의 학습 반응군 안에 들어온다. 셀레콕시브의 1단계는 피라졸 고리화라 그 반응군이 아니다. 그래서 보르티옥세틴에서는 2단계 수율이 숫자로 나왔고(물론 외삽이라 불안정하지만), 셀레콕시브에서는 수율 숫자가 아예 없다.

또 다른 차이는 SynthEx의 결과다. 보르티옥세틴에서는 SynthEx가 전략을 매번 내고, 2회째에 경로 단계까지 넘어갔지만, 나온 경로는 표적에 없는 고리(싸이오펜, 피리딘)를 다루어 화학적으로 성립하지 않았다. 셀레콕시브에서는 SynthEx가 4회 모두 전략 단계에서 멈춰 경로가 하나도 나오지 않았다. 그래서 보르티옥세틴은 "SynthEx가 경로는 냈으나 믿을 수 없는 경로"이고, 셀레콕시브는 "SynthEx가 경로를 내지 못한" 경우다.

구조 그림도 차이가 있다. 보르티옥세틴은 1·2단계 반응식과 경로 개요 그림을 모두 넣었고, 셀레콕시브는 1단계 반응식과 경로 개요 그림을 넣었다. 셀레콕시브는 경로가 1개라 그림이 더 적다. 이것은 결과가 적어서이지, 그림을 넣지 않아서가 아니다. 두 표적 모두 `figures/captions.json`에 있는 그림은 하나도 빠뜨리지 않고 넣었다.

파일 경로와 쪽수와 핵심 수치를 확인했다. 원고는 `report/report.md`, 변환 결과는 `report/report.docx`와 `report/report.pdf`다. 핵심 수치는 보르티옥세틴 2단계 수율 60.58%(Yield-BERT) / 76.05%(DRFP), 셀레콕시브 수율 적용 불가, MOPAC 설치 검증 아세트산 pKa 4.906(기대 4.96, 통과), Yield-BERT 재구현 R² 0.8606 대 체크포인트 기록 0.9485, DRFP R² 0.9852, 보르티옥세틴의 SynthEx 유효 경로 0회, 셀레콕시브의 SynthEx 경로 0회다.
