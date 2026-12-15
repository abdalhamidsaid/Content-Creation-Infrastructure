#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
قالب: إزالة خلفية صور مجلد كامل
===================================
بيمشي على كل الصور في مجلد، ويشيل الخلفية، ويحفظ نسخة PNG بخلفية شفافة.

طريقة الاستخدام:
    python remove_bg.py images images_no_bg
    python remove_bg.py images images_no_bg --model u2net

المتطلبات (مجانية):
    pip install rembg     — https://github.com/danielgatis/rembg

أول مرة بس بينزّل ملف الموديل (حوالي 170 ميجا) ويشتغل بعدها بدون إنترنت.
"""

import argparse
import os
import sys

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def main():
    parser = argparse.ArgumentParser(description="إزالة خلفية كل صور مجلد (rembg)")
    parser.add_argument("input_dir", help="مجلد الصور الأصلية")
    parser.add_argument("output_dir", help="مجلد الصور بعد إزالة الخلفية")
    parser.add_argument("--model", default="u2net", help="اسم الموديل (افتراضي u2net)")
    args = parser.parse_args()

    try:
        from rembg import remove, new_session
        from PIL import Image
    except ImportError:
        print("مكتبة rembg مش مثبّتة. ثبّتها بأمر: pip install rembg")
        print("ولو ظهر خطأ في onnxruntime جرّب: pip install \"rembg[cpu]\"")
        return 1

    if not os.path.isdir(args.input_dir):
        print(f"المجلد مش موجود: {args.input_dir}")
        return 1

    os.makedirs(args.output_dir, exist_ok=True)
    session = new_session(args.model)

    files = sorted(
        name for name in os.listdir(args.input_dir)
        if os.path.splitext(name)[1].lower() in EXTENSIONS
    )
    if not files:
        print("مفيش صور في المجلد ده.")
        return 1

    print(f"بشتغل على {len(files)} صورة ...")
    done = 0
    for name in files:
        source = os.path.join(args.input_dir, name)
        target = os.path.join(args.output_dir, os.path.splitext(name)[0] + ".png")
        try:
            with open(source, "rb") as handle:
                result = remove(handle.read(), session=session)
            with open(target, "wb") as handle:
                handle.write(result)
            done += 1
            print(f"  تم: {name}")
        except Exception as error:  # ملف تالف أو صيغة غير مدعومة
            print(f"  فشلت: {name} — {error}")

    print(f"خلصت: {done} من {len(files)} صورة. النتايج في: {args.output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
