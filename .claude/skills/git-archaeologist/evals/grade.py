#!/usr/bin/env python3
"""Grade eval outputs by hand. No agent involved.

Shows each report, then walks its assertions one at a time. You answer
p/f/s. Writes grading.json next to the report, in the documented format.

Assertions phrased as a word-count bound are measured automatically and
offered as a suggestion — you still confirm.

Usage:
  ./grade.py --workspace <dir> [--iteration 1] [--eval NAME] [--config with_skill]
"""
import argparse, json, pathlib, re, sys

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent


def auto_check(assertion, report):
    """Return (verdict, evidence) for mechanically checkable assertions, else None."""
    m = re.search(r"under (?:roughly |about )?(\d+) words", assertion, re.I)
    if m:
        limit, actual = int(m.group(1)), len(report.split())
        return actual <= limit, f"report is {actual} words (limit {limit})"
    return None


def grade_dir(d, ev):
    report_path = d / "outputs" / "report.md"
    if not report_path.is_file():
        return None
    report = report_path.read_text()

    print("\n" + "=" * 72)
    print(f"  {ev['name']}  /  {d.name}   ({len(report.split())} words)")
    print("=" * 72)
    print(report.strip())
    print("-" * 72)
    print(f"EXPECTED: {ev['expected_output']}\n")

    results = []
    for a in ev["assertions"]:
        auto = auto_check(a, report)
        hint = ""
        if auto is not None:
            hint = f"  [auto: {'PASS' if auto[0] else 'FAIL'} — {auto[1]}]"
        while True:
            ans = input(f"  {a}{hint}\n    [p]ass / [f]ail / [s]kip / [q]uit > ").strip().lower()
            if ans in ("p", "f", "s", "q", ""):
                break
        if ans == "q":
            sys.exit("stopped; nothing written for this directory")
        if ans == "s" or ans == "":
            continue
        passed = ans == "p"
        default_ev = auto[1] if auto else ""
        evidence = input(f"    evidence [{default_ev}]: ").strip() or default_ev
        results.append({"text": a, "passed": passed, "evidence": evidence})

    if not results:
        return None
    npass = sum(r["passed"] for r in results)
    out = {
        "assertion_results": results,
        "summary": {"passed": npass, "failed": len(results) - npass,
                    "total": len(results), "pass_rate": round(npass / len(results), 3)},
    }
    (d / "grading.json").write_text(json.dumps(out, indent=2))
    print(f"  → wrote {d/'grading.json'}  ({npass}/{len(results)})")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--iteration", type=int, default=1)
    ap.add_argument("--eval")
    ap.add_argument("--config", choices=["with_skill", "without_skill"])
    args = ap.parse_args()

    spec = json.loads((SKILL_DIR / "evals" / "evals.json").read_text())
    by_name = {e["name"]: e for e in spec["evals"]}
    root = pathlib.Path(args.workspace).resolve() / f"iteration-{args.iteration}"
    if not root.is_dir():
        sys.exit(f"no such iteration: {root}")

    for eval_dir in sorted(root.glob("eval-*")):
        name = eval_dir.name[len("eval-"):]
        if args.eval and name != args.eval:
            continue
        ev = by_name.get(name)
        if not ev:
            print(f"skipping {name}: not in evals.json"); continue
        for cfg in ("with_skill", "without_skill"):
            if args.config and cfg != args.config:
                continue
            grade_dir(eval_dir / cfg, ev)


if __name__ == "__main__":
    main()
