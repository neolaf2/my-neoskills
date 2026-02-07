#!/usr/bin/env python3
"""
Stage 2 Title Cleanup Module

Normalizes document heading structure:
1. Removes markdown-style formatting (bold, italics) from titles
2. Strips numbering prefixes (e.g., "3. Section" → "Section")
3. Builds proper hierarchical structure (Title → Chapter → Section → Subsection...)
4. Repairs broken heading hierarchies
"""

import re
from typing import Dict, Any, List, Tuple, Optional


class TitleNormalizer:
    """Normalizes heading structure and formatting."""
    
    def __init__(self):
        self.heading_map = []  # Track heading structure
        self.hierarchy_repairs = 0
        self.format_cleanups = 0
    
    def normalize_headings(self, blocks: List[Dict]) -> Tuple[List[Dict], Dict[str, Any]]:
        """Normalize all headings in blocks."""
        # First pass: collect heading structure
        self._analyze_hierarchy(blocks)
        
        # Second pass: normalize headings
        normalized = []
        for block in blocks:
            if not isinstance(block, dict) or 't' not in block:
                normalized.append(block)
                continue
            
            if block['t'] == 'Header':
                normalized.append(self._normalize_header(block))
            else:
                normalized.append(block)
        
        stats = {
            'hierarchy_repairs': self.hierarchy_repairs,
            'format_cleanups': self.format_cleanups,
            'heading_structure': self.heading_map,
        }
        
        return normalized, stats
    
    def _analyze_hierarchy(self, blocks: List[Dict]):
        """Analyze and record heading hierarchy."""
        for block in blocks:
            if isinstance(block, dict) and block.get('t') == 'Header':
                if 'c' in block and len(block['c']) >= 3:
                    level, attrs, inlines = block['c']
                    text = self._extract_text_from_inlines(inlines)
                    self.heading_map.append({
                        'level': level,
                        'text': text,
                        'original_level': level,
                    })
    
    def _normalize_header(self, header: Dict) -> Dict:
        """Normalize a single header block."""
        if 'c' not in header or len(header['c']) < 3:
            return header
        
        level, attrs, inlines = header['c']
        
        # Step 1: Clean up inline formatting
        cleaned_inlines = self._clean_header_inlines(inlines)
        
        # Step 2: Remove numbering prefixes
        cleaned_inlines = self._remove_numbering(cleaned_inlines)
        
        # Step 3: Repair hierarchy level if needed
        corrected_level = self._correct_hierarchy_level(level, cleaned_inlines)
        
        # Step 4: Clean attributes
        cleaned_attrs = self._clean_header_attrs(attrs, cleaned_inlines)
        
        if corrected_level != level:
            self.hierarchy_repairs += 1
        
        return {
            't': 'Header',
            'c': [corrected_level, cleaned_attrs, cleaned_inlines]
        }
    
    def _clean_header_inlines(self, inlines: List[Dict]) -> List[Dict]:
        """Remove formatting (bold, italics) from header inlines."""
        cleaned = []
        
        for inline in inlines:
            if not isinstance(inline, dict) or 't' not in inline:
                cleaned.append(inline)
                continue
            
            inline_type = inline['t']
            
            # Remove formatting wrappers
            if inline_type in ['Strong', 'Emph', 'Strikeout', 'Superscript', 'Subscript']:
                # Extract content from formatting
                if 'c' in inline and isinstance(inline['c'], list):
                    # Recursively clean nested inlines
                    cleaned.extend(self._clean_header_inlines(inline['c']))
                    self.format_cleanups += 1
                    continue
            
            # Remove underline/highlight
            if inline_type == 'Underline':
                if 'c' in inline:
                    cleaned.extend(self._clean_header_inlines(inline['c']))
                    self.format_cleanups += 1
                    continue
            
            # Keep regular content
            cleaned.append(inline)
        
        return cleaned
    
    def _remove_numbering(self, inlines: List[Dict]) -> List[Dict]:
        """Remove numbering prefixes from header text."""
        if not inlines:
            return inlines
        
        # Check if first inline is a number pattern
        first = inlines[0]
        if isinstance(first, dict) and first.get('t') == 'Str':
            text = first['c']
            
            # Patterns to remove:
            # "1." "1.2." "I." "A." "(1)" "[1]" "Chapter 1:"
            patterns = [
                r'^(\d+\.)+\s*',           # 1. or 1.2. or 1.2.3.
                r'^[IVXivx]+\.\s*',         # I. or IV. (Roman numerals)
                r'^[A-Z]\.\s*',             # A. or B.
                r'^\(\d+\)\s*',             # (1) or (2)
                r'^\[\d+\]\s*',             # [1] or [2]
                r'^Chapter\s+\d+:?\s*',     # Chapter 1: or Chapter 1
                r'^Section\s+\d+:?\s*',     # Section 1: or Section 1
                r'^Part\s+\d+:?\s*',        # Part 1: or Part 1
                r'^\d+\s+-\s*',             # 1 - Title
            ]
            
            for pattern in patterns:
                match = re.match(pattern, text, re.IGNORECASE)
                if match:
                    # Remove the numbering prefix
                    cleaned_text = text[match.end():].strip()
                    if cleaned_text:
                        # Replace first inline with cleaned text
                        return [
                            {'t': 'Str', 'c': cleaned_text},
                            *inlines[1:]
                        ]
                    else:
                        # If nothing left, skip this inline
                        return inlines[1:]
        
        return inlines
    
    def _correct_hierarchy_level(self, level: int, inlines: List[Dict]) -> int:
        """Correct heading level based on content and context."""
        text = self._extract_text_from_inlines(inlines).lower()
        
        # Detect special heading types
        if any(kw in text for kw in ['abstract', 'introduction', 'conclusion', 'references', 'bibliography']):
            # These should typically be level 1 (sections)
            if level > 2:
                return 1
        
        # Check for hierarchy violations
        if len(self.heading_map) > 0:
            last_level = self.heading_map[-1]['level']
            
            # Can't jump more than 1 level down
            if level > last_level + 1:
                return last_level + 1
        
        # Ensure level is in valid range (1-6)
        return max(1, min(6, level))
    
    def _clean_header_attrs(self, attrs, inlines: List[Dict]) -> List:
        """Clean and regenerate header attributes."""
        # attrs: [id, classes, key-value pairs]
        if not isinstance(attrs, list) or len(attrs) < 3:
            attrs = ['', [], []]
        
        id_str, classes, kvs = attrs
        
        # Generate clean ID from heading text
        text = self._extract_text_from_inlines(inlines)
        clean_id = self._generate_id_from_text(text)
        
        # Keep existing classes but clean them
        clean_classes = [cls for cls in classes if cls and not cls.startswith('unnumbered')]
        
        return [clean_id, clean_classes, kvs]
    
    def _generate_id_from_text(self, text: str) -> str:
        """Generate a clean ID from heading text."""
        # Convert to lowercase
        id_str = text.lower()
        
        # Remove special characters
        id_str = re.sub(r'[^\w\s-]', '', id_str)
        
        # Replace spaces with hyphens
        id_str = re.sub(r'\s+', '-', id_str)
        
        # Remove multiple hyphens
        id_str = re.sub(r'-+', '-', id_str)
        
        # Trim hyphens from ends
        id_str = id_str.strip('-')
        
        return id_str or 'section'
    
    def _extract_text_from_inlines(self, inlines: List) -> str:
        """Extract plain text from inline elements."""
        text_parts = []
        
        for inline in inlines:
            if isinstance(inline, dict) and 't' in inline:
                if inline['t'] == 'Str':
                    text_parts.append(inline['c'])
                elif inline['t'] == 'Space':
                    text_parts.append(' ')
                elif inline['t'] in ['Strong', 'Emph', 'Code']:
                    # Recursively extract from formatted text
                    if 'c' in inline:
                        if isinstance(inline['c'], list):
                            text_parts.append(self._extract_text_from_inlines(inline['c']))
                        elif isinstance(inline['c'], str):
                            text_parts.append(inline['c'])
        
        return ''.join(text_parts).strip()


class HierarchyBuilder:
    """Builds proper document hierarchy from flat heading structure."""
    
    def __init__(self):
        self.hierarchy = {
            'title': None,      # Level 1 (if exists and is title-like)
            'sections': [],     # Level 1 sections
        }
    
    def build_hierarchy(self, blocks: List[Dict]) -> Dict[str, Any]:
        """Build hierarchical structure from blocks."""
        current_section = None
        current_subsection = None
        
        for block in blocks:
            if isinstance(block, dict) and block.get('t') == 'Header':
                if 'c' in block and len(block['c']) >= 3:
                    level, attrs, inlines = block['c']
                    text = self._extract_text(inlines)
                    
                    if level == 1:
                        # Check if it's the title or a section
                        if not self.hierarchy['title'] and self._is_title(text):
                            self.hierarchy['title'] = text
                        else:
                            current_section = {'title': text, 'subsections': []}
                            self.hierarchy['sections'].append(current_section)
                            current_subsection = None
                    
                    elif level == 2 and current_section:
                        current_subsection = {'title': text, 'subsubsections': []}
                        current_section['subsections'].append(current_subsection)
                    
                    elif level == 3 and current_subsection:
                        current_subsection['subsubsections'].append(text)
        
        return self.hierarchy
    
    def _is_title(self, text: str) -> bool:
        """Heuristic to determine if heading is document title."""
        text_lower = text.lower()
        
        # Not a title if it's a common section name
        common_sections = [
            'abstract', 'introduction', 'background', 'methods',
            'results', 'discussion', 'conclusion', 'references',
            'acknowledgments', 'appendix'
        ]
        
        return not any(section in text_lower for section in common_sections)
    
    def _extract_text(self, inlines: List) -> str:
        """Extract text from inlines."""
        text_parts = []
        for inline in inlines:
            if isinstance(inline, dict) and inline.get('t') == 'Str':
                text_parts.append(inline['c'])
            elif isinstance(inline, dict) and inline.get('t') == 'Space':
                text_parts.append(' ')
        return ''.join(text_parts)


def normalize_titles(blocks: List[Dict]) -> Tuple[List[Dict], Dict[str, Any]]:
    """Main entry point for title normalization."""
    normalizer = TitleNormalizer()
    normalized_blocks, stats = normalizer.normalize_headings(blocks)
    
    # Build hierarchy
    builder = HierarchyBuilder()
    hierarchy = builder.build_hierarchy(normalized_blocks)
    stats['document_hierarchy'] = hierarchy
    
    return normalized_blocks, stats


if __name__ == '__main__':
    # Test cases
    test_blocks = [
        {
            't': 'Header',
            'c': [
                1,
                ['intro', [], []],
                [
                    {'t': 'Strong', 'c': [
                        {'t': 'Str', 'c': '1.'},
                        {'t': 'Space'},
                        {'t': 'Str', 'c': 'Introduction'}
                    ]}
                ]
            ]
        }
    ]
    
    normalized, stats = normalize_titles(test_blocks)
    print(f"Repaired {stats['hierarchy_repairs']} hierarchy issues")
    print(f"Cleaned {stats['format_cleanups']} formatting issues")
    print(f"Document structure: {stats['document_hierarchy']}")
