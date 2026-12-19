# bikefree audio sources (music-sound-test, 19 Dec 2026)

These scripts make the sound files offline; run them from one work folder outside the repo. The app plays the results in `audio/` (`js/sound.js`): `menu.mp3` is `music5.py`'s `legs_synth` (Good Legs, electronic; loop points from `out/m4.json` in `MENU`), and the events are the `cue_*` files of `cues.py` and `cues2.py` (`ach_small`, `ach_big`, `lastkm`, `seg_done` and `tour_win` are `achievement`, `achievement-big`, `last-km`, `segment-done` and `tour` in the app). Check them in the app with `node tools/sound_app_check.mjs`.

- `synth.py`, `music.py`, `cues.py`: menu music and ride cues, rendered from recorded instruments. Needs `src/vcsl` (github.com/sgossner/VCSL) and `src/vsco` (github.com/sgossner/VSCO-2-CE), both CC0. `python3 music.py [first_light open_road grand_depart]`, then `python3 cues.py`.
- `music2.py`, `cues2.py`: round two (First Light reworked three ways, Coast Road, High Pass, 14 more event sounds). Run the same way.
- `music3.py`: round three (Roll Out, Tailwind, Good Legs). An opening that plays once, then a loop; it writes the loop points to `out/m3.json`.
- `music4.py`: round four, five variations on Good Legs. Same output as `music3.py`, loop points in `out/m4.json`.
- `music5.py`: round four, electronic side (two on Good Legs, plus Glide), synths rendered offline. Adds its loop points to `out/m4.json`, so run it after `music4.py`.
- Ride ambience is on hold (19 Dec 2026); the next three scripts are kept for later.
- `fetch_recordings.py <id> …`: field recordings by Internet Archive id (Radio Aporee), with their licence, into `raw/`. Use only items marked public domain.
- `scan.py`: what a recording holds (YAMNet, `yam/y.onnx`, `yam/map.csv`), its level, rumble and clipping. Expects 44.1 kHz stereo WAVs in `wav/`.
- `cut.py`: picks the cleanest stretch of each, loops it without a seam, sets its loudness.
- `recordings.json`: every recording used, with its source, author and licence.
