#!/usr/bin/env bash
# sync_notebook.sh — Export a single NotebookLM notebook into the unified repo layout.
#
# Usage:
#   sync_notebook.sh --notebook <NOTEBOOK_ID> [--title "Notebook Title"]
#
# Environment:
#   NOTEBOOKLM_REPO      GitHub repo (default: neolaf2/my-notebooklm)
#   NOTEBOOKLM_BASE_DIR  Local clone directory (default: ~/notebooklm-archive)

set -euo pipefail

# ── Defaults ──────────────────────────────────────────────────────────────────
NOTEBOOK_ID=""
TITLE=""
REPO="${NOTEBOOKLM_REPO:-neolaf2/my-notebooklm}"
BASE_DIR="${NOTEBOOKLM_BASE_DIR:-$HOME/notebooklm-archive}"

# ── Parse args ────────────────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
  case "$1" in
    --notebook) NOTEBOOK_ID="$2"; shift 2 ;;
    --title)    TITLE="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

if [[ -z "$NOTEBOOK_ID" ]]; then
  echo "Error: --notebook <ID> is required." >&2
  exit 1
fi

# ── Prereq checks ────────────────────────────────────────────────────────────
command -v notebooklm >/dev/null 2>&1 || { echo "Error: notebooklm CLI not found." >&2; exit 1; }
command -v gh >/dev/null 2>&1 || { echo "Error: gh CLI not found." >&2; exit 1; }
command -v jq >/dev/null 2>&1 || { echo "Error: jq not found." >&2; exit 1; }

# ── Ensure repo and local clone ───────────────────────────────────────────────
if [[ ! -d "$BASE_DIR/.git" ]]; then
  mkdir -p "$BASE_DIR"
  if ! gh repo view "$REPO" >/dev/null 2>&1; then
    echo "Creating repo $REPO..."
    gh repo create "$REPO" --private --description "NotebookLM unified archive"
  fi
  echo "Initializing local repo linked to $REPO..."
  git -C "$BASE_DIR" init -b main
  git -C "$BASE_DIR" remote add origin "git@github.com:$REPO.git" 2>/dev/null || true
fi

# ── Resolve slug ──────────────────────────────────────────────────────────────
slugify() {
  echo "$1" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/--*/-/g' | sed 's/^-//;s/-$//'
}

# If no title given, fetch from notebook list
if [[ -z "$TITLE" ]]; then
  TITLE=$(notebooklm list --json 2>/dev/null | jq -r --arg id "$NOTEBOOK_ID" '.notebooks[] | select(.id == $id) | .title' 2>/dev/null || echo "")
fi

if [[ -n "$TITLE" && "$TITLE" != "null" && "$TITLE" != "" ]]; then
  SLUG=$(slugify "$TITLE")
  # Truncate to 60 chars
  SLUG="${SLUG:0:60}"
else
  SLUG="$NOTEBOOK_ID"
fi

DEST="$BASE_DIR/notebooks/$SLUG"
mkdir -p "$DEST/meta" "$DEST/sources/fulltext" "$DEST/sources/guides" "$DEST/artifacts"

echo "=== Syncing notebook $NOTEBOOK_ID → notebooks/$SLUG ==="

# ── Notebook metadata ─────────────────────────────────────────────────────────
# Save notebook.json from list data
notebooklm list --json 2>/dev/null | jq --arg id "$NOTEBOOK_ID" '.notebooks[] | select(.id == $id)' > "$DEST/meta/notebook.json" 2>/dev/null || echo '{}' > "$DEST/meta/notebook.json"

# Status
notebooklm use "$NOTEBOOK_ID" 2>/dev/null
notebooklm status --json 2>/dev/null > "$DEST/meta/status.json" || echo '{}' > "$DEST/meta/status.json"

# Summary
echo "Fetching summary..."
notebooklm summary 2>/dev/null > "$DEST/summary.txt" || echo "(no summary available)" > "$DEST/summary.txt"

# ── Sources ───────────────────────────────────────────────────────────────────
echo "Listing sources..."
notebooklm source list --json 2>/dev/null > "$DEST/sources/source-list.json" || echo '{"sources":[]}' > "$DEST/sources/source-list.json"

# Fetch fulltext and guides for each source (best-effort)
echo "Fetching source details (best-effort)..."
jq -r '.sources[].id' "$DEST/sources/source-list.json" 2>/dev/null | while read -r src_id; do
  if [[ -n "$src_id" ]]; then
    notebooklm source fulltext "$src_id" 2>/dev/null > "$DEST/sources/fulltext/${src_id}.txt" || true
    notebooklm source guide "$src_id" --json 2>/dev/null > "$DEST/sources/guides/${src_id}.json" || true
  fi
done

# ── Artifacts (best-effort) ──────────────────────────────────────────────────
echo "Downloading artifacts (best-effort)..."
ARTIFACT_TYPES=("audio" "video" "slide-deck" "infographic" "report" "mind-map" "data-table" "quiz" "flashcards")
ARTIFACT_EXTS=("mp3" "mp4" "pdf" "png" "md" "json" "csv" "json" "json")

for i in "${!ARTIFACT_TYPES[@]}"; do
  TYPE="${ARTIFACT_TYPES[$i]}"
  EXT="${ARTIFACT_EXTS[$i]}"
  notebooklm download "$TYPE" "$DEST/artifacts/${TYPE}.${EXT}" 2>/dev/null && \
    echo "  Downloaded: $TYPE" || true
done

# ── Generate overview.md ─────────────────────────────────────────────────────
CREATED_AT=$(jq -r '.created_at // "unknown"' "$DEST/meta/notebook.json" 2>/dev/null || echo "unknown")
SOURCE_COUNT=$(jq -r '.sources | length' "$DEST/sources/source-list.json" 2>/dev/null || echo "0")
ARTIFACT_COUNT=$(ls -1 "$DEST/artifacts/" 2>/dev/null | wc -l | tr -d ' ')

cat > "$DEST/overview.md" << EOF
# ${TITLE:-$SLUG}

- **ID:** $NOTEBOOK_ID
- **Created:** $CREATED_AT
- **Sources:** $SOURCE_COUNT
- **Artifacts:** $ARTIFACT_COUNT

## Summary

$(cat "$DEST/summary.txt" 2>/dev/null || echo "(no summary)")

## Sources

$(jq -r '.sources[] | "- [\(.title // "untitled")] (id: \(.id), status: \(.status // "unknown"))"' "$DEST/sources/source-list.json" 2>/dev/null || echo "(none)")
EOF

echo "=== Done: notebooks/$SLUG ==="
