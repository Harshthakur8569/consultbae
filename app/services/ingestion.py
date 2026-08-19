import json
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Person, PersonSource, MatchReview

from app.services.normalization import (
    normalize_email,
    normalize_phone,
    normalize_name,
    normalize_city,
    normalize_ctc,
    normalize_rate,
)

from app.services.validation import validate_record
from app.services.matching import find_best_match


DATA_DIR = Path("data")


def load_source1():
    df = pd.read_csv(
        DATA_DIR / "source1_naukri_applicants.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append({
            "source": "source1_naukri",
            "source_row": index + 2,
            "name": row["Full Name"],
            "email": row["Email"],
            "phone": row["Phone"],
            "city": row["City"],
            "experience_years": row["Experience (Years)"],
            "ctc": row["Current CTC"],
            "skills": row["Skills"],
            "applied_date": row["Applied Date"],
        })

    return records


def load_source2():
    df = pd.read_csv(
        DATA_DIR / "source2_gig_workers.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append({
            "source": "source2_gig_workers",
            "source_row": index + 2,
            "name": row["worker_name"],
            "email": row["email_id"],
            "phone": "",
            "city": row["location"],
            "rate": row["rate"],
            "status": row["status"],
            "skills": row["skill_tags"],
        })

    return records


def load_source3():
    df = pd.read_csv(
        DATA_DIR / "source3_cbnexus_contacts.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append({
            "source": "source3_cbnexus",
            "source_row": index + 2,
            "name": row["Name"],
            "email": "",
            "phone": row["Phone Number"],
            "city": row["City"],
            "verified": row["Verified"],
            "projects_completed": row["Projects Completed"],
        })

    return records


def load_all_records():
    return (
        load_source1()
        + load_source2()
        + load_source3()
    )


def normalize_record(record):
    normalized = {
        **record,
        "normalized_name": normalize_name(record.get("name")),
        "normalized_email": normalize_email(record.get("email")),
        "normalized_phone": normalize_phone(record.get("phone")),
        "normalized_city": normalize_city(record.get("city")),
    }

    return normalized


def to_float(value):
    if value is None or str(value).strip() == "":
        return None

    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def create_person_from_record(record):
    experience = to_float(
        record.get("experience_years")
    )

    ctc = normalize_ctc(
        record.get("ctc")
    )

    person = Person(
        name=record.get("name", "").strip(),
        email=record.get("normalized_email") or None,
        phone=record.get("normalized_phone") or None,
        city=record.get("normalized_city") or None,
        experience_years=experience,
        current_ctc_lpa=ctc,
        verified=record.get("verified") or None,
        projects_completed=to_float(
            record.get("projects_completed")
        ),
        status=record.get("status") or None,
    )

    return person


def update_person_from_record(person, record):
    """
    Enrich an existing canonical person.

    Existing non-empty values are preserved.
    Missing values can be filled from another source.
    """

    if not person.email and record.get("normalized_email"):
        person.email = record["normalized_email"]

    if not person.phone and record.get("normalized_phone"):
        person.phone = record["normalized_phone"]

    if not person.city and record.get("normalized_city"):
        person.city = record["normalized_city"]

    if not person.experience_years:
        experience = to_float(
            record.get("experience_years")
        )

        if experience is not None:
            person.experience_years = experience

    if not person.current_ctc_lpa:
        ctc = normalize_ctc(
            record.get("ctc")
        )

        if ctc is not None:
            person.current_ctc_lpa = ctc

    if not person.verified and record.get("verified"):
        person.verified = record["verified"]

    if not person.projects_completed:
        projects = to_float(
            record.get("projects_completed")
        )

        if projects is not None:
            person.projects_completed = int(projects)

    if not person.status and record.get("status"):
        person.status = record["status"]


def get_existing_people(db):
    return db.query(Person).all()


def person_to_matching_dict(person):
    return {
        "id": person.id,
        "name": person.name,
        "email": person.email or "",
        "phone": person.phone or "",
        "city": person.city or "",
    }


def save_source_record(
    db,
    person,
    record,
):
    existing = (
        db.query(PersonSource)
        .filter(
            PersonSource.source_name == record["source"],
            PersonSource.source_row == record["source_row"],
        )
        .first()
    )

    if existing:
        return existing

    source = PersonSource(
        person_id=person.id,
        source_name=record["source"],
        source_row=record["source_row"],
        raw_data=json.dumps(
            record,
            default=str,
        ),
    )

    db.add(source)

    return source


def save_review(
    db,
    record,
    result,
):
    existing = (
        db.query(MatchReview)
        .filter(
            MatchReview.source_name == record["source"],
            MatchReview.source_row == record["source_row"],
            MatchReview.status == "pending",
        )
        .first()
    )

    if existing:
        return existing

    review = MatchReview(
        source_name=record["source"],
        source_row=record["source_row"],
        candidate_name=record.get("name"),
        matched_person_id=result.person_id,
        confidence=result.confidence,
        reason=result.reason,
        status="pending",
    )

    db.add(review)

    return review


def ingest():

    db: Session = SessionLocal()

    statistics = {
    "total": 0,
    "created": 0,
    "merged": 0,
    "review": 0,
    "rejected": 0,
    "skipped": 0,
}

    try:

        records = load_all_records()

        for raw_record in records:

            statistics["total"] += 1

            # -------------------------------------------------
            # Idempotency: source row already processed
            # -------------------------------------------------

            existing_source = (
                db.query(PersonSource)
                .filter(
                    PersonSource.source_name == raw_record["source"],
                    PersonSource.source_row == raw_record["source_row"],
                )
                .first()
            )

            if existing_source:
                statistics["skipped"] += 1
                continue
            
            # -------------------------------------------------
            # Idempotency: source row already waiting for review
            # -------------------------------------------------

            existing_review = (
                db.query(MatchReview)
                .filter(
                    MatchReview.source_name == raw_record["source"],
                    MatchReview.source_row == raw_record["source_row"],
                    MatchReview.status == "pending",
                )
                .first()
            )

            if existing_review:
                continue
            
            validation = validate_record(
                raw_record,
                raw_record["source"],
                raw_record["source_row"],
            )

            # -------------------------------------------------
            # Reject records with validation errors
            # -------------------------------------------------

            if not validation.valid:

                statistics["rejected"] += 1

                continue

            record = normalize_record(raw_record)

            existing_people = get_existing_people(db)

            existing_dicts = [
                person_to_matching_dict(person)
                for person in existing_people
            ]

            result = find_best_match(
                record,
                existing_dicts,
            )

            # -------------------------------------------------
            # Manual review
            # -------------------------------------------------

            if result.review_required:

                statistics["review"] += 1

                save_review(
                    db,
                    record,
                    result,
                )

                continue

            # -------------------------------------------------
            # Existing person
            # -------------------------------------------------

            if result.matched:

                person = db.get(
                    Person,
                    result.person_id,
                )

                update_person_from_record(
                    person,
                    record,
                )

                save_source_record(
                    db,
                    person,
                    raw_record,
                )

                statistics["merged"] += 1

                continue

            # -------------------------------------------------
            # New person
            # -------------------------------------------------

            person = create_person_from_record(
                record
            )

            db.add(person)

            db.flush()

            save_source_record(
                db,
                person,
                raw_record,
            )

            statistics["created"] += 1

        db.commit()

        print("=" * 60)
        print("INGESTION COMPLETE")
        print("=" * 60)

        for key, value in statistics.items():
            print(f"{key}: {value}")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


if __name__ == "__main__":
    ingest()