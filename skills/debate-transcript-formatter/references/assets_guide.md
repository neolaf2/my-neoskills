# Working with Images, Fonts, and Assets

## Overview

The debate transcript formatter supports rich media packages including:
- 📸 **Images**: Speaker photos, logos, diagrams, charts
- 🔤 **Custom Fonts**: Brand fonts, special typography
- 📎 **Assets**: Branding guidelines, backgrounds, supporting documents

## Directory Structure

Organize your assets in this recommended structure:

```
project/
├── transcript.md          # Your debate markdown
├── images/               # Image files
│   ├── speaker1.jpg
│   ├── speaker2.jpg
│   ├── logo.png
│   └── chart.pdf
├── fonts/                # Font files
│   ├── BrandFont-Regular.ttf
│   ├── BrandFont-Bold.ttf
│   └── BrandFont-Italic.ttf
└── assets/               # Other resources
    ├── branding.pdf
    └── guidelines.md
```

## Usage Examples

### Basic Package with Images

```bash
python scripts/enhanced_packager.py transcript.tex output.zip -i ./images
```

### Package with Images and Fonts

```bash
python scripts/enhanced_packager.py transcript.tex output.zip -i ./images -f ./fonts
```

### Complete Package

```bash
python scripts/enhanced_packager.py transcript.tex output.zip \
    -i ./images \
    -f ./fonts \
    -a ./assets \
    -m transcript.md  # Detects image references from markdown
```

## Image Guidelines

### Supported Formats

- **PNG**: Best for logos, screenshots, graphics with transparency
- **JPG/JPEG**: Best for photos, complex images
- **PDF**: Best for vector graphics, diagrams
- **SVG**: Convert to PDF first (Overleaf doesn't support SVG directly)

### Recommended Specifications

- **Speaker photos**: 300×300px minimum, square aspect ratio
- **Logos**: Vector format (PDF) preferred, or PNG at 300 DPI
- **Charts/Diagrams**: PDF for scalability
- **Resolution**: 150-300 DPI for print quality

### File Naming

Use descriptive, lowercase names without spaces:
- ✅ `speaker_alice_johnson.jpg`
- ✅ `company_logo_blue.png`
- ✅ `revenue_chart_2024.pdf`
- ❌ `Image 1.jpg`
- ❌ `SPEAKER PHOTO.PNG`

## Referencing Images in Markdown

### Basic Image Syntax

```markdown
![Speaker Alice](images/alice.jpg)

![Company Logo](images/logo.png)

![Chart showing growth](images/chart.pdf)
```

The enhanced packager will:
1. Detect these image references
2. Copy images to the Overleaf package
3. Preserve the relative paths

### In LaTeX (after generation)

After conversion to LaTeX, you can enhance image placement:

```latex
% Simple inclusion
\includegraphics[width=0.5\textwidth]{images/speaker.jpg}

% With figure environment
\begin{figure}[h]
    \centering
    \includegraphics[width=0.8\textwidth]{images/chart.pdf}
    \caption{Revenue growth over time}
    \label{fig:revenue}
\end{figure}

% Wrapped with text
\begin{wrapfigure}{r}{0.3\textwidth}
    \centering
    \includegraphics[width=0.28\textwidth]{images/speaker.jpg}
    \caption{Dr. Smith}
\end{wrapfigure}
```

## Custom Fonts

### Font File Types

- **TTF** (TrueType): Most common, widely supported
- **OTF** (OpenType): Modern, feature-rich
- **TTC** (TrueType Collection): Contains multiple fonts
- **WOFF/WOFF2**: Web fonts (work in XeLaTeX)

### Font Naming Convention

Include style in filename:
- `BrandFont-Regular.ttf`
- `BrandFont-Bold.ttf`
- `BrandFont-Italic.ttf`
- `BrandFont-BoldItalic.ttf`

### Automatic Font Loading

The enhanced packager automatically generates font loading code:

```latex
\usepackage{fontspec}
\setmainfont{fonts/BrandFont-Regular.ttf}[
    BoldFont = fonts/BrandFont-Bold.ttf,
    ItalicFont = fonts/BrandFont-Italic.ttf
]
```

### Manual Font Configuration

You can customize fonts in the LaTeX preamble:

```latex
% Set main document font
\setmainfont{fonts/MyFont-Regular.ttf}

% Set different font for sections
\setsansfont{fonts/HeadingFont-Bold.ttf}

% Use specific font for Chinese
\setCJKmainfont{fonts/NotoSansCJK-Regular.ttc}

% Define custom font families
\newfontfamily\headingfont{fonts/Special-Bold.ttf}
```

## Advanced Image Techniques

### Speaker Photos in Transcript

Add photos next to speaker names:

```latex
% Modify the \speakername command
\renewcommand{\speakername}[2]{%
    \vspace{0.3cm}
    \noindent
    % Add photo if exists
    \raisebox{-0.9\height}{%
        \includegraphics[height=1.5cm]{images/speaker_#2.jpg}%
    }
    \hspace{0.3cm}
    {\large\textbf{\textcolor{#1}{#2}}}%
}
```

### Title Page with Logo

```latex
% In title page section
\begin{center}
    \includegraphics[width=0.3\textwidth]{images/logo.png}
    
    \vspace{1cm}
    
    {\Huge\bfseries Your Debate Title}
    ...
\end{center}
```

### Background Watermark

```latex
% Add to preamble
\usepackage{background}
\backgroundsetup{
    scale=1,
    opacity=0.1,
    angle=0,
    contents={\includegraphics[width=\paperwidth]{images/watermark.pdf}}
}
```

### Side-by-Side Images

```latex
\begin{figure}[h]
    \centering
    \begin{minipage}{0.45\textwidth}
        \centering
        \includegraphics[width=\textwidth]{images/before.jpg}
        \caption{Before}
    \end{minipage}
    \hfill
    \begin{minipage}{0.45\textwidth}
        \centering
        \includegraphics[width=\textwidth]{images/after.jpg}
        \caption{After}
    \end{minipage}
\end{figure}
```

## Asset Management

### Branding Guidelines

Include brand assets for consistency:

```
assets/
├── brand_colors.pdf      # Color palette
├── logo_usage.pdf        # Logo guidelines
├── typography.md         # Font specifications
└── style_guide.pdf       # Complete style guide
```

### Reference Assets in README

The enhanced packager creates a README that lists all included assets, making them discoverable to editors.

## Complete Workflow Example

### 1. Prepare Assets

```bash
# Organize your files
mkdir -p my_debate/{images,fonts,assets}

# Add speaker photos
cp photos/*.jpg my_debate/images/

# Add company logo
cp branding/logo.png my_debate/images/

# Add custom fonts
cp fonts/*.ttf my_debate/fonts/

# Add branding guide
cp guidelines.pdf my_debate/assets/
```

### 2. Create Markdown with Images

```markdown
# Executive Leadership Debate

![Company Logo](images/logo.png)

**Date**: 2024-12-31

**CEO Sarah Chen**: Our Q4 results exceeded expectations.

![Revenue Chart](images/revenue_q4.pdf)

As you can see from the chart, we've grown 40% year-over-year.

**CFO Marcus Lee**: These are impressive numbers, but let me provide context...
```

### 3. Generate LaTeX

```bash
python scripts/latex_formatter.py my_debate/transcript.md debate.tex
```

### 4. Create Enhanced Package

```bash
python scripts/enhanced_packager.py debate.tex corporate_debate.zip \
    -i my_debate/images \
    -f my_debate/fonts \
    -a my_debate/assets \
    -m my_debate/transcript.md
```

### 5. Upload to Overleaf

1. Upload `corporate_debate.zip` to Overleaf
2. Set compiler to **XeLaTeX**
3. Customize as needed
4. Compile and download PDF

## Troubleshooting

### Images Don't Appear

**Problem**: Images referenced but not visible in PDF

**Solutions**:
- Check file paths match exactly (case-sensitive)
- Ensure images are in the `images/` folder
- Verify image format is supported (PNG, JPG, PDF)
- Check LaTeX log for "file not found" errors

### Font Errors

**Problem**: "Font not found" or rendering issues

**Solutions**:
- Verify compiler is set to **XeLaTeX** (required for custom fonts)
- Check font files are in `fonts/` folder
- Ensure font filenames match in `\setmainfont` commands
- Try using full font paths: `fonts/FontName-Regular.ttf`

### Package Too Large

**Problem**: Zip file exceeds Overleaf size limits

**Solutions**:
- Optimize images (compress JPGs, reduce PNG sizes)
- Convert large images to PDF
- Use web-hosted images for very large files
- Split into multiple projects if necessary

### SVG Images Not Working

**Problem**: SVG images don't render

**Solutions**:
- Convert SVG to PDF using Inkscape or online tools
- Use `\includesvg` package (requires Inkscape on server)
- Overleaf: Use PDF format instead

## Best Practices

1. **Keep images optimized**: Balance quality and file size
2. **Use consistent naming**: Lowercase, descriptive, no spaces
3. **Organize by type**: Separate images, fonts, assets into folders
4. **Document your assets**: Include README explaining what each file is
5. **Test locally first**: Verify images/fonts work before uploading
6. **Version control**: Keep source assets in git/backup
7. **License compliance**: Ensure you have rights to use fonts/images

## Size Recommendations

- **Total package**: Under 50 MB for Overleaf
- **Individual images**: Under 2 MB each
- **Fonts**: Under 500 KB per font file
- **PDF documents**: Compress to under 5 MB

## License Considerations

### Images

- Use only images you own or have license for
- Credit photographers/sources as required
- Check commercial use restrictions

### Fonts

- Ensure font license allows PDF embedding
- Commercial fonts may require license for print/distribution
- Consider open-source fonts (Google Fonts, Font Squirrel)

### Assets

- Respect copyright on all materials
- Include attribution where required
- Check redistribution restrictions
