"""
Service module for managing user consent records.
"""

from sqlalchemy.orm import Session

from app.models.consent_model import ConsentRecord
from app.schemas.consent_schema import ConsentCreate


def create_consent(db: Session, consent: ConsentCreate):
    """
    Creates a new consent record in the database.
    """
    # FIX: Use .model_dump() instead of .dict()
    new_consent = ConsentRecord(**consent.model_dump())
    db.add(new_consent)
    db.commit()
    db.refresh(new_consent)
    return new_consent


def get_latest_consent(db: Session, user_id: int):
    """
    Retrieves the most recent consent record for a specific user.
    """
    return (
        db.query(ConsentRecord)
        .filter(ConsentRecord.user_id == user_id)
        .order_by(ConsentRecord.timestamp.desc(), ConsentRecord.id.desc())
        .first()
    )  # Added ID for tie-breaking


def withdraw_consent(db: Session, user_id: int):
    """
    Withdraws consent for a user based on their latest active consent.
    """
    latest = get_latest_consent(db, user_id)
    if not latest:
        return None

    if latest.decision == "withdrawn":
        return latest

    withdrawn = ConsentRecord(
        user_id=user_id,
        policy_version_id=latest.policy_version_id,
        decision="withdrawn",
    )
    db.add(withdrawn)
    db.commit()
    db.refresh(withdrawn)
    return withdrawn   
