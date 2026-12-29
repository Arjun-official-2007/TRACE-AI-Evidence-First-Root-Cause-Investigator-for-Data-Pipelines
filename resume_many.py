"""Finish a stopped eval.run_many: reuse finished cases, run only the rest."""
import json
import time
from pathlib import Path

from eval.run_eval import score
from eval.run_many import SEEDS, count_model_errors, generate_cases
from trace_ai.cli import run_investigation
from trace_ai.schemas import Result

rows, errors = [], 0
for seed in SEEDS:
    cases, answers = generate_cases(seed, "eval/many")
    outputs = Path("eval/many") / f"outputs_{seed}"
    for case in sorted(p for p in cases.iterdir() if p.is_dir()):
        out = outputs / case.name
        answer = json.loads((answers / f"{case.name}.json").read_text(encoding="utf-8"))
        # trace.json is written last, so it marks a finished case
        if (out / "trace.json").exists() and (out / "report.json").exists():
            result = Result.model_validate_json((out / "report.json").read_text(encoding="utf-8"))
        else:
            print(f"Running seed {seed} {case.name}...", flush=True)
            result = run_investigation(case, out)
            time.sleep(60)
        rows.append({**score(result, answer), "seed": seed, "case": case.name})
    errors += count_model_errors(outputs)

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
