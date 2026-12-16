# 합성 경로 보고서 — 보르티옥세틴(Vortioxetine)

> 근거 파일: `experiment/vortioxetine/` 아래 실행 결과들만 사용함. 실행되지 않은 수치는 넣지 않음.

## 1. 표적 개요

| 항목 | 값 |
| --- | --- |
| 표적명(국문) | 보르티옥세틴 |
| 표적명(영문) | Vortioxetine |
| SMILES | `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` |
| PubChem CID | 9966051 |
| CAS | 508233-74-7 |
| 역할 | primary |
| 선정 사유 | 2013년 승인된 다중모드 항우울제. 공개된 공정 경로가 2단계이고 그 중 한 단계가 아릴할라이드+아민 C-N 커플링(Buchwald-Hartwig)이라, 수율 모델(Yield-BERT / DRFP)의 학습 반응군 안에 들어온다. 경로·조건·수율 세 가지를 모두 모델 출력으로 채울 수 있는 표적이다. |

![표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051](experiment/vortioxetine/figures/target.png)

## 2. 경로 탐색 (AiZynthFinder)

- 모델: AiZynthFinder 4.4.1 (`config.yml`, 확장 정책 `uspto`, 재고 `zinc`)
- 탐색 설정: 반복 500회, 시간 제한 600초, 난수 시드 42
- 경과 시간: 70.895초
- 발견된 경로 수: 766개
- 해결된 경로 수: 351개
- 선택된 경로 규칙: `cn_coupling`
- 선택된 경로 인덱스: 8
- 선택 사유: C-N 커플링을 포함한 경로를 골라 수율 모델 적용 가능 반응군을 우선함
- 선택된 경로 단계 수: 2

### 2.1 선택된 경로 반응

**1단계**

| 항목 | 값 |
| --- | --- |
| 반응식(RXN) | `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1` |
| 템플릿 코드 |  |
| 정책 확률 | 0.9335 (템플릿 우선순위 점수, 수율 아님) |
| 템플릿 분류 | 0.0 Unrecognized |
| 전구체 재고 여부 |  |

**2단계**

| 항목 | 값 |
| --- | --- |
| 반응식(RXN) | `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1` |
| 템플릿 코드 |  |
| 정책 확률 | 0.0932 (템플릿 우선순위 점수, 수율 아님) |
| 템플릿 분류 | 0.0 Unrecognized |
| 전구체 재고 여부 |  |

> 정책 확률은 템플릿 우선순위 점수이며 수율이나 실험 성공확률이 아니다.

### 2.2 대체 경로

- 저장된 대체 경로 수: 5
- 파일: `experiment/vortioxetine/route_alternatives.json`
- 규칙 `cn_coupling`로 선택된 주 경로 외의 후보들은 같은 표적에 대한 다른 분해 경로를 보여 준다.

### 2.3 AiZynthFinder 통계 요약

| 항목 | 값 |
| --- | --- |
| 탐색 시간 | 70.895초 |
| 최초 해 발견 시간 |  |
| 최초 해 발견 반복 |  |
| 노드 수 |  |
| 최대 변환 수 |  |
| 최대 자식 수 |  |
| 총 경로 수 | 766 |
| 해결된 경로 수 | 351 |
| 최상위 점수 |  |
| 해결 여부 | true |
| 단계 수 | 2 |
| 전구체 수 |  |
| 재고 내 전구체 수 |  |
| 재고 내 전구체 |  |
| 재고 외 전구체 |  |
| 정책 사용 횟수(uspto) |  |

> `in_stock`은 선택한 출발물질 목록에 있다는 뜻이며 실시간 재고가 아니다.

### 2.4 경로 그림

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/vortioxetine/figures/route_overview.png)

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9335](experiment/vortioxetine/figures/step1_reaction.png)

![2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.0932](experiment/vortioxetine/figures/step2_reaction.png)

## 3. 반응 조건 추천 (s2_conditions)

두 모델(ASKCOS Context Recommender v2, Parrot)의 출력은 점수 정의가 달라 크기를 견주지 않는다.

### 3.1 1단계 조건

**ASKCOS v2 (상위 1)**

| 항목 | 값 |
| --- | --- |
| 용매 | 톨루엔 (`Cc1ccccc1`) |
| 촉매 | [Pd] |
| 염기 | tert-부톡시나트륨 (`CC(C)(C)O[Na]`) |
| 리간드 |  |
| 온도 | 30.7 °C (303.87 K) |
| 점수 | 0.0750 (시약별 점수의 곱, 수율 아님) |
| 모델 버전 | v2 |

**Parrot 상위 3**

| 순위 | 촉매 | 용매 | 시약 | 점수 |
| --- | --- | --- | --- | --- |
| top-1 | [Cu] | `CN(C)C=O` | `[K+].[OH-]` | -2.6892 |
| top-2 | [Cu] | CO | `[K+].[OH-]` | -3.0974 |
| top-3 | [Cu] |  | `[K+].[OH-]` | -3.2028 |

> Parrot 점수는 빔서치 순위 점수이며 수율이 아니다. 공개 USPTO 설정은 온도를 예측하지 않는다.

### 3.2 2단계 조건

**ASKCOS v2 (상위 1)**

| 항목 | 값 |
| --- | --- |
| 용매 | 톨루엔 (`Cc1ccccc1`) |
| 촉매 | [Pd] |
| 리간드 |  |
| 온도 | 53.9 °C (327.05 K) |
| 점수 | 0.0783 (시약별 점수의 곱, 수율 아님) |
| 모델 버전 | v2 |

**Parrot 상위 3**

| 순위 | 촉매 | 용매 | 시약 | 점수 |
| --- | --- | --- | --- | --- |
| top-1 |  | O |  | -2.2461 |
| top-2 |  | `c1ccncc1` |  | -2.928 |
| top-3 |  | 톨루엔 | 리간드 + `O=C([O-])[O-].[Cs+].[Cs+]` | -3.0377 |

### 3.3 수율 모델 입력용 조건

수율 모델에는 ASKCOS 점수 1순위 조건을 기준으로 입력했다.

| 단계 | 용매 | Pd 촉매 | 리간드 | 염기 | 온도(°C) |
| --- | --- | --- | --- | --- | --- |
| 1 | 톨루엔 | [Pd] |  | tert-부톡시나트륨 | 30.7 |
| 2 | 톨루엔 | [Pd] |  | (입력 없음) | 53.9 |

## 4. 수율 예측 (s3_yield)

사용 모델:

- Yield-BERT: `rxn_yields`, 체크포인트 `buchwald_hartwig/FullCV_01`, 학습 데이터 Dreher & Doyle Buchwald-Hartwig HTE, 보고 평가 R² = 0.9485. 출력은 z 값, `percent = z * std + mean`으로 환산.
- DRFP XGBoost: `drfp`, DRFP 지문(n_folded_length=2048, radius=3, rings=True) + XGBoost 회귀, 출력 단위는 %.

적용 판단 규칙: 학습 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction=false`로 적는다. 학습 반응군은 아릴 할라이드 + 아민 → C-N 결합(Buchwald-Hartwig), 학습 아민은 4-메틸아닐린 고정.

### 4.1 1단계

| 항목 | 값 |
| --- | --- |
| 반응 분류 | 0.0 Unrecognized |
| 학습 반응군 해당 | false |
| 적용 가능 수율 예측 | false |
| 사유 | 반응물에 N-H 아민이 없고, 아릴-N 결합이 새로 생기지 않았으며, 생성물에 아릴 할라이드가 그대로 남아 있음 |

### 4.2 2단계

| 항목 | 값 |
| --- | --- |
| 반응 분류 | 0.0 Unrecognized |
| 학습 반응군 해당 | true |
| 적용 가능 수율 예측 | true |
| 외삽 주의 | 학습 집합의 아민(4-메틸아닐린, 일차 아릴아민)과 종류가 달라 외삽이므로 수치의 신뢰도가 낮음 |

**예측 결과**

| 모델 | 조건 | 수율(%) |
| --- | --- | --- |
| Yield-BERT | 예측 조건 (ASKCOS top1 + 훈련 기본값 염기) | 60.58 |
| DRFP XGBoost | 예측 조건 (ASKCOS top1 + 훈련 기본값 염기) | 76.05 |

조건 구성: Pd 촉매·리간드는 ASKCOS top1, 염기·첨가제는 훈련 기본값(`CN1CCCN2CCCN=C12`), 출처 혼합.

**조건 민감도**

| 조건 세트 | Yield-BERT (%) | DRFP (%) |
| --- | --- | --- |
| 예측 조건 (혼합) | 60.58 | 76.05 |
| 훈련 기본값 전체 | 28.89 | 27.01 |
| 이동량(%p) | 31.69 | 49.04 |

> 반응식은 그대로 두고 조건 성분만 바꿔 같은 모델에 넣은 결과다. 차이가 크다면 그 숫자는 반응의 성질이 아니라 넣어 준 조건의 함수다.

## 5. MOPAC 계산 (s5_mopac)

- 프로그램: MOPAC (`C:\Users\JSD\miniconda3\envs\mopac\Library\bin\mopac.exe`)
- 기하: RDKit ETKDG(seed=0xC0FFEE) + MMFF94
- 절차: CHARGES → PM6 pKa CHARGE=n
- 주의: pKa는 O-H 수소에만 적용된다. 계산값은 추정이며 실험 pKa와 다를 수 있다. pKa 옵션은 PM6에서만 동작한다.

### 5.1 보르티옥세틴

| 항목 | 값 |
| --- | --- |
| SMILES | `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` |
| PM6 키워드 | PM6 EPS=78.4 CHARGE=0 |
| 용매 모델 | COSMO, EPS=78.4 (물) |
| 생성열 (kcal/mol) | 28.50 |
| HOMO (eV) | -8.67 |
| 이온화 퍼텐셜 (eV) | 8.67 |
| 쌍극자 (Debye) | 4.89 |
| 분자량 | 298.45 |
| COSMO 면적 (Å²) | 321.08 |
| COSMO 부피 (Å³) | 372.95 |
| LUMO (eV) | -0.35 |
| HOMO-LUMO 간격 (eV) | 8.32 |
| pKa | 해당 없음 (O-H 수소가 없음) |
| 전하 계산 | 전하 없음 (중성 분자) |

### 5.2 단계 분자 요약

| 라벨 | SMILES | 생성열 (kcal/mol) | HOMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (D) | 분자량 |
| --- | --- | --- | --- | --- | --- | --- |
| step1_reactant1 | `Sc1ccccc1Br` | 22.72 | -9.22 | 8.70 | 2.30 | 189.07 |
| step1_reactant2 | `Cc1ccc(I)c(C)c1` | 14.90 | -9.36 | 8.46 | 2.79 | 232.06 |
| step1_product | `Cc1ccc(Sc2ccccc2Br)c(C)c1` | 31.36 | -8.93 | 8.35 | 4.85 | 293.22 |
| step2_reactant1 | `C1CNCCN1` | -5.62 | -9.10 | 11.91 | 0.88 | 86.14 |
| step2_reactant2 | `Cc1ccc(Sc2ccccc2Br)c(C)c1` | 31.36 | -8.93 | 8.35 | 4.85 | 293.22 |
| step2_product | `Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1` | 31.24 | -8.63 | 8.32 | 4.67 | 298.45 |

> PM6 반경험적 계산의 추정치다. 실험값이 아니다.

## 6. SynthEx (s7_synthex)

- 모델: SynthEx (`schwallergroup/synthex`, 브랜치 `submission`)
- 추론 LLM: Solar solar-pro-4 (Upstage)
- 전략 수: 4
- 경로 제안 시도: 6
- 상태: partial
- 완료된 단계: strategies
- 실패한 단계: routes

**생성된 전략**

1. Forming the biaryl C-C bond via a palladium-catalyzed Suzuki-Miyaura cross-coupling between a thiophene boronic ester and a pyridine halide.
2. Constructing the biaryl linkage using a palladium-catalyzed direct C-H arylation of the thiophene ring with a pyridine derivative.
3. Synthesizing the scaffold via a nucleophilic aromatic substitution (SNAr) reaction between a thiophene thiolate and a chloropyridine derivative.
4. Building the biaryl core through a palladium-catalyzed Stille cross-coupling between a thiophene stannane and a pyridine triflate.

**오류**

- Route Builder exhausted 6 proposals for step 2: ValueError: step S2: op map ids [8, 9] not in any frontier mol (frontier size 2)

**해석**

전략 단계는 통과했다. 그 뒤 RouteBuilder에서 막힌다. LLM이 내놓은 결합 조작(break_bond 등)이 원자 매핑 번호와 맞지 않거나 방향족 결합을 끊으려 해서 SynthEx가 거부했다. 화학 전략을 세우는 일과, SynthEx가 요구하는 분자 그래프 편집 명령을 정확히 적는 일은 서로 다른 능력이다. 공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다.

## 7. Episuite (s6_episuite)

- 상태: 실행되지 않음 (`experiment/vortioxetine/episuite.json` 없음)
- 이유: s6_episuite는 사람 개입이 필요한 단계로, 이 실행에서는 값이 만들어지지 않았다.

## 8. 종합

- 보르티옥세틴은 2단계 경로(C-N 커플링 포함)가 선택되어 수율 모델 적용이 가능한 표적이다.
- AiZynthFinder는 766개 경로 중 351개를 해결했고, 규칙 `cn_coupling`로 8번 경로(2단계)를 선택했다.
- 수율 모델은 1단계에서는 적용 불가, 2단계에서는 적용 가능하지만 외삽이므로 신뢰도에 주의가 필요하다.
- MOPAC 계산은 모든 분자에서 정상 종료되었고, pKa는 O-H 수소가 없어 계산되지 않았다.
- SynthEx는 전략 단계까지 통과했으나 RouteBuilder에서 실패했다.
- Episuite는 이 실행에서 수행되지 않았다.
