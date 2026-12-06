from app.database.connection import SessionLocal
from app.services.job_manager import JobManager
from app.services.pipeline_service import PipelineService
from app.services.ingestion_service import IngestionService
import os
import json
from app.database.models import (
    DocumentIntake,
    ProcessingLog,
    Record,
    CRMPayload,
    GeneratedMessage,
)
import time
import hashlib
from datetime import datetime, timezone
from app.settings import settings
import logging

logger = logging.getLogger(__name__)


class UploadProcessor:

    @staticmethod
    def _patient_identity(fields: dict) -> tuple[str | None, str | None]:
        details = fields.get("patient_details")
        full_name = None
        if isinstance(details, dict):
            full_name = (
                details.get("name")
                or details.get("full_name")
                or details.get("patient_name")
            )
        elif isinstance(details, str):
            full_name = details
        if not full_name:
            full_name = fields.get("patient_name")
        if not full_name:
            return None, None
        names = str(full_name).strip().split(" ", 1)
        first_name = names[0] if names else None
        last_name = names[1] if len(names) > 1 else None
        return first_name, last_name

    @staticmethod
    def persist_completed_pdf_outputs(db, result) -> dict:
        if result.status != "COMPLETED" or not result.extraction:
            return {"record": None, "crm": None, "message": None}

        fields = result.extraction.fields or {}
        first_name, last_name = UploadProcessor._patient_identity(fields)
        if not first_name:
            return {"record": None, "crm": None, "message": None}

        source_id = result.file.sha256
        record = db.query(Record).filter(Record.source_id == source_id).first()
        if record is None:
            record = Record(
                source="PDF",
                source_id=source_id,
                first_name=first_name,
                last_name=last_name,
                full_name=(
                    str(fields.get("patient_name"))
                    if fields.get("patient_name")
                    else " ".join(
                        value for value in (first_name, last_name) if value
                    )
                ),
                condition=(
                    fields.get("referral_reason")
                    or fields.get("diagnosis")
                    or fields.get("reason")
                ),
                priority="MEDIUM",
                classification=result.classification.document_type,
                validation_passed=result.extraction.validation_passed,
                validation_errors=", ".join(result.extraction.validation_errors),
            )
            db.add(record)
            db.flush()

        crm_payload = db.query(CRMPayload).filter(
            CRMPayload.record_id == record.id
        ).first()
        if crm_payload is None:
            structured_payload = {
                "document_type": result.classification.document_type,
                "document_category": result.classification.document_category,
                "confidence": result.classification.confidence,
                "extracted_fields": fields,
                "validation_passed": result.extraction.validation_passed,
                "validation_errors": result.extraction.validation_errors,
                "source_sha256": source_id,
                "status": "READY",
            }
            crm_payload = CRMPayload(
                record_id=record.id,
                payload=json.dumps(structured_payload),
                endpoint=None,
                status="GENERATED",
            )
            db.add(crm_payload)

        message = db.query(GeneratedMessage).filter(
            GeneratedMessage.record_id == record.id
        ).first()
        if message is None:
            document_type = result.classification.document_type
            patient_name = record.full_name
            reason = (
                fields.get("referral_reason")
                or fields.get("consultation_reason")
                or "document review"
            )
            draft = (
                f"Healthcare document follow-up for {patient_name}: "
                f"a {document_type.lower()} is available for review"
                + (
                    f" regarding {reason}."
                    if reason
                    else "."
                )
            )
            message = GeneratedMessage(
                record_id=record.id,
                channel="EMAIL",
                subject=f"{document_type} Follow-up",
                message=draft,
                status="GENERATED",
            )
            db.add(message)

        db.commit()
        return {
            "record": record.id,
            "crm": crm_payload.status,
            "message": message.status,
        }

    @staticmethod
    def get_linked_outputs(db, sha256: str) -> dict:
        record = db.query(Record).filter(Record.source_id == sha256).first()
        if record is None:
            return {"record": None, "crm": None, "message": None}
        crm_payload = db.query(CRMPayload).filter(
            CRMPayload.record_id == record.id
        ).first()
        message = db.query(GeneratedMessage).filter(
            GeneratedMessage.record_id == record.id
        ).first()
        return {
            "record": record.id,
            "crm": crm_payload.status if crm_payload else None,
            "message": message.status if message else None,
        }

    @staticmethod
    def process_csv_job(job_id: str, csv_path: str):
        db = SessionLocal()

        try:

            ingestion = IngestionService()
            records = ingestion.load_csv(csv_path)

            pipeline = PipelineService(db)

            total = len(records)
            completed = 0
            failed = 0

            job = JobManager.get_job(job_id)

            if job:
                JobManager.update_job(job_id, {"total_records": total})

            for index, record in enumerate(records, start=1):


                try:
                    pipeline.process_record(record)
                    completed += 1
                    JobManager.update_progress(job_id)

                except Exception as exc:
                     if "429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc):
                         failed += 1
                         JobManager.fail_job(
                             job_id,
                             "AI API quota is over. Please try again later.",
                         )
                         return
                     failed += 1
                     continue

            job = JobManager.get_job(job_id)

            if job:
                JobManager.update_job(job_id, {
                    "status": "COMPLETED" if failed == 0 else "COMPLETED_WITH_ERRORS",
                    "progress": 100,
                    "processed_records": completed + failed,
                    "completed_records": completed,
                    "failed_records": failed,
                    "message": (
                    f"CSV processed: {completed} completed, {failed} failed."
                    ),
                })

        except Exception as exc:
            JobManager.fail_job(
                job_id,
                str(exc)
            )

        finally:
            db.close()
            if sha256:
                JobManager.release_document(sha256)
            try:
                os.unlink(csv_path)
            except FileNotFoundError:
                pass

    @staticmethod
    def process_pdf_job(
        job_id: str,
        pdf_path: str,
        filename: str,
        content_type: str = "application/pdf",
    ):
        db = SessionLocal()
        sha256 = None
        try:
            persistence_started = time.perf_counter()
            data = open(pdf_path, "rb").read()
            sha256 = hashlib.sha256(data).hexdigest()
            claim_deadline = time.monotonic() + 30
            while not JobManager.claim_document(sha256):
                existing_while_waiting = db.query(DocumentIntake).filter(
                    DocumentIntake.sha256 == sha256
                ).first()
                if existing_while_waiting and existing_while_waiting.status in {
                    "COMPLETED",
                    "REJECTED",
                    "REVIEW_REQUIRED",
                }:
                    duplicate_result = {
                        "file": {
                            "filename": existing_while_waiting.filename or filename,
                            "size_bytes": len(data),
                            "page_count": None,
                            "sha256": sha256,
                            "encrypted": False,
                        },
                        "status": existing_while_waiting.status,
                        "classification": (
                            json.loads(existing_while_waiting.classification_json)
                            if existing_while_waiting.classification_json else None
                        ),
                        "extraction": (
                            json.loads(existing_while_waiting.extraction_json)
                            if existing_while_waiting.extraction_json else None
                        ),
                        "timings_ms": (
                            json.loads(existing_while_waiting.timings_json)
                            if existing_while_waiting.timings_json else {}
                        ),
                        "duplicate": True,
                        "validation": None,
                        "failure": None,
                    }
                    duplicate_result["linked_outputs"] = UploadProcessor.get_linked_outputs(
                        db,
                        sha256,
                    )
                    JobManager.update_job(job_id, {
                        "status": existing_while_waiting.status,
                        "progress": 100,
                        "processed_records": 1,
                        "completed_records": 1,
                        "failed_records": 0,
                        "duplicate": True,
                        "result": duplicate_result,
                        "message": "Duplicate detected — previous analysis retrieved. No AI tokens consumed.",
                    })
                    return
                if time.monotonic() >= claim_deadline:
                    JobManager.fail_job(
                        job_id,
                        "This PDF is already being processed. Wait briefly, then retry.",
                    )
                    return
                time.sleep(0.25)
            existing = db.query(DocumentIntake).filter(
                DocumentIntake.sha256 == sha256
            ).first()
            if existing and existing.status in {"COMPLETED", "REJECTED"}:
                duplicate_result = {
                    "file": {
                        "filename": existing.filename or filename,
                        "size_bytes": existing.timings_json and len(data),
                        "page_count": None,
                        "sha256": sha256,
                        "encrypted": False,
                    },
                    "status": existing.status,
                    "classification": (
                        json.loads(existing.classification_json)
                        if existing.classification_json else None
                    ),
                    "extraction": (
                        json.loads(existing.extraction_json)
                        if existing.extraction_json else None
                    ),
                    "validation": (
                        json.loads(existing.extraction_json).get("validation_passed")
                        if existing.extraction_json
                        and isinstance(json.loads(existing.extraction_json), dict)
                        else None
                    ),
                    "timings_ms": (
                        json.loads(existing.timings_json)
                        if existing.timings_json else {}
                    ),
                    "duplicate": True,
                }
                duplicate_result["linked_outputs"] = UploadProcessor.get_linked_outputs(
                    db,
                    sha256,
                )
                job = JobManager.get_job(job_id)
                if job:
                    JobManager.update_job(job_id, {
                        "total_records": 1,
                        "completed_records": 0,
                        "failed_records": 0,
                        "processed_records": 1,
                        "progress": 100,
                        "status": existing.status,
                        "duplicate": True,
                        "result": duplicate_result,
                        "message": "Duplicate detected — previous analysis retrieved. No AI tokens consumed.",
                    })
                return

            retry_existing = existing if existing else None
            existing = None

            ingestion = IngestionService()
            result = ingestion.load_pdf(
                pdf_path,
                filename=filename,
                content_type=content_type,
            )
            if result.failure:
                result.failure["document_name"] = filename

            existing = db.query(DocumentIntake).filter(
                DocumentIntake.sha256 == result.file.sha256
            ).first()
            if existing:
                result.duplicate = True

            document_record = DocumentIntake(
                sha256=result.file.sha256,
                filename=result.file.filename,
                document_category=(
                    result.classification.document_category
                    if result.classification else None
                ),
                document_type=(
                    result.classification.document_type
                    if result.classification else None
                ),
                confidence=(
                    result.classification.confidence
                    if result.classification else None
                ),
                status=result.status,
                classification_json=(
                    json.dumps(result.failure)
                    if result.status == "FAILED" and result.failure
                    else (
                        result.classification.model_dump_json()
                        if result.classification else None
                    )
                ),
                extraction_json=(
                    result.extraction.model_dump_json()
                    if result.extraction else None
                ),
            )
            db.commit()
            result.timings_ms["database_persistence_ms"] = round(
                (time.perf_counter() - persistence_started) * 1000,
                2,
            )
            document_record.timings_json = json.dumps(result.timings_ms)
            if retry_existing:
                retry_existing.filename = document_record.filename
                retry_existing.document_category = document_record.document_category
                retry_existing.document_type = document_record.document_type
                retry_existing.confidence = document_record.confidence
                retry_existing.status = document_record.status
                retry_existing.classification_json = document_record.classification_json
                retry_existing.extraction_json = document_record.extraction_json
                retry_existing.timings_json = document_record.timings_json
            elif not existing:
                db.add(document_record)
            db.commit()
            linked_outputs = UploadProcessor.persist_completed_pdf_outputs(
                db,
                result,
            )
            result.timings_ms["linked_output_persistence_ms"] = round(
                (time.perf_counter() - persistence_started) * 1000,
                2,
            )
            document_record.timings_json = json.dumps(result.timings_ms)
            db.commit()

            db.add(ProcessingLog(
                record_id=None,
                step_name="PDF_INTAKE",
                status=result.status,
                message=(
                    f"{filename}: document analysis {result.status.lower().replace('_', ' ')}"
                ),
            ))
            db.commit()

            job = JobManager.get_job(job_id)
            if job:
                result_payload = result.model_dump()
                result_payload["linked_outputs"] = linked_outputs
                JobManager.update_job(job_id, {
                    "total_records": 1,
                    "completed_records": 1 if not existing else 0,
                    "failed_records": 0,
                    "processed_records": 1,
                    "progress": 100,
                    "status": result.status,
                    "duplicate": result.duplicate,
                    "result": result_payload,
                    "message": (
                        "Duplicate PDF detected." if existing
                        else "PDF processed successfully."
                    ),
                })
        except Exception as exc:
            db.rollback()
            logger.exception(
                "PDF job failed internally: %s",
                type(exc).__name__,
            )
            error_text = str(exc)
            lowered = error_text.lower()
            if "encrypted" in lowered:
                category, stage, reason, action = "PDF_VALIDATION", "PDF validation", "The PDF is encrypted. Unlock it before upload.", "Upload an unlocked PDF."
            elif "corrupt" in lowered or "signature" in lowered or "fitz" in lowered:
                category, stage, reason, action = "PDF_VALIDATION", "PDF validation", "The PDF is corrupted or has an invalid signature.", "Upload a valid PDF or export a new copy."
            elif "ocr_required" in lowered or "scanned" in lowered:
                category, stage, reason, action = "UNSUPPORTED_PDF", "Text extraction", "The PDF appears to be scanned and contains no extractable text.", "Upload a text-based PDF or provide OCR output."
            elif "exceeds" in lowered or "page limit" in lowered:
                category, stage, reason, action = "PDF_VALIDATION", "PDF validation", "The PDF exceeds the configured size or page limit.", "Reduce file size or page count."
            elif "provider" in lowered or "quota" in lowered:
                category, stage, reason, action = "AI_PROVIDER", "AI classification/extraction", "The configured AI providers are unavailable or exhausted.", "Retry after provider quota or availability recovers."
            elif "timeout" in lowered:
                category, stage, reason, action = "AI_TIMEOUT", "AI provider request", "The AI provider did not respond before the timeout.", "Retry with the provider available."
            else:
                category, stage, reason, action = "PROCESSING_FAILURE", "Document processing", "A technical processing error prevented analysis.", "Retry the upload. If it repeats, review backend logs."

            if sha256:
                failure_payload = {
                    "document_name": filename,
                    "processing_stage": stage,
                    "failure_category": category,
                    "reason": reason,
                    "provider": settings.LLM_PROVIDER,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "suggested_next_action": action,
                }
                existing = db.query(DocumentIntake).filter(
                    DocumentIntake.sha256 == sha256
                ).first()
                if existing:
                    existing.status = "FAILED"
                    existing.classification_json = json.dumps(failure_payload)
                else:
                    db.add(DocumentIntake(
                        sha256=sha256,
                        filename=filename,
                        status="FAILED",
                        classification_json=json.dumps(failure_payload),
                        timings_json=json.dumps({
                            "total_processing_ms": round(
                                (time.perf_counter() - persistence_started) * 1000,
                                2,
                            )
                        }),
                    ))
                db.commit()
            db.add(ProcessingLog(
                record_id=None,
                step_name="PDF_INTAKE",
                status="FAILED",
                message=f"{filename}: processing failed. The document was preserved for retry.",
            ))
            db.commit()
            JobManager.fail_job(job_id, reason)
            JobManager.update_job(job_id, {
                "failure": failure_payload if sha256 else {
                    "document_name": filename,
                    "processing_stage": stage,
                    "failure_category": category,
                    "reason": reason,
                    "provider": settings.LLM_PROVIDER,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "suggested_next_action": action,
                },
            })
        finally:
            db.close()
            try:
                os.unlink(pdf_path)
            except FileNotFoundError:
                pass