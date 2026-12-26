# bash build.sh clip : render in 4 parallel parts, join, add sound, check black/freeze/loudness
S=/tmp/claude-0/s/186562664521/scratchpad;d=$1;N=$(python3 -c "import json;print(json.load(open('$d/tl.json'))['N'])");Q=$(((N+3)/4));export NODE_PATH=$(npm root -g)
for i in 0 1 2 3;do b=$(((i+1)*Q));[ $b -gt $N ]&&b=$N;node rend.js $d $S/$d-$i.mp4 $((i*Q)) $b & done;wait
for i in 0 1 2 3;do echo "file '$S/$d-$i.mp4'";done > $S/$d.txt
ffmpeg -v error -y -f concat -safe 0 -i $S/$d.txt -i $S/$d.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart $d/$d.mp4
echo "== $d N=$N"; ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,nb_read_packets,duration,sample_rate -of csv=p=0 $d/$d.mp4
ffmpeg -hide_banner -i $d/$d.mp4 -vf blackdetect=d=0.2:pix_th=0.05,freezedetect=n=-60dB:d=1 -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_(start|dur)|^ +(I|Peak):"
