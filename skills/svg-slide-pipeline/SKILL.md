---
name: svg-slide-pipeline
description: "Generate parameterized SVG slides/diagrams from structured inputs (JSON/YAML)\
  \ using reusable templates, then validate and export to PNG/PDF via resvg (or fallback\
  \ renderers). Use when you want a deterministic SVG\u2192image pipeline (instead\
  \ of hand-editing SVG), e.g. \u201Cmake a 16:9 slide SVG and export PNG\u201D, \u201C\
  generate a flywheel diagram as SVG\u201D, \u201Cbatch-render a deck of SVGs to PNGs\u201D\
  , or \u201Clint/fix an SVG for consistent viewBox/fonts/margins\u201D."
version: 0.1.0
author: ''
tags:
- myskills:custom
source: git
---

# svg-slide-pipeline

Build deterministic SVGs from templates + data, validate them, then export to PNG/PDF.

## Quick start (single asset)

1) Create a JSON spec (example below)
2) Run:

```bash
python3 scripts/make_asset.py \
  --template assets/templates/slide_title_bullets.svg \
  --data examples/slide.json \
  --outdir out
```

Outputs:
- `out/slide_title_bullets.svg`
- `out/slide_title_bullets.png` (and optional PDF if you pass `--pdf`)

## Template philosophy (avoid “manual SVG surgery”)

- Keep SVG templates stable.
- Put variability in `data` (text, colors, counts) not in geometry edits.
- Prefer a small library of templates (slides + diagrams) over one-off SVGs.

## Files

- `scripts/make_asset.py`: main pipeline (template + data → svg → validate → render)
- `scripts/validate_svg.py`: basic SVG lint/guardrails
- `scripts/render_svg.sh`: SVG → PNG/PDF using `resvg` if available
- `assets/templates/*.svg`: template library (placeholders like `{{title}}`)
- `references/style-tokens.md`: default sizes, typography, spacing tokens

## Placeholders

Templates use `{{name}}` placeholders. The pipeline:
- XML-escapes text fields
- Can repeat bullet lists with `{{bullets}}` (pre-rendered `<tspan>` list)

## Add a new template

1) Copy an existing template in `assets/templates/`
2) Add placeholders (e.g., `{{title}}`, `{{accent}}`)
3) Add a matching example JSON in `examples/`
4) Run `scripts/make_asset.py` to test.

## Renderer notes

Preferred: `resvg` (CLI).
- Install (macOS): `brew install resvg`
- If missing, `scripts/render_svg.sh` tries `rsvg-convert` and then Inkscape.

If you want pixel-perfect text: keep to a known installed font, or convert text to paths (optional; not default).
