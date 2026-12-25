# Wafaa & Salem — "After All This Time" ♡

This is the **photo-only revision** of the film. It replaces the earlier AI-generated scenes.
**No AI-generated people or scenes are used.** Every visible person comes directly from the two original photographs supplied.

## Deliverables

| File | Description |
|------|-------------|
| `Wafaa_and_Salem.mp4` | Finished vertical film — 1080×1920 (9:16), about 1:22, 30 fps, H.264 video and stereo AAC audio |
| `Wafaa_and_Salem_arabic.srt` | Lebanese Arabic subtitles, aligned to the narration |
| `assets/originals/Salem_IMG-20261011-WA0436.jpg` | Salem's original photograph |
| `assets/originals/Wafaa_IMG-20261011-WA0455.jpg` | Wafaa's original photograph |
| `audio/narration1.mp3` … `narration8.mp3` | The eight Lebanese-Arabic voice-over lines |
| `assets/fonts/` | Amiri Arabic fonts used for the titles and subtitles |
| `build_photo_film.py` | Reproducible build script for the photo-only edit |

The original photo filenames were also corrected: the man's photo is `WA0436`, and the woman's photo is `WA0455`.

## Visual approach

- Both source photographs are already vertical 9:16, so they can be used without cropping either person.
- The film uses gentle zoom/pan, crossfades, chapter titles, and the exact Arabic narration as subtitles.
- Two-person chapters place the two original photos side by side; the blurred background is only a composite of those same photos.
- The final card includes both original photographs and the requested closing text.
- No new clothing, faces, locations, or wedding scenes are invented. Because only two photographs were supplied, this is a cinematic photo slideshow rather than a film with eight newly photographed locations.

## Chapters

| # | Chapter title | Visual source |
|---|---------------|---------------|
| 1 | البداية | Salem's original photo |
| 2 | أول خطوة | Wafaa's original photo |
| 3 | الخطوبة · 14 شباط 2025 | Both original photos side by side |
| 4 | المسافة | Wafaa's original photo |
| 5 | الاشتياق | Salem's original photo |
| 6 | اللقاء | Both original photos side by side |
| 7 | بيت أحلامنا | Wafaa's original photo |
| 8 | حفل العمر | Both original photos side by side |
| — | Closing card | Both original photos + “Wafaa & Salem / Written by Faith, Sealed with Love / Together Forever ♡” |

## Rebuild

```bash
python3 movie/build_photo_film.py
```

The script uses the included original photos, narration tracks, and Arabic fonts. It creates temporary files in `movie/build_real/`, which can be deleted after rendering. The final film and `.srt` are written directly into `movie/`.

*Written by Faith, sealed with love. ♡*
