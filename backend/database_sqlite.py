"""Default storage: one SQLite file, no server or password needed."""
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL COLLATE NOCASE,
    hashed_password TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('student', 'counselor')),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);
CREATE TABLE IF NOT EXISTS recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    name TEXT NOT NULL,
    academic_percentage REAL,
    interests TEXT,
    tech_skills TEXT,
    soft_skills TEXT,
    extracurriculars TEXT,
    predicted_career TEXT,
    match_score REAL,
    match_level TEXT,
    full_json TEXT,
    profile_json TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);
CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id);
CREATE TABLE IF NOT EXISTS chats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    session_id TEXT,
    message TEXT NOT NULL,
    response TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);
CREATE INDEX IF NOT EXISTS idx_chats_user ON chats(user_id);
"""


# Added after the first release, so older databases get them at the next start
NEW_USER_COLUMNS = {
    "token_version": "INTEGER NOT NULL DEFAULT 0",
    "must_change_password": "INTEGER NOT NULL DEFAULT 0",
    "age_group": "TEXT",
    "notice_version": "TEXT",
    "notice_at": "TEXT",
    "parent_consent_at": "TEXT",
    "parent_consent_by": "TEXT",
}


@contextmanager
def connect():
    conn = sqlite3.connect(config.SQLITE_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA secure_delete = ON")  # overwrite deleted data in the file
    try:
        with conn:  # commits, or rolls back if something fails
            yield conn
    finally:
        conn.close()


def _all(query, params=()):
    with connect() as conn:
        return [dict(row) for row in conn.execute(query, params)]


def _one(query, params=()):
    rows = _all(query, params)
    return rows[0] if rows else None


def init_db():
    Path(config.SQLITE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        conn.executescript(SCHEMA)
        # Databases made before the interest quiz do not have this column yet
        if "profile_json" not in {row["name"] for row in conn.execute("PRAGMA table_info(recommendations)")}:
            conn.execute("ALTER TABLE recommendations ADD COLUMN profile_json TEXT")
        existing = {row["name"] for row in conn.execute("PRAGMA table_info(users)")}
        for column, kind in NEW_USER_COLUMNS.items():
            if column not in existing:
                conn.execute(f"ALTER TABLE users ADD COLUMN {column} {kind}")


def create_user(username, hashed_password, role):
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO users (username, hashed_password, role) VALUES (?, ?, ?)",
                (username, hashed_password, role),
            )
        return True
    except sqlite3.IntegrityError:
        return False  # username already taken


def set_password(username, hashed_password, must_change=False):
    """Also ends every login made with the old password."""
    with connect() as conn:
        conn.execute("UPDATE users SET hashed_password = ?, must_change_password = ?, token_version = ? WHERE username = ?",
                     (hashed_password, int(must_change), secrets.randbelow(2**31), username))


def get_user(user_id):
    return _one("SELECT * FROM users WHERE id = ?", (user_id,))


def get_students():
    return _all(
        """SELECT u.*, (SELECT COUNT(*) FROM recommendations r WHERE r.user_id = u.id) AS assessments,
                  (SELECT r.name FROM recommendations r WHERE r.user_id = u.id ORDER BY r.id DESC LIMIT 1) AS name
           FROM users u WHERE u.role = 'student' ORDER BY u.id DESC"""
    )


def accept_notice(user_id, version, age_group):
    """A parent's consent was for the text they saw, so a new version needs a new one."""
    with connect() as conn:
        conn.execute(
            """UPDATE users SET notice_version = ?, notice_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now'), age_group = ?,
               parent_consent_at = NULL, parent_consent_by = NULL WHERE id = ?""", (version, age_group, user_id))


def set_parent_consent(user_id, recorded_by):
    """recorded_by is the admin's username, or None to take the consent back."""
    with connect() as conn:
        conn.execute(
            """UPDATE users SET parent_consent_by = ?,
               parent_consent_at = CASE WHEN ? IS NULL THEN NULL ELSE strftime('%Y-%m-%dT%H:%M:%SZ', 'now') END WHERE id = ?""",
            (recorded_by, recorded_by, user_id))


def _deleted_list():
    return Path(config.SQLITE_PATH).with_name("deleted-accounts.txt")


def _erase(conn, user_id):
    for table, column in (("chats", "user_id"), ("recommendations", "user_id"), ("users", "id")):
        conn.execute(f"DELETE FROM {table} WHERE {column} = ?", (user_id,))


def delete_user(user_id):
    """Removes the account and everything in it. The number is noted, so that restoring a backup does not bring it back."""
    with _deleted_list().open("a", encoding="utf-8") as f:
        f.write(f"{user_id}\n")
    with connect() as conn:
        _erase(conn, user_id)


def after_restore(token_version):
    """Deletes accounts again that were deleted after the backup, and ends all logins."""
    deleted = [int(line) for line in _deleted_list().read_text(encoding="utf-8").split()] if _deleted_list().exists() else []
    with connect() as conn:
        for user_id in deleted:
            _erase(conn, user_id)
        conn.execute("UPDATE users SET token_version = ?", (token_version,))
        if deleted:  # never give a deleted account's number to someone new
            last = conn.execute("SELECT seq FROM sqlite_sequence WHERE name = 'users'").fetchone()
            conn.execute("DELETE FROM sqlite_sequence WHERE name = 'users'")
            conn.execute("INSERT INTO sqlite_sequence (name, seq) VALUES ('users', ?)", (max(deleted + ([last["seq"]] if last else [])),))


def get_user_by_username(username):
    return _one("SELECT * FROM users WHERE username = ?", (username,))


def save_recommendation(user_id, name, marks, career, score, level, full_json, profile_json):
    """Returns the id of the new row."""
    with connect() as conn:
        return conn.execute(
            """INSERT INTO recommendations
               (user_id, name, academic_percentage, predicted_career, match_score, match_level, full_json, profile_json)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, name, marks, career, score, level, full_json, profile_json),
        ).lastrowid


def update_recommendation(row_id, user_id, career, score, level, full_json, profile_json):
    """Replaces one of the student's own results. False if it does not exist."""
    with connect() as conn:
        return conn.execute(
            """UPDATE recommendations SET predicted_career = ?, match_score = ?, match_level = ?, full_json = ?, profile_json = ?
               WHERE id = ? AND user_id = ?""",
            (career, score, level, full_json, profile_json, row_id, user_id),
        ).rowcount > 0


def get_user_recommendations(user_id):
    return _all("SELECT * FROM recommendations WHERE user_id = ? ORDER BY id DESC", (user_id,))


def get_latest_recommendation(user_id):
    return _one("SELECT * FROM recommendations WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,))


def get_all_recommendations():
    return _all(
        """SELECT r.*, (SELECT COUNT(*) FROM recommendations c
                        WHERE c.user_id = r.user_id AND c.name = r.name) AS assessment_count
           FROM recommendations r ORDER BY r.id DESC"""
    )


def save_chat(user_id, message, response, session_id=None):
    with connect() as conn:
        conn.execute(
            "INSERT INTO chats (user_id, session_id, message, response) VALUES (?, ?, ?, ?)",
            (user_id, session_id, message, response),
        )


def get_user_chats(user_id, limit=5, session_id=None):
    """The most recent chats, oldest first."""
    rows = _all(
        """SELECT * FROM chats WHERE user_id = ? AND (? IS NULL OR session_id = ?)
           ORDER BY id DESC LIMIT ?""",
        (user_id, session_id, session_id, limit),
    )
    return rows[::-1]


def get_stats():
    totals = _one("SELECT COUNT(*) AS sessions, COUNT(DISTINCT user_id) AS users FROM recommendations")
    levels = _all("SELECT match_level, COUNT(*) AS count FROM recommendations GROUP BY match_level")
    return {
        "total_sessions": totals["sessions"],
        "total_users": totals["users"],
        "match_levels": {row["match_level"]: row["count"] for row in levels},
        "top_career_trends": _all(
            """SELECT predicted_career AS career, COUNT(*) AS count FROM recommendations
               GROUP BY predicted_career ORDER BY count DESC, career"""
        ),
    }
