from dataclasses import dataclass
from typing import Optional

from rapidfuzz.fuzz import ratio

from app.services.normalization import (
    normalize_name,
    normalize_email,
    normalize_phone,
    normalize_city,
)


@dataclass
class MatchResult:
    matched: bool
    confidence: float
    reason: str
    person_id: Optional[int] = None
    review_required: bool = False


def calculate_match(
    candidate: dict,
    existing: dict,
) -> MatchResult:
    """
    Compare two person records.

    Matching priority:

    1. Exact email
    2. Exact phone
    3. Name + city
    4. Fuzzy name + supporting information

    Conflicting phone numbers are treated as strong evidence
    that two records should NOT be automatically merged.
    """

    candidate_email = normalize_email(candidate.get("email"))
    existing_email = normalize_email(existing.get("email"))

    candidate_phone = normalize_phone(candidate.get("phone"))
    existing_phone = normalize_phone(existing.get("phone"))

    candidate_name = normalize_name(candidate.get("name"))
    existing_name = normalize_name(existing.get("name"))

    candidate_city = normalize_city(candidate.get("city"))
    existing_city = normalize_city(existing.get("city"))

    email_conflict = (
        bool(candidate_email)
        and bool(existing_email)
        and candidate_email != existing_email
    )

    phone_conflict = (
        bool(candidate_phone)
        and bool(existing_phone)
        and candidate_phone != existing_phone
    )

    # ---------------------------------------------------------
    # 1. Exact phone
    # ---------------------------------------------------------
    #
    # Phone is a strong identifier.
    # Even if emails differ, the exact phone match is strong
    # enough to identify the person.
    # ---------------------------------------------------------

    if (
        candidate_phone
        and existing_phone
        and candidate_phone == existing_phone
    ):
        return MatchResult(
        matched=True,
        confidence=0.98,
        reason=(
            "exact_phone_email_conflict"
            if email_conflict
            else "exact_phone"
        ),
        person_id=existing.get("id"),
        review_required=email_conflict,
    )

    # ---------------------------------------------------------
    # 2. Exact email
    # ---------------------------------------------------------

    if (
        candidate_email
        and existing_email
        and candidate_email == existing_email
    ):
        return MatchResult(
            matched=True,
            confidence=1.0,
            reason="exact_email",
            person_id=existing.get("id"),
            review_required=phone_conflict,
        )

    # ---------------------------------------------------------
    # 3. Conflicting phone numbers
    # ---------------------------------------------------------
    #
    # Same name + same city is NOT enough when both records
    # contain different phone numbers.
    # ---------------------------------------------------------

    if phone_conflict:
        return MatchResult(
            matched=False,
            confidence=0.0,
            reason="conflicting_phone",
            person_id=None,
            review_required=True,
        )

    # ---------------------------------------------------------
    # 4. Exact name + city
    # ---------------------------------------------------------

    if (
        candidate_name
        and existing_name
        and candidate_name == existing_name
        and candidate_city
        and existing_city
        and candidate_city == existing_city
    ):

        # Same name/city but different emails.
        #
        # This is potentially the same person, but we don't
        # have enough evidence for an automatic merge.
        if email_conflict:
            return MatchResult(
                matched=False,
                confidence=0.75,
                reason="name_city_email_conflict",
                person_id=existing.get("id"),
                review_required=True,
            )

        return MatchResult(
            matched=True,
            confidence=0.90,
            reason="exact_name_and_city",
            person_id=existing.get("id"),
            review_required=False,
        )

    # ---------------------------------------------------------
    # 5. Fuzzy name + city
    # ---------------------------------------------------------

    if candidate_name and existing_name:

        name_similarity = ratio(
            candidate_name,
            existing_name,
        ) / 100

        city_matches = (
            bool(candidate_city)
            and bool(existing_city)
            and candidate_city == existing_city
        )

        if (
            name_similarity >= 0.90
            and city_matches
            and not phone_conflict
        ):

            if email_conflict:
                return MatchResult(
                    matched=False,
                    confidence=0.70,
                    reason="fuzzy_name_email_conflict",
                    person_id=existing.get("id"),
                    review_required=True,
                )

            return MatchResult(
                matched=True,
                confidence=0.80,
                reason="fuzzy_name_and_city",
                person_id=existing.get("id"),
            )

    # ---------------------------------------------------------
    # 6. No reliable match
    # ---------------------------------------------------------

    return MatchResult(
        matched=False,
        confidence=0.0,
        reason="no_reliable_match",
        person_id=None,
        review_required=False,
    )


def find_best_match(
    candidate: dict,
    existing_people: list[dict],
) -> MatchResult:
    """
    Find the strongest candidate match.

    Review-required matches are returned when there is no
    stronger automatic match.
    """

    best_match = MatchResult(
        matched=False,
        confidence=0.0,
        reason="no_reliable_match",
        person_id=None,
        review_required=False,
    )

    for existing in existing_people:

        result = calculate_match(
            candidate,
            existing,
        )

        if result.confidence > best_match.confidence:
            best_match = result

    return best_match