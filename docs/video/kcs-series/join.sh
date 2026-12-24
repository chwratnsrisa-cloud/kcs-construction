#!/bin/bash
# bash join.sh SCRATCH "01 02" : new opening (epNNh) + the body from its first cut (CUT below) -> kcs-epNN.mp4
W=$1;declare -A CUT=([01]=99 [02]=59 [03]=96 [04]=87 [05]=117)
for n in $2;do c=${CUT[$n]};V=$(python3 -c "import json,math;print(math.ceil(json.load(open('ep$n/phr.json'))['ph'][1][0][0]*30-.01))"); # V: first frame of the next spoken line; frames before it still show the old subtitle, so hold V
H=$(python3 -c "import re;print(round(float(re.search(r'END[:=]([\d.]+)',open('ep${n}h/scene.js').read())[1])*30))");T=$(python3 -c "import re;print(round(float(re.search(r'END[:=]([\d.]+)',open('ep$n/scene.js').read())[1])*30))")
for p in $(ls $W/s$n/fr/[0-9]*.mp4);do echo "file '$p'";done >$W/s$n/b.txt;for p in $(ls $W/s${n}h/fr/[0-9]*.mp4);do echo "file '$p'";done >$W/s$n/h.txt
f(){ python3 -c "print($1/30)"; }
ffmpeg -v error -y -f concat -safe 0 -i $W/s$n/h.txt -f concat -safe 0 -i $W/s$n/b.txt -i $W/s${n}h/mix.wav -i $W/s$n/mix.wav -filter_complex "[0:v]trim=end_frame=$H,setpts=N/30/TB[a];[1:v]trim=start_frame=$V:end_frame=$T,setpts=N/30/TB,tpad=start=$((V-c)):start_mode=clone,setpts=N/30/TB[b];[a][b]concat=n=2[v];[2:a]atrim=end=$(f $H),asetpts=PTS-STARTPTS,afade=t=out:st=$(f "($H-2)"):d=0.066[x];[3:a]atrim=start=$(f $c):end=$(f $T),asetpts=PTS-STARTPTS,afade=t=in:d=0.02[y];[x][y]concat=n=2:v=0:a=1[z]" -map "[v]" -map "[z]" -r 30 -c:v libx264 -crf 19 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart kcs-ep$n.mp4;ls -la kcs-ep$n.mp4;done
