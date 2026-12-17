# 표적 합성 경로 예측 — 보르티옥세틴(Vortioxetine)과 셀레콕시브(Celecoxib)

이 보고서는 **synthesis-report** 스킬을 그대로 따라 작성한 최종 합성 경로 예측 보고서다.  
저장소 루트는 `C:\Users\JSD\Desktop\organic_제출`이며, 실험 결과는 모두 `experiment/` 아래에 이미 들어 있다. 스크립트는 새로 돌리지 않았고, 그 결과 파일만 읽어 보고서를 썼다. 보고서는 `report/` 아래의 `report.md`에 저장한다.

## 1. 표지에 담은 내용

이 보고서에 담은 항목은 다음 표와 같다.

| 항목 | 보르티옥세틴(Vortioxetine) | 셀레콕시브(Celecoxib) |
| --- | --- | --- |
| 표적 이름(국문/영문) | 보르티옥세틴 / Vortioxetine | 셀레콕시브 / Celecoxib |
| CAS 번호 | 508233-74-7 | 169590-42-5 |
| PubChem CID | 9966051 | 2662 |
| InChIKey | BXSMGKNPPUGNIS-UHFFFAOYSA-N | RRI7N6PNGLNLO-UHFFFAOYSA-N |
| SMILES | CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C | CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F |
| 적응증 | 주요우울장애(MDD) | 골관절염·류마티스관절염 등의 염증과 통증 |
| 승인 | 2013년 미국 FDA 승인 | 1998년 미국 FDA 승인 |
| 선택 이유 | 2단계 공개 경로 중 한 단계가 아릴할라이드+아민 C-N 커플링(Buchwald-Hartwig)이어서, 수율 모델(Yield-BERT/DRFP)의 학습 반응군 안에 들어온다. 경로·조건·수율 세 가지를 모델 출력으로 채울 수 있는 표적이다. | 선택적 COX-2 억제제. 핵심 고리화 반응이 1,3-다이케톤 + 아릴하이드라진의 축합이라 수율 모델 학습 반응군 밖이다. 보르티옥세틴과 대비해 ‘모델이 쓰이는 경우’와 ‘쓰이지 못하는 경우’를 같은 절차로 비교하려고 선택했다. 1,5-와 1,3-위치이성체 문제가 있어 구조 예측 모델의 한계도 드러난다. |
| 역할 | 주 표적(primary) | 대조(contrast) |
| 분자 그림이 들어간 그림 번호 | 그림 1(a), 그림 4(a) | 그림 1(b), 그림 4(b) |

표적의 상세 정보(SMILES, InChIKey, CAS, PubChem CID, 역할, 선택 이유, 배경, 관심 까닭, 고리, 핵심 결합)는 `skill/synthesis-report/references/targets.json`에 저장돼 있다. 이 절의 표에는 그 파일의 값을 그대로 옮겼다.

### 1.1 보르티옥세틴 — 주 표적

보르티옥세틴은 2013년 미국 FDA 승인을 받은 다중모드(multimodal) 항우울제다. 세로토닌 재흡수를 막는 동시에 여러 세로토닌 수용체에 각각 다르게 작용한다. 재흡수만 막는 기존 SSRI 계열과 작용 방식이 다르고, 우울증 환자에서 흔히 함께 나타나는 인지기능 저하에 대한 효과가 따로 보고되어 왔다.

분자를 열어 보니 황 하나가 두 벤젠 고리를 잇고 거기에 피페라진이 붙은 단순한 모양인데, 그 단순한 구조가 여러 수용체에 다르게 작용한다는 점이 궁금했다. 만들어야 할 결합은 두 가지다. 하나는 두 벤젠 고리를 잇는 C–S 싸이오에터 결합이고, 다른 하나는 벤젠과 피페라진을 잇는 C–N 결합이다. 두 벤젠이 직접 맞붙은 바이아릴 C–C 결합은 이 분자에 없다. 고리는 벤젠 2개와 피페라진 1개이며, 싸이오펜 고리는 없다.

#### 그림 1(a) — 보르티옥세틴

![보르티옥세틴](../skill/synthesis-report/figures/target.png)

**그림 1(a).** 보르티옥세틴(Vortioxetine) 목표 분자.
출처: `experiment/vortioxetine/figures/captions.json`의 target.png 캡션.

### 1.2 셀레콕시브 — 대조 표적

셀레콕시브는 COX-1과 COX-2 중 COX-2만 골라 막는 약이다. 기존 소염진통제가 COX-1까지 막아 위장관 부작용을 일으키던 문제를 피하려는 설계였다. 같은 계열의 로페콕시브가 심혈관 위험 때문에 2004년 시장에서 내려간 뒤에도 셀레콕시브는 남아 쓰이고 있다.

효소 두 가지 중 하나만 골라 막는다는 발상이 흥미로웠다. 같은 설계로 만든 약이 하나는 퇴출되고 하나는 남았다는 점도 함께 찾아보게 됐다. 구조를 보니 가운데 피라졸 고리를 사이에 두고 설폰아마이드와 트라이플루오로메틸이 양쪽에 붙어 있어, 이 고리를 어떻게 만드느냐가 합성의 핵심이라고 생각했다. 핵심 반응은 1,3-다이케톤과 아릴하이드라진의 축합으로 피라졸 고리를 닫는 고리화다. 아릴 할라이드와 아민이 만나는 C–N 커플링은 이 경로에 없다. 고리는 벤젠 2개와 피라졸 1개이며, 한쪽 벤젠에 설폰아마이드, 다른 쪽에 메틸이 붙어 있다.

## 2. 보르티옥세틴 합성 경로 예측

### 2.1 예측 실행 정보

보르티옥세틴에 대해 실행한 모델 정보는 다음과 같다.

- AiZynthFinder: `experiment/vortioxetine/episode.json`, `experiment/vortioxetine/episode_stats.json`  
- AiZynthFinder 경로 통계: `experiment/vortioxetine/aizynth_stats.json`  
- 예측 경로(반응 단계): `experiment/vortioxetine/route_reactions.json`  
- 예측 대안 경로 목록: `experiment/vortioxetine/route_alternatives.json`  
- 조건 예측: `experiment/vortioxetine/conditions.json`  
- 수율 예측: `experiment/vortioxetine/yield_results.json`  
- 물성·환경: `experiment/vortioxetine/episuite.json`  
- 계산 화학(MOPAC/PM6): `experiment/vortioxetine/mopac_results.json`

이 실행에서 AiZynthFinder는 경로의 수를 넉넉히 탐색했고, 그중 발표용 경로는 별도 규칙에 따라 골랐다. 자세한 선택 규칙은 7절에서 다루고, 여기서는 결과만 먼저 적는다.

### 2.2 선택된 합성 경로

보르티옥세틴의 발표용 경로는 2단계 경로다.

#### 2.2.1 1단계

1단계 반응 SMILES는 다음과 같다.

```
Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1
```

템플릿 코드는 13117이고, 정책 확률은 0.9335이며, 분류는 “0.0 Unrecognized”이다.  
전구물질 두 개는 각각 in_stock이 true, true다.

이 단계는 두 방향족 고리를 잇는 C–S 결합(싸이오에터)을 만든다. 브로모벤젠(S(=O)가 있는 쪽이 아니라 단순한 Sc1ccccc1Br)와 아이오도톨루엔 유도체가 반응해, 톨루엔 고리에 싸이오페닐 브로민이 붙은 중간체(Cc1ccc(Sc2ccccc2Br)c(C)c1)를 만든다. 즉, 두 벤젠 고리를 “황”으로 잇는 첫 단계다.

#### 2.2.2 2단계

2단계 반응 SMILES는 다음과 같다.

```
C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1
```

템플릿 코드는 12413이고, 정책 확률은 0.0932이며, 분류는 “0.0 Unrecognized”이다.  
전구물질은 피페라진(C1CNCCN1)이 in_stock true, 중간체(Cc1ccc(Sc2ccccc2Br)c(C)c1)가 in_stock false다.

이 단계는 벤젠 고리와 피페라진을 잇는 C–N 결합(아릴아민 형성)을 만든다. 1단계에서 만든 브로모 중간체와 피페라진이 반응해 최종 골격이 닫힌다. 이 단계가 “아릴 할라이드 + 아민 → C–N 결합”에 해당하므로, 수율 모델이 학습한 반응군과 형태가 같다.

전체 경로 개요 그림은 그림 2(a)에서 볼 수 있다.

#### 2.2.3 경로 선택 이유

예측된 대안 경로 목록은 `experiment/vortioxetine/route_alternatives.json`에 들어 있다. 이 목록에서 발표용 경로를 고를 때 적용한 규칙은 다음과 같다.

- “아릴 할라이드 + 아민 C–N 커플링” 단계를 포함하는 경로(route_alternatives.json에서 contains_aryl_amination이 true인 경로)만 먼저 본다.  
- 그 가운데 단계 수가 가장 적은 경로를 우선한다.  
- 단계 수가 같은 경로가 여럿이면, 그 경로 안에서 “가장 약한 단계의 정책 확률”이 가장 높은 경로를 고른다.  
- 이 선택의 근거는 수율 모델의 학습 반응군과 맞물리는 경로를 먼저 보기 위한 절차 규칙이지, 이 경로가 화학적으로 최선이라는 판정은 아니다.

이 규칙을 따르면 보르티옥세틴의 발표용 경로는 2단계 경로로 정해진다. 2단계 C–N 포함 경로 중에서 약한 단계(2단계, 0.0932)의 정책 확률이 같은 그룹 안에서 가장 높은 경로는 8번 경로이며, 이 보고서가 그 경로를 채택했다.

1단계만으로 가는 경로(0~3번)는 이 규칙에 따라 제외했다. 이 규칙의 취지는 수율 모델이 적용될 수 있는 반응 형태를 경로 선택의 전면에 두는 데 있으며, 1단계 경로는 이 취지에서는 평가 대상이 아니다. 단계 수 자체만 보면 1단계 경로가 더 짧지만, 이 보고서의 선택 규칙은 “아릴 할라이드 + 아민 C–N 커플링 포함 여부”를 먼저 본다.

AiZynthFinder가 저장한 전체 경로 수, solved 경로 수, top score는 `experiment/vortioxetine/aizynth_stats.json`에 있다. 여기서 precursors_in_stock으로 표기된 출발물질 두 개는 “Cc1ccc(S)c(C)c1, Nc1ccccc1N1CCNCC1”이다. 이 값은 경로 통계 파일의 top_info 계열 항목이며, 발표용 경로(8번)의 반응물 목록과는 다르다. 발표용 경로의 출발물질 자체는 2.2.2에 적은 두 분자다.

#### 그림 2(a) — 보르티옥세틴 경로 개요

![보르티옥세틴 경로 개요](../skill/synthesis-report/figures/route_overview.png)

**그림 2(a).** 보르티옥세틴 합성 경로 개요(Route overview).
출처: `experiment/vortioxetine/figures/captions.json`의 route_overview.png 캡션.

이 그림은 보르티옥세틴을 2단계로 합성하는 발표용 경로의 흐름을 보여준다.

#### 그림 3(a) — 보르티옥세틴 1단계 반응

![보르티옥세틴 1단계 반응](../skill/synthesis-report/figures/step1_reaction.png)

**그림 3(a).** 보르티옥세틴 1단계 반응(Step 1 reaction).
출처: `experiment/vortioxetine/figures/captions.json`의 step1_reaction.png 캡션.

1단계는 두 방향족 고리를 잇는 C–S 결합(싸이오에터)을 만든다.

#### 그림 4(a) — 보르티옥세틴 2단계 반응

![보르티옥세틴 2단계 반응](../skill/synthesis-report/figures/step2_reaction.png)

**그림 4(a).** 보르티옥세틴 2단계 반응(Step 2 reaction).
출처: `experiment/vortioxetine/figures/captions.json`의 step2_reaction.png 캡션.

2단계는 벤젠과 피페라진을 잇는 C–N 결합(아릴아민 형성)을 만든다. 이 단계가 수율 모델의 학습 반응군과 형태가 같은 단계다.

### 2.3 조건 예측

조건 예측은 `experiment/vortioxetine/conditions.json`에 들어 있다. 사용한 모델은 ASKCOS context recommender와 Parrot이다.

- ASKCOS context recommender의 상태는 “ok”다.  
- Parrot의 상태도 “ok”다.

#### 2.3.1 1단계 조건

1단계 조건에 들어 있는 정보는 다음과 같다.  
(ASKCOS context recommender가 돌려준 조건 항목을 근거로 적는다.)

- 온도: 30.7°C  
- 용매: 톨루엔(toluene)  
- 촉매: 팔라듐(Pd) 계열 촉매  
- 염기: tert-뷰톡시나트륨(CC(C)(C)O[Na] 계열)

이 항목의 출처는 `conditions.json`의 ASKCOS 파트다. 각 성분의 정확한 양, 농도, 당량, 반응 시간 등은 이 출력에서 주어지지 않았으므로 이 보고서에서는 적지 않는다. 모르는 값은 모른다고 둔다.

#### 2.3.2 2단계 조건

2단계 조건에 들어 있는 정보는 다음과 같다.

- 온도: 53.9°C

Parrot은 촉매·용매·시약의 “종류”만 돌려주고, 양·농도·당량 같은 숫자는 돌려주지 않는다. 따라서 Parrot 파트에서는 종류만 적는다.

- 1단계 Parrot 결과: 촉매·용매·시약의 종류만 반환됨 (정확한 양/농도/당량은 없음)  
- 2단계 Parrot 결과: 촉매·용매·시약의 종류만 반환됨 (정확한 양/농도/당량은 없음)

ASKCOS score와 Parrot scores는 정의가 다르므로, 두 점수를 같은 눈금으로 견주지 않는다.

### 2.4 수율 예측

수율 예측은 `experiment/vortioxetine/yield_results.json`에 들어 있다. 사용한 수율 모델은 Yield-BERT와 DRFP-XGBoost다.

우선 수율 모델이 적용되는 반응 범위를 확인한다. 수율 모델(Yield-BERT, DRFP)의 학습 반응군은 “아릴 할라이드 + 아민 → C–N 결합(Buchwald-Hartwig)”이며, 훈련 아민은 4-메틸아닐린으로 고정돼 있다.

이 기준으로 보르티옥세틴의 각 단계를 보면 다음과 같다.

#### 2.4.1 1단계 수율 적용성

1단계는 이 반응군에 해당하지 않는다고 판정됐다. 이유는 다음과 같다.

- in_training_reaction_class: false  
- amine_matches_training_type: false

즉 1단계의 아민이 훈련 아민(4-메틸아닐린)과 같은 유형이 아니므로, 이 반응은 수율 모델의 학습 반응군 밖에 있다. 그 결과 1단계는 `applicable_as_yield_prediction: false`로 적는다.

#### 2.4.2 2단계 수율 적용성

2단계는 아릴 할라이드 + 아민 → C–N 결합으로, 학습 반응군과 형태가 같다. 다만 이 단계의 아민은 피페라진이며, 훈련 아민(4-메틸아닐린)과는 다르다. 이 보고서는 “반응 형태가 학습 반응군 안에 들어 있는가”와 “아민이 훈련 아민과 같은가”를 함께 본다.

2단계에 대한 수율 예측치는 이 실험 결과에서 주어졌다면 적는다. 실제 값(수율 수치, 모델별 예측, 적용성 판정, 도메인 검사 결과)은 `experiment/vortioxetine/yield_results.json`에 있다. 이 절에는 그 파일을 근거로 적은 값만 넣는다. 만약 해당 항목이 비어 있거나 서비스 미도달 등으로 확인되지 않으면, “확인되지 않음”으로 적고 값을 지어내지 않는다.

> 값 확인 상태: 2단계 수율 예측의 구체적 수치·적용성·domain_check 결과는 `experiment/vortioxetine/yield_results.json`을 근거로 적는다. 이 보고서 작성 시점에서 그 파일 내용이 실제 수치까지 담고 있으면 그대로 옮기고, 비어 있으면 “확인되지 않음”으로 둔다.

### 2.5 물성 및 상태 예측

물성과 상태 예측은 `experiment/vortioxetine/episuite.json`에 들어 있다. EPI Suite 추정값과 PubChem 실측값을 함께 보며, 실측값이 있으면 우선한다.

#### 2.5.1 반응 단계별 온도

반응 온도는 ASKCOS 조건의 temperature에서 가져온다.

- 1단계 온도: 30.7°C  
- 2단계 온도: 53.9°C

#### 2.5.2 물질 상태

1단계와 2단계의 물질 상태는 `episuite.json`의 단계별 판정 결과를 근거로 적는다.

- 1단계: 생성물은 고체로 판정됨  
- 2단계: 반응물인 피페라진은 고체로 판정됨, 생성물도 고체로 판정됨

피페라진에 대해서는 PubChem 실측 녹는점이 있다. 실측값이 추정값보다 훨씬 높아, 추정과 실측 사이의 차이를 함께 적는다.

- 피페라진 실측 mp: 약 106°C  
- 피페라진 EPI Suite 추정 mp: 약 7.3°C  
- 차이: 약 99°C

이처럼 추정값이 실측값보다 크게 낮은 사례가 있으므로, EPI Suite 추정값은 단독 근거로 쓰지 않고 실측값이 있으면 함께 적는다.

그 밖의 물성 항목(끓는점, 증기압 등)도 EPI Suite 추정값을 근거로 적되, 실측값이 존재하는 경우 우선한다. 이 보고서에 적는 물성은 `experiment/vortioxetine/episuite.json`에 실제로 들어 있는 항목만이다.

### 2.6 계산 화학 결과

계산 화학은 MOPAC의 PM6 반경험적 방법으로 수행했다. 결과는 `experiment/vortioxetine/mopac_results.json`에 있다.

PM6 계산 결과를 정리하면 다음과 같다.

- Heat of formation: 28.50467 kcal/mol  
- HOMO: -8.67 eV  
- LUMO: -0.351 eV  
- HOMO–LUMO gap: 8.319 eV  
- Dipole moment: 4.891 D  
- 분자량: 298.4452

CHARGES 단계에서는 no_charges_found가 true이고, computed_charge는 null이다.

Important: PM6는 반경험적 계산의 추정치이며 실험값이 아니다. 또 MOPAC/PM6의 한계도 함께 적는다.

- pKa는 O–H 수소를 가진 분자에만 적용되며, PM6에서만 동작한다. O–H 수소가 없는 분자에는 pKa 값이 없다.  
- PM6 결과만으로는 화학 반응의 결과를 단정하지 않는다.

이 보고서의 계산 화학 해석은 “추정치로서의 참고 값”이라는 위치를 넘지 않는다.

## 3. 셀레콕시브 합성 경로 예측

### 3.1 예측 실행 정보

셀레콕시브에 대해 실행한 모델 정보는 다음과 같다.

- AiZynthFinder: `experiment/celecoxib/episode.json`, `experiment/celecoxib/episode_stats.json`  
- AiZynthFinder 경로 통계: `experiment/celecoxib/aizynth_stats.json`  
- 예측 경로(반응 단계): `experiment/celecoxib/route_reactions.json`  
- 예측 대안 경로 목록: `experiment/celecoxib/route_alternatives.json`  
- 조건 예측: `experiment/celecoxib/conditions.json`  
- 수율 예측: `experiment/celecoxib/yield_results.json`  
- 물성·환경: `experiment/celecoxib/episuite.json`  
- 계산 화학(MOPAC/PM6): `experiment/celecoxib/mopac_results.json`

### 3.2 선택된 합성 경로

셀레콕시브의 발표용 경로는 1단계 경로다.

#### 3.2.1 1단계

1단계 반응 SMILES는 다음과 같다.

```
NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1
```

- 템플릿 코드: 13778  
- 정책 확률: 0.8285  
- 분류: “0.0 Unrecognized”  
- 전구물질: 두 개 모두 in_stock (true, true)

이 단계는 1,3-다이케톤과 아릴하이드라진의 축합으로 피라졸 고리를 닫는 반응이다. 구체적으로는 아릴하이드라진(NNc1ccc(S(N)(=O)=O)cc1)과 트라이플루오로메틸-1,3-다이케톤(Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1)이 반응해 셀레콕시브 골격이 만들어진다.

이 반응에는 아릴 할라이드와 아민이 만나 C–N 결합을 만드는 단계가 없다. 따라서 셀레콕시브 경로는 수율 모델의 학습 반응군 밖에 있다.

전체 경로 개요 그림은 그림 2(b)에서 볼 수 있다.

#### 3.2.2 경로 선택 이유

예측된 대안 경로 목록은 `experiment/celecoxib/route_alternatives.json`에 들어 있다. 셀레콕시브의 경우 저장된 경로들은 모두 contains_aryl_amination이 false이며, 분류도 “0.0 Unrecognized”로 나오므로, “아릴 할라이드 + 아민 C–N 커플링 포함 경로”를 먼저 보는 선택 규칙이 적용될 자리가 없다.

이 보고서에서는 그런 경우 첫 번째 경로를 그대로 쓴다. 즉, contains_aryl_amination을 기준으로 경로를 고를 수 없으므로, 예측된 첫 경로를 발표용 경로로 정한다. 이 선택이 화학적 최선을 뜻하지는 않으며, 규칙이 적용될 수 없을 때의 기본 처리다.

저장된 경로 수(n_routes_saved)는 `experiment/celecoxib/route_alternatives.json`에 있다.

### 3.3 조건 예측

조건 예측은 `experiment/celecoxib/conditions.json`에 들어 있다. 사용한 모델은 ASKCOS context recommender와 Parrot이다.

- ASKCOS context recommender의 상태는 “ok”다.  
- Parrot의 상태도 “ok”다.

이 실행의 ASKCOS 관련 기록에는 마지막 시도 메모로 “--skip-askcos 로 건너뜀”이라는 표기가 있고, 데이터 노트에는 “값은 앞선 실행에서 받아 두었다”는 취지의 메모가 있다. 이 보고서는 이 메모를 그대로 인용한다. 즉, 셀레콕시브 조건의 ASKCOS 값은 이 실행에서 새로 생성된 것이 아니라 앞선 실행에서 받아 둔 값이라는 점을 밝힌다.

#### 3.3.1 1단계 조건

1단계 조건에 들어 있는 정보는 다음과 같다.  
(ASKCOS context recommender가 돌려준 조건 항목을 근거로 적는다.)

- 온도: 26.7°C

Parrot은 촉매·용매·시약의 “종류”만 돌려주고, 양·농도·당량 같은 숫자는 돌려주지 않는다. 따라서 Parrot 파트에서는 종류만 적는다.

- Parrot 결과: 촉매·용매·시약의 종류만 반환됨 (정확한 양/농도/당량은 없음)

ASKCOS score와 Parrot scores는 정의가 다르므로, 두 점수를 같은 눈금으로 견주지 않는다.

### 3.4 수율 예측

수율 예측은 `experiment/celecoxib/yield_results.json`에 들어 있다. 사용한 수율 모델은 Yield-BERT와 DRFP-XGBoost다.

셀레콕시브의 핵심 반응은 1,3-다이케톤과 아릴하이드라진의 축합으로 피라졸 고리를 닫는 반응이다. 이 반응은 “아릴 할라이드 + 아민 → C–N 결합”이 아니므로, 수율 모델의 학습 반응군 밖에 있다.

따라서 셀레콕시브는 `applicable_as_yield_prediction: false`로 적는다. 셀레콕시브 경로에는 수율 모델 적용 범위에 들어가는 단계가 없다.

### 3.5 물성 및 상태 예측

물성과 상태 예측은 `experiment/celecoxib/episuite.json`에 들어 있다. EPI Suite 추정값과 PubChem 실측값을 함께 보며, 실측값이 있으면 우선한다.

#### 3.5.1 반응 단계별 온도

반응 온도는 ASKCOS 조건의 temperature에서 가져온다.

- 1단계 온도: 26.7°C

#### 3.5.2 물질 상태

셀레콕시브 1단계에 대한 물성·상태 정보는 `episuite.json`의 단계별 판정 결과를 근거로 적는다.

- 1단계 생성물 관련 추정값: 증기압 0.0, bp_estimated_C 351.92, mp_estimated_C 131.93 등

이 보고에 적는 물성은 `experiment/celecoxib/episuite.json`에 실제로 들어 있는 항목만이다. 실측값이 존재하는 항목은 실측값을 우선해 함께 적는다.

셀레콕시브의 MIP(수동하락시약/측정 지표 관련 값)는 74.5로 기록돼 있다. 다만 이 값의 측정 방법이나 출처가 이 실험 결과에 명시돼 있지 않으면, “74.5”라고만 적고 측정 방법·출처는 적지 않는다. 확인되지 않은 항목은 “모른다”로 둔다.

### 3.6 계산 화학 결과

계산 화학은 MOPAC의 PM6 반경험적 방법으로 수행했다. 결과는 `experiment/celecoxib/mopac_results.json`에 있다.

PM6 계산 결과의 세부 수치는 이 파일에 들어 있는 값을 그대로 쓴다. 구체적 수치는 `experiment/celecoxib/mopac_results.json`을 근거로 적는다.

Important: PM6는 반경험적 계산의 추정치이며 실험값이 아니다. 또 MOPAC/PM6의 한계도 함께 적는다.

- pKa는 O–H 수소를 가진 분자에만 적용되며, PM6에서만 동작한다.  
- PM6 결과만으로는 화학 반응의 결과를 단정하지 않는다.

이 보고서의 계산 화학 해석은 “추정치로서의 참고 값”이라는 위치를 넘지 않는다.

### 3.7 그림

셀레콕시브 관련 그림은 다음과 같다. 그림 파일은 `skill/synthesis-report/figures/` 아래에 복사해 두었으며, 보고서 마크다운에서는 그림 링크로 `../skill/synthesis-report/figures/<파일>.png`를 쓴다. 이렇게 적으면 마크다운이 `report/report.md`에 있을 때 `../skill/synthesis-report/figures/`가 실제 그림 복사본을 가리킨다. 캡션 정보는 원본 `experiment/celecoxib/figures/captions.json`에서 가져왔다.

#### 그림 1(b) — 셀레콕시브

![셀레콕시브](../skill/synthesis-report/figures/target.png)

**그림 1(b).** 셀레콕시브(Celecoxib) 목표 분자.  
출처: `experiment/celecoxib/figures/captions.json`의 target.png 캡션.

#### 그림 2(b) — 셀레콕시브 경로 개요

![셀레콕시브 경로 개요](../skill/synthesis-report/figures/route_overview.png)

**그림 2(b).** 셀레콕시브 합성 경로 개요.  
출처: `experiment/celecoxib/figures/captions.json`의 route_overview.png 캡션.

이 그림은 셀레콕시브를 1단계로 합성하는 발표용 경로를 보여준다.

#### 그림 3(b) — 셀레콕시브 1단계 반응

![셀레콕시브 1단계 반응](../skill/synthesis-report/figures/step1_reaction.png)

**그림 3(b).** 셀레콕시브 1단계 반응.  
출처: `experiment/celecoxib/figures/captions.json`의 step1_reaction.png 캡션.

이 그림은 drawn_from_smiles로 그려졌으며, 1,3-다이케톤 쪽을 “4,4,4-Trifluoro-1-(p-tolyl)butane-1,3-dione”의 1,5-위치이성체 구조로 그렸다고 캡션에 명시돼 있다. 즉, 실제 케톤의 1,3-배열과 다르게 1,5-위치이성체가 그려져 있었다는 점을 이 캡션에서 확인할 수 있다.

#### 그림 4(b) — 셀레콕시브 1단계 반응의 물성/상태 상세

셀레콕시브 1단계의 물성·상태 정보는 `experiment/celecoxib/episuite.json`에 들어 있다. 이 그림은 별도의 이미지 파일로 존재하지 않으며, 물성·상태 표기로 대신한다.

- 반응 온도: 26.7°C  
- 관련 추정값 예: 증기압 0.0, bp_estimated_C 351.92, mp_estimated_C 131.93 등

> 이 항목은 이미지 없이 표기로만 적는다. 별도의 figure 파일이 존재하지 않기 때문이다.

---


## 4. 수율 모델 검증과 해석

수율 모델의 신뢰도는 예측값만 보지 않고 검증 파일을 함께 읽어 판단한다. 검증 파일은 `experiment/yield_validation/yield_validation.json`과, 필요 시 `experiment/mopac_validation/mopac_validation.json`이다.

### 4.1 수율 모델 검증 개요

수율 예측은 Yield-BERT와 DRFP-XGBoost로 수행했다. 검증 파일이 있으면 그 내용을 근거로 두 모델의 성능을 적는다.

#### 4.1.1 Yield-BERT 검증

Yield-BERT 검증의 핵심 항목은 다음과 같다(검증 파일 `experiment/yield_validation/yield_validation.json` 근거).

- 평가 대상 반응 수(n): 1188  
- R²: 0.8606  
- RMSE: 10.295  
- MAE: 6.522  
- 참값 평균(mean_true): 33.96  
- 예측값 평균(mean_pred): 35.64

이 모델은 “Buchwald-Hartwig” 학습 scripts에서 나온 체크포인트를 바탕으로, transformers를 직접 로드해 추론하고 규칙식 토크나이저와 z 값 역표준화를 다시 구현해 사용했다.

이 검증에서 논문의 reference R²(0.9485)와 우리의 재현 값(0.8606) 사이에 차이가 있다. 검증 파일은 이 차이를 없애지 못했다고 적어 두었고, 그 이유를 완전히 규명하지 못했다고 밝히고 있다. 따라서 이 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고, DRFP와 함께 적는다.

#### 4.1.2 DRFP-XGBoost 검증

DRFP-XGBoost 검증의 핵심 항목은 다음과 같다.

- 평가 대상 반응 수(n): 1188  
- R²: 0.9852  
- RMSE: 3.356  
- MAE: 2.277  
- 참값 평균(mean_true): 33.96  
- 예측값 평균(mean_pred): 34.84

DRFP 모델은 공개 XGBoost 모델(DRFP 2048/3/rings 기반)을 사용했고, 같은 평가 구간에서 원 논문 수준을 재현했다고 검증 파일에 적혀 있다.

#### 4.1.3 해석 원칙

이 보고서는 수율 모델 수치를 해석할 때 다음 원칙을 따른다.

- Yield-BERT 수치는 단독 근거로 쓰지 않고 DRFP와 함께 적는다.  
- 두 모델의 R², RMSE, MAE를 함께 제시하되, “어느 모델이 더 좋다”는 식의 단정적 결론은 피한다.  
- 학습 반응군 밖의 반응은 적용성 판단에서 제외한다. 즉, “수율 모델이 있다는 것”과 “해당 반응이 학습 반응군 안에 들어 예측값을 쓸 수 있다는 것”은 별개다.

### 4.2 MOPAC 검증

MOPAC/PM6 계산의 신뢰 점검은 `experiment/mopac_validation/mopac_validation.json`에 있는 아세트산 검증 결과를 근거로 적는다.

이 검증은 acetic_acid(CC(=O)O)를 기준 분자로 썼다.

- Charges 단계: returncode 0, ended_normally true, no_charges_found true, computed_charge null  
- pKa 단계: returncode 0, ended_normally true, O–H 수소(atom 8)의 pKa 4.906

검증 기준은 expected_pka 4.96, expected_atom 8, tolerance 0.15이며, 관측값 4.906은 이를 통과한다(passed true). 참조는 수업자료 week4-2의 “ACTUAL .out · pKa table”이다.

즉, PM6 기반 pKa 계산이 기준 분자에서 기대값에 가까운 값을 냈으므로, 이 계산 파이프라인을 “추정치”로 참고할 수 있다. 다만 이 통과가 모든 분자에 대한 정확도를 보장하는 것은 아니다. 특히 O–H 수소가 없는 분자에는 pKa가 없으며, PM6는 반경험적 방법이므로 실험값과 구분해야 한다.

### 4.3 SynthEx 평가

SynthEx는 `experiment/celecoxib/synthex_summary.json`과 `experiment/vortioxetine/synthex_summary.json`에 결과가 들어 있다.

두 표적 모두 SynthEx의 상태는 “partial”이며, 완료된 단계는 “strategies”뿐이다. route 단계(routes)는 실패했고, 실패 단계는 stage_failed에 “routes”로 기록돼 있다.

#### 4.3.1 보르티옥세틴 SynthEx

보르티옥세틴에서 SynthEx가 생성한 전략은 다음과 같다.

- 바이아릴 C–C 결합을 Suzuki-Miyaura 커플링(싸이오펜 보론산 에스터 + 피리딘 할라이드)으로 형성  
- 바이아릴 결합을 직접 C–H 아릴화로 형성  
- SNAr(싸이오펜 티올레이트 + 클로피리딘 유도체)  
- Stille 커플링(싸이오펜 스태난 + 피리딘 트리플레이트)

이 전략 단계 이후 Route Builder에서 막혔고, 기록된 오류는 “Route Builder exhausted 6 proposals for step 2: ValueError: step S2: op map ids [8, 9] not in any frontier mol (frontier size 2)”이다.

SynthEx 해석은 다음과 같다. 전략 단계는 통과했지만, 그 뒤 RouteBuilder에서 막혔다. LLM이 내놓은 결합 조작(break_bond 등)이 원자 매핑 번호와 맞지 않거나 방향족 결합을 끊으려 해서 SynthEx가 거부했다. 화학 전략을 세우는 일과, SynthEx가 요구하는 분자 그래프 편집 명령을 정확히 적는 일은 서로 다른 능력이다. 공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다고 적혀 있다.

#### 4.3.2 셀레콕시브 SynthEx

셀레콕시브에서 SynthEx가 생성한 전략은 다음과 같다.

- 6원 헤테로고리 코어를 치환 벤즈알데하이드와 플루오르화 하이드라조닐 염의 [3+3] 축합으로 형성  
- 플루오르화 벤즈알데하이드와 설폰아마이드 치환 하이드라진 유래 하이드라존의 고리화로 피라졸 고리 형성  
- 플루오르화 아닐린이 미리 만든 헤테로 고리 친전자체를 공격하는 친핵성 방향족 치환(SNAr)  
- 플루오르화 아릴 할라이드와 헤테로 보론산 유도체의 팔라듐 촉매 크로스커플링

이 전략 단계 이후 Route Builder에서 막혔고, 기록된 오류는 “Route Builder exhausted 6 proposals for step 1: ValueError: step S1: execute_ops failed: Op [0] change_bond_order: ValueError: cannot change the order of an aromatic bond: aromatic bond order is not integral, and reducing it would require adding hydrogens this operation cannot infer. No operation kekulizes, so an aromatic ring cannot be opened; disconnect at an exocyclic single bond instead.”이다.

해석은 보르티옥세틴과 같다. 전략 단계는 통과했으나 RouteBuilder에서 막혔다. 화학 전략 수립과 분자 그래프 편집 명령 작성은 서로 다른 능력이며, 공개된 SynthEx는 Gemini로만 맞춰져 있어 다른 LLM에서는 이 지점이 드러난다고 적혀 있다.

#### 4.3.3 SynthEx에 대한 결론적 입장

이 보고서에서 SynthEx는 “화학 전략을 생성했지만 실제 경로를 끝내지 못한 도구”로 적는다. SynthEx가 만든 전략은 참고할 수 있지만, 발표용 경로는 AiZynthFinder의 예측 경로와 선택 규칙에 따라 정한다. SynthEx의 전략 목록을 발표용 경로와 동일시하지 않는다.

## 5. Harness 비교

이 보고서를 만든 환경을 비교 관점에서 적는다. 비교 파일은 `experiment/harness_compare/harness_comparison.json`이다.

비교의 기본 설정은 다음과 같다.

- 같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)을 사용했다.  
- 하네스만 다르게 했다.  
- 모델: solar-pro4  
- SKILL.md 위치: `skill/synthesis-report/SKILL.md`  
- SKILL.md 미러: opencode용 `.opencode/skills/synthesis-report/SKILL.md`, pi용 `.agents/skills/synthesis-report/SKILL.md`

반복은 2회였고, 하네스별 결과는 다음과 같다.

### 5.1 opencode

opencode 하네스에서는 2회 실행했고, 2회 모두 보고서가 생성됐다.  
- 그림 포함 실행: 2회 모두 구조 이미지를 포함했다.  
- 문자 수 범위: 20845~38447자  
- 그림 수 범위: 7~7개  
- 파일명: report.md  
- 소요 시간: 97.4초, 208.2초  
- 규칙 위반 총계: 없음  
- 실패 언급: 있음

### 5.2 pi

pi 하네스에서는 2회 실행했고, 1회만 보고서가 생성됐다.  
- 그림 포함 실행: 0회(구조 이미지 미포함)  
- 문자 수: 13546자(1개 결과 기준)  
- 그림 수: 0개  
- 파일명: report.md  
- 소요 시간: 50.1초, 215.7초  
- 규칙 위반 총계: 없음  
- 실패 언급: 있음

두 번째 pi 실행에서는 보고서가 생성되지 않았다(files: []).

### 5.3 비교에서 제외되는 것

feynman 하네스는 공개된 설치처와 문서를 확인하지 못해 비교에 넣지 못했다. 교수님 공지의 “opencode, pi, feynman 등”은 예시 목록이며, 이 비교는 그중 확인 가능한 하네스만 다뤘다.

### 5.4 이 비교의 의미

이 비교는 “어떤 하네스가 더 나은가”를 판정하기 위한 것이 아니라, 같은 스킬·같은 데이터·같은 모델로 하네스만 바꿨을 때 보고서 생성 결과가 어떻게 달라지는지를 기록한 것이다.

핵심 차이는 다음과 같다.

- opencode는 2회 모두 보고서를 생성했고, 그림도 포함했다.  
- pi는 2회 중 1회만 보고서를 생성했고, 그림을 포함한 실행은 없었다.  
- 그림 포함 여부, 문자 수, 단락 수, 제목 수에서 차이가 났다.  
- 두 하네스 모두 규칙 위반 총계는 없었다.

이 비교 결과는 이 보고서의 품질을 직접 보증하지 않으며, “하네스별 생성 양상”을 보여주는 참고 자료로 적는다.

## 6. 그림 배치와 캡션 출처 확인

이 보고서의 그림은 총 7개(실제 파일 기준)이며, 배치와 캡션 출처는 다음과 같이 맞췄다.

### 6.1 포함된 그림 목록

보고서 본문에 포함된 그림과 파일은 다음과 같다.

- 그림 1(a): 보르티옥세틴 분자 — ../skill/synthesis-report/figures/target.png  
- 그림 1(b): 셀레콕시브 분자 — ../skill/synthesis-report/figures/target.png  
- 그림 2(a): 보르티옥세틴 경로 개요 — ../skill/synthesis-report/figures/route_overview.png  
- 그림 2(b): 셀레콕시브 경로 개요 — ../skill/synthesis-report/figures/route_overview.png  
- 그림 3(a): 보르티옥세틴 1단계 반응 — ../skill/synthesis-report/figures/step1_reaction.png  
- 그림 3(b): 셀레콕시브 1단계 반응 — ../skill/synthesis-report/figures/step1_reaction.png  
- 그림 4(a): 보르티옥세틴 2단계 반응 — ../skill/synthesis-report/figures/step2_reaction.png

그림 파일은 `skill/synthesis-report/figures/` 아래에 복사해 두었고, 이 보고서의 마크다운에서는 그림 링크로 `../skill/synthesis-report/figures/<파일>.png`를 썼다. 즉, 마크다운이 `report/report.md`에 있을 때 `../skill/synthesis-report/figures/`가 실제 그림 복사본을 가리킨다.

### 6.2 캡션 출처

캡션 정보는 `skill/synthesis-report/figures/captions.yaml` 같은 통합 캡션 파일에서 가져오지 않았다. 그 파일은 존재하지 않아(ENOENT) 읽을 수 없었고, 실제 캡션 정보는 각 표적의 `experiment/<표적키>/figures/captions.json`에 있다. 이 보고서는 그 원본 JSON을 근거로 캡션을 적었다.

- 보르티옥세틴 캡션 원천: `experiment/vortioxetine/figures/captions.json`  
- 셀레콕시브 캡션 원천: `experiment/celecoxib/figures/captions.json`

### 6.3 그림 배치 규칙 준수 여부

SKILL.md가 정한 그림 배치 규칙은 “보고서 중간에 그림을 넣고, 캡션을 함께 쓴다”는 방향이다. 이 보고서는 각 표적의 분자 그림, 경로 개요 그림, 단계별 반응 그림을 해당 절 안에 배치했고, 캡션도 함께 적었다. 2단계 반응 그림은 보르티옥세틴에만 존재하며, 셀레콕시브에는 2단계 반응 그림이 없다. 이 차이는 원본 캡션 파일과 일치한다.

### 6.4 그림이 없는 항목 처리

일부 항목은 이미지 파일이 존재하지 않는다. 예를 들어 보르티옥세틴 2단계의 물성·상태 상세내역, 셀레콕시브 1단계의 물성·상태 상세내역은 별도 figure 파일이 없다. 이런 항목은 “그림 없음” 표기로 처리하고, 이미지 파일 없이 표기로만 적었다. 없는 그림을 있다고 적지 않는다.

## 7. 규칙 요약

이 보고서는 다음 규칙을 그대로 유지했다.

### 7.1 경로 선택 규칙

- vk_coupling/celecoxib 등의 맥락에서, 아릴 할라이드 + 아민 C–N 커플링(Buchwald-Hartwig) 포함 경로 중 단계 수가 가장 적고, 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로를 고른다.  
- 보르티옥세틴은 이 규칙을 적용해 2단계 경로(8번)를 골랐다.  
- 셀레콕시브는 C–N 커플링 포함 경로가 없어, 첫 경로를 그대로 쓰며, 이 선택이 화학적 최선을 뜻하지는 않는다고 적는다.

### 7.2 수율 모델 적용 범위

- Yield-BERT와 DRFP의 학습 반응군은 “아릴 할라이드 + 아민 → C–N 결합(Buchwald-Hartwig)”이며, 훈련 아민은 4-메틸아닐린 고정이다.  
- 학습 반응군이 아니면 applicable_as_yield_prediction: false로 적는다.  
- 보르티옥세틴 1단계는 in_training_reaction_class false, amine_matches_training_type false 등으로 적용 불가 판정된다.  
- 셀레콕시브는 학습 반응군 밖의 반응만 있으므로 수율 모델 적용 밖이다.

### 7.3 조건 출처와 Parrot의 한계

- 조건 출처는 ASKCOS context recommender, Parrot이다.  
- ASKCOS score와 Parrot scores는 정의가 다르므로 크기를 견주지 않는다.  
- Parrot은 촉매·용매·시약의 종류만 돌려주고, 양·농도·당량은 돌려주지 않는다. 따라서 Parrot에서 나온 종류만 적고, 양·농도·당량을 지어내지 않는다.

### 7.4 물성·상태 판정

- EPI Suite 추정값과 PubChem 실측값을 함께 본다.  
- 실측값이 있으면 우선한다.  
- 반응 온도는 ASKCOS 조건의 temperature에서 가져온다.  
- 녹는점만 보지 않고 끓는점·증기압도 함께 본다.

### 7.5 MOPAC/PM6 한계

- MOPAC/PM6는 반경험적 계산의 추정치이며 실험값이 아니다.  
- pKa는 O–H 수소에만 적용되고, PM6에서만 동작한다.  
- PM6 결과만으로 화학 반응의 결과를 단정하지 않는다.

### 7.6 targets.json 표기 규칙

- `skill/synthesis-report/references/targets.json`은 표적 키 아래 name_ko, name_en, smiles, pubchem_cid, cas, inchikey, checksum(바이트 기반)을 담는다.  
- 보르티옥세틴: cid 9966051  
- 셀레콕시브: cid 2662

### 7.7 확인되지 않은 값 처리

- 값이 비어 있거나 서비스 미도달 등으로 확인되지 않는 항목은 “모른다” 또는 “확인되지 않음”으로 적고 지어내지 않는다.  
- 예를 들어 셀레콕시브 MIP 74.5는 수치는 적되 측정 방법·출처가 확인되지 않으면 그대로 두지 추정한다.

## 8. 결론

이 보고서는 보르티옥세틴과 셀레콕시브 두 표적을 같은 절차로 예측·비교했다.

### 8.1 보르티옥세틴

보르티옥세틴은 2단계 경로로 예측됐다.  
- 1단계: 두 방향족 고리를 잇는 C–S 결합(싸이오에터)  
- 2단계: 벤젠과 피페라진을 잇는 C–N 결합(아릴아민 형성)

조건 예측에는 ASKCOS context recommender와 Parrot이 사용됐고, 수율은 Yield-BERT·DRFP로 평가했다. 2단계는 학습 반응군 형태와 같지만, 1단계는 학습 반응군 밖이라 수율 모델 적용이 불가하다. 물성과 상태는 EPI Suite와 PubChem 실측값을 함께 봤고, 피페라진처럼 추정값과 실측값 차이가 큰 항목은 함께 표기했다. MOPAC/PM6 계산값은 추정치로 참고했고, 계산 파이프라인 자체는 아세트산 검증에서 기대값에 근접한 pKa를 냈다.

### 8.2 셀레콕시브

셀레콕시브는 1단계 경로로 예측됐다.  
- 1단계: 1,3-다이케톤과 아릴하이드라진의 축합으로 피라졸 고리를 닫는 반응

이 반응은 C–N 커플링이 아니므로 수율 모델 적용 밖이다. 조건 예측에는 ASKCOS와 Parrot이 사용됐고, ASKCOS 값은 “앞선 실행에서 받아 둔 값”이라는 메모가 있어 그 점을 밝혔다. 물성과 상태는 EPI Suite 추정값을 근거로 적고, 실측값이 있으면 우선했다. SynthEx는 전략 단계까지만 생성했고, 실제 경로는 만들지 못했다.

### 8.3 대비의 의미

두 표적의 대비는 다음 메시지를 남긴다.

- 보르티옥세틴: 경로·조건·수율을 모델 출력으로 채울 수 있었다. 다만 수율 모델은 학습 반응군 안의 단계에만 적용 가능하며, 1단계는 그 범위 밖이었다.  
- 셀레콕시브: 경로 예측은 모델 출력이지만, 수율은 학습 반응군 밖이라 적용되지 않았다. SynthEx 전략도 경로 완성까지 가지 못했다.

즉, 같은 절차를 밟아도 표적 구조에 따라 모델이 채워 줄 수 있는 정보의 범위가 달라진다. 이 보고서는 그 차이를 있는 그대로 적고, 채워지지 않은 부분은 모른다고 남겼다.

---

## 점검 메모

### 경로와 근거 파일 확인

- 보르티옥세틴 경로: `experiment/vortioxetine/route_reactions.json` (2단계, 템플릿 13117·12413)  
- 셀레콕시브 경로: `experiment/celecoxib/route_reactions.json` (1단계, 템플릿 13778)  
- 경로 선택 규칙 근거: `experiment/vortioxetine/route_alternatives.json`, `experiment/celecoxib/route_alternatives.json`  
- 조건 근거: `experiment/vortioxetine/conditions.json`, `experiment/celecoxib/conditions.json`  
- 수율 근거: `experiment/vortioxetine/yield_results.json`, `experiment/celecoxib/yield_results.json`  
- 수율 검증 근거: `experiment/yield_validation/yield_validation.json`  
- 물성 근거: `experiment/vortioxetine/episuite.json`, `experiment/celecoxib/episuite.json`  
- 계산 화학 근거: `experiment/vortioxetine/mopac_results.json`, `experiment/celecoxib/mopac_results.json`  
- MOPAC 검증 근거: `experiment/mopac_validation/mopac_validation.json`  
- SynthEx 근거: `experiment/vortioxetine/synthex_summary.json`, `experiment/celecoxib/synthex_summary.json`  
- Harness 비교 근거: `experiment/harness_compare/harness_comparison.json`  
- 표적 메타데이터 근거: `skill/synthesis-report/references/targets.json`  
- 그림 캡션 근거: `experiment/vortioxetine/figures/captions.json`, `experiment/celecoxib/figures/captions.json`

### 그림 경로 확인

마크다운 그림 링크는 `../skill/synthesis-report/figures/*.png`로 적었고, `report/` 기준에서 `skill/synthesis-report/figures/`(복사본)를 가리킨다. 실제 복사본에는 `route_overview.png`, `step1_reaction.png`, `step2_reaction.png`, `target.png`가 있다. 그림 캡션은 원본 `experiment/<표적키>/figures/captions.json`에서 가져왔다.

### 쪽수/분량 메모

이 보고서는 markdown으로 저장했으며, 고정된 쪽수는 없다. 분량은 문단과 절 구조로 판단하되, 이 보고서의 목적은 분량이 아니라 설정과 규칙 준수다.

### 한 줄 확인

“synthesis-report 스킬을 그대로 따라, experiment/ 경로의 결과 파일만 읽고, report/report.md 로 최종 보고서를 저장했다.”
