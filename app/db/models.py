from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Applicant(Base):
    __tablename__ = "applicants"
    id = Column(Integer, primary_key=True, index=True)
    consent = Column(Boolean, default=False, index=True)
    physics = Column(Integer, index=True)
    russian = Column(Integer, index=True)
    math = Column(Integer, index=True)
    achievement = Column(Integer, index=True)
    total = Column(Integer, index=True)

    applications = relationship("Application", back_populates="applicant", cascade="all, delete-orphan")


class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"), index=True)
    program = Column(String, index=True)
    priority = Column(Integer)

    applicant = relationship("Applicant", back_populates="applications")


class PassingScoreHistory(Base):
    __tablename__ = "passing_score_history"
    id = Column(Integer, primary_key=True, index=True)
    program = Column(String, index=True)
    passing_score = Column(Float, nullable=True)
    admitted_count = Column(Integer)
    seats = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    day = Column(String, nullable=True)
