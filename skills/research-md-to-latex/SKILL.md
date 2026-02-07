---
name: research-md-to-latex
description: Convert LLM-generated research markdown into publication-quality LaTeX
  through a multi-stage semantic pipeline. Use when transforming markdown from ChatGPT
  Deep Research, web scrapers, or other AI tools into academic papers, technical reports,
  or arXiv submissions. Handles citation normalization, figure management, and structural
  repair. Creates intermediate outputs at each pipeline stage for inspection and debugging.
version: 0.1.0
author: ''
tags:
- claude:local
---

# Research Markdown to LaTeX Conversion

A semantic-first pipeline for converting LLM-generated markdown into publication-quality LaTeX.

## Core Philosophy

This is NOT a simple "Markdown → LaTeX" converter. It's a semantic normalization → enrichment → synthesis pipeline that:

1. **Recovers intent** from LLM markdown's implicit semantics
2. **Normalizes** citations, figures, and structure
3. **Enriches** metadata via external APIs (CrossRef, arXiv)
4. **Synthesizes** clean LaTeX as code generation

Think: "Compile weakly structured semantic text into formal document language"

## Pipeline Stages

The pipeline preserves all intermediate outputs for inspection:

```
input.md
    ↓ Stage 1: Parse to AST
stage1_ast.json
    ↓ Stage 2: Semantic Normalization
stage2_normalized.json
    ↓ Stage 3: Metadata Enrichment
stage3_enriched.json
    ↓ Stage 4: LaTeX Synthesis
document.tex + references.bib
```

## Quick Start

```bash
# Run complete pipeline
python scripts/pipeline.py input.md -o ./output

# Individual stages
python scripts/stage1_parse.py input.md -o ast.json
python scripts/stage2_normalize.py ast.json -o normalized.json
python scripts/stage3_enrich.py normalized.json -o enriched.json -d ./output
python scripts/stage4_synthesize.py enriched.json -o document.tex -b references.bib
```

## What Gets Normalized

### Math Expressions
- LaTeX math: `$E=mc^2$` → proper inline math
- Display vs inline: context-aware decisions (long formulas → display mode)
- Math in sections: preserved with proper escaping
- Math in tables/algorithms: context-preserved
- MathML detection and conversion

### Citations
- `(Author, Year)` patterns → `\cite{author2023}`
- `[1]` references → structured citations
- Inline URLs to DOI/arXiv → BibTeX entries
- HTML links pretending to be citations

### Figures
- Markdown images `![](url)` → `figure` environments
- HTML `<img>` tags → proper figures with labels
- Remote images → downloaded and cached
- SVG → PDF conversion (when cairosvg available)

### Titles and Headings
- Remove markdown formatting: `**3. Section**` → `Section`
- Strip numbering prefixes: `1.2.3 Title` → `Title`
- Fix hierarchy: repair broken heading levels
- Generate clean IDs from heading text

### Special Characters
- LaTeX escaping: `&` → `\&`, `_` → `\_`, `^` → `\^`
- Smart quotes: `""` → LaTeX-style `` `` and `''`
- Dashes: distinguish `---` (em-dash), `--` (en-dash), `-` (hyphen)
- Code listings: preserve `\lstlisting` environments
- Preserve math mode: don't escape chars in `$...$`

### Structure
- Broken heading hierarchies → repaired
- Lists as argument flow → converted to paragraphs (when appropriate)
- Bold used for emphasis → proper `\emph{}` or `\textbf{}`

## When to Use Each Stage Independently

**Stage 1 only**: Inspect AST structure before normalization

**Stages 1-2**: See what citations/figures were detected

**Stages 1-3**: Test citation resolution without generating LaTeX

**Full pipeline**: Standard usage for complete conversion

## Bundled Resources

### Scripts (`scripts/`)

**Pipeline orchestration:**
- **`pipeline.py`**: Main orchestrator - runs all stages, preserves intermediates

**Stage 1 - Parsing:**
- **`stage1_parse.py`**: Markdown → Pandoc AST using pandoc

**Stage 2 - Semantic Normalization:**
- **`stage2_normalize.py`**: Main normalization coordinator
- **`stage2_math_cleanup.py`**: Math expression normalization (LaTeX, MathML, inline/display)
- **`stage2_title_cleanup.py`**: Heading cleanup (remove formatting, fix hierarchy)
- **`stage2_special_chars.py`**: Character escaping and normalization

**Stage 3 - Enrichment:**
- **`stage3_enrich.py`**: Metadata enrichment (BibTeX resolution, figure downloads)

**Stage 4 - Synthesis:**
- **`stage4_synthesize.py`**: LaTeX code generation

### References (`references/`)

- **`schema.md`**: JSON schema for intermediate formats - read when debugging or extending
- **`examples.md`**: Concrete usage examples - read for patterns and troubleshooting
- **`cleanup_details.md`**: Deep dive into cleanup modules - read when customizing normalization

## Dependencies

Required:
- `pandoc` (system package)
- `requests` (Python package)

Optional:
- `cairosvg` (for SVG → PDF conversion)
- `biber` (for bibliography compilation)

## Output Structure

```
output/
├── stage1_ast.json          # Pandoc AST
├── stage2_normalized.json   # Semantic objects extracted
├── stage3_enriched.json     # Resolved metadata + downloads
├── document.tex             # Final LaTeX
├── references.bib           # BibTeX entries
└── .cache/                  # Downloaded figures
    ├── fig_1_abc123.png
    └── fig_2_def456.pdf
```

## Compiling the LaTeX

```bash
cd output
pdflatex document.tex
biber document
pdflatex document.tex
pdflatex document.tex
```

## Common Issues

**Citations not detected**: Check `stage2_normalized.json` → `_normalized.citations`

**Figures missing**: Check `stage3_enriched.json` → `_enriched.figures[*].local_src`

**BibTeX errors**: Review `references.bib` and `_enriched.citations[*].resolved` status

**LaTeX compilation errors**: Test intermediate stages to isolate issue

## Extending the Pipeline

The modular design allows easy extension:

1. **Add citation sources**: Modify `stage3_enrich.py` → `_fetch_bibtex_from_*` methods
2. **Custom normalization**: Edit `stage2_normalize.py` → `SemanticNormalizer` class
3. **LaTeX customization**: Update `stage4_synthesize.py` → `_generate_preamble`

See `references/schema.md` for the JSON structure between stages.
