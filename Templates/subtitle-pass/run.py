"""قالب الترجمة: توليد، تنسيق، وحرق على فيديو موجود.

مثال (فيديو موجود وعايز ترجمة محروقة):
    python Templates/subtitle-pass/run.py --video film.mp4 --out film_subbed.mp4

مثال (عندك ترجمة وعايز تظبط شكلها بس):
    python Templates/subtitle-pass/run.py --video film.mp4 --srt film.srt --wrap 42 --size 26
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable


def call(script: str, args: list[str]) -> None:
    result = subprocess.run([PY, str(ROOT / script)] + args)
    if result.returncode != 0:
        raise SystemExit(f"الخطوة فشلت: {script}")


def main() -> None:
    parser = argparse.ArgumentParser(description="توليد وتنسيق وحرق الترجمة.")
    parser.add_argument("--video", required=True, help="الفيديو")
    parser.add_argument("--out", required=True, help="الفيديو الناتج")
    parser.add_argument("--srt", default=None, help="ملف ترجمة موجود (وإلا تتولد من صوت الفيديو)")
    parser.add_argument("--wrap", type=int, default=42, help="أقصى طول سطر")
    parser.add_argument("--shift", type=float, default=0.0, help="تقديم/تأخير التوقيت")
    parser.add_argument("--font", default="Arial")
    parser.add_argument("--size", type=int, default=22)
    parser.add_argument("--margin-v", type=int, default=48)
    args = parser.parse_args()

    video = Path(args.video)
    if not video.exists():
        raise SystemExit(f"الفيديو مش موجود: {video}")

    work = Path(tempfile.mkdtemp(prefix="subs_"))
    srt = Path(args.srt) if args.srt else work / "auto.srt"

    if not args.srt:
        print("١. توليد الترجمة من صوت الفيديو")
        call("Audio/transcribe.py", ["--in", str(video), "--out", str(srt)])

    print("\n٢. تنسيق الترجمة وحرقها")
    call("Video_Automation/subtitles.py", [
        "--srt", str(srt), "--out", str(work / "styled.srt"),
        "--wrap", str(args.wrap), "--shift", str(args.shift),
        "--burn", str(video), "--font", args.font,
        "--size", str(args.size), "--margin-v", str(args.margin_v),
    ])

    produced = (work / "styled.mp4")
    if produced.exists():
        target = Path(args.out)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(produced.read_bytes())
        print(f"\nتم: {target}")
    else:
        raise SystemExit("الحرق مكملش. راجع الرسائل فوق.")


if __name__ == "__main__":
    main()
