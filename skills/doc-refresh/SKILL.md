---
name: doc-refresh
description: Auto-generate agent documentation from README.md and update web routes
  (/about, /help) to reflect current content. Use when deploying the agent, when README.md
  is updated, or when asked to refresh documentation.
version: 0.1.0
author: ''
tags:
- claude:local
---

# Documentation Refresh Skill

Auto-generate agent documentation from README.md and synchronize it with the agent's web routes and command responses.

## Overview

Parse README.md, extract key sections, and regenerate:
1. `/about` command handler response
2. `/help` command handler response
3. Static HTML content for web channel documentation pages

This ensures the agent self-documents based on the canonical README.md source, keeping documentation in sync automatically.

## When to Use

Trigger this skill when user says:
- "update documentation" / "refresh docs"
- "sync README to routes"
- "regenerate agent docs"
- "update the /about page"
- During deployment (can be automated)
- After README.md is edited

## Workflow

### 1. Parse README.md

Use `scripts/parse_readme.py` to extract sections from README.md:

```bash
python .claude/skills/doc-refresh/scripts/parse_readme.py \
  README.md --output /tmp/readme_parsed.json
```

Extracts:
- Title and description
- Features list
- Quick start instructions
- Architecture overview
- API endpoints/commands
- Configuration options

### 2. Update Gateway Command Handlers

Use `scripts/update_routes.py` to regenerate command handler code:

```bash
python .claude/skills/doc-refresh/scripts/update_routes.py \
  --parsed /tmp/readme_parsed.json \
  --gateway src/ieee3394_agent/core/gateway.py
```

Updates methods between AUTO-GENERATED markers:
- `_cmd_about()` - README about section
- `_cmd_help()` - README quick start + command list

### 3. Generate Static Web Content

Use `scripts/generate_web_content.py` to create HTML pages:

```bash
python .claude/skills/doc-refresh/scripts/generate_web_content.py \
  --parsed /tmp/readme_parsed.json \
  --output-dir static/
```

Generates:
- `static/about.html` - About page
- `static/docs/index.html` - Documentation landing

### 4. Verify and Restart

```bash
# Test syntax
python -m py_compile src/ieee3394_agent/core/gateway.py

# Test routes
python -m ieee3394_agent --channel cli
>>> /about
>>> /help
```

## Implementation Details

### README Structure Expected

See `references/template_structure.md` for expected README format.

Required sections:
- `# Title` - Agent name
- `## About` / `## Overview` - Description
- `## Features` - Bullet list of capabilities
- `## Quick Start` - Getting started guide
- `## Architecture` - System design overview
- `## Commands` / `## API` - Available commands

### Safe Update Mechanism

Scripts use markers to identify regeneration zones:

```python
async def _cmd_about(self, message, session):
    """Handle /about command"""
    # BEGIN AUTO-GENERATED CONTENT - DO NOT EDIT
    about_text = """
    [Generated from README.md]
    """
    # END AUTO-GENERATED CONTENT
    return P3394Message.text(about_text, ...)
```

Only content between markers is replaced. Backup created automatically.

### HTML Template System

Uses Jinja2 templates in `assets/`:
- `assets/about_template.html` - About page template
- `assets/help_template.html` - Help page template

Templates receive parsed README data and render to static HTML.

## Quick Start Example

**User request:** "Update the agent documentation from README"

**Execution:**

```bash
# Step 1: Parse
python .claude/skills/doc-refresh/scripts/parse_readme.py \
  README.md --output /tmp/readme_parsed.json

# Step 2: Update gateway
python .claude/skills/doc-refresh/scripts/update_routes.py \
  --parsed /tmp/readme_parsed.json \
  --gateway src/ieee3394_agent/core/gateway.py

# Step 3: Generate web content
python .claude/skills/doc-refresh/scripts/generate_web_content.py \
  --parsed /tmp/readme_parsed.json \
  --output-dir static/

# Step 4: Verify
python -m ieee3394_agent --channel cli
>>> /about  # Should show updated content
```

## Automation

Add to deployment pipeline (`.github/workflows/deploy.yml`):

```yaml
- name: Refresh Documentation
  run: |
    python .claude/skills/doc-refresh/scripts/parse_readme.py \
      README.md --output /tmp/readme_parsed.json
    python .claude/skills/doc-refresh/scripts/update_routes.py \
      --parsed /tmp/readme_parsed.json \
      --gateway src/ieee3394_agent/core/gateway.py
    python .claude/skills/doc-refresh/scripts/generate_web_content.py \
      --parsed /tmp/readme_parsed.json \
      --output-dir static/
```

Or as pre-commit hook:

```bash
#!/bin/bash
# .git/hooks/pre-commit
if git diff --cached --name-only | grep -q "README.md"; then
  echo "README.md changed, refreshing docs..."
  python .claude/skills/doc-refresh/scripts/parse_readme.py README.md --output /tmp/readme_parsed.json
  python .claude/skills/doc-refresh/scripts/update_routes.py --parsed /tmp/readme_parsed.json --gateway src/ieee3394_agent/core/gateway.py
  git add src/ieee3394_agent/core/gateway.py static/
fi
```

## Error Handling

If scripts fail:

1. **README format issue**: Check that README has required sections
2. **Missing markers**: Add AUTO-GENERATED markers to gateway.py command methods
3. **File permissions**: Ensure scripts are executable and files writable
4. **Backup recovery**: Restore from `.bak` files if generated code has errors

Logs written to `/tmp/doc-refresh.log`.

## Resources

### scripts/
- `parse_readme.py` - Extract structured data from README.md
- `update_routes.py` - Update gateway command handlers
- `generate_web_content.py` - Generate static HTML pages

### references/
- `template_structure.md` - Expected README structure and section mapping

### assets/
- `about_template.html` - Jinja2 template for /about page
- `help_template.html` - Jinja2 template for /help page
