"""تجميع مصادر البحث في ملف واحد نضيف.

بياخد رابط صفحة، أو فيديو يوتيوب، أو ملف PDF، ويطلعلك نص نضيف تقدر تقرا منه
أو تديه للموديل، ومعاه سطر المصدر عشان ترجعله وقت المراجعة.

أمثلة:
    python Scripts/research.py --url "https://example.com/article" --out 01-research/sources.md
    python Scripts/research.py --youtube "https://youtube.com/watch?v=..." --out 01-research/video.md
    python Scripts/research.py --file report.pdf --out 01-research/report.md
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SKIP_TAGS = {"script", "style", "nav", "footer", "header", "noscript", "form"}


class PageText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data.strip())

    def text(self) -> str:
        joined = "\n".join(self.parts)
        return re.sub(r"\n{3,}", "\n\n", joined)


def fetch_url(url: str) -> str:
    """بيفضّل Crawl4AI لو متثبت، وإلا بيستخدم بايثون نفسه."""
    if shutil.which("crwl"):
        result = subprocess.run(["crwl", url, "-o", "markdown"], capture_output=True,
                                text=True, encoding="utf-8", errors="replace")
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research)"})
    with urllib.request.urlopen(request, timeout=45) as response:
        raw = response.read().decode("utf-8", errors="replace")
    parser = PageText()
    parser.feed(raw)
    return parser.text()


def fetch_youtube(url: str) -> str:
    if not shutil.which("yt-dlp"):
        raise SystemExit("محتاج yt-dlp.\nثبّته: python -m pip install -U \"yt-dlp[default]\"")
    work = Path(tempfile.mkdtemp(prefix="yt_"))
    subprocess.run(["yt-dlp", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,ar.*",
                    "--skip-download", "-o", str(work / "%(id)s.%(ext)s"), url],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
    subs = sorted(list(work.glob("*.vtt")) + list(work.glob("*.srt")))
    if not subs:
        raise SystemExit("مفيش ترجمة متاحة للفيديو ده. جرّب فيديو تاني أو نزّل الصوت وفرّغه بـ Audio/transcribe.py")
    raw = subs[0].read_text(encoding="utf-8", errors="replace")
    lines = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith(("WEBVTT", "NOTE", "Kind:", "Language:")):
            continue
        if "-->" in line or line.isdigit():
            continue
        if line.startswith(("align:", "position:")):
            continue
        if line not in lines[-1:]:
            lines.append(line)
    return "\n".join(lines)


def fetch_file(path: Path) -> str:
    if shutil.which("markitdown"):
        result = subprocess.run(["markitdown", str(path)], capture_output=True,
                                text=True, encoding="utf-8", errors="replace")
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout
    if path.suffix.lower() in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="replace")
    raise SystemExit(
        "مش قادر أقرا الملف ده.\n"
        "ثبّت MarkItDown: python -m pip install \"markitdown[all]\"\n"
        "أو حوّل الملف لنص بنفسك."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="تجميع مصادر البحث في ملف.")
    parser.add_argument("--url", action="append", default=[], help="رابط صفحة (يتكرر)")
    parser.add_argument("--youtube", action="append", default=[], help="رابط فيديو يوتيوب")
    parser.add_argument("--file", action="append", default=[], help="ملف PDF أو Word أو نص")
    parser.add_argument("--out", required=True, help="ملف المخرجات")
    parser.add_argument("--title", default=None, help="عنوان الملف")
    args = parser.parse_args()

    if not (args.url or args.youtube or args.file):
        raise SystemExit("محتاج مصدر واحد على الأقل: --url أو --youtube أو --file")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    chunks = [f"# {args.title or 'مصادر البحث'}\n"]

    for url in args.url:
        print(f"بجيب: {url}")
        body = fetch_url(url)
        chunks.append(f"## المصدر: {url}\n\n{body}\n")

    for url in args.youtube:
        print(f"بجيب ترجمة الفيديو: {url}")
        body = fetch_youtube(url)
        chunks.append(f"## المصدر (فيديو): {url}\n\n{body}\n")

    for item in args.file:
        path = Path(item)
        if not path.exists():
            raise SystemExit(f"الملف مش موجود: {path}")
        print(f"بقرا: {path}")
        chunks.append(f"## المصدر (ملف): {path.name}\n\n{fetch_file(path)}\n")

    out.write_text("\n".join(chunks), encoding="utf-8")
    print(f"\nتم: {out}  ({len(''.join(chunks).split())} كلمة)")


if __name__ == "__main__":
    main()
