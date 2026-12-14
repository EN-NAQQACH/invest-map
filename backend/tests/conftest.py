"""Keep all destructive demo fixtures away from the developer's database and files."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

_sandbox = TemporaryDirectory(prefix="investmap-tests-", ignore_cleanup_errors=True)
_root = Path(_sandbox.name)
os.environ.update(
    INVESTMAP_TESTING="1",
    INVESTMAP_SUPABASE="false",
    DEMO_MODE="true",
    GROQ_API_KEY="",
    DATABASE_URL=f"sqlite:///{(_root / 'tests.db').as_posix()}",
    INVESTMAP_STORAGE_PATH=str(_root / "storage"),
    INVESTMAP_DATA_PATH=str(_root / "data"),
)
