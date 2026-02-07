# RFC 2119 Normative Keywords

## Keyword Definitions

Per RFC 2119, these keywords indicate requirement levels in specifications:

| Keyword | Meaning | Use When |
|---------|---------|----------|
| **MUST** / **SHALL** / **REQUIRED** | Absolute requirement | Feature is mandatory for conformance |
| **MUST NOT** / **SHALL NOT** | Absolute prohibition | Action would break interoperability or security |
| **SHOULD** / **RECOMMENDED** | Strong recommendation | Valid reasons may exist to ignore, but implications must be understood |
| **SHOULD NOT** / **NOT RECOMMENDED** | Strong discouragement | Valid reasons may exist to allow, but implications must be understood |
| **MAY** / **OPTIONAL** | Truly optional | Implementations may choose to include or omit |

## Writing Guidelines

### Converting Informal to Formal Language

| Informal Draft | Formal Specification |
|----------------|---------------------|
| "Agents need to have..." | "An agent MUST have..." |
| "It's important that..." | "Implementations SHALL..." |
| "Typically this would..." | "Implementations SHOULD..." |
| "You could also..." | "Implementations MAY..." |
| "Don't ever..." | "Implementations MUST NOT..." |
| "Try to avoid..." | "Implementations SHOULD NOT..." |

### Requirement Sentence Patterns

```
[Subject] MUST [action] [object] [condition].

Examples:
- A conformant implementation MUST support UTF-8 encoding.
- The preprocessor MUST reject payloads exceeding MAX_PAYLOAD_CHARS.
- Agents SHOULD implement graceful shutdown procedures.
- Channel adapters MAY provide custom error mappings.
```

### Common Pitfalls

1. **Avoid passive voice without clear subject**
   - Bad: "The message must be validated"
   - Good: "The receiving agent MUST validate the message"

2. **Avoid vague requirements**
   - Bad: "Security should be adequate"
   - Good: "Implementations MUST authenticate all incoming requests"

3. **Don't mix requirement levels**
   - Bad: "Agents must or should support..."
   - Good: Separate into distinct requirements

4. **Keep requirements atomic**
   - Bad: "Agents MUST parse JSON and validate schemas and log errors"
   - Good: Three separate requirements
