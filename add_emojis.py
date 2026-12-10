import os
import re
import shutil
from datetime import datetime

# ज्या फोल्डरमध्ये ही स्क्रिप्ट ठेवली आहे, तिथल्याच फाईल्स आपोआप घेण्यासाठी:
SOURCE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_BACKUP_DIR = os.path.join(SOURCE_DIR, "backup_original")
HISTORY_BACKUP_DIR = os.path.join(SOURCE_DIR, "backup_history")

# वगळायच्या फाईल्स (अनुक्रमणिका व नियम फाईल्स)
IGNORE_FILES = {"readme.md", "readme2.md", "progress.md", "ai_rules_part2.md", "bhag-2-8-kalmi-upchar-sacha.md"}

REPLACEMENTS = [
    # १. मुख्य ८ विभाग
    (r"^(#{1,3}\s*[१1]\.\s*व्याधीची ओळख)", r"## 🩺 १. व्याधीची ओळख"),
    (r"^(#{1,3}\s*[२2]\.\s*स्व-परीक्षण)", r"## 🔍 २. स्व-परीक्षण"),
    (r"^(#{1,3}\s*[३3]\.\s*सखोल घरगुती)", r"## 🌿 ३. सखोल घरगुती"),
    (r"^(#{1,3}\s*[४4]\.\s*मात्रा,\s*वेळ)", r"## ⏰ ४. मात्रा, वेळ"),
    (r"^(#{1,3}\s*[५5]\.\s*स्थानिक उपचार)", r"## 💆‍♂️ ५. स्थानिक उपचार"),
    (r"^(#{1,3}\s*[६6]\.\s*टप्प्याटप्प्याने सुधारणा)", r"## 📅 ६. टप्प्याटप्प्याने सुधारणा"),
    (r"^(#{1,3}\s*[७7]\.\s*धोक्याची चिन्हे)", r"## ⚠️ ७. धोक्याची चिन्हे"),
    (r"^(#{1,3}\s*[८8]\.\s*महत्त्वाची वैद्यकीय सूचना)", r"## 🛡️ ८. महत्त्वाची वैद्यकीय सूचना"),

    # २. उपविभाग
    (r"^(#{2,3}\s*गैरसमज विरुद्ध वास्तव)", r"### 💡 गैरसमज विरुद्ध वास्तव"),
    (r"^(#{2,3}\s*वारंवार विचारले जाणारे प्रश्न)", r"### ❓ वारंवार विचारले जाणारे प्रश्न"),
    (r"^(#{2,3}\s*संदर्भ)", r"### 📚 संदर्भ"),

    # ३. तक्त्यातील तीव्रता
    (r"(?<!🟢\s)सौम्य अवस्था \(Mild\)", "🟢 सौम्य अवस्था (Mild)"),
    (r"(?<!🟡\s)मध्यम अवस्था \(Moderate\)", "🟡 मध्यम अवस्था (Moderate)"),
    (r"(?<!🔴\s)(तीव्र / गंभीर अवस्था \(Severe\)|तीव्र अवस्था \(Severe\))", r"🔴 \1"),

    # ४. बुलेट पॉइंट्स
    (r"^(\s*[\*\-]\s*\*\*साहित्य व अचूक मोजमाप:?\*\*)", r"* 🥣 **साहित्य व अचूक मोजमाप:**"),
    (r"^(\s*[\*\-]\s*\*\*अनुपान.*?:?\*\*)", r"* 💧 **अनुपान व वापरण्याची पद्धत:**"),
    (r"^(\s*[\*\-]\s*\*\*(?:हा उपाय )?कोणी वापरू नये:?\*\*)", r"* 🚫 **कोणी वापरू नये:**"),
    (r"(?<!🚨\s)(तात्काळ आपत्कालीन सेवा \(१०८)", r"🚨 \1"),
    (r"^(\s*[\*\-]\s*\*\*गैरसमज:?\*\*)", r"* ❌ **गैरसमज:**"),
    (r"^(\s*[\*\-]\s*\*\*वास्तव:?\*\*)", r"* ✅ **वास्तव:**"),
]

def process_markdown_files():
    print(f"📂 शोध घेत असलेला फोल्डर: {SOURCE_DIR}")
    os.makedirs(ORIGINAL_BACKUP_DIR, exist_ok=True)
    updated_count = 0
    scanned_count = 0
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    current_history_dir = os.path.join(HISTORY_BACKUP_DIR, timestamp)

    for filename in os.listdir(SOURCE_DIR):
        if filename.lower().endswith(".md") and filename.lower() not in IGNORE_FILES:
            scanned_count += 1
            filepath = os.path.join(SOURCE_DIR, filename)

            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            new_content = content
            for pattern, replacement in REPLACEMENTS:
                new_content = re.sub(pattern, replacement, new_content, flags=re.MULTILINE)

            if new_content != content:
                orig_backup_path = os.path.join(ORIGINAL_BACKUP_DIR, filename)
                if not os.path.exists(orig_backup_path):
                    shutil.copy2(filepath, orig_backup_path)

                os.makedirs(current_history_dir, exist_ok=True)
                shutil.copy2(filepath, os.path.join(current_history_dir, filename))

                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_content)
                updated_count += 1
                print(f"✅ अद्ययावत केले: {filename}")

    print(f"\n📊 एकूण सापडलेल्या .md फाईल्स: {scanned_count}")
    print(f"🎉 प्रत्यक्ष बदल झालेल्या फाईल्स: {updated_count}")

if __name__ == "__main__":
    process_markdown_files()
