#!/usr/bin/env bash
# Trim the CapCut outro (black logo screen) and append the poster as the ending.
# No background music: original voice audio is kept, the poster section is silent.
# Usage: build_poster_ending.sh <input.mov> <poster.jpg> <output.mp4>
set -euo pipefail
IN="$1"; POSTER="$2"; OUT="$3"

CUT=9.716667      # first black CapCut frame (frame 584 @ 60fps)
XFADE=0.5         # cross-fade length into the poster
POSTER_DUR=5      # poster on screen (incl. fade-in)
OFFSET=$(awk "BEGIN{print $CUT-$XFADE}")
TOTAL=$(awk "BEGIN{print $CUT-$XFADE+$POSTER_DUR}")

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT

# 1080x1920 end card: poster fitted to width over a blurred, darkened copy of itself
ffmpeg -v error -y -i "$POSTER" -filter_complex \
  "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.08[bg];\
   [0]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" \
  -frames:v 1 "$TMP/endcard.png"

ffmpeg -v error -stats -y -i "$IN" -loop 1 -framerate 60 -t "$POSTER_DUR" -i "$TMP/endcard.png" -filter_complex \
  "[0:v]trim=end=$CUT,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=60,format=yuv420p,setsar=1[v0];\
   [1:v]scale=out_range=tv,fps=60,format=yuv420p,setsar=1[v1];\
   [v0][v1]xfade=transition=fade:duration=$XFADE:offset=$OFFSET[v];\
   [0:a]atrim=end=$CUT,asetpts=PTS-STARTPTS,afade=t=out:st=$OFFSET:d=$XFADE,aresample=48000,apad=whole_dur=$TOTAL[a]" \
  -map "[v]" -map "[a]" -t "$TOTAL" \
  -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -movflags +faststart "$OUT"
