"""Weekly eval: runs the whole eval and compares it with the previous run.

Usage: python weekly.py            -> runs and compares
       python weekly.py --compare  -> only compares the last two runs (no cost)
Output: the last line starts with "NO DROP" or "DROP".
"""
import json
import os
import subprocess
import sys
from pathlib import Path

RES = Path(os.environ.get("EVAL_DATA", Path.home() / "claude-eval")) / "results"
# shortcut: with 3 trials per task, ~5% is noise; a drop smaller than LIMIT does not warn
LIMIT_POINTS = 6


def per_task(file):
    d = json.loads(file.read_text(encoding="utf-8"))
    t = {}
    for r in d["trials"]:
        a, n = t.get(r["id"], (0, 0))
        t[r["id"]] = (a + bool(r["passed"]), n + 1)
    return d["summary"]["pass_pct"], t


def compare(before, after):
    score_b, b = per_task(before)
    score_a, a = per_task(after)
    # a task that always passed and now always fails: a real break, not noise
    broken = [i for i in a if i in b and b[i][0] == b[i][1] and a[i][0] == 0]
    worse = sorted((i for i in a if i in b and a[i][0] < b[i][0]), key=lambda i: a[i][0] - b[i][0])
    if score_b - score_a >= LIMIT_POINTS or broken:
        return f"DROP: score {score_b}% -> {score_a}%. Worse tasks: {', '.join(broken or worse[:5])}."
    return f"NO DROP: score {score_b}% -> {score_a}%."


def _test():
    import tempfile

    def f(score, trials):
        p = Path(tempfile.mkstemp(suffix=".json")[1])
        p.write_text(json.dumps({"summary": {"pass_pct": score}, "trials": trials}), encoding="utf-8")
        return p
    good = [{"id": "x", "passed": True}] * 3 + [{"id": "y", "passed": True}] * 3
    bad = [{"id": "x", "passed": False}] * 3 + [{"id": "y", "passed": True}] * 3
    assert compare(f(90, good), f(88, good)).startswith("NO DROP")
    assert compare(f(90, good), f(80, good)).startswith("DROP")
    assert "x" in compare(f(90, good), f(89, bad))


if __name__ == "__main__":
    _test()
    if "--compare" not in sys.argv:
        subprocess.run([sys.executable, "run.py", "weekly", "3"], cwd=Path(__file__).parent, check=True,
                       stdout=subprocess.DEVNULL)
    runs = sorted(RES.glob("*_weekly.json"))
    if len(runs) < 2:
        print("NO DROP: first run, nothing to compare with.")
    else:
        print(compare(runs[-2], runs[-1]))
