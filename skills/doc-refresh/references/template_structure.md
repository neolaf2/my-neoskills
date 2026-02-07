# Expected README.md Structure

This document describes the README structure expected by the doc-refresh skill.

## Required Sections

### Primary Title (H1)
```markdown
# Agent Name

Brief description paragraph here.
```

The parser extracts:
- **Title**: First H1 heading
- **Description**: Paragraph(s) between title and first H2

### About/Overview (H2)
```markdown
## About

Detailed description of what the agent does, its purpose, and key concepts.
```

OR

```markdown
## Overview

Alternative heading for the same content.
```

### Features (H2)
```markdown
## Features

- Feature 1: Description
- Feature 2: Description
- Feature 3: Description
```

Must use bullet list format (-, *, or numbered).

### Quick Start (H2)
```markdown
## Quick Start

Step-by-step instructions to get started:

1. Install dependencies
2. Configure the agent
3. Run the agent
```

OR

```markdown
## Getting Started

Alternative heading for the same content.
```

### Commands/API (H2)
```markdown
## Commands

- `/help` - Show help information
- `/about` - About this agent
- `/status` - Agent status
```

OR

```markdown
## API

### /help
Show help information

### /about
About this agent
```

Supports both bullet list and heading formats.

### Architecture (H2)
```markdown
## Architecture

Description of the system architecture, components, and how they interact.
```

Optional but recommended.

### Configuration (H2)
```markdown
## Configuration

How to configure the agent, environment variables, config files, etc.
```

Optional.

### Installation (H2)
```markdown
## Installation

How to install and deploy the agent.
```

Optional.

## Example README

```markdown
# IEEE 3394 Exemplar Agent

A reference implementation of the IEEE P3394 Standard for Agent Interfaces, demonstrating
universal message format, multi-channel architecture, and self-documenting capabilities.

## About

The IEEE 3394 Exemplar Agent serves as both a working implementation and living documentation
of the P3394 standard. It demonstrates how agents can communicate through a universal message
format across multiple channels (Web, CLI, MCP) while maintaining consistent behavior.

## Features

- **Universal Message Format (UMF)**: All communications use P3394 UMF internally
- **Multi-Channel Support**: Web, CLI, and MCP channels with same agent core
- **Self-Documenting**: Agent generates its own documentation from README
- **KSTAR Memory**: Episodic memory with K-S-T-A-R cognitive cycle
- **Service Principal Security**: Channel authentication and authorization

## Quick Start

1. Install dependencies:
   ```bash
   uv sync
   ```

2. Start the web channel:
   ```bash
   python -m ieee3394_agent --channel web
   ```

3. Open http://localhost:8000 and interact with the agent

## Commands

- `/help` - Show available commands and quick start
- `/about` - About this agent and P3394 standard
- `/status` - Agent health and statistics
- `/listChannels` - Show active communication channels
- `/listSkills` - Show acquired skills and capabilities

## Architecture

The agent uses a layered architecture:
- **Gateway Layer**: Message routing and command dispatch
- **Channel Layer**: Protocol-specific adapters (Web, CLI, MCP)
- **Memory Layer**: KSTAR episodic memory storage
- **Plugin Layer**: Hooks, skills, and extensions

## Configuration

Set environment variables or create `.env`:

```
CLAUDE_API_KEY=your_api_key
WEB_PORT=8000
CLI_ENABLED=true
```

## Installation

```bash
# Clone repository
git clone https://github.com/ieee-sa/3394-exemplar-agent.git
cd 3394-exemplar-agent

# Install with uv
uv sync

# Run
python -m ieee3394_agent --channel web
```
```

## Mapping to Routes

The parser maps README sections to agent routes:

| README Section | Gateway Command | Web Page |
|----------------|----------------|----------|
| Title + Description + About | `/about` | `/about.html` |
| Quick Start + Commands | `/help` | `/help.html` |
| Features | `/about` (included) | `/about.html` |
| Architecture | Documentation only | `/docs/architecture.html` |

## Parsing Rules

1. **Heading Levels**: Only H2 (`##`) sections are extracted as top-level sections
2. **Case Insensitive**: "About", "about", "ABOUT" all match
3. **Bullet Lists**: Any line starting with `- `, `* `, or `1. ` is a list item
4. **Commands**: Lines with `/command` pattern are extracted
5. **Markdown Preserved**: Basic markdown (bold, code) is preserved in extraction

## Validation

The parser validates that required sections exist:
- ✅ Title (H1)
- ✅ At least one of: About OR Overview
- ⚠️  Features (recommended)
- ⚠️  Quick Start (recommended)
- ⚠️  Commands (recommended)

If required sections are missing, the parser will:
1. Log a warning
2. Use fallback default content
3. Still generate output (graceful degradation)

## Extending the Structure

To add new sections to parsing:

1. Edit `scripts/parse_readme.py`
2. Add new extraction method (e.g., `_extract_deployment()`)
3. Add to `self.sections` dict in `parse()`
4. Update `update_routes.py` or `generate_web_content.py` to use new section

Example:

```python
# In parse_readme.py
def parse(self):
    self.sections = {
        # ... existing sections ...
        "deployment": self._extract_section("Deployment"),
    }
```
