"""تحويل السكريبت لقائمة أوصاف صور (Prompts) جاهزة للتوليد.

المخرج: ملف prompts.md فيه وصف لكل مشهد جاهز تنسخه في ComfyUI أو Fooocus،
وملف shots.csv فيه ترتيب المشاهد ومدة كل واحد بالثواني.

أمثلة:
    python Visuals/image_prompts.py --script 02-script/script.md --out 04-images/prompts.md
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

WORDS_PER_MINUTE = 150
DEFAULT_STYLE = ("cinematic photograph, realistic, dramatic natural lighting, "
                 "historical accuracy, high detail, 16:9")


def split_scenes(text: str) -> list[str]:
    """يقسّم السكريبت لمشاهد: كل عنوان أو فقرة كبيرة = مشهد."""
    blocks = re.split(r"\n(?=#{1,6}\s)|\n\s*\n", text)
    scenes = []
    for block in blocks:
        clean = re.sub(r"#{1,6}\s*", "", block).strip()
        lines = [ln.strip() for ln in clean.splitlines() if ln.strip()]
        # عنوان قصير في أول الفقرة مش وصف صورة، فبيتشال
        if len(lines) > 1 and len(lines[0].split()) < 6:
            lines = lines[1:]
        clean = " ".join(lines)
        if len(clean.split()) < 8:
            continue
        scenes.append(clean)
    return scenes


def main() -> None:
    parser = argparse.ArgumentParser(description="توليد أوصاف الصور من السكريبت.")
    parser.add_argument("--script", required=True, help="ملف السكريبت")
    parser.add_argument("--out", required=True, help="ملف prompts.md الناتج")
    parser.add_argument("--style", default=DEFAULT_STYLE, help="الستايل اللي بيتضاف لكل وصف")
    parser.add_argument("--no-style", action="store_true", help="من غير إضافة ستايل")
    args = parser.parse_args()

    text = Path(args.script).read_text(encoding="utf-8")
    scenes = split_scenes(text)
    if not scenes:
        raise SystemExit("مفيش مشاهد. اتأكد إن السكريبت فيه فقرات أو عناوين.")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    csv_path = out.with_suffix(".csv")

    with open(out, "w", encoding="utf-8") as md, open(csv_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["scene", "seconds", "prompt"])
        md.write("# أوصاف الصور (Prompts)\n\n")
        md.write("كل وصف جاهز تنسخه في ComfyUI أو Fooocus. المدة محسوبة على ١٥٠ كلمة في الدقيقة.\n\n")
        for i, scene in enumerate(scenes, 1):
            words = len(scene.split())
            seconds = round(words / WORDS_PER_MINUTE * 60, 1)
            first_sentence = re.split(r"(?<=[.!?])\s", scene)[0]
            prompt = first_sentence.strip()
            if not args.no_style:
                prompt = f"{prompt} — {args.style}"
            writer.writerow([i, seconds, prompt])
            md.write(f"## مشهد {i} — {seconds} ثانية\n\n```\n{prompt}\n```\n\n")
    print(f"تم: {out}\nوجدول: {csv_path}\nعدد المشاهد: {len(scenes)}")


if __name__ == "__main__":
    main()
