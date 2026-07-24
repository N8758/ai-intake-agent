from typing import Any

from app.schemas.unified_record import UnifiedRecord
from app.utils.logger import Logger
from app.utils.exceptions import CRMException


logger = Logger.get_logger(__name__)


class CRMReceiver:
    """
    Converts incoming CRM payloads into UnifiedRecord objects.
    """

    @staticmethod
    def receive(payload: dict[str, Any]) -> UnifiedRecord:

        if not isinstance(payload, dict):
            raise CRMException("CRM payload must be a dictionary.")

        try:

            record = UnifiedRecord(

                source=payload.get("source", "CRM"),

                source_id=payload.get("source_id"),

                first_name=payload.get("first_name"),

                last_name=payload.get("last_name"),

                full_name=payload.get("full_name"),

                email=payload.get("email"),

                phone=payload.get("phone"),

                patient_id=payload.get("patient_id"),

                classification=payload.get("classification"),

                priority=payload.get("priority"),

                ai_decision=payload.get("decision"),

                confidence=payload.get("confidence", 0.0),

                summary=payload.get("summary"),

                generated_message=payload.get("generated_message"),

                ai_reasoning=payload.get("reasoning"),
            )

            logger.info(
                "CRM payload converted successfully."
            )

            return record

        except Exception as exc:

            logger.exception(
                "Failed to convert CRM payload."
            )

            raise CRMException(str(exc)) from exc

    @staticmethod
    def receive_many(payloads: list[dict[str, Any]]) -> list[UnifiedRecord]:

        records = []

        for payload in payloads:

            records.append(
                CRMReceiver.receive(payload)
            )

        return records