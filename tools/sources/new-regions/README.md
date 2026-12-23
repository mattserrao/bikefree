# The next 22 routes: what is ready (22 Dec 2026)

Built so far: **patios** (`tools/nextregions_scenes.py`, 22 Dec). The rest does not show in the app. Plan and build order: the Project doc `claude/new-regions-plan-2026-12-22.md`.

- **`catalog.json`**: 22 entries in the format of `routes/catalog.json`, each with its traced road (`batch` 1–3 is ours: drop it). To start one,
  move its entry over, then `python3 tools/build_park_routes.py <id>`. All pass `qc_course.mjs --gpx` with 0 fails. London is an out-and-back of 11.6 km a lap that turns round Trinity Square and the palace memorial.
- **Kinks to ease (warnings):** Masca 1.9, 2.4 and 21.1 km · Iten 27.7 · Avenue of the Giants 4.3 · Hardknott 18.2 and 19.3.
- **Iceland:** the open terrain reads about 62 m too high there. Measure it at the shore and take it off road and land alike.
- **Trees:** `js/engine/more-trees.js`. **Land:** `js/engine/land-kinds.js`: start a route's `ENGINE_ROUTES` entry from `LANDS`:
  | Route | LANDS | Trees |
  |---|---|---|
  | timanfaya, teide (crater) | lava | cardonero, drago; pinocanario below the rim |
  | lemmon | sonora | saguaro, paloverde, ocotillo → liveoak → ponderosa → hemlock by height |
  | ninhbinh | rice + `towers` | areca, cocotero, platano, guadua |
  | vik, jokulsarlon, dynjandi | moss (+ `ice` at the lagoon) | dwarfbirch |
  | hellsgate, iten (valley) | savanna | umbrellathorn, fevertree, euphorbia |
  | giants | redwoods | giantredwood, redwood |
  | rastro | (tropical) | yarumo, treefern, palm; araucaria on top |
  | buttertubs, bealach, hardknott | moor | hawthorn, rowan, birch |
- **Look at any of it on a finished route:** `node tools/showcase/rshoot.mjs "silverton&dress=savanna" out.jpg:s=6000`; trees side by side:
  `… rshoot.mjs merzouga --line 'out.jpg::saguaro,drago::{"s":3000}'`; animals: `node tools/snap_figures.mjs --views wild`.
- **Animals and herds:** `figures/animals-more.js`, `regional-herds.js` (by country, and hellsgate, timanfaya, lemmon). **Road paint:** `region.js`.
- **House sets** (`"homes": { "set": … }`, `tools/blender/homes/homes_new.py`; look: `node tools/snap_homes.mjs --set canaries`): `canaries` (teide, masca, timanfaya; for Masca place
  `gc_masca`, `gc_piedra`, `gc_pajar`), `vietnam` (plains and coast), `hagiang` (mapileng), `tucson` and `summerhaven` (the foot and the top of lemmon), `bogota` (patios). Wine pits: field piece `fm_zoco`.
- **Landmarks** (`"kits": ["models/nextregions/<canarias|vietnam|lemmon|patios>.json"]`, `tools/blender/nextregions/nextregions.py`: its head lists every piece; look: `python3 tools/polish/models.py`).
  The toll plaza spans the road: `{ "asset": "pk_peaje", "side": "right", "lateralM": 0, "facing": "along", "overRoad": true, "clearM": 12 }`. Teide itself is the survey's own ground; the cinder cones are extras for where the land is flat.
- **Batch 2 house sets** (`tools/blender/homes/homes_new2.py`): `iceland`, `riftvalley` (iten, hellsgate), `kigali`, `redwoodtown` (giants). White hay bales: field piece `fm_rullur`.
- **Batch 2 landmarks** (`models/nextregions/<island|afrika|redwoods>.json`, `tools/blender/nextregions/nextregions2.py`). Through the road (`lateralM: 0, facing: 'along', overRoad: true`): `il_hengibru`, `il_bru`, `af_lango`, `af_tao`. `il_tunga` wants `scale: 10`.
  Walls, rails, pipes, logs and pole lines run along the road with the default facing; `facing: 'along'` turns them across it.
  A kit's plain green gets the engine's leaf surface: keep it for things that grow.
- **Waterfalls and steam** (`js/engine/falls.js`), in the route's `ENGINE_ROUTES` entry: `falls: [{ kind: 'skogafoss' | 'dynjandi', atM, side }]`, `steam: [{ atM, side, h, w }]` (side in metres, minus is left). For Classic also put `il_skogafoss` / `il_dynjandi`
  in the scene's `place` at the same spot; the engine leaves that piece out and draws its own rock.
- **Batch 3 house sets** (`tools/blender/homes/homes_new3.py`): `rio`, `santacatarina` (rastro), `dales` (buttertubs), `lakeland` (hardknott), `highland` (bealach), `london`. Dry stone walls there are laid stone by stone (`fieldwall`).
- **Batch 3 landmarks** (`models/nextregions/<brasil|britain|london>.json`, `tools/blender/nextregions/nextregions3.py`). Through the road: `gb_grid`, `ld_admiralty`. `scale: 10`: `bz_acucar`, `bz_irmaos`, `bz_corcovado`.
  `bz_paredao` and `gb_buttress` are faces only: set their backs into a slope. Along the road: `bz_calcadao` (12 m a piece), `bz_mureta` (8 m), `gb_kerb` (6 m). Vehicles and `ld_flag`: `facing: 'along'`. `ld_towerbridge` is 240 m along x.
  Corcovado has no statue (still in copyright); the City's glass towers are made up.
- **Tea Country and Kotor** (22 Dec, `tools/wave2b_scenes.py`): house sets `teacountry`, `boka` (`homes_w2b.py`); landmarks `tea.json`, `boka.json` (`nextregions_w2b.py`). Tea: `ground.kind.tea` + `under.more: ['tea']` on land cover 12, which `places.recast` in the scene makes from what the satellite calls forest.
  A bay's water: `sea: { calm, water, shoal }`; a waterfall's `faceM`; a route's `trees: { planted: kind }`; `wallRock`; view over the edge: `terrainBuild.openSides` with `maxCutM`; houses further than 600 m: `places.reachCells`.
- **Still to do per region:** plant packs for Classic (phones), flags, globe places, segments, kit, tours.
