#!/usr/bin/env python3
"""Aggregate graded eval results into benchmark.json and print a comparison.

Reads grading.json and timing.json under an iteration directory and reports
pass rate, tokens, duration, and cost per configuration, plus the delta.

Usage:
  ./aggregate.py --workspace <dir> [--iteration 1]
"""
import argparse, json, pathlib, statistics, sys

CONFIGS = ("with_skill", "without_skill")


def stat(xs):
    if not xs:
        return None
    return {"mean": round(statistics.mean(xs), 3),
            "stddev": round(statistics.stdev(xs), 3) if len(xs) > 1 else 0.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--iteration", type=int, default=1)
    args = ap.parse_args()

    root = pathlib.Path(args.workspace).resolve() / f"iteration-{args.iteration}"
    if not root.is_dir():
        sys.exit(f"no such iteration: {root}")

    acc = {c: {"pass_rate": [], "tokens": [], "seconds": [], "cost": []} for c in CONFIGS}
    rows = []
    for eval_dir in sorted(root.glob("eval-*")):
        row = {"eval": eval_dir.name[len("eval-"):]}
        for c in CONFIGS:
            d = eval_dir / c
            g = d / "grading.json"
            t = d / "timing.json"
            if g.is_file():
                s = json.loads(g.read_text())["summary"]
                acc[c]["pass_rate"].append(s["pass_rate"])
                row[c] = f"{s['passed']}/{s['total']}"
            else:
                row[c] = "ungraded"
            if t.is_file():
                ti = json.loads(t.read_text())
                acc[c]["tokens"].append(ti.get("total_tokens") or 0)
                acc[c]["seconds"].append((ti.get("duration_ms") or 0) / 1000)
                if ti.get("cost_usd") is not None:
                    acc[c]["cost"].append(ti["cost_usd"])
        rows.append(row)

    w = max([len(r["eval"]) for r in rows] + [4])
    print(f"\n{'eval'.ljust(w)}  {'with_skill':>12}  {'without_skill':>14}")
    print("-" * (w + 30))
    for r in rows:
        print(f"{r['eval'].ljust(w)}  {r['with_skill']:>12}  {r['without_skill']:>14}")

    summary = {c: {k: stat(v) for k, v in acc[c].items()} for c in CONFIGS}
    delta = {}
    for k in ("pass_rate", "tokens", "seconds", "cost"):
        a, b = summary["with_skill"].get(k), summary["without_skill"].get(k)
        if a and b:
            delta[k] = round(a["mean"] - b["mean"], 3)

    out = {"run_summary": summary, "delta": delta}
    (root / "benchmark.json").write_text(json.dumps(out, indent=2))

    print("\ndelta (with_skill − without_skill):")
    for k, v in delta.items():
        print(f"  {k:<10} {v:+}")
    if not acc["with_skill"]["pass_rate"]:
        print("\n  (no grading.json yet — run ./grade.py first for pass rates)")
    print(f"\nwrote {root/'benchmark.json'}")


if __name__ == "__main__":
    main()
