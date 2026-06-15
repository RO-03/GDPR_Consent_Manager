from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.policy_schema import PolicyCreate, PolicyResponse

# ✅ NEW IMPORT: Import your new audit service
from app.services.audit_service import log_event
from app.services.policy_service import (
    activate_policy,
    create_policy,
    get_active_policy,
)

# ✅ NEW IMPORT: Import the admin security dependency
from security import get_current_admin_user

router = APIRouter(prefix="/policies", tags=["Policies"])


@router.post(
    "/",
    response_model=PolicyResponse,
    # ✅ SECURITY FIX: Protect this endpoint (Task DD-19)
    dependencies=[Depends(get_current_admin_user)],
)
def post_policy(policy: PolicyCreate, db: Session = Depends(get_db)):
    """
    Creates a new policy. Only accessible by an Administrator.
    """
    new_policy = create_policy(db, policy)

    # ✅ YOUR NEW CODE HERE: Log the audit event
    log_event(
        db=db,
        user_id=None,  # Admin system action
        event_type="POLICY_CREATED",
        details={
            "policy_id": new_policy.id,
            "effective_date": str(new_policy.effective_date),
        },
    )

    return new_policy


@router.put(
    "/{version_id}/activate",
    response_model=PolicyResponse,
    # ✅ SECURITY FIX: Protect this endpoint (Task DD-20)
    dependencies=[Depends(get_current_admin_user)],
)
def put_activate_policy(version_id: int, db: Session = Depends(get_db)):
    """
    Activates a specific policy, deactivating all others.
    Only accessible by an Administrator.
    """
    policy = activate_policy(db, version_id)
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    # ✅ YOUR NEW CODE HERE: Log the audit event
    log_event(
        db=db,
        user_id=None,  # Admin system action
        event_type="POLICY_ACTIVATED",
        details={
            "policy_version_id": policy.id,
            "effective_date": str(policy.effective_date),
        },
    )

    return policy


@router.get("/active", response_model=PolicyResponse)
def get_active_policy_route(db: Session = Depends(get_db)):
    """
    Gets the currently active policy. Accessible by all users.
    """
    policy = get_active_policy(db)
    if not policy:
        raise HTTPException(status_code=404, detail="No active policy found")
    return policy
