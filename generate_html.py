import os
import re
import markdown
import add_emojis

# ०. सर्व .md फाईल्समध्ये इमोजी अद्ययावत करणे (GitHub वर दिसण्यासाठी तसेच राहतील)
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
    font-family: 'Noto Sans Devanagari', sans-serif; 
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

def remove_emojis_for_pdf(text):
    # केवळ PDF बनवताना सर्व इमोजी आणि सिम्बॉल्स काढून टाकणे (.md फाईलमध्ये काहीही बदल होणार नाही)
    emoji_pattern = re.compile(
        "["
        "\U0001F1E0-\U0001F1FF"  # flags
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F700-\U0001F77F"  # alchemical symbols
        "\U0001F780-\U0001F7FF"  # Geometric Shapes Extended
        "\U0001F800-\U0001F8FF"  # Supplemental Arrows-C
        "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
        "\U0001FA00-\U0001FA6F"  # Chess Symbols
        "\U0001FA70-\U0001FAFF"  # Symbols and Pictographs Extended-A
        "\U00002702-\U000027B0"  # Dingbats
        "\U000024C2-\U0001F251"
        "\u200d"                  # Zero Width Joiner
        "\ufe0f"                  # Variation Selector-16
        "]+",
        flags=re.UNICODE
    )
    cleaned = emoji_pattern.sub("", text)
    # इमोजी निघाल्यामुळे तयार झालेली दुहेरी रिकामी जागा (double space) स्वच्छ करणे
    cleaned = re.sub(r' {2,}', ' ', cleaned)
    return cleaned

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
    
    # नेव्हिगेशन बारमध्ये साधे स्वच्छ बाण वापरले आहेत (इमोजी काढले आहेत)
    prev_link = f'<a href="#{existing_files[idx - 1].replace(".md", "").strip().lower()}">[ ← मागील पाठ ]</a>' if idx > 0 else '<span class="nav-disabled">[ ← मागील पाठ ]</span>'
    next_link = f'<a href="#{existing_files[idx + 1].replace(".md", "").strip().lower()}">[ पुढील पाठ → ]</a>' if idx < total_files - 1 else '<span class="nav-disabled">[ पुढील पाठ → ]</span>'
    
    num_match = re.match(r'^(\d+)-', filename)
    if num_match and int(num_match.group(1)) >= 101:
        index_link = '<a href="#readme2">[ अनुक्रमणिका (भाग-२) ]</a>'
    else:
        index_link = '<a href="#readme">[ अनुक्रमणिका ]</a>'
        
    top_nav_html = f'<div class="nav-bar">{prev_link} &nbsp;|&nbsp; {index_link} &nbsp;|&nbsp; {next_link}</div>\n'
    
    with open(filename, 'r', encoding='utf-8') as file:
        text = file.read()
        
        # १. केवळ PDF साठी इमोजी काढणे (.md फाईल सुरक्षित राहील)
        text = remove_emojis_for_pdf(text)
        
        # २. **[मजकूर](link)** ला [मजकूर](link) करणे
        text = re.sub(r'\*\*\[([^\]]+)\]\(([^)]+)\)\*\*', r'[\1](\2)', text)
        
        # ३. लिंक्सचे रूपांतर #anchor मध्ये करणे
        text = re.sub(
            r'\((?:\./)?(?:https?://github\.com/[^)]+/)?([^)\s#]+\.md)(?:#[^)]+)?\)',
            convert_md_link_to_anchor,
            text
        )
        
        text = fix_markdown_formatting(text)
        html_body = markdown.markdown(text, extensions=['tables', 'nl2br', 'sane_lists'])
        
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

print(f"✅ इमोजी-मुक्त आणि अतिशय हलके combined.html ({total_files} फाईल्स) तयार झाले.")
