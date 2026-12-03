#!/usr/bin/env bash
# Build a 1080x1920 poster end card: the poster is scaled to <scaled_width>,
# a 1080-wide window starting at <crop_x> is kept, and any space left above/
# below is filled with a blurred, darkened copy of the poster.
# Usage: make_endcard.sh <poster.jpg> <scaled_width> <crop_x> <out.png>
#   Park poster (full-bleed, text safe):  scaled_width=1358 crop_x=128
#   Blackboard poster (text near edges):  scaled_width=1147 crop_x=30
set -euo pipefail
POSTER="$1"; SW="$2"; CX="$3"; OUT="$4"
ffmpeg -v error -y -i "$POSTER" -filter_complex \
  "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.08[bg];\
   [0]scale=$SW:-2:flags=lanczos,crop=1080:'min(ih,1920)':$CX:'(ih-min(ih,1920))/2'[fg];\
   [bg][fg]overlay=0:(H-h)/2" -frames:v 1 "$OUT"
