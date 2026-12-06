import threading
import uuid
from typing import Dict
from copy import deepcopy


class JobManager:
    """
    In-memory Job Manager.
    Stores upload job progress while the application is running.
    """

    _jobs: Dict[str, dict] = {}
    _lock = threading.Lock()
    _active_document_hashes = set()
    _hash_lock = threading.Lock()

    @classmethod
    def claim_document(cls, sha256: str) -> bool:
        with cls._hash_lock:
            if sha256 in cls._active_document_hashes:
                return False
            cls._active_document_hashes.add(sha256)
            return True

    @classmethod
    def release_document(cls, sha256: str) -> None:
        with cls._hash_lock:
            cls._active_document_hashes.discard(sha256)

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
    def add_success(cls, job_id: str, message: str = "Processing completed"):
        with cls._lock:
                job = cls._jobs.get(job_id)
                if not job:
                    return
                job["completed_records"] = job.get("completed_records", 0) + 1
                job["processed_records"] = (
                    job.get("processed_records", 0) + 1
                )
                job["status"] = "COMPLETED"
                job["progress"] = 100
                job["message"] = message

    @classmethod
    def add_failure(cls, job_id: str, message: str):
        with cls._lock:
                job = cls._jobs.get(job_id)
                if not job:
                    return
                job["failed_records"] = job.get("failed_records", 0) + 1
                job["processed_records"] = (
                    job.get("processed_records", 0) + 1
                )
                job["status"] = "COMPLETED"
                if job["total_records"] > 0:
                    job["progress"] = int(
                        job["processed_records"] / job["total_records"] * 100
                    )
                job["message"] = message

    @classmethod
    def fail_job(cls, job_id: str, error: str):
        with cls._lock:

            if job_id not in cls._jobs:
                return

            cls._jobs[job_id]["status"] = "FAILED"
            cls._jobs[job_id]["message"] = error

    @classmethod
    def update_job(cls, job_id: str, updates: Dict) -> None:
        with cls._lock:
            job = cls._jobs.get(job_id)
            if job is not None:
                job.update(updates)

    @classmethod
    def get_job(cls, job_id: str):
        with cls._lock:
            job = cls._jobs.get(job_id)
            return deepcopy(job) if job is not None else None

    @classmethod
    def delete_job(cls, job_id: str):

        with cls._lock:

            if job_id in cls._jobs:
                del cls._jobs[job_id]

    @classmethod
    def get_all_jobs(cls):
        with cls._lock:
            return deepcopy(cls._jobs)