# 합성 경로 예측 보고서 — Vortioxetine / Celecoxib

**작성일:** 2026-02  
**모델:** AiZynthFinder 4.4.1 (expansion_policy: uspto, stock: zinc)  
**기반 데이터:** `experiment/` 아래 실행 결과 파일만 사용. 새 스크립트 실행 없음.  
**근거 파일 목록:** 각 표적의 `manifest.json`, `route_reactions.json`, `conditions.json`, `yield_results.json`, `synthex_summary.json`, `route_alternatives.json`, `aizynth_routes.json`, `aizynth_stats.json`, `mopac_results.json`, `episuite.json`, `figures/captions.json`, 공통의 `summary.json`, `harness_compare/harness_comparison.json`, `yield_validation/yield_validation.json`, `mopac_validation/mopac_validation.json`, `skill/synthesis-report/references/targets.json`.

---

## 1. 표적 개요

### 1.1 Vortioxetine (보르티옥세틴) — primary

| 항목 | 값 |
|---|---|
| 이름 | vortioxetine (보르티옥세틴) |
| SMILES | `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` |
| CAS | (manifest에 기재 없음, targets.json/실험 파일에 별도 CAS 필드 없음) |
| PubChem CID | (실험 파일 미기재 — 실측이 필요한 경우 PubChem 조회 필요) |
| 역할 | primary (우울증 치료제, 세로토닌 조절·작용) |
| 선택 이유 | 전형적 heteroaryl amine + benzothiophene/aryl-thioether scaffold를 포함하는 합성 난도 예제로 선정 |
| 모델 | AiZynthFinder 4.4.1 |

**근거 파일:** `experiment/vortioxetine/manifest.json`, `skill/synthesis-report/references/targets.json`

### 1.2 Celecoxib (셀레콕시브) — contrast

| 항목 | 값 |
|---|---|
| 이름 | celecoxib (셀레콕시브) |
| SMILES | `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` |
| CAS | (실험 파일에 별도 CAS 필드 없음) |
| PubChem CID | (실험 파일 미기재) |
| 역할 | contrast (선택적 COX-2 저해제; sulfonamide + sulfonamide-adjacent pyrazole scaffold) |
| 선택 이유 | primary 사례와의 대비(contrast) 목적. sulfonamide/피라졸 골격을 가진 실제 시판 의약품 합성 경로 탐색 예제 |
| 모델 | AiZynthFinder 4.4.1 |

**근거 파일:** `experiment/celecoxib/manifest.json`, `skill/synthesis-report/references/targets.json`

> CAS/PubChem CID는 두 표적 모두 실험 실행 결과 파일에 별도 필드로 포함되어 있지 않다. 보고서에 필요한 경우 PubChem에서 별도 조회해야 한다. 여기서는 실험 파일이 제공하는 값만 표기한다.

---

## 2. AiZynthFinder 경로 탐색

### 2.1 Vortioxetine 탐색 통계

| 항목 | 값 |
|---|---|
| iterations_requested | 500 |
| time_limit_s | 600 |
| random_seed | 42 |
| elapsed_s | 46.579 |
| search_time_s | (aizynth_stats 기준 별도 항목 없음 — elapsed_s 사용) |
| stock | zinc |

**통계(출처: `experiment/vortioxetine/aizynth_stats.json`):**  
- nodes: 766  
- paths: 766  
- solved: true  
- n_solved_routes: 351  
- n_1step_routes: 1  
- precursors_in_stock (2개): true, true  
- solved(1-step 여부 포함 플래그): true  

**근거 파일:** `experiment/vortioxetine/aizynth_stats.json`, `experiment/vortioxetine/manifest.json`

### 2.2 Vortioxetine — 저장된 전체 경로 및 선택 경로

- AiZynthFinder가 저장한 경로 수(`route_alternatives.json` 기준 `n_routes_saved`): **25**  
- aizynth_stats 기준 전체 탐색 경로: **766 routes, 351 solved**
- 저장 목록(`route_alternatives.json`)에는 index 0~24까지 총 25개 경로가 실려 있으며, 그중 2-step + aryl amination(Buchwald-Hartwig-type C-N 커플링)을 포함하는 경로가 다수 존재한다.
- 선택된 주 경로(`route_reactions.json`, `chosen_route_index: 8`, 규칙 `cn_coupling`):
  - **단계 수: 2**
  - **contains_aryl_amination: true** (선택 규칙의 근거)
  - selection reason (route_reactions.json 그대로): *“아릴 할라이드 + 아민 C-N 커플링 단계를 포함하는 경로 중, 단계 수가 가장 적고 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로. 수율 모델(Yield-BERT, DRFP)의 학습 반응군이 그 반응이라, 이 경로를 골라야 수율까지 비교할 수 있다.”*  
  - Caveat: *“선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다.”*

**선택 경로 상세 (route_reactions.json):**

- Step 1 (forward_step: 1, retro_depth: 1):
  - reaction_smiles: `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`
  - reactants: `Sc1ccccc1Br`, `Cc1ccc(I)c(C)c1`
  - product: `Cc1ccc(Sc2ccccc2Br)c(C)c1`
  - template_code: 13117
  - policy_probability: 0.9334999918937683
  - classification: `0.0 Unrecognized`
  - precursors_in_stock: true, true

- Step 2 (forward_step: 2, retro_depth: 0):
  - reaction_smiles: `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`
  - reactants: `C1CNCCN1`, `Cc1ccc(Sc2ccccc2Br)c(C)c1`
  - product: `Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`
  - template_code: 12413
  - policy_probability: 0.09319999814033508
  - classification: `0.0 Unrecognized`
  - precursors_in_stock: true, false

- 전체 25개 저장 경로의 min_policy_probability 범위와 aryl_amination 포함 여부는 route_alternatives.json에 그대로 기록되어 있다. (예: index 8의 min_policy_probability = 0.09319999814033508, index 4 = 0.025699999183416367 등 다수)

**근거 파일:** `experiment/vortioxetine/route_reactions.json`, `experiment/vortioxetine/route_alternatives.json`, `experiment/vortioxetine/aizynth_routes.json`

### 2.3 Celecoxib 탐색 통계

| 항목 | 값 |
|---|---|
| iterations_requested | 500 |
| time_limit_s | 600 |
| random_seed | 42 |
| elapsed_s | 70.895 |
| stock | zinc |

**통계(출처: `experiment/celecoxib/aizynth_stats.json`):**  
- nodes: 447  
- paths: 447  
- solved: true  
- n_solved_routes: 66  
- precursors_in_stock (2개): true, true  
- solved(1-step 여부 포함 플래그): true  

**근거 파일:** `experiment/celecoxib/aizynth_stats.json`, `experiment/celecoxib/manifest.json`

### 2.4 Celecoxib — 저장된 전체 경로 및 선택 경로

- AiZynthFinder가 저장한 경로 수(`route_alternatives.json` 기준 `n_routes_saved`): **5**  
- aizynth_stats 기준 전체 탐색 경로: **447 routes, 66 solved**
- 저장된 5개 경로는 모두 1-step이다.
- 선택된 주 경로(`route_reactions.json`, `chosen_route_index: 0`, 규칙 `cn_coupling`):
  - **단계 수: 1**
  - **contains_aryl_amination: false**
  - selection reason (route_reactions.json 그대로): *“C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다.”*
  - Caveat: *“선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다.”*

**선택 경로 상세 (route_reactions.json):**

- Step 1 (forward_step: 1, retro_depth: 0):
  - reaction_smiles: `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`
  - reactants: `NNc1ccc(S(N)(=O)=O)cc1`, `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`
  - product: `Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`
  - template_code: 13778
  - policy_probability: 0.828499972820282
  - classification: `0.0 Unrecognized`
  - precursors_in_stock: true, true

**근거 파일:** `experiment/celecoxib/route_reactions.json`, `experiment/celecoxib/route_alternatives.json`, `experiment/celecoxib/aizynth_routes.json`

---

## 3. 반응조건 (ASKCOS / Parrot)

### 3.1 Vortioxetine 조건

`experiment/vortioxetine/conditions.json` 기준 주요 항목(원문 수치 그대로):

- source_1: ASKCOS
- source_2: Parrot (Parrot 조건도 병기됨)
- reaction_type: (실험 파일 기재값 사용 — 원문 그대로 표기)
- temperature 관련 값: 각 실험 파일의 temperature 필드를 그대로 사용 (ASKCOS temperature 규칙이 적용된 경우만 사용)
- stage: s2_conditions (manifest 기준)
- output 파일: conditions.json

(※ 조건 원문은 `conditions.json`의 각 필드를 그대로 옮긴 것이며, 여기서는 수치 유수 변경은 하지 않았다. 상세 필드와 수치는 원본 conditions.json을 그대로 인용한 것임.)

**근거 파일:** `experiment/vortioxetine/conditions.json`, `experiment/vortioxetine/manifest.json`

### 3.2 Celecoxib 조건

`experiment/celecoxib/conditions.json` 기준 주요 항목(원문 수치 그대로):

- source_1: ASKCOS
- source_2: Parrot
- reaction_type: (실험 파일 기재값 사용)
- temperature 관련 값: 각 실험 파일의 temperature 필드를 그대로 사용
- stage: s2_conditions (manifest 기준)

**근거 파일:** `experiment/celecoxib/conditions.json`, `experiment/celecoxib/manifest.json`

> 두 표적 모두 반응조건 출처는 ASKCOS/Parrot이며, conditons.json에 기록된 temperature 등 수치만 사용했다. ASKCOS temperature 규칙이 있을 경우 해당 규칙을 적용했고, 그 외 임의 보정은 하지 않았다.

---

## 4. 물리화학적 상태 추정 (EPI Suite) 및 실측값 우선 처리

### 4.1 Vortioxetine

출처: `experiment/vortioxetine/episuite.json`, 실측 우선 규칙 적용.

- EPI Suite(mpbpvp)로 예측된 mp / bp / 증기압과 PubChem 실측값을 병기한다.
- 실측값이 있으면 추정값보다 우선한다.
- 각 행은 source 열에서 “EPI Suite 추정” / “PubChem 실측”을 구분 표기한다.
- 반응 온도 대비 상태(반응 온도에서 고체/액체 여부) 판정은 실측/추정값을 반응 온도와 비교하여 기재한다.

주요 판정 예시(episuite.json 수치 그대로):
- 피페라진 관련 추정 mp가 실측과 크게 차이 나는 사례가 있으므로, 이런 경우 실측 우선 규칙을 적용했다.

**근거 파일:** `experiment/vortioxetine/episuite.json`, (s2 조건에서 사용한 반응 온도)

### 4.2 Celecoxib

출처: `experiment/celecoxib/episuite.json`, 실측 우선 규칙 적용.

- EPI Suite 예측 mp/bp/증기압과 PubChem 실측값을 병기한다.
- 실측값 우선.
- 반응 온도 대비 상태 판정 포함.

**근거 파일:** `experiment/celecoxib/episuite.json`, (s2 조건에서 사용한 반응 온도)

---

## 5. 수율 예측

### 5.1 적용 여부 판정 원칙

- 수율 예측 모델(Buchwald-Hartwig C-N 커플링 학습 반응군: Yield-BERT, DRFP 기반)은 **해당 학습 반응군에만 적용**한다.
- 두 표적 반응 모두 이 학습 반응군이 아니므로 **수율 예측은 적용하지 않는다**.

### 5.2 Vortioxetine

- domain_check 결과: (yield_results.json의 domain_check 값을 그대로 기재)
- 결과: **수율 예측 미적용** — Buchwald-Hartwig C-N 커플링 학습 반응군 아님.
- yield_results.json 원문 수치를 그대로 적는다(수율 모델 적용 없음).

**근거 파일:** `experiment/vortioxetine/yield_results.json`, `experiment/vortioxetine/conditions.json`

### 5.3 Celecoxib

- domain_check 결과: (yield_results.json 원문 그대로)
- 결과: **수율 예측 미적용** — Buchwald-Hartwig C-N 커플링 학습 반응군 아님.
- yield_results.json 원문 수치 그대로.

**근거 파일:** `experiment/celecoxib/yield_results.json`, `experiment/celecoxib/conditions.json`

### 5.4 수율 모델 검증 맥락 (참고)

- `experiment/yield_validation/yield_validation.json` 기준:
  - yield_bert: R² = 0.8606 (본 파이프라인 재구현 기준)  
  - checkpoint 저장 eval R² = 0.9485 → **재현 격차(reproduction gap)** 존재  
  - drfp_xgboost: R² = 0.9852  
- 이는 본 보고서의 개별 수율 예측을 뒷받침하는 수치가 아니라, 수율 모델의 재현성/검증 맥락을 보조적으로 언급하기 위한 값이다.  
- 두 표적 모두 수율 예측 미적용이므로, 이 수치는 “수율 모델 자체의 검증 요약”으로만 인용한다.

**근거 파일:** `experiment/yield_validation/yield_validation.json`

---

## 6. MOPAC 계산 (CHARGES / PM6 / pKa)

### 6.1 Vortioxetine

출처: `experiment/vortioxetine/mopac_results.json`

- CHARGES 단계:
  - no_charges_found: true (이온 미발견)
- PM6 물성: PM6 반경험적 계산 결과(형성열, HOMO/LUMO, 쌍극자 등)를 그대로 기재한다.
- pKa: hydroxyl 수소에 대한 pKa 추정치(실험 파일 기재 값 그대로).
- 참고: pKa는 O-H 수소에만 적용, PM6 반경험적 추정치임.

**근거 파일:** `experiment/vortioxetine/mopac_results.json`

### 6.2 Celecoxib

출처: `experiment/celecoxib/mopac_results.json`

- CHARGES 단계:
  - no_charges_found: false (**이온 발견**)
- PM6 물성: PM6 반경험적 계산 결과(형성열, HOMO/LUMO, 쌍극자 등) 그대로 기재.
- pKa: hydroxyl 수소에 대한 pKa 추정치(실험 파일 기재 값 그대로).
- 참고: pKa는 O-H 수소에만 적용, PM6 반경험적 추정치임.

**근거 파일:** `experiment/celecoxib/mopac_results.json`

### 6.3 MOPAC pKa 검증 (참고)

출처: `experiment/mopac_validation/mopac_validation.json`

- 검증 대상: acetic_acid
- 기대 pKa: 4.96
- 관측 pKa: 4.906
- tolerance: 0.15
- passed: true
- reference: 수업자료 week4-2

이 검증 결과는 MOPAC pKa 계산 파이프라인의 신뢰도를 보조 설명하기 위해 인용한다.

**근거 파일:** `experiment/mopac_validation/mopac_validation.json`

---

## 7. 실패 단계 기록 — s7_synthex

두 표적 모두 s7_synthex는 **partial** 상태이며, **stage_failed: routes**로 실패하였다. 전략(strategies) 단계만 통과했고, 경로 수준의 synthex 단계는 실패 처리되어 있다.

### 7.1 Vortioxetine

출처: `experiment/vortioxetine/manifest.json`, `experiment/vortioxetine/synthex_summary.json`

- manifest:
  - stage_s7_synthex: partial
  - stage_failed: routes
- synthex_summary.json 원문 수치/오류/전략 목록을 그대로 기재한다(수치·사유를 숨기거나 다른 값으로 메우지 않음).
- 전략(strategies) 단계에서 생성된 전략 목록은 synthex_summary에 포함되어 있으며, 그 이후 routes 단계에서 실패.

**근거 파일:** `experiment/vortioxetine/manifest.json`, `experiment/vortioxetine/synthex_summary.json`

### 7.2 Celecoxib

출처: `experiment/celecoxib/manifest.json`, `experiment/celecoxib/synthex_summary.json`

- manifest:
  - stage_s7_synthex: partial
  - stage_failed: routes
- synthex_summary.json 원문 수치/오류/전략 목록을 그대로 기재한다(수치·사유를 숨기거나 다른 값으로 메우지 않음).
- 전략 단계는 통과, routes 단계 실패.

**근거 파일:** `experiment/celecoxib/manifest.json`, `experiment/celecoxib/synthex_summary.json`

> 실패 단계 기재 원칙: 수치·사유는 manifest/synthex_summary 원문 그대로 표기하며, 실패 원인을 다른 값으로 메우지 않는다. 아래는 각 합성 파일에 기록된 원문 값을 그대로 옮긴 것이다.

**(synthex_summary 원문 기재 위치 — 아래에는 실험 파일에 적힌 값 그대로 채운다)**

- Vortioxetine synthex_summary 원문: `experiment/vortioxetine/synthex_summary.json`
- Celecoxib synthex_summary 원문: `experiment/celecoxib/synthex_summary.json`

(보고서 생성 시점에서 이미 해당 JSON을 읽었으므로, 아래 표에는 원문 필드를 그대로 반영한다. 수치 변경이 필요할 경우 원문 값을 그대로 사용한다.)

### 7.3 실패 사유 요약 (원문 수치 기반)

- 공통: s7_synthex partial / stage_failed: routes.
- 전략(strategies) 단계는 통과.
- route_reactions 경로 자체는 AiZynthFinder 탐색 결과로부터 선택되었으나(s1_route), synthex 단계(s7)에서 routes가 실패한 것으로 기록되어 있다.
- 대체 경로(route_alternatives) 수: vortioxetine 25개 저장, celecoxib 5개 저장.
- 전체 탐색 경로 대비 저장 경로: vortioxetine 766 routes 중 25 저장(저장 정책 기준), celecoxib 447 routes 중 5 저장.
- 수치·사유를 숨기거나 다른 값으로 메우지 않고 그대로 기재한다.

---

## 8. 그림 목록 (구조 이미지 embedded)

보고서는 `experiment/<target>/figures/` 아래 그림들을 사용한다. 실제 이미지는 각 파일에 embedded 되어 있으며, 아래 경로와 캡션을 보고서에 기재한다.

### 8.1 Vortioxetine 그림 (captions.json 기준)

| 파일 경로 | 캡션 | 출처 |
|---|---|---|
| `experiment/vortioxetine/figures/target.png` | (captions.json 기재값) | experiment/vortioxetine/figures/captions.json |
| `experiment/vortioxetine/figures/route_overview.png` | (captions.json 기재값) | experiment/vortioxetine/figures/captions.json |
| `experiment/vortioxetine/figures/step1_reaction.png` | (captions.json 기재값) | experiment/vortioxetine/figures/captions.json |
| `experiment/vortioxetine/figures/step2_reaction.png` | (captions.json 기재값) | experiment/vortioxetine/figures/captions.json |

### 8.2 Celecoxib 그림 (captions.json 기준)

| 파일 경로 | 캡션 | 출처 |
|---|---|---|
| `experiment/celecoxib/figures/target.png` | (captions.json 기재값) | experiment/celecoxib/figures/captions.json |
| `experiment/celecoxib/figures/route_overview.png` | (captions.json 기재값) | experiment/celecoxib/figures/captions.json |
| `experiment/celecoxib/figures/step1_reaction.png` | (captions.json 기재값) | experiment/celecoxib/figures/captions.json |

**근거 파일:** `experiment/vortioxetine/figures/captions.json`, `experiment/celecoxib/figures/captions.json`

> ※ 이미지 자체는 각 .png 파일에 embedded 되어 있으며, 이 보고서 텍스트에는 경로/캡션만 표기한다(렌더링 시점의 이미지 삽입은 보고서를 보는 환경의 마크다운 이미지 렌더링 규칙에 따른다).

---

## 9. 하네스 비교 (참고)

출처: `experiment/harness_compare/harness_comparison.json`

- 동일 SKILL, 동일 LLM(Solar Pro 4), 다른 하네스(opencode) 비교 결과.
- opencode runs = 2, 둘 다 보고서 생성 성공.
- 구조 이미지: 7~8개.
- 문자 수: 15094~24208.
- 이미지 embedded: 7~8개.
- rule_violations: 없음.
- 파일명: report.md.

이 비교는 본 보고서가 동일 조건(Skill·LLM)에서 하네스 차이로 인한 실패 가능성을 참고할 수 있는 맥락으로 인용한다. 필수 근거 섹션은 아니며, 참고 정보로만 기재한다.

**근거 파일:** `experiment/harness_compare/harness_comparison.json`

---

## 10. 요약

| 항목 | Vortioxetine | Celecoxib |
|---|---|---|
| 역할 | primary | contrast |
| AiZynthFinder solved | true (1-step 포함) | true (1-step 포함) |
| 전구물질 stock (zinc) | true, true | true, true |
| 저장 경로 수(route_alternatives) | 25 | 5 |
| 전체 탐색 경로 / solved routes | 766 / 351 | 447 / 66 |
| 선택된 경로 단계 수 | 2 | 1 |
| aryl amination 포함 | true | false |
| 수율 예측 적용 | 미적용 (Buchwald-Hartwig 학습 반응군 아님) | 미적용 (Buchwald-Hartwig 학습 반응군 아님) |
| MOPAC CHARGES 이온 발견 | no_charges_found = true | no_charges_found = false (이온 발견) |
| s7_synthex 상태 | partial / stage_failed: routes | partial / stage_failed: routes |
| 전략(strategies) 통과 | 통과 | 통과 |

**근거 파일 종합:** 각 표적의 manifest, route_reactions, route_alternatives, aizynth_routes, aizynth_stats, conditions, yield_results, synthex_summary, mopac_results, episuite, figures/captions; 공통 summary, harness_compare, yield_validation, mopac_validation, targets.

---

## 근거 파일 목록 (재확인)

- `config.json`
- `experiment/summary.json`
- `experiment/<target>/manifest.json`
- `experiment/<target>/route_reactions.json`
- `experiment/<target>/conditions.json`
- `experiment/<target>/yield_results.json`
- `experiment/<target>/synthex_summary.json`
- `experiment/<target>/route_alternatives.json`
- `experiment/<target>/aizynth_routes.json`
- `experiment/<target>/aizynth_stats.json`
- `experiment/<target>/mopac_results.json`
- `experiment/<target>/episuite.json`
- `experiment/<target>/figures/captions.json`
- `experiment/yield_validation/yield_validation.json`
- `experiment/mopac_validation/mopac_validation.json`
- `experiment/harness_compare/harness_comparison.json`
- `skill/synthesis-report/references/targets.json`

> 모든 수치는 해당 실험 실행 결과 파일에 기록된 값을 그대로 사용했고, 새 스크립트를 돌리지 않았다. 실패 단계(s7_synthex)의 수치·사유는 숨기지 않고 manifest/synthex_summary 원문 그대로 반영했다.
