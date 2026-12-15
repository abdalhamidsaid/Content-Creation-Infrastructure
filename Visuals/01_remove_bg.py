#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
إزالة خلفية كل صور مجلد على دفعة واحدة.

تشغيل:
    python Visuals/01_remove_bg.py --in-dir raw/ --out-dir output/nobg/
"""
import argparse
import glob
import os
import sys

try:
    from rembg import remove
    from PIL import Image
except ImportError:
    sys.exit("ناقص rembg: pip install -r Visuals/requirements.txt")

EXTS = ("*.jpg", "*.jpeg", "*.png", "*.webp")


def main() -> None:
    p = argparse.ArgumentParser(description="إزالة الخلفية على دفعات")
    p.add_argument("--in-dir", required=True)
    p.add_argument("--out-dir", required=True)
    a = p.parse_args()

    os.makedirs(a.out_dir, exist_ok=True)
    files = sorted(f for pat in EXTS for f in glob.glob(os.path.join(a.in_dir, pat)))
    if not files:
        sys.exit("مفيش صور في " + a.in_dir)

    for i, path in enumerate(files, 1):
        with Image.open(path) as im:
            out = remove(im.convert("RGBA"))
        dst = os.path.join(a.out_dir, os.path.splitext(os.path.basename(path))[0] + ".png")
        out.save(dst)
        print("[%d/%d] %s" % (i, len(files), dst))
    print("تم: " + str(len(files)) + " صورة")


if __name__ == "__main__":
    main()
