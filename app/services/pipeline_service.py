from app.services.ingestion_service import IngestionService
from app.services.enrichment_service import EnrichmentService
from app.services.classification_service import ClassificationService
from app.services.messaging_service import MessagingService
from app.services.crm_service import CRMService
from app.services.logging_service import LoggingService
from app.agents.validation_agent import ValidationAgent

from app.database.repository import Repository


class PipelineService:

    def __init__(self, db):

        self.db = db

        self.repository = Repository(db)

        self.ingestion = IngestionService()

        self.enrichment = EnrichmentService()

        self.classification = ClassificationService()

        self.messaging = MessagingService()

        self.validation = ValidationAgent()

        self.crm = CRMService(db)

        self.logger = LoggingService(db)

    def process_record(self, record):
        try:
            record = self.enrichment.enrich(record)
            record = self.classification.process(record)
            classification = getattr(record, "classification", None)
            if not classification or str(classification).upper() == "UNKNOWN":
                raise ValueError(
                    "Unknown classification has no valid business reason "
                    "for CRM or generated-message output."
                )
            record = self.messaging.generate(record)
            record = self.validation.run(record)
            db_record = self.repository.create_record(record)
            self.db.commit()

            self.repository.save_reasoning_log({
    "record_id": db_record.id,
    "llm_provider": "Gemini/Groq",
    "model_name": "Current Model",
    "reasoning": getattr(record, "ai_reasoning", ""),
    "decision": getattr(record, "ai_decision", ""),
    "confidence": getattr(record, "confidence", 0.0),
})

            self.repository.save_generated_message({
    "record_id": db_record.id,
    "channel": "EMAIL",
    "subject": f"{db_record.classification} Follow-up",
    "message": getattr(record, "generated_message", ""),
    "status": "GENERATED",
})


            self.crm.save_payload(db_record)
            self.logger.info(
                db_record.id,
                "Pipeline completed successfully.",
            )
            return db_record
        except Exception as exc:
            self.db.rollback()
            self.logger.error(
                getattr(record, "id", None),
                str(exc),
            )

            raise