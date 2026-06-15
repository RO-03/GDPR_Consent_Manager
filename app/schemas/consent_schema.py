from datetime import datetime

from pydantic import BaseModel, ConfigDict  # <-- FIX


class ConsentCreate(BaseModel):
    user_id: int
    policy_version_id: int
    decision: str


class ConsentResponse(BaseModel):
    id: int
    user_id: int
    policy_version_id: int
    decision: str
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)  # <-- FIX
