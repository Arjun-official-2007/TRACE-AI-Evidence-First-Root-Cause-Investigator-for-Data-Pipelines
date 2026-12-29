"""LLM client with Gemini primary, Groq backup, JSON validation, and call budgeting."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any, Type, TypeVar

from pydantic import BaseModel, ValidationError

from trace_ai.config import Settings

T = TypeVar("T", bound=BaseModel)


class LLMUnavailable(Exception):
    """Raised when both primary and backup LLM providers fail or budget is exhausted."""


class LLM:
    """Wrapper around google-genai (Gemini) and groq with strict call and token accounting."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.calls_used: int = 0
        self.prompt_tokens: int = 0
        self.completion_tokens: int = 0
        self.total_tokens: int = 0
        self.call_log: list[dict[str, Any]] = []

    def remaining_calls(self, reserve_verify: bool = False) -> int:
        reserve = 1 if reserve_verify else 0
        return max(0, self.settings.max_llm_calls - reserve - self.calls_used)

    def usage_summary(self) -> dict[str, Any]:
        return {
            "total_calls": self.calls_used,
            "max_calls": self.settings.max_llm_calls,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "calls": list(self.call_log),
        }

    def _provider_order(self, prefer: str | None = None) -> list[str]:
        base = ["groq", "gemini"] if self.settings.provider == "groq" else ["gemini", "groq"]
        if prefer in {"gemini", "groq"} and prefer != base[0]:
            return [prefer, base[0]]
        return base

    def _call_gemini(self, prompt: str, schema: Type[T]) -> tuple[str, int, int, int, str]:
        if not self.settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.settings.gemini_api_key)
        response = client.models.generate_content(
            model=self.settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=self.settings.temperature,
                seed=42,
                response_mime_type="application/json",
                response_schema=schema,
                http_options=types.HttpOptions(timeout=self.settings.llm_timeout_seconds * 1000),
            ),
        )
        meta = getattr(response, "usage_metadata", None)
        p_tok = int(getattr(meta, "prompt_token_count", 0) or 0)
        c_tok = int(getattr(meta, "candidates_token_count", 0) or 0)
        t_tok = int(getattr(meta, "total_token_count", 0) or (p_tok + c_tok))
        text = response.text or ""
        return text, p_tok, c_tok, t_tok, self.settings.gemini_model

    def _call_groq(self, prompt: str, schema: Type[T]) -> tuple[str, int, int, int, str]:
        if not self.settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")
        from groq import Groq

        client = Groq(
            api_key=self.settings.groq_api_key,
            timeout=self.settings.llm_timeout_seconds,
        )
        schema_json = json.dumps(schema.model_json_schema(), indent=2)
        resp = client.chat.completions.create(
            model=self.settings.groq_model,
            temperature=self.settings.temperature,
            seed=42,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Respond ONLY with valid JSON matching this JSON Schema:\n"
                        f"{schema_json}"
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )
        usage = getattr(resp, "usage", None)
        p_tok = int(getattr(usage, "prompt_tokens", 0) or 0)
        c_tok = int(getattr(usage, "completion_tokens", 0) or 0)
        t_tok = int(getattr(usage, "total_tokens", 0) or (p_tok + c_tok))
        text = resp.choices[0].message.content or ""
        return text, p_tok, c_tok, t_tok, self.settings.groq_model

    def _record_call(
        self,
        provider: str,
        model: str,
        p_tok: int,
        c_tok: int,
        t_tok: int,
        status: str,
    ) -> None:
        self.calls_used += 1
        self.prompt_tokens += p_tok
        self.completion_tokens += c_tok
        self.total_tokens += t_tok
        self.call_log.append(
            {
                "call_index": self.calls_used,
                "time": datetime.now(timezone.utc).isoformat(),
                "provider": provider,
                "model": model,
                "prompt_tokens": p_tok,
                "completion_tokens": c_tok,
                "total_tokens": t_tok,
                "status": status,
            }
        )

    def ask_json(
        self,
        prompt: str,
        schema: Type[T],
        reserve_verify: bool = False,
        prefer: str | None = None,
    ) -> T:
        """Call primary provider (with 1 retry on bad JSON or transient error), falling back to backup."""
        errors: list[str] = []

        for provider in self._provider_order(prefer=prefer):
            model_name = (
                self.settings.gemini_model if provider == "gemini" else self.settings.groq_model
            )
            bad_json_retried = False
            transient_retries = 0
            max_transient_retries = 3
            while True:
                if self.remaining_calls(reserve_verify=reserve_verify) <= 0:
                    raise LLMUnavailable("LLM call budget exhausted")

                call_prompt = prompt
                if bad_json_retried:
                    call_prompt = (
                        f"{prompt}\n\nIMPORTANT: Your previous response was not valid JSON "
                        "matching the required schema. Return ONLY valid JSON."
                    )

                try:
                    if provider == "gemini":
                        raw_text, p_tok, c_tok, t_tok, model_name = self._call_gemini(
                            call_prompt, schema
                        )
                    else:
                        raw_text, p_tok, c_tok, t_tok, model_name = self._call_groq(
                            call_prompt, schema
                        )
                except Exception as exc:
                    self._record_call(provider, model_name, 0, 0, 0, f"error:{type(exc).__name__}")
                    errors.append(f"{provider}: {type(exc).__name__}")
                    msg = str(exc).lower()
                    is_transient = any(
                        tok in msg
                        for tok in ("429", "rate", "limit", "500", "502", "503", "504", "timeout", "server", "unavailable")
                    )
                    if is_transient and transient_retries < max_transient_retries:
                        transient_retries += 1
                        time.sleep(2 ** transient_retries)
                        continue
                    break  # provider failed; try backup provider

                try:
                    parsed = schema.model_validate_json(raw_text)
                    self._record_call(provider, model_name, p_tok, c_tok, t_tok, "ok")
                    return parsed
                except (ValidationError, json.JSONDecodeError) as exc:
                    self._record_call(provider, model_name, p_tok, c_tok, t_tok, "bad_json")
                    errors.append(f"{provider} bad_json: {type(exc).__name__}")
                    if not bad_json_retried:
                        bad_json_retried = True
                        continue
                    break

        raise LLMUnavailable("; ".join(errors) if errors else "No LLM provider available")
