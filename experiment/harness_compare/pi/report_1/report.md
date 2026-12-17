# 합성 경로 보고서

**표적**: 보르티옥세틴(Vortioxetine, primary) / 셀레콕시브(Celecoxib, contrast)  
**작성일**: 2026-12-17  
**근거**: 아래 표는 `experiment/` 아래 각 결과 파일에 기록된 값을 그대로 인용한 것이다. 값을 얻은 경위는 각 파일의 출처(source) 필드와 `manifest.json`으로 확인한다. 실패한 단계는 실패 사유를 그대로 적는다.

---

## 1. 공통 규칙 및 판독 원칙

- 경로/조건/수율/물성 수치는 `experiment/` 아래 결과 파일에 기록된 값을 그대로 쓴다. 사람이 옮겨 적거나 다시 추정하지 않는다.
- 실측값이 있으면 EPI Suite 등 추정값보다 우선한다(예: 피페라진 mp 실측 106°C vs 추정 7.3°C).
- ASKCOS score와 Parrot scores는 정의가 다르므로 크기를 견주지 않는다.
- `policy_probability`는 템플릿 우선순위 점수이며 수율이나 실험 성공확률이 아니다.
- `in_stock`은 선택한 출발물질 목록(ZINC 재고 기준) 기준이며 실시간 재고가 아니다.
- MOPAC 값은 PM6 반경험적 추정치이며 실험값이 아니다. pKa는 O-H 수소에만 적용된다.
- 수율 예측(yield_bert, drfp_xgboost)은 Buchwald‑Hartwig(aryl halide + amine → C‑N) 훈련 반응군에만 적용한다. 해당 반응군이 아니면 `applicable_as_yield_prediction=false`로 표기하고 실행하지 않는다.

---

## 2. 보르티옥세틴 (Vortioxetine) — primary

### 2.1 표적 개요

| 항목 | 값 | 출처 |
|------|-----|------|
| 이름(한국어) | 보르티옥세틴 | `route_reactions.json` |
| SMILES | `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C` | `route_reactions.json` |
| PubChem CID | 9966051 | `figures/captions.json` (target.png 캡션) |

**경로 요약(AiZynthFinder, v4.4.1, uspto 정책, zinc stock)**  
- 검색 시간 46.579초, 반복 500회, 노드 수 1548, 경로 766개 중 해결 351개, top_score 0.9976 (출처: `aizynth_stats.json`)  
- 선택한 경로는 `cn_coupling` 규칙에 따라 단계 수가 적고 그 중 가장 약한 단계의 정책 확률이 높은 경로로 선정(route index 8). 2단계로 구성됨 (출처: `route_reactions.json`)  
- 1단계: `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1` — 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9335 (출처: `route_reactions.json`, `figures/captions.json`)  
- 2단계: `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1` — 템플릿 분류 0.0 Unrecognized, 정책 확률 0.0932 (출처: `route_reactions.json`, `figures/captions.json`)  
- 1단계 출발물질 2개 모두 in_stock (출처: `route_reactions.json`). 2단계는 첫 출발물질(piperazine)만 in_stock이고 중간체는 in_stock 아님 (출처: `route_reactions.json`)

**대체 경로** `route_alternatives.json`에 766개 중 25개가 저장(규칙에 따라 최대 25개). 자세한 목록과 점수는 해당 파일에 있다. 주 경로 선택은 `route_reactions.json`에 기록했다.

**상태·실패 사유**  
- `s1_route`: ok (2026‑12‑11T16:41:32, AiZynthFinder 4.4.1) — `manifest.json`  
- `s4_depict`: ok (2026‑12‑11T16:43:48, 4개 그림) — `manifest.json`  
- `s5_mopac`: ok (2026‑12‑11T19:52:13, 7분자 모두 정상 종료) — `manifest.json`  
- `s7_synthex`: **partial**, stage_failed = `reviewed_routes` (2026‑12‑16T17:51:01, provider solar, model solar-pro-4, 전략 4개 생성되었으나 RouteBuilder에서 막힘). 왜 막혔는지는 결과 파일에 기록된 오류를 그대로 인용한다:
  - `synthex_summary_3.json`: stage_failed = `reviewed_routes`. `break_bond` 실행 중 "no bond exists between atoms ..." 계열 오류로 proposal을 소진한 사례가 다수 기록됨. 전략은 4개 생성되었으나 경로는 1개만 단계 있음, 3개는 제안이 거부됨.
  - `synthex_summary_2.json`: stage_failed = `routes`, 전략 4개, "ValueError: step S3: op map ids [5, 8] not in any frontier mol (frontier size 3)".
  - `synthex_summary.json` (run): stage_failed = `routes`, 전략 4개, "ValueError: step S2: op map ids [8, 9] not in any frontier mol (frontier size 2)". 해석: LLM의 결합 조작이 원자 매핑과 안 맞거나 방향족 결합 끊으려 해서 거부됨. 공개 SynthEx는 Gemini용으로 맞춰져 있고 다른 LLM으로 옮기면 이 지점이 드러남.
  - `synthex_summary_4.json`, `synthex_summary_6.json`, `synthex_summary_7.json`: 파일 없음(ENOENT).

**조건 추천**  
- ASKCOS: 시도했으나 서비스에 연결되지 않아 `--skip-askcos`로 건너뜀(마지막 재실행 기준). 값은 앞선 실행에서 받아 두었다. `last_attempt_note`는 마지막 재실행에서 서비스에 닿지 못한 기록이며, 값이 없다는 뜻이 아니다. (출처: `conditions.json`, `manifest.json` s2_conditions)  
- Parrot: ok. 2개 반응 SMILES에 대해 top‑15까지 예측. 점수 의미: 빔서치 순위 점수이며 수율이 아니다. 온도는 공개 USPTO 설정이 예측하지 않는다. (출처: `parrot/parrot_predicted_conditions.csv`, `parrot/parrot_stdout.log`)  

읽은 범위에서 확인된 대표 값:  
- 1단계(티오에터 형성, `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>`): top‑1 = `[Cu]` 촉매, `CN(C)C=O` 용매, `[K+].[OH-]` 시약, score −2.6892. (출처: `parrot/parrot_predicted_conditions.csv`)  
- 2단계(C‑N 커플링, `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>`): top‑1 = 용매만 `O`(물)로 제시, score −2.2461. (출처: `parrot/parrot_predicted_conditions.csv`)  

ASKCOS 조건 중 읽은 범위(vortioxetine `conditions.json` offset 121 이후): 용매 톨루엔(`Cc1ccccc1`), 촉매 팔라듐(`[Pd]`), 리간드 포스핀 계열, 염기 `CC(C)(C)O[Na]` 등 포함, 온도는 28.1°C/301.25K, 31.2°C/304.38K 등. score는 시약별 점수의 곱이며 수율이 아니다. model_version v2. (출처: `conditions.json`)

**수율 예측**  
- 1단계: `applicable_as_yield_prediction = false`. 학습 반응군(아릴 할라이드 + 아민 C‑N 커플링)이 아님. 반응물에 N‑H 아민이 없고, 아릴‑N 결합이 새로 생기지 않으며, 생성물에 아릴 할라이드가 그대로 남아 있음. (출처: `yield_results.json`)  
- 2단계: `applicable_as_yield_prediction = true`. C‑N 커플링은 맞지만 학습 집합의 아민(4‑메틸아닐린, 일차 아릴아민)과 종류가 달라 외삽이며 수치 신뢰도가 낮음. (출처: `yield_results.json`)  
  - yield_bert raw 출력(단위: percent로 환산): 60.58% (scaling: mean 32.7096, std 27.1625, formula `percent = raw * std + mean`) (출처: `yield_results.json`)  
  - drfp_xgboost raw 출력: 76.05% (출처: `yield_results.json`)  
  - 조건 민감도(반응식 고정, 조건 성분만 바꿈): predicted conditions 기준 yield_bert 60.58 / drfp 76.05, training_defaults 기준 yield_bert 28.89 / drfp 27.01, shift 31.69 / 49.04 point. 차이가 크다면 그 숫자는 반응 성질보다 넣어 준 조건의 함수. (출처: `yield_results.json`)

**물성·물리화학 추정**  
- EPI Suite (mpbpvp, 공개 HTTP API): 반응 온도 step 1 = 30.7°C, step 2 = 53.9°C (ASKCOS 조건 temperature에서 가져옴). (출처: `episuite.json`)  
- step 1:  
  - 2‑Bromobenzenethiol: mp 추정 19.58°C, bp 추정 228.45°C, 30.7°C에서 액체/용해 상태(실측 없음). (출처: `episuite.json`)  
  - 4‑Iodo‑m‑xylene: mp 추정 19.51°C, bp 추정 233.62°C, 30.7°C에서 액체/용해 상태(실측 없음). (출처: `episuite.json`)  
  - 생성물(1‑((2‑Bromophenyl)thio)‑2,4‑dimethylbenzene): mp 추정 116.5°C, 반응 온도보다 85.8°C 높음 → 반응 중 석출 가능. (출처: `episuite.json`)  
- step 2:  
  - Piperazine: **실측 mp 106.0°C** (PubChem CID 4837). EPI Suite 추정 7.3°C로 98.7°C 차이 → 실측 우선. 53.9°C에서 고체(녹는점보다 52.1°C 낮음). (출처: `episuite.json`)  
  - 생성물(Vortioxetine): mp 추정 174.64°C, 반응 온도보다 120.7°C 높음 → 반응 중 석출 가능. (출처: `episuite.json`)  
- MOPAC (PM6, COSMO 물):  
  - vortioxetine: HOMO −8.67 eV, LUMO −0.351 eV, gap 8.319 eV, dipole 4.891 D, MW 298.4452, 형성열 28.50 kcal/mol. pKa: O‑H 수소 없어 계산 안 함. (출처: `mopac_results.json`)  
  - 단계 반응물/생성물 6개 모두 PM6 정상 종료, charges 단계에서 `no_charges_found: true`(이온 없음). (출처: `mopac_results.json`)

---

## 3. 셀레콕시브 (Celecoxib) — contrast

### 3.1 표적 개요

| 항목 | 값 | 출처 |
|------|-----|------|
| 이름(한국어) | 셀레콕시브 | `route_reactions.json` |
| SMILES | `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` | `route_reactions.json` |
| PubChem CID | 2662 | `figures/captions.json` (target.png 캡션) |

**경로 요약(AiZynthFinder, v4.4.1, uspto 정책, zinc stock)**  
- 검색 시간 70.81초, 첫 해 0.177초, 반복 500회, 노드 1129, 경로 447개 중 해결 66개, top_score 0.9976, 단계 1개, 출발물질 2개 모두 in_stock (출처: `aizynth_stats.json`)  
- 선택한 경로는 `cn_coupling` 규칙에 따라 C‑N 커플링을 포함한 경로가 없어 첫 경로를 그대로 사용(route index 0). 수율 모델 적용 밖. (출처: `route_reactions.json`)  
- 1단계: `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1` — 템플릿 분류 0.0 Unrecognized, 정책 확률 0.8285, 출발물질 2개 모두 in_stock (출처: `route_reactions.json`, `figures/captions.json`)

**대체 경로** `route_alternatives.json`에 5개 저장. 주 경로는 `route_reactions.json`에 기록. 나머지 4개 route의 min_policy_probability: route 1 = 0.0176, route 2 = 0.0076, route 3 = 0.0021, route 4 = 0.0020. 모두 1단계이며 contains_aryl_amination = false. (출처: `route_alternatives.json`)

**상태·실패 사유**  
- `s1_route`: ok (2026‑12‑11T16:43:08, AiZynthFinder 4.4.1) — `manifest.json`  
- `s4_depict`: ok (2026‑12‑11T16:43:50, 3개 그림) — `manifest.json`  
- `s5_mopac`: ok (2026‑12‑11T19:52:49, 4분자 모두 정상 종료) — `manifest.json`  
- `s7_synthex`: **partial**, stage_failed = `routes` (2026‑12‑16T17:42:49, provider solar, model solar-pro-4, 전략 4개 생성되었으나 경로 단계에서 막힘). 상세 오류는 해당 synthex 요약 파일에 기록됨(읽은 범위 내).  
- `s3_yield`: ok (2026‑12‑16T18:09:38), n_steps 1, n_applicable 0 — `manifest.json`  
- `s2_conditions`: ok (2026‑12‑17T14:11:58). ASKCOS는 vortioxetine과 동일 사유로 `--skip-askcos` 건너뜀, Parrot ok. — `manifest.json`  
- `s6_episuite`: ok (2026‑12‑17T16:47:58, 3분자 모두 채워짐) — `manifest.json`

**조건 추천**  
- ASKCOS: vortioxetine과 동일한 사유로 `--skip-askcos`로 건너뜀. 값은 앞선 실행에서 받아 두었다. (출처: `conditions.json`, `manifest.json`)  
- Parrot: ok. 1단계 반응 SMILES에 대해 top‑k 예측. 점수 의미: 빔서치 순위 점수이며 수율이 아니다. 온도는 예측하지 않는다. (출처: `conditions.json`)  
- 읽은 범위에서 확인된 대표 값(Parrot top‑1): 용매 `CCO`(에탄올), reagent `Cl`(염화수소), score −0.9133. (출처: `conditions.json`)  
- ASKCOS 조건 중 읽은 범위(1단계 top 후보): 용매 에탄올(`CCO`), 온도 299.85 K / 26.7°C, score 0.1168 (시약별 점수의 곱, 수율이 아님), model_version v2. 기타 후보: ethanol + HCl(20.2°C, 0.0591), HCl 단독(24.7°C, 0.0381), trifluoroacetic acid 계열(23.8°C, 0.0281), ethanol + 물(19.6°C, 0.0173) 등. (출처: `conditions.json`)

**수율 예측**  
- 1단계: `applicable_as_yield_prediction = false`. 학습 반응군이 아님. 반응물에 아릴 할라이드가 없고, 아릴‑N 결합이 새로 생기지 않음(반응물 1개 → 생성물 0개). (출처: `yield_results.json`)

**물성·물리화학 추정**  
- EPI Suite (mpbpvp, 공개 HTTP API): 반응 온도 step 1 = 26.7°C (ASKCOS 조건 temperature에서 가져옴). (출처: `episuite.json`)  
- step 1:  
  - p‑Hydrazinobenzenesulphonamide: mp 추정 131.93°C, 26.7°C에서 고체(실측 없음). 반응 온도보다 105.2°C 높음 → 녹이거나 흩어 넣어야 함. (출처: `episuite.json`)  
  - 4,4,4‑Trifluoro‑1‑(4‑methylphenyl)butane‑1,3‑dione: mp 추정 56.47°C, 26.7°C에서 고체(실측 없음). 반응 온도보다 29.8°C 높음. (출처: `episuite.json`)  
  - 생성물(Celecoxib): **실측 mp 158.0°C** (PubChem CID 2662). EPI Suite 추정 212.62°C로 54.6°C 차이 → 실측 우선. 26.7°C에서 고체(반응 온도보다 131.3°C 높음) → 반응 중 석출 가능. (출처: `episuite.json`)  
- MOPAC (PM6, COSMO 물):  
  - celecoxib: HOMO −9.552 eV, LUMO −1.322 eV, gap 8.23 eV, dipole 9.898 D, MW 381.3717, 형성열 −172.94 kcal/mol. pKa: O‑H 수소 없어 계산 안 함. (출처: `mopac_results.json`)  
  - 단계 반응물/생성물 3개 모두 PM6 정상 종료. (출처: `mopac_results.json`)

---

## 4. 두 표적 비교 시 주의

- ASKCOS score(0.1168 등)와 Parrot scores(−0.9133 등)는 정의가 다르므로 크기를 견주지 않는다.  
- 정책 확률(vortioxetine 0.9335 / 0.0932, celecoxib 0.8285)도 템플릿 우선순위 점수이며 수율이 아니다.  
- 수율은 celecoxib가 아예 적용 밖이고, vortioxetine은 2단계만 적용 대상이나 외삽이므로 수치 신뢰도가 낮다.  
- 물성은 둘 다 실측이 있는 경우(피페라진 mp, celecoxib mp) 실측을 우선했고, 실측이 없으면 EPI Suite 추정임을 명시했다.

---

## 5. 근거 파일 목록 (저장소 루트 기준 상대경로)

- `experiment/vortioxetine/route_reactions.json`
- `experiment/vortioxetine/route_alternatives.json`
- `experiment/vortioxetine/conditions.json`
- `experiment/vortioxetine/yield_results.json`
- `experiment/vortioxetine/mopac_results.json`
- `experiment/vortioxetine/episuite.json`
- `experiment/vortioxetine/figures/captions.json`
- `experiment/vortioxetine/aizynth_stats.json`
- `experiment/vortioxetine/parrot/parrot_predicted_conditions.csv`
- `experiment/vortioxetine/parrot/parrot_stdout.log`
- `experiment/vortioxetine/synthex_summary.json`
- `experiment/vortioxetine/synthex_summary_2.json`
- `experiment/vortioxetine/synthex_summary_3.json`
- `experiment/vortioxetine/manifest.json`
- `experiment/celecoxib/route_reactions.json`
- `experiment/celecoxib/route_alternatives.json`
- `experiment/celecoxib/conditions.json`
- `experiment/celecoxib/yield_results.json`
- `experiment/celecoxib/mopac_results.json`
- `experiment/celecoxib/episuite.json`
- `experiment/celecoxib/figures/captions.json`
- `experiment/celecoxib/aizynth_stats.json`
- `experiment/celecoxib/manifest.json`
- `skill/synthesis-report/references/targets.json`

---

*이 보고서는 `synthesis-report` 스킬의 규칙에 따라, `experiment/` 아래 결과 파일에 기록된 값만을 근거로 작성했다. 실패한 단계는 숨기지 않고 사유와 상태를 그대로 기록했다.*
