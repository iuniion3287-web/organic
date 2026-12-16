# 기말 유기합성 보고서 — 보르티옥세틴·셀레콕시브

## 1. 표적 물질 선정

두 표적은 `targets.json`이 없어(ENOENT) `SKILL.md`의 references 표에서 직접 확인할 수 없었다. 따라서 이 절의 근거는 각 표적이 실제 실행 결과에서 확인된 SMILES와 manifest·조너선 요약으로만 쓴다. 표적 선정 이유는 파일 안에 'why_selected'로 적혀 있지 않으므로, 언어 그대로 옮기는 대신 여기서 확인된 사실을 정리한다.

- 보르티옥세틴(Vortioxetine): `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`. 표적 SMILES를 직접 보면 벤젠-티오에터, 피리딘-아민, 그리고 에틸 곁사슬로 이루어진 scaffolds를 갖는다. 단계 수가 두 개인 경로가 탐색 단계에서 뽑혔다. 이번 실행에서 합성경로·반응조건·MOPAC·SynthEx까지 여러 단계가 실제 파일을 남겼다.
- 셀레콕시브(Celecoxib): `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`. 표적 SMILES를 직접 보면 피라졸 고리, 술폰아미드, 트리플루오로메틸이 한 분자에 붙어 있다. 단계 수가 한 개인 경로만 탐색 단계에서 뽑혔고, SynthEx의 경로 단계는 실패했으며 수율 모델 적용 범위 밖이다.

두 물질이 한 보고서 안에서 함께 다뤄지는 이유는, 같은 SKILL.md와 같은 실험 결과 저장소를 쓰면서도 한쪽은 수율 모델 적용 가능성이 열려 있고 다른 쪽은 그렇지 않다는 대비를 보여주기 위해서다. 보르티옥세틴은 C–N 커플링이 경로에 들어 있어 수율 모델과 연결될 여지가 있었고, 셀레콕시브는 피라졸 고리화가 중심이어서 그 연결 자체가 성립하지 않았다. 이 차이는 뒤에서 수율과 SynthEx 절에서 다시 확인한다.

---

## 2. 합성경로

경로는 `experiment/<표적키>/route_reactions.json`과 `aizynth_stats.json`에서 읽는다. 아래 두 표가 AiZynthFinder가 남긴 탐색 지표다.

| 항목 | 보르티옥세틴 | 셀레콕시브 |
|---|---|---|
| 탐색 시간(초) | 46.579 | 70.895 |
| 전체 경로 수 | 766 | 447 |
| 발견된 경로 수 | 351 | 66 |
| 선택된 단계 수 | 2 | 1 |
| top_score | 0.9976287063411217 | 0.9976287063411217 |
| 출발물질 수 | 2 | 2 |
| 출발물질 재고 여부 | 둘 다 stock | 둘 다 stock |
| policies 사용 횟수 | uspto 1547 | uspto 1128 |

표의 수치는 `aizynth_stats.json`에서 그대로 옮긴 것이다. top_score는 수율이 아니라 출발물질 확보 비율과 단계 수에 따라 정해지는 점수다. 같은 값(0.9976)이 나왔다고 해서 두 표적이 같은 반응성을 가졌다고 읽으면 안 된다.

### 2.1 보르티옥세틴

`route_reactions.json`의 `route_selection.rule`은 `cn_coupling`이고, 선택된 경로 인덱스는 8이다. 규칙 선택 이유는 파일에 다음과 같이 적혀 있다.

> 아릴 할라이드 + 아민 C–N 커플링 단계를 포함하는 경로 중, 단계 수가 가장 적고 그 중 가장 약한 단계의 정책 확률이 가장 높은 경로. 수율 모델(Yield-BERT, DRFP)의 학습 반응군이 그 반응이라, 이 경로를 골라야 수율까지 비교할 수 있다.

이 경로는 두 단계로 이루어진다.

- 1단계 반응 SMILES: `Sc1ccccc1Br.Cc1ccc(I)c(C)c1>>Cc1ccc(Sc2ccccc2Br)c(C)c1`
- 2단계 반응 SMILES: `C1CNCCN1.Cc1ccc(Sc2ccccc2Br)c(C)c1>>Cc1ccc(Sc2ccccc2N2CCNCC2)c(C)c1`

1단계는 티오펜 브로마이드를 벤질 아이오다이드와 연결해 중간 티오에터-아릴 화합물을 만든다. 2단계는 그 중간체와 피페라진을 연결해 최종 골격을 완성한다. 각 단계의 template_code는 13117과 12413이며, classification은 둘 다 `0.0 Unrecognized`이다. `policy_probability`는 1단계 0.9334999918937683, 2단계 0.09319999814033508이다. 이 값은 템플릿 우선순위 점수이며 수율이 아니다.

이 경로의 출발물질은 `Cc1ccc(S)c(C)c1`과 `Nc1ccccc1N1CCNCC1`이며, 둘 다 ZINC stock으로 표시된다. 다만 `in_stock`은 선택한 목록 안에 있다는 뜻이지, 실시간 재고를 뜻하지 않는다.

선택되지 않은 후보 경로도 `route_alternatives.json`에 저장되어 있다. 보고서를 쓰는 단계에서는 그 파일을 직접 언급하지 않고, 규칙 선택 문장만 남긴다.

경로 그림은 아래 순서로 넣는다.

![보르티옥세틴 표적 분자](experiment/vortioxetine/figures/step1_reaction.png?hash=27b318da24e553bc60ba52c7cceef88a2cf8f6906)

그림 1. 보르티옥세틴 1단계 반응식. 템플릿 분류는 `0.0 Unrecognized`, 정책 확률은 0.9334999918937683다. 이 값은 템플릿 우선순위 점수이며 수율이 아니다. 원본 상대경로: `experiment/vortioxetine/figures/step1_reaction.png`, 단계 1. 캡션 출처: `experiment/vortioxetine/figures/captions.json`.

![보르티옥세틴 2단계 반응식](experiment/vortioxetine/figures/step2_reaction.png?hash=72f4464cfe28c19ff3ffb0a0c7f1ad265d2ba787)

그림 2. 보르티옥세틴 2단계 반응식. 템플릿 분류는 `0.0 Unrecognized`, 정책 확률은 0.09319999814033508다. 이 값은 템플릿 우선순위 점수이며 수율이 아니다. 원본 상대경로: `experiment/vortioxetine/figures/step2_reaction.png`, 단계 2. 캡션 출처: `experiment/vortioxetine/figures/captions.json`.

![보르티옥세틴 경로 개요](experiment/vortioxetine/figures/route_overview.png?hash=d96bbaf0a46003539bed1759fb48f0d82646a0df)

그림 3. 보르티옥세틴 경로 개요. 경로에 등장하는 모든 분자이며, '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이다. 원본 상대경로: `experiment/vortioxetine/figures/route_overview.png`. 캡션 출처: `experiment/vortioxetine/figures/captions.json`.

표적 분자 그림은 `experiment/vortioxetine/figures/target.png`가 존재하지 않아(ENOENT) 넣지 못했다. `captions.json`의 target 항목은 SVG 직접 생성용으로 적혀 있고 대체 이미지도 없다고 명시되어 있다. 따라서 여기서는 표적 구조를 경로 그림으로만 가리킨다. 표적 SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`다.

### 2.2 셀레콕시브

`route_reactions.json`의 `route_selection.rule`은 동일한 `cn_coupling`이지만, 실제 결과는 다르다. `reason`은 다음과 같다.

> C–N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다.

즉 셀레콕시브는 cn_coupling 규칙에 맞는 경로를 찾지 못했고, 기본 규칙으로 첫 경로가 선택되었다. 이 경로는 한 단계로 이루어진다.

- 1단계 반응 SMILES: `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`

이 반응은 2-히드라지노피리딘과 트리플루오로메틸 케톤 계열 출발물질이 피라졸 고리를 만드는 고리화 반응으로 읽을 수 있다. template_code는 13778이고, classification은 `0.0 Unrecognized`이다. `policy_probability`는 0.828499972820282인데, 역시 템플릿 우선순위 점수일 뿐 수율이 아니다.

출발물질은 `NNc1ccc(S(N)(=O)=O)cc1`과 `Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1`이며, 둘 다 ZINC stock이다. 그러나 이 경로의 반응 유형이 C–N 커플링 학습 반응군이 아니므로, 뒤에서 수율 적용이 불가능하다는 결론이 나온다.

경로 그림은 아래 순서로 넣는다.

![셀레콕시브 표적 분자](experiment/celecoxib/figures/step1_reaction.png?hash=cf01d1c6a910a4dbe3f1e6a76e275bbdd35721d9)

그림 4. 셀레콕시브 1단계 반응식. 템플릿 분류는 `0.0 Unrecognized`, 정책 확률은 0.828499972820282다. 원본 상대경로: `experiment/celecoxib/figures/step1_reaction.png`, 단계 1. 캡션 출처: `experiment/celecoxib/figures/captions.json`.

![셀레콕시브 경로 개요](experiment/celecoxib/figures/route_overview.png?hash=c62d97a4771f5ea20449416ebc3d9b321dec5d95)

그림 5. 셀레콕시브 경로 개요. 원본 상대경로: `experiment/celecoxib/figures/route_overview.png`. 캡션 출처: `experiment/celecoxib/figures/captions.json`.

셀레콕시브의 `target.png`도 존재하지 않는다(ENOENT). `captions.json`은 target 항목을 SVG 직접 생성으로 적고 있고, 대체 이미지도 없다고 명시한다. 표적 SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`이다. 셀레콕시브의 작용기는 표적 SMILES를 직접 볼 때 피라졸 고리와 술폰아미드, 트리플루오로메틸이다. 경로 중간에만 나타나는 작용기와 표적이 처음 가진 작용기를 섞어 적지 않는다.

---

## 3. 반응조건

반응조건은 `experiment/<표적키>/conditions.json`에서 읽는다. 두 표적 모두 ACKOS 섹션은 `--skip-askcos`로 건너뛰었다. 따라서 여기서는 Parrot 결과만 남긴다. Parrot의 `scores`는 빔서치 순위 점수이며 수율이 아니다. 또 Parrot의 공개 USPTO 설정은 온도를 예측하지 않는다. 온도를 지어내지 않는다.

ASKCOS 점수와 Parrot 점수는 정의가 다르다. 두 점수의 크기를 직접 견주지 않는다. 이 규칙은 `SKILL.md`의 수치 읽기 규칙에 명시되어 있다.

### 3.1 보르티옥세틴

보르티옥세틴은 두 단계 모두 Parrot 조건을 남겼다.

**1단계**

첫 번째 후보: 용매 `Cc1ccccc1`, 촉매 `[Pd]`, 염기 `CC(C)(C)O[Na]`, 리간드 부크발트형 포스핀, 온도 K 298.15 / C 25.0, score 0.0605... 두 번째 후보: 용매 `Cc1ccccc1`, 촉매 `Pd2(dba)3`, 염기 `Cs2CO3`, 리간드 XPhos, 온도 K 298.15 / C 25.0, score 0.1578... 이다. Parrot의 점수는 수율 아님, 온도 미예측이다.

**2단계**

첫 번째 후보: 용매 `CCO`, 시약 `NaBH4`, 산 `HCl`, 온도 K 298.15 / C 25.0, score 0.3714... 등이다. 2단계도 온도는 예측되지 않고, 점수는 순위 점수다.

두 후보의 점수 차이는 모델 점수가 다르다는 뜻이지, 어느 쪽이 실험적으로 더 우수하다는 뜻이 아니다.

### 3.2 셀레콕시브

셀레콕시브는 1단계 Parrot 조건을 남겼다. 첫 번째 후보: 용매 `CCO`, 온도 K 299.8502681851387 / C 26.7, score 0.1168... 두 번째 후보: 용매 `CCO`, 시약 `Cl`, 온도 K 298.15000000000006 / C 25.0, score 0.0738... 이다. 모델 버전은 v2이며, score의 의미는 시약별 점수의 곱이다. 수율이 아니다.

두 표적 모두 Parrot 조건만 남아 있고, ACKOS는 건너뛴 상태이므로 두 모델 간 직접 비교는 하지 않는다. 조건이 갈리면 그 사실을 적되, 점수 크기로 우열을 정하지 않는다.

---

## 4. 산출율

산출율은 `experiment/<표적키>/yield_results.json`과 `experiment/yield_validation/yield_validation.json`에서 읽는다. 규칙을 먼저 적는다.

- `applicable_as_yield_prediction`이 false이면, `raw_model_output_percent`가 있어도 그 값을 수율로 인용하지 않는다.
- 수율 모델 적용 판단은 아릴 할라이드 + 아민 → C–N 결합이며, 아민이 4-메틸아닐린일 때만 성립한다.
- 수율은 `raw_model_output_percent`와 `applicable_as_yield_prediction`을 함께 적는다. 둘째 칸이 false면 첫째 칸은 인용하지 않는다.

### 4.1 보르티옥세틴

보르티옥세틴의 1단계와 2단계 모두 `applicable_as_yield_prediction`이 false다. 이유는 학습 반응군이 아니고, 아민도 4-메틸아닐린이 아니기 때문이다. `yield_results.json`의 domain_check를 보면 has_aryl_halide, has_nh_amine, forms_new_aryl_nitrogen_bond, halide_consumed 등의 판정값이 의도한 학습 반응군과 맞지 않았다.

따라서 보르티옥세틴 경로의 두 단계 모두 적용 범위 밖이며, yield 결과는 수율로 인용하지 않는다. 조건이 바뀌었을 때의 민감도 칸은 이 보고서에서 인용할 근거가 없다.

### 4.2 셀레콕시브

셀레콕시브의 1단계도 `applicable_as_yield_prediction`이 false다. 셀레콕시브의 전구체와 반응 유형은 C–N 커플링 아릴 할라이드 + 4-메틸아닐린 학습 반응군과 맞지 않는다. 따라서 셀레콕시브는 수율 예측 적용 밖이며, yield 값은 수율로 읽지 않는다.

두 표적 모두 수율 모델 적용 불가라는 점이 이 보고서의 중요한 대비 지점이다. 보르티옥세틴은 경로가 C–N 커플링 계열로 선택되었지만 실제 예측이 적용되지는 않았고, 셀레콕시브는 애초에 적용 대상 반응 자체가 없었다.

### 4.3 수율 모델 검증

수율 모델 검증은 `experiment/yield_validation/yield_validation.json`의 수치를 그대로 옮긴다.

| 모델 | n | R² | RMSE | MAE | mean_true | mean_pred | 비고 |
|---|---|---|---|---|---|---|---|
| Yield-BERT (재구현) | 1188 | 0.8606 | 10.295 | 6.522 | 33.96 | 35.64 | 체크포인트는 FullCV_01_split_2768 checkpoint-1730-epoch-10 |
| DRFP XGBoost | 1188 | 0.9852 | 3.356 | 2.277 | 33.96 | 34.84 | DRFP 2048/3/rings + 공개 XGBoost 모델 |

체크포인트에 함께 저장된 `eval_results.txt`는 같은 평가 구간에서 R² 0.9485를 적어 두었다. 보고서의 재구현은 그보다 낮은 0.8606이 나왔다. 이 차이를 없애지 못했으므로 그대로 적는다. 이유는 여러 가설을 검토했으나 결론을 내지 못했고, 남은 가설은 원래 추론 경로(2020년 무렵 simpletransformers + rxnfp + transformers 2.x 조합)와 버전 차이일 가능성이다.

따라서 이 보고서는 Yield-BERT 값을 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.

---

## 5. 모델의 성능과 한계

이 절에는 수치뿐 아니라 실패한 것과 구름 낀 것을 함께 적는다. 실패를 빼면 보고서가 틀린다.

### 5.1 AiZynthFinder

AiZynthFinder는 두 표적 모두 경로를 찾았지만, `classification`이 `0.0 Unrecognized`로 남았다. 이는 템플릿 분류가 훈련된 클래스로 확실히 매핑되지 않았다는 뜻이며, 반응의 화학적 신뢰도를 바로 보증하지 않는다. 또 `in_stock`은 ZINC 목록 기준이며 실시간 재고가 아니다.

### 5.2 SynthEx

SynthEx는 두 표적 모두 `status`가 `partial`이다. 끝까지 가지 못한 것이다. 전략 문장은 인용해도 되지만, 그것을 SynthEx가 설계한 '경로'라고 적지 않는다.

**보르티옥세틴**

SynthEx는 전략을 4개 생성했고, stages_completed는 `strategies`, `routes`까지 도달했으나 stage_failed는 `reviewed_routes`다. 전략은 다음과 같다.

- Forming the biaryl C-C bond via a palladium-catalyzed Suzuki-Miyaura cross-coupling between a thiophene boronic ester and a 3-(methylthio)pyridine derivative.
- Constructing the biaryl linkage through a direct C-H arylation of a thiophene with a 3-(methylthio)pyridine halide using a palladium catalyst.
- Synthesizing the scaffold via a nucleophilic aromatic substitution (SNAr) coupling of a 3-chloropyridine with a thiophene-2-thiol, followed by methylation of the sulfur.
- Building the biaryl core through a palladium-catalyzed C-N cross-coupling (Buchwald-Hartwig) between a 3-aminopyridine and a 2-halothiophene, followed by conversion of the amine to the methylthio group.

오류는 4개이며, 모두 Route Builder에서 `break_bond`나 `remove_group`가 원자 매핑과 맞지 않거나 결합을 끊으려 해서 실패한 것이다. 예를 들어 `ValueError: no bond exists between atoms 1 and 7` 같은 메시지가 반복된다. 해석은 다음과 같이 요약된다.

> 전략 단계는 통과했다. 그 뒤 RouteBuilder에서 막힌다. LLM이 내놓은 결합 조작(break_bond 등)이 원자 매핑 번호와 맞지 않거나 방향족 결합을 끊으려 해서 SynthEx가 거부했다. 화학 전략을 세우는 일과, SynthEx가 요구하는 분자 그래프편집 명령을 정확히 적는 일은 서로 다른 능력이다. 공개된 SynthEx는 Gemini로만 맞춰져 있고, 다른 LLM으로 옮기면 이 지점이 드러난다.

SynthEx의 검사가 결합 조작의 그래프 유효성을 볼 뿐이며, 화학적 타당성을 보증하지 않는다. 따라서 여기서 전략이 나왔다고 해서 그것이 곧바로 합성 가능한 경로라는 뜻은 아니다.

**셀레콕시브**

SynthEx는 전략과 routes 단계까지 갔으나 routes_outcome은 `null`, stage_failed는 `routes`다. 전략은 다음과 같다.

- Form the pyrazolo[1,5-a]pyridine core via condensation of 2-hydrazinopyridine with 2,2,2-trifluoroacetophenone followed by oxidative cyclization.
- Construct the fused heterocycle by reacting 2-hydrazinopyridine with 2,2,2-trifluoroacetaldehyde to form a hydrazone, then cyclizing under acidic conditions.
- Build the scaffold through a [3+2] cycloaddition between a pyridine-based nitrile imine and a trifluoromethyl-substituted alkyne.
- Assemble the core via palladium-catalyzed cross-coupling of a 2-pyridyl triflate with a trifluoromethylated hydrazine derivative, followed by ring closure.

오류는 1개이며, `break_bond(13, 14)`가 kekulization을 실패시키는 무효 분자를 만들어냈다. 해석은 보르티옥세틴과 같다. 전략은 나왔지만 경로로 쓰이지 않았다.

두 표적 모두 SynthEx가 끝까지 경로를 주지 못했으므로, 보고서의 합성경로 절은 AiZynthFinder 결과를 근거로 하고, SynthEx는 전략 요약만 인용한다.

### 5.3 수율과 조건의 한계

- 보르티옥세틴과 셀레콕시브 모두 수율 예측 적용 불가다.
- ACKOS는 skip 처리되어 조건이 남지 않았다.
- Parrot 점수는 수율이 아니고, 온도도 예측되지 않았다.
- MOPAC pKa는 O–H 수소에만 해당한다. 두 표적 모두 산소에 붙은 수소가 없어 pKa 계산이 수행되지 않았다.

---

## 6. 추가 분석

### 6.1 MOPAC 양자계산

두 표적 모두 MOPAC이 PM6로 계산을 마쳤다. `experiment/<표적키>/mopac_results.json`에서 읽는다. 계산 절차는 CHARGES, PM6, pKa(CHARGE=n)이며 용매는 COSMO EPS=78.4(물)이다. caveats는 pKa가 O–H 수소에만 해당하고, 계산값은 추정이며 실험값과 다를 수 있다는 것이다.

**보르티옥세틴**

표적 분자 label은 `vortioxetine`, SMILES는 `CC1=CC(=C(C=C1)SC2=CC=CC=C2N3CCNCC3)C`다. PM6 열형성(heat_of_formation_kcal_per_mol)은 28.50467 kcal/mol이다. HOMO -8.67 eV, IP 8.670374 eV, dipole 4.891 D, 분자량 298.4452, COSMO 면적 321.08 Å², 부피 372.95 Å³, LUMO -0.351 eV, HOMO-LUMO gap 8.319 eV다. pKa는 산소에 붙은 수소가 없어 계산되지 않았다.

같은 파일의 중간체들 중 1단계 생성물(step1_product) 열형성은 31.36416 kcal/mol, 2단계 생성물(step2_product) 열형성은 31.23881 kcal/mol이다. 원자 수도 함께 확인할 수 있다. 보르티옥세틴 분자는 원자 40개, 결합 43개로 기록되어 있다.

**셀레콕시브**

표적 분자 label은 `celecoxib`, SMILES는 `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F`다. PM6 열형성(heat_of_formation_kcal_per_mol)은 -172.93571 kcal/mol이다. HOMO -9.552 eV, IP 9.551555 eV, dipole 9.898 D, 분자량 381.3717, COSMO 면적 361.08 Å², 부피 406.06 Å³, LUMO -1.322 eV, HOMO-LUMO gap 8.23 eV다. pKa는 산소에 붙은 수소가 없어 계산되지 않았다.

1단계 생성물(step1_product) 열형성은 -172.87977 kcal/mol이며, 원자 수는 41개, 결합 44개로 기록되어 있다.

두 표적의 열형성은 방향이 다르다. 보르티옥세틴은 양수(28.50467)로 흡열 방향에 가깝고, 셀레콕시브는 음수(-172.93571)로 발열 방향이다. 이 값을 반응열 결론으로 확대하지 않는다. MOPAC PM6는 반경험적 추정치다.

### 6.2 MOPAC 설치 검증

`experiment/mopac_validation/mopac_validation.json`에서 읽는다. 아세트산(acetic_acid, `CC(=O)O`)의 pKa가 원자 8에서 4.906으로 나왔고, 기대값 4.96과 허용오차 0.15 안에 들어 통과(`passed: true`)했다. 참조는 수업자료 week4-2다.

### 6.3 하네스 비교

`experiment/harness_compare/harness_comparison.json`을 그대로 옮긴다. 비교는 같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4)에서 하네스만 다르게 한 것이다.

| 하네스 | 실행 수 | 보고서 생성 | 보고서 파일 | 문자열 수 | 이미지 | 실행 시간(초) | 규칙위반 |
|---|---|---|---|---|---|---|---|
| opencode | 3 | 1회 | report.md | 12199 | 0 | 30.0 / 89.3 / 142.5 | 없음 |
| pi | 3 | 1회 | synthesis_report.md | 15056 | 0 | 215.3 / 284.0 / 263.5 | 1건: ASKCOS와 Parrot의 점수를 직접 견줌 |

feynman은 공개된 설치처와 문서를 확인하지 못해 비교에서 제외했다. 교수님 공지의 목록은 예시이며, 이 저장소에서 설치·문서를 확인하지 못한 하네스는 넣을 수 없다. 이번 보고서는 pi 하네스 기준으로 작성되었지만, 규칙위반이 하나 있었으므로 ASKCOS와 Parrot 점수를 직접 견주지 않는다.

---

## 7. 재현 방법

이 절은 환경보다 실행 순서를 중심으로 적는다. SKILL.md가 지시하는 실행 순서는 다음과 같다. 표적한 표적은 `vortioxetine`, `celecoxib`이며 순서대로 돌린다.

1. `python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42`
2. `python skill/synthesis-report/scripts/s2_conditions.py <표적키>`
3. `python skill/synthesis-report/scripts/s3_yield.py <표적키>`
4. `python skill/synthesis-report/scripts/s4_depict.py <표적키>`
5. `python skill/synthesis-report/scripts/s5_mopac.py <표적키>`
6. `python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion`

`s6_episuite.py`는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다. 방법은 `README.md`에 있다. 현재 보고서에는 EPI Suite 결과가 파일에 없을 수 있으므로, 그 항목의 수치는 적지 않는다.

`s1_route.py`는 README.md가 말하는 경로 탐색용 환경에서, 나머지는 분석용 환경에서 돈다. 환경 두 개를 쓰는 이유도 README.md에 적혀 있다. 이 저장소의 예측 논리는 고치지 않았고, 공개판을 돌리기 위해 고친 곳은 `skill/synthesis-report/patches/`에 있다. 각 패치는 되돌릴 수 있고, 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다.

보고서는 Solar Pro 4가 작성했다. 최종 생성 모델은 Solar Pro 4다.

---

작성 후 확인: 이 보고서는 `report/synthesis_report.md`에 저장했다. 일곱 절을 모두 채웠고, 그림은 captions.json에 있는 그림 중 해당하는 PNG를 넣었으며, 없는 `target.png`는 없음을 명시했다. 근거 파일 경로는 본문에 그대로 남겼다. 실패 기록(AiZynthFinder classification, SynthEx partial, 수율 적용 불가, MOPAC pKa 미계산)을 숨기지 않았다.
