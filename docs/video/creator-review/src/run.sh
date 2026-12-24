cd /tmp/claude-0/s/186562664521/scratchpad/kv1
node rend.js full 0 1780 p1.mp4 > r1.log 2>&1 &
node rend.js full 1780 3560 p2.mp4 > r2.log 2>&1 &
node rend.js full 3560 5337 p3.mp4 > r3.log 2>&1 &
wait; echo ALLDONE
