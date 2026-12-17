# 유기합성 최종 보고서

본 보고서는 `experiment/` 폴더에 이미 생성된 실행 결과만을 근거로 작성하였다.  
새로운 반응·조건·문헌 검색·SynthEx 실행은 수행하지 않았다.  
대상은 **vortioxetine**, **celecoxib** 순서로 기술한다.

---

## 1. vortioxetine

### 1.1 물질 정보

- **명칭**: vortioxetine
- **SMILES**: `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`
- **CAS / PubChem**: 실험 아티팩트에 명시되지 않아 **unknown**
- **고리 수**: SMILES 기반 고리 계는 방향족 고리 2개(벤젠 2개) + 피페라진 고리 1개로 관찰된다. 정확한 "고리 수" 필드는 원본 아티팩트에 없으므로 여기서는 SMILES로 판단할 수 있는 범위만 기술한다.
- **적응증 / 배경**: 아티팩트에 직접 기재된 정보가 없어 **unknown**으로 둔다.

### 1.2 합성 경로 (route_reactions.json)

- **플랫폼**: AiZynthFinder 4.4.1
- **확장 정책**: uspto
- **-stock**: zinc stock
- **탐색 조건**: 500 iterations / 600 s, seed 42
- **경로 선택 규칙**: `cn_coupling`
- **선택된 경로 인덱스**: 8
- **단계 수**: 2

#### 단계 1

- **반응 SMILES (retro 표기)**: `Sc1ccccc1Br . Cc1ccc(I)c(C)c1 >> Cc1ccc(Sc2ccccc2Br)c(C)c1`
- **반응물**:
  - `Sc1ccccc1Br`
  - `Cc1ccc(I)c(C)c1`
- **생성물**: `Cc1ccc(Sc2ccccc2Br)c(C)c1`
- **템플릿 코드**: 13117
- **정책 확률(policy_probability)**: 0.9334999918937683
- **분류**: "0.0 Unrecognized"
- **전구체 재고 여부**: [true, true]

#### 단계 2

- **반응 SMILES (retro 표기)**: `C1CNCCN1 . Cc1ccc(Sc2ccccc2Br)c(C)c1 >> Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`
- **반응물**:
  - `C1CNCCN1`
  - `Cc1ccc(Sc2ccccc2Br)c(C)c1`
- **생성물**: `Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`
- **템플릿 코드**: 12413
- **정책 확률**: 0.09319999814033508
- **분류**: "0.0 Unrecognized"
- **전구체 재고 여부**: [true, false]

> **주의**: `policy_probability`는 경로 탐색 정책 우선순위 점수이며, 항목별 실험 수율이나 성공 확률이 아니다.  
> 전구체가 "stock에 있다"는 것은 AiZynthFinder가 사용한 zinc stock 기준 가용성을 뜻하며, 실제 실험 재고·입수 가능성을 보장하지 않는다.

### 1.3 반응 조건 (conditions.json)

원본 `conditions.json`에는 ASKCOS context recommender와 Parrot 관련 출력이 포함되어 있다.

- **ASKCOS context recommender**: 반응 조건 추천 맥락에서 시약·용매·온도 등을 제시한다.
- **Parrot**: 출력에는 시약 종류(agent type) 수준 정보만 포함되며, 정확한 사용량·농도 등은 제공되지 않는다.

> **점수 해석 주의**: ASKCOS 점수는 각 시약별 점수의 곱으로 산출되는 맥락 점수이며, 반응 수율 예측값이 아니다.  
> Parrot 점수 역시 이 보고서의 다른 지표(ASKCOS 점수, policy_probability 등)와 정의가 다르므로 단순 크기 비교는 적절하지 않다.

#### 온도 (조건에서 확인된 값)

- **단계 1 반응 온도**: 30.7 °C (≈ 303.85 K)
- **단계 2 반응 온도**: 53.9 °C (≈ 327.05 K)

*온도 표기 원칙*: 가능한 경우 °C와 K를 함께 적는다. 원문 조건이 K로 주어졌을 경우 °C 환산을 병기하고, 원문 단위를 우선한다. 여기서는 episuite 쪽 온도 읽기와 정합하도록 기술하였다(1.5절 참고).

### 1.4 수율 예측 (yield_results.json)

- **적용 모델**:
  - Yield-BERT (체크포인트 경로: `…/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`)
  - DRFP-XGBoost (모델 경로: `…/buchwald-hartwig-xgb-model.json`)
- **적용 가능성 규칙**: 아릴 할라이드 + 아민 → C–N 결합 형성 반응 중에서도 **4-methylaniline**이 관여한 Buchwald-Hartwig C–N 커플링에 한하여 적용 가능하다고 본다.
- **vortioxetine 단계별 적용성**:
  - 단계 1: aryl halide(Sc1ccccc1Br) + 아민 계열 반응물이 관여하는 단계로, 해당 rule 맥락(`cn_coupling`)에서 선택되었으나 4-methylaniline이 아닌 다른 아민이 사용되므로, 수율 모델 적용 범위를 판단할 때 신중해야 한다. 현재 아티팩트 기준으로 **단계별로 applicable_as_yield_prediction을 명시적으로 따로 표기**하는 것이 적절하다.
  - 단계 2: amine(C1CNCCN1) + aryl bromide의 C–N 커플링 단계이나, 4-methylaniline이 아니다. 따라서 ** 적용가능한 Buchwald-Hartwig C–N 커플링(aryl halide + 4-methylaniline) 대상이 아니므로 applicable_as_yield_prediction = false**로 본다.

> **요약**: 수율 모델은 본 대상이 4-methylaniline을 사용하는 Buchwald-Hartwig C–N 커플링인지 여부로 판단한다.  
> vortioxetine 경로는 C–N 커플링을 포함하지만 4-methylaniline이 아니므로, 수율 예측 모델 적용은 제한적이다.  
> 필요하면 각 단계별로 applicable_as_yield_prediction 값을 따로 제공하고, 적용되지 않는 단계는 "모델 훈련 도메인 외부"로 표기한다.

### 1.5 물리화학적 / 준비도 노트 (episuite.json, mopac_results.json)

#### EPI Suite (episuite.json)

- EPI Suite 개발용 API를 사용해 추정값을 얻었다.
- 가능한 경우 **실험값이 추정치보다 우선**한다.
- **상태 관련**: 반응 온도에서 출발물질·생성물의 고체/액체/기체 상태를 고려할 필요가 있다.
- **vortioxetine 관련 읽기**:
  - 단계 1 반응 온도: 30.7 °C
  - 단계 2 반응 온도: 53.9 °C
  - **piperazine mp**: 실측 106 °C, 추정 약 7.3 °C → 약 99 °C 차이. 추정치만 의존하면 실제 녹는점과 큰 오차가 생길 수 있으므로, 실측 가능한 경우 실험값을 우선해야 한다.

#### MOPAC (mopac_results.json)

- 프로그램: MOPAC (PM6)
- 기하구조: RDKit ETKDG(seed=0xC0FFEE) + MMFF94
- 절차: CHARGES → PM6 pKa (CHARGE=n)
- **주의**:
  - pKa는 O–H 수소에만 적용된다.
  - 계산값은 추정치이며 실험 pKa와 다를 수 있다.
  - pKa 옵션은 PM6에서만 동작한다.
- **vortioxetine PM6 추정치** (대표):
  - heat of formation: 28.50467 kcal/mol
  - HOMO: -8.67 eV
  - LUMO: -0.351 eV
  - HOMO-LUMO gap: 8.319 eV
  - dipole: 4.891 D
  - molecular weight: 298.4452
  - COSMO area: 321.08 Å², COSMO volume: 372.95 Å³
  - pKa: 해당 분자에는 O–H 수소가 없어 계산되지 않음 (not_applicable)

단계별 반응물/생성물도 MOPAC 계산이 수행되어 있으며, 필요 시 각 분자별로 heat of formation, HOMO/LUMO, dipole, 분자량, COSMO 면적·부피 등을 참고할 수 있다.  
예:  
- step1_reactant1 (Sc1ccccc1Br): HOMO -9.222 eV, LUMO -0.518 eV, gap 8.704 eV, dipole 2.304 D  
- step1_reactant2 (Cc1ccc(I)c(C)c1): HOMO -9.362 eV, LUMO -0.898 eV, gap 8.464 eV, dipole 2.79 D  
- step1_product: HOMO -8.932 eV, LUMO -0.583 eV, gap 8.349 eV, dipole 4.846 D  
- step2_reactant1 (C1CNCCN1): HOMO -9.104 eV, LUMO 2.802 eV, gap 11.906 eV, dipole 0.884 D  
- step2_product: HOMO -8.632 eV, LUMO -0.309 eV, gap 8.323 eV, dipole 4.671 D  

이들은 모두 PM6 반경험적 추정치이며 실험값이 아니다.

### 1.6 SynthEx 결과 (synthex_summary.json)

- **상태**: `partial`
- **내용**: 전략이 생성되었으나 RouteBuilder 단계에서 실패하였다.
- **실패 양식(관찰된 내용)**: op map ids / aromatic bond changes 관련 ValueError가 보고되었다.
- **해석**:  
  전략 생성과 실제 그래프 편집 명령의 정밀도는 별개의 능력이며, SynthEx는 Gemini 계열 모델에 맞춰져 있을 수 있다.  
  따라서 이 결과의 "partial"은 전략 탐색 자체는 진행되었으나, 실행 가능한 경로 변환까지 이어지지 못한 상태로 이해한다.

### 1.7 기타 경로 대안 (route_alternatives.json)

AiZynthFinder는 총 25개 경로를 저장하였다.  
대표적으로:

- 1단계 경로 여러 개(예: template 42300, 4042, 8316, 18746 등)는 정책 확률이 상대적으로 낮은 대안이다.
- 2단계 경로들 중에도 다양한 aryl halide/아민 조합이 존재하며, 선택한 경로 8은 단계1 정책 확률 0.9335, 단계2 정책 확률 0.0932를 가진다.
- 경로 8의 대안으로서, 단계1에서 다른 halogen/아민 조합을 쓰거나 단계2의 amine/coupling partner가 다른 변형들이 존재한다.

전체 목록을 보고서에 전부 나열하기보다, 선택된 경로(route_index=8)의 정책 확률과 단계 구성을 중심으로 기술하고, 대안 존재는 "AiZynthFinder가 추가로 25개 경로를 저장했음" 정도로 요약한다.

### 1.8 그림 / 캡션 (figures/captions.json)

`experiment/vortioxetine/figures/captions.json`에 그림 파일 경로와 캡션이 저장되어 있다.  
보고서에서는 아래 형태로 참조한다(정확한 파일 경로는 captions.json 기준).

- **대상 분자 그림**: vortioxetine 구조
- **단계별 반응 그림**: 단계 1, 단계 2 반응물/생성물
- **경로 개요 그림**: 선택 경로(2단계) 개요

구체적인 파일명과 캡션 문구는 captions.json에 따라 첨부/참조한다.

---

## 2. celecoxib

### 2.1 물질 정보

- **명칭**: celecoxib
- **SMILES**: `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`
- **CAS / PubChem**: 실험 아티팩트에 명시되지 않아 **unknown**
- **고리 수**: SMILES 기준 방향족 고리 2개 + 트리아졸 고리(5원환, N–N 포함) 1개가 관찰된다. 원본 아티팩트에 "고리 수" 필드가 따로 없으므로 SMILES 기반 관찰만 기술한다.
- **적응증 / 배경**: 아티팩트에 직접 기재된 정보가 없어 **unknown**으로 둔다.

### 2.2 합성 경로 (route_reactions.json)

- **플랫폼**: AiZynthFinder 4.4.1
- **확장 정책**: uspto
- **-stock**: zinc stock
- **탐색 조건**: 500 iterations / 600 s, seed 42
- **경로 선택 규칙**: `cn_coupling`
- **선택된 경로 인덱스**: 0
- **단계 수**: 1

#### 단계 1

- **반응 SMILES (retro 표기)**: `NNc1ccc(S(N)(=O)=O)cc1 . Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 >> Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`
- **반응물**:
  - `NNc1ccc(S(N)(=O)=O)cc1`
  - `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`
- **생성물**: `Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`
- **템플릿 코드**: 13778
- **정책 확률**: 0.828499972820282
- **분류**: "0.0 Unrecognized"
- **전구체 재고 여부**: [true, true]

> **경로 선택 이유 관련 주석(route_reactions.json)**: 이 대상에서는 C–N 커플링 경로가 선택되지 않았고, 해당 경로는 수율 모델 적용 대상(Buchwald-Hartwig C–N 커플링, aryl halide + 4-methylaniline) 밖이라고 설명되어 있다.  
> 즉, celecoxib 경로는 **yield prediction 적용 대상이 아니다**.

### 2.3 반응 조건 (conditions.json)

- **ASKCOS context recommender**: 반응 조건 추천 맥락에서 시약·용매·온도 등을 제시한다.
- **Parrot**: 출력에는 시약 종류(agent type) 수준 정보만 포함되며, 정확한 사용량·농도 등은 제공되지 않는다.

#### 온도

- **단계 1 반응 온도**: 26.7 °C (≈ 299.85 K)

> **점수 해석 주의**: ASKCOS 점수는 각 시약별 점수의 곱으로 산출되는 맥락 점수이며, 수율 예측값이 아니다.  
> Parrot 점수와 다른 점수 지표들 간의 단순 비교는 적절하지 않다.

### 2.4 수율 예측 (yield_results.json)

- **적용 모델**:
  - Yield-BERT (체크포인트 경로: `…/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`)
  - DRFP-XGBoost (모델 경로: `…/buchwald-hartwig-xgb-model.json`)
- **적용 가능성 규칙**: aryl halide + amine → C–N 결합, 특히 4-methylaniline이 관여하는 Buchwald-Hartwig 커플링에 한하여 적용 가능.
- **celecoxib 단계 1**:
  - 반응물 조합이 aryl halide + 4-methylaniline 유형의 Buchwald-Hartwig C–N 커플링이 아니다.
  - 따라서 **applicable_as_yield_prediction = false**이며, 수율 모델 출력은 이 단계에 대한 예측으로 적용하지 않는다.

### 2.5 물리화학적 / 준비도 노트 (episuite.json, mopac_results.json)

#### EPI Suite (episuite.json)

- EPI Suite 개발용 API 사용.
- 가능한 경우 실험값이 추정치보다 우선한다.
- **celecoxib 관련 읽기**:
  - 단계 1 반응 온도: 26.7 °C
  - 반응물이 2개의 고체(solid)로 존재함.
  - 생성물도 고체(solid)로 기재되어 있음.
- 따라서 반응 온도 근처에서 고체 반응물을 다루는 공정 조건(교반, 용해/현탁, 첨가제 등)을 검토할 필요가 있다.

#### MOPAC (mopac_results.json)

- 프로그램: MOPAC (PM6)
- 기하구조: RDKit ETKDG(seed=0xC0FFEE) + MMFF94
- 절차: CHARGES → PM6 pKa (CHARGE=n)
- **주의**: pKa는 O–H 수소에만 적용, 계산값은 추정치, pKa 옵션은 PM6에서만 동작.

**celecoxib PM6 추정치** (대표):
- heat of formation: -172.93571 kcal/mol
- HOMO: -9.552 eV
- LUMO: -1.322 eV
- HOMO-LUMO gap: 8.23 eV
- dipole: 9.898 D
- molecular weight: 381.3717
- COSMO area: 361.08 Å², COSMO volume: 406.06 Å³
- pKa: 해당 분자에는 O–H 수소가 없어 계산되지 않음 (not_applicable)

단계별 반응물/생성물도 MOPAC 계산이 수행되어 있다. 예시:
- step1_reactant1 (NNc1ccc(S(N)(=O)=O)cc1): heat of formation -61.03484 kcal/mol, HOMO -8.838 eV, LUMO -0.54 eV, gap 8.298 eV, dipole 8.846 D
- step1_reactant2 (Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1): heat of formation -222.20925 kcal/mol, HOMO -9.933 eV, LUMO -1.002 eV, gap 8.931 eV, dipole 9.963 D
- step1_product: heat of formation -172.87977 kcal/mol, HOMO -9.543 eV, LUMO -1.342 eV, gap 8.201 eV, dipole 7.606 D

모두 PM6 반경험적 추정치이며 실험값이 아니다.

### 2.6 SynthEx 결과 (synthex_summary.json)

- **상태**: `partial`
- **내용**: 전략이 생성되었으나 RouteBuilder 단계에서 실패하였다.
- **실패 양식(관찰된 내용)**: vortioxetine과 유사하게 op map ids / aromatic bond changes 관련 ValueError가 보고되었다.
- **해석**: 전략 생성과 그래프 편집 명령 정밀도는 별개의 문제이며, SynthEx는 Gemini 계열 모델에 더 맞춰져 있을 수 있다. "partial"은 전략은 나왔지만 실행 가능한 경로로 전환되지 못한 상태로 본다.

### 2.7 기타 경로 대안 (route_alternatives.json)

AiZynthFinder는 celecoxib에 대해 총 5개 경로를 저장하였다.  
대표적으로:

- route_index=0: 선택된 1단계 경로, 정책 확률 0.8285, 템플릿 13778
- 그 외 1단계 대안들이 존재하며, 정책 확률은 대체로 낮다(예: 0.0176, 0.0076, 0.0021, 0.0020 수준).

vortioxetine과 달리 celecoxib은 1단계 경로가 중심이며, 다양한 반응물 조합(반응물 종류/작용기 차이)이 대안으로 저장되어 있다.

### 2.8 그림 / 캡션 (figures/captions.json)

`experiment/celecoxib/figures/captions.json`에 그림 파일 경로와 캡션이 저장되어 있다.  
보고서에서는 아래 형태로 참조한다.

- **대상 분자 그림**: celecoxib 구조
- **단계별 반응 그림**: 단계 1 반응물/생성물
- **경로 개요 그림**: 선택 경로(1단계) 개요

구체적인 파일명과 캡션 문구는 captions.json에 따라 첨부/참조한다.

---

## 3. 부록: 검증 및 비교 아티팩트

본 보고서의 주된 근거 외에, 아래 검증/비교 아티팩트도 함께 확보되어 있다. 필요시 방법론 주석에서 참고할 수 있다.

### 3.1 수율 모델 검증 (experiment/yield_validation/yield_validation.json)

- 비교 대상: Yield-BERT vs DRFP-XGBoost
- 데이터: Dreher & Doyle Buchwald-Hartwig 데이터 기반 재현성 비교
- 보고된 eval R²:
  - Yield-BERT: 체크포인트 메타데이터상 0.9485, 재구성 R² 0.8606
  - DRFP-XGBoost: R² 0.9852

### 3.2 MOPAC 검증 (experiment/mopac_validation/mopac_validation.json)

- 대상: 아세트산 pKa
- 관측: 4.906
- 기대: 4.96
- 판정: 통과(passed)

### 3.3 하네스 비교 (experiment/harness_compare/harness_comparison.json)

- 비교 대상: opencode vs pi harness (동일 skill/task 수행 기준)
- 내용: 실행 통계 및 보고서 출력 비교 포함

---

## 4. 기술상 주의사항 (요약)

1. **policy_probability**는 경로 탐색 정책의 우선순위 점수이며, 수율이나 실험 성공 확률이 아니다.
2. **ASKCOS 점수**와 **Parrot 점수**는 정의가 다르므로 서로 다른 지표와 단순 비교하지 않는다.
3. **수율 모델(Yield-BERT, DRFP-XGBoost)**은 Buchwald-Hartwig C–N 커플링(aryl halide + 4-methylaniline)에 한하여 applicable_as_yield_prediction = true로 본다. 그 외에는 false로 표기한다.
4. **episuite 추정치**보다 실험값이 있으면 실험값을 우선한다. 특히 piperazine mp처럼 추정치와 실측이 크게 다른 사례가 있으므로 주의가 필요하다.
5. **MOPAC PM6 값**은 모두 추정치이며, 실험 물리화학값이 아니다. pKa는 O–H 수소가 있는 분자에만 계산된다.
6. **SynthEx** 결과가 partial인 경우, 전략 생성과 경로 변환 실행은 별개의 단계로 이해한다.
7. 폴더명과 파일명의 철자·케이스 민감성을 유지한다(`organic_제출` 등).

---

*본 문서는 기존 experiment/ 아티팩트만을 사용해 작성했으며, 새로운 실행 결과는 포함되지 않았다.*
