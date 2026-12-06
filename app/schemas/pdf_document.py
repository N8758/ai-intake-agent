from typing import Any, Optional

from pydantic import BaseModel, Field


class PageText(BaseModel):
    page_number: int
    text: str


class PDFFileInfo(BaseModel):
    filename: str
    size_bytes: int
    page_count: int
    sha256: str
    encrypted: bool = False


class PDFClassification(BaseModel):
    document_category: str
    document_type: str
    confidence: float = Field(ge=0.0, le=1.0)
    supporting_indicators: list[str] = Field(default_factory=list)
    rejection_reason: Optional[str] = None
    requires_manual_review: bool = False


class StructuredHealthcareDocument(BaseModel):
    document_type: str
    fields: dict[str, Any] = Field(default_factory=dict)
    source_pages: list[int] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    validation_passed: bool = False
    validation_errors: list[str] = Field(default_factory=list)
    review_reason: Optional[str] = None


class PDFProcessingResult(BaseModel):
    file: PDFFileInfo
    status: str
    classification: Optional[PDFClassification] = None
    extraction: Optional[StructuredHealthcareDocument] = None
    timings_ms: dict[str, Any] = Field(default_factory=dict)
    duplicate: bool = False
    failure: Optional[dict[str, Any]] = None
