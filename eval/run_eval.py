"""Evaluation runner and scorer for TRACE AI."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from trace_ai.cli import run_investigation
from trace_ai.schemas import Result


def score(result: Result, answer: dict[str, Any]) -> dict[str, Any]:
    """Score a single Result against its ground-truth answer."""
    det_ok = result.detection.is_incident == answer.get("is_incident")
    actual_status = result.diagnosis.status if result.diagnosis else "false_alarm"
    actual_domain = result.diagnosis.domain if result.diagnosis else "none"
    actual_conf = result.diagnosis.confidence if result.diagnosis else "n/a"

    domain_ok = actual_domain == answer.get("domain")
    status_ok = actual_status == answer.get("status")

    keywords = [k.lower() for k in answer.get("keywords", [])]
    required_keywords = [k.lower() for k in answer.get("required_keywords", [])]
    forbidden_keywords = [k.lower() for k in answer.get("forbidden_keywords", [])]
    rc_text = (result.diagnosis.root_cause if result.diagnosis else "").lower()
    rc_ok = (
        (True if not keywords else any(k in rc_text for k in keywords))
        and all(k in rc_text for k in required_keywords)
        and not any(k in rc_text for k in forbidden_keywords)
    )

    wrong_diagnosed = actual_status == "diagnosed" and (not domain_ok or not rc_ok)
    wrong_but_confident = wrong_diagnosed and actual_conf == "high"

    return {
        "fault": answer.get("fault", ""),
        "detection_ok": det_ok,
        "domain_ok": domain_ok,
        "root_cause_ok": rc_ok,
        "status_ok": status_ok,
        "actual_status": actual_status,
        "actual_domain": actual_domain,
        "confidence": actual_conf,
        "wrong_diagnosed": wrong_diagnosed,
        "wrong_but_confident": wrong_but_confident,
        "tokens": result.usage.get("total_tokens", 0),
        "llm_calls": result.usage.get("total_calls", 0),
    }


def run_all(
    cases_dir: str | Path,
    answers_dir: str | Path,
    out_root: str | Path = "eval/outputs",
    pause: float = 2.0,
) -> list[dict[str, Any]]:
    """Run all cases in cases_dir with a rate-limit pause and return scored rows."""
    cases_path = Path(cases_dir)
    answers_path = Path(answers_dir)
    scores: list[dict[str, Any]] = []

    case_dirs = sorted(p for p in cases_path.iterdir() if p.is_dir() and (p / "signal.json").exists())
    for idx, case_dir in enumerate(case_dirs):
        ans_file = answers_path / f"{case_dir.name}.json"
        if not ans_file.exists():
            continue
        answer = json.loads(ans_file.read_text(encoding="utf-8"))
        t0 = time.monotonic()
        result = run_investigation(case_dir, Path(out_root) / case_dir.name)
        elapsed = round(time.monotonic() - t0, 2)
        row = score(result, answer)
        row["case"] = case_dir.name
        row["elapsed_seconds"] = elapsed
        scores.append(row)
        if pause > 0 and idx < len(case_dirs) - 1:
            time.sleep(pause)

    return scores


def write_summary(scores: list[dict[str, Any]], path: str | Path) -> Path:
    """Write evaluation summary JSON and print aggregate metrics."""
    total = len(scores)
    det_acc = sum(1 for s in scores if s["detection_ok"]) / total if total else 0.0
    dom_acc = sum(1 for s in scores if s["domain_ok"]) / total if total else 0.0
    rc_acc = sum(1 for s in scores if s["root_cause_ok"]) / total if total else 0.0
    false_alarms = sum(1 for s in scores if not s["detection_ok"] and s["actual_status"] != "false_alarm")
    missed = sum(1 for s in scores if not s["detection_ok"] and s["actual_status"] == "false_alarm")
    inconclusive = sum(1 for s in scores if s["actual_status"] == "inconclusive")
    wrong_diagnosed = sum(1 for s in scores if s.get("wrong_diagnosed"))
    wrong_confident = sum(1 for s in scores if s["wrong_but_confident"])
    total_tokens = sum(s["tokens"] for s in scores)
    total_calls = sum(s["llm_calls"] for s in scores)
    total_time = round(sum(s.get("elapsed_seconds", 0.0) for s in scores), 2)

    summary = {
        "total_cases": total,
        "detection_accuracy": round(det_acc, 3),
        "domain_accuracy": round(dom_acc, 3),
        "root_cause_accuracy": round(rc_acc, 3),
        "false_alarm_count": false_alarms,
        "missed_incident_count": missed,
        "inconclusive_count": inconclusive,
        "wrong_diagnosed_count": wrong_diagnosed,
        "wrong_but_confident_count": wrong_confident,
        "total_tokens": total_tokens,
        "total_llm_calls": total_calls,
        "total_elapsed_seconds": total_time,
        "cases": scores,
    }
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Run TRACE AI evaluation suite.")
    parser.add_argument("--cases", default="eval/cases", help="Directory of incident cases")
    parser.add_argument("--answers", default="eval/answers", help="Directory of ground-truth answers")
    parser.add_argument("--out", default="eval/summary.json", help="Output summary JSON path")
    parser.add_argument("--pause", type=float, default=2.0, help="Pause between cases (seconds)")
    args = parser.parse_args()

    scores = run_all(args.cases, args.answers, pause=args.pause)
    summary_path = write_summary(scores, args.out)
    print(f"Evaluation complete: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
