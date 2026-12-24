# ぐらでーしょん cover

Rainbow lyrics, anime in comic panels, a love-level counter that ends in the anime logo. The band keeps its own colours.

1. Prepare a work folder (see the text at the top of `make_show.py`). Anime crops: opening `crop=588:330:0:414,fps=30`, confession scene `crop=588:384:0:387,fps=30`.
2. `make_logo.py WORK`, then `make_show.py WORK` writes `WORK/show.json` and checks the lyrics against `lyr.txt`.
3. `render.py WORK/show.json WORK/part.mp4 --range a,b` renders picture only; run several ranges at once and join them. `--stills t1,t2 ig` draws frames with the area Instagram covers shaded red.
4. Sound is the close camera's own recording, unprocessed apart from a short fade at the end.

Instagram layout: lyrics stay within x 160-920 and end above y 1500; nothing important above y 204, below y 1600, or at the right edge below y 1020. Panels end near y 620 so there is clear space above the heads. The floor colour starts below the shoes and is off during close-ups.
