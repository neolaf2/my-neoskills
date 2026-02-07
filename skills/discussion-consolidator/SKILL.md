---
name: discussion-consolidator
description: Consolidate multi-round discussions or iterative refinements into a single
  refined document without losing unchanged details. Triggers on requests to consolidate,
  synthesize, or combine discussion history; phrases like "consolidate from this conversation",
  "synthesize these rounds of discussion", "combine our iterations into one doc",
  "merge the refinements", or "create consolidated version from our chat history".
  Works with pasted text blocks, markdown excerpts, or by searching past conversations.
version: 0.1.0
author: ''
tags:
- claude:local
---

# Discussion Consolidator

Synthesize multi-round idea generation or narrative refinement into a consolidated document organized by evolved conclusions while preserving all stable details.

## Workflow

### Step 1: Gather Source Material

**If user pastes content directly:**
- Accept the text block as-is
- Identify conversation boundaries (rounds, turns, iterations)

**If user references past conversations:**
- Use `conversation_search` with relevant keywords
- Or use `recent_chats` if referencing recent discussions
- Retrieve and present relevant excerpts for user confirmation

**If ambiguous:** Ask user to either paste the content or specify search terms for past chat retrieval.

### Step 2: Identify Original Intent

Extract from the earliest round:
- The core goal or question being addressed
- Initial constraints or requirements stated
- Success criteria (explicit or implied)

State this back briefly: "Original intent: [summary]"

### Step 3: Trace Element Categories

Analyze all rounds to categorize content:

**Stable Foundations** (unchanged across rounds):
- Core definitions established early
- Background context and constraints
- Specific examples, data points, or references
- Technical specifications that remained constant

**Evolved Elements** (refined, replaced, or clarified):
- Conclusions that changed with new input
- Approaches that were tried and adjusted
- Terminology that was refined
- Scope that expanded or narrowed

**Resolved Tensions** (contradictions that were settled):
- Earlier positions superseded by later decisions
- Note the evolution: "Originally X → refined to Y"

**Open Questions** (flagged but not settled):
- Items explicitly marked as TBD
- Tensions not yet resolved

### Step 4: Consolidate Output

Produce a single document organized by **evolved conclusions**:

```
# [Title reflecting the refined understanding]

## Conclusions
[The current best understanding - what was ultimately decided/refined]
[Include evolution notes where the journey matters: "Originally X, refined to Y because Z"]

## Supporting Foundations
[Stable elements that support the conclusions]
[Definitions, constraints, context that remained constant]

## Details & Specifics
[Examples, data points, technical specs]
[Unchanged details that flesh out the conclusions]

## Open Items
[Questions flagged but not resolved]
[Areas marked for future refinement]
```

### Step 5: Verification

Before finalizing, check:
- [ ] Original intent still served?
- [ ] All stable details preserved (nothing dropped)?
- [ ] Evolution of key decisions captured where relevant?
- [ ] No orphaned fragments (context without connection)?

Present the consolidated artifact. Ask: "Does this capture everything? Any details I missed from our earlier rounds?"

## Handling Edge Cases

**Very long histories (5+ rounds):** Summarize intermediate states; preserve only earliest and final positions for evolved elements.

**Branching discussions (multiple threads):** Ask user which thread to prioritize, or create sections per branch.

**Mostly stable content:** If little evolved, output can be simpler - just the refined version with a brief "Refinement notes" section.

## Output Formats

Default: Markdown document via artifact or file.

If user specifies another format (docx, etc.), consolidate first in markdown, then convert using appropriate skill.
