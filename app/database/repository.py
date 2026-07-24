from sqlalchemy.orm import Session

from app.database.models import (
    Record,
    ReasoningLog,
    GeneratedMessage,
    CRMPayload,
    ProcessingLog,
)


class Repository:

    def __init__(self, db: Session):
        self.db = db

    # =====================================================
    # RECORDS
    # =====================================================

    def create_record(self, data: dict):

        if hasattr(data, "model_dump"):
          data = data.model_dump()

        record_data = {
    "source": data.get("source"),
    "source_id": data.get("source_id"),
    "first_name": data.get("first_name"),
    "last_name": data.get("last_name"),
    "full_name": data.get("full_name"),
    "gender": data.get("gender"),
    "date_of_birth": data.get("date_of_birth"),
    "phone": data.get("phone"),
    "email": data.get("email"),
    "address": data.get("address"),
    "city": data.get("city"),
    "state": data.get("state"),
    "country": data.get("country"),
    "condition": data.get("condition"),
    "appointment_date": data.get("appointment_date"),
    "appointment_status": data.get("appointment_status"),
    "lead_status": data.get("lead_status"),
    "priority": data.get("priority"),
    "classification": data.get("classification"),
    "validation_passed": data.get("validation_passed"),
    "validation_errors": ",".join(data.get("validation_errors", [])),
}

        

        record = Record(**record_data)
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get_record_by_id(self, record_id: int):
        return (
            self.db.query(Record)
            .filter(Record.id == record_id)
            .first()
        )

    def get_record_by_source_id(self, source_id: str):
        return (
            self.db.query(Record)
            .filter(Record.source_id == source_id)
            .first()
        )

    def get_all_records(self):
        return (
            self.db.query(Record)
            .order_by(Record.id.desc())
            .all()
        )

    def update_record(self, record_id: int, data: dict):
        record = self.get_record_by_id(record_id)

        if not record:
            return None

        for key, value in data.items():
            setattr(record, key, value)

        self.db.commit()
        self.db.refresh(record)

        return record

    def delete_record(self, record_id: int):
        record = self.get_record_by_id(record_id)

        if not record:
            return False

        self.db.delete(record)
        self.db.commit()

        return True


        # =====================================================
    # REASONING LOGS
    # =====================================================

    def save_reasoning_log(self, data: dict):
        log = ReasoningLog(**data)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_reasoning_by_record_id(self, record_id: int):
        return (
            self.db.query(ReasoningLog)
            .filter(ReasoningLog.record_id == record_id)
            .first()
        )

    def get_all_reasoning_logs(self):
        return (
            self.db.query(ReasoningLog)
            .order_by(ReasoningLog.created_at.desc())
            .all()
        )

    # =====================================================
    # GENERATED MESSAGES
    # =====================================================

    def save_generated_message(self, data: dict):
        message = GeneratedMessage(**data)
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message

    def get_all_generated_messages(self):
        return (
            self.db.query(GeneratedMessage)
            .order_by(GeneratedMessage.created_at.desc())
            .all()
        )

    def get_generated_message_by_record_id(
        self,
        record_id: int,
    ):
        return (
            self.db.query(GeneratedMessage)
            .filter(
                GeneratedMessage.record_id == record_id
            )
            .first()
        )

    # =====================================================
    # CRM PAYLOADS
    # =====================================================

    def save_crm_payload(self, data: dict):
        payload = CRMPayload(**data)
        self.db.add(payload)
        self.db.commit()
        self.db.refresh(payload)
        return payload

    def get_all_crm_payloads(self):
        return (
            self.db.query(CRMPayload)
            .order_by(CRMPayload.created_at.desc())
            .all()
        )

    def get_crm_payload_by_record_id(
        self,
        record_id: int,
    ):
        return (
            self.db.query(CRMPayload)
            .filter(
                CRMPayload.record_id == record_id
            )
            .first()
        )

        # =====================================================
    # PROCESSING LOGS
    # =====================================================

    def save_processing_log(self, data: dict):
        log = ProcessingLog(**data)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_all_processing_logs(self):
        return (
            self.db.query(ProcessingLog)
            .order_by(ProcessingLog.created_at.desc())
            .all()
        )

    def get_processing_logs_by_record_id(
        self,
        record_id: int,
    ):
        return (
            self.db.query(ProcessingLog)
            .filter(
                ProcessingLog.record_id == record_id
            )
            .order_by(
                ProcessingLog.created_at.desc()
            )
            .all()
        )

    # =====================================================
    # DATABASE
    # =====================================================

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()

    def close(self):
        self.db.close()