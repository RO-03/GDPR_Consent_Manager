"""
Database model for storing user consent records.
"""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.sql import func

from app.database import Base


class ConsentRecord(Base):
    """
    SQLAlchemy model representing a user's consent decision for a specific policy version.
    """

    __tablename__ = "consent_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    policy_version_id = Column(
        Integer, ForeignKey("policy_versions.id"), nullable=False
    )
    decision = Column(
        String, nullable=False
    )  # values: 'opt-in', 'opt-out', 'withdrawn'

    # Pylint mistakenly flags func.now() as not callable, so we disable the check here.
    timestamp = Column(
        DateTime(timezone=True), server_default=func.now()
    )  # pylint: disable=not-callable
