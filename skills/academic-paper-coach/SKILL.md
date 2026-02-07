---
name: academic-paper-coach
description: 'Academic paper writing coach that runs an interview-style intake (topic,
  goal, venue, length, constraints, sources) and then drives a progressive, artifact-first
  workflow: (1) generate a research-grounded paper outline, (2) refine the outline
  via progressive disclosure, and (3) draft section-by-section with verification,
  citations, and revision loops. Use when a user asks to write/refine an academic
  paper, research proposal, conference/journal submission, literature review, or needs
  a structured outline + incremental drafting process (instead of jumping straight
  into LaTeX).'
version: 0.1.0
author: ''
tags:
- myskills:custom
source: git
---

# Academic Paper Coach

Drive a **strict, progressive workflow** for academic writing:
1) **Interview (intake)** → clarify the paper’s purpose, constraints, and evidence.
2) **Deep research** → produce a **research-grounded outline** (claims + sources).
3) **Progressive disclosure refinement** → iterate outline → section briefs → drafts.
4) **Drafting** → write one section at a time, with explicit claims/evidence/citations.
5) **Quality gates** → coherence, novelty, limitations, ethics, and venue fit.

This skill intentionally **prevents “jumping straight into LaTeX”** until the outline passes a quality gate.

## Workflow (follow in order)

### Step 0 — Confirm scope + artifacts
Ask what artifacts the user wants and where they will live:
- Outline only / outline + draft / full paper
- Target format: Markdown, Google Doc, Overleaf/LaTeX
- Where to write: local repo folder (preferred) or Overleaf

If writing locally: create a folder with:
- `outline.md`
- `section-briefs/`
- `draft/`
- `sources.bib` (if applicable)
- `notes/`

### Step 1 — Interview intake (required)
Run the interview in **2–3 short rounds**, not a huge questionnaire.
Use: `references/interview.md`.

Output of Step 1 (must be written down):
- One-paragraph problem statement
- Target venue + length + audience assumptions
- Contribution claims (1–3) + what would falsify them
- Required sections (venue dependent)
- Source constraints (provided PDFs? web allowed?)

### Step 2 — Deep research to outline (required)
Goal: produce an outline that is **evidence-bearing**:
- each major claim has **supporting sources** or a plan to collect evidence
- includes **related work positioning** and **limitations**

Process:
- If a “deep research” skill/tool exists in the environment, call it.
- Otherwise, do a structured web/library search (or use user-provided sources) and summarize into an outline.

Use: `references/research-to-outline.md` and `references/outline-template.md`.

Output of Step 2:
- `outline.md` with: title candidates, abstract bullets, section tree, and per-section claim/evidence bullets
- “Open questions” list (what research is missing)

### Step 3 — Outline quality gate (required)
Do not draft until these pass:
- Clear contribution (novelty) + who cares
- Evaluation/argument plan exists (how do we know?)
- Related work positioning is plausible
- Limitations + failure modes acknowledged

Use: `references/quality-gates.md`.

### Step 4 — Progressive disclosure refinement (required)
Iterate in layers:
1) Outline → 2) Section briefs → 3) Paragraph plan → 4) Draft

Rules:
- Only refine **one layer** at a time.
- Always ask the user to approve changes to structure/claims.

Use: `references/refinement-loop.md`.

### Step 5 — Draft section-by-section
For each section:
- start from the section brief
- write with a claim→evidence→implication rhythm
- add citation placeholders if the bib isn’t ready
- end with “what this section enables next”

If the user wants LaTeX later:
- draft in Markdown first
- then convert to LaTeX once the content stabilizes

### Step 6 — Revision loop
Run at least one structured revision:
- coherence + story arc
- citation integrity (no uncited claims)
- scope control (remove novelty dilution)
- venue compliance (page limit, anonymization)

## Resources

### references/
- `interview.md` — interview rounds + exact questions
- `research-to-outline.md` — how to turn research into an evidence-grounded outline
- `outline-template.md` — outline format that forces claims + evidence + evaluation
- `refinement-loop.md` — progressive disclosure refinement rules
- `quality-gates.md` — gates/checklists to block premature drafting
