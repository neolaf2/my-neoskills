---
name: notebooklm-github-sync
description: 'Export/sync Google NotebookLM notebooks to local folders and keep them
  mirrored in GitHub repos. Use when the user asks to: download/export a NotebookLM
  notebook (sources, summary, artifacts like audio/video/slide deck/quiz/flashcards/mind-map/data-table/report),
  save it into a local subfolder, and then commit/push the folder to a corresponding
  GitHub repository using gh+git.'
version: 0.1.0
author: ''
tags:
- openclaw:downloaded
source: git
---

# NotebookLM → Local Folder → GitHub Sync

This skill syncs a NotebookLM notebook into a local folder and pushes it to a GitHub repository.

## Prereqs (one-time)

- GitHub CLI: `gh auth status` should succeed.
- Install NotebookLM CLI:
  - `python3 -m pip install --user "notebooklm-py[browser]"`
  - `playwright install chromium`
- Authenticate NotebookLM (opens browser):
  - `notebooklm login`

## Quick usage

Run the sync script (recommended):

```bash
scripts/sync_notebook.sh --notebook <NOTEBOOK_ID> --repo <owner/repo>
```

Common options:

- `--base <dir>`: base directory for exports (default: `~/notebooklm-sync`)
- `--folder <name>`: subfolder name (default: notebook id)
- `--create-repo`: create repo if missing (default: on)
- `--private/--public`: repo visibility when creating (default: private)
- `--download-all`: download all artifacts (default: on)

## What gets exported

Inside the notebook folder:

- `meta/status.json` (NotebookLM status/context)
- `summary.txt`
- `sources/source-list.txt`
- `sources/fulltext/<source_id>.txt` (best-effort)
- `artifacts/` (best-effort, downloaded via NotebookLM CLI)
  - audio, video, slide-deck, infographic, report, mind-map, data-table, quiz, flashcards

## Notes

- This uses *unofficial* NotebookLM APIs via `notebooklm-py`.
- If downloads fail due to auth or rate limits, re-run `notebooklm auth check --test` and/or `notebooklm login`.
- If there are no git changes, the script will skip commit.
