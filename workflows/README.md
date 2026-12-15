> قائمة كل الأدوات بالرخصة ورابط كل واحدة موجودة في ملف [README-TOOLS.md](../README-TOOLS.md) في أول المستودع.

# سير العمل: من الفكرة للفيديو

ده الترتيب اللي بنمشي بيه في كل فيديو. كل خطوة ليها سكربت جاهز في المستودع، والملف `pipeline.json` فيه نفس الترتيب بشكل يقدر يتشغّل بأمر واحد.

## الترتيب

| # | الخطوة | الأداة | السكربت |
| --- | --- | --- | --- |
| 1 | توليد 10 أفكار واختيار واحدة | Ollama | `Scripts/01_ideas.py` |
| 2 | تجميع المادة من المصادر | Trafilatura | `Scripts/02_research.py` |
| 3 | بناء هيكل السكريبت | Ollama | `Scripts/03_outline.py` |
| 4 | كتابة السكريبت النهائي وتدقيقه | Ollama + LanguageTool | `Scripts/03_outline.py` ثم `Scripts/04_grammar_check.py` |
| 5 | تحويل السكريبت لصوت | Piper | `Audio/02_tts_piper.py` |
| 6 | تنضيف الصوت وضبط المستوى | noisereduce + FFmpeg | `Audio/03_clean_audio.py` |
| 7 | تفريغ الصوت لترجمة متزامنة | faster-whisper | `Audio/01_transcribe.py` |
| 8 | تجهيز الصور وتوليد الناقص | rembg + ComfyUI | `Visuals/01_remove_bg.py` و `Visuals/03_comfyui_batch.py` |
| 9 | تجهيز الإطارات للمقاس الرأسي | Pillow | `Visuals/02_frames.py` |
| 10 | تجميع الفيديو مع الصوت | FFmpeg | `Video_Automation/01_slideshow.py` |
| 11 | حرق الترجمة | FFmpeg | `Video_Automation/02_burn_subs.py` |
| 12 | مراجعة الفيديو قبل النشر | يدوي | — |

## أمر واحد للكل

```bash
python Video_Automation/04_pipeline.py --config workflows/pipeline.json
```

ولخطوة واحدة بس:

```bash
python Video_Automation/04_pipeline.py --config workflows/pipeline.json --only "حرق الترجمة"
```

## قواعد ثابتة في كل فيديو

- التعليق الصوتي بيتولد محلياً، مفيش خدمة صوت مدفوعة.
- الترجمة بتتولد من الصوت الحقيقي، مش مكتوبة بالتخمين.
- مقاس الإخراج 1080x1920 و30 إطار في الثانية إلا لو الفيديو أفقي.
- مفيش أي مفتاح أو حساب في أي خطوة.
