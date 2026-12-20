"""قالب الفيلم الطويل: من السكريبت لفيديو نهائي بترجمة محروقة.

الخطوات بالترتيب:
  ١. صوت من السكريبت (TTS)
  ٢. تنظيف الصوت وتسوية مستواه
  ٣. ترجمة SRT من الصوت
  ٤. تجميع الفيديو (صور + صوت + موسيقى + ترجمة)
  ٥. صور مصغرة

مثال كامل:
    python Templates/narrated-film/run.py --script 02-script/script.md --images 04-images

ولو عندك صوت جاهز وترجمة جاهزة (بتوفير وقت):
    python Templates/narrated-film/run.py --script s.md --images 04-images \
        --voice-file 03-audio/voice_clean.wav --srt 05-output/film.srt
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable


def step(name: str) -> None:
    print("\n" + "=" * 60)
    print(f"  {name}")
    print("=" * 60)


def call(script: str, args: list[str]) -> None:
    result = subprocess.run([PY, str(ROOT / script)] + args)
    if result.returncode != 0:
        raise SystemExit(f"الخطوة فشلت: {script}\nصلّح المشكلة وشغّل نفس الأمر تاني.")


def main() -> None:
    parser = argparse.ArgumentParser(description="فيلم كامل من السكريبت للفيديو النهائي.")
    parser.add_argument("--script", required=True, help="ملف السكريبت")
    parser.add_argument("--images", required=True, help="فولدر الصور")
    parser.add_argument("--out-dir", default="Output/film", help="فولدر المخرجات")
    parser.add_argument("--voice", default="en_US-lessac-medium", help="اسم صوت Piper")
    parser.add_argument("--backend", default="piper", choices=["piper", "edge", "kokoro"])
    parser.add_argument("--music", default=None, help="ملف موسيقى خلفية (اختياري)")
    parser.add_argument("--music-volume", type=float, default=0.10)
    parser.add_argument("--voice-file", default=None, help="صوت جاهز: يتخطى خطوة TTS")
    parser.add_argument("--srt", default=None, help="ترجمة جاهزة: يتخطى خطوة التفريغ")
    parser.add_argument("--no-thumbs", action="store_true", help="من غير صور مصغرة")
    parser.add_argument("--size", default="1920x1080")
    args = parser.parse_args()

    out = Path(args.out_dir)
    audio_dir, video_dir, thumb_dir = out / "03-audio", out / "05-output", out / "06-thumbnails"
    for folder in (audio_dir, video_dir, thumb_dir):
        folder.mkdir(parents=True, exist_ok=True)

    voice = Path(args.voice_file) if args.voice_file else audio_dir / "voice_raw.wav"
    clean = audio_dir / "voice_clean.wav"
    srt = Path(args.srt) if args.srt else video_dir / "film.srt"
    film = video_dir / "film.mp4"

    if not args.voice_file:
        step("١. تحويل السكريبت لصوت")
        call("Audio/tts.py", ["--text-file", args.script, "--out", str(voice),
                              "--backend", args.backend, "--voice", args.voice])
    else:
        print(f"صوت جاهز: {voice}")

    step("٢. تنظيف الصوت")
    call("Audio/cleanup.py", ["--in", str(voice), "--out", str(clean)])

    if not args.srt:
        step("٣. توليد الترجمة")
        call("Audio/transcribe.py", ["--in", str(clean), "--out", str(srt)])
    else:
        print(f"ترجمة جاهزة: {srt}")

    step("٤. تجميع الفيديو")
    assemble_args = ["--images", args.images, "--audio", str(clean),
                     "--srt", str(srt), "--out", str(film), "--size", args.size]
    if args.music:
        assemble_args += ["--music", args.music, "--music-volume", str(args.music_volume)]
    call("Video_Automation/assemble.py", assemble_args)

    if not args.no_thumbs:
        step("٥. الصور المصغرة")
        titles = thumb_dir / "titles.txt"
        if not titles.exists():
            first_line = Path(args.script).read_text(encoding="utf-8").strip().splitlines()
            title = first_line[0].lstrip("# ").strip() if first_line else "Video"
            titles.write_text(title + "\n", encoding="utf-8")
            print(f"كتبت عنوان مبدئي في {titles} — عدّله زي ما تحب.")
        call("Visuals/thumbnails.py", ["--images", args.images, "--titles", str(titles),
                                       "--out", str(thumb_dir)])

    step("خلص")
    print(f"الفيديو: {film}")
    print("قبل النشر: اتفرج على الفيديو كامل، وراجع الترجمة والصورة المصغرة.")


if __name__ == "__main__":
    main()
