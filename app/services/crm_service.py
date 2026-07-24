import json

from app.database.repository import Repository


class CRMService:

    def __init__(self, db):
        self.repository = Repository(db)

    def create_payload(self, record):

        payload = {
            "record_id": record.id,
            "payload": json.dumps({
                "classification": record.classification,
                "priority": record.priority,
                "decision": getattr(record, "ai_decision", None),
                "confidence": getattr(record, "confidence", None),
                "message": getattr(record, "generated_message", None),
                "summary": getattr(record, "summary", None),
            }),
            "status": "SUCCESS",
        }

        return payload

    def save_payload(self, record):

        payload = self.create_payload(record)

        self.repository.save_crm_payload(payload)

        return payload

    def send(self, record):

        payload = self.create_payload(record)

        return payload