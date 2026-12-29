"""Streamlit UI for TRACE AI Level 2 investigation and human approval."""

from __future__ import annotations

import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from typing import Optional

import streamlit as st

from trace_ai.approval import decide, load_package, package_hash, status_of
from trace_ai.cli import run_investigation
from trace_ai.masking import mask
from trace_ai.schemas import Result
from trace_ai.tools import load_dependencies

ROOT = Path(__file__).resolve().parent.parent


def list_incidents(base_dir: Path = ROOT) -> list[Path]:
    """List incident folders under incidents/ and live/."""
    folders: list[Path] = []
    for parent_name in ("incidents", "live"):
        parent = base_dir / parent_name
        if not parent.exists() or not parent.is_dir():
            continue
        for child in sorted(parent.iterdir()):
            if child.is_dir() and (child / "signal.json").exists():
                folders.append(child)
    return folders


def _next_version_dir(base_out: Path) -> Path:
    """Return a new versioned output directory like outputs/case_01/v2."""
    version = 2
    while (base_out / f"v{version}").exists():
        version += 1
    return base_out / f"v{version}"


def start_run(
    folder: Path,
    note: Optional[str] = None,
    out_dir: Optional[Path] = None,
) -> tuple[Result, Path]:
    """Run investigation and store result and output path in session state."""
    target_out = out_dir or (ROOT / "outputs" / folder.name)
    result = run_investigation(folder, target_out, reviewer_note=note)
    st.session_state["last_result"] = result
    st.session_state["last_out_dir"] = str(target_out)
    st.session_state["last_incident_dir"] = str(folder)
    return result, target_out


def show_summary(result: Result) -> None:
    """Display incident summary, severity, domain, root cause, confidence, and gaps."""
    diag = result.diagnosis
    det = result.detection
    st.subheader("Investigation Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Status", diag.status if diag else "false_alarm")
    col2.metric("Severity", det.severity)
    col3.metric("Domain", diag.domain if diag else "none")
    col4.metric("Confidence", diag.confidence if diag else "n/a")

    st.write("Detection:")
    st.text(mask(det.reason))

    if diag is None:
        st.info("False alarm — metric is within normal range.")
        return

    st.write("Root Cause:")
    st.text(mask(diag.root_cause))
    st.write("Confidence Reason:")
    st.text(mask(diag.confidence_reason))

    if diag.missing_evidence:
        st.write("Missing Evidence:")
        st.text("\n".join(f"- {mask(m)}" for m in diag.missing_evidence))


def show_evidence(result: Result) -> None:
    """Display timeline, hypotheses, and evidence table using safe non-HTML widgets."""
    st.subheader("Timeline & Evidence")
    if result.diagnosis and result.diagnosis.hypotheses:
        hyp_rows = [
            {
                "Status": h.status,
                "Statement": mask(h.statement),
                "Supporting": ", ".join(h.supporting_ids),
                "Contradicting": ", ".join(h.contradicting_ids),
            }
            for h in result.diagnosis.hypotheses
        ]
        st.write("Hypotheses")
        st.dataframe(hyp_rows, use_container_width=True)

    if result.timeline:
        rows = [
            {
                "ID": ev.id,
                "Time": ev.time.isoformat(),
                "Service": mask(ev.service),
                "Source": ev.source,
                "Text": mask(ev.text),
            }
            for ev in result.timeline
        ]
        st.write("Chronological Evidence")
        st.dataframe(rows, use_container_width=True)
    else:
        st.text("No evidence collected.")


def show_package(out_dir: Path) -> Optional[str]:
    """Display approval package details and return its verified hash if present."""
    pkg_path = out_dir / "package.json"
    if not pkg_path.exists():
        st.info("No approval package generated for this run.")
        return None

    try:
        pkg = load_package(out_dir)
    except Exception as exc:
        st.error(f"Approval package verification failed: {exc}")
        return None

    digest = package_hash(pkg)
    st.subheader(f"Approval Package ({pkg.package_id})")
    st.caption(f"Status: {status_of(out_dir)} | SHA-256: {digest}")

    rem = pkg.remediation
    st.write("Proposed Actions")
    for idx, act in enumerate(rem.actions, start=1):
        st.text(
            f"{idx}. {mask(act.text)}\n"
            f"   Why: {mask(act.why)}\n"
            f"   Evidence: {', '.join(act.evidence_ids)}"
            + (f"\n   Suggested command (not executed): {mask(act.command)}" if act.command else "")
        )

    st.write("Risks")
    if rem.risks:
        for r in rem.risks:
            st.text(f"[{r.level}] {mask(r.text)}")
    else:
        st.text("None listed.")

    st.write("Downstream Impact")
    st.text(", ".join(mask(s) for s in rem.impact.services) if rem.impact.services else "None")

    st.write("Validation")
    if rem.validation:
        st.text("\n".join(f"- {mask(v)}" for v in rem.validation))
    else:
        st.text("None listed.")

    st.write("Rollback")
    st.text(mask(rem.rollback))
    return digest


def show_decision(out_dir: Path, seen_hash: str, incident_dir: Path) -> None:
    """Render human decision controls (Approve, Reject, Send back). Never executes fixes."""
    st.subheader("Human Decision")
    current_status = status_of(out_dir)
    st.write(f"Current status: {current_status}")
    if current_status != "waiting":
        decisions_file = out_dir / "decisions.jsonl"
        if decisions_file.exists():
            lines = [ln for ln in decisions_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
            if lines:
                last = json.loads(lines[-1])
                st.text(
                    f"Recorded by {last.get('reviewer')} at {last.get('time')}: "
                    f"{last.get('choice')} ({last.get('comment', '')})"
                )
        if current_status == "returned":
            reports = list((ROOT / "outputs" / incident_dir.name).glob("v*/report.json"))
            if reports and st.button("Show the new result", key=f"latest_{out_dir}"):
                latest = max(reports, key=lambda p: p.stat().st_mtime)
                st.session_state["last_result"] = Result.model_validate_json(
                    latest.read_text(encoding="utf-8")
                )
                st.session_state["last_out_dir"] = str(latest.parent)
                st.rerun()
        return

    reviewer = st.text_input("Reviewer name", key=f"reviewer_{out_dir}")
    comment = st.text_area("Comment (required for Reject or Send back)", key=f"comment_{out_dir}")

    col1, col2, col3 = st.columns(3)
    if col1.button("Approve", key=f"approve_{out_dir}"):
        try:
            decide(out_dir, "approve", reviewer, comment, seen_hash)
            st.success("Approved (not executed). Decision recorded.")
            st.rerun()
        except Exception as exc:
            st.error(str(exc))

    if col2.button("Reject", key=f"reject_{out_dir}"):
        try:
            decide(out_dir, "reject", reviewer, comment, seen_hash)
            st.warning("Rejected. Decision recorded.")
            st.rerun()
        except Exception as exc:
            st.error(str(exc))

    if col3.button("Send back", key=f"return_{out_dir}"):
        try:
            decide(out_dir, "return", reviewer, comment, seen_hash)
            base_out = ROOT / "outputs" / incident_dir.name
            next_out = _next_version_dir(base_out)
            start_run(incident_dir, note=comment, out_dir=next_out)
            st.info(f"Sent back and re-investigated into {next_out}.")
            st.rerun()
        except Exception as exc:
            st.error(str(exc))


def _dot_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def build_dot(deps: dict[str, list[str]], alerted: str, changed: set[str]) -> str:
    """Build a DOT graph with arrows upstream -> downstream, colouring alerted/changed nodes."""
    nodes: set[str] = set(deps.keys())
    for ups in deps.values():
        nodes.update(ups)
    if alerted:
        nodes.add(alerted)
    nodes.update(changed)

    lines = ["digraph G {", "  rankdir=LR;"]
    for svc in sorted(nodes):
        esc = _dot_escape(svc)
        if svc in changed:
            lines.append(f'  "{esc}" [style=filled, fillcolor="red"];')
        elif svc == alerted:
            lines.append(f'  "{esc}" [style=filled, fillcolor="orange"];')
        else:
            lines.append(f'  "{esc}";')

    for downstream in sorted(deps.keys()):
        d_esc = _dot_escape(downstream)
        for upstream in deps[downstream]:
            u_esc = _dot_escape(upstream)
            lines.append(f'  "{u_esc}" -> "{d_esc}";')

    lines.append("}")
    return "\n".join(lines)


def show_graph(result: Result, incident_dir: Path) -> None:
    """Render dependency graph and per-service evidence table."""
    st.subheader("Service Dependency Graph")
    deps = load_dependencies(incident_dir)
    changed: set[str] = set()
    if result.diagnosis and result.diagnosis.status == "diagnosed":
        cited_ids = {
            eid for c in result.diagnosis.causal_chain for eid in c.evidence_ids
        }
        for ev in result.evidence:
            if ev.id in cited_ids and ev.source.startswith("changes.json"):
                changed.add(ev.service)

    dot = build_dot(deps, result.signal.service, changed)
    st.graphviz_chart(dot)

    services = sorted({ev.service for ev in result.evidence})
    if services:
        selected = st.selectbox("Inspect service evidence", services)
        rows = [
            {
                "id": ev.id,
                "time": ev.time,
                "source": ev.source,
                "text": mask(ev.text),
            }
            for ev in result.evidence
            if ev.service == selected
        ]
        st.dataframe(rows, use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="TRACE AI", layout="wide")
    st.title("TRACE AI — Evidence-First Incident Investigator")

    incidents = list_incidents()
    if not incidents:
        st.warning("No incident folders found in incidents/ or live/.")
        return

    labels = [str(p.relative_to(ROOT)) for p in incidents]
    selected_label = st.sidebar.selectbox("Select Incident", labels)
    selected_dir = ROOT / selected_label
    note = st.sidebar.text_input("Optional Reviewer Note")

    if st.sidebar.button("Run Investigation"):
        with st.spinner("Investigating..."):
            start_run(selected_dir, note=note or None)

    result: Optional[Result] = st.session_state.get("last_result")
    out_dir_str: Optional[str] = st.session_state.get("last_out_dir")
    inc_dir_str: Optional[str] = st.session_state.get("last_incident_dir")

    if result is not None and out_dir_str and inc_dir_str:
        out_dir = Path(out_dir_str)
        inc_dir = Path(inc_dir_str)
        show_summary(result)
        show_graph(result, inc_dir)
        show_evidence(result)
        seen_hash = show_package(out_dir)
        if seen_hash:
            show_decision(out_dir, seen_hash, inc_dir)


if __name__ == "__main__":
    main()
