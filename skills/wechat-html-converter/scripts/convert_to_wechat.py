#!/usr/bin/env python3
"""
Convert Markdown, Word, or HTML documents to WeChat Official Account compatible HTML.

Usage:
    python convert_to_wechat.py input_file output_file

Supported formats: .md, .docx, .html
"""

import sys
import os
from pathlib import Path
import re

def install_dependencies():
    """Install required packages if not available."""
    try:
        import markdown
        from bs4 import BeautifulSoup
        from docx import Document
    except ImportError:
        print("Installing required packages...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", 
                             "markdown", "beautifulsoup4", "python-docx", "lxml",
                             "--break-system-packages"])
        print("Packages installed successfully!\n")

install_dependencies()

import markdown
from bs4 import BeautifulSoup, Tag
from docx import Document

# WeChat HTML specifications
ALLOWED_TAGS = {'p', 'h2', 'h3', 'ul', 'ol', 'li', 'span', 'img', 'a', 'table', 'tr', 'th', 'td', 'br', 'strong', 'em'}
ALLOWED_STYLES = {'color', 'background-color', 'font-size', 'font-weight', 'line-height', 'text-align', 'font-style'}
FORBIDDEN_TAGS = {'script', 'style', 'iframe', 'h1', 'div'}

# Default WeChat styles
WECHAT_STYLES = {
    'h2': 'font-size: 22px; font-weight: bold; line-height: 1.6; color: #333; margin: 20px 0 10px 0;',
    'h3': 'font-size: 18px; font-weight: bold; line-height: 1.6; color: #333; margin: 15px 0 8px 0;',
    'p': 'font-size: 16px; line-height: 1.75; color: #333; margin: 10px 0;',
    'li': 'font-size: 16px; line-height: 1.75; color: #333; margin: 5px 0;',
    'code': 'background-color: #f5f5f5; color: #d73a49; font-size: 14px; padding: 2px 4px;',
    'code_block': 'background-color: #f6f8fa; color: #24292e; font-size: 14px; line-height: 1.6; padding: 16px; margin: 10px 0;',
    'table': 'border-collapse: collapse; margin: 10px 0; font-size: 14px;',
    'th': 'background-color: #f6f8fa; color: #24292e; font-weight: bold; padding: 8px; text-align: left; border: 1px solid #ddd;',
    'td': 'padding: 8px; border: 1px solid #ddd; color: #333;',
    'blockquote': 'background-color: #f9f9f9; color: #666; padding: 10px 15px; margin: 10px 0; border-left: 4px solid #ddd;',
    'a': 'color: #0366d6; text-decoration: underline;',
}

def read_markdown(filepath):
    """Convert Markdown file to HTML."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Convert markdown to HTML with extensions
    html = markdown.markdown(content, extensions=[
        'extra',          # Tables, footnotes, etc.
        'codehilite',     # Code highlighting
        'fenced_code',    # Fenced code blocks
        'nl2br',          # Newline to <br>
    ])
    return html

def read_docx(filepath):
    """Convert Word document to HTML."""
    doc = Document(filepath)
    html_parts = []
    
    for para in doc.paragraphs:
        if not para.text.strip():
            continue
            
        # Detect heading levels
        if para.style.name.startswith('Heading'):
            level = para.style.name.replace('Heading ', '')
            if level == '1':
                html_parts.append(f'<h2>{para.text}</h2>')
            elif level == '2':
                html_parts.append(f'<h2>{para.text}</h2>')
            elif level == '3':
                html_parts.append(f'<h3>{para.text}</h3>')
            else:
                html_parts.append(f'<h3>{para.text}</h3>')
        else:
            # Process runs for inline formatting
            p_html = '<p>'
            for run in para.runs:
                text = run.text
                if run.bold and run.italic:
                    p_html += f'<span style="font-weight: bold; font-style: italic;">{text}</span>'
                elif run.bold:
                    p_html += f'<span style="font-weight: bold;">{text}</span>'
                elif run.italic:
                    p_html += f'<span style="font-style: italic;">{text}</span>'
                else:
                    p_html += text
            p_html += '</p>'
            html_parts.append(p_html)
    
    return ''.join(html_parts)

def read_html(filepath):
    """Read existing HTML file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def sanitize_html(html):
    """Sanitize HTML according to WeChat restrictions."""
    soup = BeautifulSoup(html, 'lxml')
    
    # Remove forbidden tags
    for tag in FORBIDDEN_TAGS:
        for element in soup.find_all(tag):
            element.decompose()
    
    # Convert h1 to h2
    for h1 in soup.find_all('h1'):
        h1.name = 'h2'
    
    # Convert div to p
    for div in soup.find_all('div'):
        div.name = 'p'
    
    # Handle code blocks
    for pre in soup.find_all('pre'):
        code = pre.find('code')
        code_text = code.get_text() if code else pre.get_text()
        # Replace with styled paragraph
        p = soup.new_tag('p')
        p.string = code_text
        p['style'] = WECHAT_STYLES['code_block']
        pre.replace_with(p)
    
    # Handle inline code
    for code in soup.find_all('code'):
        span = soup.new_tag('span')
        span.string = code.get_text()
        span['style'] = WECHAT_STYLES['code']
        code.replace_with(span)
    
    # Handle blockquotes
    for blockquote in soup.find_all('blockquote'):
        p = soup.new_tag('p')
        p.string = blockquote.get_text()
        p['style'] = WECHAT_STYLES['blockquote']
        blockquote.replace_with(p)
    
    # Handle strong/b tags
    for tag in soup.find_all(['strong', 'b']):
        span = soup.new_tag('span')
        span.string = tag.get_text()
        span['style'] = 'font-weight: bold;'
        tag.replace_with(span)
    
    # Handle em/i tags
    for tag in soup.find_all(['em', 'i']):
        span = soup.new_tag('span')
        span.string = tag.get_text()
        span['style'] = 'font-style: italic;'
        tag.replace_with(span)
    
    return soup

def apply_inline_styles(soup):
    """Apply inline styles to elements."""
    
    # Apply default styles
    for tag_name, default_style in WECHAT_STYLES.items():
        if tag_name in ['code', 'code_block', 'blockquote']:
            continue  # Already handled
            
        for tag in soup.find_all(tag_name):
            existing_style = tag.get('style', '')
            if existing_style:
                # Merge styles
                tag['style'] = f"{default_style} {existing_style}"
            else:
                tag['style'] = default_style
    
    return soup

def clean_attributes(soup):
    """Remove forbidden attributes (class, id) and non-allowed style properties."""
    
    for tag in soup.find_all(True):
        # Remove class and id
        if 'class' in tag.attrs:
            del tag.attrs['class']
        if 'id' in tag.attrs:
            del tag.attrs['id']
        
        # Clean style attribute
        if 'style' in tag.attrs:
            style = tag.attrs['style']
            # Parse style
            style_dict = {}
            for item in style.split(';'):
                if ':' in item:
                    prop, value = item.split(':', 1)
                    prop = prop.strip()
                    value = value.strip()
                    if prop in ALLOWED_STYLES:
                        style_dict[prop] = value
            
            # Rebuild style
            if style_dict:
                tag.attrs['style'] = '; '.join([f"{k}: {v}" for k, v in style_dict.items()])
            else:
                del tag.attrs['style']
        
        # Remove tags not in allowed list
        if tag.name not in ALLOWED_TAGS:
            tag.unwrap()  # Remove tag but keep content
    
    return soup

def convert_to_wechat(input_file, output_file):
    """Main conversion function."""
    
    input_path = Path(input_file)
    
    if not input_path.exists():
        print(f"Error: File '{input_file}' not found.")
        return False
    
    # Read and convert to HTML
    print(f"Reading {input_path.name}...")
    ext = input_path.suffix.lower()
    
    if ext == '.md':
        html = read_markdown(input_file)
    elif ext == '.docx':
        html = read_docx(input_file)
    elif ext in ['.html', '.htm']:
        html = read_html(input_file)
    else:
        print(f"Error: Unsupported file format '{ext}'")
        print("Supported formats: .md, .docx, .html")
        return False
    
    # Sanitize HTML
    print("Sanitizing HTML...")
    soup = sanitize_html(html)
    
    # Apply inline styles
    print("Applying WeChat styles...")
    soup = apply_inline_styles(soup)
    
    # Clean attributes
    print("Cleaning attributes...")
    soup = clean_attributes(soup)
    
    # Extract body content (remove html, head, body tags added by lxml)
    body = soup.find('body')
    if body:
        content = ''.join([str(child) for child in body.children])
    else:
        content = str(soup)
    
    # Write output
    print(f"Writing to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"\n✅ Conversion complete!")
    print(f"Output: {output_file}")
    print(f"\nNext steps:")
    print(f"1. Open {output_file} in a browser to preview")
    print(f"2. Copy the HTML content")
    print(f"3. Paste into WeChat Official Account editor")
    print(f"4. Upload images to WeChat media library and update <img> src URLs")
    
    return True

def main():
    if len(sys.argv) != 3:
        print("Usage: python convert_to_wechat.py <input_file> <output_file>")
        print("\nSupported input formats: .md, .docx, .html")
        print("\nExample:")
        print("  python convert_to_wechat.py article.md wechat_article.html")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    success = convert_to_wechat(input_file, output_file)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
