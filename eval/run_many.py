"""Multi-seed evaluation runner for TRACE AI (do not run automatically)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from eval.run_eval import run_all
from simulator.generate import ALL_FAULTS, make_incident

SEEDS = (2000, 2100, 2200)


def generate_cases(seed: int, root: str | Path) -> tuple[Path, Path]:
    """Generate one incident per fault in ALL_FAULTS under root/seed_<seed>."""
    base = Path(root) / f"seed_{seed}"
    cases_dir = base / "cases"
    answers_dir = base / "answers"
    cases_dir.mkdir(parents=True, exist_ok=True)
    answers_dir.mkdir(parents=True, exist_ok=True)

    for idx, fault in enumerate(ALL_FAULTS):
        case_name = f"case_{idx + 1:02d}_{fault}"
        make_incident(
            fault,
            cases_dir / case_name,
            answers_dir / f"{case_name}.json",
            seed=seed + idx,
        )
    return cases_dir, answers_dir


def count_model_errors(out_root: str | Path) -> int:
    """Count LLM calls in trace.json files whose status starts with 'error'."""
    root = Path(out_root)
    if not root.exists():
        return 0
    errors = 0
    for trace_file in root.glob("*/trace.json"):
        try:
            data = json.loads(trace_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        for call in data.get("calls", []):
            if isinstance(call, dict) and str(call.get("status", "")).startswith("error"):
                errors += 1
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Run TRACE AI evaluation across multiple seeds.")
    parser.add_argument("--pause", type=float, default=60.0, help="Seconds to pause between cases")
    parser.add_argument("--root", default="eval/many", help="Root directory for generated cases")
    args = parser.parse_args()

    all_rows: list[dict[str, Any]] = []
    misses: list[dict[str, Any]] = []
    total_model_errors = 0

    for seed in SEEDS:
        cases_dir, answers_dir = generate_cases(seed, args.root)
        out_root = Path(args.root) / f"outputs_{seed}"
        rows = run_all(cases_dir, answers_dir, out_root=out_root, pause=args.pause)
        for row in rows:
            row["seed"] = seed
            all_rows.append(row)
            if not all(
                row.get(k, True)
                for k in ("detected_ok", "status_ok", "domain_ok", "service_ok")
            ):
                misses.append(row)
        total_model_errors += count_model_errors(out_root)

    summary = {
        "seeds": list(SEEDS),
        "total_cases": len(all_rows),
        "total_misses": len(misses),
        "model_errors": total_model_errors,
        "misses": misses,
    }
    out_path = Path("eval/summary_many.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} ({len(all_rows)} cases, {len(misses)} misses, {total_model_errors} model errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
