import re
from typing import Optional

import bleach


def sanitize_html(text: str) -> str:
    return bleach.clean(text, tags=[], strip=True)


def sanitize_text(text: Optional[str]) -> Optional[str]:
    if text is None:
        return None
    return sanitize_html(text.strip())


def is_valid_academic_year(year: str) -> bool:
    return bool(re.match(r"^\d{4}-\d{2,4}$", year))


def is_valid_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_rating(value: float, min_val: float, max_val: float) -> bool:
    return min_val <= value <= max_val
