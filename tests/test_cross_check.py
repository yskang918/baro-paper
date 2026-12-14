import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "start" / "scripts"))
import cross_check  # noqa: E402


def make_root():
    root = Path(tempfile.mkdtemp())
    (root / "자료").mkdir()
    (root / "자료" / "원자료").mkdir()
    (root / "분석").mkdir()
    (root / "자료" / "02_RQ대응표.md").write_text("## RQ1. 시험 문장", encoding="utf-8")
    (root / "자료" / "원자료" / "a.md").write_text("학생 응답", encoding="utf-8")
    (root / "분석" / "a.md").write_text("분석", encoding="utf-8")
    (root / "분석" / "비밀.csv").write_text("이름,점수", encoding="utf-8")
    return root


def fake(code):
    return [sys.executable, "-c", "import sys; sys.stdout.reconfigure(encoding='utf-8'); " + code]


class CrossCheckTest(unittest.TestCase):
    def test_detect_returns_none_when_missing(self):
        home = Path(tempfile.mkdtemp())
        with mock.patch.object(cross_check.shutil, "which", return_value=None), \
             mock.patch.object(cross_check.Path, "home", return_value=home):
            self.assertEqual(cross_check.detect_reviewers(), {"codex": None, "gemini": None})

    def test_build_prompt_kinds(self):
        for kind in ("gaps", "design", "final"):
            self.assertIn("input.md", cross_check.build_prompt(kind))
        self.assertIn("타당도", cross_check.build_prompt("design"))
        self.assertIn("오류만", cross_check.build_prompt("final"))
        self.assertIn("빈틈", cross_check.build_prompt("gaps"))
        with self.assertRaises(KeyError):
            cross_check.build_prompt("nope")

    def test_check_inputs_rejects_outside_and_analysis(self):
        root = make_root()
        for bad in ("../x.md", "분석/a.md", "자료/원자료/a.md"):
            with self.assertRaises(ValueError, msg=bad):
                cross_check.check_inputs(root, [bad])
        ok = cross_check.check_inputs(root, ["자료/02_RQ대응표.md"])
        self.assertEqual(ok, [root / "자료" / "02_RQ대응표.md"])

    def test_check_inputs_blocks_variants_and_binary(self):
        root = make_root()
        for rel in ("자료/Raw/a.md", "자료/원자료_1차/a.md", "자료/raw_data/a.md", "자료/학생명단.xlsx"):
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x", encoding="utf-8")
            with self.assertRaises(ValueError, msg=rel):
                cross_check.check_inputs(root, [rel])

    @unittest.skipUnless(os.name == "nt", "Windows 전용: .cmd 껍데기 아래 손자 프로세스")
    def test_run_reviewer_timeout_kills_cmd_shim_tree(self):
        work = Path(tempfile.mkdtemp())
        shim = work / "slow.cmd"
        shim.write_text(f'@"{sys.executable}" -c "import time; time.sleep(8)"\r\n', encoding="utf-8")
        start = time.time()
        res = cross_check.run_reviewer("codex", [str(shim)], work, "질문", work / "o.md", 2)
        self.assertEqual(res["status"], "timeout")
        self.assertLess(time.time() - start, 6)

    def test_run_reviewer_ok(self):
        work = Path(tempfile.mkdtemp())
        out = work / "out.md"
        res = cross_check.run_reviewer("codex", fake("print('지적1')"), work, "질문", out, 30)
        self.assertEqual(res["status"], "ok")
        self.assertIn("지적1", out.read_text(encoding="utf-8"))

    def test_run_reviewer_timeout(self):
        work = Path(tempfile.mkdtemp())
        res = cross_check.run_reviewer("gemini", fake("import time; time.sleep(5)"), work, "질문", work / "o.md", 1)
        self.assertEqual(res["status"], "timeout")

    def test_run_with_no_reviewers_skips(self):
        root = make_root()
        res = cross_check.run("design", root, ["자료/02_RQ대응표.md"], reviewers={"codex": None, "gemini": None})
        self.assertEqual(res["reviewers"]["codex"]["status"], "skipped")
        self.assertEqual(res["reviewers"]["gemini"]["status"], "skipped")
        self.assertFalse((root / "AI사용기록.md").exists())

    def test_run_isolates_workdir_and_logs(self):
        root = make_root()
        lister = fake("import os; print(sorted(os.listdir('.')))")
        res = cross_check.run("design", root, ["자료/02_RQ대응표.md"], timeout=60,
                              reviewers={"codex": None, "gemini": lister})
        self.assertEqual(res["reviewers"]["gemini"]["status"], "ok")
        text = Path(res["reviewers"]["gemini"]["file"]).read_text(encoding="utf-8")
        self.assertIn("input.md", text)
        self.assertNotIn("비밀.csv", text)
        log = (root / "AI사용기록.md").read_text(encoding="utf-8")
        self.assertIn("교차 점검(design)", log)


if __name__ == "__main__":
    unittest.main()
