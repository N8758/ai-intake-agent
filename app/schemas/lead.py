from typing import Optional

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import EmailStr


class Lead(BaseModel):
    source: str = "CSV"
    source_id: Optional[str] = None

    first_name: str
    last_name: str
    full_name: Optional[str] = None

    email: Optional[EmailStr] = None
    phone: Optional[str] = None

    gender: Optional[str] = None
    date_of_birth: Optional[str] = None
    condition: Optional[str] = None
    appointment_date: Optional[str] = None
    appointment_status: Optional[str] = None


    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

    lead_status: Optional[str] = "NEW"
    priority: Optional[str] = "MEDIUM"
    classification: Optional[str] = None
    ai_decision: Optional[str] = None
    ai_reasoning: Optional[str] = None
    confidence: Optional[float] = None
    generated_message: Optional[str] = None
    validation_passed: Optional[bool] = None
    validation_errors: Optional[list[str]] = None

    model_config = ConfigDict(
        from_attributes=True
    )