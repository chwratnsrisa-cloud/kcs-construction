#!/bin/bash
# bash render.sh WORKDIR 1 2 3 ... : draws the episodes in parts (4 browsers at a time), then joins each with its sound into out/
W=$1;shift;mkdir -p out;for n in "$@";do mkdir -p $W/u$n;for c in $(node cuts.mjs $n);do echo "$n $c";done;done|xargs -P4 -L1 bash -c 'o='$W'/u$0/$(printf %05d ${1%-*});[ -f $o.ok ]||{ node rend.js "ep.html?ep=$0" full $o.mp4 $1 >$o.log 2>&1;grep -q "page errors 0" $o.log&&touch $o.ok; }'
for n in "$@";do python3 mix.py $n $W/z$n >/dev/null;c=$(node cuts.mjs $n|wc -l);k=$(ls $W/u$n/*.ok|wc -l);[ $c = $k ]||{ echo "EP$n MISSING PARTS $k/$c";continue; };for p in $W/u$n/*.mp4;do echo "file '$p'";done >$W/u$n/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/u$n/l.txt -i $W/z$n/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 21 -preset veryfast -threads 4 -pix_fmt yuv420p -r 30 -c:a aac -b:a 160k -ar 48000 -shortest -movflags +faststart out/kcs-s20-ep$(printf %02d $n).mp4;ls -la out/kcs-s20-ep$(printf %02d $n).mp4|cut -d' ' -f5-;done
