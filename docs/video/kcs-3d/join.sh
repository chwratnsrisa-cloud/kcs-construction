#!/bin/bash
# join.sh dir out.mp4 part1 part2 ... : joins the rendered parts, adds mix.wav, faststart
D=$1;O=$2;shift 2;for p in "$@";do echo "file '$D/$p'";done>$D/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -i $D/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O
