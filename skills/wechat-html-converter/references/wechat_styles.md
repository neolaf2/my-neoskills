# WeChat Official Account Default Styles

This document defines the default inline styles applied to HTML elements for WeChat Official Account articles.

## Typography

### Headings

**H2 (Main Heading)**
```
font-size: 22px
font-weight: bold
line-height: 1.6
color: #333
margin: 20px 0 10px 0
```

**H3 (Sub Heading)**
```
font-size: 18px
font-weight: bold
line-height: 1.6
color: #333
margin: 15px 0 8px 0
```

### Paragraphs

**P (Body Text)**
```
font-size: 16px
line-height: 1.75
color: #333
margin: 10px 0
```

**LI (List Item)**
```
font-size: 16px
line-height: 1.75
color: #333
margin: 5px 0
```

## Code Formatting

### Inline Code

**SPAN (for inline code)**
```
background-color: #f5f5f5
color: #d73a49
font-size: 14px
padding: 2px 4px
```

### Code Blocks

**P (for code blocks, converted from <pre><code>)**
```
background-color: #f6f8fa
color: #24292e
font-size: 14px
line-height: 1.6
padding: 16px
margin: 10px 0
```

## Special Elements

### Blockquotes

**P (for quotes, converted from <blockquote>)**
```
background-color: #f9f9f9
color: #666
padding: 10px 15px
margin: 10px 0
border-left: 4px solid #ddd
```

### Links

**A (Hyperlinks)**
```
color: #0366d6
text-decoration: underline
```

## Tables

**TABLE**
```
border-collapse: collapse
margin: 10px 0
font-size: 14px
```

**TH (Table Header)**
```
background-color: #f6f8fa
color: #24292e
font-weight: bold
padding: 8px
text-align: left
border: 1px solid #ddd
```

**TD (Table Cell)**
```
padding: 8px
border: 1px solid #ddd
color: #333
```

## Color Palette

### Primary Colors
- Text: `#333` (dark gray)
- Code text: `#24292e` (darker gray)
- Quote text: `#666` (medium gray)
- Link: `#0366d6` (blue)
- Inline code: `#d73a49` (red)

### Background Colors
- Code inline: `#f5f5f5` (light gray)
- Code block: `#f6f8fa` (lighter gray)
- Quote: `#f9f9f9` (very light gray)
- Table header: `#f6f8fa` (lighter gray)

### Border Colors
- Table borders: `#ddd` (light gray)
- Quote left border: `#ddd` (light gray)

## Customization

To customize these styles:

1. Edit the `WECHAT_STYLES` dictionary in `scripts/convert_to_wechat.py`
2. Modify the values for each element
3. Ensure all properties are in the allowed list:
   - color
   - background-color
   - font-size
   - font-weight
   - line-height
   - text-align

## WeChat Editor Best Practices

### Font Sizes
- Keep body text at 16px for readability on mobile
- Use 22px for main headings, 18px for subheadings
- Reduce code to 14px for density

### Line Height
- Use 1.75 for body text (comfortable reading)
- Use 1.6 for headings and code blocks

### Colors
- Use high contrast for text (#333 on white)
- Subtle backgrounds for code (#f6f8fa)
- Keep links visually distinct (#0366d6)

### Spacing
- Add margins between paragraphs (10px)
- Increase heading margins for visual hierarchy
- Use padding in code blocks for breathing room

### Mobile Considerations
- WeChat articles are primarily read on mobile
- Avoid very small fonts (<14px)
- Ensure adequate padding and margins
- Test readability on mobile devices
