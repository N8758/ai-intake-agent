from typing import Optional

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import EmailStr


class CRMPayload(BaseModel):
    record_id: Optional[int] = None

    source: str
    source_id: Optional[str] = None

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None

    email: Optional[EmailStr] = None
    phone: Optional[str] = None

    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

    classification: Optional[str] = None
    priority: Optional[str] = None

    ai_decision: Optional[str] = None
    ai_reasoning: Optional[str] = None
    confidence: Optional[float] = None

    outreach_channel: Optional[str] = None
    generated_message: Optional[str] = None

    crm_status: str = "PENDING"

    model_config = ConfigDict(
        from_attributes=True
    )