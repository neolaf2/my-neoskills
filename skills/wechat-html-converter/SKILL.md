---
name: wechat-html-converter
description: "Convert Markdown, Word (docx), or HTML documents to WeChat Official\
  \ Account compatible HTML format. Use when user wants to convert documents for WeChat\
  \ public account posting, mentions \"\u5FAE\u4FE1\u516C\u4F17\u53F7\u683C\u5F0F\"\
  , \"\u8F6C\u6362\u6210\u516C\u4F17\u53F7\", or needs sanitized HTML with inline\
  \ styles for WeChat editor. Handles .md, .docx, and .html files."
version: 0.1.0
author: ''
tags:
- claude:local
---

# WeChat HTML Converter

Convert documents (Markdown, Word, HTML) to WeChat Official Account compatible HTML format that can be copy/pasted directly into the WeChat post editor.

## Quick Start

### Basic Conversion

```bash
python scripts/convert_to_wechat.py input.md output.html
```

Supported input formats:
- Markdown (`.md`)
- Word (`.docx`)
- HTML (`.html`)

### Conversion Workflow

1. **Read input file** - Detect format and parse content
2. **Convert to HTML** - Transform to standard HTML
3. **Sanitize** - Apply WeChat restrictions (allowed tags, inline styles only)
4. **Style** - Apply default WeChat article styles
5. **Output** - Generate copy/paste ready HTML

## WeChat HTML Restrictions

### Allowed Tags Only
```
p, h2, h3, ul, ol, li, span, img, a, table, tr, th, td
```

### CSS Policy
- **Inline styles only** - No `<style>` tags or external CSS
- **Allowed properties**: color, background-color, font-size, font-weight, line-height, text-align
- **Forbidden**: class, id attributes

### Forbidden Elements
- `<script>`, `<style>`, `<iframe>`
- `<h1>` (use `<h2>` instead)
- `<div>` (use `<p>` or `<span>`)

## Conversion Rules

### Headings
- `# H1` → `<h2>` (WeChat doesn't allow h1)
- `## H2` → `<h2>`
- `### H3` → `<h3>`
- Default styles from `references/wechat_styles.md`

### Text Formatting
- **Bold** → `<span style="font-weight: bold;">`
- *Italic* → `<span style="font-style: italic;">`
- Inline code → `<span>` with background color

### Lists
- Unordered lists → `<ul><li>`
- Ordered lists → `<ol><li>`
- Nested lists supported

### Code Blocks
Convert to `<p>` with:
- Background color for code appearance
- Monospace font
- Preserve line breaks

### Images
- Keep `<img>` with `src` attribute
- **Note**: Images must be uploaded to WeChat separately
- Add placeholder comment if needed

### Tables
- Preserve table structure: `<table><tr><th><td>`
- Apply border styles inline

### Links
- Preserve `<a href="">` tags
- Inline color styling

## Usage Examples

### Example 1: Convert Markdown to WeChat HTML

```python
# User uploads a markdown file
# Claude uses the script to convert
python scripts/convert_to_wechat.py article.md wechat_article.html
```

### Example 2: Convert Word Document

```python
python scripts/convert_to_wechat.py report.docx wechat_report.html
```

### Example 3: Sanitize Existing HTML

```python
python scripts/convert_to_wechat.py draft.html wechat_clean.html
```

## Default Styling

See `references/wechat_styles.md` for:
- Default font sizes for headings and paragraphs
- Color scheme recommendations
- Line height and spacing
- Code block styling
- Quote block styling

## Output

The script generates:
1. **HTML file** - Ready to copy/paste into WeChat editor
2. **Console summary** - Conversion statistics and warnings

## Tips

1. **Preview before posting**: Open the output HTML in a browser to verify
2. **Images**: Upload images to WeChat media library, then update `src` URLs
3. **Styling**: Modify `references/wechat_styles.md` to customize default styles
4. **Testing**: Use WeChat's preview feature to test before publishing
