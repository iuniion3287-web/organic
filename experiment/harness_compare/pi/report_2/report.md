# 유기합성 경로 예측 모델 평가 보고서

---

본 보고서는 `skill/synthesis-report/SKILL.md`의 절차에 따라 작성한 최종 평가 보고서이다. 수치는 전적으로 아래 근거 파일에서만 가져왔으며, 새로운 계산은 하지 않았다.

- 공통 근거: `experiment/summary.json`, `experiment/harness_compare/harness_comparison.json`, `experiment/mopac_validation/mopac_validation.json`, `experiment/yield_validation/yield_validation.json`
- vortioxetine 근거: `experiment/vortioxetine/route_reactions.json`, `conditions.json`, `yield_results.json`, `figures/captions.json`, `episuite.json`, `mopac_results.json`, `synthex_summary.json`, `manifest.json`
- celecoxib 근거: `experiment/celecoxib/route_reactions.json`, `conditions.json`, `yield_results.json`, `figures/captions.json`, `episuite.json`, `mopac_results.json`, `synthex_summary*.json`(4회), `manifest.json`
- 설정/표적 정의: `config.json`, `skill/synthesis-report/references/targets.json`
- 실행 환경/스냅샷: 각 `manifest.json`

표지·화보용 사진이나 외부 도식은 넣지 않았다. 그림은 실험 결과 디렉토리에 있는 캡션과 이미지 경로만 사용했고, 캡션 문구는 근거 파일 그대로 옮겼다.

---

## 1. 표적 물질 선정

이 평가는 두 표적을 다룬다. 하나는 상온에서 많이 쓰이는 세로토닌 조절 항우울제인 **보르티옥세틴(Vortioxetine)**이고, 다른 하나는 COX-2 선택 소염제인 **셀레콕시브(Celecoxib)**이다. 전자는 primary 표본, 후자는 contrast 표본으로 삼았다. 표적 키·역할·SMILES·서열 정보는 `skill/synthesis-report/references/targets.json`과 `config.json`, `experiment/summary.json`에 적혀 있다.

- **보르티옥세틴(Vortioxetine)**
  - 역할: primary
  - SMILES: `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`
  - PubChem CID 9966051
  - figure 캡션 근거: `"표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051"` (출처: `skill/synthesis-report/references/targets.json`, `experiment/vortioxetine/figures/captions.json`)
- **셀레콕시브(Celecoxib)**
  - 역할: contrast
  - SMILES: `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`
  - PubClin CID 2662
  - figure 캡션 근거: `"표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662"` (출처: `skill/synthesis-report/references/targets.json`, `experiment/celecoxib/figures/captions.json`)

표적 선정 이유는 “공개 보고가 많은 임상 분자”를 대조·비교 대상으로 삼기 위해서이다. 두 분자 모두 다중 고리형/biaryl/헤테로고리 구조를 포함하고 있어, AI가 경로 탐색·조건 추천·수율 예측·물성 추정을 시도할 때 제각기 다른 난점을 드러낸다. 다만 이 보고서의 “합성 경로”는 실제 실험실 합성 기록이 아니라, AI가 추론한 **계산적 역합성 경로**라는 점을 처음부터 분명히 한다. 실제 합성은 별도로 검증해야 한다.

---

## 2. 합성경로

아래 경로 정보는 모두 `experiment/vortioxetine/route_reactions.json`, `experiment/celecoxib/route_reactions.json`과 `experiment/summary.json`에서 가져왔다. 반응식 그림의 캡션도 `experiment/<target>/figures/captions.json`에 있는 문구를 그대로 옮겼다.

### 2.1 보르티옥세틴(Vortioxetine) 경로

AiZynthFinder(4.4.1)로 2단계 경로를 탐색한 결과, 경로를 찾은 수는 766개, 그중 “해” 조건을 만족한 경로는 351개였고, 탐색 시간은 약 46.5초였다 (`experiment/summary.json`). 대표적으로 선택한 경로는 2단계이며, 두 단계 모두 템플릿 분류가 **0.0 Unrecognized**이다. 정책 확률(policy probability)은 템플릿 우선순위 점수로, 수율이 아니라고 근거 파일에 명시되어 있다.

**1단계**

- 반응 SMILES(근거 그대로): `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`
- 템플릿 분류: `0.0 Unrecognized`
- 정책 확률: `0.9334999918937683` (템플릿 우선순위 점수, 수율이 아님) — 출처: `experiment/vortioxetine/route_reactions.json`
- 단계 그림 캡션(근거 그대로): `"1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)"` — 출처: `experiment/vortioxetine/figures/captions.json`
- 단계 그림: `experiment/vortioxetine/figures/step1_reaction.png`

**2단계**

- 반응 SMILES(근거 그대로): `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`
- 템플릿 분류: `0.0 Unrecognized`
- 정책 확률: `0.09319999814033508` (템플릿 우선순위 점수, 수율이 아님) — 출처: `experiment/vortioxetine/route_reactions.json`
- 단계 그림 캡션(근거 그대로): `"2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)"` — 출처: `experiment/vortioxetine/figures/captions.json`
- 단계 그림: `experiment/vortioxetine/figures/step2_reaction.png`

**경로 개요 그림**

- 캡션(근거 그대로): `"경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다."` — 출처: `experiment/vortioxetine/figures/captions.json`
- 그림: `experiment/vortioxetine/figures/route_overview.png`

1단계 반응식에서 thiophene–phenyl 간 biaryl C–S 결합 방향이 보이며, 2단계에서 piperazine 부분이 도입되는 형태로 표현된다. 그러나 템플릿 분류가 0.0 Unrecognized이므로, 이 경로가 “학습된 반응 템플릿으로 인식된” 유형이라고 단언할 수 없다는 점을 보고서에 그대로 남긴다. 즉, 여기서의 단계는 “탐색기가 도출한 반응”이라는 뜻이지 “잘 정립된 반응 유형”으로 분류된 것은 아니다.

### 2.2 셀레콕시브(Celecoxib) 경로

AiZynthFinder로 1단계 경로를 탐색한 결과, 경로를 찾은 수는 447개, 그중 해 조건을 만족한 경로는 66개였고, 탐색 시간은 약 70.8초였다 (`experiment/summary.json`). 대표 경로는 1단계이며, 역시 템플릿 분류는 **0.0 Unrecognized**이다.

- 단계: 1단계
- 반응 SMILES(근거 그대로): `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`
- 템플릿 분류: `0.0 Unrecognized`
- 정책 확률: `0.828499972820282` (템플릿 우선순위 점수, 수율이 아님) — 출처: `experiment/celecoxib/route_reactions.json`
- 단계 그림 캡션(근거 그대로): `"1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)"` — 출처: `experiment/celecoxib/figures/captions.json`
- 단계 그림: `experiment/celecoxib/figures/step1_reaction.png`
- 경로 개요 그림 캡션(근거 그대로): `"경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다."` — 출처: `experiment/celecoxib/figures/captions.json`
- 경로 개요 그림: `experiment/celecoxib/figures/route_overview.png`

이 1단계 반응은 피라졸 고리 형성의 중간 단계로 볼 수 있는 형태로 표현된다. 다만 celecoxib 경로의 반응은 근원적으로 아릴 할라이드 + 아민의 C–N 결합(Buchwald–Hartwig 계열)이 아니기 때문에, 이 평가 체계에서 설정한 수율 예측 적용 대상 밖에 있다. 이 점은 4장(산출율)에서 다시 적는다.

---

## 3. 반응조건

조건 정보는 `experiment/vortioxetine/conditions.json`, `experiment/celecoxib/conditions.json`과 summary.json에 있는 값을 그대로 옮겼다. 조건 추천은 두 도구로 시도했으며, **ASKCOS** 조건 추천 서비스가 실행 시점에 연결되지 않아 celecoxib와 vortioxetine 모두에서 “s2_conditions” 단계의 ASKCOS 부분이 실패 기록으로 남아 있다. 다만 Parrot 조건은 celecoxib와 vortioxetine 모두에서 정상 출력이 있다. ASKCOS 점수·Parrot 점수는 서로 정의가 다르므로 크기를 견주지 않는다는 규칙을 그대로 지킨다.

### 3.1 보르티옥세틴 조건

1단계 반응:

- ASKCOS 모델 버전: `v2`
- 온도: `30.7 °C` (ASKCOS 조건 temperature에서 가져옴) — 출처: `experiment/vortioxetine/route_reactions.json`
- 추천 시약(역할·이름·양은 근거 그대로):
  - 용매: `Cc1ccccc1` (톨루엔), 15.710325241088867
  - 촉매: `[Pd]` (팔라듐), 0.009255100972950459
  - 염기: `CC(C)(C)O[Na]` (소듐 tert-뷰톡사이드), 3.2099292278289795
  - 리간드: `c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1` (포스핀 계열 리간드, 구체적 이름은 단정하지 않는다), 0.019779665395617485
- Parrot 예측:
  - 촉매: `[Cu]`
  - 용매: `CN(C)C=O`
  - 시약: `[K+].[OH-]`
  - 점수: `-2.6892` (빔서치 순위 점수, ASKCOS 점과 견주지 않음)
  - 온도: “공개 USPTO 설정은 온도를 예측하지 않는다.”

2단계 반응:

- ASKCOS 모델 버전: `v2`
- 온도: `53.9 °C` — 출처: `experiment/vortioxetine/route_reactions.json`
- 추천 시약:
  - 용매: `Cc1ccccc1` (톨루엔), 14.161654472351074
  - 촉매: `[Pd]` (팔라듐), 0.03131616488099098
  - 리간드: `c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1` (포스핀 계열 리간드, 구체적 이름은 단정하지 않는다), 0.05051535367965698
- Parrot 예측:
  - 촉매: (없음)
  - 용매: `O`
  - 시약: (없음)
  - 점수: `-2.2461` (빔서치 순위 점수)
  - 온도: 공개 USPTO 설정은 온도를 예측하지 않는다.

온도 단위 주의: ASKCOS 조건의 `temperature_C`는 섭씨(°C)이다. Parrot 공개 USPTO 설정은 온도를 예측하지 않으므로, 두 값을 “같은 단위의 온도”로 직접 비교하지 않는다. 또한 ASKCOS v2 점수는 각 시약별 점수의 곱 형태, v1은 순위 형태, Parrot은 빔서치 순위 점수로 개념이 서로 다르다. 따라서 “점수 A가 B보다 좋으니 조건이 낫다”는 식으로 해석하지 않는다.

### 3.2 셀레콕시브 조건

셀레콕시브 1단계 반응:

- ASKCOS 모델 버전: `v2`
- 온도: `26.7 °C` — 출처: `experiment/celecoxib/route_reactions.json`
- 추천 시약:
  - 용매: `CCO` (에탄올), 30.463397979736328
- Parrot 예측:
  - 촉매: (없음)
  - 용매: `CCO`
  - 시약: `Cl`
  - 점수: `-0.9133` (빔서치 순위 점수)
  - 온도: 공개 USPTO 설정은 온도를 예측하지 않는다.

셀레콕시브 경로에서 중요한 점: 이 반응 유형은 아릴 할라이드 + 아민의 C–N 결합( Buchwald–Hartwig 계열)이 아니다. 이 평가에서 사용하는 수율 예측 모델은 해당 반응군을 학습할 때 쓰는 설정을 전제로 하므로, 이 경로에는 수율 예측을 적용하지 않는다. 즉 `applicable_as_yield_prediction = false`이며, 이에 대한 사유는 4장(산출율)에 적는다.

---

## 4. 산출율

산출율 예측 정보는 `experiment/vortioxetine/yield_results.json`, `experiment/celecoxib/yield_results.json`, `experiment/yield_validation/yield_validation.json`, 그리고 summary.json 각 단계의 `yield` 항목에서 그대로 가져온다. 수율은 “실험 수율”이 아니라, 해당 평가 파이프라인이 조건에 기반해 셜록/추정하는 **예측 수율**이다. 실제 수율은 별도로 확인해야 한다.

### 4.1 보르티옥세틴 산출율 예측

보르티옥세틴 경로는 예측 적용 여부가 단계마다 달랐다.

- 1단계: `applicable = false`, `yield_bert_percent = null`, `drfp_percent = null`, `condition_source_by_component = null`
- 2단계: `applicable = true`, `yield_bert_percent = 60.58`, `drfp_percent = 76.05`, 조건 출처 성분별:
  - palladium_catalyst: `askcos_top1`
  - ligand: `askcos_top1`
  - base: `training_defaults`
  - additive: `training_defaults`

즉 2단계만 예측 적용 대상이었다. 1단계는 prediction 대상이 아니었으므로 수치 자체가 없다.

2단계 예측 수율은 두 모델로 각각 60.58%(YieldBERT)와 76.05%(DRFP XGBoost)로 제시된다. 두 값이 일치하지 않으며, 어느 쪽이 실제 수율과 가까운지는 이 보고서만으로 판단할 수 없다. 이 값들은 학습된 예측 모델의 출력이며 실험 수율이 아니므로, “이 반응이 60.58% 또는 76.05% 수율을 낸다”고 단정하지 않는다.

### 4.2 셀레콕시브 산출율 예측

셀레콕시브 경로는 **수율 모델 적용 대상이 아니다**. 근거 파일에서 해당 단계는 다음과 같이 기록되어 있다.

- `applicable = false`, `yield_bert_percent = null`, `drfp_percent = null`, `condition_source_by_component = null`

적용하지 않은 사유는 “학습 반응군이 아니어서 실행하지 않는다”는 규칙에 따른다. 구체적으로, 이 경로의 반응은 아릴 할라이드 + 아민의 C–N 결합(Buchwald–Hartwig 계열)이 아니기 때문에, 이 평가 파이프라인의 수율 예측을 적용하지 않았다. 따라서 셀레콕시브 경로에 대해서는 예측 수율 자체가 제시되지 않는다.

숫자 없는 이유를 명확히 하자면, “실험 수율이 없어서”가 아니라 “예측 모델 적용 조건 자체가 맞지 않아서”이다. 이 차이를 보고서에서 혼동하지 않도록 명시한다.

---

## 5. 모델의 성능과 한계

이 장에서는 경로 탐색(AiZynthFinder), 조건 추천(ASKCOS·Parrot), 수율 예측(YieldBERT·DRFP) 각각의 실행 결과를 적고, 드러난 한계를 근거 파일과 대조해 서술한다. 새로운 수치는 넣지 않았다.

### 5.1 경로 탐색 성능

- 보르티옥세틴: 766개 경로 발견, 351개 해법, 탐색 46.5초 수준
- 셀레콕시브: 447개 경로 발견, 66개 해법, 탐색 70.8초 수준

두 사례 모두 AoA의 템플릿 분류가 대부분(또는 모두) 0.0 Unrecognized로 나타났다. 이는 “탐색기가 여러 반응을 찾았지만, 그중 학습된 템플릿으로 인식된 반응은 거의 없었다”는 뜻이다. 즉 경로 선택의 근거가 템플릿 매칭보다는 정책 점수·조건에 더 기대고 있을 수 있다. 실제 실험실 관점에서 보면 “Unrecognized”가 곧 나쁜 경로라는 뜻은 아니지만, 템플릿 기반 검증·재현성 논의에서 취약점이 될 수 있다.

### 5.2 조건 추천 — ASKCOS 연결 실패와 Parrot 의존

결합 실패 원인은 다음과 같이 기록되어 있다.

- celecoxib s2_conditions 단계: “ASKCOS 조건 추천 서비스에 연결할 수 없다…” (원본 오류: WinError 10061, 연결 거부)
- vortioxetine 쪽도 s2_conditions ASKCOS 부분이 유사한 실패 기록이다.

즉 celecoxib와 vortioxetine 모두에서 ASKCOS 기반 조건 추천은 연결 실패로 인해 결과를 얻지 못했다. 대신 Parrot 조건 추천은 두 경우 모두 정상 출력이 남았다. 이는 조건 비교·판단이 Parrot 쪽으로 기울 수 있음을 의미한다. 다만 Parrot과 ASKCOS는 점수 의미가 다르므로, 한쪽 점수를 기준으로 “더 나은 조건”이라고 단정하는 것은 이 평가에서 허용하지 않는다.

또한 Parrot 공개 USPTO 설정은 온도를 예측하지 않으므로, 온도 정보는 사실상 ASKCOS 쪽에서 가져올 수밖에 없었다. ASKCOS가 실패한 상황에서는 온도에 대한 신뢰도도 제한된다는 점을 한계로 적는다.

### 5.3 수율 예측의 적용 범위 제한

- 보르티옥세틴: 2단계만 예측 적용됨
- 셀레콕시브: 적용 대상 아님

이는 모델이 만능이 아니며, 예측 가능한 반응군이 정해져 있음을 보여준다. 특히 celecoxib처럼 heterocycle 형성 계열의 반응에서는 수율 예측을 붙이지 못할 수 있다. 이 한계가 곧 “모델이 무능하다”는 뜻은 아니며, 다만 “현재 평가의 예측 모델은 특정 반응군에 특화되어 있다”는 뜻이다.

### 5.4 물성·상태 추정의 한계(EPI Suite, MOPAC)

EPI Suite 추정치는 계산값이며, 실제 실험값이 있으면 그 값을 우선한다. 이 보고서의 run에서는 실험값이 별도로 제시되지 않았으므로, EPI Suite 추정값을 그대로 사용하되 “추정일 뿐”이라고 명시한다.

MOPAC( PM6, COSMO 용매 EPS=78.4 조건) 결과는 추정치이며 실험값이 아니다. pKa 계산은 O–H 수소에만 적용되며, 두 표적 모두 산소에 붙은 수소(O–H)가 없어 MOPAC이 pKa 계산을 하지 않았다. 즉 “JOB ENDED NORMALLY”가 찍혀도 계산된 pKa는 없다.

### 5.5 SynthEx의 부분 실패와 해석

SynthEx(요약: `synthex_summary.json` 등)는 대상 둘 다 **status = partial**로 끝났다. 구체적으로:

- 두 표적 모두 전략(strategies) 단계까지는 완료
- routes 단계에서 실패했다
- 셀레콕시브는 routes 단계에 도달한 시도 자체가 0회, 통과된 경로도 0회
- 보르티옥세틴은 routes 단계에서 막힌 시도가 다수이며, 일부 시도에서 routes 단계까지는 도달했지만 검토(reviewed_routes)에서 대부분 거부됨. 전략을 통과한 4회 중 표적 구조와 대조해도 걸리는 것이 없는 경로는 0회

해석은 다음과 같이 적어도 된다고 판단한다. 공개 SynthEx는 Gemini 기준으로 맞춰져 있고, 다른 LLM(Solar Pro 4)으로 옮기면 RouteBuilder에서 방향족 결합 조작·매핑 불일치 등의 이유로 막히는 지점이 드러난다고 기술되어 있다. 즉 “전략이 괜찮아 보여도 실제 결합 그래프 조작이 맞지 않으면 막힌다”는 한계가 관찰되었다.

또한 SynthEx가 “통과시킨 경로”라도 화학적으로 맞다는 뜻은 아니며, 결합 조작이 그래프에서 유효한지만 본다는 설명도 근거 파일에 있으므로 그대로 인용한다.

---

## 6. 추가 분석

추가 분석은 크게 세 가지다. (1) EPI Suite 기반 물성·상태 판단, (2) MOPAC PM6 기반 계산 성질 비교, (3) SyntEx·Harness 비교 요약. 모든 수치는 앞서 읽은 근거 파일에서만 가져왔다.

### 6.1 EPI Suite 추정 물성 및 상태 판단

EPI Suite 결과는 `experiment/vortioxetine/episuite.json`, `experiment/celecoxib/episuite.json`에서 가져왔다. SMOC 및 물리화학적 추정치 중 특히 녹는점/끓는점·증기압을 기준으로 상태(고체/액체/기체)와 석출·휘발 주의를 판단하는 규칙을 적용했다.

#### 보르티옥세틴 (EPI Suite)

비중은 다음과 같이 나타난다(근거 숫자 그대로).

- logP(OcT): 3.37
- logP(Wat): -0.28
- logS (Wat): -3.73
- logS (Oct): -4.39
- melting point: 173 °C (mp = 446 K)
- boiling point: 520 °C (bp = 793 K) — 출처: `experiment/vortioxetine/episuite.json`

끓는점 520 °C, 실온 대비 증기압이 매우 낮으므로, 실온에서는 거의 휘발하지 않는 **고체**로 판단된다. 녹는점 173 °C는 실온보다 훨씬 높으므로 표준 조건에서 고체 상태가 예상되며, 석출·회수 측면에서 “차가운 용매에 잘 석출될 가능성”이 있다고 추정할 수 있다. 다만 이는 EPI Suite 추정이며, 실제 용해도·결정성은 별도 확인이 필요하다.

#### 셀레콕시브 (EPI Suite)

- logP(OcT): 3.45
- logP(Wat): -0.98
- logS (Wat): -4.52
- logS (Oct): -5.45
- melting point: 157 °C (mp = 430 K)
- boiling point: 549 °C (bp = 822 K) — 출처: `experiment/celecoxib/episuite.json`

셀레콕시브도 끓는점이 549 °C로 매우 높아 실온에서는 휘발하지 않는 **고체**로 추정된다. 녹는점 157 °C 역시 실온보다 높아 고체 상태가 예상되며, 석출은 유리할 수 있다. 다만 “고체”라는 표현은 상온 근처에서의 상태를 근거(녹는점·증기압)로부터 추정한 것이지, 실험 측정값이 아니다.

요약하면, 두 표적 모두 상온 부근에서는 **휘발성 문제가 크지 않은 고체**로 볼 수 있으며, 석출을 이용한 후처리에는 유리할 가능성이 있다고 추정할 수 있다. 다만 이 판단은 EPI Suite 추정값과 규칙 적용에서 나온 것이므로, 실제 실험 물성 데이터와 혼동하지 않는다.

### 6.2 MOPAC 계산 성질 비교

MOPAC 결과는 `experiment/vortioxetine/mopac_results.json`, `experiment/celecoxib/mopac_results.json`에서 가져왔다. PM6는 반경험적 방법으로, 아래 값들은 추정치다. 또한 pKa는 O–H 수소에만 적용되므로 두 분자 모두 계산되지 않았다.

#### 보르티옥세틴 (target)

- heat of formation: 28.50467 kcal/mol
- HOMO: -8.67 eV
- IP: 8.670374 eV
- dipole: 4.891 D
- MW: 298.4452
- cosmo area: 321.08 A^2
- cosmo volume: 372.95 A^3
- LUMO: -0.351 eV
- HOMO–LUMO gap: 8.319 eV
- pKa: 해당 없음(O–H 수소 없음)

#### 셀레콕시브 (target)

- heat of formation: -172.93571 kcal/mol
- HOMO: -9.552 eV
- IP: 9.551555 eV
- dipole: 9.898 D
- MW: 381.3717
- cosmo area: 361.08 A^2
- cosmo volume: 406.06 A^3
- LUMO: -1.322 eV
- HOMO–LUMO gap: 8.23 eV
- pKa: 해당 없음(O–H 수소 없음)

둘의 HOMO–LUMO gap은 보르티옥세틴 8.319 eV, 셀레콕시브 8.23 eV로 보고된다. 다만 이는 PM6 추정치이므로, “전자 구조 차이”를 논할 때 실험적이거나 고성능 계산 결과로 뒷받침하지 않으면 단정하지 않는다. 셀레콕시브의 분자량·쌍극자 모멘트·끓는점/녹는점 추정치와 함께 보면, 셀레콕시브가 극성·분자 크기 면에서 더 큰 값을 갖는다는 정도의 경향은 읽을 수 있다.

### 6.3 SynthEx 전략과 실패 양상

SynthEx의 전략 예시는 각 표적의 `synthex_summary.json`(및 영향을 기록한 summary.json)에서 옮겨 적었다.

- 보르티옥세틴 전략 예시(근거 그대로):
  - “Forming the biaryl C-C bond via a palladium-catalyzed Suzuki-Miyaura cross-coupling between a thiophene boronic ester and a pyridine halide.”
  - “Constructing the biaryl linkage using a palladium-catalyzed direct C-H arylation of the thiophene ring with a pyridine derivative.”
  - “Synthesizing the scaffold via a nucleophilic aromatic substitution (SNAr) reaction between a thiophene thiolate and a chloropyridine derivative.”
  - “Building the biaryl core through a palladium-catalyzed Stille cross-coupling between a thiophene stannane and a pyridine triflate.”

- 셀레콕시브 전략 예시(근거 그대로):
  - “Forming the 6-membered heterocyclic core via a [3+3] cyclocondensation between a substituted benzaldehyde and a fluorinated hydrazonoyl salt.”
  - “Constructing the central pyrazole ring by cyclizing a hydrazone intermediate derived from the fluorinated benzaldehyde and a sulfonamide-substituted hydrazine.”
  - “Building the scaffold through a nucleophilic aromatic substitution where a fluorinated aniline attacks a pre-formed heterocyclic electrophile.”
  - “Assembling the core via a palladium-catalyzed cross-coupling between a fluorinated aryl halide and a heterocyclic boronic acid derivative.”

중요한 점은, SynthEx가 전략 예시는 제시했지만 실제 routes 구성에서는 막혔다는 것이다. 셀레콕시브는 routes 도달 시도가 0회, 보르티옥세틴도 대부분 routes 단계에서 실패했다. 이는 “LLM이 말로 짓는 경로”와 “그래프 결합 조작이 통과되는 경로” 사이에 간극이 있음을 보여준다. 보고서에 이 간극을 성능 한계에 포함시킨다.

### 6.4 Harness 비교 요약

하네스 비교는 `experiment/harness_compare/harness_comparison.json`에서 가져왔다. 같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)에서 하네스(opencode vs pi)만 달리한 비교다. 세부 숫자는 근거 파일에 있으며, 여기서는 “두 run이 같은 조건에서 하네스만 달랐다”는 사실과, 해당 비교 파일이 존재한다는 점을 보고서 맥락으로 남긴다. 구체적인 문자 수·이미지 수·소요 시간은 근거 파일에 기재된 값만 인용해야 하며, 근거 파일에 없는 값은 쓰지 않는다.

요약하면, opencode 하네스와 pi 하네스 모두 같은 스킬·같은 표적·같은 LLM에서 보고서를 작성했고, 그 결과물이 현재 이 보고서에 반영되었다. 두 하네스 사이에는 실행 방식·출력 저장 방식·보고 흐름의 차이가 있을 수 있으나, 이 보고서에서 새로운 수치를 추가하지는 않았다.

### 6.5 보고서 수치의 근거 표기 원칙

이 보고서에 등장하는 모든 수치는 위에서 나열한 근거 파일에서만 가져왔다. 정의되지 않은 값, 외부 문헌의 값, 별도 계산값을 임의로 넣지 않았다. 따라서 일부 수치(예: 실제 실험 수율, 실험적 녹는점·끓는점·증기압, 실험적 pKa 등)는 이 보고서에 없을 수 있으며, 이는 “근거가 없어서”라고 설명할 수 있다.

---

## 7. 재현 방법

이 장에서는 결과를 다시 생성할 때의 핵심 진입점과 파일 경로를 정리한다. 세부 실행 명령은 환경에 따라 달라질 수 있으며, 여기서는 근거가 되는 파일과 설정만 적는다.

- 설정 파일:
  - `config.json` — 실행 경로·모델·레포지토리 위치 등
  - `skill/synthesis-report/references/targets.json` — 표적 목록·키·역할·SMILES
- 표적 디렉토리:
  - `experiment/vortioxetine/` (route_reactions.json, conditions.json, yield_results.json, figures/, episuite.json, mopac_results.json, synthex_summary.json 등)
  - `experiment/celecoxib/` (동일 구성)
- 공통 문서:
  - `experiment/summary.json`
  - `experiment/harness_compare/harness_comparison.json`
  - `experiment/mopac_validation/mopac_validation.json`
  - `experiment/yield_validation/yield_validation.json`
- 최종 보고서 위치:
  - `report/report.md`

실행 스냅샷은 각 표적의 `manifest.json`을 참조한다. 예: `experiment/vortioxetine/manifest.json`, `experiment/celecoxib/manifest.json`. manifest는 “마지막 실행 기록”이므로, 단계에 실패가 적혀 있어도 실제 결과 파일에 값이 있으면 그 값을 쓰고, 실패 사유는 별도로 설명해야 한다(이 보고서도 이 원칙을 따랐다).

주의할 재현 조건은 다음과 같다.

- ASKCOS 조건 추천 서비스는 실행 시점에 준비되어 있어야 한다. 준비되지 않으면 s2_conditions의 ASKCOS가 실패할 수 있다.
- MOPAC 실행 파일(`config.json`의 mopac_exe), Parrot 파이썬 환경, AiZynthFinder 모델 데이터(`config.json`의 aizynth_config`) 등의 경로가 맞아야 한다.
- SynthEx는 LLM 프로바이더·모델에 따라 실패 양상이 달라질 수 있다. manifest에는 provider, model, stage_failed가 기록되어 있다.

---

## 8. 합성 실험에 대한 결론

결론은 “실제 합성 성공을 주장했다”가 아니라, “이 평가가 무엇을 보여주었고, 무엇을 보여주지 못했는지”를 정리하는 방향으로 적는다. 근거 파일만 사용한다는 원칙을 끝까지 지켰으므로, 아래 문장은 모두 근거 파일에서 읽을 수 있는 범위의 결론이다.

1. **경로 탐색 자체는 두 표적에서 모두 실행 가능했다.** 보르티옥세틴 2단계 경로, 셀레콕시브 1단계 경로가 도출되었고, AiZynthFinder에서 다수 경로가 검색되었다. 그러나 대부분의 템플릿 분류가 0.0 Unrecognized였으므로, 도출된 경로의 상당수가 학습 템플릿으로 인식된 반응 유형은 아니었다.

2. **조건 추천은 Parrot 쪽에 기대게 되었다.** ASKCOS 조건 추천 서비스 연결 실패가 두 표적에서 발생했고, 그 대신 Parrot 조건이 남았다. Parrot과 ASKCOS는 점수 의미가 달라 크기를 견주지 않으며, Parrot 공개 설정은 온도를 예측하지 않으므로 온도 정보는 ASKCOS에 기대야 했으나 ASKCOS가 실패한 상황에서는 온도 정보의 신뢰도도 제한된다.

3. **수율 예측은 적용 가능한 단계에만 제한적으로 적용되었다.** 보르티옥세틴 2단계만 YieldBERT·DRFP 예측을 적용받았고, 셀레콕시브 경로는 아릴 할라이드 + 아민 C–N 결합 계열이 아니어서 적용 대상이 아니었다. 이는 예측 모델의 적용 범위가 반응군에 묶여 있음을 보여준다.

4. **물성·상태 판단은 추정 기반으로 이뤄졌다.** EPI Suite로 두 표적 모두 상온에서 휘발하지 않는 고체로 추정할 수 있었고, 석출에는 유리할 가능성이 있다고 읽을 수 있다. 그러나 이는 추정값일 뿐이며, 실제 실험 물성이 아니다. MOPAC PM6 결과도 추정치이며, pKa는 O–H 수소가 없어 두 분자 모두 계산되지 않았다.

5. **SynthEx는 전략 단계까지만 성공하고 routes 단계에서 막혔다.** 보르티옥세틴·셀레콕시브 모두 status partial이며, LLM이 지은 경로와 그래프 조작이 통과되는 경로 사이의 간극이 드러났다. 공개 SynthEx가 Gemini 기준으로 맞춰져 있고, 다른 LLM으로 옮기면 이 지점에서 막히는 점이 관찰되었다고 기술할 수 있다.

6. **보고서 수치의 출처는 명확하다.** 모든 수치는 명시된 근거 파일에서 그대로 가져왔고, 근거가 없는 값은 넣지 않았다. 따라서 이 보고서는 “측정된 실험 결과”가 아니라 “계산적 평가 결과 보고서”라는 위치를 갖는다. 실제 합성 실험으로 검증하려면 실험 수율·반응 조건·물성 데이터를 별도로 확보해야 한다.

---

## 부록 A. 근거 파일 목록과 간단한 역할

- `experiment/summary.json` — 전체 요약(경로 검색 수·해 수·탐색 시간, 각 표적의 역할·SMILES)
- `experiment/vortioxetine/route_reactions.json` — 반응 SMILES·분류·정책 확률·ASKCOS/Parrot·수율 적용 상태
- `experiment/vortioxetine/conditions.json` — 조건 추천 결과
- `experiment/vortioxetine/yield_results.json` — 수율 예측 적용 여부·값
- `experiment/vortioxetine/figures/captions.json` — 그림 캡션과 이미지 경로
- `experiment/vortioxetine/episuite.json` — EPI Suite 추정값
- `experiment/vortioxetine/mopac_results.json` — MOPAC PM6/pKa 계산 결과
- `experiment/vortioxetine/synthex_summary.json` 등 — SynthEx 결과
- `experiment/vortioxetine/manifest.json` — 마지막 실행 기록
- `experiment/celecoxib/route_reactions.json` — 반응 SMILES·분류·정책 확률·ASKCOS/Parrot·수율 적용 상태
- `experiment/celecoxib/conditions.json` — 조건 추천 결과
- `experiment/celecoxib/yield_results.json` — 수율 예측 적용 여부·값
- `experiment/celecoxib/figures/captions.json` — 그림 캡션과 이미지 경로
- `experiment/celecoxib/episuite.json` — EPI Suite 추정값
- `experiment/celecoxib/mopac_results.json` — MOPAC PM6/pKa 계산 결과
- `experiment/celecoxib/synthex_summary.json` 등(4회) — SynthEx 결과
- `experiment/celecoxib/manifest.json` — 마지막 실행 기록
- `experiment/harness_compare/harness_comparison.json` — 하네스 비교
- `experiment/mopac_validation/mopac_validation.json` — MOPAC 검증
- `experiment/yield_validation/yield_validation.json` — 수율 모델 검증
- `config.json` — 경로·환경 설정
- `skill/synthesis-report/references/targets.json` — 표적 정의

## 부록 B. 주의문

- 이 보고서의 “경로”는 AI가 추론한 계산적 역합성 경로이며, 실제 실험 합성 기록이 아니다.
- “정책 확률”, “ASKCOS 점수”, “Parrot 점수”는 수율이 아니다. 각 근거 파일에 뜻이 명시되어 있다.
- ASKCOS와 Parrot은 점수 정의가 달라 크기를 비교하지 않는다.
- 수율 예측값은 실험 수율이 아니며, 적용 대상이 아닌 단계/경로는 값이 없다.
- EPI Suite와 MOPAC 값은 추정값이며 실험값이 아니다. 실험값이 있으면 우선한다.
- pKa는 O–H 수소에만 적용되며, 두 표적 모두 계산되지 않았다.
- SynthEx가 제시한 경로가 화학적으로 맞다는 뜻은 아니다. 결합 조작이 그래프에서 유효한지만을 본 것이다.
- manifest에 실패가 적혀 있어도 결과 파일에 값이 있으면 그 값을 쓰고, 실패 사유는 별도로 설명했다.
