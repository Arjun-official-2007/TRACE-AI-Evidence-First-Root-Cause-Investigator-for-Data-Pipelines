"""Pydantic data schemas for TRACE AI."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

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


class Evidence(BaseModel):
    """Single masked evidence record collected from a data source."""

    id: str
    source: str
    time: datetime
    service: str
    text: str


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


class Result(BaseModel):
    """Top-level investigation output."""

    signal: Signal
    detection: Detection
    diagnosis: Optional[Diagnosis] = None
    evidence: list[Evidence] = Field(default_factory=list)
    timeline: list[Evidence] = Field(default_factory=list)
    usage: dict[str, Any] = Field(default_factory=dict)
