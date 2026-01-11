from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_admin = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)

class Applicant(Base):
    __tablename__ = "applicants"
    id = Column(Integer, primary_key=True, index=True)
    consent = Column(Boolean, default=False, index=True)  # Индекс для сортировки
    physics = Column(Integer, index=True)  # Индекс для сортировки
    russian = Column(Integer, index=True)  # Индекс для сортировки
    math = Column(Integer, index=True)  # Индекс для сортировки
    achievement = Column(Integer, index=True)  # Индекс для сортировки
    total = Column(Integer, index=True)  # Индекс для сортировки

    applications = relationship("Application", back_populates="applicant", cascade="all, delete-orphan")

class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"), index=True)  # Индекс для JOIN операций
    program = Column(String, index=True)  # Индекс для фильтрации по программе
    priority = Column(Integer)

    applicant = relationship("Applicant", back_populates="applications")

class PassingScoreHistory(Base):
    __tablename__ = "passing_score_history"
    id = Column(Integer, primary_key=True, index=True)
    program = Column(String, index=True)
    passing_score = Column(Float, nullable=True)  # Float для обработки "НЕДОБОР" как None
    admitted_count = Column(Integer)
    seats = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    day = Column(String, nullable=True)  # Например: "01.08", "02.08" и т.д.