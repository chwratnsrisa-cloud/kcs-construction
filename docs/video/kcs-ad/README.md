# K.C.S advert (46.4 s)
`ad.html` + `ad.js` draw every frame from time (three.js), reusing the mascot and house in `../kcs-3d`.
1. `python3 voice.py` places the voice lines and writes `env.json` (it needs the scratchpad work folder set in the file)
2. `python3 mix.py` builds the sound, `node qc.js ad.html` checks motion
3. `bash all.sh WORKDIR kcs-ad.mp4` renders, `node cover.js` makes the cover
4. `bash real.sh edited.mp4 raw.mp4` cuts the real-site shots into `img/real` (not stored in git), `part.sh` re-renders only listed parts
