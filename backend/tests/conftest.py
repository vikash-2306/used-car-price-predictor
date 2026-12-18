"""Pytest configuration: FastAPI test client + temp DB."""

import sys
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from backend.db import init_db
from backend.main import app


@pytest.fixture(scope="session")
def client():
    """FastAPI test client with a temporary predictions.db."""
    # Use a temp DB for tests.
    tmp_db = Path(tempfile.mkdtemp()) / "test_predictions.db"
    # Temporarily override DB_PATH by monkeypatching.
    import backend.db as db_module
    original_db_path = db_module.DB_PATH
    db_module.DB_PATH = tmp_db
    init_db(tmp_db)

    with TestClient(app) as test_client:
        yield test_client

    db_module.DB_PATH = original_db_path
