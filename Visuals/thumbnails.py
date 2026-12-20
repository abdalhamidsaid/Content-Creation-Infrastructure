"""توليد صور مصغرة (Thumbnails) جاهزة من صور المشروع + عناوين.

بيشتغل على دفعة كاملة: تحط فولدر صور وملف فيه عنوان في كل سطر، وهو يطلع
صورة مصغرة لكل واحدة، بنص كبير وحدود غامقة تبان على الموبايل.

أمثلة:
    python Visuals/thumbnails.py --images 04-images --titles titles.txt --out 06-thumbnails
    python Visuals/thumbnails.py --images a.png,b.png --titles titles.txt --out out --vertical
"""

from __future__ import annotations

import argparse
import sys
import textwrap
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont
except ImportError:
    raise SystemExit("محتاج مكتبة Pillow.\nثبّتها: python -m pip install pillow")

FONT_CANDIDATES = [
    "C:/Windows/Fonts/impact.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]


def load_font(size: int):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """يملا المقاس المطلوب مع قص الزيادة، من غير ما يمدد الصورة."""
    target_w, target_h = size
    ratio = max(target_w / image.width, target_h / image.height)
    resized = image.resize((int(image.width * ratio) + 1, int(image.height * ratio) + 1),
                           Image.LANCZOS)
    left = (resized.width - target_w) // 2
    top = (resized.height - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def darken_bottom(image: Image.Image, strength: float = 0.75) -> Image.Image:
    """تظليل تدريجي من تحت لفوق عشان النص يبان مهما كانت الصورة فاتحة."""
    width, height = image.size
    overlay = Image.new("L", (1, height))
    for y in range(height):
        ratio = y / max(1, height - 1)
        overlay.putpixel((0, y), int(255 * strength * (ratio ** 1.5)))
    mask = overlay.resize((width, height))
    black = Image.new("RGB", image.size, (0, 0, 0))
    return Image.composite(black, image, mask)


def wrap_to_width(draw, text: str, font, max_width: int) -> list[str]:
    """يقسّم النص لسطور بحيث كل سطر يدخل في العرض المتاح."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        width = draw.textbbox((0, 0), candidate, font=font)[2]
        if width <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_title(image: Image.Image, title: str, vertical: bool) -> Image.Image:
    """يكتب العنوان بأكبر حجم ممكن على ٣ سطور بالكتير، بحدود غامقة."""
    draw = ImageDraw.Draw(image)
    width, height = image.size
    base = int(height * (0.095 if not vertical else 0.062))
    max_width = int(width * 0.88)

    chosen_font, chosen_lines = None, None
    size = base
    while size >= int(base * 0.45):
        font = load_font(size)
        lines = wrap_to_width(draw, title, font, max_width)
        if len(lines) <= 3:
            chosen_font, chosen_lines = font, lines
            break
        size -= 4
    if chosen_font is None:
        chosen_font = load_font(int(base * 0.45))
        chosen_lines = wrap_to_width(draw, title, chosen_font, max_width)[:3]

    line_height = int(size * 1.18)
    total_height = line_height * len(chosen_lines)
    y = height - total_height - int(height * 0.08)
    for line in chosen_lines:
        box = draw.textbbox((0, 0), line, font=chosen_font)
        x = (width - (box[2] - box[0])) // 2
        draw.text((x, y), line, font=chosen_font, fill=(255, 255, 255),
                  stroke_width=max(3, size // 12), stroke_fill=(0, 0, 0))
        y += line_height
    return image


def build(source: Path, title: str, out: Path, size: tuple[int, int], vertical: bool) -> Path:
    with Image.open(source) as raw:
        image = raw.convert("RGB")
    image = cover(image, size)
    image = ImageEnhance.Color(image).enhance(1.15)
    image = ImageEnhance.Contrast(image).enhance(1.08)
    image = darken_bottom(image)
    image = draw_title(image, title, vertical)
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, quality=92)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="توليد صور مصغرة بعناوين.")
    parser.add_argument("--images", required=True, help="فولدر صور أو ملفات مفصولة بفاصلة")
    parser.add_argument("--titles", required=True, help="ملف فيه عنوان في كل سطر")
    parser.add_argument("--out", required=True, help="فولدر الناتج")
    parser.add_argument("--vertical", action="store_true", help="مقاس الشورت 1080x1920")
    args = parser.parse_args()

    images = []
    for part in args.images.split(","):
        path = Path(part.strip())
        if path.is_dir():
            images.extend(sorted(p for p in path.iterdir()
                                 if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}))
        elif path.exists():
            images.append(path)
    if not images:
        raise SystemExit("مفيش صور. اتأكد من مسار الصور.")

    titles = [line.strip() for line in Path(args.titles).read_text(encoding="utf-8").splitlines()
              if line.strip()]
    if not titles:
        raise SystemExit("ملف العناوين فاضي.")

    size = (1080, 1920) if args.vertical else (1280, 720)
    out_dir = Path(args.out)
    for i, image in enumerate(images):
        title = titles[i % len(titles)]
        name = f"thumb_{i + 1:02d}_{image.stem}.jpg"
        result = build(image, title, out_dir / name, size, args.vertical)
        print(f"تم: {result}  ←  {title}")

    print(f"\nعدد الصور المصغرة: {len(images)}")


if __name__ == "__main__":
    main()
