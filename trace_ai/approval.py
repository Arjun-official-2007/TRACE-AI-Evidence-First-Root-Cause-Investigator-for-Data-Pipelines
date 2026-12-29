"""Approval package generation, integrity hashing, and human decision recording."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional, Sequence
from uuid import uuid4

from trace_ai.masking import mask
from trace_ai.schemas import (
    ApprovalPackage,
    Decision,
    DecisionChoice,
    Evidence,
    Remediation,
    Result,
)


def _mask_recursive(obj: Any) -> Any:
    if isinstance(obj, str):
        return mask(obj)
    if isinstance(obj, list):
        return [_mask_recursive(item) for item in obj]
    if isinstance(obj, dict):
        return {k: _mask_recursive(v) for k, v in obj.items()}
    return obj


def package_hash(package: ApprovalPackage) -> str:
    """Compute SHA-256 of the package JSON with sorted keys."""
    canonical = json.dumps(
        package.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_package(result: Result, remediation: Remediation) -> ApprovalPackage:
    """Build a masked ApprovalPackage containing only cited evidence."""
    diag = result.diagnosis
    if diag is None:
        raise ValueError("Cannot build approval package without a diagnosis.")

    cited_ids: set[str] = set()
    for claim in diag.causal_chain:
        cited_ids.update(claim.evidence_ids)
    for hyp in diag.hypotheses:
        cited_ids.update(hyp.supporting_ids)
        cited_ids.update(hyp.contradicting_ids)
    for action in remediation.actions:
        cited_ids.update(action.evidence_ids)

    by_id = {ev.id: ev for ev in result.evidence}
    cited_evidence: list[Evidence] = [
        Evidence.model_validate(_mask_recursive(by_id[eid].model_dump(mode="json")))
        for eid in sorted(cited_ids)
        if eid in by_id
    ]

    masked_signal = result.signal.model_copy(
        update={
            "service": mask(result.signal.service),
            "metric": mask(result.signal.metric) if result.signal.metric else None,
            "message": mask(result.signal.message) if result.signal.message else None,
        }
    )
    masked_remediation = Remediation.model_validate(
        _mask_recursive(remediation.model_dump(mode="json"))
    )

    return ApprovalPackage(
        package_id=f"pkg-{uuid4().hex[:12]}",
        created_at=datetime.now(timezone.utc),
        signal=masked_signal,
        severity=result.detection.severity,
        root_cause=mask(diag.root_cause),
        confidence=diag.confidence,
        cited_evidence=cited_evidence,
        remediation=masked_remediation,
    )


def write_package(package: ApprovalPackage, out_dir: str | Path) -> Path:
    """Write package.json, package.md, and package.sha256 to out_dir."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    digest = package_hash(package)
    (out / "package.json").write_text(package.model_dump_json(indent=2), encoding="utf-8")
    (out / "package.sha256").write_text(f"{digest}\n", encoding="utf-8")

    rem = package.remediation
    lines = [
        f"# Approval Package `{package.package_id}`",
        "",
        f"- **Created**: `{package.created_at.isoformat()}`",
        f"- **Service**: `{package.signal.service}`",
        f"- **Severity**: `{package.severity}`",
        f"- **Confidence**: `{package.confidence}`",
        f"- **SHA-256**: `{digest}`",
        "",
        "## Root Cause",
        package.root_cause,
        "",
        "## Proposed Actions",
    ]
    for idx, action in enumerate(rem.actions, start=1):
        ids = ", ".join(action.evidence_ids)
        lines.append(f"{idx}. **{action.text}** — {action.why} *(Evidence: {ids})*")
        if action.command:
            lines.append(f"   - Suggested command (not executed): `{action.command}`")
    lines.extend(["", "## Risks"])
    if rem.risks:
        for risk in rem.risks:
            lines.append(f"- **[{risk.level}]** {risk.text}")
    else:
        lines.append("- None listed")
    lines.extend(["", "## Impact"])
    lines.append(
        "- Downstream services: "
        + (", ".join(f"`{s}`" for s in rem.impact.services) if rem.impact.services else "none")
    )
    lines.extend(["", "## Validation"])
    if rem.validation:
        for v in rem.validation:
            lines.append(f"- {v}")
    else:
        lines.append("- None listed")
    lines.extend(["", "## Rollback", rem.rollback, "", "## Cited Evidence"])
    for ev in package.cited_evidence:
        lines.append(
            f"- **{ev.id}** (`{ev.source}`, `{ev.service}`, `{ev.time.isoformat()}`): {ev.text}"
        )
    lines.append("")

    (out / "package.md").write_text("\n".join(lines), encoding="utf-8")
    return out / "package.json"


def load_package(out_dir: str | Path) -> ApprovalPackage:
    """Load package.json and verify its SHA-256 matches package.sha256."""
    out = Path(out_dir)
    pkg_path = out / "package.json"
    sha_path = out / "package.sha256"
    if not pkg_path.exists() or not sha_path.exists():
        raise FileNotFoundError(f"Approval package or hash missing in {out}")

    package = ApprovalPackage.model_validate_json(pkg_path.read_text(encoding="utf-8"))
    expected = sha_path.read_text(encoding="utf-8").strip()
    actual = package_hash(package)
    if actual != expected:
        raise ValueError(
            f"Approval package hash mismatch (expected {expected}, got {actual})."
        )
    return package


def _load_decisions(out_dir: str | Path) -> list[Decision]:
    path = Path(out_dir) / "decisions.jsonl"
    if not path.exists():
        return []
    decisions: list[Decision] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line:
            decisions.append(Decision.model_validate_json(line))
    return decisions


def decide(
    out_dir: str | Path,
    choice: DecisionChoice,
    reviewer: str,
    comment: str,
    seen_hash: str,
) -> Decision:
    """Record a single human decision on a verified approval package."""
    if choice not in {"approve", "reject", "return"}:
        raise ValueError(f"Invalid decision choice: {choice}")
    if not reviewer or not reviewer.strip():
        raise ValueError("Reviewer name is required.")
    if choice in {"reject", "return"} and (not comment or not comment.strip()):
        raise ValueError(f"A comment is required for '{choice}'.")

    package = load_package(out_dir)
    current_hash = package_hash(package)
    if seen_hash.strip() != current_hash:
        raise ValueError("Package hash has changed since it was loaded; refusing decision.")

    existing = _load_decisions(out_dir)
    if any(d.package_id == package.package_id for d in existing):
        raise ValueError(f"Decision already recorded for package {package.package_id}.")

    decision = Decision(
        package_id=package.package_id,
        choice=choice,
        reviewer=mask(reviewer.strip()),
        comment=mask(comment.strip()),
        package_hash=current_hash,
        time=datetime.now(timezone.utc),
    )
    decisions_path = Path(out_dir) / "decisions.jsonl"
    with decisions_path.open("a", encoding="utf-8") as fh:
        fh.write(decision.model_dump_json() + "\n")
    return decision


def status_of(out_dir: str | Path) -> str:
    """Return human approval status: waiting, approved (not executed), rejected, returned, or void: package changed."""
    out = Path(out_dir)
    pkg_path = out / "package.json"
    if not pkg_path.exists():
        return "waiting"
    sha_path = out / "package.sha256"
    package = ApprovalPackage.model_validate_json(pkg_path.read_text(encoding="utf-8"))
    actual_hash = package_hash(package)
    if not sha_path.exists() or sha_path.read_text(encoding="utf-8").strip() != actual_hash:
        return "void: package changed"
    for dec in reversed(_load_decisions(out)):
        if dec.package_id == package.package_id:
            if dec.package_hash != actual_hash:
                return "void: package changed"
            if dec.choice == "approve":
                return "approved (not executed)"
            if dec.choice == "reject":
                return "rejected"
            if dec.choice == "return":
                return "returned"
    return "waiting"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="trace-ai-approve",
        description="Review and record an approval decision for a TRACE AI package.",
    )
    parser.add_argument("--out", required=True, help="Output folder containing package.json")
    parser.add_argument(
        "--choice",
        required=True,
        choices=["approve", "reject", "return"],
        help="Decision choice",
    )
    parser.add_argument("--reviewer", required=True, help="Reviewer name")
    parser.add_argument("--comment", default="", help="Reviewer comment (required for reject/return)")
    args = parser.parse_args(argv)

    package = load_package(args.out)
    seen = package_hash(package)
    decision = decide(args.out, args.choice, args.reviewer, args.comment, seen)
    print(
        f"Decision recorded | package={decision.package_id} | "
        f"choice={decision.choice} | status={status_of(args.out)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
