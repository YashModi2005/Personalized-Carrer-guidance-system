"""Default storage: one SQLite file, no server or password needed."""
import sqlite3
from contextlib import contextmanager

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


@contextmanager
def connect():
    conn = sqlite3.connect(config.SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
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
    with connect() as conn:
        conn.executescript(SCHEMA)
        # Databases made before the interest quiz do not have this column yet
        if "profile_json" not in {row["name"] for row in conn.execute("PRAGMA table_info(recommendations)")}:
            conn.execute("ALTER TABLE recommendations ADD COLUMN profile_json TEXT")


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


def set_password(username, hashed_password):
    with connect() as conn:
        conn.execute("UPDATE users SET hashed_password = ? WHERE username = ?", (hashed_password, username))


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
