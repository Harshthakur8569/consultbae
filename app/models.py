from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)

from sqlalchemy.orm import relationship

from app.database import Base


class Person(Base):

    __tablename__ = "persons"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    name = Column(
        String(255),
        nullable=False,
    )

    email = Column(
        String(255),
        nullable=True,
        index=True,
    )

    phone = Column(
        String(20),
        nullable=True,
        index=True,
    )

    city = Column(
        String(100),
        nullable=True,
    )

    experience_years = Column(
        Float,
        nullable=True,
    )

    current_ctc_lpa = Column(
        Float,
        nullable=True,
    )

    verified = Column(
        String(20),
        nullable=True,
    )

    projects_completed = Column(
        Integer,
        nullable=True,
    )

    status = Column(
        String(50),
        nullable=True,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    sources = relationship(
        "PersonSource",
        back_populates="person",
        cascade="all, delete-orphan",
    )


class PersonSource(Base):

    __tablename__ = "person_sources"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    person_id = Column(
        Integer,
        ForeignKey("persons.id"),
        nullable=False,
    )

    source_name = Column(
        String(100),
        nullable=False,
    )

    source_row = Column(
        Integer,
        nullable=False,
    )

    raw_data = Column(
        Text,
        nullable=False,
    )

    person = relationship(
        "Person",
        back_populates="sources",
    )


class MatchReview(Base):

    __tablename__ = "match_reviews"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    source_name = Column(
        String(100),
        nullable=False,
    )

    source_row = Column(
        Integer,
        nullable=False,
    )

    candidate_name = Column(
        String(255),
        nullable=True,
    )

    matched_person_id = Column(
        Integer,
        nullable=True,
    )

    confidence = Column(
        Float,
        nullable=True,
    )

    reason = Column(
        String(255),
        nullable=False,
    )

    status = Column(
        String(50),
        default="pending",
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
    )