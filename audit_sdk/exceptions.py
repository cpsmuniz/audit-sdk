class AuditError(Exception):
    pass

class AuditInputError(AuditError):
    pass

class AuditConfigurationError(AuditError):
    pass

class AuditVersionError(AuditError):
    pass
