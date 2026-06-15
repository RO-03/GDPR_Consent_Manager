"""
Database model for storing policy versions.
"""

from sqlalchemy import Boolean, Column, Date, Integer, String

from app.database import Base


class PolicyVersion(Base):
    """
    SQLAlchemy model representing a version of the GDPR policy.
    """

    # Pylint often complains about models having no methods, so we disable that check.
    # pylint: disable=too-few-public-methods
    __tablename__ = "policy_versions"

    id = Column(Integer, primary_key=True, index=True)
    policy_text = Column(String, nullable=False)
    effective_date = Column(Date, nullable=False)
    is_active = Column(Boolean, default=False)
