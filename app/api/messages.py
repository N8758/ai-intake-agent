from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.repository import Repository

router = APIRouter(
    prefix="/messages",
    tags=["Generated Messages"],
)


@router.get("/")
def get_all_messages(
    db: Session = Depends(get_db),
):
    """
    Get all generated messages.
    """

    repository = Repository(db)

    messages = (
        db.query(repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"])
        .order_by(
            repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"].created_at.desc()
        )
        .all()
    )

    return messages


@router.get("/{record_id}")
def get_message_by_record(
    record_id: int,
    db: Session = Depends(get_db),
):
    """
    Get generated message for a specific record.
    """

    message = (
        db.query(repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"])
        .filter(
            repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"].record_id == record_id
        )
        .first()
    )

    if message is None:
        raise HTTPException(
            status_code=404,
            detail="Generated message not found.",
        )

    return message


@router.delete("/{record_id}")
def delete_message(
    record_id: int,
    db: Session = Depends(get_db),
):
    """
    Delete generated message by record id.
    """

    message = (
        db.query(repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"])
        .filter(
            repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"].record_id == record_id
        )
        .first()
    )

    if message is None:
        raise HTTPException(
            status_code=404,
            detail="Generated message not found.",
        )

    db.delete(message)
    db.commit()

    return {
        "success": True,
        "message": "Generated message deleted successfully.",
    }


@router.get("/channel/{channel}")
def get_messages_by_channel(
    channel: str,
    db: Session = Depends(get_db),
):
    """
    Get messages by communication channel.
    """

    messages = (
        db.query(repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"])
        .filter(
            repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"].channel == channel
        )
        .order_by(
            repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"].created_at.desc()
        )
        .all()
    )

    return messages


@router.get("/status/{status}")
def get_messages_by_status(
    status: str,
    db: Session = Depends(get_db),
):
    """
    Get messages by delivery status.
    """

    messages = (
        db.query(repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"])
        .filter(
            repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"].status == status
        )
        .order_by(
            repository.__class__.__dict__["save_generated_message"].__globals__["GeneratedMessage"].created_at.desc()
        )
        .all()
    )

    return messages