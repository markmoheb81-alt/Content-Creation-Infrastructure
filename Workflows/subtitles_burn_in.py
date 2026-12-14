#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
قالب ٢ — السبتايتل وحرقه على الفيديو
=====================================

بيعمل إيه؟
    ١. لو مفيش ملف سبتايتل جاهز، بيحوّل الصوت لنص بوقت لكل كلمة (باستخدام faster-whisper).
    ٢. بيطلع ملف .srt.
    ٣. بيحرق السبتايتل على الفيديو نفسه (يبقى جوه الصورة، يظهر على تيك توك وإنستجرام).

قبل ما تشغّله:
    1. حط الفيديو بتاعك في:            Workflows/input/video.mp4
    2. حط الفويس أوفر (اختياري) في:     Workflows/input/voiceover.wav
       (لو مش موجود، هيحوّل الصوت اللي جوه الفيديو نفسه)
    3. لو عندك ملف سبتايتل جاهز، حطه في: Workflows/input/subtitles.srt
       (لو موجود، مش هيعمل تحويل صوت لنص، هيستخدمه على طول)
    4. عدّل شكل الخط تحت في STYLE لو عايز.

إزاي تشغّله؟
    pip install faster-whisper        # لو محتاج تحويل صوت لنص
    ثم من فولدر Workflows:
    python subtitles_burn_in.py

بيطلع إيه؟
    Workflows/output/subtitles.srt
    Workflows/output/video_with_subtitles.mp4

المتطلبات:
    - Python 3.9+
    - FFmpeg مثبّت وفي الـ PATH، وبيتبني معاه libass (النسخة العادية فيها libass)
"""

import shutil
import subprocess
import sys
from pathlib import Path

# ============================ الإعدادات ============================

VIDEO_FILE = "input/video.mp4"              # الفيديو اللي هنحرق عليه السبتايتل
VOICEOVER_FILE = "input/voiceover.wav"      # الصوت اللي هنحوّله نص (اختياري)
SRT_INPUT = "input/subtitles.srt"           # سبتايتل جاهز (اختياري)

OUT_VIDEO = "output/video_with_subtitles.mp4"
OUT_SRT = "output/subtitles.srt"

# لغة الكلام. "ar" للعربي، "en" للإنجليزي، أو None عشان يكتشفها لوحده
LANGUAGE = "ar"

# حجم موديل Whisper: tiny (أسرع/أقل دقة) / base / small / medium (أبطأ/أدق)
MODEL_SIZE = "small"

# شكل السبتايتل على الفيديو
STYLE = {
    "FontName": "Arial",
    "FontSize": 22,
    "PrimaryColour": "&H00FFFFFF",   # لون الكلام (أبيض)
    "OutlineColour": "&H00000000",   # لون الحدود (أسود)
    "BorderStyle": 1,                # 1 = حدود + ظل
    "Outline": 2,                    # سُمك الحدود
    "Shadow": 1,
    "Alignment": 2,                  # 2 = في النص تحت
    "MarginV": 40,                   # المسافة من تحت
}

# ==================================================================

ROOT = Path(__file__).resolve().parent


def say(msg: str) -> None:
    print(msg, flush=True)


def die(msg: str) -> None:
    print("\n[STOPPED] " + msg + "\n", flush=True)
    sys.exit(1)


def srt_time(seconds: float) -> str:
    """تحويل الثواني لصيغة التوقيت اللي الـ srt بيفهمها."""
    if seconds < 0:
        seconds = 0.0
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def transcribe_to_srt(audio_path: Path, srt_path: Path) -> None:
    """تحويل صوت لنص وكتابة ملف srt."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        die(
            "محتاج مكتبة faster-whisper عشان تحوّل الصوت لنص:\n"
            "    pip install faster-whisper\n"
            "أو حط ملف سبتايتل جاهز في: " + str(ROOT / SRT_INPUT)
        )

    say("بنحمّل موديل Whisper (%s) ... أول مرة بس بينزّل الموديل." % MODEL_SIZE)
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")

    say("بنحوّل الصوت لنص ... (خد وقتك، ده أبطأ خطوة)")
    segments, info = model.transcribe(
        str(audio_path),
        language=LANGUAGE,
        vad_filter=True,            # بيتجاهل لحظات السكوت
        word_timestamps=True,       # وقت لكل كلمة = سبتايتل مظبوط
    )

    lines = []
    for i, seg in enumerate(segments, start=1):
        text = seg.text.strip()
        if not text:
            continue
        lines.append("%d\n%s --> %s\n%s\n" % (
            i, srt_time(seg.start), srt_time(seg.end), text
        ))

    if not lines:
        die("مفيش كلام اتعرّف عليه في الصوت. اتأكد إن الملف فيه كلام واضح.")

    srt_path.write_text("\n".join(lines), encoding="utf-8")
    say("اتكتب ملف السبتايتل: " + str(srt_path))
    say("اللغة اللي اتعرّف عليها: " + str(getattr(info, "language", "?")))


def build_style() -> str:
    parts = []
    for key, value in STYLE.items():
        parts.append("%s=%s" % (key, value))
    return ",".join(parts)


def burn(video: Path, srt_name: str, out: Path) -> None:
    """حرق السبتايتل على الفيديو بأمر FFmpeg واحد."""
    style = build_style()
    # بنشغّل FFmpeg من جوه فولدر الإخراج وباسم ملف نسبي،
    # عشان نتجنب مشاكل المسارات الطويلة وحروف الـ : في ويندوز.
    filter_arg = "subtitles=%s:force_style='%s'" % (srt_name, style)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(video.resolve()),
        "-vf", filter_arg,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        out.name,
    ]
    say("بنحرق السبتايتل على الفيديو ... (خد وقتك)")
    result = subprocess.run(cmd, cwd=str(out.parent), capture_output=True, text=True)
    if result.returncode != 0:
        die("FFmpeg فشل:\n" + (result.stderr or "")[-1200:])


def main() -> None:
    if shutil.which("ffmpeg") is None:
        die("FFmpeg مش متسطّب. شوف فولدر Video_Automation/README.md فيه خطوات التنزيل.")

    video = ROOT / VIDEO_FILE
    if not video.exists():
        die(
            "مش لاقي الفيديو: " + str(video) + "\n"
            "حط الفيديو بتاعك في فولدر input باسم video.mp4"
        )

    out_dir = ROOT / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_srt = ROOT / OUT_SRT
    out_video = ROOT / OUT_VIDEO

    # ١. السبتايتل: جاهز ولا نعمله؟
    srt_input = ROOT / SRT_INPUT
    if srt_input.exists():
        say("لقيت سبتايتل جاهز، هنستخدمه: " + str(srt_input))
        out_srt.write_text(srt_input.read_text(encoding="utf-8"), encoding="utf-8")
    else:
        voice = ROOT / VOICEOVER_FILE
        source_audio = voice if voice.exists() else video
        say("مفيش سبتايتل جاهز، هنحوّل الصوت لنص من: " + source_audio.name)
        transcribe_to_srt(source_audio, out_srt)

    # ٢. الحرق
    burn(video, out_srt.name, out_video)

    if not out_video.exists():
        die("الفيديو الناتج مش موجود. شوف رسالة الخطأ فوق.")

    say("تم ✔  الفيديو النهائي: " + str(out_video))
    say("ملف السبتايتل المنفصل: " + str(out_srt))


if __name__ == "__main__":
    main()
