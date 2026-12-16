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
- `conditions.json` 의 `for_yield_model` 과 `yield_results.json` 의 `condition_components_used`
  에는 성분마다 출처가 적혀 있다(`source_by_component`). 예측 조건과 학습 기본값을 섞어 쓴 경우
  **조건 전부를 모델이 골랐다고 적지 않는다.** 어느 성분이 기본값인지 밝힌다.
- `synthex_summary.json` 의 `status` 가 `partial` 이면 경로가 나오지 않은 것이다.
  전략 문장은 인용해도 되지만, 그것을 SynthEx 가 설계한 '경로' 라고 적지 않는다.
- ASKCOS 응답에는 `model_version` 이 v1 인 것과 v2 인 것이 섞일 수 있다.
  단계마다 어느 판의 답인지 밝힌다. 두 판이 다른 답을 내면 그 사실 자체를 적는다.

## 5. 보고서

`report/` 에 최대 20쪽의 DOCX 또는 PDF 로 저장한다. 아래를 모두 담는다.

1. 표적 물질을 고른 이유 — `targets.json` 의 `why_selected` 를 근거로 쓴다.
2. 합성경로 — 단계별 반응식, 선택 규칙과 그 이유, 다루지 않은 후보 경로.
3. 반응조건 — 시약·역할·양·온도. 출처 모델을 단계마다 밝힌다.
4. 산출율 — 적용 가능한 단계와 적용 범위 밖인 단계를 나누어 적는다.
5. 모델의 성능과 한계 — 검증 수치와 **실패한 것**을 함께 적는다.
6. 추가 분석 — MOPAC, EPI Suite, 하네스 비교.

그림과 표마다 원본 상대경로와 단계 번호를 밝힌다. 캡션은 `figures/captions.json` 을 따른다.
구조 그림 없이 경로를 설명하지 않는다.

다 쓰고 나면 파일 경로, 쪽수, 핵심 수치를 다시 확인한다.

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
