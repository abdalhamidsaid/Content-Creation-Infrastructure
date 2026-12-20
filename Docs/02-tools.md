# ٢ — الأدوات حسب المرحلة

كل أداة هنا مجانية ومفتوحة المصدر، ومتحقَّق من وجودها ورخصتها على صفحتها الرسمية على GitHub يوم ٢٠ ديسمبر ٢٠٢٦.

**طريقة القراءة:** كل أداة ليها سطر بسيط (بتعمل إيه)، رخصتها، أمر التثبيت، وأمر التشغيل. الأوامر مكتوبة لويندوز. على ماك ولينكس بدّل `python` بـ `python3`.

**قبل أي حاجة:** الأدوات اللي بتتثبت بـ `pip` بتتحط في بايثون، فشغّل الأمر مرة واحدة في الأول:

```
python -m pip install --upgrade pip
```

**عن الرخص:** MIT و Apache-2.0 و BSD و ISC و Unlicense رخص سماحية بتسمح بالاستخدام التجاري. GPL و AGPL رخص "مفتوحة بشرط": لو عدّلت في كود الأداة نفسها ووزّعتها، لازم تنشر تعديلك. استخدامها في صناعة فيديوهاتك عادي جداً. رخصة MPL وسط بينهم. أي أداة رخصتها مكتوب جنبها "شروط" اقرا شروطها قبل الشغل التجاري.

---

## المرحلة ١ — الأفكار والبحث

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| Ollama | MIT | بيشغّل موديلات ذكاء اصطناعي مفتوحة على جهازك بدون إنترنت وبدون فلوس |
| yt-dlp | Unlicense | بينزّل فيديو أو صوت أو ترجمة من يوتيوب وأغلب المواقع |
| MarkItDown | MIT | بيحوّل PDF و Word و PowerPoint لنص نضيف تقدر تقرأه أو تديه للموديل |
| Crawl4AI | Apache-2.0 | بيفتح صفحة ويب ويحوّلها نص نضيف للبحث |
| llm | Apache-2.0 | أمر بسيط في الترمنال تسأل بيه أي موديل وتاخد الناتج في ملف |
| SearXNG | AGPL-3.0 | محرك بحث بتشغّله على جهازك، بيجمع نتايج من محركات كتير |
| Vane (اسمه القديم Perplexica) | MIT | محرك بحث بالذكاء الاصطناعي بيجاوب بأسئلة ومعاه المصادر |

**Ollama** — نزّله من `ollama.com/download` وثبّته.

```
ollama pull qwen2.5:7b
ollama run qwen2.5:7b
```

`pull` معناها "نزّل الموديل"، و`run` معناها "افتحه واتكلم معاه". أي اسم موديل تلاقيه في `ollama.com/library`. الموديلات الكبيرة محتاجة رام وكرت شاشة أقوى.

**yt-dlp**

```
python -m pip install -U "yt-dlp[default]"
yt-dlp -f "bv*+ba/b" "رابط الفيديو"
yt-dlp --write-auto-subs --sub-langs "en.*" --skip-download "رابط الفيديو"
```

الأمر التاني بينزّل الفيديو بأعلى جودة، والتالت بينزّل الترجمة بس (مفيد جداً للبحث: بتقرا اللي اتقال في فيديو طويل في دقيقة).

**MarkItDown**

```
python -m pip install "markitdown[all]"
markitdown "ملف.pdf" > research.txt
```

**Crawl4AI**

```
python -m pip install -U crawl4ai
crawl4ai-setup
crwl "https://example.com/article" -o markdown
```

**llm**

```
python -m pip install llm
llm install llm-ollama
llm -m qwen2.5:7b "اكتب ١٠ أفكار فيديو عن الهندسة الرومانية"
```

**SearXNG** (محتاج Docker)

```
docker run --rm -d -p 8080:8080 --name searxng searxng/searxng
```

بعد كده افتح `http://localhost:8080`.

**Vane** (محتاج Docker)

```
docker run -d -p 3000:3000 --name vane itzcrazykns1337/vane:latest
```

بعد كده افتح `http://localhost:3000`. ليه إعدادات موديل لازم تظبطها من صفحة الإعدادات أول مرة.

---

## المرحلة ٢ — كتابة السكريبت

الكتابة نفسها بتتعمل بـ Ollama أو `llm` من المرحلة اللي فوق، مع قوالب السكريبت اللي في `Scripts/script_builder.py`. مفيش أداة تانية محتاجة تثبيت، والمخرجات بتتحفظ في ملف نصي عادي تقدر تعدّله بإيدك.

القاعدة: السكريبت النصي النهائي هو المصدر الوحيد للحقيقة. كل حاجة بعده (الصوت، الصور، الترجمة) بتتبني منه، فلو غيّرت جملة غيّرها في السكريبت الأول وبعدين شغّل الأوامر تاني.

---

## المرحلة ٣ — تحويل النص لكلام (TTS)

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| Piper | GPL-3.0 | أسرع وأخف واحد، بيشتغل على المعالج العادي، أصوات كتير وأغلبها بجودة كويسة |
| Kokoro | Apache-2.0 | موديل صغير ٨٢ مليون بارامتر بجودة عالية جداً للإنجليزي |
| Chatterbox | MIT | بيقلّد صوت من مقطع صوتي قصير (voice cloning) |
| F5-TTS | MIT | تقليد صوت بجودة عالية، وتدريب أسرع |
| Coqui TTS | MPL-2.0 | مكتبة قديمة وقوية فيها موديلات كتير (النسخة اللي بتتحدّث: idiap/coqui-ai-TTS) |
| edge-tts | LGPL-3.0 | أصوات مايكروسوفت أونلاين، جودة عالية جداً ومجانية (شروط: بيستخدم خدمة أونلاين) |
| eSpeak NG | GPL-3.0 | صوت روبوتي بسيط جداً، للاختبار السريع بس |

**Piper** — الاختيار الافتراضي: سريع، شغال على أي جهاز، ومجاني بالكامل.

```
python -m pip install piper-tts
python -m piper_tts.download_voices en_US-lessac-medium
python -m piper_tts -m en_US-lessac-medium -f voice.wav -- "This is the first line."
```

`download_voices` بتنزّل الصوت في الفولدر الحالي، و`-f` اسم ملف الخروج. الأصوات كلها وأمثلتها في `rhasspy.github.io/piper-samples`. **كل صوت ليه رخصته** — الأصوات اللي مصدرها بيانات حرة زي LJSpeech آمنة للاستخدام التجاري.

**Kokoro**

```
python -m pip install kokoro soundfile
```

```python
from kokoro import KPipeline
import soundfile as sf

pipeline = KPipeline(lang_code='a')          # a = إنجليزي أمريكي
text = "The bridge collapsed in nineteen sixty seven."
for i, (_, _, audio) in enumerate(pipeline(text, voice='af_heart', speed=1.0)):
    sf.write(f"voice_{i}.wav", audio, 24000)
```

**Chatterbox**

```
python -m pip install chatterbox-tts
```

```python
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

model = ChatterboxTTS.from_pretrained(device="cpu")   # أو "cuda" لو عندك كرت شاشة
wav = model.generate("This is a test of the narrator voice.")
ta.save("voice.wav", wav, model.sr)
```

**F5-TTS**

```
python -m pip install f5-tts
f5-tts_infer-cli --model F5TTS_v1_Base --ref_audio ref.wav --ref_text "نص المقطع المرجعي" --gen_text "النص اللي عايز تقوله"
```

**Coqui TTS**

```
python -m pip install coqui-tts
tts --text "This is a test." --out_path voice.wav
```

تنبيه: موديل XTTS v2 في المكتبة دي أوزانه تحت رخصة CPML اللي **بتمنع الاستخدام التجاري**. الموديلات القديمة زي VITS و Tacotron آمنة.

**edge-tts**

```
python -m pip install edge-tts
edge-tts --list-voices
edge-tts --voice en-US-GuyNeural --text "This is a test." --write-media voice.mp3
```

بيستخدم خدمة مايكروسوفت أونلاين، فهو مش مفتوح المصدر بالكامل وممكن يتوقف في أي وقت. مناسب للتجارب، ومش الأساس اللي تبني عليه قناة تجارية.

---

## المرحلة ٤ — تنظيف الصوت

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| DeepFilterNet | Apache-2.0 أو MIT | بيشيل ضوضاء الخلفية من الكلام (أحسن واحد في المهمة دي) |
| RNNoise | BSD-3 | شيل ضوضاء خفيف جداً، بيشتغل جوه FFmpeg |
| audio-separator | MIT | بيفصل الغنا عن الموسيقى، وبينضّف الصوت من الموسيقى |
| Demucs | MIT | نفس فكرة الفصل (المشروع متوقف، استخدم audio-separator بداله) |
| Silero VAD | MIT | بيحدد أجزاء الكلام وأجزاء السكوت في الملف |
| FFmpeg | LGPL-2.1+ | تسوية الصوت (loudnorm)، فلترة، تحويل صيغ |

**DeepFilterNet**

```
python -m pip install deepfilternet
deepFilter noisy.wav -o cleaned\
```

**audio-separator**

```
python -m pip install "audio-separator[cpu]"
audio-separator voice.wav --ensemble_preset vocal_balanced
```

**Silero VAD**

```
python -m pip install silero-vad
```

**FFmpeg — تسوية الصوت للمعايير (أهم أمر في الصوت)**

المعيار المعروف للنشر على يوتيوب هو مستوى صوت ثابت. الأمر بيشتغل على مرحلتين: الأول بيقيس، والتاني بيطبّق. التفاصيل الكاملة في `Audio/cleanup.py`، والأمر جاهز في `Templates/audio-cleanup`.

---

## المرحلة ٥ — التفريغ النصي (تحويل الكلام لنص وترجمة)

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| openai/whisper | MIT | الموديل الأصلي، دقيق، وبيعمل ترجمة (SRT) جاهزة |
| faster-whisper | MIT | نفس الدقة بأربع أضعاف السرعة، بيشتغل على المعالج العادي |
| whisper.cpp | MIT | نسخة C++ خفيفة جداً، بتشتغل على أي جهاز |
| WhisperX | BSD-2 | تفريغ + توقيت دقيق لكل كلمة + تحديد المتكلمين |
| pyannote.audio | MIT | بيحدد مين اللي بيتكلم (diarization) — الموديلات محتاجة موافقة على Hugging Face |
| Vosk | Apache-2.0 | تفريغ فوري خفيف، لغات كتير |

**openai/whisper**

```
python -m pip install -U openai-whisper
whisper voice.wav --model medium --language en --output_format srt --output_dir out
```

**faster-whisper** (أسرع، ونفس الجودة تقريباً)

```
python -m pip install faster-whisper
```

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cpu", compute_type="int8")
segments, info = model.transcribe("voice.wav", language="en")
with open("voice.srt", "w", encoding="utf-8") as f:
    for i, s in enumerate(segments, 1):
        f.write(f"{i}\n{fmt(s.start)} --> {fmt(s.end)}\n{s.text.strip()}\n\n")
```

**WhisperX**

```
python -m pip install whisperx
whisperx voice.wav --model large-v3 --language en --output_dir out
```

**whisper.cpp**

```
git clone https://github.com/ggml-org/whisper.cpp
cd whisper.cpp
cmake -B build
cmake --build build --config Release
```

ونزّل موديل من صفحة المشروع على Hugging Face، وبعدين:

```
build\bin\Release\whisper-cli.exe -m models\ggml-medium.bin -f voice.wav -osrt
```

---

## المرحلة ٦ — توليد الصور

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| ComfyUI | GPL-3.0 | أقوى واجهة لتوليد الصور بسلسلة خطوات، ومناسبة للأتمتة |
| Fooocus | GPL-3.0 | الأسهل للمبتدئ: تكتب الوصف وتدوس توليد |
| InvokeAI | Apache-2.0 | واجهة مرتبة وفيها تحكم دقيق |
| AUTOMATIC1111 | AGPL-3.0 | الواجهة الأشهر، إضافات كتير |
| diffusers | Apache-2.0 | مكتبة بايثون تشغّل الموديلات بالكود مباشرة |
| FLUX.1-schnell | Apache-2.0 | موديل صور حديث وسريع، أوزانه مسموحة تجارياً (نسخة dev مش مسموحة) |

**ComfyUI**

```
python -m pip install comfy-cli
comfy install
comfy launch
```

أو نزّل النسخة المحمولة (Portable) من صفحة الإصدارات وفك الضغط وشغّل `run_nvidia_gpu.bat`.

**Fooocus** — نزّل المشروع من صفحته، وشغّل `run.bat` مرة واحدة، وهو بينزّل كل حاجة لوحده.

**diffusers**

```
python -m pip install diffusers transformers accelerate torch
```

```python
from diffusers import AutoPipelineForText2Image
import torch

pipe = AutoPipelineForText2Image.from_pretrained(
    "black-forest-labs/FLUX.1-schnell", torch_dtype=torch.bfloat16)
pipe.to("cuda" if torch.cuda.is_available() else "cpu")
image = pipe("a roman stone bridge over a river, cinematic, realistic", num_inference_steps=4).images[0]
image.save("scene01.png")
```

تنبيه رخص الموديلات: موديلات SDXL تحت رخصة OpenRAIL اللي فيها شروط استخدام، و FLUX.1-dev مش مسموح تجارياً. اقرأ رخصة الموديل قبل ما تستخدمه في فيديو تجاري.

---

## المرحلة ٧ — شيل الخلفية

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| rembg | MIT | أشهر أداة، أمر واحد، بتشيل خلفية صورة أو فولدر كامل |
| backgroundremover | MIT | نفس الفكرة، وبشتغل على الفيديو كمان |
| BiRefNet | MIT | أدق واحدة في الحواف والشعر |
| transparent-background | MIT | بديل جيد، بيدي تحكم في دقة الحواف |

**rembg**

```
python -m pip install "rembg[cpu,cli]"
rembg i input.png output.png
rembg p images\ out\            # فولدر كامل مرة واحدة
```

**backgroundremover**

```
python -m pip install backgroundremover
backgroundremover -i input.jpg -o output.png
```

**BiRefNet** — يشتغل من بايثون عبر مكتبة transformers، أو من الواجهة الرسمية على Hugging Face.

---

## المرحلة ٨ — معالجة الصور

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| Pillow | MIT/HPND | مكتبة بايثون لكل عمليات الصور: قص، كتابة، دمج، تدوير |
| ImageMagick | ImageMagick License | أوامر جاهزة في الترمنال لأي عملية على دفعة صور |
| libvips | LGPL-2.1 | أسرع بكتير في الصور الكبيرة |
| sharp | Apache-2.0 | نفس الفكرة في Node.js |
| OpenCV | Apache-2.0 | رؤية حاسوبية: تتبع، تحسين، تحليل |

**ImageMagick**

```
winget install ImageMagick.ImageMagick
magick input.png -resize 1920x1080^ -gravity center -extent 1920x1080 output.png
```

**Pillow**

```
python -m pip install pillow
```

---

## المرحلة ٩ — المونتاج بالكود

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| FFmpeg | LGPL-2.1+ | الأساس: قص، دمج، تحويل، تسريع، إضافة صوت وترجمة |
| MoviePy | MIT | مكتبة بايثون بتغلّف FFmpeg وتخلي المونتاج أسهل في الكود |
| auto-editor | Unlicense | بيقص السكوت لوحده من الفيديو |
| Remotion | Remotion License | فيديو بالكود بـ React (مجاني للأفراد والشركات لحد ٣ أفراد) |
| MLT / melt | LGPL-2.1 | محرك المونتاج اللي بيشغّل Kdenlive و Shotcut |
| Blender | GPL-2.0+ | مونتاج و3D ومؤثرات، بيشتغل من سطر أوامر |

**auto-editor**

```
python -m pip install auto-editor
auto-editor input.mp4
```

**MoviePy**

```
python -m pip install moviepy
```

**Remotion**

```
npx create-video@latest
```

**Blender** (من سطر أوامر)

```
blender -b -P script.py
```

---

## المرحلة ١٠ — الترجمة والحرق على الفيديو

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| libass (جوه FFmpeg) | ISC | بيرسم الترجمة على الفيديو بشكل احترافي |
| SubtitleEdit | MIT | برنامج لتعديل ملفات الترجمة وتوقيتها |
| Aegisub | BSD-3 | تحكم متقدم في شكل الترجمة (النسخة المتحدّثة: TypesettingTools/Aegisub) |
| pysubs2 | MIT | تعديل ملفات SRT/VTT بالكود |

**الحرق على الفيديو بـ FFmpeg** (أمر جاهز في `Templates/subtitle-pass`)

```
ffmpeg -i film.mp4 -vf "subtitles=film.srt:force_style='FontName=Arial,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,Outline=2,Shadow=0,MarginV=48'" -c:a copy film_subbed.mp4
```

**pysubs2**

```
python -m pip install pysubs2
```

---

## المرحلة ١١ — تجميع الفيديو النهائي

التجميع بيتم بـ FFmpeg (صور + صوت + ترجمة = فيديو)، وبيساعده MoviePy لو عايز منطق أعقد. الأوامر الجاهزة في `Video_Automation/assemble.py` والقوالب في `Templates`.

---

## أدوات مساعدة

| الأداة | الرخصة | بتعمل إيه |
|---|---|---|
| uv | Apache-2.0 | بيثبت أدوات بايثون بسرعة وبينظّم البيئات |

```
python -m pip install uv
uv tool install yt-dlp
```

---

## أدوات استبعدناها وليه

| الأداة | السبب |
|---|---|
| Google Flow / NotebookLM / Gemini | مش مفتوحة المصدر، وبتشتغل بحساب وحدود استخدام |
| Ultimate Vocal Remover (GUI) | رخصتها مخصصة وفيها شروط، فاستخدمنا audio-separator بدالها |
| stable-ts | المشروع متوقف (archived) |
| Demucs | المشروع متوقف، وموجود بديل شغّال هو audio-separator |
| rhasspy/piper | النسخة القديمة متوقفة؛ البديل الرسمي هو OHF-Voice/piper1-gpl |
