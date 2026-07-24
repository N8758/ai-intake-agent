from fastapi import APIRouter
from fastapi import Depends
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

router = APIRouter()

router.include_router(health_router)
router.include_router(pipeline_router)
router.include_router(crm_router)
router.include_router(reasoning_router)
router.include_router(messages_router)
router.include_router(logs_router)
router.include_router(jobs_router)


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
):

    repository = Repository(db)

    return repository.get_all_records()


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