#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
حرق ملف ترجمة SRT على الفيديو، بخط كبير وواضح في وسط الشاشة السفلي.

تشغيل:
    python Video_Automation/02_burn_subs.py --video output/video_raw.mp4         --subs output/captions.srt --out output/video_final.mp4
"""
import argparse
import os
import shutil
import subprocess
import sys


def main() -> None:
    p = argparse.ArgumentParser(description="حرق الترجمة على الفيديو")
    p.add_argument("--video", required=True)
    p.add_argument("--subs", required=True)
    p.add_argument("--out", default="output/video_final.mp4")
    p.add_argument("--font", default="Arial", help="اسم خط متسطّب على الجهاز")
    p.add_argument("--font-size", default="18")
    p.add_argument("--margin-bottom", default="140")
    a = p.parse_args()

    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg مش موجود في PATH")

    style = ("FontName=%s,FontSize=%s,PrimaryColour=&H00FFFFFF,"
             "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,"
             "Alignment=2,MarginV=%s" % (a.font, a.font_size, a.margin_bottom))

    # ffmpeg على ويندوز بيحتاج مسار بشرطة مائلة عادية
    subs = a.subs.replace("\\", "/").replace(":", "\\:")
    vf = "subtitles=" + subs + ":force_style='" + style + "'"

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    subprocess.run([exe, "-y", "-i", a.video, "-vf", vf,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-c:a", "copy", a.out], check=True)
    print("تم: " + a.out)


if __name__ == "__main__":
    main()
