#!/usr/bin/env bash
# update_index.sh — Refresh the local NotebookLM notebook index.
#
# Outputs:
#   ~/.openclaw/notebooklm/notebooks.json   — machine-readable JSON
#   ~/clawd/memory/notebooklm-notebooks.md  — human-readable memory snapshot
#
# Usage:
#   update_index.sh

set -euo pipefail

JSON_DIR="$HOME/.openclaw/notebooklm"
JSON_FILE="$JSON_DIR/notebooks.json"
MEMORY_DIR="$HOME/clawd/memory"
MEMORY_FILE="$MEMORY_DIR/notebooklm-notebooks.md"

# ── Prereq checks ────────────────────────────────────────────────────────────
command -v notebooklm >/dev/null 2>&1 || { echo "Error: notebooklm CLI not found." >&2; exit 1; }
command -v jq >/dev/null 2>&1 || { echo "Error: jq not found." >&2; exit 1; }

mkdir -p "$JSON_DIR" "$MEMORY_DIR"

# ── Fetch notebooks ──────────────────────────────────────────────────────────
echo "Fetching notebook list from NotebookLM..."
NOTEBOOKS_JSON=$(notebooklm list --json 2>/dev/null)

if [[ -z "$NOTEBOOKS_JSON" ]] || ! echo "$NOTEBOOKS_JSON" | jq empty 2>/dev/null; then
  echo "Error: failed to fetch notebooks or invalid JSON." >&2
  echo "Try: notebooklm login" >&2
  exit 1
fi

COUNT=$(echo "$NOTEBOOKS_JSON" | jq '.notebooks | length')
echo "Found $COUNT notebooks."

# ── Write JSON index ─────────────────────────────────────────────────────────
echo "$NOTEBOOKS_JSON" > "$JSON_FILE"
echo "Wrote $JSON_FILE"

# ── Write human-readable memory snapshot ─────────────────────────────────────
{
  echo "# NotebookLM Notebooks"
  echo ""
  echo "_Updated: $(date -u +"%Y-%m-%dT%H:%M:%SZ")_"
  echo ""
  echo "Total: $COUNT notebooks"
  echo ""
  echo "| # | Title | ID | Owner | Created |"
  echo "|---|-------|-----|-------|---------|"

  echo "$NOTEBOOKS_JSON" | jq -r '.notebooks[] | "\(.index)\t\(if .title == "" or .title == null then "untitled" else .title end)\t\(.id)\t\(.is_owner // false)\t\(.created_at // "?")"' | \
  while IFS=$'\t' read -r IDX TITLE NB_ID IS_OWNER CREATED; do
    SHORT_ID="${NB_ID:0:8}"
    OWNER_STR="yes"
    [[ "$IS_OWNER" == "false" ]] && OWNER_STR="shared"
    echo "| $IDX | $TITLE | \`${SHORT_ID}...\` | $OWNER_STR | $CREATED |"
  done
} > "$MEMORY_FILE"

echo "Wrote $MEMORY_FILE"
echo "=== Index updated ($COUNT notebooks) ==="
