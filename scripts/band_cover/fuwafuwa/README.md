# ふわふわ時間 cover

The crowd and the band come first; clouds with anime inside and floating pastel lyrics are the only decoration. Ends on the anime logo.

1. Prepare a work folder (see the text at the top of `make_show.py`). All clips are 30 fps copies. Anime crops: `a3` 860:440:50:0, `a4` 1040:588:120:0, `a6` 520:330:0:416, `a7` 500:281:20:416.
2. `make_logo.py FRAME.png WORK/logo.png`, then `make_show.py WORK` writes `WORK/show.json` and checks the lyrics against `lyr.txt`.
3. `render.py WORK/show.json WORK/part.mp4 --range a,b` renders picture only; run several ranges at once and join them. `--stills t1,t2 ig` draws frames with the area Instagram covers shaded red.
4. `render.py` writes a high-quality master (CRF 14); encode it once more in two passes at 5.7 Mbit/s to stay under 100 MB.
5. Sound is the moving camera's own recording, unprocessed apart from a 0.12 s fade at the very end.

Timing: the song runs at a steady 180 bpm, first beat at 0.132 s; cuts sit on beats. The stage camera is 0.075 s behind the moving camera's clock and the fixed camera 1.467 s ahead (cross-correlation, the same in four parts of the song). Whip pans that were only blur are replaced by another camera or by the same crowd shot slowed down a little.

Crowd moments: arms and light sticks in the opening, pointing crowd in the verses, overhead clapping at 61.5-70.8, band above and crowd below in one picture during the solo (77.5) and the bridge (93.5), the crowd dancing from 112 to the end.
