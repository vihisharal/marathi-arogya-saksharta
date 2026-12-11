import os
import re

def extract_lesson_info(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # १. मुख्य शीर्षक काढणे
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
        title = re.sub(r'[^\w\s\-\(\):,\./\u0900-\u097F]', '', title).strip()
    else:
        title = filename.replace('.md', '')
        
    # २. सुरुवातीच्या परिच्छेदातून मुख्य लक्षणे / ओळख काढणे
    clean_body = re.sub(r'^#.*$', '', content, flags=re.MULTILINE)
    clean_body = re.sub(r'[\*\#\-\>\`\|]', ' ', clean_body)
    paragraphs = [p.strip() for p in clean_body.split('\n\n') if len(p.strip()) > 25]
    summary = paragraphs[0][:110] + "..." if paragraphs else ""
    summary = re.sub(r'\s+', ' ', summary).strip()
    
    return title, summary

def generate_quick_symptom_index():
    lessons = []
    for f in os.listdir('.'):
        match = re.match(r'^(\d+)-.*\.md$', f)
        if match:
            num = int(match.group(1))
            title, summary = extract_lesson_info(f)
            lessons.append((num, f, title, summary))
            
    lessons.sort(key=lambda x: x[0])
    
    part1 = [l for l in lessons if l[0] <= 100]
    part2 = [l for l in lessons if l[0] >= 101]
    
    # १. मुख्य quick-symptom-index.md (GitHub आणि Full PDF साठी)
    md_full = [
        "# 🔍 त्वरित लक्षण व व्याधी शोधसूची (Quick Symptom & Disease Index)\n",
        "**त्रास किंवा लक्षणांवरून थेट योग्य पाठ आणि संक्षिप्त ओळख शोधा (धडे १ ते २३०+)**\n",
        "---\n",
        "## 📘 भाग १: प्राथमिक लक्षण तपासणी (धडे १ ते १००)\n",
        "| लक्षणे / मुख्य विषय | संक्षिप्त माहिती | थेट पाठ |",
        "| :--- | :--- | :--- |"
    ]
    for num, fname, title, summary in part1:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_full.append(f"| **{clean_title}** | {summary} | [Arogya-{num:02d}](./{fname}) |")
        
    md_full.extend([
        "\n---\n",
        "## 📗 भाग २: सखोल चिकित्सा व घरगुती उपचार (धडे १०१ ते २३०+)\n",
        "| आजार / उपचार विषय | संक्षिप्त माहिती | थेट पाठ |",
        "| :--- | :--- | :--- |"
    ])
    for num, fname, title, summary in part2:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_full.append(f"| **{clean_title}** | {summary} | [Arogya-{num}](./{fname}) |")
        
    with open("quick-symptom-index.md", "w", encoding="utf-8") as out:
        out.write("\n".join(md_full) + "\n")

    # २. भाग-१ साठी स्वतंत्र इंडेक्स (Part 1 PDF साठी)
    md_p1 = [
        "# 🔍 त्वरित लक्षण शोधसूची – भाग १ (Quick Symptom Index - Part 1)\n",
        "**लक्षणांवरून थेट योग्य पाठ शोधा (धडे १ ते १००)**\n",
        "---\n",
        "| लक्षणे / मुख्य विषय | संक्षिप्त माहिती | थेट पाठ |",
        "| :--- | :--- | :--- |"
    ]
    for num, fname, title, summary in part1:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_p1.append(f"| **{clean_title}** | {summary} | [Arogya-{num:02d}](./{fname}) |")
    with open("quick-symptom-index-part1.md", "w", encoding="utf-8") as out:
        out.write("\n".join(md_p1) + "\n")

    # ३. भाग-२ साठी स्वतंत्र इंडेक्स (Part 2 PDF साठी)
    md_p2 = [
        "# 🔍 त्वरित व्याधी व उपचार शोधसूची – भाग २ (Quick Symptom Index - Part 2)\n",
        "**आजार किंवा उपचारांवरून थेट योग्य पाठ शोधा (धडे १०१ ते २३०+)**\n",
        "---\n",
        "| आजार / उपचार विषय | संक्षिप्त माहिती | थेट पाठ |",
        "| :--- | :--- | :--- |"
    ]
    for num, fname, title, summary in part2:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_p2.append(f"| **{clean_title}** | {summary} | [Arogya-{num}](./{fname}) |")
    with open("quick-symptom-index-part2.md", "w", encoding="utf-8") as out:
        out.write("\n".join(md_p2) + "\n")

    print("✅ लक्षण-आधारित तक्ता आणि तिन्ही इंडेक्स अद्ययावत झाले!")

if __name__ == "__main__":
    generate_quick_symptom_index()
