#!/usr/bin/env python3
"""
Stage 1: Parse Markdown to AST

Converts LLM-generated markdown (with HTML-ish quirks) into a structured
Pandoc Abstract Syntax Tree for semantic processing.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any


def parse_to_ast(input_path: Path) -> Dict[str, Any]:
    """
    Parse markdown file to Pandoc AST.
    
    Args:
        input_path: Path to markdown file
        
    Returns:
        Pandoc AST as dictionary
    """
    # Read input markdown
    with open(input_path, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Use pandoc to parse to JSON AST
    # --from markdown: Parse as markdown
    # --to json: Output Pandoc JSON AST
    # --standalone: Create standalone document
    try:
        result = subprocess.run(
            ['pandoc', '--from', 'markdown', '--to', 'json', '--standalone'],
            input=markdown_content,
            capture_output=True,
            text=True,
            check=True
        )
        
        ast_data = json.loads(result.stdout)
        
        # Enhance AST with metadata
        ast_data['_meta'] = {
            'stage': 1,
            'description': 'Pandoc AST from markdown',
            'source_file': str(input_path),
        }
        
        return ast_data
        
    except subprocess.CalledProcessError as e:
        print(f"Error running pandoc: {e.stderr}", file=sys.stderr)
        raise
    except json.JSONDecodeError as e:
        print(f"Error parsing pandoc output: {e}", file=sys.stderr)
        raise


def extract_metadata(ast: Dict[str, Any]) -> Dict[str, Any]:
    """Extract document metadata from AST."""
    metadata = {}
    
    if 'meta' in ast:
        for key, value in ast['meta'].items():
            # Pandoc metadata values have type structure
            if isinstance(value, dict) and 't' in value:
                if value['t'] == 'MetaInlines':
                    metadata[key] = extract_text_from_inlines(value['c'])
                elif value['t'] == 'MetaString':
                    metadata[key] = value['c']
    
    return metadata


def extract_text_from_inlines(inlines: list) -> str:
    """Extract plain text from Pandoc inline elements."""
    text_parts = []
    for inline in inlines:
        if isinstance(inline, dict) and 't' in inline:
            if inline['t'] == 'Str':
                text_parts.append(inline['c'])
            elif inline['t'] == 'Space':
                text_parts.append(' ')
    return ''.join(text_parts)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Parse markdown to Pandoc AST')
    parser.add_argument('input', type=Path, help='Input markdown file')
    parser.add_argument('-o', '--output', type=Path, help='Output JSON file')
    
    args = parser.parse_args()
    
    ast = parse_to_ast(args.input)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(ast, f, indent=2, ensure_ascii=False)
        print(f"AST saved to: {args.output}")
    else:
        print(json.dumps(ast, indent=2, ensure_ascii=False))
