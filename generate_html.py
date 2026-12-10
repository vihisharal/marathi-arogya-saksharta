import os
import re
import markdown
import add_emojis
add_emojis.process_markdown_files()
# १. मुख्य फाईल्सचा क्रम
ordered_files = [
    "README.md",
    "README2.md",
    "quick-symptom-index.md",
    "appendix-vaidyakiy-shabdakosh.md",
    "adhikrut-vaidyakiy-ayurvedic-sandarbha-sites.md"
]

# २. सर्व धडे (०१ ते २२९+) क्रमांकानुसार शोधणे
lesson_files = []
for f in os.listdir('.'):
    match = re.match(r'^(\d+)-.*\.md$', f)
    if match:
        lesson_files.append((int(match.group(1)), f))

lesson_files.sort(key=lambda x: x[0])
ordered_files.extend([f[1] for f in lesson_files])

existing_files = [f for f in ordered_files if os.path.exists(f)]

html_parts = ["""<!DOCTYPE html>
<html lang="mr">
<head>
<meta charset="UTF-8">
<style>
  @page { size: A4; margin: 15mm; }
  body { font-family: 'Noto Sans Devanagari', sans-serif; line-height: 1.65; font-size: 11pt; color: #222; }
  h1, h2, h3, h4 { color: #0b5394; page-break-after: avoid; margin-top: 16px; margin-bottom: 8px; }
  ul, ol { margin-top: 6px; margin-bottom: 12px; padding-left: 22px; }
  li { margin-bottom: 6px; line-height: 1.6; }
  p { margin-top: 6px; margin-bottom: 10px; }
  table { border-collapse: collapse; width: 100%; margin: 15px 0; font-size: 10pt; }
  th, td { border: 1px solid #888; padding: 6px; text-align: left; }
  th { background-color: #f0f4f8; }
  .page-break { page-break-after: always; }
  a { color: #1155cc; text-decoration: underline; }
  .nav-bar {
    background-color: #eef4fa;
    border: 1px solid #b6d0e8;
    border-radius: 5px;
    padding: 8px 12px;
    margin: 12px 0;
    font-size: 10pt;
    text-align: center;
    page-break-inside: avoid;
  }
  .nav-bar a {
    text-decoration: none;
    font-weight: bold;
    color: #0b5394;
    margin: 0 12px;
  }
  .nav-disabled {
    color: #888888;
    margin: 0 12px;
  }
</style>
</head>
<body>
"""]

def replace_md_links(match):
    full_path = match.group(1)
    filename_only = full_path.split('/')[-1]
    anchor = filename_only.replace('.md', '').lower()
    return f'(#{anchor})'

def fix_markdown_formatting(md_text):
    # १. जर मजकुरात एकाच ओळीत सलग बुलेट्स किंवा पायऱ्या असतील तर त्यांना वेगळे करणे
    lines = md_text.split('\n')
    fixed_lines = []
    
    for i, line in enumerate(lines):
        stripped = line.strip()
        # बुलेट पॉइंट्स (-, *, +) किंवा क्रमांक (1., १.) सुरू होत असल्यास आणि मागील ओळ रिकामी नसल्यास रिकामी ओळ जोडणे
        is_list_item = bool(re.match(r'^([-*+]|\d+\.|[०-९]+\.)\s+', stripped))
        if is_list_item and i > 0:
            prev_stripped = lines[i-1].strip()
            prev_is_list = bool(re.match(r'^([-*+]|\d+\.|[०-९]+\.)\s+', prev_stripped))
            if prev_stripped != "" and not prev_is_list:
                fixed_lines.append("")
        fixed_lines.append(line)
        
    return '\n'.join(fixed_lines)

total_files = len(existing_files)

for idx, filename in enumerate(existing_files):
    anchor_id = filename.replace('.md', '').lower()
    
    prev_link = f'<a href="#{existing_files[idx - 1].replace(".md", "").lower()}">[ ⬅️ मागील पाठ ]</a>' if idx > 0 else '<span class="nav-disabled">[ ⬅️ मागील पाठ ]</span>'
    next_link = f'<a href="#{existing_files[idx + 1].replace(".md", "").lower()}">[ पुढील पाठ ➡️ ]</a>' if idx < total_files - 1 else '<span class="nav-disabled">[ पुढील पाठ ➡️ ]</span>'
    
    num_match = re.match(r'^(\d+)-', filename)
    if num_match and int(num_match.group(1)) >= 101:
        index_link = '<a href="#readme2">[ 📑 अनुक्रमणिका (भाग-२) ]</a>'
    else:
        index_link = '<a href="#readme">[ 📑 अनुक्रमणिका ]</a>'
        
    nav_html = f'<div class="nav-bar">{prev_link} &nbsp;|&nbsp; {index_link} &nbsp;|&nbsp; {next_link}</div>\n'
    
    with open(filename, 'r', encoding='utf-8') as file:
        text = file.read()
        
        # बाह्य .md लिंक्सचे रूपांतर (#anchor) मध्ये करणे
        text = re.sub(r'\((?:https?://github\.com/[^)]+/)?([^)\s]+\.md)(?:#[^)]+)?\)', replace_md_links, text)
        
        # उपचार/कृती आणि बुलेट पॉइंट्सची मांडणी सुधारणे
        text = fix_markdown_formatting(text)
        
        # Markdown चे रूपांतर HTML मध्ये करणे ('nl2br' आणि 'sane_lists' मुळे प्रत्येक कृती स्वतंत्र ओळीवर दिसेल)
        html_body = markdown.markdown(text, extensions=['tables', 'nl2br', 'sane_lists'])
        
        if re.search(r'<(h[1-3])>', html_body):
            html_body = re.sub(r'<(h[1-3])>', rf'<\1 id="{anchor_id}">', html_body, count=1)
        else:
            html_body = f'<p id="{anchor_id}">&nbsp;</p>\n' + html_body
            
        html_parts.append(nav_html)
        html_parts.append(html_body)
        html_parts.append(nav_html)
        html_parts.append('<div class="page-break"></div>\n')

html_parts.append("</body></html>")

with open("combined.html", "w", encoding="utf-8") as out:
    out.write("".join(html_parts))
