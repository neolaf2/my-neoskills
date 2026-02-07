---
name: skill-discovery
description: This skill should be used when searching for, discovering, or browsing
  skills for Claude Code. It searches multiple sources including SkillsMP marketplace,
  GitHub repositories, Anthropic official skills, and locally installed skills to
  find skills for specific tasks or domains.
version: 0.1.0
author: ''
tags:
- openclaw:downloaded
source: target
---

# Skill Discovery

This skill provides a comprehensive workflow for discovering Claude Code skills across multiple sources.

## When to Use This Skill

- Finding skills for a specific task type (e.g., "PDF editing", "data analysis", "git workflows")
- Browsing available skills by category
- Checking what skills are already installed locally
- Comparing skills from different sources
- Getting installation instructions for discovered skills

## Skill Sources

This skill searches the following sources (see `references/sources.md` for detailed information):

| Source | Type | Description |
|--------|------|-------------|
| **SkillsMP** | Marketplace | 71,000+ skills with search, filtering, and quality indicators |
| **Anthropic Official** | GitHub | Production-ready skills from Anthropic |
| **davila7/claude-code-templates** | GitHub | Community templates organized by category |
| **awesome-claude-skills** | GitHub | Curated list of community skills |
| **Local Skills** | Filesystem | Skills installed in `~/.claude/skills/` |

## Discovery Workflow

### Step 1: Clarify the Search

To begin discovery, determine:
1. **Task type**: What kind of task needs a skill? (e.g., "document processing", "code review", "API integration")
2. **Specificity**: Is a general category sufficient, or is a specific tool needed? (e.g., "PDF" vs "rotate PDF pages")
3. **Quality requirements**: Does the skill need to be production-ready, or is experimental acceptable?

### Step 2: Search Multiple Sources

Execute searches across sources based on the query type:

#### For Broad Category Searches
1. Search SkillsMP categories at `https://skillsmp.com/categories`
2. Check Anthropic official skills at `https://github.com/anthropics/skills`
3. Browse davila7 templates by category

#### For Specific Task Searches
1. Use WebSearch: `site:skillsmp.com "<task keyword>"`
2. Use WebSearch: `site:github.com claude code skill "<task keyword>"`
3. Search awesome-claude-skills curated list

#### For Local Skills
1. List installed skills: `ls ~/.claude/skills/`
2. Search skill descriptions: `grep -r "description:" ~/.claude/skills/*/SKILL.md`

### Step 3: Evaluate Results

For each discovered skill, assess:

| Criterion | How to Check |
|-----------|--------------|
| **Quality** | Stars on GitHub, quality indicators on SkillsMP (minimum 2 stars) |
| **Maintenance** | Last commit date, open issues |
| **Compatibility** | Uses standard SKILL.md format |
| **Documentation** | Clear description, usage examples |
| **Dependencies** | Required tools, scripts, or assets |

### Step 4: Present Results

Format discovery results as:

```
## Discovered Skills for "<query>"

### From SkillsMP
- **skill-name** - Description (★ stars)
  - URL: https://skillsmp.com/skill/...
  - Category: <category>

### From Anthropic Official
- **skill-name** - Description
  - URL: https://github.com/anthropics/skills/...

### From Community Repositories
- **skill-name** - Description
  - Source: <repo-name>
  - URL: <github-url>

### Already Installed Locally
- **skill-name** - Description
  - Path: ~/.claude/skills/<skill-name>/
```

### Step 5: Installation Guidance

To install a discovered skill:

```bash
# For GitHub-hosted skills
git clone <repo-url> /tmp/skill-temp
cp -r /tmp/skill-temp/<skill-path> ~/.claude/skills/

# Or download directly
curl -L <raw-skill-url> -o ~/.claude/skills/<skill-name>/SKILL.md
```

After installation, verify the skill:
1. Check SKILL.md exists and has valid frontmatter
2. Verify any required scripts are executable
3. Test the skill triggers correctly

## Quick Search Commands

For rapid discovery, use these search patterns:

```bash
# Search SkillsMP (via web)
WebSearch: "site:skillsmp.com <keyword>"

# Search GitHub skills
WebSearch: "github claude code skill <keyword>"

# Search local skills
grep -l "<keyword>" ~/.claude/skills/*/SKILL.md

# List all local skills with descriptions
for f in ~/.claude/skills/*/SKILL.md; do
  echo "=== $(dirname $f | xargs basename) ==="
  grep -A1 "^description:" "$f" | head -2
done
```

## Category Reference

Common skill categories (see `references/sources.md` for full list):

- **Development**: Code review, testing, debugging, git workflows
- **Document Processing**: PDF, DOCX, PPTX, XLSX manipulation
- **Creative & Design**: Image editing, UI design, branding
- **Data & Analytics**: Database queries, data visualization, reporting
- **Productivity**: Task management, automation, scheduling
- **Scientific**: Research, citations, academic writing
- **Enterprise**: Communication, compliance, security
