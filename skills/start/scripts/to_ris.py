"""문헌목록.md(lit-scout 문헌 표)에서 '확인됨' 문헌만 골라 Zotero로 가져올 RIS 파일을 만든다.

사용:
  python to_ris.py 연구/<주제>/자료/01_문헌/문헌목록.md -o 연구/<주제>/자료/01_문헌/문헌목록.ris
"""
import argparse
import json
import re
import sys
from pathlib import Path

KCI_URL = "https://www.kci.go.kr/kciportal/landing/article.kci?arti_id="


def _cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def parse_table(md):
    """문헌 표(머리줄에 '제목'과 '확인'이 있는 표)를 모두 읽어 dict 목록으로. 요약 표 등은 건너뜀."""
    lines = md.splitlines()
    rows = []
    i = 0
    while i < len(lines) - 1:
        if lines[i].strip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            head = _cells(lines[i])
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                if "제목" in head and "확인" in head:
                    cells = _cells(lines[j])
                    rows.append({h: (cells[k] if k < len(cells) else "") for k, h in enumerate(head)})
                j += 1
            i = j
        else:
            i += 1
    return rows


def _authors_year(cell):
    year = None
    m = re.search(r"\((\d{4})[a-z]?\)", cell)
    if m:
        year = m.group(1)
        cell = cell[:m.start()] + cell[m.end():]
    cell = re.sub(r"\bet al\.?", "", cell)
    cell = re.sub(r"\s*외\s*$", "", cell.strip()).strip().strip(",").strip()
    cell = re.sub(r",?\s*(?:&|\band\b)\s+", ", ", cell)
    if re.search(r"[·;]", cell):
        names = re.split(r"\s*[·;]\s*", cell)
    elif re.search(r"[A-Za-z]\.", cell):
        names = re.split(r"(?<=\.)\s*,\s*", cell)  # APA "Kim, J., Lee, S." → 이니셜 뒤 쉼표에서 나눔
    else:
        names = re.split(r"\s*,\s*", cell)
    return [n.strip().strip(",").strip() for n in names if n.strip().strip(",")], year


def row_to_ris(row):
    if not row.get("확인", "").startswith("확인됨"):
        return None
    authors, year = _authors_year(row.get("저자(연도)", ""))
    out = ["TY  - JOUR"]
    out += [f"AU  - {a}" for a in authors]
    if year:
        out.append(f"PY  - {year}")
    if row.get("제목"):
        out.append(f"TI  - {row['제목']}")
    if row.get("학술지"):
        out.append(f"JO  - {row['학술지']}")
    did = row.get("DOI/ID", "").strip()
    doi = re.search(r"10\.\d{4,9}/\S+", did)
    if doi:
        out.append(f"DO  - {doi.group(0)}")
    elif re.match(r"^ART\d+$", did):
        out.append(f"UR  - {KCI_URL}{did}")
    out.append("ER  - ")
    return "\r\n".join(out) + "\r\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    rows = parse_table(Path(a.md).read_text(encoding="utf-8"))
    recs, skipped = [], []
    for r in rows:
        ris = row_to_ris(r)
        if ris:
            recs.append(ris)
        else:
            skipped.append(r.get("제목", ""))
    Path(a.out).write_bytes("\r\n".join(recs).encode("utf-8"))
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({"written": len(recs), "skipped": len(skipped), "skipped_titles": skipped},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
