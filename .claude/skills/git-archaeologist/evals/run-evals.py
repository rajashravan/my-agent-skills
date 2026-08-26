#!/usr/bin/env python3
"""Run the git-archaeologist eval suite.

Each run is a separate `claude -p` invocation, which starts with a clean
context. Both configurations get identical --allowedTools so the only variable
is whether the skill is present.

The workspace MUST live outside the skills repo: project skills load from
.claude/skills/ in every parent directory up to the repo root, so a workspace
inside the repo silently contaminates the without_skill baseline.

Usage:
  ./run-evals.py --workspace <dir> [--iteration 1] [--only NAME] [--config with|without]
"""
import argparse, json, pathlib, subprocess, sys, time

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
# "Skill" is required: without it, invoking the skill is itself a blocked
# tool call and the run silently degrades into a baseline.
ALLOWED = ["Bash(git *)", "Read", "Glob", "Grep", "Skill"]


def run_one(prompt, cwd, add_dir, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--allowedTools", *ALLOWED]
    if add_dir:
        cmd += ["--add-dir", str(add_dir)]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    wall_ms = int((time.time() - t0) * 1000)

    if proc.returncode != 0:
        (out_dir / "error.txt").write_text(proc.stderr or proc.stdout)
        return None
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        (out_dir / "error.txt").write_text(proc.stdout[:4000])
        return None

    (out_dir / "outputs").mkdir(exist_ok=True)
    (out_dir / "outputs" / "report.md").write_text(data.get("result", ""))
    u = data.get("usage", {})
    timing = {
        "total_tokens": sum(u.get(k, 0) for k in
                            ("input_tokens", "output_tokens",
                             "cache_creation_input_tokens", "cache_read_input_tokens")),
        "duration_ms": data.get("duration_ms", wall_ms),
        "cost_usd": data.get("total_cost_usd"),
        "num_turns": data.get("num_turns"),
    }
    (out_dir / "timing.json").write_text(json.dumps(timing, indent=2))
    return timing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--iteration", type=int, default=1)
    ap.add_argument("--only", help="run a single eval by name")
    ap.add_argument("--config", choices=["with", "without"], help="run only one configuration")
    args = ap.parse_args()

    ws = pathlib.Path(args.workspace).resolve()
    skill_config = ws / "skill-config"
    fixtures = ws / "fixtures"
    for p in (skill_config, fixtures):
        if not p.is_dir():
            sys.exit(f"missing {p} — see workspace setup in README")

    spec = json.loads((SKILL_DIR / "evals" / "evals.json").read_text())
    evals = [e for e in spec["evals"] if not args.only or e["name"] == args.only]
    if not evals:
        sys.exit(f"no eval named {args.only}")

    configs = [("with_skill", skill_config), ("without_skill", None)]
    if args.config:
        configs = [c for c in configs if c[0].startswith(args.config)]

    root = ws / f"iteration-{args.iteration}"
    for ev in evals:
        fixture = fixtures / pathlib.Path(ev["files"][0]).name
        if not fixture.is_dir():
            print(f"  SKIP {ev['name']}: fixture {fixture} not found"); continue
        for label, add_dir in configs:
            out = root / f"eval-{ev['name']}" / label
            print(f"  {ev['name']:<18} {label:<14} ... ", end="", flush=True)
            t = run_one(ev["prompt"], fixture, add_dir, out)
            print(f"{t['total_tokens']:>7} tok  {t['duration_ms']/1000:>5.1f}s  "
                  f"${t['cost_usd']:.3f}" if t else "FAILED (see error.txt)")
    print(f"\nresults: {root}")


if __name__ == "__main__":
    main()
