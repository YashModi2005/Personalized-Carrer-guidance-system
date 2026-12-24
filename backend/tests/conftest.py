import os
import sys
import tempfile
from pathlib import Path

# Tests use their own secrets and a temporary database, never the real ones.
os.environ.update(
    JWT_SECRET="test-only-secret-that-is-long-enough", ADMIN_SECRET_KEY="test-admin-key", DB_ENGINE="sqlite",
    SQLITE_PATH=str(Path(tempfile.mkdtemp()) / "test.sqlite3"),
)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402

import auth  # noqa: E402
import limiter  # noqa: E402

# Real password hashing is slow on purpose. test_accounts.py checks the real setting.
REAL_ROUNDS = auth.pwd_context.handler("pbkdf2_sha256").default_rounds
auth.pwd_context.update(pbkdf2_sha256__default_rounds=1000)


@pytest.fixture(autouse=True)
def no_old_attempts():
    limiter._failures.clear()
