#!/usr/bin/env bash
# Trim a clip at <cut_seconds>, burn in subtitles, and cross-fade into a
# 1080x1920 poster end card (see make_endcard.sh). No background music: the
# original voice audio is kept and the poster section is silent.
# Usage: build_poster_ending.sh <input> <endcard.png> <subtitles.ass> <cut_seconds> <output.mp4>
#   Video 1 (CapCut export): cut=9.716667 (first frame of the CapCut black outro)
#   Video 2 (IMG_5968.MOV):  cut=6.8      (just before the group breaks the pose)
#                            AUDIO_FADE_AT=6.06 AUDIO_FADE_DUR=0.16 (mute background
#                            noise right after the shout "拿回來！")
# Optional env: AUDIO_FADE_AT / AUDIO_FADE_DUR (default: fade with the cross-fade)
# Needs fonts-noto-cjk-extra (Noto Sans CJK TC Black) for the subtitles.
set -euo pipefail
IN="$1"; ENDCARD="$2"; SUBS="$3"; CUT="$4"; OUT="$5"

XFADE=0.5         # cross-fade length into the poster
POSTER_DUR=5      # poster on screen (incl. fade-in)
OFFSET=$(awk "BEGIN{print $CUT-$XFADE}")
TOTAL=$(awk "BEGIN{print $CUT-$XFADE+$POSTER_DUR}")
AF_AT="${AUDIO_FADE_AT:-$OFFSET}"; AF_DUR="${AUDIO_FADE_DUR:-$XFADE}"

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
cp "$SUBS" "$TMP/subs.ass"

ffmpeg -v error -stats -y -i "$IN" -loop 1 -framerate 60 -t "$POSTER_DUR" -i "$ENDCARD" -filter_complex \
  "[0:v:0]trim=end=$CUT,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=60,ass=$TMP/subs.ass,format=yuv420p,setsar=1[v0];\
   [1:v]scale=out_range=tv,fps=60,format=yuv420p,setsar=1[v1];\
   [v0][v1]xfade=transition=fade:duration=$XFADE:offset=$OFFSET[v];\
   [0:a:0]atrim=end=$CUT,asetpts=PTS-STARTPTS,afade=t=out:st=$AF_AT:d=$AF_DUR,aresample=48000,apad=whole_dur=$TOTAL[a]" \
  -map "[v]" -map "[a]" -t "$TOTAL" \
  -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -movflags +faststart "$OUT"
