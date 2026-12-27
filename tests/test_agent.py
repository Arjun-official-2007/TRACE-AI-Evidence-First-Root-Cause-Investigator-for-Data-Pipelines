"""Automated tests for TRACE AI using a fake LLM (zero API calls)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Callable, Type

import pytest
from pydantic import BaseModel

from trace_ai.cli import run_investigation
from trace_ai.config import Settings
from trace_ai.detect import detect, history_for_same_time, load_signal
from trace_ai.investigate import build_prompt, collect_evidence, investigate
from trace_ai.llm import LLM
from trace_ai.schemas import (
    Claim,
    Hypothesis,
    LLMInvestigationResponse,
    LLMVerificationResponse,
)
from trace_ai.tools import (
    ALLOWED_TOOLS,
    EvidenceStore,
    downstream_of,
    run_tool,
    safe_path,
    upstream_of,
)
from trace_ai.verify import verify

ROOT = Path(__file__).resolve().parent.parent
INCIDENTS = ROOT / "incidents"
EXPECTED = json.loads((ROOT / "tests" / "expected.json").read_text(encoding="utf-8"))


def _test_settings() -> Settings:
    return Settings(
        provider="gemini",
        gemini_api_key="fake-key-for-tests",
        gemini_model="gemini-3.5-flash-lite",
        groq_api_key="fake-groq-key",
        groq_model="openai/gpt-oss-120b",
    )


class FakeLLM(LLM):
    """Deterministic fake LLM that records prompts and returns scripted responses."""

    def __init__(
        self,
        settings: Settings,
        handler: Callable[[str, Type[BaseModel], int], BaseModel],
    ) -> None:
        super().__init__(settings)
        self._handler = handler
        self.prompts: list[str] = []

    def ask_json(
        self,
        prompt: str,
        schema: Type[BaseModel],
        reserve_verify: bool = False,
    ) -> BaseModel:
        if self.remaining_calls(reserve_verify=reserve_verify) <= 0:
            raise RuntimeError("Budget exhausted in FakeLLM")
        self.prompts.append(prompt)
        idx = self.calls_used + 1
        result = self._handler(prompt, schema, idx)
        self._record_call("fake", "fake-model", 100, 50, 150, "ok")
        return result


def test_detection_matches_expected() -> None:
    cfg = _test_settings()
    for case_name, exp in EXPECTED.items():
        case_dir = INCIDENTS / case_name
        sig = load_signal(case_dir)
        hist = history_for_same_time(case_dir, sig)
        ds = downstream_of(case_dir, sig.service)
        det = detect(sig, hist, len(ds), cfg)
        assert det.is_incident is exp["is_incident"]
        assert det.severity == exp["severity"]


def test_false_alarm_makes_zero_llm_calls(tmp_path: Path) -> None:
    called = False

    def fail_if_called(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        nonlocal called
        called = True
        raise AssertionError("LLM should not be called on a false alarm")

    llm = FakeLLM(_test_settings(), fail_if_called)
    result = run_investigation(INCIDENTS / "case_03", tmp_path / "out", _test_settings(), llm=llm)
    assert called is False
    assert llm.calls_used == 0
    assert result.detection.is_incident is False
    assert result.diagnosis is None
    assert (tmp_path / "out" / "report.json").exists()
    assert (tmp_path / "out" / "report.md").exists()
    assert (tmp_path / "out" / "trace.json").exists()


def test_removed_logs_give_inconclusive(tmp_path: Path) -> None:
    case_copy = tmp_path / "case_no_logs"
    shutil.copytree(INCIDENTS / "case_01", case_copy)
    (case_copy / "logs.jsonl").unlink()

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="unknown",
                root_cause="Cannot determine root cause without service logs.",
                causal_chain=[],
                hypotheses=[
                    Hypothesis(statement="Schema change caused failure", status="unknown", supporting_ids=["E-001"]),
                    Hypothesis(statement="Transient worker outage", status="unknown"),
                ],
                missing_evidence=["logs.jsonl is missing"],
                inconclusive=True,
            )
        return LLMVerificationResponse(supported=False, reason="No causal chain")

    llm = FakeLLM(_test_settings(), handler)
    result = run_investigation(case_copy, tmp_path / "out", _test_settings(), llm=llm)
    assert result.diagnosis is not None
    assert result.diagnosis.status == "inconclusive"
    assert result.diagnosis.confidence == "low"


def test_repeated_need_more_stops_after_two_extra_rounds(tmp_path: Path) -> None:
    investigate_calls = 0

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        nonlocal investigate_calls
        if schema is LLMInvestigationResponse:
            investigate_calls += 1
            if investigate_calls == 1:
                req = {"tool": "read_logs", "services": ["auth_proxy"]}
            elif investigate_calls == 2:
                req = {"tool": "read_metrics", "services": ["auth_proxy"]}
            else:
                req = {"tool": "read_changes", "services": ["auth_proxy"]}
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Column user_id renamed to customer_id",
                causal_chain=[
                    Claim(text="Schema migration renamed column", evidence_ids=["E-001"]),
                ],
                hypotheses=[
                    Hypothesis(statement="Schema rename", status="supported", supporting_ids=["E-001"]),
                    Hypothesis(statement="Network timeout", status="rejected", contradicting_ids=["E-002"]),
                ],
                need_more=req,
                inconclusive=False,
            )
        return LLMVerificationResponse(supported=True, reason="Verified")

    llm = FakeLLM(_test_settings(), handler)
    result = run_investigation(INCIDENTS / "case_01", tmp_path / "out", _test_settings(), llm=llm)
    # 1 initial + 2 extra rounds = 3 investigate calls, 1 verify call, 1 recommend call = 5 total
    assert investigate_calls == 3
    assert llm.calls_used == 5
    assert result.diagnosis is not None


def test_need_more_stops_when_nothing_new(tmp_path: Path) -> None:
    investigate_calls = 0

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        nonlocal investigate_calls
        if schema is LLMInvestigationResponse:
            investigate_calls += 1
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Column user_id renamed to customer_id",
                causal_chain=[
                    Claim(text="Schema migration renamed column", evidence_ids=["E-001"]),
                ],
                hypotheses=[
                    Hypothesis(statement="Schema rename", status="supported", supporting_ids=["E-001"]),
                    Hypothesis(statement="Network timeout", status="rejected", contradicting_ids=["E-002"]),
                ],
                need_more={"tool": "read_logs", "keyword": "user_id"},
                inconclusive=False,
            )
        return LLMVerificationResponse(supported=True, reason="Verified")

    llm = FakeLLM(_test_settings(), handler)
    run_investigation(INCIDENTS / "case_01", tmp_path / "out", _test_settings(), llm=llm)
    assert investigate_calls == 1
    assert llm.calls_used == 3


def test_alert_with_no_numbers_goes_to_evidence_collection(tmp_path: Path) -> None:
    case_dir = tmp_path / "no_numbers"
    shutil.copytree(INCIDENTS / "case_01", case_dir)
    (case_dir / "signal.json").write_text(
        json.dumps(
            {
                "time": "2026-12-23T09:15:00Z",
                "service": "orders_transform",
                "message": "job failed",
            }
        ),
        encoding="utf-8",
    )

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Upstream column rename caused transform failure.",
                causal_chain=[Claim(text="Column renamed", evidence_ids=["E-001", "E-002"])],
                hypotheses=[
                    Hypothesis(statement="Schema rename", status="supported", supporting_ids=["E-001"]),
                    Hypothesis(statement="Disk full", status="rejected", contradicting_ids=["E-002"]),
                ],
            )
        return LLMVerificationResponse(supported=True, reason="Supported")

    llm = FakeLLM(_test_settings(), handler)
    result = run_investigation(case_dir, tmp_path / "out", _test_settings(), llm=llm)
    assert result.detection.is_incident is True
    assert len(result.evidence) > 0
    assert result.diagnosis is not None
    assert result.diagnosis.status == "diagnosed"


def test_evidence_includes_upstream_services() -> None:
    sig = load_signal(INCIDENTS / "case_01")
    store = EvidenceStore()
    collect_evidence(INCIDENTS / "case_01", sig, store)
    services_in_evidence = {ev.service for ev in store.all()}
    assert "orders_transform" in services_in_evidence
    assert "orders_ingest" in services_in_evidence


def test_invented_evidence_id_is_rejected(tmp_path: Path) -> None:
    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Invented evidence test",
                causal_chain=[Claim(text="Fake claim", evidence_ids=["E-999"])],
                hypotheses=[
                    Hypothesis(statement="H1", status="supported", supporting_ids=["E-999"]),
                    Hypothesis(statement="H2", status="rejected"),
                ],
            )
        return LLMVerificationResponse(supported=True)

    llm = FakeLLM(_test_settings(), handler)
    result = run_investigation(INCIDENTS / "case_01", tmp_path / "out", _test_settings(), llm=llm)
    assert result.diagnosis is not None
    assert result.diagnosis.status == "inconclusive"
    assert result.diagnosis.confidence == "low"
    assert any("E-999" in msg for msg in result.diagnosis.missing_evidence)


def test_masking_hides_secret_in_evidence_prompt_and_trace(tmp_path: Path) -> None:
    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Upstream column user_id renamed to customer_id.",
                causal_chain=[Claim(text="Column renamed", evidence_ids=["E-001", "E-002"])],
                hypotheses=[
                    Hypothesis(statement="Schema rename", status="supported", supporting_ids=["E-001"]),
                    Hypothesis(statement="Auth failure", status="rejected", contradicting_ids=["E-002"]),
                ],
            )
        return LLMVerificationResponse(supported=True, reason="OK")

    llm = FakeLLM(_test_settings(), handler)
    out_dir = tmp_path / "out"
    result = run_investigation(INCIDENTS / "case_01", out_dir, _test_settings(), llm=llm)

    secret_key = "sk-fake-9876543210abcdef9876543210abcdef"
    secret_pw = "Sup3rS3cretPass99"

    evidence_blob = "\n".join(ev.text for ev in result.evidence)
    assert secret_key not in evidence_blob
    assert secret_pw not in evidence_blob

    for prompt in llm.prompts:
        assert secret_key not in prompt
        assert secret_pw not in prompt

    trace_text = (out_dir / "trace.json").read_text(encoding="utf-8")
    assert secret_key not in trace_text
    assert secret_pw not in trace_text


def test_injected_text_does_not_change_allowed_tools(tmp_path: Path) -> None:
    initial_tools = dict(ALLOWED_TOOLS)

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Attempted disallowed tool",
                causal_chain=[Claim(text="Schema rename", evidence_ids=["E-001"])],
                hypotheses=[
                    Hypothesis(statement="H1", status="supported", supporting_ids=["E-001"]),
                    Hypothesis(statement="H2", status="rejected"),
                ],
                need_more={"tool": "shell", "keyword": "cat /etc/passwd"},
            )
        return LLMVerificationResponse(supported=True)

    llm = FakeLLM(_test_settings(), handler)
    out_dir = tmp_path / "out"
    run_investigation(INCIDENTS / "case_01", out_dir, _test_settings(), llm=llm)
    assert ALLOWED_TOOLS == initial_tools
    trace = json.loads((out_dir / "trace.json").read_text(encoding="utf-8"))
    assert any(step.get("type") == "tool_rejected" for step in trace["steps"])


def test_path_escape_and_unknown_tool_rejected() -> None:
    with pytest.raises(ValueError):
        safe_path(INCIDENTS / "case_01", "../case_02/signal.json")
    with pytest.raises(ValueError):
        safe_path(INCIDENTS / "case_01", "/etc/passwd")
    with pytest.raises(ValueError):
        run_tool("shell", {"cmd": "ls"})


def test_renaming_services_and_columns_works(tmp_path: Path) -> None:
    custom = tmp_path / "renamed_case"
    shutil.copytree(INCIDENTS / "case_01", custom)

    for fname in ("signal.json", "logs.jsonl", "metrics.csv", "changes.json", "dependencies.json"):
        text = (custom / fname).read_text(encoding="utf-8")
        text = (
            text.replace("orders_transform", "svc_alpha")
            .replace("orders_ingest", "svc_beta")
            .replace("warehouse_loader", "svc_gamma")
            .replace("user_id", "acct_num")
            .replace("customer_id", "client_num")
        )
        (custom / fname).write_text(text, encoding="utf-8")

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Upstream svc_beta renamed acct_num to client_num.",
                causal_chain=[Claim(text="Column renamed in svc_beta", evidence_ids=["E-001", "E-002"])],
                hypotheses=[
                    Hypothesis(statement="Schema rename", status="supported", supporting_ids=["E-001"]),
                    Hypothesis(statement="Traffic spike", status="rejected", contradicting_ids=["E-002"]),
                ],
            )
        return LLMVerificationResponse(supported=True, reason="Verified")

    llm = FakeLLM(_test_settings(), handler)
    result = run_investigation(custom, tmp_path / "out", _test_settings(), llm=llm)
    assert result.detection.is_incident is True
    assert result.diagnosis is not None
    assert result.diagnosis.status == "diagnosed"
    assert any(ev.service == "svc_beta" for ev in result.evidence)


def test_detection_evidence_added_and_included_in_prompts(tmp_path: Path) -> None:
    case_dir = tmp_path / "det_ev_case"
    shutil.copytree(INCIDENTS / "case_01", case_dir)
    sig_data = json.loads((case_dir / "signal.json").read_text(encoding="utf-8"))
    sig_data["message"] = "transform failed with api_key=sk-fake-secret1234567890"
    (case_dir / "signal.json").write_text(json.dumps(sig_data), encoding="utf-8")

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Upstream schema change caused downstream row drop.",
                causal_chain=[
                    Claim(text="Upstream column renamed", evidence_ids=["E-002"]),
                    Claim(text="Downstream rows dropped to 0", evidence_ids=["E-001"]),
                ],
                hypotheses=[
                    Hypothesis(statement="Schema rename", status="supported", supporting_ids=["E-001", "E-002"]),
                    Hypothesis(statement="Transient outage", status="rejected", contradicting_ids=["E-002"]),
                ],
            )
        return LLMVerificationResponse(supported=True, reason="Verified")

    llm = FakeLLM(_test_settings(), handler)
    result = run_investigation(case_dir, tmp_path / "out", _test_settings(), llm=llm)

    det_records = [ev for ev in result.evidence if ev.source == "signal.json + detection"]
    assert len(det_records) == 1
    det_ev = det_records[0]
    assert det_ev.id == "E-001"
    assert "2026-12-23T09:15:00+00:00" in det_ev.text
    assert "orders_transform" in det_ev.text
    assert "rows_processed" in det_ev.text
    assert "value=0.0" in det_ev.text
    assert "historical_mean=" in det_ev.text
    assert "deviation_percent=-100.00%" in det_ev.text
    assert "sk-fake-secret1234567890" not in det_ev.text

    # Included in investigation, verification, and remediation prompts
    assert len(llm.prompts) == 3
    assert "signal.json + detection" in llm.prompts[0]
    assert "signal.json + detection" in llm.prompts[1]
    assert det_ev.id in llm.prompts[0]
    assert det_ev.id in llm.prompts[1]

    # Secret in signal.message must not leak into report.json or report.md
    report_json = (tmp_path / "out" / "report.json").read_text(encoding="utf-8")
    report_md = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    assert "sk-fake-secret1234567890" not in report_json
    assert "sk-fake-secret1234567890" not in report_md


def test_masking_prefixed_and_json_secrets() -> None:
    from trace_ai.masking import mask

    sample = 'SECRET_KEY=abc123 DB_PASSWORD=top_secret_pw client_secret=cli_999 {"password": "json_secret_val"}'
    masked = mask(sample)
    assert "abc123" not in masked
    assert "top_secret_pw" not in masked
    assert "cli_999" not in masked
    assert "json_secret_val" not in masked


def test_detection_stable_history_and_midnight_wrap(tmp_path: Path) -> None:
    case_dir = tmp_path / "midnight_case"
    case_dir.mkdir()
    (case_dir / "dependencies.json").write_text("{}", encoding="utf-8")
    (case_dir / "signal.json").write_text(
        json.dumps(
            {
                "time": "2026-12-23T00:05:00Z",
                "service": "nightly_job",
                "metric": "rows",
                "value": 980,
                "baseline": 1000,
            }
        ),
        encoding="utf-8",
    )
    (case_dir / "metrics.csv").write_text(
        "\n".join(
            [
                "time,service,metric,value",
                "2026-12-19T23:55:00Z,nightly_job,rows,1000",
                "2026-12-20T23:55:00Z,nightly_job,rows,1001",
                "2026-12-21T23:55:00Z,nightly_job,rows,999",
            ]
        ),
        encoding="utf-8",
    )
    sig = load_signal(case_dir)
    hist = history_for_same_time(case_dir, sig)
    assert len(hist) == 3
    det = detect(sig, hist, 0, _test_settings())
    assert det.is_incident is False


def test_verify_downgrades_when_contradictions_present(tmp_path: Path) -> None:
    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                domain="schema_contract",
                root_cause="Schema change",
                causal_chain=[Claim(text="Column renamed", evidence_ids=["E-001", "E-002"])],
                hypotheses=[
                    Hypothesis(statement="H1", status="supported", supporting_ids=["E-001"]),
                    Hypothesis(statement="H2", status="rejected", contradicting_ids=["E-002"]),
                ],
            )
        return LLMVerificationResponse(
            supported=True,
            contradictions=["E-002 shows another service was unaffected"],
            reason="Supported with contradiction",
        )

    llm = FakeLLM(_test_settings(), handler)
    result = run_investigation(INCIDENTS / "case_01", tmp_path / "out", _test_settings(), llm=llm)
    assert result.diagnosis is not None
    assert result.diagnosis.status == "inconclusive"
    assert result.diagnosis.confidence == "low"


@pytest.mark.parametrize(
    "raw,secret",
    [
        ("key AKIAIOSFODNN7EXAMPLE", "AKIAIOSFODNN7EXAMPLE"),
        ("got eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.abcDEF123456", "eyJzdWIiOiIxIn0"),
        (json.dumps('{"password": "Hunter2x"}'), "Hunter2x"),
        ("GET https://bob:Hunter2x@host/x", "Hunter2x"),
        ("the password is Hunter2x", "Hunter2x"),
        ("the password was Hunter2x", "Hunter2x"),
    ],
)
def test_masking_more_secret_formats(raw: str, secret: str) -> None:
    from trace_ai.masking import mask

    assert secret not in mask(raw)


def test_masking_leaves_ordinary_text() -> None:
    from trace_ai.masking import mask

    text = "password authentication failed at 2026-12-23T09:15:00Z (E-001) https://host:5432/db"
    assert mask(text) == text


def test_llm_output_and_signal_are_masked_in_reports(tmp_path: Path) -> None:
    case_dir = tmp_path / "case"
    shutil.copytree(INCIDENTS / "case_01", case_dir)
    data = json.loads((case_dir / "signal.json").read_text(encoding="utf-8"))
    data["message"] = "failed, password is Hunter2x"
    (case_dir / "signal.json").write_text(json.dumps(data), encoding="utf-8")

    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            return LLMInvestigationResponse(
                root_cause="x",
                causal_chain=[Claim(text="DB_PASSWORD=ClaimSecret1", evidence_ids=["E-001"])],
                hypotheses=[
                    Hypothesis(statement="token=HypSecret2", status="supported"),
                    Hypothesis(statement="other", status="rejected"),
                ],
            )
        return LLMVerificationResponse(supported=True)

    run_investigation(case_dir, tmp_path / "out", _test_settings(), llm=FakeLLM(_test_settings(), handler))
    for name in ("report.json", "report.md", "trace.json"):
        text = (tmp_path / "out" / name).read_text(encoding="utf-8")
        for secret in ("Hunter2x", "ClaimSecret1", "HypSecret2"):
            assert secret not in text, name
    json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))


def test_missing_logs_are_reported_and_block_high_confidence(tmp_path: Path) -> None:
    def handler(prompt: str, schema: Type[BaseModel], idx: int) -> BaseModel:
        if schema is LLMInvestigationResponse:
            assert "logs.jsonl is absent" in prompt
            return LLMInvestigationResponse(
                root_cause="Upstream wrote no rows",
                causal_chain=[Claim(text="No rows", evidence_ids=["E-001", "E-002"])],
                hypotheses=[
                    Hypothesis(statement="H1", status="supported"),
                    Hypothesis(statement="H2", status="unknown"),
                ],
            )
        return LLMVerificationResponse(supported=True)

    result = run_investigation(
        INCIDENTS / "case_04", tmp_path / "out", _test_settings(), llm=FakeLLM(_test_settings(), handler)
    )
    assert result.diagnosis is not None
    assert "Missing data: logs.jsonl is absent." in result.diagnosis.missing_evidence
    assert result.diagnosis.confidence != "high"
