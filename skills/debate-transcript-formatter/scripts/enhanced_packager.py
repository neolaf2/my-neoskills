#!/usr/bin/env python3
"""
Enhanced Overleaf packager with support for images, fonts, and assets.
Handles complex debate transcripts with visual components.
"""

import sys
import os
import re
import zipfile
import shutil
from pathlib import Path
from typing import List, Dict, Set, Tuple


class AssetManager:
    """Manage assets (images, fonts, etc.) for LaTeX documents."""
    
    def __init__(self):
        self.images: Set[Path] = set()
        self.fonts: Set[Path] = set()
        self.assets: Set[Path] = set()
        self.image_references: Dict[str, str] = {}  # markdown ref -> actual path
    
    def detect_markdown_images(self, markdown_content: str, base_dir: Path) -> List[Tuple[str, Path]]:
        """
        Detect image references in markdown.
        Returns list of (markdown_syntax, resolved_path) tuples.
        """
        detected = []
        
        # Pattern: ![alt text](path/to/image.png)
        img_pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
        
        for match in re.finditer(img_pattern, markdown_content):
            alt_text = match.group(1)
            img_path = match.group(2)
            
            # Skip URLs
            if img_path.startswith(('http://', 'https://', 'ftp://')):
                continue
            
            # Resolve relative path
            resolved = base_dir / img_path
            if resolved.exists():
                detected.append((match.group(0), resolved))
                self.images.add(resolved)
                self.image_references[match.group(0)] = img_path
        
        return detected
    
    def add_images_from_directory(self, image_dir: Path):
        """Add all images from a directory."""
        if not image_dir.exists():
            return
        
        image_extensions = {'.png', '.jpg', '.jpeg', '.pdf', '.svg', '.eps'}
        for file in image_dir.rglob('*'):
            if file.is_file() and file.suffix.lower() in image_extensions:
                self.images.add(file)
    
    def add_fonts_from_directory(self, font_dir: Path):
        """Add all fonts from a directory."""
        if not font_dir.exists():
            return
        
        font_extensions = {'.ttf', '.otf', '.ttc', '.woff', '.woff2'}
        for file in font_dir.rglob('*'):
            if file.is_file() and file.suffix.lower() in font_extensions:
                self.fonts.add(file)
    
    def add_assets_from_directory(self, asset_dir: Path):
        """Add all assets from a directory."""
        if not asset_dir.exists():
            return
        
        for file in asset_dir.rglob('*'):
            if file.is_file():
                self.assets.add(file)
    
    def get_relative_path(self, asset: Path, base_dir: Path) -> str:
        """Get relative path for asset in LaTeX project."""
        try:
            return str(asset.relative_to(base_dir))
        except ValueError:
            return asset.name


class EnhancedLaTeXFormatter:
    """Enhanced LaTeX formatter with asset support."""
    
    def __init__(self, asset_manager: AssetManager):
        self.asset_manager = asset_manager
    
    def generate_font_commands(self) -> str:
        """Generate LaTeX font loading commands."""
        if not self.asset_manager.fonts:
            return ""
        
        commands = "\n% Custom fonts\n"
        commands += "\\usepackage{fontspec}\n"
        
        # Group fonts by type
        main_fonts = [f for f in self.asset_manager.fonts 
                     if 'regular' in f.stem.lower() or 'main' in f.stem.lower()]
        bold_fonts = [f for f in self.asset_manager.fonts 
                     if 'bold' in f.stem.lower()]
        italic_fonts = [f for f in self.asset_manager.fonts 
                       if 'italic' in f.stem.lower()]
        
        # Set main font if available
        if main_fonts:
            font_path = f"fonts/{main_fonts[0].name}"
            commands += f"\\setmainfont{{{font_path}}}[\n"
            
            if bold_fonts:
                commands += f"    BoldFont = fonts/{bold_fonts[0].name},\n"
            if italic_fonts:
                commands += f"    ItalicFont = fonts/{italic_fonts[0].name},\n"
            
            commands += "]\n"
        
        return commands
    
    def generate_image_examples(self) -> str:
        """Generate example code for including images."""
        if not self.asset_manager.images:
            return ""
        
        examples = "\n% Example: Include images in your document\n"
        examples += "% Uncomment and modify as needed:\n"
        examples += "%\n"
        
        for img in list(self.asset_manager.images)[:3]:  # Show first 3 examples
            img_path = f"images/{img.name}"
            examples += f"% \\includegraphics[width=0.5\\textwidth]{{{img_path}}}\n"
        
        examples += "%\n"
        
        return examples
    
    def update_preamble_with_assets(self, original_preamble: str, has_cjk: bool) -> str:
        """Update LaTeX preamble to include asset support."""
        
        # Start with original preamble
        preamble = original_preamble
        
        # Add font commands if custom fonts are present
        if self.asset_manager.fonts and not has_cjk:
            # Remove default font packages
            preamble = preamble.replace('\\usepackage{fontspec}', '')
            font_cmds = self.generate_font_commands()
            # Insert after document class
            preamble = preamble.replace(
                '\\usepackage{geometry}',
                font_cmds + '\\usepackage{geometry}'
            )
        
        # Add image examples as comments
        if self.asset_manager.images:
            img_examples = self.generate_image_examples()
            # Insert before \begin{document}
            preamble = preamble.replace(
                '\\begin{document}',
                img_examples + '\\begin{document}'
            )
        
        return preamble


def create_enhanced_readme(has_images: bool, has_fonts: bool, has_assets: bool) -> str:
    """Generate enhanced README with asset instructions."""
    
    base_readme = """# Debate Transcript - Overleaf Project

## Quick Start

1. **Set compiler to XeLaTeX**
   - Click "Menu" (top left corner)
   - Under "Settings" → "Compiler"
   - Select "XeLaTeX"
   - Close menu

2. **Click "Recompile"**
   - The PDF will generate automatically
   - For Chinese/CJK text, XeLaTeX is required

3. **Download PDF**
   - Click "Download PDF" button or use ⌘/Ctrl + D

## Project Structure

This project includes:
- `main.tex` - Your debate transcript in LaTeX format
- `README.md` - This file
- `COMPILATION.md` - Detailed compilation instructions
"""
    
    # Add asset-specific sections
    if has_images:
        base_readme += """
### Images

The `images/` folder contains visual assets referenced in your transcript.

**To include images in your document:**

```latex
\\begin{figure}[h]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{images/your_image.png}
    \\caption{Description of the image}
    \\label{fig:example}
\\end{figure}
```

**Supported formats:** PNG, JPG, PDF, SVG (convert to PDF), EPS

**Tips:**
- Use `[width=0.5\\textwidth]` to set image width as fraction of text width
- Use `[height=5cm]` to set specific height
- Place images near where they're referenced in text
"""
    
    if has_fonts:
        base_readme += """
### Custom Fonts

The `fonts/` folder contains custom fonts for your document.

Fonts are automatically loaded in the preamble. To change fonts:

```latex
% In preamble
\\setmainfont{fonts/YourFont-Regular.ttf}[
    BoldFont = fonts/YourFont-Bold.ttf,
    ItalicFont = fonts/YourFont-Italic.ttf
]
```

**Note:** Custom fonts require XeLaTeX compiler.
"""
    
    if has_assets:
        base_readme += """
### Additional Assets

The `assets/` folder contains supporting files (logos, backgrounds, etc.).

Reference these files in your LaTeX code as needed.
"""
    
    base_readme += """
## Document Features

- **Color-coded speakers**: Each participant has a distinct color
- **Professional typography**: Proper spacing and formatting
- **Title page**: Centered title with metadata
- **Participants section**: List of all speakers with roles
- **Formatted transcript**: Clean dialogue layout

## Customization

### Add Speaker Photos

```latex
% Before speaker name
\\begin{minipage}{0.1\\textwidth}
    \\includegraphics[width=\\linewidth]{images/speaker.jpg}
\\end{minipage}
\\begin{minipage}{0.85\\textwidth}
    \\speakername{speakerblue}{Speaker Name}
    ...
\\end{minipage}
```

### Add Background Image to Title Page

```latex
% In title page section, before \\begin{center}
\\ThisCenterWallPaper{1.0}{images/background.pdf}
```

(Requires `\\usepackage{wallpaper}` in preamble)

### Change Colors

Edit the `\\definecolor` commands (around lines 21-28):

```latex
\\definecolor{speakerblue}{HTML}{2c3e50}
\\definecolor{speakerred}{HTML}{c0392b}
```

Use any hex color code.

## Troubleshooting

### Images don't appear

- **Check file paths**: Ensure `images/filename.png` matches actual location
- **Check file format**: PNG, JPG, PDF work best in LaTeX
- **SVG images**: Convert to PDF first using online tools or Inkscape

### Font errors

- **Ensure XeLaTeX**: Custom fonts require XeLaTeX compiler
- **Check font paths**: Use `fonts/fontname.ttf` format
- **Font not found**: Verify font files are in the `fonts/` folder

### Compilation fails

- **Check error log**: "Logs and output files" button for details
- **Missing packages**: Overleaf usually has all packages installed
- **Syntax errors**: Look for unmatched braces `{...}`

## Support

- [Overleaf Documentation](https://www.overleaf.com/learn)
- [Graphics in LaTeX](https://www.overleaf.com/learn/latex/Inserting_Images)
- [Fonts in XeLaTeX](https://www.overleaf.com/learn/latex/XeLaTeX)

---

*Generated by debate-transcript-formatter*
"""
    
    return base_readme


def create_enhanced_overleaf_package(
    tex_file: str,
    output_zip: str = None,
    images_dir: str = None,
    fonts_dir: str = None,
    assets_dir: str = None,
    markdown_file: str = None
):
    """
    Create enhanced Overleaf package with images, fonts, and assets.
    
    Args:
        tex_file: Path to the .tex file
        output_zip: Output zip filename
        images_dir: Directory containing images
        fonts_dir: Directory containing fonts
        assets_dir: Directory containing other assets
        markdown_file: Original markdown file (to detect image references)
    """
    tex_path = Path(tex_file)
    
    if not tex_path.exists():
        raise FileNotFoundError(f"TeX file not found: {tex_file}")
    
    # Determine output zip path
    if output_zip is None:
        output_zip = tex_path.with_suffix('.zip')
    else:
        output_zip = Path(output_zip)
    
    # Initialize asset manager
    asset_mgr = AssetManager()
    
    # Detect images from markdown if provided
    if markdown_file:
        md_path = Path(markdown_file)
        if md_path.exists():
            with open(md_path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            asset_mgr.detect_markdown_images(md_content, md_path.parent)
    
    # Add images from directory
    if images_dir:
        asset_mgr.add_images_from_directory(Path(images_dir))
    
    # Add fonts from directory
    if fonts_dir:
        asset_mgr.add_fonts_from_directory(Path(fonts_dir))
    
    # Add assets from directory
    if assets_dir:
        asset_mgr.add_assets_from_directory(Path(assets_dir))
    
    project_name = tex_path.stem
    
    print(f"📦 Creating enhanced Overleaf package: {output_zip}")
    
    if asset_mgr.images:
        print(f"   📸 Found {len(asset_mgr.images)} images")
    if asset_mgr.fonts:
        print(f"   🔤 Found {len(asset_mgr.fonts)} fonts")
    if asset_mgr.assets:
        print(f"   📎 Found {len(asset_mgr.assets)} additional assets")
    
    # Create zip file
    with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add main.tex
        zipf.write(tex_path, f'{project_name}/main.tex')
        print(f"   ✓ Added main.tex")
        
        # Add images
        if asset_mgr.images:
            for img in asset_mgr.images:
                zip_path = f'{project_name}/images/{img.name}'
                zipf.write(img, zip_path)
            print(f"   ✓ Added {len(asset_mgr.images)} images to images/")
        
        # Add fonts
        if asset_mgr.fonts:
            for font in asset_mgr.fonts:
                zip_path = f'{project_name}/fonts/{font.name}'
                zipf.write(font, zip_path)
            print(f"   ✓ Added {len(asset_mgr.fonts)} fonts to fonts/")
        
        # Add assets
        if asset_mgr.assets:
            for asset in asset_mgr.assets:
                zip_path = f'{project_name}/assets/{asset.name}'
                zipf.write(asset, zip_path)
            print(f"   ✓ Added {len(asset_mgr.assets)} assets to assets/")
        
        # Add enhanced README
        readme_content = create_enhanced_readme(
            has_images=bool(asset_mgr.images),
            has_fonts=bool(asset_mgr.fonts),
            has_assets=bool(asset_mgr.assets)
        )
        zipf.writestr(f'{project_name}/README.md', readme_content)
        print(f"   ✓ Added enhanced README.md")
        
        # Add compilation guide
        from overleaf_packager import create_compilation_guide
        compilation_content = create_compilation_guide()
        zipf.writestr(f'{project_name}/COMPILATION.md', compilation_content)
        print(f"   ✓ Added COMPILATION.md")
    
    print(f"\n✅ Package created: {output_zip}")
    print(f"   Size: {output_zip.stat().st_size / 1024:.1f} KB")
    
    print(f"\n📤 Upload to Overleaf:")
    print(f"   1. Go to https://www.overleaf.com")
    print(f"   2. New Project → Upload Project")
    print(f"   3. Select {output_zip.name}")
    print(f"   4. Set compiler to XeLaTeX")
    print(f"   5. Click Recompile")
    
    if asset_mgr.images or asset_mgr.fonts:
        print(f"\n💡 Your package includes:")
        if asset_mgr.images:
            print(f"   📸 Images in images/ folder")
        if asset_mgr.fonts:
            print(f"   🔤 Custom fonts in fonts/ folder")
        if asset_mgr.assets:
            print(f"   📎 Assets in assets/ folder")
    
    return str(output_zip)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Create Overleaf-ready package with images, fonts, and assets',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic package
  python enhanced_packager.py transcript.tex
  
  # With images
  python enhanced_packager.py transcript.tex -i ./images
  
  # With images and fonts
  python enhanced_packager.py transcript.tex -i ./images -f ./fonts
  
  # Complete package with custom output name
  python enhanced_packager.py transcript.tex output.zip -i ./images -f ./fonts -a ./assets
  
  # Detect images from markdown
  python enhanced_packager.py transcript.tex -m transcript.md -i ./images
        """
    )
    
    parser.add_argument('tex_file', help='Input .tex file')
    parser.add_argument('output_zip', nargs='?', help='Output .zip file (optional)')
    parser.add_argument('-i', '--images', help='Directory containing images')
    parser.add_argument('-f', '--fonts', help='Directory containing fonts')
    parser.add_argument('-a', '--assets', help='Directory containing other assets')
    parser.add_argument('-m', '--markdown', help='Original markdown file (to detect image refs)')
    
    args = parser.parse_args()
    
    try:
        create_enhanced_overleaf_package(
            tex_file=args.tex_file,
            output_zip=args.output_zip,
            images_dir=args.images,
            fonts_dir=args.fonts,
            assets_dir=args.assets,
            markdown_file=args.markdown
        )
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
