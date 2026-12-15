#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
فيديو من مجلد صور + تعليق صوتي، بحركة تقريب هادية على كل صورة.

تشغيل:
    python Video_Automation/01_slideshow.py --images output/frames         --audio output/voice_clean.wav --out output/video_raw.mp4 --seconds-per-image 6
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

EXTS = ("*.jpg", "*.jpeg", "*.png")


def ff() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg مش موجود في PATH. نزّله من ffmpeg.org (مجاني) وضيفه للـ PATH")
    return exe


def audio_duration(path: str) -> float:
    probe = shutil.which("ffprobe")
    if not probe:
        return 0.0
    out = subprocess.run([probe, "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path],
                         capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        return 0.0


def make_clip(exe: str, img: str, dur: float, out: str, w: int, h: int, fps: int) -> None:
    vf = ("scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,"
          "zoompan=z='min(zoom+0.0006,1.10)':d=1:"
          "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=%dx%d:fps=%d"
          % (w, h, w, h, w, h, fps))
    # لازم -framerate يساوي الـ fps بتاع المخرج، وإلا الصورة الثابتة بتتقرأ 25 إطار/ثانية
    # والنتيجة تطلع أقصر من المدة المطلوبة، والصوت بيتقطع في الآخر.
    subprocess.run([exe, "-y", "-loop", "1", "-framerate", str(fps), "-t", str(dur), "-i", img, "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-r", str(fps), out], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    p = argparse.ArgumentParser(description="فيديو من صور وتعليق صوتي")
    p.add_argument("--images", required=True)
    p.add_argument("--audio", default=None, help="التعليق الصوتي، اختياري")
    p.add_argument("--out", default="output/video_raw.mp4")
    p.add_argument("--seconds-per-image", type=float, default=None,
                   help="مدة كل صورة بالثواني (لو مش محدد: بيوزّع مدة الصوت على عدد الصور)")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--fps", type=int, default=30)
    a = p.parse_args()

    exe = ff()
    w, h = (int(x) for x in a.size.lower().split("x"))
    files = sorted(f for pat in EXTS for f in glob.glob(os.path.join(a.images, pat)))
    if not files:
        sys.exit("مفيش صور في " + a.images)

    # لو المدة مش محددة، بنوزّع مدة الصوت على الصور، عشان الفيديو ما يقطعش
    # آخر الصوت لما الصوت يطلع أطول من عدد الصور × 6 ثواني.
    per_image = a.seconds_per_image
    if per_image is None:
        total = audio_duration(a.audio) if a.audio and os.path.exists(a.audio) else 0.0
        if total > 0:
            per_image = total / len(files)
            print("مدة الصوت %.2f ثانية على %d صورة => %.2f ثانية لكل صورة"
                  % (total, len(files), per_image))
        else:
            per_image = 6.0

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        clips = []
        for i, img in enumerate(files):
            clip = os.path.join(tmp, "clip_%04d.mp4" % i)
            make_clip(exe, img, per_image, clip, w, h, a.fps)
            clips.append(clip)
            print("[%d/%d] %s" % (i + 1, len(files), os.path.basename(img)))

        listing = os.path.join(tmp, "list.txt")
        with open(listing, "w", encoding="utf-8") as f:
            for c in clips:
                f.write("file '" + c + "'\n")

        silent = os.path.join(tmp, "silent.mp4")
        subprocess.run([exe, "-y", "-f", "concat", "-safe", "0", "-i", listing,
                        "-c", "copy", silent], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        if a.audio and os.path.exists(a.audio):
            subprocess.run([exe, "-y", "-i", silent, "-i", a.audio,
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", a.out],
                           check=True)
        else:
            shutil.copy(silent, a.out)
    print("تم: " + a.out)


if __name__ == "__main__":
    main()
