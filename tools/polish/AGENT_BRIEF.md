# Brief for a route polisher (one country, one branch)

You polish the fixed cycling routes of one country in bikefree, a browser game (three.js, no build step): an indoor cyclist rides them for half an hour
to two hours, seen from a camera 4.5 m behind the bike. You work alone on your country; three others work on theirs; a coordinator merges, looks at your
photos, and owns everything shared. The owner looks only at the end, so judge your own photos hard.

## The bar
The owner's words on what makes a route good: buildings and towns, landscape and light, variety along the ride. His best photos: Falls Creek km 10.0, Big Sur
km 19.9, Machu Picchu km 4.5, Crown Range km 11.4. His complaints: cities and building models are the game's weak point, repeated or flat ground, weak detail
beside the road, things in the wrong place. Style: warm, softly cartoon, low poly with good shapes; saturated but natural. Not photorealism.
**It must feel like that place.** Someone who has ridden it should recognise the stretch. Look facts up (WebSearch) when unsure: which trees, which houses,
what really stands at that kilometre. Invented race and shop names only; no real brands, logos or riders; real place names are fine.

## Depth: deep
Fix everything worth fixing that your review finds. Expect several new models a route: a landmark that is missing, the local house or barn done well, a
set piece for an empty stretch. A few strong things beat many small ones. Wild country may stay wild: an empty stretch gets a view, a bend with something to
discover, or better ground and planting, not clutter.

## Steps for each route
1. **Review.** Photos at the nine fixed spots are in the folder you are given ("before"). Add 8–16 places of your own (the longest stretches without anything
   new, towns, landmarks, junctions; `python3 tools/polish/score.py <id>` prints where). Look at every picture with Read: make contact sheets (about 730 px a
   picture, 3 wide) so that you really see them. Write down what is weak, ranked, with the metre.
2. **Plan** the changes, then build: faults first (clipping, floating, scale, the same thing in a row), then the empty stretches, then the place's character
   (landmarks, houses, planting, ground), then the towns and the finish.
3. **Photograph again**, the same places, and compare side by side. Iterate until you would show them to the owner. What got worse is undone.
4. **Check** (below), commit, push.

## Where things are
- `tools/<row>_scenes.py` writes `routes/scenes/<id>.json`. **Never edit a scene JSON by hand**: change the script and run it (`python3 tools/japan_scenes.py fuji`).
  The scripts import each other (italy_scenes is the base of nearly all): change only your own row's file. `npm run -s scenes:check` proves script and scene agree.
  Run offline it uses kept heights; when you place things anew with a helper that reads the ground: `BIKEFREE_RECORD=1 python3 tools/<row>_scenes.py <id>` (it has
  network for heights) and commit `tools/sources/heights.bin.gz`.
- Scene fields: `js/world/toolbox/scene-schema.js` (every field with a description) and `TOOLBOX.md`. `place` is the list of placed models (`put(asset, m, side, lateral, …)`).
- The country's models: `tools/blender/<kit>/<kit>.py` → `models/<kit>/*.json`. Blender runs as `/tmp/x/venv/bin/python <script>`. First see how the script takes
  a single kit, and check that a rebuild leaves the models you did not touch unchanged (`git diff --stat`); if it does not, put your new models in a new file beside it.
  Models need levels of detail as their neighbours have; give their surfaces (`osTrim` cells) as the neighbours do. Budget: 300–3,000 triangles near, a landmark up to 12,000.
- `ASSETS.md` lists every model there is: look there before you build. A route can place any kit's model by naming its kit in the scene's `kits`, but a new kit file is a
  download of its own: keep a route's added models under about 1.5 MB.
- Houses near the road come from `roadside/front-row.js` + `models/fronts` by country; street furniture from `roadside/street-furniture.js`; animals from
  `life/regional-herds.js`; road look from `region.js`. Those are shared: not yours to change. A scene can switch them off or steer them (schema).
- Places metres: `atM` is along the built GPX (`routes/parks/<id>.gpx`, 10 m steps). `side`: 'left' / 'right' of the rider. The road is 7 m wide (3.5 m each side).

## Not yours
- Anything outside: your row's `tools/*_scenes.py`, its scenes, its Blender script and kits, and `tools/sources`. No shared JavaScript, no other country, no `fronts.py`.
  **When you need a shared change, write it under "Shared requests" in your report** with the place, the reason and, if you can, the exact fix. Don't work round it badly.
- The road's line, height, distances, climbs, segments, start points, race rules, menu.
- `sw-assets.js`, `ASSETS.md`, `tools/asset-catalog.json`, `package.json`, `PLAN.md`: the coordinator rebuilds them. (A new model file: say so in the report.)
- Merging, pull requests, the main branch.

## Photos
This machine has two processors and no graphics card, shared by all of you.
- **The normal way, GitHub:** commit, then `bash tools/polish/photos.sh <folder> fuji:4700,9000,12250 …` (or `fuji` for the nine spots with the look checks). It pushes your branch and
  waits 6–15 minutes; call it with a 600000 ms timeout, and when cut off go on with `--get <folder>`. Ask for many places at once; plan the next change while you wait.
- **One quick look here** (about a minute a picture): `flock /tmp/polish.lock node tools/polish/shoot.mjs fuji:4700 --part x --out /tmp/<you>/…`. Always under that lock, and Blender renders too. Six pictures at
  most in one go.
- Light setting: add `quality=low` to the request. Each `shots*.json` gives draw calls and triangles.

## Limits
- Light (`low`): at most 220 draw calls and 1.5 million triangles anywhere, and no more than 10 % over the "before" photo of the same place.
- Balanced: at most 15 % over "before", and under 260 draw calls. Prefer many copies of a few models over many different ones: each different model in view is a draw call.
- Nothing in the road or within 4.5 m of its middle, nothing floating, no plants on cliffs. Grass and shrubs cast no shadows.

## Checks before you hand in
`npm run -s lint:scenes` (0 errors) · `npm run -s scenes:check` (your row agrees) · `node tools/qc_course.mjs <id> --strict` · the look checks in the nine-spot photos (no new fault) ·
`node --test` on test files that name your routes or kits. **Never the whole test suite.** Commit in plain words; end commit messages without any advertising lines. Push your branch.

## Your report (short, plain English, under 500 words)
For each route: what you found (ranked, with km) · what you changed (with km) · what you left and why · 3 places where the change shows best (metres, folder of the before and after) · draw calls and
triangles before → after on Light at the heaviest place · Shared requests · anything you are not sure of. Claim only what you saw in a photo or a check.
