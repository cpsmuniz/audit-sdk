import pytest
from audit_sdk.exceptions import (
    AuditError,
    AuditInputError,
    AuditConfigurationError,
    AuditVersionError
)

def test_exception_hierarchy():
    """Verify the exception inheritance structure."""
    assert issubclass(AuditInputError, AuditError)
    assert issubclass(AuditConfigurationError, AuditError)
    assert issubclass(AuditVersionError, AuditError)
    assert issubclass(AuditError, Exception)

def test_raise_exceptions():
    """Ensure exceptions can be raised and caught."""
    with pytest.raises(AuditError):
        raise AuditError("base")
    with pytest.raises(AuditInputError):
        raise AuditInputError("input")
    with pytest.raises(AuditConfigurationError):
        raise AuditConfigurationError("config")
    with pytest.raises(AuditVersionError):
        raise AuditVersionError("version")
