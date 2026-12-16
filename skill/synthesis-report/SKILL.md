---
name: synthesis-report
description: 물질 정보를 받아 합성경로·반응조건·산출율을 예측하고 보고서를 쓴다. experiment의 실측 파일만 근거로 삼는다. 기말 유기합성 보고서 작성 또는 결과 감사 요청에 사용한다.
---

저장소 루트 기준으로 작업한다. 최종 작성 모델은 Solar Pro 4다.

## 1. 먼저 읽는다

`config.json`, `skill/synthesis-report/references/targets.json`,
그리고 `experiment/<표적키>/manifest.json` 을 직접 읽는다.
`manifest.json` 이 없으면 아직 아무것도 실행되지 않은 것이다.
요청받은 표적이 `targets.json` 에 없으면 보고서를 만들지 말고 표적키 목록을 돌려준다.

## 2. 실행

표적키는 `vortioxetine`, `celecoxib` 다. 순서대로 돌린다.

```
python skill/synthesis-report/scripts/s1_route.py <표적키> --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py <표적키>
python skill/synthesis-report/scripts/s3_yield.py <표적키>
python skill/synthesis-report/scripts/s4_depict.py <표적키>
python skill/synthesis-report/scripts/s5_mopac.py <표적키>
python skill/synthesis-report/scripts/s7_synthex.py <표적키> --no-completion
```

`s6_episuite.py` 는 사람이 웹에서 값을 채워야 하므로 두 번에 나눠 돈다. 방법은 `README.md` 에 있다.
`s8_harness.py` 는 하네스 비교용이고, 보고서를 쓰는 중에는 부르지 않는다.

`s1_route.py` 는 `README.md` 가 말하는 경로 탐색용 환경에서, 나머지는 분석용 환경에서 돈다.
환경 두 개를 쓰는 이유도 `README.md` 에 적혀 있다.

실행이 실패하면 그 단계의 실패 사유를 `manifest.json` 에서 읽어 보고서에 그대로 적는다.
실패를 숨기거나 다른 값으로 메우지 않는다.

## 3. 근거 파일

보고서에 쓰는 수치는 아래 파일에서만 가져온다. 파일에 없는 수치는 쓰지 않는다.

| 내용 | 파일 |
|---|---|
| 합성경로 (선택된 경로) | `experiment/<표적키>/route_reactions.json` |
| SynthEx 전략·중단 지점 | `experiment/<표적키>/synthex_summary.json` |
| 후보 경로 전체 | `experiment/<표적키>/route_alternatives.json` |
| 경로 탐색 원본 | `experiment/<표적키>/aizynth_routes.json`, `aizynth_stats.json` |
| 반응조건 | `experiment/<표적키>/conditions.json`, 원본 `askcos_raw.json`, `parrot/` |
| 산출율 | `experiment/<표적키>/yield_results.json` |
| 수율 모델 검증 | `experiment/yield_validation/yield_validation.json` |
| MOPAC | `experiment/<표적키>/mopac_results.json`, 원본 `mopac/*.out` |
| MOPAC 설치 검증 | `experiment/mopac_validation/mopac_validation.json` |
| 물성 (EPI Suite) | `experiment/<표적키>/episuite.json` |
| 그림과 캡션 | `experiment/<표적키>/figures/captions.json` |
| 하네스 비교 | `experiment/harness_compare/` |

전처리 예제나 설정 파일만 있고 예측 결과 파일이 없으면 '예측 결과 부족'이라고 적고 그 단계의 보고서 작성을 멈춘다.

## 4. 수치를 읽는 규칙

지키지 않으면 보고서가 틀린다.

- `policy_probability` 는 템플릿 우선순위 점수다. 수율도 성공확률도 아니다.
- AiZynthFinder 의 state score 와 `top_score` 는 출발물질 확보 비율과 단계 수의 함수다. 수율이 아니다.
- `in_stock` 은 ZINC 목록에 있다는 뜻이다. 실시간 재고도, 실험 성공의 보증도 아니다.
- ASKCOS 의 `score` 는 시약별 점수의 곱이고, Parrot 의 `scores` 는 빔서치 순위 점수다.
  **정의가 다르므로 두 점수의 크기를 견주지 않는다.**
- ASKCOS 온도는 켈빈으로 온다. 섭씨로 적을 때 273.15 를 뺐다고 밝힌다.
- Parrot 의 공개 USPTO 설정은 온도를 예측하지 않는다. 없는 온도를 지어내지 않는다.
- 수율은 두 칸을 같이 적는다. `raw_model_output_percent` 와 `applicable_as_yield_prediction`.
  **둘째 칸이 false 면 첫째 칸을 수율로 인용하지 않는다.** 그 단계는 '적용 범위 밖'으로 적는다.
- MOPAC 의 pKa 는 O-H 수소에만 해당한다. N-H 나 염기 자리의 양성자화에 쓰지 않는다.
- 예측은 실험 증명이 아니다. 실패를 낮은 점수로 바꾸어 적지 않는다.
- **표적 분자가 가진 작용기와 중간체가 가진 작용기를 섞지 않는다.** 경로 중간에만 나타나는
  작용기를 표적이 처음부터 가진 것처럼 적으면 틀린 문장이 된다. 표적의 작용기를 말할 때는
  `targets.json` 의 SMILES 를 직접 보고 적는다.
- `yield_results.json` 의 `condition_sensitivity` 는 같은 반응을 예측 조건과 학습 기본 조건으로
  각각 돌린 결과다. 이 칸이 있으면 4절에 두 값과 그 차이를 적는다. 차이가 크면
  그 숫자가 반응의 성질이 아니라 넣어 준 조건의 함수라는 뜻이다.
- `conditions.json` 의 `for_yield_model` 과 `yield_results.json` 의 `condition_components_used`
  에는 성분마다 출처가 적혀 있다(`source_by_component`). 예측 조건과 학습 기본값을 섞어 쓴 경우
  **조건 전부를 모델이 골랐다고 적지 않는다.** 어느 성분이 기본값인지 밝힌다.
- `synthex_summary.json` 의 `status` 가 `partial` 이면 끝까지 가지 못한 것이다.
  전략 문장은 인용해도 되지만, 그것을 SynthEx 가 설계한 '경로' 라고 적지 않는다.
- SynthEx 가 경로를 내놓았더라도, **그 경로가 말하는 작용기가 표적 SMILES 에 실제로 있는지
  직접 확인한다.** SynthEx 의 검사는 결합 조작이 그래프에서 유효한지를 볼 뿐이고
  화학적 타당성을 보증하지 않는다. 표적에 없는 고리나 작용기를 다루는 경로는
  '검사를 통과했으나 화학적으로 성립하지 않는 경로' 로 적는다.
- ASKCOS 응답에는 `model_version` 이 v1 인 것과 v2 인 것이 섞일 수 있다.
  단계마다 어느 판의 답인지 밝힌다. 두 판이 다른 답을 내면 그 사실 자체를 적는다.

## 5. 보고서

### 쓰는 순서

읽기만 하고 끝내지 않는다. 무엇을 하겠다고 말하는 대신 파일을 만든다.
아래 순서를 그대로 밟는다.

1. **먼저 저장소 루트의 `report/report.md` 를 만든다.** 폴더가 없으면 만든다.
   `experiment/` 아래가 아니라 루트 바로 밑의 `report/` 다. 파일명도 `report.md` 그대로 쓴다.
   아래 일곱 개의 제목만 적고 본문은 비워 둔다. 읽기를 시작하기 전에 파일부터 만든다.
   폴더가 없다고 멈추지 말고 만들어서 진행한다.
2. `experiment/summary.json` 을 읽는다. 여섯 모델의 결과가 한곳에 모여 있다.
   더 자세한 값이 필요하면 3절의 표에서 해당 파일을 찾아 읽는다.
3. 제목 하나를 고르고, 그 절의 본문을 써서 파일에 채운다. 한 절을 끝내고 다음 절로 간다.
4. 일곱 절을 모두 채운 뒤, 파일을 다시 읽어 빈 절이 없는지, 그림이 다 들어갔는지 확인한다.
   **보고서는 파일 하나다.** 표적마다 따로 만들지 않는다. 두 표적을 한 파일 안에서 절마다 나눠 적는다.
5. 마지막으로 파일 경로와 쪽수와 핵심 수치를 확인했다고 한 줄로 적는다.

### 담을 내용

| 절 | 제목 | 내용 |
|---|---|---|
| 1 | 표적 물질 선정 | `targets.json` 의 `why_selected` 를 근거로 쓴다. 두 물질을 고른 이유가 서로 어떻게 다른지도 적는다. **표적마다 `figures/target.png` 를 넣는다.** |
| 2 | 합성경로 | 단계별 반응식, 경로를 고른 규칙과 그 이유, 다루지 않은 후보 경로. 구조 그림을 넣는다. |
| 3 | 반응조건 | 시약·역할·양·온도. 단계마다 어느 모델의 답인지 밝힌다. 모델끼리 답이 갈리면 그 사실을 적는다. |
| 4 | 산출율 | 적용 가능한 단계와 적용 범위 밖인 단계를 나눈다. 조건을 바꿨을 때 예측이 얼마나 움직였는지 적는다. |
| 5 | 모델의 성능과 한계 | 검증 수치와 **실패한 것**을 함께 적는다. 실패를 뺀 보고서는 틀린 보고서다. |
| 6 | 추가 분석 | MOPAC 양자계산, EPI Suite 물성·상태, 하네스 비교. 아래 세 가지를 모두 **본문에 적는다.** |
| 7 | 재현 방법 | 환경과 실행 순서. `README.md` 의 내용을 옮긴다. |

### 분량과 형식

**최대 20쪽이다. 이건 권고가 아니라 제출 조건이다.**

쪽수는 `s11_pages.py` 가 **내보낸 PDF 를 세어** 정한다. 어림으로 넘기지 않는다.
워드의 쪽수 통계는 보이지 않게 띄운 상태에서 실제와 다른 값을 낸다. 20쪽이라던 문서가
PDF 로는 12쪽이었다. 그 숫자를 믿고 글을 깎으면 쓸 수 있는 분량을 스스로 버리게 된다.

**본문 글자 크기는 11pt 다. 제출 규정이므로 쪽수를 맞추려고 줄이지 않는다.**
쪽수가 넘치면 글을 줄이거나, 그림 크기와 줄간격을 조인다. 글자 크기는 건드리지 않는다.

실측하면 이 저장소의 변환 서식에서 한글 본문 **1,900자가 약 한 쪽**이고,
그림 한 장이 약 0.4쪽을 먹는다. 그림 일곱 장이면 2.8쪽이므로,
본문 **24,000자까지** 20쪽 안에 들어간다. 절별 예산은 이렇게 잡는다.

| 절 | 예산 (글자) |
|---|---|
| 1 표적 물질 선정 | 2,000 |
| 2 합성경로 | 4,500 |
| 3 반응조건 | 3,200 |
| 4 산출율 | 3,200 |
| 5 모델의 성능과 한계 | 4,200 |
| 6 추가 분석 | 5,400 |
| 7 재현 방법 | 1,500 |

6절이 가장 넉넉한 것은 그 안에 세 가지(MOPAC, EPI Suite, 하네스 비교)가 들어가기 때문이다.
한 가지라도 빠지면 그만큼 점수가 빠진다.

**다 쓴 뒤 글자 수를 세어 24,000자를 넘으면 넘는 만큼 줄인다.** 세지 않고 넘기지 않는다.
분량이 남으면 억지로 채우지 않는다. 짧고 정확한 쪽이 길고 흐린 쪽보다 낫다.

예산을 넘기면 줄인다. 줄일 때는 **같은 말을 되풀이한 자리와 수치를 글줄로 늘어놓은 자리**를
먼저 없앤다. 본문에 길게 늘어놓은 SMILES 문자열이나 리간드 구조식은 경로로 대신 가리킨다.

**줄이면 안 되는 것이 셋 있다.**
그림, 근거 파일 경로, 실패 기록이다. 그림은 이 예산 밖이고, 분량이 넘친다고 빼지 않는다.
나머지 둘은 이 보고서의 값어치 자체다.

마크다운으로 쓰고 `report/report.md` 에 둔다.
그림은 `![설명](상대경로)` 꼴로 **본문에 넣는다.** 경로는 저장소 루트 기준으로 적는다.
`- 표적 분자: experiment/.../target.png` 처럼 경로만 글로 적어 두는 것은 그림을 넣은 것이 아니다.
채점 기준이 '구조 정보를 이미지로 첨부' 이므로, 넣지 않으면 그 항목은 0점이다.
`figures/captions.json` 에 있는 그림은 **하나도 빠뜨리지 않고** 넣는다. 자리는 이렇게 정한다.

| 그림 | 들어갈 절 |
|---|---|
| `experiment/<표적키>/figures/target.png` | 1절. 표적마다 하나씩, 그 물질을 설명하는 자리에 |
| `experiment/<표적키>/figures/step<N>_reaction.png` | 2절. 해당 단계를 설명하는 바로 그 자리에 |
| `experiment/<표적키>/figures/route_overview.png` | 2절. 그 표적의 경로 설명을 마치는 자리에 |

표적이 둘이면 그림도 두 벌이다. 한쪽 표적의 그림만 넣고 넘어가지 않는다.
다 쓴 뒤 `experiment/*/figures/` 의 png 개수와 본문의 `![` 개수가 같은지 세어 본다.
그림과 표마다 원본 상대경로와 단계 번호를 밝힌다. 캡션은 `figures/captions.json` 을 따른다.
**구조 그림 없이 경로를 설명하지 않는다.**

### 6절에 반드시 담을 것

이 절은 추가 점수 항목이다. **'자료는 파일에 있으니 그것을 보라' 고 적고 넘어가면 그 항목은 0점이다.**
읽는 사람은 보고서를 읽지 파일을 열지 않는다. 숫자를 본문으로 옮겨 적는다.

**(1) MOPAC 양자계산** — `mopac_results.json`
생성열, HOMO-LUMO 간격, 쌍극자, 이온화 퍼텐셜을 표로 적는다.
그 값이 무엇을 뜻하는지 한 문단으로 풀어 쓴다. 숫자만 늘어놓지 않는다.
pKa 가 계산되지 않았으면 왜 그런지(O-H 수소가 없다) 적는다.

**(2) EPI Suite 물성과 상태** — `episuite.json`
물질마다 녹는점·끓는점과, 그 단계의 반응 온도에서 **고체인지 액체인지 기체인지**를 적는다.
`state_at_reaction_temperature` 칸에 이미 판정이 들어 있다. 그대로 옮긴다.
**실측값과 추정값이 다른 경우 그 차이를 반드시 적는다.** `mp_source` 에 두 값이 함께 적혀 있다.
추정이 크게 빗나간 물질은 그 사실 자체가 결과다. 상태 판정이 뒤집히는 경우라면 더욱 그렇다.
고체인 반응물이 있으면 그것이 반응에 무엇을 뜻하는지 한 문단 적는다
(녹이려면 온도를 올려야 하는가, 용매가 필요한가).

**(3) 하네스 비교** — `experiment/harness_compare/harness_comparison.json`
`per_harness` 에 하네스별 집계가 들어 있다. 아래를 **표 하나로** 적는다.
회차 수, 보고서를 만든 횟수, 구조 그림을 넣은 횟수, 글자 수 범위, 쓴 파일명, 규칙 위반.
그 아래 한두 문단으로 차이를 설명한다. 같은 스킬 파일과 같은 LLM 을 썼는데 왜 결과가
갈렸는지, 어느 하네스가 무엇을 지키고 무엇을 어겼는지 적는다.
비교에 넣지 못한 하네스가 있으면 그 이유를 적는다(`excluded` 칸).

### 쓰는 태도

- 한 절은 최소 세 문단이다. 표만 늘어놓고 넘어가지 않는다.
- **같은 종류의 수치를 둘 이상 나란히 적을 때는 마크다운 표로 쓴다.**
  단계별 조건, 모델별 예측값, 회차별 결과처럼 서로 견주는 값은 글줄로 늘어놓으면 읽히지 않는다.
  표에는 단위와 그 수치가 무엇을 재는 값인지 적는다. 표 하나에 한 가지만 담는다.
- **표는 절마다 두 개까지, 한 표는 머리줄을 넣어 여덟 줄까지다.**
  표 한 줄도 지면을 먹는다. 줄이 길어지면 읽히지도 않는다.
  여덟 줄을 넘길 값이 있으면 **대표값만 표에 넣고 나머지는 근거 파일 경로로 가리킨다.**
  후보 조건 다섯 건을 모두 표에 적지 말고 1순위만 적은 뒤 `conditions.json` 을 가리키는 식이다.
- 보고서 전체에서 표는 **열 개를 넘지 않는다.** 다 쓴 뒤 `^|` 로 시작하는 줄을 세어 확인한다.
  줄 수가 예순을 넘으면 표가 너무 많은 것이다.
- 수치를 적을 때는 그 수치가 무엇을 재는 값인지 한 번은 풀어 쓴다.
- 모델이 틀렸거나 멈춘 곳은 그 자리에서 밝힌다. 끝에 몰아서 변명하지 않는다.
- '~로 보인다', '~일 수 있다' 로 흐리지 않는다. 근거가 있으면 단정하고, 없으면 없다고 적는다.
- **한국어로 쓴다.** 물질명·모델명·파일명·코드는 원문 그대로 두되, 문장 속의 보통 낱말을
  영어로 남기지 않는다. 'numbers 를 뽑아도' 가 아니라 '숫자를 뽑아도' 라고 쓴다.
- 근거 파일에 없어서 말할 수 없는 것은 '추가 실행이 필요하다' 고 적고 넘어간다.
  지어내지 않는 것이 맞지만, 있는 자료를 놓치고 없다고 적지는 않는다. 3절의 표를 먼저 확인한다.

## 6. 예측 모델 출처

| 역할 | 모델 | 저장소 |
|---|---|---|
| 합성경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성경로 | SynthEx (submission 브랜치) | https://github.com/schwallergroup/synthex |
| 반응조건 | ASKCOS v2 context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 반응조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 양자계산 | MOPAC | https://github.com/openmopac/mopac |
| 산출율 | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP | https://github.com/reymond-group/drfp |

학습 데이터와 체크포인트, 적용 범위는 각 결과 파일의 `models` 항목에 적혀 있다. 그 내용을 보고서에 옮긴다.

공개판을 이 환경에서 돌리기 위해 고친 곳은 `skill/synthesis-report/patches/` 에 있다.
각 패치는 되돌릴 수 있고, 무엇을 왜 고쳤는지 파일 첫머리에 적혀 있다.
모델의 예측 논리는 고치지 않았다. 보고서에 이 사실을 밝힌다.

## 7. 문체 수정

문체나 서술을 고쳐야 하면 보고서 본문을 손대지 말고 이 지침을 고친 뒤 새 세션에서 다시 생성한다.
