import pytest
import os
from audit_sdk.client import AuditClient, AuditVersionProxy
from audit_sdk.models import AuditEvent, register_version, BaseContract
from audit_sdk.exceptions import AuditInputError

def test_client_initialization(client):
    assert hasattr(client, "v1")
    assert hasattr(client, "v2")
    assert isinstance(client.v1, AuditVersionProxy)

def test_client_registry(client):
    assert "v1" in client.registry
    assert "v2" in client.registry

def test_version_proxy_info(client):
    info = client.v1.info()
    assert info["version"] == "v1"
    
    manual = client.v1.manual()
    assert "Simple Quota Enforcement" in manual
    
    specs = client.v2.specs()
    assert "Burst Control" in specs["features"]

def test_client_emit_dynamic_default(client):
    # Should use v2 (the latest)
    event = AuditEvent(actor="u_latest", action="a", resource="r")
    client.emit(event)
    # verify it used v2 logic (rate limiting)
    assert hasattr(client._repo, "rate_limits")
    assert "u_latest" in client._repo.rate_limits

def test_client_query_dynamic_default(client):
    event = AuditEvent(actor="u_q", action="a", resource="r")
    client.emit(event)
    results = client.query(actor="u_q")
    assert len(results) == 1

def test_client_invalid_version_access(client):
    with pytest.raises(AttributeError):
        client.v99

def test_version_enforcement_v1(client):
    os.environ["AUDIT_LIMIT"] = "1"
    event = AuditEvent(actor="u1", action="a", resource="r")
    client.v1.emit(event)
    with pytest.raises(AuditInputError, match="Quota exceeded"):
        client.v1.emit(event)

def test_version_enforcement_v2(client, monkeypatch):
    os.environ["AUDIT_LIMIT"] = "1"
    os.environ["AUDIT_TIME_WINDOW"] = "60"
    event = AuditEvent(actor="u2", action="a", resource="r")
    client.v2.emit(event)
    with pytest.raises(AuditInputError, match="Rate limit exceeded"):
        client.v2.emit(event)

def test_custom_v3_registration(client):
    @register_version("v3", desc="Custom V3")
    class V3Contract(BaseContract):
        def enforce_add(self, event, repo):
            if event.actor == "limit":
                raise AuditInputError("V3 Limit")
    
    client.v3.emit(AuditEvent(actor="ok", action="a", resource="r"))
    with pytest.raises(AuditInputError, match="V3 Limit"):
        client.v3.emit(AuditEvent(actor="limit", action="a", resource="r"))
