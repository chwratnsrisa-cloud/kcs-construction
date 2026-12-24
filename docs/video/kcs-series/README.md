# K.C.S series: 10 episodes
`plan.py` holds scripts, storyboards and captions (writes `plan.md`). One player, one folder per episode.

1. `python3 voice.py ep01 WORK 1.1 lead0,lead1,..` places `aud/ep01/*.mp3` and writes `env.json`, `phr.json`
2. `ep01/scene.js` = scenes, camera, text; `ep01/sfx.py` = effects; `python3 mix.py ep01 WORK`
3. `bash prev.sh "ep.html?ep=01" "0 30 60" out.jpg 3` previews frames
4. `bash real.sh raw.mp4`, then `bash render.sh 01 WORK` makes `kcs-ep01.mp4`; `node cover.js 01` makes the cover

`lib.js` holds the parts shared by EP.2 on (subtitles, camera moves, phone, end card, props). `bash all.sh SCRATCH "02 03"` renders several episodes in a row.

## Full-screen openings
`epNNh/` is a 3-4 second opening that replaces the first scene of `epNN` (helpers in `hook.js`; same `voice.py` and `mix.py` steps with `ep01h`).
`bash hooks.sh SCRATCH "01 02"` renders them; `bash join.sh SCRATCH "01 02"` cuts the body at its first scene change and writes the final `kcs-epNN.mp4`. Run it after `render.sh`, which writes the version without the opening.
