"""
Service module for managing Policy versions.
"""

from sqlalchemy.orm import Session

from app.models.policy_model import PolicyVersion
from app.schemas.policy_schema import PolicyCreate


def create_policy(db: Session, policy: PolicyCreate):
    """
    Creates a new policy version in the database.
    """
    # FIX: Use .model_dump() instead of .dict()
    new_policy = PolicyVersion(**policy.model_dump())
    db.add(new_policy)
    db.commit()
    db.refresh(new_policy)
    return new_policy


def activate_policy(db: Session, version_id: int):
    """
    Deactivates all existing policies and activates the specified policy version.
    """
    # deactivate all policies
    db.query(PolicyVersion).update({PolicyVersion.is_active: False})

    # activate the selected policy
    policy = db.query(PolicyVersion).filter(PolicyVersion.id == version_id).first()
    if policy:
        policy.is_active = True
        db.commit()
        db.refresh(policy)
    return policy


def get_active_policy(db: Session):
    """
    Retrieves the currently active policy version.
    """
    # Pylint fix: Use .is_(True) or just the column itself for boolean checks in SQLAlchemy
    return db.query(PolicyVersion).filter(PolicyVersion.is_active.is_(True)).first()
