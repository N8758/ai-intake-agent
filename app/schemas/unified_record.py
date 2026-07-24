from typing import Optional

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import EmailStr


class UnifiedRecord(BaseModel):
    source: str
    source_id: Optional[str] = None

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None

    gender: Optional[str] = None
    date_of_birth: Optional[str] = None

    phone: Optional[str] = None
    email: Optional[EmailStr] = None

    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

    condition: Optional[str] = None

    appointment_date: Optional[str] = None
    appointment_status: Optional[str] = None

    lead_status: Optional[str] = None

    priority: str = "MEDIUM"
    classification: Optional[str] = None

    ai_decision: Optional[str] = None
    ai_reasoning: Optional[str] = None
    confidence: Optional[float] = None

    outreach_channel: Optional[str] = None
    generated_message: Optional[str] = None

    crm_status: Optional[str] = None

    validation_passed: Optional[bool] = None
    validation_errors: Optional[list[str]] = None

    summary: Optional[str] = None

    model_config = ConfigDict(
        from_attributes=True
    )