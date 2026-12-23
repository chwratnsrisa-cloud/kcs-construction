#!/bin/bash
set -e
cd "$(dirname "$0")"
mux(){ ffmpeg -v error -y -i X$1_v.mp4 -i X$1_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -af apad -shortest X$1_f.mp4; }
for k in I V D A S C O CTA; do mux $k; done
for k in V D A S C; do
  printf "file 'X%s_f.mp4'\nfile 'XCTA_f.mp4'\n" $k > l_$k.txt
  ffmpeg -v error -y -f concat -safe 0 -i l_$k.txt -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart short_$k.mp4
done
printf "file 'X%s_f.mp4'\n" I V D A S C O > l_main.txt
ffmpeg -v error -y -f concat -safe 0 -i l_main.txt -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart main_v.mp4
# 16:9: blurred background + centered vertical video + chapter side panels
python3 - <<'PY'
import json,subprocess
secs=['I','V','D','A','S','C','O'];t=0;win=[]
for k in secs:
  d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'X{k}_f.mp4'],capture_output=True,text=True).stdout)
  win.append((k,t,t+d));t+=d
inp=' '.join(f'-loop 1 -i ov_{k}.png' for k in secs)
fc='[0:v]split=2[a][b];[a]scale=1920:-2,crop=1920:1080,boxblur=28:2,eq=brightness=-0.12:saturation=1.2[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[v0];'
for j,(k,a,b) in enumerate(win):
  fc+=f"[v{j}][{j+1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})':shortest=1[v{j+1}];"
fc=fc.rstrip(';')
cmd=f"ffmpeg -v error -y -i main_v.mp4 {inp} -filter_complex \"{fc}\" -map [v{len(win)}] -map 0:a -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -r 30 -c:a copy -movflags +faststart -t {t:.3f} main_169.mp4"
open('cmd169.sh','w').write(cmd);print('total',round(t,2))
PY
bash cmd169.sh
echo FINALDONE
