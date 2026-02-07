---
name: debate-transcript-formatter
description: Transform AI debate transcripts from markdown format into professionally
  formatted PDF documents with enhanced visual layout, color-coded speakers, timestamps,
  and clean typography. Use when the user needs to convert raw markdown debate/discussion/interview
  transcripts into polished PDFs for distribution, archival, or presentation. Triggers
  on requests to format transcripts, clean up debate documents, create PDF from discussion
  notes, or improve transcript layout and readability.
version: 0.1.0
author: ''
tags:
- claude:local
---

# Debate Transcript Formatter

Transform raw markdown debate transcripts into professionally formatted documents using **pandoc** or standalone formatters.

## Formatting Approaches

### 1. Pandoc-Based Formatter (Recommended) ⭐

Uses your local pandoc installation for professional-grade output with proper markdown parsing.

**✅ Advantages:**
- Proper markdown parsing (no raw tags like `**text**` in output)
- Correct paragraph separation
- Full LaTeX support (citations, headers, footers, cross-references)
- Math equations, tables, complex formatting
- Works with your existing pandoc templates
- Industry-standard approach

**Requires:** Pandoc installed on your system

```bash
# Convert markdown to PDF
python scripts/pandoc_formatter.py debate.md debate.pdf

# Convert to LaTeX
python scripts/pandoc_formatter.py debate.md debate.tex

# Use custom template
python scripts/pandoc_formatter.py debate.md debate.pdf \
    --template ~/Local/Papers/markdown-paper/templates/debate.latex
```

### 2. Standalone Formatters (Alternative)

Self-contained formatters that work without pandoc:

**LaTeX Generator** (for Overleaf):
```bash
# Generate Overleaf-ready zip package
python scripts/latex_formatter.py transcript.md output.zip

# Or standalone LaTeX file
python scripts/latex_formatter.py transcript.md output.tex
```

**Direct PDF** (quick output):
```bash
python scripts/transform_transcript.py transcript.md output.pdf
```

⚠️ **Note:** Standalone formatters use regex parsing which may leave raw markdown tags in output. For production use, prefer the pandoc-based approach.

## Quick Start

### Using Pandoc (Recommended for Best Results)

**Prerequisites:**
```bash
# Install pandoc (if not already installed)
brew install pandoc  # macOS
# or apt install pandoc  # Linux
# or download from https://pandoc.org/installing.html

# Copy debate template to your templates directory
cp templates/debate.latex ~/Local/Papers/markdown-paper/templates/
```

**Basic Usage:**
```bash
# Your markdown file with proper frontmatter
python scripts/pandoc_formatter.py debate.md debate.pdf

# With custom template
python scripts/pandoc_formatter.py debate.md debate.pdf \
    --template ~/Local/Papers/markdown-paper/templates/debate.latex
```

**Your Markdown Format:**
```markdown
---
title: 考试该用AI吗？一场正反方大辩论
date: 2024-12-31
topic: 考试中是否应该允许使用人工智能
---

# Main Title

## Section 1

Content with **bold** and *italic* text.

1. Numbered lists work properly
2. Paragraph separation is correct

### Subsection

More content...
```

### Using Pandoc (Recommended for Best Results)

### LaTeX Output (Recommended - Overleaf-Ready Package)

```bash
# Generate Overleaf-ready zip package (includes README, instructions)
python scripts/latex_formatter.py input_transcript.md output.zip

# Or generate standalone LaTeX file only
python scripts/latex_formatter.py input_transcript.md output.tex
```

**Benefits of LaTeX/Overleaf workflow:**
- 📦 **One-click upload**: Zip contains everything needed for Overleaf
- 🎨 **Professional typesetting**: XeLaTeX quality
- 🌏 **Perfect CJK support**: Chinese, Japanese, Korean render flawlessly
- 📖 **Includes documentation**: README and compilation guide in package
- ✏️ **Easy customization**: Full control over colors, fonts, spacing
- 🔄 **No dependencies**: No local installation needed (use Overleaf)

**Overleaf workflow:**
1. Generate: `python scripts/latex_formatter.py debate.md debate.zip`
2. Upload to [Overleaf](https://www.overleaf.com)
3. Set compiler to XeLaTeX
4. Click Recompile → Download PDF

### PDF Output (Quick Direct Output)

```bash
python scripts/transform_transcript.py input_transcript.md output_transcript.pdf
```

Best for English-only transcripts when you need immediate output without LaTeX.

### Expected Input Format

Markdown transcripts should follow this structure:

```markdown
# Debate Title

**Speaker Name** [HH:MM:SS]: Content of the statement...

**Another Speaker** [HH:MM:SS]: Response and discussion...
```

For detailed formatting requirements and examples, see `references/formatting_guide.md`.

## Domain Model

The transformation follows a layered architecture:

### Entity Layer
- **Transcript**: Container for the entire debate (title, date, participants, turns, metadata)
- **Speaker**: Participant with name, optional role, and assigned color
- **Turn**: Single speaking instance (speaker, timestamp, content, turn number)

### Process Layer
1. **Parse**: Extract structured data from markdown using regex patterns
2. **Transform**: Map markdown entities to domain objects
3. **Format**: Apply visual styling and layout rules
4. **Generate**: Produce PDF using ReportLab library

## Installation Requirements

The script requires ReportLab for PDF generation:

```bash
pip install reportlab --break-system-packages
```

If ReportLab is not installed, the script will provide clear error messages.

## Features

### Two Output Formats

1. **PDF (ReportLab)**: Quick direct PDF generation for simple transcripts
2. **LaTeX**: Professional typesetting for complex/multilingual documents

### Visual Enhancements

1. **Color-Coded Speakers**: Each participant gets a distinct color from a professional palette
2. **Title Page**: Centered title, date, and metadata display
3. **Participants Section**: Formatted table with speaker information
4. **Typography Hierarchy**: Different font sizes and weights for titles, speakers, and content
5. **Timestamp Display**: Italicized, gray timestamps for temporal context
6. **Turn Separation**: Consistent spacing with page-break prevention (PDF) or vspace (LaTeX)
7. **Justified Text**: Professional paragraph alignment

### Supported Markdown

The formatter preserves these markdown elements:
- **Bold text**: `**text**`
- *Italic text*: `*text*`
- Inline code: `` `code` ``

### Metadata Extraction

The parser automatically extracts:
- Title (from `# Heading` or YAML frontmatter)
- Date (from various date formats)
- YAML frontmatter metadata
- Participant names and roles

## Choosing Output Format

### Use PDF Output When:
- Transcript is primarily English/Latin characters
- You need immediate output without compilation
- Simple formatting is sufficient
- No LaTeX environment available

### Use LaTeX Output When:
- Transcript contains Chinese, Japanese, Korean, or other CJK text
- You want professional typesetting quality
- You need full customization control
- You have access to Overleaf or local LaTeX installation
- You're comfortable with LaTeX compilation

**Recommendation**: For any transcript with CJK characters, use LaTeX output for best results.

## Advanced Usage

### Enhanced Package with Images, Fonts, and Assets

```bash
# Package with speaker photos and logos
python scripts/enhanced_packager.py transcript.tex output.zip -i ./images

# Package with custom fonts
python scripts/enhanced_packager.py transcript.tex output.zip -f ./fonts

# Complete package with all assets
python scripts/enhanced_packager.py transcript.tex output.zip \
    -i ./images \
    -f ./fonts \
    -a ./assets \
    -m transcript.md  # Auto-detect image references
```

**Supported asset types:**
- 📸 **Images**: PNG, JPG, PDF, SVG (speaker photos, logos, charts)
- 🔤 **Fonts**: TTF, OTF, WOFF (custom typography)
- 📎 **Assets**: Branding guides, backgrounds, supporting docs

See `references/assets_guide.md` for comprehensive asset management guide.

### Overleaf Package Generation

```bash
# Generate complete Overleaf project
python scripts/latex_formatter.py transcript.md project.zip

# Upload project.zip to Overleaf
# The zip contains:
#   - main.tex (your formatted transcript)
#   - README.md (quick start guide)
#   - COMPILATION.md (detailed instructions)
```

### Standalone LaTeX File

```bash
# Generate .tex file only (for local compilation)
python scripts/latex_formatter.py transcript.md output.tex

# Compile locally
xelatex output.tex
```

### Direct PDF Generation

```bash
# Custom output location
python scripts/transform_transcript.py transcript.md /path/to/output.pdf
```

### Batch Processing

```bash
# Generate Overleaf packages for all transcripts
for file in *.md; do
    python scripts/latex_formatter.py "$file" "${file%.md}.zip"
done

# Or generate PDFs directly
for file in *.md; do
    python scripts/transform_transcript.py "$file"
done
```

### Workflow Integration

The script can be integrated into document processing pipelines:

```python
from transform_transcript import TranscriptParser, PDFFormatter

# Parse markdown
parser = TranscriptParser()
transcript = parser.parse(markdown_content)

# Generate PDF
formatter = PDFFormatter()
formatter.format_to_pdf(transcript, "output.pdf")
```

## Customization

### Speaker Colors

Edit the `SPEAKER_COLORS` dictionary in `scripts/transform_transcript.py`:

```python
SPEAKER_COLORS = {
    0: "#2c3e50",  # Dark blue-gray
    1: "#c0392b",  # Dark red
    2: "#16a085",  # Teal
    # Add more colors as needed
}
```

### Typography Styles

Modify the `_create_styles()` method in the `PDFFormatter` class to adjust:
- Font families
- Font sizes
- Colors
- Spacing
- Alignment

## Reference Materials

- **Formatting Guide**: See `references/formatting_guide.md` for complete input format specifications, examples, and troubleshooting
- **Domain Model**: The script uses dataclasses for type-safe entity modeling following domain-driven design principles

## Output Structure

Generated PDFs include:

1. **Title Page**
   - Debate title (large, centered, bold)
   - Date and metadata (centered, gray)
   
2. **Participants Section**
   - Table of speakers with roles
   - Color-coded for reference
   
3. **Transcript Content**
   - Turn-by-turn dialogue
   - Speaker names in color
   - Timestamps in gray italics
   - Justified content paragraphs
   - Consistent spacing

## Error Handling

The script provides clear error messages for:
- Missing input files
- Invalid markdown format
- Missing dependencies (ReportLab)
- PDF generation failures

All errors include actionable guidance for resolution.

## Performance

- Typical processing time: <5 seconds for 100-turn transcripts
- PDF file size: 50-200 KB for standard transcripts
- Memory efficient: Handles large transcripts (500+ turns)

## Property Graph Analogy

Think of the transformation as a graph traversal:
- **Nodes**: Speakers (vertices) and Turns (vertices)
- **Edges**: Sequential flow between turns, speaker-to-turn relationships
- **Properties**: Timestamps, content, colors, formatting metadata

The parser builds this graph from linear markdown, then the formatter renders it spatially in PDF form.
