import structlog
from sqlalchemy.orm import Session

from app.models.audit_model import AuditLog

log = structlog.get_logger(__name__)


def get_latest_hash(db: Session) -> str | None:
    """Gets the hash of the most recent log entry in the database."""
    latest_log = db.query(AuditLog).order_by(AuditLog.id.desc()).first()
    if latest_log:
        return latest_log.current_hash

    # This is the first log entry
    return None


def log_event(db: Session, user_id: int | None, event_type: str, details: dict):
    """
    Creates a new, chained, and hashed audit log entry.
    """
    try:
        log.info("Logging audit event", event_type=event_type, user_id=user_id)

        # 1. Get the hash of the last log entry (to create the chain)
        prev_hash = get_latest_hash(db)

        # 2. Create the new log. The __init__ method handles the hashing.
        new_log_entry = AuditLog(
            previous_hash=prev_hash,
            user_id=user_id,
            event_type=event_type,
            details_dict=details,
        )

        # 3. Save to the database
        db.add(new_log_entry)
        db.commit()
        db.refresh(new_log_entry)

        log.info("Successfully created audit log", new_hash=new_log_entry.current_hash)
        return new_log_entry

    except Exception as e:
        log.error("Failed to create audit log", error=str(e))
        db.rollback()
        raise e
