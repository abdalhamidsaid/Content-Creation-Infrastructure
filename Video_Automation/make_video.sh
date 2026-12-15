#!/usr/bin/env bash
# تجميع فيديو من صور + تعليق صوتي + ترجمة
# ===========================================
# بيبني فيديو 1080p: كل صورة بتظهر لمدة، والصوت بيشتغل معاها،
# والترجمة بتتحرق على الفيديو لو عندك ملف SRT.
#
# طريقة الاستخدام:
#     bash make_video.sh --images pics --audio voice.wav --out final.mp4
#     bash make_video.sh --images pics --audio voice.wav --srt subs.srt --out final.mp4
#     bash make_video.sh --images pics --audio voice.wav --seconds 6 --size 1920x1080 --fps 30
#
# الخيارات:
#     --images   مجلد الصور (jpg / png / webp)
#     --audio    ملف الصوت (wav أو mp3)
#     --srt      ملف الترجمة (اختياري) — بيتحرق على الفيديو
#     --out      اسم الفيديو الناتج (افتراضي final.mp4)
#     --seconds  مدة كل صورة بالثواني (لو مش محدد: بيوزّع مدة الصوت على عدد الصور)
#     --size     المقاس (افتراضي 1920x1080)
#     --fps      عدد الإطارات (افتراضي 30)
#     --font     خط الترجمة (افتراضي Noto Naskh Arabic)
#     --crf      جودة الضغط: 23 جودة عالية، 28 ملف أصغر (افتراضي 23)
#
# المتطلبات: FFmpeg (https://github.com/FFmpeg/FFmpeg) وخط عربي مثبّت على الجهاز.
# ملاحظة: FFmpeg بيستخدم libass للترجمة، وده بيتعامل مع العربي من اليمين لليسار صح.

set -euo pipefail

usage() {
  sed -n '3,26p' "$0"
}

IMAGES=""; AUDIO=""; SRT=""; OUT="final.mp4"; PER_IMAGE=""
SIZE="1920x1080"; FPS="30"; FONT="Noto Naskh Arabic"; CRF="23"

while [ $# -gt 0 ]; do
  case "$1" in
    --images) IMAGES="${2:-}"; shift 2 ;;
    --audio)  AUDIO="${2:-}";  shift 2 ;;
    --srt)    SRT="${2:-}";    shift 2 ;;
    --out)    OUT="${2:-}";    shift 2 ;;
    --seconds) PER_IMAGE="${2:-}"; shift 2 ;;
    --size)   SIZE="${2:-}";   shift 2 ;;
    --fps)    FPS="${2:-}";    shift 2 ;;
    --font)   FONT="${2:-}";   shift 2 ;;
    --crf)    CRF="${2:-}";    shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "خيار مش معروف: $1"; usage; exit 1 ;;
  esac
done

if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo "FFmpeg مش موجود. نزّله من https://ffmpeg.org وحط مجلد bin في الـ PATH."
  exit 1
fi

if [ -z "$IMAGES" ] || [ ! -d "$IMAGES" ]; then
  echo "مجلد الصور مش موجود. استخدم: --images <مجلد>"
  exit 1
fi

if [ -z "$AUDIO" ] || [ ! -f "$AUDIO" ]; then
  echo "ملف الصوت مش موجود. استخدم: --audio <ملف>"
  exit 1
fi

if [ -n "$SRT" ] && [ ! -f "$SRT" ]; then
  echo "ملف الترجمة مش موجود: $SRT"
  exit 1
fi

# مسار مطلق للمخرَج قبل ما ندخل المجلد المؤقت
case "$OUT" in
  /*) ;;
  *) OUT="$(pwd)/$OUT" ;;
esac

WIDTH="${SIZE%x*}"
HEIGHT="${SIZE#*x}"

TMPDIR_WORK="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_WORK"' EXIT

FILES=()
while IFS= read -r -d '' img; do
  FILES+=("$img")
done < <(find "$IMAGES" -maxdepth 1 -type f \
  \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) \
  -print0 | sort -z)
COUNT=${#FILES[@]}

if [ "$COUNT" -eq 0 ]; then
  echo "مفيش صور (jpg/png/webp) في المجلد: $IMAGES"
  exit 1
fi

if [ -z "$PER_IMAGE" ]; then
  DURATION="$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$AUDIO")"
  PER_IMAGE="$(awk -v d="$DURATION" -v n="$COUNT" 'BEGIN { printf "%.3f", d / n }')"
  echo "مدة الصوت: ${DURATION} ثانية على ${COUNT} صورة => ${PER_IMAGE} ثانية لكل صورة"
else
  echo "مدة كل صورة: ${PER_IMAGE} ثانية (${COUNT} صورة)"
fi

# بناء قائمة FFmpeg بمدة لكل صورة، وآخر صورة مكرّرة بدون مدة (شرط الـ concat)
: > "$TMPDIR_WORK/list.txt"
for img in "${FILES[@]}"; do
  printf "file '%s'\nduration %s\n" "$img" "$PER_IMAGE" >> "$TMPDIR_WORK/list.txt"
done
printf "file '%s'\n" "${FILES[$((COUNT - 1))]}" >> "$TMPDIR_WORK/list.txt"

VF="scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=decrease,pad=${WIDTH}:${HEIGHT}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=${FPS}"

if [ -n "$SRT" ]; then
  cp "$SRT" "$TMPDIR_WORK/subs.srt"
  VF="${VF},subtitles=subs.srt:force_style='FontName=${FONT},FontSize=22,Outline=2,MarginV=40,Alignment=2'"
  echo "الترجمة هتتحرق على الفيديو بخط: ${FONT}"
fi

echo "بجمّع الفيديو ..."
cd "$TMPDIR_WORK"
ffmpeg -hide_banner -y \
  -f concat -safe 0 -i list.txt \
  -i "$AUDIO" \
  -vf "$VF" \
  -c:v libx264 -preset medium -crf "$CRF" -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -shortest -movflags +faststart \
  "$OUT"

echo "تم. الفيديو جاهز في: $OUT"
