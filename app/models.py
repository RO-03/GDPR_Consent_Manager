# app/models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from datetime import datetime
from .database import Base

class PolicyVersion(Base):
    __tablename__ = "policy_versions"

    id = Column(Integer, primary_key=True, index=True)
    policy_text = Column(String, nullable=False)
    effective_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=False)

class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    policy_version_id = Column(Integer, ForeignKey("policy_versions.id"))
    decision = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
