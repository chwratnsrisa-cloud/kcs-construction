# K.C.S 3D clip (v3): real jointed character
- `rig.js` น้องเค: built from shapes in three.js, jointed (hips, spine, head, helmet, eyes, brows, mouth, arms with elbows, 3 fingers + thumb, legs with knees, boots)
- `scene.js` site, house that assembles itself (spread footings, no piles), dust, debris, rings
- `sample.js` / `sample.html` scenes 1-2 (8.7 s): acting, camera, text. `R(frame, blurSamples)` draws one frame
- `full.js` / `full.html` scenes 3-7, `cover.js` cover, `all.sh` renders everything (about 11 min)
- `env.py` places the voice and writes the mouth curve, `mix.py` effects + ducking + loudness, `rend.js` frames to video, `prev.sh` contact sheet, `qc.js` motion checks
- needs `npm i three` (set THREE_DIR) and the Kanit and Anuphan fonts in ~/.fonts
- `aud/vo-all.mp3` is the voice for the whole 40 s clip (AI voice)

Limits: mouth follows loudness, not each syllable. The 3D house is an illustration, not a building plan.
