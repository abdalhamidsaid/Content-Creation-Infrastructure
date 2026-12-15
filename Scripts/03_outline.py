#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تحويل ملاحظات البحث لهيكل سكريبت: هوك، مقدمة، أقسام، خاتمة، بتوقيت تقديري.

تشغيل:
    python Scripts/03_outline.py --notes output/research --topic "الأسرة العلوية" --out output/outline.json
"""
import argparse
import glob
import json
import os
import sys
import urllib.error
import urllib.request

OLLAMA = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
MAX_CHARS = 24000  # بنبعت حزمة واحدة كبيرة بدل عشر طلبات، عشان نوفر الوقت

PROMPT = """أنت كاتب سكريبتات وثائقية. عندك الملاحظات دي:

{notes}

اكتب هيكل سكريبت فيديو عن: {topic}
مدة الفيديو المستهدفة: {minutes} دقيقة.

رجّع JSON فقط بالشكل:
{{"title": "...", "hook": "...", "sections": [{{"heading": "...", "points": ["..."],
"seconds": 45}}], "outro": "...", "estimated_seconds": 300}}

كل قسم لازم يكون مبني على معلومة موجودة في الملاحظات. مفيش معلومة من عندك.
"""


def read_notes(folder: str) -> str:
    parts = []
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        with open(path, encoding="utf-8") as f:
            parts.append("### " + os.path.basename(path) + "\n" + f.read())
    return "\n\n".join(parts)[:MAX_CHARS]


def ask(model: str, prompt: str) -> str:
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False,
                          "format": "json"}).encode("utf-8")
    req = urllib.request.Request(OLLAMA + "/api/generate", data=payload,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            return json.loads(r.read().decode("utf-8"))["response"]
    except urllib.error.URLError as e:
        sys.exit("Ollama مش شغال (" + str(e) + "). شغّله: ollama serve")


def main() -> None:
    p = argparse.ArgumentParser(description="بناء هيكل سكريبت من ملاحظات")
    p.add_argument("--notes", required=True, help="مجلد ملاحظات البحث")
    p.add_argument("--topic", required=True)
    p.add_argument("--minutes", type=int, default=5)
    p.add_argument("--model", default="qwen2.5:7b")
    p.add_argument("--out", default="output/outline.json")
    a = p.parse_args()

    notes = read_notes(a.notes)
    if not notes:
        sys.exit("مفيش ملفات .md في " + a.notes)

    raw = ask(a.model, PROMPT.format(notes=notes, topic=a.topic, minutes=a.minutes))
    try:
        outline = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit("الموديل رجّع نص مش JSON. قلل حجم الملاحظات أو جرّب موديل أكبر")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(outline, f, ensure_ascii=False, indent=2)
    print("تم: " + a.out + " (" + str(len(outline.get("sections", []))) + " قسم)")


if __name__ == "__main__":
    main()
