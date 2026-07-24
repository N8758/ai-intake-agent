from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.crm.receiver import CRMReceiver
from app.services.pipeline_service import PipelineService
from app.utils.logger import Logger

logger = Logger.get_logger(__name__)

router = APIRouter(
    prefix="/webhook",
    tags=["CRM Webhook"],
)


@router.post("/crm")
def receive_crm_webhook(
    payload: dict,
    db: Session = Depends(get_db),
):
    """
    Receive CRM webhook payload and process it
    through the AI pipeline.
    """

    try:

        record = CRMReceiver.receive(payload)

        pipeline = PipelineService(db)

        processed_record = pipeline.process_record(record)

        logger.info(
            "CRM webhook processed successfully."
        )

        return {
            "success": True,
            "message": "Webhook processed successfully.",
            "record": processed_record.model_dump(),
        }

    except Exception as exc:

        logger.exception(
            "CRM webhook processing failed."
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )