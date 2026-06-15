"""
Database model for storing audit logs.
"""

import hashlib
import json

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func

from app.database import Base


class AuditLog(Base):
    """
    SQLAlchemy model representing an immutable audit log entry with tamper-evident hashing.
    """

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    previous_hash = Column(String(64), nullable=True, index=True)
    current_hash = Column(String(64), nullable=False, unique=True, index=True)

    # Pylint mistakenly flags func.now() as not callable, so we disable the check here.
    timestamp = Column(
        DateTime(timezone=True), server_default=func.now()
    )  # pylint: disable=not-callable

    user_id = Column(Integer, nullable=True, index=True)
    event_type = Column(String(100), nullable=False)
    details = Column(Text, nullable=True)

    def __init__(self, **kwargs):
        """
        Initializes the AuditLog entry, handling JSON serialization of details
        and generating a cryptographic hash.
        """
        # Manually handle details_dict *before* calling super()
        # This removes 'details_dict' from kwargs so super() doesn't see it
        if "details_dict" in kwargs:
            self.details = json.dumps(kwargs.pop("details_dict"))
        elif "details" in kwargs:  # Add a fallback just in case
            self.details = json.dumps(kwargs.pop("details"))

        # Now, pass the rest of the kwargs (like user_id, event_type)
        # to the parent class constructor
        super().__init__(**kwargs)

        # This must run *after* other properties are set
        self.current_hash = self._create_hash()

    def _create_hash(self):
        """Creates a SHA-256 hash of the log's contents."""
        sha = hashlib.sha256()

        # Combine all the data into one string to be hashed
        data = (
            f"{self.previous_hash}"
            f"{self.user_id}"
            f"{self.event_type}"
            f"{self.details}"
        )

        sha.update(data.encode("utf-8"))
        return sha.hexdigest()
