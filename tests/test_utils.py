import pytest
import os
from audit_sdk.utils import get_env, get_latest_version
from audit_sdk.exceptions import AuditConfigurationError

def test_get_env_basic():
    os.environ["TEST_KEY"] = "value"
    assert get_env("TEST_KEY") == "value"
    assert get_env("MISSING_KEY", default="default") == "default"

def test_get_env_required():
    with pytest.raises(AuditConfigurationError, match="REQUIRED_KEY Undefined"):
        get_env("REQUIRED_KEY", required=True)

def test_get_latest_version_with_data():
    # CONTRACTS is populated by models.py imports
    from audit_sdk.models import CONTRACTS
    assert get_latest_version() == max(CONTRACTS.keys())

def test_get_latest_version_empty(monkeypatch):
    monkeypatch.setattr("audit_sdk.models.CONTRACTS", {})
    assert get_latest_version() == "v1"
