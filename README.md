# Audit SDK: Evolution of a Production-Grade Logging Core

This repository tracks the lifecycle of an Audit Logging SDK, evolving from a simple emit-and-query implementation into a multi-layered, version-resilient infrastructure.

## The Design Journey

### Phase 1: The Core Foundation
The challenge began with a simple requirement: capture events reliably. By choosing **SQLModel**, I unified internal domain validation (Pydantic) with the data layer (SQLAlchemy). This decision simplified the initial footprint while ensuring every log entry was type-safe from the moment it hit the SDK.

### Phase 2: Decoupling via Persistence Contracts
As complexity grew, a flat structure became a bottleneck. I introduced a **Repository Pattern** to isolate data management. Moving all SQL logic into a central, singleton repository allowed the public `AuditClient` to focus exclusively on routing and version policy, keeping the interface clean for the end user.

### Phase 3: Solving the Versioning Puzzle
The core architectural pivot was handling multiple enforcement strategies (Quota vs. Rate Limiting). Instead of hardcoding versions, I implemented a **Decorator-driven Registration** system. 
- Using `@register_version`, I made the SDK "open-closed"—new policies are discovered at runtime without modifying the core client.
- To ensure every version followed a standard protocol, I enforced inheritance through a `BaseContract` **Abstract Base Class**.

### Phase 4: Bridging Implementation and Documentation
One frequent pain point in SDK development is the desync between code and manuals. The solution was a **Hybrid Change Management** approach:
- **Reflective Manuals**: The SDK extracts class docstrings as the "Official Manual". Documentation remains exactly where the code lives.
- **Semantic Specification**: Versions carry a structured machine-readable `specs` dictionary, allowing users to programmatically verify features and environment requirements.

**Example: Developer Self-Service**
```python
client = AuditClient()

# 1. Access the 'Manual' directly in the REPL or IDE console
print(client.v2.manual())
# Output: "V2: Adaptive Rate Limiting. Implements a sliding window..."

# 2. Programmatically check requirements before execution
if "AUDIT_TIME_WINDOW" in client.v2.specs()["env"]:
    print("Version 2 requires time window configuration.")
```

### Phase 5: The Verification Standard
The final step was ensuring total reliability. I migrated to a **Granular 1-to-1 Testing** architecture. Every SDK file has a mirrored test file, ensuring clear responsibility and **100.0% code coverage** verified through exhaustive Pytest execution.

---

## Technical Landscape

### Execution Flow
1. **Initialize**: Enable users to discover all registered versions and resolves to the latest by default.
2. **Policy Check**: The versioned proxy enforces logic (e.g., sliding window rate limits or quotas) before reaching the repository.
3. **Persist**: The repository handles the SQL transaction and session cleanup.

### Basic Usage
The SDK resolves to the latest stable version automatically, but allows granular access for specific requirements.

```python
from audit_sdk import AuditClient, AuditEvent

client = AuditClient()

# 1. Emit an event using the latest engine (v2)
event = AuditEvent(actor="user_123", action="login", resource="dashboard")
client.emit(event)

# 2. Query events
results = client.query(actor="user_123")
print(f"Found {len(results)} events.")

# 3. Explicitly use a specific version
client.v1.emit(event)
```

## Technical Reference

### Local Environment Setup
The SDK is packaged for modularity. It is recommended to use a virtual environment for all operations.

```bash
# 1. Create and activate venv
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies & SDK in editable mode
# This handles requirements and links the 'audit_sdk' package
pip install -e .
```

### Verification & Testing
The test suite is built on **Pytest** with native path resolution configured in `pytest.ini`.

```bash
# Run the complete test suite (with 100% coverage report)
./venv/bin/pytest

# Run a specific test file (Granular mapping)
./venv/bin/pytest tests/test_client.py

# Run a targeted test case
./venv/bin/pytest tests/test_client.py::test_version_proxy_info

# Clean Run (prevents bytecode generation)
PYTHONDONTWRITEBYTECODE=1 ./venv/bin/pytest
```

---

## Rationale & Decisions
- **Isolation**: Used temporary SQLite databases per test run to prevent environment pollution.
- **Developer Experience**: Implemented `.manual()` and `.specs()` on the client to provide immediate "in-editor" guidance.
- **Cleanliness**: Enforced a zero-bytecode policy by cleaning all `__pycache__` and build artifacts for a pristine deliverable.

*This project represents a disciplined approach to building developer tools: solving today's problem while architecting for tomorrow's scale.*
