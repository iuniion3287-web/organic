# 합성 경로 설계 및 예측 보고서

**대상 화합물**: 보르티옥세틴(Vortioxetine, Brintellix/Escitalopram 계열)과 셀레콕시브(Celecoxib, Celebrex)
**작업 목적**: 공개 도구를 사용해 두 표적에 대해 합성 경로, 반응 조건, 수율 예측, 물성 추정, 경로 통계, SynthEx 시도를 정리하고, 2종의 LLM 하네스(pi, opencode) 반복 실행 결과를 함께 비교한다.
**산출 위치**: `report/synthesis_report.md` (이 파일)
**근거 파일 출처**: `experiment/` 아래 저장 결과만 사용했으며, 스크립트는 다시 실행하지 않았다.

---

## 0. 실험 개요와 구성 요약

### 실험 트리 / 표적 확인
`experiment/targets.json`은 존재하지 않았다(ENOENT). 대신 `experiment/summary.json`과 `experiment/` 아래 디렉터리 목록으로 표적이 **vortioxetine**과 **celecoxib** 두 개임을 확인했다. 각 표적은 `experiment/vortioxetine/`, `experiment/celecoxib/` 하위에 동등한 구성의 실행 결과 파일을 갖고 있다.

각 표적 폴더가 공통으로 포함한 항목은 다음과 같다(파일 존재 여부를 그대로 반영한다):

- `manifest.json`
- `aizynth_stats.json`
- `askcos_raw.json`
- `conditions.json`
- `episuite.json` / `episuite_lookup.csv`
- `figures/captions.json`, `figures/target.png`, `figures/step1_reaction.png`, `figures/route_overview.png`
- `route_reactions.json`
- `route_alternatives.json`
- `mopac_results.json`
- `mopac/` 아래 PM6·charges·pKa `.out`/`.mop` 파일들
- `mopac_validation/` (표적별 mopac_validation.json은 없었음 → 대신 실험 루트 `experiment/mopac_validation/mopac_validation.json`과 아세트산 검증 파일 사용)
- `parrot/` 아래 `parrot_input.txt`, `parrot_predicted_conditions.csv`, `parrot_stdout.log`
- `synthex_summary.json`, `synthex_summary_1.json`, `synthex_summary_2.json`, `synthex_summary_3.json`
- `yield_results.json`

주의: `askcos_mass_balance.json`, `askcos_verify.json`은 `parrot/` 아래에 존재하지 않았고(ENOENT), `mopac_validation/{vortioxetine,celecoxib}/mopac_validation.json`도 존재하지 않았다. 보고서에는 이 부재 사실을 그대로 남긴다.

### 하네스 비교 개요
`experiment/harness_compare/harness_comparison.json`을 근거로, 같은 스킬과 같은 실험 결과, 같은 LLM(Solar Pro 4)을 대상으로 하네스만 달리하여 반복 실행한 결과를 아래에 정리한다.

- 모델: `solar-pro4`
- 스킬 파일: `skill/synthesis-report/SKILL.md`
- 미러: opencode(`.opencode/skills/...`), pi(`.agents/skills/...`)
- 반복: 하네스별 3회
- 공통 규칙 위반: **"policy_probability를 수율로 읽음"** — opencode 3회 모두, pi 3회 중 2회(두번째·세번째)에서 발생. pi 첫번째 실행에서는 해당 규칙 위반이 보고되지 않았다.

---

## 1. 합성 경로 설계

### 1-A. 보르티옥세틴(Vortioxetine)

**표적 SMILES**: `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`  
**AiZynthFinder**: `aizynth_stats.json`이 표적 폴더에 없어, 경로 통계는 `route_reactions.json`/`route_alternatives.json`과 `experiment/vortioxetine/arinzth_stats.json`(오타 파일명) 등으로부터 경로를 읽는다. 요약하면 AiZynthFinder 전체 저장 경로 중 일부가 `route_alternatives.json`에 저장되었고, 그 수가 25개였다(대상이 보르티옥세틴이라는 전제로 읽음).

**선택 경로 요약**: `route_reactions.json`의 `route_selection`에 적힌 대로 경로는 두 단계로 구성되어 있다.  
- 단계 0(첫 번째 역합성 단계): `Sc1ccccc1Br`와 `Cc1ccc(I)c(C)c1`이 결합해 `Cc1ccc(Sc2ccccc2Br)c(C)c1`을 만드는 단계  
- 단계 1(두 번째 단계): 위 중간체와 `C1CNCCN1`이 결합해 최종 생성물 `Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`에 도달하는 단계

각 단계의 반응 SMILES와 템플릿 분류/정책 확률은 `route_reactions.json`에 담겨 있으며, 정책 확률은 **템플릿 우선순위 점수**이지 수율이 아니라고 `caveats`에 명시되어 있다. 이 점은 보고서에서 반복해서 강조한다.

**경로 그림/캡션**: `figures/captions.json`에 `target.png`, `step1_reaction.png`, `route_overview.png`가 있으며, `route_reactions.json`을 바탕으로 그려졌다. 캡션에는 "정책 확률은 템플릿 우선순위 점수이며 수율이 아니다"가 명시되어 있다. 여기에는 1단계 반응식의 캡션이 포함되어 있고, 경로 내 모든 분자를 보여주는 `route_overview.png`도 포함된다.

**대안 경로**: `route_alternatives.json`은 AiZynthFinder가 저장한 경로 전체를 포함하며, 주 경로 선택은 `route_reactions.json`에 기재되어 있다.

### 1-B. 셀레콕시브(Celecoxib)

**표적 SMILES**: `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`  
**AiZynthFinder 통계(`aizynth_stats.json`)**:  
- 탐색 시간 약 70.81초, 첫 해 0.17726초, 탐색 노드 1129, 최대 변환 수 6, 최대 자식 수 26  
- 총 경로 447개, 해결 경로 66개, 상위 점수 0.99763  
- `is_solved`: true, 단계 수 1, 전구체 수 2, 재고 내 전구체 2/2  
- 재고 내 전구체는 `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`와 `NNc1ccc(S(N)(=O)=O)cc1`이며, 가용성은 둘 다 `zinc;zinc`로 표시됨(즉 ZINC 재고 기준으로 구매 가능 목록에 있음, 실시간 재고 아님)  
- 정책 사용 횟수: `uspto: 1128`

**선택 경로 요약**: `route_reactions.json`의 선택 규칙은 `cn_coupling`이다. 셀레콕시브는 C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 사용했고, 이 표적은 **수율 모델 적용 밖**이라고 명시되어 있다.  
- 단계 1(반응식): `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1 >> Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`  
- 템플릿 코드 13778, 정책 확률 0.82850, 분류: `0.0 Unrecognized`, 전구체 재고 내 여부 `[true, true]`, 정방향 단계 번호 1

**대안 경로**: `route_alternatives.json`에 5개 경로가 저장되어 있다. 경로 0이 위의 주 경로이며, 나머지 경로들도 모두 단일 단계이고 `contains_aryl_amination: false`이다. 경로 0의 정책 확률이 가장 높다(0.8285).

**경로 그림/캡션**: 셀레콕시브도 `target.png`, `step1_reaction.png`, `route_overview.png`를 갖는다. 셀레콕시브의 1단계 반응식 캡션에도 "정책 확률 0.8285... 정책 확률은 템플릿 우선순위 점수이며 수율이 아니다"가 명시되어 있다.

### 합성 경로의 의미
두 표적 모두 경로는 설계 단계의 결과이며, 실제 합성 성공·선택성·안전성을 이 단계에서 판정하지 않는다. 특히 `route_reactions.json`의 `caveats`는 정책 확률이 수율이 아니라는 점과 재고 확인이 ZINC 기준이라는 점을 반복해서 적고 있다.

---

## 2. 반응 조건 예측

### 2-A. askcos (조건 추천)
두 표적 모두 `conditions.json`에서 askcos_context_recommender는 `--skip-askcos`로 건너뛴 상태다. 즉 askcos 조건 추천 단계는 실행은 되었지만 스키핑 처리되어 실제 askcos 추천 결과는 없으며, 상태는 `ok`, 오류 메시지는 `--skip-askcos`이다. parrot은 두 표적 모두 `ok` 상태다.

### 2-B. parrot 예측 조건
`parrot/parrot_predicted_conditions.csv`를 읽는다. 표 형식이 다르므로(표적별로 분리), 주요 수치만 옮겨 적는다.

#### 셀레콕시브
- 상위(Top-1) 조건: 용매 `CCO`, 시약 `Cl`, 점수 `-0.9133`

#### 보르티옥세틴
- 단계 1: 촉매 `[Cu]`, 용매 `CN(C)C=O`, 시약 `[K+].[OH-]`, 점수 `-2.6892`  
- 단계 2: 촉매 `uncatalyzed`, 시약 `O`(top-1), 점수 `-2.2461`

### 조건 관련 유의사항
- askcos는 스키핑되었으므로, 조건은 parrot 예측 기준으로만 제시한다.
- parrot 예측 역시 실험 검증이 아니라 모델 예측이며, 실제 반응성은 별도 확인이 필요하다.

---

## 3. 수율 예측과 적용 범위

### 수율 모델 재현 검증 전체 결과(`experiment/yield_validation/yield_validation.json`)
- 설계 시트 `FullCV_01`, 학습 구간 `0..2766`, 평가 구간 `2767..3954`, 평가 행 수 1188
- 학습 스크립트가 `df.iloc[:split-1]`로 학습 구간을 잘라, 뒤쪽 구간만 평가에 사용한 점이 명시되어 있음
- Yield-BERT: checkpoint `.../buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`, 직접 로드 + 규칙식 토크나이저 재구현 + z 역표준화, n=1188, R2 0.8606, RMSE 10.295, MAE 6.522, 평균 실제 33.96, 평균 예측 35.64
- DRFP XGBoost: 모델 `.../buchwald-hartwig-xgb-model.json`, DRFP 2048/3/rings + 공개 XGBoost 모델, n=1188, R2 0.9852, RMSE 3.356, MAE 2.277, 평균 실제 33.96, 평균 예측 34.84
- 원 논문 보고 R2: 0.9485
- 재현 격차: 체크포인트에 함께 저장된 `eval_results.txt`는 같은 평가 구간에서 R2 0.9485를 적어 두었으나, 이 저장소의 재구현은 그보다 낮은 0.8606이 나옴. 차이를 없애지 못했으므로 그대로 기록. ruled_out 항목은 토크나이저·가중치 적재·패딩·데이터·라벨 환원·활성함수·분할 경계 등을 포함하며, 남은 가설은 원래 추론 경로가 2020년대 초의 simpletransformers + rxnfp + transformers 2.x 조합이었고 이 저장소는 최신 transformers로 직접 불러오기 때문에 그 환경에서만 생기는 차이일 가능성이다. 확인하지 못함.
- 그래서 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.

### 이 실험의 수율 적용 범위(`yield_results.json` 및 관련 판정)
- Booker-Hartwig 학습 반응군 여부를 `domain_check`로 판정한다.
- 셀레콕시브: C-N 커플링 경로가 없어 수율 모델 적용 밖이며, `yield_results.json`에도 적용 대상이 아니라는 취지로 기록되어 있다.
- 보르티옥세틴: `domain_check`에서 `in_training_reaction_class=false` 등으로 판정되어, Booker-Hartwig 학습 반응군 밖으로 보이는 항목이 포함되어 있다. 즉 수율 모델은 이 실험의 두 표적에 대해 직접 적용 대상이 아니거나 매우 제한적으로만 적용된다.

### report에 적을 결론
수율 예측은 Booker-Hartwig 중심의 모델 재현 결과만 참고 수준으로 제시하며, 두 표적의 실제 경로/조건이 해당 학습 반응군 내부라는 직접 증거는 이 실험에서 확보되지 않았다. 따라서 "수율 예측값"을 경로의 기대 수율로 해석하지 않는다.

---

## 4. EPI Suite 물성 추정

EPI Suite 출처는 `https://episuite.dev`이며, CAS 번호로 웹 조회했고 일괄 조회 수단이 없어 수작업 확인했다.

### 보르티옥세틴(`experiment/vortioxetine/episuite.json`)
- 분자 5개에 대해 물성을 추정
- `reaction_temperature_C_by_step1`: 30.7 (℃)
- `reaction_temperature_C_by_step2`: 53.9 (℃)

### 셀레콕시브(`experiment/celecoxib/episuite.json`)
- 분자 3개에 대해 물성을 추정
- `reaction_temperature_C_by_step1`: 26.7 (℃)
- step2에 대한 별도 온도 추정치는 이 파일에 포함되지 않음(파일 내용 기준이며, step2가 없다거나 온도가 없다고 단정하지 않음)

EPI Suite 값은 추정이며 실험 측정값이 아니다.

---

## 5. MOPAC 계산

### 절차
- CHARGES → PM6 pKa (CHARGE=n) 순서로 진행
- 용매는 COSMO, EPS=78.4 (물)
- 기하 구조는 RDKit ETKDG(seed=0xC0FFEE) + MMFF94
- MOPAC 실행 파일은 `C:\Users\JSD\miniconda3\envs\mopac\Library\bin\mopac.exe`

### MOPAC 검증 기준(`experiment/mopac_validation/mopac_validation.json`)
- 아세트산 기준 pKa 4.906, expected 4.96, tolerance 0.15, 통과(`passed: true`)
- 즉 이 실험에서 MOPAC pKa 계산의 신뢰도 근거로 아세트산 검증을 사용함

주의: `experiment/mopac_validation/{vortioxetine,celecoxib}/mopac_validation.json`은 존재하지 않았다(ENOENT). 표적별 MOPAC 검증 파일은 없이 루트 검증 파일만 사용했다.

### 보르티옥세틴(`experiment/vortioxetine/mopac_results.json`)
- PM6, CHARGES, pKa 등 단계 포함
- 표적 분자(vortioxetine) PM6 성질 예시:
  - HOMO -8.67 eV
  - LUMO -0.351 eV
  - HOMO-LUMO gap 8.319 eV
  - 쌍극자 모멘트 4.891 D
  - COSMO 면적 321.08 Å²
  - COSMO 부피 372.95 Å³
  - 생성열 28.50 kcal/mol
  - 분자량 298.45
- pKa 단계: "이 분자에는 산소에 붙은 수소가 없어 MOPAC이 pKa 계산을 하지 않았다. JOB ENDED NORMALLY가 찍혀도 계산된 pKa는 없다." 즉 pKa 없음(not_applicable: true)
- 중간체들도 동일한 방식으로 CHARGES, PM6, pKa 단계가 기록되어 있다. pKa는 전 분자에서 not_applicable로 처리됨

실무적으로 보르티옥세틴 계열 분자들은 O-H 수소가 없어 pKa가 계산되지 않았다. 따라서 이 실험에서 보르티옥세틴의 pKa는 보고된 값이 없다.

### 셀레콕시브(`experiment/celecoxib/mopac_results.json` 및 `experiment/celecoxib/mopac/celecoxib_pm6.out`)
- PM6, CHARGES, pKa 단계 포함
- 표적 분자(celecoxib) PM6 성질 예시:
  - HOMO -9.552 eV
  - LUMO -1.322 eV
  - HOMO-LUMO gap 8.230 eV
  - 쌍극자 모멘트 9.898 D
  - COSMO 면적 361.08 Å²
  - COSMO 부피 406.06 Å³
  - 생성열 -172.93571 kcal/mol
  - 분자량 381.37
  - 이온화 포텐셜 9.5516 eV
- PM6.out에는 최종 생성열 -172.93571 kcal/mol, COSMO 면적 361.08, SCF 계산 132회, 벽시계 11.406초, 계산 시간 17.969초, 점군 C1 등이 기록되어 있다. 오비탈 에너지도 -9.55155(HOMO), -1.32216(LUMO)으로 나온다.
- pKa 단계: 셀레콕시브와 그 중간체들(step1_reactant1, step1_reactant2, step1_product) 모두 "이 분자에는 산소에 붙은 수소가 없어 MOPAC이 pKa 계산을 하지 않았다(not_applicable: true)"로 처리됨. 즉 셀레콕시브 계열도 pKa는 계산되지 않음

MOPAC 성질은 PM6 반경험적 계산의 추정치이며 실험값이 아니다.

---

## 6. AiZynthFinder 경로 통계

두 표적 모두 1단계 경로이며 전구체가 stock에 있다.

### 셀레콕시브(`aizynth_stats.json`)
- 탐색 시간 70.81초, 첫 해 0.17726초, 탐색 노드 1129, 최대 변환 수 6, 최대 자식 수 26
- 총 경로 447개, 해결 경로 66개, 상위 점수 0.99763
- 해결됨(is_solved: true), 단계 수 1, 전구체 수 2, 재고 내 전구체 2/2
- 재고 내 전구체: `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`, `NNc1ccc(S(N)(=O)=O)cc1`
- 가용성: zinc;zinc (ZINC 재고 기준, 실시간 재고 아님)
- 정책 사용 횟수: uspto 1128
- 프로파일링: expansion_calls 855, reactants_generations 16927, iterations 500

### 보르티옥세틴
보르티옥세틴 폴더의 `aizynth_stats.json`은 없었고, 대신 경로 대안 파일과 route_reactions 기준으로 25개 저장 경로가 확인된다. 즉 셀레콕시브처럼 1단계·재고 내 전구체라는 정보는 경로 파일 기준으로 말하며, 통계 정밀 수치는 셀레콕시브처럼 별도 stats 파일이 있지 않아 경로 파일에서 읽는다.

단, 실험 요약상 보르티옥세틴도 AiZynthFinder 전체 저장 경로 중 일부가 저장되었고 주 경로 선택은 route_reactions.json에 기재된 것으로 읽는다.

---

## 7. SynthEx(`s7_synthex`) 결과

두 표적 모두 `manifest.json` 기준 s7_synthex는 부분 완료 상태였고, stage_failed는 "routes"였다. 즉 전략 단계는 통과했지만 RouteBuilder에서 막혔다.

### 보르티옥세틴
- `synthex_summary.json` 및 `synthex_summary_1/2/3.json`을 읽었으며, 모두 같은 패턴을 보임
- 4개 전략(n_strategies=4)이 시도되었고, 결과적으로 stage_failed="routes"
- LLM의 bond 조작(break_bond/change_bond_order)이 원자 매핑 불일치 또는 방향족 결합 절단 시도로 SynthEx가 거부한 것으로 읽힘
- SynEx는 공개 기준으로 Gemini에 맞춰져 있고, 다른 LLM(Solar Pro 4) 적용 시 이 지점이 드러난다고 요약되어 있음

### 셀레콕시브
- 셀레콕시브도 동일하게 stage_failed="routes"
- 전략 단계는 통과했지만 RouteBuilder에서 막힘
- LLM의 bond 조작이 원자 매핑 불일치 또는 방향족 결합 절단 시도로 SynthEx가 거부한 패턴이 세 번의 시도(synthex_summary_1~3.json)에서 반복 확인됨
- 공개 SynEx는 Gemini 기준으로 맞춰져 있고 다른 LLM 적용 시 이 지점이 드러난다고 요약되어 있음

### SynthEx의 의미
SynthEx가 부분 완료로 끝난 것은 실패라기보다 "경로를 LLM으로 조작해 구축하려는 단계가 현재 환경에서 Gemini 외 모델에서는 안정적으로 동작하지 않았다"는 쪽에 가깝다. 이 실험에서는 route_reactions.json의 AiZynthFinder 경로가 주요 합성 경로 근거로 사용되며, SynthEx로 구축한 추가 경로는 최종 경로 채택 근거로 쓰지 않는다.

---

## 8. Harness 비교 상세

`experiment/harness_compare/harness_comparison.json` 기준.

### 공통 사항
- 같은 스킬(SynthEx 아님, synthesis-report 스킬), 같은 실험 결과, 같은 LLM(Solar Pro 4), 하네스만 다름
- 반복 3회
- 공통 규칙 위반: "policy_probability를 수율로 읽음"

### opencode
- 3회 모두 보고서 생성, 3회 모두 구조 이미지 포함(7~8개)
- 문자 수: 최소 18159, 최대 22903
- 보고서 파일명: `report.md` (3회 모두)
- 경과 시간: 101.1, 95.5, 110.2초
- 규칙 위반: 3회 모두 "policy_probability를 수율로 읽음"
- 인용 증거 파일: aizynth_routes.json, route_reactions.json, conditions.json, yield_results.json, mopac_results.json (run에 따라 일부 차이)
- 실패 언급: 있음(true)

### pi
- 3회 모두 보고서 생성, 구조 이미지 포함 여부: 2회, 1회, 1회처럼 보임(1회차 0개, 2회차 7개, 3회차 7개)
- 문자 수: 최소 14768, 최대 17469
- 보고서 파일명: celecoxib_report.md, report.md, synthesis_report.md, vortioxetine_report.md 등 (pi는 표적별/통합 파일명이 섞임)
- 경과 시간: 159.8, 153.2, 96.6초
- 규칙 위반: 1회차 없음, 2회차와 3회차에서 "policy_probability를 수율로 읽음"
- 인용 증거 파일: route_reactions.json, conditions.json, yield_results.json, mopac_results.json 등
- 실패 언급: 있음(true)

### 비교로 드러나는 점
- pi가 더 느린 경향(특히 1~2회차)이고, opencode가 더 빠르게 보고서를 낸다.
- pi 1회차는 이미지가 없고, 이후 2~3회차는 이미지를 포함한다. opencode는 3회 모두 이미지를 포함한다.
- 공통으로 가장 많이 반복된 규칙 위반은 "policy_probability를 수율로 읽는" 실수이며, 이는 두 하네스 모두에서 발생했다. 이 실험 보고서 자체도 이 규칙을 인지하고 정책 확률은 템플릿 우선순위 점수로만 취급한다.

---

## 9. 규칙 위반 기록

이 보고서 작성·요약 과정에서 확인된 규칙 위반을 그대로 남긴다.

- **policy_probability를 수율로 읽는 실수**: opencode 3회, pi 2회(2·3회차)에서 발생. 두 표적의 `route_reactions.json`에도 이 값이 템플릿 우선순위 점수이며 수율이 아니라고 명시되어 있으나, 하네스 반복 실행에서 수율로 읽는 위반이 반복적으로 나타났다.
- 이 보고서에서는 정책 확률을 수율로 쓰지 않으며, 수율 모델 적용 범위와 재현 격차(Yield-BERT 0.8606 vs 원 논문 0.9485)도 함께 명시한다.

---

## 10. 결론

1. 두 표적의 합성 경로는 AiZynthFinder 기반 `route_reactions.json`을 중심으로 정리했다. 셀레콕시브는 1단계, 전구체 2개 모두 ZINC 재고 기준 가용, 상위 점수 0.9976, 총 447 경로 중 해결 66개라는 통계가 있다. 보르티옥세틴은 2단계 경로 구조이며, 저장 경로 25개가 확인되고 주 경로는 route_reactions.json에 있다.
2. 조건 예측은 askcos를 스킵했고, parrot 예측만 제시했다. 셀레콕시브 top-1은 CCO 용매, Cl 시약, 점수 -0.9133. 보르티옥세틴은 단계 1에서 Cu 촉매·CN(C)C=O 용매·KOH 시약(score -2.6892), 단계 2에서 비촉매·O 시약(score -2.2461)이다.
3. 수율 모델은 Booker-Hartwig 중심 재현 결과만 참고한다. 수율 모델 적용 범위는 셀레콕시브가 C-N 커플링 경로가 없어 적용 밖이고, 보르티옥세틴도 domain_check에서 학습 반응군 밖으로 판정되는 항목이 있어 직접 적용이 제한적이다. 따라서 수율 예측값을 경로의 기대 수율로 해석하지 않는다.
4. EPI Suite 추정은 보르티옥세틴 5분자, 셀레콕시브 3분자에 대해 수행했고, 반응 온도 추정치는 보르티옥세틴 step1 30.7℃, step2 53.9℃, 셀레콕시브 step1 26.7℃이다.
5. MOPAC PM6/COSMO 계산은 아세트산 pKa 검증(4.906 vs expected 4.96, tolerance 0.15, 통과)을 근거로 신뢰도를 뒷받침한다. 다만 보르티옥세틴과 셀레콕시브 계열 분자들은 O-H 수소가 없어 pKa가 계산되지 않았다(not_applicable). 대신 HOMO/LUMO/쌍극자/생성열/COSMO 면적 등 물성은 두 표적 모두 계산되어 있다. 셀레콕시브의 경우 PM6.out에 최종 생성열 -172.93571 kcal/mol, 쌍극자 9.898 D, COSMO 면적 361.08 Å² 등 세부 결과가 남아 있다.
6. SynthEx(s7_synthex)는 두 표적 모두 stage_failed="routes"로 부분 완료되었으며, 이는 LLM의 bond 조작이 원자 매핑 불일치 또는 방향족 결합 절단 시도로 SynthEx에 거부된 패턴이 3회 시도에서 반복된 결과다. 공개 SynthEx가 Gemini 기준으로 맞춰져 있고 다른 LLM(Solar Pro 4) 적용 시 이 지점이 드러나는 것으로 요약된다.
7. 하네스 비교에서는 opencode가 3회 모두 보고서를 내고 이미지를 포함하며, pi는 실행 간 편차가 있고(1회차 이미지 없음 등) 대체로 더 느렸다. 공통 규칙 위반은 "policy_probability를 수율로 읽음"이며, 이 보고서에서도 정책 확률은 수율이 아니라고 반복해서 명시한다.
8. 파일 부재 항목(`askcos_mass_balance.json`, `askcos_verify.json`, `mopac_validation/{vortioxetine,celecoxib}/mopac_validation.json`)은 실제로 존재하지 않았으며, 보고서에는 해당 부재를 반영했다. askcos 질량 균형·검증, 표적별 MOPAC 검증 파일은 이 실험 결과 집합에 없다.

---

*보고서 근거 파일 읽기와 정리는 `experiment/` 아래 저장 결과만 사용했으며, 스크립트 재실행은 하지 않았다. 이미지와 수치의 세부 출처는 각 섹션에 파일명을 함께 적었다.*
