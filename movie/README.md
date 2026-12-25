# Wafaa & Salem — "After All This Time" ♡

A short cinematic love film created from your reference photographs, your story, and your narration.
Everything was generated and assembled in this workspace.

## 🎬 Deliverables

| File | What it is |
|------|-----------|
| `Wafaa_and_Salem.mp4` | **The finished film** — vertical 9:16 (1080×1920), ~1 min 22 sec, H.264 + AAC, 30 fps |
| `Wafaa_and_Salem_arabic.srt` | Arabic (Lebanese) subtitles, time-aligned to the narration — drop into any editor |
| `scenes/scene1.jpg … scene8.jpg` | The 8 photorealistic vertical scene stills (text-free, ready for your own titles) |
| `audio/narration1.mp3 … narration8.mp3` | The 8 Lebanese-Arabic voice-over lines (warm female narrator) |
| `assets/refs/` | Your two reference photos used to keep Wafaa & Salem's real identities |
| `build/build_movie.py` | The reproducible build script (images + audio → final video) |

## 🎞 Scene breakdown & timing

| # | Scene | Starts | Narration (Lebanese Arabic) |
|---|-------|--------|------------------------------|
| 1 | The Beginning — Salem leaves work, a relative introduces the idea of Wafaa | 0:00 | ما كنا منعرف إنو في حكاية ناطرتنا... |
| 2 | The First Connection — the follow request is accepted | 0:08 | سالم اختار ينطر... وما استعجل... |
| 3 | The Engagement — Valentine's Day, Feb 14, 2025 | 0:18 | وبـ 14 شباط 2025، بعيد الحب... |
| 4 | The Distance — rain, old photographs, quiet sadness | 0:27 | بس الطريق ما كان دايماً سهل... |
| 5 | The Longing — Wafaa at the window praying, Salem remembering | 0:36 | اشتقنا، تعبنا، ودعينا... |
| 6 | The Reunion — golden sunset, tears of joy, holding hands | 0:45 | بس نحنا ما استسلمنا... إجت لحظة الفرج... |
| 7 | Building Our Dream — walking through their future home | 0:57 | واليوم صرنا عم نحضّر بيتنا... |
| 8 | The Dream Wedding — ivory dress & hijab, black suit, garden | 1:06 | ويمكن أحلى شي بالقصة... العمر كله سوا. |
| — | Final title card | 1:15 | *Wafaa & Salem · Written by Faith, Sealed with Love · Together Forever ♡* |

## ✅ What's preserved from your brief
- **Real identities**: every scene was generated using your two reference photos so Wafaa and Salem keep their real faces, skin tones and features — no generic actors.
- **Wafaa wears a hijab in every scene**, colors changing naturally (cream, red, grey, blue, beige, white, ivory).
- **Salem** keeps his short dark hair and beard throughout.
- **Vertical 9:16**, photorealistic cinematic look, smooth crossfade transitions, slow "Ken Burns" camera movement on every shot.
- **Warm female Lebanese-Arabic narrator** on every scene.
- **Soft instrumental bed** (fade-in / fade-out) under the narration.
- **No random Arabic text inside the scenes** — clean frames so you can add titles/subtitles in editing (the `.srt` is provided).

## 🎛 To edit further
- Add the subtitles: import `Wafaa_and_Salem_arabic.srt` into CapCut / Premiere / InShot.
- Swap or reorder scenes: the individual `scenes/*.jpg` and `audio/*.mp3` are separated for easy re-editing.
- Rebuild the whole film: `python3 movie/build/build_movie.py`.

*Created with love for Wafaa & Salem — written by Faith, sealed with love. ♡*
