#!/bin/bash
# prev.sh "ep.html?ep=01" "f1 f2 ..." out.jpg cols : renders single frames, 3 browsers at once, and tiles them
P=$(mktemp -d); read -ra F <<<"$2"; for k in 0 1 2; do l=(); for ((i=k;i<${#F[@]};i+=3)); do l+=("${F[i]}"); done; (IFS=,; [ ${#l[@]} -gt 0 ] && timeout 100 node rend.js "$1" prev "${l[*]}" "$P") & done; wait
ffmpeg -v error -y -pattern_type glob -i "$P/*.jpg" -vf "scale=${5:-270}:-1,tile=$4x$(( (${#F[@]}+$4-1)/$4 ))" -frames:v 1 "$3"; rm -r "$P"
