# الأدوات والملفات اللي اتضافت

المستودع (يعني المكان اللي فيه كل ملفات المشروع على GitHub، زي شنطة شغل واحدة بتفتحها وتلاقي فيها كل حاجة) كان فيه شغل موجود بالفعل. الملف ده بيشرح الحاجات اللي اتضافت فوقه: 22 ملف جديد، وكل أداة مجانية استخدمناها، ورخصتها، ورابطها.

مفيش ملف قديم اتغير ولا اتمسح. كل اللي كان موجود زي ما هو.

## 1) الملفات الجديدة

- `Audio/01_transcribe.py`
- `Audio/02_tts_piper.py`
- `Audio/03_clean_audio.py`
- `Audio/04_align_words.py`
- `Audio/requirements.txt`
- `Scripts/01_ideas.py`
- `Scripts/02_research.py`
- `Scripts/03_outline.py`
- `Scripts/04_grammar_check.py`
- `Scripts/requirements.txt`
- `Video_Automation/01_slideshow.py`
- `Video_Automation/02_burn_subs.py`
- `Video_Automation/03_assemble.py`
- `Video_Automation/04_pipeline.py`
- `Video_Automation/requirements.txt`
- `Visuals/01_remove_bg.py`
- `Visuals/02_frames.py`
- `Visuals/03_comfyui_batch.py`
- `Visuals/requirements.txt`
- `workflows/README.md`
- `workflows/comfyui_txt2img.json`
- `workflows/pipeline.json`

## 2) الأدوات، سطر واحد لكل أداة

كل أداة هنا اتأكدنا منها من صفحتها على GitHub: موجودة، ورخصتها مفتوحة، واتحدثت قريب. مفيش أداة بفلوس ومفيش مفتاح مدفوع في أي خطوة.

### 1) مجلد Scripts: الفكرة والبحث وكتابة النص

| الأداة | الرخصة | بتعمل إيه |
| --- | --- | --- |
| [Ollama](https://github.com/ollama/ollama) | MIT | بيشغّل موديلات لغوية على جهازك بدون إنترنت وبدون مفتاح، وبنستخدمه في توليد الأفكار وصياغة السكريبت |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | MIT | المحرك اللي بيشغّل الموديلات بكفاءة على معالج عادي، بيشتغل تحته Ollama وبيشتغل لوحده كمان |
| [Transformers](https://github.com/huggingface/transformers) | Apache-2.0 | المكتبة اللي بتفتح أي موديل مفتوح (لغوي، صوتي، صور) من مصدر واحد |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unlicense | بينزّل فيديو أو صوت من مواقع الفيديو، بنستخدمه في دراسة المراجع وتحليل المحتوى المنافس |
| [Trafilatura](https://github.com/adbar/trafilatura) | Apache-2.0 | بياخد رابط مقال ويطلع منه النص النضيف بدون إعلانات ولا قوائم، للمراجع |
| [MarkItDown](https://github.com/microsoft/markitdown) | MIT | بيحوّل أي مستند (PDF, Word, PowerPoint, Excel) لنص نضيف نشتغل عليه |
| [CAMeL Tools](https://github.com/CAMeL-Lab/camel_tools) | MIT | أدوات لمعالجة اللغة العربية: تشكيل، جذور، تحليل صرفي، بتخلي السكريبت العربي أدق |
| [LanguageTool](https://github.com/languagetool-org/languagetool) | LGPL-2.1 | مدقق إملائي ونحوي بيشتغل على جهازك، بيدعم العربية، بيمسك الأخطاء قبل التسجيل |

### 2) مجلد Audio: الصوت

| الأداة | الرخصة | بتعمل إيه |
| --- | --- | --- |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | GPL-3.0 | تحويل النص لصوت سريع على الجهاز، فيه أصوات عربية، الحل الأساسي للتعليق الصوتي |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | MIT | تحويل نص لصوت طبيعي جداً، بأصوات مختلفة وتعبير أعلى |
| [F5-TTS](https://github.com/SWivid/F5-TTS) | MIT | تحويل نص لصوت مع إمكانية تقليد صوت معيّن من عيّنة قصيرة |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | تفريغ الكلام لمكتوب بسرعة عالية، الأساس بتاع كل الترجمة |
| [WhisperX](https://github.com/m-bain/whisperX) | BSD-2-Clause | تفريغ بمواعيد كل كلمة بالملي ثانية، ده اللي بيخلي الترجمة متزامنة مع الصوت |
| [Whisper](https://github.com/openai/whisper) | MIT | الموديل الأصلي للتفريغ، مرجع ودقة عالية لما السرعة مش أولوية |
| [Silero VAD](https://github.com/snakers4/silero-vad) | MIT | بيحدد أجزاء الكلام في التسجيل وبيلغي السكوت، بيقصّر الوقت وبيحسّن التفريغ |
| [Demucs](https://github.com/adefossez/demucs) | MIT | بيفصل الغنا عن الموسيقى عن الكلام، لتنضيف الصوت أو استخراج الخلفية الموسيقية |
| [noisereduce](https://github.com/timsainb/noisereduce) | MIT | بيشيل دوشة الخلفية والوشوشة من التسجيل |
| [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) | MIT | بيظبط مستوى الصوت على معيار منصات الفيديو، عشان الصوت يطلع متساوي |
| [pydub](https://github.com/jiaaro/pydub) | MIT | قص ولصق ودمج ملفات الصوت بأوامر بسيطة |
| [librosa](https://github.com/librosa/librosa) | ISC | تحليل الصوت: الموجات، الإيقاع، الطاقة، بيشتغل مع كل السكربتات الصوتية |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Apache-2.0 | تفريغ وتحويل نص لصوت وتنضيف صوت، خفيف جداً وبيشتغل بدون كارت شاشة |

### 3) مجلد Visuals: الصور

| الأداة | الرخصة | بتعمل إيه |
| --- | --- | --- |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 | بيشغّل موديلات توليد الصور والفيديو على جهازك، الواجهة الأساسية للإنتاج البصري |
| [Diffusers](https://github.com/huggingface/diffusers) | Apache-2.0 | تشغيل موديلات توليد الصور من كود بايثون مباشرة، للشغل المجمّع |
| [rembg](https://github.com/danielgatis/rembg) | MIT | بيشيل خلفية الصورة أوتوماتيك، بيدعم الدفعات |
| [Pillow](https://github.com/python-pillow/Pillow) | MIT-CMU | قص، تحجيم، دمج، وكتابة على الصور، الأداة الأساسية لأي معالجة صور |
| [OpenCV](https://github.com/opencv/opencv) | Apache-2.0 | معالجة صور وفيديو متقدمة: تثبيت، تحسين، كشف حركة |
| [ImageMagick](https://github.com/ImageMagick/ImageMagick) | ImageMagick License | تحويل وضغط الصور بأوامر سريعة، بيشتغل على آلاف الصور مرة واحدة |
| [Upscayl](https://github.com/upscayl/upscayl) | AGPL-3.0 | تكبير الصور القديمة أو الصغيرة بجودة عالية بدون فقدان التفاصيل |
| [chaiNNer](https://github.com/chaiNNer-org/chaiNNer) | GPL-3.0 | ربط خطوات معالجة الصور في سلسلة واحدة تشتغل لوحدها |

### 4) مجلد Video_Automation: المونتاج والفيديو

| الأداة | الرخصة | بتعمل إيه |
| --- | --- | --- |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | LGPL-2.1+ | قلب كل شغل الفيديو: تحويل، قص، دمج، حرق ترجمة، ضبط صوت وصورة |
| [MoviePy](https://github.com/Zulko/moviepy) | MIT | مونتاج بالكود: تجميع مشاهد، إضافة صوت، كتابة على الفيديو |
| [PyAV](https://github.com/PyAV-Org/PyAV) | BSD-3-Clause | قراءة وكتابة الفيديو إطار بإطار من بايثون، للمعالجة الدقيقة |
| [pysubs2](https://github.com/tkarabela/pysubs2) | MIT | تعديل ملفات الترجمة: توقيت، شكل، دمج، تحويل بين الصيغ |

## 3) إزاي تشغّل أي حاجة منها

1. نزّل Python 3.11 أو أحدث من python.org، وفي أول شاشة في التنصيب علّم على `Add Python to PATH`.
2. نزّل FFmpeg من ffmpeg.org (مجاني) وحط مساره في PATH.
3. ثبّت المكتبات مرة واحدة:

```bash
pip install -r Scripts/requirements.txt
pip install -r Audio/requirements.txt
pip install -r Visuals/requirements.txt
pip install -r Video_Automation/requirements.txt
```

4. الترتيب الكامل من الفكرة للفيديو، والأوامر خطوة بخطوة، في ملف `workflows/README.md`، والإعدادات الافتراضية في `workflows/pipeline.json`.

## 4) أمان

مفيش أي كلمة سر ولا مفتاح ولا توكن في أي ملف من دول. ملف `.gitignore` الموجود في المستودع بيمنع ملفات الأسرار والموديلات الكبيرة إنها تتدخل بالغلط.
