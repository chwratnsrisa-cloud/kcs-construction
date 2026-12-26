# bash pack.sh clip : smaller final file with the newest sound
S=/tmp/claude-0/s/186562664521/scratchpad;d=$1
ffmpeg -v error -y -f concat -safe 0 -i $S/$d.txt -i $S/$d.wav -map 0:v -map 1:a -c:v libx264 -preset faster -crf 21 -threads 2 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $d/$d.mp4
echo "$d $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,duration -of csv=p=0 $d/$d.mp4) $(du -m $d/$d.mp4|cut -f1)MB $(ffmpeg -hide_banner -i $d/$d.mp4 -vf blackdetect=d=0.2:pix_th=0.05,freezedetect=n=-60dB:d=1 -af ebur128=peak=true -f null - 2>&1 | grep -E 'black_start|freeze_start|^ +(I|Peak):'|tr -s ' \n' ' ')"
