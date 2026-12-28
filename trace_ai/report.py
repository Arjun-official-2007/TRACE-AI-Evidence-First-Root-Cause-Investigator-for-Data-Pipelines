"""JSON, Markdown, and reasoning trace report writers for TRACE AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from trace_ai.masking import mask
from trace_ai.schemas import Evidence, Result


def build_timeline(evidence: list[Evidence]) -> list[Evidence]:
    """Sort evidence records chronologically in Python."""
    return sorted(evidence, key=lambda ev: (ev.time, ev.id))


def _mask_recursive(obj: Any) -> Any:
    if isinstance(obj, str):
        return mask(obj)
    if isinstance(obj, list):
        return [_mask_recursive(item) for item in obj]
    if isinstance(obj, dict):
        return {k: _mask_recursive(v) for k, v in obj.items()}
    return obj


def _masked(result: Result) -> Result:
    """Return a copy of the result with every string field masked."""
    return Result.model_validate(_mask_recursive(result.model_dump(mode="json")))


def write_json(result: Result, out_dir: str | Path) -> Path:
    """Write the structured Result as report.json."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "report.json"
    path.write_text(_masked(result).model_dump_json(indent=2), encoding="utf-8")
    return path


def write_trace(
    steps: list[dict[str, Any]],
    usage: dict[str, Any],
    out_dir: str | Path,
) -> Path:
    """Write the masked reasoning trace (tool calls, LLM calls, hypotheses) as trace.json."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "trace.json"
    payload = {
        "steps": _mask_recursive(steps),
        "usage": _mask_recursive(usage),
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def write_markdown(
    result: Result,
    out_dir: str | Path,
    downstream_impact: Optional[list[str]] = None,
) -> Path:
    """Write the human-readable incident report as report.md."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "report.md"

    result = _masked(result)
    downstream_impact = _mask_recursive(downstream_impact)
    diag = result.diagnosis
    det = result.detection
    sig = result.signal

    lines: list[str] = [
        f"# TRACE AI Incident Report — `{sig.service}`",
        "",
        f"- **Signal Time**: `{sig.time.isoformat()}`",
        f"- **Status**: `{diag.status if diag else 'false_alarm'}`",
        f"- **Problem Type**: `{diag.domain if diag else 'none'}`",
        f"- **Severity**: `{det.severity}`",
        f"- **Detection**: {det.reason}",
        "- **Reasoning Trace**: [trace.json](trace.json)",
        *(["- **Approval Package**: [package.md](package.md)"] if result.remediation is not None else []),
        "",
    ]

    if diag is None:
        lines.extend(
            [
                "## Root Cause",
                "False alarm — metric is within normal expected range. No LLM investigation was needed.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "## Root Cause",
                diag.root_cause,
                "",
                "## Confidence",
                f"- **Level**: `{diag.confidence}`",
                f"- **Reason**: {diag.confidence_reason}",
                "",
                "## Causal Chain",
            ]
        )
        if diag.causal_chain:
            for idx, claim in enumerate(diag.causal_chain, start=1):
                ids = ", ".join(claim.evidence_ids) if claim.evidence_ids else "none"
                lines.append(f"{idx}. {claim.text} *(Evidence: {ids})*")
        else:
            lines.append("No verified causal chain established.")
        lines.append("")

        lines.append("## What would disprove this")
        if diag.checks:
            for chk in diag.checks:
                ids = ", ".join(chk.evidence_ids) if chk.evidence_ids else "none"
                lines.append(f"- [{chk.result}] {chk.condition} *(Evidence: {ids})*")
        else:
            lines.append("No disproof checks recorded.")
        lines.append("")

        lines.append("## Hypotheses")
        if diag.hypotheses:
            for hyp in diag.hypotheses:
                sup = ", ".join(hyp.supporting_ids) or "none"
                con = ", ".join(hyp.contradicting_ids) or "none"
                lines.append(
                    f"- **[{hyp.status}]** {hyp.statement} "
                    f"(supporting: {sup}; contradicting: {con})"
                )
        else:
            lines.append("No hypotheses recorded.")
        lines.append("")

        rejected = [h for h in diag.hypotheses if h.status == "rejected"]
        if rejected:
            lines.append("## Why Not the Other Causes?")
            for hyp in rejected:
                con = ", ".join(hyp.contradicting_ids) or "no contradicting IDs cited"
                lines.append(f"- {hyp.statement} — contradicted by: {con}")
            lines.append("")

        lines.append("## Missing Evidence")
        if diag.missing_evidence:
            for item in diag.missing_evidence:
                lines.append(f"- {item}")
        else:
            lines.append("- None")
        lines.append("")

    if downstream_impact is not None:
        lines.append("## Downstream Impact")
        if downstream_impact:
            for svc in downstream_impact:
                lines.append(f"- `{svc}`")
        else:
            lines.append("- No downstream services listed.")
        lines.append("")

    lines.append("## Timeline")
    if result.timeline:
        for ev in result.timeline:
            lines.append(
                f"- `{ev.time.isoformat()}` | **{ev.id}** | `{ev.service}` | `{ev.source}` | {ev.text}"
            )
    else:
        lines.append("- No timeline events recorded.")
    lines.append("")

    lines.append("## Evidence")
    if result.evidence:
        for ev in result.evidence:
            lines.append(
                f"- **{ev.id}** (`{ev.source}`, `{ev.service}`, `{ev.time.isoformat()}`): {ev.text}"
            )
    else:
        lines.append("- No evidence collected.")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    return path
