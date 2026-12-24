# ふわふわ時間 cover

The crowd and the band come first. No anime during the opening title (0-8.4). The user chose three clips: the lead in profile at 18.5, the whole band in the classroom at 29.55, the lead singing alone at 39.85. The user also asked for: no anime at 37, 58 and 113; bass (65.5), drums (66.8) and guitar (68.1) close-ups that lead into the solo, changing on the beat; a cute embarrassed face of the lead at 90, where the voice wobbles. The anime band playing together is double-exposed over the ceiling above the real band (one or two characters over more of the picture). The guitar solo, 70.8-87.5, is the guitarist alone: full frame, no anime, no split picture. Floating pastel lyrics; ends on the anime logo. Version 1 put the anime inside small clouds; the user found that out of place.

1. Prepare a work folder (see the text at the top of `make_show.py`). All clips are 30 fps copies. Anime crops: `a3` 860:440:50:0, `a4` 1040:588:120:0, `a5` 524:730:0:112, `a5s` 512:362:0:398 from 14.5 s, `a6` 520:330:0:416, `a7` 500:281:20:416. Every anime stretch stays inside one shot of the anime unless the cut is wanted.
2. `smooth.py range front.mp4 front1.mp4 55.8 59.8` (also `front2` 94.5-100.9, `front3` 106.5-111.5, and `a3.mp4 a3r.mp4` 196.5-200.3 at speed .8) rebuilds the fixed camera, whose file is 24 fps stored as 30 with every fifth frame repeated. `smooth.py single` makes in-between pictures for the few single repeats in the other two cameras.
3. `make_logo.py FRAME.png WORK/logo.png`, then `make_show.py WORK` writes `WORK/show.json` and checks the lyrics against `lyr.txt`.
4. `render.py WORK/show.json WORK/part.mp4 --range a,b` renders picture only; run several ranges at once and join them. `--stills t1,t2 ig` draws frames with the area Instagram covers shaded red.
5. `render.py` writes a high-quality master (CRF 14); encode it once more in two passes at 5.7 Mbit/s to stay under 100 MB.
6. Sound is the moving camera's own recording, unprocessed apart from a 0.12 s fade at the very end.

Timing: the song runs at a steady 180 bpm, first beat at 0.132 s. Camera changes dissolve over 0.24 s around a beat. The stage camera is 0.075 s behind the moving camera's clock and the fixed camera 1.467 s ahead (cross-correlation, the same in four parts of the song). Footage always plays at natural speed.

Crowd moments: arms and light sticks in the opening, pointing crowd in the verses, overhead clapping at 61.5-70.8 (no anime), band above and crowd below in one picture during the bridge (93.5), the crowd dancing from 112 to the end.
