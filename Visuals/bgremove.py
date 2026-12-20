"""شيل خلفية الصور على دفعة كاملة (rembg).

أمثلة:
    python Visuals/bgremove.py --in 04-images --out 04-images/cutouts
    python Visuals/bgremove.py --in logo.png --out cutouts --model isnet-general-use
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from Video_Automation import ffmpeg_helpers as ff  # noqa: E402

EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def main() -> None:
    parser = argparse.ArgumentParser(description="شيل خلفية الصور.")
    parser.add_argument("--in", dest="src", required=True, help="ملف صورة أو فولدر")
    parser.add_argument("--out", required=True, help="فولدر الناتج")
    parser.add_argument("--model", default="u2net", help="اسم الموديل (u2net / isnet-general-use / birefnet)")
    args = parser.parse_args()

    exe = shutil.which("rembg")
    if not exe:
        raise SystemExit(
            "أداة rembg مش متثبتة.\n"
            "ثبّتها: python -m pip install \"rembg[cpu,cli]\"\n"
            "أول تشغيل هينزّل الموديل لوحده (حجمه حوالي ١٧٠ ميجا)."
        )

    src = Path(args.src)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if src.is_dir():
        files = [p for p in sorted(src.iterdir()) if p.suffix.lower() in EXTS]
    elif src.exists():
        files = [src]
    else:
        raise SystemExit(f"مش لاقي: {src}")
    if not files:
        raise SystemExit("مفيش صور في المكان ده.")

    for image in files:
        target = out_dir / f"{image.stem}.png"
        ff.run([exe, "i", "-m", args.model, str(image), str(target)], quiet=True)
        print(f"تم: {target}")

    print(f"\nعدد الصور: {len(files)}")


if __name__ == "__main__":
    main()
