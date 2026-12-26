#!/usr/bin/env python3
"""Cinematic film using cutouts derived from Wafaa's and Salem's real photos.

Backgrounds are empty AI-generated scenes; the people are composited from
photo-derived cutouts, not generated look-alike actors. Run with
``--composites-only`` to inspect the still composites before rendering.
"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import film_common as bf

BASE = Path(__file__).resolve().parent
WORK = BASE / "build_cinematic"
ASSETS = BASE / "assets/cinematic"
WORK.mkdir(exist_ok=True)

SALEM = Image.open(ASSETS / "salem.png").convert("RGBA")
WAFA = Image.open(ASSETS / "wafaa.png").convert("RGBA")

CROPS = {
    ("salem", "full"): None,
    ("salem", "medium"): (220, 205, 540, 800),
    ("salem", "close"): (300, 205, 500, 600),
    ("wafaa", "full"): None,
    ("wafaa", "medium"): (220, 185, 680, 850),
    ("wafaa", "close"): (300, 185, 600, 600),
}
PEOPLE = {"salem": SALEM, "wafaa": WAFA}


def person(who, kind):
    im = PEOPLE[who]
    box = CROPS[(who, kind)]
    if box is not None:
        im = im.crop(box)
    bbox = im.getchannel("A").getbbox()
    if bbox:
        im = im.crop(bbox)
    if kind != "full":
        # Feather the manual crop boundaries so medium/close shots blend
        # into the background instead of ending in hard straight edges.
        arr = np.array(im).astype(np.float32)
        h, w = arr.shape[:2]
        x = np.arange(w, dtype=np.float32)
        edge = max(1.0, w * 0.08)
        xfactor = np.minimum(np.clip(x / edge, 0, 1),
                             np.clip((w - 1 - x) / edge, 0, 1))
        y = np.arange(h, dtype=np.float32)
        start = h * 0.82
        yfactor = np.ones(h, dtype=np.float32)
        mask = y > start
        yfactor[mask] = np.clip((h - 1 - y[mask]) / (h - start), 0, 1)
        arr[:, :, 3] *= xfactor[None, :] * yfactor[:, None]
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    elif who == "wafaa":
        # Her original photo continues to the bottom edge; fade that edge
        # when she is placed above the bottom of a scene.
        arr = np.array(im).astype(np.float32)
        h = arr.shape[0]
        y = np.arange(h, dtype=np.float32)
        start = h * 0.85
        yfactor = np.ones(h, dtype=np.float32)
        mask = y > start
        yfactor[mask] = np.clip((h - 1 - y[mask]) / (h - start), 0, 1)
        arr[:, :, 3] *= yfactor[:, None]
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    return im


def paste_person(base, who, kind, height, center_x, bottom_y, shadow=False):
    im = person(who, kind)
    scale = height / im.height
    size = (max(1, round(im.width * scale)), height)
    im = im.resize(size, Image.Resampling.LANCZOS)
    x = round(center_x - size[0] / 2)
    y = round(bottom_y - height)
    if shadow:
        sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        d.ellipse(
            [center_x - size[0] * 0.35, bottom_y - 18,
             center_x + size[0] * 0.35, bottom_y + 22],
            fill=(0, 0, 0, 75),
        )
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        base = Image.alpha_composite(base, sh)
    base.alpha_composite(im, (x, y))
    return base


def background(number):
    im = Image.open(ASSETS / f"bg{number}.png").convert("RGB")
    return im.resize((bf.W, bf.H), Image.Resampling.LANCZOS).convert("RGBA")


# (background, [(who, crop, height, center_x, bottom_y, shadow)], zoom_in)
SPECS = [
    (1, [("salem", "full", 1250, 320, 1800, True),
         ("wafaa", "full", 800, 830, 1450, False)], True),
    (2, [("wafaa", "full", 1150, 380, 1800, True),
         ("salem", "full", 900, 850, 1500, False)], False),
    (3, [("salem", "medium", 800, 260, 1500, False),
         ("wafaa", "medium", 800, 800, 1500, False)], True),
    (4, [("wafaa", "close", 750, 300, 1450, False),
         ("salem", "close", 750, 800, 1450, False)], False),
    (5, [("wafaa", "close", 900, 340, 1450, False),
         ("salem", "close", 650, 830, 1400, False)], True),
    (6, [("salem", "medium", 850, 250, 1500, False),
         ("wafaa", "medium", 850, 790, 1500, False)], False),
    (7, [("salem", "full", 1150, 330, 1800, True),
         ("wafaa", "full", 850, 800, 1500, False)], True),
    (8, [("salem", "medium", 850, 250, 1500, False),
         ("wafaa", "medium", 850, 780, 1500, False)], False),
]


def make_composites():
    composites = []
    for i, (bg_num, people, zoom_in) in enumerate(SPECS, 1):
        base = background(bg_num)
        for who, kind, height, cx, bottom, shadow in people:
            base = paste_person(base, who, kind, height, cx, bottom, shadow)
        path = WORK / f"scene_composite_{i}.png"
        base.convert("RGB").save(path)
        overlay = bf.scene_overlay(bf.TITLES[i - 1], bf.NARRATIONS[i - 1], i)
        overlay_path = WORK / f"scene_overlay_{i}.png"
        overlay.save(overlay_path)
        composites.append((path, overlay_path, zoom_in))
    return composites


def make_final():
    # Gradient closing card with the same photo-derived cutouts.
    img = Image.new("RGB", (bf.W, bf.H))
    draw = ImageDraw.Draw(img)
    top, bottom = (28, 18, 38), (210, 165, 110)
    for y in range(bf.H):
        t = y / (bf.H - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(0, y), (bf.W, y)], fill=color)
    img = img.convert("RGBA")
    for who, cx in (("salem", 300), ("wafaa", 780)):
        im = person(who, "medium")
        scale = 640 / im.height
        im = im.resize((round(im.width * scale), 640), Image.Resampling.LANCZOS)
        img.alpha_composite(im, (round(cx - im.width / 2), 180))
    draw = ImageDraw.Draw(img)
    draw.line([(340, 930), (740, 930)], fill=(238, 205, 150), width=3)
    bg_path = WORK / "final_bg.png"
    img.convert("RGB").save(bg_path)
    overlay = bf.final_overlay()
    overlay_path = WORK / "final_overlay.png"
    overlay.save(overlay_path)
    return bg_path, overlay_path


def contact_sheet(composites, final_bg, final_overlay):
    sheet = Image.new("RGB", (4 * 280, 2 * 500), (25, 25, 25))
    draw = ImageDraw.Draw(sheet)
    for idx, (bg, overlay, _) in enumerate(composites):
        frame = Image.alpha_composite(
            Image.open(bg).convert("RGBA"), Image.open(overlay).convert("RGBA")
        ).convert("RGB")
        frame.thumbnail((270, 480))
        x, y = (idx % 4) * 280 + 5, (idx // 4) * 500 + 5
        sheet.paste(frame, (x, y))
        draw.text((x + 5, y + 483), f"Scene {idx + 1}", fill=(255, 255, 255))
    sheet.save(WORK / "composites_contact.jpg", quality=92)
    final = Image.alpha_composite(
        Image.open(final_bg).convert("RGBA"), Image.open(final_overlay).convert("RGBA")
    ).convert("RGB")
    final.save(WORK / "final_preview.jpg", quality=92)


def render(composites, final_bg, final_overlay):
    audio_durations = [bf.media_duration(p) for p in bf.AUDIO_PATHS]
    clip_durations = [x + bf.TD for x in audio_durations] + [bf.CARD_DUR]
    clip_paths = []
    for i, (bg, overlay, zoom_in) in enumerate(composites):
        clip = WORK / f"clip_{i + 1}.mp4"
        bf.render_clip(bg, overlay, clip_durations[i], audio_durations[i], clip,
                       zoom_in, 1.05)
        clip_paths.append(clip)
    final_clip = WORK / "clip_final.mp4"
    bf.render_clip(final_bg, final_overlay, bf.CARD_DUR, bf.CARD_DUR,
                   final_clip, True, 1.03)
    clip_paths.append(final_clip)

    real_durations = [bf.media_duration(p) for p in clip_paths]
    print("Clip durations:", [round(x, 2) for x in real_durations], flush=True)

    args = [bf.FF, "-y"]
    for clip in clip_paths:
        args += ["-i", str(clip)]
    parts, previous, accumulated = [], "0:v", real_durations[0]
    for i in range(1, len(clip_paths)):
        offset = accumulated - bf.TD
        label = f"x{i}"
        parts.append(
            f"[{previous}][{i}:v]xfade=transition=fade:duration={bf.TD}:offset={offset:.3f}[{label}]"
        )
        previous = label
        accumulated = accumulated + real_durations[i] - bf.TD
    total = accumulated
    args += ["-filter_complex", ";".join(parts), "-map", f"[{previous}]",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(bf.FPS),
             str(WORK / "video_only.mp4")]
    bf.run(args, "crossfade")

    args = [bf.FF, "-y"]
    for audio in bf.AUDIO_PATHS:
        args += ["-i", str(audio)]
    graph = "".join(f"[{i}:a]" for i in range(len(bf.AUDIO_PATHS)))
    graph += f"concat=n={len(bf.AUDIO_PATHS)}:v=0:a=1[n]"
    args += ["-filter_complex", graph, "-map", "[n]", str(WORK / "narration.mp3")]
    bf.run(args, "narration", timeout=300)

    music = WORK / "music.wav"
    bf.synthesize_music(music, total)
    final_audio = WORK / "final_audio.m4a"
    graph = (
        f"[0:a]volume=0.8,afade=t=in:st=0:d=2,afade=t=out:st={total - 3:.3f}:d=3[m];"
        f"[1:a]volume=1.5,apad=whole_dur={total:.3f}[n];"
        "[m][n]amix=inputs=2:duration=longest[a]"
    )
    args = [bf.FF, "-y", "-i", str(music), "-i", str(WORK / "narration.mp3"),
            "-filter_complex", graph, "-map", "[a]", "-ar", "48000", "-ac", "2",
            "-c:a", "aac", "-b:a", "192k", str(final_audio)]
    bf.run(args, "audio mix", timeout=300)

    output = BASE / "Wafaa_and_Salem.mp4"
    args = [bf.FF, "-y", "-i", str(WORK / "video_only.mp4"), "-i", str(final_audio),
            "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", str(output)]
    bf.run(args, "mux", timeout=300)

    starts, accumulated = [], 0.0
    for duration in audio_durations:
        starts.append(accumulated)
        accumulated += duration
    lines = []
    for i, (start, duration, text) in enumerate(zip(starts, audio_durations, bf.NARRATIONS), 1):
        lines += [str(i), f"{bf.srt_time(start)} --> {bf.srt_time(start + duration)}", text, ""]
    (BASE / "Wafaa_and_Salem_arabic.srt").write_text("\n".join(lines), encoding="utf-8")
    print(f"DONE: {output} ({total:.2f}s)", flush=True)


def main():
    composites = make_composites()
    final_bg, final_overlay = make_final()
    contact_sheet(composites, final_bg, final_overlay)
    if "--composites-only" not in sys.argv:
        render(composites, final_bg, final_overlay)


if __name__ == "__main__":
    main()
