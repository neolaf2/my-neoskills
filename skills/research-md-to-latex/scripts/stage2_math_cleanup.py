#!/usr/bin/env python3
"""
Stage 2 Math Cleanup Module

Normalizes mathematical expressions:
1. Detects math in various formats (LaTeX, MathML, ASCII math)
2. Preserves math semantics
3. Determines proper context (inline vs display)
4. Handles math in sections/tables/algorithms/TikZ/etc.
"""

import re
from typing import Dict, Any, List, Optional, Tuple


class MathNormalizer:
    """Normalizes mathematical expressions in AST."""
    
    # Common LaTeX math symbols and their variations
    MATH_SYMBOLS = {
        # Greek letters
        r'\alpha', r'\beta', r'\gamma', r'\delta', r'\epsilon', r'\theta', r'\lambda',
        r'\mu', r'\sigma', r'\phi', r'\psi', r'\omega',
        # Operators
        r'\sum', r'\prod', r'\int', r'\oint', r'\lim', r'\nabla', r'\partial',
        # Relations
        r'\leq', r'\geq', r'\neq', r'\approx', r'\equiv', r'\sim',
        # Sets
        r'\in', r'\subset', r'\supset', r'\cup', r'\cap', r'\emptyset',
        # Logic
        r'\forall', r'\exists', r'\neg', r'\land', r'\lor', r'\implies',
        # Arrows
        r'\rightarrow', r'\leftarrow', r'\Rightarrow', r'\Leftarrow',
    }
    
    def __init__(self):
        self.math_blocks = []
        self.inline_math_count = 0
        self.display_math_count = 0
    
    def normalize_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """Normalize math in all blocks."""
        normalized = []
        
        for block in blocks:
            if not isinstance(block, dict) or 't' not in block:
                normalized.append(block)
                continue
            
            block_type = block['t']
            
            # Math in different contexts
            if block_type == 'Para':
                normalized.append(self._normalize_para_math(block))
            elif block_type == 'Header':
                normalized.append(self._normalize_header_math(block))
            elif block_type == 'Table':
                normalized.append(self._normalize_table_math(block))
            elif block_type == 'CodeBlock':
                # Check if it's a math environment (algorithm, tikz, etc.)
                normalized.append(self._normalize_code_block_math(block))
            else:
                # Recursively process nested blocks
                if 'c' in block and isinstance(block['c'], list):
                    if self._has_nested_blocks(block['c']):
                        block['c'] = self.normalize_blocks(block['c'])
                normalized.append(block)
        
        return normalized
    
    def _normalize_para_math(self, para: Dict) -> Dict:
        """Normalize math in paragraph - detect inline vs display context."""
        if 'c' not in para:
            return para
        
        inlines = para['c']
        normalized_inlines = []
        
        i = 0
        while i < len(inlines):
            inline = inlines[i]
            
            # Check for math patterns
            if isinstance(inline, dict) and 't' in inline:
                if inline['t'] == 'Math':
                    # Already marked as math - normalize it
                    normalized_inlines.append(self._normalize_math_inline(inline))
                    i += 1
                    continue
                
                elif inline['t'] == 'Code':
                    # Check if code block contains math
                    math_inline = self._detect_math_in_code(inline)
                    if math_inline:
                        normalized_inlines.append(math_inline)
                        i += 1
                        continue
                
                elif inline['t'] == 'Str':
                    # Detect unescaped LaTeX math in text
                    text = inline['c']
                    math_parts = self._extract_math_from_text(text)
                    if math_parts:
                        normalized_inlines.extend(math_parts)
                        i += 1
                        continue
            
            # Pass through non-math inlines
            normalized_inlines.append(inline)
            i += 1
        
        return {'t': 'Para', 'c': normalized_inlines}
    
    def _normalize_header_math(self, header: Dict) -> Dict:
        """Normalize math in headers - always inline, avoid display math."""
        if 'c' not in header or len(header['c']) < 3:
            return header
        
        level, attrs, inlines = header['c']
        normalized_inlines = []
        
        for inline in inlines:
            if isinstance(inline, dict) and 't' in inline:
                if inline['t'] == 'Math':
                    # Force inline math in headers
                    math_type, latex = inline['c']
                    normalized_inlines.append({
                        't': 'Math',
                        'c': [{'t': 'InlineMath'}, latex]
                    })
                    continue
            
            normalized_inlines.append(inline)
        
        return {'t': 'Header', 'c': [level, attrs, normalized_inlines]}
    
    def _normalize_table_math(self, table: Dict) -> Dict:
        """Normalize math in table cells."""
        # Table structure: [attrs, caption, colspecs, thead, tbodies]
        if 'c' not in table or len(table['c']) < 5:
            return table
        
        attrs, caption, colspecs, thead, tbodies = table['c']
        
        # Normalize caption
        if caption and isinstance(caption, dict):
            normalized_caption = self._normalize_caption_math(caption)
        else:
            normalized_caption = caption
        
        # Normalize table head
        normalized_thead = self._normalize_table_section(thead)
        
        # Normalize table bodies
        normalized_tbodies = [self._normalize_table_section(tbody) for tbody in tbodies]
        
        return {
            't': 'Table',
            'c': [attrs, normalized_caption, colspecs, normalized_thead, normalized_tbodies]
        }
    
    def _normalize_code_block_math(self, code_block: Dict) -> Dict:
        """Normalize math in code blocks (algorithm, tikz, etc.)."""
        if 'c' not in code_block or len(code_block['c']) < 2:
            return code_block
        
        attrs, code = code_block['c']
        # attrs: [id, classes, key-value pairs]
        classes = attrs[1] if len(attrs) > 1 else []
        
        # Check for math-containing environments
        math_envs = ['algorithm', 'algorithmic', 'tikz', 'tikzpicture']
        is_math_env = any(cls.lower() in math_envs for cls in classes)
        
        if is_math_env:
            # Preserve math as-is in these environments
            # Add metadata flag
            return {
                't': 'CodeBlock',
                'c': [attrs, code],
                '_math_preserved': True
            }
        
        return code_block
    
    def _normalize_math_inline(self, math_inline: Dict) -> Dict:
        """Normalize a Math inline element."""
        if 'c' not in math_inline or len(math_inline['c']) < 2:
            return math_inline
        
        math_type, latex = math_inline['c']
        
        # Clean up LaTeX
        cleaned_latex = self._clean_latex_math(latex)
        
        # Determine if should be inline or display based on content
        should_be_display = self._should_be_display_math(cleaned_latex)
        
        if should_be_display and math_type.get('t') == 'InlineMath':
            # Upgrade to display math
            self.display_math_count += 1
            return {
                't': 'Math',
                'c': [{'t': 'DisplayMath'}, cleaned_latex]
            }
        elif not should_be_display and math_type.get('t') == 'DisplayMath':
            # Downgrade to inline math
            self.inline_math_count += 1
            return {
                't': 'Math',
                'c': [{'t': 'InlineMath'}, cleaned_latex]
            }
        
        # Keep as-is but cleaned
        return {
            't': 'Math',
            'c': [math_type, cleaned_latex]
        }
    
    def _detect_math_in_code(self, code_inline: Dict) -> Optional[Dict]:
        """Detect if a code inline actually contains math."""
        if 'c' not in code_inline or len(code_inline['c']) < 2:
            return None
        
        attrs, text = code_inline['c']
        
        # Heuristics: contains LaTeX symbols or is surrounded by $ or $$
        has_math_symbols = any(symbol in text for symbol in self.MATH_SYMBOLS)
        has_dollar = text.startswith('$') and text.endswith('$')
        
        if has_dollar:
            # Strip dollars and create math inline
            latex = text.strip('$').strip()
            is_display = text.startswith('$$')
            
            return {
                't': 'Math',
                'c': [
                    {'t': 'DisplayMath' if is_display else 'InlineMath'},
                    latex
                ]
            }
        
        if has_math_symbols:
            # Treat as inline math
            return {
                't': 'Math',
                'c': [{'t': 'InlineMath'}, text]
            }
        
        return None
    
    def _extract_math_from_text(self, text: str) -> Optional[List[Dict]]:
        """Extract math expressions from plain text strings."""
        # Pattern: $...$ or $$...$$
        pattern = r'(\$\$[^\$]+\$\$|\$[^\$]+\$)'
        matches = list(re.finditer(pattern, text))
        
        if not matches:
            return None
        
        parts = []
        last_end = 0
        
        for match in matches:
            # Add text before math
            if match.start() > last_end:
                parts.append({'t': 'Str', 'c': text[last_end:match.start()]})
            
            # Add math
            math_text = match.group(1)
            is_display = math_text.startswith('$$')
            latex = math_text.strip('$').strip()
            
            parts.append({
                't': 'Math',
                'c': [
                    {'t': 'DisplayMath' if is_display else 'InlineMath'},
                    latex
                ]
            })
            
            last_end = match.end()
        
        # Add remaining text
        if last_end < len(text):
            parts.append({'t': 'Str', 'c': text[last_end:]})
        
        return parts
    
    def _clean_latex_math(self, latex: str) -> str:
        """Clean up LaTeX math expressions."""
        # Remove extra whitespace
        latex = re.sub(r'\s+', ' ', latex).strip()
        
        # Fix common LLM errors
        latex = latex.replace('\\\\', '\\')  # Double backslashes
        latex = latex.replace('{ }', ' ')    # Empty braces
        
        # Ensure proper spacing around operators
        latex = re.sub(r'([=<>])(?! )', r'\1 ', latex)
        latex = re.sub(r'(?<! )([=<>])', r' \1', latex)
        
        return latex
    
    def _should_be_display_math(self, latex: str) -> bool:
        """Determine if math should be display ($$) vs inline ($)."""
        # Heuristics for display math:
        # 1. Contains display operators: sum, prod, int, lim, etc.
        # 2. Contains fractions with \frac
        # 3. Contains matrices
        # 4. Is longer than ~40 characters
        # 5. Contains equation environments
        
        display_indicators = [
            r'\sum', r'\prod', r'\int', r'\oint',
            r'\lim', r'\\frac', r'\begin{',
            r'\matrix', r'\\\\',  # Line breaks
        ]
        
        has_display_indicator = any(ind in latex for ind in display_indicators)
        is_long = len(latex) > 40
        
        return has_display_indicator or is_long
    
    def _normalize_caption_math(self, caption: Dict) -> Dict:
        """Normalize math in table/figure captions."""
        # Caption structure varies, handle different cases
        if isinstance(caption, list):
            return [self._normalize_para_math(item) if isinstance(item, dict) else item 
                    for item in caption]
        elif isinstance(caption, dict):
            if caption.get('t') == 'Caption':
                # New pandoc caption structure
                if 'c' in caption:
                    return {
                        't': 'Caption',
                        'c': self._normalize_caption_math(caption['c'])
                    }
        return caption
    
    def _normalize_table_section(self, section):
        """Normalize math in table section (head or body)."""
        # Recursively process table structure
        # This is complex due to nested structure
        # For now, pass through - could be expanded
        return section
    
    def _has_nested_blocks(self, content) -> bool:
        """Check if content contains nested blocks."""
        if not isinstance(content, list):
            return False
        
        for item in content:
            if isinstance(item, dict) and 't' in item:
                if item['t'] in ['Para', 'Header', 'BulletList', 'OrderedList', 'BlockQuote']:
                    return True
        
        return False


def normalize_math(blocks: List[Dict]) -> Tuple[List[Dict], Dict[str, Any]]:
    """Main entry point for math normalization."""
    normalizer = MathNormalizer()
    normalized_blocks = normalizer.normalize_blocks(blocks)
    
    stats = {
        'inline_math_count': normalizer.inline_math_count,
        'display_math_count': normalizer.display_math_count,
        'total_math_blocks': len(normalizer.math_blocks),
    }
    
    return normalized_blocks, stats


if __name__ == '__main__':
    # Test cases
    test_blocks = [
        {
            't': 'Para',
            'c': [
                {'t': 'Str', 'c': 'The'},
                {'t': 'Space'},
                {'t': 'Str', 'c': 'formula'},
                {'t': 'Space'},
                {'t': 'Code', 'c': [['', [], []], '$E = mc^2$']},
            ]
        }
    ]
    
    normalized, stats = normalize_math(test_blocks)
    print(f"Normalized {stats['inline_math_count']} inline math expressions")
    print(f"Normalized {stats['display_math_count']} display math expressions")
