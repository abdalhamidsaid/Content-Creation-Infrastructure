#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تدقيق النص إملائياً ونحوياً باستخدام LanguageTool محلياً.
أول تشغيل بينزّل حزمة اللغة (مجانية) وبعدها بيشتغل أوفلاين.

تشغيل:
    python Scripts/04_grammar_check.py --file output/script.txt --language ar
"""
import argparse
import sys

try:
    import language_tool_python
except ImportError:
    sys.exit("ناقص language_tool_python: pip install -r Scripts/requirements.txt")


def main() -> None:
    p = argparse.ArgumentParser(description="تدقيق نص محلياً")
    p.add_argument("--file", required=True)
    p.add_argument("--language", default="ar")
    p.add_argument("--max", type=int, default=200)
    a = p.parse_args()

    with open(a.file, encoding="utf-8") as f:
        text = f.read()

    tool = language_tool_python.LanguageTool(a.language)
    matches = tool.check(text)[: a.max]
    if not matches:
        print("مفيش أخطاء.")
    for m in matches:
        print("- [%d] %s" % (m.offset, m.message))
        print("  السياق: " + m.context)
        if m.replacements:
            print("  اقتراح: " + ", ".join(m.replacements[:5]))
    tool.close()


if __name__ == "__main__":
    main()
