---
name: draft-to-spec
description: Transform informal markdown drafts into formal IEEE-style specification
  documents. Use when converting technical drafts, working group documents, or design
  docs into formal requirements specifications with numbered requirements, RFC 2119
  normative language (MUST/SHALL/SHOULD/MAY), requirement traceability IDs, and IEEE-compliant
  structure. Triggers on "convert to specification", "formalize this draft", "create
  formal spec from", "turn into IEEE format", "extract requirements from", or when
  user provides a draft document and asks for formal specification output.
version: 0.1.0
author: ''
tags:
- claude:local
---

# Draft to Specification Converter

Transform informal technical drafts into formal IEEE-style specification documents.

## Workflow

### 1. Analyze the Draft

Read the input markdown draft and identify:
- **Core concepts** that need formal definitions
- **Implicit requirements** (words like "must", "should", "needs to")
- **Structural elements** (sections, subsections, tables)
- **Normative vs informative content**

### 2. Extract and Formalize Requirements

For each requirement found in the draft:

1. Assign a unique requirement ID: `[REQ-{CATEGORY}-{NNN}]`
2. Convert to RFC 2119 language (see `references/rfc2119-keywords.md`)
3. Ensure single atomic requirement per statement
4. Add to requirements traceability table

**Category prefixes:**
- `AGENT` - Agent identity, manifest, capabilities
- `MSG` - Message format and structure
- `PROC` - Processing behavior
- `SEC` - Security requirements
- `CHAN` - Channel/transport requirements
- `SESS` - Session management
- `CONF` - Conformance requirements

### 3. Structure the Output

Follow IEEE specification structure (see `references/ieee-spec-structure.md`):

```
1. Scope
2. Normative References
3. Definitions, Acronyms, and Abbreviations
4. [Technical Content Sections]
5. Conformance
Annex A (informative) - Examples
Bibliography
```

### 4. Generate Output Document

Create the formal specification with:
- Numbered sections and subsections
- Formal definitions section (alphabetical)
- Requirements with IDs and normative keywords
- Cross-reference tables
- Conformance clause mapping requirements to levels

## Output Format

Generate a markdown document with this structure:

```markdown
# [Standard Title] - Specification

**Version:** X.Y
**Status:** [Draft/Ballot/Approved]
**Date:** YYYY-MM-DD

## 1. Scope

[Positive and negative scope statements]

## 2. Normative References

[List of required external standards]

## 3. Definitions and Abbreviations

### 3.1 Definitions

**term1**: Definition text.

**term2**: Definition text.

### 3.2 Abbreviations

| Abbreviation | Expansion |
|--------------|-----------|
| ABC | Always Be Conformant |

## 4. [Technical Sections]

### 4.1 [Subsection]

[REQ-CAT-001] Subject MUST action object.

[REQ-CAT-002] Subject SHALL action object when condition.

**Note:** Informative explanation text.

## 5. Conformance

### 5.1 Conformance Levels

[Define levels and their requirements]

### 5.2 Requirements Summary

| Req ID | Description | Level | Priority |
|--------|-------------|-------|----------|
| REQ-CAT-001 | Brief description | 1 | MUST |

## Annex A (informative) - Examples

[Non-normative examples]

## Bibliography

[Non-normative references]
```

## Reference Files

- **IEEE structure guide**: `references/ieee-spec-structure.md`
- **RFC 2119 keywords**: `references/rfc2119-keywords.md`
- **Requirement patterns**: `references/requirement-patterns.md`

## Example Transformation

**Draft input:**
> "Agents need to have a unique identity expressed as a URI. The format should be agent://namespace/name@version."

**Specification output:**
```
### 4.1.1 Agent Identity

[REQ-AGENT-001] Every agent MUST have a unique, stable identity expressed as a URI.

[REQ-AGENT-002] The agent identity URI MUST conform to the format: `agent://namespace/name@version`

[REQ-AGENT-003] The combination of {namespace, name, version} MUST be unique for each agent program.
```

## Quality Checklist

Before finalizing, verify:
- [ ] All requirements have unique IDs
- [ ] Requirements use RFC 2119 keywords consistently
- [ ] Each requirement is atomic (one testable assertion)
- [ ] Definitions section is alphabetically ordered
- [ ] Cross-references are valid
- [ ] Conformance section maps all MUST requirements
- [ ] Informative content is clearly marked
