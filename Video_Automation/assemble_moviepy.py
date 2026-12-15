#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
قالب: لصق مقاطع فيديو وإضافة التعليق الصوتي
================================================
بياخد مجلد فيه مقاطع فيديو مرتّبة بالاسم، بيلزقهم ورا بعض،
وبيحط عليهم ملف صوت واحد، ويصدّر MP4 جاهز للنشر.

طريقة الاستخدام:
    python assemble_moviepy.py clips voice.wav final.mp4
    python assemble_moviepy.py clips voice.wav final.mp4 --fps 30 --quality 23

المتطلبات (مجانية):
    pip install moviepy      — https://github.com/Zulko/moviepy
    FFmpeg مثبّت على الجهاز (MoviePy بيستخدمه في التصدير)

ملاحظة: حرق الترجمة على الفيديو أسهل وأدق من هنا بـ make_video.sh
لأنه بيستخدم libass مباشرة ويتعامل مع العربي من اليمين لليسار صح.
"""

import argparse
import os
import sys

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}


def load_moviepy():
    try:  # MoviePy 2.x
        from moviepy import AudioFileClip, VideoFileClip, concatenate_videoclips
    except ImportError:
        try:  # MoviePy 1.x
            from moviepy.editor import AudioFileClip, VideoFileClip, concatenate_videoclips
        except ImportError:
            return None
    return AudioFileClip, VideoFileClip, concatenate_videoclips


def main():
    parser = argparse.ArgumentParser(description="لصق مقاطع فيديو + صوت بمكتبة MoviePy")
    parser.add_argument("clips_dir", help="مجلد المقاطع (بتترتب أبجديًا بالاسم)")
    parser.add_argument("audio", help="ملف الصوت")
    parser.add_argument("out", help="ملف الفيديو الناتج")
    parser.add_argument("--fps", type=int, default=30, help="عدد الإطارات (افتراضي 30)")
    parser.add_argument("--quality", type=int, default=23, help="جودة الضغط crf (افتراضي 23)")
    args = parser.parse_args()

    loaded = load_moviepy()
    if loaded is None:
        print("مكتبة moviepy مش مثبّتة. ثبّتها بأمر: pip install moviepy")
        return 1
    AudioFileClip, VideoFileClip, concatenate_videoclips = loaded

    if not os.path.isdir(args.clips_dir):
        print(f"مجلد المقاطع مش موجود: {args.clips_dir}")
        return 1
    if not os.path.isfile(args.audio):
        print(f"ملف الصوت مش موجود: {args.audio}")
        return 1

    names = sorted(
        name for name in os.listdir(args.clips_dir)
        if os.path.splitext(name)[1].lower() in VIDEO_EXTENSIONS
    )
    if not names:
        print("مفيش مقاطع فيديو في المجلد ده.")
        return 1

    print(f"بلزق {len(names)} مقطع ...")
    clips = []
    try:
        for name in names:
            clips.append(VideoFileClip(os.path.join(args.clips_dir, name)))

        final = concatenate_videoclips(clips, method="compose")
        voice = AudioFileClip(args.audio)

        if hasattr(final, "with_audio"):  # MoviePy 2.x
            final = final.with_audio(voice)
        else:  # MoviePy 1.x
            final = final.set_audio(voice)

        print("بصدّر الفيديو ... (ده بياخد وقت حسب طول المقاطع)")
        final.write_videofile(
            args.out,
            fps=args.fps,
            codec="libx264",
            audio_codec="aac",
            preset="medium",
            ffmpeg_params=["-crf", str(args.quality), "-pix_fmt", "yuv420p"],
        )
    finally:
        for clip in clips:
            clip.close()

    print(f"تم. الفيديو في: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
