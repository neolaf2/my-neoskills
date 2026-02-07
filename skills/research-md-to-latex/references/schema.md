# Normalized Document Schema Reference

This document describes the JSON structure used in the pipeline's intermediate outputs.

## Stage 1: AST Output

Pandoc JSON AST with metadata:

```json
{
  "pandoc-api-version": [1, 23],
  "meta": { ... },
  "blocks": [ ... ],
  "_meta": {
    "stage": 1,
    "description": "Pandoc AST from markdown",
    "source_file": "/path/to/input.md"
  }
}
```

## Stage 2: Normalized Output

AST with extracted semantic objects:

```json
{
  "pandoc-api-version": [1, 23],
  "meta": { ... },
  "blocks": [ ... ],
  "_normalized": {
    "citations": [
      {
        "type": "citation",
        "key": "smith2023ai",
        "url": "https://doi.org/10.xxxx/yyyy",
        "text": "Smith et al., 2023",
        "metadata": {
          "doi": "10.xxxx/yyyy",
          "author": "Smith",
          "year": "2023"
        }
      }
    ],
    "figures": [
      {
        "type": "figure",
        "src": "https://example.com/image.png",
        "caption": "Example figure",
        "label": "fig:1",
        "placement": "htbp"
      }
    ]
  },
  "_meta": {
    "stage": 2,
    "description": "Semantically normalized AST",
    "citation_count": 5,
    "figure_count": 3
  }
}
```

## Stage 3: Enriched Output

Normalized output with resolved metadata:

```json
{
  "pandoc-api-version": [1, 23],
  "meta": { ... },
  "blocks": [ ... ],
  "_normalized": { ... },
  "_enriched": {
    "citations": [
      {
        "type": "citation",
        "key": "smith2023ai",
        "url": "https://doi.org/10.xxxx/yyyy",
        "bibtex": "@article{smith2023ai, ...}",
        "resolved": "doi"
      }
    ],
    "figures": [
      {
        "type": "figure",
        "src": "https://example.com/image.png",
        "local_src": "/path/to/cached/fig_1_abcd1234.png",
        "caption": "Example figure",
        "label": "fig:1",
        "placement": "htbp"
      }
    ],
    "bibtex_entries": [
      "@article{smith2023ai, ...}",
      "@inproceedings{jones2024ml, ...}"
    ],
    "figure_files": [
      "/path/to/cached/fig_1_abcd1234.png",
      "/path/to/cached/fig_2_ef567890.pdf"
    ]
  },
  "_meta": {
    "stage": 3,
    "description": "Enriched AST with resolved metadata",
    "bibtex_count": 5,
    "downloaded_figures": 3
  }
}
```

## Citation Object Schema

```json
{
  "type": "citation",
  "key": "unique-cite-key",
  "url": "https://...",
  "text": "Display text",
  "author": "Author Name",
  "year": "2023",
  "number": "1",
  "metadata": {
    "doi": "10.xxxx/yyyy",
    "arxiv": "2301.12345"
  },
  "bibtex": "@article{key, ...}",
  "resolved": "doi|arxiv|url|manual"
}
```

## Figure Object Schema

```json
{
  "type": "figure",
  "src": "https://example.com/image.png",
  "local_src": "/path/to/local/file.pdf",
  "caption": "Figure caption",
  "label": "fig:unique-label",
  "placement": "htbp"
}
```

## Citation Patterns Detected

The normalizer recognizes these citation patterns in LLM markdown:

1. **Inline links**: `[Author et al.](https://doi.org/...)` when URL is academic
2. **(Author, Year)**: Parenthetical citations like "(Smith, 2023)"
3. **[N]**: Numbered references like "[1]"
4. **HTML links**: `<a href="https://doi.org/...">...</a>`

## Figure Patterns Detected

The normalizer recognizes these figure patterns:

1. **Markdown images**: `![caption](url)`
2. **HTML img tags**: `<img src="url" alt="caption">`
3. **Bare URLs**: URLs ending in image extensions (.png, .jpg, .svg, etc.)
