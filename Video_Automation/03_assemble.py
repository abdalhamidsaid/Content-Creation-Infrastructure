#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تجميع مقاطع فيديو في فيديو واحد، مع صوت واحد وتلاشي في الأول والآخر.

تشغيل:
    python Video_Automation/03_assemble.py --clips-dir output/clips         --audio output/voice_clean.wav --out output/final.mp4
"""
import argparse
import glob
import os
import sys

try:
    from moviepy import AudioFileClip, CompositeAudioClip, VideoFileClip, concatenate_videoclips
except ImportError:
    sys.exit("ناقص moviepy: pip install -r Video_Automation/requirements.txt")

EXTS = ("*.mp4", "*.mov", "*.mkv")


def main() -> None:
    p = argparse.ArgumentParser(description="تجميع مقاطع فيديو")
    p.add_argument("--clips-dir", required=True)
    p.add_argument("--audio", default=None)
    p.add_argument("--out", default="output/final.mp4")
    p.add_argument("--fade", type=float, default=0.4)
    a = p.parse_args()

    paths = sorted(f for pat in EXTS for f in glob.glob(os.path.join(a.clips_dir, pat)))
    if not paths:
        sys.exit("مفيش مقاطع في " + a.clips_dir)

    clips = [VideoFileClip(p) for p in paths]
    video = concatenate_videoclips(clips, method="compose")
    if a.fade > 0:
        from moviepy import vfx
        video = video.with_effects([vfx.FadeIn(a.fade), vfx.FadeOut(a.fade)])

    if a.audio and os.path.exists(a.audio):
        from moviepy import vfx
        voice = AudioFileClip(a.audio)
        if voice.duration > video.duration + 0.05:
            # الصوت أطول من المقاطع: نعيد تشغيل المقاطع لحد ما تغطي الصوت.
            # with_duration لوحدها بتطوّل المدة من غير ما تملأ الفريمات،
            # فالفيديو بيطلع أطول من الصورة اللي فيه أو التصدير بيفشل.
            video = video.with_effects([vfx.Loop(duration=voice.duration)])
        video = video.with_audio(CompositeAudioClip([voice]))

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    video.write_videofile(a.out, codec="libx264", audio_codec="aac", fps=30)
    print("تم: " + a.out)


if __name__ == "__main__":
    main()
