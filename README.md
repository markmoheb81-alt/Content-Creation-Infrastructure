# مخزن صناعة المحتوى 🎬

**Content Creation Infrastructure**

كل الأدوات المجانية اللي محتاجها عشان تعمل فيديو كامل، من أول الفكرة لحد الفيديو الجاهز اللي ينزل على السوشيال ميديا — كلها في مكان واحد، بالعربي وبشرح بسيط.

---

## إيه ده بالظبط؟

ده مخزن (Repository) فيه ٣ حاجات:

1. **لستة أدوات مجانية ومفتوحة المصدر** (Open Source) لكل مرحلة من مراحل صناعة الفيديو.
2. **شرح بسيط بالعربي** لكل أداة: بتعمل إيه، رخصتها إيه، وإزاي تستخدمها في مشروعك.
3. **قوالب جاهزة** تشتغل بيها على طول من غير ما تكتب كود من الأول.

المخزن ده **مش برنامج**. هو خريطة + قوالب. إنت بتقرا الخريطة، بتنزّل الأداة اللي محتاجها، وبتشغّل القالب.

> كل الأدوات اللي هنا **مجانية ١٠٠٪** ومفتوحة المصدر. مفيش اشتراك، مفيش فلوس، مفيش حساب على أي خدمة مدفوعة.

---

## إزاي تبدأ (٣ خطوات بس)

1. **شوف الجدول اللي تحت** عشان تعرف كل مرحلة إيه أدواتها.
2. **افتح فولدر المرحلة** اللي محتاجها (مثلاً `Audio`) واقرا الـ README اللي جواه، فيه التفاصيل وروابط الأدوات.
3. **لما توصل لمرحلة التشغيل**، افتح فولدر `Workflows` وخد القالب الجاهز اللي يناسبك.

مش محتاج تقرا كله مرة واحدة. كل مرة تحتاج حاجة، افتح الفولدر بتاعها.

---

## المجلدات

| المجلد | فيه إيه |
|---|---|
| `Scripts/` | توليد الأفكار، البحث، وكتابة السكريبت |
| `Audio/` | تحويل النص لصوت (TTS)، تنضيف الصوت، وتحويل الصوت لنص |
| `Visuals/` | توليد الصور، شيل الخلفية، ومعالجة الصور |
| `Video_Automation/` | المونتاج بالكود، الترجمة (السبتايتل) وحرقها، وتجميع الفيديو |
| `Workflows/` | قوالب جاهزة تشتغل على طول |

---

## الأدوات (اللستة الكاملة)

### ١. السكريبت (`Scripts/`)

| الأداة | بتعمل إيه | الرخصة |
|---|---|---|
| [Ollama](https://github.com/ollama/ollama) | تشغّل موديلات ذكاء اصطناعي على جهازك، مجاناً وبدون إنترنت | MIT |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | محرّك خفيف لتشغيل الموديلات على أي جهاز | MIT |
| [STORM](https://github.com/stanford-oval/storm) | بتدور في الموضوع وتكتب مقال/بحث منظم بمصادره | MIT |
| [GPT Researcher](https://github.com/assafelovic/gpt-researcher) | بحث عميق أوتوماتيك وترجّع تقرير بمصادر | Apache-2.0 |
| [LangChain](https://github.com/langchain-ai/langchain) | تربط خطوات الذكاء الاصطناعي ببعضها في سكربت واحد | MIT |
| [CrewAI](https://github.com/crewAIInc/crewAI) | تعمل فريق من "وكلاء" كل واحد له دور (باحث، كاتب، مراجع) | MIT |

### ٢. الصوت (`Audio/`)

| الأداة | بتعمل إيه | الرخصة |
|---|---|---|
| [Whisper](https://github.com/openai/whisper) | تحوّل أي صوت أو فيديو لنص مكتوب | MIT |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | نفس فكرة Whisper بس أسرع بكتير | MIT |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | نفس الفكرة، بيشتغل على أي جهاز حتى الضعيف | MIT |
| [WhisperX](https://github.com/m-bain/whisperX) | تحويل صوت لنص بوقت دقيق لكل كلمة (أحسن حاجة للسبتايتل) | BSD-2-Clause |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | تحوّل النص لصوت بشري سريع، على جهازك | GPL-3.0 |
| [Kokoro](https://github.com/hexgrad/kokoro) | تحويل نص لصوت طبيعي جداً | Apache-2.0 |
| [eSpeak NG](https://github.com/espeak-ng/espeak-ng) | صوت بسيط وروبوتي، بس بيشتغل على طول بدون تنزيل موديلات | GPL-3.0 |
| [Pedalboard](https://github.com/spotify/pedalboard) | تنضيف الصوت وتحسينه (فلتر، صدى، رفع الصوت) بالكود | GPL-3.0 |
| [Librosa](https://github.com/librosa/librosa) | تحليل الصوت: الطول، النغمة، والقطع الصامتة | ISC |
| [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | تشيل دوشة الخلفية من التسجيل | MIT أو Apache-2.0 |

### ٣. الصور (`Visuals/`)

| الأداة | بتعمل إيه | الرخصة |
|---|---|---|
| [Diffusers](https://github.com/huggingface/diffusers) | مكتبة بايثون لتوليد وتعديل الصور بالذكاء الاصطناعي | Apache-2.0 |
| [InvokeAI](https://github.com/invoke-ai/InvokeAI) | واجهة سهلة لتوليد الصور على جهازك | Apache-2.0 |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | توليد صور بوصل صناديق ببعضها (الأقوى والأشهر) | GPL-3.0 |
| [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) | توليد صور على جهاز ضعيف بدون كارت شاشة قوي | MIT |
| [rembg](https://github.com/danielgatis/rembg) | تشيل خلفية الصورة في سطر واحد | MIT |
| [backgroundremover](https://github.com/nadermx/backgroundremover) | شيل خلفية الصور والفيديو من الـ Terminal | MIT |
| [Pillow](https://github.com/python-pillow/Pillow) | قص، تصغير، كتابة على الصور — الأساس بتاع كل حاجة | HPND (زي MIT) |
| [OpenCV](https://github.com/opencv/opencv) | معالجة صور وفيديو بالكود (أقوى مكتبة في المجال) | Apache-2.0 |
| [ImageMagick](https://github.com/ImageMagick/ImageMagick) | تعديل مئات الصور مرة واحدة من الـ Terminal | ImageMagick License (زي Apache) |

### ٤. الفيديو (`Video_Automation/`)

| الأداة | بتعمل إيه | الرخصة |
|---|---|---|
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | الأداة الأم: قص، دمج، ضغط، سبتايتل، صوت — كل حاجة | LGPL-2.1+ / GPL-2.0+ |
| [MoviePy](https://github.com/Zulko/moviepy) | مونتاج بالبايثون بطريقة سهلة القراية | MIT |
| [ffmpeg-python](https://github.com/kkroening/ffmpeg-python) | تكتب أوامر FFmpeg بالبايثون بدل الـ Terminal | Apache-2.0 |
| [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | مشروع كامل بيعمل فيديو قصير من موضوع واحد | MIT |
| [Subtitle Edit](https://github.com/SubtitleEdit/subtitleedit) | برنامج تعديل السبتايتل (ويندوز) | MIT |

---

## إزاي القطع دي بتركب مع بعض؟ (خط الإنتاج)

ده الترتيب اللي بتمشي بيه من الصفر لفيديو جاهز:

```
١. الفكرة        →  Ollama (تسأله عن أفكار) أو دماغك 🙂
٢. البحث         →  GPT Researcher أو STORM
٣. السكريبت      →  Ollama + قالب البرومبت في Workflows/prompts
٤. الصوت         →  Piper أو Kokoro (نص → صوت)
                     + Pedalboard / DeepFilterNet (تنضيف)
٥. الصور         →  InvokeAI أو ComfyUI (توليد)
                     + rembg (شيل الخلفية)
٦. الترجمة       →  WhisperX أو faster-whisper (صوت → سبتايتل بوقت)
٧. التجميع       →  FFmpeg أو MoviePy (صور + صوت + حركة)
٨. الحرق         →  FFmpeg (السبتايتل على الفيديو)
٩. الفيديو النهائي →  جاهز للنشر
```

### والقالب الجاهز بيعمل إيه؟

فولدر `Workflows` فيه ٣ قوالب بتغطي الخطوات ٤ → ٩:

| القالب | بياخد إيه | بيطلع إيه |
|---|---|---|
| `script_to_voiceover.py` | ملف نص فيه السكريبت | ملف صوت (فويس أوفر) |
| `subtitles_burn_in.py` | فيديو + (اختياري) نص | فيديو وعليه السبتايتل + ملف `.srt` |
| `images_to_video.py` | فولدر صور + (اختياري) صوت | فيديو مجمّع جاهز |

يعني: تكتب السكريبت → تشغّل الأول → تاخد الصوت → تحط صورك → تشغّل التالت → تشغّل التاني → عندك فيديو كامل.

---

## الرخص — في سطر واحد

كل الأدوات هنا **مجانية للاستخدام الشخصي والتجاري**. الفرق بين الرخص إن:
- **MIT / Apache / BSD / ISC / HPND** → اعمل اللي إنت عايزه، حتى لو هتبيع.
- **GPL** → لو عدّلت في كود الأداة نفسها ووزّعتها، لازم تسيب تعديلك مفتوح. إنك **تستخدمها** في شغلك عادي جداً ومسموح.

التفاصيل الكاملة في ملف [`LICENSE-NOTES.md`](LICENSE-NOTES.md).

---

## نصايح للمبتدئ

1. **متحاولش تنزّل كل حاجة.** ابدأ بأداة واحدة في كل مرحلة.
2. **ابدأ من `Workflows`** — القوالب بتشتغل لوحدها وبتبيّنلك الشكل النهائي بسرعة.
3. **FFmpeg و Python** هما الأساس. لو مش منزّلين، شوف فولدر `Video_Automation` فيه خطوات التنزيل.
4. **الإنترنت مش لازم يكون شغال** لتشغيل الأدوات دي، إلا في أول مرة بتنزّل الموديلات.
5. لو حاجة مش شغالة، ٩٠٪ من الوقت المشكلة إن Python أو FFmpeg مش متسطّبين في الـ PATH.

---

## المساهمة

لو لقيت أداة مجانية ومفيدة وعايز تضيفها، اقرا [`CONTRIBUTING.md`](CONTRIBUTING.md). القاعدة الوحيدة: **مجانية، مفتوحة المصدر، وشغالة**.

---

_آخر مراجعة للستلة: ديسمبر ٢٠٢٦. الأرقام والحالة (نجوم / آخر تحديث) لكل أداة موجودة في README بتاع كل فولدر._
