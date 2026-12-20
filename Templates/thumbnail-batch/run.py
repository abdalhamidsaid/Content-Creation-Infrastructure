"""قالب الصور المصغرة: دفعة كاملة بأمر واحد.

مثال:
    python Templates/thumbnail-batch/run.py --images 04-images --titles 06-thumbnails/titles.txt --out 06-thumbnails
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable


def main() -> None:
    parser = argparse.ArgumentParser(description="صور مصغرة بعناوين.")
    parser.add_argument("--images", required=True)
    parser.add_argument("--titles", required=True, help="ملف فيه عنوان في كل سطر")
    parser.add_argument("--out", required=True)
    parser.add_argument("--vertical", action="store_true", help="مقاس الشورت")
    args = parser.parse_args()

    cmd = [PY, str(ROOT / "Visuals/thumbnails.py"),
           "--images", args.images, "--titles", args.titles, "--out", args.out]
    if args.vertical:
        cmd.append("--vertical")
    result = subprocess.run(cmd)
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
