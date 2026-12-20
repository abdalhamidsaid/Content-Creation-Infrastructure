"""قالب الشورت / الريل: فيديو عمودي ٩:١٦ قصير.

الفرق عن الفيلم الطويل:
  - مقاس عمودي 1080x1920
  - صور أقل ومدة أقصر لكل صورة
  - الترجمة أكبر وأقرب من نص الشاشة

مثال:
    python Templates/short-reel/run.py --script 02-script/short.md --images 04-images
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable


def call(script: str, args: list[str]) -> None:
    result = subprocess.run([PY, str(ROOT / script)] + args)
    if result.returncode != 0:
        raise SystemExit(f"الخطوة فشلت: {script}")


def main() -> None:
    parser = argparse.ArgumentParser(description="شورت عمودي من السكريبت.")
    parser.add_argument("--script", required=True)
    parser.add_argument("--images", required=True)
    parser.add_argument("--out-dir", default="Output/short")
    parser.add_argument("--voice", default="en_US-lessac-medium")
    parser.add_argument("--backend", default="piper", choices=["piper", "edge", "kokoro"])
    parser.add_argument("--voice-file", default=None)
    parser.add_argument("--srt", default=None)
    parser.add_argument("--music", default=None)
    parser.add_argument("--seconds", type=float, default=4.0, help="مدة كل صورة")
    args = parser.parse_args()

    out = Path(args.out_dir)
    audio_dir, video_dir = out / "03-audio", out / "05-output"
    audio_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    voice = Path(args.voice_file) if args.voice_file else audio_dir / "voice_raw.wav"
    clean = audio_dir / "voice_clean.wav"
    srt = Path(args.srt) if args.srt else video_dir / "short.srt"
    final = video_dir / "short.mp4"

    if not args.voice_file:
        print("\n١. صوت")
        call("Audio/tts.py", ["--text-file", args.script, "--out", str(voice),
                              "--backend", args.backend, "--voice", args.voice])

    print("\n٢. تنظيف الصوت")
    call("Audio/cleanup.py", ["--in", str(voice), "--out", str(clean)])

    if not args.srt:
        print("\n٣. ترجمة")
        call("Audio/transcribe.py", ["--in", str(clean), "--out", str(srt)])

    print("\n٤. تجميع عمودي")
    assemble = ["--images", args.images, "--audio", str(clean), "--out", str(final),
                "--size", "1080x1920", "--seconds", str(args.seconds)]
    if srt.exists():
        assemble += ["--srt", str(srt)]
    if args.music:
        assemble += ["--music", args.music, "--music-volume", "0.12"]
    call("Video_Automation/assemble.py", assemble)

    print(f"\nتم: {final}")


if __name__ == "__main__":
    main()
