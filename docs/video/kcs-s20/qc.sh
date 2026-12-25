#!/bin/bash
# qc.sh N : checks one finished file (size, rate, length, loudness, black or frozen picture) and tiles one frame every 1.5 s
f=out/kcs-s20-ep$(printf %02d $1).mp4;D=$2;s=$(ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,nb_frames -show_entries format=duration -of csv=p=0 $f|tr '\n' ' ')
ffmpeg -hide_banner -i $f -vf "blackdetect=d=0.2:pix_th=0.08,scale=270:-1,freezedetect=n=-58dB:d=0.7" -af ebur128=peak=true -f null - 2>$D/q$1.log
echo "EP$1 $s | $(grep -E '^ +I:' $D/q$1.log|tail -1|xargs) | $(grep -E '^ +Peak:' $D/q$1.log|tail -1|xargs) | black $(grep -c black_start $D/q$1.log) | freeze $(grep -c freeze_start $D/q$1.log)"
ffmpeg -v error -y -i $f -vf "fps=1/1.5,scale=180:-1,tile=10x6" -frames:v 1 $D/g$1.jpg
