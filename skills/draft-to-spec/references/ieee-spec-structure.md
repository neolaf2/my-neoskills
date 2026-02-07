# IEEE Specification Document Structure

## Standard Section Ordering

A formal IEEE specification follows this canonical structure:

### Front Matter
1. **Title Page** - Standard number, title, version, date
2. **Abstract** - Brief summary (1-2 paragraphs)
3. **Keywords** - Index terms for discovery

### Normative Sections (numbered)

1. **Scope** - What the standard covers and doesn't cover
2. **Normative References** - Required external standards/documents
3. **Definitions, Acronyms, and Abbreviations**
   - 3.1 Definitions (alphabetical)
   - 3.2 Acronyms and abbreviations
4. **Overview** (optional) - High-level architecture/concepts
5. **Requirements** - Core technical requirements (bulk of document)
6. **Conformance** - How to claim conformance, test requirements

### Informative Sections (lettered annexes)

- **Annex A** (informative) - Examples, use cases
- **Annex B** (informative) - Implementation guidance
- **Bibliography** - Non-normative references

## Section Content Guidelines

### Scope Section
- First paragraph: positive scope (what IS covered)
- Second paragraph: negative scope (what is NOT covered)
- Keep concise; avoid implementation details

### Definitions Section
- Format: `**term**: definition text`
- Alphabetical ordering
- Cross-reference related terms
- Each definition is a single sentence when possible

### Requirements Section
- Each requirement has a unique ID: `[REQ-{section}-{number}]`
- Requirements use RFC 2119 keywords (MUST, SHALL, SHOULD, MAY)
- Group related requirements under subsections
- Include rationale in notes (non-normative)

### Conformance Section
- Define conformance levels if applicable
- List mandatory vs optional requirements
- Specify test procedures or reference test suite
