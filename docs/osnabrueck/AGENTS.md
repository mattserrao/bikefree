# Osnabrück: the work packages (2 Dec 2026)

The plan is in the claude.ai project doc `claude/osnabrueck-plan.md`. In short, this is a fixed route scene, `osnabrueck`:
- the user's run made into a lollipop lap of 28.1 km: the Rubbenbruchsee loop, the stick east through the Altstadt, the loop round the Felix Schoeller works, and the stick back
- the roads closed for an event
- faithful real landmarks
- a golden autumn afternoon

Branch `osnabrueck-test`. Each work package runs in its own git worktree and branch, and is merged back by the coordinator.

## What's built (the base: don't change it without asking the coordinator)

- **The lap:** `routes/parks/osnabrueck.gpx`, from `tools/build_osnabrueck.py`.
  - The catalog entry has `"lapLoop": true, "retrace": {turnM, loopM}`, and `js/routes.js` reads it.
  - Scenery is built from 0 to `turnM` (the outbound leg, `route.turnIdx`).
  - The way back retraces the stick. The rider is in the other lane: `out = mirrorM − s`.
- **City data:** `routes/scenes/osnabrueck-city.json`, from `python3 tools/build_city.py osnabrueck` with `tools/city/osnabrueck.json`.
  - The leg follows the matched line street by street (`"follow"`).
  - It holds the buildings, streets, land, ponds, trees and street kit, from OpenStreetMap.
- **Terrain:** `routes/scenes/osnabrueck-terrain.grid.bin.gz`, from `python3 tools/build_terrain_grid.py osnabrueck`.
- **Scene:** `routes/scenes/osnabrueck.json` (city preset, packs `alps`, `timeOfDay: golden`, `season: fall`).
- **Kits:** the new scene field `kits: ["models/osnabrueck/<area>.json", …]`.
  - The city loads them before its heroes: `city.kits.get(name)` returns a BufferGeometry.
  - `appendKit(S, geometry, matrix)` and `placeAt(x, y, z, yaw, scale)` come from `js/world/toolbox/city/kit-loader.js`, the Long Valley kit loader moved here.

## Where things are on the lap (outbound metres; the way back mirrors them)

| Metres | What |
|---|---|
| 0 | Start and finish, J1: the NE corner of Rubbenbruchsee. The lap opens on a 30 m rounded turn |
| 0–2940 | The lake loop round Rubbenbruchsee (the lake is at about 1340 m) |
| ~6260 | Westerberg: the Botanischer Garten and quarry (128 m off) |
| 7240 | Bucksturm (8 m off) |
| 7380 | Heger Tor / Waterloo-Tor (13 m off; the line passes through it). Felix-Nussbaum-Haus is 96 m off |
| 7580 | Marktplatz and the Rathaus (23 m off) |
| 7640 | St. Marien (35 m off) |
| 7700–8000 | The Domhof, before the Dom's west towers, then Kleine Domsfreiheit along its south flank (Dom St. Peter about 50 m off) |
| 8020 | Theater am Domhof (passed on Schwedenstraße) |
| 8440 | St. Katharinen (23 m off) |
| ~8800–9300 | The Schlossgarten loop and the Schloss (58 m off) |
| ~10340 | The Hase path under the railway by the Hauptbahnhof (an underpass) |
| ~10700 | The historic Wasserturm (169 m off) |
| ~13380 | Jakobuskirche (115 m off) |
| 14410 | J2: the east loop's junction |
| 14410–16650 | The east loop: the Felix Schoeller works (about 16060) and the Gretescher Steine megalithic tombs (about 15730) |

Recompute these with the snippet in `docs/osnabrueck/REVIEW.md` if the lap moves.

## The rules every package follows

1. **Faithful, not invented.** Model the real buildings: OSM footprints and heights, Wikidata, and published dimensions. Check the description and the published figures (tower heights, the number of bays, the roof shapes). Note each source in a comment at the top of your module.
   - **Style:** the app's low-poly, vertex-coloured look, with no image textures. Get detail from form: buttresses, tracery reduced to shapes, real roof pitches, real colours (Osnabrück sandstone, brick, slate and copper green).
2. **Blender kits** go in `tools/blender/osnabrueck/<area>.py`, built with the bpy module:
   - Python is `/home/claude/bpyenv/bin/python` (`BLENDER_PY`).
   - Each script writes `models/osnabrueck/<area>.json` (`bikefree-scenery-1` with `positionScale`), three LODs per asset (`name`, `name-lod1`, `name-lod2`).
   - The foot is at the origin and the scale is real.
   - Asset names are prefixed `os_<area>_…`, because names share one namespace.
   - Look at `tools/blender/longvalley/kitlib.py` and copy what you need into `tools/blender/osnabrueck/kitlib.py`. The first package to do so owns that file; the others import it and don't edit it.
3. **Hero code** goes in `js/world/toolbox/landmarks/osnabrueck/<area>.js`.
   - Each module exports `<area>Models(ctx)`, returning `{ os_<model>: (pos, h) => … }`.
   - `js/world/toolbox/landmarks/osnabrueck/index.js` merges them, and `heroes.js` calls it (the coordinator wires it once).
   - Anchor each one in the scene's `heroes` list (`{model, lat, lon, …}`). Use `claim` / `clearUnder` to hide the OSM footprints the hero replaces.
4. **Budget:** the whole route at Balanced is ≤ 600 draw calls and ~2.5M triangles. Your area's share is on your brief. Merge into the shared builders (one draw call per material), and give far LODs a real triangle cut.
5. **The checks** must be clean for your area before you report:
   - `node --check` on every module
   - `npm run lint:scenes`
   - `node tools/build_routes.mjs`
   - `node --test test/*.test.mjs`
   - `npm run qc -- osnabrueck`: no new findings in your stretch
   - `npm run qc:clipping`: your stretch
   - the asset lint on your kit (`node tools/longvalley/asset_lint.mjs models/osnabrueck/<area>.json`, or the generalised one)
   - snapshots of every landmark from the road (`npm run snap -- osnabrueck@<m>`) and from a free camera (see `tools/snap_pgh.mjs` and `tools/world-preview.html?park=osnabrueck&pos=<m>`). Look at every image yourself.
6. **Shared code:** touch shared toolbox code only behind a scene field. Say in your report exactly what you touched, so the coordinator can run the guard.
7. **Don't push or open a PR.** Commit on your branch with the attribution trailer (`Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`). Report:
   - what you built, with the before and after snapshot paths
   - triangles and draw calls
   - the check results
   - anything left open
