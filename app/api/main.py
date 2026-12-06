from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://127.0.0.1",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_origin_regex=r"https://.*",
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

# Register middleware and exception handlers
setup_middleware(app)

# Register API routes
app.include_router(router)

frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
if (frontend_dir / "index.html").exists():
    app.mount("/ui", StaticFiles(directory=str(frontend_dir), html=True), name="ui")


@app.get("/")
def root():
    return {
        "message": "AI Agent Pipeline API",
        "status": "running",
        "version": "1.0.0",
    }