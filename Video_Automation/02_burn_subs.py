#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
حرق ملف ترجمة SRT على الفيديو، بخط كبير وواضح في وسط الشاشة السفلي.

تشغيل:
    python Video_Automation/02_burn_subs.py --video output/video_raw.mp4         --subs output/captions.srt --out output/video_final.mp4

المقاسات --font-size و --margin-bottom و --outline بالبكسل على الفيديو نفسه،
والسكربت بيحوّلها لمقاس libass الداخلي حسب ارتفاع الفيديو، فالترجمة تطلع
بنفس الحجم على الفيديو الرأسي 1080x1920 وعلى الأفقي 1920x1080.
"""
import argparse
import os
import shutil
import subprocess
import sys

# libass بيرسم ترجمة SRT على مساحة 384x288 لو الملف مفيهوش مقاس مكتوب جواه،
# وبعد كده بيكبّر الرسم كله على مقاس الفيديو. يعني القيمة اللي بنبعتها في
# force_style مش بكسل، هي وحدة على مساحة 288. عشان كده بنحوّل من البكسل هنا.
LIBASS_PLAYRES_Y = 288.0


def probe_video(path: str):
    """يرجّع (ارتفاع الفيديو بالبكسل، هل فيه مسار صوت)"""
    exe = shutil.which("ffprobe")
    if not exe:
        return 0, True
    result = subprocess.run([exe, "-v", "error", "-show_entries",
                             "stream=codec_type,height", "-of", "csv=p=0", path],
                            capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit("مش قادر أقرأ الفيديو: " + path + "\n" + result.stderr.strip())
    height, has_audio = 0, False
    for line in result.stdout.splitlines():
        parts = [p for p in line.strip().split(",") if p]
        if not parts:
            continue
        if parts[0] == "video" and len(parts) > 1 and parts[1].isdigit():
            height = max(height, int(parts[1]))
        elif parts[0] == "audio":
            has_audio = True
    return height, has_audio


def main() -> None:
    p = argparse.ArgumentParser(description="حرق الترجمة على الفيديو")
    p.add_argument("--video", required=True)
    p.add_argument("--subs", required=True)
    p.add_argument("--out", default="output/video_final.mp4")
    p.add_argument("--font", default="Noto Naskh Arabic", help="اسم خط متسطّب على الجهاز")
    p.add_argument("--font-size", default="64", help="حجم الخط بالبكسل على الفيديو (افتراضي 64)")
    p.add_argument("--margin-bottom", default="160", help="المسافة من تحت بالبكسل (افتراضي 160)")
    p.add_argument("--outline", default="3", help="سُمك الحدود بالبكسل (افتراضي 3)")
    p.add_argument("--fonts-dir", default=None,
                   help="مجلد خطوط إضافي (افتراضي: مجلد fonts جنب السكربت لو موجود)")
    a = p.parse_args()

    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg مش موجود في PATH")
    if not os.path.exists(a.subs):
        sys.exit("ملف الترجمة مش موجود: " + a.subs)

    height, has_audio = probe_video(a.video)
    scale = (LIBASS_PLAYRES_Y / float(height)) if height else 1.0

    style = ("FontName=%s,FontSize=%.2f,PrimaryColour=&H00FFFFFF,"
             "OutlineColour=&H00000000,BorderStyle=1,Outline=%.2f,Shadow=0,"
             "Alignment=2,MarginV=%.2f"
             % (a.font, float(a.font_size) * scale, float(a.outline) * scale,
                float(a.margin_bottom) * scale))

    # ffmpeg على ويندوز بيحتاج مسار بشرطة مائلة عادية
    subs = a.subs.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")

    fonts_dir = a.fonts_dir or os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    extra = ""
    if fonts_dir and os.path.isdir(fonts_dir):
        extra = ":fontsdir=" + fonts_dir.replace("\\", "/").replace(":", "\\:")

    vf = "subtitles=" + subs + extra + ":force_style='" + style + "'"

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    audio_args = ["-c:a", "copy"] if has_audio else ["-an"]
    subprocess.run([exe, "-y", "-i", a.video, "-vf", vf,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-pix_fmt", "yuv420p"] + audio_args + [a.out], check=True)
    print("تم: " + a.out)


if __name__ == "__main__":
    main()
