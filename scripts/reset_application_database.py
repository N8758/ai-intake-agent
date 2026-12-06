"""
Authorized application-only database reset.

Exports Supabase/application table rows before deletion. It preserves tables,
indexes, constraints, relationships, migrations, credentials, and unrelated rows.
"""

import argparse
import json
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.database.connection import Base, engine
import app.database.models  # noqa: F401


APPLICATION_TABLES = tuple(sorted(Base.metadata.tables.keys()))


def json_default(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return str(value)


def export_supabase_tables(output_path: Path) -> dict:
    backup = {}
    inspector = inspect(engine)
    with Session(engine) as session:
        for table_name in APPLICATION_TABLES:
            if not inspector.has_table(table_name):
                backup[table_name] = []
                continue
            table = Base.metadata.tables[table_name]
            rows = session.execute(table.select()).mappings().all()
            backup[table_name] = [
                dict(row)
                for row in rows
            ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(
            backup,
            indent=2,
            ensure_ascii=False,
            default=json_default,
        ),
        encoding="utf-8",
    )
    return backup


def reset_application_rows() -> dict:
    counts_before = {}
    counts_after = {}
    inspector = inspect(engine)

    with engine.begin() as connection:
        for table_name in APPLICATION_TABLES:
            if inspector.has_table(table_name):
                counts_before[table_name] = connection.execute(
                    text(
                        'SELECT COUNT(*) FROM "%s"' % table_name
                    )
                ).scalar_one()

        for table_name in reversed(APPLICATION_TABLES):
            if inspector.has_table(table_name):
                connection.execute(
                    text('DELETE FROM "%s"' % table_name)
                )

        for table_name in APPLICATION_TABLES:
            if inspector.has_table(table_name):
                counts_after[table_name] = connection.execute(
                    text(
                        'SELECT COUNT(*) FROM "%s"' % table_name
                    )
                ).scalar_one()

    return {
        "before": counts_before,
        "after": counts_after,
    }


def reset_local_sqlite_backup(output_path: Path) -> None:
    source = PROJECT_ROOT / "database" / "app.db"
    if source.exists():
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, output_path)


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")
    parser = argparse.ArgumentParser(
        description="Back up and clear application tables only."
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Perform the reset. Without this flag, only counts are inspected.",
    )
    parser.add_argument(
        "--backup-dir",
        default=r"C:\Users\HP\.copilot\session-state\720b122e-82d1-4d64-9c72-36909c45a301\files",
    )
    args = parser.parse_args()

    backend = engine.url.get_backend_name()
    if not backend:
        raise RuntimeError("Database backend could not be determined")

    inspector = inspect(engine)
    counts = {}
    for table_name in APPLICATION_TABLES:
        if inspector.has_table(table_name):
            with engine.connect() as connection:
                counts[table_name] = connection.execute(
                    text(
                        'SELECT COUNT(*) FROM "%s"' % table_name
                    )
                ).scalar_one()

    print("Active database:", backend)
    print("Application table counts:")
    for table_name, count in counts.items():
        print(f"  {table_name}: {count}")

    if not args.execute:
        print("Dry run only. Re-run with --execute to clear application rows.")
        return 0

    backup_dir = Path(args.backup_dir)
    supabase_backup = backup_dir / "medintel_supabase_backup.json"
    sqlite_backup = backup_dir / "medintel_local_sqlite_backup.db"
    export_supabase_tables(supabase_backup)
    reset_local_sqlite_backup(sqlite_backup)
    result = reset_application_rows()

    print("Reset complete.")
    print("Supabase backup:", supabase_backup)
    print("Local SQLite backup:", sqlite_backup)
    for table_name in APPLICATION_TABLES:
        print(
            f"  {table_name}: "
            f"{result['before'].get(table_name, 0)} -> "
            f"{result['after'].get(table_name, 0)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
