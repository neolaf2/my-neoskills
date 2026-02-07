#!/usr/bin/env python3
"""
Research Markdown to LaTeX Conversion Pipeline

Orchestrates the multi-stage conversion process:
1. Parse markdown to AST
2. Semantic normalization
3. Metadata enrichment
4. LaTeX synthesis

Preserves all intermediate outputs for inspection and debugging.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any

# Import pipeline stages
from stage1_parse import parse_to_ast
from stage2_normalize import normalize_semantics
from stage3_enrich import enrich_metadata
from stage4_synthesize import synthesize_latex


class PipelineRunner:
    """Manages the complete conversion pipeline with intermediate file preservation."""
    
    def __init__(self, input_path: Path, output_dir: Path, keep_intermediates: bool = True):
        self.input_path = input_path
        self.output_dir = output_dir
        self.keep_intermediates = keep_intermediates
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Define intermediate file paths
        self.intermediate_paths = {
            'ast': output_dir / 'stage1_ast.json',
            'normalized': output_dir / 'stage2_normalized.json',
            'enriched': output_dir / 'stage3_enriched.json',
            'bibtex': output_dir / 'references.bib',
            'latex': output_dir / 'document.tex',
        }
    
    def run(self) -> Dict[str, Any]:
        """Execute the complete pipeline and return status."""
        results = {}
        
        try:
            # Stage 1: Parse to AST
            print("Stage 1: Parsing markdown to AST...")
            ast_data = parse_to_ast(self.input_path)
            if self.keep_intermediates:
                self._save_json(ast_data, self.intermediate_paths['ast'])
            results['stage1'] = 'success'
            
            # Stage 2: Semantic normalization
            print("Stage 2: Normalizing semantics...")
            normalized_data = normalize_semantics(ast_data)
            if self.keep_intermediates:
                self._save_json(normalized_data, self.intermediate_paths['normalized'])
            results['stage2'] = 'success'
            
            # Stage 3: Metadata enrichment
            print("Stage 3: Enriching metadata...")
            enriched_data = enrich_metadata(normalized_data)
            if self.keep_intermediates:
                self._save_json(enriched_data, self.intermediate_paths['enriched'])
            results['stage3'] = 'success'
            
            # Stage 4: LaTeX synthesis
            print("Stage 4: Synthesizing LaTeX...")
            latex_output = synthesize_latex(enriched_data, self.output_dir)
            self._save_text(latex_output['latex'], self.intermediate_paths['latex'])
            if latex_output.get('bibtex'):
                self._save_text(latex_output['bibtex'], self.intermediate_paths['bibtex'])
            results['stage4'] = 'success'
            
            results['status'] = 'complete'
            results['output_files'] = {
                'latex': str(self.intermediate_paths['latex']),
                'bibtex': str(self.intermediate_paths['bibtex']) if latex_output.get('bibtex') else None,
            }
            
        except Exception as e:
            results['status'] = 'failed'
            results['error'] = str(e)
            raise
        
        return results
    
    def _save_json(self, data: Dict[str, Any], path: Path):
        """Save JSON data to file."""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"  → Saved: {path}")
    
    def _save_text(self, content: str, path: Path):
        """Save text content to file."""
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  → Saved: {path}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert research markdown to LaTeX with semantic preservation'
    )
    parser.add_argument(
        'input',
        type=Path,
        help='Input markdown file path'
    )
    parser.add_argument(
        '-o', '--output',
        type=Path,
        default=Path('./output'),
        help='Output directory (default: ./output)'
    )
    parser.add_argument(
        '--no-intermediates',
        action='store_true',
        help='Do not save intermediate pipeline outputs'
    )
    
    args = parser.parse_args()
    
    if not args.input.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    
    runner = PipelineRunner(
        args.input,
        args.output,
        keep_intermediates=not args.no_intermediates
    )
    
    try:
        results = runner.run()
        print("\n✓ Pipeline completed successfully!")
        print(f"\nOutput files:")
        print(f"  LaTeX: {results['output_files']['latex']}")
        if results['output_files']['bibtex']:
            print(f"  BibTeX: {results['output_files']['bibtex']}")
        
    except Exception as e:
        print(f"\n✗ Pipeline failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
