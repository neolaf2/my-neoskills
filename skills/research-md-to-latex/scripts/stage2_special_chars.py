#!/usr/bin/env python3
r"""
Stage 2 Special Characters Cleanup Module

Normalizes special characters and LaTeX-sensitive symbols:
1. Proper escaping: & → \&, _ → \_, ^ → \^
2. Smart quotes: "" → `` and ''
3. Dashes: distinguish --- (em-dash), -- (en-dash), - (hyphen)
4. Code listings: preserve \lstlisting environments
5. LaTeX commands: preserve existing backslash commands
"""

import re
from typing import Dict, Any, List, Tuple, Set


class SpecialCharNormalizer:
    """Normalizes special characters for LaTeX compatibility."""
    
    # Characters that need escaping in LaTeX text mode
    LATEX_SPECIAL_CHARS = {
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
        '~': r'\textasciitilde{}',
        '^': r'\textasciicircum{}',
        '\\': r'\textbackslash{}',
    }
    
    # Characters that should NOT be escaped in certain contexts
    PRESERVE_CONTEXTS = {
        'Math',           # Math mode
        'Code',           # Code blocks
        'RawInline',      # Raw LaTeX
        'RawBlock',       # Raw LaTeX blocks
    }
    
    def __init__(self):
        self.escapes_applied = 0
        self.quotes_normalized = 0
        self.dashes_normalized = 0
        self.preserved_contexts = 0
    
    def normalize_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """Normalize special characters in all blocks."""
        normalized = []
        
        for block in blocks:
            if not isinstance(block, dict) or 't' not in block:
                normalized.append(block)
                continue
            
            block_type = block['t']
            
            # Skip special contexts
            if block_type in self.PRESERVE_CONTEXTS:
                self.preserved_contexts += 1
                normalized.append(block)
                continue
            
            # Process different block types
            if block_type == 'Para':
                normalized.append(self._normalize_para(block))
            elif block_type == 'Header':
                normalized.append(self._normalize_header(block))
            elif block_type == 'CodeBlock':
                normalized.append(self._normalize_code_block(block))
            elif block_type == 'BlockQuote':
                if 'c' in block:
                    normalized.append({
                        't': 'BlockQuote',
                        'c': self.normalize_blocks(block['c'])
                    })
            else:
                # Recursively handle nested blocks
                if 'c' in block and isinstance(block['c'], list):
                    if self._has_blocks(block['c']):
                        block['c'] = self.normalize_blocks(block['c'])
                normalized.append(block)
        
        return normalized
    
    def _normalize_para(self, para: Dict) -> Dict:
        """Normalize special characters in paragraph."""
        if 'c' not in para:
            return para
        
        normalized_inlines = self._normalize_inlines(para['c'])
        return {'t': 'Para', 'c': normalized_inlines}
    
    def _normalize_header(self, header: Dict) -> Dict:
        """Normalize special characters in header."""
        if 'c' not in header or len(header['c']) < 3:
            return header
        
        level, attrs, inlines = header['c']
        normalized_inlines = self._normalize_inlines(inlines)
        
        return {'t': 'Header', 'c': [level, attrs, normalized_inlines]}
    
    def _normalize_inlines(self, inlines: List[Dict]) -> List[Dict]:
        """Normalize special characters in inline elements."""
        normalized = []
        
        for inline in inlines:
            if not isinstance(inline, dict) or 't' not in inline:
                normalized.append(inline)
                continue
            
            inline_type = inline['t']
            
            # Skip preservation contexts
            if inline_type in self.PRESERVE_CONTEXTS:
                self.preserved_contexts += 1
                normalized.append(inline)
                continue
            
            # Handle different inline types
            if inline_type == 'Str':
                normalized.append(self._normalize_str(inline))
            
            elif inline_type == 'Quoted':
                normalized.extend(self._normalize_quoted(inline))
            
            elif inline_type in ['Emph', 'Strong', 'Strikeout']:
                # Recursively normalize nested content
                if 'c' in inline and isinstance(inline['c'], list):
                    normalized.append({
                        't': inline_type,
                        'c': self._normalize_inlines(inline['c'])
                    })
                else:
                    normalized.append(inline)
            
            else:
                normalized.append(inline)
        
        return normalized
    
    def _normalize_str(self, str_inline: Dict) -> Dict:
        """Normalize special characters in a string inline."""
        if 'c' not in str_inline:
            return str_inline
        
        text = str_inline['c']
        
        # Apply normalizations in order
        text = self._normalize_dashes(text)
        text = self._normalize_quotes_in_text(text)
        text = self._escape_special_chars(text)
        
        return {'t': 'Str', 'c': text}
    
    def _normalize_quoted(self, quoted_inline: Dict) -> List[Dict]:
        """Normalize quoted text - convert to LaTeX quotes."""
        if 'c' not in quoted_inline or len(quoted_inline['c']) < 2:
            return [quoted_inline]
        
        quote_type, inlines = quoted_inline['c']
        
        # Determine quote type
        is_double = quote_type.get('t') == 'DoubleQuote' if isinstance(quote_type, dict) else True
        
        # LaTeX-style quotes
        if is_double:
            open_quote = {'t': 'RawInline', 'c': ['latex', '``']}
            close_quote = {'t': 'RawInline', 'c': ['latex', "''"]}
        else:
            open_quote = {'t': 'RawInline', 'c': ['latex', '`']}
            close_quote = {'t': 'RawInline', 'c': ['latex', "'"]}
        
        self.quotes_normalized += 1
        
        # Return: opening quote + content + closing quote
        return [open_quote] + self._normalize_inlines(inlines) + [close_quote]
    
    def _normalize_code_block(self, code_block: Dict) -> Dict:
        r"""Normalize code blocks - preserve \lstlisting, handle escaping."""
        if 'c' not in code_block or len(code_block['c']) < 2:
            return code_block
        
        attrs, code = code_block['c']
        # attrs: [id, classes, key-value pairs]
        classes = attrs[1] if len(attrs) > 1 else []
        
        # Check if already using \lstlisting or similar
        if any('listing' in cls.lower() for cls in classes):
            # Mark as preserved
            return {
                't': 'CodeBlock',
                'c': [attrs, code],
                '_preserved': True
            }
        
        # For regular code blocks, minimal escaping
        # (LaTeX lstlisting handles most special chars)
        return code_block
    
    def _escape_special_chars(self, text: str) -> str:
        """Escape LaTeX special characters."""
        # Don't escape if text already contains LaTeX commands
        if self._has_latex_commands(text):
            return text
        
        escaped = text
        
        # Escape in a specific order to avoid double-escaping
        # Backslash first (but check for existing LaTeX commands)
        for char, replacement in self.LATEX_SPECIAL_CHARS.items():
            if char == '\\':
                # Special handling for backslash
                # Only escape if not part of a LaTeX command
                escaped = self._escape_backslash(escaped)
            else:
                # Simple replacement
                if char in escaped:
                    escaped = escaped.replace(char, replacement)
                    self.escapes_applied += 1
        
        return escaped
    
    def _escape_backslash(self, text: str) -> str:
        """Escape backslashes that aren't part of LaTeX commands."""
        # Pattern: backslash not followed by a letter (LaTeX command)
        # This is a heuristic - may need refinement
        pattern = r'\\(?![a-zA-Z])'
        return re.sub(pattern, r'\\textbackslash{}', text)
    
    def _has_latex_commands(self, text: str) -> bool:
        """Check if text already contains LaTeX commands."""
        # Heuristic: contains \command pattern
        return bool(re.search(r'\\[a-zA-Z]+', text))
    
    def _normalize_dashes(self, text: str) -> str:
        """Normalize dashes: ---, --, -."""
        # Em-dash: --- or — (unicode)
        # En-dash: -- or – (unicode)
        # Hyphen: -
        
        # Replace unicode dashes first
        text = text.replace('—', '---')  # em-dash
        text = text.replace('–', '--')   # en-dash
        
        # LLM often uses triple dash incorrectly
        # Keep --- as-is (em-dash in LaTeX)
        # Keep -- as-is (en-dash in LaTeX)
        # Single - is hyphen
        
        # Count dash normalizations
        if '---' in text or '--' in text:
            self.dashes_normalized += 1
        
        return text
    
    def _normalize_quotes_in_text(self, text: str) -> str:
        """Normalize quotes that appear in plain text."""
        # Convert smart quotes to LaTeX-style
        # Opening double quote
        text = text.replace('"', '``')
        text = text.replace('"', "''")
        
        # Opening single quote
        text = text.replace(''', '`')
        text = text.replace(''', "'")
        
        # Fallback for straight quotes (context-dependent)
        # Simple heuristic: after space/start = opening, before space/end = closing
        text = re.sub(r'(^|\s)"', r'\1``', text)
        text = re.sub(r'"($|\s)', r"''\1", text)
        
        return text
    
    def _has_blocks(self, content) -> bool:
        """Check if content contains block-level elements."""
        if not isinstance(content, list):
            return False
        
        for item in content:
            if isinstance(item, dict) and 't' in item:
                if item['t'] in ['Para', 'Header', 'CodeBlock', 'BlockQuote', 'BulletList']:
                    return True
        
        return False


class ListingNormalizer:
    """Specialized normalizer for code listings."""
    
    def __init__(self):
        self.listings_found = 0
    
    def normalize_listings(self, blocks: List[Dict]) -> List[Dict]:
        """Find and normalize code listings."""
        normalized = []
        
        for block in blocks:
            if isinstance(block, dict) and block.get('t') == 'CodeBlock':
                normalized.append(self._ensure_lstlisting(block))
            else:
                normalized.append(block)
        
        return normalized
    
    def _ensure_lstlisting(self, code_block: Dict) -> Dict:
        """Ensure code block uses proper lstlisting environment."""
        if 'c' not in code_block or len(code_block['c']) < 2:
            return code_block
        
        attrs, code = code_block['c']
        classes = attrs[1] if len(attrs) > 1 else []
        
        # Add 'listing' class if not present
        if 'listing' not in classes and 'lstlisting' not in classes:
            classes.append('listing')
            attrs[1] = classes
            self.listings_found += 1
        
        return {'t': 'CodeBlock', 'c': [attrs, code]}


def normalize_special_chars(blocks: List[Dict]) -> Tuple[List[Dict], Dict[str, Any]]:
    """Main entry point for special character normalization."""
    # First pass: character normalization
    char_normalizer = SpecialCharNormalizer()
    normalized_blocks = char_normalizer.normalize_blocks(blocks)
    
    # Second pass: listing normalization
    listing_normalizer = ListingNormalizer()
    normalized_blocks = listing_normalizer.normalize_listings(normalized_blocks)
    
    stats = {
        'escapes_applied': char_normalizer.escapes_applied,
        'quotes_normalized': char_normalizer.quotes_normalized,
        'dashes_normalized': char_normalizer.dashes_normalized,
        'preserved_contexts': char_normalizer.preserved_contexts,
        'listings_found': listing_normalizer.listings_found,
    }
    
    return normalized_blocks, stats


if __name__ == '__main__':
    # Test cases
    test_blocks = [
        {
            't': 'Para',
            'c': [
                {'t': 'Str', 'c': 'Test_underscore'},
                {'t': 'Space'},
                {'t': 'Str', 'c': '&'},
                {'t': 'Space'},
                {'t': 'Str', 'c': 'x^2'},
            ]
        }
    ]
    
    normalized, stats = normalize_special_chars(test_blocks)
    print(f"Applied {stats['escapes_applied']} character escapes")
    print(f"Normalized {stats['quotes_normalized']} quotes")
    print(f"Normalized {stats['dashes_normalized']} dashes")
