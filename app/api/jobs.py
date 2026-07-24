from fastapi import APIRouter, HTTPException

from app.services.job_manager import JobManager

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)


@router.get("/{job_id}")
def get_job_status(job_id: str):
    """
    Returns the current status of a background upload job.
    """

    job = JobManager.get_job(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found.",
        )

    return {
        "success": True,
        "data": job,
    }


@router.get("/")
def get_all_jobs():
    """
    Returns all background jobs.
    """

    return {
        "success": True,
        "data": JobManager.get_all_jobs(),
    }


@router.delete("/{job_id}")
def delete_job(job_id: str):
    """
    Deletes a completed or failed job.
    """

    job = JobManager.get_job(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found.",
        )

    JobManager.delete_job(job_id)

    return {
        "success": True,
        "message": "Job deleted successfully.",
    }