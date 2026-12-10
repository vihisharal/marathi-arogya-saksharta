import os
import re
import shutil
from datetime import datetime

SOURCE_DIR = "."
ORIGINAL_BACKUP_DIR = "./backup_original"
HISTORY_BACKUP_DIR = "./backup_history"

REPLACEMENTS = [
    # १. मुख्य ८ विभाग (Headings)
    (r"^(##\s*१\.\s*व्याधीची ओळख)", r"## 🩺 १. व्याधीची ओळख"),
    (r"^(##\s*२\.\s*स्व-परीक्षण)", r"## 🔍 २. स्व-परीक्षण"),
    (r"^(##\s*३\.\s*सखोल घरगुती)", r"## 🌿 ३. सखोल घरगुती"),
    (r"^(##\s*४\.\s*मात्रा,\s*वेळ)", r"## ⏰ ४. मात्रा, वेळ"),
    (r"^(##\s*५\.\s*स्थानिक उपचार)", r"## 💆‍♂️ ५. स्थानिक उपचार"),
    (r"^(##\s*६\.\s*टप्प्याटप्प्याने सुधारणा)", r"## 📅 ६. टप्प्याटप्प्याने सुधारणा"),
    (r"^(##\s*७\.\s*धोक्याची चिन्हे)", r"## ⚠️ ७. धोक्याची चिन्हे"),
    (r"^(##\s*८\.\s*महत्त्वाची वैद्यकीय सूचना)", r"## 🛡️ ८. महत्त्वाची वैद्यकीय सूचना"),

    # २. महत्त्वाचे उपविभाग (Subheadings)
    (r"^(###\s*गैरसमज विरुद्ध वास्तव)", r"### 💡 गैरसमज विरुद्ध वास्तव"),
    (r"^(###\s*वारंवार विचारले जाणारे प्रश्न)", r"### ❓ वारंवार विचारले जाणारे प्रश्न"),
    (r"^(###\s*संदर्भ)", r"### 📚 संदर्भ"),

    # ३. तक्त्यातील तीव्रता दर्शक (Severity Badges)
    (r"(?<!🟢\s)सौम्य अवस्था \(Mild\)", "🟢 सौम्य अवस्था (Mild)"),
    (r"(?<!🟡\s)मध्यम अवस्था \(Moderate\)", "🟡 मध्यम अवस्था (Moderate)"),
    (r"(?<!🔴\s)(तीव्र / गंभीर अवस्था \(Severe\)|तीव्र अवस्था \(Severe\))", r"🔴 \1"),

    # ४. कृती, अनुपान, प्रतिबंध आणि पथ्य-अपथ्य बुलेट पॉइंट्स
    (r"(\*\s*\*\*साहित्य व अचूक मोजमाप:?\*\*)", r"* 🥣 **साहित्य व अचूक मोजमाप:**"),
    (r"(\*\s*\*\*अनुपान.*?:?\*\*)", r"* 💧 **अनुपान व वापरण्याची पद्धत:**"),
    (r"(\*\s*\*\*(?:हा उपाय )?कोणी वापरू नये:?\*\*)", r"* 🚫 **कोणी वापरू नये:**"),
    (r"(?<!🚨\s)(तात्काळ आपत्कालीन सेवा \(१०८)", r"🚨 \1"),
    (r"(\*\s*\*\*गैरसमज:?\*\*)", r"* ❌ **गैरसमज:**"),
    (r"(\*\s*\*\*वास्तव:?\*\*)", r"* ✅ **वास्तव:**"),
]

def process_markdown_files():
    os.makedirs(ORIGINAL_BACKUP_DIR, exist_ok=True)
    updated_count = 0
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    current_history_dir = os.path.join(HISTORY_BACKUP_DIR, timestamp)

    for filename in os.listdir(SOURCE_DIR):
        if filename.endswith(".md") and filename[0].isdigit():
            filepath = os.path.join(SOURCE_DIR, filename)

            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            new_content = content
            for pattern, replacement in REPLACEMENTS:
                new_content = re.sub(pattern, replacement, new_content, flags=re.MULTILINE)

            # जर फाईलमध्ये खरोखरच नवीन बदल होत असेल तरच बॅकअप आणि सेव्ह करा
            if new_content != content:
                # १. जर मूळ फाईलचा बॅकअप नसेल (नवीन फाईल), तरच 'backup_original' मध्ये जतन करा
                orig_backup_path = os.path.join(ORIGINAL_BACKUP_DIR, filename)
                if not os.path.exists(orig_backup_path):
                    shutil.copy2(filepath, orig_backup_path)

                # २. फक्त बदल होणाऱ्या फाईलचाच तारीख-वेळेनुसार तात्पुरता बॅकअप घ्या
                os.makedirs(current_history_dir, exist_ok=True)
                shutil.copy2(filepath, os.path.join(current_history_dir, filename))

                # ३. अद्ययावत मजकूर सेव्ह करा
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_content)
                updated_count += 1
                print(f"✅ अद्ययावत केले: {filename}")

    if updated_count == 0:
        print("✨ सर्व फाईल्स आधीच अद्ययावत आहेत! कोणताही नवीन बॅकअप तयार केला नाही.")
    else:
        print(f"\n🎉 पूर्ण झाले! एकूण {updated_count} फाईल्समध्ये इमोजी जोडले गेले.")
        print(f"📁 मूळ फाईल्स '{ORIGINAL_BACKUP_DIR}' मध्ये सुरक्षित आहेत आणि आजचे बदल '{current_history_dir}' मध्ये जतन केले आहेत.")

if __name__ == "__main__":
    process_markdown_files()
