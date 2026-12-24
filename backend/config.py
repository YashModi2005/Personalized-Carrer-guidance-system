"""Settings from environment variables or backend/.env.

The first start creates backend/.env with random secrets, so none are stored in the code.
"""
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

ENV_FILE = Path(__file__).with_name(".env")
load_dotenv(ENV_FILE)


def _secret(name: str) -> str:
    value = os.getenv(name)
    if not value:
        value = secrets.token_urlsafe(32)
        with ENV_FILE.open("a", encoding="utf-8") as f:
            f.write(f"\n{name}={value}\n")
        os.environ[name] = value
    return value


JWT_SECRET = _secret("JWT_SECRET")
ADMIN_SECRET_KEY = _secret("ADMIN_SECRET_KEY")
DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").lower()
SQLITE_PATH = os.getenv("SQLITE_PATH") or str(Path(__file__).with_name("career_guidance.sqlite3"))
ALLOWED_ORIGINS = [
    o.strip() for o in
    os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()
]
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))
