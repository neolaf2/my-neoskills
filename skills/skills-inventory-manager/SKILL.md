---
name: skills-inventory-manager
description: "Scan the local machine for skills across agent frameworks (OpenClaw/Clawdbot,\
  \ Claude Desktop/Cowork, Claude Code, OpenCode) and build a unified inventory with\
  \ dependency/requirements metadata. Use to (1) generate/update a machine-level skill\
  \ inventory JSON/Markdown, (2) normalize skills into a shared \u201Cskill hub\u201D\
  \ directory, and (3) create symlinks so multiple agent frameworks can discover the\
  \ same skills."
version: 0.1.0
author: ''
tags:
- myskills:custom
source: git
---

# skills-inventory-manager

Unify skills across frameworks by:
1) scanning known skill roots
2) producing an inventory (JSON + optional Markdown)
3) optionally creating symlinks from each framework into a shared hub directory

## Conventions

- **Skill hub** (recommended): `~/clawd/mySkills` (this repo)
- **Canonical skill folders** live under:
  - `custom/`
  - `downloaded/`
  - `official/*/`

Frameworks should symlink into the hub instead of copying.

## 1) Generate inventory

```bash
python3 scripts/scan_skills.py --root ~/clawd/mySkills --out ~/clawd/mySkills/machine-inventory.json
```

Optional Markdown report:

```bash
python3 scripts/scan_skills.py --root ~/clawd/mySkills --out ~/clawd/mySkills/machine-inventory.json --md ~/clawd/mySkills/machine-inventory.md
```

## 2) Link hub skills into frameworks (symlinks)

Dry-run first:

```bash
bash scripts/link_frameworks.sh --hub ~/clawd/mySkills --dry-run
```

Apply:

```bash
bash scripts/link_frameworks.sh --hub ~/clawd/mySkills
```

Targets (best-effort; script skips missing dirs):
- OpenClaw: `~/.openclaw/skills/`
- Clawdbot: `~/.clawdbot/skills/`
- Claude Desktop/Cowork: `~/.claude/skills/`

## Requirements metadata (how it’s inferred)

The inventory records per-skill signals:
- python/node/shell presence
- artifacts (`requirements.txt`, `pyproject.toml`, `package.json`)
- `needs_network`: heuristic (mentions curl/http in scripts)

## Tracking metadata (timestamps + origin)

The scanner maintains a lightweight registry at:
- `metadata/registry/skills-registry.json`

It records per-skill:
- `created_at` (first time seen)
- `updated_at` (last scan)
- `origin_source` + `origin_path` (best-effort)

For details, see `references/schema.md`.
