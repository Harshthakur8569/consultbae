import json
from tempfile import template
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates


from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Person, PersonSource, MatchReview
from app.schemas import (
    PersonListResponse,
    PersonResponse,
    ReviewResponse,
    ReviewDecisionResponse,
    StatsResponse,
)
import json
from pathlib import Path
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
import pandas as pd

from app.services.normalization import (
    normalize_email,
    normalize_phone,
    normalize_city,
    normalize_ctc,
)

app = FastAPI(
    title="ConsultBae Candidate Data Platform",
    description=(
        "Canonical candidate management, "
        "source reconciliation and review workflow."
    ),
    version="1.0.0",
)

templates = Jinja2Templates(
    directory="app/templates"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)





def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()





def load_review_source_record(
    source_name: str,
    source_row: int,
):
    if source_name == "source1_naukri":
        file_path = Path(
            "data/source1_naukri_applicants.csv"
        )

        df = pd.read_csv(
            file_path,
            dtype=str,
        ).fillna("")

        row = df.iloc[source_row - 2]

        return {
            "source": source_name,
            "source_row": source_row,
            "name": row["Full Name"],
            "email": row["Email"],
            "phone": row["Phone"],
            "city": row["City"],
            "experience_years": row[
                "Experience (Years)"
            ],
            "ctc": row["Current CTC"],
            "skills": row["Skills"],
            "applied_date": row["Applied Date"],
        }

    if source_name == "source2_gig_workers":
        file_path = Path(
            "data/source2_gig_workers.csv"
        )

        df = pd.read_csv(
            file_path,
            dtype=str,
        ).fillna("")

        row = df.iloc[source_row - 2]

        return {
            "source": source_name,
            "source_row": source_row,
            "name": row["worker_name"],
            "email": row["email_id"],
            "phone": "",
            "city": row["location"],
            "rate": row["rate"],
            "status": row["status"],
            "skills": row["skill_tags"],
        }

    if source_name == "source3_cbnexus":
        file_path = Path(
            "data/source3_cbnexus_contacts.csv"
        )

        df = pd.read_csv(
            file_path,
            dtype=str,
        ).fillna("")

        row = df.iloc[source_row - 2]

        return {
            "source": source_name,
            "source_row": source_row,
            "name": row["Name"],
            "email": "",
            "phone": row["Phone Number"],
            "city": row["City"],
            "verified": row["Verified"],
            "projects_completed": row[
                "Projects Completed"
            ],
        }

    raise ValueError(
        f"Unknown source: {source_name}"
    )

@app.get("/")
def root():
    return {
        "message": "ConsultBae Candidate Data Platform",
        "status": "running",
    }


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="submissions.html",
        context={
            "request": request
        },
    )


@app.get(
    "/api/people",
    response_model=list[PersonListResponse],
)
def get_people(
    db: Session = Depends(get_db),
):
    people = (
        db.query(Person)
        .order_by(Person.id)
        .all()
    )

    return [
        PersonListResponse(
            id=person.id,
            name=person.name,
            email=person.email,
            phone=person.phone,
            city=person.city,
            experience_years=person.experience_years,
            current_ctc_lpa=person.current_ctc_lpa,
            verified=person.verified,
            projects_completed=person.projects_completed,
            status=person.status,
            source_count=len(person.sources),
        )
        for person in people
    ]


@app.get(
    "/api/people/{person_id}",
    response_model=PersonResponse,
)
def get_person(
    person_id: int,
    db: Session = Depends(get_db),
):
    person = db.get(Person, person_id)

    if not person:
        raise HTTPException(
            status_code=404,
            detail="Person not found",
        )

    sources = []

    for source in person.sources:

        try:
            raw_data = json.loads(source.raw_data)
        except (json.JSONDecodeError, TypeError):
            raw_data = {}

        sources.append(
            SourceRecordResponse(
                id=source.id,
                source_name=source.source_name,
                source_row=source.source_row,
                raw_data=raw_data,
            )
        )

    return PersonResponse(
        id=person.id,
        name=person.name,
        email=person.email,
        phone=person.phone,
        city=person.city,
        experience_years=person.experience_years,
        current_ctc_lpa=person.current_ctc_lpa,
        verified=person.verified,
        projects_completed=person.projects_completed,
        status=person.status,
        sources=sources,
    )


@app.get(
    "/api/reviews",
    response_model=list[ReviewResponse],
)
def get_reviews(
    db: Session = Depends(get_db),
):
    return (
        db.query(MatchReview)
        .filter(MatchReview.status == "pending")
        .order_by(MatchReview.id)
        .all()
    )


@app.post(
    "/api/reviews/{review_id}/approve",
    response_model=ReviewDecisionResponse,
)
def approve_review(
    review_id: int,
    db: Session = Depends(get_db),
):
    review = db.get(
        MatchReview,
        review_id,
    )

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found",
        )

    if review.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Review has already been processed",
        )

    if review.matched_person_id is None:
        raise HTTPException(
            status_code=400,
            detail="Review has no matched person",
        )

    person = db.get(
        Person,
        review.matched_person_id,
    )

    if not person:
        raise HTTPException(
            status_code=404,
            detail="Matched person not found",
        )

    record = load_review_source_record(
        review.source_name,
        review.source_row,
    )

    normalized_email = normalize_email(
        record.get("email")
    )

    normalized_phone = normalize_phone(
        record.get("phone")
    )

    normalized_city = normalize_city(
        record.get("city")
    )

    # Enrich missing canonical fields.
    if not person.email and normalized_email:
        person.email = normalized_email

    if not person.phone and normalized_phone:
        person.phone = normalized_phone

    if not person.city and normalized_city:
        person.city = normalized_city

    if not person.experience_years:
        try:
            person.experience_years = float(
                record.get("experience_years")
            )
        except (TypeError, ValueError):
            pass

    if not person.current_ctc_lpa:
        person.current_ctc_lpa = normalize_ctc(
            record.get("ctc")
        )

    # Prevent duplicate source mapping.
    existing_source = (
        db.query(PersonSource)
        .filter(
            PersonSource.source_name
            == review.source_name,
            PersonSource.source_row
            == review.source_row,
        )
        .first()
    )

    if not existing_source:
        db.add(
            PersonSource(
                person_id=person.id,
                source_name=review.source_name,
                source_row=review.source_row,
                raw_data=json.dumps(
                    record,
                    default=str,
                ),
            )
        )

    review.status = "approved"

    db.commit()

    return ReviewDecisionResponse(
        message="Match approved and source merged",
        review_id=review.id,
        status=review.status,
    )

@app.post(
    "/api/reviews/{review_id}/reject",
    response_model=ReviewDecisionResponse,
)
def reject_review(
    review_id: int,
    db: Session = Depends(get_db),
):
    review = db.get(
        MatchReview,
        review_id,
    )

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found",
        )

    if review.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Review has already been processed",
        )

    record = load_review_source_record(
        review.source_name,
        review.source_row,
    )

    normalized_email = normalize_email(
        record.get("email")
    )

    normalized_phone = normalize_phone(
        record.get("phone")
    )

    normalized_city = normalize_city(
        record.get("city")
    )

    person = Person(
        name=record.get("name", "").strip(),
        email=normalized_email or None,
        phone=normalized_phone or None,
        city=normalized_city or None,
        status=record.get("status") or None,
    )

    db.add(person)
    db.flush()

    db.add(
        PersonSource(
            person_id=person.id,
            source_name=review.source_name,
            source_row=review.source_row,
            raw_data=json.dumps(
                record,
                default=str,
            ),
        )
    )

    review.status = "rejected"

    db.commit()

    return ReviewDecisionResponse(
        message="Match rejected; candidate created as separate person",
        review_id=review.id,
        status=review.status,
    )


@app.get(
    "/api/stats",
    response_model=StatsResponse,
)
def get_stats(
    db: Session = Depends(get_db),
):
    total_people = (
        db.query(Person)
        .count()
    )

    total_source_records = (
        db.query(PersonSource)
        .count()
    )

    pending_reviews = (
        db.query(MatchReview)
        .filter(
            MatchReview.status == "pending"
        )
        .count()
    )

    approved_reviews = (
        db.query(MatchReview)
        .filter(
            MatchReview.status == "approved"
        )
        .count()
    )

    rejected_reviews = (
        db.query(MatchReview)
        .filter(
            MatchReview.status == "rejected"
        )
        .count()
    )

    return StatsResponse(
        total_people=total_people,
        total_source_records=total_source_records,
        pending_reviews=pending_reviews,
        approved_reviews=approved_reviews,
        rejected_reviews=rejected_reviews,
    )