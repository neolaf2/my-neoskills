#!/usr/bin/env python3
"""
Stage 2: Semantic Normalization

Transforms Pandoc AST by:
1. Normalizing citations (URLs, inline references, footnotes)
2. Normalizing figures (markdown images, HTML tags, bare URLs)
3. Repairing document structure (heading hierarchy, lists vs paragraphs)
4. Cleaning up math expressions (LaTeX, MathML, inline vs display)
5. Cleaning up titles (remove formatting, numbering, fix hierarchy)
6. Normalizing special characters (escaping, quotes, dashes)

This is where semantic cleanup happens - recovering intent from LLM markdown.
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse

# Import cleanup modules
from stage2_math_cleanup import normalize_math
from stage2_title_cleanup import normalize_titles
from stage2_special_chars import normalize_special_chars


class SemanticNormalizer:
    """Normalizes semantic elements in Pandoc AST."""
    
    def __init__(self):
        self.citations = []  # Collected citation objects
        self.figures = []    # Collected figure objects
        self.citation_counter = 0
        self.figure_counter = 0
    
    def normalize(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """Apply all normalization passes to AST."""
        normalized = ast.copy()
        
        # Walk AST and normalize elements
        if 'blocks' in normalized:
            normalized['blocks'] = self._normalize_blocks(normalized['blocks'])
        
        # Attach normalized metadata
        normalized['_normalized'] = {
            'citations': self.citations,
            'figures': self.figures,
        }
        
        normalized['_meta'] = {
            'stage': 2,
            'description': 'Semantically normalized AST',
            'citation_count': len(self.citations),
            'figure_count': len(self.figures),
        }
        
        return normalized
    
    def _normalize_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """Normalize block-level elements."""
        normalized = []
        
        for block in blocks:
            if not isinstance(block, dict) or 't' not in block:
                normalized.append(block)
                continue
            
            block_type = block['t']
            
            # Normalize different block types
            if block_type == 'Para':
                normalized_block = self._normalize_paragraph(block)
                normalized.append(normalized_block)
            
            elif block_type == 'Header':
                normalized_block = self._normalize_header(block)
                normalized.append(normalized_block)
            
            elif block_type in ['BulletList', 'OrderedList']:
                normalized_block = self._normalize_list(block)
                normalized.append(normalized_block)
            
            elif block_type == 'RawBlock':
                # Handle HTML blocks that might be figures or citations
                normalized_block = self._normalize_raw_block(block)
                if normalized_block:
                    normalized.append(normalized_block)
            
            else:
                # Pass through other block types
                normalized.append(block)
        
        return normalized
    
    def _normalize_paragraph(self, para: Dict) -> Dict:
        """Normalize paragraph and extract citations/figures from inlines."""
        if 'c' not in para:
            return para
        
        normalized_inlines = []
        inlines = para['c']
        
        i = 0
        while i < len(inlines):
            inline = inlines[i]
            
            if isinstance(inline, dict) and 't' in inline:
                # Check for citation patterns
                if inline['t'] == 'Link':
                    citation = self._extract_citation_from_link(inline)
                    if citation:
                        # Replace link with citation reference
                        normalized_inlines.append({
                            't': 'Cite',
                            'c': [citation['key']]
                        })
                        i += 1
                        continue
                
                # Check for figure patterns
                elif inline['t'] == 'Image':
                    figure = self._extract_figure_from_image(inline)
                    if figure:
                        # Image becomes figure reference
                        normalized_inlines.append({
                            't': 'RawInline',
                            'c': ['latex', f'\\ref{{{figure["label"]}}}']
                        })
                        i += 1
                        continue
                
                # Check for citation-like patterns in text
                elif inline['t'] == 'Str':
                    text = inline['c']
                    # Pattern: (Author, Year) or [1]
                    citation_match = re.match(r'\(([^,]+),\s*(\d{4})\)', text)
                    if citation_match:
                        citation = self._create_citation_from_pattern(
                            citation_match.group(1),
                            citation_match.group(2)
                        )
                        normalized_inlines.append({
                            't': 'Cite',
                            'c': [citation['key']]
                        })
                        i += 1
                        continue
                    
                    # Pattern: [1] or [2]
                    ref_match = re.match(r'\[(\d+)\]', text)
                    if ref_match:
                        citation = self._create_citation_from_number(ref_match.group(1))
                        normalized_inlines.append({
                            't': 'Cite',
                            'c': [citation['key']]
                        })
                        i += 1
                        continue
            
            # Pass through unmatched inlines
            normalized_inlines.append(inline)
            i += 1
        
        return {
            't': 'Para',
            'c': normalized_inlines
        }
    
    def _normalize_header(self, header: Dict) -> Dict:
        """Normalize header structure and hierarchy."""
        # Headers: [level, attributes, inlines]
        if 'c' not in header or len(header['c']) < 3:
            return header
        
        level, attrs, inlines = header['c']
        
        # Ensure proper hierarchy (academic papers: 1=section, 2=subsection, etc.)
        # Could add logic here to fix broken hierarchies
        
        return header
    
    def _normalize_list(self, list_block: Dict) -> Dict:
        """
        Normalize lists - detect if they're actually argument flow.
        
        If list items are long and argumentative, consider converting to paragraphs.
        """
        # For now, keep lists as-is
        # Advanced: analyze list item length and convert to paragraphs if needed
        return list_block
    
    def _normalize_raw_block(self, raw: Dict) -> Optional[Dict]:
        """Process raw HTML blocks for figures/citations."""
        if 'c' not in raw or len(raw['c']) < 2:
            return raw
        
        format_type, content = raw['c']
        
        if format_type == 'html':
            # Check for <img> tags
            img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>', content)
            if img_match:
                url = img_match.group(1)
                figure = self._create_figure(url)
                # Convert to figure environment reference
                return {
                    't': 'RawBlock',
                    'c': ['latex', f'\\ref{{{figure["label"]}}}']
                }
        
        return raw
    
    def _extract_citation_from_link(self, link: Dict) -> Optional[Dict]:
        """Extract citation information from a Link inline."""
        if 'c' not in link or len(link['c']) < 3:
            return None
        
        attrs, inlines, target = link['c']
        url, title = target
        
        # Heuristic: if URL looks academic (doi, arxiv, etc.), treat as citation
        if any(domain in url.lower() for domain in ['doi.org', 'arxiv.org', 'scholar.google']):
            return self._create_citation_from_url(url, inlines)
        
        return None
    
    def _extract_figure_from_image(self, image: Dict) -> Optional[Dict]:
        """Extract figure information from Image inline."""
        if 'c' not in image or len(image['c']) < 3:
            return None
        
        attrs, inlines, target = image['c']
        url, title = target
        
        # Extract caption from inlines
        caption = self._extract_text_from_inlines(inlines)
        
        return self._create_figure(url, caption, title)
    
    def _create_citation_from_url(self, url: str, inlines: List) -> Dict:
        """Create citation object from URL."""
        self.citation_counter += 1
        key = f"ref{self.citation_counter}"
        
        citation = {
            'type': 'citation',
            'key': key,
            'url': url,
            'text': self._extract_text_from_inlines(inlines),
            'metadata': self._extract_citation_metadata(url)
        }
        
        self.citations.append(citation)
        return citation
    
    def _create_citation_from_pattern(self, author: str, year: str) -> Dict:
        """Create citation from (Author, Year) pattern."""
        self.citation_counter += 1
        key = f"{author.lower().replace(' ', '')}{year}"
        
        citation = {
            'type': 'citation',
            'key': key,
            'author': author,
            'year': year,
            'metadata': {}
        }
        
        self.citations.append(citation)
        return citation
    
    def _create_citation_from_number(self, number: str) -> Dict:
        """Create citation from [N] pattern."""
        self.citation_counter += 1
        key = f"ref{number}"
        
        citation = {
            'type': 'citation',
            'key': key,
            'number': number,
            'metadata': {}
        }
        
        self.citations.append(citation)
        return citation
    
    def _create_figure(self, url: str, caption: str = '', title: str = '') -> Dict:
        """Create figure object."""
        self.figure_counter += 1
        label = f"fig:{self.figure_counter}"
        
        figure = {
            'type': 'figure',
            'src': url,
            'caption': caption or title,
            'label': label,
            'placement': 'htbp'
        }
        
        self.figures.append(figure)
        return figure
    
    def _extract_citation_metadata(self, url: str) -> Dict:
        """Extract metadata from citation URL."""
        metadata = {}
        
        # DOI pattern
        doi_match = re.search(r'10\.\d{4,}/[^\s]+', url)
        if doi_match:
            metadata['doi'] = doi_match.group(0)
        
        # arXiv pattern
        arxiv_match = re.search(r'arxiv\.org/abs/(\d+\.\d+)', url)
        if arxiv_match:
            metadata['arxiv'] = arxiv_match.group(1)
        
        return metadata
    
    def _extract_text_from_inlines(self, inlines: List) -> str:
        """Extract plain text from inline elements."""
        text_parts = []
        for inline in inlines:
            if isinstance(inline, dict) and 't' in inline:
                if inline['t'] == 'Str':
                    text_parts.append(inline['c'])
                elif inline['t'] == 'Space':
                    text_parts.append(' ')
        return ''.join(text_parts)


def normalize_semantics(ast: Dict[str, Any]) -> Dict[str, Any]:
    """Main entry point for semantic normalization."""
    normalizer = SemanticNormalizer()
    
    # First, apply cleanup modules to blocks
    blocks = ast.get('blocks', [])
    cleanup_stats = {}
    
    # Step 1: Math cleanup (must come before char escaping)
    print("  → Math cleanup...")
    blocks, math_stats = normalize_math(blocks)
    cleanup_stats['math'] = math_stats
    
    # Step 2: Title cleanup (remove formatting, fix hierarchy)
    print("  → Title cleanup...")
    blocks, title_stats = normalize_titles(blocks)
    cleanup_stats['titles'] = title_stats
    
    # Step 3: Special char normalization (escaping, quotes, dashes)
    print("  → Special character normalization...")
    blocks, char_stats = normalize_special_chars(blocks)
    cleanup_stats['special_chars'] = char_stats
    
    # Update AST with cleaned blocks
    ast['blocks'] = blocks
    
    # Step 4: Extract semantic objects (citations, figures)
    print("  → Extracting citations and figures...")
    normalized_ast = normalizer.normalize(ast)
    
    # Add cleanup stats to metadata
    normalized_ast['_cleanup_stats'] = cleanup_stats
    
    return normalized_ast


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Normalize semantics in Pandoc AST')
    parser.add_argument('input', type=Path, help='Input AST JSON file')
    parser.add_argument('-o', '--output', type=Path, help='Output JSON file')
    
    args = parser.parse_args()
    
    with open(args.input, 'r', encoding='utf-8') as f:
        ast = json.load(f)
    
    normalized = normalize_semantics(ast)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(normalized, f, indent=2, ensure_ascii=False)
        print(f"Normalized AST saved to: {args.output}")
    else:
        print(json.dumps(normalized, indent=2, ensure_ascii=False))
