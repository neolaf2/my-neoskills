#!/usr/bin/env python3
"""
Stage 4: LaTeX Synthesis

Generates LaTeX from enriched semantic AST. This is code generation, not translation.

Produces:
1. Main .tex document
2. .bib bibliography file
3. Properly structured LaTeX with intentional semantic mappings
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple


class LaTeXSynthesizer:
    """Synthesizes LaTeX from enriched AST."""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.citation_keys = set()
        self.figure_labels = set()
    
    def synthesize(self, enriched: Dict[str, Any]) -> Dict[str, str]:
        """Generate LaTeX document and bibliography."""
        
        # Extract enriched collections
        citations = enriched.get('_enriched', {}).get('citations', [])
        figures = enriched.get('_enriched', {}).get('figures', [])
        bibtex_entries = enriched.get('_enriched', {}).get('bibtex_entries', [])
        
        # Build document skeleton
        preamble = self._generate_preamble(citations, figures)
        
        # Convert AST blocks to LaTeX
        body = self._generate_body(enriched.get('blocks', []))
        
        # Build complete document
        latex_doc = f"{preamble}\n\n\\begin{{document}}\n\n{body}\n\n\\end{{document}}"
        
        # Build bibliography
        bibtex_doc = '\n\n'.join(bibtex_entries) if bibtex_entries else ''
        
        return {
            'latex': latex_doc,
            'bibtex': bibtex_doc,
        }
    
    def _generate_preamble(self, citations: List, figures: List) -> str:
        """Generate LaTeX preamble with necessary packages."""
        
        preamble_parts = [
            r"\documentclass[11pt,a4paper]{article}",
            "",
            "% Packages",
            r"\usepackage[utf8]{inputenc}",
            r"\usepackage[T1]{fontenc}",
            r"\usepackage{graphicx}",
            r"\usepackage{hyperref}",
        ]
        
        # Add bibliography support if citations exist
        if citations:
            preamble_parts.extend([
                r"\usepackage[backend=biber,style=alphabetic,sorting=nyt]{biblatex}",
                r"\addbibresource{references.bib}",
            ])
        
        # Add AMS math if needed
        preamble_parts.extend([
            r"\usepackage{amsmath}",
            r"\usepackage{amssymb}",
        ])
        
        # Add code listing support
        preamble_parts.extend([
            r"\usepackage{listings}",
            r"\usepackage{xcolor}",
            "",
            "% Listings configuration",
            r"\lstset{",
            r"    basicstyle=\ttfamily\small,",
            r"    breaklines=true,",
            r"    frame=single,",
            r"    numbers=left,",
            r"    numberstyle=\tiny\color{gray},",
            r"}",
        ])
        
        # Hyperref setup
        preamble_parts.extend([
            "",
            "% Hyperref configuration",
            r"\hypersetup{",
            r"    colorlinks=true,",
            r"    linkcolor=blue,",
            r"    citecolor=blue,",
            r"    urlcolor=blue,",
            r"}",
        ])
        
        return '\n'.join(preamble_parts)
    
    def _generate_body(self, blocks: List) -> str:
        """Convert AST blocks to LaTeX body."""
        latex_parts = []
        
        for block in blocks:
            if not isinstance(block, dict) or 't' not in block:
                continue
            
            latex = self._block_to_latex(block)
            if latex:
                latex_parts.append(latex)
        
        return '\n\n'.join(latex_parts)
    
    def _block_to_latex(self, block: Dict) -> Optional[str]:
        """Convert single block to LaTeX."""
        block_type = block['t']
        content = block.get('c', [])
        
        if block_type == 'Header':
            return self._header_to_latex(content)
        
        elif block_type == 'Para':
            return self._para_to_latex(content)
        
        elif block_type == 'CodeBlock':
            return self._code_block_to_latex(content)
        
        elif block_type == 'BlockQuote':
            return self._blockquote_to_latex(content)
        
        elif block_type == 'BulletList':
            return self._bullet_list_to_latex(content)
        
        elif block_type == 'OrderedList':
            return self._ordered_list_to_latex(content)
        
        elif block_type == 'RawBlock':
            # Pass through LaTeX raw blocks
            if len(content) >= 2 and content[0] == 'latex':
                return content[1]
        
        return None
    
    def _header_to_latex(self, content: List) -> str:
        """Convert header to LaTeX section."""
        if len(content) < 3:
            return ''
        
        level, attrs, inlines = content
        text = self._inlines_to_latex(inlines)
        
        # Map header levels to LaTeX commands
        commands = {
            1: 'section',
            2: 'subsection',
            3: 'subsubsection',
            4: 'paragraph',
            5: 'subparagraph',
        }
        
        cmd = commands.get(level, 'paragraph')
        return f"\\{cmd}{{{text}}}"
    
    def _para_to_latex(self, inlines: List) -> str:
        """Convert paragraph to LaTeX."""
        return self._inlines_to_latex(inlines)
    
    def _code_block_to_latex(self, content: List) -> str:
        """Convert code block to LaTeX listing."""
        if len(content) < 2:
            return ''
        
        attrs, code = content
        # attrs: [id, classes, key-value pairs]
        classes = attrs[1] if len(attrs) > 1 else []
        language = classes[0] if classes else ''
        
        if language:
            return f"\\begin{{lstlisting}}[language={language}]\n{code}\n\\end{{lstlisting}}"
        else:
            return f"\\begin{{lstlisting}}\n{code}\n\\end{{lstlisting}}"
    
    def _blockquote_to_latex(self, blocks: List) -> str:
        """Convert blockquote to LaTeX."""
        inner = '\n\n'.join(self._block_to_latex(b) for b in blocks if self._block_to_latex(b))
        return f"\\begin{{quote}}\n{inner}\n\\end{{quote}}"
    
    def _bullet_list_to_latex(self, items: List) -> str:
        """Convert bullet list to LaTeX."""
        item_strs = []
        for item in items:
            # Each item is a list of blocks
            item_text = '\n'.join(self._block_to_latex(b) for b in item if self._block_to_latex(b))
            item_strs.append(f"\\item {item_text}")
        
        items_latex = '\n'.join(item_strs)
        return f"\\begin{{itemize}}\n{items_latex}\n\\end{{itemize}}"
    
    def _ordered_list_to_latex(self, content: List) -> str:
        """Convert ordered list to LaTeX."""
        # content: [list_attributes, [items]]
        if len(content) < 2:
            return ''
        
        items = content[1]
        item_strs = []
        for item in items:
            item_text = '\n'.join(self._block_to_latex(b) for b in item if self._block_to_latex(b))
            item_strs.append(f"\\item {item_text}")
        
        items_latex = '\n'.join(item_strs)
        return f"\\begin{{enumerate}}\n{items_latex}\n\\end{{enumerate}}"
    
    def _inlines_to_latex(self, inlines: List) -> str:
        """Convert inline elements to LaTeX."""
        latex_parts = []
        
        for inline in inlines:
            if not isinstance(inline, dict) or 't' not in inline:
                continue
            
            latex = self._inline_to_latex(inline)
            if latex:
                latex_parts.append(latex)
        
        return ''.join(latex_parts)
    
    def _inline_to_latex(self, inline: Dict) -> Optional[str]:
        """Convert single inline element to LaTeX."""
        inline_type = inline['t']
        content = inline.get('c', [])
        
        if inline_type == 'Str':
            return self._escape_latex(content)
        
        elif inline_type == 'Space':
            return ' '
        
        elif inline_type == 'SoftBreak':
            return '\n'
        
        elif inline_type == 'LineBreak':
            return '\\\\\n'
        
        elif inline_type == 'Emph':
            return f"\\emph{{{self._inlines_to_latex(content)}}}"
        
        elif inline_type == 'Strong':
            return f"\\textbf{{{self._inlines_to_latex(content)}}}"
        
        elif inline_type == 'Code':
            # content: [attrs, code_text]
            if len(content) >= 2:
                return f"\\texttt{{{self._escape_latex(content[1])}}}"
        
        elif inline_type == 'Link':
            # content: [attrs, inlines, target]
            if len(content) >= 3:
                text = self._inlines_to_latex(content[1])
                url = content[2][0]  # [url, title]
                return f"\\href{{{url}}}{{{text}}}"
        
        elif inline_type == 'Cite':
            # Citation reference
            if isinstance(content, list) and content:
                keys = ','.join(str(k) for k in content)
                self.citation_keys.add(keys)
                return f"\\cite{{{keys}}}"
        
        elif inline_type == 'Math':
            # content: [math_type, latex_string]
            if len(content) >= 2:
                math_type, math_latex = content
                if math_type['t'] == 'InlineMath':
                    return f"${math_latex}$"
                elif math_type['t'] == 'DisplayMath':
                    return f"\\[{math_latex}\\]"
        
        elif inline_type == 'RawInline':
            # Pass through LaTeX raw inlines
            if len(content) >= 2 and content[0] == 'latex':
                return content[1]
        
        return None
    
    def _escape_latex(self, text: str) -> str:
        """Escape special LaTeX characters."""
        replacements = {
            '\\': r'\textbackslash{}',
            '{': r'\{',
            '}': r'\}',
            '$': r'\$',
            '&': r'\&',
            '%': r'\%',
            '#': r'\#',
            '_': r'\_',
            '~': r'\textasciitilde{}',
            '^': r'\textasciicircum{}',
        }
        
        result = text
        for char, replacement in replacements.items():
            result = result.replace(char, replacement)
        
        return result


def synthesize_latex(enriched: Dict[str, Any], output_dir: Path = None) -> Dict[str, str]:
    """Main entry point for LaTeX synthesis."""
    if output_dir is None:
        output_dir = Path('.')
    
    synthesizer = LaTeXSynthesizer(output_dir)
    return synthesizer.synthesize(enriched)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Synthesize LaTeX from enriched AST')
    parser.add_argument('input', type=Path, help='Input enriched JSON file')
    parser.add_argument('-o', '--output', type=Path, help='Output .tex file')
    parser.add_argument('-b', '--bib', type=Path, help='Output .bib file')
    
    args = parser.parse_args()
    
    with open(args.input, 'r', encoding='utf-8') as f:
        enriched = json.load(f)
    
    result = synthesize_latex(enriched)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(result['latex'])
        print(f"LaTeX saved to: {args.output}")
    else:
        print(result['latex'])
    
    if args.bib and result.get('bibtex'):
        with open(args.bib, 'w', encoding='utf-8') as f:
            f.write(result['bibtex'])
        print(f"BibTeX saved to: {args.bib}")
