#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
قالب ٣ — تجميع الصور في فيديو
==============================

بيعمل إيه؟
    بياخد فولدر صور + ملف صوت (الفويس أوفر)، وبيعمل فيديو واحد:
    كل صورة بتظهر مدة، مع زووم خفيف، والصوت شغال وراها.

قبل ما تشغّله:
    1. حط صورك في:                  Workflows/input/images/
       (أي عدد، صيغ jpg / png / webp — وسمّيهم بالترتيب: 01.jpg و 02.jpg ...)
    2. حط الفويس أوفر في:           Workflows/input/voiceover.wav
       (اختياري: لو مش موجود، كل صورة هتاخد SECONDS_PER_IMAGE ثانية)
    3. عدّل المقاس تحت (W و H) لو عايز فيديو أفقي بدل الريلز.

إزاي تشغّله؟
    من فولدر Workflows:
    python images_to_video.py

بيطلع إيه؟
    Workflows/output/slideshow.mp4

المتطلبات:
    - Python 3.9+
    - FFmpeg مثبّت وفي الـ PATH
    - مفيش أي مكتبة بايثون تانية مطلوبة
"""

import shutil
import subprocess
import sys
from pathlib import Path

# ============================ الإعدادات ============================

IMAGES_DIR = "input/images"          # فولدر الصور
AUDIO_FILE = "input/voiceover.wav"   # الصوت (اختياري)
OUT_FILE = "output/slideshow.mp4"    # الفيديو الناتج

W = 1080                 # العرض  (١٠٨٠ = ريلز عمودي)
H = 1920                 # الطول  (١٩٢٠ = ريلز عمودي)
FPS = 30                 # عدد الإطارات في الثانية
SECONDS_PER_IMAGE = 4    # مدة كل صورة لو مفيش صوت
MOTION = True            # زووم خفيف (Ken Burns) — خليه False لو عايز صور ثابتة
ZOOM_MAX = 1.12          # أقصى نسبة زووم
FIT = "fill"             # fill = الصورة تملأ الشاشة (بتقص الزوايد) / pad = الصورة كاملة بحدود سودة

# ==================================================================

ROOT = Path(__file__).resolve().parent
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def say(msg: str) -> None:
    print(msg, flush=True)


def die(msg: str) -> None:
    print("\n[STOPPED] " + msg + "\n", flush=True)
    sys.exit(1)


def audio_duration(path: Path) -> float:
    """بتقرا طول ملف الصوت بالثواني باستخدام ffprobe."""
    probe = shutil.which("ffprobe")
    if probe is None:
        return 0.0
    result = subprocess.run(
        [probe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(result.stdout.strip())
    except (TypeError, ValueError):
        return 0.0


def scale_filter() -> str:
    if FIT == "pad":
        return ("scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=black" % (W, H, W, H))
    return ("scale=%d:%d:force_original_aspect_ratio=increase,"
            "crop=%d:%d" % (W, H, W, H))


def make_clip(image: Path, seconds: float, out: Path) -> None:
    """بتعمل مقطع فيديو من صورة واحدة."""
    frames = max(2, int(round(seconds * FPS)))
    if MOTION:
        vf = (
            scale_filter()
            + ",zoompan=z='min(1+%.4f*on,%.3f)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              ":d=%d:s=%dx%d:fps=%d,setsar=1"
            % ((ZOOM_MAX - 1.0) / max(1, frames), ZOOM_MAX, frames, W, H, FPS)
        )
    else:
        vf = scale_filter() + ",setsar=1,fps=%d" % FPS

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(image),
        "-vf", vf,
        "-t", "%.3f" % seconds,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        die("FFmpeg فشل على الصورة %s:\n%s" % (image.name, (result.stderr or "")[-1000:]))


def concat_clips(clips: list, out: Path) -> None:
    """بتلزق المقاطع في فيديو واحد."""
    list_file = out.parent / "_clips.txt"
    list_file.write_text(
        "\n".join("file '%s'" % str(c).replace("'", r"'\''") for c in clips) + "\n",
        encoding="utf-8",
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c", "copy", str(out),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    list_file.unlink(missing_ok=True)
    if result.returncode != 0:
        die("فشل تجميع المقاطع:\n" + (result.stderr or "")[-1000:])


def add_audio(video: Path, audio: Path, out: Path) -> None:
    """بيحط الصوت على الفيديو."""
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(video), "-i", str(audio),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", str(out),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        die("فشل إضافة الصوت:\n" + (result.stderr or "")[-1000:])


def main() -> None:
    if shutil.which("ffmpeg") is None:
        die("FFmpeg مش متسطّب. شوف فولدر Video_Automation/README.md فيه خطوات التنزيل.")

    images_dir = ROOT / IMAGES_DIR
    if not images_dir.exists():
        die("مش لاقي فولدر الصور: " + str(images_dir) + "\nاعمله وحط جواه الصور.")

    images = sorted(p for p in images_dir.iterdir() if p.suffix.lower() in IMAGE_EXTS)
    if not images:
        die("فولدر الصور فاضي. حط جواه صور بصيغة jpg أو png.")

    say("عدد الصور: %d" % len(images))

    audio_path = ROOT / AUDIO_FILE
    has_audio = audio_path.exists()
    total = audio_duration(audio_path) if has_audio else 0.0

    if has_audio and total > 0:
        per_image = total / len(images)
        say("طول الصوت: %.1f ثانية → كل صورة هتاخد %.1f ثانية" % (total, per_image))
    else:
        per_image = float(SECONDS_PER_IMAGE)
        say("مفيش صوت (أو مقدرناش نقرا طوله) → كل صورة %d ثانية" % SECONDS_PER_IMAGE)

    out_path = ROOT / OUT_FILE
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = out_path.parent / "_clips"
    tmp_dir.mkdir(exist_ok=True)

    clips = []
    for i, image in enumerate(images, start=1):
        say("  صورة %d من %d ..." % (i, len(images)))
        clip = tmp_dir / ("clip_%04d.mp4" % i)
        make_clip(image, per_image, clip)
        clips.append(clip)

    say("بنلزق المقاطع ...")
    silent = tmp_dir / "_silent.mp4"
    concat_clips(clips, silent)

    if has_audio:
        say("بنضيف الصوت ...")
        add_audio(silent, audio_path, out_path)
        silent.unlink(missing_ok=True)
    else:
        shutil.move(str(silent), str(out_path))

    for c in clips:
        c.unlink(missing_ok=True)
    try:
        tmp_dir.rmdir()
    except OSError:
        pass

    if not out_path.exists():
        die("الفيديو الناتج مش موجود. شوف رسالة الخطأ فوق.")

    say("تم ✔  الفيديو جاهز في: " + str(out_path))
    say("الخطوة اللي بعدها: شغّل subtitles_burn_in.py عشان تحرق السبتايتل.")


if __name__ == "__main__":
    main()
