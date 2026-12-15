#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
توليد أفكار فيديوهات محلياً باستخدام Ollama.
مفيش أي مفتاح API: السكربت بيكلم Ollama على نفس الجهاز.

تشغيل:
    python Scripts/01_ideas.py --topic "الأسرة العلوية" --count 10 --out output/ideas.json
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

OLLAMA = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")

PROMPT = """أنت كاتب محتوى تاريخي محترف يستهدف جمهور أمريكي وأوروبي.
الموضوع: {topic}

اكتب {count} فكرة فيديو مختلفة عن بعضها تماماً.
لكل فكرة:
- title: عنوان قصير جاذب
- angle: الزاوية اللي بتخلي الفيديو مختلف عن أي فيديو تاني
- hook: أول جملة في الفيديو، اللي بتمسك المشاهد في 3 ثواني
- payoff: اللي المشاهد هيعرفه في الآخر ومش هيلاقيه في مكان تاني

رجّع JSON فقط، بالشكل ده:
[{{"title": "...", "angle": "...", "hook": "...", "payoff": "..."}}]
"""


def ask(model: str, prompt: str) -> str:
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False,
                          "format": "json"}).encode("utf-8")
    req = urllib.request.Request(OLLAMA + "/api/generate", data=payload,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode("utf-8"))["response"]
    except urllib.error.URLError as e:
        sys.exit("Ollama مش شغال على " + OLLAMA + " (" + str(e) + "). شغّله الأول: ollama serve")


def main() -> None:
    p = argparse.ArgumentParser(description="توليد أفكار فيديوهات محلياً")
    p.add_argument("--topic", required=True)
    p.add_argument("--count", type=int, default=10)
    p.add_argument("--model", default="qwen2.5:7b")
    p.add_argument("--out", default="output/ideas.json")
    a = p.parse_args()

    raw = ask(a.model, PROMPT.format(topic=a.topic, count=a.count))
    try:
        ideas = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit("الموديل رجّع نص مش JSON. جرّب موديل أكبر أو قلل --count")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"topic": a.topic, "model": a.model, "ideas": ideas}, f,
                  ensure_ascii=False, indent=2)
    print("تم: " + str(len(ideas)) + " فكرة في " + a.out)


if __name__ == "__main__":
    main()
