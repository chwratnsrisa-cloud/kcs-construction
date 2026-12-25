#!/bin/bash
# sheet.sh EP "frames" out.jpg cols [width] : previews, 3 browsers at once
P=$(mktemp -d); read -ra F <<<"$2"; for k in 0 1 2; do l=(); for ((i=k;i<${#F[@]};i+=3)); do l+=("${F[i]}"); done; (IFS=,; [ ${#l[@]} -gt 0 ] && timeout 160 node rend.js "ep.html?ep=$1" prev "${l[*]}" "$P") & done; wait
ffmpeg -v error -y -pattern_type glob -i "$P/*.jpg" -vf "scale=${5:-270}:-1,tile=$4x$(( (${#F[@]}+$4-1)/$4 ))" -frames:v 1 "$3"
