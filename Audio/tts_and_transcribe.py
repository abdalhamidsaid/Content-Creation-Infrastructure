#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
قالب: صوت من نص، ونص من صوت
================================
أمرين في ملف واحد:

1) تحويل نص لكلام (TTS) بأداة Piper المحلية المجانية:
       python tts_and_transcribe.py tts --text-file script.txt --out voice.wav
       python tts_and_transcribe.py tts --text-file script.txt --model ar_JO-kareem-medium.onnx

2) تحويل صوت لملف ترجمة SRT بتوقيتات، بأداة faster-whisper:
       python tts_and_transcribe.py sub --audio voice.wav --out subs.srt
       python tts_and_transcribe.py sub --audio voice.wav --size small --language ar

المتطلبات (مجانية ومفتوحة المصدر):
    TTS:  Piper — https://github.com/OHF-Voice/piper1-gpl
          نزّل ملف الصوت (.onnx) وملف .onnx.json بتاعه من صفحة الأصوات في المستودع.
    STT:  pip install faster-whisper     — https://github.com/SYSTRAN/faster-whisper

مفيش أي مفتاح API ولا حساب على أي خدمة. كل حاجة بتشتغل على جهازك.
"""

import argparse
import os
import shutil
import subprocess
import sys


def srt_time(seconds):
    """تحويل الثواني لصيغة SRT: 00:00:01,250"""
    milliseconds = int(round(seconds * 1000))
    hours, rest = divmod(milliseconds, 3600 * 1000)
    minutes, rest = divmod(rest, 60 * 1000)
    secs, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def do_tts(args):
    if not shutil.which("piper"):
        print("أداة piper مش موجودة في الـ PATH.")
        print("نزّلها من https://github.com/OHF-Voice/piper1-gpl وحطها في الـ PATH.")
        return 1

    if not os.path.isfile(args.text_file):
        print(f"ملف النص مش موجود: {args.text_file}")
        return 1

    if not os.path.isfile(args.model):
        print(f"ملف الصوت (الموديل) مش موجود: {args.model}")
        print("نزّل ملف .onnx وملف .onnx.json بتاعه من مجلد ar في مستودع Piper.")
        return 1

    with open(args.text_file, encoding="utf-8") as handle:
        text = handle.read().strip()
    if not text:
        print("ملف النص فاضي.")
        return 1

    print(f"بحوّل النص لصوت ({len(text)} حرف) ...")
    command = ["piper", "--model", args.model, "--output_file", args.out]
    if args.speed:
        command += ["--length_scale", str(args.speed)]
    result = subprocess.run(command, input=text.encode("utf-8"))
    if result.returncode != 0:
        print("Piper وقف بخطأ. راجع إن ملف الموديل وملف .onnx.json في نفس المجلد.")
        return result.returncode

    print(f"تم. الصوت في: {args.out}")
    print("الخطوة اللي بعدها: bash clean_audio.sh " + args.out + " voice_clean.wav")
    return 0


def do_sub(args):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("مكتبة faster-whisper مش مثبّتة. ثبّتها بأمر: pip install faster-whisper")
        return 1

    if not os.path.isfile(args.audio):
        print(f"ملف الصوت مش موجود: {args.audio}")
        return 1

    print(f"بحوّل الصوت لنص بموديل {args.size} (أول مرة بينزل الموديل مرة واحدة) ...")
    model = WhisperModel(args.size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        args.audio,
        language=args.language or None,
        word_timestamps=True,
        vad_filter=True,
    )

    lines = []
    for index, segment in enumerate(segments, start=1):
        text = segment.text.strip()
        if not text:
            continue
        lines.append(str(index))
        lines.append(f"{srt_time(segment.start)} --> {srt_time(segment.end)}")
        lines.append(text)
        lines.append("")

    if not lines:
        print("مفيش كلام اتعرّف عليه في الملف.")
        return 1

    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))

    print(f"تم. الترجمة في: {args.out} (اللغة: {info.language})")
    print("افتحها في SubtitleEdit لو محتاج تظبط التوقيتات، وبعدين احرقها بـ make_video.sh")
    return 0


def main():
    parser = argparse.ArgumentParser(description="صوت من نص، أو ترجمة من صوت — أدوات محلية مجانية")
    sub = parser.add_subparsers(dest="command", required=True)

    tts = sub.add_parser("tts", help="تحويل نص لكلام بـ Piper")
    tts.add_argument("--text-file", required=True, help="ملف النص")
    tts.add_argument("--out", default="voice.wav", help="ملف الصوت الناتج")
    tts.add_argument("--model", default="ar_JO-kareem-medium.onnx", help="ملف صوت Piper (.onnx)")
    tts.add_argument("--speed", type=float, help="أقل من 1 أسرع، أكبر من 1 أبطأ")

    srt = sub.add_parser("sub", help="تحويل صوت لترجمة SRT بـ faster-whisper")
    srt.add_argument("--audio", required=True, help="ملف الصوت أو الفيديو")
    srt.add_argument("--out", default="subs.srt", help="ملف الترجمة الناتج")
    srt.add_argument("--size", default="small", choices=["tiny", "base", "small", "medium", "large-v3"])
    srt.add_argument("--language", default="ar", help="كود اللغة، ar للعربي، أو اتركه فاضي للاكتشاف التلقائي")

    args = parser.parse_args()
    return do_tts(args) if args.command == "tts" else do_sub(args)


if __name__ == "__main__":
    sys.exit(main())
