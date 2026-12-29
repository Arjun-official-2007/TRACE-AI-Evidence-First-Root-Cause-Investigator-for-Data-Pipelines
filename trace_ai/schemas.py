"""Pydantic data schemas for TRACE AI."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator

DomainType = Literal[
    "data_pipeline",
    "schema_contract",
    "sql_transform",
    "cloud_service",
    "auth_connectivity",
    "config_change",
    "api_dependency",
    "data_quality",
    "application_code",
    "unknown",
]

SeverityType = Literal["none", "low", "medium", "high", "critical"]
HypothesisStatus = Literal["supported", "rejected", "unknown"]
DiagnosisStatus = Literal["diagnosed", "inconclusive"]
ConfidenceLevel = Literal["high", "medium", "low"]


class Signal(BaseModel):
    """Input alert signal describing a potential incident."""

    time: datetime
    service: str
    metric: Optional[str] = None
    value: Optional[float] = None
    baseline: Optional[float] = None
    message: Optional[str] = None

    @field_validator("time", mode="after")
    @classmethod
    def _ensure_utc(cls, v: datetime) -> datetime:
        return v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v


class Evidence(BaseModel):
    """Single masked evidence record collected from a data source."""

    id: str
    source: str
    time: datetime
    service: str
    text: str

    @field_validator("time", mode="after")
    @classmethod
    def _ensure_utc(cls, v: datetime) -> datetime:
        return v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v


class Detection(BaseModel):
    """Rule-based triage decision and severity assignment."""

    is_incident: bool
    severity: SeverityType
    deviation_percent: Optional[float] = None
    reason: str


class Hypothesis(BaseModel):
    """Candidate root cause hypothesis with supporting and contradicting evidence."""

    statement: str
    status: HypothesisStatus
    supporting_ids: list[str] = Field(default_factory=list)
    contradicting_ids: list[str] = Field(default_factory=list)


class Claim(BaseModel):
    """Single causal step backed by evidence IDs."""

    text: str
    evidence_ids: list[str] = Field(default_factory=list)


class DisproofCheck(BaseModel):
    """A falsifiable condition that must hold if the root cause is right."""

    condition: str
    result: Literal["holds", "fails", "unknown"]
    evidence_ids: list[str] = Field(default_factory=list)


class Diagnosis(BaseModel):
    """Structured root-cause diagnosis."""

    status: DiagnosisStatus
    domain: DomainType = "unknown"
    root_cause: str
    causal_chain: list[Claim] = Field(default_factory=list)
    hypotheses: list[Hypothesis] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    confidence: ConfidenceLevel = "low"
    confidence_reason: str = ""
    checks: list[DisproofCheck] = Field(default_factory=list)


class ToolRequest(BaseModel):
    """Optional request from the investigator LLM for more evidence."""

    tool: str
    services: list[str] = Field(default_factory=list)
    keyword: Optional[str] = None


class LLMInvestigationResponse(BaseModel):
    """Structured JSON output expected from each investigation LLM call."""

    domain: DomainType = "unknown"
    root_cause: str
    causal_chain: list[Claim] = Field(default_factory=list)
    hypotheses: list[Hypothesis] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    need_more: Optional[ToolRequest] = None
    inconclusive: bool = False


class LLMVerificationResponse(BaseModel):
    """Structured JSON output expected from the verification LLM call."""

    supported: bool
    unsupported_claims: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    reason: str = ""
    checks: list[DisproofCheck] = Field(default_factory=list)


class Action(BaseModel):
    """Single proposed remediation action backed by evidence IDs."""

    text: str
    why: str
    command: Optional[str] = None
    evidence_ids: list[str] = Field(default_factory=list)


class Risk(BaseModel):
    """Potential risk of applying the proposed remediation."""

    text: str
    level: Literal["low", "medium", "high"] = "medium"


class Impact(BaseModel):
    """Deterministic downstream impact computed from dependencies.json."""

    services: list[str] = Field(default_factory=list)
    severity: SeverityType = "low"


class LLMRemediationResponse(BaseModel):
    """Structured JSON output expected from the remediation proposal LLM call."""

    actions: list[Action] = Field(default_factory=list)
    risks: list[Risk] = Field(default_factory=list)
    validation: list[str] = Field(default_factory=list)
    rollback: str = ""


class Remediation(BaseModel):
    """Verified remediation proposal with deterministic impact."""

    actions: list[Action] = Field(default_factory=list)
    risks: list[Risk] = Field(default_factory=list)
    validation: list[str] = Field(default_factory=list)
    rollback: str = ""
    impact: Impact = Field(default_factory=Impact)


class ApprovalPackage(BaseModel):
    """Self-contained human-review package for a diagnosed incident."""

    package_id: str
    created_at: datetime
    signal: Signal
    severity: SeverityType
    root_cause: str
    confidence: ConfidenceLevel
    cited_evidence: list[Evidence] = Field(default_factory=list)
    remediation: Remediation


DecisionChoice = Literal["approve", "reject", "return"]


class Decision(BaseModel):
    """Human approval decision recorded against a specific package hash."""

    package_id: str
    choice: DecisionChoice
    reviewer: str
    comment: str = ""
    package_hash: str
    time: datetime


class Result(BaseModel):
    """Top-level investigation output."""

    signal: Signal
    detection: Detection
    diagnosis: Optional[Diagnosis] = None
    remediation: Optional[Remediation] = None
    evidence: list[Evidence] = Field(default_factory=list)
    timeline: list[Evidence] = Field(default_factory=list)
    usage: dict[str, Any] = Field(default_factory=dict)
