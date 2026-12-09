import os
import re
import markdown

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

html_parts = ["""<!DOCTYPE html>
<html lang="mr">
<head>
<meta charset="UTF-8">
<style>
  @page { size: A4; margin: 15mm; }
  body { font-family: 'Noto Sans Devanagari', sans-serif; line-height: 1.6; font-size: 11pt; color: #222; }
  h1, h2, h3 { color: #0b5394; page-break-after: avoid; }
  table { border-collapse: collapse; width: 100%; margin: 15px 0; font-size: 10pt; }
  th, td { border: 1px solid #888; padding: 6px; text-align: left; }
  th { background-color: #f0f4f8; }
  .page-break { page-break-after: always; }
  a { color: #1155cc; text-decoration: underline; }
</style>
</head>
<body>
"""]

def replace_md_links(match):
    full_path = match.group(1)
    # संपूर्ण GitHub URL किंवा फोल्डर पाथ असल्यास त्यातून फक्त फाईलचे नाव काढणे
    filename_only = full_path.split('/')[-1]
    anchor = filename_only.replace('.md', '').lower()
    return f'(#{anchor})'

for filename in ordered_files:
    if os.path.exists(filename):
        anchor_id = filename.replace('.md', '').lower()
        
        with open(filename, 'r', encoding='utf-8') as file:
            text = file.read()
            
            # 1. साध्या (.md) आणि पूर्ण GitHub URL असलेल्या दोन्ही लिंक्सचे रूपांतर (#anchor) मध्ये करणे
            text = re.sub(r'\((?:https?://github\.com/[^)]+/)?([^)\s]+\.md)(?:#[^)]+)?\)', replace_md_links, text)
            
            # 2. Markdown चे रूपांतर HTML मध्ये करणे
            html_body = markdown.markdown(text, extensions=['tables'])
            
            # 3. रिकाम्या div ऐवजी धड्याच्या पहिल्या मुख्य शीर्षकाला (h1/h2) थेट ID जोडणे (WeasyPrint साठी अनिवार्य)
            if re.search(r'<(h[1-3])>', html_body):
                html_body = re.sub(r'<(h[1-3])>', rf'<\1 id="{anchor_id}">', html_body, count=1)
            else:
                html_body = f'<p id="{anchor_id}">&nbsp;</p>\n' + html_body
                
            html_parts.append(html_body)
            html_parts.append('<div class="page-break"></div>\n')

html_parts.append("</body></html>")

with open("combined.html", "w", encoding="utf-8") as out:
    out.write("".join(html_parts))
