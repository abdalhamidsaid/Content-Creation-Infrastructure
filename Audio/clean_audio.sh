#!/usr/bin/env bash
# تنظيف الصوت قبل المونتاج
# ============================
# بيشيل الترددات الواطية (دوشة الميكروفون)، ويقصّ الأزيز العالي،
# وبيقلل ضوضاء الخلفية، وبيظبط مستوى الصوت على -16 LUFS المناسب ليوتيوب.
#
# طريقة الاستخدام:
#     bash clean_audio.sh voice.wav voice_clean.wav
#
# المتطلبات: FFmpeg مثبّت وفي الـ PATH (https://github.com/FFmpeg/FFmpeg)
#
# لو عايز صوت ستيريو بدل مونو، غيّر -ac 1 لـ -ac 2 في آخر سطر.

set -euo pipefail

IN="${1:-}"
OUT="${2:-}"

if [ -z "$IN" ] || [ -z "$OUT" ]; then
  echo "الاستخدام: bash clean_audio.sh <ملف_الصوت_الداخل> <ملف_الصوت_الخارج>"
  exit 1
fi

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "FFmpeg مش موجود. نزّله من https://ffmpeg.org وحط مجلد bin في الـ PATH."
  exit 1
fi

if [ ! -f "$IN" ]; then
  echo "الملف مش موجود: $IN"
  exit 1
fi

echo "بنظّف الصوت: $IN  ->  $OUT"

ffmpeg -hide_banner -y -i "$IN" \
  -af "highpass=f=80,lowpass=f=12000,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11" \
  -ar 48000 -ac 1 -c:a pcm_s16le "$OUT"

echo "تم. الصوت النظيف في: $OUT"
echo "الخطوة اللي بعدها: bash ../Video_Automation/make_video.sh --images pics --audio $OUT"
