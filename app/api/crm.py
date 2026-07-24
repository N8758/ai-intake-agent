from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.repository import Repository
from app.services.crm_service import CRMService

router = APIRouter(
    prefix="/crm",
    tags=["CRM"],
)


@router.post("/{record_id}")
def create_payload(
    record_id: int,
    db: Session = Depends(get_db),
):

    repository = Repository(db)

    record = repository.get_record_by_id(record_id)

    if record is None:

        return {
            "success": False,
            "message": "Record not found",
        }

    service = CRMService(db)

    payload = service.send(record)

    return {
        "success": True,
        "payload": payload,
    }


@router.get("/")
def get_all_payloads(
    db: Session = Depends(get_db),
):
    repository = Repository(db)

    return repository.get_all_crm_payloads()


@router.get("/{record_id}")
def get_payload(
    record_id: int,
    db: Session = Depends(get_db),
):
    repository = Repository(db)

    payload = repository.get_crm_payload_by_record_id(
        record_id
    )

    if payload is None:

        return {
            "success": False,
            "message": "CRM payload not found",
        }

    return payload