#!/bin/bash
# all.sh workdir out.mp4 : renders the ad in 32 parts, 4 at a time, joins them with workdir/mix.wav
D=$1; mkdir -p $D/fr; for ((i=0;i<1392;i+=44)); do e=$((i+44)); [ $e -gt 1392 ] && e=1392; echo $(printf %04d $i) $i $e; done | xargs -P4 -L1 bash -c 'node rend.js ad.html full '$D'/fr/$0.mp4 $1-$2 >'$D'/fr/$0.log 2>&1'
grep -L "page errors 0" $D/fr/*.log
for p in $(ls $D/fr/*.mp4); do echo "file '$p'"; done > $D/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -i $D/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart $2; ls -la $2
