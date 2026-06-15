from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.consent_schema import ConsentCreate, ConsentResponse

# ✅ NEW IMPORT: Import your new audit service
from app.services.audit_service import log_event
from app.services.consent_service import (
    create_consent,
    get_latest_consent,
    withdraw_consent,
)

# --- THIS IS THE FIX ---
# We don't need the models here, the service handles them.
# from app.models import Base, ConsentRecord, PolicyVersion  <-- DELETE THIS LINE
# --- END FIX ---
from app.services.policy_service import get_active_policy

router = APIRouter(prefix="/consent", tags=["Consent"])


@router.post("/", response_model=ConsentResponse)
def post_consent(consent: ConsentCreate, db: Session = Depends(get_db)):
    policy = get_active_policy(db)
    if not policy or policy.id != consent.policy_version_id:
        raise HTTPException(
            status_code=400, detail="Invalid or inactive policy version"
        )

    # Store the result of the creation
    new_consent = create_consent(db, consent)

    # ✅ YOUR NEW CODE HERE: Log the audit event
    log_event(
        db=db,
        user_id=new_consent.user_id,
        event_type="CONSENT_GIVEN",
        details={
            "decision": new_consent.decision,
            "policy_version_id": new_consent.policy_version_id,
        },
    )

    return new_consent


@router.get("/{user_id}", response_model=ConsentResponse)
def get_consent(user_id: int, db: Session = Depends(get_db)):
    consent = get_latest_consent(db, user_id)
    if not consent:
        raise HTTPException(status_code=404, detail="Consent not found")
    return consent


@router.put("/{user_id}", response_model=ConsentResponse)
def put_withdraw_consent(user_id: int, db: Session = Depends(get_db)):
    # Store the result of the withdrawal
    withdrawn_consent = withdraw_consent(db, user_id)

    if not withdrawn_consent:
        raise HTTPException(status_code=404, detail="No consent found to withdraw")

    # ✅ YOUR NEW CODE HERE: Log the audit event
    log_event(
        db=db,
        user_id=withdrawn_consent.user_id,
        event_type="CONSENT_WITHDRAWN",
        details={
            "decision": withdrawn_consent.decision,
            "policy_version_id": withdrawn_consent.policy_version_id,
        },
    )

    return withdrawn_consent
