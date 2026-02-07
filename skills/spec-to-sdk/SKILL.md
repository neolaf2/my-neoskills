---
name: spec-to-sdk
description: Generate Python SDK implementation from formal IEEE-style specifications.
  Use when converting specification documents with numbered requirements into working
  Python code including Pydantic models, adapters, channels, and tests. Follows patterns
  from Google A2A protocol and Microsoft BotBuilder SDK. Triggers on "generate SDK
  from spec", "implement this specification", "create Python SDK", "turn spec into
  code", or when user provides a formal specification and requests implementation
  code.
version: 0.1.0
author: ''
tags:
- claude:local
---

# Specification to SDK Generator

Generate production-ready Python SDK code from formal IEEE-style specifications.

## Workflow

### 1. Parse the Specification

Identify these components from the spec document:
- **Definitions** → Pydantic models and enums
- **Requirements** → Validators, constraints, interfaces
- **Limits/Constants** → Configuration constants
- **Conformance levels** → Feature flags
- **Capability schemas** → Tool/function definitions

See `references/spec-parsing.md` for extraction patterns.

### 2. Generate Project Structure

Create SDK following this structure:

```
{package_name}/
├── {package_name}/
│   ├── __init__.py
│   ├── client.py           # High-level client API
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py       # Pydantic data models
│   │   ├── enums.py        # Enumeration types
│   │   ├── constants.py    # Protocol limits
│   │   ├── exceptions.py   # Exception hierarchy
│   │   └── validators.py   # Validation logic
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── base.py         # Base adapter interface
│   │   └── {adapter}.py    # Protocol adapters
│   ├── channels/
│   │   ├── __init__.py
│   │   └── {channel}.py    # Channel implementations
│   └── handlers/
│       ├── __init__.py
│       └── activity.py     # ActivityHandler (BotBuilder pattern)
├── tests/
│   ├── conftest.py
│   └── test_*.py
└── pyproject.toml
```

### 3. Generate Components (in order)

Generate in dependency order to avoid circular imports:

1. **enums.py** - From state machines, type lists
2. **constants.py** - From limits tables
3. **exceptions.py** - From error codes, conformance failures
4. **models.py** - From definitions (Pydantic BaseModel)
5. **validators.py** - From MUST requirements
6. **adapters/** - From channel/adapter specs
7. **handlers/** - ActivityHandler pattern
8. **client.py** - High-level API
9. **tests/** - From requirements (one test per REQ-ID)

### 4. Apply Industry Patterns

Follow proven SDK patterns (see `references/industry-sdk-patterns.md`):

**From Google A2A:**
- AgentCard for manifest/discovery
- Task/Artifact for multi-step workflows
- Multi-part messages (text, data, file)

**From Microsoft BotBuilder:**
- Activity + TurnContext for message handling
- ActivityHandler base class with on_* methods
- Adapter pattern for channel abstraction
- State management (ConversationState, UserState)
- WaterfallDialog for multi-turn flows

## Code Generation Patterns

### Requirement to Model

```
[REQ-MSG-001] Message Package MUST contain manifest, msg.md, and history.
```

Generates:

```python
class MessagePackage(BaseModel):
    """Message Package container. Conformance: [REQ-MSG-001]"""
    manifest: Manifest = Field(..., description="[REQ-MSG-001]")
    message_source: str = Field(..., alias="msg.md")
    history: List[CommitEntry] = Field(default_factory=list)
```

### Requirement to Validator

```
[REQ-SEC-001] MAX_MESSAGE_SIZE MUST NOT exceed 50,000 characters.
```

Generates:

```python
from .constants import MAX_MESSAGE_SIZE

class MessageSource(BaseModel):
    content: str

    @field_validator('content')
    @classmethod
    def validate_size(cls, v: str) -> str:
        """[REQ-SEC-001] Enforce message size limit."""
        if len(v) > MAX_MESSAGE_SIZE:
            raise ValidationError(f"Exceeds MAX_MESSAGE_SIZE ({MAX_MESSAGE_SIZE})")
        return v
```

### Requirement to Interface

```
[REQ-CHAN-001] Adapters MUST implement connect, disconnect, send, receive.
```

Generates:

```python
class BaseAdapter(ABC):
    """Channel adapter interface. Conformance: [REQ-CHAN-001]"""

    @abstractmethod
    async def connect(self) -> None: ...

    @abstractmethod
    async def disconnect(self) -> None: ...

    @abstractmethod
    async def send(self, message: UMFMessage) -> None: ...

    @abstractmethod
    async def receive(self, timeout: float = None) -> UMFMessage: ...
```

### Requirement to Test

```
[REQ-AGENT-001] Agent URI MUST follow format agent://namespace/name@version
```

Generates:

```python
class TestAgentIdentity:
    def test_req_agent_001_valid_uri_format(self):
        """[REQ-AGENT-001] URI MUST follow prescribed format."""
        uri = "agent://acme/support@1.0.0"
        agent = Agent(uri=uri)
        assert agent.namespace == "acme"
        assert agent.name == "support"
        assert agent.version == "1.0.0"

    def test_req_agent_001_invalid_uri_rejected(self):
        """[REQ-AGENT-001] Invalid URI MUST raise error."""
        with pytest.raises(ValidationError):
            Agent(uri="invalid-uri-format")
```

## Reference Files

- **Python patterns**: `references/python-patterns.md`
- **Spec parsing guide**: `references/spec-parsing.md`
- **Code templates**: `references/code-templates.md`
- **Industry patterns (A2A, BotBuilder)**: `references/industry-sdk-patterns.md`

## Output Checklist

Before finalizing SDK generation:

- [ ] All models have docstrings with requirement IDs
- [ ] Every MUST requirement has a validator or test
- [ ] Enums use `str, Enum` pattern for JSON serialization
- [ ] Adapters follow BotBuilder Adapter pattern
- [ ] Handlers follow ActivityHandler pattern
- [ ] Tests reference requirement IDs in docstrings
- [ ] pyproject.toml includes all dependencies
- [ ] __init__.py exports public API
