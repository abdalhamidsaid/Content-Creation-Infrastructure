#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
توقيت الكلمات بالملي ثانية باستخدام WhisperX، وإخراج SRT دقيق للترجمة.

تشغيل:
    python Audio/04_align_words.py --audio output/voice.wav --language ar --out output/captions.srt
"""
import argparse
import os
import sys

try:
    import whisperx
except ImportError:
    sys.exit("ناقص whisperx: pip install whisperx (مجاني، بيشتغل على CPU)")


def ts(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def main() -> None:
    p = argparse.ArgumentParser(description="توقيت كلمات دقيق")
    p.add_argument("--audio", required=True)
    p.add_argument("--language", default="ar")
    p.add_argument("--device", default="cpu")
    p.add_argument("--out", default="output/captions.srt")
    a = p.parse_args()

    audio = whisperx.load_audio(a.audio)
    model = whisperx.load_model("small", a.device, compute_type="int8", language=a.language)
    result = model.transcribe(audio, batch_size=8)
    align_model, meta = whisperx.load_align_model(language_code=a.language, device=a.device)
    result = whisperx.align(result["segments"], align_model, meta, audio, a.device,
                            return_char_alignments=False)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        for i, seg in enumerate(result["segments"], start=1):
            f.write("%d\n%s --> %s\n%s\n\n" % (i, ts(seg["start"]), ts(seg["end"]),
                                                  seg["text"].strip()))
    print("تم: " + a.out)


if __name__ == "__main__":
    main()
