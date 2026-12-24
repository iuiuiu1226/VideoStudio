# run.sh PY CLIPDIR WORK NAME : four parts side by side, then joined with the reference sound
PY=$1; C=$2; W=$3; N=$4; H=$(dirname "$0"); i=0; pids=""
for r in 0,142 142,365 365,490 490,636; do "$PY" -I "$H/cut.py" "$C" "$W/part$i.mp4" $r & pids="$pids $!"; i=$((i+1)); done
for p in $pids; do wait $p || exit 1; done
printf "file 'part%s.mp4'\n" 0 1 2 3 > "$W/parts.txt"
ffmpeg -nostdin -v error -y -f concat -i "$W/parts.txt" -i "$C/0/v" -map 0:v -map 1:a:0 -c:v copy -af "atrim=0.7:21.90,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=21.17:d=0.03" -c:a aac -b:a 256k -movflags +faststart "$W/$N.mp4"
