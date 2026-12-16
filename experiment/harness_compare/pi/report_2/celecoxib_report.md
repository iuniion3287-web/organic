# 합성 경로 보고서 — 셀레콕시브(Celecoxib)

> 근거 파일: `experiment/celecoxib/` 아래 실행 결과들만 사용함. 실행되지 않은 수치는 넣지 않음.

## 1. 표적 개요

| 항목 | 값 |
| --- | --- |
| 표적명(국문) | 셀레콕시브 |
| 표적명(영문) | Celecoxib |
| SMILES | `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` |
| PubChem CID | 2662 |
| CAS | 169590-42-5 |
| 역할 | contrast |
| 선정 사유 | 선택적 COX-2 억제제. 공개 경로의 핵심 단계가 1,3-디케톤 + 아릴하이드라진의 피라졸 고리화라 수율 모델의 학습 반응군 밖이다. 보르티옥세틴과 대비해 '모델이 쓰이는 경우'와 '쓰이지 못하는 경우'를 같은 절차로 비교하기 위해 선택했다. 또한 1,5-와 1,3-위치이성체가 생기는 위치선택성 문제가 있어 구조 예측 모델의 한계를 드러낸다. |

![표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662](experiment/celecoxib/figures/target.png)

## 2. 경로 탐색 (AiZynthFinder)

- 모델: AiZynthFinder 4.4.1 (`config.yml`, 확장 정책 `uspto`, 재고 `zinc`)
- 탐색 설정: 반복 500회, 시간 제한 600초, 난수 시드 42
- 경과 시간: 70.895초
- 발견된 경로 수: 447개
- 해결된 경로 수: 66개
- 선택된 경로 규칙: `cn_coupling`
- 선택된 경로 인덱스: 0
- 선택 사유: C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다.
- 선택된 경로 단계 수: 1

### 2.1 선택된 경로 반응

**1단계**

| 항목 | 값 |
| --- | --- |
| 반응식(RXN) | `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1` |
| 템플릿 코드 | 13778 |
| 정책 확률 | 0.8285 (템플릿 우선순위 점수, 수율 아님) |
| 템플릿 분류 | 0.0 Unrecognized |
| 전구체 재고 여부 | 모두 재고 내 |

> 정책 확률은 템플릿 우선순위 점수이며 수율이나 실험 성공확률이 아니다.

### 2.2 대체 경로

- 저장된 대체 경로 수: 5
- 파일: `experiment/celecoxib/route_alternatives.json`

**대체 경로 요약**

| 경로 인덱스 | 단계 수 | 최소 정책 확률 | 템플릿 코드 | 전구체 수 |
| --- | --- | --- | --- | --- |
| 0 | 1 | 0.8285 | 13778 | 2 |
| 1 | 1 | 0.0176 | 39024 | 2 |
| 2 | 1 | 0.0076 | 25024 | 3 |
| 3 | 1 | 0.0021 | 7895 | 2 |
| 4 | 1 | 0.0020 | 17708 | 2 |

선택된 주 경로는 템플릿 13778을 쓰는 1단계 경로이며, 다른 후보들은 다른 분해·반응 템플릿을 사용한다.

### 2.3 AiZynthFinder 통계 요약

| 항목 | 값 |
| --- | --- |
| 탐색 시간 | 70.81초 |
| 최초 해 발견 시간 | 0.177초 |
| 최초 해 발견 반복 | 1 |
| 노드 수 | 1129 |
| 최대 변환 수 | 6 |
| 최대 자식 수 | 26 |
| 총 경로 수 | 447 |
| 해결된 경로 수 | 66 |
| 최상위 점수 | 0.9976 |
| 해결 여부 | true |
| 단계 수 | 1 |
| 전구체 수 | 2 |
| 재고 내 전구체 수 | 2 |
| 재고 내 전구체 | `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`, `NNc1ccc(S(N)(=O)=O)cc1` |
| 재고 외 전구체 | (없음) |
| 정책 사용 횟수(uspto) | 1128 |

> `in_stock`은 선택한 출발물질 목록에 있다는 뜻이며 실시간 재고가 아니다.

### 2.4 경로 그림

![경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.](experiment/celecoxib/figures/route_overview.png)

![1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.8285](experiment/celecoxib/figures/step1_reaction.png)

## 3. 반응 조건 추천 (s2_conditions)

두 모델(ASKCOS Context Recommender v2, Parrot)의 출력은 점수 정의가 달라 크기를 견주지 않는다.

### 3.1 1단계 조건

**ASKCOS v2 (상위 1)**

| 항목 | 값 |
| --- | --- |
| 용매 | 에탄올 (`CCO`) |
| 시약 | 없음 |
| 온도 | 26.7 °C (299.85 K) |
| 점수 | 0.1168 (시약별 점수의 곱, 수율 아님) |
| 모델 버전 | v2 |

**ASKCOS v2 상위 5 요약**

| 순위 | 용매 | 시약 | 온도(°C) | 점수 |
| --- | --- | --- | --- | --- |
| 1 | 에탄올 | 없음 | 26.7 | 0.1168 |
| 2 | 에탄올 | Cl | 20.2 | 0.0591 |
| 3 | 없음 | Cl | 24.7 | 0.0381 |
| 4 | 없음 | `O=C(O)C(F)(F)F` | 23.8 | 0.0281 |
| 5 | 에탄올 + 물 | 없음 | 19.6 | 0.0173 |

**Parrot 상위 3**

| 순위 | 촉매 | 용매 | 시약 | 점수 |
| --- | --- | --- | --- | --- |
| top-1 | 없음 | 에탄올 | Cl | -0.9133 |
| top-2 | 없음 | CO | Cl | -3.2266 |
| top-3 | 없음 | 아세트산 | 없음 | -3.4435 |

> Parrot 점수는 빔서치 순위 점수이며 수율이 아니다. 공개 USPTO 설정은 온도를 예측하지 않는다.

### 3.2 수율 모델 입력용 조건

수율 모델에는 ASKCOS 점수 1순위 조건을 기준으로 입력했다.

| 단계 | 용매 | 온도(°C) |
| --- | --- | --- |
| 1 | 에탄올 | 26.7 |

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
| 사유 | 반응물에 아릴 할라이드가 없고, 아릴-N 결합이 새로 생기지 않음 (반응물 1개 → 생성물 0개) |

이 단계는 두 모델 모두 실행하지 않았다. 숫자를 뽑아도 수율로 해석할 수 없기 때문이다.

## 5. MOPAC 계산 (s5_mopac)

- 프로그램: MOPAC (`C:\Users\JSD\miniconda3\envs\mopac\Library\bin\mopac.exe`)
- 기하: RDKit ETKDG(seed=0xC0FFEE) + MMFF94
- 절차: CHARGES → PM6 pKa CHARGE=n
- 주의: pKa는 O-H 수소에만 적용된다. 계산값은 추정이며 실험 pKa와 다를 수 있다. pKa 옵션은 PM6에서만 동작한다.

### 5.1 셀레콕시브

| 항목 | 값 |
| --- | --- |
| SMILES | `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` |
| PM6 키워드 | PM6 EPS=78.4 CHARGE=0 |
| 용매 모델 | COSMO, EPS=78.4 (물) |
| 생성열 (kcal/mol) | -172.94 |
| HOMO (eV) | -9.55 |
| 이온화 퍼텐셜 (eV) | 9.55 |
| 쌍극자 (Debye) | 9.90 |
| 분자량 | 381.37 |
| COSMO 면적 (Å²) | 361.08 |
| COSMO 부피 (Å³) | 406.06 |
| LUMO (eV) | -1.32 |
| HOMO-LUMO 간격 (eV) | 8.23 |
| pKa | 해당 없음 (O-H 수소가 없음) |
| 전하 계산 | 중성 분자 (비이온성) |

### 5.2 단계 분자 요약

| 라벨 | SMILES | 생성열 (kcal/mol) | HOMO (eV) | HOMO-LUMO 간격 (eV) | 쌍극자 (D) | 분자량 |
| --- | --- | --- | --- | --- | --- | --- |
| step1_reactant1 | `NNc1ccc(S(N)(=O)=O)cc1` | -61.03 | -8.84 | 8.30 | 8.85 | 187.22 |
| step1_reactant2 | `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1` | -222.21 | -9.93 | 8.93 | 9.96 | 230.19 |
| step1_product | `Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1` | -172.88 | -9.54 | 8.20 | 7.61 | 381.37 |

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

1. Form the pyrazolo[1,5-a]pyridine core via condensation of 2-hydrazinopyridine with 2,2,2-trifluoroacetophenone followed by oxidative cyclization.
2. Construct the fused heterocycle by reacting 2-hydrazinopyridine with 2,2,2-trifluoroacetaldehyde to form a hydrazone, then cyclizing under acidic conditions.
3. Build the scaffold through a [3+2] cycloaddition between a pyridine-based nitrile imine and a trifluoromethyl-substituted alkyne.
4. Assemble the core via palladium-catalyzed cross-coupling of a 2-pyridyl triflate with a trifluoromethylated hydrazine derivative, followed by ring closure.

**오류**

- Route Builder exhausted 6 proposals for step 1: ValueError: step S1: execute_ops failed: Op [0] break_bond: ValueError: break_bond(13, 14) produced an invalid molecule: Can't kekulize mol. Unkekulized atoms: 5 6 7 12 13. Atom 13 is an aromatic N and needs an implicit hydrogen once its exocyclic bond is gone, which break_bond does not add. Use remove_group with map_idx on atom 13 and map_root_idx on atom 14 to express the same disconnection.

**해석**

전략 단계는 통과했다. 그 뒤 RouteBuilder에서 막힌다. LLM이 내놓은 결합 조작(break_bond 등)이 원자 매핑 번호와 맞지 않거나 방향족 결합을 끊으려 해서 SynthEx가 거부했다. 화학 전략을 세우는 일과, SynthEx가 요구하는 분자 그래프 편집 명령을 정확히 적는 일은 서로 다른 능력이다. 공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다.

## 7. Episuite (s6_episuite)

- 상태: 실행되지 않음 (`experiment/celecoxib/episuite.json` 없음)
- 이유: s6_episuite는 사람 개입이 필요한 단계로, 이 실행에서는 값이 만들어지지 않았다.

## 8. 종합

- 셀레콕시브는 1단계 1,3-디케톤 + 아릴하이드라진 피라졸 고리화 경로가 선택되었으나, 이 반응은 수율 모델의 학습 반응군 밖이라 수율 예측이 적용되지 않았다.
- AiZynthFinder는 447개 경로 중 66개를 해결했고, 규칙 `cn_coupling`에 따라 첫 경로(템플릿 13778, 정책 확률 0.8285)를 선택했다.
- 조건은 ASKCOS v2 기준으로 에탄올 용매, 26.7 °C가 1순위로 제시되었다.
- MOPAC 계산은 모든 분자에서 정상 종료되었고, pKa는 O-H 수소가 없어 계산되지 않았다.
- SynthEx는 전략 단계까지 통과했으나 RouteBuilder에서 실패했다.
- Episuite는 이 실행에서 수행되지 않았다.

> 이 표적은 수율 모델이 적용되지 않는 사례로, 보르티옥세틴과 대비된다.
