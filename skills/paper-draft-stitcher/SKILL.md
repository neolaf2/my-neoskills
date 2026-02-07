---
version: 0.1.0
author: ''
tags:
- myskills:custom
source: git
---

---
name: paper-draft-stitcher
description: Draft synthesis & cohesive paper builder. Combine multiple existing draft segments, annotations, comments, suggested edits, and newly added passages into a single cohesive academic paper while preserving all substantive content (arguments, evidence, nuance) and improving narrative flow and structure. Use when you have fragmented sections or multiple draft iterations and need preserve-first integration (not writing from scratch, not aggressive summarization) with consistent terminology/voice and traceability. Default final output: LaTeX.
---

# paper-draft-stitcher

Synthesize many draft fragments into a single coherent academic paper **without oversummarizing** and **without inventing new claims**.

## Default outputs (LaTeX-first)

Produce **three artifacts** (unless user requests otherwise):
1) `outline.md` — final section structure (headings + 1–3 bullets per section)
2) `stitched.tex` — integrated LaTeX draft (final output)
3) `traceability.md` — what went where (segment → section mapping, plus any drops/merges)

## Workflow (high reliability)

### 1) Collect inputs (segments)
Ask for:
- target venue + LaTeX requirements (template/class, bib style)
- a list of draft segment files (or pasted text)
- comments/suggestions to incorporate (inline notes, margin notes, reviewer comments, tracked-changes exports)
- constraints: max length, required sections, citation style

If the user has no structure, create a minimal academic spine (e.g., Abstract → Introduction → Related Work → Methods/Approach → Results/Analysis → Discussion → Conclusion → Limitations).

### 2) Normalize to a common format
Prefer **Markdown** as the intermediate representation.
- DOCX → markdown/text (extract)
- LaTeX → markdown-ish (keep equations as fenced blocks or inline)

Store normalized fragments as:
- `work/segments/<id>-<name>.md`

### 3) Build a merge plan (don’t write the paper yet)
Create:
- a candidate outline
- a mapping from segments → outline sections
- a list of overlaps/duplicates to reconcile
- a list of “must-preserve” paragraphs (high-salience content)

Gate: user must confirm the outline + mapping before final stitching if risk of loss is high.

### 4) Stitch section-by-section (preserve-first)
Rules:
- Preserve full paragraphs where possible.
- Prefer **addition** over deletion.
- Integrate comments/suggestions **into the main text** where appropriate; if uncertain, keep the suggestion as a LaTeX comment `%% SUGGESTION:` near the relevant paragraph.
- When two segments conflict, keep both with a reconciliation note (or choose one if user specifies).
- Resolve redundancies by **alignment and flow**, not deletion; collapse repeats only if clearly duplicative.

Always add:
- transitions between sections (1–3 sentences, minimal)
- consistent terminology
- consistent tense/voice
- citation integrity (do not drop citation markers/placeholders)

### 5) Produce traceability + “dropped content log”
Any content removed must appear in `traceability.md` under:
- `Dropped/Deferred` with reason

## Tools bundled in this skill

- `scripts/assemble_from_manifest.py`: deterministic assembler (no summarization)
  - takes a JSON manifest listing segments + target section order
  - emits a stitched draft + traceability skeleton

- References:
  - `references/manifest-schema.md`
  - `references/quality-gates.md`
  - `references/prompt-templates.md`

## Quick start (deterministic assembly)

1) Create a manifest:

```json
{
  "title": "My Paper Title",
  "format": "markdown",
  "sections": [
    {
      "heading": "Introduction",
      "parts": [
        {"segment": "segments/01-intro-a.md"},
        {"segment": "segments/02-intro-b.md", "note": "newer revision"}
      ]
    }
  ]
}
```

2) Run:

```bash
python3 scripts/assemble_from_manifest.py \
  --manifest manifest.json \
  --out stitched.md \
  --trace traceability.md
```

This is the “no content loss” path.
