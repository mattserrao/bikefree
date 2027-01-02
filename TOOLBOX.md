# The bikefree toolbox

Every route is built from one shared set of kits. A route is a **scene JSON** that turns kits on and gives them
the place's data (palette, species, distances, landmarks). Code is never written for one route only: a new
feature goes into the toolbox behind a scene field, so the next route can use it too.

- **Code:** `js/world/toolbox/` (the kits) and `js/world/` (the engine that assembles a scene)
- **The import rule** (27 Nov): a file under `js/world/toolbox/` imports only `js/world/toolbox/` and `vendor/`. What a kit
  needs of the app's world lives in `toolbox/core/` (the road frame, the local frame, ghosts, road alignment), and the app's
  files re-export it. `test/toolbox-boundary.test.mjs` fails on any other import; its allowlist names the four left, each
  with its reason
- **Scene fields:** `js/world/toolbox/scene-schema.js`, checked by `npm run lint:scenes`
- **Models:** `tools/toolbox-gallery.html`, rendered headlessly by `npm run gallery`
- **New region or country route:** `python3 tools/new_region.py`, on `tools/region_kit.py` ("A new region" below)
- **Look something up:** [ASSETS.md](ASSETS.md), generated: every model, texture, toolbox module, scene field, model helper and route tool. `npm test` fails when it is stale
- **A route of another kind:** `npm run new-route -- <id> --preset <biome>`, starting from `routes/presets/`
- **Refactor safety:** `npm run guard`, which checks that every route still builds identically
- **Step by step:** "A new region" below, then `ROUTES.md` for single topics

---

## A new region (country routes, 18 Dec 2026)

Most routes are country routes: four to a country, each scene written by a script `tools/<row>_scenes.py`, never by hand. Since Patagonia a row starts
from `tools/region_kit.py`, which holds what the polished routes taught. One pass, checked by numbers; photographs once, at the end.

| Step | Command | Done when |
| --- | --- | --- |
| 1. Roads | `tools/trace_osm.py` (the road from OpenStreetMap) → `routes/catalog.json` → `python3 tools/build_park_routes.py <id>` | `qc_course --strict`: no kink, no jump. Fix the road first: everything is placed by its metre |
| 2. Script | `python3 tools/new_region.py start <row> "<name>" id,id,id,id` | four empty scenes |
| 3. Facts | `fetch_osm_corridor.py`, `fetch_open_landdata.py`, then `polish/facts.py <id>` | you know what stands at which metre, and which way each mountain lies |
| 4. Sights | name them in `scene(sights=[sight(…)])` before building anything | `ride_check` says how large and how long each stands in view. Too small: larger than life, on purpose, and say so |
| 5. Plants | a pack in `packs/`, `meta.js`, `index.js`; grown trees mapped in `Region(trees=…)` | the palette and the ground are the season's colour |
| 6. Models | a Blender kit composed from the other kits' helpers (ASSETS.md, "Model helpers"); `polish/models.py kit.json out.jpg name…` draws them in seconds | a route loads only its own file, about 2 MB |
| 6b. Great mountains | `tools/blender/massif.py`: the real ground, raised, with its towers growing out of it | never a tower stood on the far land alone |
| 7a. Old streets | `old_town` (`tools/old_town.py`) | every village street closed on both sides with the region's houses, the sun along it |
| 7. Scenes | `plant`, `race`, `town`, `things`, `string`, `stand`, `fill` (no empty stretch, no two alike) | – |
| 8. Build | `python3 tools/new_region.py build <ids>`: settles the models, bakes ground, lakes and far land, then runs the automatic checks | no fails; each line left is judged |
| 9. App | `python3 tools/new_region.py check <ids>` | nothing missing: flag, country, globe, tour, pictures, segments, kit |
| 9b. Crowd | `people_light.mjs` (one spot in sun, one in shade), `ride_up.mjs` (where the crowd is densest), `built_in.py <ids>` | no STEP, no LIGHTS UP, nothing built in. Mend `life/figures/person-light.js`, which every route shares, never the route |
| 10. Photos | `polish/score.py` (picks the spots), `bash tools/polish/photos.sh <folder> <ids> both` | looked at once, faults listed, each fixed in the toolbox or on the route |

**A mountain** (19 Dec 2026): say what it is made of, `"rocks"` in the scene, one line in `tools/rocks.py` (`karst`, `bedded`, `granite`, `gneiss`, `schist`, `volcanic`). The ground's steep faces get that rock's beds, cracks and grassy
ledges from ten metres to seven kilometres (`materials/rock.js`, pictures from `tools/rock_textures.py`), the rock breaks through steep turf, and stones stand out of cuts and cliffs near the road (`landscape/crags.js`, models from
`tools/blender/rocks/rocks.py`: three families, four shapes, one draw). Don't place rock models by hand beside a road that has it; a landmark rock (the needles at Sa Calobra's gap) stays a model.

**Taking map buildings away** (24 Dec 2026): `places.none: [[lat, lon, radius m], …]` and `python3 tools/drop_houses.py <id>` take works, halls and blocks out (and with `places.lanes: false` the side lanes) of a built places file without building it again. **What others copy:** a scene script that starts from another route's scene reads `tools/<route>/template.json` where there is one, so the first route can change without changing the second.

**The southern Appalachians in October** (Linn Cove Viaduct, 24 Dec 2026): `js/engine/appalachian-trees.js`, sixteen kinds by name only (tulip poplar, sugar and red maple, oak, beech, birch, hemlock, red spruce, dogwood, rhododendron, red heath, apple, and low wind-kept ones for the heights); planted under the names of the `parkland` and `appalachia` packs, whose own fall colours phones show. The land is shaped in `tools/linncove/ground.py`: ravines under a viaduct (`cove`), a mountain raised near and far alike, a lake led to the road's foot (its cells in the grid too). `tools/linncove/way.py` measures the ride in the app's own metres, exactly.

**The redwood coast** (Avenue of the Giants, 25 Dec 2026): `js/engine/avenue-redwoods.js`, nine kinds by name only (`avold`, `avtall`, `avyoung` redwoods; `avburnt`, `avspar` after a fire, new green up their boles; `avtanoak`, `avmaple`, `avmaplelow`; `avcrown`, a crown for a bole of one’s own). The trees one rides past are set one by one: `grandTrees` (below).

**An old town** (Siena, Salento, Cartagena, the Sacred Valley; 19 Dec 2026): one call at the end of a scene script, `old_town(S, [(fromM, toM)], region=…, sun=(height, azimuth), …)` (`tools/old_town.py`), closes
the street with the region's houses, gives way to churches and squares, darkens the road, clears the verge and sets the low sun with crisp shadows round the rider (`lighting.fine`, `atmosphere/fine-sun.js`). Regions so far:
`it`, `co` (coffee towns), `santander`, `cartagena`, `barrio`, `valle` (Peru), `euskadi`, `asturias`, `donostia`, `madrid`, `paris`, `montmartre`, `provence`, `nord`, `dauphine`, `station` (a ski village), `medina`, `atlas`, `kyoto`, `kaap`, `simonstad`, `karoo`. Since 21 Dec also `costiera`, `saxon`, `vlaanderen` (a Flemish town: stepped gables in brick and pale stone) and `vlaamsdorp` (its villages), both on `town-vl.json`, `sydney`, `athens`, `attiki`, and (toolbox regions) `cyclades`, `horio` (a Greek mountain village), `mallorca`, `pyrenees`, `tirol`, `manx`, `taiwan`, and on the weatherboard kit `wb` (`tools/blender/town/town_timber.py`: cottage, gablehouse, falsefront, hotel, fjordhus, kirke) `fjord`, `kiwi`, `bush` (Australia's country towns), `mainstreet` (the US small town), `paniolo` (Hawaii), `austral` (Patagonia). Most are paints and a choice of the kits' houses; `old_town()` also sets the route's low sun and grade, unless `light=False` (the houses and street only, the route's own light). Old streets added to finished routes go in `TOWNS` (tools/old_town.py), applied last by the rows' scene writer. The houses are made in `tools/blender/town/town.py` (the shared walls, doors, windows, roofs, shade) `town_andes.py`, `town_medi.py`, `town_asia.py` and `town_cape.py`; their surfaces (plaster, brick,
stone, adobe, Inca stone, hollow block, zinc …) in `tools/town_textures.py`. A new region is about six houses beside them and one line in `REGIONS`. `python3 tools/polish/look.py` measures a photo against the owner's target picture.

**A region's own houses, standing free** (Patagonia first; 20 Dec 2026): `"homes"` (`city/homes.js`), in the old streets' finish but with four real walls, so they can stand alone. A set holds houses, houses that also stand wall to wall, sheds and barns,
yard pieces (fence, gate, stone wall, drive, firewood, washing, gas bottles, lupins, boat) and the middle of a village (church, school, filling station, bakery, bus shelter). Three ways to use it, freely mixed:

```json
"homes": { "set": "patagonia",
  "map": true,
  "villages": [{ "fromM": 5000, "toM": 5400, "setbackM": 11, "centre": ["pt_iglesia", "pt_escuela"] }],
  "place": [{ "asset": "pt_galpon", "atM": 7300, "side": "left", "offM": 30, "turn": 20 }] }
```

`map` puts them in place of the map's buildings near the road (small sheds and L-shaped plans too; what fits none of them goes on to the `frontRow`); `villages` builds houses with yards along an empty road; `place` sets one. No route has the field unless its scene says so.
**The sets** (63 regions, 24 Dec 2026; `homes.set` is the name). Each has houses, a house that also stands wall to wall, a barn or shed, the middle of a village (church, shop, café, filling station or the region's own), and pieces that are only its own; yards and fields draw on the shared kits (`homes-yd.json`: hedges, walls, gates, bins, pots, a bench, a kitchen garden · `homes-fm.json`: vines on wires and bush vines, olives, apples, citrus, lavender, maize, cane, quinoa, rice, tea, coffee under plantain, bamboo, date palms, terraces in dry stone and Inca stone, round and square bales, haystacks, hay racks, field walls, earth banks, split rail, prickly pear, a pen, a trough, a windpump, a silo, an old tractor, beehives). Patagonia's set is `pt`, made by `homes_pt.py`.

| Set | Key | Belongs to (countries or routes) | Its fields by default |
|---|---|---|---|
| `altiplano` | `ap` | uyuni | `fm_quinoa`, `fm_corral`, `fm_muro` |
| `asturias` | `at` | angliru | `fm_terraplen`, `fm_meli`, `fm_rotoballe`, `fm_muro` |
| `atlas` | `ht` | tichka, dades | `fm_fascia`, `fm_mais`, `fm_tuna`, `fm_ulivi` |
| `attica` | `ah` | athens | `fm_ulivi`, `fm_alberello`, `fm_agrumi`, `fm_muro` |
| `basque` | `bq` | jaizkibel | `fm_meli`, `fm_terraplen`, `fm_rotoballe`, `fm_staccionata` |
| `california` | `ca` | bigsur, hetchhetchy | `fm_staccionata`, `fm_rotoballe`, `fm_vigna`, `fm_ulivi` |
| `cape` | `cw` | chapmans, capepoint, franschhoek | `fm_vigna`, `fm_ulivi`, `fm_muro`, `fm_staccionata` |
| `caribbean` | `cr` | cartagena | `fm_platanos`, `fm_cana`, `fm_bambu` |
| `cauca` | `vc` | km18, picodeaguila | `fm_cana`, `fm_platanos`, `fm_mais` |
| `coffee` | `cf` | cocora, letras | `fm_cafe`, `fm_platanos`, `fm_bambu`, `fm_staccionata` |
| `cyclades` | `ck` | santorini | `fm_alberello`, `fm_muro`, `fm_ulivi` |
| `dauphine` | `dp` | alpedhuez | `fm_staccionata`, `fm_rotoballe`, `fm_muro`, `fm_meli` |
| `dolomites` | `dl` | stelvio, trecime | `fm_hesje`, `fm_staccionata`, `fm_meli`, `fm_rotoballe` |
| `eastflanders` | `vl` | flanders | `fm_rotoballe`, `fm_muro` |
| `fjords` | `fj` | trollstigen, dalsnibba, atlantic | `fm_hesje`, `fm_rotoballe`, `fm_staccionata`, `fm_muro` |
| `flanders` | `nf` | roubaix | `fm_mais`, `fm_rotoballe`, `fm_balle`, `fm_meli` |
| `greekvillage` | `gm` | meteora, olympus | `fm_ulivi`, `fm_alberello`, `fm_muro`, `fm_balle` |
| `hawaii` | `hi` | haleakala | `fm_platanos`, `fm_staccionata`, `fm_corral`, `fm_cafe` |
| `japan` | `jv` | fuji, shimanami | `fm_risaia`, `fm_te`, `fm_bambu`, `fm_staccionata` |
| `karoo` | `kr` | swartberg | `fm_mulino`, `fm_corral`, `fm_muro`, `fm_staccionata` |
| `lakes` | `lb` | ghisallo | `fm_vigna`, `fm_meli`, `fm_rotoballe`, `fm_muro` |
| `lavaux` | `lx` | lavaux | `fm_fascia`, `fm_vigna`, `fm_muro` |
| `liguria` | `lg` | cipressapoggio | `fm_fascia`, `fm_ulivi`, `fm_agrumi`, `fm_muro` |
| `lofoten` | `lf` | lofoten | `fm_hesje`, `fm_staccionata`, `fm_rotoballe` |
| `mallorca` | `ml` | sacalobra | `fm_fascia`, `fm_ulivi`, `fm_agrumi`, `fm_muro` |
| `manx` | `im` | isleofman, snaefell | `fm_terraplen`, `fm_rotoballe`, `fm_muro`, `fm_balle` |
| `northeast` | `ne` | usa | `fm_mais`, `fm_rotoballe`, `fm_muro`, `fm_silo`, `fm_meli` |
| `outback` | `ob` | silverton | `fm_mulino`, `fm_corral`, `fm_staccionata` |
| `provence` | `pv` | ventoux | `fm_lavanda`, `fm_alberello`, `fm_ulivi`, `fm_vigna`, `fm_muro` |
| `rockies` | `rk` | goingtothesun | `fm_staccionata`, `fm_rotoballe`, `fm_corral` |
| `sacredvalley` | `sg` | vallesagrado, machupicchu | `fm_andenes`, `fm_mais`, `fm_quinoa`, `fm_pagliaio`, `fm_corral` |
| `sahara` | `sh` | merzouga | `fm_palmeral`, `fm_mais`, `fm_muro` |
| `salzburg` | `sb` | glockner | `fm_hesje`, `fm_staccionata`, `fm_rotoballe`, `fm_meli` |
| `santander` | `st` | chicamocha | `fm_tuna`, `fm_mais`, `fm_corral`, `fm_muro` |
| `southisland` | `sz` | newzealand | `fm_rotoballe`, `fm_staccionata`, `fm_corral`, `fm_vigna`, `fm_silo` |
| `swissalps` | `sw` | furka | `fm_staccionata`, `fm_rotoballe`, `fm_muro`, `fm_hesje` |
| `sydney` | `sd` | sydney | `fm_agrumi`, `fm_staccionata` |
| `taiwan` | `tw` | wuling, taiwan | `fm_te`, `fm_bambu`, `fm_fascia`, `fm_meli` |
| `ticino` | `tc` | tremola | `fm_fascia`, `fm_vigna`, `fm_muro`, `fm_staccionata` |
| `tuscany` | `ts` | siena | `fm_vigna`, `fm_ulivi`, `fm_rotoballe`, `fm_muro`, `fm_balle` |
| `pyrenees` | `py` | tourmalet | `fm_staccionata`, `fm_rotoballe`, `fm_muro`, `fm_meli` |
| `carpathia` | `ro` | transfagarasan | `fm_staccionata`, `fm_rotoballe`, `fm_pagliaio`, `fm_meli`, `fm_mais` |
| `campania` | `cm` | amalfi | `fm_fascia`, `fm_agrumi`, `fm_vigna`, `fm_muro` |
| `canadianrockies` | `cn` | icefields | `fm_staccionata`, `fm_rotoballe`, `fm_corral` |
| `victoria` | `vi` | apostles, falls | `fm_rotoballe`, `fm_staccionata`, `fm_silo`, `fm_mulino` |
| `yungas` | `yg` | deathroad | `fm_fascia`, `fm_platanos`, `fm_cafe` |
| `canaries` | `gc` | teide, masca, timanfaya | `fm_zoco`, `fm_fascia`, `fm_platanos`, `fm_muro`, `fm_tuna` |
| `vietnam` | `vn` | hanoi, ninhbinh, haivan | `fm_risaia`, `fm_platanos`, `fm_bambu`, `fm_mais` |
| `hagiang` | `hg` | mapileng | `fm_mais`, `fm_fascia`, `fm_muro`, `fm_risaia` |
| `tucson` | `tu` | lemmon | `fm_corral`, `fm_tuna`, `fm_muro` |
| `summerhaven` | `sm` | lemmon | `fm_staccionata` |
| `bogota` | `bo` | patios | `fm_staccionata`, `fm_corral`, `fm_agrumi` |
| `iceland` | `ih` | vik, dynjandi, jokulsarlon | `fm_rullur`, `fm_staccionata`, `fm_corral` |
| `riftvalley` | `rv` | iten, hellsgate | `fm_mais`, `fm_corral`, `fm_platanos`, `fm_staccionata` |
| `kigali` | `kg` | kigali | `fm_platanos`, `fm_cafe`, `fm_te`, `fm_mais` |
| `redwoodtown` | `rt` | giants | `fm_staccionata`, `fm_meli`, `fm_rotoballe` |
| `rio` | `rj` | rio | `fm_platanos`, `fm_bambu`, `fm_agrumi` |
| `santacatarina` | `sc` | rastro | `fm_mais`, `fm_vigna`, `fm_corral`, `fm_staccionata`, `fm_rotoballe` |
| `dales` | `ds` | buttertubs | `fm_muro`, `fm_rotoballe`, `fm_terraplen` |
| `lakeland` | `lk` | hardknott | `fm_muro`, `fm_terraplen`, `fm_rotoballe` |
| `highland` | `hl` | bealach | `fm_muro`, `fm_terraplen`, `fm_rotoballe`, `fm_corral` |
| `london` | `ln` | london | `fm_staccionata` |

**Farmland:** `"fields": [{ "fromM", "toM", "side", "offM": [from, to], "asset"?: [ids], "plotM"?: 70, "crop"?: 0.7, "extras"?: 0.45 }]`: plot by plot along the road, each one crop in rows (or grazing with a few bales), a fence or wall on its edge to the road, now and then a pump, pen or tractor; terraces step with the ground. Without `asset`, the set's own `farm`.
**Yards** pick each piece by its role (fence, gate, wall, drive, garage, woodshed, shed, greenhouse, wood, washing, bottles, flowers, pots, boat): the set's own first, then the shared kit's.
**Scripts:** `homes_pt.py`, `homes_sa.py` (South America), `homes_eu.py` (Europe), `homes_world.py` (Africa, Asia, Oceania, the United States), `homes_yard.py`, `homes_farm.py`; `homelib.py` holds `house()` (a house in one call: size, floors, walls, roof, windows by region, extras: balcony, wooden balcony, gallery, veranda, iron lace, porch, stoep, outside stair, string course, quoins, awning, shop, arcade, dome), `church()`, `barn()` (gambrel roofs too), `granary()` (hórreo, raccard, stabbur), `lifted()` (houses on posts) and `region()`, which writes the set's facts to `models/homes/sets.json` and `js/world/toolbox/city/home-models.js`. Run a script with set keys to build only those (`python3 tools/blender/homes/homes_eu.py ts lg`).
**A new region:** a `region()` line and a few `reg()` lines in the script of its part of the world (or `@model` for what is its own), then run it. `python3 tools/blender/homes/homes_pt.py` builds the set in under a minute.
**Look:** `npm run gallery:homes`, live at `tools/homes-gallery.html`. **Check:** `npm run check:houses [-- <ids>]` lists, for every route, houses borrowed from another region, one model over and over, and buildings with no model; `-- --sets` shows what each route would get with its own region's set (what fits none of its models goes on to the front row).

**A modern city** (Tokyo, 19 Dec 2026): not models along the road but the map's own plan. `cityBlocks` (`city/city-blocks.js`) draws every footprint at its real height with rooms behind lit
glass; `avenue` (`roadside/avenue.js`) adds the lanes, kerbs, crossings and junctions round the 7 m road; `streetPeople` (`life/street-people.js`) walks the game's figures on the pavements;
`cityBlocks.landmarks` (`city/tokyo-landmarks.js`) adds what is one of a kind (the brick station, the clock tower, the bars in the arches). Second pass: the rooms behind the glass are

**A Greek city, and city and country on one ride** (Athens, 24 Dec 2026): `city/kinds-greece.js` gives `cityBlocks` its Greek kinds (`gr-flats`, `gr-avenue`, `gr-suburb`, `gr-coast`, `gr-neo`, `gr-marble`, `gr-office`): balconies with canvas tents, top floors stepped back, Greek boards (`"boards": "gr"`). `cityBlocks.leave` (`{ underM2, outside }`) leaves the country's small map houses to `homes`; `cityBlocks.far.tileM` draws the far city in larger, fewer pieces. The rest is laid by script, `tools/athens/`: `road.py` (side streets, avenues, pavements by stretch), `country.py` (yards, vines, dry walls, none of it in a lane: `apart`), `life.py` (standing traffic, kiosks, torches, a stadium lit). Own models: `models/athens/street.json`, `sights.json`.

**A city at Christmas** (Pittsburgh, 21 Dec 2026): `festive` hangs strings of lights by how each stretch is dressed (plaza, main, homes, slopes, bridge, view); `cityBlocks.snow`, `avenue.snow` / `snowbank` and `petals.snow` make the winter; `cityBlocks.baked` draws landmarks and bridges baked from code-built models. Script: `tools/pittsburgh_scenes.py`. From its second route (22 Dec 2026): `greatTrees` (`city/great-tree.js`) stands full lit firs, one of which may have a `moment`: dim until the rider comes, then a wave of light from foot to star; `fireworks` (`effects/fireworks.js`) fires over the roofs round a place when a ride or race is finished (`terrain.celebrate()`); `skySleigh` (`effects/sky-sleigh.js`) crosses the sky once a lap; their light on snow and walls is `street-light.js`'s `pool` and `flash`. `festive.over`: what hangs over the streets is the scene's own kit pieces, not swags. A winter glasshouse takes a `railway` (a lit garden train on trestles) and `animals` (topiary) (`structures/glasshouse-railway.js`). Models: `tools/pghoakland/magic_kit.py`, whose `Blob` cuts smooth animals out of melted balls and limbs.

path-traced in Blender (`tools/blender/nippon/tokyo_rooms.py` → `models/nippon/city-rooms.webp`, 32 rooms, read by the shader where the eye's ray meets the room); `street` (`city/tokyo-street.js`,
models `tools/blender/nippon/tokyo_street.py`) stands cars, vending machines, bicycles, planters, lamps and fences along it in **one draw**; `city/street-light.js` lets shops and lamps light the
ground, walls, cars and people from one small picture of the town (and gives a wet street its reflections); `company` puts riders round you; `lighting.wet` says how rain looks at that hour. Never replace a shared tree or figure with a model because it looks wrong on one
route: mend the shared one.

**A grove in flower** (`vegetation/sakura-grove.js`; trees and path-traced blossom from `tools/blender/nippon/tokyo_sakura.py`): `"sakura": { rows, carpet, rafts, uplight }` plants old cherries along a road
(their +X side arches over it, kept above a rider), melts them through three levels of detail, and lays fallen petals on road, grass and water. `avenue.banks` raises a far shore where a map's land lies below its water;
`street.every` repeats any kit model along a stretch (picnics, lanterns, uplights). Byte attributes reach a shader as 0–255: clamp a flag before multiplying by it.

**What the numbers find**, without a photo: a model in the road, in the air, buried or in another (`settle.py` mends most, `place_check.py` lists the rest);
a great sight too small, hidden or in haze; stretches with nothing near the road or nothing new; haze and coloured light; bare paving; lone houses in a town;
a road under water (the terrain bake says so); draws and triangles. Lakes that radar heights don't show come from the map (`terrainBuild.mapLakes`).

**What they can't find**, so look at the photos for these first: the shape of a mountain against its neighbours; the colour of ground and trees; whether a famous
sight that is "in view" is more than a few pixels of pale stone (give the sight its model, `asset`, so that its real height counts). `polish/photo_stats.py` rates pictures by detail and colour, not beauty: don't rank routes by it.

### The scenery in one line (scenery run 1, 20 Dec 2026)

`tools/finish.py` holds a table, one line a route: `'aoraki': F('tussockland', 'day', 30, snow=1.2)`. The **climate** (alp, fjord, tussockland, rainforest, steppe, maquis,
cloudforest, drycanyon, paramo, sierra, pacific, outback, eucalypt, lava, moor, eastwoods, hills) brings the plants past the verge and how the land is cut; the **light** (morning, day,
afternoon, late) brings sun, shade, sky and colour; `no=('light',)` leaves what a street already has. A new map: its terrain grid, its rock in `tools/rocks.py`, a line here,
`python3 tools/finish.py <id>`, then `node tools/polish/strip.mjs <id> out.jpg` and put right what the sheet shows. Learned on 46 routes:

- Warm light makes far snow cream: a white mountain wants `day`. A cut mountain sheds its snow: `snow=.8` to `1.2` lays it back.
- Haze and `weather.mist` over about .6 wash a valley out to flat white in clear light.
- A sea gorge or creek mouth that a test guards keeps its land: `no=('relief',)`.
- Snow on the ground: `tufts: 0`, few plants, more stones.
- Far from the old light, old correction factors (road zones' `warm` and `tone`, `road-balance.js`) are wrong: the tool caps or removes them.

## The standard for new routes

**Newer routes go by other rules** (1 Jan 2027). Their light changes along the ride (`rideLight`), and their limits on High are 200 draw calls and 1.75 M triangles on average, 300 and 2.7 M at the worst place, and 2 MB of new download. The table below is kept for the six older routes.

Decided 16 Nov 2026. Every biome preset already has it:

| | Standard |
| --- | --- |
| Look | gentle |
| Light | `"lighting": { "baked": "midday" }`: a fixed sun with baked shadows and AO. One time of day per route, `"timeOfDay": "midday"` |
| Camera | Chase only |
| Distance | Vista kit (`"vista"`) wherever there are mountains or long views |
| Planting | A regional pack (`"packs"`) when one fits the region. Species, palette and buildings come from the real place |
| Scale | Trees at full height, ground cover below the knee, boulders 1–2 m |
| Budget (Balanced, M4 Air) | Under 600 draw calls and 2M scenery triangles |

The six routes made before the toolbox keep their own look for now. The linter lists what each is missing.

---

## The common rules (building blocks, 24 Nov 2026)

Every map, route scenes and free-ride graph maps alike, draws through the same blocks. When the two worlds disagreed,
CNY's and SKAN's rules won and became the defaults; the other maps pin what they had, so they look the same.

| Block | Module | How a map uses it |
| --- | --- | --- |
| Map profile | `toolbox/map-profile.js` | A graph map's `"profile"`: `"upstate"` (the default: golden light baked round the rider, worn roads, upstate ground, cyclists and walkers, country dressing, early fall) or `"city"` (PGH), or `{ "preset", …overrides }` (SKAN pins `hideInWater`, `classifyHomes`, `buildingStyles`). No rule is keyed by a map id. |
| Effects | `toolbox/effects/index.js` | One registry for both worlds: a graph map's `"effects"`, a scene's `"effects"`. `NEEDS` lists the world methods each effect calls; one a world can't host is skipped with a warning. |
| Building engine | `toolbox/structures/building-engine.js` | The front door for every building: `GENERATORS` (house engine, building kit, farm, city facades, footprints, settlement, named models), `MAP_KINDS` / `kindOfCode` (graph footprint codes), `buildBuilding()` (draws a planned building through its generator). |
| Planting | `toolbox/vegetation/planting.js` | The one record every planner hands the tree engine (`treeRecord`, `recordsFromMatrices`, `plantTile`); `PLANNERS` lists rural, forest-edge, scatter and old-growth. |
| Shared GLSL | `toolbox/materials/glsl-noise.js` | `NOISE_GLSL` (h21, vn, fbm) for every shader that needs value noise. `HASH_GLSL` (27 Nov: hw21, hw31, hw22, vn2, vn3): the sin-free hashes and value noise, guarded so one shader can include it twice. Never write `fract(sin(dot(p, k)) * 43758.5)` (it loses its bits for world-metre inputs on GPUs) or a private value noise; `npm test` (test/shader-noise.test.mjs) fails on both. |
| Shader patches | `toolbox/core/shader-patch.js` | `patchShader(src, anchor, code, where)` (27 Nov) and `anchor(text)`, its String.replace pattern: every onBeforeCompile patch at an `#include <…>` is `src.replace(anchor('#include <x>'), code)` — the same first, literal replacement, but it throws when three's shader lacks the anchor, where a plain `String.replace` drops the patch silently. `npm test` fails on a plain `.replace('#include <…>'` (test/shader-anchors.test.mjs), and test/shader-sources.test.mjs snapshots the generated source of 51 materials (after an intended shader change: `node test/shader-sources.mjs --write`). |
| Night glow | `toolbox/materials/night-glow.js` | `withNightGlow(material, night, glsl, key, opts)` / `nightGlowShader(shader, night, glsl, opts)` (27 Nov): lamps, windows, lenses and signs that come up after dark (`uNight` + a term after the emissive map; `glow: 'float'` passes an `aGlow` attribute). Keep a distinct cache key per site. |

`npm run guard` now covers the graph maps too (`GRAPH_SHOTS`: PGH, CNY, SKAN through `tools/snap_pgh.mjs --frozen`). Their tiles
stream in async order, so they are compared within `GRAPH_TOLERANCE` (pixels off by > 32 levels ≤ 1 %, draw calls ±8 %,
triangles ±5 %); route scenes stay byte for byte.

### The endless map (endless-map-test)

The first map built only from the common blocks: `js/endless/course.js` (the course, the mile prompts) and
`js/world/endless-world.js` (the world). It uses the profile's defaults, the road surface and worn paint, the tree engine
through the planting API, the building engine through the kit's recipe planner, the sky dome, the shared effects and the
post pipeline. Two new pieces are toolbox parts any map can use:

| Module | What it gives you |
| --- | --- |
| `landscape/biomes.js` | `BIOME_DEFS`: six biomes as recipes of the shared blocks (ground colours, relief, lakes, sea, canyon walls, species and cover, understory, homes, snow, sky), `pickWeighted`. |
| `vegetation/endless-trees.js` | `makeEndlessTrees()`: the upstate kit plus subalpine fir, Engelmann spruce, larch, black spruce, tamarack, Monterey cypress, shore pine, pinyon and juniper, and krummholz, sage, yucca, cholla and rocks. |

Look at it with `node tools/snap_endless.mjs farm@800 alpine@13500:0.45 …` (`tools/endless-preview.html`); check the app with
`node tools/endless_app_check.mjs`.

---

## Start a route

Newer routes start with `python3 tools/new_region.py start` (see "A new region"). `npm run new-route`, below, is the older way and still works.

```sh
npm run new-route -- --list                       # the presets
npm run new-route -- ventoux --preset mountain --name "Mont Ventoux" --park "Bédoin → summit, Provence" \
  --waypoints "44.124,5.178;44.174,5.278" --km "21,22" --one-way
```

The command does all of this:
- creates the branch `<id>-test`
- writes `routes/scenes/<id>.json` from the preset
- adds the catalog entry under **Rough Drafts**
- appends a `PLAN.md` section with the workflow as a checklist
- writes `docs/<id>/REVIEW.md`
- prints the road and terrain commands to run next

| Preset | Built from | Terrain tool | Kits switched on |
| --- | --- | --- | --- |
| `forest-lake` | Route 28 | `build_scene_terrain.py` (USGS + lakes) | northeast pack, forest-edge planting, lake water, villages and camps, utility poles |
| `mountain` | Going-to-the-Sun | `build_terrain_grid.py` (10 m / 40 m) | northern-rockies pack, vista kit, weather, road surface, verge, mountain-road structures, traffic |
| `coast` | Big Sur | `build_terrain_grid.py` | real shoreline and surf, arch bridges, coast life, traffic, marine layer |
| `city` | Pittsburgh | `build_city.py` + `build_terrain_grid.py` | city kit: streets, facades, junctions, riverfront, bridges, people and traffic |
| `desert-canyon` | Zion | authored landforms | Blender regional kit, formations, valley |

Presets are generated by `node tools/build_presets.mjs` from the finished routes' look blocks. Everything placed by distance or tied to the place is left out, and the standard is laid on top. Don't edit the generated files. `npm test` fails if they're stale.

---

## Layout

```
js/world/                    engine: assembles a scene from the toolbox
  world.js                   renderer, camera, time of day, sun, frame loop
  stylized-terrain.js        scene builder: ground patches, plant scatter, forest tiles, sea, lakes, clouds;
                             loads kits and packs and switches each toolbox part on from its scene field
  terrain.js                 streamed real horizon and wireframe terrain (AWS Terrain Tiles)
  pose.js  rider.js  road-align.js  geo.js  terrain-data.js  perf.js   (pose, road-align, geo, ghost: re-exports of toolbox/core/)
js/world/toolbox/
  scene-schema.js            every scene field, which module reads it, old-name mapping (normalizeScene)
  core/                      shared building blocks
  landscape/                 the ground under the road
  materials/                 procedural surfaces
  packs/                     regional model packs, plus the bundled Blender kits
  vegetation/                planting
  structures/                built things
  roadside/                  things beside the road (and the start / finish arches the app places per ride: course-arches.js)
  atmosphere/                look, light, weather, distance
  life/                      things that move
  city/                      the city kit
```

### core: use these in every new kit

| Module | What it gives you |
| --- | --- |
| `core/model-builder.js` | `Builder`: low-poly, vertex-coloured, flat-shaded models merged into one geometry. `M()` transform, `cyl` `cone` `blob` `box` primitives, `withSmooth()` for the gentle look's smooth crowns. Every regional pack and mountain-road structure is built with it. |
| `core/mesh-builder.js` | `MeshBuilder`, `ribbon`, `resample`, `makePath`, `hash`: indexed geometry along paths. Used by the city kit, traffic, wildlife, verge and visitors. |
| `core/random.js` | `randomSequence(seed)`: seeded, so a scene builds the same every time. Never use `Math.random` for placement. Also `smoothstep`, `vnoise`/`vhash` (planting patterns), `ROAD_CORRIDOR_M`. |
| `core/jobs.js` | Jobs: long builds as generators that pause at `due()` (`each`, `mapJob`, `mapGen`), run all at once (`drain`) or in frame slices (`runSlice(job, ms)`; `yield { wait: promise }` to wait). The same steps in the same order either way, so the result is the same: the city's areas are built this way on the ride. |
| `core/pools.js` | `InstancePool`, `GroundBlocks`, `packMatrices`: one instanced draw per plant kind per quarter around the camera. |
| `core/road-frame.js` | The route's road frame (27 Nov, from `js/world/pose.js`, which re-exports it): `ROAD_WIDTH`, `ROAD_LIFT`, `LANE_OFFSET`, `PACER_LANE`, `routePoint(route, index, s)` (the centre line, on the curve when `roadAlign` asks), `riderPose` (the lane, the U-turn drift), `headingSpan`, the lean (`LEAN`, `pathCurvature`, `leanTarget`, `stepLean`, `leanAlong`), `wrapDist`. Use it to place anything by distance along the route. |
| `core/geo.js` | `makeProjection(lat0, lon0)` (the local metre frame) and `makeRouteIndex(route, proj)` (the route's spatial index, with eased turns), from `js/world/geo.js` (which re-exports them and keeps the tile maths). |
| `core/ghost.js`, `core/road-align.js` | Moved whole from `js/world/` (the old paths re-export them): a network tour's ghost, underground and deck stretches (`ghostMask`, `ghostAt`, `offStreetAt`…); the curved centre line, smooth turns, street profiles and junction heights (`curveXZ`, `denseRoad`, `alignStreetProfilesJob`…). |
| `core/sound.js` | `worldSound`: a tiny Web Audio mixer for the world's ambience, all synthesised (no files): looping voices (`loop`, `noiseLoop`, `toneLoop`) and one-shots (`play`: chime, doors, brakes, depart); quiet, off with Settings → World sounds; call `touch()` each frame something plays (it fades out and suspends otherwise). The subway kit's `SubwaySound` is the first user. |

### Landscape: the ground (`"terrain"`)

| Value | Module | Use for |
| --- | --- | --- |
| `real-mountain`, `real-coast` | `landscape/real-terrain.js` | Real elevation grid with the road pressed in, gorges bridged, creeks traced. The coast adds the sea and the shoreline. `glaciers`, `burns`, `streams`, `lakeIslands`, `sites`. Mapped land cover (`placesFile`) decides forest, meadow, farmland, rock and village ground where the map has it. On switchbacks the ground between two legs is one bank from road edge to road edge, and the inside of a tight turn sits at the lower side's level. |
| `authored-region` | `landscape/authored-region.js` | Baked USGS grid + lakes (`terrainData`) or authored `formations`, `lakes`, `rivers`, `valley`. |
| `authored-coast` (default) | `landscape/authored-coast.js` | An authored `coastline`. |
| `authored-city` | `city/landscape.js` | City data from `build_city.py`. |
| `wireframe` | `terrain.js` | Road and wire terrain only (a new route before its scenery, 2b in the workflow). |

`groundMesh: { "fineCells": 32 }` draws the ground patches that hold a switchback at 3 m instead of 6 m, so tight hairpins keep the road clear of the ground (QC checks the same mesh).

**Mountains and open ground (20 Dec 2026), for any route on real elevation:**

1. Add one line for the route to `tools/scrub.py` (its plants, stones and grass, and how its mountains are cut), then `python3 tools/scrub.py <id>` and `python3 tools/relief.py <id>`. About a minute a route.
2. `relief` is baked into the height grid (`tools/relief.py`): real ridges made sharper, gullies that branch down every steep face, land above the road up to a third taller. Nothing within 45 m of the road, on water or on flat ground changes; it costs nothing while riding. The tool starts from the grid as it was committed before any relief, so it can be run again with other numbers. After `build_terrain_grid.py`: commit the new grid first, then run it.
3. `scrub` (`landscape/scrub.js`): plants in drifts to 190 m (High 270 m), stones, and a meadow of grass near the rider (not on Light). Three draws. Plants: gorse, heather, garrigue, lavender, thorn, tussock, bracken, karoo, fynbos, juniper, alpenrose, sage; a new one is one drawing in `drawPlants` and one line in `SCRUB`.
4. Look at two or three places to the side of the road (30–50° off), then measure: `node tools/ride_frames.mjs <id> <from>-<to> --cpu --no-draw --quality high --profile`.

**Trees, the fine look (approved by the owner, 20 Dec 2026; on the Angliru so far):** `"trees": { "look": "fine" }`. Leaves at the crown's edge, four ages of a kind chosen by place (young ones stand together), only the kinds a scene plants photographed for the far cards (about 75 % wider photos from half as much memory again), a poplar in leaves and a real pine (`pino`, for the packs' `blackpine`). `"scrub": { "edge": { "bush": 3, "sapling": 2, "bracken": 3 } }` gives a wood its edge.

**Trunks v2 (20 Dec 2026; in the toolbox, on no route yet):** `"trees": { "trunks": "v2" }` (stylized-terrain scenes; a graph-city profile's `trees.trunks`; in code `withTrunks('v2', () => makeUpstateTrees(…))`). One shared trunk kit, `vegetation/trunks.js`, used by every tree builder (grown broadleaves, the tiered conifers, the 11 regional forms files, the packs):
- the base: trunks sunk into the ground, a flare into the soil, root buttresses by kind (`STYLES`: plain, oak, beech, birch, willow, conifer, cedar, pine, palm, gum, fig, kapok, gnarled); a palm's swollen foot;
- limb collars on the grown trees; broken limb stubs on clean boles; conifers get whorls of real limbs under their lowest tiers, dead twigs below the crown, the trunk running on up inside the crown, and a lean of a degree or two;
- shape variety: a sweep at the foot (grown trees), out-of-round and twisting lobed sections (olives, junipers);
- regional bark (procedural, no image memory; `decorateTreeMaterial` kinds): 9 mottled/peeling (plane, gum, zelkova, rimu), 10 ringed (palms, Cecropia), 11 deep ridged (oak, ash, chestnut, olive, elm, acacia), 12 smooth with lenticels (beech, cherry, almond). Each grown kind's style and bark: `upstate-trees.js V2_STEMS`; each form names its own (`barkKind('…')`, `{ style, lod }` on its grounded limb).
- new character trees, `vegetation/trunk-species.js`, built when a scene names them in `suite.trees` (or for every kit with the switch on): `oakOld` (northeast wolf oak), `olivoAntico` (Mediterranean, Morocco), `ceiba` (Andes kapok on plank buttresses), `ghostgum` (Australia), `lenga` (Patagonia), `kauri` (New Zealand), `keyakiOld` (Japan shrine zelkova), `oldspruce` (Alps, Norway), `cedreAtlas` (Morocco).
- clean pass (owner, 20 Dec: "clean work rather than accuracy … a nice root flare and bend in the trunk (wind growth)"): soft feet with few round lobes, each carried by 3+ sides (`sidesFor`); lobes on the near tier only; thin stems get a soft flare alone; no spike cones under the fig; no stray stubs or twigs unless a kind asks (`stubs2`, `deadTwigs`); grown trunks bend downwind as they rise (`windBend`, `o.bend`), conifers bow gently.
- cost: mid tier unchanged (the far models keep their cylinders); near tier about +7 % on broadleaves and +60–70 triangles a conifer (~+24 %).
- With it off every kit and pack is byte-identical to before: `test/trunks.test.mjs` holds the digest. Look at it: `tools/trunk-gallery.html` (old | v2 by region, `?view=trunk`, `?region=`, `?only=`), headless `node tools/snap_trunks.mjs --region alps --view trunk`.

**Smoothness rules learned here:** look the land up once for a 4 m square, not for every plant; turn a plant away by its random number before any lookup; let one layer work in a frame; draw a map that follows the rider in parts (`atmosphere/fine-sun.js` draws nine, one a frame).

### materials

| Module | Scene field | What it does |
| --- | --- | --- |
| `materials/surfaces.js` | `palette`, `water`, `vista` | Ground shader: palette by slope, height, shore and canopy, with vista detail far off. Also sea, lake water, lake mist, and scenery decorations (wind on soft plants, foliage, concrete). |
| `materials/road-surface.js` | `road` | Road kind by stretch: fresh, worn, patched, chip seal, alpine, frost-heaved, tunnel, brick (running bond across the road), wet. Costs no draw calls. `markings: "fr"` draws the paint in metres by the French rules (T1 centre 3/10 m, T2 edges 3/3.5 m, short dashes and no edges in villages, solid centre on blind bends with T3 warning dashes, no paint on narrow roads) and adds aggregate, mottling, the paving seam and edge repair strips. A city route's trail stretches take their own `road.trail: { surface, zones }`. |
| `js/engine/one-road.js` `onePars` | `road.colour: [[from, to, "#hex"], …]` | Asphalt of another colour from kerb to kerb there (a ceremonial avenue's red); needs `road.one` (London, 23 Dec) |
| `materials/stonework.js` | (used by structures) | `makeMasonryMaterial({ stones })`: rubble masonry in world space for walls, parapets and portals. |
| `materials/snowfield.js` | `snowfield` | [visual review, 21 Dec 2026] Snowfields near the road: wind ripples, sun cups, melt streaks, dirty rims and rock showing through (`amount`, `dirt`). Off unless set. |
| `materials/trim-sheet.js` | `trimSheet` | [osnabrück, 4 Dec 2026] One picture sheet of brick, sandstone, plaster, tile, slate, setts and more, read by kit pieces, the building kit and the city's pavements. Light draws none; Ultra adds relief. |
| `materials/glsl-noise.js` | (used by shaders) | `NOISE_GLSL` (the sky's h21 / vn / fbm) and `HASH_GLSL` (hw21, hw31, hw22, vn2, vn3): the one copy of GLSL hashes and value noise. |
| `materials/night-glow.js` | (used by kits) | `withNightGlow` / `nightGlowShader`: the after-dark emissive glow on a lit material. |
| `effects/swell-bursts.js` | `swellBursts` | [Twelve Apostles, 23 Dec 2026] White water thrown up where a heavy swell meets sea stacks, a reef or a blowhole; small, a whale's breath. One draw for all, moved on the graphics card. Leave out `y` and it starts from the ground there. Each needs `everyS` longer than 2·√(2·highM / 7.5) + 0.6 s, so that it is down before the next. |
| `effects/swell-bursts.js` `form: "shatter"` | `swellBursts` | [Atlantic Road, 23 Dec 2026] The same bursts as water torn by a gale: threads with holes in them and flung beads, not soft puffs. On one of the list it holds for all. Twice the puffs at half the size; phases a little apart make one sea run along a bridge |
| `effects/breach.js` | `breach` | [Chapman's Peak, 24 Dec 2026] A whale that leaps out of the sea beside the road as the ride comes by, and comes down in its own white water. Its clock starts at `fromM`, so every rider sees the first leap; nothing is drawn outside `fromM`–`toM`. Make it two or three times life size and keep the low plants away from the view |
| `effects/phantom-ship.js` | `phantomShip` | [Cape Point, 26 Dec 2026] A ghost ship by day: banks of fog lie on the sea, a torn three-master slides out of one as the ride goes by, half see-through, and into the next. Its place hangs on the rider's metre (`path`), how much of it is there on `keys`; `glow` 2 or so makes it pale in full sun. Banks work best 500 to 600 m wide and 100 m high, 700 to 900 m off. Give the view a `glances` turn with `liftM`. |
| `effects/stack-fall.js` | `stackFall` | [apostles treatment, 28 Dec 2026] A sea stack that comes down as the ride goes by: it shivers, lets go from below, falls into its own white water and leaves a heap of rubble. The pieces are cut by `tools/apostles/fall.py`. |
| `life/stampede.js` `onM`, `smooth`, `dust: false` | `stampede` | [Cape Point, 26 Dec 2026] `onM`: a file of animals runs on top of a wall beside the road, that high over it, and jumps down where it turns off (`wideM` .25, `fileM` 2.7). `smooth`: near ones get their smooth bodies; without it a stampede keeps the plain blocky ones. |
| `effects/afloat.js` | `afloat` | [Atlantic Road, 23 Dec 2026] What lives on a rough sea: boats that climb the swell (`kind: "boat"`), backs and fins that surface and go under (`"surface"`), a wind turbine's blades (`"rotor"`, `rpm`), a lighthouse's turning lamp (`"lamp"`). One draw a thing, only near the rider. Models come from the scene's own `kits` |
| `effects/lamp-rise.js` | `lampRise` | [Marrakech, 25 Dec 2026] The moment a square lights up: a landmark floodlit from its foot to its top, then lamps that come on one after the other ahead of the rider, in the order the scene names them, with a pool of warm light on the ground; all stay on for later laps |
| `effects/petal-trail.js` | `petalTrail` | [Guanajuato, 28 Dec 2026] Petals strewn over the road that light up ahead of the rider and glow on behind him, on the lap the scene names (`wakeAt`: from which level of the lamps); by day they are only petals |
| `effects/coast-lights.js` | `coastLights` | [Amalfi, 24 Dec 2026] The windows and lamps of a coast that come on one after the other between two metres of the ride; one draw, never smaller than four pixels |
| `effects/shore-fires.js` | `shoreFires` | [Skaneateles Lake, 24 Dec 2026] Fires round a shore, lit one after the other between two metres of the ride; never lost with distance, their light on the water, thin smoke. Two draws. (`avenue` and `fireworks.from` now also work on a route without `cityBlocks`) [Kyoto, 25 Dec 2026] A point may bring its own height, `[lat, lon, m]`: a figure of fire on a hillside; `dry: true`: no light on water. |
| `effects/field-fireflies.js` | `fieldFireflies` | [Kyoto, 25 Dec 2026] Fireflies over a field or a shore after dark, each drifting and glowing in its own time: `{ zones: [{ fromM, toM, side, lat, per100, upM }], color, size, seed }`; half as many on a phone. One draw. |
| `stylized-terrain.js` | `water.lakeBlock`, `lipReachM`, `street.shadow`, `sakura.bands` | [Kyoto, 25 Dec 2026] For a fine lake raster (`lakeStep: 1` in the ground's own script): open water in squares of so many cells, one draw where there were nine; how far a lake lifts the land beside it (flooded fields in steps); simple models in a street's far shadows; at what distances cherry trees change model (a short change further off: no dotted edges). All off unless asked. |
| `tools/sea_slope.py` (Python) | (changes the baked ground) | [Twelve Apostles, 23 Dec 2026] The land between a cliff-top road and the sea falls away, so the water shows; the coastline and the road stay. Also rock shelves under sea stacks, on which the engine's own surf breaks, and a tidal river along its mapped line. `Way(id)`: metres along and beside a route ↔ lat, lon, with the engine's earth radius. Pattern: `tools/apostles/ground.py` |
| `js/engine/pale-stone.js` | `ground.pale` in ENGINE_ROUTES | [ventoux treatment, 23 Dec 2026] A mountain of broken pale stone above `ground.screeM`: rubble in three sizes, fall lines, islands of turf. `floors: [[to height, colour], …]`: each wood's own litter, also on the road's edge in place of grey gravel. `plainM`: far land below that height as a patchwork of fields. Plants for `under.more`: `slabs` (split stones), `dryverge` (straw grass up to the asphalt) Plants for `under.more`: `slabs` (flat stones), `dryverge` (stalks at the edge), `litter` (fallen leaves in each wood's own colour). |
| `js/engine/route-race.js` (option) | `settle: true` on a route's line in `js/engine/routes.js`: within 130 m the spectators stand on the ground as it is drawn (else on the reckoned bank, where their feet can sink in on steep verges). Off unless a route asks; `ventoux` has it. |
| `js/engine/row-fields.js`, `tools/row_fields.py` | `rowFields` | [ventoux treatment, 23 Dec 2026] Lavender in flower and vines in rows that follow the ground, at most twelve fields, two draws a kind for all of them; the ground carries the same rows further off. The Python works out the places from metres beside the road, keeps them 7.5 m clear of it, and gives the `viewLanes` that keep trees out |
| `js/engine/cloud-shreds.js` | `cloudShreds` | [ventoux treatment, 23 Dec 2026] Shreds of cloud torn over a ridge and across the road by a hard wind, on one stretch. One draw |
| `js/world/toolbox/effects/flag-toss.js` | `flagToss` | [siena treatment, 24 Dec 2026] Flag throwers: rows of plain two-colour flags swung in figures of eight, thrown high together and caught again. Two draws for all; the people are `roadsidePeople` |
| `js/engine/ground.js` (option) | `road: { dusty: true }` in ENGINE_ROUTES | [siena treatment, 24 Dec 2026] The gravel surface (`sterrato`) as a white road: packed pale earth, two smooth wheel tracks, dust over the verge; its colour is `ground.gravel` |
| `js/engine/ground.js` (option) | `road: { dusty: true, ruts: .9 }` in ENGINE_ROUTES | [hellsgate treatment, 25 Dec 2026] A dirt road that cars have worn: two pale beaten tracks, loose stones between and beside them, washboard here and there; its colour is `ground.gravel` |
| `js/engine/land-fields.js` (options) | `ground.fields: { ripe, hedged, clods }` | [siena treatment, 24 Dec 2026] Ripe wheat in the ear, the share of field edges with a hedge, furrows worn down to dry clay |
| `js/world/toolbox/life/roadside-people.js` (options) | `roadsidePeople: [{ at, yM, faceDeg, cap }]` | [siena treatment, 24 Dec 2026] People at a place on the map instead of beside the road, and up to `cap` of them at once: a full square |
| `js/world/toolbox/city/kit-place.js` (option) | `place: [{ rideM: [from, to] }]` | [siena treatment, 24 Dec 2026] A pinned model drawn only while the ride is between two metres: a city's skyline larger than life from its fields |
| `js/world/toolbox/core/ride-spot.js` | none of its own | [Big Sur, 24 Dec 2026] The ride's own metre: on a road ridden there and back `place` `rideM` and `coastLights` count on past the turn, so a house can stand dark on the way out and lit on the way home. A model `<asset>-glow` in the kit goes with its `rideM` |
| `js/world/world.js` (option) | `finishView: { home: { … } }` | [Big Sur, 24 Dec 2026] A second finish view, for a ride there and back that ends where it began |
| `js/world/stylized-terrain.js` (option) | `keepClear: true` | [Big Sur, 24 Dec 2026] A route without map houses still keeps its trees off models, homes and `viewLanes` |
| `js/engine/routes.js` (options) | `barePads`, `under.grazed: [0–1, from z, to z]` | [Big Sur, 24 Dec 2026] Nothing grows through the gravel of `lookouts`; cattle keep the scrub down on the map's grass between two local z |
| `js/engine/pacific-trees.js` | tree names in `ENGINE_ROUTES.<id>.trees` | [Big Sur, 24 Dec 2026] California's coast: Monterey cypress bent by the wind and tall, coast live oak, coyote brush |
| `tools/road_frames.mjs <id>` | – | [siena treatment, 24 Dec 2026] The road as the ride draws it, every 0.25 m, to lay walls on end to end |
| `js/engine/leaf-gust.js` | `leafGust` | [castillo treatment, 24 Dec 2026] A gust strips the trees: autumn leaves stream across the road and tumble along the ground, on the stretches named. One draw; not on Light |
| `js/engine/cloud-veil.js` | `cloudVeil` | [castillo treatment, 24 Dec 2026] Cloud hanging round a peak that closes in and tears open along the ride (`keys: [[metre, 0–1], …]`). One draw |
| `js/engine/cloud-veil.js` | `cloudVeil.liftM` | [transfagarasan treatment, 26 Dec 2026] As it clears it rises so far, its foot first |
| `js/engine/cloud-fall.js` | `cloudFall` | [haleakala treatment, 24 Dec 2026] Rivers of cloud that pour over a ridge along a `path` and dissolve below; for any crater, pass or fjord wall. One draw each |
| `js/engine/peak-shadow.js` | `peakShadow` | [fuji treatment] The shadow of the mountain one rides on, a broad blue triangle in the haze over the horizon opposite a low sun; its other half, on the cloud below, is `cloudSea.shadow` (`effects/cloud-sea.js`). One draw while it is there |
| `js/engine/cloud-fall.js` `front`, `liftM` | `cloudFall` | [stelvio treatment, 25 Dec 2026] The same cloud breaks off at its head and runs down as the ride goes on: ice off a hanging glacier, an avalanche. `front: [[metre, 0–1], …]`; `liftM` where a placed mountain stands on the land |
| `js/engine/cloud-fall.js` `billow` | `cloudFall` | [aoraki treatment, 26 Dec 2026] The same fall as powder snow: round white heads with shade between them, where cloud is one soft veil. With `front` it breaks off and runs down; `sizeM` [110, 330] for a face 2.5 km high |
| `js/engine/glory.js` | `glory` | [haleakala treatment] The rider's own shadow in rings of colour on a sea of cloud below (needs `cloudSea` and a low sun behind; the land must fall away opposite the sun). One draw |
| `materials/land-paint.js`, `js/engine/land-paint.js` | `landPaint` | [haleakala treatment] Land painted by hand from above: a small webp with colours and, below them, how much paint and young lava lies where; both renderers. `under.more: ['aa']` grows the lava's own blocks. `nearM` [jokulsarlon]: the paint reaches the road's shoulder. Pattern: `tools/haleakala/paint.py` |
| `effects/fireflies.js` | `fireflies` | [giants, 25 Dec 2026] Fireflies along a stretch at dusk, in one draw, each with its own slow blink |
| `effects/lamp-pools.js` | `lampPools` | [giants, 25 Dec 2026] Soft round light on the ground under lanterns where there are no city lamps; one draw, laid on road and ground |
| `life/figures/animals-east.js` | `herdSpots`, `herdRun` | [iten treatment, 26 Dec 2026] East Africa's small farm goats with a coat, face, ears, horns and beard: `goatPied`, `goatTan`, `goatBelted` |
| `life/figures/animals-grove.js` | `herdSpots`, `herdRun`, `herdCrossing` | [giants, 25 Dec 2026] `elkBull`, `elkCow`, `elkCalf` |
| `js/engine/hagiang.js` | `landPaint.plots`, `under.more: ['karstcrops']` | [mapileng treatment] Painted fields that grow: the picture's red says which crop stands there (.70 mustard, .80 maize, .90 rice, 1 buckwheat) and the plants come up by the road; also the China fir `samoc`. Pattern: `tools/mapileng/fields.py` |
| `js/engine/summit-light.js` | `summitLight` | [chalten treatment, 24 Dec 2026] First light on the summits while the road still lies in the shade: a red glow that comes down the rock (`keys: [[metre, height of its lower edge, strength], …]`, `assets`: the placed models that take it, besides the ground). No draw of its own |
| `js/engine/summit-light.js` `rock` | `summitLight` | [aoraki treatment, 26 Dec 2026] The red light also lies on rocks of `sculptedRock` (a RegExp of their names) |
| `js/engine/routes.js` `ground.heatherBare`, `ground.fell.matt` | place look | [bealach treatment, 26 Dec 2026] Heather without shadows (about 0.25 M triangles fewer); bracken that does not flash white against a low sun |
| `js/engine/weathered-rock.js` | a placed model named `…_vrachos…` | [meteora treatment, 25 Dec 2026] Old conglomerate worn round: dark runs of water, soft beds, hollows, a pebbled skin close by; no cracks, no courses. The shapes: `tools/meteora/rock_kit.py` (towers from an outline and a list of clefts). Also new: `summitLight.once`, `oldTown.litBy: 'lamps'` |
| `js/engine/weathered-rock.js` | a placed model named `…_vrachosfold`, sculpted rock too | [swartberg treatment, 26 Dec 2026] The same skin with beds folded like cloth in red, rust and cream. The shapes: `tools/swartberg/outcrop_kit.py` (outcrops, towers) and `tools/swartberg/rock_kit.py` (a gorge's walls) |
| `js/engine/weathered-rock.js` | a placed model named `…_vrachoskarst`, sculpted rock too | [angliru treatment, 26 Dec 2026] Pale limestone eaten by rain: long upright flutes, thin dark beds, grey runs of water. The shapes: `tools/angliru/rock_kit.py` (towers, a gate one rides through, a wall with ledges for `wallGoats`). |
| `js/engine/asturian-trees.js` | `vegetation.zones.stands`, by name | [angliru treatment, 26 Dec 2026] The green north of Spain in September: ash, chestnut, oak, birch, tall beech; one kind to a stretch. |
| `js/engine/still-lake.js` | `stillLake` | [trecime treatment, 24 Dec 2026] One lake that truly mirrors what stands beyond it (mountains, woods, clouds), along a stretch of road that looks over it: `{ lat, lon, fromM, toM, easeM, ripple, strong, whole }` (`whole: true`: a great lake drawn in several pieces, all of them [hetch hetchy treatment]). The scene is drawn a second time there, so keep the stretch short; in rain the lake keeps its own water [Kyoto, 25 Dec 2026] A list of them: several on one ride, each along its own stretch, never two at once; `hide: [names]` leaves groups on the rider's side out of the mirror. |
| `js/engine/rockies-trees.js` | `trees` in `routes.js` | [icefields treatment, 26 Dec 2026] The Canadian Rockies in late September: golden larches (`goldlarch`, `goldlarchlow`, `younglarch`), slim spruce and fir (`engelmann`, `slimfir`), lodgepole (`polepine`), turned aspen (`fallaspen`), young fir, charred trunks (`charredspar`, `charredtree`) |
| `js/engine/slab-granite.js` | `ENGINE_ROUTES` `ground.slab` | [hetch hetchy treatment, 24 Dec 2026] Clean granite as ice leaves it, near and far: broad smooth slabs, dark streaks down the fall line, a few great curved cracks, wet where it rains: `{ patch, streak, shellM, wet, pale, low }`. Also stops the engine pushing steep rock sideways, which tears blue slivers into near-vertical ground |
| `js/engine/sharp.js` | (`routes.js` `sharp`) | [fidelity budget, 30 Dec 2026] So many times 100 %'s pixels on a route that draws fast, let go when frames come late. Price it on a Mac first: 1.2 times costs 12 %, 1.5 times 33 % |
| `js/engine/still-water.js` | `stillWater`, `pavedTown` | [shimanami treatment, 24 Dec 2026] Calm water inside circles (a moat, a harbour basin) while the sea outside keeps its waves; town ground paved inside up to four circles and plain grass outside |
| `js/engine/tide-race.js` | `tideRace` | [shimanami treatment, 24 Dec 2026] Whirlpools in a strait, to be seen from a bridge above |
| `js/engine/lenga-trees.js` | (`trees` in ENGINE_ROUTES) | [castillo treatment, 24 Dec 2026] Patagonia's lenga in autumn, by name: `aysengold`, `aysenamber`, `aysenred`, `aysenyoung` (tall, in flat layers), `aysenlone`, `aysenflag` (bent by the wind), `aysennire`, `aysenmat` (a mat at the treeline). Ushuaia could use them |
| `js/engine/summit-cloud.js` | `summitCloud` | [denali treatment, 24 Dec 2026] A bank of cloud that hides a far mountain (`lat`, `lon`) and draws away from it between `fromM` and `toM` of the ride. One draw |
| `js/engine/far-storm.js` | `farStorm` | [songkul treatment, 26 Dec 2026] A storm that passes over the far side of a lake or a plain while the sun stays on the rider: cloud, curtains of rain, a piece of a rainbow (`from`, `to`, `keys: [[metre, 0–1], …]`). One draw |
| `js/engine/ground.js`, `land-worker.js` | `seat`, `softVerge: 'fine'`, `roadPast` (routes.js) | [denali treatment, 24 Dec 2026] A gravel road's edge that thins out stone by stone, the land seated under its shoulder, and the ridden road's own surface on past the finish |
| `js/engine/braid.js` | `braids` | [denali treatment, 24 Dec 2026] Gravel rivers in many channels (laid out by `toolbox/landscape/braid-plan.js`), drawn in the ground itself: nothing floats or flickers at any distance. Up to five: `path` [[lat, lon, m of bed left, right]] downstream, `channels`, `seed`, `flow`, `pools`. Level the floor first (`tools/denali/ground.py`) |
| `js/engine/braid.js` | `braids[].colors.soft` | [icefields treatment, 26 Dec 2026] How much of the sky's glare a gravel river keeps (0–1; left out: all of it): under a bright sky pale water otherwise burns white |
| `tools/polish/banks.py` | – | [ventoux treatment, 23 Dec 2026] How far the ground lies above or below the road at 8–120 m on both sides; `Banks(id).up(m)` says which side is uphill |

### Packs: regional models (`"packs"`)

| Pack | Was | Region | Contents |
| --- | --- | --- | --- |
| `northeast` | `adirondack` | Adirondacks / northern New England | white pine, red spruce, hemlock, maple, birch (×3 LOD, fall colour); saplings, goldenrod, blueberry, boulders; houses, camps, store, church, motel, boathouse, dock, canoes, motorboat, poles, mailbox, guardrail |
| `alps` | – | Western Alps (Alpe d'Huez first) | Norway spruce, silver fir, larch, Scots pine, black pine, arolle, beech, ash, walnut, field maple, downy oak (×3 LOD); hazel, alpenrose, broom, lavender, mountain pine, green alder, juniper, willow; hay and alpine grasses; gentian, arnica, campanula, marguerite, willowherb, martagon, umbels (+ drifts); limestone, gneiss and scree; logs, stumps, moss; hay bales, fences, stone walls, a wayside cross, a trough |
| `northern-rockies` | `glacier` | Glacier NP / northern Rockies | cedar, hemlock, spruce, subalpine fir, lodgepole, larch, aspen, snags (×3 LOD), krummholz; logs, stumps, moss, stones; grasses, shrubs, alder; 8 wildflowers + drifts; talus. Near trees get the bark/foliage surface shader |
| `andes` | – | Valle del Cauca, Colombia (Ascenso / KM 18 first) | samán, guamo, roble andino, encenillo, eucalipto, guayacán, gualanday stand-ins (grown in `upstate-trees.js { andes: true }`); palm, tree fern, guadua, plantain and yarumo as `vegetation/andes-forms.js` (pinnate fronds, leaves at real scale, ×3 LOD); heliconia, bore, fique, café; guinea and short pasture grass; lirio, besito, margarita, botoncillo; andesite boulders; fallen trunks, stumps, branches (`tronco0/1`, `tocon`, `rama`); roadside grotto, living-post fence, roof tank, concrete pole with lamp, W-beam guardrail |
| `iberia` | – | Spain: Basque coast, Asturias, Mallorca, Madrid (21 Dec) | Atlantic oak, beech, chestnut, cork oak, holm oak, Aleppo pine; gorse, heather, broom, lentisk, dwarf fan palm, rockrose; pasture, esparto, bracken; poppy, wild rocket, French lavender; limestone, slate, granite |
| `hellas` | – | Greece: Thessaly, Pieria, Attica, the Cyclades (21 Dec) | Greek fir, Aleppo pine, plane, kermes oak, Hungarian oak, cypress, olive; thyme, spiny burnet, lentisk, oleander, sage, spurge; anemone, poppy, chamomile; white limestone, schist, Santorini pumice |
| `pyrenees` | – | Hautes-Pyrénées (21 Dec) | beech, birch, silver fir, mountain pine, Scots pine; rusty rhododendron, box, juniper, bilberry, bracken; gispet; Pyrenean iris, yellow lily, gentian, thistle; granite, limestone, schist |
| `carpathia` | – | Southern Carpathians, Romania (21 Dec) | beech, sycamore, birch, Norway spruce, silver fir, larch; juniper, dwarf pine, bilberry, rhododendron, hazel; gentian, arnica, bellflower, ox-eye; schist, granite |
| `lowland` | – | Flemish lowland (21 Dec) | pollard willow, pedunculate oak, alder; hawthorn hedge, bramble, nettle; pasture, reed; cow parsley, buttercup, poppy; field stones |
| `appalachia` | – | Allegheny Plateau, Pittsburgh (21 Dec) | tulip poplar, sycamore, red oak, sugar maple, black walnut, redbud, hemlock; rosebay rhododendron, mountain laurel, sumac, spicebush; lawn, old field; Queen Anne's lace, chicory, goldenrod; sandstone, shale |
| `sierra` | – | Sierra Nevada and Big Sur (21 Dec) | giant sequoia, coast redwood, sugar pine, incense cedar, black oak, coast live oak; manzanita, deerbrush, chamise, mountain misery; wild oats, bunchgrass; poppy, lupine, clarkia; Sierra granite |
| Blender `coastal.json` | `"assets"` | Big Sur first | cypress, pine, shrubs, rocks, outcrops, grass, flowers, succulent, poppy, lupine, bench, bridge |
| Blender `regional.json` | `"extraAssets"` | all early routes | broadleaf, fir, palm, yucca, sage, fern, alpine flowers, viaduct |
| `packs/blender-kits.js` | – | any | No pack of its own: it loads the Blender kits that a scene names in `assets` and `extraAssets`, once a scene, and all their copies share them. |

**Putting a region's pack on a route** (21 Dec 2026): `python3 tools/region_swap.py` (`--list` shows each route's swap). It adds the pack, renames the borrowed models to the pack's own (trees, shrubs, grass, flowers, rocks in vegetation, treeRows, streetTrees), takes the zones' flowers from the pack and points `suite.trees` at each new tree's grown species (`GROWN`). The rows' scene scripts call it last (`italy_scenes.main`), so a script run keeps it; the hand-kept scenes (Pittsburgh, Big Sur, Hetch Hetchy, Going-to-the-Sun) are written in place. A new route of these regions: one line in `SWAPS`. The new grown kinds: `upstate-trees.js` `REGION_SPECIES` (`regional: true`: carballo, alcornoque, prinari, paltin, knotwilg, peuplier, tuliptree, sycamoreA, blackwalnut, blackoak, liveoak) and `endless-trees.js` `EXTRA` (greekfir, aleppo, uncinata, sequoia, redwood, sugarpine, incense).

**Adding a pack:**
1. Write `packs/<region>.js` with the model builder. Export `make<Region>Pack({ fall, smooth })`, which returns `{ name: geometry }`.
2. Describe it in `packs/meta.js`: aliases, region, `variants`, `groundcover`, `models` by group.
3. Register it in `packs/index.js`. Add `decorateNear` if its trees have a surface shader.
4. Run `npm test`. It checks that `meta.js` lists exactly what the pack builds.
5. Look at it with `npm run gallery`.

### Vegetation (`"vegetation"`)

| Module | What it does |
| --- | --- |
| `vegetation/forest.js` | The `forest-edge` layout: a continuous canopy past a mown verge, in nested near ⊃ mid ⊃ far tiers so trees never jump. View windows (`windows`), clearings for sites and villages. It has two species planners: northeast lake forest (`species` weights) and mountain zones (`treelineM`, `divide`, `rich`). Mountain species come from data, `vegetation.zones`: bands by elevation with shady, sunny and wet mixes, alpine and broadleaf lists, and roles mapping the planner's needs (snag, log, krummholz…) to the pack's models. Without `zones` the Glacier defaults apply. |
| `vegetation/route-woods.js` | `routeWoods`: [osnabrück, 3 Dec 2026] broadleaf woods along a route's park and forest paths, planted from the map's own land use: dense in the wood, light in the park, alder and willow by the water with windows onto it, and stretches whose crowns meet overhead. |
| `vegetation/tree-rows.js` | `treeRows`: [france, 15 Dec 2026] planted rows beside the road: an avenue's planes, a northern road's poplars, limes round a square (`fromM`, `toM`, `everyM`, `lateralM`, `sides`, `species`). `at` sets every tree by its own place; `treeTileM` is how much ground one tile of the woods covers. |
| `vegetation/impostor-material.js` | The tree engine's far impostor cards (27 Nov, out of tree-engine.js): `impostorMaterial(atlas, rows, W, H, engine)`, `ANGLES` photos per tree. |
| `vegetation/tree-cards.js` | Far tree cards: camera-facing silhouettes that carry the forest past the real trees (Balanced and High). |
| `vegetation/old-growth.js` | An old-growth hero area on a road-graph map (first: CNY's Camillus Forest Unique Area). It's driven by a data file from `tools/cny_forest.py` (boundary, trail edges, green tunnel, apple trees) and land codes 30–33 (old growth, woods, tall meadow, blowdown). It does placement for the tree engine: dominants on a jittered grid by stand, intermediates only where no dominant is near, saplings in the shade and a thicket in the blowdown, ~6 % snags, thick tree walls at meadow edges, and nothing leafy within ~9–10 m of the singletrack. It also draws a fine floor skirt along the trails (2 m cells, pit-and-mound relief), 3D fallen logs, nurse logs and tip-ups, a leaf layer overhead with gaps, god rays and sun pools, and tall swaying hay grass in the meadows with a mown slit. |
| `vegetation/near-trunks.js` | Near 3D for 2D-card trees (first: Camillus Forest). A tree given `cut` keeps its card from the cut up; inside `NEAR_TRUNK` (55–60 m) a tapered, bark-textured tube on the tree's own skeleton stands below it, swapping with the card's trunk in complementary screen dither. Bark textures from `tools/make_bark.py`. Also `NearPlants` (ferns and herbs in 3D inside `NEAR_PLANT`, a negative `cut`) and the bark-textured root-flare foot (`flareGeometry`, `flareMaterial`). The cards' hero-woods colour grade is `tree-engine.js TREE_GRADE`. |
| `vegetation/tree-engine.js` `near` (profile `trees.nearM`) | The near band (zwift-look, 25 Nov): inside ~`nearM` m of the camera (× 0.55 Low, × 1.2 High, × 0.6 on phones) a tree is its grown model — trunk, forks, limbs and its own leaf-cluster cards in its fall colours — dissolving to and from its card. The near wood gets bark detail (`near-trunks.js withBarkDetail`: the maple bark's furrows projected three ways, scaling the species' own colour). A tree may carry `lean: [lx, lz]` (the top's offset per metre up): its model and its card lean the same. |
| `vegetation/upstate-trees.js` `angledBush`, `makeUpstateTrees({ bushes: true })` | Park bushes of angled leaf sprites (zwift-look): cards in three shells over a half dome, each facing out along its own direction and rolled at random, dark at the foot and inside, lit at the top and rim, colour jittered card to card. Understory entries `bushGreen`, `bushYellow`, `bushRed`, `bushLow`, `bushHedge`. |
| `vegetation/park-planting.js` (profile `avenue`, `understory`) | Planting along the ways of given kinds: an avenue of leaning trees each side, let to arch over the way (`{ kinds, every, offset, lean, gap }`); continuous drifts of bushes in a band beside the way (`{ kinds, band, step, density, mix }`). |
| `vegetation/upstate-trees.js` `makeUpstateTrees({ oldGrowth: true })` | Adds the forest-grown forms (long clean boles, high crowns): `sugarmapleF`, `beechF`, `hickory`, `basswood`. It also adds the understory `herb`, `seedling` and `beechSapling`, and the 3D `logs` (`bigLog`, `nurseLog`, `tipup`, `log`). |
| `stylized-terrain.js` (scatter) | Other layouts: plants scattered per tile from `trees`, `shrubs` and `cover`, with ground-cover tiles near the camera. |

| `vegetation/forest.js` `zones.crowns`, `zones.town`, `zones.swap` | [Big Sur: `zones.evergreen` names the kinds in mapped conifer woods below 900 m] [ascenso polish] `crowns: { species: [crown radius, crown base] }` keeps a tree its crown's radius + 1.5 m clear of the road (unless its crown starts 5.5 m up) and stops it leaning in; `town`: the species mix on built-up land cover (a few flowering trees there only); `swap: { kitName: packName }` replaces the generic mountain scatter's Rockies plants. `npm run qc:trees` lists crowns over the road. |
| `js/engine/steppe-trees.js` | Trees of a steppe where the west wind never stops, all bent to the south-east: `vientolenga` (a flag of flat plates), `vientonire` (a low wedge), `vientoalamo` (a bowed ranch poplar), `vientoseco` (a silver dead one). By name in a route's `trees` in `js/engine/routes.js` (Torres del Paine; Fitz Roy could use them) |
| `js/engine/southern-beech.js` | (`trees` in ENGINE_ROUTES) | [aoraki treatment, 26 Dec 2026] The Southern Alps by name: `southbeech`, `southbeechyoung` (mountain beech, dark leaves in flat layers), `southpoplar` (a slim station poplar). Lupins for whole hillsides: a placed model named `ak_lupins` (`lupinssea` in prop-models.js), fewer triangles close up than `nz_lupins` |
| `js/engine/adopt.js` | a placed model named `…_erratic` | [aoraki treatment, 26 Dec 2026] Great single stones: the model's own colours and worn faces with a close grain, without the rock tile's cracks (they read as crazy paving on a stone the size of a house). `tools/aoraki/rocks.py` `erratic` makes them |
| `js/engine/gum-trees.js` | Australia's mountain trees for the engine: `paleash`, `poleash`, `ghostash` (dead after a fire), `candlebark`, `snowgumold`, `snowgumtall`, `softfern` (a tree fern). By name only, in a route's `trees: { planted: kind }` in `js/engine/routes.js` (Falls Creek) |
| `js/engine/andes-trees.js` | Bogotá's trees for the engine: `urapan`, `urapantall`, `jacaranda`, `sietecuero`, `encenillodark`. By name only, in a route's `trees` (Patios, 24 Dec) |
| `js/engine/provence-woods.js` | (`trees` in ENGINE_ROUTES) | [ventoux treatment, 23 Dec 2026] Trees of a southern mountain, by name: `holmdry`, `downyoak`, `atlascedar`, `youngcedar`, `beechhall` (tall grey columns), `blackpinetall`, `windpine`, `cherrygreen` |
| `js/engine/formosa.js` | (`trees`, `under.more`, `ground.yushania`, `ground.dujuan` in ENGINE_ROUTES) | [wuling treatment, 24 Dec 2026] Taiwan's high mountains, by name. Trees: `tsugaold` (old hemlock in tiers), `tsugayoung`, `niitakafir` (slim fir), `tsugawind` (bent at the tree line). Ground: `yushania` (knee-high bamboo from a height up) and `dujuan` (rhododendrons in flower on named spots) |
| `js/engine/more-trees.js` `pollard` | [flanders treatment, 24 Dec 2026] A pollard willow: a short thick trunk, a swollen head, a ball of young shoots. By name only, in a route's `trees: { knotwilg0: 'pollard' }` |
| `js/engine/wind-trees.js` | Trees the sea wind has bent, all leaning one way: `vindbjork` (birch, several stems) and `vindfuru` (a flagged pine). By name in a route's `trees` in `js/engine/routes.js` (Atlantic Road) |
| `js/engine/paramo-trees.js` | The high Andes' trees for the engine: `frailejonalto`, `frailejonmedio`, `frailejonbajo` (in their skirts of dead leaves), `robleniebla` and `encenillobarbas` (hung with moss), `yarumoblanco` (silver), `guamosombra` (a wide shade tree), `helechoalto` (a tall tree fern). By name only, in a route's `trees` in `js/engine/routes.js` (Alto de Letras) |
| `js/engine/paramo-grass.js` | `under: { more: ['pajonal'] }`: straw tussocks with silver tips and grey cushions, from the height where a route's `ground.high` begins. With it `under.woodyTopM`: green shrubs and ferns stop at that height (Alto de Letras) |
| `js/engine/more-trees.js` `jacarandablue` | A jacaranda in full flower. By name only, in a route's `trees: { mulga0: 'jacarandablue' }` (Sydney) |
| `js/engine/rain-trees.js` | A temperate rainforest's trees for the engine: `mossbeech`, `polebeech`, `hillbeech` (flat layers on a mossy bole), `rimutree` (weeping), `underwood` (fills the wood below the crowns), `tallfern`. By name only, in a route's `trees: { planted: kind }` (Milford Road) |
| `js/engine/talus.js` | Boulder fields on a valley floor, in the ground's own rock: `under: { more: ['talus'] }` with `ground: { talus: { m: [from, to], share, moss, size } }` in `js/engine/routes.js` (Milford Road) |

### Structures

| Module | Scene field | What it does |
| --- | --- | --- |
| `structures/settlement.js` | `towns`, `camps`, `poles` | Villages facing the road, lakeside camps with docks and boats, poles with wires, mailboxes. Planned from the real shoreline (forest-edge layout). |
| `structures/mountain-road.js` | `mountainRoad` (was `glacier`) | Masonry guardwalls on the drops, tunnels with window galleries, arch viaducts, waterfalls (onto the road or in the cliffs), culverts, snowbanks, parking. `buildings` are named models (the Going-to-the-Sun lodges for now). |
| `structures/hewn-tunnel.js` | `mountainRoad.tunnels[].hewn` | A tunnel of bare, wet rock with lamps, a broken rock face, a concrete frame and the day white at its far mouth: `{ lampM, rock, lamp, glow, frame, calm, hood }` (`hood: true`: an uneven hood of rough rock over each mouth [hetch hetchy treatment]). In the engine add `bore: { fromM, toM, dark }` in `js/engine/routes.js` (`js/engine/bore-light.js`), which takes the day down inside (Milford Road) |
| `landscape/real-terrain.js` | `niches` | [Amalfi, 24 Dec 2026] Level ground let into a bank or cliff beside the road, for a house: `{ atM, side, halfM, deepM }` |
| `landscape/real-terrain.js` | `groundMesh.coreM` | [machupicchu treatment, 25 Dec 2026] How far from the road's middle the ground between two hairpin legs stays level with the road (9.5 m unless said): 8 lets banks and rock stand nearer to a narrow road. Run `qc_course --strict` after changing it: below 8 the ground shows through |
| `landscape/real-terrain.js` | `groundMesh.terraces` | [stelvio treatment, 25 Dec 2026] `[[fromM, toM], …]`: stretches held up by `terraceWalls`: the land drops right behind the wall, and between two legs one even bank rises from the lower road to the foot of the upper one's wall. The course check then names each such edge once; look at it and accept that range alone |
| `js/engine/land-worker.js` | `groundMesh.wallFeet` | [transfagarasan treatment, 26 Dec 2026] `true`, with `terraces`: far off too the ground stays under the feet of the terrace walls; without it earth stands in points against the wall and its lower edge looks torn |
| `landscape/real-terrain.js` | `groundMesh.abreast` | [furka treatment, 26 Dec 2026] `true` beside `terraces`: only a leg of the road that lies beside another counts as its neighbour, and the lower one keeps its level bench on the uphill side alone. Without it steep legs let the land through their own wall every 10 m or so |
| `structures/open-gallery.js` | `mountainRoad.tunnels[].open` | [Lofoten, 24 Dec 2026] An avalanche gallery open to the valley: a concrete roof on pillars, the hill's snow on it, warm lamps under its beams and their light on the road: `{ bayM, lampM, lamp, lampK, concrete, snow, rock, parapetM }`. The outer side is the tunnel's `valleySide`. |
| `roadside/road-kit.js` | `roadKit` | [Hunza, 24 Dec 2026] A street kit for a country road, in one draw: a village street wall to wall, dry-stone walls, animals, stones; each is set down on the ground as it is drawn. [Skaneateles] `lie`: fences and walls lean with a slope instead of stepping; `items[].spin`: a thing that turns (a Ferris wheel, a carousel). |
| `vegetation/grand-trees.js` | `grandTrees` | [giants, 25 Dec 2026] Trees of any size set one by one by the metre: `boles` (stand, tunnel to ride through, hollow, burnt, fallen, stump) with a flared, furrowed foot modelled in full, and `trees`, the engine’s own kinds in named places; `phone` says what Classic plants instead. Bark: `js/engine/bark-skin.js` |
| `roadside/road-kit.js` keys `live`, `fade`, `shadow`, `items[].beyondM` | `roadKit` | [Santorini, 25 Dec 2026] `live`: windows and lamps follow the ride's evening; `fade`: near and far models go over into each other (a number: how near they stand in full); `shadow: { none: [assets] }`: near things throw their simple model's shadow, a third of the triangles or less; `beyondM`: a thing drawn only from farther off, such as a town in large forms seen across a bay |
| `tools/britain/` (Python), `models/britain/` | `roadKit`, `place` | [Hardknott, 25 Dec 2026] British roadsides for any route: `walls.py` lays dry-stone walls on the road's own line or over open land (`DRY`, `MOSSY`, `LIME`, `GRIT`, `KERB`, retaining walls), with gates and fallen ends; `kit.py` makes them with field gates, hurdles, cattle grids, passing-place posts, finger posts, phone and post boxes, barns, shepherds, Herdwicks, beck stones; `rocks.py` has crags and boulders. |
| `roadside/details.js` | `streams[].beck` | [Hardknott, 25 Dec 2026] Clear brown hill water: its bed seen near the eye, the sky on it further off, a wandering edge; the number says how white it breaks. |
| `roadside/snow-banks.js` | `mountainRoad.ploughed` | [Lofoten, 24 Dec 2026] The plough's running snowbanks along both sides, open at galleries, bridges and `skip`, lower where the ground falls away: `{ fromM, toM, highM, latM, wideM, dropK, color, skip }`. In the engine add `road: { snowy: true }` (snow on the shoulders and over the asphalt's edge) and `ground: { snowy: {} }`. |
| `roadside/snow-walls.js` | `mountainRoad.snowWalls` | [Grossglockner, 24 Dec 2026] Walls of old snow cut by the blowers, one unbroken skin along each side: layers, blower steps, a lip, grit and meltwater, the back run out over the ground; no higher than there is room for inside a bend: `{ fromM, stepM, left, right (heights in dm), latL, latR (dm from the road's middle), backM, seed }`. Example `tools/glockner/snow.py` |
| `roadside/snow-walls.js` `crisp` | `mountainRoad.snowWalls` | [stelvio treatment, 25 Dec 2026] The cut face goes straight down into the ground: a clean line along uneven gravel, no teeth |
| `roadside/terrace-walls.js` | `terraceWalls` | [stelvio treatment, 25 Dec 2026] Coped stone walls that hold a mountain road up on its falling side, drawn far off too, so that a stack of bends reads as one sight: `[{ fromM, toM, side: "fall", offM, parapetM, maxM, color, cope, snow, gaps, bays }]`; `bays` swing it out round a platform or a whole terrace; `driftM` lays snow against its foot; `nearM` for legs closer than nine metres. Goes with `groundMesh.terraces` |
| `roadside/terrace-walls.js` | `terraceWalls[].vergeLowM` | [transfagarasan treatment, 26 Dec 2026] The strip between road and wall lies that much lower, under the turf |
| `roadside/terrace-walls.js` | `terraceWalls[].edgeM`, `turf` | [bealach treatment, 26 Dec 2026] Where the strip between road and wall begins (a one-lane road: 1.9), and short grass on it (with `earth`) |
| `roadside/terrace-walls.js`, `js/engine/dry-stone.js` | `terraceWalls[].dry`, `stones` | [swartberg treatment, 26 Dec 2026] The same walls laid dry: every stone its own size and tone (`stones`: the colours), dark joints, loose cap stones along the top in place of a smooth coping. Any mesh with "(dry laid)" in its name gets the skin |
| `js/engine/ground.js` | `road.tarEnd: true` in `routes.js` | [swartberg treatment, 26 Dec 2026] Where the tar gives way to a rutted dirt road (`road.ruts`), it breaks off in a ragged edge; without it the engine draws a strip of cobbles between the two |
| `effects/snow-plume.js` | `snowPlume` | [Grossglockner, 24 Dec 2026] What a snow blower throws: a white jet over the wall that tears into powder: `[{ atM, right, upM, outM, alongM, highM, wideM, puffs }]` |
| `tools/road_rows.mjs` | (tool) | [Grossglockner, 24 Dec 2026] The road of any route as the ride draws it, in true metres (`node tools/road_rows.mjs <id> > tools/<id>/road.json`); `tools/glockner/way.py` reads it: `at(m, right)`, `h`, `metre(lat, lon)`, `ground`, `level` (the most level spot near a metre) |
| `life/sea-pod.js` | `seaPods` | [Lofoten, 24 Dec 2026] A pod of orcas that swims along with the rider between two metres of a shore. |
| `effects/icebergs.js` | `icebergs` | [jokulsarlon treatment, 25 Dec 2026] Icebergs from a list (seven shapes, on water at a level or aground), `drift`: a line of them that floats down a river, `rolls`: one that turns over, deep blue side up, as the ride comes by. Skin: `materials/ice.js`, for both renderers |
| `effects/veil-falls.js` | `veilFalls` | [jokulsarlon treatment] Falling water before a placed rock model: sheets that leave the lip whole and fray on the way down, slow spray. Pattern: the black fall, `is_svartifoss` |
| `tools/island/kit.py` → `models/island/land.json` | kit | [jokulsarlon treatment] Iceland's own things, for every route there: turf farm, church and barn, river bridge (`is_bru`, `is_stolpi`), suspension bridge, floes with seals, boats, jeeps, rock towers, basalt (`is_svartifoss`, `is_studlar`: a wall to stand beside a road, `is_klettur`: towers), great boulders, picnic tables, flags, blue lupins (`is_lupina`: the engine grows its own), cairns, a trawler on the sands. Horses: `life/figures/animals-iceland.js` (`tolterDun`, `tolterFlaxen`, `tolterBlack`, `tolterGrey`, `tolterPinto`, `tolterSilver`) |
| `tools/buttevalley/kit.py` → `models/buttevalley/things.json` | kit | [buttevalley treatment, 26 Dec 2026] The American West: a freight train without a company's name (engine, box cars, tanks, hoppers, containers), covered wagon, camp fire, chapel, trading post, open-air cinema, film crew, old carvings. Animals `mustangBay`, `mustangSorrel`, `mustangBuckskin`, `mustangPinto`, `mustangGrey` (`figures/animals-mustang.js`); trees `utahjuniper`, `mesapinyon`, `washcottonwood` (`js/engine/plateau-trees.js`); buttes, spires, arch and fallen blocks: `tools/buttevalley/rock_kit.py` |
| `life/tow-boat.js` | `towBoat` | [Erie Canal, 25 Dec 2026] A canal boat drawn by mules that keeps the rider company between two metres: boat, sagging tow line and the team on the towpath ahead of it, all from one eased place. `groundSteam.vents[].upM` lifts steam off water. Models for other canals: `tools/eriecanal/kit.py` (lock, low bridge, aqueduct, packet and freight boats, quay) |
| `life/lake-fleet.js` | `lakeFleet` | [Skaneateles Lake, 24 Dec 2026] Boats on a lake beside the ride: `pace` one that keeps the rider company along the shore, with its wake; `sails` boats racing round their marks (one draw a model) |
| `effects/slope-lights.js` | `slopeLights` | [Lofoten, 24 Dec 2026] Skiers' headlamps going up a mountainside by night. |
| `city/homes.js` `snow`, `lit`, `without`, `core` | `homes` | [Lofoten, 24 Dec 2026] `core: { model: [from, to m] }`: a dark inside for a model with slits between its boards. Snow on every roof and sill of a region's houses; the share of floors with their lamps on; yard pieces never placed. Map houses: `buildingKit.litShare`. |
| `js/engine/routes.js` `look.aurora` | (engine) | [Lofoten, 24 Dec 2026] How bright the northern lights are and how far they spread, `[1, 0]`; with `rideLook` they surge along the ride and calm again. |
| `structures/footprints.js` | `buildings`, `buildingStyles` | Real buildings from map footprints (`placesFile`): walls from the footprint, gabled or hipped roofs on its oriented box, flat roofs on blocks; churches with towers, a tent church, barns, chalets with balconies. Styles by stretch of road; merged per 3 km, hidden past a reach. |
| `structures/buildings/` | `buildingKit` | The building kit, on top of the footprint plan: each map footprint becomes a recipe (regional style × archetype × seed) with textured walls and roofs, real windows and doors, wings, roof shapes, balconies, dormers, chimneys, lean-tos and ground dressing. See *The building kit* below. |
| `structures/cables.js` | `cables` | Ski lifts (pylons, stations, chairs and cabins) and power lines (poles, lattice towers) from the map, with sagging wires. |
| `structures/cables.js` | `cables.cabinEveryM`, `cabinLook` | [transfagarasan treatment, 26 Dec 2026] One cabin for so many metres of rope; `"glass"`: a cable car's cabin with windows, roof and arm |
| `structures/dam.js` | `dams` | A concrete dam wall along a mapped crest. |
| `city/old-town.js` | `oldTown` | An old street closed on both sides by a region's own Blender houses (walls with real depth, three levels, one draw), its pavement, lanterns, strings of lights and what stands there. Kits in `models/town/`: `town-it`, `town-co`, `town-ct`, `town-ba`, `town-pe`, and `town-things` for all. `trims`: pairs of paint; `under`, `wear`: what shows where plaster has fallen; `open`: churches and squares that stay. |
| `materials/rock.js`, `landscape/crags.js` | `rocks` | The shared rock of every mountain route: `kind`, `amount`, `sizeM`, `veg` (grass on its ledges), `crags` (the stones standing out of it; 0: none). |
| `structures/hairpin-walls.js` | `hairpinWalls` | Dry-stone retaining walls under the upper leg where two legs of a switchback climb close together. |
| `structures/glasshouse.js` | `glasshouses` | A conservatory the route rides through (Phipps Conservatory at ~5×, Oakland first): barrel-vaulted glass ranges and a domed palm court laid out in their own u/v frame, white frames on a stone plinth, glass partitions between themed rooms, a door wherever the route crosses a wall; themed instanced planting in peak bloom (palms, rain forest, desert, orchids, a sunken parterre, outdoor borders), hanging glass art, a waterfall, fountains and pools, benches. The ground is levelled under the footprint and follows the path (`makeGlasshousePads`, read by the city landscape); `sheltered(x, z)` keeps rain and street lamps out. The route itself is a `detours` stretch in the city config, and `clearAreas` clears map buildings, streets, trees and furniture under it (`tools/build_city.py`). About 20 draws. |
| `structures/subway.js` | `subway` | A light-rail tunnel with a lit cycle path beside the tracks (railing, tiled walls with a colour band, light strips; aqua under a river), platforms with name boards, benches and people, escalator shafts with moving treads and glass balustrades, glass headhouses over the shafts' tops (the ground opens there: the ground material's `userData.holes`), two-car trains on a timetable. Built from the city data's `routeUnderground` / `routeConveyors` / `subway` (tools/build_city.py `underground`); unlit, light baked into vertex colours, ~8 draw calls. The escalators are assisted conveyors for the ride (js/gpx.js `carryAt`). A neighbouring area that rides past the stations on the street draws only the headhouses and the shafts' tops (`subway.heads`, `subway.platforms`: baked from the subway line by `tools/bake_subway_heads.mjs`; ~6 draw calls). |
| `structures/mountain-road.js` `guardwalls.style: "concrete"`, `where: "cut"` | `mountainRoad` | [ascenso polish] Low continuous concrete kerb walls (in place of masonry) on the uphill cut side only (`riseM`: how much the ground rises 8 m out). |
| `structures/mountain-road.js` `guardwalls.joined` | `mountainRoad` | [Atlantic Road, 23 Dec 2026] Every length of rail as long as its place, so they meet at the posts (without it: long and short, with gaps). Also `bridges[].joined`, now for the thin rails of `haunch` bridges too [hetch hetchy treatment]. |
| `structures/mountain-road.js` `guardwalls.style: "wbeam"`, `tidy: true` | `mountainRoad` | [letras treatment, 23 Dec 2026] The steel rail in whole runs: short gaps closed, stumps left out, each end turned down into the ground and never begun in a sharp bend. `gaps: [{ fromM, toM, side }]` leaves it open at yards and look-outs |
| `structures/arch-bridges.js` | (real terrain) | A deck and parapets over every gorge, and open-spandrel concrete arches on the deep ones. `bridgeColors` restyles them, for example as masonry. |
| `structures/stadium.js` | `stadiumKit` | A ballpark or football stadium at its real size and place, ridden through: an escalator up, the upper deck with the field in view, a spiral ramp down. Game on: crowds, players, light towers (`tools/build_stadiums.py`). |
| `structures/box-girder.js` | `bridges[].girder`, `mainPiers` | [Atlantic Road, 23 Dec 2026] A concrete bridge cast in one long curve, for a bridge of `style: "haunch"`: a box girder that swells down to its main piers and thins to the middle of each span, tapered piers, steel rails one sees the water through. `midM`, `pierM`, `sidePierM`, `wideM`, `footM` |

### roadside

| Module | Scene field | What it does |
| --- | --- | --- |
| `roadside/details.js` | `signs`, `lookouts`, `bridges` | Guide, warning, DEC and diamond signs; turnouts; bridge decks bent to the GPX. Also `roadFrame()`, the outbound-road frame every kit uses to place things by distance and side. |
| `roadside/round-rocks.js` | `shoreRocks` | [Atlantic Road, 23 Dec 2026] The rocks along a real shore worn round by the ice, in a colour of their own, in place of the kit's broken blocks: `color`, `wet`, `share`, `low` |
| `roadside/verge.js` | `verge` | Mile or km markers, snow poles, delineator posts, rockfall on the shoulder, by stretch. `markers.style: "fr"` draws French *bornes* with coloured caps by stretch. |
| `roadside/road-walls.js` | `roadWalls` | [km18 feel, 13 Dec 2026] Retaining walls that follow the road between two distances on one side, with graffiti from 0 to 1. |
| `roadside/front-row.js` | `frontRow` | [route polish 4, 17 Dec 2026] The region's own Blender houses (`models/fronts`) in place of the map's buildings nearest the road. On by itself on country routes; `sets` picks other sets, `skip` keeps the map's buildings on a stretch. |
| `roadside/street-furniture.js` | `streetFurniture` | [route polish, 18 Dec 2026] Benches, bins, post boxes, bus shelters and café tables by region, on the sidewalks of country routes (`andenes`). On by itself; `false`: none. |
| `roadside/road-link.js` | `avenue.link` | [paris treatment, 23 Dec 2026] The street between a lap's end and its start, where the two lie apart on the same avenue: `{ left, right, walkL, walkR }`, in the avenue's own surface. |
| `landscape/park-grounds.js` | `parkGrounds` | [central park, 19 Dec 2026] A city park's own trees, one by one from the map, its paths over the lawns, fallen leaves, and the wall and avenue at its edge. The file comes from `tools/centralpark_park.py`. |
| `roadside/dry-creek.js` | `dryCreeks` | [silverton treatment, 23 Dec 2026] A dry creek's bed of pale sand winding across the road, or (`turn`, `sides`, `stepM`, `liftM`) a dry river far off over a plain. Its bed is cut in the ground beforehand (`citylib/grid_edit.py`; example `tools/silverton/ground.py`). One draw |
| `landscape/veil-wall.js` | `veilWall` | `phone` [iten treatment]: its rock's share of brightness on the phone renderer. [dynjandi treatment, 25 Dec 2026] (`fine`: 5 and the like: a brook ten metres wide with the same strands and ledges, made small) A waterfall as wide as it is high, down a mountain wall: narrow at the lip, broad at the foot, broken on many ledges into strands with dark rock between them. Two draws; reads from 2 km and from 100 m. The wall under it is cut beforehand (`tools/dynjandi/land.py`); spray, a bow and the river below it: `stepFalls` |
| `landscape/step-falls.js` | `stepFalls` | [trollstigen treatment, 24 Dec 2026] (`flood` 0–1 on the first fall: spring flood, whiter and denser water, ledges that run white; `foamM`: how far foam lies under a leap, above 16 for rapids; `tuck`: its rock goes cleanly into the hill; `bow.footY` [hetch hetchy treatment]) A great waterfall in leaps beside a road: a bowl of bedded rock, two sheets of water that jump clear of the ledges, pools, spray, a rainbow where the sun allows it. The ground under it is lowered beforehand (`tools/trollstigen/ground.py`, `foss.py` for the shape both share). |
| `roadside/ledge-rock.js` | `ledgeRock.minM` | [machupicchu treatment, 25 Dec 2026] The lowest the rock may be (1.3 m unless said): .35 lets it grow out of the verge at its ends. `jungle.turfFoot: true` (ENGINE_ROUTES `ground`, `js/engine/jungle-rock.js`): turf like the verge's on its gentle foot and brow |
| `landscape/step-falls.js` | `stepFalls[].rock: false` | [machupicchu treatment, 25 Dec 2026] The water alone, over rock that is a model of its own (`tools/machupicchu/fall.py`: one fall down across fourteen hairpins, through under the road each time) |
| `landscape/weep-wall.js` | `weepWall` | [goingtothesun treatment, 24 Dec 2026] Snowmelt over a rock wall beside the road (`rockCuts` draws the rock): threads down its beds, great falls that leap onto the road's edge, spray, a rainbow. Raise the ground behind it beforehand (`tools/goingtothesun/ground.py`, `WALL`). |
| `landscape/snow-patches.js` | `snowPatches` | [goingtothesun treatment, 24 Dec 2026] Old snow beside a road in early summer: each field follows the slope under it and keeps clear of the lane. `old: 1` [dynjandi treatment]: weathered snow, sun cups, grit, a torn edge. For any pass in June or July. |
| `landscape/sculpted-rock.js` | `sculptedRock` | [vik treatment] Great rock sculpted beforehand in numpy (`tools/vik/rock_kit.py`): sea cliffs in terraces with moss, stacks, an arch. A cliff is stored as a grid, so 2 km of it take a few hundred KB; three levels of detail. |
| `landscape/sculpted-rock.js` `overLand` | `sculptedRock` | [aoraki treatment, 26 Dec 2026] A whole mountain laid over the land as one skin (`tools/aoraki/mountain.py`: crests as lines, ice as flows, 185 KB zipped). Without the word, whatever lies under the far land's coarse cells is shaded black, as the inside of a hill |
| `landscape/sculpted-rock.js` | a rock's own `reachM` | [bealach treatment, 26 Dec 2026] In the packed file: how far off that rock is still drawn (Skye, 14 km out). Corners are 16-bit steps of 4 cm: no piece wider than 2.6 km |
| `tools/aoraki/wall.py` | `sculptedRock` + `stepFalls` | [aoraki treatment, 26 Dec 2026] A rock wall laid before the land's own slope along a stretch of road: tilted beds, buttresses, a gully; it writes where the gully's floor stands, so that a fall can run in it |
| `landscape/cliff-face.js` | `cliffFaces` | `phone` on the first [iten treatment]: the same for warm rock that glowed there. [trollstigen treatment] A great wall as rock: beds, joints and blocks wherever the hillside is steep, wet in streaks; grass stays on the ledges. For walls that showed a pattern instead of a shape. |
| `landscape/column-rock.js` | `columnRock` | [hellsgate treatment, 25 Dec 2026] Cliffs and towers of columnar lava: columns of every width that lean in groups, split and break off slanting, clefts, rubble and fallen drums at the foot. `walls`: lines on the map with a height at each point, the rock on the walker's right; `towers`: with several `tops`. Raise the land behind a wall first (`tools/hellsgate/ground.py` reads the same plan as the scene). One draw per 150 m; the engine's stone for it is `js/engine/column-skin.js` |
| `roadside/rock-cut.js` | `rockCuts` | [trollstigen treatment] Bare rock where a mountain road is blasted into the hillside, as high as the land behind asks. `groundMesh.easeM` of about [7, 15] brings the land close behind it. `landscape/bedrock.js` holds the beds and blocks all three share. |
| `roadside/rock-cut.js` `bands`, `wander` | `rockCuts` | [Santorini, 25 Dec 2026] Beds of colour by height above the sea, running on level from one leg of the road to the next: lava, ash |
| `roadside/ledge-rock.js` | `ledgeRock` | [deathroad treatment, 24 Dec 2026] A road hewn into a jungle cliff: living rock straight up from its inner edge and straight down from its outer one, with ferns, vines and broad leaves rooted on it; `tall` walls, `roofs` that reach over the road, `bays` where a lorry waits. Which side rises is read off the land. Give the `ledge` a wide `benchM` and a narrow `outM`, or soil shows in front of the rock. |
| `roadside/ledge-falls.js` | `ledgeFalls` | [deathroad treatment] Water that falls on such a road, across it or clear past its edge, and on down the cliff; `aboveM` shows it coming down the mountain, `deepM` makes it broad seen from along the road, `under` leads it under a bridge. |
| `landscape/gorge-river.js` | `gorgeRiver` | [chicamocha treatment, 24 Dec 2026] A river on a canyon's floor that can be seen from a kilometre above and from a bridge: brown-green water, pale bars, white where it is fast. One draw; the land is kept under it at every distance. `rafts`: rubber rafts that drift down a stretch of it. Its bed is cut beforehand (`tools/chicamocha/ground.py` for one: it also cuts the shoulder of a road away so that a river below comes into view, and lays level yards into a slope, `PADS`). `glances` with `liftM` and `downDeg`: the camera rises and looks down over the rail |
| `landscape/ice-tongues.js` | `iceTongues` | [jokulsarlon treatment, 25 Dec 2026] A glacier that comes down to the plain, over ground shaped for it: a crevassed back, bands of ash along the flow, blocks on end near the snout, and round its end a wall of broken pillars. `openM` leaves room for a road through it. Pattern: `tools/jokulsarlon/ice.py`, its bed `tools/jokulsarlon/land.py` |
| `landscape/ice-tongues.js` | `iceTongues.pale` | [icefields treatment, 26 Dec 2026] 0–1: ice full of air in high sun, white and grey-blue in place of deep blue. A glacier hung over a cliff: a snout whose `footM` lies on the cliff's edge (`tools/icefields/plan.py`, `land.py`) |
| `landscape/ice-tongues.js` | `iceTongues[].fineM`, `crackK`, `bandK` | [furka treatment, 26 Dec 2026] `fineM`: 160, metres up from the snout drawn in its finest cells (an ice fall: as far as `brokenM`); `crackK`: .75, how thick with blue cracks; `bandK` (on the first of the list): 1, how dark the level bands in the broken wall |
| `effects/ice-break.js` | `iceBreaks` | [furka treatment, 26 Dec 2026] A tower of ice that breaks off a glacier's wall as the ride comes by: it stirs, goes over, bursts into blocks that roll and lie still, in a cloud of powder: `[{ at, footM, highM, wideM, headDeg, fromM, toM, blocks, spreadM, seed }]` |
| `landscape/ice-cave.js` | `iceCaves` | [jokulsarlon treatment] The road through the end of a glacier: a vault of blue ice in melted hollows, light at both mouths and through `shafts` in its roof, broken ice round each mouth (`archM`, `collarM`) |
| `landscape/braid-sheet.js` | `braids` | [denali treatment, 24 Dec 2026] The same gravel rivers as a sheet over the ground, for the phones' world |
| `roadside/boards.js` | `boards` | Boards beside the road: hairpin bend signs (number, altitude, winners), town entry and exit, col summits, info. `tools/place_boards.py` places towns and cols from the map. |
| `roadside/andenes.js` | `andenes` | [ascenso polish] The street under a roadside town: raised concrete sidewalks with kerbs on built sides, retaining walls where the ground parts from the walk, aprons to each house front, stubs of side streets and stair alleys from `places.streets`. `topAt(s, lat)`: the walk's height (the race crowd stands on it). |
| `roadside/walk-profile.js` | `streetPeople` | [km18 treatment, 24 Dec 2026] Lets `streetPeople` work on a route without an `avenue`: its people walk the pavements of `oldTown` and `andenes`, and `streetPeople.spots` keeps some at a place (sitting, talking, taking a photo). `andenes.apronFlat` leaves out aprons that would lie in folds over a bank |
| `roadside/murals.js` | `murals` | [km18 treatment] A painted wall that follows the road (birds, leaves, hills, riders, your own words); `{ "ends": true }` paints the bare end walls of `oldTown`'s rows, all in one draw. The paint only: the wall must stand there |
| `effects/kites.js` | `kites` | [km18 treatment] Paper kites on long strings over a hillside, swaying in the shader; two draws for all |
| `roadside/bank-walls.js` | `bankWalls` | [patios treatment] Low brick walls behind an `avenue`'s pavements, as high as the hillside behind asks, with a planted bed up to the slope; a parapet where the land falls away. Any city or village on a slope (Kigali, Rio, Lavaux) |
| `life/cliff-divers.js` | `cliffDivers` | [Amalfi, 24 Dec 2026] A cliff-diving contest: divers leap in turn from a platform into the water far below, with a crown of spray |
| `roadside/route-place.js` | `place`, `heroFronts` | [ascenso polish] Kit models set by distance along the route (`atM`, `side`, `lateralM`, `facing`, `alongM`) or by lat/lon (`faceRoad`, `frontM`, `clearM` clears map buildings there); `heroFronts` swaps small map houses that front the road for whole Blender houses facing it. |
| `roadside/details.js` `lookouts[].style: "concrete"`, `coastRocks: false` | `lookouts`, `coastRocks` | [ascenso polish] A poured pad and concrete balustrade (no timber, no benches); no shoreline rocks on an inland road. |
| `roadside/guardrail.js` | `roadside` | Post-and-rail guardrail by stretch, with gaps at overlooks and on bridges. |

### Atmosphere

| Module | Scene field | What it does |
| --- | --- | --- |
| `atmosphere/look.js` | `look` | The cartoon look: three toon bands, cool shadows and warm light, ink outlines near the rider. `gentle` is the standard. |
| `atmosphere/baked-light.js` | `lighting` | A fixed sun with a baked shadow-height map and AO. Only moving things cast live shadows. On long routes `windowM` bakes a window around the rider and re-bakes as it moves. |
| `atmosphere/vista.js` | `vista` | Rock ribs, ledges and scree, snow in gullies, meadow mottle, forest crowns far off, aerial haze, ridge ink, cartoon cumulus. Costs no extra draw calls. |
| `atmosphere/haze.js` | (with vista) | Height fog: thick in the valleys, thin on the ridges. |
| `atmosphere/weather.js` | `weather` | Clear, marine layer or valley fog, clouds with sweeping shadows, rain on a wet road, wildfire smoke, wind. |
| `atmosphere/weather.js` `bankSky`, `bankBurnM` | `weather` | [ascenso polish] Inside a bank the sky greys to the fog colour; above its top the bank thins to a third over `bankBurnM` m (fog that clears as you climb). |
| `landmarks/far-city.js` | `farCity` | [ascenso polish] A distant city below a climb: one instanced box per WorldCover built-up cell (`tools/build_far_city.py`, ≤ 6,000 blocks, 10 triangles each, one draw call), taller toward `cores`; landmarks on its hills (`cristo`, `cruces`). Balanced and High; `lowBlocks`: an even sample on Light. |
| `atmosphere/post.js` | `post` | HDR pipeline, bloom, grade, vignette and the ink pass. |
| `atmosphere/canopy-shade.js` | (effect `canopyShade`) | Dappled sun under the crowns: a canopy-plane map of every crown near the camera along the sun ray; `bfCanopy()` in every baked-lit material (sun flecks through the leaves). |
| `atmosphere/city-haze.js` | `cityHaze` | [pittsburgh showcase, 23 Dec 2026] What hangs in a cold evening's air over a lit city: soft glows about great lamps, their beams, steam lit from below (`glows`, `beams`, `steam`, in the ride's own metres). |
| `effects/aurora.js` | `aurora` | [norway, 17 Dec 2026] The northern lights, only at night: tall curtains behind the mountains, green fading to violet, that sway and brighten in waves (`curtains`, `colors`, `strength`). |
| `effects/petals.js` | `petals` | [japan, 16 Dec 2026] Cherry petals on the wind round the rider, by stretch (`zones`); `snow` makes them falling flakes. One draw, off on Light. |
| `effects/boat-night.js` | `boatNight` | [kotor treatment, 24 Dec 2026] Rings of boats strung with lamps on far water, the shore's windows and rockets from a raft. The lamps go out one after the other between two metres of the ride (`offM`). |
| `effects/ride-boats.js` | `rideBoats` | [kotor treatment, 24 Dec 2026] Ships and sails on far water whose place is told by the ride's metre, not the clock, so a view higher up finds them further out (`list`). |
| `effects/flypast.js` | `flypast` | [paris treatment, 23 Dec 2026] Once a lap nine jets go over in a V and trail three colours that hang in the sky and drift apart. Two draws while it is there. |
| `effects/water-lanterns.js` | `waterLanterns` | [hanoi] Paper lanterns afloat on a lake beside the road, each with its reflection: one draw for all. `zones: [{ fromM, toM, side, lat: [near, far], per100, y }]`, `size`, `colors` |
| `effects/leaf-storm.js` | `leafStorm` | [ghisallo] A storm of leaves round the rider, in gusts: some whirl past, some run along the road, those that came down lie at its edges. `zones: [{ fromM, toM, k }]`, `carpet: [{ fromM, toM, perM }]`, `colors`, `windDeg`. One draw in the air, one per 120 m on the ground (none on Light) |
| `js/engine/far-crowns.js` | `ground.crowns` in `js/engine/routes.js` | [ghisallo] Woods too far off for trees: crown beside crown in the season's four colours, also over the rock of steep slopes. Needs the land cover out there: `python3 tools/far_cover.py <id>` |
| `js/engine/jungle-rock.js` | `ground.jungle` in `js/engine/routes.js` | [deathroad treatment] Wet green rock of a cloud forest on steep land and on `ledgeRock`: black water stains, moss in cushions, bare only where it is sheer. |
| `js/engine/shoulder.js`, `js/engine/ground.js` | `road.narrow`, `road.soaked` in the scene | [deathroad treatment] A one-lane road (its width and shoulders drawn smaller, full width where `keep` says so); a dirt road black under falling water with puddles in its ruts. |
| `js/engine/ground.js` | `ENGINE_ROUTES.<id>.road.puddles` | [tremola treatment, 26 Dec 2026] Standing water in the hollows of a wet road, as a share of it (.03); shows only where the look is `wet` |
| `effects/evening-flight.js` | `eveningFlight` | [sydney] A stream of bats or swallows across the sky while the ride is on a stretch: `{ fromM, toM, path: [[lat, lon, m]], count, wingM, mps, spreadM, beat, color }`. One draw |
| `effects/fireworks.js` `from`, `high`, `sizeK`, `during` | `fireworks` | [sydney] Fireworks that rise from named places (a bridge's arch, boats) in place of the roofs, `high: [min, max]` m above them, larger by `sizeK`; `during: [fromM, toM]`: also while riding there |
| `city/wet-mirror.js` | `cityBlocks.mirror` | [tokyo] A wet street that mirrors what shines over it, in its own colours: `{ signs, shops, lamps, things }` (0 to 1 each). Needs `road.one` with `damp`. No draw of its own |
| `core/mirror-view.js`, `js/engine/road-mirror.js` | `cityBlocks.mirror.view` | [monaco polish] A wet street that truly mirrors fronts, lit windows, boards, people and riders: `{ k, keep, size }`. The scene's kit is drawn once more in the road's own (leaning) plane, every second frame, only while the road is wet; not on Light |
| `js/engine/one-road.js` | `road.rubber` | [monaco polish] Tyre marks and a racing line in the asphalt itself: `{ marks: [[from, to, d0, d1, black]], line: [[metre, d, dark]] }`. No draw of its own |
| `js/engine/road-inlay.js` | `road.inlay` | [chicago polish] What is laid into the road and painted on it, wet and mirrored with it: streetcar rails in setts, concrete slabs, bands of colour along both kerbs, great words, iron covers, broken light under a railway. No draw of its own |
| `toolbox/city/tokyo-street.js` | `street.skin` | [chicago polish] A kit's painted walls as brick or dressed stone by their colour, darker at the foot, the last sun on the upper floors. No picture, no draw |
| `toolbox/city/tokyo-street.js`, `tools/seen.mjs` | `street.seen` | [chicago speed] Houses that others hide from a whole piece of the ride are not drawn there: a file worked out once by the tool, again whenever the houses change. Nothing within 350 m is left out |
| `toolbox/city/tokyo-street.js` | `street.near`, `street.order` | [chicago speed] near `{ k, fromM, toM }`: things seen from as far off as that stand in full within k of their near distance. order: drawn from the nearest to the farthest |
| `js/engine/sun-shadow.js` | routes.js `shade.rest` | [chicago speed] `[[fromM, toM, every]]`: where the sun is too weak to show it, both shadow maps are drawn only every so many frames |
| `toolbox/city/street-light.js` | `cityBlocks.roof` | [chicago polish] The shade under a railway or a deck, on the road, walls and people beneath it |
| `js/engine/road-mirror.js` | `cityBlocks.mirror.view.damp` | [chicago polish] The true mirror also where `road.damp` says the road is wet |
| `city/sign-wave.js` | `signWave` | [madrid] Roof letters, bulb-framed theatre boards and upright signs on a street's fronts that flicker on one after another ahead of the rider and stay on: `{ leadM, fromM, off, items: [{ atM, side, lat_, y, w, h, text, look, color, face, both }] }`. All in one draw. Invented names only |
| `city/show-lights.js` | `showLights` | [lasvegas] A whole city's neon in one or two draws: glass tubes, bulbs and lit letters out of a file of strokes, each coming on at its own metre of the ride (counted over all laps) and beginning to move between two metres; all movement in the shader: `{ file, leadM, moveM: [from, to], off, power }`. A tube always shows its width to the camera and never gets thinner than a pixel. Off unless asked |
| `city/living-screens.js` | `livingScreens` | [lasvegas second round] Picture walls on a city's fronts, in one draw, each playing a slow scene of its own out of the shader (sun, road, wave, bloom, disc, stars): `{ leadM, power, items: [{ lat, lon, y, faceDeg, w, h, show, color, color2, onM, youM }] }`. From `youM` on it shows the rider, live (`js/engine/live-screen.js`; High and Balanced). Off unless asked |
| `effects/search-lights.js` | `searchLights` | [lasvegas second round] Searchlights that swing slowly through the night sky, in one draw: `{ power, items: [{ lat, lon, y, color, azDeg, tiltDeg, swingDeg, seconds, highM, wideDeg, onM }] }`. Off unless asked |
| `js/engine/route-race.js` `poleGaps` | `raceDay` | [lasvegas second round] `poleGaps: [[fromM, toM], …]`: no tall flag poles there, so that signs stay free |
| `city/black-out.js` | `blackOut` | [lasvegas second round] A whole city goes dark for a moment and comes back at once: windows, lamps, neon, picture walls, searchlights and stand floodlights together: `{ spans: [[fromM, toM], …], easeM, backM }` by the ride's metres over all laps. Off unless asked |
| `effects/fountain-jets.js` | `fountainJets` | [madrid] Moving water for a city's fountains, white by day and lit from below in the evening: rings of jets `{ lat, lon, yM, rings: [{ n, r, to, high }], color, show: { fromM, toM, high } }`; `show`: they rise in waves while the ride is on that stretch (the first four fountains). One draw |
| `effects/fireworks.js` `more` | `fireworks` | [lasvegas second round] `more: [{ from, duringRide: [fromM, toM] }, …]`: other places for other stretches of the ride |
| `effects/jet-wave.js` `rows[].arch` | `jetWave` | [lasvegas second round] A row whose water arches over the road: `{ off, arch: m across, high, betweenM: [fromM, toM], each, rideM: [fromM, toM] }` |
| `effects/jet-wave.js` | `jetWave` | [lasvegas] A long water beside the road whose lit jets rise as the rider passes, a wave that keeps pace with him and grows from lap to lap: `{ path: [[lat, lon, metre], …], yM, wideM, everyM, rows: [{ off, high, colors }], laps, lengthM }`. Two draws. Off unless asked |
| `effects/sky-figures.js` | `skyFigures` | [lasvegas] Small lights that draw figures in the night sky and fly from one to the next as the ride goes on: `{ count, size, moveM, figures: [{ fromM, at, faceDeg, highM, lines, color, color2 }], toM }`. One draw. Off unless asked |
| `roadside/banked-track.js`, `core/road-bank.js` | `bankedTrack` | [monza] A road that leans: a banked curve of old concrete slabs the rider, the bots and the camera really stand on (the ridden line keeps its height, so gradient and resistance know nothing of it), with a walkway, a rail, creeper on its back and openings for a road below: `[{ fromM, toM, easeM, high, lowM, wideM, slope, curve, walkM, openings: [{ atM, halfM }] }]`. The ordinary road is left out there; the land lies under the slab. Off unless asked |
| `life/lantern-walk.js` | `lanternWalk` | [monza] People with lanterns who appear on the last lap: along a bank's crest (`crest`), walking beside the road (`lat`, `count`, `mps`) or in places of their own (`places`); each group from a metre of the ride counted over the laps (`wakeM`, `earlyM`), lit ahead of the rider (`aheadM`). Points of light, soft discs on the ground, small people near by. Off unless asked |
| `effects/hung-lamps.js` | `hungLamps` | [monza] Small lamps on wires, from tree to tree over a road or along a roof (`strings`); they come on ahead of the rider (`wakes`), light what lies under them and are drawn out in streaks on a damp road (`wet`: by the ride's metre). The engine's leaf carpet is `ground.litter` (js/engine/leaf-litter.js), tyre marks on a road with verges `road.rubber`; `bankedTrack[].line` lets the ridden line climb a banking on later laps, `lanternWalk` `wave` sends lifted lanterns round its crest |
| `effects/passing-shower.js` | `passingShower` | [lasvegas] Rain that comes and goes between two metres of the ride: `{ fromM, toM, easeM, color, strength }`; the wet road is `rideLight`'s `wet`. One draw while it rains. Off unless asked |
| `roadside/avenue.js` `cleanLawn`, `paintTone`, `asides[].onGround`, `lawns[].onGround` | `avenue` | [madrid] A lawn or paved strip that lies on the land where it leans to a lower street; Lawns without withered patches; lane paint of another tone, so that it does not turn blue under an evening sky |
| `effects/petal-storm.js` | `petals.storm` | [tokyo] A gust that tears petals off the trees and drives them over the road in waves: `{ fromM, toM, count, wind, from, colors, size, base, k }`. One draw, a third as many on Light |
| `effects/sky-lanterns.js` | `skyLanterns` | [tokyo] Paper lanterns that rise from a square or courtyard as the rider comes near and go out high up: `{ fromM, toM, areas: [{ x, z, r }], y, count, highM, mps, size, wind, colors }`. One draw, half as many on Light |
| `life/street-people.js` `here`, `hereLook`, `kerbM`, a zone's `look` | `streetPeople` | [tokyo] People at a named spot or going round one (dancers), clothes by place, nobody waiting in the gutter |
| `city/city-blocks.js` `spreadNames`, `downtown.plain`, `far.grain` | `cityBlocks` | [tokyo] No two shops of one name near each other; a plain far city that costs less; a coarser far grid |
| `js/engine/fog-sky.js` | The route's fog bank (`weather.mist`) closes over the sky too, so no blue stands above grey hills: `fogSky: { heightM, reachM, bank, gaps: [[fromM, toM]] }` (`gaps`: the bank opens there for a view) in `js/engine/routes.js` (Falls Creek) |
| `js/engine/crown-mosaic.js` | Woods seen from across a valley: past the last planted trees the ground wears their crowns, each its own colour, melting into a speckled cloth further off: `ground: { mosaic: { colors: [three leaf colours, the evergreens'], dark, sizeM, fromM } }` in `js/engine/routes.js` (Linn Cove) |
| `js/engine/sun-beams.js` | Shafts of sun that stand between trees by the metre and turn with the ride’s light: scene `sunBeams` (Avenue of the Giants) |
| `js/engine/pale-stone.js` `ground.pale.mown` | Kept grass on both sides of a parkway: `mown: [from, to]` metres from the road's middle, green under the fallen leaves, giving way to the wood's floor between the two (Linn Cove) |
| `js/engine/routes.js` `tarPads`, `nameless`, `oneShape` | `tarPads: true`: overlooks of style `asphalt` in the road's own asphalt, no plants on them, their benches and rails hidden past 520 m, parked `vx_` cars in clean paint. `nameless: true`: the route's own title does not choose the surface of all that stands in it (a title with "viaduct", "tunnel", "arches" … lays masonry on every fence). `oneShape: true`: one shape a tree kind instead of two, half the near trees' draws (Linn Cove) |
| `bridges[].girder.color` | A cast bridge's own colour, so that a small one doesn't outshine the sight behind it (Linn Cove) |
| `js/engine/fog-sky.js` `thick` | `fogSky: { thick: [[fromM, toM, times]] }`: the bank lies that many times as thick on a stretch; closed before a `mist.toM` with a short `fadeM` it tears open on a view (Linn Cove) |
| `js/engine/sea-mirror.js` | [venice, 24 Dec 2026] Water that mirrors what stands at it: the named groups drawn a second time from under the sea and laid on its ripples: `sea: { calm, mirror: { keep: 'City houses\|Movers', k: .92, ripple: .5 } }` in `js/engine/routes.js`. Off on Light |
| `landscape/karst-towers.js` `karstTowers` | [ninhbinh, 25 Dec 2026] Limestone towers straight out of a plain or a lake: seven shapes, worn in at the waterline, wooded backs, `massif` for a mountain the road goes through. Its stone and leaves in the engine: `js/engine/karst-skin.js`. Computed lists: `tools/ninhbinh/towers.py` |
| `landscape/river-cave.js` `riverCave` | [ninhbinh] A river that takes the road through a mountain: wet vault, halls, dripstone, a true mirror, boats beside the rider and lanterns that wake ahead of him. Needs `bore: { fromM, toM, halfM, bowed: true, rim }` in `js/engine/routes.js` (a wide cut-out that follows a bent road, no grass in it) |
| `effects/water-mist.js` `waterMist` | [ninhbinh] Banks of mist that lie low on named waters and nowhere else |
| `effects/lantern-light.js` | `lanternLight` | [sleepyhollow] Warm light of many small lanterns on ground, road, models and people without lamps of the engine: `{ points, k, cellM, highM, rider }`; `rider`: the glow the rider carries. No draw of its own |
| `js/engine/ride-light.js` keys `night`, `even`; look `cloudK`, `halo`, `skyK`, `lamp`; `moon.sun` | `ENGINE_ROUTES.<id>.rideLight` | [sleepyhollow] A ride from dusk into a moonlit night: the moon stands where the light comes from; `even` lets the light change its side unseen. For rain give the route a `rainLook` with `night: 1` |
| `js/engine/delta-crops.js` | [ninhbinh] `under.more: ['deltarice']`: flooded rice in the painted fields: picture red .85-.90 young, .90-.955 ripe |
| `js/engine/sacred-crops.js` | [vallesagrado] `under.more: ['sacredcrops']`: Andean fields on the painted plots: picture red .62–.68 red quinoa, –.74 golden, –.80 orange, –.87 tall maize, .88–.94 barley. Pattern: `tools/vallesagrado/fields.py` |
| `stillLake.spans` | [ninhbinh] The still lake's true mirror on several stretches of the ride, not one |
| `sculptedRock.thin` | [lemmon] Walls of one skin cast from both their faces: no line of light along their foot |
| `farLand.desert` | [lemmon] The land past the map bare and red-gold on phones, not green |
| `landcover.beyond` (places file) | [lemmon] What lies outside the cover's box (a class number, 7 bare rock), or the engine plants woods there |
| `road.vergeSoil`, `under.byM` (`js/engine/routes.js`) | [lemmon] The shoulder's own earth where the land's is paler; how much of each small plant by height above the sea |
| `under.more: ['redtussock']`, `ground.windWaves`, `ground.high.tilt` (`js/engine/red-tussock.js`) | [crownrange] Waist-high red tussock from where `ground.high` begins, gusts that run through the blades and over the hills behind as waves of light (`{ k, reachM, clump, glow }`); `tilt: [x0, z0, x1, z1, down, up]` lets the grass line rise along the ride |
| `under.noShade` (`js/engine/routes.js`) | [crownrange] Small shrubs and low scrub cast no shadow |
| rock names ending in `_vrachosschist` (`js/engine/weathered-rock.js`) | [crownrange] Schist: thin tilted leaves, slabs and joints, quartz lenses, lichen; no straight cracks where two faces meet |
| `street.name`, `raceDay.cheers`, `raceDay.ownArch`, `streetPeople.here[].y` | [venice] The street batch's own name (`City houses`: plaster grain and shadows); the words on the race boards (instead of the country's); no inflatable finish arch, the route brings its own; a placed person's height on a floor laid as a model. A kit's thing with one model only is shown at every distance by it |
| `life/race-day.js` | `raceDay.kom[].arch: false` | [furka treatment, 26 Dec 2026] The climb counts, but its gate and tents are left out (a sight stands behind them) |
| `js/engine/storm-deck.js` | A gale's sky: a torn cloud deck with a bright strip left open over the horizon and rain hanging under it, mirrored in the sea. `deck: {}` in the route's entry and `deck: [cover, gap, dark, rain]` in its look or any `rideLight` key, so it can open along the ride (Atlantic Road). Rain over 1 stands wider along the horizon and darker (Roubaix: 1.8) |
| `js/engine/routes.js` `sea.swell`, `fallow` | `sea: { swell: 1.7 }`: the open sea's waves that many times as high, the surf with them. `fallow: true`: the map's farmland lies as grass meadow, not as ploughed fields (Atlantic Road) |
| `js/engine/adopt.js` `…_wornrock`, `…_wornslab` | A model named so (with a letter after it) wears the engine's stone without turf on its back (Atlantic Road) |
| `js/engine/adopt.js` `…_ashlar`, `…_cesped` | [machupicchu treatment, 25 Dec 2026] A placed model named so wears fitted stone in courses, or mown turf, over its own colours |
| `tools/inca/__init__.py` | [machupicchu treatment, 25 Dec 2026] Inca parts for any route in the Andes: `terraces` over a height function, `house`, `qolqa` (storehouse), `tower`, `gateway`, `blocks`, `crop` + `beds` (strips of maize, quinoa, amaranth, potatoes along the terraces near the road), `slim` (a packed model a tenth lighter) |
| `js/engine/wall-falls.js` | The scene's `mountainRoad.waterfalls` as white water that widens, tears and lies in the drawn rock at any distance; one draw: `wallFalls: { widthK, wet }` in `js/engine/routes.js` (Milford Road) |
| `js/engine/routes.js` `road.mossy`, `seaToM` | `road: { mossy: true }`: the road's shoulder goes over into the wood's floor, no torn gravel band under trees; `seaToM`: no sea is drawn past this metre (Milford Road) |
| `streams[].wild`, `bank: false` | A mountain stream: edges that come and go and run out into the ground, broken white water over its stones (`wild` 0–1); `bank: false` lays no strip of gravel beside it (Milford Road). A stream's name must not hold a word such as forest or tree: the engine hides meshes by such names |
| `mountainRoad.guardwalls[].footFlush` | The footing kept inside the wall's own faces: no pale flakes along the wall's foot where the verge lies level with it (Meteora) |
| `mountainRoad.guardwalls[].minRunM` | No guard rail shorter than this many metres; gaps under half of it are closed (Milford Road) |
| `effects/cloud-sea.js` `aboveM`, `riseM` | For a road that climbs out of the cloud: `aboveM: [from, to]` lets it gather as the camera rises through these heights, `riseM: [from, to, top]` lifts it to a new top (Falls Creek) |
| `life/regional-herds.js` off | `noHerds: true`: none of the country's own sheep, deer and cattle beside the road (Milford Road) |
| `js/engine/falls.js` `y`, `spray` | A waterfall close to the road: its foot at a height of its own, and less spray (`falls: [{ …, y, spray }]` in `js/engine/routes.js`) |
| `js/engine/land-fields.js` | [flanders treatment, 24 Dec 2026] The land cut into fields, each with its own crop, for the engine's ground: young wheat with its wheel tracks, ploughed earth, rapeseed in flower, beet in ridges, hay, pasture; hedges on some of the edges; bluebells where asked. `ground: { fields: { amount, turn, long, wide, nearM, maxSlope, mix: [pasture, wheat, ploughed, rape, ridges], bells: [[x, z, radius]], clear: [[x, z, radius]], wheatC, soilC, rapeC, hayC, hedgeC } }` and `under: { more: ['fieldcrops'] }` in `js/engine/routes.js`. No model, no map; steep land, woods, villages and the verge stay as they are |

### Life

| Module | Scene field | What it does |
| --- | --- | --- |
| `life/figures/` | (used by the kits below) | The figures kit: soft cartoon people, cyclists, dogs, strollers and vehicles. **The people are the wardrobe's** (`wardrobe.js`, modelled by `tools/people/wardrobe.py`; pictures: `node tools/people/look.mjs <out>`): one body, 16 tops, 8 legs, 8 skirts and tails, 8 hats, 10 heads of hair, 6 faces, four detail levels, one instanced draw a level whatever they wear; `dress()` picks by place, height and weather (`climate.js` reads the scene's `region`; a scene may say `"people": { "region", "tempC" }`). Nothing to set for a new map. `people.js`: the skinned crowd, with outfits, kids and props, animated by baked clips (`rig.js` → `npm run figures` → `clips.js`) in the vertex shader; `Crowd` places them around the camera in one draw per level. `vehicles.js`: 11 vehicle kinds, wheels that turn, brake lights, and a light parked version. Look at it with `npm run snap:figures` or `tools/figures-gallery.html`. |
| `life/traffic.js` | `traffic` | Two-lane traffic both ways: overtaking, waiting, pulling into overlooks. Cars, hatchbacks, SUVs, pickups, camper vans, motorhomes, motorbikes and road cyclists from the figures kit. `mix` adds kinds such as `jammer`. |
| `life/wildlife.js` | `life` (kit `wildlife`, the default on real mountains) | Goats, bighorn, marmots, squirrels, a bear, ducks, ravens, an eagle, alpine cows and sheep at `moments` or in zones. |
| `life/coast-life.js` | `life` (kit `coast`, the default on a real coast) | Pelicans, gulls, a condor, grazing cattle, lighthouses. Its bird geometry is shared with wildlife. |
| `life/race-day.js` (Ascenso keys) | `raceDay` | [ascenso polish] `flags` kinds `co` (Colombia, 2:1:1), `cali` (five stripes, the reds a third), `valle` (celeste over white) — striped on the impostor cards too; `paintInks`, `paintLogos`, `paintClean` (legible spray, little overspray); `fanShirts` (the four colours of the `orange` share); `startM` + `labels.start` (a start gantry); `kom` banners. `setSidewalk(andenes)` stands the crowd on the walks. |
| `roadside/boards.js` kinds `warn`, `limit`, `ruta` | `boards` | [km18 realism] Shaped signs cut out of the atlas: a yellow diamond warning (`symbol`: `descent`, `curveL`, `curveR`), a round speed limit (`number`), a national road shield (`number`). |
| `structures/mountain-road.js` `chevrons`, W-beam section | `mountainRoad` | [km18 realism] Yellow-black chevron boards round the outside of bends sharper than `chevronDeg` over 30 m; the `wbeam` guardrail is now a corrugated section. |
| world.js `finishView` | `finishView` | [km18 realism] A one-way stage's roll-out: the last `coastM` ease to `lane` and turn the bike up to `turnDeg` toward the view; once stopped the chase camera turns apart from the bike to `bearingDeg` (or the most open bearing on `side`, terrain and map buildings counted), rising `liftM`; the summary waits `summaryDelayS`. Plays only when the ride ends at the stage's end. |
| stylized-terrain.js `roadStub` | `roadStub` | [km18 realism] The road drawn on past a one-way stage's end for `lengthM`, its corridor cleared. |
| `js/engine/world.js` `roadOn: true` | ENGINE_ROUTES | [Atlantic Road, 23 Dec 2026] The engine keeps the road past the finish (`roadside/road-on.js`), which it otherwise hides. |
| `js/engine/ground.js` `softVerge: true` | ENGINE_ROUTES | [Atlantic Road, 24 Dec 2026] The gravel beside the road thins out stone by stone into the turf, no hard line at its edge. |
| `js/engine/ground.js` `road.patched`, `road.tight` | ENGINE_ROUTES `road` | [Hardknott, 25 Dec 2026] `patched` 0–1: a lane mended over and over, squares of darker and paler tar with sealed edges; `tight: true`: the loose stones beside the road thin out within a metre. `rockCuts[0].plain: true`: a finer stone picture on cuttings, without the great cracks. |
| `js/engine/one-road.js` `road.marble` | scene `road` with `one` | [Santorini, 25 Dec 2026] Broad uneven slabs of pale marble with whitewashed joints, wall to wall. In `routes.js` `rideLight.linger: { seconds, waitS, toM }`: the light runs on while the finish view holds, so a sun can set |
| `js/engine/one-road.js` `road.ashlar` | scene `road` with `one` and `marble` | [Olympus, 26 Dec 2026] From this metre on the marble is great fitted white slabs with a line of gold let in on either side. `marble: 2`: the same stone without its polish, for a road that runs at a low sun. In `routes.js` `road.kerbM` with `even`: how far from the middle the paving reaches on a country road, its edge crumbling into the verge |
| `js/world/toolbox/effects/cloud-sea.js` `rideM` | `cloudSea` | [Olympus, 26 Dec 2026] `rideM: [from, to]`: the cloud gathers between these metres of the ride, whatever the height, so it can lie ready behind a gate |
| `js/world/toolbox/life/figures/wardrobe.js` `ancient` | `people.region` | [Olympus, 26 Dec 2026] Townspeople of the ancient Mediterranean: tunics, long robes and wraps in plant dyes, bare heads, no modern thing on them |
| `js/world/rider-storm.js` | a kit's `storm` (`js/kit/catalog.js`) | [Olympus, 26 Dec 2026] What a kit has beyond paint: wings on the helmet, sparks off the tyres, a thunderbolt to throw (the emote `thunder`). Bolts that glow on jersey (`pattern: 'storm'`), shorts (`bolts`) and frame (`design: 'storm'`) are in `rider.js` |
| `js/world/rider-hair.js` | a rider's body (`js/kit/body.js`) | [rider body, 30 Dec 2026] Hair below the helmet: short, shoulder length, ponytail, braid, in six colours; long hair lies along his back and swings. The size (rider and bike together) and the shape (`shapeBody`: man, woman, or the model as it is) are `setBody` in `js/world/rider.js`. Yours from the profile, the others' from their names (`bodyFor`). |
| `js/engine/ground.js` `road.poured`, `js/engine/cast-wall.js` `castWalls` | `routes.js` | [Rastro, 26 Dec 2026] `poured: [fromM, toM, everyM, firstM]`: a road of pale poured slabs with dark joints, and a pool of lamplight on it every so many metres once it is dusk. `castWalls: [lean, height]`: the scene's `terraceWalls` as weathered concrete (pour lines, runs of water, moss) in place of laid stone. Off without them. |
| `js/engine/ground.js` `laneK`, `cloudRun`; `js/engine/fell-plants.js` | ENGINE_ROUTES `ground` | [Hardknott, 25 Dec 2026] `laneK`: the gravel edge follows a road made narrow by `road.narrow`. `cloudRun: [speed, size, depth]`: the clouds' shadows run over the hills. `fell: { bracken, topM, hill, wetM }` with `under.more: ['bracken', 'foxglove', 'cottongrass']`: a British fellside in June. |
| `js/engine/moor-plants.js` | ENGINE_ROUTES `ground.moor`, `under.more` | [snaefell treatment, 27 Dec 2026] Gorse in flower (`whin`) and heather (`ling`) by height: `under.more: ['whin', 'ling']` with `ground.moor: { whin: [from m, to m, how much], ling: […] }`. Also the four-horned sheep `loaghtan` for herds, `raceDay.poleFlag` (stripes of the flags on poles) |
| `js/engine/adopt.js` `quiet: /names/`, `js/engine/props.js` `herdM: 420` | ENGINE_ROUTES | [Atlantic Road, 24 Dec 2026] Small things whose names match cast no shadow; placed flocks are drawn only within so many metres. Together about 30 draws fewer at the busiest places. |
| `atmosphere/weather.js` `mist` | `weather` | [km18 realism] `{ fromM, toM, amount }`: thin mist over a stretch of road (near air greyed, the far edge in by up to a third). |
| `life/map-life.js` `mv_hangglider` | `life.movers` | [linncove, 24 Dec 2026] A hang glider in red, white and gold for a mover of kind `gliders` (model: `tools/linncove/kit.py`, its own 26 kB file) |
| `life/ground-flock.js` | `groundFlocks` | [silverton treatment, 23 Dec 2026] A flock feeding beside the road that goes up as the rider comes, wheels over him and flies off (galahs; by `body`, `back`, `wing` also cockatoos, gulls, pigeons). Two draws |
| `life/skein.js` | `skein` | [central park treatment, 24 Dec 2026] Geese on the water beside the road: they run, go up together as the rider comes, gather into a V and fly on along the shore at a rider's pace. Two draws, only within 900 m |
| `effects/jet-fountain.js` | `jets` | [central park, second round, 24 Dec 2026] Water jets in a lake, a tall one with a ring of lower ones, falling back in drops. One draw a fountain |
| `tools/centralpark/hills.py` | the pattern for low hills on a baked ground: smooth domes a set way off the road, each with a ring for its trees | [central park, third round, 24 Dec 2026] Gives flat lawns depth; the road, its banks and its metres stay. Copy it with the route's own list |
| `js/engine/ride-light.js` (option) | `amber` in a key's look | [central park, third round, 24 Dec 2026] The golden hour's sky in a light that sinks along the ride |
| `js/world/toolbox/life/company.js` | `Company(n, s, kitOf)`, `COMPANY` | [small updates, 29 Dec 2026] Every route with `company`: who stays with the rider and who rides at his own pace |
| `js/world/toolbox/life/race-riders.js` | `inTheWay(behindM, acrossM)` | [central park, third round, 24 Dec 2026] Every route: another rider between the camera and one's own fades out and in again |
| `js/engine/sky.js` (option) | `amber: 0–1` in a route's `look` in `js/engine/routes.js` | [central park, second round, 24 Dec 2026] A golden hour's sky: amber low towards the sun, peach round the horizon, warmer sunlight; the light keeps its strength |
| `js/engine/lit.js` (option) | `flecks: 0–1` on a route's line in `js/engine/routes.js` | [central park, second round, 24 Dec 2026] Sun flecks through the crowns on the shaded road and verge; for routes whose shade is trees' |
| `effects/leaf-waves.js` | `leafWaves` | [central park treatment, 24 Dec 2026] A stretch where the wind sweeps fallen leaves over the road in waves. One draw, only there; off on Light |
| `life/run-group.js` | `runGroups` | [iten treatment, 26 Dec 2026] Groups of runners in training on dirt paths beside the road: `beside` (they run along with the rider), `meet`, `pass`, `ring` (round a track); dust at their feet, children among them if asked. They keep to the rider's own pace and never run in his lane. One pool of figures, one draw for the paths, one for the dust |
| `life/fan-run.js` | `fanRun` | [alpedhuez treatment, 26 Dec 2026] Fans who wait at the edge of a climb, run beside the rider for a stretch and step back before his wheel: `[{ fromM, toM, count, tops, lat }]`, never nearer the road's middle than 1.9 m. One pool, drawn only near |
| `roadside/boards.js` `postBehind` | `boards` | [alpedhuez treatment, 26 Dec 2026] A board's post behind its lettering, not across it |
| `life/herd-spots.js` | `herdSpots` | [ventoux treatment, 23 Dec 2026] A small group of one kind of animal at a place of its own beside the road: `{ atM, side, lat, kind, count, spreadM, walk, faceDeg }`, any name in `figures/animals.js` (new: `boar`, `boarYoung`). Drawn within 420 m, one draw a kind `scale`: a little over life. |
| `life/figures/animals-north.js` | `herdSpots` | [transfagarasan treatment, 26 Dec 2026] `brownBear`, `brownBearCub` |
| `life/herd-run.js` | `herdRun` | [chalten treatment, 24 Dec 2026] A small herd that grazes until the rider is close, runs along beside him for a stretch and turns away: `{ fromM, toM, side, lat, outLat, kind, count, leadM, spreadM, scale }`. One draw a herd |
| `life/herd-run.js` | `herdRun[].smooth` | [bealach treatment, 26 Dec 2026] Near by each animal wears its grown skin (`js/engine/beasts.js`) |
| `life/cattle-drove.js` | `cattleDrove` | [bealach treatment, 26 Dec 2026] Cattle driven down a mountain road against the rider: seen as a file on the bends above, met head-on at the roadside, never in his lane: `[{ fromM, toM, headM, gapM, pace, side, lat, kind, count, roomM, scale, dogs }]` |
| `life/figures/animals-highland.js` | `herdSpots`, `herdRun`, `cattleDrove` | [bealach treatment, 26 Dec 2026] Shaggy Highland cattle `kyloe`, `kyloeDun`, `kyloeBlack`, `kyloeBull`, `kyloeCalf`; `redStag`, `redHind`, `redCalf` |
| `life/cattle-drove.js` | `cattleDrove[].abreast` | [crownrange treatment, 26 Dec 2026] A mob of sheep instead of a file of cattle: `abreast` so many side by side, `wideM` across, `closeM` nose to tail, `with: [{ kind, back, lat }]` riders and people beside it |
| `life/figures/animals-muster.js` | `herdSpots`, `cattleDrove` | [crownrange] Merinos `sheepMerino`, `sheepMerinoPale`, `sheepMerinoDust`, `sheepMerinoRam`; musterers on horseback `musterBay`, `musterGrey`, `musterChestnut` |
| `life/mail-coach.js` | `mailCoach` | [tremola treatment, 26 Dec 2026] A horse-drawn coach that comes down the bends towards the rider and passes him on its own side: `[{ asset, wheels: [[asset, x, y, z]], fromM, headM, pace, toM, lat, scale, team: { kind, at: [[ahead, right]], scale } }]`; wheels and legs turn with the way it makes. The coach itself is a kit thing (`tr_carrozza` in `models/tremola/tremola.json`) |
| `life/figures/animals-alps.js` | `herdSpots`, `cattleDrove` | [tremola treatment, 26 Dec 2026] Alpine cows with flowers and a bell for the way down from the alp: `crownedCow`, `crownedCowGrey`, `crownedCowDark`; coach horses in harness `coachBay`, `coachChestnut`, `coachGrey` |
| `life/stampede.js` | `stampede` | [hellsgate treatment, 25 Dec 2026] A great herd that grazes until the rider is close, gallops beside him in its own dust, draws ahead, crosses the road well in front of him and is gone over the plain; tied to his distance, so nobody is in his lane. [cairo, 25 Dec 2026] `stays` (they keep beside him to the end, nobody crosses), `fileM` (in single file, so far apart: a caravan), `gait` (how fast they step), `leadM` (how far ahead of him their middle is) |
| `life/winged-horse.js` | `wingedHorse` | [olympus treatment, 26 Dec 2026] A winged horse that rises beside the road, keeps the rider company and flies on ahead, by keys in the ride's own metres (`keys: [[atM, ahead, right, up], …]`). One skin on rigid bones from a file (`tools/olympus/pegasus.py` writes one). One draw |
| `effects/sky-bolt.js` | `skyBolts` | [olympus treatment, 26 Dec 2026] Lightning that strikes a place as the ride passes a metre: branches, one soft flash (never two within 1.2 s), sparks if asked. Place it with `atM`, `right` and `aheadM`, and photograph each from its `fromM`: a strike outside the picture is seen by nobody. Two draws while one shows |
| `life/wall-goats.js` | `wallGoats` | [sacalobra treatment, 26 Dec 2026] Goats that leap down a rock wall from ledge to ledge as the rider draws near, run on the road ahead of him and turn off to graze. Each has a path of its own `[metre, metres right of the road, height]` from the ledges to the road's edge; `tools/sacalobra/rock_kit.py` writes them from the rock it sculpts. Tied to the rider's distance; the nearest stays `leadM` ahead |
| `life/figures/animals-riders.js` | any animal list (`herdSpots`, `stampede`) | [cairo, 25 Dec 2026] Animals with somebody in the saddle: `horsemanWhite/Bay/Black/Chestnut`, `camelRider`, `camelRiderRed`, `camelLoad`, `camelShades` (a camel in sunglasses) |
| `life/herd-crossing.js` | `herdCrossing` | [denali treatment, 24 Dec 2026] A herd that crosses the road ahead of the rider, tied to his distance so that nobody is in the lane when he comes: `{ atM, from, kind, count, leadM, clearM }` |
| `life/herd-crossing.js`, `herd-spots.js` | `flock` | [transfagarasan treatment, 26 Dec 2026] `true`: a great many animals, drawn a little plainer near by. Photograph a crossing from the rider's own place every 15 m: a bend can hide it |
| `landscape/sunk-lane.js` | `sunkLanes` | [flanders treatment, 24 Dec 2026] A road worn deep between two earth banks (a Flemish or Norman *holle weg*, a Devon lane): `[{ fromM, toM, leftM, rightM, startM, slope, topM, backM, easeM, wave }]`. The ground itself rises, so grass, trees and people stand on it. With `groundMesh: { fineCells: 64 }` the ground is drawn finer there; `startM` 4.6 and `slope` under .8 keep the course check clean |
| `landscape/sunk-lane.js` `pitM`, `side`, `startM` | `sunkLanes` | [Santorini, 25 Dec 2026] The ground beside the road dug away that deep, close up to it, for things that stand on a floor of their own: an excavation |
| `effects/fan-smoke.js` | `fanSmoke` | [flanders treatment, 24 Dec 2026] Coloured smoke from fans' torches beside a climb: `[{ atM, right, color, highM, wideM, puffs }]`. One draw, none on Light |
| `life/bowl-crowd.js` | `bowlCrowd` | [Roubaix, 25 Dec 2026] A packed stadium: some thirteen thousand people in a few draws, each in a place of his own from a file, who rise with their arms up as the rider comes by and sit back behind him; flags on the rim and swung in the crowd; confetti at the line. `roar: [[metre, 0–1], …]` says how many are up. Far off only a quarter are drawn; Light has every other place empty and no confetti |
| `life/terrace-dance.js` | `terraceDance` | [Valle Sagrado, 26 Dec 2026] A festival on a hillside: some fifteen hundred dancers in rows on terraces, in rings and lining a way, all to one beat: a wave of raised arms runs along the rows, skirts fly out in a turn made together. Everyone's place comes from a file (`tools/vallesagrado/city.py` writes one); one draw; Light has every other dancer |
| `effects/road-dust.js` | `roadDust` | [Roubaix, 25 Dec 2026] Dust hanging low over a stretch of old stones in low sun: `[{ fromM, toM, amount, color }]`. One draw, thinner on Light |
| `materials/kit-walls.js` | `roadKit.walls` | [Roubaix, 25 Dec 2026] Brick courses, tiles and rain-stains drawn on a street kit's own walls near by, from a mark in each face's colour (254 brick, 253 tiles, 252 plaster); from afar only the soot, so nothing flickers |
| `effects/candle-wake.js` | `candleWake` | [Guanajuato, 28 Dec 2026] The street's lamps go down as the rider reaches a tunnel, then the candles inside catch ahead of him at his own pace; nothing flashes. Needs `street.stone` and a live evening |
| `materials/kit-stone.js` | `street.stone` | [Guanajuato, 28 Dec 2026] Masonry drawn on a street kit's own faces, from a mark in the face's gloss: .05 cut stone in courses, .10 rubble, .16 paving in slabs; on these the face's glow is the light that falls there, worked out beforehand (`tools/guanajuato/light.py`: straight from every candle, and twice from stone to stone); painted faces get brushed lime plaster |
| `effects/fan-smoke.js` `onM`, `farM` | `fanSmoke` | [stelvio treatment, 25 Dec 2026] Lit only between two metres of the ride, and seen from kilometres off: torches every 26 m along the legs, lit from below as the rider comes, draw a whole wall of hairpins in colour |
| `effects/balloons.js` | `balloons` | [uyuni treatment, 24 Dec 2026] Hot-air balloons low over open country, lit from inside toward evening: `list: [{ atM, side, latM, upM, r, paints, swayM }]`, `homeOnly` (an out-and-back: only on the way home), `riseM: [from, to]`, `glow`, `y`. One draw each |
| `landmarks/cased-pyramids.js` | `casedPyramids` | [cairo, 25 Dec 2026] Pyramids as they were when new: courses and joints worked out in the shader, gilded tips, or in steps (`steps`); by night a light show that climbs the stone (`show`), a cyclist of light (`rider`), searchlights (`beams`), plain ones on the horizon (`far`). No download, two draws |
| `effects/zip-line.js` | `zipLine` | [jebeljais treatment, 26 Dec 2026] A zip line hung over the road, people flying along its two ropes one behind the other: `[{ path: [[lat, lon, m above the sea], …], count, mps, scale, fromM, toM, suits }]` (a hanging curve from a launch over a bend to a landing: `zipline()` in `tools/jebeljais/plan.py`). Two draws |
| `js/engine/routes.js` `airM`, `tarPads: 'even'`, `road.crisp` | ENGINE_ROUTES | [jebeljais treatment, 26 Dec 2026] `road: { crisp: true }`: new asphalt, fine-grained, with a clean straight edge. `airM: 0` (metres above the sea the air starts from) gives an inland route the blue distance its height deserves: without a sea there was none. `tarPads: 'even'`: new smooth asphalt on a pull-in, no stones to be told apart. |
| `landscape/far-terrain.js` | `farLand.tone: '#…'` | [jebeljais treatment, 26 Dec 2026] The phones' far land as bare rock of the scene's own colour, in beds (it was green, or red-gold with `desert`). |
| `effects/rope-hoist.js` | `hoists` | [meteora treatment, 25 Dec 2026] A net with sacks and a man in it, drawn up a cliff on a rope as the rider comes near: `[{ lat, lon, footM, topM, riseM: [from, to], sizeK }]`. Two draws each |
| `effects/lava-fire.js` | `lavaFire` | [timanfaya treatment, 25 Dec 2026] A volcano that burns: fountains that grow as the ride comes nearer, smoke lit from below, rivers of lava, sparks and ash, and their light on road, rocks and riders. Any volcano (Hawaiʻi, Iceland, Etna) |
| `effects/lava-river.js` | (code) | [timanfaya] One river of lava as a ribbon; `LAVA_GLSL` for glowing cracks elsewhere |
| `landscape/lava-tube.js` | `lavaTube` | [timanfaya] The road through a lava tube with lamps, glowing cracks and a lake that mirrors the roof. Cut the land open along it beforehand (`tools/timanfaya/land.py`); in the engine add `bore: { …, halfM: .04, lit: true }` |
| `landscape/lava-sea.js` | `lavaSea` | [timanfaya] Frozen lava by the slab beside a road, its torn edge as high as wanted; a zone's `stout: 1` lays thick blocks without thin plates, its `tint` gives an old flow a colour of its own (brown, rust) [teide]. Skin: `js/engine/lava-skin.js` |
| `landscape/wine-pits.js` | `winePits` | [timanfaya] La Geria's vines, each in a pit of ash behind a half-moon of stones, by the thousand |
| `landscape/shore-rock.js` | `shoreRock` | [timanfaya] A wall of coloured tuff beds beside a coast road; lava stacks and arches in the surf |
| `landscape/salt-pans.js` | `saltPans` | [timanfaya] Sea-salt pans on a level terrace, seen from a road above: each basin at its own stage, rows of salt cones (Salinas, Guérande, Maras) |
| `landscape/hornitos.js` | `hornitos` | [timanfaya] Chimneys of spattered lava beside a road, cold or burning; small `lavaFire.fountains` with `seenM` play on them (Etna, Hawaiʻi, Iceland) |
| `life/camel-train.js` | `camelTrain` | [timanfaya; merzouga] Camels in single file with people in their side seats (Merzouga, Dadès); `line` with heights instead of `path`: over open country, down the crest of a dune; `kind`, `farM` |
| `life/procession.js` | `procession` | [Guanajuato, 28 Dec 2026] People walking along both halves of the road with candles and paper lanterns on poles, who draw apart to the pavements before the rider is there and close again behind him. `costumes`: rows of people dressed for the Day of the Dead, a brass band, giants, an altar on shoulders, all turning to the rider as he passes; `stand`: they line the pavements instead of walking (`life/figures/feast.js`, built in the browser, no download) |
| `landscape/dune-field.js` | `duneField` | [merzouga treatment, 26 Dec 2026] A whole erg as one field, up to 260 m high with sharp crests, from a file of height tiles (`tools/merzouga/dunes.py`): `{ file, nearM, farM, color, phone }`. One draw, three levels of detail; its skin with ripples and slid faces is `js/engine/dune-sand.js` |
| `effects/sand-wall.js` | `sandWall` | [merzouga treatment, 26 Dec 2026] A wall of blown sand across the plain that grows, swallows the rider and lets him out: `{ fromM, toM, highM, wideM, seenM, color, dark, thick, windDeg, bright }`. One draw outside, one inside, silent |
| `js/engine/dune-sand.js` (option) | `landPaint: { sand: true }` | [merzouga treatment, 26 Dec 2026] The paint picture's blue lays rippled dune sand over the ground and blows it over the road's edge in tongues |
| `effects/ground-steam.js` | `groundSteam` | [hellsgate treatment, 25 Dec 2026] Hot ground that steams beside a road: `vents` that breathe all day and `bursts` that blow while the rider is on their stretch. One draw for the vents, one a burst |
| `effects/soft-puffs.js` | (code) | [hellsgate treatment] Soft lit puffs in one draw, for steam, dust or smoke: `set(i, x, y, z, birth, high, wide, thick)` |
| `core/mirror-view.js` | (code) | [uyuni treatment, 24 Dec 2026] A still sheet of water that mirrors whatever stands on it: the scene drawn once more from under the surface. Used by `js/engine/salt-pan.js` |
| `city/old-town.js` `kerb`, `city/homes.js` `yardWalls` | `oldTown`, `homes` | [flanders treatment, 24 Dec 2026] A stretch with `kerb: false` keeps earth beside its road where there is no pavement; `yardWalls` is the share of front yards with a wall (.2 without it) |
| `life/race-day.js` `bankM` | `raceDay` | [flanders treatment, 24 Dec 2026] How high above the road spectators may stand on a bank (without it 1.6 m); with it they also stand on the ground and pavement as drawn |
| `life/roadside-people.js` | `roadsidePeople` | [pico de águila treatment, 23 Dec 2026] People at one place beside any road, without a city's pavements or a race's crowd: at a stall's tables (`sit`), talking, cheering, bathing in a river (`swim`). One pool, lit like the crowd |
| `js/engine/fans.js` | `raceDay` | [fans and animation, 30 Dec 2026] The fans beside the road in the engine: they hear the rider coming, turn, cheer and calm down behind him (all in the shader); 20 things to do (`DO`), hands that open and close, open mouths, friends arm in arm, children on shoulders, fan clubs, capes, flags, signs, bells, a dinosaur, a cow and a banana, and runners beside him on climbs of 3.5 % and more (or the scene's own `fanRun`). `raceDay.costumes: false`: nobody in costume; `runners: false`: nobody runs. On their own: `tools/people/fans.html`, `fans.mjs` |
| `js/engine/fan-spots.js` | `raceDay.groups` | [fans and animation, 30 Dec 2026] Fans between the crowds on every engine route with a crowd: a few at a bend every 200–450 m, at some lay-bys with their camper (`js/engine/camps.js`), and a wild corner every five kilometres where the road is full until the rider comes and some run with him. `groups: false` none, a number for more or fewer (.5: half). They stand on what is laid there (avenue, old town), never in a `noCrowd` stretch, a tunnel or on a bridge. |
| `js/engine/fan-dress.js` | `raceDay.localDress` | [fans and animation, 30 Dec 2026] What the fans wear: by the warmth at their own height; one in five in one of the country's two or three outfits (`LOCAL`: a hat, and a skirt, robe, poncho, braces, dirndl, tunic or wrapped cloth); two costumes a country. A new country: one line. `localDress: false` off. |
| `js/world/toolbox/life/rider-manners.js` | — | [fans and animation, 30 Dec 2026] How the riders round you behave, arithmetic only: `glide` (a change of line: eased across, turned and leaning), `habitFor` (small habits, others on a hill), `passing` / `toward` (a look as one goes by), `finishAct` (what each does over the line). Played by `life/race-riders.js`; the movements: `js/world/rider-emotes.js` HABITS. |
| `core/pedal.js`, `core/win-swing.js`, `js/world/rider-emotes.js`, `rider-hands.js` | (every world) | [fans and animation] The legs' cadence, eased and by the hill; the camera round the rider on a win; the emotes and habits as numbers; the hands off the bars and what they hold |
| `life/pursuer.js` | `pursuer` | [sleepyhollow, 28 Dec 2026] A companion on a horse who reacts to the rider's effort: seen still on a hill, keeping pace behind trees, on the road level with a rider who eases off and behind one who works, along a bank, ahead over the road, and waiting at a bridge, where he rears and throws his lantern. Tied to metres, never nearer than 3 m, changes nothing about speed or results; waits with a rider who stops, keeps to the verge in a race. Keys and rules in the file's head and `tools/sleepyhollow/chase.py` |
| `life/roadside-people.js` `knots`, `follow`, `up`, pose `stroll` | `roadsidePeople` | [sleepyhollow, third round] They stand in twos to fours, turn after the rider as he passes, or walk up and down a pavement in ones and twos |
| `life/roadside-people.js` `greet`, `dance`, `lamps` | `roadsidePeople` | [sleepyhollow] People who wave a rider in, a ring of dancers, lit lanterns in their hands. Period clothes: region `gaslight` |
| `life/lineside-train.js` | `linesideTrain` | [silverton treatment, 23 Dec 2026] A railway beside a country road and a steam train that waits at its halt, keeps the rider's pace (`leadM` ahead of him) and turns away at `leaveM`; smoke, sleepers near by, turning rods. Needs no `street` or `avenue`. Models from the scene's `kits` (`sv_loco`, `sv_tender`, `sv_coach`, `sv_orewagon`: `tools/silverton/kit.py`) |
| `life/lineside-train.js` | `linesideTrain.slope` | [machupicchu treatment, 25 Dec 2026] The colour of the bank under the rails where it is grown over |
| `life/lineside-train.js` | `linesideTrain.path`, `keep`, `bridge` | [nuwaraeliya treatment, 26 Dec 2026] The same train on a line of its own: `path` [[lat, lon, height], …] every few metres, off across a valley where the road goes round; `keep` [[metre ridden, metre of the line], …]: where the train is when the rider is there; `bridge` [from, to]: no bank or gravel there (the arches are a placed model) |
| `life/tea-pickers.js` | `teaPickers` | [nuwaraeliya treatment, 26 Dec 2026] Small groups at work among waist-high bushes, each plucking, straightening and bending in her own rhythm; one draw a model while a group is in reach |
| `life/lineside-train.js` | `linesideTrain.line` | [buttevalley treatment, 26 Dec 2026] A line of its own over open land, cut across a corner of the road: `[[metre of the ride, the road's metre it is measured from, m right of it], …]` |
| `life/lineside-train.js` | `linesideTrain.smoke` | [snaefell treatment, 27 Dec 2026] `false`: an electric tram, no smoke |
| `life/small-birds.js` | `life.smallBirds` | [13 Dec] Little flocks (`tangara`) hopping across the road between the treetops and hummingbirds (`colibri`) hovering at the verge, kept around the rider from `fromM` to `toM`; `scale` draws 10–15 cm birds a little larger. Not on Light. |
| `life/wildlife.js` `birds` | `life` | [ascenso polish] `{ low, high }`: the kinds circling low and soaring high (`gallinazo`: the black vulture). |
| `life/scene-people.js` | (a placed model's `people`) | The people at stalls, picnics, carriages: never model them into a kit. `tools/people/lift_people.py` takes a builder's `person()` pegs out and writes their places into the model; the game's own figures stand there. |
| `life/visitors.js` | `visitors` | People at overlooks and sites: looking, taking photos, on the phone or strolling, some with a dog or a stroller (`kids`, `dogs`, `strollers` shares). |
| `life/race-day.js` | `raceDay` | Race day: crowds by stretch (cheering people near, crowd cards far, an orange corner), fan flags, camper vans, tents and cars, crowd barriers, painted words on the road, polka-dot summit banners, km-to-go banners, the red flame, the finish gantry and a TV helicopter. Generic colours and words, no brands. |
| `life/event-day.js` | `eventDay` | [osnabrück, 2 Dec 2026] Event day in a city: barriers across every side street the route meets, closed signs and marshals at the big junctions, crowds, banners, flags and km boards. |
| `life/marching-column.js` | `marchingColumn` | [hardknott, second round, 28 Dec 2026] A Roman cohort on the march beside the road, ranks in step, with shields, javelins, a standard bearer and a centurion at its head. It sets off as the rider comes near (`path`, `count`, `files`, `fromM`). |

### city (`authored-city`)

| Module | What it does |
| --- | --- |
| `city/city.js` | The city scene (`brickStreets`: brick and sett streets from OSM, and steep residential streets, in brick) |
| `city/materials.js` | Its materials (27 Nov, out of city.js): buildings with windows and the kit's facades (`cityBuildingMaterial`, `CITY_FACADE_GLSL`), streets and brick streets with the height-slot depth rule (`cityStreetMaterials`, `SLOT_BIAS_VERTEX`), night glows, rivers (`cityRiverMaterial`), lamps |
| `city/landscape.js` `pondAt`, `city.js` `_pondsJob` | Hill water at its own level (PLAN 6.5): the city data's `ponds` (`tools/build_city.py`: flat water polygons more than `inlandWaterAboveM` over the rivers; land code 9) drawn as still lake water at each one's level, in a basin with a bank — a stone wall and coping for reservoirs, fountain basins and pools, a sloping earth bank for ponds; streets along one are kept 35 cm over its water. Streams that fall along a hollow stay park |
| `city/street-kit.js` | Facades and furniture (`streetKit.zones`; a zone with `"sidewalks": false` is a park drive: no sidewalks or sidewalk grading along the route) |
| `city/junctions.js`, `junction-mesh.js`, `road-meets.js` | Junctions and where roads meet |
| `city/street-grade.js` | Curbs and sidewalks |
| `city/kit-loader.js` | `kits`: loads a city scene's Blender kits (`models/<id>/*.json`, up to three levels of detail) before its landmarks are built. |
| `city/festive.js` | `festive`: [pittsburgh, 21 Dec 2026] where a town's strings of lights hang: eaves, gables, trees, lamps, stalls, over the streets and along bridge rails, by how each stretch is dressed (`zones`). The bulbs themselves: `atmosphere/festive-lights.js`. |
| `city/live-light.js` | `cityBlocks.live`: [paris treatment, 23 Dec 2026] a city whose lamps come on during the ride. One value from 0 to 1 that windows, signs, lanterns and the lamps' light on the street all follow. |
| `landmarks/osnabrueck/extras-station.js` | `extrasFile`: Osnabrück's station front from the map: the parking garage, canopies, bus stops, taxi rank and bikes. The file also serves the Schlossgarten and Schoeller-east landmarks (`tools/osnabrueck/extras_osm.py`). |
| `landmarks/osnabrueck/relief.js` | `heroReliefs`: baked masonry relief on the west front and south-west tower of Osnabrück's Dom and on the Rathaus front (`tools/blender/osnabrueck/relief_bake.py`). None on Light. |
| `city/riverfront.js` | Walls, steps and trails along the rivers |
| `city/bridges.js` | Bridges, stadiums and landmarks |
| `city/drawbridge.js` | `drawbridge`: two leaves of a bridge lift while the rider is between `fromM` and `toM`; a `ship` waits, goes through, and only then they come down. Models from any street kit (London, 23 Dec) |
| `city/kinds-britain.js` | British styles for `cityBlocks.zones`: `gb-ministry`, `gb-portland`, `gb-stucco`, `gb-mansion`, `gb-city`, `gb-street`, `gb-wharf`, `gb-bankside`. Sash windows and stone courses; no iron balconies, no shutters (London, 23 Dec) |
| `city/kinds-leman.js` | [lavaux] For `cityBlocks.zones`: `ch-villa`, `ch-quay`, `ch-old`, `ch-wine`: cream, straw, rose and pearl plaster with shutters under brown tiles. Any mild lake or valley town of Switzerland, Savoy or northern Italy |
| `js/engine/vine-terraces.js` | [lavaux] `vineTerraces: { spots: [[lat, lon, radius]], topM, stepM, leaf, leaf2, wall, soil }`: vineyard terraces painted on a slope at any distance, walls along the contour that never shimmer. Any wine slope (Douro, Cinque Terre, Moselle) |
| `materials/vine-slopes.js` | `vineTerraces` | [lavaux treatment, 24 Dec 2026] The same terraces in the version phones draw, and the map of where they lie |
| `tools/blender/town/town_leman.py` | [lavaux] `oldTown` kit `lm`: Belle Époque hotels, a café, old-town houses, winegrowers' houses and four-sided villas, in clean plaster |
| `city/kinds-cape.js` | [chapmans] Cape Town's seaboard for `cityBlocks.zones`: `cpt-villa`, `cpt-cottage-home`, `cpt-cafe`, `cpt-beachflats`, `cpt-back`. For a route that is country first and town later: `cityBlocks.fromM` (the houses before it stay `homes` and the building kit) with `road.oneFromM` (a country road before it, one surface with its kerbs after) |
| `city/kinds-rio.js` | [rio] A Brazilian beach city for `cityBlocks.zones`: `rj-orla` (the front row on a beach), `rj-predio`, `rj-loja`, `rj-casa`, `rj-morro`; its boards in Portuguese with `cityBlocks.boards: "carioca"`. For a route that is town first and country later: `road.one` with `road.oneToM` (the metre up to which the road is one surface from kerb to kerb). Trees: `js/engine/rio-trees.js` (royal palm, sea almond, the Atlantic forest's) |
| `city/homes.js` `slate` | [hardknott] `homes.slate: true`: walls of big square stones are laid in thin courses of slate instead, each stone a grey of its own. |
| `city/kinds-rwanda.js` | [kigali] A city of many hills for `cityBlocks.zones`: `kg-office`, `kg-shop`, `kg-villa`, `kg-house`, `kg-hill` (tiled hipped roofs without a parapet: `noParapet`); its boards in Kinyarwanda, French and English with `cityBlocks.boards: "kgl"`. |
| `effects/hill-homes.js` | [kigali] `hillHomes`: thousands of small far houses on hillsides from one file (tools/kigali/hills.py finds the places that can be seen), tiled by day, their windows lit slope by slope along the ride (`keys`). One draw a slope; far hills only. |
| `effects/ring-lights.js` | [kigali] `ringLights`: rings of light round a dome or a tower from its `profile`, colours that run through them (`colors`, `show` by metre of the ride); drawn at any distance. |
| `city/street-movers.js` kind `escort` | [kigali] A company that rides beside the rider between two metres of the route (moto-taxis), each with its own place (`off`: m ahead, asset, m aside), sideways by `lats`; gathers and leaves softly. |
| `life/relay.js` | `relay` | [philadelphia] A company that grows round the rider by the ride's own metre (`count`): people wait at the kerb, run or cycle along at the rider's pace, tire and drop back into the crowd while others take over. `lat`, `mid` keep the rider's lane free; `raceLat` moves them to the kerb in a race; `bikes`, `kids` shares; `first` one named child on stretches of his own; `steps` lets them run up a stair. Capped at 200 / 100 (Light) / 46 (phones). |
| `life/moto-crew.js` | `motoCrew` | [philadelphia] A crew on dirt bikes and quads: falls in round the rider between two metres, weaves close past him, pulls wheelies, rides off ahead (`near`, `out`: m right of the road's middle). Two draws. |
| `effects/water-glints.js` | `glints` | [philadelphia] Lamps on dark water: under each light a broken streak that runs towards whoever looks (`points` [[lat, lon, colour, length, width]], `waterM`, `k`). One draw. |
| `js/race/lanes.js` | `narrows` | [philadelphia] Where a street is too narrow for a bunch: in a race the riders file in before it and keep between `leftM` and `rightM` of the road's middle. |
| `effects/catch.js` | `catches` | [philadelphia] Something small thrown to the rider from the roadside, timed to his speed and caught in his left hand (`atM`, `lat`, `leadM`, `upM`, `seconds`). In a race too, and if he stops while it is in the air. |
| `roadside/avenue.js` | `avenue.snowTo` | [philadelphia] With `snow`: the snow on the pavements thins between two metres of the ride and is gone after. In `routes.js` `ground.snowy.bare` (0–1) lets winter grass show through old snow in patches. |
| `city/street-movers.js` kinds `leaf`, `ridden`, and `ys` | [chicago] `leaf`: a drawbridge's leaf that turns up about its hinge by the ride's own metre (`keys: [[metre, degrees], …]`); `ridden`: a boat whose place on its path is told by the ride's metre (`path: [[metre, lat, lon], …]`); `ys`: a height for each point of a `line`'s path, for a railway over a street. Off unless asked. |
| `road.settRough` | [kigali] Setts of uneven height and tone, some sunk, for a rough cobbled climb (js/engine/one-road.js). Off unless asked. |
| `js/engine/kigali-trees.js` | [kigali] Trees `jakaranda`, `umuvumu`, `gereveriya`, `umwembe` for `treeRows`. |
| `js/engine/canary-trees.js` | [timanfaya] `palmacanaria`, `palmajoven`: the stout date palm of the Canaries, for `trees` in routes.js (Teide, Masca, any warm town) |
| `js/engine/canary-pines.js` | (tree names) | [teide treatment, 26 Dec 2026] The Canary pine in its ages: `pinoviejo` (old, ragged, 32 m), `pinoalto`, `pinoquemado` and `pinotizon` (after a fire: charcoal bark, new green out of it), `pinojoven`, `pinocumbre` (wind-worn, wide); for `trees` in routes.js |
| `js/engine/tea-hedge.js` | `under.more: ['cliptea']` in `routes.js` | [nuwaraeliya treatment, 26 Dec 2026] Clipped tea, solid right up to the road: every bush closed all round, its foot well down in a slope. With `ground.kind: { tea: 1 }` in place of `under.more: ['tea']` |
| `js/engine/ceylon-trees.js` | (tree name) | [nuwaraeliya treatment, 26 Dec 2026] `kudaella`: a tulip tree in soft orange-red flower, for `trees` in `routes.js` |
| `js/engine/iceland-trees.js` | [dynjandi] Iceland's birch by name for `trees` in routes.js: `dalbirki` (the low tree of a sheltered valley), `kjarrbirki` (its thicket). |
| `js/engine/british-trees.js` | [hardknott] Trees of northern Britain by name for `trees` in routes.js or `treeRows`: `felloak`, `mossoak`, `parkoak`, `fellash`, `fellsycamore`, `silverbirch`, `beckalder`, `maythorn` (white with may), `greenthorn`, `windthorn`, `intakelarch`. |
| `tools/build_park_routes.py` `ele_lap`, `seamBend` | [kigali] For a lap: heights given over a stretch, and one even bend where its line lies in a sharp corner (the rider no longer turns on the spot there). Mind `cityBlocks.lightHighM` on high ground: [lowest ground, height held], in metres above the sea; wrong, the lamps light only the road. |
| `city/kinds-australia.js` | [sydney] Australian styles for `cityBlocks.zones`: `au-sandstone`, `au-civic`, `au-city`, `au-terrace`, `au-rocks`, `au-wharf`, `au-flats` |
| `roadside/avenue.js` `apartM`, `openEnd` | [sydney] For `avenue` with `one`: a road that passes `apartM` m higher or lower cuts nothing out of this one (a lap under its own bridge); `openEnd: 1` keeps the last 10 m of a `smooth` street that ends where the ride ends |
| `city/old-town.js` `even`, kit `models/town/town-rk.json` | [sydney] A stretch with `"even": true`: all houses of one height (the lengths of one long building). The kit (`tools/blender/town/town_rocks.py`): terraces with iron lace, a cottage, bond stores, gabled wool stores, wharf sheds, a palace of offices, a market hall |
| `city/old-town.js` `dressed`, `tools/pack_town.py` | [sydney] `oldTown.dressed: true`: stone in clean dressed blocks with fine joints and plaster freshly painted, not the cloudy grain (with a low `wear`). `python3 tools/pack_town.py models/town/<kit>.json` stores a house kit without loss at about a third of its zipped size; `loadTown` reads both |
| `city/river-lights.js` `followEvening` | `cityBlocks.riverLights.day: [top, horizon]`: the river holds the day's sky first, and goes over to the lit evening with the lamps (London, 23 Dec) |
| `city/heroes.js` | Hero towers |
| `city/life.js` | People, cars, buses (from the figures kit), trains, inclines and boats. People and traffic keep off the route's road: walk and drive ways along it are cut out at load, crossings wait at the kerb or stop line while the rider is near, moves are eased (no snapping), and new agents appear out of sight. Checked by `test/city-life.test.mjs` |
| `city/tube-houses.js` | [hanoi] For `cityBlocks`: zone kinds `vn-row`, `vn-low-row`, `vn-mid-row`, `vn-villa-home`, `vn-office` (narrow painted Vietnamese fronts, villas, hotels) and `"boards": "vn"`, shop boards in Vietnamese. Any Vietnamese town: Hội An's or Đồng Văn's streets |
| `city/kinds-andes.js` | [patios] For `cityBlocks`: zone kinds `co-flats`, `co-avenue`, `co-offices`, `co-hill-home`, `co-barrio-row`, `co-back-row` (Bogotá's brick flats, tiled hill houses, a barrio's painted rows) and `"boards": "bog"`, Bogotá's shop boards in Spanish; `footM`: how far a kind's walls go on down a hillside; `far.tileM` (2400): a far city in fewer draws. `street.fences` with `tight: 1` touch on bends, stand nowhere alone and keep off shop doors (`clearM`). `avenue.lines` with `yellow: 1`: the Americas' middle line |
| `city/caribbean-blocks.js` | `cityBlocks.zones` kinds `ct-villa`, `ct-casa`, `ct-tienda`, `ct-hotel`, `ct-torre`; `boards: "co"` | [cartagena treatment, 23 Dec 2026] A Caribbean city's houses for the city blocks, with shop boards in Spanish. Also from this route: `cityBlocks.lightPaving` (a square's `paving` takes the lamps' light), `streetPeople.oldTown` (people stand on an `oldTown` street's raised pavement), and `tools/cartagena/ground.py` (a beach that falls from the promenade to the surf; bay walls with the water at their foot) |

Some Pittsburgh content is still in code: stadiums, the fountain, USS Requin and the hero models.

---

## The building kit (`"buildingKit"`)

Added 17 Nov 2026 (branch `buildings-test`), first on Alpe d'Huez. It sits on top of `structures/footprints.js`: the same footprint plan (what is kept off the road, the tree clearings), drawn by the kit when a scene has `buildingKit`. Without it, `footprints.js` draws the plain extrusions as before.

| Module | What it does |
| --- | --- |
| `buildings/presets.js` | Surface codes, window sets and the regional style presets: `provence`, `hautes-alpes`, `dauphine`, `oisans`, `ski-resort`. A style lists archetype weights, colour schemes (wall, shutters, frames, accent, roof together), wall, upper-storey, gable and barn materials, roof materials and shapes, pitch and eaves, and how often each extra and dressing item turns up. |
| `buildings/recipe.js` | Pure planning: drops duplicate map footprints, cuts L/T/U outlines into rectangles (cross gables), picks the archetype from size and density (cottage, village house, farmhouse with a barn end, chalet, mazot, block, shed, church…), floors, materials, roof, windows, the front (the wall facing the road) and the extras. Age, upkeep and wealth per building drive weathering and ornament together. Neighbours within 30 m never share a colour scheme; nothing that sticks out may reach the road or another building. |
| `buildings/assemble.js` | Geometry: walls in zones (stone plinth, body, timber upper storey, gable), thick roof slabs (gable, half-hip, hip, shed, flat with parapet, crow-stepped), wings, balconies and galleries, dormers, chimneys and stove pipes, lean-tos (open woodsheds), garages, outside stairs, génoise, bell towers, solar panels, painted sundials, a tent church. Near detail (door steps and canopies, gutters and downpipes, ridge caps, shop awnings) goes to a second mesh. |
| `buildings/facade-material.js` | One material for everything, so a stretch of village is one draw call. Walls: render, rough render with stone showing through, rubble, ashlar, brick, lap and vertical boards, logs, shingles, half-timber, metal, concrete, glass. Roofs: canal and flat tiles, fish-scale tiles, slate, lauze, standing-seam metal, corrugated, wood shingles, gravel. Windows by set (French casement, farm, chalet, resort, church, barn, sash) with frames, muntins, curtains, reflections, shutters open/closed/missing, sills, painted surrounds and flower boxes; doors, barn doors, shopfronts with sign bands, quoins, ivy, damp at the foot, drips, moss on shady roofs. Every detail fades to its average under ~2 px. |
| `buildings/dressing.js` | Ground dressing near the road, placed clear of the road and other buildings: pots and a bench by the door, bins, shrubs, a woodpile, hay bales by barns, a vegetable garden with a fence, a washing line, a satellite dish, a trough in village squares. |
| `buildings/kit.js` | `BuildingKit`: main meshes per 1 km stretch (in the bake), near detail per stretch built as the rider nears it (time-sliced, nearest first, not in the bake), culling. |

```json
"buildingKit": {
  "detailM": 120, "dressingM": 70,
  "styles": [
    { "fromM": 0, "toM": 4800, "preset": "provence", "stone": "#c9b89a" },
    { "fromM": 4800, "toM": 46000, "preset": "hautes-alpes", "stone": "#b9b2a3" },
    { "fromM": 125200, "preset": "ski-resort", "schemes": [ { "wall": "#ece6da", "trim": "#7a4f2e", "frame": "#6a4428", "accent": "#d8cdb8" } ] }
  ]
}
```

Any style key can be overridden per stretch (`schemes`, `walls`, `roofs`, `forms`, `pitch`, `balconies`, `dressing: { … }`…). A new region is a new preset in `presets.js` (data only).

**In a city** (`authored-city`, Pittsburgh first): with `buildingKit` in the scene, `city/city.js` hands its homes to `CityBuildingKit` (`buildings/kit.js`). Row houses (city kind 0) and houses (kind 1) that the street kit doesn't dress are drawn by the kit, and their main meshes fold into the city's 960 m sectors. Fronts face the nearest street (`makeStreetIndex`: every street plus the route, with clearances measured from the street's edge and sidewalk). Full shapes and dressing are tiered by distance to the route, and lamps and street trees keep clear of the kit's eaves, porches and dressing (`occupied()`). Every other city building keeps its own geometry and street-kit trim, but its facade gets the kit's surfaces through `FACADE_GLSL`: brick, stone, painted brick, concrete or metal by kind, weathering, and windows on the same grid as before with frames, sashes, blinds, curtains, lintels and sills (`cityFacades: false` turns that off).

```json
"buildingKit": { "detailM": 150, "dressingM": 80,
  "styles": [ { "preset": "pittsburgh-rowhouse", "kinds": ["rowhouse"] }, { "preset": "pittsburgh-frame", "kinds": ["house"] } ] }
```

Styles can be picked by map kind (`kinds`) instead of by stretch. **Added for cities:**
- **Presets:** `pittsburgh-rowhouse` (brick rows, stone lintels, stoops, side-gabled or flat with a bracketed cornice, front dormers) and `pittsburgh-frame` (painted siding, steep front gables, deep front porches).
- **Rows:** `attached` styles find party walls (blank, no eaves past them) and turn the ridge to run along the street.
- **Front porches** on posts with a railing and a shed roof.
- **Asphalt-shingle roofs.**
- **The `lintels` window flag.**

**Look at it:** renders a street of every preset (`street`, `aerial`, `close`, `roofs` views) to `tools/snapshots/buildings-<style>-<view>.jpg`; live at `localhost:8000/tools/buildings-gallery.html`. **Checks:** `test/building-kit.test.mjs` (determinism, regional mix, neighbour variety, dressing and annexes off the road and out of buildings, L/T cutting, presets, finite geometry).

**Cost on the Alpe (Balanced):** +1 to +13 draw calls and +0.02 to +0.15 M triangles at the fixed spots; about 1 s more at load (headless) for 7,000 buildings.

**Cost on Pittsburgh:**
- **High, busiest spots:** 8.8 km 307 calls / 2.24 M triangles (was 284 / 1.98 M); 17.3 km 343 / 2.16 M (was 322 / 1.95 M). The allowance is 2.5 M.
- **Load:** planning 8,200 homes adds about 1 s (headless).
- **Clipping QC:** the same findings as before.

---

## Routes built from the map (the route compiler, 2 Jan 2027; test branch, not accepted)

A rider's own GPX becomes a full route in the browser: `js/compiler/` reads OpenStreetMap and the height tiles, picks a row of the region table (`tools/compiler/regions.json`: the place's own house set → its family → the biome's plain set) and writes a scene from toolbox parts only. Plan and results: Project doc `claude/gpx-upload-plan-2027-01-01.md`. Regression run: `node tools/compiler/build_line.mjs` (24 benchmark lines), coverage: `node tools/compiler/benchmark.mjs`, pictures: `node tools/compiler/shoot.mjs <line> out.jpg:s=3000`, the app itself: `node tools/compiler/app_check.mjs`.

What it added to the toolbox, for everyday country that the famous climbs never needed. Each is off unless the scene has its field; no built-in route has one.

| Scene field | Module | What it draws | Chosen from the map's |
|---|---|---|---|
| `median` | `roadside/median.js` | a kerbed strip (grass, paved, or with a steel barrier) and the other carriageway beyond it; the engine keeps its land under both | main roads held as two one-way carriageways, or with four lanes |
| `bikePath` | `roadside/bike-path.js` | bollards where a road crosses the path, its round sign at both ends, kilometre stones, benches. With `road.narrow` and a road zone without lines it makes a bike path or rail trail a road type | `highway=cycleway`, `path` |
| `underpasses` | `structures/underpass.js` | a road or railway over the ridden road: deck, parapets, abutments, embankments that ease to the ground | ways with `bridge` that cross ours |
| `levelCrossings` | `structures/level-crossing.js` | rails and sleepers across the road, planks flush with it, a cross on a post at each approach, raised gates | railways that cross ours on the level |
| `sideRoads` | `roadside/side-road.js` | the first 26–40 m of a road that joins ours: a strip of its own surface (asphalt, gravel, earth) at its true angle, flared at the mouth, a give-way line | junctions of the map on our road (`js/compiler/osm.js` `mouths`), at most 40 a route |
| `wetland` | `landscape/wetland.js` | still pools among reed beds, by stretch and side | `natural=wetland` |
| `homes.halls` | `city/homes.js` | works, depots, shops and offices of the map take a hall of the everyday kit (`models/homes/homes-ev.json`: workshop, hall, depot, supermarket, filling station, offices), stretched to their plan; the kit is loaded only then | `building=industrial`, `commercial`, `retail`, `warehouse` |
| `road.country` | `region.js` | the road lines and tint of a named country, whatever the scene's region is called | the country the line lies in |
| `engine` | `js/engine/defaults.js` (`ownOf`) | the new engine's settings for a route with no `ENGINE_ROUTES` entry; a table entry always wins | the region row's donor route |
| `farLand.data` | `landscape/far-terrain.js` | the far land handed over in memory | the height tiles |

**The floor** (`tools/blender/homes/homes_plain.py`): seven plain house sets, one for each kind of country, so no route is without houses: `plain` (temperate), `plain-south`, `plain-mountain`, `plain-north`, `plain-dry`, `plain-tropic`, `plain-prairie`. Each has three houses, a house that also stands wall to wall, a shop, a garage, a barn and a church or hall; yards and fields come from the shared kits as for every set. Gravel and dirt roads (`road.zones[].surface: "tierra"`), plain bridges (`bridges`) and tunnels (`mountainRoad.tunnels`) were in the toolbox already: the compiler chooses them from the map's `surface`, `bridge` and `tunnel` tags.

**Old streets, farms, the sea (second round).** A compiled scene now also asks for `oldTown` where the map's houses stand thick at the road (four and more within 25 m in each 50 m, for 150 m and more): the region row's own street kit (`base.street`, taken from its donor by `make_regions.mjs`; not for family or floor rows), at most three streets and 1.2 km a route. Where the map is blank for 3 km of open land, a house and a barn of the set stand back from the road every 4 km (`homes.villages` with `sheds: 1`). A coast road gets `sea: true`.

**Family sets** (`tools/blender/homes/homes_family.py`, stage 5): houses for whole families of country that had no set, reached by country through the region table's family rows, never by a built-in route: `central-europe` (Germany, Poland, Czechia: rendered walls, steep red roofs clipped at the gable), `us-interior` (lapped-board and brick ranch houses, a porch farmhouse, a gambrel barn, a boarded church), `anatolia` (pale stone, low hipped tile roofs, a domed mosque with its minaret), `east-asia` (Korea and China: grey tiled roofs with wide eaves on a dark frame, a hall without a tower), `southeast-asia` (orange tiled hips, verandas, a house on posts, shophouses), `mexico` (flat roofs in strong colours, grilles, a white church with a bell gable), `india` (flat-roofed houses of two floors, roof stairs, a temple tower). Eight buildings a set, 1.0–2.7 MB. A family row may name `biomes` (the US inland has a prairie and a desert row on the same houses; Mexico a tropical one; India and Anatolia a dry one).

**A check that sees them:** `js/compiler/checks.js` (run on every build: a median on the ridden road, an underpass lower than 4.2 m or narrower than the road, a crossing, path or marsh off the route all stop the build) and `test/gpx-compiler.test.mjs`.

## Rules for a new kit

1. **Opt-in by a scene field.** Add the field to `SCENE_FIELDS` in `scene-schema.js`, with its module, the keys inside it and a doc line. The linter and the gallery's field table pick it up from there.
2. **Data in the scene, not the code.** Names, distances, coordinates and species weights all belong in the scene JSON. Defaults should be generic.
3. **Build with `core/`.** Use `Builder` or `MeshBuilder` for geometry, `randomSequence(seed)` for anything random, and `roadFrame()` to place things by distance and side. Import only from the toolbox and `vendor/` (the import rule above): take the road frame from `core/road-frame.js`, not `js/world/pose.js`; a world hook (the rider model, physics) comes in through the host object.
4. **Cheap by construction.**
   - Use instanced or merged draws, grouped by stretch of road and hidden past a reach.
   - Fade fine shader detail to its average under about 2 px.
   - Static meshes cast into the bake; moving ones set `userData.dynamic`.
5. **Every new kind of object gets a QC check:** course QC and clipping QC (see `ROUTES.md`, "Course QC" and "Clipping & overlap QC").
6. **Models show in the gallery.** Put them in a pack, or list them in `meta.js`.
7. **Old names keep working.** If you rename a field, add it to `FIELD_ALIASES` and `normalizeScene`.

---

## Tools

| Command | What it does |
| --- | --- |
| `npm run new-route -- <id> --preset <biome>` | Starts a route (see above) |
| `npm run scenes:check` | Runs every country row's scene script offline in a copy and compares what it writes with the game's scenes: a scene changed by hand shows up here before its script is run again and the change is lost. Put the change into the script; the map features and heights that the scripts read are kept in `tools/sources`. 6 s |
| `python3 tools/city_lap.py <id>` | The streets that leave a city's lap, for `avenue.streets`; and, imported (`city('<id>').Lap()`), the lap in metres for placing things: `at`, `right`, `off`, `find`, `ll`, with the engine's earth radius (London, 23 Dec) |
| `python3 tools/polish/lane_check.py <id>` | Does anything of a street kit stand in the ridden lane, on any pass? Reads every model's own triangles; `place_check.py` cannot see `street.items` (London, 23 Dec) |
| `python3 tools/pack_kit.py <kit.json> …` | Makes a street kit a third to a fifth of its download (London, 23 Dec) |
| `npm run lint:scenes` | Checks every scene against the schema: unknown or misspelled fields (with "did you mean"), wrong types, unknown packs, fields on the wrong terrain, old names, and routes missing the standard look. Errors fail `npm test` |
| `npm run lint:engine` | Checks every route's entry in `js/engine/routes.js` against `tools/engine-fields.mjs`: unknown switches (with "did you mean"), wrong types, a route listed twice |
| `python3 tools/new_region.py check <ids>` or `--all` | What is still missing anywhere in the app for these routes, one line each: flag, country, globe, tour, pictures, segments, kit. `--all`: every route that is out |
| `python3 tools/route_line.py <id> [step]`; in a script `from route_line import Line` | The road of any route as the app draws it, in metres as ridden, for scripts that stand things beside it: `Line('<id>').right(1200, -6)` is a place 6 m left of the road at metre 1200. The command takes the line again after the road has changed. Hand places on as `ll()`, not as x and z |
| `npm run qc:route -- <id>` | One route, every check, in one command: scene fields, course, placement, sights, houses, roofs and a photo strip. Writes `out/qc/<id>/summary.md` (`tools/qc/README.md`) |
| `npm run gallery` | Renders `tools/toolbox-gallery.html` to `tools/snapshots/toolbox-gallery.png`. The page shows every model with triangles, size and a 1.8 m person for scale, plus surfaces, every palette and every scene field with the routes that use it. Open it live at `localhost:8000/tools/toolbox-gallery.html` after `npm start` |
| `npm run presets` | Rebuilds `routes/presets/` from the source routes |
| `npm run figures` | Bakes the figures' motion clips (`life/figures/rig.js`) into `life/figures/clips.js`. `npm test` fails if they're stale |
| `npm run snap:figures` | Renders the figures gallery (every clip, outfits, dogs, strollers, cyclists, every vehicle) to `tools/snapshots/figures-<view>.png` |
| `npm run guard -- record <dir>` then `npm run guard -- compare <a> <b>` | The refactor guard: renders fixed shots on every route with a frozen clock and seeded random, then compares PNGs pixel for pixel and every object's geometry, transforms and material. Run it before and after moving shared code |
| `python3 tools/fetch_osm_corridor.py <id>` then `python3 tools/build_places.py <id>` and `python3 tools/place_boards.py <id>` | Real places: fetches the map in a corridor along the route (OSM API tiles, cached), bakes land cover, buildings, lifts, power lines and dams into `routes/scenes/<id>-places.bin.gz`, and places town and col boards |
| `npm run snap`, `npm run qc`, `npm run qc:clipping` | As before (see `ROUTES.md`, "Scene snapshots" and "Course QC") |

`npm run snap` also takes:
- `--png` and `--fingerprint`
- the shot tag `:standard`, which renders any route with the toolbox standard look (gentle look and baked light). The preview's `?standard=1` does the same.

`docs/toolbox/standard-look-check.jpg` shows four routes as they are now beside the standard.

---

**For any city route** [hanoi, 23 Dec 2026]:
- `terrainBuild.lakeClearM` with `mapLakes` (`tools/build_terrain_grid.py`): keeps a lake that many metres off a shore road, with a clean bank between; off unless asked

## What each route uses

| Toolbox part | Route 28 | Big Sur | Going-to-the-Sun | Pittsburgh | Zion | Alpe d'Huez |
| --- | --- | --- | --- | --- | --- | --- |
| Terrain | authored-region (USGS bake) | real-coast | real-mountain | authored-city | authored-region | real-mountain + map land cover |
| Packs | northeast | Blender coastal | northern-rockies + Blender | Blender | Blender regional | alps |
| Forest-edge planting | ✓ | – | ✓ (rich) | – | – | ✓ (zones) |
| Settlement (towns, camps, poles) | ✓ | – | – | – | – | footprints, lifts, power lines, dam |
| Mountain-road structures | – | – | ✓ | – | – | ✓ + hairpin walls |
| Arch bridges | – | ✓ | ✓ (masonry) | city bridges | – | ✓ |
| Road surface / verge | – | – | ✓ / ✓ | ✓ (streets + trails) / – | – | ✓ / ✓ (French) |
| Guardrail (`roadside`) | – | ✓ | – | – | ✓ | – |
| Look | gentle | – | gentle | – | – | gentle |
| Baked light | – | – | – | golden | – | midday (windowed) |
| Vista kit | – | – | ✓ | – | – | ✓ |
| Weather (presets offered) | all four | all four | valley fog, peak clouds | river fog, clouds | all four | clear, clouds |
| Traffic / life / visitors | – | ✓ / coast / – | ✓ / wildlife / ✓ | city life | – | race day / wildlife / – |
| Post (bloom, grade) | – | ✓ | ✓ | ✓ | – | ✓ |

The full review, with duplicates and follow-ups, is in `docs/toolbox/INVENTORY.md`.

## Park maps (NYC)
- `tools/build_pgh.py` area `{"polygon": "<file>.json", "fetchM": m}`: a ring (lat, lon) instead of lines; the network stays inside it.
- Config keys (opt-in): `footwaysRideable`, `nameKinds` (a name part → way kind), `keepParallelKinds`, `protectKinds`, `groundBaseM`, `bothWays`, `treeRows`/`treeRowM`, `cityReachM`, `cityPadM`.
- Pools with a `ring` draw on their outline (`graph-world.js`); `tools/nyc_pools.py` makes them from OSM water.
- Profile keys: `season: "peak-fall"`, `cars: false`, `openLawns`, `parkTrees`, `life: "park"`, `treeMix`.
- Landmarks: `js/world/toolbox/landmarks/nyc-landmarks.js` (`nyc_*` models) and `nycPark` (the wall and gates from the heroes JSON's `park`, lamps, benches, boats, ducks, squirrels).

## Map QC (any graph map)
- `npm run qc:map -- <map> [site …] [--auto N] [--sites f] [--json f] [--baseline f] [--out dir]` (tools/qc_map.mjs): at each site the preview page builds the world with the landmarks' QC probes on (`?qc=1`), tools/qc-map.js counts the visual faults round the camera, and the shot is saved. `npm run qc:nyc` = NYC's twelve review sites.
- Sites: `tools/qc/sites/<map>.json` (`{ name: "lat,lon[,dir][@m][#eye lat,eye lon,up,look lat,look lon,up]" }`, snap_pgh's shot spec); without one (or with `--auto N`), N rider spots spread through the map's ways and a look at its first landmarks.
- Checks: strayWater, bankShard, bankCliff, dryBasin, bridgeDup, floating, waterOverWay, pathPaint, edgeLip, edgeDitch, joinGap, sharpCorner, alleeTrees, gritEdges, benchOnWay, viewBlocked (and trees counted). A check needing data a map doesn't have counts nothing there.
- `--baseline before.json` prints each count as before→after; keep a baseline before a visual pass.
- The probes: `js/world/toolbox/city/qc-probe.js` (builders' boxes, cylinders, pyramids, beams; hero-geom's prisms, turned pieces and gables through `QC_HOOK`) — off unless `globalThis.BF_QC`, so the game pays nothing. Landmark models may report `L.qc.basins`, `benches`, `bridges` (with `onWay`), and `views` are added per landmark.

## NYC visual pass (25 Nov) — profile and config keys
- Profile: `pathPaint: false`, `drivePaint: "park"` (edge lines and a bike lane), `modelBridges: [[lat, lon, r]]` (a landmark model draws the deck there: no slab, parapet, underside or piers of the world's own), `softCover` (no grain scatter at cover edges), `edgeFlush` (kerb 5 cm, a stone edging, lawns flush), `junctionCurbs` (curb radii by kind; smaller ones tried until the return fits; joins and junction surfaces in the widest way's colour and surface).
- Map JSON `pads`: `[{ ring, y, blendM }]` — level ground (after the roads' fill): Bethesda's lower terrace. tools/nyc_sync.py copies profile, pools, effects and pads into the built map.
- Pools with a `ring`: banks graded through the water's edge (`_ringBank`), never a drop under the water plane's rim; tools/nyc_pools.py sets a pool's level 0.9 m under the lowest way along its shore.
- City config: `landWater: "pools"` (cover water only under the pools, small waters paved), `landWaterInsetM`, `landWaterLines: false`, `allees: [{ way | name, offsetsM, everyM }]` (written to the city data as `allee`); `treeMix.osm` for mapped trees, which may stand 1.5 m off a way and in a landmark's margin. Landmarks' `views` (two way points each) keep trees `viewM` off the sight line.

## Zwift look (25 Nov 2026, branch `zwift-look-test`) — portable keys
Built on NYC first, every piece switched on by data so any graph map can take it:
- Profile: `trees: { nearM }` (the near band of grown trees), `avenue`, `understory` (park-planting.js), `sun: { elev, az }`
  (a map's own sun for its fixed time of day).
- Effects (`effects` block): `canopyShade`, `roadLook`, `grade`, `parkFence`, `leafLitter` — see
  `js/world/toolbox/effects/README.md`.
- Rolled out (26 Nov, branch `zwift-rollout-test`; user: "Bring these changes into all other maps. For pgh change the
  lighting style to match"):
  | Map | Near band | Canopy shade | Grade | Road look | Planting (avenue / understory) | Fence | Litter |
  |---|---|---|---|---|---|---|---|
  | NYC | 70 m | yes | yes | paint + park asphalt | drives, paths, bridle | drives | 1 |
  | CNY, SKAN | 55 m | yes | yes | asphalt tone + gutter leaves (worn geometric paint kept) | paths / paths, residential, tertiary (thin) | paths | 0.45 |
  | PGH | 55 m | yes (now baked light) | yes | paint + tone | paths / paths | paths | — (summer) |
  | Big Sur, Alpe d'Huez | 50 m (`trees.nearM` in the scene) | yes | mild | — (their own road) | — | — | — |
  | Going-to-the-Sun | 0 (its pack's near models are faceted low-poly; cards stay) | yes | mild | — | — | — | — |
  | Endless | 55 m | — (live day cycle, no bake) | mild | — | — | — | — |
- PGH's light: `profile.light: "golden-upstate"` with NYC's `sun` (27° from 228°) — baked shadows, one fixed time; on a
  phone the city's bake uses 3 m cells.
- The canopy shade reads any world's tree engine (`TreeEngine.crownsNear`): the graph city's, Endless's, every scenic
  area's terrain's.
