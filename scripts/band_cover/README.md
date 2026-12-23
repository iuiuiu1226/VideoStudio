# Band cover reel pipeline

Style reference: `docs/band_video_style.md`.

1. **Timing**: transcribe the original song (faster-whisper large-v3, ja) for word times, then find the
   live clip's offset against the original by local chroma + onset correlation. For
   メガネを外して the offset was constant (band = original − 85.87 s), so the original's
   lyric times carry over to the live audio directly.
2. **Vocalist track**: `track_vocalist.py band.mp4 track.json '[[t0,t1,seed_x,seed_y],...]'`
   follows the pink hair inside a search window for each punch-in segment.
3. **Anime sources**: rotate/crop screen recordings to clean CFR files first
   (`crop,transpose,fps=30`), so `-ss` lands on the same frames you inspect.
   Crop windows are 3:4. Keep them clear of burned-in captions and on-screen lyric text.
4. **Render**: `render.py plan.json band.mp4 beats.json track.json subs.ass sources.json out.mp4`
   - beat-synced zoom pulses on the kick (stronger in the pre-chorus and chorus), with shake in the chorus
   - punch-in close-ups on the vocalist, with a snap-in
   - white flashes on section starts
   - anime double exposure in a feathered 3:4 band
   - `boost` raises opacity to hide moments such as phone glances
   - ASS bilingual lyrics + title, audio fade

## Two-camera version (`megane_full_plan.json`)

- `audio` takes the soundtrack from the fixed wide camera. Find its offset against the main camera with
  onset cross-correlation (メガネを外して: wide = main + 0.23 s, constant for the whole take).
- `cutaways` cut to the wide camera, either the full stage (z about 1.08, cx 385 so the drummer stays in)
  or tighter crops (z about 1.6) on keys/bass/vocal and guitar/drums.
- Keep faces clear of the lyrics: tight crops use cy 545 so heads sit below the subtitles; on full-stage
  shots the subtitles are raised to y 840/922 and the events are split at the cuts.
- `focus` is a blur-to-sharp pull, `moves` are zoom ramps on the main camera, and an overlay segment's
  7th value is playback speed.

## Lower-subtitle layout (`megane_full_plan_v4.json`, final)

- Subtitles sit at y 1190/1272 throughout (`subs/megane_cover_full_v4.ass`); the title shows from 0 s so an
  early frame can be used as the cover.
- Wide-camera cutaways use `feet`/`feet_y` to lift the band above the subtitles and `floor_blur` to fade the
  floor below them.
- Anime close-ups use `box` to sit higher, keeping eyes and mouths clear of the subtitles. The boxes at 44.77
  and 57.55 reach lower because they hide phone glances.
- `render.py ... prefix --stills 1.0,20.3` writes single frames for checking layout without a full render.
- The final cover still (`output/covers/megane_cover_A_final.png`) was cleaned up from the 720p wide camera:
  13 neighbouring frames stacked with optical-flow alignment to remove noise, then upscaled with
  Real-ESRGAN general x4v3 (85%) blended with the original (15%).
- `stickers` in a plan draw small white-framed anime photo cards that pop in and bounce on the beat
  (used for the blurred floor under wide shots); `--range a,b` renders only that part as a preview.
- `megane_full_plan_v5.json` is the plan of the v3 full version: v4 plus photo stickers under every wide shot
  (subtitles are still `subs/megane_cover_full_v4.ass`).
- `megane_full_plan_v6.json` (the v4 full version): the user found cards under every wide shot too busy. Wide shots over 2 s now
  alternate between three small cards (`bounce` 0.5, no slideshows) and one full-width anime clip on the
  blurred floor; wide shots under 2 s keep the plain blur.
- `megane_full_plan_v7.json` (the v5 full version): v6 with a new ending. The closing anime is the couple
  facing each other, placed on the ceiling above the band from 93.2 s, instead of repeating the opening clip.
- `logos` + `dim` make an end title: a transparent PNG (path from sources.json) jumps to a new size on every hit
  while the picture darkens in steps, then grows slowly on black. For メガネを外して the hits are 94.15, 94.32,
  94.50 and 94.68 s. The recording stops at 95.2 s, so `audio_tail.py` adds a reverb tail from its last notes.
