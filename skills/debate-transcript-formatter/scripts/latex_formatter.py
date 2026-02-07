#!/usr/bin/env python3
"""
LaTeX formatter for debate transcripts with CJK support.
Generates .tex files that can be compiled with XeLaTeX or uploaded to Overleaf.
"""

import re
from typing import List
from pathlib import Path


class LaTeXFormatter:
    """Generate LaTeX files from Transcript with proper CJK support."""
    
    # Color mapping for speakers
    SPEAKER_COLORS = {
        0: "speakerblue",
        1: "speakerred", 
        2: "speakerteal",
        3: "speakerpurple",
        4: "speakergold",
        5: "speakergreen",
    }
    
    def __init__(self):
        self.speaker_color_map = {}
        self.color_counter = 0
    
    def _escape_latex(self, text: str) -> str:
        """Escape special LaTeX characters while preserving markdown."""
        # Characters that need escaping in LaTeX
        replacements = {
            '\\': r'\textbackslash{}',
            '#': r'\#',
            '$': r'\$',
            '%': r'\%',
            '&': r'\&',
            '_': r'\_',
            '{': r'\{',
            '}': r'\}',
            '~': r'\textasciitilde{}',
            '^': r'\textasciicircum{}',
        }
        
        result = text
        for char, replacement in replacements.items():
            result = result.replace(char, replacement)
        
        return result
    
    def _convert_markdown_to_latex(self, text: str) -> str:
        """Convert markdown formatting to LaTeX commands."""
        # Escape LaTeX special characters first
        text = self._escape_latex(text)
        
        # Convert markdown to LaTeX
        # Bold: **text** -> \textbf{text}
        text = re.sub(r'\\textbackslash\{\}textbackslash\{\}\*\*([^*]+)\\textbackslash\{\}textbackslash\{\}\*\*', 
                     r'\\textbf{\1}', text)
        
        # Italic: *text* -> \textit{text}
        text = re.sub(r'\\textbackslash\{\}textbackslash\{\}\*([^*]+)\\textbackslash\{\}textbackslash\{\}\*', 
                     r'\\textit{\1}', text)
        
        # Inline code: `code` -> \texttt{code}
        text = re.sub(r'`([^`]+)`', r'\\texttt{\1}', text)
        
        return text
    
    def _get_speaker_color(self, speaker_name: str) -> str:
        """Get consistent color for a speaker."""
        if speaker_name not in self.speaker_color_map:
            color_idx = self.color_counter % len(self.SPEAKER_COLORS)
            self.speaker_color_map[speaker_name] = self.SPEAKER_COLORS[color_idx]
            self.color_counter += 1
        return self.speaker_color_map[speaker_name]
    
    def _detect_cjk(self, text: str) -> bool:
        """Detect if text contains CJK characters."""
        if not text:
            return False
        for char in text:
            code = ord(char)
            if (0x4E00 <= code <= 0x9FFF or  # CJK Unified Ideographs
                0x3400 <= code <= 0x4DBF or  # CJK Extension A
                0x3040 <= code <= 0x309F or  # Hiragana
                0x30A0 <= code <= 0x30FF or  # Katakana
                0xAC00 <= code <= 0xD7AF):   # Hangul
                return True
        return False
    
    def format_to_latex(self, transcript, output_path: str):
        """Generate LaTeX file from transcript."""
        
        # Detect if we need CJK support
        has_cjk = (self._detect_cjk(transcript.title) or 
                   any(self._detect_cjk(p.name) for p in transcript.participants) or
                   any(self._detect_cjk(t.content) for t in transcript.turns))
        
        # Generate LaTeX content
        latex_content = self._generate_latex_document(transcript, has_cjk)
        
        # Write to file
        Path(output_path).write_text(latex_content, encoding='utf-8')
    
    def _generate_latex_document(self, transcript, has_cjk: bool) -> str:
        """Generate complete LaTeX document."""
        
        # Document class and packages
        if has_cjk:
            # Use standard article class with xeCJK - most reliable for Overleaf
            preamble = r'''\documentclass[12pt,a4paper]{article}
\usepackage{geometry}
\usepackage{xcolor}
\usepackage{titlesec}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{graphicx}

% Chinese/CJK support - works reliably on Overleaf
\usepackage{xeCJK}
\setCJKmainfont{Noto Serif CJK SC}[
    BoldFont = Noto Serif CJK SC Bold
]

% Alternative fonts (uncomment one if Noto fonts unavailable):
% \setCJKmainfont{SimSun}              % Windows
% \setCJKmainfont{STSong}              % macOS
% \setCJKmainfont{AR PL UMing CN}      % Linux alternative
'''
        else:
            preamble = r'''\documentclass[12pt,a4paper]{article}
\usepackage{geometry}
\usepackage{xcolor}
\usepackage{titlesec}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{graphicx}
'''
        
        # Page geometry
        preamble += r'''
\geometry{
    top=2.5cm,
    bottom=2.5cm,
    left=2.5cm,
    right=2.5cm
}

% Define speaker colors
\definecolor{speakerblue}{HTML}{2c3e50}
\definecolor{speakerred}{HTML}{c0392b}
\definecolor{speakerteal}{HTML}{16a085}
\definecolor{speakerpurple}{HTML}{8e44ad}
\definecolor{speakergold}{HTML}{d68910}
\definecolor{speakergreen}{HTML}{27ae60}
\definecolor{timestampgray}{HTML}{95a5a6}
\definecolor{contentgray}{HTML}{34495e}

% Custom commands for formatting
\newcommand{\speakername}[2]{%
    \vspace{0.3cm}
    \noindent{\large\textbf{\textcolor{#1}{#2}}}%
}

\newcommand{\timestamp}[1]{%
    \textcolor{timestampgray}{\textit{[#1]}}%
}

\newcommand{\turncontent}[1]{%
    \vspace{0.1cm}
    \noindent\textcolor{contentgray}{#1}
    \vspace{0.2cm}
}

% Title formatting
\titleformat{\section}
    {\Large\bfseries\color{speakerblue}}
    {\thesection}{1em}{}

% Header/Footer
\pagestyle{fancy}
\fancyhf{}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0pt}
'''
        
        # Begin document
        doc = preamble + r'''
\begin{document}
\thispagestyle{empty}

'''
        
        # Title page
        doc += r'\begin{center}'
        doc += '\n'
        doc += r'    \vspace*{2cm}'
        doc += '\n'
        doc += r'    {\Huge\bfseries\color{speakerblue} ' + transcript.title + r'}'
        doc += '\n'
        doc += r'    \vspace{0.5cm}'
        doc += '\n\n'
        doc += r'    {\large Debate Transcript}'
        doc += '\n'
        doc += r'    \vspace{0.2cm}'
        doc += '\n\n'
        doc += r'    {\large ' + transcript.date + r'}'
        doc += '\n'
        
        # Metadata
        if transcript.metadata:
            doc += r'    \vspace{1cm}'
            doc += '\n\n'
            for key, value in transcript.metadata.items():
                if key.lower() not in ['title', 'date']:
                    doc += r'    {\textit{' + key + r':} ' + value + r'}'
                    doc += '\n\n'
        
        doc += r'\end{center}'
        doc += '\n'
        doc += r'\newpage'
        doc += '\n\n'
        
        # Participants section
        doc += r'\section*{Participants}'
        doc += '\n\n'
        doc += r'\begin{itemize}[leftmargin=*]'
        doc += '\n'
        
        for speaker in transcript.participants:
            color = self._get_speaker_color(speaker.name)
            role = speaker.role if speaker.role else "Participant"
            doc += f'    \\item \\textbf{{\\textcolor{{{color}}}{{{speaker.name}}}}} --- {role}\n'
        
        doc += r'\end{itemize}'
        doc += '\n\n'
        doc += r'\vspace{0.5cm}'
        doc += '\n\n'
        
        # Transcript content
        doc += r'\section*{Transcript}'
        doc += '\n\n'
        
        for turn in transcript.turns:
            color = self._get_speaker_color(turn.speaker.name)
            
            # Speaker name and timestamp
            if turn.timestamp:
                doc += f'\\speakername{{{color}}}{{{turn.speaker.name}}} \\timestamp{{{turn.timestamp}}}\n\n'
            else:
                doc += f'\\speakername{{{color}}}{{{turn.speaker.name}}}\n\n'
            
            # Content
            content = self._convert_markdown_to_latex(turn.content)
            doc += f'\\turncontent{{{content}}}\n\n'
        
        # End document
        doc += r'\end{document}'
        
        return doc


def main():
    """Main entry point for LaTeX generation."""
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    from transform_transcript import TranscriptParser
    
    if len(sys.argv) < 2:
        print("Usage: python latex_formatter.py <input.md> [output.tex|output.zip]")
        print("\nGenerates LaTeX file from markdown transcript.")
        print("\nOutput options:")
        print("  .tex - LaTeX file only")
        print("  .zip - Overleaf-ready package (recommended)")
        print("\nCompile with: xelatex output.tex")
        print("Or upload .zip to Overleaf for online compilation.")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # Determine output format from extension or default to .zip
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    else:
        output_file = input_file.replace('.md', '.zip')
    
    # Check if user wants zip package
    create_zip = output_file.endswith('.zip')
    
    if create_zip:
        tex_file = output_file.replace('.zip', '.tex')
    else:
        tex_file = output_file
        if not tex_file.endswith('.tex'):
            tex_file += '.tex'
    
    print(f"📖 Reading transcript: {input_file}")
    
    # Read markdown content
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
    except FileNotFoundError:
        print(f"❌ Error: File not found: {input_file}")
        sys.exit(1)
    
    # Parse transcript
    print("🔍 Parsing transcript structure...")
    parser = TranscriptParser()
    transcript = parser.parse(markdown_content)
    
    print(f"   Found {len(transcript.participants)} participants")
    print(f"   Parsed {len(transcript.turns)} speaking turns")
    
    # Generate LaTeX
    print(f"📄 Generating LaTeX file: {tex_file}")
    formatter = LaTeXFormatter()
    formatter.format_to_latex(transcript, tex_file)
    
    print(f"✅ Success! LaTeX file created: {tex_file}")
    
    # Create Overleaf package if requested
    if create_zip:
        print(f"\n📦 Creating Overleaf package...")
        from overleaf_packager import create_overleaf_package
        create_overleaf_package(tex_file, output_file)
        
        # Clean up temporary .tex file
        import os
        os.remove(tex_file)
        print(f"   Cleaned up temporary {tex_file}")
    else:
        print(f"\n📝 To compile:")
        print(f"   Local:    xelatex {tex_file}")
        print(f"   Overleaf: Upload {tex_file} and compile with XeLaTeX")
        print(f"\n💡 Tip: Use .zip output for Overleaf-ready package:")
        print(f"   python latex_formatter.py {input_file} output.zip")


if __name__ == '__main__':
    main()
