# Wafaa & Salem — "After All This Time" ♡

This is the **cinematic composite revision** of the film. It replaces both the earlier AI look-alike scenes and the photo-only slideshow.

**Wafaa and Salem themselves appear in the scenes.** Their people are photo-derived cutouts from the two original photographs, composited into empty cinematic backgrounds. No look-alike actors are used. The backgrounds contain no people and no text.

## Deliverables

| File | Description |
|------|-------------|
| `Wafaa_and_Salem.mp4` | Finished vertical cinematic film — 1080×1920 (9:16), about 1:22, 30 fps, H.264 video and stereo AAC audio |
| `Wafaa_and_Salem_arabic.srt` | Lebanese Arabic subtitles aligned to the narration |
| `assets/originals/` | Salem's and Wafaa's original photographs, with corrected filenames |
| `assets/cinematic/salem.png` and `wafaa.png` | Photo-derived cutouts used in the scenes |
| `assets/cinematic/bg1.png` … `bg8.png` | Empty cinematic backgrounds |
| `audio/narration1.mp3` … `narration8.mp3` | The eight Lebanese-Arabic voice-over lines |
| `assets/fonts/` | Amiri Arabic fonts and OFL license |
| `build_cinematic_film.py` | Current reproducible cinematic build script |
| `film_common.py` | Shared text, subtitle, rendering and audio helpers |

## Visual approach

- The cutout masks are used only for background removal. The visible people use the **original photo pixels**, including their real faces, hair, clothing, skin tones and poses — not AI-edited or generated look-alike faces.
- The cutouts are composited into eight empty cinematic backgrounds with gentle zoom/pan and crossfades.
- Arabic chapter titles and the exact narration are included as subtitles.
- The closing card includes both photo-derived cutouts and the requested text.
- This is a **composite cinematic edit**, not newly filmed footage. The original clothing is retained; no new wedding attire is invented.

## Chapters

| # | Chapter title | Background |
|---|---------------|------------|
| 1 | البداية | Lebanese city street at golden hour |
| 2 | أول خطوة | Warm evening living room |
| 3 | الخطوبة · 14 شباط 2025 | Valentine's table with red roses and candlelight |
| 4 | المسافة | Rainy window at night |
| 5 | الاشتياق | Quiet room with soft daylight |
| 6 | اللقاء | Romantic garden at sunset |
| 7 | بيت أحلامنا | Bright future home |
| 8 | حفل العمر | Wedding garden with white flowers and warm lights |
| — | Closing card | Both cutouts + “Wafaa & Salem / Written by Faith, Sealed with Love / Together Forever ♡” |

## Rebuild

```bash
python3 movie/build_cinematic_film.py
```

Use `python3 movie/build_cinematic_film.py --composites-only` to inspect the still composites without rendering the video. Temporary render files are written to `movie/build_cinematic/` and are ignored by Git.

*Written by Faith, sealed with love. ♡*
