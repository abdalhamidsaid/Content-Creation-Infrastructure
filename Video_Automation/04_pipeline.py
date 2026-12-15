#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تشغيل السلسلة الكاملة من ملف إعدادات واحد: أفكار، بحث، سكريبت، صوت، صور، فيديو.
كل خطوة بتتنفذ بالأمر اللي في ملف الإعدادات، والخطوات اللي مش جاهزة بتتخطى بهدوء.

تشغيل:
    python Video_Automation/04_pipeline.py --config workflows/pipeline.json
"""
import argparse
import json
import os
import subprocess
import sys


def run(step: dict, base: str) -> None:
    script = os.path.join(base, step["script"])
    if not os.path.exists(script):
        print("تخطي: " + step["name"] + " (السكربت مش موجود)")
        return
    cmd = [sys.executable, script] + step.get("args", [])
    print("\n==> " + step["name"])
    print("    " + " ".join(cmd))
    # المسارات في args (زي output/ و raw/) متكتبة بالنسبة لجذر المستودع،
    # فبنشغّل الخطوة من جذر المستودع مهما كان المجلد اللي اتشغّل منه الأمر.
    result = subprocess.run(cmd, cwd=base)
    if result.returncode != 0:
        print("فشلت الخطوة: " + step["name"])
        if step.get("required", True):
            sys.exit(1)


def main() -> None:
    p = argparse.ArgumentParser(description="تشغيل سلسلة الإنتاج كاملة")
    p.add_argument("--config", default="workflows/pipeline.json")
    p.add_argument("--only", default=None, help="اسم خطوة واحدة بس")
    p.add_argument("--from", dest="start", default=None, help="ابدأ من خطوة معيّنة")
    a = p.parse_args()

    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)

    base = os.path.dirname(os.path.dirname(os.path.abspath(a.config)))
    steps = cfg["steps"]
    if a.start:
        names = [s["name"] for s in steps]
        if a.start not in names:
            sys.exit("مفيش خطوة اسمها " + a.start)
        steps = steps[names.index(a.start):]
    if a.only:
        steps = [s for s in steps if s["name"] == a.only]
        if not steps:
            sys.exit("مفيش خطوة اسمها " + a.only)

    for step in steps:
        run(step, base)
    print("\nخلصت السلسلة.")


if __name__ == "__main__":
    main()
