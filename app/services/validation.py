import re
from dataclasses import dataclass, field
from typing import Any

from app.services.normalization import (
    normalize_email,
    normalize_phone,
    normalize_name,
    normalize_city,
    normalize_ctc,
    is_valid_email,
    is_valid_phone,
)

from app.services.normalization import (
    normalize_email,
    normalize_phone,
    normalize_name,
    normalize_city,
    normalize_ctc,
    normalize_rate,
    is_valid_email,
    is_valid_phone,
)

@dataclass
class ValidationIssue:
    source: str
    row_number: int
    field: str
    value: Any
    issue_type: str
    severity: str
    message: str


@dataclass
class ValidationResult:
    valid: bool
    issues: list[ValidationIssue] = field(default_factory=list)


def looks_like_email(value: str) -> bool:
    """Return True when a value appears intended to be an email."""
    value = str(value).strip()

    return "@" in value or value.lower().endswith(
        (".com", ".in", ".org")
    )


def validate_record(
    record: dict,
    source: str,
    row_number: int,
) -> ValidationResult:

    issues = []

    name = str(record.get("name", "")).strip()
    email = str(record.get("email", "")).strip()
    phone = str(record.get("phone", "")).strip()
    city = str(record.get("city", "")).strip()

    # ---------------------------------------------------------
    # Name
    # ---------------------------------------------------------

    if not name:
        issues.append(
            ValidationIssue(
                source=source,
                row_number=row_number,
                field="name",
                value=name,
                issue_type="missing_required_field",
                severity="error",
                message="Name is missing.",
            )
        )

    elif name.lower() in {
        "name",
        "full name",
        "worker_name",
        "phone number",
    }:
        issues.append(
            ValidationIssue(
                source=source,
                row_number=row_number,
                field="name",
                value=name,
                issue_type="embedded_header",
                severity="error",
                message="Record appears to contain a header value.",
            )
        )

    # ---------------------------------------------------------
    # Email
    # ---------------------------------------------------------

    if email:

        normalized_email = normalize_email(email)

        if looks_like_email(email) and not is_valid_email(
            normalized_email
        ):
            issues.append(
                ValidationIssue(
                    source=source,
                    row_number=row_number,
                    field="email",
                    value=email,
                    issue_type="invalid_email",
                    severity="error",
                    message="Email value is malformed.",
                )
            )

        elif not looks_like_email(email):
            issues.append(
                ValidationIssue(
                    source=source,
                    row_number=row_number,
                    field="email",
                    value=email,
                    issue_type="unexpected_email_value",
                    severity="error",
                    message="Value does not look like an email address.",
                )
            )

    # ---------------------------------------------------------
    # Phone
    # ---------------------------------------------------------

    if phone:

        normalized_phone = normalize_phone(phone)

        if not is_valid_phone(normalized_phone):
            issues.append(
                ValidationIssue(
                    source=source,
                    row_number=row_number,
                    field="phone",
                    value=phone,
                    issue_type="invalid_phone",
                    severity="warning",
                    message="Phone number could not be normalized to a valid 10-digit number.",
                )
            )

    # ---------------------------------------------------------
    # City
    # ---------------------------------------------------------

    if not city:
        issues.append(
            ValidationIssue(
                source=source,
                row_number=row_number,
                field="city",
                value=city,
                issue_type="missing_city",
                severity="warning",
                message="City is missing.",
            )
        )

    # ---------------------------------------------------------
    # CTC
    # ---------------------------------------------------------

    if "ctc" in record:

        ctc = record.get("ctc", "")

        if str(ctc).strip():

            normalized_ctc = normalize_ctc(ctc)

            if normalized_ctc is None:
                issues.append(
                    ValidationIssue(
                        source=source,
                        row_number=row_number,
                        field="ctc",
                        value=ctc,
                        issue_type="invalid_ctc",
                        severity="error",
                        message="Current CTC could not be parsed.",
                    )
                )

    # ---------------------------------------------------------
    # Rate
    # ---------------------------------------------------------

    if "rate" in record:

        rate = str(record.get("rate", "")).strip()

        if rate:

            normalized_rate = normalize_rate(rate)

            if normalized_rate is None:
                issues.append(
                    ValidationIssue(
                        source=source,
                        row_number=row_number,
                        field="rate",
                        value=rate,
                        issue_type="invalid_rate",
                        severity="error",
                        message="Worker rate format is not recognized.",
                    )
                )

    return ValidationResult(
        valid=not any(
            issue.severity == "error"
            for issue in issues
        ),
        issues=issues,
    )