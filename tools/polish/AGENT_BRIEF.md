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
Fix everything worth fixing that your review finds, then change how the route feels. Deep means: someone who knew the route before notices within the first
kilometre, and again every 1–2 km. Think in things 5–40 m from the rider that fill a good part of the picture: a village edge, a wood that changes character, a
bridge, a wall, a yard, an opening with a view. Small props in the grass don't count. A few strong things beat many small ones. Wild country may stay wild: an
empty stretch gets a view, a bend with something to discover, or better ground and planting, not clutter.
**The owner's remarks on the pilot:** the ground. Any flat, one-coloured surface near the road (a yard, a quay, a car park, a rock with big plain facets) is a fault:
paving (`paving`, `lookouts` with style `asphalt`), andenes and side roads now have worn surfaces of their own; a model's own floor needs broken-up colour or should be left to
those. Long forest with nothing changing is a fault too: give it clearly different parts (trees, undergrowth, density, light).

## Steps
Aim for about 45–60 minutes and **three photo rounds** (your "before" photos are already taken).
1. **Read what is prepared** in the folder you are given: `facts.txt` (what OpenStreetMap has at every metre: the most useful list; put landmarks, car parks, bridges, churches
   at their real metre), `place.txt` (models in the road, in the air, buried), `score.txt`, and 25 "before" photos in Balanced and Light. Make contact sheets and look at every one with Read.
   Write the weak points down, ranked, with the metre, and one line of what you will do about each. Decide the whole plan now: round two is for judging, not for finding out.
2. **Build it all**: faults, empty stretches, the place's character, towns, finish. See a model in seconds with `python3 tools/polish/models.py <kit.json> out.jpg name,40,12 …` (`--list`: triangles
   and size), and where things stand with `python3 tools/polish/place_check.py <id>` (and `--map m0 m1 out.png` from above). Both before any photo.
3. **Photo round 1**: the same 25 spots plus your new things, some turned (`9000@60` = 60° left, `-` right): `bash tools/polish/photos.sh <folder> fuji fuji:… both` takes Balanced and Light
   at once. `python3 tools/polish/compare.py <before> <after> <id> [--light] --sheet s.jpg` gives the pairs and names what costs too much. Be hard: is it plainly better, at each place?
4. **Improve, round 2; last corrections, round 3.** What got worse is undone. Then the checks, commit, push, report.

## What batch 1 was sent back for (get it right the first time)
- **The place's one great sight was missing or tiny**: dunes as a thin line, summits behind haze, hairpins and a lake nobody could see. Decide it first, and prove it in at least three photos along the ride, large in the picture.
- Set pieces too far off: 8–25 m from the road's edge, filling a fifth of the picture at some moment. A dot on the horizon is nothing.
- Rocks and hedges built from plain grey, green or red boxes: rounder, fewer, broken-up colour, some half buried. Walls that end in a raw edge or let the ground poke through.
- Stretches of "green on green" or one brown: alternate ground, trees and openness in chapters you can name.
- Murky light, haze over the view, near-black ground. Clear the air; check `effects.grade`, `lighting.tune`, `atmosphere`.
- Long plain house walls without doors, shops or yards.
Already solved for all routes, don't work round them: road colour in golden light (a measured table; don't set `road.tint` without need), flags, poles, people on lookout pads, temples with spires,
worn surfaces of paving and lookouts. For sand and gravel country set `palette.desert: 1` (ripples and stones in place of grass).
**Save effort:** one contact sheet of all photos (about 500 px each, 6 wide) is enough to judge a round; open single pictures only for doubts. Don't re-read long files; note what you learned in your scratch folder. Aim to finish in three rounds.

## What a thing costs (the pilot lost most time here)
- Every different model in view is a draw call **per level of detail and per `-glow` part**; copies of one are nearly free. Merge small things that stand together into one model. Two levels are enough for small ones.
  Make the far level tiny: copies are drawn up to 4 km away. A new plant kind costs too, often more triangles than a model.
- Golden or evening light makes warm colours garish: models.py shows colours before the light. The kit's colours also choose the surface (browns become brick or oak): set surfaces by name as neighbouring models do (`surfaces()` / `osTrim`).
- `clearM` on a placed model removes map houses round it; `unlessBuilt` skips it where one stands; `frontRow.skip` clears the generated front row; `roadYM` sets a height relative to the road; `yAbs` an absolute one.
- The ride ends a little before the GPX does. `qc_course --strict` fails on warnings too.
- A long edit script that stops half-way loses its edits: save after each part.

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
  download of its own: keep a route's added models under about 2 MB (the file as it is, not zipped).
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
- **The normal way, GitHub:** commit, then `bash tools/polish/photos.sh <folder> fuji fuji:4700,9000@60 both` (`fuji` alone: the nine spots with the look checks; `both`: Balanced, and Light into `<folder>/low`).
  It pushes your branch and waits 5–10 minutes; run it in the background or with a 600000 ms timeout, and when cut off go on with `--get <folder>`. A new request stops your one still running. Work on while you wait.
- **One quick look here** (about a minute a picture): `flock /tmp/polish.lock node tools/polish/shoot.mjs fuji:4700 --part x --out /tmp/<you>/…`. Always under that lock, and Blender renders too. Six pictures at
  most in one go.

## Limits
- Light (`low`): at most 220 draw calls and 1.5 million triangles anywhere, and no more than 10 % over "before" at the same place. Balanced: at most 15 % over, and under 260 draw calls.
  Below 120 draw calls or 700,000 triangles the percentage doesn't matter. `compare.py` applies exactly this.
- Nothing in the road or within 4.5 m of its middle, nothing floating, no plants on cliffs. Grass and shrubs cast no shadows.

## Checks before you hand in
`npm run -s lint:scenes` (0 errors) · `npm run -s scenes:check` (your row agrees) · `node tools/qc_course.mjs <id> --strict` · the look checks in the nine-spot photos (no new fault) ·
`node --test <files>` on the test files that name your routes or kits (you may correct those when they encode something you rightly changed; say so). Always name the files: bare `node --test` runs everything. **Never the whole test suite.** Commit in plain words; end commit messages without any advertising lines. Push your branch.

## Your report (short, plain English, under 300 words)
For each route: what you found (ranked, with km) · what you changed (with km) · what you left and why · 3 places where the change shows best (metres, folder of the before and after) · draw calls and
triangles before → after on Light at the heaviest place · Shared requests · anything you are not sure of. Claim only what you saw in a photo or a check.
