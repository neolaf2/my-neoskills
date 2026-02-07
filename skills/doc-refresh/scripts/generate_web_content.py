#!/usr/bin/env python3
"""
Generate static HTML pages from parsed README content.

Usage:
    python generate_web_content.py --parsed /tmp/readme_parsed.json --output-dir static/
"""

import argparse
import json
from pathlib import Path
from string import Template


class WebContentGenerator:
    """Generate static web content from README data."""

    def __init__(self, parsed_data: dict, output_dir: str):
        self.parsed_data = parsed_data
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_about_page(self):
        """Generate about.html."""
        title = self.parsed_data.get("title", "Agent")
        description = self.parsed_data.get("description", "")
        about = self.parsed_data.get("about", "")
        features = self.parsed_data.get("features", [])

        # Simple HTML template
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>About - {title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }}
        h1 {{ color: #2c3e50; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        ul {{ padding-left: 20px; }}
        li {{ margin: 10px 0; }}
        .description {{ font-size: 1.1em; color: #555; margin: 20px 0; }}
        .about {{ margin: 30px 0; }}
    </style>
</head>
<body>
    <h1>{title}</h1>

    <div class="description">
        <p>{self._markdown_to_html(description)}</p>
    </div>

    <div class="about">
        <h2>About</h2>
        <p>{self._markdown_to_html(about)}</p>
    </div>

    <div class="features">
        <h2>Features</h2>
        <ul>
"""

        for feature in features:
            html += f"            <li>{feature}</li>\n"

        html += """        </ul>
    </div>

    <footer style="margin-top: 50px; text-align: center; color: #999; font-size: 0.9em;">
        <p>Generated from README.md</p>
    </footer>
</body>
</html>
"""

        output_path = self.output_dir / "about.html"
        output_path.write_text(html)
        print(f"✅ Generated: {output_path}")

    def generate_help_page(self):
        """Generate help.html."""
        title = self.parsed_data.get("title", "Agent")
        quick_start = self.parsed_data.get("quick_start", "")
        commands = self.parsed_data.get("commands", [])

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Help - {title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }}
        h1 {{ color: #2c3e50; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ text-align: left; padding: 12px; border-bottom: 1px solid #ddd; }}
        th {{ background-color: #f8f9fa; font-weight: 600; }}
        code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: 'Courier New', monospace; }}
        .quick-start {{ background: #e7f3ff; padding: 20px; border-radius: 5px; margin: 20px 0; }}
    </style>
</head>
<body>
    <h1>{title} - Help</h1>

    <div class="quick-start">
        <h2>Quick Start</h2>
        <p>{self._markdown_to_html(quick_start)}</p>
    </div>

    <h2>Available Commands</h2>
    <table>
        <thead>
            <tr>
                <th>Command</th>
                <th>Description</th>
            </tr>
        </thead>
        <tbody>
"""

        for cmd in commands:
            name = cmd.get("name", "")
            desc = cmd.get("description", "")
            html += f"            <tr>\n                <td><code>{name}</code></td>\n                <td>{desc}</td>\n            </tr>\n"

        html += """        </tbody>
    </table>

    <footer style="margin-top: 50px; text-align: center; color: #999; font-size: 0.9em;">
        <p>Generated from README.md</p>
    </footer>
</body>
</html>
"""

        output_path = self.output_dir / "help.html"
        output_path.write_text(html)
        print(f"✅ Generated: {output_path}")

    def _markdown_to_html(self, text: str) -> str:
        """Simple markdown to HTML conversion."""
        if not text:
            return ""

        # Replace markdown formatting
        text = text.replace('\n\n', '</p><p>')
        text = text.replace('**', '<strong>').replace('**', '</strong>')
        text = text.replace('`', '<code>').replace('`', '</code>')

        return f"<p>{text}</p>"


def main():
    parser = argparse.ArgumentParser(
        description="Generate static HTML pages from parsed README"
    )
    parser.add_argument(
        "--parsed", "-p",
        required=True,
        help="Path to parsed README JSON file"
    )
    parser.add_argument(
        "--output-dir", "-o",
        required=True,
        help="Output directory for generated HTML files"
    )

    args = parser.parse_args()

    # Load parsed data
    with open(args.parsed) as f:
        parsed_data = json.load(f)

    # Generate web content
    print(f"Generating web content to {args.output_dir}...")
    generator = WebContentGenerator(parsed_data, args.output_dir)

    generator.generate_about_page()
    generator.generate_help_page()

    print("✅ Web content generated successfully")


if __name__ == "__main__":
    main()
