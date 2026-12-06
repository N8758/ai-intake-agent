import shutil
from pathlib import Path

from scripts.migrate_sqlite_to_postgres import migrate


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sqlite_to_target_migration_is_idempotent(tmp_path):
    source = tmp_path / "source.db"
    target = tmp_path / "target.db"
    shutil.copyfile(PROJECT_ROOT / "database" / "app.db", source)

    first = migrate(
        f"sqlite:///{source.as_posix()}",
        f"sqlite:///{target.as_posix()}",
        allow_sqlite_target=True,
    )

    second = migrate(
        f"sqlite:///{source.as_posix()}",
        f"sqlite:///{target.as_posix()}",
        allow_sqlite_target=True,
    )

    assert first["tables"]["records"]["source"] == 230
    assert first["tables"]["records"]["inserted"] == 230
    assert second["tables"]["records"]["inserted"] == 0
    assert second["tables"]["records"]["skipped"] == 230
