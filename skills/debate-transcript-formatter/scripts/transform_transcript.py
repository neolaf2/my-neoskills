#!/usr/bin/env python3
"""
Transform AI debate transcripts from markdown into polished PDF documents.

Domain Model:
- Transcript: Container for the entire debate
- Speaker: Participant in the debate
- Turn: Single speaking turn with timestamp
- VisualElement: Formatting enhancement (dividers, highlights, etc.)
"""

import re
import sys
from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime, timedelta
from pathlib import Path


@dataclass
class Speaker:
    """Represents a participant in the debate."""
    name: str
    role: Optional[str] = None
    color: str = "#2c3e50"  # Default dark blue-gray
    
    
@dataclass
class Turn:
    """Represents a single speaking turn in the debate."""
    speaker: Speaker
    timestamp: Optional[str]
    content: str
    turn_number: int
    
    
@dataclass
class Transcript:
    """Container for the entire debate transcript."""
    title: str
    date: str
    participants: List[Speaker]
    turns: List[Turn]
    metadata: Dict[str, str]


class TranscriptParser:
    """Parse markdown transcript into structured domain model."""
    
    # Common speaker color palette
    SPEAKER_COLORS = {
        0: "#2c3e50",  # Dark blue-gray
        1: "#c0392b",  # Dark red
        2: "#16a085",  # Teal
        3: "#8e44ad",  # Purple
        4: "#d68910",  # Gold
        5: "#27ae60",  # Green
    }
    
    def __init__(self):
        self.speakers: Dict[str, Speaker] = {}
        self.speaker_counter = 0
        
    def parse(self, markdown_content: str) -> Transcript:
        """Parse markdown content into Transcript object."""
        lines = markdown_content.split('\n')
        
        # Extract metadata
        title = self._extract_title(lines)
        date = self._extract_date(lines)
        metadata = self._extract_metadata(lines)
        
        # Parse turns
        turns = self._parse_turns(lines)
        
        participants = list(self.speakers.values())
        
        return Transcript(
            title=title,
            date=date,
            participants=participants,
            turns=turns,
            metadata=metadata
        )
    
    def _extract_title(self, lines: List[str]) -> str:
        """Extract debate title from markdown."""
        for line in lines[:20]:  # Check first 20 lines
            if line.startswith('# '):
                return line[2:].strip()
        return "AI Debate Transcript"
    
    def _extract_date(self, lines: List[str]) -> str:
        """Extract debate date from markdown."""
        date_pattern = r'\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4}|[A-Z][a-z]+\s+\d{1,2},?\s+\d{4}'
        for line in lines[:30]:
            match = re.search(date_pattern, line)
            if match:
                return match.group()
        return datetime.now().strftime("%Y-%m-%d")
    
    def _extract_metadata(self, lines: List[str]) -> Dict[str, str]:
        """Extract metadata from markdown frontmatter or header."""
        metadata = {}
        in_frontmatter = False
        
        for line in lines:
            if line.strip() == '---':
                in_frontmatter = not in_frontmatter
                continue
            
            if in_frontmatter and ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()
        
        return metadata
    
    def _parse_turns(self, lines: List[str]) -> List[Turn]:
        """Parse speaking turns from markdown content."""
        turns = []
        turn_number = 0
        current_speaker = None
        current_timestamp = None
        current_content = []
        
        # Pattern: **Speaker Name** [HH:MM:SS] or **Speaker Name:**
        speaker_pattern = r'\*\*([^*]+)\*\*(?:\s*\[([^\]]+)\])?:?'
        
        for line in lines:
            # Check for speaker line
            speaker_match = re.match(speaker_pattern, line)
            
            if speaker_match:
                # Save previous turn
                if current_speaker and current_content:
                    turn_number += 1
                    turns.append(Turn(
                        speaker=current_speaker,
                        timestamp=current_timestamp,
                        content='\n'.join(current_content).strip(),
                        turn_number=turn_number
                    ))
                    current_content = []
                
                # Start new turn
                speaker_name = speaker_match.group(1).strip()
                current_timestamp = speaker_match.group(2)
                
                # Get or create speaker
                if speaker_name not in self.speakers:
                    color_idx = self.speaker_counter % len(self.SPEAKER_COLORS)
                    self.speakers[speaker_name] = Speaker(
                        name=speaker_name,
                        color=self.SPEAKER_COLORS[color_idx]
                    )
                    self.speaker_counter += 1
                
                current_speaker = self.speakers[speaker_name]
                
                # Check if content starts on same line
                remainder = line[speaker_match.end():].strip()
                if remainder:
                    current_content.append(remainder)
            
            elif current_speaker and line.strip():
                # Continue current speaker's content
                current_content.append(line)
        
        # Save last turn
        if current_speaker and current_content:
            turn_number += 1
            turns.append(Turn(
                speaker=current_speaker,
                timestamp=current_timestamp,
                content='\n'.join(current_content).strip(),
                turn_number=turn_number
            ))
        
        return turns


class PDFFormatter:
    """Generate formatted PDF from Transcript using ReportLab."""
    
    def __init__(self):
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                Table, TableStyle, KeepTogether
            )
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.pdfbase.cidfonts import UnicodeCIDFont
            
            self.rl_available = True
            self.colors = colors
            self.letter = letter
            self.A4 = A4
            self.getSampleStyleSheet = getSampleStyleSheet
            self.ParagraphStyle = ParagraphStyle
            self.inch = inch
            self.SimpleDocTemplate = SimpleDocTemplate
            self.Paragraph = Paragraph
            self.Spacer = Spacer
            self.PageBreak = PageBreak
            self.Table = Table
            self.TableStyle = TableStyle
            self.KeepTogether = KeepTogether
            self.TA_LEFT = TA_LEFT
            self.TA_CENTER = TA_CENTER
            self.TA_JUSTIFY = TA_JUSTIFY
            self.pdfmetrics = pdfmetrics
            self.TTFont = TTFont
            self.UnicodeCIDFont = UnicodeCIDFont
            
            # Try to register CJK fonts
            self._register_cjk_fonts()
            
        except ImportError:
            self.rl_available = False
    
    def _register_cjk_fonts(self):
        """Register fonts that support Chinese/Japanese/Korean characters."""
        try:
            # Try to register common CJK CID fonts (built into ReportLab)
            self.pdfmetrics.registerFont(self.UnicodeCIDFont('STSong-Light'))
            self.cjk_font = 'STSong-Light'
            self.cjk_available = True
        except:
            # Fallback: try to find system fonts
            import os
            font_paths = [
                # Linux
                '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
                '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                '/usr/share/fonts/truetype/arphic/uming.ttc',
                '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
                '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
                # macOS
                '/System/Library/Fonts/PingFang.ttc',
                '/Library/Fonts/Arial Unicode.ttf',
                # Windows
                'C:/Windows/Fonts/msyh.ttc',
                'C:/Windows/Fonts/simsun.ttc',
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        self.pdfmetrics.registerFont(self.TTFont('CJKFont', font_path))
                        self.cjk_font = 'CJKFont'
                        self.cjk_available = True
                        return
                    except:
                        continue
            
            # No CJK font found
            self.cjk_available = False
            self.cjk_font = 'Helvetica'
    
    def _contains_cjk(self, text):
        """Check if text contains Chinese, Japanese, or Korean characters."""
        if not text:
            return False
        # Unicode ranges for CJK characters
        for char in text:
            code = ord(char)
            if (0x4E00 <= code <= 0x9FFF or  # CJK Unified Ideographs
                0x3400 <= code <= 0x4DBF or  # CJK Extension A
                0x20000 <= code <= 0x2A6DF or  # CJK Extension B
                0x3040 <= code <= 0x309F or  # Hiragana
                0x30A0 <= code <= 0x30FF or  # Katakana
                0xAC00 <= code <= 0xD7AF):  # Hangul
                return True
        return False
    
    def format_to_pdf(self, transcript: Transcript, output_path: str):
        """Generate formatted PDF from transcript."""
        if not self.rl_available:
            raise ImportError(
                "ReportLab is required for PDF generation. "
                "Install with: pip install reportlab --break-system-packages"
            )
        
        # Detect if transcript contains CJK characters
        has_cjk = (self._contains_cjk(transcript.title) or 
                   self._contains_cjk(transcript.date) or
                   any(self._contains_cjk(p.name) for p in transcript.participants) or
                   any(self._contains_cjk(t.content) for t in transcript.turns))
        
        if has_cjk and not self.cjk_available:
            print("⚠️  Warning: Chinese/Japanese/Korean characters detected but no CJK font available.")
            print("   Text may not display correctly. Attempting to use available fonts...")
        
        # Create document
        doc = self.SimpleDocTemplate(
            output_path,
            pagesize=self.letter,
            rightMargin=0.75*self.inch,
            leftMargin=0.75*self.inch,
            topMargin=0.75*self.inch,
            bottomMargin=0.75*self.inch
        )
        
        # Build content
        story = []
        styles = self._create_styles(has_cjk=has_cjk)
        
        # Add title page
        story.extend(self._create_title_page(transcript, styles))
        story.append(self.PageBreak())
        
        # Add participants list
        story.extend(self._create_participants_section(transcript, styles))
        story.append(self.Spacer(1, 0.3*self.inch))
        
        # Add transcript content
        story.extend(self._create_transcript_content(transcript, styles))
        
        # Build PDF
        doc.build(story)
    
    def _create_styles(self, has_cjk=False):
        """Create custom paragraph styles."""
        styles = self.getSampleStyleSheet()
        
        # Choose font based on content
        if has_cjk and self.cjk_available:
            base_font = self.cjk_font
            bold_font = self.cjk_font
            italic_font = self.cjk_font
        else:
            base_font = 'Helvetica'
            bold_font = 'Helvetica-Bold'
            italic_font = 'Helvetica-Oblique'
        
        # Title style
        styles.add(self.ParagraphStyle(
            name='CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=self.colors.HexColor('#2c3e50'),
            spaceAfter=12,
            alignment=self.TA_CENTER,
            fontName=bold_font
        ))
        
        # Subtitle style
        styles.add(self.ParagraphStyle(
            name='Subtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=self.colors.HexColor('#7f8c8d'),
            spaceAfter=20,
            alignment=self.TA_CENTER,
            fontName=base_font
        ))
        
        # Speaker name style
        styles.add(self.ParagraphStyle(
            name='SpeakerName',
            parent=styles['Normal'],
            fontSize=11,
            textColor=self.colors.HexColor('#2c3e50'),
            fontName=bold_font,
            spaceAfter=4,
            spaceBefore=12
        ))
        
        # Timestamp style
        styles.add(self.ParagraphStyle(
            name='Timestamp',
            parent=styles['Normal'],
            fontSize=9,
            textColor=self.colors.HexColor('#95a5a6'),
            fontName=italic_font
        ))
        
        # Content style
        styles.add(self.ParagraphStyle(
            name='TurnContent',
            parent=styles['Normal'],
            fontSize=10,
            textColor=self.colors.HexColor('#34495e'),
            alignment=self.TA_JUSTIFY,
            spaceAfter=8,
            leading=14,
            fontName=base_font
        ))
        
        # Section header
        styles.add(self.ParagraphStyle(
            name='SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=self.colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName=bold_font
        ))
        
        return styles
    
    def _create_title_page(self, transcript: Transcript, styles) -> List:
        """Create formatted title page."""
        content = []
        
        # Add vertical spacing
        content.append(self.Spacer(1, 2*self.inch))
        
        # Title
        content.append(self.Paragraph(transcript.title, styles['CustomTitle']))
        
        # Subtitle with date
        subtitle = f"Debate Transcript • {transcript.date}"
        content.append(self.Paragraph(subtitle, styles['Subtitle']))
        
        # Add metadata if available
        if transcript.metadata:
            content.append(self.Spacer(1, 0.5*self.inch))
            for key, value in transcript.metadata.items():
                if key.lower() not in ['title', 'date']:
                    meta_text = f"<i>{key}:</i> {value}"
                    content.append(self.Paragraph(meta_text, styles['Normal']))
        
        return content
    
    def _create_participants_section(self, transcript: Transcript, styles) -> List:
        """Create participants section."""
        content = []
        
        content.append(self.Paragraph("Participants", styles['SectionHeader']))
        
        # Create table with participant info
        data = []
        for i, speaker in enumerate(transcript.participants, 1):
            role_text = speaker.role if speaker.role else "Participant"
            data.append([
                self.Paragraph(f"<b>{speaker.name}</b>", styles['Normal']),
                self.Paragraph(role_text, styles['Normal'])
            ])
        
        if data:
            table = self.Table(data, colWidths=[3*self.inch, 3*self.inch])
            table.setStyle(self.TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), self.colors.HexColor('#f8f9fa')),
                ('TEXTCOLOR', (0, 0), (-1, -1), self.colors.HexColor('#2c3e50')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, self.colors.HexColor('#dee2e6'))
            ]))
            content.append(table)
        
        return content
    
    def _create_transcript_content(self, transcript: Transcript, styles) -> List:
        """Create formatted transcript content."""
        content = []
        
        content.append(self.Paragraph("Transcript", styles['SectionHeader']))
        content.append(self.Spacer(1, 0.2*self.inch))
        
        for turn in transcript.turns:
            turn_content = self._format_turn(turn, styles)
            # Use KeepTogether to avoid breaking turns across pages
            content.append(self.KeepTogether(turn_content))
        
        return content
    
    def _format_turn(self, turn: Turn, styles) -> List:
        """Format a single speaking turn."""
        content = []
        
        # Speaker name with timestamp
        if turn.timestamp:
            header = f'<font color="{turn.speaker.color}"><b>{turn.speaker.name}</b></font> <font color="#95a5a6">[{turn.timestamp}]</font>'
        else:
            header = f'<font color="{turn.speaker.color}"><b>{turn.speaker.name}</b></font>'
        
        content.append(self.Paragraph(header, styles['SpeakerName']))
        
        # Content - handle markdown formatting carefully for CJK
        clean_content = turn.content
        
        # For CJK text, we need to be more careful with formatting
        # Convert markdown to HTML-like tags that work with CJK fonts
        clean_content = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', clean_content)  # Bold
        clean_content = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', clean_content)  # Italic
        clean_content = re.sub(r'`([^`]+)`', r'<font face="Courier">\1</font>', clean_content)  # Code
        
        content.append(self.Paragraph(clean_content, styles['TurnContent']))
        
        # Add subtle divider
        content.append(self.Spacer(1, 0.1*self.inch))
        
        return content


def main():
    """Main entry point for transcript transformation."""
    if len(sys.argv) < 2:
        print("Usage: python transform_transcript.py <input.md> [output.pdf]")
        print("\nTransforms AI debate transcripts from markdown to formatted PDF.")
        print("\nExpected markdown format:")
        print("  **Speaker Name** [HH:MM:SS]: Content...")
        print("  or")
        print("  **Speaker Name:** Content...")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.replace('.md', '.pdf')
    
    # Ensure output has .pdf extension
    if not output_file.endswith('.pdf'):
        output_file += '.pdf'
    
    print(f"📖 Reading transcript: {input_file}")
    
    # Read markdown content
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
    except FileNotFoundError:
        print(f"❌ Error: File not found: {input_file}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)
    
    # Parse transcript
    print("🔍 Parsing transcript structure...")
    parser = TranscriptParser()
    transcript = parser.parse(markdown_content)
    
    print(f"   Found {len(transcript.participants)} participants")
    print(f"   Parsed {len(transcript.turns)} speaking turns")
    
    # Generate PDF
    print(f"📄 Generating formatted PDF: {output_file}")
    formatter = PDFFormatter()
    
    try:
        formatter.format_to_pdf(transcript, output_file)
        print(f"✅ Success! PDF created: {output_file}")
    except ImportError as e:
        print(f"\n❌ {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
