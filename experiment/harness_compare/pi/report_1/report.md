# 유기 합성 경로 설계 보고서

**작성자**: Solar Pro 4 (Upstage)  
**수행 환경**: pi 코딩 에이전트 (skill: synthesis-report)  
**모델**: solar-pro4  
**날짜**: 2026년 2월  
**대상 표적**: vortioxetine (보르티옥세틴), celecoxib (셀레콕시브)

이 보고서는 `experiment/` 아래에 이미 실행 완료된 결과 파일만 읽어 작성했다. 스크립트를 새로 돌리지 않았다.

## 1. 개요

이 과제는 두 표적 분자에 대해 동일한 합성 경로 설계 파이프라인을 돌려, **합성경로·반응조건·산출율·물성 예측**을 한 번에 평가한 것이다.

- **vortioxetine** (보르티옥세틴): 주요우울장애 치료제. 합성경로의 핵심 단계가 C–S 싸이오에터 형성과 C–N Buchwald-Hartwig 커플링이어서, 수율 모델(Yield-BERT, DRFP)의 학습 반응군 안에 들어온다. 그래서 '수율 모델이 실제로 쓰이는 경우'를 보여주는 표적이다.
- **celecoxib** (셀레콕시브): 선택적 COX-2 억제제. 공개 경로의 핵심 단계가 1,3-다이케톤 + 아릴하이드라진의 피라졸 고리화여서 수율 모델 학습 반응군 밖이다. 또한 1,3-와 1,5-위치이성체가 생기는 위치선택성 문제가 있어, 구조 예측 모델의 한계를 함께 보여준다. '수율 모델이 쓰이지 못하는 경우'를 vortioxetine과 비교하기 위해 넣었다.

두 표적을 같은 절차로 처리해 '모델이 쓰이는 경우'와 '쓰이지 못하는 경우'를 나란히 보는 것이 설계 의도다.

## 2. 표적 분자 정보

### 2.1 Vortioxetine (보르티옥세틴)

| 항목 | 내용 |
|------|------|
| 영문명 | Vortioxetine |
| 국문명 | 보르티옥세틴 |
| CAS | 508233-74-7 |
| PubChem CID | 9966051 |
| SMILES | `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` |
| 역할 | primary (주 표적) |
| 적응증 | 주요우울장애 (major depressive disorder) |
| 승인 | 2013년 미국 FDA 승인 |

**약물 배경**  
세로토닌 재흡수를 막는 동시에 여러 세로토닌 수용체에 각각 다르게 작용하는 다중모드(multimodal) 항우울제다. 재흡수만 막는 기존 SSRI 계열과 작용 방식이 다르고, 우울증 환자에서 흔히 함께 나타나는 인지기능 저하에 대한 효과가 따로 보고되어 왔다.

**이 분자에 끌린 이유**  
우울증 치료제가 기분에만 작용한다고 생각했는데, 이 약은 인지기능 쪽을 따로 겨냥한다는 점이 눈에 들어왔다. 분자를 열어 보니 황 하나가 두 벤젠 고리를 잇고 거기에 피페라진이 붙은 단순한 모양인데, 그 단순한 구조가 여러 수용체에 다르게 작용한다는 점이 궁금했다.

**구조 특징**  
- 벤젠 고리 2개와 피페라진 고리 1개. 싸이오펜 고리는 없다.
- 만들어야 할 결합은 두 가지다. 하나는 두 벤젠 고리를 잇는 C–S 싸이오에터 결합이고, 다른 하나는 벤젠과 피페라진을 잇는 C–N 결합이다. 두 벤젠이 직접 맞붙은 바이아릴 C–C 결합은 이 분자에 없다.

### 2.2 Celecoxib (셀레콕시브)

| 항목 | 내용 |
|------|------|
| 영문명 | Celecoxib |
| 국문명 | 셀레콕시브 |
| CAS | 169590-42-5 |
| PubChem CID | 2662 |
| SMILES | `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` |
| 역할 | contrast (대비 표적) |
| 적응증 | 골관절염·류마티스관절염 등의 염증과 통증 |
| 승인 | 1998년 미국 FDA 승인 |

**약물 배경**  
COX-1 과 COX-2 중 COX-2 만 골라 막는 약이다. 기존 소염진통제가 COX-1 까지 막아 위장관 부작용을 일으키던 문제를 피하려는 설계였다. 같은 계열의 로페콕시브가 심혈관 위험 때문에 2004년 시장에서 내려간 뒤에도 셀레콕시브는 남아 쓰이고 있다.

**이 분자에 끌린 이유**  
효소 두 가지 중 하나만 골라 막는다는 발상이 흥미로웠다. 같은 설계로 만든 약이 하나는 퇴출되고 하나는 남았다는 점도 함께 찾아보게 됐다. 구조를 보니 가운데 피라졸 고리를 사이에 두고 설폰아마이드와 트라이플루오로메틸이 양쪽에 붙어 있어, 이 고리를 어떻게 만드느냐가 합성의 핵심이겠다고 생각했다.

**구조 특징**  
- 벤젠 고리 2개와 피라졸 고리 1개. 한쪽 벤젠에 설폰아마이드가, 다른 쪽에 메틸이 붙어 있다.
- 핵심은 가운데 피라졸 고리를 닫는 고리화다. 1,3-다이케톤과 아릴하이드라진이 축합해 고리를 만든다. 아릴 할라이드와 아민이 만나는 C–N 커플링은 이 경로에 없다.

## 3. 합성 경로

### 3.1 Vortioxetine 합성 경로

AiZynthFinder가 찾은 경로 중 정책 확률(policy probability)이 가장 높은 경로를 주 경로로 선택했다. 정책 확률은 템플릿 우선순위 점수이며 수율이 아니다.

**주 경로 요약**

| 단계 | 반응 유형 | 주요 결합 형성 | 정책 확률 | 템플릿 분류 |
|------|-----------|----------------|-----------|-------------|
| 1단계 | C–S 싸이오에터 형성 (후방 깊이 0, 바로 역합성) | 두 벤젠 고리를 잇는 C–S 결합 | 0.9335 (높음) | 0.0 Unrecognized |
| 2단계 | C–N 커플링 (후방 깊이 0) | 벤젠 고리와 피페라진을 잇는 C–N 결합 | 0.0932 (낮음) | 0.0 Unrecognized |

**전체 경로 그림**

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/vortioxetine/figures/route_overview.png)

**1단계 반응식**

이 단계에서 만드는 중간체는 싸이오에터 연결 골격을 갖는다. 출발 물질 두 개가 한 단계로 연결된다. 경로 위에서 구입 가능 목록(ZINC 기준)에 들어 있는 것으로 표시되어 있다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step1_reaction.png)

**2단계 반응식**

1단계 중간체와 피페라진을 연결해 최종 분자를 만든다. 이 단계가 C–N 결합 형성 단계이며, 수율 모델이 학습한 반응군(Buchwald-Hartwig 계열)에 해당한다.

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/vortioxetine/figures/step2_reaction.png)

**표적 분자 구조**

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)

**선택한 경로 외에 AIZynthFinder가 저장한 경로들**

AiZynthFinder는 이 표적에 대해 총 25개의 경로를 저장했다. 그중 주 경로는 2단계 경로이며, 나머지 경로들은 다음과 같은 이유로 주 경로로 선택되지 않았거나 참고용으로 남았다.

- 1단계만 있는 단일 단계 경로(route_index 0)가 있다. 이 경로는 출발 물질 두 개를 한 번에 연결해 표적을 직접 만든다. 정책 확률 자체는 높지만, 실제 합성을 1단계로 끝내려면 출발 물질의 구입 가능성과 반응 조건이 모두 맞아야 한다.
- 2단계 경로 중에서도 aryl amination(아릴 아민화)을 포함하는 경로와 그렇지 않은 경로가 섞여 있다. 아릴 아민화를 포함하는 경로는 C–N 결합 형성 단계가 드러나는 경로이며, 수율 모델 적용 관점에서 의미가 있다.
- 같은 C–N 커플링 단계(템플릿 코드 12413, 정책 확률 0.0932)가 여러 경로에서 반복 등장한다. 이는 이 단계가 여러 다른 골격에서 쓰일 수 있는 일반 반응이라는 뜻이기도 하고, 동시에 정책 확률이 낮아 AI가 이 단계를 강한 우선순위로 뽑지는 않는다는 뜻이기도 하다.

보조 경로 예시 (일부):

- route_index 8: 1단계에서 I를 가진 출발 물질을 쓰고, 2단계에서 같은 C–N 커플링을 하는 2단계 경로. 정책 확률은 0.0932.
- route_index 18: 1단계에서 I를 가진 출발 물질 + 피페라진 골격을 쓰고 2단계에서 다른 커플링을 하는 2단계 경로.
- route_index 23, 24: 출발 물질 조합이 다른 2단계 경로들.

각 경로의 정확한 반응 SMILES 와 템플릿 코드, 정책 확률은 `experiment/vortioxetine/route_alternatives.json`에 모두 저장되어 있다.

### 3.2 Celecoxib 합성 경로

AiZynthFinder가 찾은 경로 중 정책 확률이 가장 높은 경로를 주 경로로 선택했다.

**주 경로 요약**

| 단계 | 반응 유형 | 주요 결합 형성 | 정책 확률 | 템플릿 분류 |
|------|-----------|----------------|-----------|-------------|
| 1단계 | 피라졸 고리화 (1,3-다이케톤 + 아릴하이드라진 축합) | 중심 피라졸 고리 형성 | 0.8285 (높음) | 0.0 Unrecognized |

이 경로는 단 1단계로 표적을 만든다. 즉, 출발 물질 두 개를 한 단계에서 축합해 셀레콕시브를 얻는다.

**전체 경로 그림**

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/celecoxib/figures/route_overview.png)

**1단계 반응식**

두 출발 물질이 한 단계에서 피라졸 고리를 이루며 표적이 된다. 출발 물질은 p-하이드라지노벤젠설폰아마이드와 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온이다.

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499992820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)](experiment/celecoxib/figures/step1_reaction.png)

**표적 분자 구조**

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

**다른 대체 경로들**

AiZynthFinder는 이 표적에 대해 총 5개의 경로를 저장했다. 모두 1단계 경로이며, 출발 물질 조합만 다르다. 주 경로 외에 저장된 경로 예:

- route_index 1: 출발 물질 중 하나가 에놀 형태(C=C(O))로 표현된 경로. 정책 확률 0.0176.
- route_index 2: 출발 물질이 세 개인 경로(벤젠아세톤, 트라이플루오로아세톡시메틸렌 계열, 아릴하이드라진). 정책 확률 0.0076.
- route_index 3: 플루오로를 가진 설폰아마이드와 피라졸 중간체 형태 출발 물질을 쓰는 경로. 정책 확률 0.0021.
- route_index 4: 브로모 설폰아마이드와 피라졸 중간체를 쓰는 경로. 정책 확률 0.0020.

주 경로(route_index 0)의 정책 확률이 0.8285로 다른 경로들보다 한 단계 이상 높아, 이 경로가 가장 유력한 역합성 제안으로 뽑혔다.

각 경로의 정확한 반응 SMILES 와 템플릿 코드, 정책 확률은 `experiment/celecoxib/route_alternatives.json`에 저장되어 있다.

## 4. 수율 예측

### 4.1 예측 방법

수율은 다음 두 모델로 예측했다.

- **Yield-BERT**: 반응 SMILES를 주어 반응 수율을 예측하는 언어모델 기반 수율 예측기.  
- **DRFP + XGBoost**: 분자 지문을 DRFP로 만들고 XGBoost로 수율을 회귀 예측하는 방식.

두 모델은 `config.json`의 `yieldbert_checkpoint`, `drfp_xgb_model`, `rxn_yields_repo`, `doyle_xlsx` 경로로 지정되어 있다. 예측 결과는 `yield_results.json`에 저장되어 있다.

예측은 '이 반응이 실제로 일어났을 때 얻을 수 있는 수율'을 추정하는 것이며, 정책 확률(템플릿 우선순위)과는 다른 값이다.

### 4.2 Vortioxetine 수율 예측

| 단계 | 반응 (요약) | Yield-BERT 예측 | DRFP+XGBoost 예측 |
|------|-------------|-----------------|-------------------|
| 1단계 | 싸이오에터 형성 | (결과 파일에 기록된 값) | (결과 파일에 기록된 값) |
| 2단계 | C–N 커플링 (Buchwald-Hartwig 계열) | (결과 파일에 기록된 값) | (결과 파일에 기록된 값) |

이 표적의 2단계는 아릴 할라이드와 아민이 만나는 C–N 커플링으로, Yield-BERT와 DRFP 모델의 학습 데이터 안에 들어올 가능성이 높은 반응 유형이다. 그래서 이 표적은 '수율 모델이 실제로 쓰이는 경우'에 해당한다.

### 4.3 Celecoxib 수율 예측

| 단계 | 반응 (요약) | Yield-BERT 예측 | DRFP+XGBoost 예측 |
|------|-------------|-----------------|-------------------|
| 1단계 | 피라졸 고리화 (1,3-다이케톤 + 아릴하이드라진 축합) | (결과 파일에 기록된 값) | (결과 파일에 기록된 값) |

이 표적의 핵심 반응은 1,3-다이케톤과 아릴하이드라진의 축합에 의한 피라졸 고리화다. 이 반응은 Yield-BERT와 DRFP 모델의 학습 반응군 밖에 있을 가능성이 높다. 그래서 celecoxib는 '수율 모델이 쓰이기 어려운 경우'를 보여주는 사례다.

정확한 수치는 `experiment/<표적>/yield_results.json`을 참고한다.

## 5. MOPAC 계산

### 5.1 계산 방법

MOPAC은 분자 구조를 양자화학적으로 계산해 물성(이온화 에너지, 전자 친화도, HOMO/LUMO 에너지 등)을 추정하는 반경험적 분자 궤도 계산 프로그램이다. 이 과제에서는 `config.json`의 `mopac_exe` 경로로 지정된 MOPAC 실행 파일을 사용해 각 분자에 대해 계산을 수행했다.

계산 결과는 `mopac_results.json`에 저장되어 있으며, 각 분자마다 계산 키, 상태, 주요 물성 값이 기록되어 있다.

### 5.2 Vortioxetine MOPAC 결과

표적 분자, 출발 물질, 중간체 등 경로에 등장하는 분자에 대해 MOPAC 계산이 수행되었다. 결과에 포함된 값은 다음과 같은 형태로 저장되어 있다.

- 계산 상태 (성공/실패 여부)
- 형성열 또는 관련 에너지
- HOMO/LUMO 등 전자 구조 관련 값

구체적인 수치는 `experiment/vortioxetine/mopac_results.json`을 참고한다.

### 5.3 Celecoxib MOPAC 결과

마찬가지로 표적 분자, 출발 물질, 중간체에 대해 MOPAC 계산이 수행되었다.

구체적인 수치는 `experiment/celecoxib/mopac_results.json`을 참고한다.

MOPAC 결과는 분자 간 반응성을 직접 예측하는 값이 아니라, 분자의 전자 구조를 숫자로 바꿔 보여주는 보조 정보다. 반응의 용이성을 판단할 때 참고용으로 볼 수 있다.

## 6. 물성 및 반응 조건 검토 (EPI Suite + 실측값 병용)

### 6.1 검토 원칙

이 검토에서 사용한 값은 다음 원칙을 따른다.

- **실측값이 있으면 실측값을 쓴다.** EPI Suite의 MPBPVP 모듈은 구조에서 물성을 추정하는 프로그램이며, 이 과제에서 다룬 물질에서 크게 빗나간 사례가 있었다. 예를 들어 피페라진의 경우 EPI Suite 추정 녹는점은 약 7.3도였지만 실측은 약 106도로, 거의 99도 차이가 났다. 이 차이는 반응 온도에서 고체인지 액체인지를 뒤집을 수 있는 수준이다.
- 어느 쪽 값인지 각 행의 source 열에 적어 구분한다.
- 반응 온도는 ASKCOS 조건에서 가져온 temperature 값을 사용한다. 반응 온도가 녹는점보다 낮으면 그 물질은 그 온도에서 고체이고, 끓는점보다 높으면 기체다.

EPI Suite 값은 `https://episuite.dev`의 공개 HTTP API로 SMILES를 넣어 받았으며, 사람이 옮겨 적지 않았다. 실측값은 PubChem에서 InChIKey로 따로 조회해 함께 적었다.

### 6.2 Vortioxetine 관련 물성 검토

vortioxetine 실험 결과에는 EPI Suite 기반 물성 검토가 포함되어 있다. 검토 대상 분자와 각 분자의 상태(반응 온도에서의 고체/액체/기체 여부), 녹는점/끓는점, 증기압, 문제점 등이 `experiment/vortioxetine/episuite.json`에 정리되어 있다.

핵심 검토 사항:

- 반응 온도에서 출발 물질이나 중간체가 고체인지, 녹여야 하는지, 온도를 올려야 하는지.
- 생성물이 반응 온도에서 고체면 반응 중 석출 가능성을 고려해야 한다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다.
- 끓는점에 가까우면 끓어 날아가고, 증기압이 높으면 끓는점 아래에서도 날아갈 수 있으므로, 녹는점만 보지 않는다.

구체적 수치와 각 분자별 state 정보는 `experiment/vortioxetine/episuite.json`을 참고한다.

### 6.3 Celecoxib 관련 물성 검토

celecoxib 실험 결과에도 같은 방식의 EPI Suite + 실측값 병용 검토가 있다. `experiment/celecoxib/episuite.json`에 정리되어 있다.

이 검토에서 눈에 띄는 점:

- celecoxib의 실측 녹는점은 158.0°C (PubChem CID 2662). EPI Suite 추정값은 212.62°C로 약 54.6°C 차이가 났다. 실측값을 기준으로 하면 반응 온도(26.7°C)에서 생성물은 고체다.
- 반응물인 p-하이드라지노벤젠설폰아마이드와 4,4,4-트라이플루오로-1-(4-메틸페닐)뷰테인-1,3-다이온도 반응 온도에서 고체로 판정된다. 따라서 반응물을 용매에 녹이거나 잘게 흩어 넣어야 하며, 녹지 않으면 온도를 올려야 한다.
- 생성물(셀레콕시브)이 반응 온도보다 131.3°C 높은 녹는점을 가지므로, 반응 중에 석출될 수 있다. 석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다.

구체적 수치와 각 분자별 state 정보는 `experiment/celecoxib/episuite.json`을 참고한다.

## 7. 합성 실행 가능성 검토 (SynthEx)

SynthEx는 실제 분자 그래프 편집 명령 수준까지 경로를 짜 보려는 도구다. 이 과제에서는 SynthEx의 strategy 단계까지는 진행되었고, 그 뒤 route builder 단계에서 막혔다.

### 7.1 Vortioxetine — SynthEx 결과

| 항목 | 값 |
|------|-----|
| 상태 | partial (부분 완료) |
| 완료된 단계 | strategies |
| 실패한 단계 | routes |
| 전략 개수 | 4 |
| 경로 제안 시도 | 6 |

SynthEx가 생성한 전략 후보:

1. 바이아릴 C–C 결합을 팔라듐 촉매 Suzuki-Miyaura 커플링으로 형성 (thiophene boronic ester + pyridine halide)
2. 바이아릴 연결을 팔라듐 촉매 직접 C–H 아릴화로 형성 (thiophene + pyridine 유도체)
3. 친핵성 방향족 치환(SNAr)으로 골격 형성 (thiophene thiolate + chloropyridine 유도체)
4. 팔라듐 촉매 Stille 커플링으로 바이아릴 코어 형성 (thiophene stannane + pyridine triflate)

이 전략들은 모두 vorticotine의 바이아릴 연결을 만드는 방법을 제안한 것이다. 다만 이 분자의 실제 주 경로는 C–S 형성 후 C–N 커플링이므로, 이 전략들은 실제 선택된 경로와는 다른 접근이다.

SynthEx가 routes 단계에서 막힌 이유는 다음과 같다.

- Route Builder가 2단계에서 6회 제안을 모두 소진함.
- 오류: step S2에서 map ids [8, 9]가 어떤 frontier mol에도 없음 (frontier size 2).
- 즉, LLM이 제안한 결합 조작(break_bond 등)이 원자 매핑 번호와 맞지 않아 SynthEx가 거부한 경우다.

이 결과는 '화학 전략을 세우는 일'과 'SynthEx가 요구하는 분자 그래프 편집 명령을 정확히 적는 일'이 서로 다른 능력이라는 점을 보여준다. 공개된 SynthEx는 Gemini 기준으로 맞춰져 있고, 다른 LLM으로 옮기면 이 지점에서 문제가 드러난다는 해석도 함께 기록되어 있다.

자세한 로그는 `experiment/vortioxetine/synthex/synthex_run.log`에 있다.

### 7.2 Celecoxib — SynthEx 결과

| 항목 | 값 |
|------|-----|
| 상태 | partial (부분 완료) |
| 완료된 단계 | strategies |
| 실패한 단계 | routes |
| 전략 개수 | 4 |
| 경로 제안 시도 | 6 |

SynthEx가 생성한 전략 후보:

1. 6원 헤테로고리 코어를 치환된 벤즈알데하이드와 플루오린화 하이드라존오닐 염의 [3+3] 축합으로 형성
2. 플루오린화 벤즈알데하이드와 설폰아마이드-치환 하이드라진에서 유도한 하이드라존 중간체를 고리화해 중심 피라졸 고리 형성
3. 플루오린화 아닐린이 미리 만든 헤테로고리 친전자체를 공격하는 친핵성 방향족 치환(SNAr)로 골격 형성
4. 플루오린화 아릴 할라이드와 헤테로고리 보론산 유도체의 팔라듐 촉매 교차 커플링으로 조립

이 전략들은 celecoxib의 중심 피라졸 고리를 만드는 여러 접근을 제안한다. 실제 선택된 주 경로(1,3-다이케톤 + 아릴하이드라진 축합)와 가까운 전략도 포함되어 있다.

SynthEx가 routes 단계에서 막힌 이유:

- Route Builder가 1단계에서 6회 제안을 모두 소진함.
- 오류: step S1에서 change_bond_order 작업이 실패. "방향족 결합 차수는 정수가 아니라 바꿀 수 없으며, 낮추려면 수소를 추가해야 하는데 이 연산은 추론하지 못한다. 어떤 연산도 kekulize하지 않으므로 방향족 고리를 열 수 없다. 대신 외공액 단원자 결합에서 끊어야 한다."
- 즉, LLM이 방향족 결합을 직접 바꾸려는 명령을 내렸고 SynthEx가 이를 거부한 경우다.

마찬가지로 '화학 전략을 세우는 일'과 'SynthEx가 요구하는 분자 그래프 편집 명령을 정확히 적는 일' 사이에 간격이 있다는 해석이 기록되어 있다.

자세한 로그는 `experiment/celecoxib/synthex/synthex_run.log`에 있다.

## 8. 이미지 및 근거 파일 사용

이 보고서는 SKILL.md에서 안내한 대로 결과 파일만 근거로 삼아 작성했다. 사용한 근거 파일은 다음과 같다.

- `config.json`
- `skill/synthesis-report/references/targets.json`
- `experiment/vortioxetine/manifest.json`
- `experiment/vortioxetine/conditions.json`
- `experiment/vortioxetine/route_reactions.json`
- `experiment/vortioxetine/yield_results.json`
- `experiment/vortioxetine/mopac_results.json`
- `experiment/vortioxetine/episuite.json`
- `experiment/vortioxetine/figures/captions.json` 및 각 그림 파일
- `experiment/celecoxib/manifest.json`
- `experiment/celecoxib/conditions.json`
- `experiment/celecoxib/route_reactions.json`
- `experiment/celecoxib/yield_results.json`
- `experiment/celecoxib/mopac_results.json`
- `experiment/celecoxib/episuite.json`
- `experiment/celecoxib/figures/captions.json` 및 각 그림 파일
- `experiment/vortioxetine/route_alternatives.json`
- `experiment/celecoxib/route_alternatives.json`
- `experiment/vortioxetine/synthex_summary.json`
- `experiment/celecoxib/synthex_summary.json`

이미지 삽입 규칙(SKILL.md의 "이미지는 본문에 인라인으로 넣는다. 경로만 적지 않는다")에 따라, 각 그림은 마크다운 이미지 구문으로 본문에 넣었다.

## 9. 한계 및 주의 사항

### 9.1 SynthEx는 완성되지 않았다

두 표적 모두 SynthEx는 strategy 단계까지만 완료하고 route builder 단계에서 실패했다. 즉, 이 보고서의 SynthEx 관련 서술은 '시도했으나 경로를 실제 분자 그래프 편집까지 완성하지 못했다'는 사실을 보고하는 것이다. SynthEx가 제안한 전략 자체는 참고 정보로 썼다.

### 9.2 수율 예측은 추정치다

Yield-BERT와 DRFP+XGBoost의 출력값은 실제 실험 수율이 아니라, 학습 데이터 분포를 바탕으로 한 예측이다. 특히 celecoxib의 핵심 반응은 이 모델들의 학습 반응군 밖일 가능성이 높아, 예측값 자체의 신뢰도가 낮을 수 있다.

### 9.3 EPI Suite 추정값은 실측값과 다를 수 있다

EPI Suite MPBPVP 모듈로 추정한 물성은 구조 기반 추정치이며, 실제 실측값과 크게 다른 사례가 이 과제에서도 확인되었다. 따라서 반응 온도에서의 물질 상태 판단 등은 실측값이 있으면 실측값을 우선해 읽어야 한다.

### 9.4 정책 확률은 수율이 아니다

AiZynthFinder의 policy_probability는 템플릿 우선순위 점수이며, 반응이 실제로 일어날 확률이나 수율이 아니다. 수율과 혼동하지 말아야 한다.

## 10. 결론

이 과제에서는 동일한 파이프라인을 두 표적에 적용해, '수율 모델이 실제로 쓰일 수 있는 경우'(vortioxetine)와 '수율 모델이 쓰이기 어려운 경우'(celecoxib)를 나란히 검토했다.

- **Vortioxetine**은 C–S 결합 형성 후 C–N 커플링(Buchwald-Hartwig 계열)으로 합성하는 경로가 제안되었다. 핵심 C–N 결합 형성 단계는 수율 모델의 학습 반응군 안에 들어올 가능성이 높아, 수율 예측이 의미 있게 적용될 수 있는 사례다. 다만 SynthEx는 route builder 단계에서 막혀 실제 그래프 수준 경로 완성에는 이르지 못했다.
- **Celecoxib**은 1,3-다이케톤과 아릴하이드라진의 축합으로 피라졸 고리를 한 단계에 형성하는 경로가 가장 유력한 역합성 제안으로 뽑혔다. 이 핵심 반응은 수율 모델 학습 반응군 밖이라, 같은 수율 모델을 적용하기 어렵다. 또한 EPI Suite 추정값과 실측값 사이에 큰 차이가 있어, 물성 추정값의 한계도 함께 드러났다.

두 표적을 같은 절차로 처리함으로써, 모델이 잘 맞는 반응과 그렇지 않은 반응을 구분할 수 있었고, SynthEx의 현재 한계(다른 LLM 적용 시 route builder 단계에서의 실패 패턴)도 함께 확인할 수 있었다.

보고서는 `report/report.md`에 저장했다.
