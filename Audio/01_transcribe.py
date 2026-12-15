#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تفريغ صوت لمكتوب: SRT + نص عادي + JSON بمواعيد المقاطع.

تشغيل:
    python Audio/01_transcribe.py --audio output/voice.wav --language ar --out-prefix output/captions
"""
import argparse
import json
import os

try:
    from faster_whisper import WhisperModel
except ImportError:
    raise SystemExit("ناقص faster-whisper: pip install -r Audio/requirements.txt")


def ts(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def main() -> None:
    p = argparse.ArgumentParser(description="تفريغ صوت لمكتوب")
    p.add_argument("--audio", required=True)
    p.add_argument("--language", default=None, help="ar أو en، أو سيبه فاضي للكشف التلقائي")
    p.add_argument("--model", default="small", help="tiny, base, small, medium, large-v3")
    p.add_argument("--out-prefix", default="output/captions")
    p.add_argument("--device", default="cpu", help="cpu أو cuda")
    a = p.parse_args()

    model = WhisperModel(a.model, device=a.device, compute_type="int8")
    segments, info = model.transcribe(a.audio, language=a.language,
                                      vad_filter=True, word_timestamps=True)

    os.makedirs(os.path.dirname(a.out_prefix) or ".", exist_ok=True)
    rows, srt, txt = [], [], []
    for i, seg in enumerate(segments, start=1):
        srt.append("%d\n%s --> %s\n%s\n" % (i, ts(seg.start), ts(seg.end), seg.text.strip()))
        txt.append(seg.text.strip())
        rows.append({"start": seg.start, "end": seg.end, "text": seg.text.strip(),
                     "words": [{"w": w.word, "s": w.start, "e": w.end}
                               for w in (seg.words or [])]})

    with open(a.out_prefix + ".srt", "w", encoding="utf-8") as f:
        f.write("\n".join(srt))
    with open(a.out_prefix + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(txt))
    with open(a.out_prefix + ".json", "w", encoding="utf-8") as f:
        json.dump({"language": info.language, "segments": rows}, f,
                  ensure_ascii=False, indent=2)

    print("تم: " + a.out_prefix + ".srt (" + str(len(rows)) + " مقطع، لغة: " + info.language + ")")


if __name__ == "__main__":
    main()
