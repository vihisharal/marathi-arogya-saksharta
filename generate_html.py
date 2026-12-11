import os
import re
import markdown
import add_emojis

add_emojis.process_markdown_files()

ordered_files = [
    "README.md",
    "README2.md",
    "quick-symptom-index.md",
    "appendix-vaidyakiy-shabdakosh.md",
    "adhikrut-vaidyakiy-ayurvedic-sandarbha-sites.md"
]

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
  body { 
    font-family: 'Noto Sans Devanagari', 'Noto Color Emoji', sans-serif; 
    line-height: 1.65; 
    font-size: 11pt; 
    color: #222; 
  }
  h1 { 
    color: #0b5394; 
    page-break-after: avoid; 
    margin-top: 12px; 
    margin-bottom: 8px;
    bookmark-level: 1;
  }
  h2, h3, h4 { 
    color: #0b5394; 
    page-break-after: avoid; 
    margin-top: 16px; 
    margin-bottom: 8px;
    bookmark-level: none;
  }
  ul, ol { margin-top: 6px; margin-bottom: 12px; padding-left: 22px; }
  li { margin-bottom: 8px; line-height: 1.6; }
  p { margin-top: 6px; margin-bottom: 10px; }
  table { border-collapse: collapse; width: 100%; margin: 15px 0; font-size: 10pt; page-break-inside: auto; }
  tr { page-break-inside: avoid; page-break-after: auto; }
  th, td { border: 1px solid #888; padding: 6px; text-align: left; }
  th { background-color: #f0f4f8; }
  .page-break { page-break-after: always; }
  a { color: #1155cc; text-decoration: underline; font-weight: bold; }
  .nav-bar {
    background-color: #eef4fa;
    border: 1px solid #b6d0e8;
    border-radius: 5px;
    padding: 8px 12px;
    margin: 0 0 12px 0;
    font-size: 10pt;
    text-align: center;
    page-break-inside: avoid;
  }
  .nav-bar a {
    text-decoration: none;
    color: #0b5394;
    margin: 0 12px;
  }
  .nav-disabled { color: #888888; margin: 0 12px; }
</style>
</head>
<body>
"""]

def convert_md_link_to_anchor(match):
    raw_path = match.group(1)
    filename_only = raw_path.split('/')[-1]
    anchor = filename_only.replace('.md', '').strip().lower()
    return f'(#{anchor})'

def fix_markdown_formatting(md_text):
    lines = md_text.split('\n')
    fixed_lines = []
    for i, line in enumerate(lines):
        stripped = line.strip()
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
    anchor_id = filename.replace('.md', '').strip().lower()
    
    prev_link = f'<a href="#{existing_files[idx - 1].replace(".md", "").strip().lower()}">[ ⬅️ मागील पाठ ]</a>' if idx > 0 else '<span class="nav-disabled">[ ⬅️ मागील पाठ ]</span>'
    next_link = f'<a href="#{existing_files[idx + 1].replace(".md", "").strip().lower()}">[ पुढील पाठ ➡️ ]</a>' if idx < total_files - 1 else '<span class="nav-disabled">[ पुढील पाठ ➡️ ]</span>'
    
    num_match = re.match(r'^(\d+)-', filename)
    if num_match and int(num_match.group(1)) >= 101:
        index_link = '<a href="#readme2">[ 📑 अनुक्रमणिका (भाग-२) ]</a>'
    else:
        index_link = '<a href="#readme">[ 📑 अनुक्रमणिका ]</a>'
        
    top_nav_html = f'<div class="nav-bar">{prev_link} &nbsp;|&nbsp; {index_link} &nbsp;|&nbsp; {next_link}</div>\n'
    
    with open(filename, 'r', encoding='utf-8') as file:
        text = file.read()
        
        # १. **[मजकूर](link)** ला [मजकूर](link) करणे (CSS मध्ये a ला font-weight: bold दिले आहे)
        text = re.sub(r'\*\*\[([^\]]+)\]\(([^)]+)\)\*\*', r'[\1](\2)', text)
        
        # २. लिंक्सचे रूपांतर #anchor मध्ये करणे
        text = re.sub(
            r'\((?:\./)?(?:https?://github\.com/[^)]+/)?([^)\s#]+\.md)(?:#[^)]+)?\)',
            convert_md_link_to_anchor,
            text
        )
        
        text = fix_markdown_formatting(text)
        html_body = markdown.markdown(text, extensions=['tables', 'nl2br', 'sane_lists'])
        
        # ३. थेट पहिल्या <h1> टॅगला id जोडणे (पीडीएफ रीडरसाठी सर्वात वेगवान पद्धत)
        if '<h1' in html_body:
            html_body = re.sub(r'<h1([^>]*)>', rf'<h1 id="{anchor_id}"\1>', html_body, count=1)
        else:
            html_body = f'<p id="{anchor_id}" style="margin:0; font-size:1pt;">&nbsp;</p>\n' + html_body
            
        html_parts.append(top_nav_html)
        html_parts.append(html_body)
        html_parts.append('<div class="page-break"></div>\n')

html_parts.append("</body></html>")

with open("combined.html", "w", encoding="utf-8") as out:
    out.write("".join(html_parts))

print(f"✅ अचूक H1 अँकर आणि बुकमार्क्ससह {total_files} फाईल्सचे HTML तयार झाले.")
