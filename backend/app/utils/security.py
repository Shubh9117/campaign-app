"""OWASP-aligned security utilities."""
import html
import re
from typing import Any, Optional

import bleach


ALLOWED_TAGS: list[str] = []
ALLOWED_ATTRS: dict = {}


def sanitize_input(value: str, max_length: int = 2000) -> str:
    cleaned = bleach.clean(value, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=True)
    cleaned = cleaned.strip()
    return cleaned[:max_length]


def sanitize_dict(data: dict[str, Any], max_length: int = 2000) -> dict[str, Any]:
    result = {}
    for k, v in data.items():
        if isinstance(v, str):
            result[k] = sanitize_input(v, max_length)
        elif isinstance(v, dict):
            result[k] = sanitize_dict(v, max_length)
        elif isinstance(v, list):
            result[k] = [sanitize_input(i, max_length) if isinstance(i, str) else i for i in v]
        else:
            result[k] = v
    return result


def is_valid_object_id(value: str) -> bool:
    return bool(re.match(r"^[a-f0-9]{24}$", value))


def mask_email(email: str) -> str:
    parts = email.split("@")
    if len(parts) != 2:
        return "***"
    local, domain = parts
    if len(local) <= 2:
        return f"{'*' * len(local)}@{domain}"
    return f"{local[0]}{'*' * (len(local) - 2)}{local[-1]}@{domain}"


def mask_sensitive_fields(data: dict, fields: list[str] = None) -> dict:
    if fields is None:
        fields = ["password", "password_hash", "api_key", "smtp_password", "secret"]
    result = dict(data)
    for field in fields:
        if field in result:
            result[field] = "***REDACTED***"
    return result


SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
}
