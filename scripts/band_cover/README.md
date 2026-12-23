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
