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
