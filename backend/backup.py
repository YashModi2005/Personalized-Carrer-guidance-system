"""Copies of the SQLite database: one a day while the server runs, kept for BACKUP_DAYS days."""
import logging
import secrets
import sqlite3
import threading
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import config

logger = logging.getLogger("career-pilot-api")
DAY = 24 * 60 * 60


def folder() -> Path:
    if config.DB_ENGINE != "sqlite":
        raise RuntimeError("These backups are for SQLite only. Use mysqldump for MySQL.")
    path = Path(config.BACKUP_DIR or Path(config.SQLITE_PATH).with_name("backups"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def backups() -> list:
    """Oldest first."""
    return sorted(folder().glob("career-*.sqlite3"))


def check(path: Path):
    """Raises an error if the file is not a healthy database of this app."""
    with closing(sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)) as conn:
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError(f"{path} is damaged")
        conn.execute("SELECT COUNT(*) FROM users").fetchone()


def make_backup() -> Path:
    target = folder() / f"career-{datetime.now(timezone.utc):%Y%m%d-%H%M%S-%f}.sqlite3"
    partial = target.with_suffix(".partial")
    try:
        with closing(sqlite3.connect(config.SQLITE_PATH)) as source, closing(sqlite3.connect(partial)) as copy:
            source.backup(copy)
        check(partial)
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)
    for old in backups()[:-1]:
        if time.time() - old.stat().st_mtime > config.BACKUP_DAYS * DAY:
            old.unlink()
    return target


def last_backup():
    """Time of the newest backup, or None."""
    if config.DB_ENGINE != "sqlite" or not config.BACKUP_DIR or not (found := backups()):
        return None
    return datetime.fromtimestamp(found[-1].stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def restore(path: Path) -> Path:
    """Puts a backup back. Stop the server first. Returns a safety copy of the data that was replaced."""
    import database_sqlite
    check(path)
    with closing(sqlite3.connect(":memory:")) as wanted:  # read first: making the safety copy may remove old files
        with closing(sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)) as source:
            source.backup(wanted)
        safety = make_backup()
        with closing(sqlite3.connect(config.SQLITE_PATH)) as live:
            wanted.backup(live)
    database_sqlite.init_db()
    database_sqlite.after_restore(secrets.randbelow(2**31))
    return safety


def _run_daily():
    while True:
        try:
            found = backups()
            if not found or time.time() - found[-1].stat().st_mtime >= DAY:
                logger.info("Backup saved: %s", make_backup().name)
        except Exception:
            logger.exception("The daily backup failed")
        time.sleep(60 * 60)


def start_daily():
    if config.BACKUP_DIR and config.DB_ENGINE == "sqlite":
        threading.Thread(target=_run_daily, name="daily-backup", daemon=True).start()
