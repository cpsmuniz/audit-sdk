import pytest
import os
from audit_sdk.models import AuditEvent
from audit_sdk.exceptions import AuditInputError, AuditVersionError

def test_repository_singleton(client):
    from audit_sdk.repository import AuditRepository
    repo1 = AuditRepository()
    repo2 = AuditRepository()
    assert repo1 is repo2

def test_repository_add_invalid_type(client):
    with pytest.raises(AuditInputError, match="Expected AuditEvent"):
        client._repo.add({"not": "event"})

def test_repository_add_validation_error(client):
    # Partial event bypassing constructor validation via model_construct
    event = AuditEvent.model_construct(actor="u")
    with pytest.raises(AuditInputError):
        client._repo.add(event)

def test_repository_add_unknown_version(client):
    event = AuditEvent(actor="u", action="a", resource="r")
    with pytest.raises(AuditInputError, match="Unknown version: v99"):
        client._repo.add(event, version="v99")

def test_repository_list_unknown_version(client):
    with pytest.raises(AuditVersionError, match="Unknown version: v99"):
        client._repo.list(version="v99")

def test_repository_session_cleanup(client):
    # Implicitly covered by normal usage, but ensure no crash
    event = AuditEvent(actor="u", action="a", resource="r")
    client._repo.add(event)
    results = client._repo.list()
    assert len(results) >= 1
