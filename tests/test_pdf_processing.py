import json
from pathlib import Path
from unittest.mock import patch

import fitz
import pytest

from app.services.pdf_document_service import PDFDocumentService
from app.schemas.pdf_document import PDFClassification, StructuredHealthcareDocument
from app.llm.provider_factory import LLMProviderFactory
from app.ingestion.csv_loader import CSVLoader
from app.ingestion.parser import Parser
from app.schemas.patient import Patient
from app.services.job_manager import JobManager
from app.llm.provider_factory import ProviderUnavailableError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database.connection import Base
import app.database.models  # noqa: F401
from app.services.upload_processor import UploadProcessor
from app.schemas.pdf_document import PDFFileInfo, PDFProcessingResult


def make_pdf(path: Path, text: str = "", encrypted: bool = False):
    doc = fitz.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    if encrypted:
        doc.save(
            path,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            owner_pw="test",
            user_pw="test",
        )
    else:
        doc.save(path)
    doc.close()


def test_valid_healthcare_pdf(tmp_path):
    path = tmp_path / "referral.pdf"
    make_pdf(path, "Patient referral for cardiology. Referral reason: chest pain.")
    service = PDFDocumentService()
    response = json.dumps({
        "document_type": "Patient referral",
        "fields": {
            "patient_details": {"name": "Test Patient"},
            "referral_reason": "Chest pain",
            "specialty": "Cardiology",
        },
        "source_pages": [1],
        "confidence": 0.90,
    })
    classification_response = json.dumps({
        "document_category": "HEALTHCARE",
        "document_type": "Patient referral",
        "confidence": 0.96,
        "supporting_indicators": ["referral", "cardiology", "referral reason"],
        "rejection_reason": None,
        "requires_manual_review": False,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        side_effect=[classification_response, response],
    ):
        result = service.process(str(path), path.name)
    assert result.status == "COMPLETED"
    assert result.classification.document_category == "HEALTHCARE"


def test_construction_pdf_rejection(tmp_path):
    path = tmp_path / "blueprint.pdf"
    make_pdf(path, "Construction blueprint and structural drawing")
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
    ) as llm:
        result = PDFDocumentService().process(str(path), path.name)
    llm.assert_not_called()
    assert result.status == "REJECTED"
    assert result.classification.rejection_reason


def test_business_invoice_rejection(tmp_path):
    path = tmp_path / "invoice.pdf"
    make_pdf(path, "General business invoice for office supplies")
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
    ) as llm:
        result = PDFDocumentService().process(str(path), path.name)
    llm.assert_not_called()
    assert result.status == "REJECTED"


def test_corrupted_pdf(tmp_path):
    path = tmp_path / "bad.pdf"
    path.write_bytes(b"%PDF-1.7 broken data")
    with pytest.raises(Exception):
        PDFDocumentService().process(str(path), path.name)


def test_encrypted_pdf(tmp_path):
    path = tmp_path / "encrypted.pdf"
    make_pdf(path, "Patient report", encrypted=True)
    with pytest.raises(ValueError, match="Encrypted"):
        PDFDocumentService().process(str(path), path.name)


def test_empty_pdf(tmp_path):
    path = tmp_path / "empty.pdf"
    make_pdf(path)
    with pytest.raises(ValueError, match="SCANNED_PDF"):
        PDFDocumentService().process(str(path), path.name)


def test_scanned_pdf(tmp_path):
    path = tmp_path / "scan.pdf"
    doc = fitz.open()
    doc.new_page()
    doc.save(path)
    doc.close()
    with pytest.raises(ValueError, match="OCR_REQUIRED"):
        PDFDocumentService().process(str(path), path.name)


def test_ambiguous_pdf_manual_review(tmp_path):
    path = tmp_path / "ambiguous.pdf"
    make_pdf(path, "Annual record packet")
    response = json.dumps({
        "document_category": "AMBIGUOUS",
        "document_type": "Other healthcare document",
        "confidence": 0.40,
        "supporting_indicators": [],
        "rejection_reason": None,
        "requires_manual_review": True,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        return_value=response,
    ):
        result = PDFDocumentService().process(str(path), path.name)
    assert result.status == "REVIEW_REQUIRED"


def test_low_confidence_classification_manual_review(tmp_path):
    path = tmp_path / "low.pdf"
    make_pdf(path, "Summary record")
    response = json.dumps({
        "document_category": "HEALTHCARE",
        "document_type": "Consultation summary",
        "confidence": 0.20,
        "supporting_indicators": ["record"],
        "rejection_reason": None,
        "requires_manual_review": False,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        return_value=response,
    ):
        result = PDFDocumentService().process(str(path), path.name)
    assert result.status == "REVIEW_REQUIRED"


def test_structured_extraction_and_missing_fields(tmp_path):
    path = tmp_path / "lab.pdf"
    make_pdf(path, "Laboratory report date: 2026-01-10")
    pages = [{"page_number": 1, "text": "Laboratory report date: 2026-01-10"}]
    classification = PDFClassification(
        document_category="HEALTHCARE",
        document_type="Laboratory report",
        confidence=0.90,
    )
    response = json.dumps({
        "document_type": "Laboratory report",
        "fields": {
            "test_names": ["Hemoglobin"],
            "results": ["13.2"],
            "units": ["g/dL"],
            "reference_ranges": None,
            "report_date": "2026-01-10",
        },
        "source_pages": [1],
        "confidence": 0.85,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        return_value=response,
    ):
        result, timings = PDFDocumentService().extract_structured(
            classification,
            pages,
        )
    assert isinstance(result, StructuredHealthcareDocument)
    assert result.fields["reference_ranges"] is None
    assert result.source_pages == [1]
    assert timings


def test_provider_fallback(monkeypatch):
    LLMProviderFactory.clear_exhausted()
    primary = type("Primary", (), {
        "generate": lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("timeout"))
    })()
    fallback = type("Fallback", (), {
        "generate": lambda *args, **kwargs: '{"ok": true}'
    })()
    monkeypatch.setattr(
        LLMProviderFactory,
        "get_provider",
        staticmethod(lambda: primary),
    )
    monkeypatch.setattr(
        LLMProviderFactory,
        "get_fallback_provider",
        staticmethod(lambda: fallback),
    )
    assert LLMProviderFactory.generate("test") == '{"ok": true}'


def test_duplicate_sha256(tmp_path):
    path = tmp_path / "duplicate.pdf"
    make_pdf(path, "Discharge summary")
    service = PDFDocumentService()
    first = service.process(str(path), path.name)
    second = service.process(str(path), path.name)
    assert first.file.sha256 == second.file.sha256


def test_file_size_limit(tmp_path, monkeypatch):
    path = tmp_path / "large.pdf"
    path.write_bytes(b"%PDF-" + b"x" * 20)
    monkeypatch.setattr(
        "app.services.pdf_document_service.settings.PDF_MAX_FILE_SIZE_MB",
        0,
    )
    service = PDFDocumentService()
    with pytest.raises(ValueError, match="exceeds"):
        service.process(str(path), path.name)


def test_page_limit(tmp_path, monkeypatch):
    path = tmp_path / "many-pages.pdf"
    doc = fitz.open()
    doc.new_page()
    doc.new_page()
    doc.save(path)
    doc.close()
    monkeypatch.setattr(
        "app.services.pdf_document_service.settings.PDF_MAX_PAGES",
        1,
    )
    service = PDFDocumentService()
    with pytest.raises(ValueError, match="page limit"):
        service.process(str(path), path.name)


def test_existing_csv_loader_regression(tmp_path):
    path = tmp_path / "leads.csv"
    path.write_text(
        "full_name,email,phone,source_id\n"
        "Test User,test@example.com,5550100,lead-1\n",
        encoding="utf-8",
    )
    records = CSVLoader(str(path)).load()
    assert len(records) == 1
    assert records[0].source_id == "lead-1"


def test_existing_fhir_parser_regression():
    parsed = Parser.parse_fhir([
        {
            "source_id": "patient-1",
            "first_name": "Test",
            "last_name": "Patient",
        }
    ])
    assert len(parsed) == 1
    assert isinstance(parsed[0], Patient)


def test_pdf_signature_and_mime_validation(tmp_path):
    bad = tmp_path / "report.pdf"
    bad.write_bytes(b"not a pdf")
    with pytest.raises(ValueError, match="signature"):
        PDFDocumentService.validate_upload(
            bad.name,
            "application/pdf",
            bad.read_bytes(),
        )


def test_extracted_text_is_bounded():
    pages = [
        {"page_number": 1, "text": "Patient " * 5000},
        {"page_number": 2, "text": "Referral " * 5000},
    ]
    text = PDFDocumentService._normalized_text(pages)
    assert len(text) <= 8000


def test_job_status_is_returned_as_snapshot():
    job_id = JobManager.create_job(total_records=1)
    snapshot = JobManager.get_job(job_id)
    snapshot["status"] = "CHANGED_OUTSIDE_MANAGER"
    assert JobManager.get_job(job_id)["status"] != "CHANGED_OUTSIDE_MANAGER"


def test_referral_with_lab_values_remains_referral(tmp_path):
    path = tmp_path / "referral.pdf"
    make_pdf(
        path,
        "PATIENT REFERRAL. Patient: Test Patient. "
        "Referred to cardiology for chest pain. "
        "Laboratory: hemoglobin 13.2 g/dL.",
    )
    classification = json.dumps({
        "document_category": "HEALTHCARE",
        "document_type": "Patient referral",
        "confidence": 0.97,
        "supporting_indicators": ["referral", "specialty", "reason"],
        "rejection_reason": None,
        "requires_manual_review": False,
    })
    extraction = json.dumps({
        "document_type": "Patient referral",
        "fields": {
            "patient_details": {"name": "Test Patient"},
            "referral_reason": "Chest pain",
            "specialty": "Cardiology",
            "laboratory_values": [{"test": "Hemoglobin", "value": "13.2", "unit": "g/dL"}],
            "symptoms": ["Chest pain"],
        },
        "source_pages": [1],
        "confidence": 0.94,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        side_effect=[classification, extraction],
    ):
        result = PDFDocumentService().process(str(path), path.name)
    assert result.status == "COMPLETED"
    assert result.classification.document_type == "Patient referral"
    assert result.extraction.fields["referral_reason"] == "Chest pain"
    assert result.extraction.fields["laboratory_values"][0]["unit"] == "g/dL"


def test_lab_report_distinguished_from_referral(tmp_path):
    path = tmp_path / "lab.pdf"
    make_pdf(path, "Laboratory report: Complete Blood Count. Hemoglobin 13.2 g/dL.")
    classification = json.dumps({
        "document_category": "HEALTHCARE",
        "document_type": "Laboratory report",
        "confidence": 0.98,
        "supporting_indicators": ["laboratory report", "test result"],
        "rejection_reason": None,
        "requires_manual_review": False,
    })
    extraction = json.dumps({
        "document_type": "Laboratory report",
        "fields": {"laboratory_values": [{"test": "Hemoglobin", "value": "13.2", "unit": "g/dL"}]},
        "source_pages": [1],
        "confidence": 0.95,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        side_effect=[classification, extraction],
    ):
        result = PDFDocumentService().process(str(path), path.name)
    assert result.status == "COMPLETED"
    assert result.classification.document_type == "Laboratory report"


def test_both_provider_failure_preserves_failed_status(tmp_path):
    path = tmp_path / "referral.pdf"
    make_pdf(path, "Patient referral for cardiology")
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        side_effect=ProviderUnavailableError("AI providers unavailable"),
    ):
        result = PDFDocumentService().process(str(path), path.name)
    assert result.status == "FAILED"
    assert result.file.sha256


def test_genuine_low_confidence_requires_review(tmp_path):
    path = tmp_path / "uncertain.pdf"
    make_pdf(path, "Clinical record with unclear purpose")
    classification = json.dumps({
        "document_category": "HEALTHCARE",
        "document_type": "Other healthcare document",
        "confidence": 0.45,
        "supporting_indicators": ["clinical record"],
        "rejection_reason": None,
        "requires_manual_review": True,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        return_value=classification,
    ):
        result = PDFDocumentService().process(str(path), path.name)
    assert result.status == "REVIEW_REQUIRED"


def test_groq_failure_gemini_fallback(monkeypatch):
    groq = type("Groq", (), {
        "generate": lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("rate limit"))
    })()
    gemini = type("Gemini", (), {
        "generate": lambda *args, **kwargs: '{"ok": true}'
    })()
    monkeypatch.setattr(LLMProviderFactory, "get_provider", staticmethod(lambda: groq))
    monkeypatch.setattr(LLMProviderFactory, "get_fallback_provider", staticmethod(lambda: gemini))
    LLMProviderFactory.clear_exhausted()
    monkeypatch.setattr("app.settings.settings.LLM_PROVIDER", "groq")
    assert json.loads(LLMProviderFactory.generate("test"))["ok"] is True


def test_confidence_words_are_normalized():
    parsed = PDFDocumentService._normalize_json_object({
        "document_category": "HEALTHCARE",
        "document_type": "Patient referral",
        "confidence": "high",
    })
    assert parsed["confidence"] == 0.90


def test_invalid_groq_key_uses_gemini(monkeypatch):
    groq = type("Groq", (), {
        "generate": lambda *args, **kwargs: (_ for _ in ()).throw(
            RuntimeError("401 invalid api key")
        )
    })()
    gemini = type("Gemini", (), {
        "generate": lambda *args, **kwargs: '{"ok": true}'
    })()
    monkeypatch.setattr(LLMProviderFactory, "get_provider", staticmethod(lambda: groq))
    monkeypatch.setattr(LLMProviderFactory, "get_fallback_provider", staticmethod(lambda: gemini))
    LLMProviderFactory.clear_exhausted()
    monkeypatch.setattr("app.settings.settings.LLM_PROVIDER", "groq")
    assert json.loads(LLMProviderFactory.generate("test"))["ok"] is True
    assert LLMProviderFactory._fallback_used is True


def test_gemini_primary_failure_uses_groq(monkeypatch):
    gemini = type("Gemini", (), {
        "generate": lambda *args, **kwargs: (_ for _ in ()).throw(
            RuntimeError("429 quota exhausted")
        )
    })()
    groq = type("Groq", (), {
        "generate": lambda *args, **kwargs: '{"ok": true}'
    })()
    monkeypatch.setattr(LLMProviderFactory, "get_provider", staticmethod(lambda: gemini))
    monkeypatch.setattr(LLMProviderFactory, "get_fallback_provider", staticmethod(lambda: groq))
    LLMProviderFactory.clear_exhausted()
    monkeypatch.setattr("app.settings.settings.LLM_PROVIDER", "gemini")
    assert json.loads(LLMProviderFactory.generate("test"))["ok"] is True
    assert LLMProviderFactory._fallback_used is True


def test_both_providers_unavailable_has_sanitized_category(monkeypatch):
    primary = type("Primary", (), {
        "generate": lambda *args, **kwargs: (_ for _ in ()).throw(
            RuntimeError("429 quota exhausted")
        )
    })()
    fallback = type("Fallback", (), {
        "generate": lambda *args, **kwargs: (_ for _ in ()).throw(
            RuntimeError("504 deadline exceeded")
        )
    })()
    monkeypatch.setattr(LLMProviderFactory, "get_provider", staticmethod(lambda: primary))
    monkeypatch.setattr(LLMProviderFactory, "get_fallback_provider", staticmethod(lambda: fallback))
    LLMProviderFactory.clear_exhausted()
    monkeypatch.setattr("app.settings.settings.LLM_PROVIDER", "groq")
    try:
        LLMProviderFactory.generate("test")
    except ProviderUnavailableError as exc:
        assert exc.category == "AI_UNAVAILABLE"
        assert "API key" not in exc.reason
        assert "quota" in exc.reason.lower() or "timeout" in exc.reason.lower()
    else:
        raise AssertionError("Expected ProviderUnavailableError")


@pytest.mark.parametrize(
    ("text", "document_type"),
    [
        ("Discharge summary. Admission date 2026-01-01. Discharge date 2026-01-05.", "Discharge summary"),
        ("Prescription for Test Patient. Metformin 500 mg twice daily. Prescriber: Dr Test.", "Prescription"),
    ],
)
def test_additional_healthcare_types_complete(tmp_path, text, document_type):
    path = tmp_path / f"{document_type.lower().replace(' ', '-')}.pdf"
    make_pdf(path, text)
    classification = json.dumps({
        "document_category": "HEALTHCARE",
        "document_type": document_type,
        "confidence": 0.96,
        "supporting_indicators": [document_type.lower()],
        "rejection_reason": None,
        "requires_manual_review": False,
    })
    extraction = json.dumps({
        "document_type": document_type,
        "fields": (
            {"diagnoses": ["Test diagnosis"]}
            if document_type == "Discharge summary"
            else {"medications": ["Metformin 500 mg twice daily"]}
        ),
        "source_pages": [1],
        "confidence": 0.90,
    })
    with patch(
        "app.services.pdf_document_service.LLMProviderFactory.generate",
        side_effect=[classification, extraction],
    ):
        result = PDFDocumentService().process(str(path), path.name)
    assert result.status == "COMPLETED"
    assert result.classification.document_type == document_type


def test_missing_referral_purpose_requires_review():
    classification = PDFClassification(
        document_category="HEALTHCARE",
        document_type="Patient referral",
        confidence=0.95,
    )
    extraction = StructuredHealthcareDocument(
        document_type="Patient referral",
        fields={"patient_details": "Test Patient"},
        source_pages=[1],
        confidence=0.95,
    )
    valid, errors = PDFDocumentService.validate_extraction(
        classification,
        extraction,
    )
    assert not valid
    assert any("Referral purpose" in error for error in errors)


def test_completed_referral_passes_critical_validation():
    classification = PDFClassification(
        document_category="HEALTHCARE",
        document_type="Patient referral",
        confidence=0.95,
    )
    extraction = StructuredHealthcareDocument(
        document_type="Patient referral",
        fields={
            "patient_details": "Test Patient",
            "referral_reason": "Chest pain",
            "specialty": "Cardiology",
        },
        source_pages=[1],
        confidence=0.95,
    )
    valid, errors = PDFDocumentService.validate_extraction(
        classification,
        extraction,
    )
    assert valid
    assert errors == []


def test_completed_pdf_persists_record_crm_and_generated_message(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'outputs.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    result = PDFProcessingResult(
        file=PDFFileInfo(
            filename="referral.pdf",
            size_bytes=100,
            page_count=1,
            sha256="a" * 64,
        ),
        status="COMPLETED",
        classification=PDFClassification(
            document_category="HEALTHCARE",
            document_type="Patient referral",
            confidence=0.95,
        ),
        extraction=StructuredHealthcareDocument(
            document_type="Patient referral",
            fields={
                "patient_details": {"name": "Test Patient"},
                "referral_reason": "Chest pain",
                "specialty": "Cardiology",
            },
            source_pages=[1],
            confidence=0.95,
            validation_passed=True,
        ),
    )
    with Session(engine) as db:
        outputs = UploadProcessor.persist_completed_pdf_outputs(db, result)
        assert outputs["record"] is not None
        assert outputs["crm"] == "GENERATED"
        assert outputs["message"] == "GENERATED"
