from app.database.repository import Repository


class LoggingService:

    def __init__(self, db):
        self.repository = Repository(db)

    def info(self, record_id, message):

        self.repository.save_processing_log({
            "record_id": record_id,
            "step_name": "INFO",
            "status": "SUCCESS",
            "message": message,
        })

    def warning(self, record_id, message):

        self.repository.save_processing_log({
            "record_id": record_id,
            "step_name": "WARNING",
            "status": "WARNING",
            "message": message,
        })

    def error(self, record_id, message):

        self.repository.save_processing_log({
            "record_id": record_id,
            "step_name": "ERROR",
            "status": "FAILED",
            "message": message,
        })