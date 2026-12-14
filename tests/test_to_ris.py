import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "start" / "scripts"))
import to_ris  # noqa: E402

HEAD = "| 저자(연도) | 제목 | 학술지 | DOI/ID | 찾은 DB | 확인 | 대상·방법(초록 기준) | 핵심 한 줄 |\n|---|---|---|---|---|---|---|---|\n"


def row(author="강두봉·이승민 (2021)", title="초등 디지털 리터러시", journal="교육정보미디어연구",
        did="10.1234/abc", verdict="확인됨(DOI)"):
    return f"| {author} | {title} | {journal} | {did} | KCI | {verdict} | 초등 | 한 줄 |\n"


def lines(ris, tag):
    return [l[6:] for l in ris.splitlines() if l.startswith(tag + "  - ")]


class ToRisTest(unittest.TestCase):
    def test_only_verified_rows(self):
        md = HEAD + row() + row(title="못 찾은 논문", verdict="찾지 못함(인용 전 원문 확인 필요)") \
            + row(title="비슷한 논문", verdict="비슷한 논문 있음(사람이 확인 필요)")
        out = [to_ris.row_to_ris(r) for r in to_ris.parse_table(md)]
        self.assertEqual(len([o for o in out if o]), 1)

    def test_author_cell_variants(self):
        r = to_ris.row_to_ris(to_ris.parse_table(HEAD + row())[0])
        self.assertEqual(lines(r, "AU"), ["강두봉", "이승민"])
        self.assertEqual(lines(r, "PY"), ["2021"])
        r = to_ris.row_to_ris(to_ris.parse_table(HEAD + row(author="Kim, J., & Lee, S. (2020)"))[0])
        self.assertEqual(lines(r, "AU"), ["Kim, J.", "Lee, S."])
        r = to_ris.row_to_ris(to_ris.parse_table(HEAD + row(author="Smith et al. (2019)"))[0])
        self.assertEqual(lines(r, "AU"), ["Smith"])
        self.assertEqual(lines(r, "PY"), ["2019"])
        r = to_ris.row_to_ris(to_ris.parse_table(HEAD + row(author="홍길동"))[0])
        self.assertEqual(lines(r, "PY"), [])
        self.assertEqual(lines(r, "AU"), ["홍길동"])

    def test_doi_and_kci_id(self):
        r = to_ris.row_to_ris(to_ris.parse_table(HEAD + row())[0])
        self.assertEqual(lines(r, "DO"), ["10.1234/abc"])
        self.assertEqual(lines(r, "TY"), ["JOUR"])
        self.assertEqual(lines(r, "TI"), ["초등 디지털 리터러시"])
        self.assertEqual(lines(r, "JO"), ["교육정보미디어연구"])
        r = to_ris.row_to_ris(to_ris.parse_table(HEAD + row(did="ART002712345"))[0])
        self.assertEqual(lines(r, "UR"), ["https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002712345"])
        self.assertEqual(lines(r, "DO"), [])

    def test_reads_every_reference_table(self):
        md = "## 요약\n| 검색어 | 건수 |\n|---|---|\n| 디지털 | 3 |\n\n## 국내\n" + HEAD + row(title="A") \
            + "\n## 국외\n" + HEAD + row(title="B")
        titles = [r["제목"] for r in to_ris.parse_table(md)]
        self.assertEqual(titles, ["A", "B"])

    def test_author_cell_more_variants(self):
        def au(cell):
            return lines(to_ris.row_to_ris(to_ris.parse_table(HEAD + row(author=cell))[0]), "AU")
        self.assertEqual(au("Kim, J., Lee, S., & Park, H. (2020)"), ["Kim, J.", "Lee, S.", "Park, H."])
        self.assertEqual(au("강두봉, 이승민 (2021)"), ["강두봉", "이승민"])
        self.assertEqual(au("김철수 외 (2020)"), ["김철수"])

    def test_doi_variants(self):
        for did in ("doi:10.1234/abc", "http://doi.org/10.1234/abc", "https://dx.doi.org/10.1234/abc"):
            r = to_ris.row_to_ris(to_ris.parse_table(HEAD + row(did=did))[0])
            self.assertEqual(lines(r, "DO"), ["10.1234/abc"], did)

    def test_no_table(self):
        self.assertEqual(to_ris.parse_table("# 제목\n\n표 없음"), [])


if __name__ == "__main__":
    unittest.main()
