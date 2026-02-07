# SDK Code Templates

## pyproject.toml Template

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "{package_name}"
version = "{version}"
description = "{description}"
readme = "README.md"
requires-python = ">=3.10"
license = {text = "MIT"}
authors = [
    {name = "{author}", email = "{email}"}
]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]
dependencies = [
    "pydantic>=2.0",
    "aiohttp>=3.8",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio>=0.21",
    "pytest-cov>=4.0",
    "mypy>=1.0",
    "ruff>=0.1",
]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.mypy]
python_version = "3.10"
strict = true

[tool.ruff]
line-length = 88
target-version = "py310"
```

## __init__.py Template

```python
"""{package_name} - {description}

This SDK implements the P3394 specification version {spec_version}.

Conformance Level: {conformance_level}
"""

from .core.models import (
    UMFMessage,
    Envelope,
    Payload,
    # ... other exports
)
from .core.enums import (
    MessageType,
    # ... other enums
)
from .core.exceptions import (
    P3394Error,
    ValidationError,
    # ... other exceptions
)

__version__ = "{version}"
__all__ = [
    "UMFMessage",
    "Envelope",
    "Payload",
    "MessageType",
    "P3394Error",
    "ValidationError",
]
```

## Base Model Template

```python
"""
Core data models for {package_name}.

Generated from P3394 Specification {spec_version}.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

from .enums import {enum_imports}
from .constants import {constant_imports}


class {ModelName}(BaseModel):
    \"""{description}

    Conformance: {requirement_ids}
    \"""
    {field_name}: {field_type} = Field(
        {default},
        description="{field_description}"
    )

    {validators}

    class Config:
        use_enum_values = True
        validate_assignment = True
```

## Enum Template

```python
"""
Enumeration types for {package_name}.

Generated from P3394 Specification {spec_version}.
"""

from enum import Enum


class {EnumName}(str, Enum):
    \"""{description}

    Conformance: {requirement_id}
    \"""
    {VALUE_NAME} = "{value}"
```

## Exception Template

```python
"""
Exception hierarchy for {package_name}.

Generated from P3394 Specification {spec_version}.
"""


class P3394Error(Exception):
    """Base exception for all P3394 SDK errors."""

    def __init__(self, message: str, code: str = None):
        self.message = message
        self.code = code
        super().__init__(message)


class {ExceptionName}(P3394Error):
    \"""{description}

    Conformance: {requirement_id}
    \"""
    pass
```

## Adapter Interface Template

```python
"""
Protocol adapter interface for {package_name}.

Generated from P3394 Specification {spec_version}.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional

from ..core.models import UMFMessage


class BaseAdapter(ABC):
    \"""{description}

    Conformance: {requirement_ids}
    \"""

    @abstractmethod
    async def connect(self) -> None:
        """Establish connection. [REQ-CHAN-001]"""
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        """Close connection. [REQ-CHAN-001]"""
        ...

    @abstractmethod
    async def send(self, message: UMFMessage) -> None:
        """Send message. [REQ-CHAN-001]"""
        ...

    @abstractmethod
    async def receive(self, timeout: Optional[float] = None) -> UMFMessage:
        """Receive message. [REQ-CHAN-001]"""
        ...

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        """Check connection status. [REQ-CHAN-002]"""
        ...
```

## Test Template

```python
"""
Tests for {module_name}.

Generated from P3394 Specification {spec_version}.
"""

import pytest
from {package_name}.core.models import {model_imports}
from {package_name}.core.exceptions import {exception_imports}


class Test{ModelName}:
    """Test suite for {ModelName} conformance."""

    def test_{req_id}_description(self):
        \"\"\"[{REQ_ID}] {requirement_text}\"\"\"
        # Arrange
        {setup_code}

        # Act
        {action_code}

        # Assert
        {assertion_code}

    def test_{req_id}_validation_error(self):
        \"\"\"[{REQ_ID}] MUST raise error when {condition}.\"\"\"
        with pytest.raises({ExceptionType}):
            {invalid_code}
```

## conftest.py Template

```python
"""
Pytest configuration and fixtures for {package_name} tests.
"""

import pytest
from {package_name}.core.models import UMFMessage, Envelope, Payload


@pytest.fixture
def sample_envelope():
    """Create a sample envelope for testing."""
    return Envelope(
        sender="agent://test/sender@1.0.0",
        receiver="agent://test/receiver@1.0.0",
        session_id="test-session-001",
        message_type="text",
    )


@pytest.fixture
def sample_message(sample_envelope):
    """Create a sample UMF message for testing."""
    return UMFMessage(
        envelope=sample_envelope,
        payload=Payload(content="Test message"),
    )
```
