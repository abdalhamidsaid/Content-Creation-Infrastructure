"""تجميع الفيديو النهائي: صور + فويس أوفر + (موسيقى) + (ترجمة) = فيديو واحد.

الأمر بيوزّع مدة الصوت على الصور بالتساوي، فالفيديو بيطلع بنفس طول الكلام
بالظبط، وكل صورة بتتحرك حركة بطيئة (zoom) عشان ميبقاش عرض شرائح ساكن.

أمثلة:
    python Video_Automation/assemble.py --images 04-images --audio 03-audio/voice_clean.wav \
        --srt 05-output/film.srt --out 05-output/film.mp4
    python Video_Automation/assemble.py --images 04-images --audio voice.wav \
        --out short.mp4 --size 1080x1920
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Video_Automation import ffmpeg_helpers as ff  # noqa: E402


def mix_music(voice: Path, music: Path, dst: Path, volume: float = 0.10) -> None:
    """يحط موسيقى خلفية تحت الكلام بمستوى هادي."""
    ffmpeg = ff.find("ffmpeg", "winget install Gyan.FFmpeg")
    ff.run([
        ffmpeg, "-hide_banner", "-y", "-i", voice, "-stream_loop", "-1", "-i", music,
        "-filter_complex",
        f"[1:a]volume={volume}[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
        "-map", "[a]", "-ar", "48000", "-ac", "2", dst,
    ], quiet=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="تجميع فيديو كامل من صور وصوت وترجمة.")
    parser.add_argument("--images", required=True, help="فولدر الصور (مرتبة بالأسماء)")
    parser.add_argument("--audio", required=True, help="ملف الفويس أوفر")
    parser.add_argument("--out", required=True, help="ملف الفيديو الناتج")
    parser.add_argument("--srt", default=None, help="ملف الترجمة (اختياري)")
    parser.add_argument("--music", default=None, help="موسيقى خلفية (اختياري)")
    parser.add_argument("--music-volume", type=float, default=0.10, help="مستوى الموسيقى (٠٫١ هادي)")
    parser.add_argument("--size", default="1920x1080", help="مقاس الفيديو (1080x1920 للشورت)")
    parser.add_argument("--fps", type=int, default=30, help="عدد الإطارات في الثانية")
    parser.add_argument("--seconds", type=float, default=None,
                        help="مدة كل صورة بالثواني (افتراضياً بتتحسب من طول الصوت)")
    parser.add_argument("--no-zoom", action="store_true", help="من غير حركة الصور")
    parser.add_argument("--keep-temp", action="store_true", help="يسيب ملفات الشغل المؤقتة")
    args = parser.parse_args()

    images = ff.list_images(args.images)
    audio = Path(args.audio)
    if not audio.exists():
        raise SystemExit(f"ملف الصوت مش موجود: {audio}")

    total = ff.duration(audio)
    per_image = args.seconds or total / len(images)
    print(f"الصور: {len(images)} — الصوت: {total:.1f} ثانية — كل صورة: {per_image:.2f} ثانية")

    work = Path(tempfile.mkdtemp(prefix="assemble_"))
    clips = []
    for i, image in enumerate(images, 1):
        clip = work / f"clip_{i:04d}.mp4"
        ff.image_clip(image, per_image, clip, size=args.size, fps=args.fps,
                      zoom=not args.no_zoom)
        clips.append(clip)
        print(f"  صورة {i}/{len(images)}: {image.name}")

    silent = work / "silent.mp4"
    ff.concat(clips, silent, workdir=work)

    voice = audio
    if args.music:
        mixed = work / "mixed.wav"
        print("بمزج الموسيقى مع الصوت...")
        mix_music(audio, Path(args.music), mixed, args.music_volume)
        voice = mixed

    with_audio = work / "with_audio.mp4"
    ff.mux_audio(silent, voice, with_audio)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.srt:
        print("بحرق الترجمة...")
        ff.burn_subtitles(with_audio, args.srt, out)
    else:
        shutil.copy(with_audio, out)

    if not args.keep_temp:
        shutil.rmtree(work, ignore_errors=True)
    print(f"\nتم: {out}  (المدة: {ff.duration(out):.1f} ثانية)")


if __name__ == "__main__":
    main()
