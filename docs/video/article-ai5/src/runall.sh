#!/bin/bash
cd "$(dirname "$0")"
r(){ for k in "$@"; do TL=X${k}_tl.json node rend8.js full X${k}_v.mp4 > rend_X$k.log 2>&1; done; }
r V CTA & r C I & r D S A O & wait
echo ALLDONE
