"""تحويل الصوت لكلام مكتوب + ملف ترجمة SRT بتوقيت دقيق.

أمثلة:
    python Audio/transcribe.py --in 03-audio/voice_clean.wav --out 05-output/film.srt
    python Audio/transcribe.py --in voice.wav --out film.srt --backend faster-whisper --model medium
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


def _fmt(seconds: float) -> str:
    if seconds < 0:
        seconds = 0
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def backend_available(name: str) -> bool:
    if name == "whisper":
        return shutil.which("whisper") is not None
    if name == "whisperx":
        return shutil.which("whisperx") is not None
    if name == "whisper.cpp":
        return shutil.which("whisper-cli") is not None or shutil.which("main") is not None
    if name == "faster-whisper":
        try:
            import faster_whisper  # noqa: F401
            return True
        except ImportError:
            return False
    return False


def pick_backend(requested: str) -> str:
    order = ["faster-whisper", "whisper", "whisperx", "whisper.cpp"]
    if requested != "auto":
        if not backend_available(requested):
            raise SystemExit(
                f"المحرك '{requested}' مش متثبت.\n"
                "faster-whisper: python -m pip install faster-whisper\n"
                "whisper: python -m pip install -U openai-whisper\n"
                "whisperx: python -m pip install whisperx"
            )
        return requested
    for candidate in order:
        if backend_available(candidate):
            return candidate
    raise SystemExit(
        "مفيش أي محرك تفريغ متثبت.\n"
        "أسهل واحد: python -m pip install faster-whisper"
    )


def run_whisper(src: Path, work: Path, model: str, language: str | None) -> Path:
    cmd = ["whisper", str(src), "--model", model, "--output_format", "srt",
           "--output_dir", str(work)]
    if language:
        cmd += ["--language", language]
    ff.run(cmd)
    produced = sorted(work.glob("*.srt"))
    if not produced:
        raise SystemExit("whisper خلص من غير ما يطلع ملف ترجمة.")
    return produced[0]


def run_whisperx(src: Path, work: Path, model: str, language: str | None) -> Path:
    cmd = ["whisperx", str(src), "--model", model, "--output_dir", str(work)]
    if language:
        cmd += ["--language", language]
    ff.run(cmd)
    produced = sorted(work.glob("*.srt"))
    if not produced:
        raise SystemExit("whisperx خلص من غير ما يطلع ملف ترجمة.")
    return produced[0]


def run_faster_whisper(src: Path, work: Path, model: str, language: str | None) -> Path:
    from faster_whisper import WhisperModel

    engine = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = engine.transcribe(str(src), language=language, vad_filter=True)
    out = work / "faster.srt"
    count = 0
    with open(out, "w", encoding="utf-8") as fh:
        for i, seg in enumerate(segments, 1):
            count += 1
            fh.write(f"{i}\n{_fmt(seg.start)} --> {_fmt(seg.end)}\n{seg.text.strip()}\n\n")
    print(f"اللغة المكتشفة: {info.language} — عدد المقاطع: {count}")
    return out


def run_whisper_cpp(src: Path, work: Path, model: str, language: str | None,
                    model_path: str | None) -> Path:
    exe = shutil.which("whisper-cli") or shutil.which("main")
    if not model_path:
        raise SystemExit(
            "whisper.cpp محتاج مسار الموديل.\n"
            "مثال: --model-path models/ggml-medium.bin"
        )
    out_base = work / "cpp"
    cmd = [exe, "-m", model_path, "-f", str(src), "-osrt", "-of", str(out_base)]
    if language:
        cmd += ["-l", language]
    ff.run(cmd)
    produced = sorted(work.glob("cpp*.srt"))
    if not produced:
        raise SystemExit("whisper.cpp خلص من غير ما يطلع ملف ترجمة.")
    return produced[0]


def main() -> None:
    parser = argparse.ArgumentParser(description="تفريغ الصوت لترجمة SRT.")
    parser.add_argument("--in", dest="src", required=True, help="ملف الصوت أو الفيديو")
    parser.add_argument("--out", required=True, help="مسار ملف الـ SRT الناتج")
    parser.add_argument("--backend", default="auto",
                        choices=["auto", "faster-whisper", "whisper", "whisperx", "whisper.cpp"])
    parser.add_argument("--model", default="medium", help="حجم الموديل: tiny/base/small/medium/large-v3")
    parser.add_argument("--language", default="en", help="لغة الكلام (en / ar / auto)")
    parser.add_argument("--model-path", default=None, help="مسار الموديل لمحرك whisper.cpp")
    args = parser.parse_args()

    src = Path(args.src)
    if not src.exists():
        raise SystemExit(f"الملف مش موجود: {src}")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    language = None if args.language == "auto" else args.language

    backend = pick_backend(args.backend)
    print(f"المحرك: {backend} — الموديل: {args.model} — المدة: {ff.duration(src):.1f} ثانية")

    work = Path(tempfile.mkdtemp(prefix="asr_"))
    if backend == "whisper":
        srt = run_whisper(src, work, args.model, language)
    elif backend == "whisperx":
        srt = run_whisperx(src, work, args.model, language)
    elif backend == "faster-whisper":
        srt = run_faster_whisper(src, work, args.model, language)
    else:
        srt = run_whisper_cpp(src, work, args.model, language, args.model_path)

    shutil.copy(srt, out)
    plain = out.with_suffix(".txt")
    lines = [ln.strip() for ln in srt.read_text(encoding="utf-8").splitlines()]
    text = [ln for ln in lines if ln and not ln.isdigit() and "-->" not in ln]
    plain.write_text("\n".join(text), encoding="utf-8")
    print(f"تم: {out}\nونص عادي: {plain}")


if __name__ == "__main__":
    main()
