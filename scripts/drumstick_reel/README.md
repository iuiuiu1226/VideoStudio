# Drumstick-throw short

Cuts the band's drumstick clips to the sound of a reference reel: each release sits on a kick sound,
each catch lands with the cheer, and a sideways whip joins the drummer to the catcher.

    bash run.sh PYTHON CLIPDIR WORKDIR NAME

`CLIPDIR/0/v` is the screen recording of the reference reel, `CLIPDIR/1/v` to `7/v` the clips
(6 = the drummer's takes). `SHOTS` in `cut.py` holds every cut. Needs numpy, OpenCV and ffmpeg with zscale.
