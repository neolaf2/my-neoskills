#!/usr/bin/env python3
"""
Stage 3: Metadata Enrichment

Enriches normalized AST with:
1. Citation completion (resolve URLs → BibTeX via CrossRef/Semantic Scholar)
2. Figure handling (download images, convert formats)
3. Math & code normalization
"""

import json
import sys
import re
import hashlib
import requests
from pathlib import Path
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse, quote


class MetadataEnricher:
    """Enriches metadata for citations and figures."""
    
    def __init__(self, output_dir: Path, cache_dir: Optional[Path] = None):
        self.output_dir = output_dir
        self.cache_dir = cache_dir or (output_dir / '.cache')
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.bibtex_entries = []
        self.figure_files = []
    
    def enrich(self, normalized: Dict[str, Any]) -> Dict[str, Any]:
        """Apply all enrichment passes."""
        enriched = normalized.copy()
        
        # Extract normalized collections
        citations = normalized.get('_normalized', {}).get('citations', [])
        figures = normalized.get('_normalized', {}).get('figures', [])
        
        # Enrich citations
        print(f"  Enriching {len(citations)} citations...")
        enriched_citations = [self._enrich_citation(cit) for cit in citations]
        
        # Enrich figures
        print(f"  Enriching {len(figures)} figures...")
        enriched_figures = [self._enrich_figure(fig) for fig in figures]
        
        # Build BibTeX
        for citation in enriched_citations:
            if citation.get('bibtex'):
                self.bibtex_entries.append(citation['bibtex'])
        
        enriched['_enriched'] = {
            'citations': enriched_citations,
            'figures': enriched_figures,
            'bibtex_entries': self.bibtex_entries,
            'figure_files': self.figure_files,
        }
        
        enriched['_meta'] = {
            'stage': 3,
            'description': 'Enriched AST with resolved metadata',
            'bibtex_count': len(self.bibtex_entries),
            'downloaded_figures': len(self.figure_files),
        }
        
        return enriched
    
    def _enrich_citation(self, citation: Dict) -> Dict:
        """Enrich citation with BibTeX data."""
        enriched = citation.copy()
        
        # Try to resolve via DOI
        if 'doi' in citation.get('metadata', {}):
            doi = citation['metadata']['doi']
            bibtex = self._fetch_bibtex_from_doi(doi)
            if bibtex:
                enriched['bibtex'] = bibtex
                enriched['resolved'] = 'doi'
                return enriched
        
        # Try to resolve via arXiv
        if 'arxiv' in citation.get('metadata', {}):
            arxiv_id = citation['metadata']['arxiv']
            bibtex = self._fetch_bibtex_from_arxiv(arxiv_id)
            if bibtex:
                enriched['bibtex'] = bibtex
                enriched['resolved'] = 'arxiv'
                return enriched
        
        # Try to resolve via URL
        if 'url' in citation:
            bibtex = self._fetch_bibtex_from_url(citation['url'])
            if bibtex:
                enriched['bibtex'] = bibtex
                enriched['resolved'] = 'url'
                return enriched
        
        # Fallback: create manual BibTeX entry
        enriched['bibtex'] = self._create_manual_bibtex(citation)
        enriched['resolved'] = 'manual'
        
        return enriched
    
    def _enrich_figure(self, figure: Dict) -> Dict:
        """Enrich figure - download if URL, convert if needed."""
        enriched = figure.copy()
        
        src = figure.get('src', '')
        
        # Check if src is URL
        parsed = urlparse(src)
        if parsed.scheme in ['http', 'https']:
            # Download figure
            local_path = self._download_figure(src, figure.get('label', 'figure'))
            if local_path:
                enriched['local_src'] = str(local_path)
                self.figure_files.append(local_path)
        else:
            # Local file - check if exists
            local_path = Path(src)
            if local_path.exists():
                enriched['local_src'] = str(local_path)
        
        # Check if format conversion needed (SVG → PDF)
        if enriched.get('local_src', '').endswith('.svg'):
            pdf_path = self._convert_svg_to_pdf(enriched['local_src'])
            if pdf_path:
                enriched['local_src'] = str(pdf_path)
        
        return enriched
    
    def _fetch_bibtex_from_doi(self, doi: str) -> Optional[str]:
        """Fetch BibTeX from DOI via CrossRef."""
        try:
            url = f"https://api.crossref.org/works/{quote(doi)}/transform/application/x-bibtex"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.text
        except Exception as e:
            print(f"  Warning: Failed to fetch DOI {doi}: {e}", file=sys.stderr)
        
        return None
    
    def _fetch_bibtex_from_arxiv(self, arxiv_id: str) -> Optional[str]:
        """Create BibTeX from arXiv ID."""
        # arXiv doesn't provide BibTeX API, create manually
        return f"""@article{{{arxiv_id.replace('.', '_')},
    title = {{[arXiv:{arxiv_id}]}},
    author = {{Unknown}},
    journal = {{arXiv preprint arXiv:{arxiv_id}}},
    year = {{Unknown}},
    eprint = {{{arxiv_id}}},
    archivePrefix = {{arXiv}}
}}"""
    
    def _fetch_bibtex_from_url(self, url: str) -> Optional[str]:
        """Try to extract citation info from URL."""
        # Could integrate with Semantic Scholar API, etc.
        # For now, return None
        return None
    
    def _create_manual_bibtex(self, citation: Dict) -> str:
        """Create manual BibTeX entry from available metadata."""
        key = citation.get('key', 'unknown')
        
        # Basic misc entry
        fields = [f"    note = {{{citation.get('text', 'Unknown source')}}}"]
        
        if 'url' in citation:
            fields.append(f"    url = {{{citation['url']}}}")
        
        if 'author' in citation:
            fields.append(f"    author = {{{citation['author']}}}")
        
        if 'year' in citation:
            fields.append(f"    year = {{{citation['year']}}}")
        
        return f"@misc{{{key},\n" + ",\n".join(fields) + "\n}"
    
    def _download_figure(self, url: str, label: str) -> Optional[Path]:
        """Download figure from URL."""
        try:
            # Create filename from URL hash
            url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
            parsed = urlparse(url)
            ext = Path(parsed.path).suffix or '.png'
            filename = f"{label.replace(':', '_')}_{url_hash}{ext}"
            
            output_path = self.cache_dir / filename
            
            # Check cache
            if output_path.exists():
                print(f"    Using cached: {filename}")
                return output_path
            
            # Download
            print(f"    Downloading: {url}")
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                return output_path
            else:
                print(f"    Warning: Failed to download {url}: HTTP {response.status_code}", file=sys.stderr)
        
        except Exception as e:
            print(f"    Warning: Failed to download {url}: {e}", file=sys.stderr)
        
        return None
    
    def _convert_svg_to_pdf(self, svg_path: str) -> Optional[Path]:
        """Convert SVG to PDF using cairosvg or inkscape."""
        try:
            # Try cairosvg first
            import cairosvg
            
            pdf_path = Path(svg_path).with_suffix('.pdf')
            cairosvg.svg2pdf(url=svg_path, write_to=str(pdf_path))
            print(f"    Converted SVG → PDF: {pdf_path.name}")
            return pdf_path
        
        except ImportError:
            print(f"    Warning: cairosvg not available, keeping SVG", file=sys.stderr)
        except Exception as e:
            print(f"    Warning: SVG conversion failed: {e}", file=sys.stderr)
        
        return None


def enrich_metadata(normalized: Dict[str, Any], output_dir: Path = None) -> Dict[str, Any]:
    """Main entry point for metadata enrichment."""
    if output_dir is None:
        output_dir = Path('.')
    
    enricher = MetadataEnricher(output_dir)
    return enricher.enrich(normalized)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Enrich metadata in normalized AST')
    parser.add_argument('input', type=Path, help='Input normalized JSON file')
    parser.add_argument('-o', '--output', type=Path, help='Output JSON file')
    parser.add_argument('-d', '--dir', type=Path, default=Path('.'), help='Output directory for downloads')
    
    args = parser.parse_args()
    
    with open(args.input, 'r', encoding='utf-8') as f:
        normalized = json.load(f)
    
    enriched = enrich_metadata(normalized, args.dir)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(enriched, f, indent=2, ensure_ascii=False)
        print(f"Enriched AST saved to: {args.output}")
    else:
        print(json.dumps(enriched, indent=2, ensure_ascii=False))
