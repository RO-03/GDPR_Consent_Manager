from datetime import date

from pydantic import BaseModel, ConfigDict  # <-- FIX


class PolicyCreate(BaseModel):
    policy_text: str
    effective_date: date


class PolicyResponse(BaseModel):
    id: int
    policy_text: str
    effective_date: date
    is_active: bool

    model_config = ConfigDict(from_attributes=True)  # <-- FIX
