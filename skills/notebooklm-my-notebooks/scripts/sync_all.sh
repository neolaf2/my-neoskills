#!/usr/bin/env bash
# sync_all.sh — Sync ALL NotebookLM notebooks into the unified repo.
#
# Usage:
#   sync_all.sh [--commit] [--push]
#
# Environment:
#   NOTEBOOKLM_REPO      GitHub repo (default: neolaf2/my-notebooklm)
#   NOTEBOOKLM_BASE_DIR  Local clone directory (default: ~/notebooklm-archive)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="${NOTEBOOKLM_REPO:-neolaf2/my-notebooklm}"
BASE_DIR="${NOTEBOOKLM_BASE_DIR:-$HOME/notebooklm-archive}"
DO_COMMIT=false
DO_PUSH=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --commit) DO_COMMIT=true; shift ;;
    --push)   DO_COMMIT=true; DO_PUSH=true; shift ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

# ── Prereq checks ────────────────────────────────────────────────────────────
command -v notebooklm >/dev/null 2>&1 || { echo "Error: notebooklm CLI not found." >&2; exit 1; }
command -v jq >/dev/null 2>&1 || { echo "Error: jq not found." >&2; exit 1; }

# ── Fetch notebook list ──────────────────────────────────────────────────────
echo "=== Fetching all notebooks ==="
NOTEBOOKS_JSON=$(notebooklm list --json 2>/dev/null)
COUNT=$(echo "$NOTEBOOKS_JSON" | jq '.notebooks | length')
echo "Found $COUNT notebooks."

if [[ "$COUNT" -eq 0 ]]; then
  echo "No notebooks to sync."
  exit 0
fi

# ── Sync each notebook ───────────────────────────────────────────────────────
SYNCED=0
FAILED=0

echo "$NOTEBOOKS_JSON" | jq -r '.notebooks[] | "\(.id)\t\(.title)"' | while IFS=$'\t' read -r NB_ID NB_TITLE; do
  echo ""
  echo "--- [$((SYNCED + 1))/$COUNT] $NB_TITLE ($NB_ID) ---"
  if "$SCRIPT_DIR/sync_notebook.sh" --notebook "$NB_ID" --title "$NB_TITLE" 2>&1; then
    SYNCED=$((SYNCED + 1))
  else
    echo "Warning: failed to sync $NB_ID ($NB_TITLE)" >&2
    FAILED=$((FAILED + 1))
  fi
done

# ── Update index ─────────────────────────────────────────────────────────────
echo ""
echo "=== Updating index ==="
"$SCRIPT_DIR/update_index.sh" 2>&1 || echo "Warning: index update failed" >&2

# ── Commit and push ──────────────────────────────────────────────────────────
if $DO_COMMIT && [[ -d "$BASE_DIR/.git" ]]; then
  cd "$BASE_DIR"
  git add -A
  if git diff --cached --quiet 2>/dev/null; then
    echo "No changes to commit."
  else
    TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    git commit -m "Sync all notebooks at $TIMESTAMP ($COUNT notebooks)"
    if $DO_PUSH; then
      echo "Pushing to $REPO..."
      git push -u origin main 2>/dev/null || git push 2>/dev/null || {
        echo "Warning: push failed." >&2
      }
    fi
  fi
fi

echo ""
echo "=== Sync complete ==="
