import os
import re

def extract_terms(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # १. शीर्षकातून पाठ क्रमांक व नाव काढणे
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = re.sub(r'[^\w\s\-\(\):,\./\u0900-\u097F]', '', title_match.group(1)).strip()
    else:
        title = filename.replace('.md', '')
        
    # २. केवळ बोल्ड संज्ञा किंवा महत्त्वाचे "मराठी संज्ञा (English Term)" शोधणे
    raw_matches = re.findall(r'\*\*([ऀ-ॿ\s\-]{2,35})\s*\(([A-Za-z][A-Za-z0-9\s\-\/\.]{2,40})\)\*\*', content)
    terms = []
    for mr, en in raw_matches:
        mr_clean = re.sub(r'\s+', ' ', mr).strip(" -:/")
        en_clean = re.sub(r'\s+', ' ', en).strip(" -:/")
        if len(mr_clean) >= 2 and len(en_clean) >= 3:
            terms.append((mr_clean, en_clean, filename, title))
    return terms

def generate_appendix_glossary():
    all_terms = {}
    
    for f in os.listdir('.'):
        match = re.match(r'^(\d+)-.*\.md$', f)
        if match:
            num = int(match.group(1))
            for mr, en, fname, title in extract_terms(f):
                key = en.lower()
                if key not in all_terms:
                    all_terms[key] = (mr, en, num, fname, title)
                    
    sorted_terms = sorted(all_terms.values(), key=lambda x: x[0])
    
    part1_terms = [t for t in sorted_terms if t[2] <= 100]
    part2_terms = [t for t in sorted_terms if t[2] >= 101]
    
    def build_md(heading, subtitle, items):
        lines = [
            f"# {heading}\n",
            f"**{subtitle} (एकूण संज्ञा: {len(items)})**\n",
            "---\n",
            "| मराठी वैद्यकीय / आयुर्वेदिक संज्ञा | इंग्रजी नाव (English Term) | संदर्भ पाठ |",
            "| :--- | :--- | :--- |"
        ]
        for mr, en, num, fname, title in items:
            short_title = re.sub(r'^Arogya-\d+:\s*', '', title)
            if len(short_title) > 45:
                short_title = short_title[:42] + "..."
            lines.append(f"| **{mr}** | {en} | [Arogya-{num:02d}: {short_title}](./{fname}) |")
        return "\n".join(lines) + "\n"

    with open("appendix-vaidyakiy-shabdakosh.md", "w", encoding="utf-8") as out:
        out.write(build_md(
            "परिशिष्ट: संपूर्ण वैद्यकीय व आयुर्वेदिक शब्दकोश (Glossary & Appendix)",
            "ग्रंथातील महत्त्वाच्या पारिभाषिक शब्दांचा अकारविल्हे (अ-ज्ञ) संदर्भ कोश",
            sorted_terms
        ))

    with open("appendix-vaidyakiy-shabdakosh-part1.md", "w", encoding="utf-8") as out:
        out.write(build_md(
            "परिशिष्ट: वैद्यकीय व आयुर्वेदिक शब्दकोश – भाग १ (Glossary - Part 1)",
            "भाग-१ (धडे १ ते १००) मधील पारिभाषिक शब्दांचा संदर्भ कोश",
            part1_terms
        ))

    with open("appendix-vaidyakiy-shabdakosh-part2.md", "w", encoding="utf-8") as out:
        out.write(build_md(
            "परिशिष्ट: वैद्यकीय व आयुर्वेदिक शब्दकोश – भाग २ (Glossary - Part 2)",
            "भाग-२ (धडे १०१ ते २३०+) मधील पारिभाषिक शब्दांचा संदर्भ कोश",
            part2_terms
        ))

    print(f"✅ शब्दकोश अद्ययावत झाला! एकूण संज्ञा: {len(sorted_terms)}")

if __name__ == "__main__":
    generate_appendix_glossary()
