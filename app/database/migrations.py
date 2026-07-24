from app.database.connection import Base
from app.database.connection import engine

import app.database.models


def migrate():
    Base.metadata.create_all(bind=engine)
    print("Database migration completed successfully.")


def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Database reset completed successfully.")


if __name__ == "__main__":
    migrate()