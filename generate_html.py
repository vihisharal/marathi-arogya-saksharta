import os
import re
import markdown
import add_emojis
import update_symptom_index
import update_appendix_glossary

# ०. सर्व .md फाईल्स अद्ययावत करणे
add_emojis.process_markdown_files()
update_symptom_index.generate_quick_symptom_index()
update_appendix_glossary.generate_appendix_glossary()

def remove_emojis_for_pdf(text):
    emoji_pattern = re.compile(
        "["
        "\U0001F300-\U0001F9FF"
        "\U0001FA00-\U0001FAFF"
        "\U00002600-\U000027BF"
        "\U0000FE00-\U0000FE0F"
        "\U0000200D"
        "]+",
        flags=re.UNICODE
    )
    cleaned = emoji_pattern.sub("", text)
    cleaned = re.sub(r'[ \t]{2,}', ' ', cleaned)
    return cleaned

lesson_files = []
for f in os.listdir('.'):
    match = re.match(r'^(\d+)-.*\.md$', f)
    if match:
        lesson_files.append((int(match.group(1)), f))

lesson_files.sort(key=lambda x: x[0])

part1_lessons = [f[1] for f in lesson_files if f[0] <= 100]
part2_lessons = [f[1] for f in lesson_files if f[0] >= 101]

full_list = [
    "README.md",
    "README2.md",
    "quick-symptom-index.md",
    "appendix-vaidyakiy-shabdakosh.md",
    "adhikrut-vaidyakiy-ayurvedic-sandarbha-sites.md"
] + part1_lessons + part2_lessons

part1_list = [
    "README.md",
    "quick-symptom-index-part1.md",
    "appendix-vaidyakiy-shabdakosh-part1.md"
] + part1_lessons

part2_list = [
    "README2.md",
    "quick-symptom-index-part2.md",
    "appendix-vaidyakiy-shabdakosh-part2.md",
    "adhikrut-vaidyakiy-ayurvedic-sandarbha-sites.md"
] + part2_lessons

HTML_HEADER = """<!DOCTYPE html>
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
  table { 
    border-collapse: collapse; 
    table-layout: fixed;
    width: 100%; 
    margin: 15px 0; 
    font-size: 9.5pt; 
    word-wrap: break-word;
  }
  tr { page-break-inside: avoid; }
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

def build_html_file(file_list, output_html, default_index_anchor):
    existing_files = [f for f in file_list if os.path.exists(f)]
    existing_set = {f.lower() for f in existing_files}
    total_files = len(existing_files)
    html_parts = [HTML_HEADER]

    for idx, filename in enumerate(existing_files):
        anchor_id = filename.replace('.md', '').strip().lower()
        
        prev_link = f'<a href="#{existing_files[idx - 1].replace(".md", "").strip().lower()}">[ मागील पाठ ]</a>' if idx > 0 else '<span class="nav-disabled">[ मागील पाठ ]</span>'
        next_link = f'<a href="#{existing_files[idx + 1].replace(".md", "").strip().lower()}">[ पुढील पाठ ]</a>' if idx < total_files - 1 else '<span class="nav-disabled">[ पुढील पाठ ]</span>'
        
        num_match = re.match(r'^(\d+)-', filename)
        if default_index_anchor == "auto":
            if num_match and int(num_match.group(1)) >= 101:
                index_link = '<a href="#readme2">[ अनुक्रमणिका (भाग-२) ]</a>'
            else:
                index_link = '<a href="#readme">[ अनुक्रमणिका ]</a>'
        else:
            index_link = f'<a href="#{default_index_anchor}">[ अनुक्रमणिका ]</a>'
            
        top_nav_html = f'<div class="nav-bar">{prev_link} &nbsp;|&nbsp; {index_link} &nbsp;|&nbsp; {next_link}</div>\n'
        
        with open(filename, 'r', encoding='utf-8') as file:
            text = file.read()
            text = remove_emojis_for_pdf(text)
            text = re.sub(r'\*\*\[([^\]]+)\]\(([^)]+)\)\*\*', r'[\1](\2)', text)
            
            def smart_link(match):
                raw_path = match.group(1)
                fname_only = raw_path.split('/')[-1]
                if fname_only.lower() in existing_set:
                    return f'(#{fname_only.replace(".md", "").strip().lower()})'
                return f'(https://github.com/search?q={fname_only})'

            text = re.sub(
                r'\((?:\./)?(?:https?://github\.com/[^)]+/)?([^)\s#]+\.md)(?:#[^)]+)?\)',
                smart_link,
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
    with open(output_html, "w", encoding="utf-8") as out:
        out.write("".join(html_parts))
    print(f"✅ तयार झाले: {output_html} ({total_files} फाईल्स)")

build_html_file(full_list, "combined_full.html", "auto")
build_html_file(part1_list, "combined_part1.html", "readme")
build_html_file(part2_list, "combined_part2.html", "readme2")
