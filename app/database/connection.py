from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

from app.settings import settings


connect_args = {}
if settings.DATABASE_URL.lower().startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine_options = {
    "connect_args": connect_args,
    "echo": False,
}
if not settings.DATABASE_URL.lower().startswith("sqlite"):
    engine_options.update(
        pool_pre_ping=True,
        pool_recycle=180,
        pool_size=5,
        max_overflow=10,
    )

engine = create_engine(
    settings.DATABASE_URL,
    **engine_options,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_database():
    Base.metadata.create_all(bind=engine)