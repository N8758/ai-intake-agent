import threading
import uuid
from typing import Dict


class JobManager:
    """
    In-memory Job Manager.
    Stores upload job progress while the application is running.
    """

    _jobs: Dict[str, dict] = {}
    _lock = threading.Lock()

    @classmethod
    def create_job(cls, total_records: int = 0) -> str:
        job_id = str(uuid.uuid4())

        with cls._lock:
            cls._jobs[job_id] = {
                "job_id": job_id,
                "status": "PROCESSING",
                "total_records": total_records,
                "processed_records": 0,
                "progress": 0,
                "message": "Processing started"
            }

        return job_id

    @classmethod
    def update_progress(cls, job_id: str):
        with cls._lock:

            if job_id not in cls._jobs:
                return

            job = cls._jobs[job_id]

            job["processed_records"] += 1

            total = job["total_records"]

            processed = job["processed_records"]

            if total > 0:
                job["progress"] = int((processed / total) * 100)

            job["message"] = f"{processed}/{total} records processed"

            if processed >= total:
                job["status"] = "COMPLETED"
                job["progress"] = 100
                job["message"] = "Processing completed"

    @classmethod
    def fail_job(cls, job_id: str, error: str):
        with cls._lock:

            if job_id not in cls._jobs:
                return

            cls._jobs[job_id]["status"] = "FAILED"
            cls._jobs[job_id]["message"] = error

    @classmethod
    def get_job(cls, job_id: str):

        with cls._lock:
            return cls._jobs.get(job_id)

    @classmethod
    def delete_job(cls, job_id: str):

        with cls._lock:

            if job_id in cls._jobs:
                del cls._jobs[job_id]

    @classmethod
    def get_all_jobs(cls):
        with cls._lock:
            return cls._jobs