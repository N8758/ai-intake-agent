from fastapi import APIRouter
from fastapi import Depends, Query

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.repository import Repository
import re

router = APIRouter(
    prefix="/logs",
    tags=["Logs"],
)


def sanitize_log_message(message):
    text = str(message or "")
    if re.search(r"429|resource[_ ]exhausted|quota|api[_ -]?key|stack trace", text, re.I):
        return "AI provider temporarily unavailable. Fallback or retry may be available."
    return text


@router.get("/")
def get_all_logs(
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=250),
    offset: int = Query(default=0, ge=0),
):
    repository = Repository(db)

    logs = repository.get_all_processing_logs()[offset:offset + limit]
    return [
        {
            "id": log.id,
            "record_id": log.record_id,
            "step_name": log.step_name,
            "status": log.status,
            "message": sanitize_log_message(log.message),
            "created_at": log.created_at,
        }
        for log in logs
    ]


@router.get("/{record_id}")
def get_logs_by_record(
    record_id: int,
    db: Session = Depends(get_db),
):
    repository = Repository(db)

    logs = repository.get_processing_logs_by_record_id(
        record_id
    )

    return [
        {
            "id": log.id,
            "record_id": log.record_id,
            "step_name": log.step_name,
            "status": log.status,
            "message": sanitize_log_message(log.message),
            "created_at": log.created_at,
        }
        for log in logs
    ]