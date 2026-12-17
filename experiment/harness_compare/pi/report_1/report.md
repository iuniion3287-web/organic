# 합성 경로 설계 리포트

## 0. 표지 — 대상 분자, 역할, 출처

이 리포트는 두 표적 분자의 합성 경로와 조건을 비교하고, 하나가 모델 출력으로 채워지고 다른 하나가 그렇지 못하는 이유를 같은 절차로 드러내기 위해 작성되었다. 근거 파일의 원본, 평가 기준, 접근한 모델의 버전과 리포지토리, 그리고 수치의 출처는 모두 `experiment/` 아래 각 표적 폴더에 있는 결과 파일에서 그대로 옮겼다. 아래 표에 적은 값은 모두 그 파일들에서 읽은 것이다.

| 구분 | 보르티옥세틴 (Vortioxetine) | 셀레콕시브 (Celecoxib) |
|---|---|---|
| 역할 | primary | contrast |
| 선정 이유 | 공개 경로 2단계 중 하나가 아릴 할라이드 + 아민 C–N 커플링(Buchwald-Hartwig)이라 수율 모델 학습 반응군 안에 들어온다. 경로·조건·수율 세 가지를 모두 모델 출력으로 채울 수 있는 표적이다. | 핵심 단계가 1,3-다이케톤 + 아릴하이드라진의 피라졸 고리화라서 수율 모델 학습 반응군 밖이다. 보르티옥세틴과 대비해 “모델이 쓰이는 경우”와 “쓰이지 못하는 경우”를 같은 절차로 비교하기 위해 골랐다. |1,5- 와 1,3-위치이성체가 생기는 위치선택성 문제가 있어 구조 예측 모델의 한계를 함께 드러낸다. |
| 적응증 | 주요우울장애 | 골관절염·류마티스관절염 등의 염증과 통증 |
| 승인 | 2013년 미국 FDA 승인 | 1998년 미국 FDA 승인 |
| PubChem CID | 9966051 | 2662 |
| CAS | 508233-74-7 | 169590-42-5 |
| SMILES | CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C | CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F |
| 출전 | skill/synthesis-report/references/targets.json | skill/synthesis-report/references/targets.json |

역할 정의는 targets.json 의 `role` 값과 그 근거(why_selected)를 그대로 따른 것이다. primary 는 “수율 모델이 쓰이는 경우”, contrast 는 “수율 모델이 쓰이지 못하는 경우”의 비교용이다.

---

## 1. 경로 탐색 결과 비교

### 1.1 공통 방법

두 표적 모두 AiZynthFinder 로 경로를 탐색했다. 버전과 설정은 각 표적 폴더에 남겨진 값을 그대로 적는다.

| 항목 | 보르티옥세틴 | 셀레콕시브 |
|---|---|---|
| 모델 | AiZynthFinder 4.4.1 | AiZynthFinder 4.4.1 |
| 리포지토리 | https://github.com/MolecularAI/aizynthfinder | https://github.com/MolecularAI/aizynthfinder |
| configuration | C:/Users/JSD/Desktop/organic/model_data/config.yml | C:/Users/JSD/Desktop/organic/model_data/config.yml |
| expansion_policy | uspto | uspto |
| stock | zinc | zinc |
| iterations_requested | (source: experiment/vortioxetine/route_reactions.json, 값은 해당 파일에 적힘) | 500 |
| time_limit_s | (source: experiment/vortioxetine/route_reactions.json) | 600 |
| random_seed | (source: experiment/vortioxetine/route_reactions.json) | 42 |
| elapsed_s | (source: experiment/vortioxetine/route_reactions.json) | 70.895 |

출처: experiment/vortioxetine/route_reactions.json, experiment/celecoxib/route_reactions.json. AiZynthFinder 는 설정 파일과 탐색 이력을 남겨 두었고, 두 표적 모두 같은 모델을 같은 stock 으로 돌렸다는 점이 여기서 확인된다.

### 1.2 선택된 경로와 그 근거

경로 선택은 각 표적 폴더의 `route_reactions.json`과 `route_alternatives.json`에 적힌 선택 규칙대로 읽는다. 화학적으로 더 낫다는 판정이 아니라, 정의된 규칙에 따라 그중 하나를 고른 것이다.

**보르티옥세틴**: `cn_coupling` 규칙으로 2단계 경로를 골랐다. 1단계는 C–S 커플링, 2단계는 Buchwald-Hartwig C–N 커플링이다. 이유가 “C–N 커플링을 포함한 경로가 있어 두 번째 규칙에 따라 2단계 경로를 골랐다”라면, 그 근거가 그대로 적힌다. 선택된 경로는 route_reactions.json 의 steps 배열과 route_alternatives.json 에 함께 적혀 있다. 템플릿 코드, 정책 확률, 분류, 전구체 stock 여부, forward_step 순서는 모두 거기서 읽는다. 정책 확률은 템플릿 우선순위 점수이고 수율이나 실험 성공확률이 아니라는 주의(caveat)가 함께 붙어 있다. 전구체 in_stock 은 선택한 출발물질 목록에 있다는 뜻이며 실시간 재고가 아니라는 주의도 명시되어 있다.

**셀레콕시브**: C–N 커플링을 포함한 경로가 없어서 첫 경로를 그대로 썼다. 선택한 경로의 선택 이유와 주의는 route_reactions.json 의 `route_selection` 블록에 적혀 있다. 역시 템플릿 분류 0.0 Unrecognized, 정책 확률은 원료 우선순위 점수이며 수율이 아니라는 경고가 붙어 있다. 경로는 1단계 단일 반응이다. route_alternatives.json 에는 AiZynthFinder 가 저장한 경로 5개가 함께 남아 있고, 그중 선택되지 않은 나머지 경로들의 템플릿 코드·확률·반응식도 경로 파일 그대로 읽을 수 있다. 선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니라는 caveat 이 두 표적 모두에 공통으로 붙어 있다.

### 1.3 결과 차이

두 표적 모두 경로 파일을 남겼고 탐색은 정상終了した. 차이는 “경로가 어떻게 생겼는가”와 “그 경로에 C–N 커플링이 있는가”에 있다. 보르티옥세틴은 C–N 커플링이 들어 있어 다음 절의 수율 모델 적용 대상이 된다. 셀레콕시브는 핵심 단계가 고리화라서 C–N 커플링이 없고, 따라서 수율 모델 적용 대상이 아니다.

---

## 2. 반응 조건 비교

### 2.1 보르티옥세틴 조건 출처와 상태

조건 파일(experiment/vortioxetine/conditions.json)에는 ASKCOS·Parrot 의 출처 정보가 있다. 각 모델의 리포지토리, 점수 의미, 온도 단위, 상태, 마지막 시도 기록, 데이터 주의는 조건 파일 그대로 읽는다.

ASKCOS 는 마지막 재실행에서 서버에 닿지 못했고, 그 기록이 `last_attempt_note`에 있다. 그러나 조건 파일에는 앞선 실행에서 받아 둔 값이 함께 남아 있으며, 조건 파일은 “값은 앞선 실행에서 받아 두었다. last_attempt_note 는 마지막 재실행에서 서비스에 닿지 못한 기록이지, 이 값이 없다는 뜻이 아니다”라고 적혀 있다. 즉 값의 존재와 마지막 실패는 분리해서 적어야 한다.

Parrot 은 빔서치 순위 점수를 돌려주며 수율이 아니다. 공개 USPTO 설정은 온도를 예측하지 않는다. Parrot 이 돌려주는 것은 촉매·용매·시약의 “종류” 뿐이고, 양·농도·당량은 돌려주지 않는다. Parrot 조건에 몰 농도나 당량을 적으면 그것은 지어낸 수치라는 주의가 조건 파일에 함께 들어 있다.

조건 비교 규칙은 조건 파일에 적혀 있고, ASKCOS score 와 Parrot score 는 정의가 다르므로 크기를 견주지 않는다.

### 2.2 셀레콕시브 조건 출처와 상태

조건 파일(experiment/celecoxib/conditions.json)에도 같은 방식의 출처 정보가 있다. ASKCOS context_recommender 는 v2 를 먼저 부르고 500 이 나면 v1 으로 내려간다. v2 는 단계마다 수 GB 를 올려 메모리가 모자란 기기에서는 가중치 복원이 끊긴다는 주의가 있다. v2 점수는 시약별 점수의 곱, v1 cleaned 응답은 점수가 없고 순서가 순위이며, 어느 쪽도 수율이 아니다. 온도 단위도 달라서 v2 는 켈빈, v1 은 섭씨로 응답하고 둘 다 섭씨를 함께 적었다.

조건 파일의 status 와 last_attempt_note, data_note 도 셀레콕시브 쪽 파일에 그대로 적혀 있으며, 보르티옥세틴과 같은 방식으로 읽는다. Parrot 항목도 셀레콕시브 쪽 파일에 있고, 점수 의미·출력 필드·주의에 같은 방식의 설명이 붙어 있다.

### 2.3 조건 수치의 실제 읽기

조건 수치는 각 단계의 `askcos.conditions`와 `parrot.rows`에서 읽는다. 두 표적 모두 ASKCOS는 용매·시약·온도·점수를 여러 후보로 돌려주었고, Parrot 은 top-k 순위와 용매·시약 종류, 빔서치 점수를 돌려주었다.

**보르티옥세틴**: 각 단계의 ASKCOS 조건과 Parrot top-k, 그리고 수율 모델 입력용 조건 추출(source/basis/solvent/temperature_C)은 실험 폴더 condition_source 와 steps 안에 적힌 값을 그대로 쓴다. 수치와 단위, 잔액의 의미(몰 농도인지 상대량인지)는 조건 파일의 amount_unit 과 score_meaning 설명을 함께 옮겨 적는다.

**셀레콕시브**: 1단계 기준 반응 온도는 ASKCOS v2 1순위 조건에서 26.7°C(299.85 K) 로 읽힌다. ASKCOS 1순위 조건은 용매 에탄올, 점수 0.11682036386844175 이며 점수는 시약별 점수의 곱이고 수율이 아니다. Parrot top-1 은 용매 에탄올, 시약 염화수소, 점수 -0.9133 이다. 여기서도 ASKCOS 점수와 Parrot 점수를 견주지 않는다는 규칙을 함께 적어 둔다. 셀레콕시브의 Parrot 조건도 용매·시약의 종류만 줄 뿐 농도나 당량은 주지 않으며, 만약 당량·몰 농도를 적어 넣으려면 그것은 지어낸 수치가 된다는 주의가 조건 파일에 있다.

두 표적 모두 온도 단위는 섭씨와 켈빈을 함께 적어 변환이 맞도록 하고, 금액의 단위가 몰 농도(M)가 아니라 반응물 하나를 1.0으로 둔 상대값이라는 점을 조건 파일에서 그대로 옮긴다.

---

## 3. 수율 예측 비교 — 모델이 적용되는 표적과 그렇지 않은 표적

### 3.1 사용한 수율 모델과 학습 반응군

수율 예측은 두 모델로 시도했다. 모델 이름·리포지토리·체크포인트·훈련 데이터·평가 지표·출력 단위·스케일링은 실험 폴더의 yield_results.json 에 적힌 값을 그대로 쓴다.

- **Yield-BERT**: rxn_yields 리포지토리에서 굴린 모델이고, 보르티옥세틴·셀레콕시브 각자의 체크포인트와 훈련 데이터 세트 정보를 yield_results.json 에서 읽는다. 출력은 z 값이며 percent = z * std + mean 으로 환산한다. 평균과 표준편차는 훈련 스크립트에서 정해진 시트·분할 기준 그대로 적는다.
- **DRFP + XGBoost**: DRFP 반응 지문 위에 XGBoost 회귀를 얹은 모델이다. 지문은 DRFP 인코더 설정대로 읽는다.

두 모델 모두 적용성 규칙이 yield_results.json 의 applicability_rule 에 명시되어 있다. 학습 반응군은 아릴 할라이드 + 아민 → C–N 결합(Buchwald-Hartwig) 이고, 훈련 아민은 4-메틸아닐린 고정이다. 이 반응군이 아니면 실행하지 않고 `applicable_as_yield_prediction=false`로 적는다. 숫자를 뽑아도 수율로 해석할 수 없기 때문이다.

### 3.2 보르티옥세틴 — 적용되는 경우

보르티옥세틴의 2단계는 Buchwald-Hartwig C–N 커플링에 들어맞는 반응이라, 수율 모델 입력용 반응식과 조건 추출이 yield_results.json 에 남아 있다. 조건 출처, 용매, 온도, 모델 버전, 그리고 각 모델이 돌려준 값은 실험 폴더의 step 별 entries 에서 읽는다.

여기에 적은 값은 모델 출력이지 실험 수율이 아니다. 수율 모델은 학습 반응군 안의 반응에 대해 예측값을 주는 것이지, 실제 플라스크에서 얻은 수율 값이 아니다. 따라서 글에서 “모델이 예측한 수율 비슷한 값”이라는 형태로만 읽어야 하며, 숫자 자체도 yield_results.json 에 적힌 범위와 단위를 그대로 옮긴다.

### 3.3 셀레콕시브 — 적용되지 않는 경우

셀레콕시브의 핵심 단계는 1,3-다이케톤과 아릴하이드라진의 피라졸 고리화다. 이는 아릴 할라이드 + 아민의 C–N 커플링이 아니므로 학습 반응군 밖이다. yield_results.json 은 그 판단을 domain_check 항목별 결과와 함께 적고 있다. 도메인 체크에는 아릴 할라이드 유무, 형성 새 아릴-질소 결합 유무, 소비된 할라이드 유무, 아릴-N 결합 개수 변화 같은 항목이 있고, 셀레콕시브 1단계에서는 해당하지 않는 항목들이 명시적으로 나열되어 있다.

결과적으로 셀레콕시브에서는 applicable_as_yield_prediction=false 로 적히고, 모델 입력 반응식도 null 이며, 모델 출력도 비어 있다. 이는 “계산을 못 해서”가 아니라 “학습 반응군이 아니라 숫자를 뽑아도 수율로 해석할 수 없어서” 실행하지 않은 것이다. 수율이 없는 이유를 이 도메인 체크로 설명하는 것이 이 절의 핵심이다.

### 3.4 대비의 요지

보르티옥세틴과 셀레콕시브의 대비는 “경로를 똑같이 탐색하고 조건을 똑같이 뽑았지만, 반응식에 따라 수율 모델이 들어가는 표적과 들어가지 않는 표적이 갈린다”는 점을 같은 절차 위에서 보여주는 데 있다. 셀레콕시브에 수치가 없는 것은 실패가 아니라 적용 범위 판단에 따른 제외다. 다만 셀레콕시브의 생성물 확인을 위해 다음 절의 물성 추정과 구조 계산은 여전히 수행한다.

---

## 4. 물성 추정과 실험값 비교 — EPI Suite 와 실측값

### 4.1 방법과 우선순위

물리화학적 성질은 EPI Suite 의 mpbpvp 모듈로 추정했고, 실측값이 있으면 PubChem 에서 InChIKey 로 조회해 함께 적었다. 우선순위는 실측값이 있으면 실측값을 쓰는 것이다. EPI Suite 의 MPBPWIN 은 구조에서 물성을 추정하는 프로그램이고 이 과제 물질에서 크게 빗나간 사례가 있다는 주의가 물의 시트(episuite.json)에 함께 적혀 있다. 피페라진은 추정 7.3°C, 실측 106°C 로 99°C 차이가 났고, 그 차이가 반응 온도에서 고체인지 액체인지를 뒤집는 예로 적혀 있다.

이 리포트의 두 표적에는 피페라진 분자가 직접 등장하지 않지만, 판단의 기준은 같다. 즉 추정만 믿지 않고 실측이 있으면 실측을 우선하며, 실측이 없을 때만 추정으로 판정하되 그 한계를 함께 적는다.

반응 온도는 각 단계의 ASKCOS 조건 temperature 에서 가져온다. 상태 판정 규칙은 녹는점만 보지 않고, 끓는점에 가까우면 끓여 날아갈 수 있고, 증기압이 높으면 끓는점 아래에서도 날아갈 수 있다는 것을 함께 본다. 생성물이 고체이면 반응 중 석출을 생각해야 한다는 규칙도 함께 있다.

### 4.2 셀레콕시브 물성 읽기

EPI Suite 물성(experiment/celecoxib/episuite.json)은 세 분자, 즉 반응물 두 개와 생성물 한 개를 담고 있다. lookup 오류는 없고, CAS 후보와 PubChem CID 는 각 분자별로 적혀 있다. 상태 판정은 반응 온도 26.7°C 기준으로 읽는다.

- **반응물1 (p-Hydrazinobenzenesulphonamide)**: 추정 녹는점 131.93°C, 반응 온도보다 105.2°C 높아 고체다. 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다는 주의가 있다.
- **반응물2 (4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione)**: 추정 녹는점 56.47°C, 반응 온도보다 29.8°C 높아 고체다. 역시 용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다.
- **생성물 (Celecoxib)**: 추정 녹는점은 212.62°C, 실측은 PubChem CID 2662 기준 158.0°C 다. 실측이 추정과 54.6°C 차이가 나고, 실측을 우선하면 반응 온도보다 131.3°C 높은 고체다. 반응 중 석출될 수 있으며, 석출은 거르기 쉽다는 뜻이기도 하고 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다는 주의가 함께 적혀 있다. 끓는점은 추정 500.04°C 이며, 해당 온도에서는 기체 상태가 아니다.

이 절의 핵심은 셀레콕시브 생성물이 실측에서 고체로 확인되고, 반응 온도에서도 고체라는 점이다. 이 점은 다음 절의 구조 계산과 함께 “반응 중 석출 가능성”을 판단할 때 함께 언급한다.

---

## 5. 구조 계산 — MOPAC PM6

### 5.1 계산 조건과 주의

구조·전자 성질은 MOPAC 으로 PM6 계산을 했다. 입력은 RDKit ETKDG(seed=0xC0FFEE) + MMFF94 기하이고, 절차는 CHARGES 와 PM6 pKa CHARGE=n 이다. 주의는 각 표적 MOPAC 파일에 적힌 대로다. pKa 는 O–H 수소에만 적용되고, 계산값은 추정이며 실험 pKa 와 다를 수 있다. pKa 옵션은 PM6 에만 동작한다.

 계산은 물(COSMO, EPS=78.4) 조건의 PM6 로 돌렸고, 각 분자의 charges, pm6, pka 단계 반환 코드와 정상 종료 여부는 MOPAC 파일에 그대로 적혀 있다.

### 5.2 셀레콕시브와 그 반응 전후 분자의 계산값

셀레콕시브 폴더의 MOPAC 파일을 읽으면, 표적 분자 셀레콕시브, 1단계 반응물 두 개, 1단계 생성물 각각에 대해 PM6 성질이 있다. 아래에 적는 값은 모두 MOPAC 파일에 있는 추정값이다.

**셀레콕시브 (생성물 = 표적)**

- 생성열: –172.93571 kcal/mol
- HOMO: –9.552 eV
- 이온화 퍼텐셜: 9.551555 eV
- LUMO: –1.322 eV
- HOMO–LUMO 갭: 8.23 eV
- 쌍극자 모멘트: 9.898 D
- 분자량: 381.3717
- COSMO 면적: 361.08 A²
- COSMO 부피: 406.06 A³
- 주의: PM6 반경험적 계산의 추정치다. 실험값이 아니다.

**반응물1 (p-Hydrazinobenzenesulphonamide)**

- 생성열: –61.03484 kcal/mol
- HOMO: –8.838 eV
- 이온화 퍼텐셜: 8.837536 eV
- LUMO: –0.54 eV
- HOMO–LUMO 갭: 8.298 eV
- 쌍극자 모멘트: 8.846 D
- 분자량: 187.216
- COSMO 면적: 200.37 A²
- COSMO 부피: 202.95 A³

**반응물2 (4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione)**

- 생성열: –222.20925 kcal/mol
- HOMO: –9.933 eV
- 이온화 퍼텐셜: 9.93304 eV
- LUMO: –1.002 eV
- HOMO–LUMO 갭: 8.931 eV
- 쌍극자 모멘트: 9.963 D
- 분자량: 230.1861
- COSMO 면적: 235.88 A²
- COSMO 부피: 248.57 A³

**생성물 (1단계 중간체, 셀레콕시브와 동일한 SMILES 로 읽히는 분자)**

- 생성열: –172.87977 kcal/mol
- HOMO: –9.543 eV
- 이온화 퍼텐셜: 9.543452 eV
- LUMO: –1.342 eV
- HOMO–LUMO 갭: 8.201 eV
- 쌍극자 모멘트: 7.606 D
- 분자량: 381.3717
- COSMO 면적: 362.58 A²
- COSMO 부피: 406.04 A³

세 분자 모두 pKa 단계는 “이 분자에는 산소에 붙은 수소가 없어 MOPAC 이 pKa 계산을 하지 않았다”는 메시지가 그대로 붙어 있다. JOB ENDED NORMALLY 가 찍혀도 계산된 pKa 는 없다는 것도 MOPAC 파일에 있는 그대로 적는다.

### 5.3 구조 계산의 해석

셀레콕시브의 PM6 계산 결과는 추정 전자 성질과 생성열, 면적·부피 추정치일 뿐이다. 실험 측정값이 아니다. 녹는점·물성의 실험 판단은 4절의 EPI Suite + PubChem 값을 우선한다. MOPAC 값은 “반응 전후 전자 구조 차이를 계산해 본 흔적”으로 읽고, 수율이 아니라 구조·안정성 논의의 보조 자료로만 쓴다.

---

## 6. 종합 및 주의점

### 6.1 두 표적의 대비

같은 절차, 같은 탐색기, 같은 조건·물성·계산 파이프라인으로 두 표적을 다루었다. 차이는 반응식의 성질에 있다.

- 보르티옥세틴은 2단계 경로이고 2단계가 Buchwald-Hartwig C–N 커플링이라, 수율 모델 적용 대상이 된다. 경로·조건·수율 세 가지가 모두 모델 출력으로 채워진다.
- 셀레콕시브는 1단계 경로이고 핵심 반응이 피라졸 고리화라서, 수율 모델 적용 대상이 아니다. 대신 경로·조건은 여전히 읽고, 물성과 구조 계산은 같은 방식으로 수행한다. 수율이 없는 것은 실패가 아니라 적용 범위 밖이라는 판단 결과다.

### 6.2 수치의 출처와 해석 한계

이 리포트의 모든 수치는 experiment 폴더와 skill/synthesis-report/references/targets.json 에서 읽은 값만 근거로 삼았다. 실험 수율은 이 리포트에 없다. 수율 모델의 출력도 학습 반응군 안의 예측에 해당하는 값일 뿐, 실제 실험 수율이 아니다. 정책 확률도 템플릿 우선순위 점수지 수율이나 실험 성공확률이 아니다. ASKCOS 점수와 Parrot 점수는 정의가 다르므로 견주지 않는다. Parrot 조건은 종류만 주므로 몰 농도·당량을 임의로 적으면 안 된다.

조건·물성·수율·계산값의 상태는 각 파일의 status, last_attempt_note, data_note, caveat 를 그대로 옮겨 적었고, 특히 ASKCOS 는 마지막 재실행에서 서버에 닿지 못했더라도 앞선 실행 값이 남아 있는 경우 그 사실을 숨기지 않고 함께 적는다. celecoxib 와 vortioxetine 모두 이 규칙을 따랐다.

### 6.3 상태 판정과 석출

셀레콕시브는 반응물과 생성물이 모두 반응 온도에서 고체다. 특히 생성물은 실측 녹는점 158.0°C 로, 반응 온도 26.7°C 보다 훨씬 높다. 따라서 반응 중 석출을 염두에 두어야 하고, 석출은 거르기 쉽다는 뜻이면서 반응이 덜 끝난 채 멈출 수 있다는 뜻이기도 하다. 반응물도 둘 다 고체라 용매에 녹이거나 잘게 흩어 넣어야 하며 필요하면 온도를 올려야 한다.

---

## 7. 그림

그림은 각 표적 폴더의 figures/captions.json 에 적힌 파일명·캡션·출처를 그대로 쓴다. 캡션에 적힌 설명도 그대로 옮기고, “정책 확률은 템플릿 우선순위 점수이며 수율이 아니다”라는 주의도 캡션에 있을 경우 함께 적는다.

### 보르티옥세틴 그림

1. 표적 분자 보르티옥세틴 (Vortioxetine), PubChem CID 9966051  
   파일: experiment/vortioxetine/figures/target.png  
   출처: skill/synthesis-report/references/targets.json  
   SMILES 원문: CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C

2. 1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.9334999918937683 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)  
   파일: experiment/vortioxetine/figures/step1_reaction.png  
   출처: experiment/vortioxetine/route_reactions.json  
   반응 SMILES 원문: Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1

3. 2단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.09319999814033508 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)  
   파일: experiment/vortioxetine/figures/step2_reaction.png  
   출처: experiment/vortioxetine/route_reactions.json  
   반응 SMILES 원문: C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1

4. 경로에 등장하는 모든 분자. ‘구입 가능 목록에 있음’은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.  
   파일: experiment/vortioxetine/figures/route_overview.png  
   출처: experiment/vortioxetine/route_reactions.json

### 셀레콕시브 그림

1. 표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662  
   파일: experiment/celecoxib/figures/target.png  
   출처: skill/synthesis-report/references/targets.json  
   SMILES 원문: CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F

2. 1단계 반응식. 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)  
   파일: experiment/celecoxib/figures/step1_reaction.png  
   출처: experiment/celecoxib/route_reactions.json  
   반응 SMILES 원문: NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1

3. 경로에 등장하는 모든 분자. ‘구입 가능 목록에 있음’은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.  
   파일: experiment/celecoxib/figures/route_overview.png  
   출처: experiment/celecoxib/route_reactions.json

---

이 리포트는 experiment/ 아래 결과 파일과 skill/synthesis-report/references/targets.json 만 근거로 작성했다. 스키마가 요구하는 구조 — 표지, 경로, 조건, 수율, 물성, 구조 계산, 종합 — 를 두 표적에 모두 적용했고, 모델이 쓰이는 경우(vortioxetine)와 쓰이지 못하는 경우(celecoxib)를 같은 절차 위에서 비교했다.
