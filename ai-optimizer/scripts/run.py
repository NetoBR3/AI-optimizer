"""Runs the eval: each task goes to the Claude command line and is graded by check.py.

Usage: python run.py <label> [trials=3] [task-id ...]
Writes results/<date>_<label>.json and prints the scoreboard.
Tasks run in the person's working folder, with their CLAUDE.md and memory,
with read-only tools and no connectors. The eval cannot send, publish, buy or delete.

Environment variables:
  EVAL_DATA     folder with tasks.json and results/ (default: ~/claude-eval)
  EVAL_DIR      folder where the person works (default: home folder)
  EVAL_DIRS     extra folders the eval may read, separated by ";"
  EVAL_EFFORT   effort level (low, medium, high...)
  EVAL_EXTRA    extra options for `claude`, e.g. "--model sonnet"
  EVAL_SETTINGS extra settings file, to test a variation (e.g. one plugin off)
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from check import check

# kept outside the skill folder, so the skill can be updated without losing tasks or results
DATA = Path(os.environ.get("EVAL_DATA", Path.home() / "claude-eval"))
WORK_DIR = Path(os.environ.get("EVAL_DIR", Path.home()))
BASE = ["claude", "-p", "--output-format", "json", "--no-session-persistence",
        "--tools", "Read,Grep,Glob", "--strict-mcp-config"]
for p in filter(None, os.environ.get("EVAL_DIRS", "").split(";")):
    BASE += ["--add-dir", p]
if os.environ.get("EVAL_EFFORT"):
    BASE += ["--effort", os.environ["EVAL_EFFORT"]]
if os.environ.get("EVAL_EXTRA"):
    BASE += os.environ["EVAL_EXTRA"].split()
if os.environ.get("EVAL_SETTINGS"):
    BASE += ["--settings", os.environ["EVAL_SETTINGS"]]


def run(task):
    try:
        r = subprocess.run(BASE, input=task["prompt"], capture_output=True, text=True,
                           encoding="utf-8", cwd=WORK_DIR, timeout=300)
        d = json.loads(r.stdout)
        if d.get("is_error"):  # expired login or rate limit: not the task's fault
            raise RuntimeError(d.get("result"))
    except Exception as e:  # a lost trial counts as a failure; it does not stop the eval
        return {"id": task["id"], "passed": False, "failures": [f"execution: {e}"], "text": ""}
    text = d.get("result") or ""
    u = d.get("usage", {})
    failures = check(text, task)
    return {"id": task["id"], "passed": not failures, "failures": failures, "text": text,
            "turns": d.get("num_turns"), "cost_usd": d.get("total_cost_usd"),
            "seconds": round((d.get("duration_ms") or 0) / 1000),
            "input_tokens": sum(u.get(k, 0) or 0 for k in
                                ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")),
            "output_tokens": u.get("output_tokens")}


def main():
    label = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    only = set(sys.argv[3:])
    tasks = json.loads((DATA / "tasks.json").read_text(encoding="utf-8"))
    tasks = [t for t in tasks if not only or t["id"] in only]
    with ThreadPoolExecutor(4) as pool:
        res = list(pool.map(run, [t for t in tasks for _ in range(k)]))

    rows = []
    for t in tasks:
        mine = [r for r in res if r["id"] == t["id"]]
        rows.append((t["id"], sum(r["passed"] for r in mine), len(mine)))
    total = len(res)
    summary = {
        "label": label, "when": datetime.now().isoformat(timespec="minutes"),
        "trials_per_task": k,
        "pass_pct": round(100 * sum(a for _, a, _ in rows) / total, 1),
        "tasks_always_right": sum(a == n for _, a, n in rows),
        "tasks": len(rows),
        "cost_usd": round(sum(r.get("cost_usd") or 0 for r in res), 2),
        "avg_input_tokens": round(sum(r.get("input_tokens") or 0 for r in res) / total),
        "avg_output_tokens": round(sum(r.get("output_tokens") or 0 for r in res) / total),
        "avg_turns": round(sum(r.get("turns") or 0 for r in res) / total, 1),
    }
    os.makedirs(DATA / "results", exist_ok=True)
    name = DATA / "results" / f"{datetime.now():%Y-%m-%d_%H%M}_{label}.json"
    name.write_text(json.dumps({"summary": summary, "trials": res}, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    for i, a, n in rows:
        print(f"{a}/{n}  {i}")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print(name)


if __name__ == "__main__":
    main()
