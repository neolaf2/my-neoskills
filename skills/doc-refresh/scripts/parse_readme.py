#!/usr/bin/env python3
"""
Parse README.md and extract structured content for documentation generation.

Usage:
    python parse_readme.py README.md --output /tmp/readme_parsed.json
"""

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Optional


class ReadmeParser:
    """Parse README.md into structured sections."""

    def __init__(self, readme_path: str):
        self.readme_path = Path(readme_path)
        self.content = self.readme_path.read_text()
        self.sections: Dict[str, any] = {}

    def parse(self) -> Dict:
        """Parse README and extract all sections."""
        self.sections = {
            "title": self._extract_title(),
            "description": self._extract_description(),
            "about": self._extract_section("About") or self._extract_section("Overview"),
            "features": self._extract_list_section("Features"),
            "quick_start": self._extract_section("Quick Start") or self._extract_section("Getting Started"),
            "architecture": self._extract_section("Architecture"),
            "commands": self._extract_commands(),
            "api": self._extract_section("API"),
            "installation": self._extract_section("Installation"),
            "configuration": self._extract_section("Configuration"),
        }
        return self.sections

    def _extract_title(self) -> str:
        """Extract main title (# Title)."""
        match = re.search(r'^#\s+(.+)$', self.content, re.MULTILINE)
        return match.group(1).strip() if match else "Agent"

    def _extract_description(self) -> str:
        """Extract description (text after title, before first ##)."""
        pattern = r'^#\s+.+\n\n(.+?)(?=\n##|\Z)'
        match = re.search(pattern, self.content, re.MULTILINE | re.DOTALL)
        if match:
            desc = match.group(1).strip()
            # Remove any leading/trailing newlines and excessive whitespace
            desc = re.sub(r'\n\n+', '\n\n', desc)
            return desc
        return ""

    def _extract_section(self, heading: str) -> Optional[str]:
        """Extract content under a specific heading."""
        # Match ## Heading through to next ## or end of file
        pattern = rf'^##\s+{re.escape(heading)}\s*\n(.+?)(?=\n##|\Z)'
        match = re.search(pattern, self.content, re.MULTILINE | re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else None

    def _extract_list_section(self, heading: str) -> List[str]:
        """Extract bullet/numbered list items from a section."""
        section = self._extract_section(heading)
        if not section:
            return []

        # Extract bullet points (-, *, or numbered)
        items = []
        for line in section.split('\n'):
            line = line.strip()
            # Match bullets: "- item" or "* item" or "1. item"
            match = re.match(r'^(?:[-*]|\d+\.)\s+(.+)$', line)
            if match:
                items.append(match.group(1))

        return items

    def _extract_commands(self) -> List[Dict[str, str]]:
        """Extract command list from Commands or API section."""
        commands_section = self._extract_section("Commands") or self._extract_section("API")
        if not commands_section:
            return []

        commands = []

        # Look for command patterns:
        # - `/command` - Description
        # - `/command`: Description
        # - ### /command\nDescription

        # Pattern 1: Bullet list format
        for line in commands_section.split('\n'):
            match = re.match(r'^[-*]\s+`?(/\w+)`?\s*[:-]\s*(.+)$', line.strip())
            if match:
                commands.append({
                    "name": match.group(1),
                    "description": match.group(2)
                })

        # Pattern 2: Heading format
        pattern = r'###\s+`?(/\w+)`?\s*\n(.+?)(?=\n###|\Z)'
        for match in re.finditer(pattern, commands_section, re.MULTILINE | re.DOTALL):
            cmd_name = match.group(1)
            cmd_desc = match.group(2).strip().split('\n')[0]  # First line
            commands.append({
                "name": cmd_name,
                "description": cmd_desc
            })

        return commands


def main():
    parser = argparse.ArgumentParser(
        description="Parse README.md and extract structured content"
    )
    parser.add_argument(
        "readme",
        help="Path to README.md file"
    )
    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Output JSON file path"
    )

    args = parser.parse_args()

    # Parse README
    print(f"Parsing {args.readme}...")
    readme_parser = ReadmeParser(args.readme)
    parsed_data = readme_parser.parse()

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        json.dump(parsed_data, f, indent=2)

    print(f"✅ Parsed README successfully")
    print(f"   Title: {parsed_data['title']}")
    print(f"   Features: {len(parsed_data['features'])} items")
    print(f"   Commands: {len(parsed_data['commands'])} items")
    print(f"   Output: {output_path}")


if __name__ == "__main__":
    main()
