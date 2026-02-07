# Usage Examples

## Basic Pipeline Execution

```bash
# Run complete pipeline
python scripts/pipeline.py input.md -o ./output

# Output structure:
./output/
├── stage1_ast.json
├── stage2_normalized.json
├── stage3_enriched.json
├── document.tex
└── references.bib
```

## Individual Stage Execution

### Stage 1: Parse to AST

```bash
python scripts/stage1_parse.py input.md -o ast.json
```

### Stage 2: Normalize Semantics

```bash
python scripts/stage2_normalize.py ast.json -o normalized.json
```

### Stage 3: Enrich Metadata

```bash
python scripts/stage3_enrich.py normalized.json -o enriched.json -d ./output
```

### Stage 4: Synthesize LaTeX

```bash
python scripts/stage4_synthesize.py enriched.json -o document.tex -b references.bib
```

## Example Input (LLM Markdown)

```markdown
# AI Research Overview

Recent advances in large language models have been significant (Vaswani et al., 2017).

![Transformer Architecture](https://example.com/transformer.png)

## **2. Key Findings**

According to [1], attention mechanisms are crucial. The formula `$E = mc^2$` is fundamental.

We also found that x_train & y_test datasets improve results by 15%--20%.

He said "this is important" for the field.

<img src="https://example.com/results.png" alt="Experimental Results">

### 2.1 Mathematical Analysis

The loss function is defined as:

$$\mathcal{L} = \sum_{i=1}^n (y_i - \hat{y}_i)^2$$

## References

[1] Attention is All You Need - https://arxiv.org/abs/1706.03762
```

## Cleanup Process Example

### Stage 2a: Math Cleanup

**Before:**
```
The formula `$E = mc^2$` is fundamental.
```

**After:**
```json
{
  "t": "Math",
  "c": [{"t": "InlineMath"}, "E = mc^2"]
}
```

Display math detection:
```
$$\mathcal{L} = \sum_{i=1}^n (y_i - \hat{y}_i)^2$$
→ DisplayMath (has \sum, >40 chars)
```

### Stage 2b: Title Cleanup

**Before:**
```markdown
## **2. Key Findings**
### 2.1 Mathematical Analysis
```

**After:**
```
## Key Findings (level 2, id: key-findings)
### Mathematical Analysis (level 3, id: mathematical-analysis)
```

Removed:
- Bold formatting: `**...**`
- Numbering: `2.` and `2.1`

### Stage 2c: Special Character Normalization

**Before:**
```
x_train & y_test datasets improve results by 15%--20%.
He said "this is important"
```

**After:**
```
x\_train \& y\_test datasets improve results by 15\%--20\%.
He said ``this is important''
```

Changes:
- `_` → `\_`
- `&` → `\&`
- `%` → `\%`
- `"..."` → `` `...' ``
- `--` preserved (en-dash)

## Expected Intermediate Outputs

### Stage 1 Output (AST)

```json
{
  "pandoc-api-version": [1, 23],
  "blocks": [
    {
      "t": "Header",
      "c": [1, ["ai-research-overview", [], []], [{"t": "Str", "c": "AI"}, ...]]
    },
    {
      "t": "Para",
      "c": [
        {"t": "Str", "c": "Recent"},
        {"t": "Space"},
        ...
      ]
    }
  ],
  "_meta": {
    "stage": 1,
    "source_file": "input.md"
  }
}
```

### Stage 2 Output (Normalized)

```json
{
  "blocks": [...],
  "_normalized": {
    "citations": [
      {
        "type": "citation",
        "key": "vaswani2017",
        "author": "Vaswani et al.",
        "year": "2017"
      },
      {
        "type": "citation",
        "key": "ref1",
        "number": "1",
        "url": "https://arxiv.org/abs/1706.03762",
        "metadata": {
          "arxiv": "1706.03762"
        }
      }
    ],
    "figures": [
      {
        "type": "figure",
        "src": "https://example.com/transformer.png",
        "caption": "Transformer Architecture",
        "label": "fig:1"
      },
      {
        "type": "figure",
        "src": "https://example.com/results.png",
        "caption": "Experimental Results",
        "label": "fig:2"
      }
    ]
  }
}
```

### Stage 3 Output (Enriched)

```json
{
  "_enriched": {
    "citations": [
      {
        "key": "vaswani2017",
        "bibtex": "@article{vaswani2017, ...}",
        "resolved": "manual"
      },
      {
        "key": "ref1",
        "bibtex": "@article{1706_03762, ...}",
        "resolved": "arxiv"
      }
    ],
    "figures": [
      {
        "src": "https://example.com/transformer.png",
        "local_src": "/output/.cache/fig_1_abc123.png",
        "label": "fig:1"
      }
    ],
    "bibtex_entries": [
      "@article{vaswani2017, ...}",
      "@article{1706_03762, ...}"
    ]
  }
}
```

### Stage 4 Output (LaTeX)

```latex
\documentclass[11pt,a4paper]{article}

\usepackage[utf8]{inputenc}
\usepackage{graphicx}
\usepackage{hyperref}
\usepackage[backend=biber,style=alphabetic]{biblatex}
\addbibresource{references.bib}

\begin{document}

\section{AI Research Overview}

Recent advances in large language models have been significant \cite{vaswani2017}.

\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\textwidth]{.cache/fig_1_abc123.png}
\caption{Transformer Architecture}
\label{fig:1}
\end{figure}

\subsection{Key Findings}

According to \cite{ref1}, attention mechanisms are crucial.

\end{document}
```

## Advanced Usage

### Inspecting Intermediate Stages

```bash
# Inspect what citations were detected
python -c "import json; data = json.load(open('output/stage2_normalized.json')); print(json.dumps(data['_normalized']['citations'], indent=2))"

# Check figure download status
python -c "import json; data = json.load(open('output/stage3_enriched.json')); print([f['local_src'] for f in data['_enriched']['figures']])"
```

### Custom Pipeline Modifications

```python
# Custom pipeline with additional processing
from pathlib import Path
from stage1_parse import parse_to_ast
from stage2_normalize import normalize_semantics
from stage3_enrich import enrich_metadata
from stage4_synthesize import synthesize_latex

# Parse
ast = parse_to_ast(Path('input.md'))

# Normalize
normalized = normalize_semantics(ast)

# Custom: Filter out certain citations
normalized['_normalized']['citations'] = [
    c for c in normalized['_normalized']['citations']
    if 'arxiv' in c.get('metadata', {})
]

# Enrich
enriched = enrich_metadata(normalized, Path('./output'))

# Synthesize
output = synthesize_latex(enriched, Path('./output'))

# Save
Path('./output/document.tex').write_text(output['latex'])
```

## Debugging Tips

1. **Check intermediate JSON files**: Each stage saves its output for inspection
2. **Verify citations detected**: Look at `stage2_normalized.json` → `_normalized.citations`
3. **Check enrichment status**: Look at `stage3_enriched.json` → `_enriched.citations[*].resolved`
4. **Test LaTeX compilation**: `pdflatex document.tex && biber document && pdflatex document.tex`
