---
name: setup-permissions
description: Configure Claude Code permissions for a project by creating or updating
  .claude/settings.json. This skill should be used when the user wants to set up auto-approval
  rules, configure permission levels, or stop clicking "approve" repeatedly. Triggers
  on phrases like "setup permissions", "configure permissions", "auto-approve", "allow
  commands", or "permission settings".
version: 0.1.0
author: ''
tags:
- claude:local
---

# Setup Permissions

## Overview

This skill configures Claude Code permissions for the current project by creating or updating `.claude/settings.json`. It eliminates repetitive approval clicking by pre-authorizing safe commands while protecting sensitive files.

## Workflow

### Step 1: Detect Project Type

Examine the project to determine the appropriate permission patterns:

1. Check for `package.json` → Node.js/npm project
2. Check for `pyproject.toml` or `uv.lock` → Python/uv project
3. Check for `Cargo.toml` → Rust project
4. Check for `go.mod` → Go project
5. Check for `Makefile` → Make-based project

### Step 2: Ask Permission Level

Use AskUserQuestion to ask:

**Question:** "What permission level would you like for this project?"

| Option | Description |
|--------|-------------|
| **Permissive** | Auto-approve most commands including builds, tests, git operations, and file operations. Best for trusted personal projects. |
| **Balanced (Recommended)** | Auto-approve common dev commands (build, test, lint) and file operations. Ask for git push and destructive commands. |
| **Restrictive** | Only auto-approve file read/edit. Ask for all bash commands. Best for sensitive or shared projects. |
| **Custom** | Let me specify exactly which commands to allow/deny. |

### Step 3: Generate Configuration

Based on the permission level and detected project type, generate the appropriate `.claude/settings.json`.

#### Permission Patterns by Project Type

**Node.js/npm projects:**
```json
"Bash(npm run *)",
"Bash(npm install)",
"Bash(npm test)",
"Bash(npx *)"
```

**Python/uv projects:**
```json
"Bash(uv run *)",
"Bash(uv sync)",
"Bash(uv add *)",
"Bash(pytest *)",
"Bash(python *)"
```

**Rust projects:**
```json
"Bash(cargo build *)",
"Bash(cargo test *)",
"Bash(cargo run *)",
"Bash(cargo clippy *)"
```

**Go projects:**
```json
"Bash(go build *)",
"Bash(go test *)",
"Bash(go run *)",
"Bash(go mod *)"
```

**Git operations (all projects):**
```json
"Bash(git status)",
"Bash(git diff *)",
"Bash(git log *)",
"Bash(git branch *)",
"Bash(git checkout *)",
"Bash(git add *)",
"Bash(git commit *)",
"Bash(git fetch *)",
"Bash(git pull *)"
```

#### Always Protect These Files

Regardless of permission level, ALWAYS deny access to:
```json
"deny": [
  "Read(./.env)",
  "Read(./.env.*)",
  "Read(./.env.local)",
  "Read(./secrets/**)",
  "Read(./.aws/**)",
  "Read(./.ssh/**)",
  "Read(./credentials*)",
  "Read(./**/credentials*)",
  "Read(./**/*.pem)",
  "Read(./**/*.key)"
]
```

### Step 4: Configuration Templates

#### Permissive Configuration
```json
{
  "permissions": {
    "defaultMode": "acceptEdits",
    "allow": [
      "Bash",
      "Read",
      "Edit",
      "Write",
      "WebFetch",
      "Task"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(./.aws/**)"
    ]
  }
}
```

#### Balanced Configuration (Recommended)
```json
{
  "permissions": {
    "defaultMode": "acceptEdits",
    "allow": [
      "<project-specific-commands>",
      "Bash(git status)",
      "Bash(git diff *)",
      "Bash(git log *)",
      "Bash(git branch *)",
      "Bash(git add *)",
      "Bash(git commit *)",
      "Bash(git fetch *)",
      "Bash(git pull *)",
      "Bash(ls *)",
      "Bash(cat *)",
      "Bash(head *)",
      "Bash(tail *)",
      "Bash(wc *)",
      "Bash(mkdir *)",
      "Read",
      "Edit",
      "Write",
      "Task"
    ],
    "ask": [
      "Bash(git push *)",
      "Bash(rm *)",
      "Bash(mv *)",
      "WebFetch"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(./.aws/**)"
    ]
  }
}
```

#### Restrictive Configuration
```json
{
  "permissions": {
    "defaultMode": "default",
    "allow": [
      "Read",
      "Edit"
    ],
    "ask": [
      "Bash",
      "Write",
      "WebFetch",
      "Task"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(./.aws/**)"
    ]
  }
}
```

### Step 5: Create or Update Settings

1. Check if `.claude/` directory exists; create if not
2. Check if `.claude/settings.json` exists
3. If exists, read current settings and merge (preserve existing rules, add new ones)
4. If not exists, create new file with generated configuration
5. Also add `.claude/settings.local.json` to `.gitignore` if not already present

### Step 6: Confirm and Explain

After creating the configuration, explain to the user:

1. What permission level was applied
2. Which commands are now auto-approved
3. Which commands still require approval
4. How to modify permissions later (edit `.claude/settings.json` or use `/permissions`)

## Custom Permission Mode

If the user selects "Custom", use AskUserQuestion with multiSelect to ask:

**Question:** "Which tool categories should be auto-approved?"

Options:
- File operations (Read, Edit, Write)
- Build commands (npm/uv/cargo build)
- Test commands (npm/uv/cargo test)
- Git read operations (status, diff, log)
- Git write operations (add, commit)
- Git remote operations (push, pull, fetch)
- Web fetching (WebFetch)
- Subagents (Task)

Then generate a custom configuration based on selections.

## Notes

- Settings in `.claude/settings.json` are shared with the team (committed to git)
- For personal overrides, use `.claude/settings.local.json` (should be gitignored)
- Use `/permissions` command anytime to view current permission rules
- Permission precedence: Local > Project > User (`~/.claude/settings.json`)
