"""바로논문 교차 점검: 다른 AI(Codex·Gemini)에게 좁은 질문을 따로 맡긴다.

- 허용된 파일(연구 폴더의 자료/·원고/)만 임시 폴더에 input.md 하나로 모아, 그 폴더에서 읽기 전용으로 돌린다.
- 두 AI는 서로의 답을 보지 않는다(각자 따로, 동시에).
- 없는 AI는 건너뛴다. 하나라도 돌면 AI사용기록.md에 한 줄 남긴다.

사용:
  python cross_check.py detect
  python cross_check.py run --kind design --root 연구/<주제> --inputs 자료/02_RQ대응표.md 자료/02_연구세팅.md [--timeout 600]
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ALLOWED_DIRS = ("자료", "원고")
BLOCKED_PARTS = ("원자료", "raw", "분석")  # 경로 조각에 들어 있기만 해도 막음(대소문자 무시)
ALLOWED_EXT = (".md", ".txt")

COMMON = (
    "현재 폴더의 input.md만 읽으세요. 칭찬·요약은 쓰지 마세요. "
    "확실하지 않은 문헌은 '문헌 확인 필요'라고 쓰고 지어내지 마세요. 결과는 한국어 표 하나로.\n\n"
)
PROMPTS = {
    "gaps": COMMON + "연구 대상·맥락, 방법, 이론, 분야 간 네 갈래로 빠진 빈틈을 최대 5개 찾으세요. "
                     "표: 갈래 | 빈틈 | 왜 빈틈인가 | 확인할 검색어",
    "design": COMMON + "심사위원으로서 이 연구 설계의 타당도 위협 3가지와 각각의 대안 설명을 쓰세요. "
                       "표: 위협 | 왜 문제인가 | 대안 설명 | 설계로 막는 법",
    "final": COMMON + "오류만 찾으세요: 숫자 불일치, 본문 인용과 참고문헌 불일치, RQ 문장 불일치, 논리 비약. "
                      "문체 의견은 쓰지 마세요. 표: 위치 | 종류 | 무엇이 틀렸나 | 근거 문장",
}


def detect_reviewers():
    """쓸 수 있는 AI의 실행 명령(앞부분). 없으면 None."""
    codex = shutil.which("codex")
    agy = shutil.which("agy")
    if not agy:
        for name in ("agy.exe", "agy"):
            p = Path.home() / ".gemini" / "bin" / name
            if p.exists():
                agy = str(p)
                break
    return {"codex": [codex] if codex else None, "gemini": [agy] if agy else None}


def build_prompt(kind):
    return PROMPTS[kind]


def check_inputs(root, inputs):
    root = Path(root).resolve()
    out = []
    for rel in inputs:
        p = (root / rel).resolve()
        try:
            parts = p.relative_to(root).parts
        except ValueError:
            raise ValueError(f"연구 폴더 밖의 파일은 보낼 수 없어요: {rel}")
        if not parts or parts[0] not in ALLOWED_DIRS:
            raise ValueError(f"자료/·원고/ 안의 파일만 보낼 수 있어요: {rel}")
        if any(b in part.casefold() for part in parts for b in BLOCKED_PARTS):
            raise ValueError(f"원자료·분석 파일은 보내지 않아요: {rel}")
        if p.suffix.lower() not in ALLOWED_EXT:
            raise ValueError(f"글 파일(.md·.txt)만 보낼 수 있어요: {rel}")
        if not p.is_file():
            raise ValueError(f"파일이 없어요: {rel}")
        out.append(p)
    return out


def build_command(name, base, workdir, prompt, out_file, timeout):
    if name == "codex":
        return base + ["exec", "--sandbox", "read-only", "--skip-git-repo-check",
                       "-C", str(workdir), "-o", str(out_file), "-"]
    return base + ["-p", prompt, "--mode", "plan", "--sandbox", "--output-format", "text",
                   "--print-timeout", f"{timeout}s"]


def _kill_tree(proc):
    """시간 한도를 넘긴 AI를 자식·손자 프로세스까지 끈다(npm .cmd 껍데기 아래 node 포함)."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True, timeout=30)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        proc.communicate(timeout=5)
    except (subprocess.TimeoutExpired, ValueError, OSError):
        pass


def run_reviewer(name, cmd, workdir, prompt, out_file, timeout):
    out_file = Path(out_file)
    start = time.time()
    res = {"status": "ok", "file": str(out_file), "seconds": 0.0, "error": None}
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    try:
        proc = subprocess.Popen(cmd, cwd=str(workdir), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **kw)
        try:
            stdout, stderr = proc.communicate(prompt, timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_tree(proc)
            res["status"] = "timeout"
        else:
            if not out_file.exists() or not out_file.read_text(encoding="utf-8", errors="replace").strip():
                out_file.write_text(stdout or "", encoding="utf-8")
            if proc.returncode != 0:
                res["status"] = "error"
                res["error"] = (stderr or "")[-500:]
    except OSError as e:
        res["status"] = "error"
        res["error"] = str(e)
    res["seconds"] = round(time.time() - start, 1)
    return res


def append_ai_log(root, kind, names):
    log = Path(root) / "AI사용기록.md"
    if not log.exists():
        log.write_text("# AI 사용 기록\n\n| 날짜 | 작업 | 도구 | AI가 한 일 | 사람이 확인한 것 |\n|---|---|---|---|---|\n",
                       encoding="utf-8")
    today = datetime.date.today().isoformat()
    with log.open("a", encoding="utf-8") as f:
        f.write(f"| {today} | 교차 점검({kind}) | {', '.join(names)} | 지적 목록 작성 | (원문 확인 뒤 채움) |\n")
    return log


def run(kind, root, inputs, timeout=600, reviewers=None):
    root = Path(root)
    prompt = build_prompt(kind)
    files = check_inputs(root, inputs)
    if reviewers is None:
        reviewers = detect_reviewers()
    out_dir = root / "자료" / "교차점검"
    result = {"kind": kind, "reviewers": {}, "log": None}
    active = {n: b for n, b in reviewers.items() if b}
    for n, b in reviewers.items():
        if not b:
            result["reviewers"][n] = {"status": "skipped"}
    if not active:
        return result
    out_dir.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="baro_cross_"))
    try:
        body = []
        for p in files:
            rel = p.relative_to(root.resolve()).as_posix()
            body.append(f"# 파일: {rel}\n\n" + p.read_text(encoding="utf-8", errors="replace"))
        (work / "input.md").write_text("\n\n".join(body), encoding="utf-8")
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(active)) as ex:
            futs = {}
            for n, base in active.items():
                out_file = out_dir / f"{kind}_{n}.md"
                if out_file.exists():
                    out_file.unlink()
                cmd = build_command(n, base, work, prompt, out_file, timeout)
                futs[n] = ex.submit(run_reviewer, n, cmd, work, prompt, out_file, timeout)
            for n, fut in futs.items():
                result["reviewers"][n] = fut.result()
    finally:
        shutil.rmtree(work, ignore_errors=True)
    ran = [n for n, r in result["reviewers"].items() if r.get("status") == "ok"]
    if ran:
        result["log"] = str(append_ai_log(root, kind, ran))
    return result


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("detect")
    r = sub.add_parser("run")
    r.add_argument("--kind", required=True, choices=sorted(PROMPTS))
    r.add_argument("--root", required=True)
    r.add_argument("--inputs", nargs="+", required=True)
    r.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    if a.cmd == "detect":
        out = {n: bool(v) for n, v in detect_reviewers().items()}
    else:
        try:
            out = run(a.kind, a.root, a.inputs, a.timeout)
        except ValueError as e:
            out = {"error": str(e)}
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
