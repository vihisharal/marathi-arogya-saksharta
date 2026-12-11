import os
import re

def extract_lesson_info(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # पहिल्या # शीर्षकातून पाठाचे नाव काढणे
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
        # शीर्षकातील इमोजी स्वच्छ करणे जेणेकरून इंडेक्स एकसारखा दिसेल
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
    
    md_lines = [
        "# 🔍 त्वरित लक्षण व व्याधी शोधसूची (Quick Symptom & Disease Index)\n",
        "**तुमच्या त्रासानुसार किंवा आजारानुसार थेट योग्य धडा आणि घरगुती उपचार शोधा (अद्ययावत ऑटो-इंडेक्स)**\n",
        "---\n",
        "## 📘 भाग १: प्राथमिक तपासणी व लक्षणे ओळखणे (धडे १ ते १००)\n",
        "| क्र. | लक्षण / विषय / धडा | थेट लिंक |",
        "| :--- | :--- | :--- |"
    ]
    
    for num, fname, title in part1:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_lines.append(f"| **Arogya-{num:02d}** | {clean_title} | [धडा वाचा](./{fname}) |")
        
    md_lines.extend([
        "\n---\n",
        "## 📗 भाग २: सखोल चिकित्सा व घरगुती उपचार (धडे १०१ ते २३०+)\n",
        "| क्र. | व्याधी / उपचार विषय / धडा | थेट लिंक |",
        "| :--- | :--- | :--- |"
    ])
    
    for num, fname, title in part2:
        clean_title = re.sub(r'^Arogya-\d+:\s*', '', title)
        md_lines.append(f"| **Arogya-{num}** | {clean_title} | [चिकित्सा वाचा](./{fname}) |")
        
    md_lines.extend([
        "\n---\n",
        "*ही सूची तुमच्या रेपॉजिटरीमधील सर्व धड्यांवरून (०१ ते २३०+) स्वयंचलितपणे (Auto-Generated) तयार केली आहे.*"
    ])
    
    with open("quick-symptom-index.md", "w", encoding="utf-8") as out:
        out.write("\n".join(md_lines) + "\n")
        
    print(f"✅ quick-symptom-index.md यशस्वीरित्या अद्ययावत केले! (एकूण धडे: {len(lessons)})")

if __name__ == "__main__":
    generate_quick_symptom_index()
