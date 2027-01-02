"""Recursive secret redaction for audit traces, error messages, and stderr logs."""

import re
from typing import Any

REDACTED = "[REDACTED]"

SENSITIVE_KEY_TOKENS: tuple[str, ...] = (
    "token",
    "api_key",
    "apikey",
    "authorization",
    "secret",
    "password",
    "passwd",
    "credential",
)

# Order matters: broader header/key-value patterns before standalone token prefixes.
SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+"),
    re.compile(r"(?i)\b(?:api[_-]?key|token|secret|password|credential)\s*[:=]\s*[^\s,;\"']+"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{8,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{10,}\b"),
)


def _is_sensitive_key(key: str) -> bool:
    normalized = key.lower().replace("-", "_")
    return any(token in normalized for token in SENSITIVE_KEY_TOKENS)


def redact_text(text: str) -> str:
    """Scrub known credential/token patterns from free-form text."""
    result = text
    for pattern in SECRET_PATTERNS:
        result = pattern.sub(REDACTED, result)
    return result


def redact_value(value: Any) -> Any:
    """Recursively redact sensitive dict keys and secret patterns in strings."""
    if isinstance(value, dict):
        return {
            key: REDACTED if _is_sensitive_key(str(key)) else redact_value(val)
            for key, val in value.items()
        }
    if isinstance(value, list):
        return [redact_value(item) for item in value]
    if isinstance(value, tuple):
        return [redact_value(item) for item in value]
    if isinstance(value, str):
        return redact_text(value)
    return value
