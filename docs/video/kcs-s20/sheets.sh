#!/bin/bash
# sheets.sh OUTDIR ep ep ... : one preview per camera angle, up to 4 episodes side by side at the same time
D=$1;shift;mkdir -p $D;printf '%s\n' "$@"|xargs -P4 -I{} bash -c 'P=$(mktemp -d);F=$(node all.mjs {});timeout 170 node rend.js "ep.html?ep={}" prev "${F// /,}" $P 2>&1|grep -v "errors 0"|head -5;n=$(echo $F|wc -w);ffmpeg -v error -y -pattern_type glob -i "$P/*.jpg" -vf "scale=200:-1,tile=9x$(((n+8)/9))" -frames:v 1 '$D'/s{}.jpg'
