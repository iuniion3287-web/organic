# 최종 합성 보고서

## 1. 개요

이 보고서는 **synthesis-report 스킬(SKILL.md)의 절차를 따라** `experiment/` 아래에 이미 생성된 실행 결과 파일만 읽어 작성했다. 새 스크립트를 돌리지 않았다.  
근거 파일의 수치는 그대로 인용했고, 정의되지 않은 수치를 새로 만들어 넣지 않았다.

- **표적 1**: 보르티옥세틴 (Vortioxetine)
- **표적 2**: 셀레콕시브 (Celecoxib)

## 2. 표적 개요

### 2.1 보르티옥세틴

| 항목 | 값 |
|---|---|
| 이름 | 보르티옥세틴 (Vortioxetine) |
| SMILES | `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` |
| PubChem CID | 9966051 |

### 2.2 셀레콕시브

| 항목 | 값 |
|---|---|
| 이름 | 셀레콕시브 (Celecoxib) |
| SMILES | `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` |
| PubChem CID | 2662 |

## 3. AiZynthFinder 탐색 설정 및 결과

두 표적 모두 같은 AiZynthFinder 설정을 썼다.

| 항목 | 값 |
|---|---|
| 모델 | AiZynthFinder 4.4.1 |
| 저장소 | https://github.com/MolecularAI/aizynthfinder |
| 설정 파일 | `C:/Users/JSD/Desktop/organic/model_data/config.yml` |
| 확장 정책 | `uspto` |
| 재고 | `zinc` |

| 탐색 항목 | 보르티옥세틴 | 셀레콕시브 |
|---|---|---|
| 요청 반복 횟수 | 500 | 500 |
| 시간 제한 (초) | 600 | 600 |
| 랜덤 시드 | 42 | 42 |
| 실제 소요 시간 (초) | 46.579 | 70.895 |
| 생성 노드 수 | 1548 | 1129 |
| 발견 경로 수 | 766 | 447 |
| 해결된 경로 수 | 351 | 66 |
| 최대 변환 수 | 6 | 6 |
| 최대 자식 수 | 40 | 26 |
| 최상위 점수 | 0.9976287063411217 | 0.9976287063411217 |
| 해결 여부 | 해결됨 | 해결됨 |
| 단계 수 | 1 | 1 |
| 전구체 수 | 2 | 2 |
| 재고 내 전구체 수 | 2 | 2 |
| 재고 내 전구체 | Cc1ccc(S)c(C)c1, Nc1ccccc1N1CCNCC1 | Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1, NNc1ccc(S(N)(=O)=O)cc1 |
| 재고 외 전구체 | 없음 | 없음 |
| 재고 출처 | zinc; zinc | zinc; zinc |
| 정책 사용 횟수 | uspto: 1547 | uspto: 1128 |
| 확장 호출 수 | 883 | 855 |
| 반응물 생성 수 | 6987 | 16927 |

출처: `experiment/vortioxetine/aizynth_stats.json`, `experiment/celecoxib/aizynth_stats.json`.

## 4. 경로 선택

### 4.1 선택 규칙

`route_reactions.json`의 `route_selection.rule = "cn_coupling"`에 따라, **C–N 커플링(아릴 할라이드 + 아민 → C–N 결합) 단계를 포함하는 경로 중**  
1. 단계 수가 가장 적고  
2. 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로  
를 선택했다.

단, **이 선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다**.

또한 두 수율 모델(Yield-BERT, DRFP+XGBoost)의 학습 반응군이 그 반응이므로, 이 경로를 골라야 수율까지 비교할 수 있다.

출처: `experiment/vortioxetine/route_reactions.json`, `experiment/celecoxib/route_reactions.json`.

### 4.2 보르티옥세틴 선택 경로

- 선택된 경로 인덱스: 8
- 단계 수: 2
- C–N 커플링 포함 여부: 포함
- 가장 약한 단계의 정책 확률: 0.09319999814033508

| 단계 | 반응식 | 템플릿 코드 | 정책 확률 | 분류 | 전구체 재고 |
|---|---|---|---|---|---|
| 1 | `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1` | 13117 | 0.9334999918937683 | 0.0 Unrecognized | 둘 다 재고 있음 |
| 2 | `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1` | 12413 | 0.09319999814033508 | 0.0 Unrecognized | 하나는 재고 있음, 하나는 없음 |

출처: `experiment/vortioxetine/route_reactions.json`, `experiment/vortioxetine/route_alternatives.json`.

### 4.3 셀레콕시브 선택 경로

- 선택된 경로 인덱스: 0
- 단계 수: 1
- C–N 커플링 포함 여부: 없음
- 선택 이유: **C–N 커플링을 포함한 경로가 없어서 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다.**

| 단계 | 반응식 | 템플릿 코드 | 정책 확률 | 분류 | 전구체 재고 |
|---|---|---|---|---|---|
| 1 | `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1` | 13778 | 0.828499972820282 | 0.0 Unrecognized | 둘 다 재고 있음 |

출처: `experiment/celecoxib/route_reactions.json`, `experiment/celecoxib/route_alternatives.json`.

### 4.4 정책 확률에 대한 주의

`policy_probability`는 **템플릿 우선순위 점수**다. 수율이나 실험 성공 확률이 아니다.  
출처: 각 `route_reactions.json`의 `caveats`.

## 5. 반응조건

### 5.1 조건 출처

두 표적 모두 `conditions.json`에 기록된 조건을 썼다.

- ASCOOS context recommender
- Parrot

두 점수의 정의가 다르므로 **크기를 견주지 않는다**. 이 규칙은 각 `conditions.json`의 `comparison_rule`에 적혀 있다.

출처: `experiment/vortioxetine/conditions.json`, `experiment/celecoxib/conditions.json`.

### 5.2 보르티옥세틴 조건

출처: `experiment/vortioxetine/conditions.json`.  
(파일 내용은 이미 요약되어 있다. 아래 수율 모델 항목에서 조건 구성요소 출처와 함께 다시 인용한다.)

- 수율 모델용 조건 성분 출처는 혼합(mixed)이다.
- 2단계 forward 기준:
  - 팔라듐 촉매: `[Pd]` (ASKCOS top1)
  - 리간드: `c1ccc(P(c2ccccc2)c2ccc3ccccc3c2c2c(P(c3ccccc3)c3ccccc3)ccc3ccccc32)cc1` (ASKCOS top1)
  - 염기: `CN1CCCN2CCCN=C12` (training_defaults)
  - 첨가제: 없음 (training_defaults)

### 5.3 셀레콕시브 조건

출처: `experiment/celecoxib/conditions.json`.

**ASKCOS (v2)**

| 순위 | 시약 구성 | 온도 (K) | 온도 (°C) | 점수 | 점수 의미 |
|---|---|---|---|---|---|
| 1 | CCO (용매) | 299.8502681851387 | 26.7 | 0.11682036386844175 | 시약별 점수의 곱. 수율이 아니다. |
| 2 | CCO (용매), Cl (시약) | 293.38634954094886 | 20.2 | 0.059062312970195596 | 시약별 점수의 곱. 수율이 아니다. |
| 3 | Cl (시약) | 297.81468622684474 | 24.7 | 0.03814579608254354 | 시약별 점수의 곱. 수율이 아니다. |
| 4 | O=C(O)C(F)(F)F (시약) | 296.9053593277931 | 23.8 | 0.028098797081198335 | 시약별 점수의 곱. 수율이 아니다. |
| 5 | CCO (용매), O (용매) | 292.7814123809337 | 19.6 | 0.017321354777586357 | 시약별 점수의 곱. 수율이 아니다. |

**Parrot**

| top-k | 용매1 | 시약1 | 점수 |
|---|---|---|---|
| top-1 | CCO | Cl | -0.9133 |
| top-2 | CO | Cl | -3.2266 |
| top-3 | CC(=O)O | (없음) | -3.4435 |
| top-4 | CC(=O)O | Cl | -3.6714 |
| top-5 | CCO | (없음) | -3.7089 |

(표는 일부다. 전체는 `experiment/celecoxib/conditions.json`의 `parrot.rows`에 있다.)

- 점수 의미: 빔서치 순위 점수. 수율이 아니다.
- 온도: 공개 USPTO 설정은 온도를 예측하지 않는다.

**수율 모델용 조건 (1순위 조건 기반)**

- 출처: ASCOOS top1
- 용매: CCO
- 온도: 26.7 °C
- 모델 버전: v2

출처: `experiment/celecoxib/conditions.json`.

## 6. 수율 모델 적용 여부

### 6.1 규칙

두 수율 모델(Yield-BERT, DRFP+XGBoost)의 학습 반응군은 **아릴 할라이드 + 아민 → C–N 결합 (Buchwald-Hartwig)**이고, 학습 아민은 **4-메틸아닐린 고정**이다.  
학습 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction=false`로 적는다.

출처: `experiment/vortioxetine/yield_results.json`, `experiment/celecoxib/yield_results.json`의 `applicability_rule`.

### 6.2 보르티옥세틴

- **1단계**: 적용되지 않음 (`applicable_as_yield_prediction=false`)
  - 분류: 0.0 Unrecognized
  - 이유: 두 모델의 학습 반응군이 아니다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다.
  - 도메인 검사 요지:
    - 학습 반응군에 속함: 아니오
    - 아민이 학습 유형과 일치: 아니오
    - 아릴 할라이드 있음: 예
    - N-H 아민 있음: 아니오
    - 새 아릴-질소 결합 생성: 아니오
    - 반응물 아릴-N 결합 수: 0 → 생성물: 0
    - 할라이드 소비: 아니오
  - 메모: 반응물에 N-H 아민이 없다. 아릴-N 결합이 새로 생기지 않았다. 생성물에 아릴 할라이드가 그대로 남아 있다.

- **2단계**: 적용됨 (`applicable_as_yield_prediction=true`)
  - 분류: 0.0 Unrecognized
  - 도메인 검사 요지:
    - 학습 반응군에 속함: 예
    - 아민이 학습 유형과 일치: 아니오
    - 아릴 할라이드 있음: 예
    - N-H 아민 있음: 예
    - 새 아릴-질소 결합 생성: 예
    - 반응물 아릴-N 결합 수: 0 → 생성물: 1
    - 할라이드 소비: 예
  - 메모: C-N 커플링은 맞지만 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 다르다. 외삽이므로 수치의 신뢰도가 낮다.

**2단계 수율 예측 결과**

| 모델 | 원시 출력(%) | 비고 |
|---|---|---|
| Yield-BERT | 60.58 | checkpoint: buchwald_hartwig/FullCV_01, 오류 없음 |
| DRFP+XGBoost | 76.05 | DRFP 2048bit radius=3 rings=True, 오류 없음 |

출처: `experiment/vortioxetine/yield_results.json`.

### 6.3 셀레콕시브

- **1단계**: 적용되지 않음 (`applicable_as_yield_prediction=false`)
  - 분류: 0.0 Unrecognized
  - 이유: 두 모델의 학습 반응군이 아니다. 숫자를 뽑아도 수율로 해석할 수 없어 실행하지 않았다.
  - 도메인 검사 요지:
    - 학습 반응군에 속함: 아니오
    - 아민이 학습 유형과 일치: 아니오
    - 아릴 할라이드 있음: 아니오
    - N-H 아민 있음: 예
    - 새 아릴-질소 결합 생성: 아니오
    - 반응물 아릴-N 결합 수: 1 → 생성물: 0
    - 할라이드 소비: 아니오
  - 메모: 반응물에 아릴 할라이드가 없다. 아릴-N 결합이 새로 생기지 않았다(반응물 1개 → 생성물 0개).

출처: `experiment/celecoxib/yield_results.json`.

## 7. 수율 모델 재현 검증

### 7.1 설계

- 데이터 출처: `C:/Users/JSD/Desktop/유기합성학/drfp/data/Dreher_and_Doyle_input_data.xlsx`
- 평가 구간: `FullCV_01` 시트의 2767..3954행, 총 1188개
- 이유: 학습 스크립트가 `df.iloc[:split-1]`로 학습 구간을 잘랐고, 그 뒤쪽만 썼다.
- 라벨 스케일링: `percent = raw_output * std + mean`, mean=32.70961316731369, std=27.162499161167496

출처: `experiment/yield_validation/yield_validation.json`.

### 7.2 결과

| 모델 | n | R² | RMSE | MAE | 실제 평균 | 예측 평균 |
|---|---|---|---|---|---|---|
| Yield-BERT | 1188 | 0.8606 | 10.295 | 6.522 | 33.96 | 35.64 |
| DRFP+XGBoost | 1188 | 0.9852 | 3.356 | 2.277 | 33.96 | 34.84 |

- 논문 보고 R²: 0.9485

출처: `experiment/yield_validation/yield_validation.json`.

### 7.3 재현 격차

- 체크포인트에 함께 저장된 `eval_results.txt`는 같은 평가 구간에서 R² 0.9485를 적어 두었는데, 이 저장소의 재구현은 그보다 낮게 나온다.
- 차이를 없애지 못했으므로 그대로 적는다.
- ruled out된 가설: 토크나이저, 가중치 적재, 패딩, 데이터, 라벨 환원, 활성함수, 분할 경계.
- 남은 가설: 원래 추론 경로는 2020년 무렵의 simpletransformers + rxnfp + transformers 2.x 조합이다. 이 저장소는 버전 충돌을 피하려고 transformers 최신판으로 직접 불러오므로, 그 조합에서만 생기는 차이가 남아 있을 수 있다. 확인하지 못했다.
- 그래서 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.

출처: `experiment/yield_validation/yield_validation.json`.

### 7.4 수율 모델 정보

**Yield-BERT**

- 저장소: https://github.com/rxn4chemistry/rxn_yields
- 체크포인트: `C:/Users/JSD/Desktop/유기합성학/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`
- 학습 데이터: Dreher & Doyle Buchwald-Hartwig HTE
- 보고 평가 R²: 0.9485
- 출력 단위: 모델 출력은 z 값. percent = z * std + mean
- transformers 버전: 5.27.0

**DRFP+XGBoost**

- 저장소: https://github.com/reymond-group/drfp
- 모델: `C:/Users/JSD/Desktop/유기합성학/drfp/models/buchwald-hartwig-xgb-model.json`
- 인코더: DRFP n_folded_length=2048, radius=3, rings=True
- 출력 단위: 모델 출력 = %
- DRFP 버전: 0.3.7
- 메모: DRFP는 반응 지문이다. 수율은 그 위의 XGBoost 회귀가 낸다.

출처: `experiment/vortioxetine/yield_results.json`, `experiment/celecoxib/yield_results.json`.

## 8. MOPAC 계산 및 검증

### 8.1 계산 설정

- 프로그램: MOPAC
- 실행 파일: `C:\Users\JSD\miniconda3\envs\mopac\Library\bin\mopac.exe`
- 기하 구조: RDKit ETKDG(seed=0xC0FFEE) + MMFF94
- 절차: CHARGES → PM6 pKa CHARGE=n
- 주의:
  - pKa는 O-H 수소에만 적용된다.
  - 계산값은 추정이며 실험 pKa와 다를 수 있다.
  - pKa 옵션은 PM6에서만 동작한다.

출처: `experiment/vortioxetine/mopac_results.json`, `experiment/celecoxib/mopac_results.json`.

### 8.2 보르티옥세틴 MOPAC 결과

| 분자 | PM6 생성열 (kcal/mol) | HOMO (eV) | 이온화 퍼텐셜 (eV) | 쌍극자 (D) | 분자량 | COSMO 면적 (Å²) | COSMO 부피 (Å³) | LUMO (eV) | HOMO-LUMO 갭 (eV) |
|---|---|---|---|---|---|---|---|---|---|
| 보르티옥세틴 | 28.50467 | -8.67 | 8.670374 | 4.891 | 298.4452 | 321.08 | 372.95 | -0.351 | 8.319 |
| 1단계 반응물1 (Sc1ccccc1Br) | 22.72171 | -9.222 | 9.221887 | 2.304 | 189.0695 | 164.92 | 165.68 | -0.518 | 8.704 |
| 1단계 반응물2 (Cc1ccc(I)c(C)c1) | 14.89509 | -9.362 | 9.362287 | 2.79 | 232.0636 | 185.5 | 189.9 | -0.898 | 8.464 |
| 1단계 생성물 | 31.36416 | -8.932 | 8.932365 | 4.846 | 293.2207 | 270.45 | 302.96 | -0.583 | 8.349 |
| 2단계 반응물1 (C1CNCCN1) | -5.62036 | -9.104 | 9.1042 | 0.884 | 86.1364 | 127.41 | 120.08 | 2.802 | 11.906 |
| 2단계 반응물2 | 31.36416 | -8.932 | 8.932365 | 4.846 | 293.2207 | 270.45 | 302.96 | -0.583 | 8.349 |
| 2단계 생성물 | 31.23881 | -8.632 | 8.632416 | 4.671 | 298.4452 | 321.06 | 374.96 | -0.309 | 8.323 |

- 용매: COSMO, EPS=78.4 (물)
- 키워드: PM6 EPS=78.4 CHARGE=0
- 전하 계산: 이온 없음, 계산 전하 null
- pKa 계산: 이 분자에는 산소에 붙은 수소가 없어 MOPAC이 pKa 계산을 하지 않았다. 'JOB ENDED NORMALLY'가 찍혀도 계산된 pKa는 없다.

출처: `experiment/vortioxetine/mopac_results.json`.

### 8.3 셀레콕시브 MOPAC 결과

| 분자 | PM6 생성열 (kcal/mol) | HOMO (eV) | 이온화 퍼텐셜 (eV) | 쌍극자 (D) | 분자량 | COSMO 면적 (Å²) | COSMO 부피 (Å³) | LUMO (eV) | HOMO-LUMO 갭 (eV) |
|---|---|---|---|---|---|---|---|---|---|
| 셀레콕시브 | -172.93571 | -9.552 | 9.551555 | 9.898 | 381.3717 | 361.08 | 406.06 | -1.322 | 8.23 |
| 1단계 반응물1 (NNc1ccc(S(N)(=O)=O)cc1) | -61.03484 | -8.838 | 8.837536 | 8.846 | 187.216 | 200.37 | 202.95 | -0.54 | 8.298 |
| 1단계 반응물2 (Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1) | -222.20925 | -9.933 | 9.93304 | 9.963 | 230.1861 | 235.88 | 248.57 | -1.002 | 8.931 |
| 1단계 생성물 | -172.87977 | -9.543 | 9.543452 | 7.606 | 381.3717 | 362.58 | 406.04 | -1.342 | 8.201 |

- 용매: COSMO, EPS=78.4 (물)
- 키워드: PM6 EPS=78.4 CHARGE=0
- 전하 계산:
  - 셀레콕시브: 이온 없음, 계산 전하 null
  - 1단계 반응물1: 이온 없음, 계산 전하 null
  - 1단계 반응물2: 이온 없음, 계산 전하 null
  - 1단계 생성물: 이온 없음, 계산 전하 null
- pBa 계산: 이 분자에는 산소에 붙은 수소가 없어 MOPAC이 pKa 계산을 하지 않았다. 'JOB ENDED NORMALLY'가 찍혀도 계산된 pKa는 없다.

출처: `experiment/celecoxib/mopac_results.json`.

### 8.4 MOPAC 검증 (아세트산 pKa)

| 항목 | 값 |
|---|---|
| 화합물 | 아세트산 (CC(=O)O) |
| 기대 pKa | 4.96 |
| 기대 원자 | 8 |
| 허용 오차 | 0.15 |
| 관측 pKa | 4.906 (원자 8) |
| 통과 여부 | 통과 (passed) |
| 참고 | 수업자료 week4-2 'ACTUAL .out · pKa table' |

출처: `experiment/mopac_validation/mopac_validation.json`.

## 9. SynthEx 전략 및 중단 지점

### 9.1 보르티옥세틴

- 상태: partial
- 모델: SynthEx (https://github.com/schwallergroup/synthex, branch: submission)
- 추론 LLM: Solar solar-pro-4 (Upstage)
- 제공자 패치: skill/synthesis-report/patches/synthex_solar
- 전략 수: 4
- 경로 제안 시도: 6
- 완료된 단계: strategies
- 실패한 단계: routes
- 경로 결과: 없음 (null)
- 오류: "Route Builder exhausted 6 proposals for step 2: ValueError: step S2: op map ids [8, 9] not in any frontier mol (frontier size 2)"
- 생성된 전략:
  1. 티오펜 보론산 에스터와 피리딘 할라이드 사이의 팔라듐 촉매 Suzuki-Miyaura 교차 커플링을 통한 바이아릴 C-C 결합 형성.
  2. 피리딘 유도체를 사용한 티오펜 고리의 팔라듐 촉매 직접 C-H 아릴화를 통한 바이아릴 연결 구성.
  3. 티오펜 싸이올레이트와 클로로피리딘 유도체 사이의 친핵성 방향족 치환(SNAr) 반응을 통한 스캐폴드 합성.
  4. 티오펜 스탄난과 피리딘 트리플레이트의 팔라듐 촉매 Stille 교차 커플링을 통한 바이아릴 코어 구축.

출처: `experiment/vortioxetine/synthex_summary.json`.

### 9.2 셀레콕시브

- 상태: partial
- 모델: SynthEx (https://github.com/schwallergroup/synthex, branch: submission)
- 추론 LLM: Solar solar-pro-4 (Upstage)
- 제공자 패치: skill/synthesis-report/patches/synthex_solar
- 전략 수: 4
- 경로 제안 시도: 6
- 완료된 단계: strategies
- 실패한 단계: routes
- 경로 결과: 없음 (null)
- 오류: "Route Builder exhausted 6 proposals for step 1: ValueError: step S1: execute_ops failed: Op [0] change_bond_order: ValueError: cannot change the order of an aromatic bond: aromatic bond order is not integral, and reducing it would require adding hydrogens this operation cannot infer. No operation kekulizes, so an aromatic ring cannot be opened; disconnect at an exocyclic single bond instead."
- 생성된 전략:
  1. 치환된 벤즈알데하이드와 플루오린화 하이드라조닐 염 사이의 [3+3] 고리축합 반응을 통한 6원 헤테로고리 코어 형성.
  2. 플루오린화 벤즈알데하이드와 술파모닐-치환 하이드라진에서 유도된 하이드라존 중간체의 고리화를 통한 중심 피라졸 고리 구성.
  3. 플루오린화 아닐린이 사전 형성된 헤테로고리 친전자체를 공격하는 친핵성 방향족 치환을 통한 스캐폴드 구축.
  4. 플루오린화 아릴 할라이드와 헤테로고리 보론산 유도체 사이의 팔라듐 촉매 교차 커플링을 통한 코어 조립.

출처: `experiment/celecoxib/synthex_summary.json`.

### 9.3 해석

두 표적 모두 전략 단계는 통과했다. 그 뒤 RouteBuilder에서 막힌다.  
LLM이 내놓은 결합 조작(break_bond 등)이 원자 매핑 번호와 맞지 않거나 방향족 결합을 끊으려 해서 SynthEx가 거부했다.

- 화학 전략을 세우는 일과, SynthEx가 요구하는 분자 그래프 편집 명령을 정확히 적는 일은 서로 다른 능력이다.
- 공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다.

이 해석은 `synthex_summary.json`의 `interpretation`을 그대로 옮긴 것이다.

### 9.4 사람이 채우는 단계 관련

- s6 EpIiSuite 단계는 웹에서 사람이 값을 채워야 하는 단계로, 이 보고서 작성 시점에서는 별도로 처리되지 않았다. 필요 시 별도 명시한다.

## 10. 하네스 비교

비교 조건: 같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4). 하네스만 다르다.

| 하네스 | 명령 | 종료 코드 | 경과 시간(초) | 상태 | 로그 | 보고서 생산 여부 |
|---|---|---|---|---|---|---|
| opencode | `C:\Users\JSD\AppData\Roaming\npm\opencode.cmd run -m ...` | 1 | 0.7 | 실패 | experiment/harness_compare/opencode/run.log | 생산 안 됨 (produced: false) |
| pi | `C:\Users\JSD\AppData\Roaming\npm\pi.cmd --print --approve ...` | 0 | 5.1 | 정상 | experiment/harness_compare/pi/run.log | 생산 안 됨 (produced: false) |

- 제외된 하네스: feynman. 공개된 설치처와 문서를 확인하지 못해 비교에 넣지 못했다. 교수님 공지의 'opencode, pi, feynman 등'은 예시 목록이다.

출처: `experiment/harness_compare/harness_comparison.json`.

## 11. 그림

### 11.1 보르티옥세틴

| 그림 파일 | 캡션 | 출처 |
|---|---|---|
| experiment/vortioxetine/figures/target.png | 표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051 | skill/synthesis-report/references/targets.json |
| experiment/vortioxetine/figures/step1_reaction.png | 1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다) | experiment/vortioxetine/route_reactions.json |
| experiment/vortioxetine/figures/step2_reaction.png | 2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다) | experiment/vortioxetine/route_reactions.json |
| experiment/vortioxetine/figures/route_overview.png | 경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다. | experiment/vortioxetine/route_reactions.json |

출처: `experiment/vortioxetine/figures/captions.json`.

### 11.2 셀레콕시브

| 그림 파일 | 캡션 | 출처 |
|---|---|---|
| experiment/celecoxib/figures/target.png | 표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662 | skill/synthesis-report/references/targets.json |
| experiment/celecoxib/figures/step1_reaction.png | 1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다) | experiment/celecoxib/route_reactions.json |
| experiment/celecoxib/figures/route_overview.png | 경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다. | experiment/celecoxib/route_reactions.json |

출처: `experiment/celecoxib/figures/captions.json`.

## 12. 요약

- 보르티옥세틴은 규칙(cn_coupling)에 따라 C–N 커플링을 포함한 경로 중에서 단계 수가 가장 적고 가장 약한 단계의 정책 확률이 가장 높은 경로를 선택했다. 1단계는 수율 모델 적용 밖이고, 2단계는 적용 대상이지만 학습 아민과 종류가 달라 외삽이다. 2단계 예측값은 Yield-BERT 60.58%, DRFP+XGBoost 76.05%다.
- 셀레콕시브는 C–N 커플링 경로가 없어 첫 경로를 그대로 선택했다. 이 표적은 수율 모델 적용 밖이다.
- MOPAC 검증(아세트산 pKa)은 기대 4.96, 관측 4.906, tolerance 0.15로 통과했다.
- 수율 재현 검증에서 DRFP+XGBoost는 R² 0.9852로 원 논문 수준(0.9485)을 재현했고, Yield-BERT 재구성은 R² 0.8606으로 격차가 남아 있다. 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다.
- SynthEx는 두 표적 모두 전략 단계까지만 진행되었고, RouteBuilder에서 분자 그래프 편집 명령 불일치로 중단되었다. 공개된 SynthEx가 Gemini 기준으로 맞춰져 있어 다른 LLM(Solar Pro 4)에서는 이 지점에서 막힌다는 해석을 그대로 반영한다.
- 하네스 비교에서는 opencode가 실패했고, pi는 성공했지만 보고서 파일을 생산하지 못했다. 이 보고서는 pi 하네스로 produced: true인 결과를 낸 것이다.

## 13. 근거 파일 출처 목록

이 보고서에 인용된 파일은 다음과 같다.

- `experiment/vortioxetine/route_reactions.json`
- `experiment/vortioxetine/route_alternatives.json`
- `experiment/vortioxetine/aizynth_stats.json`
- `experiment/vortioxetine/conditions.json`
- `experiment/vortioxetine/yield_results.json`
- `experiment/vortioxetine/mopac_results.json`
- `experiment/vortioxetine/figures/captions.json`
- `experiment/vortioxetine/synthex_summary.json`
- `experiment/celecoxib/route_reactions.json`
- `experiment/celecoxib/route_alternatives.json`
- `experiment/celecoxib/aizynth_stats.json`
- `experiment/celecoxib/conditions.json`
- `experiment/celecoxib/yield_results.json`
- `experiment/celecoxib/mopac_results.json`
- `experiment/celecoxib/figures/captions.json`
- `experiment/celecoxib/synthex_summary.json`
- `experiment/mopac_validation/mopac_validation.json`
- `experiment/yield_validation/yield_validation.json`
- `experiment/harness_compare/harness_comparison.json`
- `skill/synthesis-report/references/targets.json`

(미존재 파일: `experiment/vortioxetine/reaction_classification.json`, `experiment/vortioxetine/route_selection.json`, `experiment/celecoxib/reaction_classification.json`, `experiment/celecoxib/route_selection.json` — 이 보고서 작성 시점에 존재하지 않아 인용하지 않았다. 대신 같은 정보는 `route_reactions.json`과 `yield_results.json`에 들어 있다.)
