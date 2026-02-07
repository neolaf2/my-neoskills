#!/usr/bin/env bash
# update_index.sh — Regenerate the top-level index.md from synced notebook data.
#
# Usage:
#   update_index.sh
#
# Environment:
#   NOTEBOOKLM_BASE_DIR  Local repo directory (default: ~/notebooklm-archive)

set -euo pipefail

BASE_DIR="${NOTEBOOKLM_BASE_DIR:-$HOME/notebooklm-archive}"
NOTEBOOKS_DIR="$BASE_DIR/notebooks"
INDEX_FILE="$BASE_DIR/index.md"

command -v jq >/dev/null 2>&1 || { echo "Error: jq not found." >&2; exit 1; }

if [[ ! -d "$NOTEBOOKS_DIR" ]]; then
  echo "No notebooks directory found at $NOTEBOOKS_DIR" >&2
  exit 1
fi

echo "Generating index from $NOTEBOOKS_DIR..."

# ── Build index.md ───────────────────────────────────────────────────────────
{
  echo "# NotebookLM Archive Index"
  echo ""
  echo "| # | Title | ID | Created | Sources | Folder |"
  echo "|---|-------|-----|---------|---------|--------|"

  IDX=0
  for NBDIR in "$NOTEBOOKS_DIR"/*/; do
    [[ -d "$NBDIR" ]] || continue
    FOLDER=$(basename "$NBDIR")
    META="$NBDIR/meta/notebook.json"

    if [[ -f "$META" ]]; then
      TITLE=$(jq -r '.title // "untitled"' "$META" 2>/dev/null || echo "untitled")
      NB_ID=$(jq -r '.id // "?"' "$META" 2>/dev/null || echo "?")
      CREATED=$(jq -r '.created_at // "?"' "$META" 2>/dev/null || echo "?")
    else
      TITLE="$FOLDER"
      NB_ID="?"
      CREATED="?"
    fi

    # Source count from source-list.json
    SRC_LIST="$NBDIR/sources/source-list.json"
    if [[ -f "$SRC_LIST" ]]; then
      SRC_COUNT=$(jq '.sources | length' "$SRC_LIST" 2>/dev/null || echo "0")
    else
      SRC_COUNT="?"
    fi

    IDX=$((IDX + 1))
    # Truncate ID for display
    SHORT_ID="${NB_ID:0:8}"
    echo "| $IDX | $TITLE | \`${SHORT_ID}...\` | $CREATED | $SRC_COUNT | [$FOLDER](notebooks/$FOLDER/) |"
  done

  echo ""
  echo "_Updated: $(date -u +"%Y-%m-%dT%H:%M:%SZ")_"
} > "$INDEX_FILE"

echo "Wrote $INDEX_FILE ($IDX notebooks)"
