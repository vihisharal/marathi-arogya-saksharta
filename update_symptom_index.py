import os
import re

def extract_lesson_info(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
        title = re.sub(r'[^\w\s\-\(\):,\./ऀ-ॿ]', '', title).strip()
    else:
        title = filename.replace('.md', '')
        
    return title

def generate_quick_symptom_index():
    lessons = []
    for f in os.listdir('.'):
        match = re.match(r'^(\d+)-.*\.md$', f)
        if match:
            num = int(match.group(1))
            title = extract_lesson_info(f)
            lessons.append((num, f, title))
            
    lessons.sort(key=lambda x: x[0])
    
    part1 = [l for l in lessons if l[0] <= 100]
    part2 = [l for l in lessons if l[0] >= 101]
    
    # १. मुख्य quick-symptom-index.md (GitHub आणि Full PDF साठी)
    md_full = [
        "# 🔍 त्वरित लक्षण व व्याधी शोधसूची (Quick Symptom & Disease Index)\n",
        "**तुमच्या त्रासानुसार किंवा आजारानुसार थेट योग्य धडा आणि घरगुती उपचार शोधा (अद्ययावत ऑटो-इंडेक्स)**\n",
        "---\n",
        "## 📘 भाग १: प्राथमिक तपासणी व लक्षणे ओळखणे (धडे १ ते १००)\n",
        "| क्र. | लक्षण / विषय / धडा | थेट लिंक |",
        "| :--- | :--- | :--- |"
    ]
    for num, fname, title in part1:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_full.append(f"| **Arogya-{num:02d}** | {clean_title} | [धडा वाचा](./{fname}) |")
        
    md_full.extend([
        "\n---\n",
        "## 📗 भाग २: सखोल चिकित्सा व घरगुती उपचार (धडे १०१ ते २३०+)\n",
        "| क्र. | व्याधी / उपचार विषय / धडा | थेट लिंक |",
        "| :--- | :--- | :--- |"
    ])
    for num, fname, title in part2:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_full.append(f"| **Arogya-{num}** | {clean_title} | [चिकित्सा वाचा](./{fname}) |")
        
    md_full.extend([
        "\n---\n",
        "*ही सूची तुमच्या रेपॉजिटरीमधील सर्व धड्यांवरून (०१ ते २३०+) स्वयंचलितपणे (Auto-Generated) तयार केली आहे.*"
    ])
    
    with open("quick-symptom-index.md", "w", encoding="utf-8") as out:
        out.write("\n".join(md_full) + "\n")

    # २. भाग-१ साठी स्वतंत्र इंडेक्स (Part 1 PDF साठी - ज्यात सर्व लिंक्स 100% चालतील)
    md_p1 = [
        "# 🔍 त्वरित लक्षण शोधसूची – भाग १ (Quick Symptom Index - Part 1)\n",
        "**धडे १ ते १०० मधील सर्व लक्षणे व प्राथमिक आरोग्य तपासणीची थेट सूची**\n",
        "---\n",
        "| क्र. | लक्षण / विषय / धडा | थेट लिंक |",
        "| :--- | :--- | :--- |"
    ]
    for num, fname, title in part1:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_p1.append(f"| **Arogya-{num:02d}** | {clean_title} | [धडा वाचा](./{fname}) |")
    with open("quick-symptom-index-part1.md", "w", encoding="utf-8") as out:
        out.write("\n".join(md_p1) + "\n")

    # ३. भाग-२ साठी स्वतंत्र इंडेक्स (Part 2 PDF साठी - ज्यात सर्व लिंक्स 100% चालतील)
    md_p2 = [
        "# 🔍 त्वरित व्याधी व उपचार शोधसूची – भाग २ (Quick Symptom Index - Part 2)\n",
        "**धडे १०१ ते २३०+ मधील सर्व आजार व सखोल घरगुती उपचारांची थेट सूची**\n",
        "---\n",
        "| क्र. | व्याधी / उपचार विषय / धडा | थेट लिंक |",
        "| :--- | :--- | :--- |"
    ]
    for num, fname, title in part2:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_p2.append(f"| **Arogya-{num}** | {clean_title} | [चिकित्सा वाचा](./{fname}) |")
    with open("quick-symptom-index-part2.md", "w", encoding="utf-8") as out:
        out.write("\n".join(md_p2) + "\n")

    print(f"✅ मुख्य, भाग-१ आणि भाग-२ चे तिन्ही इंडेक्स अद्ययावत झाले! (एकूण धडे: {len(lessons)})")

if __name__ == "__main__":
    generate_quick_symptom_index()
