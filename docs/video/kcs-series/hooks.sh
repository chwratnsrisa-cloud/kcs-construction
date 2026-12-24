#!/bin/bash
# bash hooks.sh SCRATCH "01 02" [WORKERS] : renders the full-screen openings epNNh in 28-frame parts
W=$1
for n in $2;do M=$(python3 -c "import re;print(round(float(re.search(r'END[:=]([\d.]+)',open('ep${n}h/scene.js').read())[1])*30))");mkdir -p $W/s${n}h/fr;for i in $(seq 0 28 $((M-1)));do e=$((i+28));[ $e -gt $M ]&&e=$M;echo $n $(printf %04d $i) $i $e $W;done;done|xargs -P${3:-1} -L1 bash -c 'node rend.js "ep.html?ep=$0h" full $4/s$0h/fr/$1.mp4 $2-$3 >$4/s$0h/fr/$1.log 2>&1'
for n in $2;do grep -L "page errors 0" $W/s${n}h/fr/*.log;done;echo hooks done
