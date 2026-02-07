# Python SDK Generation Patterns

## Project Structure

A P3394-compliant Python SDK follows this structure:

```
{package_name}/
├── {package_name}/
│   ├── __init__.py           # Package exports
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py         # Pydantic data models
│   │   ├── enums.py          # Enumeration types
│   │   ├── exceptions.py     # Custom exceptions
│   │   └── validators.py     # Validation logic
│   ├── adapters/
│   │   ├── __init__.py
│   │   └── {adapter}.py      # Protocol adapters
│   ├── channels/
│   │   ├── __init__.py
│   │   └── {channel}.py      # Channel implementations
│   └── utils/
│       ├── __init__.py
│       └── helpers.py        # Utility functions
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_adapters.py
│   └── conftest.py           # Pytest fixtures
├── pyproject.toml
└── README.md
```

## Pydantic Model Patterns

### From Specification Definition to Model

**Spec definition:**
```
**Message Package**: A content-addressable, auditable container holding
a primary message source, its inputs, outputs, and commit history.
```

**Generated model:**
```python
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class MessagePackage(BaseModel):
    """A content-addressable, auditable container.

    Holds a primary message source, its inputs (schemas, context),
    outputs (artifacts, logs), and a complete commit history.

    Conformance: [REQ-MSG-001]
    """
    package_id: str = Field(..., description="Unique package identifier")
    message_source: str = Field(..., description="Primary message content")
    inputs: PackageInputs
    outputs: PackageOutputs
    history: List[CommitEntry] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

### Enum Generation

**Spec definition:**
```
Message types: TEXT, FUNCTION_CALL, FUNCTION_RESULT, ERROR, SYSTEM
```

**Generated enum:**
```python
from enum import Enum

class MessageType(str, Enum):
    """Enumeration of message types in the P3394 protocol.

    Conformance: [REQ-MSG-005]
    """
    TEXT = "text"
    FUNCTION_CALL = "function_call"
    FUNCTION_RESULT = "function_result"
    ERROR = "error"
    SYSTEM = "system"
```

### Validation from Requirements

**Spec requirement:**
```
[REQ-SEC-001] MAX_MESSAGE_SIZE MUST NOT exceed 50,000 characters.
```

**Generated validator:**
```python
from pydantic import BaseModel, field_validator

class MessageSource(BaseModel):
    content: str

    @field_validator('content')
    @classmethod
    def validate_size(cls, v: str) -> str:
        """Conformance: [REQ-SEC-001]"""
        if len(v) > 50_000:
            raise ValueError(
                f"Message size {len(v)} exceeds MAX_MESSAGE_SIZE (50000)"
            )
        return v
```

## Protocol/Adapter Pattern

**Spec requirement:**
```
[REQ-CHAN-001] Channel adapters MUST implement connect(), disconnect(),
send(), and receive() methods.
```

**Generated interface:**
```python
from abc import ABC, abstractmethod
from typing import Protocol, Any

class ChannelAdapter(Protocol):
    """Abstract channel adapter interface.

    Conformance: [REQ-CHAN-001]
    """

    @abstractmethod
    async def connect(self) -> None:
        """Establish connection to the channel."""
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        """Close the channel connection."""
        ...

    @abstractmethod
    async def send(self, message: "UMFMessage") -> None:
        """Send a message through the channel."""
        ...

    @abstractmethod
    async def receive(self, timeout: float = None) -> "UMFMessage":
        """Receive a message from the channel."""
        ...
```

## Exception Hierarchy

**From conformance levels and error codes:**

```python
class P3394Error(Exception):
    """Base exception for P3394 SDK errors."""
    pass

class ValidationError(P3394Error):
    """Raised when message validation fails. [REQ-PROC-003]"""
    pass

class ChannelError(P3394Error):
    """Raised when channel operations fail. [REQ-CHAN-007]"""
    pass

class AuthenticationError(P3394Error):
    """Raised when authentication fails. [REQ-SEC-010]"""
    pass

class OntologyNotSupportedError(P3394Error):
    """Raised when required ontology is unavailable. [REQ-AGENT-015]"""
    pass
```

## Factory Methods

**For creating instances with defaults:**

```python
class UMFMessage(BaseModel):
    envelope: Envelope
    payload: Payload

    @classmethod
    def create(
        cls,
        sender: str,
        receiver: str,
        session_id: str,
        content: Any,
        message_type: MessageType = MessageType.TEXT,
        **kwargs
    ) -> "UMFMessage":
        """Factory method to create a new UMF message.

        Conformance: [REQ-MSG-010]
        """
        envelope = Envelope(
            sender=sender,
            receiver=receiver,
            session_id=session_id,
            message_type=message_type,
        )
        payload = Payload(content=content)
        return cls(envelope=envelope, payload=payload)
```

## Test Generation Patterns

**From requirements, generate test stubs:**

```python
import pytest
from {package}.core.models import MessagePackage

class TestMessagePackage:
    """Tests for MessagePackage model conformance."""

    def test_req_msg_001_package_structure(self):
        """[REQ-MSG-001] Package MUST contain required components."""
        # TODO: Implement test
        pass

    def test_req_sec_001_size_limit(self):
        """[REQ-SEC-001] Message size MUST NOT exceed limit."""
        with pytest.raises(ValueError):
            MessagePackage(content="x" * 50001)
```
