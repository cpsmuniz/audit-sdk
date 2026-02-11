import pytest
import os
import shutil
from audit_sdk.client import AuditClient
from audit_sdk.repository import AuditRepository

@pytest.fixture(autouse=True)
def setup_env(tmp_path):
    """Isolate environment and database per test."""
    db_file = tmp_path / "test_audit.db"
    os.environ["AUDIT_DB_PATH"] = str(db_file)
    os.environ["AUDIT_LIMIT"] = "100"
    os.environ["AUDIT_TIME_WINDOW"] = "60"
    
    # Reset Singleton for isolation
    AuditRepository._instance = None
    
    yield
    
    # Clean up is handled by tmp_path fixture automatically
    if os.environ.get("AUDIT_DB_PATH") == str(db_file):
        del os.environ["AUDIT_DB_PATH"]

@pytest.fixture
def client():
    """Return a fresh AuditClient."""
    return AuditClient()
