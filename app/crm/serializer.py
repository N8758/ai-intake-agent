from datetime import datetime
from typing import Any


class CRMSerializer:
    """
    Converts a UnifiedRecord into a CRM-ready payload.
    """

    @staticmethod
    def serialize(record) -> dict[str, Any]:

        payload = {
            "record_id": getattr(record, "id", None),
            "source_id": getattr(record, "source_id", None),
            "source": getattr(record, "source", None),

            "first_name": getattr(record, "first_name", None),
            "last_name": getattr(record, "last_name", None),
            "full_name": getattr(record, "full_name", None),

            "email": getattr(record, "email", None),
            "phone": getattr(record, "phone", None),

            "patient_id": getattr(record, "patient_id", None),

            "classification": getattr(record, "classification", None),
            "priority": getattr(record, "priority", None),
            "decision": getattr(record, "ai_decision", None),
            "confidence": getattr(record, "confidence", None),

            "summary": getattr(record, "summary", None),
            "generated_message": getattr(
                record,
                "generated_message",
                None,
            ),

            "reasoning": getattr(record, "ai_reasoning", None),

            "status": "READY",

            "processed_at": datetime.utcnow().isoformat(),
        }

        return {
            key: value
            for key, value in payload.items()
            if value is not None
        }

    @staticmethod
    def serialize_many(records):

        return [
            CRMSerializer.serialize(record)
            for record in records
        ]

    @staticmethod
    def to_json(record):

        import json

        return json.dumps(
            CRMSerializer.serialize(record),
            indent=4,
            default=str,
        )