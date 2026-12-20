"""تعديل الترجمة وحرقها على الفيديو.

أمثلة:
    python Video_Automation/subtitles.py --srt film.srt --wrap 42 --out film_wrapped.srt
    python Video_Automation/subtitles.py --srt film.srt --shift -0.4 --out film_synced.srt
    python Video_Automation/subtitles.py --srt film.srt --burn film.mp4 --out film_subbed.mp4
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Video_Automation import ffmpeg_helpers as ff  # noqa: E402

TIME_LINE = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})")


def parse_srt(path: Path) -> list[dict]:
    blocks = re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip())
    cues = []
    for block in blocks:
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        match = TIME_LINE.search(block)
        if not match:
            continue
        start = int(match.group(1)) * 3600 + int(match.group(2)) * 60 + int(match.group(3)) + int(match.group(4)) / 1000
        end = int(match.group(5)) * 3600 + int(match.group(6)) * 60 + int(match.group(7)) + int(match.group(8)) / 1000
        # أول سطر رقم الجملة، وتاني سطر التوقيت، والباقي هو الكلام نفسه
        idx = 0
        if idx < len(lines) and lines[idx].strip().isdigit():
            idx += 1
        if idx < len(lines) and TIME_LINE.search(lines[idx]):
            idx += 1
        text_lines = lines[idx:]
        if not text_lines:
            continue
        cues.append({"start": start, "end": end, "text": " ".join(t.strip() for t in text_lines)})
    return cues


def fmt_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap_cues(cues: list[dict], max_chars: int) -> list[dict]:
    """يقسّم السطر الطويل لسطرين بالعدل، ويوزّع التوقيت بنسبة عدد الحروف."""
    out = []
    for cue in cues:
        words = cue["text"].split()
        if len(cue["text"]) <= max_chars or len(words) < 3:
            out.append(cue)
            continue
        mid = len(words) // 2
        first, second = " ".join(words[:mid]), " ".join(words[mid:])
        total = len(first) + len(second) or 1
        split_at = cue["start"] + (cue["end"] - cue["start"]) * (len(first) / total)
        out.append({"start": cue["start"], "end": split_at, "text": first})
        out.append({"start": split_at, "end": cue["end"], "text": second})
    return out


def write_srt(cues: list[dict], path: Path) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        for i, cue in enumerate(cues, 1):
            fh.write(f"{i}\n{fmt_time(cue['start'])} --> {fmt_time(cue['end'])}\n{cue['text']}\n\n")


def write_vtt(cues: list[dict], path: Path) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("WEBVTT\n\n")
        for cue in cues:
            fh.write(f"{fmt_time(cue['start']).replace(',', '.')} --> "
                     f"{fmt_time(cue['end']).replace(',', '.')}\n{cue['text']}\n\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="تعديل الترجمة وحرقها على الفيديو.")
    parser.add_argument("--srt", required=True, help="ملف الترجمة")
    parser.add_argument("--out", required=True, help="ملف الناتج")
    parser.add_argument("--wrap", type=int, default=0, help="أقصى طول سطر (٤٢ مناسب)")
    parser.add_argument("--shift", type=float, default=0.0, help="تأخير أو تقديم التوقيت بالثواني")
    parser.add_argument("--to-vtt", action="store_true", help="تحويل لصيغة VTT بدل SRT")
    parser.add_argument("--burn", default=None, help="فيديو تحرق الترجمة عليه")
    parser.add_argument("--font", default="Arial", help="اسم الخط")
    parser.add_argument("--size", type=int, default=22, help="حجم الخط")
    parser.add_argument("--margin-v", type=int, default=48, help="المسافة من تحت")
    args = parser.parse_args()

    srt_path = Path(args.srt)
    if not srt_path.exists():
        raise SystemExit(f"ملف الترجمة مش موجود: {srt_path}")

    cues = parse_srt(srt_path)
    if not cues:
        raise SystemExit("مفيش جمل في ملف الترجمة. اتأكد إن الملف بصيغة SRT.")
    print(f"عدد الجمل: {len(cues)}")

    if args.shift:
        for cue in cues:
            cue["start"] += args.shift
            cue["end"] += args.shift
    if args.wrap:
        cues = wrap_cues(cues, args.wrap)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.to_vtt:
        write_vtt(cues, out)
    else:
        write_srt(cues, out)
    print(f"تم: {out}")

    if args.burn:
        target = out.with_suffix(".srt")
        if target != out:
            write_srt(cues, target)
        print("بحرق الترجمة على الفيديو...")
        ff.burn_subtitles(args.burn, target, out.with_suffix(".mp4"),
                          font=args.font, size=args.size, margin_v=args.margin_v)
        print(f"تم: {out.with_suffix('.mp4')}")


if __name__ == "__main__":
    main()
