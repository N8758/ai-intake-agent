from fastapi import APIRouter

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("/")
def health():

    return {
        "status": "healthy",
        "service": "AI Agent Pipeline",
        "version": "1.0.0",
    }


@router.get("/ready")
def readiness():

    return {
        "status": "ready",
    }


@router.get("/live")
def liveness():

    return {
        "status": "alive",
    }