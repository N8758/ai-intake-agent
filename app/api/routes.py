from fastapi import APIRouter
from fastapi import Depends, Query
from fastapi import HTTPException
from fastapi import APIRouter


from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.pipeline_service import PipelineService
from app.database.repository import Repository
from app.schemas.unified_record import UnifiedRecord
from app.api.health import router as health_router
from app.api.pipeline import router as pipeline_router
from app.api.crm import router as crm_router
from app.api.reasoning import router as reasoning_router
from app.api.messages import router as messages_router
from app.api.logs import router as logs_router
from app.api.jobs import router as jobs_router
from app.database.models import (
    DocumentIntake,
    Record,
    CRMPayload,
    GeneratedMessage,
)
from app.settings import settings
from app.llm.provider_factory import LLMProviderFactory

router = APIRouter()

router.include_router(health_router)
router.include_router(pipeline_router)
router.include_router(crm_router)
router.include_router(reasoning_router)
router.include_router(messages_router)
router.include_router(logs_router)
router.include_router(jobs_router)


@router.get("/documents")
def get_documents(
    db: Session = Depends(get_db),
    status: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=250),
    offset: int = Query(default=0, ge=0),
):
    query = db.query(DocumentIntake)
    if status:
        statuses = [value.strip().upper() for value in status.split(",")]
        query = query.filter(DocumentIntake.status.in_(statuses))
    return query.order_by(DocumentIntake.created_at.desc()).offset(offset).limit(limit).all()


@router.get("/documents/{document_id}")
def get_document_detail(document_id: int, db: Session = Depends(get_db)):
    document = db.query(DocumentIntake).filter(DocumentIntake.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    def parse_json(value):
        if not value:
            return None
        try:
            return __import__("json").loads(value)
        except Exception:
            return None

    logs = []
    if document.filename:
        from app.database.models import ProcessingLog
        logs = (
            db.query(ProcessingLog)
            .filter(ProcessingLog.message.contains(document.filename))
            .order_by(ProcessingLog.created_at.desc())
            .all()
        )

    record = None
    crm_payload = None
    message = None
    if document.sha256:
        record = db.query(Record).filter(
            Record.source_id == document.sha256
        ).first()
    if record:
        crm_payload = db.query(CRMPayload).filter(
            CRMPayload.record_id == record.id
        ).first()
        message = db.query(GeneratedMessage).filter(
            GeneratedMessage.record_id == record.id
        ).first()

    return {
        "id": document.id,
        "filename": document.filename,
        "sha256": document.sha256,
        "document_category": document.document_category,
        "document_type": document.document_type,
        "confidence": document.confidence,
        "status": document.status,
        "classification": parse_json(document.classification_json),
        "extraction": parse_json(document.extraction_json),
        "timings": parse_json(document.timings_json),
        "created_at": document.created_at,
        "processing_history": [
            {
                "step_name": log.step_name,
                "status": log.status,
                "message": log.message,
                "created_at": log.created_at,
            }
            for log in logs
        ],
        "linked_outputs": {
            "record": record.id if record else None,
            "crm_payload": (
                parse_json(crm_payload.payload)
                if crm_payload else None
            ),
            "generated_message": (
                {
                    "channel": message.channel,
                    "subject": message.subject,
                    "message": message.message,
                    "status": message.status,
                }
                if message else None
            ),
        },
    }


@router.get("/providers/status")
def get_provider_status():
    primary = settings.LLM_PROVIDER.lower()
    fallback = "groq" if primary == "gemini" else "gemini"
    return {
        "primary": {
            "name": primary,
            "configured": bool(
                settings.GEMINI_API_KEY
                if primary == "gemini"
                else settings.GROQ_API_KEY
            ),
            "temporarily_unavailable":
                primary in LLMProviderFactory._exhausted_providers,
        },
        "fallback": {
            "name": fallback,
            "configured": bool(
                settings.GEMINI_API_KEY
                if fallback == "gemini"
                else settings.GROQ_API_KEY
            ),
            "temporarily_unavailable":
                fallback in LLMProviderFactory._exhausted_providers,
        },
    }


@router.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "AI Agent Pipeline",
    }


@router.post("/pipeline/process")
def process_record(
    record: UnifiedRecord,
    db: Session = Depends(get_db),
):

    try:

        service = PipelineService(db)

        result = service.process_record(record)

        return result.model_dump()

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


@router.get("/records")
def get_records(
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=250),
    offset: int = Query(default=0, ge=0),
):

    repository = Repository(db)
    records = repository.get_all_records()
    return records[offset:offset + limit]


@router.get("/records/{record_id}")
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
):

    repository = Repository(db)

    record = repository.get_record_by_id(record_id)

    if record is None:

        raise HTTPException(
            status_code=404,
            detail="Record not found",
        )

    return record