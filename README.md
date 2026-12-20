# 합성경로·반응조건·산출율 예측 스킬

물질 정보를 넣으면 합성경로를 탐색하고, 반응조건과 산출율을 예측한 뒤,
그 결과만을 근거로 보고서를 쓰는 opencode 스킬이다.

- 스킬 본체: `skill/synthesis-report/SKILL.md`
- 하네스별 거울 사본: `.opencode/skills/`, `.agents/skills/`, `.claude/skills/`
  (본체를 고치면 `python skill/sync_mirrors.py` 로 맞춘다. `--check` 로 어긋났는지 본다)
- 어느 하네스로 열어도 읽히는 지시: `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`
- 실행 스크립트: `skill/synthesis-report/scripts/`
- 실행 결과(원본과 요약): `experiment/`
- 보고서: `report/`

보고서를 쓰는 모델은 **Solar Pro 4** 다. 스킬이 `experiment/` 의 실측 파일을 읽고 보고서를 만든다.


## 0. 스킬을 불러 보고서 만들기

이 저장소를 받은 뒤 아래 한 가지만 하면 보고서가 나온다.

```
git clone https://github.com/iuniion3287-web/organic
cd organic
opencode run -m upstage/solar-pro4 "synthesis-report 스킬을 읽고, 그 지침대로 보고서를 써라"
```

**주소만 주고 불러도 된다.** 스킬이 맨 먼저 `s00_bootstrap.py` 를 받아 돌린다.
그 스크립트가 저장소를 받고, **보고서 쓰는 일은 저장소 안에서 도는 새 회차에 넘긴다.**

```
opencode run -m upstage/solar-pro4 "https://github.com/iuniion3287-web/organic skill 사용해서 보고서 만들어라"
```

빈 자리에서 시작하면 한 회차 안에 클론하고 아홉 절을 쓰고 워드로 내보내고 쪽수를 세는
일을 다 해야 하는데, 그 분량이 한 회차에 쓸 수 있는 양을 넘긴다. 빈 폴더에서 주소만 주고
돌린 회차를 여섯 번 재어 보니 매번 다른 자리에서 중간에 끝났다. 그래서 바깥 회차는 받는
일만 하고, 글 쓰는 분량은 새 회차에 온전히 넘긴다. 저장소 안에서 시작한 회차는 한 번에 끝났다.

스킬 파일만 있고 저장소가 없는 자리에서 불러도 되기는 한다. 스킬이 맨 먼저 저장소가
있는지 보고, 없으면 스스로 `git clone` 한 뒤 그 안에서 일한다. `git` 이 깔려 있고 망이
열려 있으면 된다. 받지 못하면 보고서를 쓰지 않고 그 사실을 알린다.

다만 **그 길은 한 번에 끝나지 않는 적이 많았다.** 빈 폴더에서 주소만 주고 부른 회차를
여섯 번 재어 보니, 클론하고 설정을 보고 아홉 절을 쓰고 워드로 내보내고 쪽수를 세는 일이
한 번에 쓸 수 있는 분량을 넘겨, 매번 다른 자리에서 중간에 끝났다. 걸린 자리는 그때마다
막았지만, 할 일이 많다는 것 자체는 남는다. 저장소 안에서 부른 회차는 한 번에 끝났다.

그러니 저장소를 먼저 받아 두고 그 안에서 부른다. 두 줄 더 치는 대신 한 번에 끝난다.

필요한 것은 `git`, 인터넷, 파이썬, 그리고 PDF 로 내보낼 **마이크로소프트 워드나
LibreOffice 둘 중 하나**다. 워드가 없으면 LibreOffice 로 내보낸다. 둘 다 없으면
`report/report.docx` 까지 만들고 멈추면서 알려 준다.

`experiment/` 아래에 여섯 모델의 실행 결과가 이미 들어 있어, 모델을 다시 돌리지
않아도 보고서가 만들어진다. 결과는 `report/report.pdf` 다. 워드 파일은 PDF 를 만들기 위한 중간 산출물이라
`experiment/report_build/` 에 들어간다.

### 다른 컴퓨터에서 받았을 때

어디에 클론해도 된다. 스크립트가 제 파일 위치에서 저장소 루트를 거꾸로 찾으므로
경로를 고칠 것이 없다. 저장소 루트에서 실행하기만 하면 된다.

`config.json` 에 이 저장소를 만든 컴퓨터의 절대경로가 적혀 있는데, **보고서를 쓰는 데는
쓰이지 않는다.** 보고서는 `experiment/` 아래 이미 저장된 결과 파일(JSON)만 읽어서 쓴다.
`config.json` 의 경로는 여섯 모델을 **처음부터 다시 돌릴 때만** 필요하다.
그때는 각자 환경에 맞게 고쳐야 한다.

한 가지만 예외다. `paths.report_copy_to` 는 다 만든 PDF 를 저장소 밖에 한 벌 더 두는 자리이고,
이 저장소에는 만든 사람의 바탕화면이 적혀 있다. 받는 사람의 컴퓨터에는 그 폴더가 없으므로
사본을 두지 않고 건너뛴다. **보고서 생성은 그대로 끝나고 `report/report.pdf` 가 나온다.**
사본이 필요하면 그 항목을 제 바탕화면으로 고치고, 필요 없으면 `""` 로 비워 둔다.

### 스킬 파일이 보고서로 변환돼 나올 때

`SKILL.md` 의 목차(`0. 모델 설정`, `3. 근거 파일`, `4. 수치를 읽는 규칙` …)가 그대로 적힌
PDF 가 나오면, 모델이 스킬을 '따라야 할 지시' 가 아니라 '변환할 문서' 로 읽은 것이다.
보고서가 아니다. 아래처럼 다시 시킨다.

```
synthesis-report 스킬을 읽고 그 지침을 따라 report/report.md 에 보고서를 새로 써라.
SKILL.md 자체를 변환하지 마라. 보고서의 절 제목은 스킬 5절에 적힌 아홉 줄을 쓴다.
```

제대로 된 보고서라면 `## 1. 표적 물질 선정` 으로 시작하고 `## 9. 참고문헌` 으로 끝난다.
`0. 모델 설정` 이나 `4. 수치를 읽는 규칙` 이 보이면 스킬 문서를 베낀 것이다.

### 스킬이 잡히지 않을 때

하네스가 `synthesis-report` 대신 다른 보고서 작성 스킬을 고르는 일이 있다.
'보고서 써줘' 라는 말에 범용 스킬이 먼저 잡히기 때문이다. 그러면 이 저장소의
실행 결과를 읽지 않고 내용을 지어낸 보고서가 나온다.

**스킬 이름을 분명히 불러 준다.**

```
opencode run -m upstage/solar-pro4 "synthesis-report 스킬을 읽고 그 지침대로 보고서를 써라. 다른 보고서 작성 스킬을 쓰지 마라."
```

pi 와 feynman 은 `/skill:synthesis-report` 로 직접 부를 수 있다.

**'보고서 써줘' 라고만 하지 않는다.** 그 말만으로는 범용 스킬이 먼저 잡힌다. 실제로
`docx-report-writer` 가 잡혀, 표지가 붙고 그림이 둘뿐인 15쪽 문서가 그 스킬 폴더 안에
만들어진 일이 있었다. 이 저장소의 `experiment/` 를 읽지 않았으니 구조 그림도 수율도
들어갈 수 없다.

제대로 됐는지는 **그림 수로 금방 안다.** 나온 PDF 에 구조 그림이 일곱 장 있어야 한다.
표지가 있거나 그림이 두세 장이면 다른 스킬이 만든 것이다.

```
python -c "import re,sys;d=open(sys.argv[1],'rb').read();print('그림', len(re.findall(rb'/Subtype\s*/Image',d)),'장')" report/report.pdf
```

### 제대로 됐는지 보는 법

보고서에 아래 수치가 있으면 이 저장소의 결과를 읽고 쓴 것이다. 없으면
실행 결과를 읽지 않고 지어낸 것이므로 다시 돌려야 한다.

| 확인할 수치 | 어디에 |
|---|---|
| 수율 60.58% / 76.05% | 4절 보르티옥세틴 2단계 |
| 검증 R² 0.9852 (DRFP) | 4절 모델 검증 |
| 피페라진 녹는점 106.0°C | 6절 EPI Suite |
| 경로 447건 (셀레콕시브) | 2절 |

## 1. 설정

`config.json` 이 이 저장소에서 고쳐야 하는 유일한 파일이다.
각 항목은 환경변수 `ORGANIC_<KEY>` 로도 덮어쓸 수 있다. 비밀키는 여기에 적지 않는다.

| 항목 | 내용 |
|---|---|
| `aizynth_config` | AiZynthFinder 공개 데이터의 `config.yml` |
| `mopac_exe` | MOPAC 실행 파일 |
| `rxn_yields_repo` | rxn_yields 저장소 |
| `yieldbert_checkpoint` | Yield-BERT 체크포인트 (`FullCV_01_split_2768/checkpoint-1730-epoch-10`) |
| `drfp_xgb_model` | DRFP 용 XGBoost 모델 |
| `doyle_xlsx` | Dreher & Doyle 원본 엑셀. Yield-BERT 출력을 %로 되돌리는 데 반드시 필요하다 |
| `parrot_repo` | Parrot 저장소 |
| `parrot_python` | Parrot 전용 파이썬 |
| `context_recommender_repo` | ASKCOS context_recommender 저장소 |
| `report_copy_to` | 다 만든 PDF 를 저장소 밖에 한 벌 더 둘 자리. 폴더를 적으면 그 안에 `report.pdf` 로 둔다. **비워 두면 두지 않는다.** 그 폴더가 없으면 건너뛰고 보고서 생성은 그대로 끝난다 |

## 2. 파이썬 환경이 두 개인 이유

한 환경에 다 넣으려 했으나 되지 않았다. 기록해 둔다.

- `aizynthfinder` 는 `rdkit<2024`, `numpy<2` 를 요구한다.
- 같은 환경의 `pyarrow` 최신판은 `numpy>=2` 를 요구한다. `pyarrow` 를 낮추면 import 중 프로세스가 죽었다.
- 그래서 **경로 탐색용**과 **분석·보고서용** 환경을 나눈다. 결과 파일은 JSON 으로 주고받으므로 섞이지 않는다.

### 경로 탐색용 (`s1_route.py`)

```
conda create -y -n organic-route -c conda-forge python=3.12
conda run -n organic-route pip install aizynthfinder
```

### 분석·보고서용 (나머지 전부)

```
conda create -y -n organic -c conda-forge python=3.11
conda run -n organic pip install torch --index-url https://download.pytorch.org/whl/cpu
conda run -n organic pip install -r requirements.txt
```

### MOPAC

```
conda create -y -n mopac -c conda-forge mopac
```

설치가 맞는지 먼저 확인한다. 수업 예제인 아세트산의 O-H pKa 가 나와야 한다.

```
python skill/synthesis-report/scripts/s5_mopac.py --validate
```

### 윈도우에서 주의할 점

- `s1_route.py` 는 `aizynthfinder` 보다 `onnxruntime` 을 먼저 import 한다.
  순서를 바꾸면 파이썬이 아무 메시지 없이 종료코드 139 로 죽는다. 스크립트에 그 순서가 들어 있다.
- `conda` 가 `~/.conda/environments.txt` 를 cp949 로 읽다가 한글 경로에서 깨진다.
  환경을 만들기 전에 `PYTHONUTF8=1` 을 준다.
- AiZynthFinder 공개 데이터 다운로드가 조용히 끊겨 파일이 잘려 받아질 수 있다.
  받은 뒤 크기를 확인한다. `uspto_model.onnx` 는 91,518,243 바이트다.

## 3. 모델 자산 받기

```
python -m aizynthfinder.tools.download_public_data <받을 폴더>     # 경로 탐색
sh scripts/download_trained_models.sh                              # ASKCOS 조건 추천
python preprocess_script/download_data.py                          # Parrot
```

Yield-BERT 와 DRFP 의 가중치는 각 저장소를 clone 하면 함께 들어 있다.

## 4. 실행

```
python skill/synthesis-report/scripts/s1_route.py vortioxetine --iterations 500 --select cn_coupling --seed 42
python skill/synthesis-report/scripts/s2_conditions.py vortioxetine
python skill/synthesis-report/scripts/s3_yield.py  vortioxetine
python skill/synthesis-report/scripts/s4_depict.py vortioxetine
python skill/synthesis-report/scripts/s5_mopac.py  vortioxetine
python skill/synthesis-report/scripts/s7_synthex.py vortioxetine --no-completion
python skill/synthesis-report/scripts/s14_geom3d.py vortioxetine
```

`celecoxib` 도 같은 순서로 돌린다.
`s14_geom3d.py` 는 `s5_mopac.py` 가 최적화한 구조를 읽어 반응 자리의 3차원 접근성을
잰다. 모델을 새로 돌리지 않으므로 몇 초면 끝나고, 반드시 `s5_mopac.py` 뒤에 돌린다.
각 단계는 `experiment/<표적키>/manifest.json` 에 성공·실패를 남긴다.

### 사람 손이 필요한 단계

`s6_episuite.py` 는 두 번에 나눠 돌린다. EPI Suite 는 웹에서만 조회할 수 있고
SMILES 입력도 일괄 조회도 받지 않기 때문이다.

```
python skill/synthesis-report/scripts/s6_episuite.py vortioxetine --template
```

나온 `experiment/<표적키>/episuite_lookup.csv` 를 https://episuite.dev 에서
CAS 번호나 이름으로 찾아 녹는점·끓는점 칸을 채운다. 실측값이 있으면 실측을 쓰고,
어느 모델이 낸 값인지 `mp_source`, `bp_source` 에 적는다.

**`name_ko` 칸도 함께 채운다.** 보고서가 쓰는 물질 이름이 이 칸에서만 나온다. 비워 두면
보고서를 쓰는 모델이 SMILES 를 눈대중으로 읽어 이름을 지어낸다. `Sc1ccccc1Br` 을
'2-브로모싸이오펜' 이라고 적은 회차가 있었다. 황이 고리 안에 든 싸이오펜과 고리에 붙은
벤젠싸이올은 다른 물질이다. 같은 칸의 `name_en` 을 한글로 옮겨 적으면 된다.

그다음:

```
python skill/synthesis-report/scripts/s6_episuite.py vortioxetine
```

CAS 번호는 스크립트가 채우지 않는다. 틀린 CAS 는 조용히 다른 물질의 물성을 가져온다.

### 하네스 비교

```
python skill/synthesis-report/scripts/s8_harness.py --harness opencode pi
```

같은 `SKILL.md` 와 같은 실험 결과, 같은 LLM(Solar Pro 4)을 두고 하네스만 바꾼다.
결과는 `experiment/harness_compare/harness_comparison.json`.

보고서 생성은 opencode 에서 Solar Pro 4 로 스킬을 불러 실행한다.

## 5. 예측 모델 출처

| 역할 | 모델 | 저장소 |
|---|---|---|
| 합성경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성경로 | SynthEx (submission 브랜치) | https://github.com/schwallergroup/synthex |
| 반응조건 | ASKCOS v2 context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 반응조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 산출율 | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP | https://github.com/reymond-group/drfp |

## 6. 검증

재구현이 원래 모델과 같은 값을 내는지 먼저 확인한 뒤에 표적 분자에 썼다.

```
python skill/synthesis-report/scripts/validate_yield_models.py --n 5000
python skill/synthesis-report/scripts/s5_mopac.py --validate
```

결과는 `experiment/yield_validation/` 과 `experiment/mopac_validation/` 에 있다.

## 7. 제출물

- `report/report.pdf` — 최종 보고서. **제출하는 파일은 이것 하나다.** 18쪽.
  어느 기기에서 열어도 쪽수가 같다. 워드는 글꼴과 프린터 설정에 따라 두세 쪽 달라진다.
- `experiment/report_build/` — 보고서 원고(report.md), PDF, 쪽수 기록.
  워드 파일이 어떤 글에서 나왔는지 확인할 때 본다.
- `experiment/harness_compare/` — 하네스별 생성 결과. 같은 스킬로 돌린 회차들이다.
