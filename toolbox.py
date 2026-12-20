"""أداة واحدة تجمع كل حاجة: تشوف المتثبت عندك، وتشغّل أي قالب.

أمثلة:
    python toolbox.py doctor
    python toolbox.py film --script 02-script/script.md --images 04-images
    python toolbox.py subs --video film.mp4 --srt film.srt
"""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

BINARIES = [
    ("python", "بايثون", "من python.org (علّم على Add to PATH)"),
    ("git", "Git", "winget install Git.Git"),
    ("ffmpeg", "FFmpeg", "winget install Gyan.FFmpeg"),
    ("ffprobe", "FFprobe", "بييجي مع FFmpeg"),
    ("yt-dlp", "yt-dlp", 'python -m pip install -U "yt-dlp[default]"'),
    ("whisper", "openai-whisper", "python -m pip install -U openai-whisper"),
    ("whisperx", "WhisperX", "python -m pip install whisperx"),
    ("rembg", "rembg", 'python -m pip install "rembg[cpu,cli]"'),
    ("edge-tts", "edge-tts", "python -m pip install edge-tts"),
    ("deepFilter", "DeepFilterNet", "python -m pip install deepfilternet"),
    ("markitdown", "MarkItDown", 'python -m pip install "markitdown[all]"'),
    ("crwl", "Crawl4AI", "python -m pip install -U crawl4ai"),
    ("comfy", "ComfyUI CLI", "python -m pip install comfy-cli"),
    ("magick", "ImageMagick", "winget install ImageMagick.ImageMagick"),
    ("ollama", "Ollama", "من ollama.com/download"),
]

MODULES = [
    ("PIL", "Pillow", "python -m pip install pillow"),
    ("faster_whisper", "faster-whisper", "python -m pip install faster-whisper"),
    ("piper", "Piper", "python -m pip install piper-tts"),
    ("kokoro", "Kokoro", "python -m pip install kokoro soundfile"),
    ("chatterbox", "Chatterbox", "python -m pip install chatterbox-tts"),
    ("deepfilternet", "DeepFilterNet (بايثون)", "python -m pip install deepfilternet"),
    ("rembg", "rembg (بايثون)", 'python -m pip install "rembg[cpu]"'),
    ("moviepy", "MoviePy", "python -m pip install moviepy"),
    ("pysubs2", "pysubs2", "python -m pip install pysubs2"),
]

TEMPLATES = {
    "film": "Templates/narrated-film/run.py",
    "short": "Templates/short-reel/run.py",
    "subs": "Templates/subtitle-pass/run.py",
    "clean": "Templates/audio-cleanup/run.py",
    "thumbs": "Templates/thumbnail-batch/run.py",
}


def doctor() -> None:
    print("=" * 62)
    print("حالة الأدوات على الجهاز")
    print("=" * 62)
    missing = []
    for binary, label, hint in BINARIES:
        found = shutil.which(binary)
        if found:
            print(f"  [✓] {label:22s} {found}")
        else:
            print(f"  [ ] {label:22s} ناقصة — {hint}")
            missing.append(label)
    print("-" * 62)
    for module, label, hint in MODULES:
        if importlib.util.find_spec(module) is not None:
            print(f"  [✓] {label:22s} متثبتة في بايثون")
        else:
            print(f"  [ ] {label:22s} ناقصة — {hint}")
            missing.append(label)
    print("=" * 62)
    if missing:
        print(f"ناقص {len(missing)} أداة. متقلقش، مش كلها محتاجة: ابدأ بـ FFmpeg و Piper و faster-whisper.")
    else:
        print("كل حاجة متثبتة.")


def dispatch(template: str, passthrough: list[str]) -> None:
    script = ROOT / TEMPLATES[template]
    if not script.exists():
        raise SystemExit(f"القالب مش موجود: {script}")
    result = subprocess.run([sys.executable, str(script)] + passthrough)
    raise SystemExit(result.returncode)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="أداة واحدة لكل حاجة: فحص الجهاز وتشغيل القوالب.")
    parser.add_argument("command",
                        choices=["doctor", "film", "short", "subs", "clean", "thumbs"])
    args, rest = parser.parse_known_args()
    if args.command == "doctor":
        doctor()
    else:
        dispatch(args.command, rest)


if __name__ == "__main__":
    main()
