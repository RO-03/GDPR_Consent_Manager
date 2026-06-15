from datetime import datetime

from pydantic import BaseModel, ConfigDict  # <-- Import ConfigDict


class AuditLogResponse(BaseModel):
    id: int
    previous_hash: str | None
    current_hash: str
    timestamp: datetime
    user_id: int | None
    event_type: str
    details: str  # The details are a JSON string

    # FIX: Use Pydantic v2 ConfigDict
    model_config = ConfigDict(from_attributes=True)
