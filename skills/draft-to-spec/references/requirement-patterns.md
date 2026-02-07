# Requirement Extraction and Formatting Patterns

## Identifying Requirements in Draft Text

### Signal Words That Indicate Requirements

**Mandatory signals:**
- "must", "shall", "required", "needs to", "has to"
- "essential", "critical", "mandatory", "necessary"

**Recommended signals:**
- "should", "recommended", "best practice"
- "typically", "generally", "normally"

**Optional signals:**
- "may", "can", "optional", "allowed"
- "could", "might", "possible"

**Prohibition signals:**
- "must not", "shall not", "cannot"
- "prohibited", "forbidden", "never"

### Extracting Requirements from Prose

**Source prose:**
> "The preprocessor first checks for a YAML header. If present, it is parsed in safe mode for metadata only, subject to strict size, key, and security limits."

**Extracted requirements:**
```
[REQ-PROC-001] The preprocessor MUST check for a YAML front matter header at the beginning of the message source.

[REQ-PROC-002] If a YAML front matter header is present, the preprocessor MUST parse it in safe mode.

[REQ-PROC-003] The preprocessor MUST enforce size limits on the YAML front matter header as defined in Section X.

[REQ-PROC-004] The YAML front matter header MUST NOT be interpreted as executable instructions or policy overrides.
```

## Requirement ID Schemes

### Hierarchical Scheme (Recommended for IEEE)
```
[REQ-{SECTION}-{NUMBER}]

Examples:
[REQ-AGENT-001]    - Agent specification requirement 1
[REQ-MSG-015]      - Message format requirement 15
[REQ-SEC-003]      - Security requirement 3
[REQ-CHAN-007]     - Channel requirement 7
```

### Category Prefixes for P3394

| Prefix | Category |
|--------|----------|
| AGENT  | Agent identity, manifest, capabilities |
| MSG    | Message package, UMF structure |
| PROC   | Preprocessor behavior |
| SEC    | Security controls and limits |
| CHAN   | Channel and adapter requirements |
| SESS   | Session management |
| CONF   | Conformance requirements |

## Requirement Tables

### Requirements Traceability Matrix

| Req ID | Description | Priority | Conformance Level | Test Method |
|--------|-------------|----------|-------------------|-------------|
| REQ-AGENT-001 | Agent URI format | MUST | Level 1 | Schema validation |
| REQ-MSG-001 | Message package structure | MUST | Level 1 | Structure check |

### Limits Table Format

| Limit ID | Name | Description | Default | Configurable |
|----------|------|-------------|---------|--------------|
| LIM-001 | MAX_MESSAGE_SIZE | Maximum message characters | 50,000 | Yes |
| LIM-002 | MAX_SEMANTIC_BLOCKS | Maximum blocks per message | 50 | Yes |

## Cross-Reference Conventions

- Section references: "as specified in Section 4.2"
- Requirement references: "per [REQ-SEC-003]"
- External references: "as defined in RFC 2119 [1]"
- Table references: "see Table 3"
