from typing import Optional

from pydantic import BaseModel, ConfigDict


class SourceRecordResponse(BaseModel):
    id: int
    source_name: str
    source_row: int
    raw_data: dict

    model_config = ConfigDict(from_attributes=True)


class PersonResponse(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    experience_years: Optional[float] = None
    current_ctc_lpa: Optional[float] = None
    verified: Optional[str] = None
    projects_completed: Optional[int] = None
    status: Optional[str] = None
    sources: list[SourceRecordResponse] = []

    model_config = ConfigDict(from_attributes=True)


class PersonListResponse(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    experience_years: Optional[float] = None
    current_ctc_lpa: Optional[float] = None
    verified: Optional[str] = None
    projects_completed: Optional[int] = None
    status: Optional[str] = None
    source_count: int


class ReviewResponse(BaseModel):
    id: int
    source_name: str
    source_row: int
    candidate_name: Optional[str] = None
    matched_person_id: Optional[int] = None
    confidence: Optional[float] = None
    reason: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class ReviewDecisionResponse(BaseModel):
    message: str
    review_id: int
    status: str


class StatsResponse(BaseModel):
    total_people: int
    total_source_records: int
    pending_reviews: int
    approved_reviews: int
    rejected_reviews: int