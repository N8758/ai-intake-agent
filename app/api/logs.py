from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.repository import Repository

router = APIRouter(
    prefix="/logs",
    tags=["Logs"],
)


@router.get("/")
def get_all_logs(
    db: Session = Depends(get_db),
):
    repository = Repository(db)

    logs = repository.get_all_processing_logs()

    return logs


@router.get("/{record_id}")
def get_logs_by_record(
    record_id: int,
    db: Session = Depends(get_db),
):
    repository = Repository(db)

    logs = repository.get_processing_logs_by_record_id(
        record_id
    )

    return logs