#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
قالب ١ — من سكريبت مكتوب إلى فويس أوفر (نص -> صوت)
===================================================

بيعمل إيه؟
    بياخد ملف نص فيه السكريبت بتاعك، وبيطلعلك ملف صوت واحد فيه الفويس أوفر.

قبل ما تشغّله، عدّل الحاجات دي (تحت في الإعدادات):
    1. حط السكريبت بتاعك في:  Workflows/input/script.txt
    2. لو هتستخدم Piper: نزّل ملف الموديل (.onnx) وحطه في:
       Workflows/input/voice.onnx  (وعدّل VOICE_MODEL تحت لو الاسم مختلف)
    3. لو مش عندك موديل Piper، القالب بيستخدم eSpeak NG تلقائياً (صوت بسيط بس شغال على طول).

إزاي تشغّله؟
    pip install piper-tts          # اختياري (أحسن صوت)
    ثم من فولدر Workflows:
    python script_to_voiceover.py

بيطلع إيه؟
    Workflows/output/voiceover.wav

المتطلبات:
    - Python 3.9+
    - FFmpeg مثبّت وفي الـ PATH  (لازم)
    - piper  أو  espeak-ng        (واحد منهم على الأقل)
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

# ============================ الإعدادات ============================

# مكان ملف السكريبت (غيّره لو الملف اسمه حاجة تانية)
SCRIPT_FILE = "input/script.txt"

# اسم ملف الصوت الناتج
OUTPUT_FILE = "output/voiceover.wav"

# موديل Piper (لو نزّلته). سيب المسار زي ما هو لو حطيت الملف بنفس الاسم.
# أصوات مجانية من هنا: https://huggingface.co/rhasspy/piper-voices
VOICE_MODEL = "input/voice.onnx"

# لغة eSpeak NG لو استخدمناه (ar = عربي، en = إنجليزي)
ESPEAK_VOICE = "ar"

# سرعة الكلام لـ eSpeak (كل ما الرقم يزيد، الكلام يسرع)
ESPEAK_SPEED = 150

# أقصى عدد حروف في القطعة الواحدة (بيتقطع السكريبت عشان الصوت يطلع متصل)
MAX_CHARS = 400

# ==================================================================

ROOT = Path(__file__).resolve().parent


def say(msg: str) -> None:
    print(msg, flush=True)


def die(msg: str) -> None:
    print("\n[STOPPED] " + msg + "\n", flush=True)
    sys.exit(1)


def split_script(text: str, max_chars: int) -> list:
    """بتقطّع السكريبت لفقرات صغيرة، عشان كل قطعة تتحول لصوت لوحدها."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paragraphs:
        return []
    chunks, current = [], ""
    for p in paragraphs:
        if len(current) + len(p) + 1 <= max_chars:
            current = (current + " " + p).strip()
        else:
            if current:
                chunks.append(current)
            # لو فقرة واحدة أطول من الحد، بنقطعها على الجُمل
            if len(p) > max_chars:
                sentences = re.split(r"(?<=[.!?،؟])\s+", p)
                buf = ""
                for s in sentences:
                    if len(buf) + len(s) + 1 <= max_chars:
                        buf = (buf + " " + s).strip()
                    else:
                        if buf:
                            chunks.append(buf)
                        buf = s
                if buf:
                    chunks.append(buf)
                current = ""
            else:
                current = p
    if current:
        chunks.append(current)
    return chunks


def run(cmd: list, **kwargs) -> None:
    """بتشغّل أمر وتوقف لو فيه خطأ."""
    result = subprocess.run(cmd, capture_output=True, text=True, **kwargs)
    if result.returncode != 0:
        die(
            "الأمر فشل: " + " ".join(str(c) for c in cmd) + "\n" + (result.stderr or "")[-800:]
        )


def tts_piper(text: str, out_wav: Path, model: Path) -> None:
    """تحويل نص لصوت باستخدام Piper."""
    exe = shutil.which("piper")
    if exe is None:
        # أحياناً بيبقى متسطّب كـ module
        exe = [sys.executable, "-m", "piper"]
    else:
        exe = [exe]
    cmd = list(exe) + ["--model", str(model), "--output_file", str(out_wav)]
    result = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True)
    if result.returncode != 0 or not out_wav.exists():
        die("Piper فشل في توليد الصوت. تأكد إن ملف الموديل موجود في: " + str(model))


def tts_espeak(text: str, out_wav: Path) -> None:
    """تحويل نص لصوت باستخدام eSpeak NG."""
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if exe is None:
        die(
            "مفيش أداة صوت متسطّبة.\n"
            "  نزّل Piper:      pip install piper-tts\n"
            "  أو eSpeak NG:    https://github.com/espeak-ng/espeak-ng/releases"
        )
    # بنكتب النص في ملف ونقراه من الملف، عشان نتجنب مشاكل الرموز في الـ Terminal
    tmp_txt = out_wav.with_suffix(".txt")
    tmp_txt.write_text(text, encoding="utf-8")
    run([exe, "-v", ESPEAK_VOICE, "-s", str(ESPEAK_SPEED), "-w", str(out_wav), "-f", str(tmp_txt)])
    tmp_txt.unlink(missing_ok=True)


def concat_wavs(parts: list, out_wav: Path) -> None:
    """بتلزق كل القطع الصوتية في ملف واحد باستخدام FFmpeg."""
    list_file = out_wav.parent / "_parts.txt"
    lines = []
    for p in parts:
        safe = str(p).replace("'", r"'\''")
        lines.append("file '" + safe + "'")
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c:a", "pcm_s16le", "-ar", "22050", "-ac", "1",
        str(out_wav),
    ])
    list_file.unlink(missing_ok=True)


def main() -> None:
    script_path = ROOT / SCRIPT_FILE
    out_path = ROOT / OUTPUT_FILE
    model_path = ROOT / VOICE_MODEL

    if shutil.which("ffmpeg") is None:
        die("FFmpeg مش متسطّب. شوف فولدر Video_Automation/README.md فيه خطوات التنزيل.")

    if not script_path.exists():
        die(
            "مش لاقي ملف السكريبت: " + str(script_path) + "\n"
            "اعمل فولدر اسمه input وحط جواه ملف script.txt فيه كلامك."
        )

    text = script_path.read_text(encoding="utf-8").strip()
    if not text:
        die("ملف السكريبت فاضي.")

    chunks = split_script(text, MAX_CHARS)
    say("عدد القطع: %d" % len(chunks))

    # اختيار محرّك الصوت
    use_piper = model_path.exists()
    if use_piper:
        say("هنستخدم Piper (صوت أحسن).")
    else:
        say("مفيش موديل Piper، هنستخدم eSpeak NG (صوت بسيط بس شغال على طول).")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = out_path.parent / "_parts"
    tmp_dir.mkdir(exist_ok=True)

    parts = []
    for i, chunk in enumerate(chunks, start=1):
        part = tmp_dir / ("part_%03d.wav" % i)
        say("  قطعة %d من %d ..." % (i, len(chunks)))
        if use_piper:
            tts_piper(chunk, part, model_path)
        else:
            tts_espeak(chunk, part)
        parts.append(part)

    say("بنلزق القطع مع بعض ...")
    concat_wavs(parts, out_path)

    for p in parts:
        p.unlink(missing_ok=True)
    try:
        tmp_dir.rmdir()
    except OSError:
        pass

    say("تم ✔  الملف جاهز في: " + str(out_path))
    say("الخطوة اللي بعدها: حط الصور وشغّل images_to_video.py، وبعدها subtitles_burn_in.py")


if __name__ == "__main__":
    main()
