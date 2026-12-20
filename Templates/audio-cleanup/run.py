"""قالب تنظيف الصوت: ملف واحد أو فولدر كامل.

مثال:
    python Templates/audio-cleanup/run.py --in 03-audio --out 03-audio/clean
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
EXTS = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac"}


def main() -> None:
    parser = argparse.ArgumentParser(description="تنظيف صوت واحد أو فولدر.")
    parser.add_argument("--in", dest="src", required=True, help="ملف أو فولدر")
    parser.add_argument("--out", required=True, help="ملف أو فولدر الناتج")
    parser.add_argument("--deepfilter", action="store_true")
    parser.add_argument("--no-denoise", action="store_true")
    args = parser.parse_args()

    src = Path(args.src)
    out = Path(args.out)

    if src.is_dir():
        files = sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS)
        if not files:
            raise SystemExit("مفيش ملفات صوت في الفولدر.")
        out.mkdir(parents=True, exist_ok=True)
        for item in files:
            target = out / f"{item.stem}_clean.wav"
            print(f"\n— {item.name}")
            cmd = [PY, str(ROOT / "Audio/cleanup.py"), "--in", str(item), "--out", str(target)]
            if args.deepfilter:
                cmd.append("--deepfilter")
            if args.no_denoise:
                cmd.append("--no-denoise")
            result = subprocess.run(cmd)
            if result.returncode != 0:
                print(f"  فشل: {item.name} — كملت على اللي بعده")
    else:
        cmd = [PY, str(ROOT / "Audio/cleanup.py"), "--in", str(src), "--out", str(out)]
        if args.deepfilter:
            cmd.append("--deepfilter")
        if args.no_denoise:
            cmd.append("--no-denoise")
        result = subprocess.run(cmd)
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
