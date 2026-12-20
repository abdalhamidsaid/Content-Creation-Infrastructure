"""تنظيف صوت الفويس أوفر: شيل ضوضاء + قص الترددات الزايدة + تسوية المستوى.

أمثلة:
    python Audio/cleanup.py --in 03-audio/voice_raw.wav --out 03-audio/voice_clean.wav
    python Audio/cleanup.py --in raw.wav --out clean.wav --deepfilter
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Video_Automation import ffmpeg_helpers as ff  # noqa: E402


def deepfilter(src: Path, dst: Path) -> bool:
    """DeepFilterNet لو متثبت. بيرجع True لو اشتغل."""
    exe = shutil.which("deepFilter")
    if not exe:
        return False
    out_dir = Path(tempfile.mkdtemp(prefix="df_"))
    result = subprocess.run([exe, str(src), "-o", str(out_dir)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    produced = sorted(out_dir.glob("*.wav"))
    if result.returncode != 0 or not produced:
        print("DeepFilterNet موجود بس فشل، هنكمل بالتنظيف العادي.")
        return False
    shutil.move(str(produced[0]), dst)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="تنظيف صوت الكلام وتسوية مستواه.")
    parser.add_argument("--in", dest="src", required=True, help="ملف الصوت الأصلي")
    parser.add_argument("--out", required=True, help="ملف الصوت الناتج")
    parser.add_argument("--deepfilter", action="store_true",
                        help="يستخدم DeepFilterNet لو متثبت (أحسن شيل ضوضاء)")
    parser.add_argument("--no-denoise", action="store_true", help="من غير فلتر الضوضاء")
    parser.add_argument("--highpass", type=int, default=80, help="قص الترددات الواطية (هرتز)")
    parser.add_argument("--lowpass", type=int, default=13000, help="قص الترددات العالية (هرتز)")
    args = parser.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    if not src.exists():
        raise SystemExit(f"الملف مش موجود: {src}")
    out.parent.mkdir(parents=True, exist_ok=True)

    working = src
    if args.deepfilter:
        filtered = Path(tempfile.mkdtemp(prefix="df_in_")) / "filtered.wav"
        if deepfilter(src, filtered):
            print("اتشغّل DeepFilterNet.")
            working = filtered

    print(f"المدة قبل: {ff.duration(working):.1f} ثانية")
    ff.clean_audio(working, out, denoise=not args.no_denoise,
                   highpass=args.highpass, lowpass=args.lowpass)
    print(f"تم: {out}  (المدة بعد: {ff.duration(out):.1f} ثانية)")


if __name__ == "__main__":
    main()
