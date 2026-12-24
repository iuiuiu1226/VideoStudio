#!/bin/bash
# convert.sh ORIGINAL TABLE.cube OUT.mp4 WIDTH [first frame, frame count]
# Working clip for the renderers: resized from the 4K camera original, colours matched to the approved look (match_colour.py), 30 fps, high quality. Runs in 4 parts at once.
M=bt709; ffprobe -v error -select_streams v:0 -show_entries stream=color_space -of csv=p=0 "$1" | grep -q 2020 && M=bt2020
F=${5:-0}; N=${6:-$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$1" | tr -d ,)}; T=$(mktemp -d "$(dirname "$3")/conv.XXXX"); Q=$(( (N + 3) / 4 ))
for i in 0 1 2 3; do a=$((F + i * Q)); n=$((N - i * Q)); [ $n -gt $Q ] && n=$Q; [ $n -le 0 ] && continue; echo "file '$i.mp4'" >> "$T/l.txt"
  ffmpeg -nostdin -v error -y -threads 2 -ss $(python3 -c "print(max(0,($a-.5)/30))") -i "$1" -an -frames:v $n -vf "scale=$4:-2:flags=lanczos:in_color_matrix=$M,format=gbrp10le,lut3d=$2:interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setpts=N/30/TB" -r 30 \
   -c:v libx264 -preset superfast -crf 9 -g 15 -bf 0 -threads 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$T/$i.mp4" & done; wait
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$T/l.txt" -c copy "$3" && rm -r "$T"
echo "$(basename "$3"): $(ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv=p=0 "$3") of $N frames"
