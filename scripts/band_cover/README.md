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
- `logos` + `to_black` make an end title: the picture fades smoothly to black while a transparent PNG (path from
  sources.json) floats in at the centre and keeps growing. The user wanted this smooth, not jumping on each hit,
  and with no reverb tail: the sound simply fades out where the recording ends (95.2 s for メガネを外して).
- `megane_full_plan_v8.json` with `subs/megane_cover_full_v5.ass` (the v6 full version, 97.0 s): the live picture
  dissolves into the pink song-logo screen from `megane_end_card.py` (option A) at 94.12 s. The last lyric line fades
  0.5 s earlier than before, and the sound still ends at 95.2 s with no added tail.
- The v6 version is encoded for best quality: `"upscale": "cubic"` (sharper enlargement of the 720p camera picture),
  crf 14 capped at 25 Mbps, and 320k audio. Earlier versions were capped at 6.5 Mbps to keep the file small.
  The master (211 MB, about 17 Mbps) was sent to the user; `output/` holds a two-pass copy under GitHub's 100 MB limit.
- `megane_full_plan_v9.json` with `subs/megane_cover_full_v6.ass` (the v7 full version):
  - The sound comes from a separate rehearsal-room take (source `new`, 48 kHz WAV). Both takes keep the same tempo, so a
    constant offset of 1.64 s lines them up (measured every 3 s over the song: within 0.03 s). No time-stretching.
  - The anime hand signs 1, 2, 3 are retimed to the shouted count (0.76, 1.16, 1.86 s) and 4 lands on the downbeat.
  - 15.95-19.43 s uses the MV's own scene for 心の中は雨あられ. Source `mvc` is 100-106 s of the MV with the player
    caption removed: `ffmpeg -ss 100 -t 6 -i mv_rot.mp4 -vf "delogo=x=356:y=378:w=72:h=40:enable='gte(t,3.3)'" ...`
- `megane_full_plan_v10.json` (the v8 full version): the shouted count is four beats (0.78, 1.14, 1.50, 1.86 s), so the
  anime hand signs run about 1.1 times faster and land on all four. The sound is the remix from `voice_remix/`.
  `完整版_v9` is the same picture with the steadier voice; only the `mix` sound file differs.
- `megane_full_plan_v11.json` (`完整版_v10`): the v8 picture with the rehearsal recording as it
  was supplied. The voice remixes in v8 and v9 were turned down: they did not sound better than the plain recording.
- `megane_full_plan_v12.json` (`完整版_v11`): same picture, sound from a second rehearsal recording (`new2`, video time + 0.29 s)
  with a much clearer voice (1-3 dB under the band, against 11-23 dB in the first one). No processing except the level.
  The song ends at 95.2 s; the talking after it is cut.
- `megane_full_plan_v13.json` (`完整版_v12`): 25.43-28.13 s now shows a bright close-up (`mv` 53.3 s) at 0.88 instead of
  brown sunset clips, which vanished against the dark audience. The box sits 170 px higher so the subtitles clear the eyes.

## 革命道中 (`kakumei/`)

The song's official lyric film (big characters standing behind the drawn figures) runs in time with the band, so its scenes sit exactly on the words that are sung.

- `scenes.sh OFFICIAL.mp4 WORK_FOLDER/an3` cuts the scenes, `plan.py WORK_FOLDER plan.json` writes the cut, `render.py plan.json OUT.mp4 [--range a,b | --stills ...]` and `--sound` draw it; `SCALE=2` draws 2160x3840. The lyrics are read from `WORK_FOLDER/lyr.txt`.
- Drawn scenes come as a panel above the band, who go on playing 210 px lower; over the whole picture only where the camera whips round to the audience or the singer reads the phone; or as a page of panels, one more on each beat.
- Nothing is ever laid over the singer playing to the guitarist or the bassist. There the camera moves in slowly and only the small line of the song and its translation is shown.
- Title and closing logo stand behind the people (`matte.py`, Robust Video Matting).
- Big lyrics (`kin` in the plan, `kinetic.py`), the whole song: white mincho characters on the ceiling, behind the people, each one on the syllable that is sung, after a reel the band liked. One phrase at a time, key words very large, one outline blink a phrase at most, and the way the words come and go follows what they say (the fire goes out, the sway sways, the gap is narrow). The translation stays small in its usual place, and the small Japanese line shows only where an anime panel is up. Take the times from the sound (onsets in the separated voice), with the official film's lettering as a check. A column whose foot falls on a player's head or raised arm loses its last character: end it higher or move it to the free side, and look at it over its whole time, not at one picture. Where a panel shows the same word itself, let the panel cover ours.
- Fast moves to the singer (`hit` in the plan): six in the song, asked for by the band "where the music is cool". Each arrives on a measured hit (where the band stops and slams back in, on the first beat of the chorus, or step by step on ダメ, ダメ), holds with a slight creep and opens again on a later hit. Choose moments where the singer strikes a pose; the guitarist or the bassist may be cut a little by the edge there, the singer is what matters. Where all three play to one another (0:35-0:41) the picture stays whole; keep the head clear of the lettering and be back at the full picture before a figure of the anime comes. `smear` adds the blur of a real fast zoom. No shaking.
- Figures of the anime stand in the room itself, behind the band (`ghosts` in the plan, drawn by `ghosts.py`): the leads in the order Momo, Okarun, the Evil Eye, Aira, each about as often, straight in their changed looks - no transformation shown. Momo casts her power in her school uniform (`momo.py`), Okarun (`okarun.py`) looks straight out of his burning collar, the Evil Eye (`leads.py`) stares down, Aira (`aira.py`) stands half length with her long hair flying; in the last chorus Momo's grandmother Seiko with her bat, and later on "見つけた" (found it) Turbo Granny, the lucky cat (`grannies.py`), each alone: the two side by side looked odd to the band. Go through the cast before a first draft: the band missed these two. The band keeps its own colours; the figures take on a little of the stage light.
  - What did not work: startled or comic faces, the old couple, JIJI turning into the Evil Eye (the look between the two did not read as him), Aira standing with a hand on her hip, Okarun seen from above, Aira as a head alone. Strong poses with a body (head and shoulders at least) at an upright angle do.
  - Stills come from the anime's official site and news pages; use them only from about 1900 px width up, shop banners of 508 px turn to mush at this size. Clean character art of about 1000 px can be drawn four times larger by `enlarge.py` (Real-ESRGAN anime 6B).
  - `ghost_cut.py KIND WORK_FOLDER/gh/NAME ...` prepares them (`figure`, `cut` with masks of BiRefNet; `face`; `saucer`). `track.py` measures how the hand camera moves (`WORK_FOLDER/tr/NAME.json`) so that they keep their place.
  - The people masks of the fixed camera are made from an enlarged crop of the band and put back at its place. In red and blue light one working size of `matte.py` misses people: run .4, .55 and .8 and keep the lightest of the three.
  - Where the mask takes a piece of the stage for a person (a ceiling lamp above a raised fist), name that piece in `stage`.
- Ending: once the song is sung, the saucer comes down and its ray opens; the spoken line is sucked up character by character (fifth value of `say`), the light takes the picture (`swallow`), runs together into an eclipse and leaves the title in space, the saucer flying off (`space.py`, its pictures from `space_layers.py`). A title alone on black looked empty. The people themselves are not moved.

## シルエット (`silhouette/`)

Built on the renderer of `kakumei/`. The edit list itself (words and their times) is not kept here: it is made in the work folder, because the lyrics belong to their writers.

1. `scenes.sh RECORDING OUT` cuts the scenes out of the supplied screen recording; the player's edges, its button and the corner mark stay outside.
2. `../kakumei/matte.py` makes the film of the people, `../kakumei/track.py` follows the hand camera, so that things can stand behind the band.
3. `sun.py MODEL FRAME OUT` cuts the three figures out of one supplied frame and sets them as shadows before a setting sun (`ghosts` in the plan).
4. `plate.py FRAME TITLE OUT` prepares the ending. With `photo` in the plan the band's last picture lies in the photo frame first; without it (what the band chose) the live picture passes straight into the title on its own sky.
5. `film.py PLAN OUT.mp4 [--range a,b | --stills t,...]` draws the film; `brush.py` writes the words stroke by stroke and blows them away with the leaves.

Things learnt: a panel starts at the very top of the picture (`R.TOP = 0`), else a black bar stays above it; white brush words need a dark edge on bright scenes (`ink_on`); no puffs of smoke over the audience; no page of many small fields at the start (it looked untidy), one whole picture on every second beat instead. Use each drawn scene once in a film, also when two cuts carry different names (`naru` and `smile` are the same shot). `held.py PLAN.json` lists clips that run out before their shot ends and drawings that stand still: cut a longer clip, or give the drawing a slow push (fifth value of its entry). `veil` in the plan lays a drawn scene half transparent over the live picture (soft below it, thicker around one point): for a hand on the phone, carried over into the next shot. The wide camera is rebuilt with `fuwafuwa/smooth.py` because its file repeats every fifth picture. `sway` in the plan lets the live picture swing with the beat and moves the lens to the singer and back.
