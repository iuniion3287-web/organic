# 이 저장소에서 일하는 에이전트에게

이 저장소에서 '보고서를 만들어라' 는 말은 **`synthesis-report` 스킬로 합성 보고서를
만들라는 뜻이다.** 스킬 본체는 `skill/synthesis-report/SKILL.md` 다. 그것을 읽고 그 순서를
그대로 밟는다.

## 하지 말 것

- **다른 보고서 작성 스킬을 쓰지 않는다.** 범용 스킬(`docx-report-writer` 처럼
  `content.json` 을 채워 `build_report.py` 를 돌리는 식)은 이 저장소의 `experiment/` 아래
  실행 결과를 읽지 않는다. 그러면 구조 그림도 수율도 들어갈 수 없다. 실제로 그렇게 만들어진
  문서는 표지가 붙고 그림이 둘뿐이었다. 보고서가 아니다.
- **PDF 를 네 손으로 만들지 않는다.** `reportlab`, `fpdf`, `python-docx` 를 부르지 않는다.
  기본 글꼴에 한글 글자가 없어 모든 글자가 네모(□)로 찍힌다.
- **저장소 밖에 쓰지 않는다.** 바탕화면이나 스킬 폴더에 파일을 만들지 않는다.
- **파워셸에서 `&&` 로 명령을 잇지 않는다.** 윈도우 파워셸 5.1 에는 없는 문법이라 파서
  오류가 난다. `;` 를 쓰거나 한 줄씩 돌린다.

## 할 것

```
python skill/synthesis-report/scripts/s10_docx.py
python skill/synthesis-report/scripts/s11_pages.py
```

보고서 원고는 `report/report.md` 에 쓰고, 위 두 줄로 워드를 거쳐 PDF 를 만든다.
제출물은 `report/report.pdf` 하나다. 여섯 모델의 실행 결과는 `experiment/` 아래에 이미
있으므로 다시 돌리지 않는다.

## 제대로 됐는지 가리는 법

- 표지가 **없고**, `## 1. 표적 물질 선정` 으로 시작해 `## 9. 참고문헌` 으로 끝난다.
- 구조 그림이 **일곱 장** 본문 사이에 들어가 있다.
- 쪽수는 20쪽 이내이고, 그 수는 `s11_pages.py` 가 내놓은 값이다. 짐작해 적지 않는다.

```
python -c "import re,sys;d=open(sys.argv[1],'rb').read();print('그림', len(re.findall(rb'/Subtype\s*/Image',d)),'장')" report/report.pdf
```

일곱이 아니면 다른 스킬이 만든 것이다. 다시 한다.

자세한 것은 `README.md` 와 `skill/synthesis-report/SKILL.md` 에 있다.
