#!/bin/bash
# scenes.sh RECORDING OUT_FOLDER : cuts the drawn scenes out of the screen recording (2622x1206), 30 pictures a second.
# name, start, seconds of film, slower by, crop w:h:x:y (the player's edges, the button and the corner mark stay outside)
one() { set -- $1; f=$O/$1.mp4; [ -s $f ] && return; ffmpeg -nostdin -v error -y -threads 2 -ss $2 -t 0$3 -i "$V" -an -vf "crop=$5,setpts=$4*PTS,fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1" -c:v libx264 -preset veryfast -crf 13 -g 15 -bf 0 -threads 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 $f; echo "$1 $(ffprobe -v error -select_streams v -show_entries stream=nb_frames,width,height -of csv=p=0 $f)"; }
export V=$1 O=$2; export -f one; mkdir -p $O; F=1900:1074:240:50; P=1880:940:240:50
printf '%s\n' "saku 8.2 1.7 1 $F" "naru 21.3 1.4 1.4 $F" "sasu 152.35 .5 5 $F" "kaka 153.5 .4 6 $F" "tsuna 89.82 .034 1 1700:900:240:50" \
 "ramen 11.76 .2 6 1840:930:280:50" "laugh 152.08 .14 14.5 1500:1074:640:50" "dango 74.48 .46 3 1960:960:240:50" "swing 13.0 1.3 1.6 $P" "swing2 14.4 1.4 1.5 $F" "trio 44.45 .8 2.2 1960:1000:240:50" "jira 52.02 .34 6 $F" "carry 205.2 .75 2 $F" \
 "photo 154.1 .4 5 1960:1000:240:50" "grow 94.82 1.2 1.5 1960:1000:240:50" "ksaku 2.46 .22 6 $F" "knaru 155.0 .9 1 $F" "ksasu 154.5 .4 2 $F" "gnaru 177.8 .35 3.5 $F" "gsasu 27.2 .9 1.2 $F" \
 "smile 21.25 1.95 1.04 $F" "leaf1 99.15 1.5 1 $F" "leaf2 100.85 .85 1.2 $F" "leaf3 102.75 .75 1.2 $F" "seal 54.08 .19 4 1900:1000:240:120" "clone1 108.18 .55 2 $F" "clone2 125.12 1.1 1.4 $F" "clone3 188.35 .6 2 $F" "team 151.2 .7 1 2140:1074:240:50" "logo 23.3 2.2 1 2140:1074:240:50" "stand 194.0 .9 1.5 $F" "fierce 106.4 .5 1.5 $F" | xargs -P 2 -I{} bash -c 'one "{}"'
