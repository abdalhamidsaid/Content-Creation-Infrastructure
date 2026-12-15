# Audio — الصوت: كلام من نص، ونص من كلام، وتنظيف

المرحلة التانية: تحويل النص المكتوب لصوت، أو تحويل فيديو/تسجيل موجود لترجمة، وتنظيف الصوت قبل المونتاج.

كل الأدوات مفتوحة المصدر ومجانية وبتشتغل على الجهاز نفسه.

| الأداة | بتعمل إيه | الرخصة | آخر تحديث | الرابط |
|---|---|---|---|---|
| **Piper** | تحويل نص لكلام (TTS) محلي وسريع، فيه أصوات عربية، بيشتغل على المعالج | GPL-3.0 | 2026-12 | https://github.com/OHF-Voice/piper1-gpl |
| **eSpeak NG** | محرك كلام بديل، خفيف جدًا، صوته آلي أكتر لكنه بيشتغل على أي جهاز | GPL-3.0 | 2026-12 | https://github.com/espeak-ng/espeak-ng |
| **Whisper** | تحويل الكلام لنص (speech-to-text) من OpenAI، دقة عالية وفهم للعربي، وبيطلع توقيتات | MIT | 2026-08 | https://github.com/openai/whisper |
| **faster-whisper** | نفس Whisper لكن أسرع وأخف على الذاكرة — هو المستخدم في القالب | MIT | 2026-11 | https://github.com/SYSTRAN/faster-whisper |
| **RNNoise** | إزالة ضوضاء الخلفية من الصوت | BSD-3 | 2025-02 | https://github.com/xiph/rnnoise |
| **FFmpeg** (فلاتر الصوت) | تنقية الصوت ومساواة مستواه: `afftdn` و`loudnorm` | LGPL-2.1 | 2026-12 | https://github.com/FFmpeg/FFmpeg |

## إزاي بتستخدمها في الخط

1. **نص ← صوت:** `tts_and_transcribe.py tts --text-file script.txt --out voice.wav` (بيستخدم Piper).
2. **تنظيف:** `bash clean_audio.sh voice.wav voice_clean.wav` (بيقطع الترددات الواطية، يشيل الأزيز، ويظبط مستوى الصوت على -16 LUFS المناسب ليوتيوب).
3. **صوت ← ترجمة:** `tts_and_transcribe.py sub --audio voice.wav --out subs.srt` بيطلع ملف SRT جاهز للحرق على الفيديو.
4. **المخرَج** بيدخل على `Video_Automation` مع الصور.

## ملاحظات

- **Piper** محتاج ملف صوت (`.onnx`) وملف إعدادات جنبه. تنزّلهم مرة واحدة من صفحة الأصوات في المستودع. الأصوات العربية موجودة في مجلد `ar` هناك.
- **faster-whisper** بيستخدم موديل بحجم `small` أو `medium`؛ `small` كفاية للعربي الواضح وأسرع بكتير على المعالج.
- **مستوى الصوت:** -16 LUFS مونو مناسب لفيديوهات اليوتيوب، وده اللي `clean_audio.sh` بيظبطه.
