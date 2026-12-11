import os
import re
import markdown
import add_emojis
import update_symptom_index
import update_appendix_glossary

# ०. सर्व .md फाईल्समध्ये इमोजी, लक्षण शोधसूची आणि शब्दकोश स्वयंचलितपणे अद्ययावत करणे
add_emojis.process_markdown_files()
update_symptom_index.generate_quick_symptom_index()
update_appendix_glossary.generate_appendix_glossary()

def remove_emojis_for_pdf(text):
    emoji_pattern = re.compile(
        "["
        "\U0001F1E0-\U0001F1FF"
        "\U0001F300-\U0001F5FF"
        "\U0001F600-\U0001F64F"
        "\U0001F680-\U0001F6FF"
        "\U0001F700-\U0001F77F"
        "\U0001F780-\U0001F7FF"
        "\U0001F800-\U0001F8FF"
        "\U0001F900-\U0001F9FF"
        "\U0001FA00-\U0001FA6F"
        "\U0001FA70-\U0001FAFF"
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "\u200d"
        "\ufe0f"
        "]+",
        flags=re.UNICODE
    )
    cleaned = emoji_pattern.sub("", text)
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

CSS_HEADER = """<!DOCTYPE html>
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
"""

def build_html(file_list, output_html_name, default_index="readme"):
    existing_files = [f for f in file_list if os.path.exists(f)]
    total_files = len(existing_files)
    html_parts = [CSS_HEADER]

    for idx, filename in enumerate(existing_files):
        anchor_id = filename.replace('.md', '').strip().lower()
        
        prev_link = f'<a href="#{existing_files[idx - 1].replace(".md", "").strip().lower()}">[ ← मागील पाठ ]</a>' if idx > 0 else '<span class="nav-disabled">[ ← मागील पाठ ]</span>'
        next_link = f'<a href="#{existing_files[idx + 1].replace(".md", "").strip().lower()}">[ पुढील पाठ → ]</a>' if idx < total_files - 1 else '<span class="nav-disabled">[ पुढील पाठ → ]</span>'
        
        num_match = re.match(r'^(\d+)-', filename)
        if default_index == "auto":
            if num_match and int(num_match.group(1)) >= 101:
                index_link = '<a href="#readme2">[ अनुक्रमणिका (भाग-२) ]</a>'
            else:
                index_link = '<a href="#readme">[ अनुक्रमणिका ]</a>'
        elif default_index == "readme2":
            index_link = '<a href="#readme2">[ अनुक्रमणिका (भाग-२) ]</a>'
        else:
            index_link = '<a href="#readme">[ अनुक्रमणिका (भाग-१) ]</a>'
            
        top_nav_html = f'<div class="nav-bar">{prev_link} &nbsp;|&nbsp; {index_link} &nbsp;|&nbsp; {next_link}</div>\n'
        
        with open(filename, 'r', encoding='utf-8') as file:
            text = file.read()
            text = remove_emojis_for_pdf(text)
            text = re.sub(r'\*\*\[([^\]]+)\]\(([^)]+)\)\*\*', r'[\1](\2)', text)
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

    with open(output_html_name, "w", encoding="utf-8") as out:
        out.write("".join(html_parts))
    print(f"✅ {output_html_name} तयार झाले ({total_files} फाईल्स).")

part1_lessons = []
part2_lessons = []

for f in os.listdir('.'):
    match = re.match(r'^(\d+)-.*\.md$', f)
    if match:
        num = int(match.group(1))
        if num <= 100:
            part1_lessons.append((num, f))
        else:
            part2_lessons.append((num, f))

part1_lessons.sort(key=lambda x: x[0])
part2_lessons.sort(key=lambda x: x[0])

part1_sorted = [f[1] for f in part1_lessons]
part2_sorted = [f[1] for f in part2_lessons]

ref_sites = ["adhikrut-vaidyakiy-ayurvedic-sandarbha-sites.md"]

# १. पूर्ण पुस्तक (संपूर्ण इंडेक्स आणि संपूर्ण शब्दकोशासह)
full_files = ["README.md", "README2.md", "quick-symptom-index.md", "appendix-vaidyakiy-shabdakosh.md"] + ref_sites + part1_sorted + part2_sorted
build_html(full_files, "combined_full.html", default_index="auto")

# २. भाग १ (केवळ भाग-१ चा इंडेक्स आणि भाग-१ चा शब्दकोश)
part1_files = ["README.md", "quick-symptom-index-part1.md", "appendix-vaidyakiy-shabdakosh-part1.md"] + ref_sites + part1_sorted
build_html(part1_files, "combined_part1.html", default_index="readme")

# ३. भाग २ (केवळ भाग-२ चा इंडेक्स आणि भाग-२ चा शब्दकोश)
part2_files = ["README2.md", "quick-symptom-index-part2.md", "appendix-vaidyakiy-shabdakosh-part2.md"] + ref_sites + part2_sorted
build_html(part2_files, "combined_part2.html", default_index="readme2")
