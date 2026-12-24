"""Settings from environment variables or backend/.env.

On a development computer the first start creates backend/.env with random secrets, so none are stored in the code.
With ENV=production nothing is made up: the app refuses to start until every required setting is there.
"""
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

ENV_FILE = Path(__file__).with_name(".env")
load_dotenv(ENV_FILE)

PRODUCTION = os.getenv("ENV", "development").strip().lower() == "production"


def _secret(name: str) -> str:
    value = os.getenv(name, "")
    if not value and not PRODUCTION:
        value = secrets.token_urlsafe(32)
        with ENV_FILE.open("a", encoding="utf-8") as f:
            f.write(f"\n{name}={value}\n")
        os.environ[name] = value
    return value


JWT_SECRET = _secret("JWT_SECRET")
ADMIN_SECRET_KEY = _secret("ADMIN_SECRET_KEY")

DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").lower()
DATA_DIR = os.getenv("DATA_DIR", "")
_data = Path(DATA_DIR) if DATA_DIR else Path(__file__).parent
SQLITE_PATH = os.getenv("SQLITE_PATH") or str(_data / "career_guidance.sqlite3")
# Daily backups. Empty means none, which is the default on a development computer.
BACKUP_DIR = os.getenv("BACKUP_DIR") or (str(_data / "backups") if PRODUCTION else "")
BACKUP_DAYS = int(os.getenv("BACKUP_DAYS", "14"))

ALLOWED_ORIGINS = [
    o.strip() for o in
    os.getenv("ALLOWED_ORIGINS", "" if PRODUCTION else "http://localhost:5180,http://127.0.0.1:5180").split(",") if o.strip()
]
HOST = os.getenv("HOST", "0.0.0.0" if PRODUCTION else "127.0.0.1")
PORT = int(os.getenv("PORT", "8000" if PRODUCTION else "8010"))
# In production the backend also serves the built website, so there is one address for everything.
WEBSITE_DIR = Path(os.getenv("WEBSITE_DIR") or Path(__file__).parents[1] / "frontend" / "dist")

# Shown in the privacy notice
ORG_NAME = os.getenv("ORG_NAME", "").strip()
PRIVACY_CONTACT = os.getenv("PRIVACY_CONTACT", "").strip()


def production_problems() -> list:
    return [text for wrong, text in (
        (len(JWT_SECRET) < 32, "JWT_SECRET must have at least 32 characters"),
        (len(ADMIN_SECRET_KEY) < 16, "ADMIN_SECRET_KEY must have at least 16 characters"),
        (JWT_SECRET and JWT_SECRET == ADMIN_SECRET_KEY, "JWT_SECRET and ADMIN_SECRET_KEY must be different"),
        (DB_ENGINE == "sqlite" and not DATA_DIR, "DATA_DIR must name a folder on a disk that survives restarts"),
        (not ORG_NAME, "ORG_NAME must name the school or college that runs the app"),
        (not PRIVACY_CONTACT, "PRIVACY_CONTACT must say how to reach the person responsible for student data"),
        (BACKUP_DAYS < 1, "BACKUP_DAYS must be at least 1"),
        (not (WEBSITE_DIR / "index.html").is_file(), f"No built website in {WEBSITE_DIR}. Run `npm run build` in frontend"),
    ) if wrong]


if PRODUCTION and (_problems := production_problems()):
    raise SystemExit("Cannot start with ENV=production:\n" + "\n".join(f"  - {p}" for p in _problems) + "\nSee DEPLOY.md.")
