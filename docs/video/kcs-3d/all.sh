#!/bin/bash
# all.sh dir out.mp4 : renders both halves in short parts, 4 at a time, then joins them with dir/mix.wav
D=$1; { for ((i=0;i<258;i+=43)); do echo sample.html a$(printf %04d $i) $i $((i+43)); done; for ((i=0;i<1152;i+=48)); do echo full.html b$(printf %04d $i) $i $((i+48)); done; } | xargs -P4 -L1 bash -c 'node rend.js $0 full '$D'/fr/$1.mp4 $2-$3 >'$D'/fr/$1.log 2>&1'
grep -L "page errors 0" $D/fr/*.log
for p in $(cd $D/fr; ls a*.mp4 b*.mp4); do echo "file '$D/fr/$p'"; done > $D/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -i $D/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart $2; ls -la $2
