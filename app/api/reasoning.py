from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import ReasoningLog

router = APIRouter(
    prefix="/reasoning",
    tags=["Agent Reasoning"],
)


@router.get("/")
def get_all_reasoning_logs(
    db: Session = Depends(get_db),
):
    """
    Get all reasoning logs.
    """

    logs = (
        db.query(ReasoningLog)
        .order_by(ReasoningLog.created_at.desc())
        .all()
    )

    return logs


@router.get("/{record_id}")
def get_reasoning_by_record(
    record_id: int,
    db: Session = Depends(get_db),
):
    """
    Get reasoning log for a specific record.
    """

    reasoning = (
        db.query(ReasoningLog)
        .filter(
            ReasoningLog.record_id == record_id
        )
        .first()
    )

    if reasoning is None:
        raise HTTPException(
            status_code=404,
            detail="Reasoning log not found.",
        )

    return reasoning


@router.delete("/{record_id}")
def delete_reasoning(
    record_id: int,
    db: Session = Depends(get_db),
):
    """
    Delete reasoning log by record id.
    """

    reasoning = (
        db.query(ReasoningLog)
        .filter(
            ReasoningLog.record_id == record_id
        )
        .first()
    )

    if reasoning is None:
        raise HTTPException(
            status_code=404,
            detail="Reasoning log not found.",
        )

    db.delete(reasoning)
    db.commit()

    return {
        "success": True,
        "message": "Reasoning log deleted successfully.",
    }


@router.get("/provider/{provider}")
def get_reasoning_by_provider(
    provider: str,
    db: Session = Depends(get_db),
):
    """
    Get reasoning logs by LLM provider.
    """

    logs = (
        db.query(ReasoningLog)
        .filter(
            ReasoningLog.llm_provider == provider
        )
        .order_by(
            ReasoningLog.created_at.desc()
        )
        .all()
    )

    return logs


@router.get("/model/{model_name}")
def get_reasoning_by_model(
    model_name: str,
    db: Session = Depends(get_db),
):
    """
    Get reasoning logs by model.
    """

    logs = (
        db.query(ReasoningLog)
        .filter(
            ReasoningLog.model_name == model_name
        )
        .order_by(
            ReasoningLog.created_at.desc()
        )
        .all()
    )

    return logs