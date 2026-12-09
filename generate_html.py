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

for filename in ordered_files:
    if os.path.exists(filename):
        anchor_id = filename.replace('.md', '').lower()
        html_parts.append(f'<div id="{anchor_id}"></div>\n')
        
        with open(filename, 'r', encoding='utf-8') as file:
            text = file.read()
            # बाह्य .md लिंक्सचे रूपांतर PDF मधील अंतर्गत क्लिकेबल लिंक्समध्ये करणे
            text = re.sub(r'\(([a-zA-Z0-9_-]+)\.md\)', lambda m: f'(#{m.group(1).lower()})', text)
            html_body = markdown.markdown(text, extensions=['tables'])
            html_parts.append(html_body)
            html_parts.append('<div class="page-break"></div>\n')

html_parts.append("</body></html>")

with open("combined.html", "w", encoding="utf-8") as out:
    out.write("".join(html_parts))
