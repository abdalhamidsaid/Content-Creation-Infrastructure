# قالب: فيلم طويل كامل

من السكريبت لفيديو نهائي بترجمة محروقة، بأمر واحد.

## الأمر

```
python Templates/narrated-film/run.py --script 02-script/script.md --images 04-images --out-dir Output/my-film
```

## الخطوات اللي بيمشيها

| # | الخطوة | الأداة | المخرج |
|---|---|---|---|
| ١ | تحويل السكريبت لصوت | Piper | `03-audio/voice_raw.wav` |
| ٢ | تنظيف الصوت وتسويته | FFmpeg | `03-audio/voice_clean.wav` |
| ٣ | ترجمة من الصوت | faster-whisper أو whisper | `05-output/film.srt` |
| ٤ | تجميع (صور + صوت + ترجمة) | FFmpeg | `05-output/film.mp4` |
| ٥ | صور مصغرة | Pillow | `06-thumbnails/` |

## خيارات مفيدة

- `--voice-file 03-audio/voice_clean.wav` — عندك صوت جاهز، يتخطى خطوة الصوت.
- `--srt 05-output/film.srt` — عندك ترجمة جاهزة، يتخطى خطوة التفريغ.
- `--music music.mp3 --music-volume 0.10` — موسيقى خلفية هادية تحت الكلام.
- `--no-thumbs` — من غير صور مصغرة.
- `--size 1920x1080` — المقاس (غيّره لـ `1080x1920` للشورت).

## المطلوب متثبت

FFmpeg + Piper (أو صوت جاهز) + faster-whisper (أو ترجمة جاهزة). اتأكد بـ:

```
python toolbox.py doctor
```

## ملاحظات

- مدة كل صورة بتتحسب من طول الصوت، فالترجمة مطابقة من غير ظبط يدوي.
- لو الفيديو طويل، الأمر ممكن ياخد وقت. تقدر تقسّمه: تشغّل كل خطوة لوحدها من `Docs/03-workflow.md`.
