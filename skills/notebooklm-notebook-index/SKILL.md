---
name: notebooklm-notebook-index
description: Maintain a local index of Google NotebookLM notebooks for later retrieval/distribution.
  Use when the user asks to list notebooks, cache notebook ids/titles locally, or
  update a memory/local database of notebooks for management workflows.
version: 0.1.0
author: ''
tags:
- openclaw:downloaded
source: git
---

# NotebookLM Notebook Index

Keep an up-to-date local index of all NotebookLM notebooks (id + title + timestamps when available).

## Prereqs

- `notebooklm` CLI installed and authenticated:
  - `notebooklm login`
- (Optional) `jq` for nicer JSON handling.

## Update the index

```bash
scripts/update_index.sh
```

Outputs:
- JSON index: `~/.openclaw/notebooklm/notebooks.json`
- Human-readable memory snapshot: `/Users/rich/clawd/memory/notebooklm-notebooks.md`

## Use the index

- Look up notebook IDs by title keywords (grep the markdown or query the JSON).
- Use IDs with the sync skill:
  - `notebooklm-github-sync/scripts/sync_notebook.sh --notebook <ID> --repo <owner/repo>`
