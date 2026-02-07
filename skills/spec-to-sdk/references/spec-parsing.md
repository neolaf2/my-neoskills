# Specification Parsing Guide

## Extracting SDK Components from Specifications

### 1. Data Models (from Definitions Section)

**Source location:** Section 3 "Definitions" and terminology tables

**Extraction pattern:**
```
| Term | Definition |
| **Message Package** | A content-addressable container... |
```

**Maps to:**
- Pydantic BaseModel class
- Docstring from definition
- Fields inferred from description

### 2. Enumerations (from Type Lists)

**Source patterns:**
- "The following types are defined: X, Y, Z"
- Tables with fixed value sets
- State machine definitions

**Example source:**
```
Session states: PROVISIONING, OPEN, ACTIVE, SUSPENDED, CLOSING, CLOSED, FAILED, ABORTED
```

**Maps to:** `class SessionState(str, Enum)`

### 3. Requirements → Validation Logic

**Requirement categories and their SDK mapping:**

| Req Pattern | SDK Component |
|-------------|---------------|
| "MUST have/contain" | Required field |
| "MUST be unique" | Validator with uniqueness check |
| "MUST NOT exceed" | Validator with max limit |
| "MUST conform to format" | Regex validator |
| "MUST support" | Interface method |
| "MUST implement" | Abstract method |

### 4. Conformance Levels → Feature Flags

**Source:** Section 7 "Conformance"

```
Level 1: Basic - UMF, one channel, basic manifest
Level 2: Standard - Multiple channels, sessions, OAuth
Level 3: Advanced - Arena, property graph, mTLS
```

**Maps to:**
```python
class ConformanceLevel(Enum):
    LEVEL_1 = "basic"
    LEVEL_2 = "standard"
    LEVEL_3 = "advanced"

# Feature availability by level
LEVEL_FEATURES = {
    ConformanceLevel.LEVEL_1: ["umf", "single_channel", "basic_auth"],
    ConformanceLevel.LEVEL_2: ["multi_channel", "sessions", "oauth2"],
    ConformanceLevel.LEVEL_3: ["arena", "property_graph", "mtls"],
}
```

### 5. Interface Definitions (from "MUST implement")

**Source pattern:**
```
[REQ-CHAN-001] Channel adapters MUST implement:
- connect(): Establishes connection
- disconnect(): Closes connection
- send(message): Transmits message
- receive(timeout): Receives message
```

**Maps to:** Protocol class or ABC with abstract methods

### 6. Schemas (from Capability Definitions)

**Source:** Section 2.3 "Capability Schema Specification"

```yaml
input_schema:
  schema_ref: "schemas/question.json"
  format_support: ["json", "yaml"]
```

**Maps to:**
- JSON Schema file generation
- Pydantic model with validators
- Format conversion utilities

## Requirement Traceability

Every generated component should reference its source requirement:

```python
class Envelope(BaseModel):
    """Message envelope with routing metadata.

    Conformance:
    - [REQ-MSG-002] Envelope MUST contain message_id
    - [REQ-MSG-003] Envelope MUST contain sender/receiver
    - [REQ-MSG-004] Envelope MUST contain session_id
    """
    message_id: str = Field(..., description="[REQ-MSG-002]")
    sender: str = Field(..., description="[REQ-MSG-003]")
    receiver: str = Field(..., description="[REQ-MSG-003]")
    session_id: str = Field(..., description="[REQ-MSG-004]")
```

## Limits Table → Constants Module

**Source:** Section 4.3 "Security and Limit Mechanisms"

```
| Limit Name | Default |
| MAX_MESSAGE_SIZE | 50,000 |
| MAX_SEMANTIC_BLOCKS | 50 |
```

**Maps to:**
```python
# constants.py
"""P3394 Protocol Limits. Conformance: [REQ-SEC-*]"""

MAX_MESSAGE_SIZE = 50_000  # [REQ-SEC-001]
MAX_SEMANTIC_BLOCKS = 50   # [REQ-SEC-002]
MAX_CODE_FENCES = 10       # [REQ-SEC-003]
MAX_PAYLOAD_CHARS = 10_000 # [REQ-SEC-004]
MAX_FENCE_DEPTH = 1        # [REQ-SEC-005]
```

## Component Dependency Graph

When generating SDK, respect component dependencies:

```
models.py (base types, no dependencies)
    ↓
enums.py (depends on nothing)
    ↓
exceptions.py (may reference enums)
    ↓
validators.py (uses models, constants)
    ↓
adapters/ (uses models, exceptions)
    ↓
channels/ (uses adapters, models)
    ↓
agents/ (uses everything)
```

Generate in this order to avoid circular imports.
