# bikefree
Indoor biking app for Mac. Enjoy $0 biking.

Runs in Chrome and connects directly to a Wahoo KICKR CORE 2 (Bluetooth FTMS) and Zwift Ride handlebars (Zwift controller protocol). See [PLAN.md](PLAN.md) for versions and goals.

## Run it

```sh
python3 -m http.server 8000
```

Open http://localhost:8000 in **Chrome** (Safari doesn't support Web Bluetooth). Quit Zwift, Zwift Companion and the Wahoo app first so they don't hold the Bluetooth connections.

## Riding

The app has two screens: a **menu** to set up, and a full-window **ride screen**.

1. **Devices** — tap Trainer, Handlebars and (optionally) Heart rate to pair.
2. **Ride type** — **Free ride** (you set the grade), **Route** (pick a card: ten scenic routes in 3D — four national-park loops plus six out-and-back classics — or your own GPX) or **Workout** (pick from the list; .zwo/.erg/.mrc). Free rides and workouts roll a park loop behind you — pick a *Scenery* card, or *None*.
3. The preview on the right shows the map, profile or workout chart. For routes, pick **Forward** or **Reverse** (start from the far end) and where to start: the beginning, **⅓ in** or **⅔ in**. Every route turns around at each end and rides back, as long as you keep going. **Start riding** opens the ride screen full screen; the ride records as soon as you pedal.
4. On the bike: hoods **left = easier, right = harder** · ▲▼ grade or workout intensity · ▶ skip workout step · **A** pause · **Y** lap.
5. Pause (A, Space or the pause button) for **Resume** or **Finish ride** and a list of the controls (lap: Y / L, skip a workout step: ▶ / N). **Finish ride** → summary → *Save & download .fit* → upload at strava.com/upload/select.

Ride screen: power (3-second, coloured by zone, with a Z1–Z6 badge, a zone bar and the workout target) plus cadence, heart rate and gear along the bottom; time, distance and speed top left; grade (coloured by steepness), the next ½ mile, lap and distance to go — or the workout step — top right; the route profile or workout chart along the bottom edge.

Keyboard: ← → shift · ↑ ↓ grade/intensity · Space pause · L lap · N skip step · F full screen · P pacer · W weather · I performance overlay (fps, frame time, draw calls; closing it writes a summary line to the log).

**Pacer**: pick 75–200 W under the ride preview and a rider in a yellow checkered jersey starts just ahead of you, holding that power on the same road (works on any map). The HUD shows how far ahead or behind it is.

**Demo** (top right of the menu): try everything without a bike. The rider holds a steady speed — 15 mph to start, adjustable from 5 to 100 mph with the slider (menu or ride screen) or the `,` / `.` keys; power, cadence and heart rate are simulated. Demo rides are saved as "Demo · …".

**Profile** (top right): your name, height, weight, gender and **FTP** (no idea? ride the *FTP Test · 20 minutes* workout — the summary offers to save the result), plus your totals — rides, distance, riding time, climbing. Weight sets how hard climbs feel. Add riders for others in the house; each ride is saved to whoever rode it. Everything stays in this browser.

**Settings**: appearance (System — follows macOS — Light or Dark; colours match Machine Manager), units, bike weight, time of day, scenery detail (Light / Balanced / High), handlebar buzz. *Advanced* holds the shifting method, difficulty, gear ratio, starting gear and the diagnostics log. A route's **⋯** menu has *Load GPX*, *Save for offline* and *Remove*. The ten scenic routes include their scenery in the app cache after the first successful online load; with internet, the real landscape (elevation and aerial photos) fills the distance beyond ~1.5 km. Custom GPX terrain uses separate downloads.

## Tests

```sh
npm install   # once, for the FIT decoder used in tests
npm test      # Node 18+
```

## Building the maps

The graph maps (Pittsburgh, CNY, Skaneateles, NYC, Out West) are generated offline from OpenStreetMap, AWS Terrain
Tiles and ESA WorldCover by the tools in `tools/`, and the results are committed under `routes/cities/`. You only
need this to change a map; riding never runs it.

Prerequisites: Node 18+ (`npm install`), Python 3.13 with the pinned packages, and internet for the first build:

```sh
pip install -r tools/requirements.txt
```

| Command | Builds |
| --- | --- |
| `npm run map:build -- <id> [--offline] [--no-qc]` | any map from its config `tools/city/<id>.json` (graph, city layer, the config's `buildSteps`, preset routes, its `afterRoutes` steps — those that read the rides —, QC) |
| `npm run cny:build` / `skan:build` / `nyc:build` | the same chain for CNY, Skaneateles, NYC (their older one-line scripts) |
| `npm run pgh:build -- [--offline] [--from <step>]` | Pittsburgh from scratch, every clean-up step in order (`tools/pgh_pipeline.mjs`) |

A full build takes many minutes per map. Downloads are cached in `tools/.cache/` (git-ignored, about 1 GB:
`osm-<id>/` OSM API tiles, `dem-*.png` terrain tiles, WorldCover rasters, photos); delete a folder there to refresh it.
Only the OSM tiles inside a map's current box are read, and the city step stops instead of writing an empty map when
they are missing.

**Offline:** `--offline` (or `BIKEFREE_OFFLINE=1` in the environment, e.g. `BIKEFREE_OFFLINE=1 npm run cny:build`)
uses the cache only: every step gets it, and any download stops the build naming the missing file.

**Reproducible builds:** every map file the tools write carries a `provenance` block (the tool and a hash of its
source, the data sources, the boxes fetched, and the count, size, dates and sha256 digest of the cache files it was
built from). A config may pin OpenStreetMap to a date, `"osmDate": "2026-11-01"` in `tools/city/<id>.json` (scenes:
`"osm": {"osmDate": …}`): that map's OSM fetches then go to the Overpass API with `[date:"…"]`, cached apart in
`osm-<id>@<date>/`, so a rebuild next year fetches the same data. Without it the OSM API is read live and the cache is
the only snapshot. To keep or move that snapshot:

```sh
python3 tools/cache_manifest.py write  <id>   # tools/.cache/manifest-<id>.json: every file, size, sha256
python3 tools/cache_manifest.py verify <id>   # the cache still matches (exit 1 if not)
python3 tools/cache_manifest.py pack   <id>   # one tarball in tools/.cache/packs/ (nothing is uploaded)
python3 tools/cache_manifest.py unpack <tarball>
```

The manifest's digest is the one in the map's `provenance.inputs.sha256` when the map was built from exactly those files.

After a rebuild, `npm run routes:build` regenerates the catalog and offline manifest (`sw-assets.js`), and
`npm run check` verifies that the generated files are current (the network graph, the routes, the stadiums).

## Checking changes

CI (`.github/workflows/test.yml`) installs `tools/requirements.txt` and runs `npm test` and `npm run check` on every
push and pull request. Locally:

| Command | Checks |
| --- | --- |
| `npm test` | the unit tests, the generated-files checks, the Python tests in `tools/tests` (the numpy / scipy / Pillow ones skip without the packages) and, where Chrome is installed, one real guard still (`BF_SKIP_BROWSER=1` skips it) |
| `npm run check` | the generated files are current |
| `npm run guard -- record tools/.cache/guard/before` (old code), `… record tools/.cache/guard/after` (new code), then `npm run guard -- compare tools/.cache/guard/before tools/.cache/guard/after` | the refactor guard: fixed shots on every route and graph map with a frozen clock and seeded random; route stills pixel for pixel plus every object's fingerprint, graph maps within a tolerance. Add route or map ids after the folder to record only those |
| `npm run qc:map -- <map> [--frozen]`, `npm run qc:all -- <map or route …>` | visual QC (`tools/qc_map.mjs`, `tools/qc.mjs`); evidence in `tools/.cache/qc/<map>`. `--frozen`: seeded, frozen clock, moving life hidden, for comparable runs |

The browser tools find Chrome by `--chrome`, `$CHROME`, `$CHROME_PATH` or the usual install paths (`tools/lib/harness.mjs`).

## Rebuilding the park routes and the rider

To add a GPX route, prepare the catalog, or rebuild the style-C regional scenery,
see [ROUTES.md](ROUTES.md). Route-by-route visual feedback is in
[SCENERY_REVIEW.md](SCENERY_REVIEW.md). `npm run routes:build` validates every catalog route
and generates the catalog and offline manifest; `npm run routes:check` verifies
that those generated files are current.

```sh
python3 tools/build_park_routes.py          # park GPX files (needs internet)
pip install bpy==5.2.3 && python3.11 tools/build_rider.py   # rider model → models/rider.json
```

The rider can also be built inside Blender: open `tools/build_rider.py` in the Text Editor and run it.

## Credits

3D world: [three.js](https://threejs.org) (MIT), elevation from [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Japan's four routes: elevation tiles of the [Geospatial Information Authority of Japan](https://maps.gsi.go.jp/development/ichiran.html), processed), aerial imagery from the USGS National Map (public domain), park routes routed with [BRouter](https://brouter.de) on OpenStreetMap data (© OpenStreetMap contributors, ODbL).

Zwift Ride protocol details come from [BikeControl](https://github.com/jonasbark/swiftcontrol) (MIT) and [ajchellew/zwiftplay](https://github.com/ajchellew/zwiftplay). Not affiliated with Zwift or Wahoo.
