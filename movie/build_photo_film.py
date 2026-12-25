#!/usr/bin/env python3
"""Build Wafaa & Salem using ONLY the two original photographs.

No AI-generated people or scenes are used. The original photos are scaled,
composited and gently animated; Arabic titles/subtitles are added as overlays.
"""
from pathlib import Path
import math
import re
import subprocess
import sys
import wave

import arabic_reshaper
import imageio_ffmpeg
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent
BUILD = BASE / "build_real"
BUILD.mkdir(exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()

W, H = 1080, 1920
FPS = 30
TD = 1.2
CARD_DUR = 6.0

SALEM = BASE / "assets/originals/Salem_IMG-20261011-WA0436.jpg"
WAFA = BASE / "assets/originals/Wafaa_IMG-20261011-WA0455.jpg"
FONT_REG = str(BASE / "assets/fonts/Amiri-Regular.ttf")
FONT_BOLD = str(BASE / "assets/fonts/Amiri-Bold.ttf")
DEJAVU_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DEJAVU_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

NARRATIONS = [
    "ما كنا منعرف إنو في حكاية ناطرتنا... كان كل واحد فينا عايش حياته، لحد ما الصدفة قررت تجمعنا.",
    "سالم اختار ينطر... وما استعجل. وأول خطوة صغيرة كانت طلب متابعة، بس يمكن كانت بداية قصة عمر.",
    "وبـ 14 شباط 2025، بعيد الحب، صار الحلم حقيقة... وصار بيناتنا وعد نكمّل سوا.",
    "بس الطريق ما كان دايماً سهل... مرقنا بوقت صعب، وبعدنا عن بعض، بس الحب والذكريات ضلّوا بقلبنا.",
    "اشتقنا، تعبنا، ودعينا... وكان كل واحد فينا عم يتمنى ترجع الأيام وتجمعنا من جديد.",
    "بس نحنا ما استسلمنا... تمسّكنا ببعض، وصبرنا، وبعد كل صلاة ودعاء إجت لحظة الفرج. ورجعنا اخترنا بعض من جديد.",
    "واليوم صرنا عم نحضّر بيتنا... بيت يجمع أحلامنا، وضحكاتنا، وكل التفاصيل اللي تمنّينا نعيشها سوا.",
    "ويمكن أحلى شي بالقصة، إنو بعد كل هالطريق، بعدنا عم نكتب أجمل فصولها... وإن شاء الله بيكون العمر كله سوا.",
]
TITLES = [
    "البداية",
    "أول خطوة",
    "الخطوبة · 14 شباط 2025",
    "المسافة",
    "الاشتياق",
    "اللقاء",
    "بيت أحلامنا",
    "حفل العمر",
]
AUDIO_PATHS = [BASE / f"audio/narration{i}.mp3" for i in range(1, 9)]


def run(args, label, timeout=1200):
    print(f"[{label}] running...", flush=True)
    r = subprocess.run(args, stderr=subprocess.PIPE, text=True, timeout=timeout)
    print(f"[{label}] rc={r.returncode}", flush=True)
    if r.returncode != 0:
        print(r.stderr[-4000:])
        sys.exit(1)
    return r


def media_duration(path):
    r = subprocess.run([FF, "-i", str(path)], stderr=subprocess.PIPE, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", r.stderr)
    if not m:
        raise RuntimeError(f"Could not read duration of {path}")
    h, mnt, sec = map(float, m.groups())
    return h * 3600 + mnt * 60 + sec


def shape_ar(text):
    return get_display(arabic_reshaper.reshape(text))


def draw_centered(draw, rendered_text, font, center_x, top_y, fill):
    bbox = draw.textbbox((0, 0), rendered_text, font=font)
    width = bbox[2] - bbox[0]
    x = center_x - width / 2 - bbox[0]
    y = top_y - bbox[1]
    draw.text((x, y), rendered_text, font=font, fill=fill)
    return bbox[3] - bbox[1]


def wrap_arabic(text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if not current or font.getlength(shape_ar(candidate)) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def single_background(photo):
    return photo.resize((W, H), Image.Resampling.LANCZOS)


def dual_background(photo_a, photo_b):
    # Background is only a blurred composite of the two real photos.
    a = photo_a.resize((W, H), Image.Resampling.LANCZOS)
    b = photo_b.resize((W, H), Image.Resampling.LANCZOS)
    bg = Image.new("RGB", (W, H))
    bg.paste(a.crop((0, 0, W // 2, H)), (0, 0))
    bg.paste(b.crop((W // 2, 0, W, H)), (W // 2, 0))
    bg = bg.filter(ImageFilter.GaussianBlur(35))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 12, 18)), 0.45)

    # Two unaltered photo cards, side by side.
    for x, photo in ((24, photo_a), (544, photo_b)):
        card = Image.new("RGB", (512, 901), (238, 228, 208))
        card.paste(photo.resize((500, 889), Image.Resampling.LANCZOS), (6, 6))
        bg.paste(card, (x, 374))
    return bg


def final_background(photo_a, photo_b):
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    top = (28, 18, 38)
    bottom = (210, 165, 110)
    for y in range(H):
        t = y / (H - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=color)

    for x, photo in ((152, photo_a), (552, photo_b)):
        card = Image.new("RGB", (376, 656), (238, 228, 208))
        card.paste(photo.resize((360, 640), Image.Resampling.LANCZOS), (8, 8))
        img.paste(card, (x, 180))
    draw.line([(340, 930), (740, 930)], fill=(238, 205, 150), width=3)
    return img


def scene_overlay(title, narration, index):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Chapter title.
    title_size = 64 if index != 3 else 54
    title_font = ImageFont.truetype(FONT_BOLD, title_size)
    rendered_title = shape_ar(title)
    bbox = draw.textbbox((0, 0), rendered_title, font=title_font)
    title_w, title_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    band_l = max(40, (W - title_w) // 2 - 50)
    band_r = min(W - 40, (W + title_w) // 2 + 50)
    band_t, band_b = 100, 100 + title_h + 50
    draw.rounded_rectangle(
        [band_l, band_t, band_r, band_b], radius=24,
        fill=(15, 18, 24, 150), outline=(215, 180, 120, 190), width=2,
    )
    draw_centered(draw, rendered_title, title_font, W / 2, band_t + 25, (255, 248, 235, 255))

    # Narration subtitle, auto-fitted to at most a few comfortable lines.
    size = 44
    while True:
        font = ImageFont.truetype(FONT_REG, size)
        lines = wrap_arabic(narration, font, 900)
        line_height = int(size * 1.35)
        total_h = len(lines) * line_height
        if (len(lines) <= 3 and total_h <= 230) or size <= 30:
            break
        size -= 2

    band_h = total_h + 50
    band_bottom = 1840
    band_top = band_bottom - band_h
    draw.rounded_rectangle(
        [50, band_top, 1030, band_bottom], radius=24, fill=(0, 0, 0, 165)
    )
    for i, line in enumerate(lines):
        draw_centered(
            draw, shape_ar(line), font, W / 2,
            band_top + 25 + i * line_height, (255, 255, 255, 255),
        )
    return overlay


def final_overlay():
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw_centered(
        draw, "Wafaa & Salem", ImageFont.truetype(DEJAVU_BOLD, 96),
        W / 2, 1000, (255, 255, 255, 255),
    )
    draw_centered(
        draw, "Written by Faith, Sealed with Love", ImageFont.truetype(DEJAVU_REG, 38),
        W / 2, 1150, (245, 235, 225, 245),
    )
    draw_centered(
        draw, "Together Forever ♡", ImageFont.truetype(DEJAVU_BOLD, 52),
        W / 2, 1260, (255, 236, 210, 255),
    )
    return overlay


def render_clip(bg, overlay, duration, overlay_end, output, zoom_in, max_zoom):
    if zoom_in:
        z_expr = f"min(1.0+0.00010*on,{max_zoom})"
    else:
        z_expr = f"max({max_zoom}-0.00010*on,1.0)"
    fade_out_start = max(0.0, overlay_end - 0.4)
    graph = (
        f"[0:v]scale=2160:3840,zoompan=z='{z_expr}':d=1:"
        "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"s={W}x{H}:fps={FPS}[base];"
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,"
        f"fade=t=out:st={fade_out_start:.3f}:d=0.4:alpha=1[ov];"
        "[base][ov]overlay=0:0[out]"
    )
    args = [
        FF, "-y",
        "-loop", "1", "-framerate", str(FPS), "-i", str(bg),
        "-loop", "1", "-framerate", str(FPS), "-i", str(overlay),
        "-filter_complex", graph,
        "-map", "[out]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-t", f"{duration:.3f}", str(output),
    ]
    run(args, output.name)


def synthesize_music(path, duration):
    sr = 48000
    n = int(duration * sr)
    music = np.zeros((n, 2), dtype=np.float32)
    chords = [
        (220.00, 261.63, 329.63),  # Am
        (174.61, 220.00, 261.63),  # F
        (130.81, 164.81, 196.00),  # C
        (196.00, 246.94, 293.66),  # G
    ]
    segment = 4.0

    # Soft pad.
    for start in np.arange(0, duration, segment):
        length = min(segment, duration - start)
        count = int(length * sr)
        if count <= 0:
            continue
        tt = np.arange(count) / sr
        env = np.clip(np.minimum(tt / 1.2, 1) * np.minimum((length - tt) / 1.2, 1), 0, 1)
        chord = chords[int(start // segment) % len(chords)]
        offset = int(start * sr)
        for freq in chord:
            left = np.sin(2 * np.pi * freq * tt) + 0.25 * np.sin(2 * np.pi * 2 * freq * tt)
            right = np.sin(2 * np.pi * freq * 1.002 * tt) + 0.25 * np.sin(2 * np.pi * 2 * freq * 1.002 * tt)
            music[offset:offset + count, 0] += left * env * 0.012
            music[offset:offset + count, 1] += right * env * 0.012

    # Gentle arpeggiated notes.
    pattern = [0, 1, 2, 1, 0, 2, 1, 2]
    for k, start in enumerate(np.arange(0, duration, 0.5)):
        chord = chords[int(start // segment) % len(chords)]
        freq = chord[pattern[k % len(pattern)]] * 2
        count = min(int(2.2 * sr), n - int(start * sr))
        if count <= 0:
            continue
        tt = np.arange(count) / sr
        env = (1 - np.exp(-tt * 30)) * np.exp(-tt * 2.2)
        tone = (
            np.sin(2 * np.pi * freq * tt)
            + 0.35 * np.sin(2 * np.pi * 2 * freq * tt)
            + 0.12 * np.sin(2 * np.pi * 3 * freq * tt)
        ) * env * 0.025
        offset = int(start * sr)
        pan = 0.2 * math.sin(k * 0.7)
        music[offset:offset + count, 0] += tone * (0.8 + pan)
        music[offset:offset + count, 1] += tone * (0.8 - pan)

    peak = float(np.max(np.abs(music)))
    if peak > 0:
        music *= 0.16 / peak
    fade = int(2 * sr)
    music[:fade] *= np.linspace(0, 1, fade)[:, None]
    music[-fade:] *= np.linspace(1, 0, fade)[:, None]
    pcm = (np.clip(music, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sr)
        wav.writeframes(pcm.tobytes())


def srt_time(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def main():
    photo_salem = Image.open(SALEM).convert("RGB")
    photo_wafa = Image.open(WAFA).convert("RGB")
    assert photo_salem.size == photo_wafa.size == (900, 1600)

    audio_durations = [media_duration(p) for p in AUDIO_PATHS]
    print("Narration durations:", [round(x, 2) for x in audio_durations], flush=True)
    clip_durations = [x + TD for x in audio_durations] + [CARD_DUR]

    # (kind, photo, zoom-in, max zoom). Dual scenes show both real photos.
    specs = [
        ("single", photo_salem, True, 1.06),
        ("single", photo_wafa, False, 1.06),
        ("dual", None, True, 1.04),
        ("single", photo_wafa, False, 1.06),
        ("single", photo_salem, True, 1.06),
        ("dual", None, False, 1.04),
        ("single", photo_wafa, True, 1.06),
        ("dual", None, False, 1.04),
    ]

    clip_paths = []
    for i, (kind, photo, zoom_in, max_zoom) in enumerate(specs):
        if kind == "single":
            bg = single_background(photo)
        else:
            bg = dual_background(photo_salem, photo_wafa)
        bg_path = BUILD / f"scene_bg_{i + 1}.png"
        overlay_path = BUILD / f"scene_overlay_{i + 1}.png"
        bg.save(bg_path)
        scene_overlay(TITLES[i], NARRATIONS[i], i + 1).save(overlay_path)
        clip_path = BUILD / f"clip_{i + 1}.mp4"
        render_clip(
            bg_path, overlay_path, clip_durations[i], audio_durations[i],
            clip_path, zoom_in, max_zoom,
        )
        clip_paths.append(clip_path)

    final_bg = BUILD / "final_bg.png"
    final_overlay_path = BUILD / "final_overlay.png"
    final_background(photo_salem, photo_wafa).save(final_bg)
    final_overlay().save(final_overlay_path)
    final_clip = BUILD / "clip_final.mp4"
    render_clip(final_bg, final_overlay_path, CARD_DUR, CARD_DUR, final_clip, True, 1.03)
    clip_paths.append(final_clip)

    real_durations = [media_duration(p) for p in clip_paths]
    print("Rendered clip durations:", [round(x, 2) for x in real_durations], flush=True)

    # Crossfade the separately rendered clips.
    args = [FF, "-y"]
    for clip in clip_paths:
        args += ["-i", str(clip)]
    parts = []
    previous = "0:v"
    accumulated = real_durations[0]
    for i in range(1, len(clip_paths)):
        offset = accumulated - TD
        label = f"x{i}"
        parts.append(
            f"[{previous}][{i}:v]xfade=transition=fade:duration={TD}:offset={offset:.3f}[{label}]"
        )
        previous = label
        accumulated = accumulated + real_durations[i] - TD
    total = accumulated
    args += [
        "-filter_complex", ";".join(parts), "-map", f"[{previous}]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(BUILD / "video_only.mp4"),
    ]
    run(args, "crossfade")

    # Concatenate the narration without adding gaps.
    args = [FF, "-y"]
    for audio in AUDIO_PATHS:
        args += ["-i", str(audio)]
    graph = "".join(f"[{i}:a]" for i in range(len(AUDIO_PATHS)))
    graph += f"concat=n={len(AUDIO_PATHS)}:v=0:a=1[n]"
    args += ["-filter_complex", graph, "-map", "[n]", str(BUILD / "narration.mp3")]
    run(args, "narration", timeout=300)

    music_path = BUILD / "music.wav"
    synthesize_music(music_path, total)
    final_audio = BUILD / "final_audio.m4a"
    graph = (
        f"[0:a]volume=0.8,afade=t=in:st=0:d=2,afade=t=out:st={total - 3:.3f}:d=3[m];"
        f"[1:a]volume=1.5,apad=whole_dur={total:.3f}[n];"
        "[m][n]amix=inputs=2:duration=longest[a]"
    )
    args = [
        FF, "-y", "-i", str(music_path), "-i", str(BUILD / "narration.mp3"),
        "-filter_complex", graph, "-map", "[a]", "-ar", "48000", "-ac", "2",
        "-c:a", "aac", "-b:a", "192k", str(final_audio),
    ]
    run(args, "audio mix", timeout=300)

    output = BASE / "Wafaa_and_Salem.mp4"
    args = [
        FF, "-y", "-i", str(BUILD / "video_only.mp4"), "-i", str(final_audio),
        "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", str(output),
    ]
    run(args, "mux", timeout=300)

    # Subtitles align to the narration track, which has no gaps.
    starts = []
    accumulated = 0.0
    for duration in audio_durations:
        starts.append(accumulated)
        accumulated += duration
    lines = []
    for i, (start, duration, text) in enumerate(zip(starts, audio_durations, NARRATIONS), 1):
        lines += [str(i), f"{srt_time(start)} --> {srt_time(start + duration)}", text, ""]
    (BASE / "Wafaa_and_Salem_arabic.srt").write_text("\n".join(lines), encoding="utf-8")

    print(f"DONE: {output} ({total:.2f}s)", flush=True)


if __name__ == "__main__":
    main()
