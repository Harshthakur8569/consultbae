import re
import math
from datetime import datetime
from typing import Any


def clean_string(value: Any) -> str:
    """Convert a value to a clean string."""
    if value is None:
        return ""

    value = str(value).strip()

    if value.lower() in {"nan", "none", "null"}:
        return ""

    return value


def normalize_name(value: Any) -> str:
    """
    Normalize a person's name for matching.

    Example:
        '  Rohit Verma  ' -> 'rohit verma'
        'ROHIT VERMA'     -> 'rohit verma'
    """
    value = clean_string(value).lower()

    # Remove extra whitespace
    value = re.sub(r"\s+", " ", value)

    return value


def normalize_email(value: Any) -> str:
    """
    Normalize email addresses.

    Email matching is case-insensitive.
    """
    value = clean_string(value).lower()

    return value


def normalize_phone(value: Any) -> str:
    """
    Normalize Indian phone numbers to a 10-digit representation.

    Supported examples:

        +91-9000000131 -> 9000000131
        919000000131  -> 9000000131
        09000000131   -> 9000000131
        9000000131    -> 9000000131

    Invalid/header values return an empty string.
    """
    value = clean_string(value)

    if not value:
        return ""

    # Keep digits only
    digits = re.sub(r"\D", "", value)

    if not digits:
        return ""

    # Remove +91 / 91 country code
    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]

    # Remove leading 0 from 11-digit local format
    elif digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]

    # Accept only a valid 10-digit Indian number
    if len(digits) == 10 and digits[0] in "6789":
        return digits

    return ""


def normalize_city(value: Any) -> str:
    """
    Normalize city names.

    Keep this mapping conservative so we don't accidentally
    merge unrelated locations.
    """
    value = clean_string(value).lower()

    value = re.sub(r"\s+", " ", value)

    city_mapping = {
        "bengaluru": "bangalore",
        "bangalore": "bangalore",
        "gurgaon": "gurugram",
        "gurugram": "gurugram",
        "new delhi": "delhi",
        "delhi ncr": "delhi",
        "delhi": "delhi",
        "noida": "noida",
    }

    return city_mapping.get(value, value)


def normalize_boolean(value: Any) -> bool | None:
    """
    Normalize values such as:

        Y / Yes / yes -> True
        N / No / no   -> False
    """
    value = clean_string(value).lower()

    if value in {"y", "yes", "true", "1"}:
        return True

    if value in {"n", "no", "false", "0"}:
        return False

    return None


def normalize_skills(value: Any) -> list[str]:
    """
    Convert comma-separated skills into normalized skill names.
    """
    value = clean_string(value)

    if not value:
        return []

    skills = []

    for skill in value.split(","):
        skill = skill.strip().lower()

        if skill:
            skills.append(skill)

    # Remove duplicates while preserving order
    return list(dict.fromkeys(skills))


def normalize_date(value: Any) -> str | None:
    """
    Convert common date formats to YYYY-MM-DD.
    """
    value = clean_string(value)

    if not value:
        return None

    formats = [
        "%d-%m-%Y",
        "%Y-%m-%d",
        "%d-%m-%y",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d %b %Y",
        "%d %B %Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue

    return None


def normalize_ctc(value: Any) -> float | None:
    """
    Normalize CTC into LPA.

    Examples:
        4.2       -> 4.2 LPA
        5.1       -> 5.1 LPA
        417964    -> 4.17964 LPA

    Large numeric values are treated as annual INR
    and converted to LPA.
    """
    value = clean_string(value)

    if not value:
        return None

    # Remove commas, currency symbols and whitespace
    cleaned = re.sub(r"[₹,\s]", "", value)

    # Remove LPA suffix if present
    cleaned = re.sub(r"(?i)lpa$", "", cleaned)

    try:
        number = float(cleaned)
    except ValueError:
        return None

    if not math.isfinite(number):
        return None

    # Values above 100 are assumed to be annual INR
    if number > 100:
        return round(number / 100000, 4)

    return round(number, 4)


def is_valid_email(value: str) -> bool:
    """Basic email validation."""
    if not value:
        return False

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return bool(re.match(pattern, value))


def is_valid_phone(value: str) -> bool:
    """Check whether a normalized phone is valid."""
    return bool(re.fullmatch(r"[6-9]\d{9}", value))


def normalize_rate(value: Any) -> dict | None:
    """
    Normalize Gig Worker rate values while preserving the unit.

    Examples:
        1415/hr      -> {"value": 1415.0, "unit": "hourly"}
        15k/month    -> {"value": 15000.0, "unit": "monthly"}
        72k/month    -> {"value": 72000.0, "unit": "monthly"}
        1500         -> {"value": 1500.0, "unit": "unknown"}
    """

    value = clean_string(value)

    if not value:
        return None

    cleaned = value.lower().strip()

    # Hourly rate
    hourly_match = re.fullmatch(
        r"(\d+(?:\.\d+)?)\s*/\s*hr",
        cleaned,
    )

    if hourly_match:
        return {
            "value": float(hourly_match.group(1)),
            "unit": "hourly",
        }

    # Monthly rate with k
    monthly_k_match = re.fullmatch(
        r"(\d+(?:\.\d+)?)\s*k\s*/\s*month",
        cleaned,
    )

    if monthly_k_match:
        return {
            "value": float(monthly_k_match.group(1)) * 1000,
            "unit": "monthly",
        }

    # Plain numeric rate
    numeric_match = re.fullmatch(
        r"\d+(?:\.\d+)?",
        cleaned,
    )

    if numeric_match:
        return {
            "value": float(cleaned),
            "unit": "unknown",
        }

    return None