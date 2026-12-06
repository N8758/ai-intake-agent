from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
import tempfile
import traceback
import time
from pathlib import Path
from app.settings import settings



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


@router.post("/upload-pdf")
async def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    upload_started = time.perf_counter()
    filename = file.filename or "upload.pdf"
    suffix = Path(filename).suffix.lower()
    content_type = file.content_type or "application/pdf"
    if suffix != ".pdf":
        raise HTTPException(status_code=400, detail="Only .pdf files are accepted.")
    if content_type not in ("application/pdf", "application/x-pdf"):
        raise HTTPException(status_code=400, detail="Invalid PDF MIME type.")

    data = await file.read()
    max_bytes = settings.PDF_MAX_FILE_SIZE_MB * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"PDF exceeds {settings.PDF_MAX_FILE_SIZE_MB} MB.",
        )
    if len(data) < 5 or not data.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Invalid PDF signature.")

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf",
        ) as temp:
            temp.write(data)
            temp_path = temp.name

        job_id = JobManager.create_job(total_records=1)
        executor.submit(
            UploadProcessor.process_pdf_job,
            job_id,
            temp_path,
            filename,
            content_type,
        )
        return {
            "success": True,
            "job_id": job_id,
            "status": "PROCESSING",
            "message": "PDF uploaded successfully. Document processing started.",
            "upload_response_ms": round(
                (time.perf_counter() - upload_started) * 1000,
                2,
            ),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))