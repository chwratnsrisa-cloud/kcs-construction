#!/bin/bash
# bash render.sh 01 WORKDIR ["0 44 88 ..."] : renders 44-frame parts (all, or only those listed), four browsers at a time, joins them with WORKDIR/mix.wav
N=$1;D=$2;M=$(python3 -c "import re;print(round(float(re.search(r'END[:=]([\d.]+)',open('ep$N/scene.js').read())[1])*30))");L=${3:-$(seq 0 44 $((M-1)))};mkdir -p $D/fr
for i in $L;do e=$((i+44));[ $e -gt $M ]&&e=$M;echo $(printf %04d $i) $i $e;done|xargs -P4 -L1 bash -c 'node rend.js "ep.html?ep='$N'" full '$D'/fr/$0.mp4 $1-$2 >'$D'/fr/$0.log 2>&1'
grep -L "page errors 0" $D/fr/*.log
for p in $(ls $D/fr/*.mp4);do echo "file '$p'";done >$D/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -i $D/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart kcs-ep$N.mp4;ls -la kcs-ep$N.mp4
