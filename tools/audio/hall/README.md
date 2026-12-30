# How the hall's sounds were made (30 Dec 2026)

Kept as they were run, for anyone who wants another chant or line. They expect a working folder with the recordings named in `audio/hall/SOURCES.md` under `src/raw` and `src/fans`; nothing in the app needs them.

- `lib.py` filters, echo, levels, mp3 · `beds.py`, `sounds2.py`, `bell2.py` crowds, real fans, claps, bell, countdown · `soccer.py` soccer fans and vuvuzelas · `chants.py` the two chants made from voices.
- `script3.py` (with `script2_r2.py`) the commentators' lines · `gen5.py` speaks them (Chatterbox) · `pick5.py` picks the best take by words, accent, speed and pitch · `mic2.py`, `mic5.py` write `audio/hall/voices.mp3` and `js/hall-sound/commentary.js`.
- **Never raise or speed up a voice's sample:** the model copies the processing, and the voice sounds sped up.

Add a chant: its mp3 in `audio/hall/`, its name in `CHANTS` in `js/hall-sound/velodrome.js`, a line in `SOURCES.md`. Another route's sound is another file like `velodrome.js`.
