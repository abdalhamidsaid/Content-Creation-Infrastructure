#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تجميع مادة البحث من روابط: بيستخرج النص النضيف ويحفظه ملاحظات مرتبة.

تشغيل:
    python Scripts/02_research.py --urls-file refs.txt --out-dir output/research
    python Scripts/02_research.py --url https://example.com/article --out-dir output/research
"""
import argparse
import json
import os
import re
import sys

try:
    import trafilatura
except ImportError:
    sys.exit("ناقص trafilatura: pip install -r Scripts/requirements.txt")


def slug(text: str, n: int = 60) -> str:
    s = re.sub(r"[^\w\u0600-\u06FF-]+", "-", text).strip("-")
    return (s[:n] or "note")


def collect(url: str, out_dir: str, index: int) -> dict:
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        return {"url": url, "ok": False, "reason": "الصفحة مش متاحة أو محتاجة تسجيل دخول"}
    text = trafilatura.extract(downloaded, include_comments=False,
                               include_tables=True, favor_recall=True)
    if not text:
        return {"url": url, "ok": False, "reason": "مفيش نص مستخرج"}
    meta = trafilatura.extract_metadata(downloaded)
    title = (meta.title if meta and meta.title else "note")
    path = os.path.join(out_dir, "%02d-%s.md" % (index, slug(title)))
    with open(path, "w", encoding="utf-8") as f:
        f.write("# " + title + "\n\n")
        f.write("المصدر: " + url + "\n\n")
        if meta and meta.date:
            f.write("التاريخ: " + meta.date + "\n\n")
        f.write(text + "\n")
    return {"url": url, "ok": True, "file": path, "title": title,
            "chars": len(text)}


def main() -> None:
    p = argparse.ArgumentParser(description="تجميع مادة بحث من روابط")
    p.add_argument("--url", action="append", default=[])
    p.add_argument("--urls-file")
    p.add_argument("--out-dir", default="output/research")
    a = p.parse_args()

    urls = list(a.url)
    if a.urls_file:
        with open(a.urls_file, encoding="utf-8") as f:
            urls += [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    if not urls:
        sys.exit("مفيش روابط. استخدم --url أو --urls-file")

    os.makedirs(a.out_dir, exist_ok=True)
    results = [collect(u, a.out_dir, i + 1) for i, u in enumerate(urls)]

    with open(os.path.join(a.out_dir, "_sources.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    ok = sum(1 for r in results if r["ok"])
    print("تم حفظ " + str(ok) + " من " + str(len(urls)) + " مصدر في " + a.out_dir)
    for r in results:
        if not r["ok"]:
            print("فشل: " + r["url"] + " (" + r["reason"] + ")")


if __name__ == "__main__":
    main()
