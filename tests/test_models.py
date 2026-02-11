import pytest
import time
from audit_sdk.models import AuditEvent, register_version, BaseContract, CONTRACTS
from audit_sdk.exceptions import AuditInputError

def test_event_defaults():
    event = AuditEvent(actor="u", action="a", resource="r")
    assert event.id is not None
    assert event.timestamp <= time.time()
    assert event.context == {}

def test_base_contract_defaults():
    class TestContract(BaseContract):
        def enforce_add(self, event, repo):
            pass
    
    tc = TestContract()
    assert tc.enforce_list(50) == 50

def test_register_version_metadata():
    @register_version("v_test", desc="Test description", specs={"feat": "x"})
    class TestContract(BaseContract):
        """Test Manual"""
        def enforce_add(self, event, repo):
            pass
    assert "v_test" in CONTRACTS
    meta = CONTRACTS["v_test"]._metadata
    assert meta["version"] == "v_test"
    assert meta["desc"] == "Test description"
    assert meta["specs"] == {"feat": "x"}
    assert "Test Manual" in meta["manual"]

def test_abstract_enforcement():
    # Attempting to instantiate a class without enforce_add should fail
    with pytest.raises(TypeError):
        class BadContract(BaseContract):
            pass
        BadContract()
