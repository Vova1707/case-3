from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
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
    consent = Column(Boolean, default=False)
    physics = Column(Integer)
    russian = Column(Integer)
    math = Column(Integer)
    achievement = Column(Integer)
    total = Column(Integer)

    applications = relationship("Application", back_populates="applicant", cascade="all, delete-orphan")

class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"))
    program = Column(String)
    priority = Column(Integer)

    applicant = relationship("Applicant", back_populates="applications")