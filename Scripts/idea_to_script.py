#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
قالب: من فكرة إلى نص فيديو
=================================
بياخد موضوع، ويطلب من موديل محلي (Ollama) يكتب نص فيديو كامل:
هوك + مقدمة + أقسام + خاتمة + دعوة للمتابعة.

طريقة الاستخدام:
    python idea_to_script.py "سبب انهيار سد مأرب" --minutes 6
    python idea_to_script.py "موضوعك" --minutes 8 --model qwen2.5:7b --out script.txt
    python idea_to_script.py "موضوعك" --notes research.txt --out script.txt

المتطلبات (مجانية):
    1. Ollama شغّال على الجهاز: https://github.com/ollama/ollama
    2. موديل منزّل مرة واحدة:  ollama pull llama3.1

لو Ollama مش شغّال، السكربت مش بيفشل: بيحفظ هيكل نص فاضي بالعناوين
وعدد الكلمات المطلوب لكل جزء، وتكتبه انت بنفسك.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
WORDS_PER_MINUTE = 140  # متوسط سرعة القراءة بالعربي


def build_prompt(topic, minutes, notes):
    words = int(minutes * WORDS_PER_MINUTE)
    prompt = f"""انت كاتب سكربتات فيديو محترف، بتكتب بالعربي الفصحى المبسّطة اللي تتنطق بسهولة.

الموضوع: {topic}
مدة الفيديو: {minutes} دقيقة تقريبًا، يعني حوالي {words} كلمة.

اكتب السكربت بالشكل ده بالظبط:
1) هوك (أول 15 ثانية): جملة تخلّي المشاهد ميكملش غير لما يشوف الفيديو.
2) مقدمة قصيرة (3 أسطر): بتوضح الفيديو هيتكلم عن ايه.
3) من 3 لـ 5 أقسام، كل قسم بعنوان واضح وفقرتين أو تلاتة.
4) خاتمة بتلخّص أهم نقطتين.
5) دعوة للمتابعة في سطر واحد.

قواعد:
- جمل قصيرة، كل جملة فكرة واحدة.
- مفيش مقدمات زيادة زي "في هذا الفيديو سوف نتعرف".
- مفيش أرقام أو تواريخ مش متأكد منها.
- اكتب النص جاهز للقراءة بصوت عالي، من غير رموز أو تنسيق ماركداون.
"""
    if notes:
        prompt += f"\nاستخدم المعلومات اللي في المادة دي كأساس للمحتوى:\n\n{notes[:6000]}\n"
    return prompt


def ask_ollama(model, prompt, timeout=600):
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    request = urllib.request.Request(
        OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    return (data.get("response") or "").strip()


def offline_outline(topic, minutes):
    """هيكل نص جاهز تكتبه بنفسك لو الموديل مش متاح."""
    words = int(minutes * WORDS_PER_MINUTE)
    sections = max(3, min(5, minutes // 2))
    per_section = max(60, words // (sections + 2))
    lines = [
        f"# {topic}",
        "",
        f"المدة المستهدفة: {minutes} دقيقة (حوالي {words} كلمة).",
        "",
        "## الهوك (15 ثانية)",
        "[اكتب هنا السؤال أو المفاجأة اللي تمسك المشاهد]",
        "",
        "## المقدمة",
        f"[3 أسطر توضح موضوع الفيديو — حوالي 50 كلمة]",
        "",
    ]
    for i in range(1, sections + 1):
        lines += [
            f"## القسم {i}: [العنوان]",
            f"[حوالي {per_section} كلمة: الفكرة، مثال، النتيجة]",
            "",
        ]
    lines += [
        "## الخاتمة",
        "[أهم نقطتين تلخّصهم]",
        "",
        "## دعوة المتابعة",
        "[سطر واحد]",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="من فكرة إلى نص فيديو بموديل محلي مجاني")
    parser.add_argument("topic", help="موضوع الفيديو")
    parser.add_argument("--minutes", type=float, default=6, help="مدة الفيديو بالدقايق (افتراضي 6)")
    parser.add_argument("--model", default="llama3.1", help="اسم الموديل في Ollama")
    parser.add_argument("--notes", help="ملف نصي فيه بحث أو نقاط عايز الموديل يبني عليها")
    parser.add_argument("--out", default="script.txt", help="ملف المخرَج (افتراضي script.txt)")
    args = parser.parse_args()

    notes = ""
    if args.notes:
        try:
            with open(args.notes, encoding="utf-8") as handle:
                notes = handle.read()
        except OSError as error:
            print(f"مش قادر أقرأ ملف الملاحظات: {error}")
            sys.exit(1)

    print(f"بجهّز نص عن: {args.topic} ({args.minutes} دقيقة) ...")
    try:
        text = ask_ollama(args.model, build_prompt(args.topic, args.minutes, notes))
        if not text:
            raise ValueError("رد فاضي من الموديل")
        print("تم. النص اتكتب بالموديل المحلي.")
    except (urllib.error.URLError, ConnectionError, TimeoutError, ValueError) as error:
        print("Ollama مش شغّال أو الموديل مش منزّل:", error)
        print("شغّل: ollama serve   وبعدين: ollama pull llama3.1")
        print("بدل ما أقف، حفظتلك هيكل نص جاهز تكتبه بنفسك.")
        text = offline_outline(args.topic, args.minutes)

    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(text + "\n")
    print(f"النص اتحفظ في: {args.out}")
    print("الخطوة اللي بعدها: python ../Audio/tts_and_transcribe.py tts --text-file " + args.out)


if __name__ == "__main__":
    main()
