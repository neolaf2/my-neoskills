#!/usr/bin/env python3
"""
Pandoc-based debate transcript formatter for the skill.
Properly handles markdown parsing, paragraphs, and all LaTeX elements.
"""

import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional


class PandocDebateFormatter:
    """Format debate transcripts using pandoc."""
    
    def __init__(self):
        """Initialize formatter."""
        self.template_path = Path(__file__).parent.parent / "templates" / "debate.latex"
    
    def check_pandoc(self) -> bool:
        """Check if pandoc is available."""
        try:
            result = subprocess.run(
                ['pandoc', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def convert_to_pdf(
        self,
        markdown_file: Path,
        output_file: Path,
        template: Optional[Path] = None
    ) -> bool:
        """
        Convert markdown to PDF using pandoc.
        
        Args:
            markdown_file: Input markdown file
            output_file: Output PDF file
            template: Custom template (uses default if None)
            
        Returns:
            True if successful, False otherwise
        """
        
        if not self.check_pandoc():
            print("❌ Pandoc not found!")
            print("   This formatter requires pandoc to be installed.")
            print("   Install: brew install pandoc (macOS) or apt install pandoc (Linux)")
            print("   Or download from: https://pandoc.org/installing.html")
            return False
        
        # Use provided template or default
        template_to_use = template or self.template_path
        
        # Build command
        cmd = [
            'pandoc',
            str(markdown_file),
            '-f', 'markdown',
            '-o', str(output_file),
            '--pdf-engine=xelatex',
            '--standalone',
        ]
        
        # Add template if it exists
        if template_to_use and template_to_use.exists():
            cmd.extend(['--template', str(template_to_use)])
            print(f"📄 Using template: {template_to_use.name}")
        else:
            print(f"⚠️  Template not found: {template_to_use}")
            print(f"   Proceeding with pandoc default template...")
        
        print(f"\n🔄 Converting {markdown_file.name} to PDF using pandoc...")
        print(f"   Output: {output_file}")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                timeout=120
            )
            
            print(f"✅ Success! PDF created: {output_file}")
            
            if result.stderr:
                print(f"\n📋 Pandoc messages:")
                print(result.stderr)
            
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Pandoc conversion failed!")
            print(f"   Error: {e.stderr}")
            return False
            
        except subprocess.TimeoutExpired:
            print(f"\n❌ Pandoc timed out (>120 seconds)")
            return False
    
    def convert_to_latex(
        self,
        markdown_file: Path,
        output_file: Path,
        template: Optional[Path] = None
    ) -> bool:
        """
        Convert markdown to LaTeX using pandoc.
        
        Args:
            markdown_file: Input markdown file
            output_file: Output LaTeX file
            template: Custom template (uses default if None)
            
        Returns:
            True if successful, False otherwise
        """
        
        if not self.check_pandoc():
            print("❌ Pandoc not found!")
            return False
        
        template_to_use = template or self.template_path
        
        cmd = [
            'pandoc',
            str(markdown_file),
            '-f', 'markdown',
            '-t', 'latex',
            '-o', str(output_file),
            '--standalone',
        ]
        
        if template_to_use and template_to_use.exists():
            cmd.extend(['--template', str(template_to_use)])
        
        print(f"\n🔄 Converting {markdown_file.name} to LaTeX using pandoc...")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                timeout=60
            )
            
            print(f"✅ Success! LaTeX created: {output_file}")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Conversion failed: {e.stderr}")
            return False


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Convert debate transcripts using pandoc',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Convert to PDF
  python pandoc_formatter.py debate.md debate.pdf
  
  # Convert to LaTeX
  python pandoc_formatter.py debate.md debate.tex
  
  # Use custom template
  python pandoc_formatter.py debate.md debate.pdf --template custom.latex
        '''
    )
    
    parser.add_argument('input', type=Path, help='Input markdown file')
    parser.add_argument('output', type=Path, help='Output file (.pdf or .tex)')
    parser.add_argument('--template', type=Path, help='Custom pandoc template')
    
    args = parser.parse_args()
    
    if not args.input.exists():
        print(f"❌ Input file not found: {args.input}")
        sys.exit(1)
    
    formatter = PandocDebateFormatter()
    
    # Determine output format
    if args.output.suffix.lower() == '.pdf':
        success = formatter.convert_to_pdf(args.input, args.output, args.template)
    elif args.output.suffix.lower() == '.tex':
        success = formatter.convert_to_latex(args.input, args.output, args.template)
    else:
        print(f"❌ Unsupported output format: {args.output.suffix}")
        print(f"   Supported: .pdf, .tex")
        sys.exit(1)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
