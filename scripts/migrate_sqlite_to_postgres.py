"""
Standalone, idempotent SQLite-to-PostgreSQL migration.

The source SQLite database is never modified. Existing PostgreSQL rows are
preserved and are not overwritten.
"""

import argparse
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv
from sqlalchemy import (
    Boolean,
    DateTime,
    Integer,
    create_engine,
    func,
    inspect,
    select,
    text,
)
from sqlalchemy.orm import Session


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.database.connection import Base
import app.database.models  # noqa: F401 - imports every existing ORM table


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("sqlite_to_postgres")


def safe_database_name(database_url: str) -> str:
    parsed = urlsplit(database_url)
    host = parsed.hostname or "local"
    database = parsed.path.lstrip("/") or "unknown"
    return f"{parsed.scheme}://{host}/{database}"


def parse_datetime(value):
    if value is None or isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return value
    return value


def normalize_row(table, row: dict) -> dict:
    normalized = {}
    for column in table.columns:
        if column.name not in row:
            continue
        value = row[column.name]
        if isinstance(column.type, DateTime):
            value = parse_datetime(value)
        elif isinstance(column.type, Boolean) and not isinstance(value, bool):
            value = bool(value) if value is not None else None
        elif isinstance(column.type, Integer) and value is not None:
            try:
                value = int(value)
            except (TypeError, ValueError):
                pass
        normalized[column.name] = value
    return normalized


def table_exists(engine, table_name: str) -> bool:
    return inspect(engine).has_table(table_name)


def migrate(
    source_url: str,
    target_url: str,
    allow_sqlite_target: bool = False,
) -> dict:
    if target_url.startswith("sqlite") and not allow_sqlite_target:
        raise ValueError(
            "Target database must be PostgreSQL. "
            "Set DATABASE_URL to a Supabase PostgreSQL URL."
        )

    source_engine = create_engine(
        source_url,
        connect_args={"check_same_thread": False},
    )
    target_engine = create_engine(
        target_url,
        pool_pre_ping=True,
        pool_recycle=180,
    )

    # This creates missing tables only. It never drops or overwrites anything.
    Base.metadata.create_all(bind=target_engine)

    report = {
        "source_database": safe_database_name(source_url),
        "target_database": safe_database_name(target_url),
        "tables": {},
        "total_source": 0,
        "total_inserted": 0,
        "total_skipped": 0,
    }

    try:
        with Session(source_engine) as source_session, Session(target_engine) as target_session:
            for table in Base.metadata.sorted_tables:
                table_name = table.name
                if not table_exists(source_engine, table_name):
                    logger.info("Source table absent; skipped: %s", table_name)
                    report["tables"][table_name] = {
                        "source": 0,
                        "inserted": 0,
                        "skipped": 0,
                        "target_before": 0,
                        "target_after": 0,
                    }
                    continue

                target_before = target_session.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                source_rows = source_session.execute(
                    table.select().order_by(*table.primary_key.columns)
                ).mappings().all()

                inserted = 0
                skipped = 0
                for source_row in source_rows:
                    row = normalize_row(table, dict(source_row))
                    primary_key = tuple(
                        row[column.name]
                        for column in table.primary_key.columns
                    )
                    if any(value is None for value in primary_key):
                        skipped += 1
                        continue

                    if len(table.primary_key.columns) == 1:
                        pk_column = table.primary_key.columns[0]
                        exists = target_session.execute(
                            select(pk_column).where(
                                pk_column == primary_key[0]
                            )
                        ).first()
                    else:
                        conditions = [
                            column == row[column.name]
                            for column in table.primary_key.columns
                        ]
                        exists = target_session.execute(
                            select(*table.primary_key.columns).where(*conditions)
                        ).first()

                    if exists:
                        skipped += 1
                        continue

                    if table_name == "document_intakes" and "sha256" in row:
                        sha_exists = target_session.execute(
                            select(table.c.id).where(
                                table.c.sha256 == row["sha256"]
                            )
                        ).first()
                        if sha_exists:
                            skipped += 1
                            continue

                    target_session.execute(table.insert().values(**row))
                    inserted += 1

                target_session.flush()

                target_after = target_session.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()
                target_session.commit()

                report["tables"][table_name] = {
                    "source": len(source_rows),
                    "inserted": inserted,
                    "skipped": skipped,
                    "target_before": target_before,
                    "target_after": target_after,
                }
                report["total_source"] += len(source_rows)
                report["total_inserted"] += inserted
                report["total_skipped"] += skipped
                logger.info(
                    "Table %s: source=%d inserted=%d skipped=%d target=%d",
                    table_name,
                    len(source_rows),
                    inserted,
                    skipped,
                    target_after,
                )

            if target_engine.dialect.name == "postgresql":
                reset_postgresql_sequences(target_session)

        verify_migration(source_engine, target_engine, report)
    except Exception:
        logger.exception("Migration failed")
        raise
    finally:
        source_engine.dispose()
        target_engine.dispose()

    return report


def reset_postgresql_sequences(session: Session) -> None:
    for table in Base.metadata.sorted_tables:
        if not table.primary_key or len(table.primary_key.columns) != 1:
            continue
        pk = table.primary_key.columns[0]
        if not isinstance(pk.type, Integer):
            continue
        session.execute(
            text(
                "SELECT setval("
                "pg_get_serial_sequence(:table_name, :column_name), "
                "COALESCE((SELECT MAX(\"%s\") FROM \"%s\"), 1), "
                "(SELECT MAX(\"%s\") IS NOT NULL FROM \"%s\")"
                ")" % (
                    pk.name,
                    table.name,
                    pk.name,
                    table.name,
                )
            ),
            {
                "table_name": table.name,
                "column_name": pk.name,
            },
        )
    session.commit()


def verify_migration(source_engine, target_engine, report: dict) -> None:
    logger.info("Starting final verification")
    verification_errors = []
    with Session(source_engine) as source_session, Session(target_engine) as target_session:
        for table in Base.metadata.sorted_tables:
            if not table_exists(source_engine, table.name):
                continue
            source_count = source_session.execute(
                select(func.count()).select_from(table)
            ).scalar_one()
            target_count = target_session.execute(
                select(func.count()).select_from(table)
            ).scalar_one()
            if target_count < source_count:
                verification_errors.append(
                    f"{table.name}: target={target_count}, source={source_count}"
                )
            logger.info(
                "Verified %s: source=%d target=%d",
                table.name,
                source_count,
                target_count,
            )
    if verification_errors:
        raise RuntimeError(
            "Verification failed: " + "; ".join(verification_errors)
        )
    logger.info(
        "Migration verification passed. source=%d inserted=%d skipped=%d",
        report["total_source"],
        report["total_inserted"],
        report["total_skipped"],
    )


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")

    parser = argparse.ArgumentParser(
        description="Migrate existing SQLite records into Supabase PostgreSQL."
    )
    parser.add_argument(
        "--sqlite-url",
        default=os.getenv("SQLITE_DATABASE_URL", "sqlite:///database/app.db"),
        help="Source SQLite SQLAlchemy URL.",
    )
    parser.add_argument(
        "--postgres-url",
        default=os.getenv("DATABASE_URL"),
        help="Target PostgreSQL URL; defaults to DATABASE_URL.",
    )
    args = parser.parse_args()

    if args.sqlite_url.startswith("sqlite:///"):
        relative_path = args.sqlite_url[len("sqlite:///"):]
        source_path = Path(relative_path)
        if not source_path.is_absolute():
            source_path = PROJECT_ROOT / source_path
        args.sqlite_url = f"sqlite:///{source_path.as_posix()}"

    if not args.postgres_url:
        logger.error("DATABASE_URL is not configured")
        return 2
    if args.postgres_url.lower().startswith("sqlite"):
        logger.error(
            "DATABASE_URL is SQLite. Configure the Supabase PostgreSQL URL."
        )
        return 2
    if "postgresql" not in args.postgres_url.lower():
        logger.error("Target DATABASE_URL is not PostgreSQL")
        return 2

    try:
        report = migrate(args.sqlite_url, args.postgres_url)
    except Exception as exc:
        message = str(exc)
        if "password" in message.lower():
            message = "Database connection or migration failed"
        logger.error("%s", message)
        return 1

    print(
        "Migration complete: "
        f"source={report['total_source']}, "
        f"inserted={report['total_inserted']}, "
        f"skipped={report['total_skipped']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
