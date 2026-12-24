#!/bin/bash
# real.sh edited.mp4 raw.mp4 : cuts the real-site shots used in the ad into frames (img/real)
A=$1; B=$2; mkdir -p img/real; cut(){ ffmpeg -v error -y -ss $3 -i $2 -frames:v $4 -vf "fps=30,$5" -q:v 4 img/real/$1_%02d.jpg; }
BAND="crop=675:1200:22:64,scale=1080:1920:flags=lanczos,unsharp=5:5:.5,eq=contrast=1.05:saturation=1.08"
FULL="scale=1080:1920:flags=lanczos,unsharp=5:5:.5,eq=contrast=1.06:saturation=1.1:gamma=1.06"
cut own1 $A 8.95 22 "$BAND" & cut lay $A 18.48 18 "$BAND" & cut foot $A 48.05 22 "$BAND" & cut walk $B 0.1 42 "$FULL" & wait
cut chk $B 13.6 36 "$FULL" & cut dig $A 50.4 17 "$BAND" & cut roof $A 72.75 20 "$BAND" & cut mat $B 9.3 46 "$FULL" & wait
