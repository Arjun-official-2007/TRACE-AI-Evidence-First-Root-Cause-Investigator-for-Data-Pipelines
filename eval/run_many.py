"""Multi-seed evaluation runner for TRACE AI."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.run_eval import run_all
from simulator.generate import ALL_FAULTS, make_incident

SEEDS = (2000, 2100, 2200)


def generate_cases(seed: int, root: str | Path) -> tuple[Path, Path]:
    base = Path(root) / f"seed_{seed}"
    cases_dir, answers_dir = base / "cases", base / "answers"
    answers_dir.mkdir(parents=True, exist_ok=True)
    for idx, fault in enumerate(ALL_FAULTS):
        name = f"case_{idx + 1:02d}_{fault}"
        answer = make_incident(fault, seed + idx, cases_dir / name)
        (answers_dir / f"{name}.json").write_text(json.dumps(answer, indent=2), encoding="utf-8")
    return cases_dir, answers_dir


def count_model_errors(out_root: str | Path) -> int:
    errors = 0
    for trace in Path(out_root).glob("*/trace.json"):
        calls = json.loads(trace.read_text(encoding="utf-8")).get("usage", {}).get("calls", [])
        errors += sum(1 for c in calls if c.get("status", "").startswith("error"))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pause", type=float, default=60.0)
    parser.add_argument("--root", default="eval/many")
    args = parser.parse_args()

    rows, errors = [], 0
    for seed in SEEDS:
        cases_dir, answers_dir = generate_cases(seed, args.root)
        out_root = Path(args.root) / f"outputs_{seed}"
        print(f"Running seed {seed}...", flush=True)
        for row in run_all(cases_dir, answers_dir, out_root=out_root, pause=args.pause):
            rows.append({**row, "seed": seed})
        errors += count_model_errors(out_root)

    keys = ("detection_ok", "status_ok", "domain_ok", "root_cause_ok")
    summary = {
        "total_cases": len(rows),
        **{k: sum(1 for r in rows if r[k]) for k in keys},
        "wrong_but_confident": sum(1 for r in rows if r["wrong_but_confident"]),
        "model_errors": errors,
        "misses": [r for r in rows if not all(r[k] for k in keys)],
    }
    Path("eval/summary_many.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "misses"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())