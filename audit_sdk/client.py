from typing import List, Optional
from .repository import AuditRepository
from .models import AuditEvent
from .exceptions import AuditVersionError

class AuditVersionProxy:
    def __init__(self, repo, version):
        self._repo, self._version = repo, version
    
    def info(self):
        from .models import CONTRACTS
        return CONTRACTS[self._version]._metadata

    def emit(self, event: AuditEvent):
        self._repo.add(event, version=self._version)
    
    def query(self, actor=None, action=None, limit=100) -> List[AuditEvent]:
        return self._repo.list(actor=actor, action=action, limit=limit, version=self._version)
    def manual(self) -> str:
        from .models import CONTRACTS
        return CONTRACTS[self._version]._metadata["manual"]
    def specs(self) -> dict:
        from .models import CONTRACTS
        return CONTRACTS[self._version]._metadata["specs"]

class AuditClient:
    def __init__(self):
        self._repo = AuditRepository()
    
    @property
    def registry(self):
        from .models import CONTRACTS
        return {v: c._metadata for v, c in CONTRACTS.items()}

    def __getattr__(self, name):
        from .models import CONTRACTS
        if name in CONTRACTS: return AuditVersionProxy(self._repo, name)
        raise AttributeError(name)

    def emit(self, event, version=None):
        from .utils import get_latest_version
        getattr(self, version or get_latest_version()).emit(event)
    
    def query(self, actor=None, action=None, limit=100, version=None):
        from .utils import get_latest_version
        return getattr(self, version or get_latest_version()).query(actor=actor, action=action, limit=limit)
