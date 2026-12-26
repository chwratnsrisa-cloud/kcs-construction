# bash prev.sh clip : one frame per phrase on a sheet
S=/tmp/claude-0/s/186562664521/scratchpad;d=$1;FR=$(python3 -c "import json;print(','.join(str(int((q['a']+(q['z']-q['a'])*.6)*30)) for q in json.load(open('$d/tl.json'))['q']))")
rm -rf $S/pv_$d;timeout 100 node rend.js $d prev $FR $S/pv_$d;node rend.js $d cover $d/cover.jpg;montage $(ls -v $S/pv_$d/*.jpg) $d/cover.jpg -tile 8x -geometry 240x427+3+3 $S/pv_$d.jpg
