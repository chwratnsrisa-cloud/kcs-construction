#!/bin/bash
# bash real.sh raw.mp4 : cuts the real-site shots used in the series into img/real
F="scale=1080:1920:flags=lanczos,unsharp=5:5:.5,eq=contrast=1.06:saturation=1.1:gamma=1.08";mkdir -p img/real
for q in "walk 0.1 54" "chk 12.75 60" "mat 9.4 78";do set -- "$1" $q;ffmpeg -v error -y -ss $3 -i "$1" -frames:v $4 -vf "fps=30,$F" -q:v 4 img/real/$2_%03d.jpg;done
