#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تجهيز صور لمقاس الفيديو الرأسي: الصورة كاملة في النص، وخلفية مموّهة تملأ الأطراف.
ده الشكل اللي بيخلي الصورة الأفقية تبان كويس في فيديو 9:16.

تشغيل:
    python Visuals/02_frames.py --in-dir output/nobg/ --out-dir output/frames/ --size 1080x1920
"""
import argparse
import glob
import os
import sys

try:
    from PIL import Image, ImageFilter
except ImportError:
    sys.exit("ناقص Pillow: pip install -r Visuals/requirements.txt")

EXTS = ("*.jpg", "*.jpeg", "*.png", "*.webp")


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    """يكبّر الصورة لأكبر من المقاس وبعدين يقص من النص، من غير ما يمطّطها."""
    sw, sh = img.size
    factor = max(w / float(sw), h / float(sh))
    big = img.resize((max(1, int(round(sw * factor))), max(1, int(round(sh * factor)))),
                     Image.Resampling.LANCZOS)
    left = (big.width - w) // 2
    top = (big.height - h) // 2
    return big.crop((left, top, left + w, top + h))


def fit(img: Image.Image, size: tuple) -> Image.Image:
    w, h = size
    # الخلفية لازم تتقص (cover) مش تتمطّط، وإلا الصورة الأفقية بتتبهدل عموديًا
    # وباين فيها شدّ وملمس مش طبيعي.
    bg = cover(img.convert("RGB"), w, h)
    bg = bg.filter(ImageFilter.GaussianBlur(40))
    fg = img.copy()
    fg.thumbnail((w, h), Image.Resampling.LANCZOS)
    x = (w - fg.width) // 2
    y = (h - fg.height) // 2
    bg.paste(fg, (x, y), fg if fg.mode == "RGBA" else None)
    return bg


def main() -> None:
    p = argparse.ArgumentParser(description="تجهيز صور للمقاس الرأسي")
    p.add_argument("--in-dir", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--size", default="1080x1920")
    a = p.parse_args()

    w, h = (int(x) for x in a.size.lower().split("x"))
    os.makedirs(a.out_dir, exist_ok=True)
    files = sorted(f for pat in EXTS for f in glob.glob(os.path.join(a.in_dir, pat)))
    if not files:
        sys.exit("مفيش صور في " + a.in_dir)

    for i, path in enumerate(files, 1):
        with Image.open(path) as im:
            out = fit(im.convert("RGBA"), (w, h))
        dst = os.path.join(a.out_dir, os.path.splitext(os.path.basename(path))[0] + ".jpg")
        out.save(dst, quality=92)
        print("[%d/%d] %s" % (i, len(files), dst))
    print("تم: " + str(len(files)) + " إطار")


if __name__ == "__main__":
    main()
