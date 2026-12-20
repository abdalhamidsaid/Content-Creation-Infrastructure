"""بناء هيكل السكريبت (وممكن كتابته كامل بموديل محلي).

بيطلعلك ملف سكريبت فيه الخطاف والمقدمة والأقسام والخاتمة، وكل قسم مكتوب جنبه
عدد الكلمات المطلوب عشان الفيديو يطلع بالطول اللي انت عايزه.

أمثلة:
    python Scripts/script_builder.py --title "The Tay Bridge Disaster" --minutes 20 --out 02-script/script.md
    python Scripts/script_builder.py --title "..." --minutes 20 --llm qwen2.5:7b --out 02-script/script.md
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

WORDS_PER_MINUTE = 130
OLLAMA_URL = "http://localhost:11434/api/generate"


def build_skeleton(title: str, minutes: int, sections: int, language: str) -> str:
    total_words = int(minutes * WORDS_PER_MINUTE)
    hook_words = max(40, int(total_words * 0.03))
    intro_words = max(60, int(total_words * 0.05))
    outro_words = max(80, int(total_words * 0.07))
    body_words = total_words - hook_words - intro_words - outro_words
    per_section = body_words // max(1, sections)

    if language == "ar":
        head = f"# {title}\n\n"
        parts = [
            f"## الخطاف (أول ١٥ ثانية — {hook_words} كلمة)\n\n"
            "ابدأ بالحدث نفسه أو بسؤال مفاجئ. ممنوع مقدمة ترحيب.\n",
            f"## المقدمة ({intro_words} كلمة)\n\n"
            "سياق سريع: المكان والزمان وأهمية الموضوع. من غير حشو.\n",
        ]
        for i in range(1, sections + 1):
            parts.append(
                f"## القسم {i} ({per_section} كلمة)\n\n"
                "فكرة واحدة واضحة، بمثال أو رقم أو مشهد. المصدر في آخر السطر بين قوسين.\n"
            )
        parts.append(
            f"## الخاتمة ({outro_words} كلمة)\n\n"
            "خلاصة الدرس، وسؤال للمشاهد، ودعوة للاشتراك في آخر جملتين.\n"
        )
        parts.append("\n---\n\n## المصادر\n\n- \n")
        return head + "\n".join(parts)

    head = f"# {title}\n\n"
    parts = [
        f"## Hook (first 15 seconds — {hook_words} words)\n\n"
        "Open on the event itself or a blunt question. No welcome, no channel intro.\n",
        f"## Setup ({intro_words} words)\n\n"
        "Place and time, why it matters. Keep it moving.\n",
    ]
    for i in range(1, sections + 1):
        parts.append(
            f"## Section {i} ({per_section} words)\n\n"
            "One clear idea with a concrete detail. Source in brackets at the end.\n"
        )
    parts.append(
        f"## Ending ({outro_words} words)\n\n"
        "The lesson, a question to the viewer, and a subscribe line in the last two sentences.\n"
    )
    parts.append("\n---\n\n## Sources\n\n- \n")
    return head + "\n".join(parts)


def write_with_llm(model: str, title: str, minutes: int, language: str) -> str:
    target = minutes * WORDS_PER_MINUTE
    if language == "ar":
        prompt = (
            f"اكتب سكريبت فيديو يوتيوب عن: {title}. الطول المطلوب {target} كلمة تقريباً. "
            "ابدأ بخطاف قوي في أول ١٥ ثانية، من غير أي مقدمة ترحيب. "
            "لغة بسيطة ومباشرة، جمل قصيرة، معلومات محددة بأرقام وتواريخ، "
            "وكل معلومة جنبها مصدرها بين قوسين. اختم بسؤال للمشاهد ودعوة للاشتراك."
        )
    else:
        prompt = (
            f"Write a YouTube narration script about: {title}. Target length about {target} words. "
            "Open with a hard hook in the first 15 seconds, no channel intro. "
            "Plain spoken English, short sentences, concrete facts with dates and numbers, "
            "a source in brackets after each claim. End with a question and a subscribe line."
        )
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    request = urllib.request.Request(OLLAMA_URL, data=payload,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=900) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(
            f"مش قادر أوصل لـ Ollama ({exc}).\n"
            "اتأكد إنه شغال: ollama serve\n"
            "وإن الموديل موجود: ollama pull " + model
        )
    return data.get("response", "").strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="بناء سكريبت فيديو.")
    parser.add_argument("--title", required=True, help="عنوان الفيديو")
    parser.add_argument("--minutes", type=int, default=20, help="طول الفيديو بالدقايق")
    parser.add_argument("--sections", type=int, default=6, help="عدد الأقسام")
    parser.add_argument("--language", default="en", choices=["en", "ar"])
    parser.add_argument("--llm", default=None, help="اسم موديل Ollama لكتابة السكريبت كامل")
    parser.add_argument("--out", required=True, help="ملف السكريبت الناتج")
    args = parser.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.llm:
        print(f"بكتب بموديل {args.llm} — استنى شوية، الطول المطلوب {args.minutes * WORDS_PER_MINUTE} كلمة...")
        text = write_with_llm(args.llm, args.title, args.minutes, args.language)
    else:
        text = build_skeleton(args.title, args.minutes, args.sections, args.language)

    out.write_text(text, encoding="utf-8")
    print(f"تم: {out}  ({len(text.split())} كلمة)")
    print("الخطوة الجاية: اقرا السكريبت، صحّح المعلومات، وحدّد مصادر كل رقم.")


if __name__ == "__main__":
    main()
