"""تحويل السكريبت لصوت (فويس أوفر) — أداة واحدة بأكتر من محرك.

المبدأ: النص بيتقسّم لجمل، كل جملة بتتعمل لوحدها، وبعدين بيتلزقوا في ملف واحد.
لو جملة طلعت غلط، تعدّلها لوحدها بدل ما تعيد الفيلم كله.

أمثلة:
    python Audio/tts.py --text-file 02-script/script.md --out 03-audio/voice_raw.wav
    python Audio/tts.py --text "نص قصير للتجربة" --out test.wav --backend edge
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Video_Automation import ffmpeg_helpers as ff  # noqa: E402

SENTENCE_END = re.compile(r"(?<=[.!?…؟])\s+")
MARKDOWN = re.compile(r"^(#{1,6}\s*|[-*]\s*|\d+\.\s*|>\s*)")


def clean_text(raw: str) -> str:
    """يشيل علامات الماركداون والعناوين، ويسيب الكلام اللي بيتقال بس."""
    lines = []
    for line in raw.splitlines():
        line = MARKDOWN.sub("", line.strip())
        line = line.replace("**", "").replace("__", "").replace("`", "")
        if line and not line.startswith("<!--"):
            lines.append(line)
    return "\n".join(lines)


def split_sentences(text: str, max_chars: int = 280) -> list[str]:
    sentences: list[str] = []
    for paragraph in text.splitlines():
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        for part in SENTENCE_END.split(paragraph):
            part = part.strip()
            while len(part) > max_chars:
                cut = part.rfind(" ", 0, max_chars)
                cut = cut if cut > 40 else max_chars
                sentences.append(part[:cut].strip())
                part = part[cut:].strip()
            if part:
                sentences.append(part)
    return sentences


def synth_piper(text: str, dst: Path, voice: str, voice_dir: str | None) -> None:
    cmd = [sys.executable, "-m", "piper_tts", "-m", voice, "-f", str(dst)]
    if voice_dir:
        cmd += ["--data-dir", voice_dir]
    cmd += ["--", text]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        sys.stderr.write((result.stderr or "")[-1500:])
        raise SystemExit(
            "محرك Piper مش شغال.\n"
            "ثبّته: python -m pip install piper-tts\n"
            "ونزّل صوت: python -m piper_tts.download_voices en_US-lessac-medium"
        )


def synth_edge(text: str, dst: Path, voice: str) -> None:
    cmd = ["edge-tts", "--voice", voice, "--text", text, "--write-media", str(dst)]
    try:
        ff.run(cmd, quiet=True)
    except SystemExit:
        raise SystemExit(
            "محرك edge-tts مش شغال.\n"
            "ثبّته: python -m pip install edge-tts\n"
            "وشوف الأصوات: edge-tts --list-voices"
        )


def synth_kokoro(text: str, dst: Path, voice: str) -> None:
    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError:
        raise SystemExit("محرك Kokoro مش متثبت.\nثبّته: python -m pip install kokoro soundfile")
    lang = "a" if voice.startswith("a") else "b"
    pipeline = KPipeline(lang_code=lang)
    chunks = [audio for _, _, audio in pipeline(text, voice=voice, speed=1.0)]
    if not chunks:
        raise SystemExit("Kokoro مرجّعش صوت.")
    sf.write(str(dst), np.concatenate(chunks), 24000)


def synthesize(text: str, out_path: Path, backend: str, voice: str,
               voice_dir: str | None, silence: float) -> None:
    sentences = split_sentences(clean_text(text))
    if not sentences:
        raise SystemExit("مفيش نص أتحوّل لصوت. اتأكد إن ملف السكريبت فيه كلام.")

    work = Path(tempfile.mkdtemp(prefix="tts_"))
    pieces: list[Path] = []
    gap = work / "gap.wav"
    if silence > 0:
        ff.make_silence(silence, gap)

    print(f"عدد الجمل: {len(sentences)} — المحرك: {backend}")
    for i, sentence in enumerate(sentences, 1):
        raw = work / f"raw_{i:04d}"
        wav = work / f"chunk_{i:04d}.wav"
        if backend == "piper":
            synth_piper(sentence, raw.with_suffix(".wav"), voice, voice_dir)
            src = raw.with_suffix(".wav")
        elif backend == "edge":
            synth_edge(sentence, raw.with_suffix(".mp3"), voice)
            src = raw.with_suffix(".mp3")
        elif backend == "kokoro":
            synth_kokoro(sentence, raw.with_suffix(".wav"), voice)
            src = raw.with_suffix(".wav")
        else:
            raise SystemExit(f"محرك غير معروف: {backend}")
        ff.to_wav(src, wav, sample_rate=48000, channels=1)
        pieces.append(wav)
        if silence > 0 and i < len(sentences):
            pieces.append(gap)
        print(f"  [{i}/{len(sentences)}] {sentence[:60]}...")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    ff.concat(pieces, out_path, workdir=work)
    print(f"\nتم: {out_path}  (المدة: {ff.duration(out_path):.1f} ثانية)")


def main() -> None:
    parser = argparse.ArgumentParser(description="تحويل نص لكلام بصوت طبيعي.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text-file", help="ملف السكريبت النصي")
    source.add_argument("--text", help="نص مباشر قصير")
    parser.add_argument("--out", required=True, help="ملف الصوت الناتج (wav)")
    parser.add_argument("--backend", default="piper", choices=["piper", "edge", "kokoro"])
    parser.add_argument("--voice", default="en_US-lessac-medium", help="اسم الصوت")
    parser.add_argument("--voice-dir", default=None, help="فولدر الأصوات لو مش في المكان الافتراضي")
    parser.add_argument("--silence", type=float, default=0.25, help="صمت بين الجمل بالثواني")
    args = parser.parse_args()

    text = args.text if args.text else Path(args.text_file).read_text(encoding="utf-8")
    synthesize(text, Path(args.out), args.backend, args.voice, args.voice_dir, args.silence)


if __name__ == "__main__":
    main()
