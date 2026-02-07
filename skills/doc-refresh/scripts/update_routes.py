#!/usr/bin/env python3
"""
Update gateway.py command handlers with content from parsed README.

Usage:
    python update_routes.py --parsed /tmp/readme_parsed.json --gateway src/ieee3394_agent/core/gateway.py
"""

import argparse
import json
import re
import shutil
from pathlib import Path
from datetime import datetime


class GatewayUpdater:
    """Update gateway command handlers with README content."""

    def __init__(self, gateway_path: str, parsed_data: dict):
        self.gateway_path = Path(gateway_path)
        self.parsed_data = parsed_data
        self.content = self.gateway_path.read_text()

    def update_about_command(self):
        """Update _cmd_about method with README about/description."""
        title = self.parsed_data.get("title", "Agent")
        description = self.parsed_data.get("description", "")
        about = self.parsed_data.get("about", "")
        features = self.parsed_data.get("features", [])

        # Build about text
        about_text = f"# {title}\\n\\n"

        if description:
            about_text += f"{description}\\n\\n"

        if about:
            about_text += f"## About\\n\\n{about}\\n\\n"

        if features:
            about_text += "## Features\\n\\n"
            for feature in features:
                about_text += f"- {feature}\\n"

        # Find and replace content between markers
        pattern = r'(async def _cmd_about.*?# BEGIN AUTO-GENERATED CONTENT.*?\n)(.*?)(# END AUTO-GENERATED CONTENT)'
        replacement = rf'\1        about_text = """\n{about_text}        """\n        \3'

        if not re.search(pattern, self.content, re.DOTALL):
            print("⚠️  Warning: AUTO-GENERATED markers not found in _cmd_about")
            print("    Add markers to enable automatic updates:")
            print("    # BEGIN AUTO-GENERATED CONTENT - DO NOT EDIT")
            print("    about_text = \"\"\"...\"\"\"")
            print("    # END AUTO-GENERATED CONTENT")
            return False

        self.content = re.sub(pattern, replacement, self.content, flags=re.DOTALL)
        return True

    def update_help_command(self):
        """Update _cmd_help method with commands list and quick start."""
        title = self.parsed_data.get("title", "Agent")
        quick_start = self.parsed_data.get("quick_start", "")
        commands = self.parsed_data.get("commands", [])

        # Build help text
        help_text = f"# {title} - Help\\n\\n"

        if quick_start:
            help_text += f"## Quick Start\\n\\n{quick_start[:500]}\\n\\n"  # Limit to 500 chars

        if commands:
            help_text += "## Available Commands\\n\\n"
            help_text += "| Command | Description |\\n"
            help_text += "|---------|-------------|\\n"
            for cmd in commands:
                name = cmd.get("name", "")
                desc = cmd.get("description", "")
                help_text += f"| `{name}` | {desc} |\\n"
        else:
            help_text += "## Commands\\n\\nUse `/listCommands` to see all available commands.\\n"

        # Find and replace
        pattern = r'(async def _cmd_help.*?# BEGIN AUTO-GENERATED CONTENT.*?\n)(.*?)(# END AUTO-GENERATED CONTENT)'
        replacement = rf'\1        help_text = """\n{help_text}        """\n        \3'

        if not re.search(pattern, self.content, re.DOTALL):
            print("⚠️  Warning: AUTO-GENERATED markers not found in _cmd_help")
            return False

        self.content = re.sub(pattern, replacement, self.content, flags=re.DOTALL)
        return True

    def save(self):
        """Save updated gateway file with backup."""
        # Create backup
        backup_path = self.gateway_path.with_suffix('.py.bak')
        shutil.copy(self.gateway_path, backup_path)
        print(f"📦 Backup created: {backup_path}")

        # Write updated content
        self.gateway_path.write_text(self.content)
        print(f"✅ Updated: {self.gateway_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Update gateway command handlers from parsed README"
    )
    parser.add_argument(
        "--parsed", "-p",
        required=True,
        help="Path to parsed README JSON file"
    )
    parser.add_argument(
        "--gateway", "-g",
        required=True,
        help="Path to gateway.py file"
    )

    args = parser.parse_args()

    # Load parsed data
    with open(args.parsed) as f:
        parsed_data = json.load(f)

    # Update gateway
    print(f"Updating {args.gateway}...")
    updater = GatewayUpdater(args.gateway, parsed_data)

    about_updated = updater.update_about_command()
    help_updated = updater.update_help_command()

    if about_updated or help_updated:
        updater.save()
        print("✅ Gateway updated successfully")

        if about_updated:
            print("   - /about command updated")
        if help_updated:
            print("   - /help command updated")
    else:
        print("❌ No updates made - check for AUTO-GENERATED markers")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
