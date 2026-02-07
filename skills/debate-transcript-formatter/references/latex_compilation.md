# LaTeX Compilation Instructions

This transcript has been formatted as a LaTeX document for professional typesetting.

## Option 1: Compile on Overleaf (Recommended for CJK text)

1. Go to [Overleaf](https://www.overleaf.com)
2. Create a new blank project
3. Upload the `.tex` file
4. Set the compiler to **XeLaTeX**:
   - Click the "Menu" button (top left)
   - Under "Settings" → "Compiler", select "XeLaTeX"
5. Click "Recompile"

**Why XeLaTeX?** It provides the best Unicode and CJK font support.

## Option 2: Compile Locally

### Requirements

- TeX Live (full installation) or MiKTeX
- XeLaTeX compiler

### For Chinese/CJK Documents

The document uses `ctexart` which works out-of-the-box on Overleaf and most modern TeX distributions.

If you encounter font issues, you can modify the preamble:

```latex
% Comment out ctexart
%\documentclass[12pt,a4paper]{ctexart}

% Use article with xeCJK instead
\documentclass[12pt,a4paper]{article}
\usepackage{xeCJK}
\setCJKmainfont{Noto Sans CJK SC}  % or SimSun, FandolSong, etc.
```

### Compilation Commands

```bash
# Standard compilation
xelatex your_file.tex

# Full compilation (if you have bibliography/cross-references)
xelatex your_file.tex
xelatex your_file.tex
```

### For English Documents

English-only documents can also be compiled with pdfLaTeX:

```bash
pdflatex your_file.tex
```

## Document Features

- **Color-coded speakers**: Each participant has a distinct color
- **Professional typography**: Proper spacing and margins
- **Title page**: Centered title with metadata
- **Participants section**: List of all speakers
- **Formatted transcript**: Clean, readable dialogue layout

## Customization

You can customize the document by editing:

- **Colors**: Modify the `\definecolor` commands (lines 21-28)
- **Fonts**: Change document class or add font packages
- **Layout**: Adjust `\geometry` settings (lines 14-19)
- **Spacing**: Modify `\vspace` values in custom commands

## Troubleshooting

### "Font not found" errors

- **Overleaf**: Should work automatically with XeLaTeX
- **Local**: Install missing fonts or change `\setCJKmainfont{...}` to an installed font
  - Ubuntu/Debian: `sudo apt-get install fonts-noto-cjk`
  - macOS: Fonts usually pre-installed
  - Windows: Install [Noto CJK fonts](https://www.google.com/get/noto/)

### Compilation fails

1. Check compiler is set to **XeLaTeX** (not pdfLaTeX)
2. Ensure full TeX distribution is installed
3. Check error log for specific issues

### Character encoding issues

- Ensure the `.tex` file is saved as **UTF-8**
- Most modern editors default to UTF-8

## File Structure

```
your_file.tex          # Main LaTeX source
your_file.pdf          # Compiled output (after compilation)
your_file.aux          # Auxiliary file (can be deleted)
your_file.log          # Compilation log (useful for debugging)
```

## Support

For LaTeX help:
- [Overleaf Documentation](https://www.overleaf.com/learn)
- [TeX StackExchange](https://tex.stackexchange.com/)
- [ctex Documentation](https://ctan.org/pkg/ctex) (for Chinese)
