from fastapi import FastAPI

from app.api.routes import router
from app.config import Config
from app.database.connection import create_database
from app.middleware.middleware import setup_middleware


Config.validate()

create_database()

app = FastAPI(
    title="AI Agent Pipeline",
    version="1.0.0",
    description="AI-powered Healthcare Lead & Patient Processing API",
)

# Register middleware and exception handlers
setup_middleware(app)

# Register API routes
app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "AI Agent Pipeline API",
        "status": "running",
        "version": "1.0.0",
    }