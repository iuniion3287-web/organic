"""10단계 · 보고서를 DOCX 로 바꾼다

제출 형식이 DOCX 또는 PDF 이고 최대 20쪽이다. 하네스가 쓴 `report/report.md` 를
워드 문서로 옮긴다. 글은 바꾸지 않는다. 옮겨 담기만 한다.

문체나 내용을 고쳐야 하면 이 스크립트가 아니라 SKILL.md 를 고치고 다시 생성한다.
사람이 보고서 본문을 직접 손대지 않는 것이 이 과제의 조건이다.

사용: python s10_docx.py [--source report/report.md] [--out report/report.docx]
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    REPO_ROOT,
    append_manifest,
    rel,
    run_record,
)

IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")

# 서식 값. 읽기 편한 쪽으로 잡는다.
# 쪽수가 제한을 넘으면 그때 그림 크기와 줄간격을 줄인다.
# 글자 크기 11pt 는 제출 규정이라 쪽수를 맞추려고 건드리지 않는다.
#
# 워드로 열어 본 쪽수는 내보낸 PDF 보다 한 쪽쯤 많다. 워드는 화면에 띄울 때
# 프린터 설정을 따라 줄을 다시 나누기 때문이다. 제출하는 것은 DOCX 이므로
# 워드가 세는 쪽수가 기준이다. PDF 가 18쪽 안에 들어오게 잡아 한 쪽 여유를 둔다.
IMAGE_WIDTH_INCHES = 3.6   # 구조식이 또렷하게 보이는 크기
MARGIN_CM = 2.0          # 워드 기본값은 2.54cm
BODY_FONT_PT = 10.0        # 분량을 맞추기 위해 11 에서 줄였다. 사용자가 허락한 값이다
LINE_SPACING = 1.10        # 읽기 편한 값
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\s*\|?[\s:|-]+\|[\s:|-]*$")


def split_table_row(line: str) -> list[str]:
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def add_image(doc, path_text: str, caption: str, base: Path) -> bool:
    """그림을 넣는다. 파일이 없으면 넣지 않고 그 사실을 본문에 적는다."""
    from docx.shared import Inches

    candidate = (base / path_text).resolve() if not Path(path_text).is_absolute() else Path(path_text)
    if not candidate.is_file():
        doc.add_paragraph(f"[그림 파일을 찾지 못했다: {path_text}]")
        return False
    try:
        doc.add_picture(str(candidate), width=Inches(IMAGE_WIDTH_INCHES))
    except Exception as e:  # 손상된 그림 파일
        doc.add_paragraph(f"[그림을 넣지 못했다: {path_text} — {type(e).__name__}]")
        return False
    if caption:
        p = doc.add_paragraph(caption)
        p.style = doc.styles["Caption"] if "Caption" in [s.name for s in doc.styles] else p.style
    return True


def apply_layout(doc) -> None:
    """여백과 본문 글꼴, 줄간격을 정한다. 내용이 아니라 지면 쓰임새만 바꾼다."""
    from docx.shared import Cm, Pt
    from docx.enum.text import WD_LINE_SPACING

    for section in doc.sections:
        section.top_margin = Cm(MARGIN_CM)
        section.bottom_margin = Cm(MARGIN_CM)
        section.left_margin = Cm(MARGIN_CM)
        section.right_margin = Cm(MARGIN_CM)

    style = doc.styles["Normal"]
    style.font.size = Pt(BODY_FONT_PT)
    pf = style.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = LINE_SPACING
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)


# 절마다 이만큼은 써야 한다. 지침의 예산표와 같은 값이다.
# 점수가 걸린 절(2·3·4 합성 정보 다양성, 6 추가 점수)을 두껍게, 걸리지 않은 절
# (7 재현 방법, 9 참고문헌)을 얇게 잡았다. 7절에 4,360자를 쓴 회차가 있었는데
# 그 글자는 점수가 되지 않는다.
# 짧게 쓰고 끝내는 일이 되풀이돼서, 글로 적는 대신 여기서 검사한다.
#
# 6절은 추가 점수 항목 넷(MOPAC, EPI Suite, 하네스 비교, 3차원 접근성)을 담는다.
# 셋만 담았을 때 7,686자가 나왔으므로, 넷째 항목의 표와 해설만큼 올려 잡았다.
SECTION_MIN = {
    "1": 2200, "2": 5000, "3": 4400, "4": 4600, "5": 2400,
    "6": 9000, "7": 1000, "8": 3000, "9": 2400,
}
# 절마다 이만큼까지다. 지침의 예산표 최대 칸과 같은 값이다.
# 넘었다고 멈추지는 않는다. 제출 조건은 글자 수가 아니라 20쪽이고, 그 판정은
# s11_pages.py 가 내보낸 PDF 를 세어 한다. 여기서는 어느 절이 부푼 것인지 알려만 준다.
SECTION_MAX = {
    "1": 2600, "2": 5400, "3": 4800, "4": 5000, "5": 2800,
    "6": 9800, "7": 1800, "8": 3400, "9": 2600,
}
FIGURE_MIN = 7

# 상한을 한 자라도 넘으면 멈추는 절. 나머지 절은 넘어도 알리기만 한다.
# 왜 이 둘인가는 아래 '점수가 걸리지 않은 절' 을 가리는 자리에 적어 두었다.
# s12_trim.py 도 이 목록을 읽는다. 멈추게 하는 절은 봐주는 여유 없이 줄여야 하기
# 때문이다. 7절이 52자 넘친 채로 줄이기가 '할 일 없다' 고 끝난 회차가 있었다.
BLOCKING_SECTIONS = ("7", "9")

# 문서 맨 위의 제목. 지침 '절 제목은 이 모양 그대로 쓴다' 에 적힌 것과 같은 줄이다.
# 회차마다 제목을 새로 지으면 같은 스킬로 만든 보고서인지 가릴 수 없다. 실제로
# '합성 경로·반응조건·산출율 예측 보고서' 로 줄여 쓴 회차가 있었다.
DOC_TITLE = "합성경로·반응조건·산출율 예측 모델 평가 보고서"

# 이 스킬이 갖추어 둔 것 말고 보고서를 만들거나 검사하려고 새로 만든 파일이다.
# 받는 사람에게는 없는 파일이고, 루트에 돌릴 수 있어 보이는 파일이 여럿이면
# 어느 것이 진짜인지 흐려진다. 검사는 이 스크립트가 한다.
KNOWN_ROOT_SCRIPTS = {"s00_bootstrap.py"}

# 지침에서만 쓰는 말이다. 보고서에 그대로 실리면 읽는 사람이 모르는 말이 된다.
# 사람이 보고서 글을 고쳐 지웠더니 다시 생성할 때 그대로 되살아나서, 여기서 검사한다.
# (낱말, 대신 쓸 말) — 지침 '지침 문장을 보고서에 옮기지 않는다' 의 표와 같은 값이다.
INTERNAL_TERMS = [
    (r"표적키", "표적 이름, 또는 물질 이름 그대로"),
    (r"experiment/<[^>]+>/", "자리를 채운 실제 경로 (experiment/vortioxetine/…)"),
    (r"근거 파일", "실행 결과 파일"),
    (r"예산표", "쓰지 않는다"),
    (r"최[소대] 분량", "관측값으로 적는다. 글자 수는 기준이 아니라 센 값이다"),
    (r"(지침|스킬)이? ?정한 \d+절", "그 절을 가리키지 말고 내용을 직접 적는다"),
    (r"(지침|스킬) \d+절", "그 절을 가리키지 말고 내용을 직접 적는다"),
]

# 글 쓰는 너에게 하는 말이지, 보고서를 읽는 사람에게 하는 말이 아니다. 지침의 문장을
# 그대로 옮겨 적으면 보고서가 '무엇을 적어야 하는가' 를 설명하기 시작한다. 읽는 사람은
# 적어야 할 것이 아니라 적힌 것을 보러 왔다. 실제로 한 회차의 6절이 '이 절은 추가 점수
# 항목이다. … 보라고 적고 넘어가면 그 항목은 0 점이다' 로 시작했다. 5절은 '실패를 뺀
# 보고서는 틀린 보고서다' 로, 8절은 '앞 절의 수치를 되풀이하지 말고' 로 시작했다. 셋 다
# 지침에 적힌 문장이고 보고서에는 자리가 없다.
#
# 절이 무엇을 담는지 밝히지 않는다. 절 제목이 이미 그 일을 한다. 할 일을 적지 말고
# 그 일을 한 결과를 적는다.
#
# (낱말, 대신 쓸 말)
WRITER_DIRECTIONS = [
    (r"이 절(은|에서는)", "절이 무엇을 담는지 밝히지 말고 내용으로 바로 들어간다"),
    (r"앞의? 절들?은", "앞 절을 가리키지 말고 그 결과를 다시 쓴다"),
    (r"적는 자리(였다|다)", "쓰지 않는다. 무엇을 적는 자리인지는 읽는 사람의 일이 아니다"),
    (r"추가 점수 항목", "쓰지 않는다. 배점을 보고서에 적지 않는다"),
    (r"그 항목은 0 ?점", "쓰지 않는다. 배점을 보고서에 적지 않는다"),
    (r"읽는 사람은 보고서를", "쓰지 않는다"),
    (r"(모두 )?본문에 적는다", "쓰지 않는다. 적으라는 말 대신 그 내용을 적는다"),
    (r"본문으?로 옮겨 적는다", "쓰지 않는다. 적으라는 말 대신 그 수치를 적는다"),
    (r"실패를 뺀 보고서", "쓰지 않는다. 실패를 적되 적는 까닭은 밝히지 않는다"),
    (r"되풀이하지 말고", "쓰지 않는다"),
    (r"지어낸 수치", "모델이 내놓지 않은 값이라고 적는다"),
    (r"견주지 않는다", "두 값은 정의가 달라 견줄 수 없다"),
    (r"결론 내지 않는다", "한 회차만으로는 결론을 내릴 수 없다"),
    (r"[가-힣A-Za-z)\]]+(으)?로 적는다", "'~이다' 또는 '~로 분류했다' 로 쓴다"),
    (r"수치를 적는다", "그 수치를 적는다"),
]


# 6절이 담아야 하는 추가 점수 항목 넷. 분량만 세면 항목 하나를 통째로 빠뜨려도 통과한다.
# 실제로 제출한 회차의 6절은 항목 셋만 담고도 7,770자여서 분량 문턱을 120자 차이로
# 넘었다. 그래서 항목마다 그 항목이 실제로 쓰였는지를 따로 본다.
#
# (이름, 그 항목이 쓰였다면 반드시 있을 말들, 어느 파일에서 가져오는가)
# 안쪽 묶음은 '이 가운데 하나라도' 다. 바깥 묶음은 '모두' 다.
SECTION6_ITEMS = [
    ("MOPAC 양자계산",
     [(r"MOPAC",), (r"HOMO",),
      (r"생성열|열형성|생성 ?엔탈피|heat[ _]of[ _]formation",)],
     "experiment/<표적>/mopac_results.json"),
    ("EPI Suite 물성과 상태",
     [(r"EPI ?Suite",), (r"녹는점",), (r"끓는점",)],
     "experiment/<표적>/episuite.json"),
    ("하네스 비교",
     [(r"하네스|harness",), (r"opencode",), (r"\bpi\b|feynman",)],
     "experiment/harness_compare/harness_comparison.json"),
    ("반응 자리의 3차원 접근성",
     [(r"%Vbur|묻힌 부피|buried[ _]volume",),
      (r"접근 표면적|드러난 표면적|SASA|accessible[ _]surface",),
      (r"\d+\.\d+\s*(Å²|A2|제곱옹스트롬)",)],
     "experiment/<표적>/geom3d.json"),
]


def check_section6_items(section_text):
    """6절에 추가 점수 항목 넷이 다 쓰였는지 본다. 빠진 항목의 이름을 돌려준다."""
    import re as _re

    missing = []
    for name, groups, source in SECTION6_ITEMS:
        absent = [g for g in groups
                  if not any(_re.search(p, section_text) for p in g)]
        if absent:
            missing.append((name, source))
    return missing


def check_personal_paths(text):
    """보고서에 개인 절대경로가 남았으면 어느 줄인지 모아 돌려준다.

    받는 사람의 기계에는 없는 자리다. 경로를 보고서에 적어야 할 때는 저장소 기준
    상대경로로 적는다. 프로그램 자리는 `config.json` 의 `paths` 항목이 담당한다고만
    적고 실제 자리는 적지 않는다.

    슬래시 방향을 둘 다 본다. `C:\\Users` 만 찾던 검사를 `C:/Users/...` 로 적은 회차가
    그대로 지나간 일이 있었다.
    """
    import re as _re

    pattern = _re.compile(r"[A-Za-z]:[\\/]+(Users|사용자)[\\/]+[^\s`'\")\]]+")
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in pattern.finditer(line):
            found.append((n, m.group(0)))
    return found


def check_route_names(text, repo_root):
    """경로에 나오는 물질의 이름이 보고서에 실제로 쓰였는지 본다.

    이름은 `episuite_lookup.csv` 의 `name_ko` 칸에서만 가져온다. 그 이름이 보고서에
    한 번도 없으면, 보고서가 그 물질을 다른 이름으로 부르고 있다는 뜻이다. SMILES 를
    눈대중으로 읽어 `Sc1ccccc1Br` 을 '2-브로모싸이오펜' 이라고 적은 회차가 있었다.
    SMILES 는 맞는데 이름만 틀려서, 보고서를 읽어서는 어느 물질인지 알 수 없었다.

    돌려주는 것은 (표적, 단계, 자리, 있어야 할 이름) 의 목록이다.
    """
    import csv as _csv

    missing = []
    for sheet in sorted((repo_root / "experiment").glob("*/episuite_lookup.csv")):
        key = sheet.parent.name
        try:
            with sheet.open(encoding="utf-8-sig", newline="") as f:
                rows = list(_csv.DictReader(f))
        except OSError:
            continue
        for r in rows:
            name = (r.get("name_ko") or "").strip()
            step = (r.get("step") or "?").strip()
            role = (r.get("role") or "?").strip()
            if not name:
                missing.append((key, step, role, "(name_ko 칸이 비어 있다)"))
                continue
            if name in text:
                continue
            # 중간체를 'N단계 생성물' 이라고만 부르는 것은 틀린 이름이 아니다. 반응물은
            # 다르다. 플라스크에 무엇을 넣는지가 이름으로만 전해지므로 이름을 적어야 한다.
            if "product" in role.lower() and f"{step}단계 생성물" in text:
                continue
            missing.append((key, step, role, name))
    return missing


def check_writer_directions(text):
    """지침이 글 쓰는 쪽에 한 말이 보고서에 남았으면 어느 줄인지 모아 돌려준다.

    7절은 재현 절차를 적는 자리다. 거기서는 받는 사람에게 '무엇을 한다' 고 이르는 것이
    그 절의 내용이므로 검사하지 않는다.
    """
    import re as _re

    found = []
    in_repro = False
    for n, line in enumerate(text.splitlines(), 1):
        if _re.match(r"##\s*(\d)\.", line):
            in_repro = line.lstrip("# ").startswith("7.")
        if in_repro:
            continue
        for pattern, instead in WRITER_DIRECTIONS:
            m = _re.search(pattern, line)
            if m:
                found.append((n, m.group(0), instead))
    return sorted(found)


TOTAL_MAX = 40000   # 본문 합계 상한. 넘으면 멈춘다. 워드로 내보내 쪽수를 세기 전에 잡는
                    # 편이 싸다. 실측으로 60,512자가 24쪽, 43,082자도 24쪽이었다.
                    # 41,611자는 꼭 20쪽이었다. 제한과 같아 한 줄만 늘어도 넘친다.
                    # 35,989자가 18쪽이었으니 한 쪽에 2,800자쯤이다. 40,000자면 19쪽대에
                    # 머문다. 절별 상한의 합(38,200자)보다 조금 높게 두었다.
TOTAL_MIN = 30000   # 본문 합계. 절별 최소의 합(32,500)보다 조금 낮게 두어, 절 사이에
                    # 분량이 달리 나뉘어도 통과하게 한다. 실측으로 35,033자가 18쪽이었다.


def check_internal_terms(text):
    """지침 내부 용어가 보고서에 남았으면 어느 줄인지 모아 돌려준다."""
    import re as _re

    found = []
    for pattern, instead in INTERNAL_TERMS:
        for n, line in enumerate(text.splitlines(), 1):
            m = _re.search(pattern, line)
            if m:
                found.append((n, m.group(0), instead))
    return sorted(found)


def check_substance(text, source):
    """보고서가 너무 짧거나, 그림이 모자라거나, 지침 용어가 남으면 멈춘다."""
    import re as _re
    parts = _re.split(r"^(##\s*(\d)\.[^\n]*)$", text, flags=_re.M)
    sizes = {}
    bodies = {}
    for i in range(1, len(parts), 3):
        sizes[parts[i + 1]] = len(parts[i + 2].strip())
        bodies[parts[i + 1]] = parts[i + 2]

    figures = text.count("![")
    total = sum(sizes.values())

    # 최소에 조금 못 미치는 것으로는 멈추지 않는다. 86자 모자란 절 하나를 채우려고
    # 다시 쓰다가 회차가 끝난 일이 있었다. 한 절이 눈에 띄게 비었거나 합계가 모자랄 때만
    # 멈춘다. 쪽수가 모자라는지는 합계가 말해 준다.
    TOLERANCE = 0.85
    short = [(n, sizes.get(n, 0), lo) for n, lo in sorted(SECTION_MIN.items())
             if sizes.get(n, 0) < lo * TOLERANCE]
    near = [(n, sizes.get(n, 0), lo) for n, lo in sorted(SECTION_MIN.items())
            if lo * TOLERANCE <= sizes.get(n, 0) < lo]
    if near:
        print("최소에 조금 못 미치는 절 (멈추지 않는다. 이대로 둬도 된다):", file=sys.stderr)
        for n, got, lo in near:
            print(f"    {n}절: {got:,}자 (최소 {lo:,}자)", file=sys.stderr)

    problems = []
    if short:
        problems.append("분량이 눈에 띄게 모자란 절:")
        for n, got, lo in short:
            problems.append(f"    {n}절: {got:,}자 (최소 {lo:,}자, {lo - got:,}자 모자람)")
    if total < TOTAL_MIN:
        problems.append(
            f"  본문 합계가 {total:,}자다. {TOTAL_MIN:,}자는 넘겨야 쪽수가 찬다."
        )
    if total > TOTAL_MAX:
        problems.append(
            f"  본문 합계가 {total:,}자다. {TOTAL_MAX:,}자를 넘으면 20쪽에 들어가지 않는다.\n"
            "    손으로 문단을 고쳐 줄이지 말고 아래를 먼저 돌린다.\n"
            "      python skill/synthesis-report/scripts/s12_trim.py\n"
            "    그 스크립트가 절 하나씩 줄여 준다. 그다음 이 스크립트를 다시 돌린다."
        )
    if figures < FIGURE_MIN:
        problems.append(f"  그림이 {figures}장이다. {FIGURE_MIN}장을 모두 넣어야 한다.")

    title = ""
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    if title != DOC_TITLE:
        problems.append(
            "맨 위의 제목이 정해진 줄과 다르다."
            + (f" 지금: '{title}'" if title else " 제목 줄이 없다.")
            + f"\n    이 한 줄로 고친다 → # {DOC_TITLE}"
        )

    leaked = check_internal_terms(text)
    if leaked:
        problems.append("보고서에 남은 지침 용어:")
        for n, word, instead in leaked:
            problems.append(f"    {n}째 줄 '{word}' → {instead}")

    if "6" in bodies:
        missing = check_section6_items(bodies["6"])
        if missing:
            problems.append(
                "6절에 빠진 추가 점수 항목 (분량은 찼어도 항목이 없으면 그 점수는 없다):"
            )
            for name, item_source in missing:
                problems.append(f"    {name} — {item_source} 의 수치를 본문에 옮긴다")

    paths = check_personal_paths(text)
    if paths:
        problems.append("개인 절대경로가 보고서에 남았다. 받는 사람의 기계에는 없는 자리다:")
        for n, hit in paths:
            problems.append(f"    {n}째 줄 '{hit}'")
        problems.append(
            "    저장소 기준 상대경로로 적거나, 프로그램 자리는 config.json 의 paths 가"
            " 담당한다고만 적는다."
        )

    wrong_names = check_route_names(text, REPO_ROOT)
    if wrong_names:
        problems.append(
            "경로 물질의 이름이 보고서에 없다. 다른 이름으로 부르고 있는 것이다:"
        )
        for key, step, role, name in wrong_names:
            problems.append(f"    {key} {step}단계 {role} → '{name}' 이라고 적는다")
        problems.append(
            "    물질 이름은 experiment/<표적>/episuite_lookup.csv 의 name_ko 칸에서"
            " 가져온다. SMILES 를 보고 이름을 짓지 않는다."
        )

    directed = check_writer_directions(text)
    if directed:
        problems.append(
            "글 쓰는 쪽에 한 말이 보고서에 남았다. 읽는 사람에게는 할 말이 아니다:"
        )
        for n, word, instead in directed:
            problems.append(f"    {n}째 줄 '{word}' → {instead}")

    stray = sorted(p.name for p in REPO_ROOT.glob("*.py")
                   if p.name not in KNOWN_ROOT_SCRIPTS)
    if stray:
        print("네가 만든 것으로 보이는 파일이 저장소 루트에 있다 (멈추지는 않는다):",
              file=sys.stderr)
        for name in stray:
            print(f"    {name}", file=sys.stderr)
        print("    보고서를 만들거나 검사하는 일은 이 스크립트가 한다. 지우고 넘어간다.",
              file=sys.stderr)

    over = [(n, sizes.get(n, 0), hi) for n, hi in sorted(SECTION_MAX.items())
            if sizes.get(n, 0) > hi]
    if over:
        print("예산을 넘은 절 (멈추지는 않는다. 20쪽 판정은 s11_pages.py 가 한다):",
              file=sys.stderr)
        for n, got, hi in over:
            print(f"    {n}절: {got:,}자 (최대 {hi:,}자, {got - hi:,}자 넘음)", file=sys.stderr)

    # 7절(재현 방법)과 9절(참고문헌)은 걸린 점수가 없다. 그런데도 부풀면 쪽수만 먹고,
    # 점수가 걸린 절을 줄여야 20쪽에 맞게 된다. 그래서 이 두 절만 상한을 넘으면 멈춘다.
    # 7절에 4,360자를 쓴 회차와 3,064자를 쓴 회차가 있었고, 뒤엣것이 20쪽을 꽉 채웠다.
    bloated = [(n, sizes.get(n, 0), SECTION_MAX[n]) for n in BLOCKING_SECTIONS
               if sizes.get(n, 0) > SECTION_MAX[n]]
    if bloated:
        problems.append("점수가 걸리지 않은 절이 예산을 넘었다. 쪽수만 먹는다:")
        for n, got, hi in bloated:
            problems.append(f"    {n}절: {got:,}자 (최대 {hi:,}자, {got - hi:,}자 넘음)")
        problems.append(
            "    7절은 환경과 실행 순서만, 9절은 실제로 쓴 출처만 적는다. 설명을 덧붙이지"
            " 않는다. 줄인 만큼을 점수가 걸린 2·3·4·6절에 쓴다."
        )

    if problems:
        raise MissingResource(
            f"{rel(source)} 는 아직 낼 수 있는 상태가 아니다. 본문 합계 {total:,}자.\n"
            + "\n".join("  " + x for x in problems)
            + "\n\n  빈 말로 늘리지 말고 데이터에 있는데 아직 안 쓴 것을 찾아 쓴다."
            "\n  모델끼리 갈린 자리, 실패한 회차, 조건을 바꿨을 때 결과가 움직인 폭,"
            "\n  수치가 무슨 뜻인지 덧붙이는 한 줄이다. 지침의 '분량이 모자랄 때' 를 본다."
        )


def convert(source: Path, out: Path) -> dict:
    try:
        from docx import Document
    except ImportError as e:
        raise MissingResource(
            "python-docx 가 없다. `pip install python-docx` 로 설치한다."
        ) from e

    if not source.is_file():
        raise MissingResource(
            f"보고서 원고가 없다: {rel(source)}\n"
            "하네스가 스킬을 따라 report/report.md 를 먼저 만들어야 한다."
        )

    text = source.read_text(encoding="utf-8")

    # 보고서가 아닌 문서를 변환하려는 것을 막는다.
    # 지침서나 README 를 그대로 PDF 로 바꿔 내놓은 일이 있었다. 그것은 보고서가 아니다.
    wrong_marks = [
        ("이 파일은 지시문이다", "지침서(SKILL.md)"),
        ("## 0. 모델 설정부터 맞춘다", "지침서(SKILL.md)"),
        ("## 4. 수치를 읽는 규칙", "지침서(SKILL.md)"),
        ("## 0. 스킬을 불러 보고서 만들기", "README.md"),
        ("## 2. 파이썬 환경이 두 개인 이유", "README.md"),
    ]
    for mark, what in wrong_marks:
        if mark in text:
            raise MissingResource(
                f"{rel(source)} 는 보고서가 아니라 {what} 로 보인다. "
                "거기 있는 글을 변환하지 않는다.\n"
                "보고서는 지침을 따라 report/report.md 에 새로 써야 한다. "
                "보고서라면 '## 1. 표적 물질 선정' 으로 시작해 '## 9. 참고문헌' 으로 끝난다."
            )

    # 보고서라면 정해진 절 제목이 있어야 한다
    if "## 1. 표적 물질 선정" not in text:
        raise MissingResource(
            f"{rel(source)} 에 '## 1. 표적 물질 선정' 이 없다. 보고서 형식이 아니다.\n"
            "지침 5절의 아홉 줄을 절 제목으로 써서 다시 쓴다."
        )

    check_substance(text, source)

    lines = text.splitlines()
    doc = Document()
    apply_layout(doc)
    base = REPO_ROOT

    images_ok = images_missing = tables = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        m = HEADING_RE.match(stripped)
        if m:
            level = min(len(m.group(1)), 4)
            doc.add_heading(m.group(2).strip(), level=level)
            i += 1
            continue

        # 표: 머리줄 다음에 구분줄이 오는 꼴만 표로 본다
        if stripped.startswith("|") and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1]):
            header = split_table_row(stripped)
            body = []
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                body.append(split_table_row(lines[j]))
                j += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            for c, text in enumerate(header):
                table.rows[0].cells[c].text = text
            for row in body:
                cells = table.add_row().cells
                for c in range(len(header)):
                    cells[c].text = row[c] if c < len(row) else ""
            tables += 1
            i = j
            continue

        img = IMAGE_RE.search(stripped)
        if img and stripped.startswith("!["):
            if add_image(doc, img.group(2).strip(), img.group(1).strip(), base):
                images_ok += 1
            else:
                images_missing += 1
            i += 1
            continue

        if stripped.startswith(("- ", "* ")):
            doc.add_paragraph(stripped[2:].strip(), style="List Bullet")
            i += 1
            continue
        if re.match(r"^\d+\.\s", stripped):
            doc.add_paragraph(re.sub(r"^\d+\.\s*", "", stripped), style="List Number")
            i += 1
            continue

        # 마크다운 강조 표시는 워드로 옮기면서 뗀다
        doc.add_paragraph(re.sub(r"\*\*|__|`", "", stripped))
        i += 1

    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))

    # 쪽수는 워드가 열 때 정해지므로 여기서는 어림만 한다.
    # 아래 상수는 s11_pages.py 가 워드로 실제로 센 값에 맞춰 보정했다.
    # 위 서식(여백 2.0cm, 본문 10.5pt, 그림 4.2인치)에서
    # 16,800자 + 그림 7 + 표 1 짜리 보고서가 본문 11pt 에서 워드 20쪽이었다.
    # 정확한 쪽수는 s11_pages.py 가 워드에게 직접 묻는다. 이 값은 그 전의 가늠일 뿐이다.
    body_chars = sum(len(p.text) for p in doc.paragraphs)
    # 한 쪽에 들어가는 본문 글자 수. 내보낸 PDF 두 판본에 맞춰 잡았다.
    #   22,458자 · 그림 7 · 표 1 -> 13쪽,  39,669자 · 그림 7 · 표 8 -> 19쪽
    # 두 점을 함께 맞추면 2,800자에 그림 0.5쪽, 표 0.2쪽이다. 긴 쪽이 19.3쪽으로 들어맞고
    # 짧은 쪽은 11.7쪽으로 조금 낮게 나온다. 950 으로 잡혀 있던 때는 쪽수가 두 배로 나와,
    # 20쪽 안에 드는 보고서에도 '초과' 가 떴고 그것을 보고 작업을 멈춘 회차가 있었다.
    # 이 값은 어디까지나 어림이고, 20쪽 판정은 s11_pages.py 가 내보낸 PDF 를 세어 한다.
    CHARS_PER_PAGE = 2800
    estimated_pages = round(body_chars / CHARS_PER_PAGE + images_ok * 0.5 + tables * 0.2, 1)

    return {
        "layout": {
            "image_width_inches": IMAGE_WIDTH_INCHES,
            "margin_cm": MARGIN_CM,
            "body_font_pt": BODY_FONT_PT,
            "line_spacing": LINE_SPACING,
            "note": "지면을 아끼려 정한 값이다. 보고서 본문은 바꾸지 않았다.",
        },
        "estimated_pages": estimated_pages,
        "page_limit": 20,
        "within_limit": estimated_pages <= 20,
        "page_note": "워드가 실제로 매기는 쪽수와 다를 수 있다. 제출 전에 직접 열어 확인한다.",
        "source": rel(source),
        "output": rel(out),
        "images_embedded": images_ok,
        "images_missing": images_missing,
        "tables": tables,
        "source_lines": len(lines),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="report/report.md")
    ap.add_argument("--out", default="report/report.docx")
    args = ap.parse_args()

    try:
        result = convert(REPO_ROOT / args.source, REPO_ROOT / args.out)
    except MissingResource as e:
        append_manifest("docx_conversion", run_record("s10_docx", status="failed", error=str(e)))
        print(f"중단: {e}", file=sys.stderr)
        return 1

    # 지난 회차의 PDF 를 치운다. 이 저장소는 report/report.pdf 를 품은 채로 받아지므로,
    # 클론한 자리에는 제출 파일이 이미 놓여 있다. 그것을 보고 'PDF 가 이미 있으니 다 됐다'
    # 며 변환을 건너뛴 회차가 있었다. 새 원고로 워드를 만든 이 시점부터는 그 PDF 가
    # 원고와 맞지 않으므로, 여기서 치워 s11_pages.py 가 새로 만들게 한다.
    stale_pdf = REPO_ROOT / "report" / "report.pdf"
    stale_note = None
    if stale_pdf.is_file():
        keep = REPO_ROOT / "experiment" / "report_build" / "report_previous.pdf"
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(stale_pdf), str(keep))
        stale_note = (
            f"지난 회차 PDF 를 {rel(keep)} 로 옮겼다. "
            "지금 report/report.pdf 는 없다. s11_pages.py 가 만든다."
        )
        result["previous_pdf_moved_to"] = rel(keep)

    append_manifest("docx_conversion", run_record("s10_docx", status="ok", **result))
    missing_note = f" (못 찾은 그림 {result['images_missing']}개)" if result["images_missing"] else ""
    print(f"DOCX 생성: {result['output']} · 그림 {result['images_embedded']}개"
          f"{missing_note} · 표 {result['tables']}개 · 약 {result['estimated_pages']}쪽(어림)")
    if not result["within_limit"]:
        print(f"20쪽을 넘을 수 있다 (어림 {result['estimated_pages']}쪽). 어림일 뿐이니 "
              "여기서 글을 깎지 말고, s11_pages.py 를 돌려 실제 쪽수를 먼저 본다.",
              file=sys.stderr)
    if stale_note:
        print(stale_note)
    if result["images_missing"]:
        print("그림을 못 찾았다면 보고서가 적은 경로가 저장소 루트 기준인지 확인한다.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
