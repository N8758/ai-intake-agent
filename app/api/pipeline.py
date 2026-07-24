from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
import tempfile
import traceback



from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.unified_record import UnifiedRecord
from app.services.pipeline_service import PipelineService
from app.services.ingestion_service import IngestionService
from concurrent.futures import ThreadPoolExecutor

from app.services.job_manager import JobManager
from app.services.upload_processor import UploadProcessor

router = APIRouter(
    prefix="/pipeline",
    tags=["Pipeline"],
)

executor = ThreadPoolExecutor(max_workers=2)


@router.post("/process")
def process_record(
    record: UnifiedRecord,
    db: Session = Depends(get_db),
):
    try:
        service = PipelineService(db)

        result = service.process_record(record)

        return {
    "success": True,
    "data": {
        "id": result.id,
        "source": result.source,
        "source_id": result.source_id,
        "full_name": result.full_name,
        "email": result.email,
        "phone": result.phone,
        "priority": result.priority,
        "classification": result.classification,
    },
}

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


@router.post("/upload")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    try:

        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp:
            temp.write(await file.read())
            temp_path = temp.name

        job_id = JobManager.create_job()

        executor.submit(
            UploadProcessor.process_csv_job,
            job_id,
            temp_path,
        )

        return {
            "success": True,
            "job_id": job_id,
            "status": "PROCESSING",
            "message": "CSV uploaded successfully. Background processing started."
        }

    except Exception as exc:

        print("\n========== UPLOAD ERROR ==========")
        traceback.print_exc()
        print("Exception:", repr(exc))
        print("==================================\n")

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )