import os
from .exceptions import AuditConfigurationError

def get_env(key, default=None, required=False):
    val = os.environ.get(key, default)
    if required and not val:
        raise AuditConfigurationError(f"{key} Undefined")
    return val

def get_latest_version():
    from .models import CONTRACTS
    return max(CONTRACTS.keys(), default="v1")
