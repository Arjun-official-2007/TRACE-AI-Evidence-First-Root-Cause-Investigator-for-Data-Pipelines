"""Configuration loading for TRACE AI."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables and .env."""

    provider: str
    gemini_api_key: Optional[str]
    gemini_model: str
    groq_api_key: Optional[str]
    groq_model: str
    baseline_deviation_threshold: float = 0.30
    history_zscore_threshold: float = 2.5
    min_relative_change: float = 0.10
    min_history_points: int = 3
    max_log_lines: int = 80
    llm_timeout_seconds: int = 30
    max_investigation_rounds: int = 3
    max_llm_calls: int = 10
    temperature: float = 0.0


def _get_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return float(raw)


def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


def load_settings(env_path: Optional[Path] = None) -> Settings:
    """Load settings from .env (if present) and environment variables."""
    load_dotenv(dotenv_path=env_path, override=False)

    provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
    if provider not in {"gemini", "groq"}:
        provider = "gemini"

    return Settings(
        provider=provider,
        gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip(),
        groq_api_key=os.getenv("GROQ_API_KEY") or None,
        groq_model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip(),
        baseline_deviation_threshold=_get_float("BASELINE_DEVIATION_THRESHOLD", 0.30),
        history_zscore_threshold=_get_float("HISTORY_ZSCORE_THRESHOLD", 2.5),
        min_relative_change=_get_float("MIN_RELATIVE_CHANGE", 0.10),
        min_history_points=_get_int("MIN_HISTORY_POINTS", 3),
        max_log_lines=_get_int("MAX_LOG_LINES", 80),
        llm_timeout_seconds=_get_int("LLM_TIMEOUT_SECONDS", 30),
        max_investigation_rounds=_get_int("MAX_INVESTIGATION_ROUNDS", 3),
        max_llm_calls=_get_int("MAX_LLM_CALLS", 10),
        temperature=0.0,
    )
