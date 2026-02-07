# Cleanup Modules Deep Dive

This document explains the three cleanup modules in Stage 2 semantic normalization.

## Architecture Overview

Stage 2 applies cleanups in this order:

```
Pandoc AST
    ↓
Math Cleanup (stage2_math_cleanup.py)
    ↓
Title Cleanup (stage2_title_cleanup.py)
    ↓
Special Character Normalization (stage2_special_chars.py)
    ↓
Citation/Figure Extraction (stage2_normalize.py)
    ↓
Normalized AST
```

**Why this order?**
1. **Math first**: Preserves math semantics before character escaping
2. **Titles second**: Cleans structure before char normalization
3. **Special chars third**: Final pass to escape LaTeX-sensitive characters
4. **Extraction last**: Work on cleaned AST

## Math Cleanup Module

### Purpose
Normalize mathematical expressions to proper LaTeX format while preserving semantics.

### What It Does

**1. Detects Math in Multiple Formats**
- LaTeX: `$E=mc^2$` or `$$\sum_{i=1}^n$$`
- Code blocks containing math symbols: `` `\alpha` ``
- Plain text with LaTeX symbols: `The sum \sum_i`

**2. Context-Aware Math Mode Selection**

Inline math (`$...$`) for:
- Short expressions (< 40 chars)
- Math in headers
- Math in table cells
- Simple formulas

Display math (`$$...$$`) for:
- Long expressions (> 40 chars)
- Expressions with `\sum`, `\prod`, `\int`, `\lim`
- Fractions with `\frac`
- Matrices and equation environments
- Multi-line expressions

**3. Context Preservation**

Preserves math without modification in:
- Algorithm environments
- TikZ/PGF diagrams
- Already-formatted `\begin{equation}`
- Code listings

### Examples

**Input:**
```markdown
The formula `$E = mc^2$` is famous.

The integral $$\int_0^\infty e^{-x^2} dx = \frac{\sqrt{\pi}}{2}$$ converges.
```

**After Math Cleanup:**
```json
{
  "t": "Para",
  "c": [
    {"t": "Str", "c": "The formula"},
    {"t": "Math", "c": [{"t": "InlineMath"}, "E = mc^2"]},
    {"t": "Str", "c": "is famous."}
  ]
}
```

**Statistics Tracked:**
- `inline_math_count`: Number of inline math expressions
- `display_math_count`: Number of display math expressions

### Customization

To modify math detection, edit `stage2_math_cleanup.py`:

```python
# Add custom math symbols
MATH_SYMBOLS.update([r'\custom', r'\symbol'])

# Adjust display math threshold
def _should_be_display_math(self, latex: str) -> bool:
    # Your custom logic
    return len(latex) > 60  # Custom threshold
```

## Title Cleanup Module

### Purpose
Build proper hierarchical document structure by cleaning heading formatting and numbering.

### What It Does

**1. Removes Markdown Formatting**

Strips from headers:
- Bold: `**Title**` → `Title`
- Italics: `*Title*` → `Title`
- Strikethrough, underline, etc.

**2. Removes Numbering Prefixes**

Patterns removed:
- `1. Title` → `Title`
- `1.2.3. Title` → `Title`
- `I. Title` (Roman numerals) → `Title`
- `A. Title` → `Title`
- `(1) Title` → `Title`
- `[1] Title` → `Title`
- `Chapter 1: Title` → `Title`
- `Section 3 - Title` → `Title`

**3. Fixes Hierarchy**

Repairs broken heading levels:
- Can't skip levels (e.g., H1 → H3 becomes H1 → H2)
- Standard sections (Abstract, Introduction, etc.) promoted to H1 if needed
- Generates clean IDs: `Introduction` → id: `introduction`

**4. Builds Document Structure**

Creates hierarchical map:
```json
{
  "title": "Research Paper Title",
  "sections": [
    {
      "title": "Introduction",
      "subsections": [
        {
          "title": "Background",
          "subsubsections": ["History", "Prior Work"]
        }
      ]
    }
  ]
}
```

### Examples

**Input:**
```markdown
**1. Introduction**

### 2.1 Background
```

**After Title Cleanup:**
```markdown
Introduction  (level 1, id: introduction)

Background  (level 2, id: background)
```

**Statistics Tracked:**
- `hierarchy_repairs`: Number of level corrections
- `format_cleanups`: Number of formatting removals
- `document_hierarchy`: Full structure tree

### Customization

To adjust title detection, edit `stage2_title_cleanup.py`:

```python
# Add custom numbering patterns
patterns = [
    r'^Part\s+[IVX]+:?\s*',  # Part I:
    r'^Appendix\s+[A-Z]:?\s*',  # Appendix A:
]

# Customize hierarchy rules
def _correct_hierarchy_level(self, level, text):
    # Your custom logic
    if 'appendix' in text.lower():
        return 1  # Appendices always H1
```

## Special Characters Module

### Purpose
Properly escape LaTeX-sensitive characters and normalize typography.

### What It Does

**1. LaTeX Character Escaping**

Escapes these characters in text mode:
- `&` → `\&`
- `%` → `\%`
- `$` → `\$`
- `#` → `\#`
- `_` → `\_`
- `{` → `\{`
- `}` → `\}`
- `~` → `\textasciitilde{}`
- `^` → `\textasciicircum{}`
- `\` → `\textbackslash{}`

**2. Smart Quote Normalization**

Converts to LaTeX-style quotes:
- `"text"` → `` `text' ``
- `'text'` → `` `text' ``
- `"text"` (smart quotes) → `` `text' ``
- Context-aware: after space = opening, before space = closing

**3. Dash Normalization**

Distinguishes:
- `---` → em-dash (long dash for punctuation)
- `--` → en-dash (medium dash for ranges)
- `-` → hyphen (for compound words)

Converts unicode:
- `—` (unicode em-dash) → `---`
- `–` (unicode en-dash) → `--`

**4. Context Preservation**

Does NOT escape in:
- Math mode (`$...$`)
- Code blocks
- Raw LaTeX (`\command{}`)
- Already-escaped text

**5. Code Listings**

Ensures proper `\lstlisting` environment:
- Adds `listing` class to code blocks
- Preserves special chars in code
- Maintains language hints

### Examples

**Input:**
```markdown
The function foo_bar uses x^2 & y_test.

He said "Hello" -- nice to meet you.
```

**After Character Normalization:**
```
The function foo\_bar uses x\^{}2 \& y\_test.

He said ``Hello'' -- nice to meet you.
```

**Statistics Tracked:**
- `escapes_applied`: Number of character escapes
- `quotes_normalized`: Number of quote conversions
- `dashes_normalized`: Number of dash normalizations
- `preserved_contexts`: Number of skipped contexts

### Customization

To modify escaping behavior, edit `stage2_special_chars.py`:

```python
# Add custom escape characters
LATEX_SPECIAL_CHARS['@'] = r'\@'

# Adjust quote style
def _normalize_quoted(self, quoted_inline):
    # Use guillemets instead
    open_quote = {'t': 'RawInline', 'c': ['latex', '«']}
    close_quote = {'t': 'RawInline', 'c': ['latex', '»']}
```

## Integration Points

### How Modules Interact

**Math + Special Chars:**
- Math cleanup runs first
- Marks math contexts with `{'t': 'Math'}`
- Special chars module skips math contexts
- Result: Math expressions not double-escaped

**Titles + Special Chars:**
- Title cleanup removes formatting first
- Creates clean text in headers
- Special chars then escapes as needed
- Result: Clean headers without nested escaping

**All + Citation Extraction:**
- Cleanups prepare clean AST
- Citation extraction works on clean text
- Patterns match more reliably
- Result: Better citation detection

### Debugging

Check intermediate stats in `stage2_normalized.json`:

```json
{
  "_cleanup_stats": {
    "math": {
      "inline_math_count": 5,
      "display_math_count": 2
    },
    "titles": {
      "hierarchy_repairs": 3,
      "format_cleanups": 7,
      "document_hierarchy": {...}
    },
    "special_chars": {
      "escapes_applied": 42,
      "quotes_normalized": 8,
      "dashes_normalized": 3
    }
  }
}
```

## Performance Notes

**Complexity:**
- Math cleanup: O(n) where n = number of inlines
- Title cleanup: O(h) where h = number of headers
- Special chars: O(n) where n = number of inlines

**Typical document:**
- 1000 paragraphs
- 50 headers
- 100 math expressions
- Processing time: < 1 second

## Extension Guide

### Adding New Cleanup Module

1. Create `stage2_custom_cleanup.py`
2. Implement `normalize_custom(blocks) -> (blocks, stats)`
3. Import in `stage2_normalize.py`
4. Add to cleanup sequence:

```python
blocks, custom_stats = normalize_custom(blocks)
cleanup_stats['custom'] = custom_stats
```

### Cleanup Module Template

```python
#!/usr/bin/env python3
"""Stage 2 Custom Cleanup Module"""

from typing import Dict, Any, List, Tuple

class CustomNormalizer:
    def __init__(self):
        self.stats = {}
    
    def normalize_blocks(self, blocks: List[Dict]) -> List[Dict]:
        # Your normalization logic
        return blocks

def normalize_custom(blocks: List[Dict]) -> Tuple[List[Dict], Dict]:
    normalizer = CustomNormalizer()
    normalized = normalizer.normalize_blocks(blocks)
    return normalized, normalizer.stats
```

## Testing Cleanup Modules

Run individual module tests:

```bash
# Test math cleanup
python scripts/stage2_math_cleanup.py

# Test title cleanup
python scripts/stage2_title_cleanup.py

# Test special chars
python scripts/stage2_special_chars.py
```

Each module includes test cases in `if __name__ == '__main__'` block.
