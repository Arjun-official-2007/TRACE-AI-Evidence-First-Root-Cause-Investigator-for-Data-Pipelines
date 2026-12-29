"""Tests for the 7 targeted fixes."""

from __future__ import annotations

from datetime import timezone
from pathlib import Path

from trace_ai.approval import build_package, decide, package_hash, status_of, write_package
from trace_ai.masking import mask
from trace_ai.recommend import build_rollback
from trace_ai.schemas import (
    Action,
    Claim,
    Detection,
    Diagnosis,
    Evidence,
    Impact,
    Remediation,
    Result,
    Signal,
)

ROOT = Path(__file__).resolve().parent.parent


def _sample_package(pkg_suffix: str = "a") -> tuple[Result, Remediation]:
    sig = Signal(time="2026-03-01T10:00:00Z", service="ingest", message="err")
    ev = Evidence(id="E-001", source="logs.txt:1", time="2026-03-01T10:00:00Z", service="ingest", text=f"err {pkg_suffix}")
    det = Detection(is_incident=True, severity="high", reason="test")
    diag = Diagnosis(
        status="diagnosed",
        domain="data_pipeline",
        root_cause=f"cause {pkg_suffix}",
        causal_chain=[Claim(text="step", evidence_ids=["E-001"])],
    )
    res = Result(signal=sig, detection=det, evidence=[ev], diagnosis=diag)
    rem = Remediation(
        actions=[Action(text="Restart ingest", why="Clear state", evidence_ids=["E-001"])],
        impact=Impact(services=[]),
    )
    return res, rem


def test_status_of_verifies_sha_and_decision_hash(tmp_path: Path) -> None:
    res1, rem1 = _sample_package("1")
    pkg1 = build_package(res1, rem1)
    write_package(pkg1, tmp_path)
    assert status_of(tmp_path) == "waiting"

    decide(tmp_path, "approve", "alice", "lgtm", package_hash(pkg1))
    assert status_of(tmp_path) == "approved (not executed)"

    # Tamper package.sha256 -> void
    (tmp_path / "package.sha256").write_text("0" * 64 + "\n", encoding="utf-8")
    assert status_of(tmp_path) == "void: package changed"

    # Restore sha256, but tamper decision hash in decisions.jsonl -> void
    (tmp_path / "package.sha256").write_text(f"{package_hash(pkg1)}\n", encoding="utf-8")
    dec_path = tmp_path / "decisions.jsonl"
    dec_text = dec_path.read_text(encoding="utf-8").replace(package_hash(pkg1), "1" * 64)
    dec_path.write_text(dec_text, encoding="utf-8")
    assert status_of(tmp_path) == "void: package changed"

    # New package in folder holding an older decision -> waiting
    res2, rem2 = _sample_package("2")
    pkg2 = build_package(res2, rem2)
    write_package(pkg2, tmp_path)
    assert status_of(tmp_path) == "waiting"


def test_rollback_reverses_each_action_and_references_change() -> None:
    actions = [
        Action(text="Scale workers to 4", why="Handle load", evidence_ids=["E-001"]),
        Action(text="Clear cache", why="Stale entries", evidence_ids=["E-002"]),
    ]
    change = Evidence(
        id="E-003",
        source="changes.json:1",
        time="2026-03-01T09:00:00Z",
        service="ingest",
        text="Updated config",
    )
    out = build_rollback(actions, [change])
    assert "Reverse action 1: Scale workers to 4" in out
    assert "Reverse action 2: Clear cache" in out
    assert "Reference (incident-causing change, do not undo): E-003 on ingest: Updated config" in out
    assert "Undo E-003" not in out


def test_env_example_uses_groq() -> None:
    content = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "LLM_PROVIDER=groq" in content


def test_naive_timestamps_treated_as_utc() -> None:
    sig = Signal(time="2026-03-01T10:00:00", service="ingest")
    ev = Evidence(id="E-001", source="logs.txt:1", time="2026-03-01T10:05:00", service="ingest", text="ok")
    assert sig.time.tzinfo == timezone.utc
    assert ev.time.tzinfo == timezone.utc


def test_masking_new_patterns_and_ordinary_text() -> None:
    assert mask("Authorization: Basic dXNlcjpwYXNz") == "Authorization: Basic [REDACTED]"
    assert mask("Basic dXNlcjpwYXNz12==") == "Basic [REDACTED]"
    assert mask("Basic configuration") == "Basic configuration"

    pem = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA\n-----END RSA PRIVATE KEY-----"
    assert mask(pem) == "[REDACTED_PRIVATE_KEY]"

    assert mask("ya29.a0AfH6SMBx1234567890") == "[REDACTED_KEY]"
    assert mask("Call 5551234567 now") == "Call [REDACTED_PHONE] now"


def test_docker_compose_mounts_live_ro_in_ui() -> None:
    content = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    ui_section = content.split("ui:", 1)[1]
    assert "./live:/app/live:ro" in ui_section


def test_final_py_deleted() -> None:
    assert not (ROOT / "_final.py").exists()


def test_llm_transient_retry_exponential_backoff(monkeypatch) -> None:
    from trace_ai.config import Settings
    from trace_ai.llm import LLM
    from trace_ai.schemas import LLMVerificationResponse

    sleeps: list[float] = []
    monkeypatch.setattr("trace_ai.llm.time.sleep", lambda s: sleeps.append(s))

    settings = Settings(
        provider="groq",
        gemini_api_key="",
        gemini_model="m",
        groq_api_key="test",
        groq_model="m",
        max_llm_calls=10,
    )
    llm = LLM(settings)
    attempts = {"n": 0}

    def fake_groq(prompt: str, schema):
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise RuntimeError("429 rate limit")
        return '{"supported": true, "unsupported_claims": [], "contradictions": [], "checks": []}', 1, 1, 2, "m"

    monkeypatch.setattr(llm, "_call_groq", fake_groq)
    res = llm.ask_json("hi", LLMVerificationResponse)
    assert res.supported is True
    assert sleeps == [2, 4]


def test_verifier_passes_context_evidence() -> None:
    from trace_ai.schemas import LLMVerificationResponse
    from trace_ai.tools import EvidenceStore
    from trace_ai.verify import check_support

    store = EvidenceStore()
    store.add(Evidence(id="E-001", source="logs.txt:1", time="2026-03-01T10:00:00Z", service="ingest", text="timeout"))
    store.add(Evidence(id="E-002", source="changes.json:1", time="2026-03-01T09:59:00Z", service="ingest", text="pool=2"))

    diag = Diagnosis(
        status="diagnosed",
        domain="data_pipeline",
        root_cause="timeout",
        causal_chain=[Claim(text="timeout", evidence_ids=["E-001"])],
    )
    captured: list[str] = []

    class DummyLLM:
        def ask_json(self, prompt: str, schema, reserve_verify: bool = False, prefer=None):
            captured.append(prompt)
            return LLMVerificationResponse(supported=True)

    check_support(diag, store, DummyLLM())  # type: ignore[arg-type]
    assert "context_evidence" in captured[0]
    assert "E-002" in captured[0]
    assert "pool=2" in captured[0]


def test_eval_scores_wrong_diagnosed_and_strict_keywords() -> None:
    from eval.run_eval import score

    res, _ = _sample_package("pool")
    res.diagnosis.confidence = "low"
    ans = {
        "fault": "independent_case",
        "is_incident": True,
        "domain": "data_pipeline",
        "status": "diagnosed",
        "required_keywords": ["pool", "exhausted"],
    }
    row = score(res, ans)
    assert row["root_cause_ok"] is False
    assert row["wrong_diagnosed"] is True
    assert row["wrong_but_confident"] is False
