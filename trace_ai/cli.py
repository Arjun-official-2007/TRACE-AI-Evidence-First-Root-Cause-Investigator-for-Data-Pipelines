"""Command-line entrypoint for TRACE AI."""

from __future__ import annotations

import argparse
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional, Sequence

from trace_ai.approval import build_package, write_package
from trace_ai.config import Settings, load_settings
from trace_ai.detect import (
    build_detection_evidence,
    detect,
    history_for_same_time,
    load_signal,
)
from trace_ai.investigate import collect_evidence, investigate
from trace_ai.llm import LLM, LLMUnavailable
from trace_ai.masking import mask
from trace_ai.recommend import recommend
from trace_ai.report import build_timeline, write_json, write_markdown, write_trace
from trace_ai.schemas import Diagnosis, Remediation, Result
from trace_ai.tools import (
    EvidenceStore,
    downstream_of,
    missing_sources,
    upstream_of,
)
from trace_ai.verify import verify


def run_investigation(
    incident_dir: str | Path,
    out_dir: str | Path,
    settings: Optional[Settings] = None,
    llm: Optional[LLM] = None,
    reviewer_note: Optional[str] = None,
) -> Result:
    """Run the full read-only TRACE AI pipeline for one incident folder."""
    cfg = settings or load_settings()
    client = llm or LLM(cfg)
    folder = Path(incident_dir)
    out = Path(out_dir)

    old = [out / n for n in ("package.json", "package.md", "package.sha256")]
    if any(p.exists() for p in old):
        keep = out / f"old_{time.time_ns()}"
        keep.mkdir(parents=True, exist_ok=True)
        for p in old:
            if p.exists():
                p.rename(keep / p.name)

    trace_steps: list[dict[str, Any]] = []

    raw_signal = load_signal(folder)
    signal = raw_signal.model_copy(
        update={
            "message": mask(raw_signal.message) if raw_signal.message else None
        }
    )
    history = history_for_same_time(folder, signal)
    downstream = downstream_of(folder, signal.service)
    detection = detect(signal, history, len(downstream), cfg)

    trace_steps.append(
        {
            "type": "detection",
            "time": datetime.now(timezone.utc).isoformat(),
            "is_incident": detection.is_incident,
            "severity": detection.severity,
            "deviation_percent": detection.deviation_percent,
            "reason": detection.reason,
        }
    )

    if not detection.is_incident:
        result = Result(
            signal=signal,
            detection=detection,
            diagnosis=None,
            evidence=[],
            timeline=[],
            usage=client.usage_summary(),
        )
        write_json(result, out)
        write_markdown(result, out, downstream_impact=downstream)
        write_trace(trace_steps, result.usage, out)
        return result

    store = EvidenceStore()
    det_evidence = store.add(
        build_detection_evidence(signal, detection, history, cfg)
    )
    trace_steps.append(
        {
            "type": "detection_evidence",
            "time": datetime.now(timezone.utc).isoformat(),
            "source": "signal.json + detection",
            "returned_ids": [ev.id for ev in det_evidence],
        }
    )
    collect_evidence(
        folder,
        signal,
        store,
        max_log_lines=cfg.max_log_lines,
        trace_steps=trace_steps,
    )

    missing = missing_sources(
        folder, [signal.service] + upstream_of(folder, signal.service), signal.time
    )

    remediation: Optional[Remediation] = None
    try:
        raw_diag = investigate(
            folder,
            signal,
            store,
            client,
            cfg,
            trace_steps=trace_steps,
            reviewer_note=reviewer_note,
        )
        # Record gaps before verify() computes confidence.
        raw_diag = raw_diag.model_copy(
            update={"missing_evidence": raw_diag.missing_evidence + missing}
        )
        final_diag = verify(
            raw_diag, signal, store, client, trace_steps=trace_steps
        )
    except LLMUnavailable as exc:
        final_diag = Diagnosis(
            status="inconclusive",
            domain="unknown",
            root_cause="Investigation inconclusive because LLM providers were unavailable.",
            causal_chain=[],
            hypotheses=[],
            missing_evidence=[f"LLMUnavailable: {exc}"] + missing,
            confidence="low",
            confidence_reason="LLM unavailable during investigation.",
        )
        trace_steps.append(
            {
                "type": "llm_unavailable",
                "time": datetime.now(timezone.utc).isoformat(),
                "error": str(exc),
            }
        )

    if final_diag.status == "diagnosed":
        remediation = recommend(
            folder,
            signal,
            detection,
            final_diag,
            store,
            client,
            trace_steps=trace_steps,
            reviewer_note=reviewer_note,
        )
        if remediation is None:
            trace_steps.append(
                {
                    "type": "recommend_none",
                    "time": datetime.now(timezone.utc).isoformat(),
                    "reason": "No remediation proposal was produced.",
                }
            )

    evidence = store.all()
    timeline = build_timeline(evidence)
    result = Result(
        signal=signal,
        detection=detection,
        diagnosis=final_diag,
        remediation=remediation,
        evidence=evidence,
        timeline=timeline,
        usage=client.usage_summary(),
    )

    if remediation is not None:
        pkg = build_package(result, remediation)
        write_package(pkg, out)

    write_json(result, out)
    write_markdown(result, out, downstream_impact=downstream)
    write_trace(trace_steps, result.usage, out)
    return result


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="trace-ai",
        description="TRACE AI: Evidence-First Root Cause Investigator for Data Pipelines",
    )
    parser.add_argument("incident_dir", help="Path to incident folder")
    parser.add_argument("--out", default="outputs", help="Output directory for reports")
    parser.add_argument("--note", default=None, help="Optional reviewer note for re-investigation")
    args = parser.parse_args(argv)

    result = run_investigation(args.incident_dir, args.out, reviewer_note=args.note)
    status = result.diagnosis.status if result.diagnosis else "false_alarm"
    domain = result.diagnosis.domain if result.diagnosis else "none"
    confidence = result.diagnosis.confidence if result.diagnosis else "n/a"
    print(
        f"TRACE AI complete | service={mask(result.signal.service)} | "
        f"status={status} | severity={result.detection.severity} | "
        f"domain={domain} | confidence={confidence} | out={args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
