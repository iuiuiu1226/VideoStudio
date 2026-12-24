# Swapping in the camera originals

The first versions of the three covers were cut from uploads that the phone app had squeezed to 720p (1.3-2.2 Mbit/s). The originals are 4K HLG HDR at about 30 Mbit/s and have the same frames, so only the picture source changes: cuts, lyrics, anime and sound stay as approved.

1. `match_colour.py ORIGINAL COPY OUT.cube` fits a colour table from pixel pairs of the same frames, so the HDR original gets the colours of the approved version.
2. `convert.sh ORIGINAL OUT.cube CLIP.mp4 WIDTH [first frame, count]` writes the working clip. Width = 1080 x the largest zoom used on that camera.
3. ぐらでーしょん and ふわふわ時間 use relative crop positions: point `sources` at the new clips. メガネを外して keeps its 720p plan coordinates and gets `"src_scale"` (clip width / 720).

Always check an upload's resolution and bit rate before editing; long phone clips need a Google Drive link to arrive untouched.
