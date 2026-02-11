import uuid, time
from typing import Dict, Any, Optional, List
from sqlmodel import SQLModel, Field, JSON
from sqlalchemy import Column, select
from .utils import get_env
from .exceptions import AuditInputError

from abc import ABC, abstractmethod

CONTRACTS = {}

def register_version(v, desc="", specs=None):
    def decorator(cls):
        instance = cls()
        instance._metadata = {
            "version": v,
            "desc": desc,
            "specs": specs or {},
            "manual": cls.__doc__ or "No manual provided."
        }
        CONTRACTS[v] = instance
        return cls
    return decorator

class BaseContract(ABC):
    @abstractmethod
    def enforce_add(self, event, repo):
        pass
    
    def enforce_list(self, limit):
        return limit

class AuditEvent(SQLModel, table=True):
    __tablename__ = "audit_events"
    id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    timestamp: float = Field(default_factory=time.time)
    actor: str = Field(index=True)
    action: str = Field(index=True)
    resource: str = Field(index=True)
    context: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))

@register_version("v1", 
    desc="Quota-based persistence", 
    specs={"features": ["Fixed Quota"], "breaking": False, "env": ["AUDIT_LIMIT"]}
)
class V1Contract(BaseContract):
    """
    V1: Simple Quota Enforcement.
    
    This version enforces a hard limit on the total number of events 
    permited per actor. Once the AUDIT_LIMIT is reached, 
    all subsequent emit calls for that actor will fail.
    """
    def enforce_add(self, event, repo):
        super().enforce_add(event, repo)
        limit = int(get_env("AUDIT_LIMIT", required=True))
        q = select(AuditEvent).where(AuditEvent.actor == event.actor)
        if len(repo.Session().execute(q).scalars().all()) >= limit:
            raise AuditInputError("Quota exceeded")

@register_version("v2", 
    desc="Sliding window rate limiting", 
    specs={"features": ["Burst Control", "Time Window"], "breaking": False, "env": ["AUDIT_LIMIT", "AUDIT_TIME_WINDOW"]}
)
class V2Contract(BaseContract):
    """
    V2: Adaptive Rate Limiting.
    
    Implements a sliding window algorithm. It limits the number of 
    events an actor can emit within a specific timeframe (AUDIT_TIME_WINDOW).
    Better for preventing service abuse while allowing periodic activity.
    """
    def enforce_add(self, event, repo):
        limit = int(get_env("AUDIT_LIMIT", required=True))
        window = int(get_env("AUDIT_TIME_WINDOW", required=True))
        repo.rate_limits = getattr(repo, "rate_limits", {})
        history = repo.rate_limits.setdefault(event.actor, [])
        now = time.time()
        repo.rate_limits[event.actor] = [t for t in history if t > now - window]
        if len(repo.rate_limits[event.actor]) >= limit:
            raise AuditInputError("Rate limit exceeded")
        repo.rate_limits[event.actor].append(now)

