# Transcript Formatting Reference

## Expected Input Format

The transformation script expects markdown transcripts in the following format:

### Standard Format

```markdown
# Debate Title

Date: 2024-12-31
Topic: AI Ethics and Governance

**Speaker One** [00:01:23]: Opening statement here. This can span multiple lines and include various markdown formatting like **bold** and *italic* text.

**Speaker Two** [00:02:45]: Response from the second speaker. The content continues until the next speaker marker appears.

**Speaker One** [00:04:12]: Follow-up comments...
```

### Alternative Format (Without Timestamps)

```markdown
# Discussion on Neural Architecture

**Alice:** I think the key innovation in transformer models is the attention mechanism.

**Bob:** I agree, but I'd argue that the positional encoding is equally important for understanding sequence order.

**Alice:** That's a good point. Let me expand on why...
```

## Speaker Formatting Rules

### Speaker Name Detection

- Must be wrapped in `**double asterisks**`
- Can include full names: `**Dr. Jane Smith**`
- Can include titles: `**Professor Chen**`
- Can include roles: `**Moderator**`

### Timestamp Format

- Optional but recommended
- Enclosed in square brackets: `[HH:MM:SS]` or `[MM:SS]`
- Follows speaker name
- Examples:
  - `[00:15:30]` - 15 minutes, 30 seconds
  - `[1:45:22]` - 1 hour, 45 minutes, 22 seconds
  - `[5:30]` - 5 minutes, 30 seconds

### Content Separator

- Use colon `:` after speaker name/timestamp
- Optional but improves readability
- Content can start on same line or next line

## Markdown Formatting Support

The following markdown formatting will be preserved in the PDF:

### Text Styling

- **Bold**: `**text**` → **text**
- *Italic*: `*text*` → *text*
- Inline code: `` `code` `` → `code`

### Unsupported in Current Version

These will be converted to plain text:
- Links: `[text](url)`
- Images: `![alt](url)`
- Block quotes: `> quote`
- Code blocks: ` ```code``` `
- Lists (bullets/numbered)

## Metadata Extraction

### Frontmatter (YAML)

```markdown
---
title: AI Debate Championship 2024
date: 2024-12-31
location: Virtual Conference
moderator: Dr. Smith
---
```

### Inline Metadata

```markdown
# AI Ethics Debate

**Date:** December 31, 2024
**Location:** Stanford University
**Moderator:** Dr. Jane Smith

**Speaker One**: ...
```

## Complete Example

```markdown
---
title: The Future of AGI
date: 2024-12-31
location: MIT AI Lab
duration: 45 minutes
---

# The Future of Artificial General Intelligence

Participants: Dr. Sarah Chen (Proponent), Prof. Marcus Wright (Skeptic)

**Dr. Sarah Chen** [00:00:15]: Thank you for having me. I believe we're on the cusp of achieving AGI within the next decade. The recent breakthroughs in *multimodal learning* and **reasoning capabilities** suggest that we're closer than many skeptics believe.

**Prof. Marcus Wright** [00:01:42]: I appreciate your optimism, Sarah, but I must respectfully disagree. While we've made impressive progress, I think claims of AGI within a decade are premature. Let me explain why the `hard problem of consciousness` remains unsolved.

**Dr. Sarah Chen** [00:03:20]: Marcus, I hear your concerns about consciousness, but I'd argue that consciousness isn't a prerequisite for AGI. We can have general intelligence without necessarily achieving human-like consciousness.

**Prof. Marcus Wright** [00:05:05]: That's an interesting distinction. Could you elaborate on what you mean by "general intelligence" in this context?
```

## PDF Output Features

### Layout Elements

1. **Title Page**
   - Centered title with custom styling
   - Subtitle with date
   - Metadata display

2. **Participants Section**
   - Formatted table
   - Speaker names and roles
   - Color-coded for visual distinction

3. **Transcript Content**
   - Speaker names in bold with color coding
   - Timestamps in italics and gray
   - Justified paragraph text
   - Appropriate spacing between turns
   - Page break prevention for turns

### Visual Enhancements

- **Color Palette**: Professional colors for each speaker
- **Typography**: Helvetica font family with size hierarchy
- **Spacing**: Consistent margins and padding
- **Dividers**: Subtle spacing between turns
- **Keep-Together**: Prevents turns from breaking across pages

### Customization Options

To customize colors, edit the `SPEAKER_COLORS` dictionary in the script:

```python
SPEAKER_COLORS = {
    0: "#2c3e50",  # Dark blue-gray
    1: "#c0392b",  # Dark red
    2: "#16a085",  # Teal
    3: "#8e44ad",  # Purple
    4: "#d68910",  # Gold
    5: "#27ae60",  # Green
}
```

## Common Issues

### Issue: Speaker not detected

**Cause**: Missing double asterisks
```markdown
Speaker Name: content  # ❌ Won't work
**Speaker Name**: content  # ✅ Works
```

### Issue: Content appears under wrong speaker

**Cause**: Missing blank line between turns
```markdown
**Speaker One**: First statement
**Speaker Two**: Second statement  # ❌ Might merge

**Speaker One**: First statement

**Speaker Two**: Second statement  # ✅ Clear separation
```

### Issue: Timestamp not displaying

**Cause**: Incorrect bracket format
```markdown
**Speaker** (00:15:30): content  # ❌ Parentheses
**Speaker** [00:15:30]: content  # ✅ Square brackets
```

## Performance Considerations

- Large transcripts (>500 turns) may take 10-20 seconds to process
- PDF file size typically 50-200 KB for standard transcripts
- Memory usage scales with transcript length (approximately 1-2 MB per 100 turns)
