import os
import re

def extract_terms_from_lesson(filename, num):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # पहिल्या # शीर्षकातून मुख्य संदर्भ नाव काढणे
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    lesson_title = title_match.group(1).strip() if title_match else filename.replace('.md', '')
    lesson_title = re.sub(r'[^\w\s\-\(\):,\./ऀ-ॿ]', '', lesson_title).strip()
    
    # मजकुरातील "मराठी शब्द (English Term)" या स्वरूपातील पारिभाषिक शब्द शोधणे
    # उदा. आम्लपित्त (Acidity), पांडुरोग (Anemia), गृध्रसी (Sciatica)
    raw_matches = re.findall(r'([ऀ-ॿ\s\-\/]{2,40})\s*\(([A-Za-z][A-Za-z0-9\s\-\/\&'\.]{2,45})\)', content)
    
    terms = []
    seen = set()
    ignore_eng = {"level", "part", "read", "note", "mild", "moderate", "severe", "red flags", "disclaimer", "open-source"}
    
    for marathi_raw, eng_raw in raw_matches:
        m_term = re.sub(r'\s+', ' ', marathi_raw).strip(" -–—:•*")
        e_term = re.sub(r'\s+', ' ', eng_raw).strip(" -–—:•*")
        
        # वाक्यरचनेतील अनावश्यक शब्द वगळणे
        if len(m_term) < 2 or len(m_term.split()) > 4:
            continue
        if e_term.lower() in ignore_eng:
            continue
        if any(w in m_term for w in ["आणि", "किंवा", "मध्ये", "साठी", "पासून", "वरील", "धडे", "टप्पा"]):
            continue
            
        key = (m_term, e_term.lower())
        if key not in seen:
            seen.add(key)
            terms.append((m_term, e_term, num, filename))
            
    return terms

def generate_appendix_glossary():
    lessons = []
    for f in os.listdir('.'):
        match = re.match(r'^(\d+)-.*\.md$', f)
        if match:
            num = int(match.group(1))
            lessons.append((num, f))
            
    lessons.sort(key=lambda x: x[0])
    
    part1_terms = []
    part2_terms = []
    
    for num, fname in lessons:
        extracted = extract_terms_from_lesson(fname, num)
        if num <= 100:
            part1_terms.extend(extracted)
        else:
            part2_terms.extend(extracted)
            
    # डुप्लिकेट शब्द काढून मराठी वर्णक्रमानुसार (अ-ज्ञ) लावणे
    def deduplicate_and_sort(term_list):
        unique = {}
        for m_term, e_term, num, fname in term_list:
            key = m_term.strip()
            if key not in unique:
                unique[key] = (m_term, e_term, num, fname)
        return sorted(unique.values(), key=lambda x: x[0])

    p1_sorted = deduplicate_and_sort(part1_terms)
    p2_sorted = deduplicate_and_sort(part2_terms)
    all_sorted = deduplicate_and_sort(part1_terms + part2_terms)

    def build_markdown(title_text, subtitle_text, rows, footer_note):
        lines = [
            f"# {title_text}\n",
            f"**{subtitle_text}**\n",
            "---\n",
            "| मराठी वैद्यकीय / आयुर्वेदिक संज्ञा | इंग्रजी नाव (English Term) | संदर्भ धडा |",
            "| :--- | :--- | :--- |"
        ]
        for m_term, e_term, num, fname in rows:
            prefix = f"Arogya-{num:02d}" if num < 100 else f"Arogya-{num}"
            lines.append(f"| **{m_term}** | {e_term} | [{prefix}](./{fname}) |")
        lines.extend([
            "\n---\n",
            f"*{footer_note}*"
        ])
        return "\n".join(lines) + "\n"

    # १. मूळ appendix-vaidyakiy-shabdakosh.md (GitHub आणि Full PDF साठी)
    with open("appendix-vaidyakiy-shabdakosh.md", "w", encoding="utf-8") as out:
        out.write(build_markdown(
            "📖 परिशिष्ट: संपूर्ण वैद्यकीय व आयुर्वेदिक शब्दकोश (Glossary & Appendix)",
            "ग्रंथातील सर्व पारिभाषिक मराठी, आयुर्वेदिक व आधुनिक वैद्यकीय संज्ञांचा अद्ययावत संदर्भ कोश (धडे १ ते २३०+)",
            all_sorted,
            f"हा शब्दकोश सर्व धड्यांमधून (एकूण {len(all_sorted)} संज्ञा) स्वयंचलितपणे अद्ययावत केला गेला आहे."
        ))

    # २. भाग-१ शब्दकोश (Part 1 PDF साठी)
    with open("appendix-vaidyakiy-shabdakosh-part1.md", "w", encoding="utf-8") as out:
        out.write(build_markdown(
            "📖 परिशिष्ट: वैद्यकीय व आयुर्वेदिक शब्दकोश – भाग १ (Glossary - Part 1)",
            "प्राथमिक आरोग्य साक्षरता (धडे १ ते १००) मधील पारिभाषिक संज्ञांचा संदर्भ कोश",
            p1_sorted,
            f"भाग-१ मधील धड्यांवरून (एकूण {len(p1_sorted)} संज्ञा) स्वयंचलितपणे तयार केलेला शब्दकोश."
        ))

    # ३. भाग-२ शब्दकोश (Part 2 PDF साठी)
    with open("appendix-vaidyakiy-shabdakosh-part2.md", "w", encoding="utf-8") as out:
        out.write(build_markdown(
            "📖 परिशिष्ट: वैद्यकीय व आयुर्वेदिक शब्दकोश – भाग २ (Glossary - Part 2)",
            "सखोल चिकित्सा व उपचारशास्त्र (धडे १०१ ते २३०+) मधील पारिभाषिक संज्ञांचा संदर्भ कोश",
            p2_sorted,
            f"भाग-२ मधील धड्यांवरून (एकूण {len(p2_sorted)} संज्ञा) स्वयंचलितपणे तयार केलेला शब्दकोश."
        ))

    print(f"✅ तिन्ही शब्दकोश अद्ययावत झाले! (एकूण संज्ञा: {len(all_sorted)} | भाग-१: {len(p1_sorted)} | भाग-२: {len(p2_sorted)})")

if __name__ == "__main__":
    generate_appendix_glossary()
