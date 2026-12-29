"""Secret and PII masking utilities for TRACE AI."""

from __future__ import annotations

import re

_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    # Connection strings with embedded credentials (e.g. postgresql://user:pass@host:5432/db)
    (
        re.compile(
            r"\b((?:postgresql|postgres|mysql|mongodb|redis|amqp|mssql)(?:\+\w+)?://)([^:\s/]+):([^@\s]+)@",
            re.IGNORECASE,
        ),
        r"\1[REDACTED]:[REDACTED]@",
    ),
    # Credentials in any other URL (e.g. https://user:pass@host)
    (
        re.compile(r"\b([a-z][a-z0-9+.\-]*://)(?!\[REDACTED\])[^:\s/@]+:[^@\s/]+@", re.IGNORECASE),
        r"\1[REDACTED]:[REDACTED]@",
    ),
    # AWS access key IDs
    (re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "[REDACTED_KEY]"),
    # Bare JWTs
    (
        re.compile(r"\beyJ[A-Za-z0-9_\-]{5,}\.[A-Za-z0-9_\-]{5,}\.[A-Za-z0-9_\-]*"),
        "[REDACTED_JWT]",
    ),
    # Escaped JSON secrets, e.g. \"password\": \"x\"
    (
        re.compile(
            r"""(?i)(\\+")([A-Za-z0-9_]*(?:api[_-]?key|token|secret[_-]?key|secret|password|passwd|pwd|access[_-]?key|private[_-]?key))(\\+")(\s*:\s*)(\\+")(.+?)(?=\5)"""
        ),
        r"\1\2\3\4\5[REDACTED]",
    ),
    # Free text: "password is X" / "password was X"
    (
        re.compile(r"(?i)\b((?:password|passwd|pwd)\s+(?:is|was)\s+)(?!\[REDACTED)\S+"),
        r"\1[REDACTED]",
    ),
    # Private key blocks
    (
        re.compile(
            r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"
        ),
        "[REDACTED_PRIVATE_KEY]",
    ),
    # Bearer tokens
    (
        re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{8,}", re.IGNORECASE),
        "Bearer [REDACTED]",
    ),
    # Basic auth credentials (Authorization: Basic <token> or Basic <base64-with-nonalpha-or-padding>)
    (
        re.compile(r"\b(Authorization\s*:\s*Basic\s+)\S+", re.IGNORECASE),
        r"\1[REDACTED]",
    ),
    (
        re.compile(r"\bBasic\s+(?=[A-Za-z0-9+/]*[0-9+/=])[A-Za-z0-9+/]{8,}={0,2}(?!\S)"),
        "Basic [REDACTED]",
    ),
    # Google OAuth2 access tokens (ya29.*)
    (
        re.compile(r"\bya29\.[A-Za-z0-9_\-\.]{10,}"),
        "[REDACTED_KEY]",
    ),
    # Common prefixed API keys / tokens
    (
        re.compile(r"\b(?:sk|pk|rk|ghp|gho|xoxb|xoxp|gsk|AIza)[-_A-Za-z0-9]{10,}\b"),
        "[REDACTED_KEY]",
    ),
    # Key=value or JSON "key": "value" secrets (including prefixed keys like DB_PASSWORD, client_secret)
    (
        re.compile(
            r"(?i)(['\"]?)([A-Za-z0-9_]*(?:api[_-]?key|token|secret[_-]?key|secret|password|passwd|pwd|access[_-]?key|auth[_-]?token|private[_-]?key))\1\s*([:=])\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s'\",;}\]]+))"
        ),
        lambda m: f"{m.group(1)}{m.group(2)}{m.group(1)}{m.group(3)}"
        + (f'"{ "[REDACTED]" }"' if m.group(4) is not None else (f"'[REDACTED]'" if m.group(5) is not None else "[REDACTED]")),
    ),
    # Email addresses
    (
        re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"),
        "[REDACTED_EMAIL]",
    ),
    # Phone numbers (e.g. +1-555-123-4567, (555) 123-4567, 555.123.4567, 5551234567)
    (
        re.compile(r"(?<!\w)(?:(?:\+?\d{1,3}[-.\s])?(?:\(\d{3}\)|\d{3})[-.\s]\d{3}[-.\s]\d{4}|\d{10})(?!\w)"),
        "[REDACTED_PHONE]",
    ),
]


def mask(text: str) -> str:
    """Redact API keys, tokens, passwords, connection strings, emails, and phone numbers."""
    if not text:
        return text
    masked = text
    for pattern, replacement in _PATTERNS:
        masked = pattern.sub(replacement, masked)
    return masked
