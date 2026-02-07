---
name: notebooklm-my-notebooks
description: 'Unified NotebookLM archive + GitHub sync. Use to: (1) maintain an indexed
  local cache of NotebookLM notebooks, (2) export any NotebookLM notebook (sources
  + artifacts) into a standardized folder layout, and (3) sync everything into a single
  GitHub repository with per-notebook overview.md and a top-level index table.'
version: 0.1.0
author: ''
tags:
- openclaw:downloaded
source: git
---

# My NotebookLM (Unified Repo)

This skill keeps **all** of your NotebookLM content in **one** GitHub repo.

## Repo layout

- `notebooks/`
  - `<slug-or-id>/`
    - `meta/status.json`
    - `meta/notebook.json` (from list)
    - `overview.md` (generated)
    - `summary.txt`
    - `sources/`
      - `source-list.json`
      - `fulltext/<source_id>.txt` (best-effort)
      - `guides/<source_id>.json` (best-effort)
    - `artifacts/` (best-effort downloads)
- `index.md` (table: id, title, created_at, folder, size)
- `scripts/`
  - `sync_notebook.sh`, `sync_all.sh`, `update_index.sh`
  - `vendor/notebooklm-py/` (a snapshot of tooling source)

## Prereqs

- `notebooklm` CLI installed and authenticated:
  - `notebooklm login`
- `gh auth status` works.

## Configure

Set the destination GitHub repo (defaults shown):

```bash
export NOTEBOOKLM_REPO="neolaf2/my-notebooklm"
export NOTEBOOKLM_BASE_DIR="$HOME/notebooklm-archive"   # optional local scratch
```

## Sync a single notebook

```bash
scripts/sync_notebook.sh --notebook <NOTEBOOK_ID>
```

## Sync all notebooks

```bash
scripts/sync_all.sh
```

## Update index only

```bash
scripts/update_index.sh
```

## Notes

- Folder naming: prefers a short slug from title (no spaces), falls back to id.
- Artifact downloads are best-effort; missing artifact types are normal.
- `scripts/vendor/notebooklm-py/` is a **snapshot** copy (not a submodule).
