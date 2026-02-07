#!/usr/bin/env bash
# sync_notebook.sh — Export a NotebookLM notebook to a local folder and push to GitHub.
#
# Usage:
#   sync_notebook.sh --notebook <NOTEBOOK_ID> --repo <owner/repo> [OPTIONS]
#
# Options:
#   --notebook ID     NotebookLM notebook ID (required)
#   --repo OWNER/REPO GitHub repo (required)
#   --base DIR        Base directory for exports (default: ~/notebooklm-sync)
#   --folder NAME     Subfolder name (default: notebook id)
#   --create-repo     Create repo if missing (default: on)
#   --no-create-repo  Don't create repo if missing
#   --private         Repo visibility when creating (default)
#   --public          Make repo public when creating
#   --download-all    Download all artifacts (default: on)
#   --no-download     Skip artifact downloads

set -euo pipefail

# ── Defaults ──────────────────────────────────────────────────────────────────
NOTEBOOK_ID=""
REPO=""
BASE_DIR="$HOME/notebooklm-sync"
FOLDER=""
CREATE_REPO=true
VISIBILITY="--private"
DOWNLOAD_ALL=true

# ── Parse args ────────────────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
  case "$1" in
    --notebook)     NOTEBOOK_ID="$2"; shift 2 ;;
    --repo)         REPO="$2"; shift 2 ;;
    --base)         BASE_DIR="$2"; shift 2 ;;
    --folder)       FOLDER="$2"; shift 2 ;;
    --create-repo)  CREATE_REPO=true; shift ;;
    --no-create-repo) CREATE_REPO=false; shift ;;
    --private)      VISIBILITY="--private"; shift ;;
    --public)       VISIBILITY="--public"; shift ;;
    --download-all) DOWNLOAD_ALL=true; shift ;;
    --no-download)  DOWNLOAD_ALL=false; shift ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

if [[ -z "$NOTEBOOK_ID" || -z "$REPO" ]]; then
  echo "Error: --notebook and --repo are required." >&2
  echo "Usage: sync_notebook.sh --notebook <ID> --repo <owner/repo>" >&2
  exit 1
fi

# ── Prereq checks ────────────────────────────────────────────────────────────
command -v notebooklm >/dev/null 2>&1 || { echo "Error: notebooklm CLI not found. Install with: pip install notebooklm-py" >&2; exit 1; }
command -v gh >/dev/null 2>&1 || { echo "Error: gh CLI not found. Install from https://cli.github.com" >&2; exit 1; }
command -v jq >/dev/null 2>&1 || { echo "Error: jq not found. Install with: brew install jq" >&2; exit 1; }

# ── Resolve folder name ──────────────────────────────────────────────────────
if [[ -z "$FOLDER" ]]; then
  FOLDER="$NOTEBOOK_ID"
fi
DEST="$BASE_DIR/$FOLDER"
mkdir -p "$DEST"

echo "=== Syncing notebook $NOTEBOOK_ID → $DEST ==="

# ── Ensure GitHub repo exists ─────────────────────────────────────────────────
if ! gh repo view "$REPO" >/dev/null 2>&1; then
  if $CREATE_REPO; then
    echo "Creating GitHub repo: $REPO ($VISIBILITY)"
    gh repo create "$REPO" "$VISIBILITY" --description "NotebookLM export" || {
      echo "Warning: failed to create repo $REPO" >&2
    }
  else
    echo "Error: repo $REPO does not exist and --no-create-repo is set." >&2
    exit 1
  fi
fi

# ── Init git in dest if needed ────────────────────────────────────────────────
if [[ ! -d "$DEST/.git" ]]; then
  git -C "$DEST" init -b main
  git -C "$DEST" remote add origin "https://github.com/$REPO.git" 2>/dev/null || true
fi

# ── Export notebook metadata ──────────────────────────────────────────────────
mkdir -p "$DEST/meta"

echo "Fetching notebook status..."
notebooklm status --notebook "$NOTEBOOK_ID" --json 2>/dev/null > "$DEST/meta/status.json" || {
  # Fallback: set context and get status
  notebooklm use "$NOTEBOOK_ID" 2>/dev/null
  notebooklm status --json 2>/dev/null > "$DEST/meta/status.json" || echo '{}' > "$DEST/meta/status.json"
}

echo "Fetching summary..."
notebooklm summary --notebook "$NOTEBOOK_ID" 2>/dev/null > "$DEST/summary.txt" || {
  notebooklm summary 2>/dev/null > "$DEST/summary.txt" || echo "(no summary available)" > "$DEST/summary.txt"
}

# ── Export sources ────────────────────────────────────────────────────────────
mkdir -p "$DEST/sources" "$DEST/sources/fulltext"

echo "Listing sources..."
notebooklm source list -n "$NOTEBOOK_ID" --json 2>/dev/null > "$DEST/sources/source-list.json" || {
  notebooklm use "$NOTEBOOK_ID" 2>/dev/null
  notebooklm source list --json 2>/dev/null > "$DEST/sources/source-list.json" || echo '{"sources":[]}' > "$DEST/sources/source-list.json"
}

# Also create a human-readable source list
jq -r '.sources[] | "\(.id)\t\(.title // "untitled")\t\(.status // "unknown")"' "$DEST/sources/source-list.json" 2>/dev/null > "$DEST/sources/source-list.txt" || true

# Fetch fulltext for each source (best-effort)
echo "Fetching source fulltexts (best-effort)..."
jq -r '.sources[].id' "$DEST/sources/source-list.json" 2>/dev/null | while read -r src_id; do
  if [[ -n "$src_id" ]]; then
    notebooklm source fulltext "$src_id" -n "$NOTEBOOK_ID" 2>/dev/null > "$DEST/sources/fulltext/${src_id}.txt" || true
  fi
done

# ── Download artifacts (best-effort) ─────────────────────────────────────────
if $DOWNLOAD_ALL; then
  mkdir -p "$DEST/artifacts"
  echo "Downloading artifacts (best-effort)..."

  ARTIFACT_TYPES=("audio" "video" "slide-deck" "infographic" "report" "mind-map" "data-table" "quiz" "flashcards")
  ARTIFACT_EXTS=("mp3" "mp4" "pdf" "png" "md" "json" "csv" "json" "json")

  for i in "${!ARTIFACT_TYPES[@]}"; do
    TYPE="${ARTIFACT_TYPES[$i]}"
    EXT="${ARTIFACT_EXTS[$i]}"
    notebooklm download "$TYPE" "$DEST/artifacts/${TYPE}.${EXT}" -n "$NOTEBOOK_ID" 2>/dev/null && \
      echo "  Downloaded: $TYPE" || true
  done
fi

# ── Git commit and push ──────────────────────────────────────────────────────
echo "Committing changes..."
cd "$DEST"
git add -A

if git diff --cached --quiet 2>/dev/null; then
  echo "No changes to commit."
else
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  git commit -m "Sync notebook $NOTEBOOK_ID at $TIMESTAMP"
  echo "Pushing to $REPO..."
  git push -u origin main 2>/dev/null || git push -u origin main --force 2>/dev/null || {
    echo "Warning: push failed. You may need to pull first or check repo permissions." >&2
  }
fi

echo "=== Done: $DEST ==="
