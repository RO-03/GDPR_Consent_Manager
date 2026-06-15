import csv
import io
from typing import List

import structlog
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.responses import StreamingResponse

from app.database import get_db
from app.models.audit_model import AuditLog
from app.schemas.audit_schema import AuditLogResponse

# Import the RBAC dependency your friends built in security.py
from security import get_current_compliance_user

log = structlog.get_logger(__name__)
router = APIRouter(prefix="/audit", tags=["Audit"])


# --- Task DD-23: Endpoint to get a user's full consent history ---
@router.get(
    "/users/{user_id}",
    response_model=List[AuditLogResponse],
    # This dependency automatically protects the endpoint!
    dependencies=[Depends(get_current_compliance_user)],
)
def get_user_audit_history(user_id: int, db: Session = Depends(get_db)):
    """
    Get the full audit history for a specific user.
    Only accessible by a Compliance Officer.
    """
    log.info("Compliance Officer requesting user audit history", user_id=user_id)
    history = (
        db.query(AuditLog)
        .filter(AuditLog.user_id == user_id)
        .order_by(AuditLog.id.asc())
        .all()
    )

    if not history:
        raise HTTPException(
            status_code=404, detail="No audit history found for this user"
        )

    return history


# --- Task DD-24: Endpoint to export the full audit trail ---
@router.get(
    "/export",
    response_class=StreamingResponse,
    # This dependency also protects the endpoint!
    dependencies=[Depends(get_current_compliance_user)],
)
def export_audit_trail(db: Session = Depends(get_db)):
    """
    Downloads the full, immutable audit trail as a CSV file.
    Only accessible by a Compliance Officer.
    """
    log.info("Compliance Officer requesting full audit export")

    output_stream = io.StringIO()
    writer = csv.writer(output_stream)

    # Write CSV Header
    writer.writerow(
        [
            "id",
            "timestamp",
            "user_id",
            "event_type",
            "details",
            "previous_hash",
            "current_hash",
        ]
    )

    # Stream logs from DB to avoid high memory use
    logs_query = db.query(AuditLog).order_by(AuditLog.id.asc())

    for log_entry in logs_query:
        writer.writerow(
            [
                log_entry.id,
                log_entry.timestamp,
                log_entry.user_id,
                log_entry.event_type,
                log_entry.details,
                log_entry.previous_hash,
                log_entry.current_hash,
            ]
        )

    # Create the streaming response
    response = StreamingResponse(
        iter([output_stream.getvalue()]), media_type="text/csv"
    )
    response.headers["Content-Disposition"] = "attachment; filename=audit_trail.csv"
    return response
