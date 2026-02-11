import os
from typing import List, Optional
from sqlmodel import Session, select, create_engine, SQLModel
from sqlalchemy.orm import sessionmaker, scoped_session
from pydantic import ValidationError
from .models import AuditEvent, CONTRACTS
from .exceptions import AuditInputError, AuditError, AuditVersionError
from .utils import get_env

def _get_db_engine():
    p = get_env("AUDIT_DB_PATH", required=True)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    return create_engine(f"sqlite:///{p}", connect_args={"check_same_thread": False})

class AuditRepository:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AuditRepository, cls).__new__(cls)
            cls._instance.engine = _get_db_engine()
            SQLModel.metadata.create_all(cls._instance.engine)
            cls._instance.Session = scoped_session(sessionmaker(bind=cls._instance.engine))
        return cls._instance

    def add(self, event: AuditEvent, version: Optional[str] = None):
        if not isinstance(event, AuditEvent): raise AuditInputError("Expected AuditEvent")
        from .utils import get_latest_version
        version = version or get_latest_version()
        try:
            AuditEvent.model_validate(event, strict=True)
            if version not in CONTRACTS: raise AuditVersionError(f"Unknown version: {version}")
            CONTRACTS[version].enforce_add(event, self)
        except (ValidationError, AuditInputError, AuditVersionError) as e: raise AuditInputError(str(e))
        session = self.Session()
        try:
            session.add(event)
            session.commit()
            session.refresh(event)
        finally:
            self.Session.remove()

    def list(self, actor: Optional[str] = None, action: Optional[str] = None, limit: int = 100, version: Optional[str] = None) -> List[AuditEvent]:
        from .utils import get_latest_version
        version = version or get_latest_version()
        if version not in CONTRACTS: raise AuditVersionError(f"Unknown version: {version}")
        limit = CONTRACTS[version].enforce_list(limit)
        session = self.Session()
        try:
            stmt = select(AuditEvent)
            if actor: stmt = stmt.where(AuditEvent.actor == actor)
            if action: stmt = stmt.where(AuditEvent.action == action)
            return session.execute(stmt.order_by(AuditEvent.timestamp.desc()).limit(limit)).scalars().all()
        finally:
            self.Session.remove()
