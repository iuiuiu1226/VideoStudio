#!/bin/bash
# The scenes of the official lyric film that plan.py uses.      usage: scenes.sh OFFICIAL.mp4 OUT_FOLDER
# name, second of the band's film it begins at, length, official time minus the band's (measured on the sound: 89.43 s, 89.6 s from the second verse on)
F=$1; O=$2; mkdir -p "$O"
while read -r n t l d; do
  ffmpeg -nostdin -v error -y -ss "$(python3 -c "print(round($t+$d,3))")" -t "$(python3 -c "print($l+.2)")" -i "$F" -an -vf "fps=30,crop=2136:1200,scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1" -frames:v "$(python3 -c "print(round($l*30))")" \
    -c:v libx264 -preset superfast -crf 12 -g 15 -bf 0 -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$O/$n.mp4"
done <<'LIST'
break1 5.8 1.8 89.427
break2 11.0 3.6 89.424
break3 16.2 1.9 89.423
all 24.4 2.3 89.422
heart 29.6 4.4 89.42
eye 42.8 1.4 89.432
stay 46.0 6.8 89.445
torii 90.0 2.4 89.43
sent 58.6 3.4 89.44
two 61.7 7.6 89.6
hot 70.4 2.4 89.6
roar 80.7 2.0 89.6
guard 83.2 3.0 89.6
last 87.0 4.0 89.6
end 96.7 4.7 89.6
LIST
# pop.mp4 (the four leads one after the other, plan.py at 12.267) is 3.2 s of the first season's opening from 8.0 s, cut the same way
