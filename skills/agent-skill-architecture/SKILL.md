---
name: agent-skill-architecture
description: "Design and maintain a skills hierarchy for multiple agent types (personal\
  \ assistant, task/product-focused agents, and agents serving other people). Use\
  \ to propose a repo structure, define skill \u201Cbundles\u201D (manifests) per\
  \ agent, and generate/apply symlink-based skill sets so different agent frameworks\
  \ can discover the right skills consistently."
version: 0.1.0
author: ''
tags:
- myskills:custom
source: git
---

# agent-skill-architecture

This skill helps you manage **one shared skill hub** (`~/clawd/mySkills`) while supporting multiple **agent types** with different skill subsets.

## Core idea

- Keep **canonical skills** in the hub (this repo).
- Define **agent manifests** that list the skills each agent type should see.
- Use **symlinks** to expose a manifest to frameworks (`~/.openclaw/skills`, `~/.clawdbot/skills`, `~/.claude/skills`, etc.).

## Proposed hierarchy (in this repo)

- `official/` — vendor/built-in skills (read-only mirror)
- `downloaded/` — third-party skills you pulled in
- `custom/` — your own skills and forks
- `metadata/`
  - `inventory/` — machine scans (from skills-inventory-manager)
  - `registry/` — tracking + provenance
  - `agents/` — **agent manifests** (skill bundles)

## Agent types

1) **Personal agent** (your daily assistant)
- Focus: calendar, notes, comms, triage, memory
- Needs broad but safe tooling (email, reminders, messaging, docs)

2) **Task / product-focused agents**
- Focus: domain pipelines (IEEE, standards, academic papers, business plans)
- Needs deep domain skills + automation scripts

3) **Serve-other-people agents**
- Focus: external-facing ops (website, workgroup pages, info collection)
- Needs reliability, audit logs, minimal permissions, strong templates

## Generate manifests (recommended starting point)

```bash
python3 scripts/build_manifests.py \
  --hub ~/clawd/mySkills \
  --outdir ~/clawd/mySkills/metadata/agents
```

This creates:
- `metadata/agents/personal.json`
- `metadata/agents/task.json`
- `metadata/agents/service.json`

You can edit the JSON lists by hand.

## Apply a manifest (symlink skill set)

Dry run:

```bash
bash scripts/apply_manifest.sh --manifest metadata/agents/personal.json --target ~/.openclaw/skills --dry-run
```

Apply:

```bash
bash scripts/apply_manifest.sh --manifest metadata/agents/personal.json --target ~/.openclaw/skills
```

## How to evolve this

- Add tags per skill in `metadata/registry/skills-registry.json` (e.g., domains, risk level, maturity).
- Update `build_manifests.py` to build bundles based on tags rather than hardcoded lists.

See `references/taxonomy.md` for a suggested tagging model.
