"""أوامر FFmpeg الجاهزة اللي كل المراحل بتستخدمها.

كل الدوال هنا بتشتغل بـ FFmpeg و FFprobe بس. لو مش متثبتين، البرنامج بيقولك
بصريح ويعطيك أمر التثبيت بدل ما يفشل بغموض.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VIDEO_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def find(binary: str, hint: str = "") -> str:
    path = shutil.which(binary)
    if not path:
        msg = f"مش لاقي '{binary}' على الجهاز."
        if hint:
            msg += f"\nثبّته كده: {hint}"
        msg += "\nوبعد التثبيت اقفل الترمنال وافتحه تاني."
        raise SystemExit(msg)
    return path


def run(cmd: list, quiet: bool = False) -> subprocess.CompletedProcess:
    """يشغّل أمر ويرجع النتيجة، ولو فشل يطبع آخر جزء من رسالة الخطأ."""
    cmd = [str(c) for c in cmd]
    if not quiet:
        print(">", " ".join(cmd))
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        sys.stderr.write((result.stderr or "")[-3000:])
        raise SystemExit(f"الأمر فشل: {cmd[0]} {cmd[1] if len(cmd) > 1 else ''}")
    return result


def duration(path: str | Path) -> float:
    """طول الملف بالثواني."""
    ffprobe = find("ffprobe", "winget install Gyan.FFmpeg")
    out = run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        quiet=True,
    ).stdout.strip()
    try:
        return float(out)
    except ValueError:
        raise SystemExit(f"مش قادر أقرا طول الملف: {path}")


def loudnorm(src: str | Path, dst: str | Path, target_i: float = -16.0,
             target_tp: float = -1.5, target_lra: float = 11.0) -> None:
    """تسوية مستوى الصوت على مرحلتين (قياس ثم تطبيق) — معيار يوتيوب.

    -16 LUFS مناسب للمحتوى اللي بيتشاف على الموبايل والكمبيوتر.
    """
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    measure_filter = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    probe = run([ffmpeg, "-hide_banner", "-nostats", "-i", src, "-af", measure_filter,
                 "-f", "null", "-"], quiet=True)
    block = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", probe.stderr, re.S)
    if not block:
        raise SystemExit("فشل قياس مستوى الصوت. اتأكد إن الملف فيه صوت فعلاً.")
    stats = json.loads(block[-1])
    apply_filter = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
        f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}:linear=true"
    )
    run([ffmpeg, "-hide_banner", "-y", "-i", src, "-af", apply_filter,
         "-ar", "48000", "-ac", "2", dst], quiet=True)


def clean_audio(src: str | Path, dst: str | Path, denoise: bool = True,
                highpass: int = 80, lowpass: int = 13000) -> None:
    """تنظيف صوت الكلام: قص الترددات الزايدة + شيل الضوضاء + تسوية المستوى."""
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    filters = [f"highpass=f={highpass}", f"lowpass=f={lowpass}"]
    if denoise:
        filters.append("afftdn=nf=-25")
    tmp = Path(tempfile.mkdtemp()) / "stage1.wav"
    run([ffmpeg, "-hide_banner", "-y", "-i", src, "-af", ",".join(filters),
         "-ar", "48000", "-ac", "2", tmp], quiet=True)
    loudnorm(tmp, dst)


def _sub_path_for_filter(path: str | Path) -> str:
    """FFmpeg على ويندوز محتاج مسار بشرطة مائلة، والنقطتين لازم تتكتب \\:"""
    p = str(Path(path).resolve()).replace("\\", "/")
    return p.replace(":", "\\:")


def burn_subtitles(video: str | Path, srt: str | Path, dst: str | Path,
                   font: str = "Arial", size: int = 22, margin_v: int = 48,
                   bold: bool = True, primary: str = "&H00FFFFFF",
                   outline_colour: str = "&H80000000", outline: int = 2) -> None:
    """يحرق الترجمة على الفيديو (تبقى جزء من الصورة، مش ملف منفصل)."""
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    style = (
        f"FontName={font},FontSize={size},PrimaryColour={primary}"
        f",OutlineColour={outline_colour},BorderStyle=1,Outline={outline},Shadow=0"
        f",Bold={-1 if bold else 0},MarginV={margin_v},Alignment=2"
    )
    vf = f"subtitles='{_sub_path_for_filter(srt)}':force_style='{style}'"
    run([ffmpeg, "-hide_banner", "-y", "-i", video, "-vf", vf,
         "-c:v", "libx264", "-crf", "20", "-preset", "medium",
         "-c:a", "copy", dst])


def list_images(folder: str | Path) -> list[Path]:
    files = [p for p in sorted(Path(folder).iterdir()) if p.suffix.lower() in VIDEO_EXTS]
    if not files:
        raise SystemExit(f"مفيش صور في الفولدر: {folder}")
    return files


def image_clip(image: str | Path, seconds: float, dst: str | Path,
               size: str = "1920x1080", fps: int = 30, zoom: bool = True) -> None:
    """يحوّل صورة ثابتة لمقطع فيديو بحركة بطيئة (Ken Burns)."""
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    w, h = size.lower().split("x")
    frames = max(2, int(seconds * fps))
    base = (
        f"scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h}"
    )
    if zoom:
        motion = (
            f",zoompan=z='min(zoom+0.0008,1.12)':d={frames}"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={w}x{h}:fps={fps}"
        )
    else:
        motion = f",fps={fps}"
    run([ffmpeg, "-hide_banner", "-y", "-loop", "1", "-i", image,
         "-t", f"{seconds:.3f}", "-vf", base + motion + ",format=yuv420p",
         "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", dst], quiet=True)


def concat(clips: list[Path], dst: str | Path, workdir: str | Path | None = None) -> None:
    """يلزق مقاطع بنفس المواصفات ورا بعض."""
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    workdir = Path(workdir or Path(dst).parent)
    list_file = workdir / "_concat_list.txt"
    with open(list_file, "w", encoding="utf-8") as fh:
        for clip in clips:
            fh.write(f"file '{Path(clip).resolve().as_posix()}'\n")
    run([ffmpeg, "-hide_banner", "-y", "-f", "concat", "-safe", "0",
         "-i", list_file, "-c", "copy", dst], quiet=True)
    list_file.unlink(missing_ok=True)


def mux_audio(video: str | Path, audio: str | Path, dst: str | Path) -> None:
    """يحط الصوت على الفيديو. لو الصوت أطول من الفيديو، الفيديو بيتمدد."""
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    run([ffmpeg, "-hide_banner", "-y", "-i", video, "-i", audio,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-shortest", dst], quiet=True)


def make_silence(seconds: float, dst: str | Path, sample_rate: int = 48000) -> None:
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    run([ffmpeg, "-hide_banner", "-y", "-f", "lavfi",
         "-i", f"anullsrc=r={sample_rate}:cl=stereo", "-t", f"{seconds:.3f}", dst],
        quiet=True)


def to_wav(src: str | Path, dst: str | Path, sample_rate: int = 48000,
           channels: int = 1) -> None:
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    run([ffmpeg, "-hide_banner", "-y", "-i", src, "-ar", str(sample_rate),
         "-ac", str(channels), dst], quiet=True)


def make_short(video: str | Path, dst: str | Path, size: str = "1080x1920") -> None:
    """يجهّز نسخة عمودية للشورت: يقص من النص ويحط خلفية سوداء لو الفيديو عريض."""
    ffmpeg = find("ffmpeg", "winget install Gyan.FFmpeg")
    w, h = size.lower().split("x")
    vf = (
        f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
        f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"
    )
    run([ffmpeg, "-hide_banner", "-y", "-i", video, "-vf", vf,
         "-c:v", "libx264", "-crf", "20", "-preset", "medium",
         "-c:a", "copy", dst], quiet=True)
