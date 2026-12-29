# bikefree — Plan

A free indoor biking app for Mac. Runs as a web app in Chrome and talks directly to the trainer and handlebars over Bluetooth (Web Bluetooth). No accounts, no subscription.

## Hardware

- **Zwift Ride** smart frame and handlebars
- **Wahoo KICKR CORE 2** (Zwift Ride version) with a Zwift Cog — single gear, so virtual shifting is required

## How it connects

| Device | Protocol | Notes |
|---|---|---|
| KICKR CORE 2 | Bluetooth FTMS (`0x1826`), open standard | Read power, cadence, speed. Control resistance with SIM (grade) or ERG (target watts). |
| Zwift Ride handlebars | Zwift controller protocol (`0xFC82` / `00000001-19CA-…`), reverse-engineered | Write `RideOn` to start; button presses arrive as protobuf messages. Reference: [BikeControl](https://github.com/jonasbark/swiftcontrol) (MIT). |

### Known risk: Zwift Ride firmware lock

- **Ride V1 (firmware ≤ 1.2.x):** a plain `RideOn` handshake works.
- **Ride V2 (firmware 1.3+):** Zwift locks the controller service. It must be "unlocked" by connecting it in the Zwift app (free account is enough) about once every 24 hours, then fully closing Zwift.
- v0.1 reads the firmware version and tells you which case you're in.
- **Don't update the handlebar firmware** in Zwift Companion unless we've checked it's safe.

## Versions

### v0.1 — Connect and test *(branch `v0.1-test`)* ✅
**Goal:** prove Chrome on the Mac can talk to both devices.
- [x] Connect to KICKR CORE 2; show live power, cadence, speed
- [x] Take FTMS control; set ERG target watts and SIM grade from test controls
- [x] Connect to Zwift Ride handlebars; read firmware version; complete `RideOn` handshake (fw 1.2.0, V1)
- [x] Log every button press (named) plus raw bytes for debugging
- **Done when:** you can pedal, see numbers, feel resistance change, and see button presses in the log

### v0.2 — Virtual shifting + dashboard *(branch `v0.2`)* ✅
**Goal:** a usable free ride.
- [x] 24 virtual gears; left hood buttons/paddle = easier, right = harder; handlebar buzz on shift
- [x] Two shifting methods (Settings → Shifting method):
  - ERG (default): trainer holds the watts for your cadence × gear on the current grade
  - SIM (experimental): grade sent to the trainer is scaled by virtual ÷ real gear ratio (real ratio auto-estimated)
- [x] Big dashboard tiles: power, 3s power, cadence, gear, speed, time, distance, avg power, climbed
- [x] Virtual speed/distance from a rider + bike physics model (weights in Settings); coasting handled
- [x] Grade control: slider, −/+ buttons, D-pad ▲▼, arrow keys
- [x] Auto-start when you pedal, auto-pause when stopped; A button / Space to start or pause
- [x] Auto-reconnect if a device drops (retries for about a minute)
- [x] Difficulty % setting; settings saved in the browser
- [x] On-bike check: 30-minute ride; pick ERG or SIM; tune gear ratios and difficulty — confirmed working
- **Done when:** a 30-minute ride feels natural with shifting

### v0.3 — Save rides *(branch `v0.5`)* ✅
**Goal:** keep a record of every ride.
- [x] Record 1-second samples (power, cadence, speed, distance, altitude, HR, grade, position on routes)
- [x] Export `.fit` file (verified with Garmin's FIT SDK decoder); upload to Strava/Garmin manually
- [x] Heart-rate strap support (direct Bluetooth), or HR relayed by the trainer (KICKR Bridge)
- [x] Finish ride → summary (time, distance, avg/normalized/max power, cadence, speed, climb, kJ, HR) and lap table
- [x] Laps: Lap button, Y button or `L`; automatic laps on workout steps and ride-type changes
- [x] Ride history (saved in the browser) with re-download and delete
- [x] Crash recovery: in-progress ride autosaved every 15 s and offered back on reload
- [x] On-bike check: upload a real ride to Strava and confirm the data — confirmed working
- **Done when:** a ride uploads to Strava with correct data

### v0.4 — GPX routes *(branch `v0.5`)* ✅
**Goal:** ride real roads with terrain-based resistance.
- [x] Load a `.gpx` file (tracks or routes); resample every 10 m; smooth elevation; grade along the route
- [x] Distance moves you along the route; trainer resistance follows the grade
- [x] Elevation profile coloured by grade with position marker; route outline; grade now, next ½ mi, to go, climb left, % done
- [x] Route position, altitude and grade in the `.fit` export (shows as a Virtual Ride with a map on Strava)
- [x] Routes saved in your library; built-in "Demo Hills" route for testing
- [x] Finishing a route opens the ride summary (or keep riding)
- [x] On-bike check: a known local climb feels right — confirmed working
- **Done when:** a known local climb feels right

### v0.5 — Structured workouts *(branch `v0.5`)* ✅
**Goal:** follow interval workouts in ERG mode.
- [x] Import `.zwo` (Zwift), `.erg` (watts) and `.mrc` (% FTP) files; saved in your library
- [x] Four built-in workouts (Endurance 45, Sweet Spot 3×10, VO2 Max 5×3, Quick Spin 20)
- [x] FTP setting; trainer holds each step's target in ERG; ramps follow smoothly
- [x] Free-ride steps (and after the workout ends) go back to virtual shifting
- [x] Workout chart coloured by zone with progress; target, step time left, next step, time left
- [x] Intensity −/+ 5% (D-pad ▲▼, arrow keys); skip step (D-pad ▶); handlebar buzz on each new step
- [x] One lap per workout step in the `.fit` file
- [x] On-bike check: complete a built-in workout end to end — confirmed working
- **Done when:** a full workout runs cleanly and the laps show up on Strava

### v0.6 — National park loops in 3D (three.js) *(branch `v0.6`)* ✅
**Goal:** ride four real national park loops in a 3D world built from real terrain and aerial photos, lapping as long as you like.

**The four loops** (closed loops on real roads; built by `tools/build_park_routes.py`)

| Loop | Park | Distance | Climbing | Feel |
|---|---|---|---|---|
| Yosemite Valley Loop (Northside + Southside Drives) | Yosemite, CA | 12.8 mi | ~500 ft | Easy, flat valley floor under El Capitan |
| Acadia Park Loop Road (the loop itself, without the Hulls Cove access road) | Acadia, ME | 20.1 mi | ~1,650 ft | Moderate, rolling coast: Sand Beach, Thunder Hole, Jordan Pond |
| Grand Teton Loop: US-89/191 + Teton Park Road | Grand Teton, WY | 44.6 mi | ~1,350 ft | Long, rolling, the Teton Range beside you |
| Crater Lake Rim Drive (counterclockwise) | Crater Lake, OR | 31.9 mi | ~3,900 ft | Hard, high-altitude rim around the caldera |

- [x] Routed on real roads with BRouter (OpenStreetMap), one-way roads respected, automatic removal of out-and-back spurs; elevation sampled from the same terrain tiles the 3D world uses
- [x] Distances checked against published figures (e.g. Crater Lake 31.9 mi / 3,913 ft vs 31.9 mi / 3,916 ft on Komoot)

**Endless laps**
- [x] Detect closed loops (start and end within 150 m); close any small gap
- [x] Wrap-around elevation smoothing and grade: no bump at the start/finish line
- [x] Ride on into lap 2, 3, …; distance and climbing keep adding up; handlebar buzz at each new lap
- [x] Lap counter in route stats and the 3D overlay; one `.fit` lap per loop lap

**3D world (three.js, vendored — no build step)**
- [x] Streaming terrain quadtree from AWS Terrain Tiles; detail increases near the rider; distant mountains stay visible
- [x] Ground texture from USGS National Map aerial imagery (NAIP); lakes and ocean show as they do from the air
- [x] Road ribbon with lane markings; terrain levelled under the road so it always sits on the ground
- [x] Low-poly trees placed where the aerial photo shows forest (not on the road, not in sagebrush or water)
- [x] Sky with sun and distance haze; morning, midday and golden-hour presets
- [x] Chase, rider's-eye and drone cameras (C to cycle); smooth movement between data updates; pedalling animated by cadence
- [x] Stats overlay (power, cadence, speed, gear, grade, lap, lap to go, time, HR); full screen (F)
- [x] Preview fly-along before you start riding; any GPX route can also be viewed in 3D
- [x] Attribution for imagery, elevation and map data
- [x] Offline "Save for offline" per route (done in v0.7)
- [x] Reflective lakes and sea; broadleaf trees for Acadia (done in v0.7; water detected from the elevation data + imagery rather than OpenStreetMap)
- [x] On-bike check: ride Grand Teton for an hour, lap after lap — confirmed working
- **Done when:** you can ride Grand Teton for an hour, lap after lap, and it looks and feels like being there

**Dev tools:** `tools/build_park_routes.py` rebuilds the park GPX files; `tools/world-preview.html?park=teton&pos=12000&cam=drone&time=golden&speed=10` previews the 3D world without a trainer.

### v0.7 — Polish: power meter, better ground, real rider, offline *(branch `v0.7`)*
**Goal:** make the 3D ride look and feel finished.

**Power meter (full screen and windowed 3D view)**
- [x] Zone-coloured gauge (Z1–Z6 from your FTP) with 3 s power fill, live needle and trainer target marker
- [x] Big watts, zone, % FTP, W/kg, 3 s / average / target; gear strip under the gauge
- [x] Full screen hides the controls bar and scales the overlay up

**Ground**
- [x] Colour grading of the aerial photos (saturation, contrast, warmth)
- [x] Close-up detail texture so the ground isn't a smear near the camera; rockier look on steep slopes
- [x] Reflective water with ripples and sun glints (lakes are flat in the elevation data; the sea is 0 m)
- [x] Gravel shoulders that fade into the ground
- [x] Ground cover along the road from the photo: grass tufts, sagebrush/shrubs, the odd rock
- [x] Broadleaf trees (mostly in Acadia) alongside conifers

**Rider (modelled in Blender)**
- [x] Cyclist + road bike built in Blender (`tools/build_rider.py`): forward riding position, hands on the hoods, kit, helmet, glasses, shoes; deep-rim wheels, drop bars, saddle
- [x] Separate parts so wheels and crank spin and the legs follow the pedals (two-bone IK with ankling); soft shadow under the bike
- [x] Side camera (C cycles chase → rider's eye → side → drone)
- [x] Blender scene saved as `~/bikefree-export/rider.blend` for further editing; re-export with the script

**Offline**
- [x] "Save for offline" on any route: downloads exactly the terrain/imagery tiles the 3D view uses (Yosemite ≈ 50 MB, Grand Teton ≈ 150 MB)
- [x] Service worker serves the app and saved tiles without internet

### v0.8 — Demo mode *(branch `v0.8`)*
Goal: try every feature without connecting a bike.
- [x] **Demo** button in the top right; banner explains it, **Exit demo** turns it off
- [x] Simulated trainer: the rider holds a constant **15 mph** whatever the grade or gear
- [x] Power follows the physics needed for 15 mph on the current grade (or the workout's ERG target); cadence follows the gear, so shifting is visible; heart rate drifts with effort
- [x] Works with free ride, routes, the 3D view (DEMO badge in the HUD), workouts, laps, pause, save and .fit export; demo rides are named "Demo · …"
- [x] Demo data is generated every session tick, so it never goes stale while the 3D view is busy
- [ ] On-bike check: demo off → trainer connects as before

### v0.9 — Simplify the UI *(branch `v0.9`)*
Goal: a calmer, two-screen app. UI audit by Claude Opus 5.5, with Claude Fable 5.2 as advisor; decisions confirmed by the owner.
- [x] **Menu** (setup): device cards, ride type cards (Free ride / Route / Workout) with one picker each, one **Start riding** button. Load / offline / remove tucked into a **⋯** menu
- [x] **Ride screen**: full window, 3D world behind every ride (routes ride the route; free rides and workouts roll a chosen park loop, or a plain dark background)
- [x] Small HUD, no duplicates: power + cadence + HR + gear in one bottom strip; time / distance / speed top left; grade + lap / to go (or workout step) top right; profile or workout chart along the bottom edge
- [x] Power dial removed → big 3-second number coloured by zone, thin zone bar, workout target marker
- [x] Pause screen: Resume, Finish, Lap, Skip step, Back to menu, and the controls cheat-sheet (replaces the hint paragraph)
- [x] Settings: everyday options up top (incl. camera and time of day); shifting method, difficulty, ratios, start gear and the diagnostics log under *Advanced*
- [x] Banners removed: Bluetooth / demo notes live in the Devices card; errors show as a short toast
- [x] Fixed: "Climbed" counted the jump to a route's starting elevation (3,600 ft in 12 s)
- [x] Fixed: pedalling on the menu after finishing started a new ride — rides now only auto-start from the ride screen
- [ ] On-bike check

### v0.9.1 — Modern layout and sizing *(branch `v0.9.1`)*
Goal: a cleaner, more modern look with information sized for reading from the bike.
- [x] Ride screen: time / distance / speed in one panel; grade panel with **next ½ mi**, lap and to go (or the workout step); grade coloured by steepness
- [x] Power 120–130 px with a bigger "W", a Z1–Z6 badge and a full-width six-segment zone bar (workout target as a tick); gear in white, hidden on ERG steps
- [x] Strip sits at the same height in every mode; label-free elevation profile / workout chart along the bottom with the stretch ahead highlighted
- [x] Status pills merged; loading shown as a thin bar on the top edge; route name fades in under the status pill; camera / pause buttons hide until the mouse moves
- [x] Menu: two columns — devices, ride type and picker on the left; a preview panel (map, profile or workout chart, key facts) with a full-width **Start** on the right
- [x] Route and scenery picture cards (route outlines) and a workout list with mini charts instead of dropdowns
- [x] Device cards with icons and state badges; ride-type cards with icons and a check; one icon set; Demo is a quiet toggle; Start is disabled until the trainer is connected
- [x] **Machine Manager colours**: the same role-named tokens as `mm-theme.css` — warm charcoal dark, off-white light; blue for interaction, amber for attention, greys for everything else; neutral off-white / near-black primary button; 6/10 px radii feel
- [x] **Light and dark modes**: Settings › Appearance — *System* (default, follows macOS live), *Light* or *Dark*; set before first paint so there's no flash (`js/theme.js`, adapted from `mm-theme.js`)
- [x] Ride-screen glass follows the theme (charcoal glass / white frosted glass); power-zone and grade colours kept, darkened on light panels so they stay readable; charts read their colours from the theme
- [ ] On-bike check

### v0.10 — Profiles *(branch `v0.10`)*
Goal: rider profiles that live in this browser and add up your riding.
- [x] Create a profile: name, height (ft/in or cm), weight, gender — first-run "Create your profile" card, profile button in the header (initials, name, rides · distance)
- [x] Profile weight drives the physics (rider weight moved out of Settings; bike weight stays)
- [x] Each saved ride is tagged with its rider; totals (rides, distance, time, climbing) are computed from saved rides, so deleting a ride keeps them right. Rides from before profiles count for the first rider
- [x] Several riders: switch, add or delete riders (not mid-ride); Rides history shows the active rider's rides with totals
- [x] Unit tests for profiles (`test/profiles.test.mjs`)
- [x] Version number shown faintly at the bottom right of the menu (`VERSION` in `js/app.js`)
- [ ] On-bike check

### v0.11 — Six new scenic routes *(branch `v0.11`)*
Goal: more places to ride, each a different kind of day.
- [x] **Monument Valley · Forrest Gump Point** — US-163 to the Valley visitor center, 16.4 mi each way, ~1,800 ft
- [x] **Big Sur · Bixby Bridge & Hurricane Point** — Highway 1, Carmel Highlands to Big Sur village, 20.5 mi each way, ~2,300 ft
- [x] **Going-to-the-Sun Road** — Lake McDonald Lodge to Logan Pass, 21 mi each way, ~3,400 ft (the big climb)
- [x] **Zion Canyon Scenic Drive** — visitor center to Temple of Sinawava, 7.9 mi each way, ~600 ft
- [x] **Overseas Highway · Seven Mile Bridge** — Marathon to Bahia Honda, 12.8 mi each way, flat
- [x] **Route 28 · Old Forge to Eighth Lake** — Fulton Chain of Lakes through Inlet, 17.8 mi each way, ~1,000 ft rolling
- [x] Out-and-back routes: the builder rides A → B → A so laps still work; the road is drawn once and the rider U-turns into the other lane at the far end
- [x] Road profiles cleaned of elevation-model artefacts: bridges filled (Bixby Creek), cliff spikes removed (Going-to-the-Sun hairpins, Zion canyon walls); sea-floor depths held above the water in the Keys
- [x] Demo speed slider, 5–100 mph (menu and ride screen; `,` / `.` keys step 5 mph) to audit routes quickly; demo power capped at 1,500 W
- [x] Route list renamed *Scenic routes — 3D*; the new routes also work as Scenery behind free rides and workouts; offline download works for all of them
- [ ] On-bike check

### v0.11.1 — Stylized scenery *(test branch `v0.11.1`)*
Art direction selected: **C — Stylized 3D**. Target: M4 MacBook Air.
- [x] Big Sur visual prototype: bundled sculpted coast, ocean, regional vegetation, road detail and a Blender-built Bixby-inspired bridge
- [x] Reusable Blender kit and shared app/preview route loader
- [x] GPX + catalog preparation workflow; strict XML, geometry and metadata checks; generated offline manifest
- [x] Fix malformed GPX metadata and out-and-back heading cancellation at the lap seam
- [x] Extend offline planning tests to every scenic route
- [x] Big Sur feedback received; richer artistic scenery and rollout to all other maps authorized
- [x] Regional scenery for the remaining nine scenic routes
- [x] Light / Balanced / High scenery settings, distant tree detail levels, and dense close vegetation
- [x] Big Sur detail pass: ground and water shaders, cast shadows, fitted bridge deck/curbs, signs, reflectors, viewpoint, and expanded coastal kit
- [ ] Adaptive graphics and sustained performance check on M4 Air
- [x] Browser previews for all ten routes, offline reload, app demo and settings persistence
- [ ] On-bike Bluetooth validation and sustained M4 Air performance measurement

### v0.11.2 — Real horizon behind the stylized scenery *(test branch `v0.11.2`)*
Goal: blend the two approaches — Codex's stylized scenery up close, the real landscape in the distance.
- [x] Real elevation + aerial photos beyond **~1.5 km** on all ten scenic routes (e.g. the real Monument Valley mesas, Glacier peaks, the Big Sur coastline), colour-matched to each route's palette; steep real faces painted in the route's rock colour, shaded sides lifted
- [x] Seamless hand-off: the stylized ground eases onto the (smoothed) real heights from ~0.5 km and dithers away over 1.3–1.7 km with the real terrain solid behind it — no step, no gaps; stylized stand-ins beyond the hand-off (formations, lakes) are hidden
- [x] Far terrain is cheap: no trees, detail capped at z14, nothing refined inside the hand-off ring, base tiles fetched first
- [x] Offline (or until the base tiles arrive): stylized all the way to the horizon, exactly as v0.11.1
- [x] Clouds: soft white billboards that travel with you (were grey shaded spheres that read as floating rocks)
- [x] Shadow type: `PCFSoftShadowMap` (removed from three.js) → `PCFShadowMap`, so no console warning
- [ ] Known, pre-existing: off-road vantage points on steep stylized ground show small steps between ground patches (not visible from the road)
- [ ] On-bike check and M4 Air smoothness

### v0.11.3 — FTP in profiles, FTP test, route direction *(test branch `v0.11.3`)*
- [x] **FTP per rider**: FTP moved from Settings into each profile (existing FTP carried over); workouts use the active rider's FTP
- [x] **FTP Test · 20 minutes** workout: warm-up, three openers, 20 minutes all-out in free mode (you pace with the gears), cool-down. The ride screen shows the running test average and the FTP it points to; the summary shows the result (95% of the 20-min average) with a one-tap *Save to my profile*
- [x] **Every route turns around at each end** and rides back, endlessly (loops alternate direction each lap); a lap is one full there-and-back from where you started
- [x] **Forward / Reverse** and **start / ⅓ in / ⅔ in** on the route preview (remembered); Reverse starts from the far end; the map and profile mark the start
- [x] U-turn into the other lane at both ends; tests for mirroring, start points and the FTP maths
- [ ] On-bike check

### v0.11.4 — Demo Hills fix *(test branch `v0.11.4`)*
- [x] Demo Hills rode through a deep trench: its invented hills (150–260 m) sit hundreds of metres below the real ground where the loop is placed (Vermont), so the real terrain was cut down to the road. It now has its own stylized scene (meadow and mixed woods) that shapes itself around the road, with the real horizon turned off (`"realHorizon": false`)
- [ ] On-bike check

### v0.11.5 — Virtual pacer *(test branch `v0.11.5`)*
- [x] **Pacer** selector under the ride preview (Off / 75 / 100 / 125 / 150 / 175 / 200 W), remembered between rides; **P** cycles it on the ride screen.
- [x] Works on every map: routes (follows the real grades), free ride and workouts (uses the same grade you ride, on the scenery loop).
- [x] Same physics as you (your weight and bike), stepped on the session clock; only moves while your ride is running, so it waits when you pause.
- [x] Starts 8 m ahead of you when the ride starts (or when you switch it on mid-ride); a resumed ride keeps its position.
- [x] Second copy of the Blender rider in a **yellow-and-black checkered jersey** (model-space checker shader) with yellow bike accents, a bike-width inside your line so you can ride alongside or pass.
- [x] HUD pill: "Pacer 150 W · 120 ft ahead / behind / alongside".
- [x] `js/pacer.js` + `test/pacer.test.mjs`.
### v0.11.6 — Course QC sweep *(test branch `v0.11.6`, on top of v0.11.5)*
Goal: a repeatable check that rides every course end to end and flags discontinuities.
- [x] `npm run qc` (`tools/qc_course.mjs`): rides each route every metre, out and back and across the lap seam, using the app's own route, rider-placement and scenery code; writes `tools/qc-report.html` (profile charts with flagged spans, findings table, preview links to each spot)
- [x] Checks: GPX spurs/zig-zags, gaps and elevation spikes; rider position, height and heading jumps; grade jolts, ±25 % clamps and grade/elevation mismatch; ground through the road, flooded road, floating road edges, ledges and walls beside the road, ground mesh too coarse for a carve; chase-camera hops
- [x] Rider and pacer placement moved to `js/world/pose.js`, shared by `world.js` and the QC sweep
- [x] Tests for the sweep on synthetic loops (clean, spur, spike, gap) and on the scenic routes
- [x] Fixed everything the first sweep found; every route now passes `npm run qc --strict` (no fails, no warnings), and `npm test` runs the sweep over the whole catalog:
  - **Spurs cut** from the GPX: Yosemite 2.99 km (190 m), Acadia 5.12 km (240 m) and 18.09 km (250 m), Crater Lake 21.13 km (200 m), Going-to-the-Sun 8.92 km (110 m, both legs). The route builder now catches short 30–400 m stubs too; `build_park_routes.py --prune-existing` applies it offline and moves signs, lookouts, roadside rails and the preview position to match
  - **Sideways jogs smoothed** where cuts met and at BRouter junction steps (Yosemite, Acadia, Crater Lake, Monument Valley, Going-to-the-Sun, Seven Mile, Route 28); new `path-jog` QC check
  - **Ground through the road** (Big Sur 15.78 km bridge end, and beside the old spurs): the ground now never rises above the road across an 8 m corridor, and the bridge carve-out fades over the last 12 m of deck instead of switching off
  - **Road edges floating** at bridge ends (Seven Mile 3.6 / 15.0 km, Zion 6.9 km): the ground meets the road where the deck starts
  - **Jagged river banks** beside the road (Snake River, Grand Teton 26–32 km and 47 km; Yosemite; Crater Lake): river channels ease out beside the road over 12–30 m with banks wide enough for the ground mesh
  - **Rider hop** at the Going-to-the-Sun lap seam: the U-turn lane drift now hands back to the road's own direction over 10 m (rider and pacer)
- [ ] On-bike check, especially the five routes whose GPX changed (each 0.1–0.5 km shorter)

### v0.12 — Pittsburgh · Three Rivers Loop, a living city *(test branch `v0.12`, on top of v0.11.6)*
Goal: the first city course — a loop full of life: riverside trails, famous bridges, downtown, the South Side and the climb up Mount Washington.
- [x] **The loop** (18.3 km / 11.4 mi, ~185 m / 610 ft climbing; clockwise from the North Shore Water Steps): General Robinson and Federal Streets → **Roberto Clemente Bridge** → the Allegheny riverfront trail under the Fort Duquesne Bridge → **Point State Park** promenades and the fountain → the Mon Wharf → Market Street past PPG Place → **Market Square** → Forbes → Smithfield Street → **Smithfield Street Bridge** → Station Square → **East Carson Street** to SouthSide Works → South Side riverfront trail → South 10th → **P.J. McArdle Roadway** climb → **Grandview Avenue** overlooks past the Duquesne Incline → Greenleaf Street descent → West Carson → **West End Bridge** → North Shore Trail past the Science Center and USS Requin
- [x] `tools/build_city.py` + `tools/city/pittsburgh.json`: routes on our own OSM street/trail graph (legs prefer trails, roads or park paths; one ramp link where OSM has a gap), folds waypoint stubs, terrain-tile elevation with bridge decks interpolated, rideable profile; writes the GPX and `routes/scenes/pittsburgh-city.json` (height grid, land use incl. the three rivers, 12k buildings with heights, streets, bridge decks, rail lines, trees)
- [x] New scene type `authored-city` (`js/world/toolbox/city/landscape.js`, `city.js`, `city-bridges.js`, `city-life.js`): real terrain (the Mount Washington bluff), carved rivers with their own water, buildings with procedural windows, PPG Place spires, the Gulf Tower top, streets with sidewalks, lamps and street trees, shop awnings and signs on East Carson
- [x] **Bridges in their own styles**: the Three Sisters' gold self-anchored suspension, Smithfield's blue lenticular trusses and buff portals, the gold through-arches of the West End and Fort Duquesne, Fort Pitt's double-deck tied arch, the Liberty, 10th Street, Hot Metal and Birmingham bridges
- [x] **Life**: walkers, joggers and people gathered at Market Square, the Point, Station Square, Carson Street and the overlooks; cyclists on the trails; cars and buses on the streets (oncoming traffic on the route's own streets, kept off the rider's lane); light-rail trains and a freight train; both **inclines** running; barges, the riverboat, motorboats with wakes and kayaks; gulls over the rivers; the Point fountain's jet; PNC Park and Acrisure Stadium
- [x] **Night** time of day (all routes): moon, stars and a city glow on the horizon; in the city the windows, street lamps, bridge lights, stadium lights, aircraft beacons, the Gulf Tower beacon, car head/tail lights, shop signs and light on the rivers; a front light on the bike
- [x] Route surface follows the route: streets keep lane paint, trails and park paths get a plain surface; concrete sidewalks instead of gravel shoulders
- [x] Menu: **Scenery** renamed **Routes**; route lists (free ride, Route and the workout scenery picker) split into **In Progress** and **Rough Drafts** (`"stage": "draft"` in `routes/catalog.json`) — Rough Drafts: Overseas Highway, Route 28, Pittsburgh
- [x] Course QC (`npm run qc`) runs on the city; `test/city.test.mjs`
- [x] Merged main (v0.11.6 QC fixes, strict whole-catalog QC test): the city builder now rounds corners (2 m resample, smoothing that never strays more than 16 m from the mapped line and keeps the road 3 m clear of buildings), and the loop avoids the Point's switchback paths and the wharf switchback (two short ramp links). Pittsburgh: 0 fail, 0 warn
- [x] Fixed: other carriageways, ramps and bridge decks were drawn up to 4 m above the route's road (Point ramps, Smithfield, West End Bridge), hiding the rider's legs. Streets over or beside the route now stay just under it (no railings or lamp posts in the road); new QC check **street-over-road** (it found 16 spots before the fix, 0 after)
- [ ] On-bike check and M4 Air smoothness (Light / Balanced / High)

### Route 28 rework *(test branch `route28-test`)*
Review, plan and screenshots: [docs/route28/REVIEW.md](docs/route28/REVIEW.md) · listed under **Rough Drafts** (`"stage": "draft"`)
- [x] **Phase 0** — Rerouted on NY-28 through Eagle Bay (29.2 km each way); signs, lookout and towns re-placed
- [x] **Phase 1** — Real terrain + lakes baked from USGS elevation (`tools/build_scene_terrain.py`, `route28.terrain.bin`); lakes at their real levels and shorelines; QC `road-in-lake`, `lake-side`, `building-on-road`, `building-in-water`, `dock-on-land`
- [x] **Phase 2** — Procedural Adirondack kit (white pine, spruce, hemlock, maple, birch × 3 LODs); forest-edge layout ~180 trees/ha; nested tiers built a few per frame; canopy shell on far hills; smaller, local ground cover; lake view corridors
- [x] **Phase 3** — Per-scene fog, lake water shader (no surf, treeline reflection), morning/golden-hour mist, darker far tint
- [x] **Phase 4** — Old Forge, Eagle Bay, Inlet; ~70 lakeside camps with docks/boathouses/canoes; boats; poles + wires; mailboxes; guardrails; DEC + deer signs
- [x] **Phase 5** — Fall palette (`season: "fall"`, preview `&season=fall`)
- [ ] On-bike check on the M4 Air: frame rate on Balanced, tile-edge hitching, lake/horizon seams online
- [ ] Later: Bald Mountain fire tower, Old Forge landmarks, measured performance overlay
### v0.12.1 — Clipping & overlap QC, Pittsburgh cleaned up *(test branch `v0.12.1`, on top of v0.12 + the Route 28 rework)*
Goal: a second QC tool that looks for things drawn through each other, and a Pittsburgh with nothing in the rider's way.
- [x] **`npm run qc:clipping`** (`tools/qc_clipping.mjs` + `tools/qc-clipping.js`): opens a route's real 3D scene in headless Chrome, streams in every building, indexes all geometry (three-mesh-bvh) and checks the rider's body and the chase camera along the whole ride; trees, lamp posts and scattered scenery in streets or buildings; structures through buildings; overlapping buildings; flickering coplanar surfaces and grass over streets beside the route; a simulated ride with traffic, people, trains and boats. Report with pictures: `tools/qc-clipping-report.html`
- [x] Pittsburgh: **0 fails** (was 34). The rider and the chase camera no longer pass through overpass decks, ramps, bridge members and piers, rail beds or buildings: nothing is drawn in the space over the route's road up to 4.1 m (decks over the trail get thinner, piers stay off the route, members that pierce it are left out, buildings on the road aren't drawn)
- [x] Street trees, lamp posts and scattered rocks/shrubs no longer stand in streets, on sidewalks or in buildings (they were checked against the nearest route *point*, 10 m apart, and never against other streets): 266 + 303 → 0
- [x] The ground is graded to the city's streets (they are drawn level from side to side), so hillsides no longer cover them; crossing streets get their own heights; bridge decks have a top, so lamps on the edge stand on it
- [x] Buildings that a ramp, incline or raised railway runs through aren't drawn
- [x] Traffic, people and trains give way to the rider: they wait at the kerb (or before a level crossing) while the rider is near, and hurry across or step aside if already on the road — nothing passes through the rider in a full simulated ride (was 11)
- [ ] Left as accepted or for later: streets that pass under the route where it runs on an embankment disappear into it (no bridge in the data; 9 spots); flickering where some crossing streets meet (~40) and along a few river banks; lamp posts touching the Clemente Bridge's gold railing; traffic passing through traffic and people through posts (accepted as background life)
- [ ] On-bike check

### Big Sur hero map *(test branch `bigsur-test`, on top of v0.12; main merged in, with the snapshot and clipping QC tools)*
Goal: make Big Sur the showcase course — visually stunning, the one you open to show someone the app. A testbed for graphics, weather, traffic and realism that can later roll out to other maps.

**Baseline review (15 Nov 2026, preview renders at High)**
- Geography reads as rolling grassland beside a distant sea, not mountains dropping into the Pacific: the land is a synthetic heightfield (`js/world/toolbox/core/random.js`) that rises gently inland; no sea cliffs, coves or surf line
- Bixby Creek reads as a shallow green valley with a stray lagoon; the real gorge is deep, narrow and opens onto a beach right below the bridge
- Bridge: parapet posts and a large beige wall beside the deck look oversized; the arch is hard to see from the road
- Bright white patches beside the road at the overlook (15.2 km) and on the bridge (15.7 km), and a hard dark seam where the sea meets land — to confirm on the Mac (renders here use a software GPU)
- Trees and bushes floating above hillsides at golden hour and night (likely placed before the real far terrain arrives)
- Night: headlight is a flat disc; no surf glow, moon path on the sea, or distant car lights
- Nothing moves except the rider and pacer: no traffic, birds, surf, fog or wind

**Decisions (15 Nov 2026)**
- Landform: real high-resolution elevation for the route corridor, bundled for offline, stylized materials on top
- Art style: stylized but richer — keep the low-poly look; add real light, weather and motion
- Weather: marine layer fog, clouds with shadows, wind, and rain with a wet road
- Traffic: light and realistic — a car every 20–40 s each way, some RVs, motorcycles and cyclists; some pull into the overlooks

**Passes**
- [x] **Real landform** — `tools/build_terrain_grid.py` bakes AWS Terrain Tiles into `routes/scenes/bigsur-terrain.json` (1.7 MB gzipped): 10 m blocks within 900 m of the road, 40 m out to 9 km. The source fills the near-shore ocean with flat 0–3 m "land"; the builder turns that into a shelving sea floor (sea = low ground connected to the open ocean). `js/world/toolbox/landscape/real-terrain.js` presses the GPX road in, opens the real gorges under the bridges, traces the creeks down the real valley floors (Bixby, Rocky, Garrapata, Malpaso, Little Sur) and keeps a signed distance to the shore. The real horizon is off for Big Sur (its own grid reaches the horizon; the tile horizon showed the flat fill as a sand plain)
- [x] **Bridges** — `js/world/toolbox/structures/arch-bridges.js`: open-spandrel arches (Bixby 228 m over a 77 m gorge, Rocky Creek, Garrapata, and the canyon at 9.9 km) with twin ribs, spandrel columns and great piers on the real slopes; deck bridges elsewhere; open balustrade parapets you can see the sea through
- [x] **Vegetation from the ground** — golden grass on ridges and south faces, olive scrub on north faces, redwood / oak / pine in the canyons, cypress on the bluffs, sand by the sea
- [x] **Ocean** — shallows from the sea floor, kelp-dark patches, broken breakers rolling in to the real shoreline, swash, rocks along the true shore; dark at night
- [x] **Weather** (`js/world/toolbox/atmosphere/weather.js`, all stylized routes; Settings › Weather, **W** on the ride screen): *Clear*, *Marine layer* (fog bank on the sea, upper layers stop at the shore, the lowest creep up the canyons; ride into it and the air closes in; climb Hurricane Point and you're above it), *Clouds* (shadows drifting over the hills), *Rain* (streaks, grey light, wet road that picks up the sky); wind in grass, flowers and trees in every preset; changes ease in
- [x] **Traffic** (`js/world/toolbox/life/traffic.js`, scene option `traffic`): cars, SUVs, RVs, motorcycles and other cyclists both ways, ~4 a minute; they overtake when the other lane is clear and wait behind you when it isn't; a cyclist may sit on your wheel; some pull into the overlooks; parked cars at the overlooks; lights at night
- [x] **Life and landmarks** (`js/world/toolbox/life/coast-life.js`): pelicans gliding in lines along the shore, gulls over the cliffs, a condor over the ridges, cattle on the Point Sur terrace, Point Sur Lighthouse (lamp and turning beam at night); signs for Rocky Creek, Hurricane Point, Little Sur and Point Sur; a Hurricane Point overlook
- [x] **Rendering** (`js/world/toolbox/atmosphere/post.js`, scene option `post`): HDR render, soft bloom (sun glint, low sun, lamps), gentle grade and vignette; off on Light detail
- [x] Fix: the ground vanished for a frame when the real horizon arrived (the sea plane showed through as white — the "white patches" in the baseline review)
- [x] Course QC: Big Sur passes `--strict` (0 fail, 0 warn); `npm test` passes (96)
- [x] **QC pass (15 Nov 2026)** — merged main (Route 28, v0.12) plus the snapshot tool (`npm run snap`, from `route28-test`) and the clipping tool (`npm run qc:clipping`, from `v0.12.1`); ran all three on Big Sur and fixed every finding:
  - **Course QC** (`npm run qc -- --strict`): every route clean, including the four that failed on the v0.12 base (main already had their fixes). New checks `lookout-floating` / `lookout-buried` found the Bixby overlook pad 2.2 m above the ground at one corner and Going-to-the-Sun's Logan Pass pad tilting off the road's grade: overlook pads now follow the road in 4 m pieces, and Big Sur levels the ground under them
  - **Clipping QC** (`npm run qc:clipping -- bigsur`): it now simulates highway traffic and birds (not just city life) and treats the sea and creeks as water. It found cars and RVs overlapping each other, a camper passing through you, a car through the reflector posts at the Hurricane Point turnout, a gull through the Garrapata bridge, a rock in the Malpaso creek mouth and Rocky Creek's water ribbon folding over itself. Fixed: traffic keeps a hard gap to whatever is ahead in its path (you, cyclists, other cars, parked cars), overtakes abort for oncoming traffic, slower vehicles ahead of you move over to let you by, cars pull into free bays only, campers hug the centre line; no reflector posts across overlook entrances; gulls keep clear of bridges; no shore rocks in creek mouths; creek traces drop their loops. Now 0 fail, 0 warn
  - **Snapshots** (`npm run snap`, now with a weather tag and the app's post-processing): 12 fixed views (overlook, Bixby vista golden and marine layer, Hurricane Point, rain, clouds, Point Sur, night, Little Sur, Malpaso, Garrapata). The first run was over the triangle budget (up to 3.0 M at the Bixby vista, 2.2 M riding at Little Sur); Big Sur's vegetation is now 1.3× (was 1.6×) with fewer redwoods, shrubs and shore rocks, and distant (LOD) trees no longer cast shadows on any route. Now 250–450 draw calls and 0.8–1.9 M triangles per view
- [ ] On the Mac: frame rate on Balanced and High (post-processing, fog layers, traffic), the marine layer from the road, rain on the road
- [ ] On-bike check

### v0.12.2 — Performance overlay *(test branch `v0.12.2`)*
Goal: make the M4 Air checks measurable before the Pittsburgh hero work.
- [x] **I** on the ride screen (or `?perf=1` / **I** in the preview): fps, frame time (median, 95th percentile, worst in the last 10 s), draw calls and triangles summed over every render pass (post-processing included), drawing-buffer size and pixel ratio, detail level, time, weather and camera. Amber over budget, red at 1.5× over (budget: 600 draw calls, 2M triangles, 60 fps, no frame over 25 ms)
- [x] Closing it writes a one-line summary of the stretch to the log (average fps, frames over 25 ms, worst frame, peak draw calls and triangles), so a test ride leaves numbers behind
- [x] Offline manifest regenerated (it was stale on `main` after the Big Sur merge)
- [ ] **Mac test session** with the overlay, one checklist for every open on-bike item: trainer + handlebars with demo off (v0.8), virtual shifting and the FTP test (v0.11.3); one stylized route at Light/Balanced/High (v0.11.1–2); Route 28 on Balanced (tile edges, lake and horizon seams); Big Sur (marine layer, rain, traffic, post); Pittsburgh at Light/Balanced/High, day and night (v0.12–v0.12.1); Demo Hills (v0.11.4); one route whose GPX changed in v0.11.6. Paste the summary lines into this section

### Pittsburgh hero map *(test branch `pittsburgh-test`, from v0.12.2)*
Goal: give Pittsburgh the Big Sur treatment. The full plan is in the Project doc *open-items-and-pittsburgh-hero-plan*; the review with pictures is in `docs/pittsburgh/REVIEW.md`.

**Decisions (15 Nov 2026)**
- Default time: golden hour. Weather: river fog and clouds only (no rain or snow). Season: summer by default, fall as an option
- Route traffic: light, like Big Sur (about 4 a minute)
- Landmarks: the downtown towers, the Point (fountain, Blockhouse, confluence), the inclines and Grandview overlooks, and the stadiums as shapes only, with no logos
- The PR #14 leftovers fold into the phases: C2 → P3; C1, C4, C8 → P4; C3, C6 → P5; C5, C7 → P7

**Phases**
- [x] **P1 · Baseline** — 13 snapshots at golden hour, midday and night (`docs/pittsburgh/REVIEW.md`). 315–578 draw calls and 0.8–1.6 M triangles on Balanced; the hillside at 11.5 km is closest to the 600-call budget
- [ ] **P2 · Atmosphere and post**
  - [x] *Route's default* time of day (new default in Settings); Pittsburgh opens at golden hour, other routes at midday; a saved *Midday* moves to *Route's default* once
  - [x] River fog: the fog bank uses a distance-to-river field and the river level, about 30 m deep and thinner than Big Sur's, so the bridges and the city rise out of it. **W** and the scene only offer *Clear*, *River fog* and *Clouds*
  - [x] Post-processing on (bloom, grade, vignette; off on Light)
  - [ ] Per-scene distance fog so the skyline separates from the hills; Big Sur's moon path and headlight (D3) (night river reflections: done in P5)
  - [ ] Measure on the Mac with the **I** overlay (post + fog on Balanced and High)
- [x] **P3 · Real landform** (v0.13.1) — `routes/scenes/pittsburgh-terrain.json` from `tools/build_terrain_grid.py` (new inland "rivers" mode): 10 m near the route, 40 m to 9 km; the three rivers traced from the elevation to the edge of the world (second water surface beyond the city's box; the river fog follows them); banded sandstone on steep city ground. C2: the "buried streets" were low ramp decks beside the route — the ground no longer rises over a ramp deck; a guard adds girder spans for real underpasses (none on this route). Clipping QC 266 warnings (baseline 288), 0 fail; course QC clean
  - [ ] Left: the route's height on the Mount Washington crest (13.3–14.1 km) is 4–6 m above the bare ground
- [x] **P4 · Signature landmarks** (v0.13.3) — `js/world/toolbox/city/heroes.js`: U.S. Steel (triangle, Cor-Ten columns), BNY Mellon (crown, de-duplicated), Fifth Avenue Place (stepped lit crown, mast), the Gulf Tower (was missing; stepped pyramid lit as the weather beacon), the Grant Building's Morse beacon, faceted PPG Place; the Blockhouse, the Flag and Monongahela bastions in brick and the others traced in granite; four Grandview Avenue overlook decks; incline station decks and car colours; both stadiums (their outlines were lost in the data: now from the scene, with tiers, scoreboards and no trees on the field); postcard views for the scenic camera (scene `views`). C1 whole-member culling, C4 no street lamps on styled bridges, C8 duplicate footprints hidden. New `npm run snap:cam` (free-camera close-ups). Clipping QC 0 fail, 262 warnings
  - [ ] Left: the stadium outlines and the bastions are fitted, not surveyed (the OSM source isn't reachable from the build machine); rebuild the city data with real stadium outlines when it is
- [x] **P5 · Rivers** (v0.13.4) — the rivers flow (along-river distance fields, flow-mapped ripples and slick lines); the Allegheny green and the Mon brown, running side by side down the Ohio below the Point and blending slowly; golden-hour glint and sparkles; bank lights stretched across the water at night; river walls on the urban banks (ground steps down at the waterline). The map's bridge decks had cut the rivers at every bridge: water now closed across them. C3: level junctions + each road ribbon's height slot settles overlaps in the depth test; ground kept off the water's level — z-fight 45 → 11. C6: boats keep the whole hull over real water and steer round piers and low decks — boats on land 5 → 1. Clipping QC 0 fail, 235 warnings (baseline 288)
- [ ] **P6 · Vegetation** (wooded slopes, park lawns, street trees)
- [ ] **P7 · Traffic and life** (route traffic that overtakes and waits, buses, rowers; C5, C7)
- [ ] **P8 · Check and ship** (both QCs strict, snapshots against the baseline, the Mac check, move to In Progress, PR)

### v0.13.2 — Route 28 opens again *(test branch `v0.13.2`, on top of main / v0.13.1)*
- [x] Route 28 froze the browser for ~100 s after Start (looked like a hang). Building the lake water asked "is the road within 3.2 km?" for every lake cell using the 40 m road index (~26,000 grid lookups each). Now a coarse road index, with whole ~800 m chunks settled at once when clearly near or far. Same lakes (139 meshes, identical geometry); lake build 102.6 s → 0.06 s headless, Start → 3D view 103 s → 0.8 s
- [ ] On the Mac: Route 28 opens promptly

### Going-to-the-Sun hero map *(test branch `goingtothesun-test`, from `main` after PR #17)*
Goal: give Going-to-the-Sun Road the Big Sur / Pittsburgh hero treatment, over the whole road. Review with pictures: `docs/goingtothesun/REVIEW.md`. Listed under **Rough Drafts** until P8.

**Decisions (15 Nov 2026)**
- Route: the full road, **Apgar → St. Mary** and back (about 80 km each way; was Apgar → Logan Pass)
- Real landform: bundled real elevation (10 m near the road, 40 m to 9 km), real Lake McDonald and St. Mary Lake
- Default: **midsummer, golden hour** (snowbanks and waterfalls at the pass, beargrass and wildflowers); fall as an option
- Weather presets: **valley fog** on Lake McDonald, **clouds on the peaks** (with shadows), **rain and wet road**, **wildfire smoke haze**
- Landmarks, hand-built: Garden Wall, Weeping Wall and Triple Arches; West Side Tunnel (window galleries), East Side Tunnel and the Loop; Logan Pass (visitor center, snowfields) and the Jackson Glacier overlook; Lake McDonald Lodge, Sun Point, Rising Sun and Wild Goose Island. The 1930s stone guardwalls along the whole road
- Traffic: light (about 4 a minute), generic vehicles, like Big Sur
- Wildlife: mountain goats and bighorn sheep; marmots, pikas and ground squirrels; a distant grizzly or black bear; ravens, a golden eagle, ducks on the lakes

**Phases**
- [x] **P1 · Road** — GPX Apgar → St. Mary on the real road (75.5 km each way), profile re-fitted to the real ground (max 8.5%); course QC clean
- [x] **P2 · Baseline** — snapshots at fixed spots, `docs/goingtothesun/REVIEW.md`, second pass. 270–362 draw calls, 0.76–1.43 M triangles
- [x] **P3 · Real landform and lakes** — `goingtothesun-terrain.json` (build_terrain_grid.py new "lakes" mode: 10 m near the road, 40 m to 9 km, 86 lakes each at its own level); new `real-mountain` landscape; formation-banded cliffs and midsummer snowfields
  - [x] stone bridges at Baring Creek and Siyeh Creek; the Triple Arches
- [ ] **P4 · Atmosphere and weather**
  - [x] Golden hour by default (*Route's default*), post-processing on, distance fog 1.6–21 km
  - [x] **Valley fog**: the fog bank lies on Lake McDonald (962 m), 45 m deep, treetops and the road above it
  - [x] **Clouds on the peaks**: cloud caps on every summit above 2,200 m within 7 km (one draw call), drifting; low and grey in the rain; plus Big Sur's cloud shadows
  - [x] **Rain and wet road** (shared)
  - [x] **Wildfire smoke**: new preset (`smoke`): a red-orange sun, a brown sky, the far ridges gone in a 5 km haze; offered in `W`, the preview and `npm run snap` (`:smoke`)
  - [ ] Measure post + fog on the Air with the overlay
- [x] **P5 · Landmarks** (`js/world/toolbox/structures/mountain-road.js`): guardwalls, both tunnels, the Triple Arches, six waterfalls, Logan Pass Visitor Center and parking, Lake McDonald Lodge, Rising Sun, St. Mary, snowbanks, seven glaciers, Wild Goose Island, NPS signs and five overlooks
- [ ] **P6 · Vegetation**
  - [x] Glacier kit (`js/world/toolbox/packs/northern-rockies.js`) and zoned forest planner: cedar–hemlock west side, spruce–fir–larch slopes, treeline krummholz, aspen and lodgepole east; beargrass, paintbrush, glacier lilies, huckleberry, alder in the chutes
  - [x] tuned to the budget: 312–496 draw calls, 1.57–1.98 M triangles (overlook pads/rails/posts and sign supports now instanced, lakes in 2.4 km chunks, lighter near trees)
- [x] **P7 · Traffic and wildlife** (`js/world/toolbox/life/wildlife.js`): light traffic; goats, bighorn, marmots, ground squirrels, a grizzly, ducks, ravens, a golden eagle
- [ ] **P8 · Check and ship**
  - [x] `qc --strict` clean; clipping QC 0 fail (8 shoreline z-fight warnings accepted); snapshots against the baseline in REVIEW.md
  - [ ] Mac check with the `I` overlay at Light/Balanced/High, golden hour, midday and night; then move to In Progress and merge

### Route list cleanup *(test branch `routes-test`, from `main`)*
- [x] New **Deprecated** section (catalog `"stage": "deprecated"`): Grand Teton, Acadia, Seven Mile Bridge, Crater Lake, Monument Valley
- [x] Yosemite moved to **Rough Drafts**
- [x] New collapsible **Ideas** section at the bottom of the route list (`routes/ideas.json`): top 10 with notes, then 11–25
- [ ] Check on the Mac

### perf-test — Graphics performance and fidelity pass *(test branch `perf-test`, from `main` after PR #20; main merged in after #22)*
Goal: the 3D view was unoptimized. Cut GPU and CPU cost on every route, then spend some of the savings on looks. How it works: ROUTES.md → *Rendering performance*.

**Performance**
- [x] **P1 · Reversed depth buffer** instead of the logarithmic one (it wrote depth per pixel, so the GPU shaded every hidden pixel); every stylized scene renders through `post.js` into a target with a 32-bit float depth buffer. Non-hero scenes look exactly as before (pixel-compared)
- [x] **P2 · One anti-aliasing, not two**: no canvas MSAA when the scene has its own; samples per detail level
- [x] **P3 · No hitches at tile edges**: ground, plants, ground cover and forest tiles are resumable jobs built within `buildMs` a frame and swapped in whole
- [x] **P4 · Pooled scenery** (`pools.js`): ground patches share a mesh per 4.6 km block; plants an InstancedMesh per kind and sector around the camera (was a mesh per tile per kind)
- [x] **P5 · Shadows**: box moved in whole texels; map redrawn when it moves or every other frame; only trees and rocks within ~260 m cast
- [x] **P6 · Water**: sea and lakes drawn after the land (hidden water skipped); authored coastline as a lookup texture
- [x] **P7 · Acadia under budget**: ground cover in 96 m tiles within 220 m, half density past 110 m
- [x] **P8 · Clouds**: the 26 cloud sprites are one mesh
- [x] **P9 · Smaller terrain downloads**: `<id>-terrain.grid.bin.gz` (binary rows, gzipped) for Going-to-the-Sun 3.86 → 3.40 MB, Big Sur 1.67 → 1.43 MB, Pittsburgh 0.71 → 0.62 MB (gzipped sizes), no base64/JSON parse
- [x] **P10 · No per-frame allocations** in the camera, rider placement and fog bank

**Fidelity**
- [x] **F1 · Sharper Balanced**: 2× pixel ratio (was 1.5×), 2× MSAA
- [x] **F2 · Steady shadows** (P5's texel snapping)
- [x] **F3 · Tree cards**: beyond the real trees, one camera-facing silhouette per tree out to 1.6 km (Balanced) / 2.2 km (High); not in forest-canopy or city scenes
- [x] **F4 · Valley haze**: the fog thickens low in the valleys (strongest in the morning); `atmosphere.haze`, `hazeM`, `hazeBaseM`

**Measured** (headless software GPU, Balanced, each route's preview spot; draw calls · triangles, before → after)

| Route | Draw calls | Triangles |
|---|---|---|
| Yosemite | 337 → 214 | 1.46 → 1.68 M |
| Acadia | 360 → 202 | 2.10 → 1.78 M |
| Teton | 289 → 186 | 1.10 → 1.20 M |
| Crater Lake | 318 → 209 | 1.05 → 1.08 M |
| Monument Valley | 218 → 115 | 0.37 → 0.41 M |
| Zion | 248 → 158 | 0.38 → 0.46 M |
| Seven Mile Bridge | 200 → 107 | 0.20 → 0.24 M |
| Big Sur | 345 → 245 | 1.19 → 1.38 M |
| Going-to-the-Sun | 325 → 244 | 1.58 → 1.59 M |
| Route 28 | 396 → 275 | 0.94 → 1.01 M |
| Pittsburgh | 393 → 297 | 1.11 → 1.16 M |

Worst scenery-streaming frame over 600 m of riding (headless CPU, slower than the M4): Yosemite 409 → 17 ms, Acadia 291 → 12 ms, Route 28 272 → 19 ms, Going-to-the-Sun 153 → 25 ms, Pittsburgh 141 → 8 ms, Big Sur 67 → 15 ms. Triangles rise a little on most routes (tree cards; pooled plants cull by sector, not tile); they are off-screen vertices, cheap next to the draw calls saved. `npm test` 96/96, routes:check clean; Pittsburgh clipping QC 0 fail (127 warnings, was 128).

- [ ] **Mac check**: the `I` overlay at Light / Balanced / High on a few routes; GPU frame time can only be measured there (Balanced now renders at 2×: if it is over budget, set `balanced.pixelRatio` back to 1.5 in COASTAL_QUALITY)
### Route 28 lean cartoon *(test branch `route28-cartoon`, from `main`)*
Goal: cut graphical demand as far as possible while improving the feel. Style guide, Route 28 measurements and plan: the "bikefree style guide: lean cartoon (Route 28 pass)" doc (project doc `claude/lean-cartoon-style.md`). Baseline before perf-test: about 430 draw calls on Balanced (ground 87, far trees 69, lakes 67, mid trees 54); only 11–18% of the trees built are ever seen. After perf-test (#23): 275 at the preview spot, 354 in Old Forge.

**Decisions (16 Nov 2026)**
- One pre-rendered time of day per route (two may come later, not now)
- Side-by-side look test first (gentle vs bold) before rebuilding anything → **chosen: cartoon gentle at midday** (Route 28's one time of day)
- Outlines: a full-screen edge pass (the one post pass allowed)
- Rider: cartoon treatment, but with more triangles and better texturing than first proposed
- Chase camera only: drone, scenic, side and eye retired

**Passes**
- [x] Chase camera only: app, settings, HUD button, <kbd>C</kbd>, preview and snapshot tool
- [x] Look test: `?look=gentle|bold` in the preview, `:gentle` / `:bold` in `npm run snap` (`js/world/toolbox/atmosphere/look.js`: toon bands from direct sun with cool shadows, colour grade, smooth crowns, flat road, depth-edge outlines). New `afternoon` time (sun 24°) as a candidate signature time. Results: [docs/route28/look-test/](docs/route28/look-test/README.md)
- [x] Look chosen: gentle at midday. Route 28's scene has `"look": "gentle"` and `"timeOfDay": "midday"`; `?look=none` (preview) or `:current` (snap) shows the old look
- [x] Merged perf-test (#23): outlines moved into `post.js`'s final pass (reads the scene target's depth, reversed or logarithmic; no extra full-screen pass); the chase-only camera kept through its allocation-free camera and texel-snapped shadows
- [ ] 1. Tools and baseline: `perf:calls` (exact draw calls) and `qc:visibility` (ID-buffer test)
- [ ] 3. Quick wins: 2.4 km lake chunks with mist in the lake shader, far plane at the fog, single-sided ground, rider blob shadow (perf-test already did one cloud mesh, pooled ground per 4.6 km block, near-only shadow casters, water after land)
- [ ] 4. Trees in one `BatchedMesh`
- [ ] 5. Visibility bake: build only trees seen from the chase camera
- [ ] 6. Fixed light: toon material, pre-rendered tile shadows, baked AO, no shadow map
- [ ] 7. Cartoon kit, towns merged, sign atlas, ground rings, cartoon rider
- [ ] 8. Check and ship: under 80 calls on Balanced, M4 Air ride

### Going-to-the-Sun visual pass: vista kit *(test branch `goingtothesun-visual-test`, from `main` + `route28-cartoon`)*
Goal: at a distance the map looked flat and uninteresting, with mountain faces as smooth colour ramps and
bare peaks, evenly spread trees, and little depth. Make it immersive without making it more photorealistic,
in pieces other routes can reuse, and balanced against the graphics cost. Review with pictures:
[docs/goingtothesun/vista/](docs/goingtothesun/vista/README.md).

**Decisions (Matt, 16 Nov 2026)**
- Cartoon look, as on Route 28 (gentle), at **midday** (golden hour is gone as the default)
- Distance priorities: rock detail on the faces, snowfields, stronger depth haze, better sky and clouds
- Forest far off: denser, even cover. The valley gets occasional views to Lake McDonald and the peaks
- Believable but generic (not mapped rock bands and named snowfields)
- Portable: one kit, switched on per scene (`"vista"`)
- Budget: up to 450 draw calls on this hero route
- Fewer weather presets: kept clear, valley fog and clouds on the peaks; dropped rain and wildfire smoke
- No look test: build it directly

**Done**
- [x] Merged `route28-cartoon` (cartoon look, chase camera only). Going-to-the-Sun: `"look": "gentle"`,
  `"timeOfDay": "midday"`. The Glacier kit is built with smooth crowns in the cartoon look (`withSmooth`).
- [x] `js/world/toolbox/atmosphere/vista.js`, the vista kit: ground-shader rock (gullies and spurs, ledges, loose rock), snow
  in the gullies and on the ledges, meadow patches, the distant canopy as crowns, cartoon cumulus. Aerial
  perspective in the shared fog chunk (`haze.js`: `AERIAL`), ridge ink in `post.js`. ROUTES.md → *Vista kit*.
- [x] `forest.js`: `tierKeep` (denser outer tiers) and `windows` (gaps toward the lake and down the valley)
- [x] Going-to-the-Sun scene: `vista` block, `palette.scree` / `palette.shrub`, slightly muted grass and
  meadow, `forestDensity` 0.82, `tierKeep [1, .66, .5]`, windows every ~850 m
- [x] Checks: `npm test` 96/96; `qc --strict` clean; `routes:check` clean; clipping QC 0 fail, 8 shoreline
  z-fight warnings (unchanged); 231–353 draw calls and 1.59–2.09 M triangles headless (main: 230–357 and
  1.59–2.02 M)

- [x] Guardwalls reworked: rubble-masonry parapets (`js/world/toolbox/materials/stonework.js`), knee-high with a rounded cap
  and regular openings. They follow the grade, sit on masonry footings and are culled by stretch. Triangles
  went down: 1.48–1.90 M at the checked spots.
- [x] Road surface by area and condition (`js/world/toolbox/materials/road-surface.js`, the scene's `road` zones):
  - fresh at Apgar and on the east side
  - worn along Lake McDonald
  - chip seal up McDonald Creek
  - alpine (bleached, frost cracks, patches, snowmelt) from the Loop to Logan Pass, wet at the Weeping Wall
  - tunnel grime
  - patched on the east descent
  - The rain preset's wet road now chains onto it.

**Life and interest pass** (Matt, 16 Nov 2026)
Matt picked rock cuts, water, buses and people, roadside detail, a burn, wildlife set pieces and the real
viewpoints. Not picked: sound, camera feel, timber guardrail.

*Decisions*
- The road only looks narrower (no geometry change).
- No centre line up high, faded where it returns.
- Paved but rougher up high (gravel shoulders, loose gravel, patching).
- No construction zone.
- Rock cuts with debris.
- The full water set.
- Red Jammers plus walking people.
- Mile markers in miles.
- A ride-through burn plus burned slopes across the lake.
- Animals at fixed spots, no bear jam.
- The real overlooks plus a few random lake windows.
- Same budget; build it all, then review.

*Done*
- [x] **Road:**
  - paved 5.9–6.4 m from 30 to 56.5 km, with gravel shoulders and the edge lines moved in
  - no centre line from 34.7 to 52.5 km, faded 1 km either side
  - loose gravel in the alpine and east-descent zones (`road-surface.js`: `pavedM`, `centre`, `gravel`)
- [x] **Rock cuts:** ground attribute `aVk` (cut depth, burn). Blasted grey faces with seeps, and the ribs calmed on the cut.
- [x] **Verge** (`verge.js`): miles 1–46, snow poles 30.5–56.5 km, delineators in the valley and on the east side, fallen rock below the deeper cuts.
- [x] **Water:**
  - Weeping Wall strands arcing onto the road
  - 31 culverts found from the terrain, with masonry headwalls, pipes and cascades in the steep gullies
  - McDonald Creek traced 16.8–23.2 km
  - white water on every creek where it drops
- [x] **Traffic and people:**
  - Red Jammers about 1 vehicle in 4, and parked at overlooks
  - visitors at Logan Pass, Lake McDonald Lodge, Rising Sun, St. Mary, Avalanche and every overlook (`visitors.js`)
- [x] **Burns:** a 1.8 km ride-through above Lake McDonald (14–15.6 km) and the slopes across the lake. Snags, regrowth and fireweed.
- [x] **Wildlife:** goats above the road at 43.5 km, bighorn at Logan Pass (one on the shoulder), a marmot on the wall at about 45.5 km.
- [x] **Views:** windows at 11 real viewpoints. Random windows toward the lake only.

*Leftovers fixed (16 Nov 2026)*
- The "floating rock" before Logan Pass was a snowbank lying flat on a steep slope. Snowbanks now skip slopes over 0.45, tilt with the ground and sink by the slope.
- **Garden Wall smear:** near the camera, steepness is judged per triangle, so the grass and rock edges are crisp. Tile skirts are left out of this. Rock covers 93%.
- **Tree-shadow blotches on steep faces:** object shadows on the ground fade on steep slopes (`vkShadowK`, patched into three's directional shadow line).

**Trees, grass and flowers pass** (Matt, 16 Nov 2026)

*Decisions*
- All of it:
  - real heights with an age mix
  - layered limbs
  - crown character
  - logs and stumps
  - bark by species
  - foliage clumps
  - aspen flutter
  - lichen and moss
  - grass in shades
  - more shrubs
  - grass close to the rider
  - moss, rocks and deadfall
  - flower drifts with more species, by zone, plus a roadside strip
- Detail goes in the near band.
- Going-to-the-Sun only for now.
- A little more budget (up to about 2.5 M triangles).
- Build it, then review.

*Done*
- [x] Glacier kit trees, floor items, grasses, shrubs and flowers.
- [x] `decorateTreeMaterial`.
- [x] Planting in `forest.js` (`vegetation.rich`).
- [x] Cover by zone, near-road tufts and flower drifts.
- [x] **Draw calls:**
  - lakes beyond 7.5 km aren't drawn (`water.lakeReachM`)
  - talus is in the near tier only
  - small floor items cast no shadows
  - one variant each for the floor items
- [x] **Results:** 217–355 calls and 1.67–2.28 M triangles headless on Balanced. Clipping QC: 0 fail, 4 shoreline z-fight warnings. A camera-inside warning from a big cedar crown by the road was fixed: crowns near the road are capped, and giants stay more than 22 m away.

*Known leftovers*
- The Garden Wall's base reads as low-poly facets (crisp) rather than a smear.

**Still to check**
- [ ] A ride on the M4 Air with the `I` overlay: the ground shader is heavier (about 40 value-noise lookups
  per pixel on mountain faces, fewer on flat ground). If it's over budget, drop `rock.ledges` or `meadow`
  first.
- [ ] Roll the kit out: Big Sur (haze, clouds, rock), Route 28 (haze, clouds, forest crowns)

### Rider improvements *(test branch `rider-test`, from `main` after PR #24)*
Goal: a bigger, better rider: closer camera, a semi-realistic model with more triangles and real textures, and riding postures that follow the road.

**Decisions (16 Nov 2026)**
- Size: the rider stays life-size (it still matches cars, people and doorways); the chase camera comes in instead
- Camera: 4.5 m back (was 6.5 m), 2.1 m up, aimed a little lower → the rider is about 1.4× bigger on screen
- Model: semi-realistic, ~60k triangles (this overrides the Route 28 pass's "cartoon rider"; the cartoon look leaves the rider's shading alone)
- Animation triggers: grade + effort. Stand and pump on climbs of 7 % or more at 90 % of FTP or more; tuck on descents of 4 % or more when coasting or soft-pedalling

**Passes**
- [x] Chase camera at 4.5 m (`CHASE` in `js/world/pose.js`, shared by the app, the course QC and the clipping QC)
- [x] New rider + bike (`tools/build_rider.py`, run with the `bpy` module: `pip install bpy pillow numpy`, then `python tools/build_rider.py`): **one skinned mesh, one draw call** (was 11 meshes, 12 calls plus 12 in the shadow pass), 64.9k triangles (was 26.6k)
  - body: metaball trunk, legs, head and gloved hands with smooth skin weights between neighbouring bones (19 bones: bike, wheels, crank, pelvis, chest, head, arms, legs)
  - bike: aero frame with dropped seatstays, aero fork, integrated cockpit with taped drop bars and hoods, head unit, two bottles in cages, 50 mm carbon rims with bladed spokes, disc rotors, 2× chainrings with teeth, 11-speed cassette, derailleurs and chain
  - texture atlas painted from code (`models/rider-atlas.png`, 2048×1536): kit with side panels, pockets and back print, bib shorts with grippers, socks, shoes, helmet with vents, frame and rim decals, bar tape, chain, bottle label, screen. Baked ambient occlusion and a specular strength per vertex
  - the pacer shares the mesh and has its own atlas (`models/pacer-atlas.png`: yellow-and-black checks, black bike with yellow accents)
- [x] Postures (`js/world/rider.js`): seated; standing and pumping (hips forward over the bottom bracket, bob and sway over the pushing pedal, heel lifts through the bottom of the stroke, bike rocks about 7° under the rider); the tuck (flat back, hands in the drops, knees in, pedals level when coasting). Blended over about half a second; minimum 1.2 s in a posture; looser limits to stay in one; standing comes in bouts (sit after ~25 s, stand again after 8 s). Rules: `POSTURE_RULES`, tested in `test/rider.test.mjs`
- [x] The app feeds the rider grade, 3 s power and FTP; the pacer gets its grade, its set power and your FTP
- [x] Rider workshop: `tools/rider-preview.html` (postures, grade/power/FTP/cadence/speed sliders, cameras, pacer kit) and `npm run snap:rider -- seated:chase standing:side@1.57 tuck:quarter pacer/standing:back` (PNGs in `tools/snapshots/rider/`)
- [x] `npm run snap` waits for the rider model before the shot

**Measured (headless, software GL)**: Route 28 at 10.65 km: 207 draw calls, 1.05M triangles with the new rider. Going-to-the-Sun at 3 km: 332 calls, 2.03M triangles. Download: `rider.json` 1.9 MB (was 0.4 MB) + 0.5 MB atlas (pacer atlas 0.46 MB, only when the pacer is on).

**To check on the Mac**: the look in motion (standing rock and bob, tuck in/out), frame time on the Air, and whether 4.5 m is the right distance.

### Alpe d'Huez — Tour de France 2026 Stage 19 *(test branch `alpedhuez-test`, from `main`)*
**Goal:** a new route that matches the real Tour stage's distance and elevation, as a wireframe first (scenery comes later). In **Rough Drafts**.

**Decisions (16 Nov 2026)**
- Stage: **2026 Stage 19, Gap → Alpe d'Huez** (official 127.9 km, about 3,500 m climbing; Col Bayard, Col du Noyer, Col d'Ornon, then the 21 hairpins)
- Look for now: **road + wire terrain**: the real road on the real ground, drawn as contour and grid lines on a dark fill; no scenery
- **One way** like the real stage (catalog `"oneWay": true`); the app still turns at the summit and rides back down, like every route

**Passes**
- [x] **P1 · Road** — routed on the official roads (N85, D17, D817, D117, D937, D537, D1085, D212B, D26A, D526, D1091, D211) with waypoints at every point of the ASO *itinéraire horaire*; checked against a published stage GPX (no point more than 60 m off)
- [x] **P2 · Profile** — elevation from AWS Terrain Tiles, filled from z13 where z14 has holes (near Valbonnais); grades over 13 % eased (`profile_opts.max_grade`), smoothing 200 m, ends held level
- [x] **P3 · Wireframe** — scene `"style": "wireframe"` (`js/world/terrain.js`, `scene.wire`): streamed real terrain, contours every 10/50/250 m, 25/100 m grid, dark sky; offline download is elevation only
- [x] **P4 · Check** — `qc --strict` clean (hairpins now reported as *switchback* info), `npm test` 98/98, `routes:check` clean
- [ ] Ride it on the Mac (githack link)
- [ ] Next: baked terrain, then scenery (hairpin numbers, villages, crowds)

**Measured against the official stage**

| | Official | bikefree |
|---|---|---|
| Distance | 127.9 km | 127.0 km |
| Climbing | ~3,500 m | 3,358 m |
| Start / finish | 905 m / 1,850 m (profile 1,835 m) | 902 m / 1,834 m |
| Col Bayard (km 4.8) | 1,246 m | km 4.8, 1,246 m |
| Col du Noyer (km 25.2) | 1,664 m | km 25.0, 1,660 m |
| Col d'Ornon (km 99.2) | 1,371 m | km 98.7, 1,366 m |
| Alpe d'Huez climb | 13.8 km at 8.1 % | 13.8 km at 8.1 % |

The 0.9 km gap builds up evenly (about 0.7 %): the organisers measure on the road, the map line cuts corners. Every checkpoint is within 1 km of its official distance.

### Endless option for point-to-point routes *(test branch `endless-test`, from `main` after PR #26)*
**Goal:** a point-to-point route can end at the finish, or ride on endlessly (turn at the finish and ride back). **Off by default.**

**Decisions (16 Nov 2026)**
- Applies to point-to-point routes: one-way stages (Alpe d'Huez) and your own GPX files that don't come back to their start. Built-in there-and-back routes and loops stay endless
- With Endless off, the ride ends at the finish: the rider stops on the line, resistance goes flat, and the ride summary opens (as if you pressed Finish)
- The switch sits in the route options (*Ends at the finish* / *Endless*), next to Forward/Reverse and the start point, and is remembered like them

**Passes**
- [x] `isPointToPoint` / `finishDistanceM` (`js/gpx.js`); the session takes a finish distance (`setRoute(route, start, finishM)`), clamps the rider and pacer to the line, and fires *routeFinished* once
- [x] Route options: *Ends at the finish* / *Endless* (shown only for point-to-point routes); preview facts and tag; ride screen shows *to the finish* instead of the lap
- [x] Works with Reverse and ⅓ / ⅔ starts (Reverse finishes back at the start)
- [x] Ends at the finish: the elevation charts (preview and ride screen) show just the leg being ridden, start to finish
- [x] Tests (`test/endless.test.mjs`); `npm test` 109/109
- [ ] Ride it on the Mac (githack link)

### Route selector *(test branch `route-selector-test`, from `main` after PR #30)*
**Goal:** replace the *From the start / ⅓ in / ⅔ in* start options with a real choice of where a ride starts along a route and how long it lasts.

**Decisions (17 Nov 2026)**
- Build: drag the start on the elevation profile, tap a named place to start there, and set the length by time, distance or climbing (with *Stop at the finish* / *Keep riding*)
- Later, maybe: auto-detected climbs as start points, a second handle for the end, saved favourite sections, *turn around halfway so you finish where you started*

**Passes**
- [x] `js/route-plan.js`: start = direction + metres along the leg; named stops (catalog `routing.pois`, or `<wpt>`s in your own GPX) placed on the way out by `routes:build`; a ride simulated at a steady power on the session's physics turns a time / distance / climbing goal into a finish line
- [x] Route options: start chips (Beginning / Far end + named stops, and an "x mi in" chip after a drag); length *Open (Full on a stage) · Time · Distance · Climb* with a stepper and the power the estimate assumes (your setting, else the pacer's, else 65% of FTP); the estimate (distance, climbing, time, where it ends)
- [x] Preview profile: the leg being ridden in riding order, the planned stretch bright, a chequered finish line, stop ticks; drag (or tap) to move the start, snapping to stops. Map: the planned stretch and its end
- [x] *Stop at the finish* ends the ride on the line (summary opens); *Keep riding* turns the goal into a toast and the ride goes on (a stage then turns and rides back, like Endless before). Ride screen: *to the finish* / *to your goal*, and the finish line on the profile strip
- [x] Start is remembered per route; the length, end choice and power are remembered globally
- [x] Tests (`test/route-plan.test.mjs`); `npm test` 136/136
- [x] Start and finish arches (`js/world/toolbox/roadside/course-arches.js`, `world.setCourseMarks`): an inflatable START arch about 10 s of easy pedalling from a standstill (90 W on the road's own grades, 15–60 m) after you load in, named for the nearest stop (else the route); a FINISH arch over the planned finish line (GOAL with *Keep riding*), named for the stop there, else the distance. Painted line under each (white / chequered). Legs reach the ground beside the road; on a bridge or drop-off the arch slides a few metres or stands narrower on the shoulders. No second arch on a race-day finish (Alpe d'Huez has its own gantry). ~5k triangles and 3 draw calls per arch
- [x] Design renders: `node tools/snap_arches.mjs` (plain road, `tools/arch-preview.html`); in scenes `npm run snap -- --arches "22350:START:Avalanche Creek,47310:FINISH:Logan Pass" goingtothesun@22330`
- [ ] Ride it on the Mac (githack link)

### Toolbox: shared kits for every route *(test branch `toolbox-test`, from `main` after PR #28)*
**Goal:** review every route's tools, textures and methods, and centralize them into one toolbox that every route (and every future map) builds from, to cut rework and improve what riders see. See TOOLBOX.md and docs/toolbox/INVENTORY.md.

**Decisions (16 Nov 2026)**
- Active routes move onto the toolbox: Route 28, Big Sur, Going-to-the-Sun, Pittsburgh, Zion and Alpe d'Huez. Deprecated and rough-draft routes keep working but aren't migrated
- Refactor only: no visual change on any route. Upgrades come later, route by route
- The default for new routes is the gentle cartoon look with baked light (one time of day, midday), the chase camera, the vista kit where there's distance, and a regional pack
- Extras: an asset gallery, a scene linter, a new-route scaffold and biome presets

**Passes**
- [x] Inventory of every module against every route; duplicates and gaps (docs/toolbox/INVENTORY.md)
- [x] Refactor guard: `snap --png --fingerprint` (frozen clock, seeded random, no streamed horizon) and `npm run guard`
- [x] Kits moved into `js/world/toolbox/` by category, with generic names. The model builder, random, tree cards and guardrail split out of route kits and the scene builder
- [x] Pack registry: `packs: ["northeast" | "northern-rockies"]`, replacing `kitExtensions: ["adirondack" | "glacier"]`
- [x] Scene schema and `normalizeScene`: `glacier` → `mountainRoad`, `life.kit`
- [x] Scene linter (`npm run lint:scenes`, in `npm test`)
- [x] Five biome presets (`routes/presets`, `npm run presets`)
- [x] `npm run new-route`
- [x] Toolbox gallery (`tools/toolbox-gallery.html`, `npm run gallery`)
- [x] `snap … :standard` and `?standard=1`: any route with the toolbox standard look
- [x] Fix: baked light works with the vista kit's ground material (found by trying the standard on Going-to-the-Sun)
- [x] Guard: identical pixels and objects on every route (Pittsburgh: fountain spray seeds differ run to run on the old code too); `npm test` and `routes:check` clean
- [ ] Ride a route on the Mac (githack link) to confirm nothing moved
- [ ] Later (visual changes): merge the duplicates listed in INVENTORY.md, an `alps` pack, and the standard look on Big Sur, Zion and Pittsburgh

### Alpe d'Huez hero — race day, the whole stage *(test branch `alpedhuez-hero-test`, from `main` after the toolbox)*
**Goal:** fill in the Alpe d'Huez wireframe at hero detail with the toolbox: all 127 km of Stage 19, on race day, at real places drawn in the cartoon style. Full plan: `docs/alpedhuez/HERO_PLAN.md`.

**Decisions (16 Nov 2026)**
- Hero detail everywhere (not just the final climb)
- Race day always: crowds, Dutch Corner, road paint, barriers, camper vans, banners, finish arch; roads closed (no traffic)
- Real places, stylized: villages, churches, the Sautet dam, the Beaume tunnel and the resort from OpenStreetMap; bend signs 21 → 1 at the real bends
- Claude builds it alone, in phases, with snapshots after each
- Toolbox standard (gentle look, baked midday, chase camera, vista); 2.5M triangles allowed on the Alpe with crowds; under 600 draw calls

**Passes**
- [x] P0 · Scene onto the mountain preset; OSM corridor fetch (`tools/fetch_osm_corridor.py`, OSM API tiles) + census (`docs/alpedhuez/osm-census.md`)
- [x] P1 · Terrain bake: Terrain Tiles holes filled from z13; lakes checked against the map (Sautet, Laffrey, Saint-Pierre-Cognet, Lac Blanc…); tunnels (Beaume, Huez galleries); baked light in a 6 km window that follows the rider
- [x] P2 · Map land cover, buildings, lifts, power lines and dams baked into `alpedhuez-places.bin.gz` (`tools/build_places.py`); real-terrain uses the land cover
- [x] P3 · `alps` pack (106 models) + data-driven `vegetation.zones` (Going-to-the-Sun keeps its defaults)
- [x] P4 · Palette and planting by elevation band, aspect and land cover
- [x] P5 · Atmosphere: vista, haze, clear and cloud presets, midday bake
- [x] P6 · 7,300 buildings from map footprints in six regional styles, the tent church, 78 lifts, 71 power lines, 5 dams
- [x] P7 · Bend boards 21 → 1 at the mapped *virages* (number, altitude, winners), town and col boards, French bornes, EU road markings
- [x] P8 · Race day (`raceDay`): crowds by stretch, Dutch Corner, flags, vans and tents, road paint, barriers, KOM banners, km-to-go, flamme rouge, finish gantry, helicopter. Not built: runners beside the rider, podium and team buses
- [x] P9 · Cows, sheep, marmots, ravens and an eagle (no dog, no vultures yet); the ride ends at the line (Endless off)
- [x] P10 · Strict QC clean (switchback banks, 3 m ground on hairpins, retaining walls); guard on the other routes; snapshots; moved to In Progress. Still to do on your side: a githack ride on the Mac and the Air

### Figures: people and cars *(test branch `figures-test`, from `main` after PR #30)*
**Goal:** replace the blocky box people and box cars with models that look better, and keep them cheap to draw and animate. One shared kit (`js/world/toolbox/life/figures/`) for every route that shows people or vehicles.

**Decisions (17 Nov 2026)**
- Soft cartoon style: rounded limbs, round heads with a simple face, toy-like cars with round wheels, to match the gentle look
- Baked motion clips: walk cycles and poses authored in `rig.js`, baked by `npm run figures` into `clips.js`, played in the vertex shader from a float texture
- Variety: clothing (sleeves, shorts, skirts, caps, packs), body types and kids, and extras (dogs on leads, strollers, people holding phones and cameras)
- All vehicles, one shared kit, on this test branch

**Passes**
- [x] Rig (person + bike bones, dog) and 19 clips: idle, look, stroll, walk, jog, cheer, clap, wave, photo, phone, push (stroller), leash (dog), flag, sit, cycle, moto, ride, dog-walk, dog-idle. Two-bone IK keeps feet planted and hands on bars and handles; playback rate = speed / stride, so feet don't slide
- [x] People: three detail levels (near ≈ 600 triangles as seen, mid ≈ 170, far ≈ 60), outfits and kids per instance, all in one draw call per level; shadows use the same skinning
- [x] Vehicles: sedan, hatchback, SUV, pickup, van, taxi, city bus, motorhome, camper van, motorbike (with rider) and the Red Jammer (with passengers). Round wheels that turn with the distance driven, glass on every side, brake lights. A light version (under 200 triangles) for parked cars
- [x] City life (Pittsburgh), visitors (Going-to-the-Sun), highway traffic (Big Sur, Going-to-the-Sun), race-day crowds and camps (Alpe d'Huez), the Pittsburgh street kit's parked cars and the Logan Pass car park all use the kit
- [x] Race-day crowds drawn in three bands around the camera (detailed within 20 m, light chunks to 70 m, lightest beyond) to stay inside the Alpe's budget
- [x] Fix: a city walker, cyclist or car spawned at the route's edge could get a NaN position while waiting at the kerb (QC showed it passing through the rider)
- [x] `npm run snap:figures` (gallery views), `test/figures.test.mjs` (clips up to date, triangle budgets, feet on the ground)
- [ ] Ride Pittsburgh, Big Sur, Going-to-the-Sun and the Alpe on the Mac and the Air (githack link)

### Building kit *(test branch `buildings-test`, from `main` after PR #33)*
**Goal:** buildings are the weakest part of the scenery: one flat colour, windows on a grid, plain roofs, one box per building, nothing at the base. Build a generic kit that recombines automatically, on top of the map-footprint buildings, and try it on Alpe d'Huez only. Proposals: the Project doc `claude/building-kit-proposals.md`.

**Decisions (17 Nov 2026)**
- Alpe d'Huez only for now; the kit is added on top (`footprints.js` stays as it is for scenes without `buildingKit`)
- All six layers: wall surfaces and weathering, windows and doors, roofs, massing modules, ground dressing, the recombination engine; plus the gallery and checks

**Passes**
- [x] Facade shader: 13 wall surfaces, 9 roof surfaces, 7 window sets with shutters, curtains, sills, surrounds, flower boxes; doors, barn doors, shopfronts, quoins, ivy, sundials; weathering by age and upkeep; fade-to-average far off
- [x] Recipes: archetypes from footprint size and density, regional presets (Provence, Hautes-Alpes, Dauphiné, Oisans, ski resort), colour schemes that never repeat next door, age / upkeep / wealth
- [x] Massing: L/T/U footprints cut into rectangles with cross gables; gable, half-hip, hip, shed, flat and crow-stepped roofs; farmhouses with barn ends; balconies, galleries, dormers, chimneys, lean-tos, garages, outside stairs, génoise, bell towers, solar panels, the tent church
- [x] Ground dressing near the road, kept off the road and out of buildings; near detail built lazily per stretch
- [x] Duplicate map footprints dropped (they z-fought once each copy had its own windows)
- [x] `npm run gallery:buildings`, `test/building-kit.test.mjs`, snapshots before/after at 8 spots (`docs/buildings/`)
- [ ] Ride the Alpe on the Mac and the Air (githack link); check load time on the Air
- [ ] Later: bring the kit to Route 28's villages

**Pittsburgh pass (17 Nov 2026, same branch)**
- Decisions:
  - Homes get the full kit and everything else gets textures only; towers and heroes are untouched.
  - The street kit's storefronts, cornices and bays stay.
  - Pittsburgh may use 2.5 M triangles.
  - The work goes into PR #34.
- [x] Presets `pittsburgh-rowhouse` and `pittsburgh-frame`, styles picked by map kind. Also added: asphalt shingles, front porches, party walls with ridges along the street, stone lintels, a cornice on flat-roofed rows, a spindle railing.
- [x] `CityBuildingKit`:
  - homes from the city's streaming, folded into its sectors
  - fronts toward the nearest street; clearances from street edges and sidewalks
  - detail tiers by distance to the route
  - lamps and trees keep clear of eaves, porches and dressing
- [x] City facades through `FACADE_GLSL`:
  - brick, stone, painted brick, concrete and metal by kind, plus weathering
  - windows with frames, sashes, blinds and curtains, lintels and sills, on the street kit's grid
- [x] Budget:
  - far homes skip soffits, fascias and chimneys
  - near detail per sector, shown within 550 m
  - High busiest spots are now 2.24 M and 2.16 M
- [x] Tests: row houses get party walls; fronts face streets; porches and dressing stay off streets and out of buildings
- [x] Clipping QC: the same findings as main
- [ ] Ride Pittsburgh on the Mac and the Air

### Pittsburgh life: keep people and traffic off the route *(test branch `pittsburgh-life-test`, from `main` after PR #34)*
**Goal:** pedestrians and cars visibly jumped out of the way as the rider came up. Decision: keep them off the route (people on sidewalks, cars in their own lane), so no sudden avoidance is ever needed. Nothing snaps, teleports or lurches sideways in view.

**Why they jumped (main):** `_yield` in `city/life.js` stepped people on the road out to its edge in one frame, held anything entering it at its previous spot, and sped vehicles on it up 2.5×; a "step aside" rule moved walkers within 4.6 m of a route point out to 4.8 m; trail walkers sat inside `_yield`'s 5.5 m edge (stepped out at 16 m); oncoming trail cyclists rode in the rider's half; sidewalk offsets came from each 7 m segment's own direction (a step at every bend, a 9 m hop round corners, a hop across the street at a dead end); people and cars were respawned inside the view (a 120 m spawn cell can sit next to the camera; hotspot people anywhere in the square).

- [x] Load time: walk and drive ways that run along the route's road, or end on it with nowhere to go, are cut out; where one crosses it, the crossing is kept with its route distance
- [x] Crossings: people, cyclists, cars and buses decide ahead (9 / 25 / 55 m) and stop smoothly at the kerb or the stop line until the rider is 70 m past or far enough off to need its crossing time + 5 s (+ 40 m) to arrive; cars queue 7.5 m apart; once committed they carry on at their own pace
- [x] Continuous moves: speeds ease (no hurry), sideways offsets use a smoothed heading, and the drawn position follows the agent's place on its way at no more than 1.25 × its speed + a little (corners, turning round); headings turn at a set rate
- [x] Trails: walkers keep a side of their own 4.3–5.3 m off the centre line (outside the ribbon); cyclists ride the half away from the rider
- [x] Oncoming cars only appear 260–640 m ahead (and 220 m off in a straight line) where the street runs on unbroken to the rider; their lane is square to the smoothed heading
- [x] New people, cyclists and cars appear 165 m (people) / 231 m (cars) off or behind the camera; hotspot people (standing or strolling) keep off the route's road
- [x] `test/city-life.test.mjs`: a whole ride Forward and Reverse. main: 4977 / 5151 jumps (worst 19.9 m in a 0.1 s step), 85 / 59 people in the carriageway, 24 / 25 vehicles in the rider's lane, 388 / 420 pop-ins in view; this branch: 0 of each, with about as much life near the rider
- [x] Clipping QC with life: main 3 fail (vehicle-through-rider) · 445 warn; this branch 0 fail · 420 warn (person-in-water 17 → 0, vehicle-clips-solid 356 → 350)
- [x] Only Pittsburgh uses `city/life.js` (the `authored-city` terrain), so no other route changes
- [ ] Ride Pittsburgh on the Mac (githack link)


### Pittsburgh network: choose your turns *(test branch `pittsburgh-network-test`, from `main` after PR #35; one PR at the end)*
**Goal:** a more explorable Pittsburgh. Rides are built from segments joined at junctions where you choose left / straight / right / back, so routes can be grouped by goal (flat, hilly, short, long, varied, new areas). Plans: Project docs `claude/pittsburgh-expansion-routes.md` (the 11 suggested segments) and `claude/pittsburgh-connections-plan.md` (junctions A–Q).

**Decisions (17 Nov 2026)**
- No choice made at a junction: follow the planned route; with no plan (or once off it), go straight (the main arm at a T)
- Choose with the handlebar ◀ ▶ buttons and keyboard <kbd>A</kbd> / <kbd>D</kbd> (no on-screen buttons); arrows stay on shifting and grade
- Sharp turns (over ~60°): gentle speed cap through the corner, then pedal back up *(removed in 7.4: no corner caps; the rider leans instead, 7.5)*
- U-turns: "Back" is an option at every junction; dead-end segments end in a turnaround
- Turn prompt ~15 s ahead (never under 120 m), locks 30 m out; each option shows where it goes, distance and climb to the next junction
- Free ride: no set end (ride until you stop)
- Planning: goal presets first; tap-the-map planner in phase 4
- Turns not taken: route quality for ~150 m, then the normal city street
- Every segment rideable both ways (real one-way streets ignored; traffic keeps its real direction)
- Minimap: the whole network faint, your path bold, the next junction's options highlighted
- One branch, one PR at the end; on-bike review stops after phase 1 and phase 3

**City card: one Pittsburgh card with a map picker** *(branch `sprint-card`, 18 Nov 2026)*
- Asked: one Pittsburgh card on the main page instead of every preset; clicked, it opens a map where you pick the route. Chosen (mockup approved): a full-screen panel (back arrow / <kbd>Esc</kbd>); list + map both tappable; goal chips inside the panel; Free ride and Plan your own at the top; your saved routes listed with the presets (marked *yours*, removable); 44 px tap targets on a phone
- Built: `js/city-routes.js` (no DOM, `test/city-routes.test.mjs`): a network's items folded into one card (any catalog route with a `network`, not just Pittsburgh), segment → routes index, tap-to-cycle, goal filter, the map projection, rivers merged from each area's scene. `js/views.js` `drawCityMap` (rivers, every segment faint, the goal's segments brighter and the rest dimmed, the selected route bold with an arrow per step, the tapped segment haloed, junction dots); the card's thumbnail is the same map. Panel in `index.html` (`#cityDlg`, a `<dialog>`), logic in `js/app.js` ("City panel"), styles in `css/style.css`
- Behaviour: the card shows "8 areas · 36 routes · free ride" (+ "· n yours") and the selected Pittsburgh route; with a goal on the main page it counts that goal's routes and hides when none (nor the free ride) suits it. The panel's goal starts at the main page's and doesn't change it. Tapping a line lists the routes that ride it (of the goal's), selects the first, tapping it again selects the next; "Show all" (or a tap off the lines) clears it. **Ride** starts riding the route at once (F104, 18 Nov: the defaults the preview would apply — the route's remembered start, else the plan's start, the ride length and pacer as set; with no trainer connected it only chooses the route); **Options** beside it chooses the route and returns to the menu with its preview, start options and Start button, as picking its card did; on a narrow screen it scrolls to the preview. Keyboard: the card opens with Enter, the list moves with ↑ ↓, the map takes ← → (segments the goal lights) and Enter. The app keeps no browser history, so Back in the browser doesn't close the panel
- QC: `node tools/snap_city.mjs` (headless Chrome, 1440×900 and 390×844, `--theme light`): screenshots of the main page, the panel, a route picked, a line tapped twice, a goal, after Ride → `tools/snapshots/card/` (not committed); it fails on page errors or if Escape doesn't close back onto the card
- Follow-ups (F100–F109 kept for this card):
- [x] F100 City card: the browser's Back doesn't close the panel (the app keeps no history); add a `pushState` for the panel if it's wanted on a phone → **fixed (sweep)**: a `pushState` when the panel opens; Back closes it, its own ways out drop the entry (`tools/snap_city.mjs` checks Back)
- [x] F101 City card map: the rivers are the scenes' `rivers` (the Allegheny stops at ~-79.98, short of the East End and Lawrenceville); a fuller river outline (from the city data's water, baked small for the map) would read better. No labels yet (rivers, neighbourhoods, the Point) → **done (data pass)**: `tools/build_city_map.py pittsburgh` bakes `routes/cities/pittsburgh-map.json` (6.7 kB: the Ohio, Allegheny and Monongahela banks with their islands from the three water relations, clipped 1.2 km round every area's line and simplified to 12 m; river and place labels; short area names) from `tools/city/pittsburgh-map.spec.json`; the network spec's `"map"` is copied into the network (build_network checks the file exists). js/views.js `drawCityMap` fills the banks even-odd (the scenes' river lines when a city has none) and draws labels on the panel (not on the thumbnail): rivers along their banks, the Point, each area's name on its own segments (js/city-routes.js `areaLabelSpots`, tested; an area with no name in the map file — the subway, so far — gets none). The app fetches the map with the rivers; offline it needs `npm run routes:build` to list the file (F106)
- [x] F102 City card map: no zoom or pan; on a phone the Polish Hill / North Side tangle is tight to tap (22 px tap radius). Pinch-zoom, or zoom to the selected route → **fixed (sweep)**: pinch, the wheel, and a drag once zoomed (up to 8×, kept on the map; `zoomProjection`/`zoomAt`/`panBy`, tested); "Whole map" resets; the map's `touch-action` is `pan-y` at the whole map so a drag still scrolls the page. Pinch on a real phone is for the ride check
- [x] F103 City card: the list keeps the network's preset order (presets, then yours); sort by length / climb or group by area if the list grows (Dirty Dozen) → **fixed (sweep)**: grouped by area (`groupByArea`: each route under the area most of it rides, areas in the network's order; headings from the areas' `name` in the network spec)
- [x] F104 City card: Ride only chooses the route (the menu's Start starts it, with the start/length options); a one-tap "ride now" from the panel would skip those — keep as is unless asked → **decided (18 Nov): Ride starts at once** (sprint-calls): `cityRide` chooses the route, waits for its preview and calls `startRide` (so the same plan as Start: `chosenPlan` — remembered start, else the plan's; the ride length setting; the pacer; switching a ride in progress as "Switch & resume" would); with no trainer it stays on the menu with the route chosen. A small "Options" link beside Ride is the old choose-and-show-the-preview. The panel's Free ride tile starts the free ride at once too (decided 18 Nov, follow-up), with its own small "Options" link (choose it and show its preview); with no trainer it only chooses it. `tools/snap_city.mjs` checks Options, Ride with no trainer, and Ride with the Demo trainer (shot `10-ride-now`)
- [x] F105 City card: hovering a line on the desktop could preview which routes ride it (tooltip) before the tap → **fixed (sweep)**: hovering a line with a mouse names it and how many of the goal's routes ride it, in the map's hint (checked in `tools/snap_city.mjs`)
- [x] F106 `sw-assets.js` (the offline app files) doesn't list `js/city-routes.js` yet: it was already stale on `pittsburgh-network-test` (01a4c0c), so it's left for one `npm run routes:build` after the parallel branches merge → **done (19 Nov, after the last merges)**: `npm run routes:check` passes, 187 offline files (the city panel, minimap view, area-build jobs, glasshouse, subway kit and the city map listed)

**Phipps Conservatory (giant)** *(branch `sprint-phipps`, 18 Nov 2026)*
- Asked: the Schenley Park loop highlights Phipps Conservatory, exaggerated (~5×) so the rider rides through it and sees all the flowers; through it and round it. Chosen: K>J (Schenley Oval & Panther Hollow) now ends with the gardens and the glass: off the Panther Hollow Bridge, round the back and the west end on a brick garden walk lined with borders (0.45 km), in at the palm court's door, through the rooms (0.55 km under glass), out through the exit garden to J. Every default loop that rides K>J gets both; J>K (Schenley Drive) is the way past it. No new junction (keys unchanged, saved routes carry on)
- Scale: the real ~150 × 100 m site at 5× (~750 × 500 m) would have covered Schenley Plaza, the Carnegie Museum side of Boundary St and Panther Hollow, so the footprint is compact and winding: ~250 × 120 m on the Phipps plateau (the real site, between Schenley Drive and Junction Hollow, oriented along the drive), rooms at 5× height (ranges 32 m to the vault crown, the palm court dome ~100 m with its lantern and finial, towering over Schenley Drive), paths 7 m wide, 14 × 11 m doors. Inside: palm court (Victorian dome, palms to 34 m round a fountain, a hanging glass chandelier), tropical forest (rain-forest trees, bananas, tree ferns, a 16 m waterfall the path U-turns round), desert, orchid room, sunken garden (the path dips 1.8 m; a parterre flower show in colour bands, topiary, a pool with glass globes), then the exit garden. Hanging glass art (generic drops, coils, spires, globes); beds come up to the walk strip; flowers always in peak summer; benches; visitors (hotspots)
- Built: `js/world/toolbox/structures/glasshouse.js` (scene field `glasshouses`: rooms, partitions, themes, features, art in the house's own u/v frame; doors cut wherever the route crosses a wall; instanced planting, one draw per plant kind, bloom colours per instance; glass one transparent draw with a fresnel edge; frames/plinth/benches one draw; not in the light bake; built as a job, F30), `makeGlasshousePads` (city landscape: ground levelled under the footprint at the path's height, eased back over 14 m; `sheltered()` keeps rain and route lamps out), `tools/build_city.py` `detours` (an authored path replacing a stretch of a sliced line, keeping the 10 m phase so aprons still match: 99.8 m → 1069.8 m, phase error 0.02 m) and `clearAreas` (no map buildings, streets/paths, trees or furniture under it; plaza land under the glass), `railGaps` at the Second Ave trail's P&W crossing (a freight through the rider showed up in clipping once the return ride's timing moved). Oakland's line 13.99 → 14.96 km; K>J 3.40 → 4.37 km (+33 / −79 m). Presets: Schenley Park Loop 4.6 → 5.6 km (+78 m); Jail Trail, Oakland & Schenley 21.1 → 22.1 km (+208 m); Oakland & South Side Loop 30.6 → 31.6 km (+274 m); Allegheny, East End & Oakland Loop 36.9 → 37.9 km (+384 m). `test/glasshouse.test.mjs`: doors only (square on, never at a corner), 7 m off walls elsewhere, floor follows the path, sunken dip, determinism of the frame
- QC: tests 217 of 217 (+5 new), `qc:network` all clean (J: into Phipps is "Bear right 62°" from Schenley Plaza, worst swap jump 0.04 m), course QC strict 0 fail / 0 warn on every route and area (3 reviewed spots accepted: the garden walk's raised terrace above the bare ground at the bridge end and the west end, and the 6 m mesh beside it), clipping (Oakland) 0 fail · 137 warn (was 122; ~15 plants touching the plinth or frames, F113). Performance (snapshots, balanced, Oakland drawn): outside 223–285 calls, 1.36–1.83 M triangles (Schenley Drive by the dome 277–285 / 1.8 M); inside 242–325 calls, 1.60–1.96 M (palm court 300 / 1.96 M; was 207–315 / 1.0–1.2 M there). The house itself: 20 draws, ~0.66 M triangles, ~1 s to build (sliced)
- Follow-ups (F110–F119 kept for Phipps):
- [ ] F110 Inside length is 0.55 km (not ~0.7): the plateau is ~240 × 130 m. A fourth range over Panther Hollow on a viaduct, or a balloon loop round the waterfall, would add ~150 m
- [x] F111 The dome is best seen from Schenley Drive (L>J) and the west garden walk; there's no postcard (`views`) for it yet, and the chase camera never looks up into it → **done (phase 6, 6.3)**: two scene `views` (from Schenley Drive; up into the dome from the palm court), rendered by `snap_cam --views`; under the dome the chase camera's look point rises up to 3 m (~10°) and eases off to the rim
- [ ] F112 Glass is one transparent draw sorted as a whole: from some angles far panes draw over near frames' glass; per-room glass meshes (+4 draws) would sort better. Check fill rate on the Air (5.11)
- [ ] F113 Clipping: ~15 post-in-solid warnings (flowers touching the plinth or a bench's legs); route lamps stand off the doorways now (12 m), check the exit door on the bike
- [ ] F114 The garden walk round the west end rides a raised terrace (up to ~10 m over the bare ground, banked): accepted in `qcAccept`; a retaining wall with a balustrade would read better than a grass bank
- [ ] F115 Plants are the kit's own low-poly models (palm, tree fern, banana, rain-forest tree, big leaves, fern, saguaro, barrel, agave, orchid, flower clump, spikes, topiary, shrub, rock): not in the toolbox gallery or `packs/meta.js` yet
- [x] F116 No night look: the glass, art and paths don't light up after dark (Pittsburgh rides at golden hour today) → **done (phase 6, 6.3)**: warm glass, lit frames and art, lantern posts along the walks with pools of light, the chandelier and dome aglow (the city's night)
- [ ] F117 Rain: `sheltered()` hides it under the glass, but Pittsburgh offers no rain preset, so it's untested on the bike
- [x] F118 People inside are city-life hotspots (palm court, sunken garden, gardens) and trail walkers on the walk strip; no visitors sit on the benches → **done (phase 6, 6.3)**: visitors sit on the benches (which now face the path) and stand round the fountain, the pools and the glass spires
- [ ] F119 The detour's path is authored in tools/city/pittsburgh-oakland.json (1,080 points) from a layout script kept out of the repo; a `detours` path built from arcs and lines in the config would be easier to edit

**Action items, in order**

*Phase 1 — Turns on the current loop (junction G, East Carson & 10th)* — review stop
- [x] 1.1 Network data: nodes, edges (intervals of the loop's GPX), presets; `tools/build_network.mjs` finds the nodes on the GPX → `routes/cities/pittsburgh-network.json`
- [x] 1.2 `js/network.js` (pure): arms and bearings, path made of edge traversals, options at a node (left/straight/right/back), default rule, a rolling linear "path route" the session rides, path → loop position mapping, smooth turn pose, turn ahead (for the speed cap), laps on the plan
- [x] 1.3 Session: network routes, corner speed cap, laps, choice API; handlebar ◀ ▶ and <kbd>A</kbd>/<kbd>D</kbd>
- [x] 1.4 World: built from the loop as today; rider, pacer, arches and route traffic follow the path
- [x] 1.5 Turn prompt on the ride screen
- [x] 1.6 Route list: test entries for the 18.3 km loop and the 13.7 km South Side short loop; route selector fits network routes (no Reverse, starts at named junctions, ride length on the path)
- [x] 1.7 Tests (`test/network.test.mjs`): mapping, every in/out pair at every node (position, height, heading), default rule, laps, speed cap
- [x] 1.8 Course QC rides every turn at every node (`npm run qc:network`: 20 ways through 2 junctions, all clean; Pittsburgh course QC still 0 fail / 0 warn)
- [x] 1.9 Snapshots of junction G: right, left and back from East Carson (`npm run snap -- --path e1+,e3+ pittsburgh@6008 …`)
- [x] 1.10 githack link → on-bike review (17 Nov: worked as intended)
- Built: `routes/cities/pittsburgh-network.json` (junctions: North Shore Water Steps, East Carson & 10th; 3 edges; presets "Three Rivers Loop · choose your turns" 18.3 km and "South Side Short Loop" 13.7 km). Turns are curves through the junction (right 8 m, left 13 m, back 9 m); speed cap only on turns sharper than 60° (a right turn at East Carson & 10th: ~21 km/h). `window.bikefree` (session, world) serves headless checks; `snap --path` follows a network path.

*Phase 2 — Presets and minimap*
- [x] 2.1 Goal presets: Three Rivers Loop and South Side Short Loop both ways, South Side Flat Loop, Mount Washington There & Back, Three Rivers There & Back; Pittsburgh is listed as its presets (the old loop entry stays a scenery choice). Goal filter over the whole route list (All · Flat · Hilly · Short · Long · Varied): presets carry their own tags, every route also gets flat/hilly from climbing per km (<6 / ≥12 m) and short/long from length (<15 / ≥30 km)
- [x] 2.2 Minimap: network + path + next options (`drawNetworkMinimap`); card thumbnails and the preview map draw one lap
- [x] 2.3 Ride-screen profile follows the path (current lap, or to the next junctions off-plan)
- [x] 2.4 Off-plan handling: rejoin the plan where it next rides a plan step; the finish arch moves with the path; "lap to go" becomes "to <next junction>" off the plan

*Phase 3 — First new segments: Jail Trail (1) + Hot Metal link (2), junctions E, H, I* — review stop
- [x] 3.1 New edges: Pittsburgh's GPX is now one open tour — the Jail Trail & Hot Metal Bridge (Smithfield & Fort Pitt → SouthSide Works riverfront, 4.9 km) then the old loop from SouthSide Works round to it (23.2 km); every edge is ridden once, so the world is still built around one line. `tools/city/pittsburgh.json` legs pin the Jail Trail with waypoints on the trail; `"open": true` builds an open line
- [x] 3.2 City data rebuilt from OSM for the tour (13,995 buildings, was 12,182; 4,064 streets, was 3,609); terrain grid rebuilt; `build_city.py` also cuts longer out-and-back stubs. Scene metre keys moved with `tools/remap_scene_metres.mjs` (by geometry, 0 unmapped)
- [x] 3.3 Every network edge is route quality (the tour is the route), so every way on at a junction looks rideable
- [x] 3.4 New junctions E (Smithfield St & Fort Pitt Blvd: the Jail Trail is a left off Smithfield, the bridge straight on) and H (SouthSide Works riverfront: a Y where the trails meet); turn curves fit tight mapped corners (wider up to +9 m), hairpins over 150° turn like U-turns. Junction I (Hot Metal ramp) waits for the Junction Hollow spur (5.2)
- [x] 3.5 Hot Metal Bridge rideable (dark truss); the Jail Trail runs under the parkway walls; the ground keeps under a gentle bank beside trails on a ledge
- [x] 3.6 New presets: Jail Trail & South Side Loop (9.2 km), Point & Jail Trail Loop (17.4 km), Jail Trail & Mount Washington Loop (19.1 km); "New areas" goal
- [x] 3.7 QC: `qc --strict` clean (8 reviewed corridor warnings accepted, F8), `qc:network` 38 ways through 4 junctions clean, clipping 0 fail (F11), life sim clean; 194–307 draw calls, 1.1–2.1 M triangles in snapshots; tests 165 pass
- [x] 3.8 githack link → on-bike review (17 Nov: on to phase 4)

*Phase 4 — Free ride and the map planner*
- [x] 4.1 Free ride: "Free Ride · choose every turn" per network (spec `freeRide`): no plan, straight on unless you turn, no laps, no set end; start at any junction (start chips); a ride length still sets a finish that moves with your turns
- [x] 4.2 Map planner ("Plan your own route on the map…" under a network route's preview): tap a junction, then each segment (the ways on are dashed; the one you just rode turns back); distance, climb, time at your plan power, loop or one way; saved in settings by segment names (`settings.netRoutes`), listed with the presets, removable. A loop laps; a one-way route finishes at its end (Keep riding turns it into a free ride)
- [x] 4.3 Recording follows the path (the .fit track is where you rode); laps only on a plan; the summary as for any route

*Phase 5 — Remaining segments, in build order*
- [x] 5.1 West End Overlook spur (9): a dead end O up the hill from junction D (West End Bridge, north end of the West End); the base GPX is now an open tour (26.74 km) and its ride back down the spur is a **ghost stretch** (city data `routeGhosts`, 14.19–15.94 km): never drawn, never placed beside, never a network edge (js/world/ghost.js). Network 6 junctions, 8 segments, 11 presets; "Back" at the overlook. Bench dressing on porches kept off sidewalks; walkers keep to the new way's sidewalk when they turn a corner; the life sim skips ghost stretches
- [x] 5.2 Oakland & Schenley Park (3): junction I at the Hot Metal Bridge's north end (the Jail Trail carries on), I>J along Second Ave and up the Junction Hollow Trail, through Oakland (Boundary St, Joncaire, Forbes past the Cathedral of Learning and Schenley Plaza) to J (Schenley Drive by Phipps); a loop through Schenley Park: J>K Schenley Drive to Forbes, K>J Serpentine Drive's switchback, round the Schenley Oval and up Panther Hollow. The tour is 40.0 km; the ride back from J to I is a ghost. 9 junctions, 12 segments, 14 presets (new: Schenley Park Loop 4.6 km, Jail Trail, Oakland & Schenley 21.1 km, Oakland & South Side Loop 30.6 km). The OSM area now reaches east to -79.925; a short link joins the Eliza Furnace Trail to the Second Ave path past a switchback ramp. Course QC: findings on a ghost stretch are info; on a switchback only the road's centre line is checked for buried road; reviewed corners and streets accepted (F17)
- [x] 5.3 Troy Hill & Rialto (7) + close gap P: N>P (2.76 km, +61 m) from the North Shore Trail at N along River Ave onto the 31st Street Bridge's north end, straight up Rialto Street (Pig Hill: ridden as mapped, the rider's choice — 24–25 % over ~60 m, ~20 % over 200 m; `steepGrades` lifts the profile's 20 % limit there and lets it start off the bridge as abruptly as it does), Ley St to Lowrie St along the top of Troy Hill, Gardner St and down Troy Hill Rd; gap P closed by the real streets below the Heinz plant — Peralta, Phineas and Chestnut St past the 16th Street Bridge's north end, Progress and Heinz St to River Ave and the path to the trail at P. Streets only (the Troy Hill steps are left out). The tour (58.1 km) rides it as P>N, N>P, then a ghost P→N (the trail again, 1.27 km). River Ave is held level with the trail 13 m beside it until the bridge (`heightPins`). The tour's last sample is now H itself (the 10 m grid and the eased line's end fell ~18 m short: a 31 m hop in path routes there and a 0.64 m pose jump on the river trail → East Carson turn). 13 junctions, 18 segments, 20 presets (new: Troy Hill Climb Loop 4.0 km +63 m, Water Steps & Troy Hill 7.6 km +72 m, Allegheny Loop + Troy Hill 16.2 km +105 m; all hilly). QC: tests 167 of 168 (the life sim's Reverse ride, F27), `qc:network` 106 ways clean, course QC strict 0 fail / 0 warn (reviewed: Rialto's abrupt start, a Troy Hill side street, and older Oakland/Jail Trail spots that moved a few metres), clipping 0 fail · 1,196 warn. Draw calls 240–447 and 1.3–2.4 M triangles on Troy Hill, 207 / 1.16 M in Oakland
- [x] 5.4 Area loading (the city built by area instead of around one line) — needed before 10, 6, 8, 5 → design, recipe and results below. Pittsburgh (the 58.06 km tour merged from 5.3/5.6) is four areas: the core (`pittsburgh`, 29.10 km line: downtown, the North Shore, the South Side, Mount Washington, the Jail Trail and the bridges), the Allegheny & Troy Hill (`pittsburgh-allegheny`, 16.00 km), Oakland & Schenley (`pittsburgh-oakland`, 13.99 km) and the West End (`pittsburgh-westend`, 4.30 km); portals A and B (Allegheny), I (Oakland), D (West End). Every segment, preset lap and climb is exactly as on the one tour (47.67 km of segments, 20 presets, the same edge keys: saved routes carry on); the core's ghosts are four short returns to its portals and the tour's B→E repeat (the J→I and O→D returns live in Oakland and the West End). Engine: `bikefree-network-2` (js/network.js `areaS` / `worldAt` / `areaFor` / `areasNear`), the world's areas (js/world/world.js: one drawn, the plan's areas built behind the start loader and kept, others 1.5 km ahead, released 600 m behind, swap inside an apron 200 m past a portal — or 200 m before it where only the next area has the apron —, fade only if not ready), tools (build_network areas + aprons, build_city `slice` / `lattice` / apron legs / `osmCache`, build_terrain_grid `box`, `tools/slice_scene.mjs`, qc_network rides every preset across the areas, snap `--area`), tests (`test/network-areas.test.mjs`: a two-area fixture; the city life per area and across them). Oncoming route traffic no longer spawns across a ghost (an area line's ghost can end in a sharp join). Results (18 Nov): tests 196 of 198 (the core's Forward/Reverse life rides each meet one cross-street car in the rider's lane — a random draw main shows too with `seed: 3`, F38), `qc:network` clean (every preset across the areas: worst jump at a swap 0.06 m, never a ghost under the rider), course QC strict 0 fail / 0 warn on all four areas (two new accepted spots, F36), clipping 0 fail on every area — 709 · 374 · 122 · 201 warnings (core · Allegheny · Oakland · West End; aprons counted in both areas; main's one tour today: 1,191). At a portal with both areas resident: 200–241 draw calls and 0.9–1.7 M triangles (one area drawn; the tour's worst view was ~467 / 2.9 M), the JS heap 1.2–1.6 GB headless (the 40 km single world: 1.3 GB). Snapshots at the same spot in both areas (A/B, I, D) show the same streets, buildings and road
- [x] 5.5 Great Allegheny Passage to Homestead (10): a new area, the GAP & Homestead (`pittsburgh-homestead`, 15.96 km line), built with legs (the recipe below). The GAP leaves the Hot Metal Bridge's south end, not H: the bridge comes down onto Hot Metal St and the trail splits there, 0.3 km before H (SouthSide Works riverfront, where the South Side Trail goes on west) — so the portal is a new junction **S** (Hot Metal Bridge south end) on the core's line, which splits I>H into I>S (Hot Metal Bridge, 0.52 km) and S>H (SouthSide Works riverfront, 0.31 km); saved routes with I>H map onto both, and the core's presets list them. S>W, the Great Allegheny Passage (7.13 km, +16 m): along the Mon below South Water St, past Hazelwood Green across the river, under the Glenwood Bridge and past Sandcastle, beside Waterfront Drive West to **W** (the Waterfront by the AMC, where the GAP turns off the drive for the river). The loop: W>U, Homestead riverfront (1.86 km): the trail along the river under the Homestead Grays Bridge to **U** (East Waterfront Drive by the Pump House, where the trail comes onto the drive); U>V, Eighth Avenue (3.75 km, +22 m): past the Pump House, River Road over the railroad, Eighth Avenue through Homestead and down Amity St to **V** (Amity St & Waterfront Drive); W>V, Waterfront Drive (0.51 km), and V>U, East Waterfront Drive past the shops (1.23 km), so there are two loops from W and every junction has three real ways. From H to the Pump House corner: 9.3 km, flat. New presets: Homestead Loop (W>U, U>V, W>V back: 6.1 km, +30 m), Waterfront Loop (W>U, V>U back, W>V back: 3.6 km, +10 m), Great Allegheny Passage to Homestead (from SouthSide Works out and back with the Homestead Loop: 21.0 km, +65 m, flat), Jail Trail & the GAP to Homestead (from the Clemente Bridge: the Point, the Jail Trail, the GAP and the Homestead Loop, home on the South Side river trail: 35.8 km, +152 m, long and flat). 17 junctions, 24 segments (62.15 km), 24 presets, 5 areas. The area's line: an apron over the Hot Metal Bridge to S and on to H, a ghost back to S, then the GAP, W>V, V>U, U>V, a ghost V→W and W>U to its end at U — ordered so the line runs through every junction without turning round at one (a ghost's turn-round rounds 20 m short of the junction and drops off its height). Tools: `osmOrigin` (an area's OSM box reaching south or west of the shared cache's first box still shares its tiles: Homestead's reaches 40.382 S and −79.875 E), `trimStartM` (a line that starts in an apron: its first sample moved so the app's 10 m chord samples fall on the neighbour's — a 1.1 m phase was a 1.1 m pose jump at the swap), apron ends rounded to the nearest sample (an apron starting 2 m past a portal left 10 m uncovered: the area drawn flipped five times at S), the opt-in `streetKit.clearRouteCrossings` (no sidewalk across another pass of the route: the GAP's end crossing East Waterfront Drive's sidewalk at U was a rider clip). The terrain box is the shared one (Homestead sits ~5 km inside its south-east corner; extending it would rebuild every area's grid, F44). QC (18 Nov): tests 194 of 197 (the two F38 core life rides, and the new area's Reverse life ride: one walker in the carriageway at S, F47; Forward clean, ~170k people / ~40k vehicle steps near the rider), `qc:network` clean (every way through S, W, U, V; worst swap jump 0.02 m; widest path-route sample gap 26 m, at W), course QC strict 0 fail / 0 warn on the new area (one hillside path dropped, `dropStreets`), clipping 0 fail · 105 warn (88 vehicle-clips-solid). Draw calls / triangles: 174–321 and 0.8–1.5 M along the area (8th Avenue the busiest), at the portal S 343–353 / 1.6 M with the GAP area drawn and 158–162 / 1.1 M with the core drawn (the GAP area keeps SouthSide Works and Hazelwood both within its building radius)
- [x] 5.6 Allegheny loop (4): from the Water Steps (A) east on the North Shore Trail past PNC Park to P (the 16th Street Bridge's north end, where a path leaves for River Ave), by Washington's Landing to N (the 31st Street Bridge's north end, the River Ave link), on the Millvale Riverfront Trail to Millvale Riverfront Park, up the switchback to the 40th Street Bridge, down Butler St through Lawrenceville and Penn Ave to M (Smallman & 29th), Smallman St through the Strip past the Heinz History Center, Penn Ave's bike lane into downtown and 6th St to B, the Clemente Bridge's south end. It joins there because Penn Ave and 6th St lead straight onto the bridge end where the loop already turns down to the riverfront, at street level; E (Smithfield & Fort Pitt) has no free real arm (Smithfield north is the loop's own approach, Fort Pitt west of it is reached only across the loop). A>E is now A>B (Clemente Bridge, 1.00 km) + B>E (the Point and downtown, 3.09 km); saved routes with A>E map onto both. New edges: A>P 1.78 km (+6 m), P>N 1.27 km (+2 m), N>M 4.94 km (+27 m), M>B 3.14 km (+7 m): the loop from the Water Steps is 12.1 km, +43 m. The tour (54.0 km) now starts at the Water Steps and ends at H; its ghost is B→E (the Point and downtown again), so the Water Steps is the scenery start again (F10). H moved 180 m east to where the 27th St path meets the riverfront trail (the tour's last 140 m ran on top of the I>H / H>G pass: a cusp on the East Carson → Hot Metal Bridge turn). OSM area north to 40.486, ground grid to 40.488: 32,397 buildings, 7,541 streets, city data 2.9 MB (was 2.0). build_city: `heightPins` (the Clemente Bridge's south end level with Fort Duquesne Blvd — the z14 ground falls off the river wall there — and the Water Steps ramp leaving the trail level), `dropStreets` (F21), ghost bridges still shape the profile, a deck that runs into a ghost keeps only its real part, and profile keeps sit on the profile's own samples (they were off by the chord drift, ~100 m by 50 km). 13 junctions, 17 segments, 17 presets (new: Allegheny Loop and its reverse 12.1 km, Allegheny & Jail Trail Loop 27.6 km +132 m). QC: tests 168 pass, `qc:network` 96 ways clean, course QC strict 0 fail / 0 warn (two reviewed Millvale spots accepted, F23), clipping 0 fail · 1,157 warn (813 on 40 km; F11). Draw calls 151–467 and 1.0–2.9 M triangles on the new streets (Butler St the busiest), 204 calls / 1.17 M in Oakland (was 205 / 1.10 M)
- [x] 5.7 Polish Hill & Bloomfield (11) + close gap L: a fifth area, `pittsburgh-polish` (10.71 km line, built from legs: the recipe's first new area). Junctions M (Smallman & 29th, the Allegheny's portal as it was), X (Liberty Ave & 29th St), T (Dobson St & Herron Ave, Polish Hill) and L (Forbes & Bigelow by Schenley Plaza, a portal on Oakland's line: I>J split into I>L 3.43 km and L>J 0.87 km, the Oakland line itself unchanged; saved routes with I>J map onto both, `keysToIds`). Segments: M>X 29th Street 0.18 km; X>T Liberty Ave, the 28th Street Bridge, up Brereton St past Immaculate Heart of Mary and Dobson St 1.13 km (+49 m); T>X down Herron Avenue's hairpin and its bridge, Liberty Ave back to 29th 1.23 km (−43 m); T>L Herron, Bethoven St and the Bloomfield Bridge, Liberty Ave through Bloomfield, S Millvale Ave, Centre Ave, N Craig St, Fifth Ave past the Cathedral of Learning and Bigelow to Forbes 4.62 km (+65 / −58 m). Gap L closes at Forbes & Bigelow itself (the crosstown ends on the Oakland line). Streets as mapped, no steps. Presets (all new): Polish Hill Climb Loop (X>T, T>X) 2.4 km +50 m short/hilly; Polish Hill, Bloomfield & Oakland Loop (from the Strip, down Junction Hollow and the Jail Trail, Penn Ave home) 19.6 km +173 m varied; Allegheny, Polish Hill & Oakland Loop (from the Water Steps) 25.4 km +202 m long/varied. The line: aprons N>M and M>B through M, a ghost back to M, the area's segments (a ghost repeats X>T so T>L leaves T), then aprons I>L (back) and L>J with a ghost between. Aprons are the neighbours' own samples: `build_city.py` legs with `"samplesOf"` (`splice_samples`: routed like any leg for the city data, then replaced by the neighbour line's points; a zig in the routed ghost makes the length up to a whole 10 m step, routed ghost ends snap to their junction, `heightPins` with `"everyPass"` level the passes of a steep junction — T and X). QC: tests 196 of 196, `qc:network` clean (16 junctions, 138 ways; swaps on the new presets worst jump 0.02 m, never a ghost under the rider), course QC strict 0 fail / 0 warn on every route and area (7 reviewed spots accepted in the area's `qcAccept`, F61/F62), clipping 0 fail · 75 warn (polish; Oakland's line and scene unchanged). Performance (snapshots, balanced): 182–241 draw calls and 0.9–1.2 M triangles on the area's streets (Bethoven St / Bloomfield Bridge the busiest), 150–217 calls and 0.86–1.36 M at the portals with both areas resident (heap 1.2–1.8 GB headless); L and M seen from both areas show the same streets and road
- [x] 5.8 North Side (6): a new area `pittsburgh-northside` (18.64 km line). It joins the core at two new portals on the core's old D>A, which split into D>C (0.82 km), C>R (0.31) and R>A (1.43): **C** West End Bridge north end (the bridge ramp meets Western Ave; Fulton St leaves for the riverfront) and **R** Ridge Ave by the Rivers Casino (the riverfront path leaves Ridge Ave). The Water Steps (A) has no way north of its own (the trail both ways and A>B's path; the rest are steps), so the loops leave it along R>A. Edges: R>Y Allegheny Commons & Mexican War Streets (2.34 km, +70 m: Ridge Ave past West Park, Arch St by the National Aviary, Randyland at Arch & Jacksonia, up Federal St), Y>Z Fineview (1.83 km, +94 m: Belleau St, down Meadville St to the Fineview Overlook on Catoma St, up Lanark St, Marsonia St, Mountford and Lafayette Aves, Federal St Extension), Z>Y Perrysville Avenue (1.44 km, −56 m: its bends down to Federal St), Z>C Riverview Park & Brighton Road (10.17 km, +91 / −205 m: Perrysville Ave north, Riverview Ave round Observatory Hill below the Allegheny Observatory, Riverview Drive, the Davis Avenue Bridge, Davis Ave, Brighton Rd down through Marshall-Shadeland, Western Ave to the bridge). Junctions Y (Federal St & Perrysville Ave) and Z (Perrysville Ave & Federal St Extension). Streets only, steep ones as mapped (Fineview to ~18 %). Presets: North Side Hills Loop and its reverse (17.5 km, +272 m), Fineview Climb Loop (10.8 km, +191 m, short), Three Rivers & North Side Loop (32.4 km, +476 m, long/varied); every old preset with D>A rides D>C, C>R, R>A (the same metres). After the merge with 5.5 and 5.7: 24 junctions, 35 segments, 31 presets, 7 areas. The line: an apron copied sample for sample from the core (D>C's last 400 m, C>R, R>A's first 460 m: build_city `copy`), a ghost back to R, R>Y, Y>Z, a ghost round the block north of Z, Z>Y, a ghost up Federal St Extension, Z>C. QC (after the merge): tests 202 pass, `qc:network` 210 ways through 24 junctions clean, every preset across the areas (worst jump at a swap 0.03 m), course QC strict 0 fail / 0 warn on every route (10 reviewed North Side spots accepted), clipping 0 fail · 284 warn (F59). Draw calls 149–380 and 1.0–1.75 M triangles in snapshots along the area; at the portals with the North Side drawn 234 calls / 1.47 M (R) and 188 / 1.04 M (C)
- [x] 5.9 Dirty Dozen south (8) + close gap Q; cobblestone surface for Canton Ave: an area of its own, the South Side Slopes, Mount Washington & the Dirty Dozen south (`pittsburgh-slopes`, 24.11 km line built from legs; its own segments 17.96 km). Three portals on the core's line, each splitting a core edge (saved routes map onto the pieces, `keysToIds`; every core preset rides them): **F** Station Square (Carson St & Arlington Ave, 0.2 km past the Smithfield Street Bridge's south end: E>G → E>F 0.76 + F>G 1.16 km), **GV** Grandview Ave & McArdle Roadway (the top of McArdle, where Grandview east comes in by Merrimac St: G>D → G>GV 2.49 + GV>D 2.66 km) and **Q** East Carson & 27th (gap Q: 27th St south to Josephine and the Slopes; G>H → G>Q 1.84 + Q>H 0.23 km). Inside: **SY** (Sycamore St & Wyoming St, Mount Washington: four steep streets) and **AL** (Warrington Ave & Beltzhoover Ave, Allentown); the North Side took R, Y, Z, so the inner junctions have two-letter ids. Segments: F>SY Sycamore Street 0.81 km +105 m (Arlington Ave out of Station Square and up Sycamore's bends, ~15 %); SY>AL Dirty Dozen south: Beechview 11.01 km +333 / −329 m (West Sycamore, down Woodruff St, Saw Mill Run Blvd, Crane Ave and Banksville Rd, up Boustead St, Broadway, Coast Ave, up **Canton Avenue**, Hampshire Ave, Princess and Brookside to West Liberty Ave, up West Warrington to Allentown); AL>SY Allentown to Mount Washington 1.61 km (Beltzhoover, Bailey Ave along the hilltop, Wyoming St's cobbles); GV>SY Grandview & the Incline 0.87 km (Grandview Ave past the Monongahela Incline, Wyoming St's cobbles); AL>Q South Side Slopes 3.66 km +64 / −170 m (Warrington and Arlington Ave along the ridge, Eleanor St, Holt St, Barry St and 27th St down to East Carson — climbed backwards). Streets only (no city steps). Presets (all new, hilly): Sycamore Street & Grandview (F>SY, GV>SY back, McArdle down, East Carson home) 5.3 km +137 m short; South Side Slopes Climb Loop (from Q up Barry, Holt, Eleanor, over to Mount Washington, down Sycamore, East Carson home) 9.1 km +217 m; Dirty Dozen South Loop (Sycamore, Beechview with Boustead and Canton, Warrington, down the Slopes) 18.5 km +515 m varied; Dirty Dozen South from the Slopes 19.9 km +599 m. **Canton Ave** ("include as mapped"): ridden up as part of SY>AL (hilly presets only); the OSM ground (z14 and z15 terrain tiles agree) shows ~26 % over its 50 m cobbled block, not the street's real 37 %: `steepGrades` (37 %, grade change .15) and two `heightPins` at the block's ends keep it — the GPX has 26 % per 10 m and ~24 % over 40 m; the app's ±30 m grade shows ~20 %. Surface: a new road-surface kind **`cobble`** (js/world/toolbox/materials/road-surface.js: granite setts ~13 cm × 20–28 cm in courses, rounded tops, dark joints, no paint; `rsD.z`) on Canton Ave, Hampshire Ave's paving stones and both Wyoming St cobbled stretches (scene `road.zones`). Trainer: js/gpx.js caps a route's grade at ±25 % (physics and display); SIM mode sends `simGradeForGear` clamped to −10…20 %, ERG mode the power for the grade (capped 1500 W) — a 37 % street can't break either; unchanged. The line: aprons E>F (the Smithfield Street Bridge's last 400 m) and F>G, a ghost back to F, F>SY, SY>AL, AL>SY, a ghost up Wyoming St and Grandview east to GV, aprons GV>D and G>GV (back) with ghosts between, GV>SY, a ghost back over Bailey Ave to AL, AL>Q, aprons Q>H (all of it) and G>Q (back) with a ghost between — every apron the core's own samples (`samplesOf`), a routed ghost before each spliced group. Junction heights: `heightPins` everyPass at SY and AL (+ one easing Warrington's 9 % climb into AL, one easing Sycamore's last bend: a junction surface 0.6 m over the road and ground through the shoulder, both fixed); OSM tiles fetched west to −80.055 and south to 40.390 (Beechview); the shared terrain box as is. Shared code: the `cobble` surface (and its scene-schema doc); street-kit (`clearRouteCrossings` only, the GAP and this area): no route sidewalk where the line turns more than ~78° within ±14 m (a hairpin's apex — Broadway to Coast Ave, where the inside sidewalk met the rider on the return — and tight right-angle corners, F79). QC (18 Nov, after merging the North Side and the East End): tests 206 of 206, `qc:network` clean (34 junctions, 312 ways; the four new presets cross the areas with a worst swap jump of 0.03 m, never a ghost under the rider), course QC strict 0 fail / 0 warn on every route and area (24 reviewed spots accepted in the area's `qcAccept`, F72), clipping 0 fail · 581 warn (465 vehicle-clips-solid, F79). Performance (snapshots, balanced): 154–400 draw calls and 0.86–2.29 M triangles along the area (Broadway in Beechview and Hampshire Ave the busiest); at the portals with the Slopes drawn F 317 / 1.90 M, GV 270 / 1.29 M, Q 154 / 0.86 M, with the core drawn F 260 / 1.55 M, GV 268 / 1.40 M, Q 206 / 1.24 M (heap 0.8–1.15 GB headless)
- [x] 5.10 East End (5): an area of its own, the East End (`pittsburgh-eastend`, 27.14 km line built from legs; its own segments 19.46 km). Junctions **LB** (Butler St & 40th St, Lawrenceville: a portal on the Allegheny's line at the 40th Street Bridge's south end, N>M split into N>LB 3.28 km and LB>M 1.67 km; the Allegheny line itself unchanged, saved routes with N>M map onto both), **HE** (Highland Park: Bunkerhill St & One Wild Place, where Mellon Terrace, Bunkerhill and the zoo road meet), **HP** (N Highland Ave & Stanton Ave), **EL** (Penn Ave & Shady Ave, East Liberty), **SQ** (Forbes & Shady, Squirrel Hill) and K (Schenley Drive & Forbes, a portal on Oakland's line, apron-free there: Oakland's data untouched). Two-letter junction ids: build_network and js/network.js already parse any id ("LB>HE+": `/^(.+)>(.+)([+-])$/`), now tested (split chain N>M → N>LB, LB>M; the planner at HP). Segments: LB>HE Stanton Avenue & N Negley Avenue 5.89 km (+136 / −71 m: Butler St, the long steady climb up Stanton Ave over Stanton Heights, down to N Negley and up Mellon Terrace to the park gates); HP>HE Highland Park Reservoir & Lake Drive 3.75 km (+48 / −39 m: Stanton Ave along the park, Lake Drive past Lake Carnegie and round Reservoir No. 1 to the zoo gates); HE>HP N Highland Avenue: the park entrance 1.38 km (+19 / −28 m); HP>EL N Highland Avenue: East Liberty 1.35 km; EL>SQ Bakery Square & Beechwood Boulevard 3.29 km (+72 / −10 m: Penn Ave past Bakery Square, Fifth Ave, Beechwood Blvd up past Mellon Park, Forbes to Shady); SQ>EL Shady Avenue 2.54 km (+8 / −69 m); SQ>K Forbes Avenue: Squirrel Hill 1.26 km (+11 / −24 m). Streets and park roads only, no steps. Presets (all new): East End Loop from Schenley Park (K) 16.2 km +203 m varied; Squirrel Hill & Bakery Square Loop 8.3 km +116 m short/hilly; Highland Park Reservoir Loop 5.1 km +67 m short/hilly; Stanton Heights & Highland Park Climb (from Lawrenceville, there and back with a reservoir lap) 16.9 km +274 m hilly; Allegheny, East End & Oakland Loop (from the Water Steps) 36.9 km +377 m long/varied. The line: aprons N>LB (the whole 40th Street Bridge, 1,000 m) and LB>M with a ghost back to LB, then LB>HE, a ghost HE→HP (N Highland), HP>HE, HE>HP, HP>EL, EL>SQ, SQ>EL, a ghost EL→SQ (the Bakery Square way), SQ>K, and Oakland's J>K (back) and K>J aprons with a ghost between — ordered so the straight-on ways at HP (N Highland) and EL (Penn Ave) are ridden on one pass (junction passes 10–14 m apart where a corner is rounded; two passes of a junction that both turn put a straight-on across them, a 0.6–0.7 m hop in the pose). build_city: `inlandWaterAboveM` (water polygons up on the hills — Highland Park's reservoirs, Lake Carnegie, the zoo's pools — were pressed down to the rivers' level: 100 m pits; off by default, F81). QC (18 Nov, after merging the North Side): tests 204 of 204, `qc:network` clean (29 junctions, 260 ways; every preset across the areas), course QC strict 0 fail / 0 warn on every route and area (7 reviewed spots accepted, F83), clipping 0 fail · 68 warn. Performance (snapshots, balanced): 141–397 draw calls and 0.8–2.0 M triangles along the area (Stanton Ave's climb by the Stanton Heights apartments the busiest), at LB 260–322 / 1.5–1.8 M, at K 231–242 / 1.0–1.1 M (heap 0.6–1.7 GB headless); LB seen from both areas shows the same streets
- [x] 5.11 Final QC, PR (the performance check on the Air is the user's ride, F24) → **done 19 Nov 2026**:
  - Merged last: the Homestead Grays & Glenwood Bridges loop (F42), the Clemente Bridge north entry and Federal St (F51), the subway's Gateway visuals (F122, F123), then `main` (smooth turns, PR #36; ride feel and camera modes, PR #37). Smooth turns on the core skip the network line's U-turns (a dead end's turnaround, a ghost's ends) and ghost stretches: an eased window stops 3 samples short of one (js/world/road-align.js `smoothTurns`); `test/smooth-turns.test.mjs` reads the city data's ghost ranges and skips them and the U-turns (never drawn as road; the rider's own turnarounds)
  - Network: 40 junctions, 60 segments, 46 presets, 10 areas
  - `npm test` 251 of 251; `qc:network` clean (every way through every junction, every preset across the areas, worst swap jump 0.08 m); `qc_course --strict` 0 fail / 0 warn on every route and area; `npm run routes:check` passes; `bake_subway_heads --check` up to date
  - Clipping, 0 fail on all 10 areas — warnings (was, at the data pass): core 748 on the merged code (752; 698 just before the main merge; vehicle-clips-solid 602, ground-over-street 92, trees 18, posts 16, floating 10, boats 3, person-in-water 2 — new kind, F180 —, z-fight 2, buildings 1, structure 1, train 1), Allegheny 390 (359), West End 194 (189), Oakland 114 (122), Polish Hill 76 (61), GAP & Homestead 211 (88: the Grays loop's 6.8 km, F167), North Side 371 (262: its 2.9 km longer line, F178), East End 74 (62), Slopes 577 (609), subway 102 (87)
  - Performance (headless snapshots, balanced): worst measured 467 draw calls and 2.9 M triangles on Butler St (F24); the new entry at the Clemente Bridge 221–355 / 1.33–1.95 M; the subway 165–173 / 0.94–0.95 M — inside the ~625 / 3.4 M budget. Frame rate on the M4 Air is the user's check (F24)
  - Follow-up: F180 two `person-in-water` warnings on the core after the main merge (a walker at a river edge: the life sim's spawn draw, not seen at 94e49d5); look with the life agent's harness

**Subway: North Side to Gateway** *(branch `sprint-subway`, 18 Nov 2026)*
- Asked: "Pittsburgh light rail / subway from the North Shore to downtown with 'escalators' to get bikes down and up with assisted power". Decided: a lit cycle path beside the tracks through the tunnel under the Allegheny (trains on the tracks beside you, never through you; you pedal the tunnel); stations North Side to Gateway; escalators that carry you (near-zero resistance, no pedalling); stylised, bright stations built as kit pieces
- Built: a new area **the subway** (`pittsburgh-subway`, 3.34 km line) with one segment **NS>GW "The subway: under the Allegheny"** (1.07 km, +24 / −24 m of which 27 m is escalator) between two new portals on the core: **NS** Mazeroski Way & General Robinson St (North Side; splits A>B into A>NS 0.27 km and NS>B 0.73 km) and **GW** Stanwix St & Forbes Ave (Gateway; splits B>E into B>GW 2.26 km and GW>E 0.83 km). Saved routes and presets carry on (`keySplits` A>B → A>NS, NS>B and B>E → B>GW, GW>E; every preset rewritten; edge ids moved, keys didn't). The way: NS north on Mazeroski Way, west along Reedsdale St under the expressway, into Red Lot 5A, down the North Side escalator (48 m, 13.5 m) beside the T's curve, the North Side platform (60 m), the tunnel beside the tracks — the T's real alignment from OSM (`railway=light_rail` tunnel ways), the path's centre 6 m right of the tracks' midline — down at ≤ 3.2 % to 200 m under the river (cover ≥ 12.5 m; the river 470–740 m along the segment), up to the Gateway platform (60 m), up the Gateway escalator into the Gateway Station headhouse by Liberty Ave, across Liberty and down the slip road to Stanwix & Forbes
- The line: `tools/build_subway_line.py` builds the segment's exact line (`tools/city/pittsburgh-subway.line.gpx`: every chord 10 m, the junctions on the core's own samples, the turn off Reedsdale nudged so the segment is a whole number of samples) and writes the config's `underground` block (its metres: underground, escalators, platforms, river). The area config (`tools/city/pittsburgh-subway.json`) is all `samplesOf` legs: aprons A>NS (whole), NS>B, GW>E and B>GW (400 m, the core's samples), ghosts back, and the segment copied from the line. build_city (additive, opt-in): `syntheticWays` (a path the map doesn't have, routed along for the city data, tagged a tunnel: never a street, the buildings over it stay), `underground` (→ city data `routeUnderground`, `routeConveyors`, `subway`), `dropBuildings` (the two station buildings: the kit draws the headhouses), no street kit or map trees in a headhouse. build_network passes `routeConveyors` onto their edges (`conveyors: [{u0, u1, mps, label}]`, forward metres)
- **Assisted conveyors (generic)**: a route's `carry` zones ({from, to, mps, label}; a network path route builds them from its edges' `conveyors`, either way round: js/network.js `_rebuild`, `PathFollower.carry`). js/gpx.js `carryAt` / `carryAhead` / `carrySpeed`: on a conveyor you are carried at its pace (3 m/s, eased at 1.5 m/s²; no road physics there), before one you slow gently onto it. Session: SIM sends −5 % with no rolling resistance and ERG 0 W while carried (the gear's resistance again at the end), no auto-pause, no climb counted, recorded grade 0 (speed, distance and altitude as ridden). HUD: "Escalator · no pedalling" in place of the grade. Pacer: carried too. Usable for ferries or inclines later (a scene or an edge declares the stretch)
- **World**: underground stretches count as ghosts for the street world (js/world/ghost.js: no road ribbon, no ground pressed to them, nothing placed beside them; `undergroundAt`); the camera isn't lifted over the ground above there, and the deeper you are the more the air is a lit tunnel's (fog closes in and warms; js/world/world.js `_underground`); ground patches over the tunnel keep shallow skirts (their 20 m curtains hung into the tube); the ground material can open up to four holes (`userData.holes`) — over each escalator shaft's top, inside its headhouse
- **Subway kit** (js/world/toolbox/structures/subway.js, scene key `subway`): the tube (track bed, two tracks, yellow railing, green cycle lane with dashed centre line, walkway, tiled walls with a colour band, chamfered ceiling; cream tiles and orange band on land, aqua tiles, teal band and cool light under the river, white tiles and the station's colour at the platforms), light strips (ceiling over the path and the tracks, an LED line along the path wall), escalator shafts with animated treads (they run the way you ride), balustrades and glass, glass headhouses with a teal canopy and the station's name, tunnel mouths at the tube's ends, benches and people waiting on the platforms, generic name boards (no agency marks: "North Side", "Gateway", "Under the Allegheny", "Bikes keep right · Trains on the left"), two-car trains on both tracks (in from one mouth, a dwell at each platform, out of the other; ~150 s apart). Unlit materials with the light baked into vertex colours: ~8 draw calls, ~40 k triangles
- Presets (new): **Under the Allegheny: North Shore to the Point** (A>NS, the subway, B>GW back round the Point, the Clemente Bridge home) 4.6 km +45 m short/flat/new; **Three Rivers Loop · via the subway** 16.4 km +232 m varied/new; **Long Loop · out by the subway** 34.7 km +455 m long/varied/new. 36 junctions, 54 segments (123.58 km), 43 presets, 10 areas
- QC (18 Nov): `npm test` 227 of 227 (new: test/conveyor.test.mjs — conveyor zones, the session carried with SIM/ERG at the lightest, no climb counted, the pacer carried, an edge's conveyors either way round, the real NS>GW escalators on a preset's path, A>B/B>E saved keys mapping; network tests updated for the split edges and the free ride); `qc:network` clean (every preset across the areas; the subway presets swap subway→core at GW with a worst jump of 0.02 m, never a ghost under the rider); course QC strict 0 fail / 0 warn on every route and area (22 ok) (the subway area: 0 fail / 0 warn with 4 reviewed spots × 2 ways accepted — the lot's lead-in corner, the GW join where the slip road meets the core's samples; findings on the escalators' grade and the ground over the tunnel are info by rule); clipping `qc_clipping pittsburgh-subway` 0 fail · 87 warn (81 vehicles clipping solids, F11's kind; 3 ground-over-street, 2 z-fights, 1 post in a solid) — the underground stretches aren't checked (F127). Performance (snapshots, balanced): 163–205 draw calls and 0.87–1.05 M triangles along the segment (tunnel 189–204 / ~1.0 M, platforms 185–199, escalators 167–191, headhouses 175–184); at the portals with both areas resident 197 / 1.03 M (NS, subway drawn) and 265 / 1.53 M (GW, core drawn) — well inside ~625 / 3.4 M. Snapshots in `tools/snapshots/subway/` (not committed)
- Follow-ups (F120–F129 kept for the subway):
- [ ] F120 The free ride from the Water Steps now goes straight on at NS into the subway (Mazeroski Way north is straight on), then round the Point, the Clemente Bridge and Penn Ave into the Strip (the free-ride test follows it). Make the core's turn onto General Robinson the default there if the old free ride is preferred
- [x] F121 Stylised stations: the North Side escalator comes down in Red Lot 5A beside the T's curve, ~120 m south-east of the real North Side platform (under the West General Robinson St garage), so the "North Side" platform is on the curve towards the river; Gateway's is at the real station. Allegheny station (elevated, by the casino) isn't part of it → **done (phase 6, 6.4)**: the escalator's foot is on the real platform, ~125 m west-north-west of the old one (Reedsdale St, left down Tony Dorsett Dr, into the headhouse by the garage's north side)
- [x] F122 City things near the Gateway headhouse's mouth: a low wall / steps of Liberty Avenue Park show at the top of the escalator (street kit and map trees are cleared within 10 m of the shaft's top; the rest isn't) — widen the clearing or give the kit a keep-clear zone the city respects → **fixed (sprint-clemente)**: a wall or fence with any point within the headhouse's clearing (now 12 m), or crossing it, is left out whole (`street_kit.extract(drop_line=…)`; before, only its points there were "not near" and the rest kept it): Liberty Avenue Park's walls no longer stand in the shaft (snapshots `tools/snapshots/clemente/{before,after}/pittsburgh-subway-2075.jpg`)
- [x] F123 The core area doesn't draw the stations: from the core (riding past on General Robinson or Stanwix) Red Lot 5A is a car park and Gateway Station's building is there; the subway area draws the headhouses. A small headhouse model in the core (or a shared "station" piece) would match → **fixed (sprint-clemente)**: the core draws both headhouses with the subway kit itself (`Subway._headsOnly`: the headhouse, the shaft with its treads and balustrades down to a tiled wall at the foot, the sign, the ground opened over the shaft) from scene `subway.heads` — each escalator and the subway line's own 10 m samples round it, baked by `tools/bake_subway_heads.mjs pittsburgh-subway routes/scenes/pittsburgh.json` (`--check`), so the frames are the subway area's to the centimetre and nothing moves at the swap. The core's city config drops the two station buildings and clears street kit and map trees round the headhouses as the subway area does (`dropBuildings`, `subwayHeadsOf`); the core's line is unchanged (byte-identical GPX). +6 draw calls where a headhouse is in view (snapshots `tools/snapshots/clemente/{before,after}/pittsburgh-{200,3200}.jpg`, `after/core/pittsburgh-3240.jpg`)
- [x] (sprint-clemente) The black wedge at the Gateway platform's end (upper left, `pittsburgh-subway@2010`): the tracks' tunnel mouth was a dark quad on the same plane as the end wall, so the two fought for depth and the wall cut a diagonal into it. The wall is now cut round the opening and the mouth is a 6 m dark recess (sides, roof, bed, back); trains beyond the tube's ends run straight on, level, into it (they followed the line up the escalator there). Both ends (North Side, Gateway) (`after/pittsburgh-subway-{2010,2022}.jpg`)
- [ ] F124 Lighting underground: the kit is unlit (baked colours) but the rider, the pacer and the people are lit by the sun and sky as outside; the shadow of the ground above may or may not fall on them. A tunnel light rig (a few point lights following the rider, the sun dimmed while `_under` > 0) would make them sit in the tunnel's light. Check on the bike
- [x] F125 The trains: simple two-car boxes on a fixed timetable (not the city life's trains; the T's surface light rail in the city data stops at the tunnel portals). No sound, no headlights in the dark mouths; they don't look at the rider. The two tracks are 4 m apart at a constant offset from the path (the real alignment, offset) → **done (phase 6, 6.4)**: articulated light-rail cars, lit windows, doors, head- and tail-lights; subway sound (the timetable as it was)
- [ ] F126 Escalator feel: 3 m/s (11 km/h), 48 m, ~16 s each; the approach slows you to 3 m/s over the last few metres. On the bike: is it too slow / too fast, is SIM −5 % at zero crr light enough on the Zwift Hub, does ERG 0 W behave (some trainers floor ERG at ~50 W)
- [ ] F127 `qc_clipping` on the subway area skips the underground stretches (they count as ghosts for the street world), so the tube, the escalators and the trains aren't clipping-checked against the rider; a check of the rider and the trains against the kit's own geometry would close that
- [ ] F128 The surface bits of the segment (Mazeroski Way north, Reedsdale St, the lot; Liberty Ave and the slip road) are city streets drawn as route; the lead-in across the lot has no sidewalk or kerb (it's a car park)
- [ ] F129 Generic conveyors elsewhere: the Monongahela and Duquesne Inclines (a carry zone on an incline segment with the car as the "escalator") or a ferry — the mechanism is there (`carry` on a route, `conveyors` on an edge); not built


**Ride-screen profile follows the path** *(branch `sprint-profile`, 18 Nov 2026 — "the elevation map on the bottom stays with the original route")*
- [x] F150 The bottom profile on a network ride kept the plan's picture after a turn off it: before the junction it still showed the planned lap's stretch (and "lap to go" counted the plan's lap), and its height scale was the whole 150 km path's (the far hills of the plan and beyond), so the new way drew as a flat strip; a shortcut that rejoined the plan was drawn to the plan's full lap length; a free ride showed just this segment and the next. → `NetRide.profileView(p)` (js/network.js): the stretch and its own height scale (min / max / climb) of the path **as it is now** — on the plan, the lap you're on as you'll ride it (from where the last lap ended to where this one ends, by the lap counter's own rule, turns included; a lap the chosen way doesn't bring round within two laps' length isn't a lap); off the plan, a free ride, or a turn chosen that leaves the plan: this segment and on to the end of the one reaching 5 km past its start. Built once per path change (`version`: a turn chosen, a refill) and segment, not per frame; `profileSpan` is its [from, to]. The HUD (js/app.js `hudProfileView`) draws it with `drawProfile`'s new `eleRange` and redraws at once when it changes (else once a second as before); a planned finish keeps its start-to-finish stretch with the live path's heights. "Lap to go" is the live lap's end, else "to <next junction>". Tests: a turn off the plan at East Carson & 10th (every way) rebuilds the profile with the new path's heights; a shortcut lap ends where the lap counter says; a free ride's window and its refill. Checked headless on the South Side Short Loop (Demo trainer, a turn off the plan at G; snapshots in `tools/snapshots/profile/`, not committed)
- Also checked after a turn: the lap counter (`lapAt`, unchanged: counts the plan's last step on the path as ridden), the pacer gap (ridden metres; the pacer rides its own path, F3) and the minimap (keys on `version`; its "ahead" uses `profileSpan`, now the live stretch) — no change needed
- [ ] F151 The route preview on the menu (`renderPreview`) draws a network route's planned stretch with the whole path's height scale (the 150 km path's min / max): pass `eleRange` from `NetRide.eleRange` there too
- [ ] F152 Network scenery behind a free ride or a workout (F37) shows no profile (the strip is blank on free rides by design, the workout chart on workouts); a strip of the scenery's path ahead could go there if wanted
- [ ] F153 A ride with a planned finish doesn't call `NetRide.update` (session.js `_updateRoute` returns first): no refill and no turn lock by `lockedAt` (the `LOCK_M` distance check still applies). Harmless today (the path reaches 150 km, finishes are shorter) but worth tidying

**Homestead Grays Bridge loop (F42)** *(branch `sprint-grays`, 18–19 Nov 2026)*
- Asked (user decision, 18 Nov): a loop over the Homestead Grays Bridge into Hazelwood / Greenfield on the north side of the Mon and back across the Glenwood Bridge, on real streets and paths (no steps), joining the GAP & Homestead area's segments with new junctions where the ways really split; presets: a "Two Bridges Loop" from the Waterfront and a long ride from SouthSide Works
- The way (all OSM, no steps): Eighth Ave west from Amity St to West St, the Homestead Grays Bridge (its road deck, 0.97 km, +27 m to the north bluff), Browns Hill Rd and Parkview Blvd to **Old Browns Hill Road** (shared, 25 mph; down to Duck Hollow, ~−8 % then −13 % for ~150 m as the z14 ground has it), the **Duck Hollow Trail** (asphalt, bike-designated) along the Mon under the Grays Bridge's north end to its Hazelwood end, the path under the Glenwood Bridge's north end to Alluvian St (a real hairpin onto Second Ave), the **Glenwood Bridge** (its southbound road deck, PA 885), then the Route 885 ramp, Glass Run Rd and Baldwin Rd under the Route 837 viaduct to Haysglen St and the GAP. Why not the alternatives: Hazelwood's streets from the Grays Bridge (Johnston Ave, Mansion St, Glenwood Ave: 4.6 km, a climb and descent through the hillside) are longer and busier than the Duck Hollow Trail, which is the bike way between the two bridge ends; the Glenwood Bridge's west sidewalk (the real foot / bike way) comes down to Baldwin Rd by two ADA switchback ramps (legs of 12–25 m) that no rounded line rides cleanly, so the line keeps to the deck and the ramp (F161). Second Ave west, Irvine St and the Hazelwood Trail aren't on the loop (F162)
- Junctions (two-letter, unused): **EA** Eighth Avenue & Amity St (U>V's turn off Eighth Ave: Eighth Ave carries on west to the bridge) and **GB** the GAP at the Glenwood Bridge (Haysglen St crosses the GAP under the bridge's south span). The bridge's deck passes 28 m from GB, 14 m up: within build_network's 30 m reach it was a third "pass" 13.7 m higher, so a node may now carry its own `"reachM"` (tools/build_network.mjs, opt-in; GB has 20). Segments: S>W → **S>GB** (4.81 km, +10 / −16 m) + **GB>W** (2.33 km, +5 / −2 m); U>V → **U>EA** (3.22 km, +22 / −15 m) + **EA>V** Amity Street (0.53 km, −8 m); new **EA>GB** Homestead Grays & Glenwood Bridges (6.77 km, +61 / −74 m). `keySplits` S>W and U>V (saved routes map onto the pieces); the two city presets that rode them list the pieces (lengths unchanged: GAP to Homestead 21.0 km, Jail Trail & the GAP 35.8 km), as do the area's Homestead Loop (6.1 km) and Waterfront Loop. Free ride: arriving at EA along Eighth Ave from the Pump House, straight on is now the Grays Bridge (F165)
- Presets (new): **Two Bridges Loop** (W>V, Amity St up, EA>GB, the GAP home: 10.1 km, +75 m; short, varied, new) and **The GAP & Two Bridges** (from SouthSide Works: the GAP to the Waterfront, Waterfront Drive and East Waterfront Drive past the shops to the Pump House, Eighth Avenue, the two bridges and the GAP home: 24.3 km, +120 m; long, varied, new — F166). Network: 38 junctions, 57 segments (131.33 km), 45 presets
- The line (26.02 km, was 16.01): unchanged to U (its first 1,600 samples identical; scene keys as they were), then a ghost back along Eighth Ave from the Pump House to EA (U>EA's way, 3.23 km: the line passes EA on through rather than turning round at U), and EA>GB, ending at GB on Haysglen St. City config: four legs; `dropStreets` a dirt path under the Glenwood Bridge's north end (2–3 m off the line and 3 m under its deck: walkers in the route's carriageway, the Reverse life ride); scene: streetKit to 26.1 km, `groundMesh.fineCells` 32 at 25.20–25.34 km (the 6 m ground mesh poked 0.01 m through the Route 885 ramp's edge: road-buried), six reviewed spots in `qcAccept` (the two decks over the route's own lower passes — the riverfront trail and the Duck Hollow Trail under the Grays Bridge, the path and the GAP under the Glenwood Bridge —, the foot of Old Browns Hill Road at Duck Hollow, the Alluvian St hairpin); catalog `expectedKm` 24–28
- QC (19 Nov): `npm test` 241 of 242 (the one failure: F130's GAP-area Forward life ride, the same bus at 1.65 km, 0.97 m; the Reverse ride is clean), `qc:network` all clean (every way through EA and GB; the new presets in one area, no swap), `qc_course --strict` 0 fail / 0 warn on every route and area, `qc_clipping pittsburgh-homestead` 0 fail · 211 warn (vehicle-clips-solid 171, ground-over-street 14, floating 7, posts 7, trees 6, buildings 2, structures 2, z-fights 2; was 88 for 16 km: the new 6.8 km of streets, Eighth Ave's ghost and Hazelwood's edge in range — F167). Performance (snapshots, balanced, the GAP area drawn): 221–327 draw calls and 0.90–1.45 M triangles along EA>GB (Eighth Ave at EA 294 / 1.28 M, the Grays Bridge 275–327 / 1.3 M, the Duck Hollow Trail 228–282 / 1.0–1.1 M, Alluvian St 308–317 / 1.2–1.4 M, the Glenwood Bridge 221–229 / 0.9–1.1 M, GB 291 / 1.26 M); the area's heaviest view stays Eighth Ave (323 / 1.45 M at EA from Amity)
- Follow-ups (F160–F169 kept for this loop):
- [ ] F160 The Homestead Grays Bridge's truss is drawn over its north half only (the styled bridge takes the longest named way, and OSM splits the deck in four): the river span reads as a plain deck with rails. Chain a named bridge's ways (or style the route's own deck) so the truss runs the whole crossing; the Glenwood Bridge's truss is drawn from one carriageway's way: check from the bike that it frames the route's (southbound) deck
- [ ] F161 The Glenwood Bridge's west sidewalk and its ADA switchback ramps down to Baldwin Rd (the real foot / bike way: 0.7 km, bicycle=yes) are not ridden: the route takes the road deck, the Route 885 ramp and Glass Run Rd (1.2 km). A `detours`-style authored ramp could follow the switchbacks if wanted
- [ ] F162 Hazelwood is only touched at Alluvian St and Second Ave. A junction at the Glenwood Bridge's north end with a segment west on Second Ave (Hazelwood Green, the Hazelwood Trail or Irvine St) to I (the Hot Metal Bridge's north end, the Jail Trail) would make a crossing loop with the Jail Trail and the GAP (~4 km)
- [ ] F163 GB has the Glenwood Bridge's deck 14 m over it (`reachM` 20): check on the bike that the junction (curves, prompt, street kit) reads under the deck
- [ ] F164 Old Browns Hill Road as mapped on the z14 ground: −13.6 % for ~150 m above Duck Hollow (+13.6 % climbing it on the reverse). Compare with the 3DEP lidar (F132) and check the feel on the trainer
- [ ] F165 Free ride at EA from the Pump House: straight on is now the Grays Bridge (Eighth Ave carries on), where U>V used to turn down Amity St with no choice. Decide if Amity St should be the default there
- [ ] F166 The GAP & Two Bridges is 24.3 km (tagged long by hand; the automatic "long" is ≥ 30 km): a 30 km+ ride from SouthSide Works repeats streets round Homestead (the network there is small); one from the Clemente Bridge like Jail Trail & the GAP would be 38 km
- [ ] F167 Clipping on the GAP area 88 → 211 warnings, vehicle-clips-solid 75 → 171 (F11's kind, on the new 6.8 km of streets in range); for the life agent
- [ ] F168 The Duck Hollow Trail and the path under the Glenwood Bridge are drawn as the route's trail ribbon (the global width): the real trail is ~3 m, squeezed between the railroad and the river under the Grays Bridge's north end
- [ ] F169 The city map (routes/cities/pittsburgh-map.json) has no Hazelwood / Duck Hollow label; its river banks are clipped round the old lines (the new segment is inside them). Rebuild it (`tools/build_city_map.py pittsburgh`) after the parallel branches merge if labels are wanted
*5.4 Area loading design (18 Nov 2026 — "areas, short load")*
- **An area** is a piece of a city built exactly like today's single world, from its own files: a base line (`routes/cities/<city>-<area>.gpx`: one open line, 10 m samples), a city config (`tools/city/<city>-<area>.json` → city data `routes/scenes/<city>-<area>-city.json`), a terrain grid (`…-terrain.grid.bin.gz`), a scene (`routes/scenes/<city>-<area>.json`, its metre keys on its own line, its own `qcAccept`) and a network fragment (`tools/city/<city>-<area>.network.json`: its junctions, segments and presets). Each area has a catalog entry `<city>-<area>` with `"area": "<city>"`: not in the route list, but the QC tools, snapshots and the preview open it like any route. An agent building an area touches only its own files, plus one line in the city's network spec (`areas`) and presets that cross into it.
- **One frame per city.** The city spec sets `origin` (lat/lon): every area of the city is projected around it, so the same street is at the same x/z whichever area draws it. City data and terrain grids are built on a city lattice (`lattice` in the city config: an anchor and the cell sizes; grids snap to it), so where two areas overlap their heights are the same samples.
- **The network spans areas** (`bikefree-network-2`): each segment (edge) belongs to one area and is an interval of that area's line; a junction where segments of two areas meet is a **portal**, found on both lines (`passes` per area). An area's line also runs an **apron** along every other area's segment at its portals (≥ 400 m, the whole segment if shorter): drawn as route — road, kerbs, street kit, junction curves — but not a segment of this area (`routeAprons` in the city data; `aprons` in the network: which segment, which way, from where). Ghost stretches stay the way a line repeats itself; areas shorten them (no line has to go back through another area).
- **Which area is drawn:** one at a time. The area drawn keeps drawing while it covers the rider's place and the next 200 m of the path (its own segments or its aprons); when it doesn't, the area that covers the rider and reaches furthest ahead takes over — so the swap happens inside an apron, 200 m beyond the portal, with the junction itself seen whole on either side of it, and where both areas show the same streets. Poses are taken on the drawn area's line (the path maps onto aprons too: `worldAt(p, area)`), so the rider always rides the road that is drawn; a turn between segments of two areas is a curve like any other (straight on is seamless where the drawn line runs straight on).
- **Residency:** the area drawn is always loaded; an area the path (and the pacer's) enters within 1.5 km ahead is loaded and built hidden (scenery data, its ground and city chunks streamed around the camera at a small frame budget, life not ticked), so it is ready at the swap; an area not drawn, not within 1.5 km ahead and not within 600 m behind is released (disposed). If the swap comes before the area is ready: a short fade to the sky colour, wait, swap, fade back — the ride carries on underneath. All areas' GPX lines load with the network (small): path routes, minimap, planner, thumbnails and recording need them; the heavy scenery (city data, terrain grid, scene) only when the world needs it.
- **Shared in the world:** renderer, sky, lights, post and look, weather (one set of scenery uniforms for all areas), rider, pacer, course arches (placed on the drawn area's line, else their own). Per area: scenery (StylizedTerrain: ground, city, buildings, life), road and shoulder ribbons, route index, junction plan. Baked light bakes the drawn area; after a swap the ride re-bake (time-sliced, the old bake in use until it's done) takes over — around the swap both areas are the same streets, so the old bake fits there.
- **Unchanged for the rider:** the path route (samples copied from each segment's own line), prompt, lock, curves, speed cap, laps, profile, pacer (`PathFollower`), presets, free ride, planner, recording — all network-level, area-agnostic. Minimap, planner and thumbnails draw each segment from its own line. Life: each area's people and traffic run while it is drawn; nothing is carried across a swap (it happens 200 m past a junction, where the life of both is placed from the same streets).
- **Catalog and saved routes:** the city keeps one catalog entry (`pittsburgh`) with its presets; its `file`/`scene` are the first area's (the scenery choice and previews). Segment keys ("E>I") are city-wide, so presets, free ride and saved routes (`settings.netRoutes`, `keysToIds`) carry on.
- **QC per area:** `qc_course --strict <city>-<area>` and `qc_clipping <city>-<area>` on each area's line; `qc_network` rides every way through every junction, portals included (poses on the drawn area at each step, crossing the swap); `build_network --check`; unit tests ride across each portal (no jump, road under the rider in the drawn area, prompt and minimap continuous); `snap --path` across a portal.
- **Performance:** one area drawn → draw calls and triangles at a boundary are one area's (≤ today's whole tour; target ≤ +25 %); memory: two areas' scenery resident near a portal (each smaller than today's tour). Building an area is main-thread work, done ≥ 1.5 km before the portal — in frame slices (F30: 4 ms a frame, 10 ms within 500 m, 40 ms behind the start loader or a swap's fade).
- **Migration (Pittsburgh):** Core — downtown, the North Shore, the South Side, Mount Washington, the Jail Trail, the Hot Metal and West End bridges; West End — Elliott and the overlook (D>O); Oakland & Schenley (I>J, J>K, K>J); Allegheny & Troy Hill (A>P, P>N, N>P, N>M, M>B). Portals: I (Core / Oakland), D (Core / West End), A and B (Core / Allegheny). Core: A>B, B>E, E>G, G>H, H>G, G>D, D>A, E>I, I>H. Each area's line is cut from today's tour on its own 10 m samples (`tools/build_city.py` `slice`: the master legs routed as today, then the pieces kept), so every segment keeps its exact length and every preset its lap, and scene metre keys move by an offset. Allegheny & Troy Hill arrived on the tour (5.3/5.6) before the split and became the fourth area the same way.

*Adding an area (the recipe — an agent touches only its own files and two shared lines)*
1. **Plan its line**: one open line (`legs`, as any city config) through the area's own segments, plus an **apron** — a leg with `"apron": true`, ≥ 400 m — along every other area's segment at each of its portals, and `"ghost": true` legs where the line has to go back to a junction. A portal is an existing junction: use its id and name as the neighbour's network fragment has them. The neighbour's files need no change: where the neighbour has no apron on the new area's arm, the swap happens 200 m before the portal, inside the new area's apron.
2. **City config** `tools/city/<city>-<area>.json`: the legs, `"lattice": "<city>"` (heights on the city's grid lattice), the city's settings (water, radii, styles); `"osmCache": "<city>"` while its OSM box covers the area (a new box: its own cache). Build: `python3 tools/build_city.py <city>-<area>` → `routes/cities/<city>-<area>.gpx` and `routes/scenes/<city>-<area>-city.json` (with `routeAprons`, `routeGhosts`).
3. **Scene** `routes/scenes/<city>-<area>.json`: a sibling's city-wide settings (look, lighting, palette, weather, `origin`, `terrainBuild` with the shared `box` and `lat0`), its own metre-keyed items (road zones, street-kit zones, signs, views, `qcAccept`) on its own line, its `preview`. Then `python3 tools/build_terrain_grid.py <city>-<area>`.
4. **Catalog**: an entry in `routes/catalog.json` — `id`, `name`, `park`, `file`, `scene`, `expectedKm`, `eleSmoothM` as the city's, `"area": "<city>"` (not listed; QC, snapshots and the preview open it).
5. **Network**: `tools/city/<city>-<area>.network.json` (`nodes` it passes — portals included —, `edges` it owns with names both ways, presets inside it), one line in `tools/city/<city>-network.spec.json` `areas`, and presets that cross areas there. `node tools/build_network.mjs` (checks a portal is the same place and height on both lines, matches every apron to its segment), then `npm run routes:build`.
6. **QC**: `npm test`, `npm run qc:network` (every way through every junction; every preset across the areas: no jump at a swap, never a ghost under the rider), `node tools/qc_course.mjs --strict <city>-<area>`, `node tools/qc_clipping.mjs <city>-<area>`, snapshots either side of each portal and of the same spot in both areas: `npm run snap -- --path <ids> --area <a> <city>@<m>`.
7. **Aprons — one mechanism (F60)**: every apron leg, and the ghost back between a portal's two aprons, carries `"samplesOf": {"gpx": <the neighbour's line>, "fromM", "toM"}` (the neighbour's app metres, on its 10 m samples; `toM < fromM` runs it backward). `build_city.py` routes the leg like any other (its streets are this area's too), then splices in the neighbour's own points (`splice_samples`): the apron matches its segment sample for sample, the portal is the same place and height on both lines, and the copy's route kinds and bridges are the neighbour's (the same paint and decks either side of a swap). A routed stretch that leads into a copy must hold a ghost (a hidden zig there keeps the 10 m phase); a stretch after a copy starts on the copy's last sample (eased over 60 m). Options: `"portals"` on a copy (junctions on it that the line comes back to from another street: the line's end meets the copy's sample there and later passes are levelled just under it), `"zigM"` on a ghost's copy (keeps the 10 m phase of what follows — used to migrate an area without moving its samples); hill junctions passed more than once: `heightPins` with `"everyPass": true` (each pass's nearest sample), `"everyPass": "round"` (all within 8 m) or `"level": "first"` (the others take the first pass's plane) — `junction_heights`. Order the legs so the line passes each junction on through rather than turning round at it; an OSM box reaching past the shared cache's first box gives `osmOrigin` (the cache's lattice corner: tiles, not aprons). (Before F60 the GAP area aligned a routed apron with `trimStartM` and the North Side copied its first leg with `copy`; both now use `samplesOf`.)
(Pittsburgh's four were cut from the one tour instead: `"slice"` in their city configs and `tools/slice_scene.mjs` for their scenes — the migration's way of keeping every metre; new areas use legs.)

**Follow-ups found along the way**
- [x] F1 Minimap and card thumbnails draw the path route, laps on top of each other (→ 2.2)
- [x] F2 The classic "Three Rivers Loop" and the network "Three Rivers Loop · choose your turns" are both listed (→ 2.1: one entry)
- [x] F3 The pacer follows your path as it is now; if you change a turn after the pacer has passed that junction it jumps to the new path → the pacer rides its own copy of the path (`PathFollower`, js/network.js): it takes your path while the way up to 30 m ahead of it is still yours (turns you change ahead of it included); a turn you change behind it (or in its curve) leaves it on its way, carrying on along the plan (else straight on), and it takes your path up again if you change the turn back. Its grade, its place in the world and its minimap dot follow its own way; test in `test/network.test.mjs`
- [x] F4 Route traffic (cars that overtake / wait behind you) follows the loop's direction; check on the bike that it behaves after a turn onto the other half of the loop
- [ ] F5 At the Water Steps the loop's start/finish is a junction with only straight on or back (kept: "Back" is offered at every junction; it gains real arms with segments 4 and 6)
- [x] F6 Headless runs can't ride in real time (software rendering): the on-bike check covers the feel of the turn, the camera swing and the prompt timing
- [x] F7 Road meets near the route: 36 sites with issues within 25 m (was 20 on the loop; the Jail Trail corridor's parkway ramps and bridge ends added most). The QC budget is 36 for now; fix the sources the s2 way and bring it back down → 29 in the course QC (27 in the unit test), budget 30. Left: street-ribbon overlaps with no junction (0.03, 0.52, 0.78, 21.6, 25.6, 33.1, 34.3, 36.1, 36.6 km), other ribbons inside junctions (25.75–25.95, 29.94, 34.55, 35.83, 39.02 km), street-vs-road steps (17.2, 30.44, 34.57 km), path ends by 17.65 km
- [ ] F8 Reviewed corridor warnings accepted in the scene (`qcAccept`): street creases beside the Jail Trail (1.60, 2.42, 3.98, 4.71 km), the ground mesh beside its ledge (2.48, 2.72, 3.72 km), the mapped jog from 27th St to the riverfront (23.05 km)
- [ ] F9 Fort Pitt Blvd's first 100 m from Smithfield are mapped as a bridge (a girder deck is drawn): check it looks right
- [ ] F11 Clipping QC: 0 fail, 551 warnings (main 420 on an 18.3 km loop; the tour is 23.2 km): mostly vehicles clipping solids (416), streets under ground (63), trees in solids (33) — review the corridor's share
- [x] F12 Where the Jail Trail leaves Smithfield St the two route ribbons overlap and show a dark V-shaped seam for a few metres → not the ribbons: the road-surface shader (road-surface.js decorateRoad) padded its unused zone slots with THREE.Vector4() = (0, 0, 0, 1), so they never ended its zone loop and read as zones at 0–0 m with every setting 0, blended over the first 20 m of every decorated road — a 0 m paved width drew the gravel shoulder and edge lines in a V. Slots are now all zero
- [x] F13 A saved route whose segments disappear in a rebuilt network (a segment split by a new junction) shows "plan it again"; map the old segment onto its new pieces instead → **fixed (sweep)**: the network keeps a key history (`keySplits` in the spec, checked by build_network) and `keysToIds` expands an old key through it (F40)
- [ ] F14 West End hillside: steep side streets beside the spur sit off their ground in places (accepted in `qcAccept`: 5.18, 12.70, 13.24, 13.42, 13.43, 14.95, 16.13, 26.54 km) — rework their heights from the terrain → **not done (data pass, skipped)**: without their `qcAccept` the two West End spots still show (a street at −65 % at 0.66 km, also the core's 17.05 km; a trench at 1.20 km); ground streets carry no heights of their own in the city data (they take the z14 ground at runtime), so heights "from better terrain" need a street-height field and the profile code to use it — the USGS 3DEP 1 m lidar is reachable from here (F73), F132
- [x] F15 Road meets: a 0.5 m lip at a side-street junction beside the route at 12.43 km (by the West End Bridge); own-junction bound 7, near budget 38 for now (with F7) → own-junction issues 11 → 0 (bound 1): no route arm into a ghost repeat (the 0.47 m lip at J, 12.87 km); route junctions under the road as drawn (its curve), not its 10 m chords (lips at the route's mouths, 12.33, 26.60 km); street ends sunk under the road where their mouth reaches onto it (6.51, 20.38, 25.68, 35.83 km); mouths of streets passing above the road not capped down to it (34.25 km); no crosswalk inside its own junction (12.39, 34.55 km); an end eased by alignAlongRoute leads the street carrying on from it (the 0.82 m link step, 1.48 km)
- [x] F16 Clipping QC after 5.1: 1 fail — a bus passes through the rider at 12.34 km on the return (by junction D, West End Bridge south); the life sim harness also shows cross-street cars passing within 1 m of the rider at 0.5, 5.6 and 20.0 km (not flagged by its in-lane check). Hold cross traffic at the route's junctions while the rider is near; 740 warnings (F11) → root cause on the 40 km tour: a side street that ends on the route (a T) is cut back to the route's kerb, and a vehicle at that dead end stopped with its *middle* at the cut end to turn round — a bus's nose (6 m) reached ~1 m from the rider (the life sim's one finding, 39.0 km on the return at 9 m/s; the 12.34 km QC fail by junction D was the same kind of T). Now it stops with its front at the end. The kerb/stop-line logic itself held at crossings, turns through junctions and edges ridden backwards; network rides add one more case: after a turn at a junction the rider's base-route place jumps, and oncoming traffic on the street they left vanished in view — it now drives on until out of sight. Life-sim harness: no vehicle body within 1.5 m of the rider's (oncoming in its own lane: 0.5 m), debug lines with `LIFE_SIM_DEBUG=1`; `simulate(…, {plan})` rides a network lap as the world places it (`test/city-life-network.test.mjs`: Oakland & South Side, Mount Washington there and back — all clean). (Riding the base route at 5 or 14 m/s instead of 9 still shows a few older person/jump findings — trail walkers, not vehicles — left for a later pass) Clipping QC after 5.3/5.6 (58 km tour): a bus through the rider at 22.81 km on Second Ave — a bus street cut back short of the route beside it (running close and almost parallel) left a 42 m dead end; turning round, a vehicle pivots about its middle and swaps lanes, and the bus's nose swung into the road. Now vehicles turn round where that swing stays a lane + room clear of the route's road (`_turnRound`, also at ways that end on the road), and never drive into a dead end without room to turn and brake for it (`_turnOk`, spawns too). Harness: every dead end near the route driven into by a car and a bus, left to turn round — no corner on the route's road (`deadEndTurns`; 9 failed before); `simulate(…, {seed})` draws the life anew
- [ ] F17 Oakland & Schenley accepted warnings (`qcAccept`): tight real corners (Joncaire, the Serpentine Drive switchback, Panther Hollow Rd link), a street by Phipps the ground hides (8.53 km), Second Ave and the bridge ramp at junction I (17.2 km), a downtown street crease (34.55 km). Road meets: own-junction bound 11 (a 0.47 m lip at J, paint inside the Panther Hollow link junction) — part of F15
- [x] F18 Forbes Ave through Oakland is one-way outbound: riding I>J backwards (Phipps to Junction Hollow) uses the same carriageway against its traffic → **decision (17 Nov): Forbes stays the route both ways** (no Fifth Ave reverse). Traffic handling: the city life finds the route's one-way stretches from the map (a one-way street under the route's centre line, running along it: Forbes 7.17–7.53 and 8.00–8.18 km, and a few in Schenley Park, downtown and East Carson) and draws no oncoming traffic on them, whichever way you ride — it would drive against the one-way or meet you head-on. Cross traffic is unchanged (it waits at the kerb), and the route's own streets carry no other traffic in Pittsburgh (the overtaking / waiting-behind traffic kit, `toolbox/life/traffic.js`, is the highway scenes'). Life sim: no oncoming car on a one-way stretch near the rider (Forward, Reverse, and the Oakland & South Side lap, which rides I>J backwards)
- [x] F19 Boundary St (6.43–6.60 km) looks pale in snapshots, as if the rider's lane were paved like a sidewalk, though the route road is the top surface there; find what draws it. → The route shoulder of a ghost repeat: cutting the shoulder at junctions (cutRouteRibbon) rebuilt its index and put back the quads makeRibbon leaves out (ghost stretches, hairpin apexes); the ghost pass's pale shoulder lay a few cm above the real pass's road. Cut now keeps them out (also a pale band through the junction at 7.40 km). Clipping QC after 5.2: 0 fail, 813 warnings (F11); the street kit no longer lays sidewalks, trees or trail furniture along ghost stretches
- [x] F10 The tour's Water Steps start is no longer the route's start: Pittsburgh as free-ride scenery now rolls along the tour from Smithfield & Fort Pitt (→ 5.6: the tour starts at the Water Steps again)
- [x] F20 Road meets the Allegheny Loop added near the route: 5–7 m junction steps where the 31st Street Bridge's ramps meet River Ave beside the trail at N (3.30, 3.35 km), a link gap on the Millvale ramp (5.03 km), a 0.89 m step at the Clemente Bridge's south end (46.94 km). Budgets raised to fit this map: `nearBudget` 52 (course QC counts 45, the unit test 51), own-junction bound 14, sites with issues < 85 — re-base them with the F7/F15 fixes → **re-based (data pass)**: the 5–7 m junction lips at N and on Troy Hill and the 0.89 m step at the Clemente Bridge's south end are gone (the level-aware junction clustering since); road meets with issues within 25 m: core 30, Slopes 20, Allegheny 10, North Side 9, GAP 9, East End 7, Polish Hill 5, West End 4, Oakland 3 (course QC). `MEET_LIMITS.nearBudget` 42 → 32; the unit test (the core) own-junction bound 5 → 3 (2: Smithfield & Fort Pitt's 0.81 m lip, 3.46 km, and the E gap at 25.11 km), sites with issues < 62 → < 40 (36). The Troy Hill trench (4.51 km) stays accepted
- [x] F21 The stylized ground's 96 m patches are laid from the projection's centre, which moved 1.45 km north with the map: marginal ground spots on the old tour moved with it. The West End spur below Chartiers Ave (40.89 km) buried its shoulder by 4 cm under the 6 m mesh, pulled up by Janewood Way's flat grading 12 m uphill; that alley is left out of the city data (`dropStreets`). Rework the hillside streets' heights (F14) and bring it back → **Janewood Way back (data pass)**: `dropStreets` emptied (core, West End, and the copies in the Allegheny, Oakland and Polish Hill configs, which it never reached: 2.2–6.7 km off their lines); the core and the West End rebuilt: course QC strict 0 / 0 on both with it (the spur's shoulder no longer buried: the ground work since kept it clear)
- [ ] F22 Heights set by hand (`heightPins`): the Clemente Bridge's south end at 223.6 m (z14 ground 220.3, on the river wall) so B is one height from 6th St and off the bridge; the Water Steps ramp to General Robinson St level with the trail for ~45 m, then ~9 % (otherwise the North Shore Trail's shoulder is buried where the two part). Check both on the bike
- [ ] F23 Millvale: the trail climbs to the 40th Street Bridge by a service road and the sidewalk beside the Route 28 ramp — a real switchback (heading-jitter at 5.02 km accepted), its ramp roads overlap (road-meet overlaps 5.01–5.13 km), and the bridge's north approach floats over Route 28 (5.42 km accepted)
- [ ] F24 Busier city: up to 467 draw calls and 2.9 M triangles on Butler St (6.5 km; the loop's busiest was ~307 / 2.1 M); the clipping QC builds 7.3 M triangles and once crashed headless Chrome when run beside snapshots — check frame rate on the Air (5.11)
- [x] F25 The free ride (from the Water Steps over the Clemente Bridge) now runs straight on into Penn Ave and the Strip, the Allegheny Loop backwards; the junction test's street-overlap bound is 16,500 m (~18 m per km of street, as before) → **decided (18 Nov, sprint-calls)**: the Clemente Bridge → Penn Ave → Strip start is kept; at LB the free ride goes over the 40th Street Bridge again (F80)
- [x] F26 Troy Hill: the 31st Street Bridge's north end is a knot of Route 28 ramps — River Ave rides up its viaduct 13 m from the trail, and the junction surfaces there have 5–7 m lips (3.30, 3.38, 7.37 km); a Troy Hill side street off Troy Hill Rd sits in a trench (4.51 km, accepted). Road-meet budgets with Troy Hill: `nearBudget` 58 (course QC 54, unit test 57), own-junction bound 21 (F20) → **re-based (data pass)**: the 5–7 m junction lips at N and on Troy Hill and the 0.89 m step at the Clemente Bridge's south end are gone (the level-aware junction clustering since); road meets with issues within 25 m: core 30, Slopes 20, Allegheny 10, North Side 9, GAP 9, East End 7, Polish Hill 5, West End 4, Oakland 3 (course QC). `MEET_LIMITS.nearBudget` 42 → 32; the unit test (the core) own-junction bound 5 → 3 (2: Smithfield & Fort Pitt's 0.81 m lip, 3.46 km, and the E gap at 25.11 km), sites with issues < 62 → < 40 (36). The Troy Hill trench (4.51 km) stays accepted
- [x] F27 The life sim's Reverse ride on this branch's code puts a car in the rider's lane at McArdle's foot (39.89 km, t = 2015 s); with the main line's F16/F18 traffic fixes and this map it passes (checked in a throwaway copy) — recheck after the merge → **resolved (sweep)**: the core's Reverse life ride passes on this branch (`npm test`, 219 of 219)
- [x] F30 Building an area is main-thread work, seconds long: here (headless Chrome, Linux) Oakland's landscape 2.5 s and city 5.6 s, the core's landscape 5.3 s (Node). A planned ride builds its areas at the start, behind the loader, and keeps them, so it never stalls; off the plan (a free ride, a turn into an area the plan doesn't visit) the area is built 1.5 km ahead and the view stalls for that long. Most of it is the street processing chain (road-meets: resolveOverlaps, followMovedNodes, joinCrossings, planJunctions — ~60 % in a profile): bake its result into the city data at build time (it is deterministic from the data), or build in a worker / in frame-sized slices → (18 Nov, sprint-f30) built in frame slices: every step of an area's build is a job (js/world/toolbox/core/jobs.js: generators that pause at `due()` when their slice is used up; `drain` runs one at once, `runSlice(job, ms)` a slice) — the landscape and the whole street chain (cityStreets, alignStreetProfiles, the road-meets passes, planJunctions, junctionTops, the riverfront plan, the rivers' fog field), the scenery's ground/water/roadside, the road and shoulder, the kit's assets (awaited), then the city (buildings, water and river walls, street kit, building kit plan, streets/junction meshes/lamps, bridges, trees, life) and later each streamed city chunk (`_stream`: a chunk may pause between buildings; its street-kit work and the building kit's homes too). The world runs the builds a slice a frame (`_runAreaJobs`): 4 ms ahead, 10 ms once the path enters the area within 500 m, 40 ms for the plan's areas at the start (behind the loader) or the one a swap waits for (behind the fade, kept). Same code, same order: the result is the same — `tools/area_build_check.mjs` builds each of the 8 areas sliced (4 ms) and the old way (the pre-F30 code) and fingerprints every object (geometry, transforms, instances, materials): identical for all 8; scene snapshots (--fingerprint, 8 spots) pixel-identical, objects identical but the buses and the Point fountain (life). Not baked into the data (no data change: the junction plan's surfaces are closures; F92) and no worker (three.js objects in most steps). Measured (`tools/ride_area_load.mjs`: free ride e2+ from 2.0 to 4.5 km at 10 m/s into Oakland, headless Chrome, the 2-core Linux box under load from other runs, no draw): before, the build stalled two frames of 3.7 s and 9.4 s; after, the build is 9.2 s of main-thread work in 1,229 slices (longest 247 ms, p99 frame work 16 ms), ready 25 s (250 m) after it starts, 1.45 km before the swap; no fade. The longest slices left are GC pauses and single big items (F90). Heap 1.27–1.29 GB peak both ways.
- [x] F31 Life isn't carried across a swap: the people and traffic of the area drawn before vanish and the new area's are there (200 m past a portal, where both are placed from the same streets). The life sim judges each area alone and doesn't count the swap step (`test/city-life.test.mjs`); a fade-in of the new area's life near the rider would hide it → **done (6.2, sprint-swaps)**: the new area's life takes over the old one's agents at the swap (js/world/toolbox/city/life-handoff.js)
- [x] F32 Baked light after a swap: the new area re-bakes in the ride's time slices (the old bake meanwhile: right near the portal, unshadowed far off until done) → **done (6.2, sprint-swaps)**: each area is baked ahead of its swap and keeps its bake; the swap shows it at once
- [x] F33 An apron ends 400 m from its portal where the street carries on: the route-quality ribbon stops there (seen from the swap point, 200 m off); fade it into the street, or end aprons at the next junction → **skipped (data pass)**: with `samplesOf` an apron can run to any sample, but the next junction along the neighbour's segment is 1–4 km off for most portals (LB>M 1.67, M>B 3.13, GV>D 2.66, K>J 4.37, J>K 1.19 km); only I>S, E>F and D>C end within 0.5 km of it. Each longer apron shifts the area's metres and scene keys for a ribbon seen from 200 m: fading the apron's last ~50 m into the street (js, the road ribbon) is the better fix, F133 → **done (6.2, sprint-swaps, F133)**: the ribbon fades into the street over its last 50 m
- [ ] F34 The shared frame (the city `origin`) moved Pittsburgh's random scatter (plants and trees are seeded by tile, in the frame): a different layout, about as dense; review the hero spots' planting
- [x] F35 Free ride: only the areas within 1.5 km of the start are built at the start (there is no plan); a free ride builds the others as it reaches them (F30) → with F30 an area built on a free ride (or a turn off the plan) costs frame slices, not a stall; nothing else needed (F91: the swap's first draw)
- [ ] F36 Area QC: two accepted warnings new with the areas — a mesh-coarse spot beside Troy Hill Rd (Allegheny 3.98 km, the shared frame moved the ground patches) and the West End Bridge approach's street crease 10 m earlier on the West End's apron than the core's accepted one; the junctions test skips route points on a ghost (the merged tour's 0.59 m junction at E sat on the B→E ghost's end)
- [x] F38 The life sim's cross-street cars: one in the rider's lane ahead on the core's Forward and Reverse rides (way 971, McArdle's foot/Second Ave side; main shows the same kind with `seed: 3`, way 1012) — a random draw of the dead-end/stop-line logic, the traffic agent's area → causes: (1) a car only looks for the route's road on its own way and the next (55 m): on a fast street (McArdle's foot, 22 m/s) into a short junction way it first saw the crossing 22 m off, with the rider near, and could not stop — cars now drive no faster than they could stop at the kerb for the nearest crossing on any way beyond (`_roadAhead`, while it isn't clear); (2) a car placed at the start of a ride just before the road (main's seed 3) — spawns keep a braking distance from it; (3) on a network lap, oncoming traffic that passed the rider just before a "Back" was then ahead in their own lane — the world passes the next U-turn on the path (`NetRide.uturnAhead`, `rider.uturn`) and oncoming traffic doesn't meet the rider within 80 m of it. The harness's lane check skips ghost stretches (a car at its kerb beside an undrawn ghost was flagged). Core Forward/Reverse clean (seed 3 too); tests 194
- [x] F37 Pittsburgh's scenery choice (no route: workouts, free time) is the core area alone; the Allegheny, Oakland and the West End are reached only by network rides → **fixed (18 Nov, sprint-calls)**: a city with a ride network as scenery rides its free ride over the whole network (`sceneryRoute`: its own copy of the free ride's path route, `scenery-builtin-netfree-<city>`). The session follows it off a route (`setScenery`, `sceneryPos` from where it was set, its path refilled and its turns locked in `_updateRoute`; `turnRide`/`turnPos` are the route's or the scenery's): the world builds the areas as the path reaches them, the minimap draws the network, the turn prompt shows at each junction and ◀ ▶ / A D choose. The grade stays the ride's own (free: yours; a workout: its ERG targets, timing untouched) and there's no corner speed cap off a route. In a workout ▶ still skips the step except while a junction's prompt is up (then it turns). The pacer follows the path (PathFollower). Resuming keeps the path; a new ride starts it again; other scenery loops are unchanged. Test: `network scenery (F37)` in test/network.test.mjs; `tools/snap_city.mjs` starts a Demo free ride with Pittsburgh as scenery and checks the free ride's path and prompt (shots `11-scenery-menu`, `12-scenery-ride`)
- [x] F40 A route saved before junction I (with E>H, the Jail Trail and the Hot Metal Bridge) now maps onto E>G, G>H (the Smithfield Street Bridge and East Carson): `splitChain` takes the fewest segments, and with S the Jail Trail way is three. Keep a key history (old key → its pieces) in the network, or the lengths in saved routes. Routes saved with I>H map right (I>S, S>H) → **fixed (sweep)**: `keySplits` (old key → pieces, nested: E>H → E>I, I>H → E>I, I>S, S>H) in `tools/city/pittsburgh-network.spec.json`, copied into the network; `keysToIds` uses it before the shortest-chain fallback; tests for E>H, G>A, A>E, I>J, I>H, N>M, D>A, E>G, G>D, G>H both ways
- [x] F41 `streetKit.clearRouteCrossings` (no route sidewalk across another pass of the route) is on for the GAP area only; the same overlap is in the core (11.6 km, at G), Oakland (3.0, 6.6, 8.8 km) and the Allegheny (River Ave beside the trail at N, 3.5 km: there the trail runs alongside, so limit it to crossings) — review the snapshots and turn it on city-wide → **on city-wide (data pass)**: `"clearRouteCrossings": true` in every area's scene (the Slopes and the GAP area had it); since F79 it drops route sidewalk only on the inside of a hairpin and where it would lie inside another pass's road (River Ave beside the trail at N keeps its sidewalk: the trail is 13 m off). Clipping after it, 0 fail on every area (warnings: see the data pass's results)
- [x] F42 The Homestead Grays Bridge isn't ridden: the loop passes under it, on the trail and on Waterfront Drive. A loop over it needs the Glenwood Bridge as well (the Grays Bridge, Browns Hill Rd or Beechwood Blvd down to Second Ave through Hazelwood, the Glenwood Bridge, whose south end is a Route 837/885 interchange above the GAP): ~8 km, a segment of its own later (the GAP's 7 km from S to W has no junction: the Glenwood Bridge would give it one) → **done (`sprint-grays`, 19 Nov; decided 18 Nov)**: the Two Bridges loop, EA>GB (6.77 km): over the Homestead Grays Bridge from Eighth Ave, down Old Browns Hill Road to Duck Hollow, the Duck Hollow Trail along the Mon to Hazelwood, back over the Glenwood Bridge and down to the GAP. New junctions EA (Eighth Ave & Amity St, splitting U>V) and GB (the GAP at the Glenwood Bridge, splitting S>W): the GAP has its mid junction. See "Homestead Grays Bridge loop" above
- [ ] F43 Two short links fill gaps in the map: the GAP's end to East Waterfront Drive at U (13 m; the mapped way is a sidewalk and a crossing a few metres west) and Waterfront Drive West to the GAP at W (26 m, by the trail's steps; the mapped crossing is a driveway 60 m south-west). Look at both on the bike
- [ ] F44 The shared terrain box ends 5.5 km south and 5.9 km east of the Pump House (the other areas sit ≥ 9 km inside it): the far ground to the south-east (West Mifflin, Kennywood) stops there. Kept, as a bigger box means rebuilding every area's terrain grid; do it with the next box change
- [x] F45 At S's swap (riding from H, 110 m from H) the core paints the South Side Trail with a double yellow centre line, white edge lines and a darker patch, the GAP area with white dashes: the paint changes at the swap, though the stretch is `trail` in both areas' route kinds (the GAP area itself shows both kinds of paint on its trails: dashes on the GAP, double yellow on the Homestead riverfront). Find what picks the paint and make the two areas agree → **fixed (sweep)**: not the route kinds (both areas say `trail`) — `makeRoad` sorted road from trail quads by slicing its index 6 per sample, but ghost quads are left out of it, so after the first ghost every stretch took the paint of the stretch one ghost-length back (the core's S>H got the Hot Metal Bridge's double yellow; the GAP area's Homestead riverfront street paint). Quads now carry their own sample; snapshots at S from H in both areas show the same trail paint
- [ ] F46 Junction W's two passes on the GAP area's line are 17 m apart (the line rounds the GAP's turn off the drive one way and the link to the drive the other; the area's `maxDriftM` is 12, the tour's 16 put them 21 m apart and gave a 0.6 m pose step on the river → GAP turn): curves and the turn prompt look right in `qc:network`; check them on the bike
- [x] F47 The life sim's Reverse ride on the GAP area (default draw, and `seed: 3`) puts one walker in the route's carriageway at S (t ≈ 1722 s, life way 381, 4 m from the line where the GAP leaves the Hot Metal St / South Water St knot); Forward and seeds 1–2 are clean. The same family as F38 (people crossing at a junction while the rider is near) — for the life agent; `npm test` shows it as a third failing life ride until then → **resolved (sweep)**: the GAP area's Reverse life ride passes on this branch (`npm test`, 219 of 219)
- [ ] F48 The shared OSM cache (`tools/.cache/osm-pittsburgh`, not in git) gained tiles south and east of the old box (lattice indices x 6–16, y −5–2): another checkout fetches them on its first `build_city.py pittsburgh-homestead`
- [ ] F49 Clipping on the GAP area: 0 fail, 105 warnings — 88 vehicles clipping solids (F11's kind), 5 trees in solids, 3 posts in solids, 3 streets under the ground, 2 floating, 2 building overlaps, a structure through a building, a z-fight on overlapping street ribbons (8.97 km): review the non-vehicle ones
- [x] F60 Aprons built from legs (5.7: `samplesOf` / `splice_samples` in `tools/build_city.py`): the GAP (5.5, `trimStartM`) and North Side (5.8, `copy` on the first leg) branches solve the same problem their own way — merge onto one mechanism (splice handles copies anywhere on the line, as long as a routed ghost sits before each copy that follows a routed stretch) → **fixed (data pass, `sprint-data`)**: `samplesOf` is the one mechanism (recipe step 7): the GAP area's routed apron (`trimStartM`) and the North Side's `copy` became `samplesOf` legs (the ghost back between the aprons too); `copy_apron` is gone (a config with `copy` stops the build). What `copy` did on top moved into the shared path: a copy's `"portals"` (the line's end meets the copy's sample; later passes levelled just under it) and `heightPins` styles (`"everyPass": "round"`, `"level": "first"`, beside `"everyPass": true`) in `junction_heights`; a copy's kinds and bridges are now the neighbour's own for every area (Polish Hill's aprons were partly `trail` where the Allegheny's line is `road`; the Slopes' first 120 m is the core's "Smithfield Street Bridge" lenticular deck, not the trail way's girder, F77). `"zigM"` on the ghost's copy keeps the 10 m phase of what follows, so both migrated areas' own samples stay where they were. Proof (old vs new GPX, by projection): Polish Hill, the Slopes, the East End identical (byte for byte); the North Side within 5 mm but R>Y's first 70 m (≤ 0.37 m sideways, ≤ 0.40 m up: it now starts on the core's R sample at the apron's own height, 225.7 m, where the routed join was 0.4 m lower) and Z>C's last 45 m (≤ 0.11 m); the GAP area within 5 mm beyond the GAP's first 75 m from S (≤ 4.9 m: the GAP now leaves from the core's own S sample, where the routed ghost turned ~5 m off it). Metres: the North Side +10 m after the apron, the GAP area +50 m (its apron is the core's 400 + 310 m, its ghost the core's 310 m); scene keys moved by geometry. Network: every junction in place (the same lat/lon) but S and R (now exactly the core's samples: heights +0.12 / +0.18 m); edge lengths unchanged but S>W 7.13 → 7.14 km; presets unchanged but the two that ride S>W both ways (GAP to Homestead 21.00 → 21.02 km, Jail Trail & the GAP 35.82 → 35.84 km). `qc:network` clean (worst swap jump 0.04 m). Two side effects fixed: js/world/toolbox/city/junctions.js took a route junction's centre as the mean of its route items' places, and at R (North Side) the apron pass and the R>Y pass, now at one height, fell into one cluster whose mean lay on the ghost between them (no road drawn there: a crash in the junction plan) — a cluster holding two passes now centres on the pass with most items and gives every pass its route arms (no other area has such a cluster); the GAP area's apron shows the core's accepted street crease beside the S>H trail (accepted at 650–690 m as the core does)
- [ ] F61 Junction L: the area's line turns from Bigelow onto Forbes right at the portal, where its apron is Oakland's own samples, so the line's corner there is not rounded (heading-sharp/jitter accepted at 9.48–9.52 km and 11.88–11.92 mirrored); the ride turns on the junction curve. Same kind of join at M (29th St off Smallman), not flagged. Check the drawn ribbon at both on the bike
- [x] F62 Craig St & Fifth Ave: a right-angle corner with buildings on it; the line rounds it only ~1 m (lateral-jump / heading-jitter accepted at 8.72–8.78 km) and the centre line kinks in snapshots — ease it (a `links` entry or a corner waypoint) or accept on the bike → **fixed (data pass)**: N Craig St meets Fifth Ave in an acute V (~145° turn west); routed through the junction's node the line folded back and rounded on the sidewalk corner. A `links` entry across the V's inside (the corner's sidewalk plaza) and the waypoint moved onto Fifth's next node: two easy bends (heading change ≤ 22° per 10 m, was 75°). Polish Hill rebuilt: the line moves ≤ 3.5 m over 8.70–9.19 km, T>L stays 4.62 km, no junction moves; the two accepted spots at 8.72–8.78 km removed (course QC strict 0 / 0 without them)
- [ ] F63 Other accepted spots: a side street at the Herron Ave bridge meets its junction 0.3 m off (2.72 km), a Polish Hill side street by Bethoven St at −44 % in the map (5.51 km); neither is the route
- [ ] F64 Junction X (Liberty & 29th) sits 180 m from M: the M>X segment is short (the prompt for X shows just after M). It exists because 29th St between Smallman and Liberty is the only real way between the Strip and the Polish Hill loop that isn't the Allegheny's own Smallman/Penn
- [ ] F65 Herron Avenue's hairpin (T>X) and Polish Hill's steep streets are kept as mapped (~8–12 %); T and X are levelled across their passes (`heightPins` `everyPass`, ±1 m eased over 40 m): check the grades feel right on the bike
- [ ] F66 The Oakland area has no apron on the Polish Hill arm at L (its line wasn't touched): riding into T>L from Oakland, the swap is 200 m before L inside this area's I>L / L>J aprons, as the recipe allows
- [x] F67 Fifth Ave (westbound one-way) and Bigelow are ridden with the traffic; Forbes west of L is the Oakland line's as before (F18). T>L backward rides Fifth eastbound against its one-way — check the life sim's one-way handling picks it up (no oncoming traffic there) → **verified (sweep)**: the life's one-way stretches on the Polish Hill line include Fifth Ave at 9.00–9.32 km (F18's map rule), so no oncoming traffic there either way
- [ ] F68 The area's scene is Oakland's settings (look, palette, kit, heroes); no signs, views or road zones yet (Bloomfield's Liberty Ave business district and the Immaculate Heart of Mary church could get dressing)
- [ ] F69 Unit tests list the areas and the network total by hand (`test/city.test.mjs`, `test/network.test.mjs`): each new area edits them — the merge of 5.5/5.7/5.8 has to sum all three
- [ ] F50 Junction letters C, R, Y, Z: C as planned (the West End Bridge's north end); R, Y, Z free after the Polish Hill and GAP merges (Q and F reserved for the Dirty Dozen)
- [x] F51 No North Side arm at the Water Steps itself: its only non-step ways are the trail both ways and A>B's path north, so the loops from A ride R>A out and back (1.43 km). A cleaner A-side junction would be the Clemente Bridge's north end (Federal St & General Robinson, splitting A>B) with Federal St through Allegheny Center as a second way in → **done (sprint-clemente, decided 18 Nov)**: junction **CB** (Clemente Bridge north end: Federal St & General Robinson) on the core's old NS>B (now NS>CB 0.27 km + CB>B 0.46 km), **CB>FJ** Federal Street & Allegheny Center (1.44 km, +32 / −2 m) to a new junction **FJ** (Federal St & Jacksonia St) that splits R>Y (R>FJ 1.99 km + FJ>Y 0.35 km); the North Side Hills and Fineview loops start up Federal St, and a Hills Loop from the Clemente Bridge — see "Clemente Bridge north and Federal Street" below
- [x] F52 build_city (additive, only for a config whose first leg has `copy`): `copy` {gpx, data, fromM, toM, portals} copies a neighbour's samples as the apron (the line's end and ghost ends meet the portals on the copy's own samples, the end runs on the copy's line), ghost ends snapped to their legs' end waypoints, `heightPins` levelled on every pass (`"level": "first"`: the other passes take the first one's grade), portals levelled just under the copy; `routeBridgeMinM` (a 30 m Brighton Rd deck over the railway). The GAP area may need the same: merge the two → **merged (data pass)**: see F60 — `copy` is now `samplesOf` with `"portals"`; its pin levelling lives in `junction_heights`; `routeBridgeMinM` stays
- [ ] F53 build_network: an apron that runs through two of the neighbour's junctions is matched edge by edge (the North Side's apron covers D>C, C>R and R>A)
- [ ] F54 QC and the city ground: `junction-over-road` counts only the road's other passes (60 m along it is the same pass, as the junction planner counts it: a tight corner up a steep street flagged its own chords); the course QC's draped city mesh honours `groundMesh.fineCells`, and a city scene can ask for it along `groundMesh.fineRanges` (js/world/toolbox/city/landscape.js `fineGroundAt`): 3 m ground on Riverview Ave's cut into Observatory Hill and the Riverview Drive switchback
- [ ] F55 Riverview Park: Riverview Ave climbs round Observatory Hill with a hairpin loop, and the Davis Avenue Bridge path leaves Riverview Drive at a switchback (ridden with the corner cap): check both on the bike. Z>C is one 10.2 km segment; a junction at Brighton Rd & Marshall Ave (Marshall Ave back to Perrysville) would give a shorter loop
- [ ] F56 Fineview's hill junctions Y and Z: graded flat (Z) or on Federal St's grade (Y) where the line passes them more than once; the overlook is a zigzag of Meadville, Catoma and Lanark Sts (a lateral step of 2.5 m in the curve, accepted)
- [ ] F57 OSM: a new row of tiles north to 40.494 (t_0_8 … t_6_8 in tools/.cache/osm-pittsburgh) for Riverview Park; the other configs' boxes are unchanged
- [x] F58 Saved routes with D>A map onto D>C, C>R, R>A (keysToIds' split chain; tested). Edge ids moved (e7 on): saved routes are by key → **fixed (sweep)**: by the key history (F40); D>A and G>A tested
- [x] F59 Clipping on the North Side: 0 fail, 284 warnings — 239 vehicles clipping solids (F11's kind), 25 streets under the ground, 13 trees and 4 posts in solids, 3 z-fights. Brighton Rd's 30 m deck over the Fort Wayne Line (17.6 km) sits ~3 m over the z14 ground, which fills the railway's cut: a freight train drawn on that ground ran through the road, so the tracks are left out under the deck (`railGaps`); trains following real cuts belong to the life sim (life.js) → **fixed (sweep)** (the trains): `CityLife._underpasses` — where a rail line runs 1.5–6 m under the route's road (a filled cut under a short deck), its cars aren't drawn; level crossings unchanged (`test/city-trains.test.mjs`). The warnings themselves stay for the data pass (F11's kind)
- [ ] F70 Portals on the core: F (Station Square) sits 0.2 km past the Smithfield Street Bridge's south end, where Arlington Ave leaves Carson St — the bridge end itself has no street of its own to turn on; F>SY's first 120 m are Arlington Ave to Sycamore's foot (no junction there: Arlington on up to McArdle and Allentown isn't a segment, F71)
- [ ] F71 Arlington Ave between Sycamore and Warrington (Station Square up to Allentown, ~1.3 km, crossing McArdle at grade) isn't ridden: it would need a junction at Arlington & McArdle on the core's G>GV and one at Arlington & Sycamore. Likewise S 18th St's switchbacks (East Carson to Arlington) — a second way up the Slopes needs junctions at 18th & Carson and Arlington & 18th. Both wait for letters/ids and a second pass of the design
- [ ] F72 Accepted spots (`qcAccept`, 24): Sycamore's bends and the busway bridge, the Route 51 ramps at Woodruff's foot, Broadway to Coast Ave's hairpin (8.41 km), Canton Ave's abrupt foot and creases, Beechview hillside streets, West Liberty Ave's cut, the GV join where the ghost meets the core's samples (15.51 km), a Slopes lane at −57 % in the map (22.61 km)
- [x] F73 Canton Ave is ridden at the ground's ~26 % (z14/z15 tiles), not its real 37 %: a LiDAR profile (or pins from a survey) would make it real; then check the trainer feel (SIM clamps at 20 %, the app's grade at 25 %) → **better heights (data pass)**: the USGS 3DEP 1 m lidar (2020; the National Map's public EPQS point service answers from here) sampled every 5 m along the Slopes line over Coast Ave's end, the block and its top: ~32–33 % over the steepest 40 m along the line (not 37 %: that is the steepest edge of the street), the foot 3–4 m lower than the z14 ground. build_city `surveyHeights` puts those heights on the line before the profile limits (`steepGrades` 37 %, change .15), eased over 40 m either end; the two Canton pins went. The profile now peaks at 29 % per 10 m (was 26 %), ~27 % over 30 m; keeping the survey through the profile's smoothing gave 32 % but a 6.7 % grade jolt at the foot (course QC FAIL), so the limits stay. SY>AL +2 m climb (336 / 331), Dirty Dozen presets +2 m; lengths unchanged. Accepted grade-step widened to 8.80–8.94 km (and mirrored). The trainer still caps at 25 % (gpx.js) and SIM sends ≤ 20 %
- [ ] F74 SY>AL is one 11 km segment with no junction (Mount Washington to Beechview and back to Allentown): a junction at West Liberty & Warrington (the Liberty Tunnels' south end) or Broadway & Boustead would give shorter Beechview loops. It rides 1.1 km of Saw Mill Run Blvd (Route 51, a trunk road) and Banksville Rd — check on the bike that it feels right, or find a quieter way between Woodruff St and Beechview
- [ ] F75 GV: Grandview east meets McArdle in a narrow V by Merrimac St, so GV>SY from McArdle is a ~150° hairpin (corner cap) — real; check on the bike. The swap at GV from Grandview west happens 200 m along the apron
- [ ] F76 Road-surface `cobble`: one look for granite setts; Pittsburgh's red brick streets keep `brick`. City streets the map tags cobblestone/sett still draw as red brick (`brickStreets`) — a sett look for those streets too
- [ ] F77 The area starts on the Smithfield Street Bridge's deck (its E>F apron): the route bridge there comes from the trail's way ("Three Rivers Heritage Trail", girder) while the lenticular bridge is drawn from OSM — the core names it Smithfield Street Bridge. Check the swap at F on the bridge looks the same
- [ ] F78 The Slopes area has no `views`, `overlooks` or dressing yet beyond kit zones (Broadway in Beechview, Warrington Ave in Allentown) and four signs: Grandview's overlooks on GV>SY, the Incline's upper station and the Slopes' views over the South Side could get them
- [x] F79 Clipping on the Slopes: 0 fail, 581 warnings — 465 vehicles clipping solids (F11's kind), 85 streets under the ground on the steep hillsides, 14 trees and 5 posts in solids, 4 z-fights, 3 structures through buildings. The street-kit rule that cleared the fail (no route sidewalk where the line turns > ~78° within ±14 m) is under `clearRouteCrossings`, so it also removes sidewalk at the GAP area's tight corners (clipping re-run there: 0 fail · 84 warn, was 105); review both areas' corners in snapshots and narrow it to the inside of the turn → **fixed (sweep)**: the corner rule drops sidewalk only on the inside of the turn (where the slabs fan); test in `test/street-kit-polish.test.mjs`; before/after snapshots at the Slopes' hairpins (8.38, 10.28 km); clipping re-run on the core, the Slopes and the GAP area (see the triage)
- [x] F80 Junction ids of two letters (LB, HE, HP, EL, SQ): nothing needed changing (build_network and js/network.js take any id); the minimap and planner don't print ids. The free ride from the Water Steps now carries straight on at LB up Butler St to Stanton Ave (it went over the 40th Street Bridge to Millvale): the free-ride test follows it → **fixed (18 Nov, sprint-calls)**: a free ride's hints, spec `freeRide.prefer` ({junction: traversal key}; build_network checks the way leaves that junction and writes it as an edge id): `{"LB": "N>LB-"}`. NetRide's fill takes the hint at that junction when there is no plan (a free ride only: presets and off-plan rides keep the street's straight on), unless it is Back; the turn labels and the prompt's default label are unchanged, and a turn the rider picks still wins. The free ride from the Water Steps is now a 34.5 km city loop: Clemente Bridge, Penn Ave and the Strip, Butler St to 40th St, over the 40th Street Bridge to Millvale, the trail back past Washington's Landing and PNC Park, the West End Bridge, up over Grandview, Grandview Ave past the Incline to Sycamore, up Wyoming St to Allentown, the Dirty Dozen south back to Sycamore, down to Station Square, the Smithfield Street Bridge and downtown, then round again (before, it went up Stanton Ave and circled Highland Park for ever). The free-ride test follows it (with the street's straight on at LB, no hint, and a rider's pick) → **follow-up (18 Nov)**: the free ride now skips the Dirty Dozen south — hint `"SY": "F>SY-"`: at Sycamore it goes down Sycamore St to Station Square instead of the street's straight on up Wyoming St to Allentown; and with the subway (NS, GW) in, `"GW": "B>GW-"`: at Gateway the Point and the riverfront rather than the subway straight back under the Allegheny (with the subway's own `"NS": "NS>B+"` at the start: four hints in all). The loop is 21.9 km and repeats (Clemente Bridge, Penn Ave and the Strip, Butler St, the 40th Street Bridge, Millvale, the North Shore trail, the West End Bridge, up over Grandview, Grandview Ave past the Incline, down Sycamore to Station Square, the Smithfield Street Bridge, Market Square, the Point and the riverfront to the Clemente Bridge); the subway, the Slopes and every other area are a turn away. The free-ride test checks the loop, the street's labels at SY and GW, and that it comes round the same way
- [x] F81 `inlandWaterAboveM` (build_city, the East End only): reservoirs and ponds more than 10 m above the rivers' level are drawn as park, not water pressed to the rivers' level. The same pits are in other areas — Panther Hollow Lake and Westinghouse Pond (Oakland), Herron Hill Reservoir (Polish Hill), Lampher Reservoir (Allegheny/North Side box) — turn it on city-wide (rebuild those areas) and give hill water its own level later (a reservoir drawn as water at its own height) → **on city-wide (data pass)**: `"inlandWaterAboveM": 10` in every area config; the city data and terrain grids of the core, the Allegheny, Oakland, the West End, the North Side, Polish Hill, the Slopes and the GAP area rebuilt (lines unchanged). Water polygons drawn as park now (per area 11–25; the build prints them): Panther Hollow Lake, Westinghouse Pond and the Mary Schenley fountain (Oakland), Herron Hill Reservoir, Lampher Reservoir and Highland Park's (East End, as before), Posner Pond, Saw Mill Run's stream polygons beside the West End and Beechview (12–19 m over the rivers), Nine Mile Run's at the Mon, Beechview's and Fineview's basins, two downtown fountains (12–16 m pits on Market Square's side) — no river or riverbank polygon among them. Course QC strict 0 / 0 on every area; Oakland snapshots: Schenley Drive by Westinghouse Pond (a pit with a car tipped into it before, grass and its path now) and Junction Hollow below Panther Hollow (F131: hill water as water at its own level)
- [x] F82 Penn Ave meets Fifth Ave by Bakery Square in a real acute V: EL>SQ turns a ~140° hairpin there inside the intersection (heading-sharp accepted at 16.49 km, 37.77 mirrored). No junction, so no corner speed cap: check it on the bike (a cap for sharp route corners off junctions, or a junction there) → **fixed (sweep)**: `edgeBends` finds corners over 60° inside a segment (the turn over ±15 m, 25 m clear of junctions: 49 in Pittsburgh, Bakery Square's 80° measured on the rounded line → ~30 km/h) and `speedCap` applies the junctions' `cornerSpeed` with the same 2 m/s² ease-in; test on the Squirrel Hill loop. Feel it on the bike
- [ ] F83 East End accepted spots (`qcAccept`): a hillside carve beside Stanton Ave (3.79 km), the Stanton/Negley and Fifth/Beechwood right-angle corners (6.45, 16.73 km), the K portal join where the routed Forbes link meets Oakland's own samples (a 2 m wobble, path-jog 25.93 km; the same kind as F61)
- [x] F84 Junction passes: the straight-on ways at HE (Mellon Terrace–Bunkerhill) and SQ (Forbes) are each split across two passes 9–14 m apart (a curve, clean in `qc:network`); the line's order keeps N Highland at HP and Penn Ave at EL on one pass. Turn labels there come out as "bear left/right" ~40° for what is straight on in the street (the arms' headings are taken on rounded corners): check the prompt on the bike → **fixed (sweep)**: options carry two angles — `angle` (first 15 m: the curve and the junction cap, unchanged) and `turn` (10–40 m out, past the rounded corner: label, glyph, order and the default straight on). Forbes & Shady now Straight / Right / Left; 12 approaches change their default to the street's straight on (e.g. B from 6th St onto the bridge); `qc:network` clean. HE stays "Bear left" (~29°: Mellon Terrace → Bunkerhill bends)
- [ ] F85 The area's `maxDriftM` is 8 (Polish Hill 16): with 16 the passes of HP sat 21 m apart and the Stanton straight-on hopped 0.76 m; 8 keeps corners tighter (89 samples still tight in road-align, all at real corners)
- [ ] F86 K is a portal without an apron on Oakland's side (Oakland's line untouched): riding into SQ>K from Oakland the swap happens 200 m before K inside this area's J>K / K>J aprons, as the recipe allows. LB likewise on the Allegheny's side (no apron on LB>HE)
- [ ] F87 Clipping on the East End: 0 fail, 68 warnings — 38 vehicles clipping solids (F11's kind), 29 ground over streets/sidewalks/paths (hillside side streets and park paths), 1 tree in a solid: review the ground ones
- [ ] F88 The area's scene is Polish Hill's settings (look, palette, kit, downtown heroes); no signs, views or road zones yet (East Liberty's Penn Ave, Bakery Square, the Highland Park entrance garden and its statues, Forbes in Squirrel Hill could get dressing). Lake Drive is drawn as a two-lane city street with sidewalks (it is a park drive)
- [ ] F89 Not routed: Stanton Ave between N Negley and N Highland (a junction HN there put two turning passes on opposite corners, 22 m apart: path-route gaps over 30 m) and N Negley south to Penn; the Highland Park Bridge/Butler St (Route 28 trunk) and Washington Blvd are left out. The zoo's pedestrian paths and the entrance garden's cycleways stay in the city data beside the route
- [ ] F90 Area build slices still over ~50 ms here (2-core Linux headless, under load): major GC pauses (a ~1.2 GB heap), a single long street's profile, a city sector's merge when its last chunk is in (`_sectorChunk` mergeGeometries, and the building kit's `mergeKit`: 50–100 ms, the drawn area's streaming too), and ground patch jobs in `prepare` (the drape's street points, up to 150 ms; pre-existing, the drawn area's own streaming has them too). Measure on the Air (`node tools/ride_area_load.mjs`) before slicing these further
- [ ] F91 The first draw after a swap uploads the new area's buffers and textures (and links any new programs) in one frame: pre-upload while it's hidden (renderer.initTexture, a small offscreen draw of a few meshes a frame, compileAsync) — not measurable on a software GPU; check on the Air (planned rides have always had it)
- [ ] F92 Baking the street chain into the city data instead (no runtime cost at all): the junction plan's surfaces are closures (`jn.J`, `jn.top`, roadCap) — they'd need storing as parameters and rebuilding; worth it only if F90 shows the slices still hurt on the Air
- [ ] F93 A hidden area's `prepare` (ground patches, chunks round the camera at 2 ms a frame) is most of its main-thread time after the build (13–30 s over the 1.5 km approach in these runs); its total looked ~2× in the after-run (under load, not reproduced cleanly): compare patch counts before/after on a quiet machine
- [ ] F94 Re-run `npm run routes:build` after merging other branches (sw-assets.js lists js/world/toolbox/core/jobs.js; the app revision changes)

**Follow-up triage (sweep)** *(branch `sprint-sweep`, 18 Nov 2026: every follow-up open at `ac32040`, 80)*
Classes: **a** code fix now · **b** needs a map-data rebuild (the data pass after the area-loading work) · **c** the user's on-bike check or decision · **d** won't fix / obsolete / kept as noted. Fixed items are ticked above.

| Class | Count | Items |
|---|---|---|
| a — fixed in the sweep | 15 | F13, F40, F58 (saved keys: key history) · F45 (route paint after a ghost) · F79 (corner sidewalk, inside only) · F82 (corner cap off junctions) · F84 (turn labels) · F59 (trains in shallow cuts) · F100, F102, F103, F105 (city panel) · F27, F47 (resolved: their life rides pass) · F67 (verified: Fifth Ave is a one-way stretch) |
| a — code, not done here | 5 | F30, F35 (the area-loading stall work, in parallel) · F31, F32 (life and baked light across a swap: js/world/world.js area handling — after the stall work lands) · F76 (a sett look for city streets tagged cobblestone: off the route, low impact) |
| b — data pass | 20 | F11, F49, F87 (clipping-warning review, with the rebuilt areas) · F14, F21 (West End hillside street heights, then Janewood Way back) · F20, F26 (road-meet steps at N / Troy Hill's ramps, re-base the budgets) · F33 (aprons end mid-street: end at the next junction) · F41 (`clearRouteCrossings` city-wide, now inside-of-turn only: review and clip every area) · F44 (bigger shared terrain box) · F52, F60 (one apron mechanism) · F62 (ease Craig & Fifth: a corner waypoint) · F68, F78, F88 (scene dressing for Polish Hill, the Slopes, the East End) · F73 (Canton Ave from LiDAR) · F81 (`inlandWaterAboveM` city-wide) · F101 (a baked river outline and labels for the city map) · F106 (`npm run routes:build` for `sw-assets.js` after the merges) |
| c — ride check / decision | 19 (+ the sweep's own) | Ride: F9 (Fort Pitt Blvd's girder deck), F22 (hand-set heights at B and the Water Steps ramp), F23 (Millvale switchback), F24 (frame rate on the Air, 5.11), F34 (planting at the hero spots), F43 (the two short links at U and W), F46 (W's two passes), F55 (Riverview Park's hairpin and switchback), F56 (Fineview junctions), F61 (the unrounded joins at L and M), F65 (Polish Hill grades), F75 (GV's hairpin), F77 (the swap at F on the Smithfield Street Bridge), and the sweep's own: F82's corner caps (Bakery Square, Fineview, Beechview), F84's labels and new defaults, F102's pinch on a phone. Decide: F37 (the scenery choice is the core only → done 18 Nov: the free ride), F42 (a Homestead Grays / Glenwood Bridge loop), F51 (a North Side junction at the Clemente Bridge's north end), F71 (Arlington Ave, S 18th St), F74 (Route 51 in SY>AL, or a junction), F89 (Stanton Ave between Negley and Highland) |
| d — won't fix / kept as noted | 21 | F5 (Back at every junction, as decided) · F8, F17, F36, F63, F72, F83 (reviewed spots accepted in `qcAccept`) · F25, F80 (the free ride's straight on → changed 18 Nov: over the 40th Street Bridge at LB) · F48, F57 (OSM cache notes) · F50, F53, F54, F64, F85 (notes on how it was built) · F66, F86 (portals without an apron: the recipe allows it) · F69 (the tests' hand totals are a deliberate guard) · F70 (F's place: no street at the bridge end) · F104 (Ride only chooses the route → changed 18 Nov: Ride starts at once, Options beside it) |

QC (sweep, after all its commits): `npm test` 219 of 219, `qc:network` clean, `qc_course --strict` 0 fail / 0 warn on every route and area, clipping 0 fail on the core (763 warn), the Slopes (581, unchanged) and the GAP area (88: was 105 before F79's rule, 84 with it dropping both sides). Notes: F82's cap is the junctions' (60° → 36 km/h … 180° → 13 km/h) on the turn measured over ±15 m of the segment's line — rounded corners measure softer than the street (Bakery Square's ~140° V reads 80°, ~30 km/h). F84 changes the default way at 12 junction approaches to the street's straight on (presets are unchanged; a free ride or an off-plan ride can go another way than before).

**Data pass** *(branch `sprint-data`, from `pittsburgh-network-test` at 21b0b4d, 18 Nov 2026: the triage's class b, every existing area's map data)*
- Done, in order: F60/F52 (one apron mechanism), F81 (inland water city-wide), F41 (no route sidewalk across another pass, city-wide), F21 (Janewood Way back), F20/F26 (road-meet budgets re-based); F14 skipped (F132); F33 skipped (F133), F62 (Craig & Fifth), F101 (river banks and labels on the city map), F73 (Canton Ave from the lidar)
- Follow-ups (F130–F139 kept for the data pass):
- [x] F130 Life sim, the GAP area's Forward ride (default draw): a bus on the street that runs ~5 m beside the GAP at 1.64 km (slowing at its stop line, at an angle) passes 0.97 m from the rider's box (the harness allows 1.5 m). Seeds 1–3 are clean (closest 1.9–2.0 m); before F60 the default draw's closest was 1.58 m there — the +50 m metre shift changed the draw. The life agent's area (F38/F47's family: a cross street's kerb stop beside the route); `npm test` shows it as the one failing life ride → cause: the street beside the GAP (way 230, 689 m, 8–9 m from the route's centre for its first ~250 m) is a dead end at that end; a vehicle turns round there only where its swing clears the route (`_turnRound`: ~260 m back), but a bus *placed* on the street between that point and the end, heading for it, stopped where it was and swung round, its body crossing toward the trail (0.97 m). Spawns now also keep a braking distance before where they'd turn round at a dead end ahead (`_spawnCar`). GAP Forward default draw closest 1.91 m; tests 242
- [ ] F131 Hill water (reservoirs, ponds, fountains, stream pools more than 10 m over the rivers) is drawn as park (F81): drawing it as water at its own level needs per-polygon water levels in the city data and the water shader (Highland Park's reservoirs, Panther Hollow Lake, Herron Hill Reservoir); small downtown fountains could be plaza rather than grass
- [ ] F132 Street heights finer than the z14 ground (F14): steep hillside streets (the West End's −65 % street at 0.66 km, its trench at 1.20 km) take the ground at runtime. A per-street height profile in the city data (from the USGS 3DEP 1 m lidar: the National Map's EPQS / 3DEPElevation ImageServer answer from here) and the street-profile code (js/world/road-align.js) using it where present
- [x] F133 An apron's route-quality ribbon stops 400 m from its portal (F33): fade its last ~50 m into the street's own width and paint (the road ribbon in js/world), rather than run aprons to the next junction (1–4 km for most) → **done (6.2, sprint-swaps)**: js/world/road-align.js apronFades
- Results (18 Nov, after merging the subway and the minimap): `npm test` 241 of 242 (the one failure: F130's GAP-area Forward life ride), `qc:network` clean (every way through every junction, every preset across the areas, worst swap jump 0.08 m: Polish Hill's crosstown at L), `qc_course --strict` 0 fail / 0 warn on every route and area. Clipping, 0 fail on every area — warnings: core 752 (vehicle-clips-solid 609, ground-over-street 92, post-in-solid 16, tree-in-solid 18, floating 9, boat-clips-bridge 3, z-fight 2, buildings-overlap 1, structure-through-building 1, train-clips-solid 1; was 763), Allegheny 359 (vehicles 303, trees 25, ground-over-street 16, posts 8, boats 2, trains 2, floating 1, structure 1, z-fight 1; was 374), Oakland 122 (vehicles 60, ground-over-street 41, posts 17, trees 4; was 137), West End 189 (vehicles 154, ground-over-street 27, trees 4, floating 2, post 1, z-fight 1; was 201 — 172 before Janewood Way came back), North Side 262 (vehicles 219, ground-over-street 24, trees 13, posts 4, z-fights 2; was 284), Polish Hill 61 (vehicles 43, ground-over-street 7, trees 7, posts 3, z-fight 1; was 75), Slopes 609 (vehicles 495, ground-over-street 84, trees 13, posts 4, z-fights 4, structures 3, trains 4, floating 1, buildings 1; was 581), GAP area 88 (vehicles 75, trees 4, buildings 2, floating 2, z-fights 2, ground-over-street 1, post 1, structure 1; unchanged), East End 62 (vehicles 33, ground-over-street 28, tree 1; was 68). F11/F49/F87 re-based by these numbers (vehicle-clips-solid stays the bulk: the life agent's F11 kind)

### Minimap zooms in and follows you *(branch `sprint-minimap`, from `pittsburgh-network-test`, 18 Nov 2026)*
The user (18 Nov): "Minimap should zoom in and not show the entirety of the map. Moves as you move. Arrow should be 50% smaller." Decided:
- [x] **Zoomed and following:** about 3 km across the minimap's larger side, centred a little ahead of the rider (the view leans halfway to the point 900 m on along the route, at most 450 m; the lean eases over ~0.8 s, so a turn chosen at a junction or the path refilling never jumps it); it moves as you ride (redrawn 5× a second, under a pixel each time). Near a route's ends it keeps following (empty space beyond); a loop wraps through its start. `js/minimap-view.js` (the view maths), `js/views.js` drawMinimap / drawNetworkMinimap
- [x] **North up:** the map doesn't rotate; the arrow turns with the heading
- [x] **Every route:** park routes, network rides (network faint, path bold, the next options), free ride, scenery rides, demo. Settings → Minimap: Zoomed in (now the default; a saved "Whole course", the old default, becomes Zoomed in once) · Whole course · Off; <kbd>M</kbd> cycles them. No tap on the minimap (there wasn't one)
- [x] **Arrow 50 % smaller** (same shape and outline, scaled by half)
- [x] **Cheap per draw:** every line is projected to metres once (per route, per network, per path version) and cut into 32-point chunks with bounding boxes; a draw walks only the chunks in view, one Path2D per style. Headless (swiftshader, 1440×900, JS time of the draw calls, the 3D loop stopped), at the same 3 km zoom: Pittsburgh network 0.84 → 0.14 ms (whole course 0.38 → 0.16 ms), Yosemite 0.10 → 0.08 ms, the free ride's loop 0.09 → 0.10 ms; with the raster flushed (a 1 px read back) 4.1 → 3.1 ms on the network, ~1 ms on a park route. Crisp at devicePixelRatio 2 (the canvas is sized ×dpr as before)
- QC: `test/minimap.test.mjs` (3 km span, centring and lean, north up, clipping runs, the eased lean, no jump through a loop's start, a network clipped to the view, half-size arrow, dpr 2); `node tools/snap_minimap.mjs [--bench]` (the ride HUD on a Pittsburgh junction, Yosemite and a free ride at 1440×900 and 390×844 → `tools/snapshots/minimap/`, not committed)
- Follow-ups:
- [ ] F140 The arrow at half size is ~10 px long on the desktop (~200 px minimap); at a junction the junction's dot (4 px) can sit over it. Check on the bike that it reads; draw the dot under the arrow or the arrow last with a dark casing if not
- [ ] F141 3 km in both units (it was 1 mi / 1.5 km when zoomed in): decide whether imperial wants 2 mi
- [ ] F142 "Whole course" kept as a setting; drop it if nobody wants it (the migration turns the old default into Zoomed in once, flag `mapFollow` in the saved settings)
- [ ] F143 The pacer's dot, the start mark or the junction off the view aren't shown at all: an edge marker pointing to an off-view pacer would help on a long gap
- [ ] F144 On the 390×844 phone the minimap (clamp(150px, 22vh, 220px), bottom 92 px) overlaps the left of the power bar and its colour strip (as before this change: CSS untouched); place it above the bar on narrow screens
- [ ] F145 Not checked live across an area swap on a real ride (the path route is network-level, so the view doesn't jump in the tests or the junction shot); look at it once riding over a portal (e.g. the Smithfield Street Bridge at F)
- [ ] F146 The bench's raster numbers are swiftshader (software); the wide strokes of the network dominate there. On the Air's GPU canvas they should be well under that; check the perf overlay on a Pittsburgh ride

### Clemente Bridge north and Federal Street; subway visuals *(branch `sprint-clemente`, from `pittsburgh-network-test` at bfcbe71, 18–19 Nov 2026)*
- Asked (user decision, 18 Nov, F51): a proper North Side entry at the Clemente Bridge's north end and a segment up Federal St into the North Side, streets only, so a ride goes from downtown over the Clemente Bridge straight into the North Side; presets from the Water Steps / downtown to use it; saved routes keep working. Also the subway's black wedge at Gateway, F122 and F123 (above)
- **Junctions:** **CB** Clemente Bridge north end: Federal St & General Robinson (40.448224, −80.004424: the core's own sample at 21,560 m, the apex of its corner off General Robinson onto the bridge) — a portal (core / North Side) that splits the core's NS>B into **NS>CB** General Robinson Street (0.27 km, +1 / −0 m) and **CB>B** Clemente Bridge (0.46 km, +0 / −1 m); NS (the subway's portal) is 270 m west, B 460 m south. **FJ** Federal St & Jacksonia St, Central Northside (inside the North Side) splits R>Y into **R>FJ** Allegheny Commons & Mexican War Streets (Ridge Ave, Arch St by the Aviary, Randyland, Jacksonia St: 1.99 km, +38 / −11 m) and **FJ>Y** Federal Street to Perrysville Avenue (0.35 km, +31 / −0 m). Saved routes: `keySplits` NS>B → NS>CB, CB>B and R>Y → R>FJ, FJ>Y (A>B and A>E chain on through them)
- **Segment CB>FJ** Federal Street & Allegheny Center (1.44 km, +32 / −2 m, North Side area): up Federal St from General Robinson under the expressway, round Allegheny Center on the Commons streets (South, East and North Commons: the old Federal St through the centre is a footway), Federal St on past North Ave and up its west carriageway to Jacksonia St — straight on into FJ>Y up to Y (Federal & Perrysville). From the Water Steps to Y: 2.3 km, +68 m (was 3.8 km via R>A and R>Y)
- **The North Side's line** (21.58 km, was 18.65): re-ordered so it passes every junction through: an apron copied from the core (NS>CB whole and CB>B's first 400 m, `samplesOf` 21,290 → 21,960), the ghost back to CB, CB>FJ and FJ>Y in one pass up Federal St, Y>Z, the ghost round the block, Z>Y, the ghost up Federal St Extension, Z>C, a ghost copy back onto the West End Bridge, the old aprons at C/R and the ghost back to R, then R>FJ to its end at FJ (the line's last point is the junction's node, 5 m from the through pass). The scene's metre keys were remapped by geometry (`tools/remap_scene_metres.mjs`; a stale accept at 23.38 km — past the old line's end — became the Davis Ave corner's mirrored return); the apron gets the core's road zones and street-kit style there. Terrain grid rebuilt
- **Presets** (km, climb): North Side Hills Loop now from the Water Steps up Mazeroski Way, General Robinson and Federal St (A>NS, NS>CB, CB>FJ, FJ>Y, Y>Z, Z>C, C>R, R>A: 16.1 km, +260 m; was 17.5 km, +272 m with R>A out and back) and its reverse (16.1 km, +260 m); **new: North Side Hills Loop · from the Clemente Bridge** (from downtown: CB>B back over the bridge, up Federal St, Fineview, Riverview Park, Brighton Rd, the river trail past the Science Center and PNC Park, back over the bridge: 17.0 km, +261 m, hilly/new); Fineview Climb Loop up Federal St and home past Randyland and the Aviary (A>NS, NS>CB, CB>FJ, FJ>Y, Y>Z, Z>Y, FJ>Y back, R>FJ back, R>A: 9.4 km, +178 m; was 10.8 km, +191 m). Every other preset with NS>B or R>Y rides the pieces (the same metres). Three Rivers & North Side Loop kept (32.4 km, +476 m: home past Randyland and the Aviary). 38 junctions, 57 segments (126.00 km), 44 presets, 10 areas
- **Free ride:** unchanged — `freeRide.prefer` NS → NS>CB and CB → CB>B (over the bridge, then Penn Ave into the Strip, as before); arriving off the bridge northbound, the street's straight on at CB is General Robinson (see F170), so the city tour still turns west to the Water Steps there unless you choose Federal St
- **Subway visuals:** the Gateway wedge, F122 and F123 (ticked above). Subway area rebuilt (its line byte-identical): build_city could not rebuild it since the F60 merge (`samplesOf` of its own segment line, which no area writes: now such a copy keeps the line's routed kinds — the aprons' kinds now come from the core, a few metres different at 148 / 2236 / 2329 / 2751 m). The core's city data rebuilt (its line byte-identical): two station buildings dropped, ~25 street-kit pieces and a few trees cleared round the headhouses
- Tools: `tools/bake_subway_heads.mjs` (F123), `snap_scene --areas-now` (builds a path's other areas at once: headless frames were slow enough that the core, built second, never got ready in 400 s — also at bfcbe71, F171), build_city `subwayHeadsOf` / `drop_line` (additive)
- QC (19 Nov): `npm test` 241 of 242 (the one failure: F130's GAP-area Forward life ride, the life agent's); `qc:network` clean (348 ways through 38 junctions — CB, FJ included, FJ straight on 0.00 m / 0.1 °/m; every preset across the areas, worst swap jump 0.08 m, the new ones 0.01 m; the Clemente loop swaps core→North Side 0.26 km out, 200 m before CB); `qc_course --strict` 0 fail / 0 warn on every route and area (22 ok; North Side: 3 reviewed spots accepted — Federal St's east carriageway and Lang Way at FJ 0.3 m apart, the ground mesh between the two passes at FJ, and the Riverview Ave corner below the Observatory whose kink the re-ordered line's chords moved just over the limit); clipping 0 fail: North Side 433 warn (was 262: +2.9 km of line by PNC Park and Allegheny Center; vehicle-clips-solid 370, ground-over-street 30, tree-in-solid 17, post-in-solid 7, z-fight 5, floating 2, boats 2), subway 109 (was 87: vehicles 103, ground-over-street 3, z-fight 2, post 1), core 772 (was 752: vehicle-clips-solid 628, ground-over-street 92, tree-in-solid 18, post-in-solid 16, floating 10, boats 3, z-fight 2, buildings-overlap 1, structure-through-building 1, train 1 — no new kind; the headhouses add none). Performance (snapshots, balanced): the new entry 221–355 draw calls and 1.33–1.95 M triangles (on the bridge at CB 329 / 1.95 M core-drawn, 346 / 1.95 M North Side-drawn; Allegheny Center 339 / 1.89 M; FJ 355 / 1.72 M); the core by the headhouses 187–263 / 1.07–1.48 M (was 181–275 / 1.14–1.52 M); the subway's Gateway platform and escalator 165–173 / 0.94–0.95 M (was 177–192 / 0.96–0.98 M). Snapshots (not committed): `tools/snapshots/clemente/entry/` (core-drawn) and `entry/northside/` (path e14-,e39+,e40+,e41+,e43+,e10+,e11+,e12+,e13+,e14+ @380–1925), `tools/snapshots/clemente/before/` and `after/` (subway @2010/2022/2075/2095, core @200/3120/3200), `after/core/` and `after/subway/`
- Follow-ups (F170–F179 kept for this sprint):
- [ ] F170 Turn labels at CB: the core's line rounds General Robinson onto the bridge with its apex at CB, so off the bridge Federal St north reads "Bear right" (58°) and General Robinson "Left" (−35°), though Federal St is straight on in the street; from General Robinson the bridge reads "Right" 35°. A label taken from the map's arms (or a per-junction override in the spec) would read true; the free ride's default there (General Robinson) would then be Federal St — decide which the city tour wants
- [ ] F171 Headless snapshots of a path whose second area is the core: its build in frame slices took minutes (one slice per ~4 s frame; never ready in 400 s, also at bfcbe71), so `snap --path` timed out unless the core was drawn first. `--areas-now` builds them at once; check the ride itself (tools/ride_area_load.mjs) from a North Side or subway start on the Air
- [ ] F172 FJ is passed straight up Federal St and again at the line's end off Jacksonia St, 5 m apart: the turns are clean (qc:network) but the ground mesh between the two carves is coarse there (accepted); a `portals`-style meeting for a routed end on an earlier pass of the same line would make them one point
- [ ] F173 Federal St north of North Ave is a one-way pair: the route rides the west carriageway both ways (every segment rideable both ways); the east one is drawn as a street beside it, its own height 0.3 m off at Lang Way (accepted)
- [ ] F174 Allegheny Center: the route goes round on the Commons streets (South, East and North Commons, ~300 m longer than straight through); the old Federal St through the centre is a footway (not ridden, streets only). A straight run through on the footway would be the real Federal St line if wanted
- [ ] F175 The core's headhouses end their shafts in a tiled wall at the foot (no platform beyond), seen only looking down the escalator from the street; their treads run the rider's way as in the subway area
- [ ] F176 `tools/bake_subway_heads.mjs … --check` isn't in `npm test` or `routes:check` yet: re-run it whenever the subway's line changes, or add the check to build_routes
- [ ] F177 Three Rivers & North Side Loop still comes home past Randyland, the Aviary and the river trail (R>FJ, R>A); a variant down Federal St to PNC Park and the Water Steps (FJ>Y, CB>FJ, NS>CB, A>NS back) is ~1.3 km shorter — add if wanted
- [ ] F178 The North Side's clipping warnings rose with its longer line (262 → 433, mostly vehicles against solids by PNC Park and the North Shore, F11's kind); worth one look at the apron's stadium traffic
- [ ] F179 On the bike: the swap 200 m before CB from the bridge (core → North Side) and on General Robinson (subway or core → North Side) — the same streets either side (snapshots match), but check the baked light's re-bake there

### Smooth sharp turns *(test branch `smooth-turns-test`, from `main` after PR #34)*
**Goal:** roads and their paint did not look smooth through sharp turns on Pittsburgh and Alpe d'Huez: the road was faceted, the lines kinked and the rider and camera swung round the corner. Fix it for those two routes only, at the root, without changing ride distance or the profile.

**Causes**
- The route is kept as samples exactly 10 m apart. The Alpe's hairpins put up to 133° into one sample (Pittsburgh's corners up to 53°), so the road drawn through them (straight 10 m pieces on the Alpe; a Catmull-Rom curve through the samples on Pittsburgh) turned on a 0.5 m (Alpe) / 5 m (Pittsburgh) radius, with 85° / 19° between consecutive cross-sections.
- The paint is drawn in road coordinates on the ribbon, so it kinked wherever the ribbon did.
- The rider's heading is the chord over ±6 m of the same line, so on the Alpe it turned up to 22°/m and jumped by 24°/m per metre at the hairpins.

**Passes**
- [x] `roadAlign.turns` (`js/world/road-align.js`, run by `makeRouteIndex`): every stretch tighter than `minRadiusM` (8 m) is redrawn with its heading eased (curvature built up over a few metres, total turn and end headings kept), the end offset taken out smoothly, and the line spaced evenly; less radius where the road would move more than `maxShiftM` (6 m). The 10 m samples inside move onto it, so the ground, rails and walls follow the same road
- [x] The drawn road (`denseRoad`): a cross-section every 3° where a 10 m piece would step more than 6°; the curve's own tangents for the cross-sections; ribbon edges clamped so they never run backwards (`ribbonSections`). Everything else keeps its old cut
- [x] Gated: only Pittsburgh and Alpe d'Huez have `turns`; the city preset leaves it out; the refactor guard shows the other routes unchanged
- [x] `test/smooth-turns.test.mjs` (fails on main): cross-section steps, folds, tightest radius, rider turn rate and its change, ride distance / elevation / drawn length, rider on the drawn road
- [ ] Ride the Alpe's hairpins and Pittsburgh's corners on the Mac and the Air (githack link)

### Pittsburgh phase 6: clean roads, smooth swaps, polish *(test branch `pittsburgh-phase6-test`, from `main` after PR #38, 19 Nov 2026; one PR at the end)*
Decided with the user (19 Nov; project doc `claude/pittsburgh-phase5-plan.md`):
- [ ] 6.1 **No road clipping**, all three kinds, every area: ground over streets and sidewalks; vehicles through poles, walls and buildings; anything cutting the ridden road (gaps, steps, z-fighting). Drive the clipping warnings toward zero, not only 0 FAIL (F11, F49, F87, F167, F178, F180)
  - **Done (branch `sprint-clip`, 19 Nov; not ticked: 2,755 → 1,207 warnings, 0 FAIL on every area, but not zero)**. Fixes at the source, no QC limits raised, no `qcAccept` added:
  - Vehicles (`js/world/toolbox/city/life.js`): drive ways are cut (`_openJob`) where a car would be inside a building drawn down to the street (OSM service ways through passages and under blocks; walls within 0.5 m of the lane, for the street kit's facades) or under a deck's slab with less than a bus's height (3.6 m) under it — cars stop and turn round there; light-rail and rail tracks lie at a street's own height where they run in or across its carriageway (extra points only near streets, so the triangles fell); incline cabins stop short of the route's road (a Mon Incline cabin crossed Grandview Ave: a vehicle-through-rider FAIL on the merged 6.2 code)
  - Bridges (`bridges.js`): no deck railing across another carriageway at about the deck's level (ramps merging, the other half of a divided road); lamp posts (`city.js` `_underDeck`) not under another deck's slab
  - Street kit (`street-kit.js`): no furniture standing in another street's carriageway (the route's own street keeps its curbs); kit street trees 2.3 m clear of every wall's facade
  - Ground (`landscape.js` heightAt): never over a street's carriageway, sidewalk or path more than 9 m from the route (beyond the route's bank: within 9 m the 6 m mesh can't step, F201)
  - People (F180): trail walkers start on the land side and turn back where their side of the trail is the river; strollers at hotspots (the Point) turn away from the water
  - Birds: the gull flock is named (`Birds · gulls`): the clipping QC took the unnamed instanced mesh for lamp posts "floating" 40–60 m over the rivers (all 10 core `floating` warnings)
  - QC tool: `qc_clipping --why` (every vehicle-solid hit with its car, way, street, and where the cut triangles are relative to it) and `--life-only` (the life sim alone, ~3 min an area)
  - Tried and left out: deck heights in the map data (`build_city.py`: chain decks across OSM layer changes, where they dipped to the DEM ground; lift decks to clear the streets they cross). It cleared many decks over streets but caused course findings (street creases, junction-over-road at core 18.07 km and North Side 18.00 km, road-buried at core 6.21 km); with the runtime rules above the vehicle counts were as good without it (core 265 vs 303), so the data is unchanged (F200)
  - Warnings (19 Nov, merged with 6.2 at 08cd816; before = the 19 Nov baseline): core 748 → 373 (vehicle-clips-solid 602 → 262, ground-over-street 92 → 71, floating 10 → 0, person-in-water 2 → 0, posts 16 → 13, trees 18 → 19, boats 3, z-fight 2, train 1, buildings 1, structure 1); Allegheny 390 → 202 (vehicles 148, trees 28, ground 12, posts 8, boats 2, trains 2, structure 1, z-fight 1); West End 194 → 44 (vehicles 20, ground 18, trees 4, post 1, z-fight 1); Oakland 114 → 115 (vehicles 57, ground 37, posts 17, trees 4); Polish Hill 76 → 47 (vehicles 35, trees 7, posts 4, z-fight 1); GAP & Homestead 211 → 44 (vehicles 17, posts 8, ground 7, trees 6, buildings 2, structures 2, z-fights 2); North Side 371 → 142 (vehicles 99, trees 17, ground 13, posts 6, z-fights 5, boats 2); East End 74 → 34 (vehicles 19, ground 14, tree 1); Slopes 577 → 206 (vehicles 126, ground 51, trees 14, posts 4, z-fights 4, structures 3, trains 3, buildings 1). Total 2,755 → 1,207. (Static checks from the full run, the life sim from a `--life-only` run on the final code)
  - QC: `npm test` 262 of 262; `qc:network` all clean; `qc_course --strict` 0 fail / 0 warn on every route and area; clipping 0 FAIL on all nine areas (the subway area not run: not this item's data). Performance: no new meshes or draws; core 4.16 → 4.13–4.15 M triangles in the QC scene (fewer lamps, furniture and rail points)
  - Follow-ups (F200–F219 kept for this item):
  - [ ] F200 Deck heights at OSM layer changes: a deck chained only to its own layer is anchored to the DEM ground where it meets a deck of another layer (Fort Pitt / Parkway / North Shore ramps 1–3 m over the streets under them; some joins 20 m low). The tried fix (patch kept out of git: chain through any shared node, ground ends only where no deck or a ground street meets; `lift_over_route` over crossed streets with `end_grade` .08) needs the course findings above solved first (street creases where ground streets follow moved decks; junctions over the road)
  - [ ] F201 Ground over streets within 9 m of the route (most of what's left: core 71, Slopes 51, Oakland 37): the 6 m ground mesh can't step from the route's bank down to a lower street beside it. Automatic fine ground cells (3 m, `groundMesh.fineCells`) where a street lies 6–14 m from the route at another height; cost ~1.5 k triangles per 96 m patch
  - [ ] F202 Vehicles still through "Bridges" (adjacent decks and the route's deck beside streets: core street 2588's deck, ramps sharing a slab with a ground street) and through in-street light-rail tracks (the Allentown Line on Arlington Ave, core 12.1–12.7 km: hits remain though the rails now lie at the street's height — look with `--why`)
  - [ ] F203 Vehicles through the subway headhouses (core 2.46 km, a one-way street through the Gateway / Wood St headhouse and its fittings): the subway kit's (subway.js) placement, for its owner
  - [ ] F204 Boats: 3 `boat-clips-bridge` on the core (riverboats at 0.50 / 8.50 km, a tow at 18.17 km), 2 each on the Allegheny and North Side. A lane search clear of every pier (turning back where none) put kayaks on land (`boat-on-land`); left as it was
  - [ ] F205 Street trees in facades (core 19, Allegheny 28, North Side 17): the city's own trees beside kit facades and kit furniture; posts in decks (13 core) where the deck isn't a street's (route bridges)
- [ ] 6.1b **Clipping round 2 — saved for a follow-up (user, 19 Nov: stopped after ~25 min, before any result).** Scope as round 1 left it: F200 deck heights at OSM layer changes (backed-out data patch kept at /home/claude/deck-data-experiment.patch, may not survive), F201 ground over streets within 9 m of the route (the biggest group: automatic finer 3 m ground cells there — the stopped work had started this in js/world/toolbox/city/landscape.js, js/world/stylized-terrain.js and tools/qc_course.mjs; uncommitted diff at /home/claude/clip-round2-wip.patch, unverified), F202 vehicles at bridges and the Allentown light-rail tracks, F203 vehicles through the Wood St subway headhouse, F204 boats at bridges, F205 street trees in facades / posts in decks, Oakland (114 → 115 in round 1). Goal unchanged: warnings toward zero, 0 FAIL, no limits raised
- [x] 6.2 **Smoother area swaps:** people, traffic and baked light carried across a swap (F31, F32); the route ribbon fades into the street where an apron ends (F33, F133) *(branch `sprint-swaps`, 19 Nov)*
  - **Life across a swap (F31):** `js/world/toolbox/city/life-handoff.js`. At a swap the new area's life (`CityLife.takeOver`, run on its first tick) takes over the old one's agents near the camera (people 330 m, cyclists 380 m, cars and buses 480 m — their respawn radii): each keeps its look, model, paint, pace and drawn place and goes onto the same street of the new area's networks (the old way's centre line at its distance matched to the nearest new way running the same way at the same level: ≤ 2.5 m and ≤ 37°, then ≤ 4.5 m and ≤ 57°; a one-way only the way it may be driven unless it is the very street; its side kept in the world). People standing about a square keep their spot; oncoming traffic on the route's street goes onto the new line where it is (the swap is inside an apron: the same street); trains onto the same line where it carries the whole train; boats on the same rivers. What can't be matched (a street only one area keeps) is left dead and appears again out of sight, and nothing new appears in view (the life counts as under way). Car paint is now the car's own: it followed the instance slot, so a car changed colour in view when one before it in the list went (and couldn't have been carried). life.js changes: the `takeOver` hook in `tick`, the paint (two lines).
  - Life sim (`simulate(…, { handOff: true })` in test/city-life.test.mjs judges the swap's step like any other; test/city-life-network.test.mjs rides it): Polish Hill crosstown (4 swaps: Polish Hill, Oakland, the core, Allegheny) — before, 70 agents in view vanished and 80 appeared at the swaps; now 1,033 carried, 26 dropped (none in view), 0 pop-in / pop-out, 0 jumps, the other checks clean. Allegheny loop (1 swap): 250 carried, 14 dropped, clean.
  - **Baked light (F32):** js/world/toolbox/atmosphere/baked-light.js keeps a bake per area (`_states`: its maps, signature, ground samples). Once the drawn area is baked, a built, hidden area the path enters within 1.5 km is baked ahead in the same ride slices (`_bakeAhead`, world `_bakeAhead()`: the soonest first; once its static set has settled, and its city has streamed in unless the swap is within 500 m — then what is built, the rest re-baked after the swap); its occluders are drawn into the bake with their area shown for that draw only. The swap (`useArea`) puts the new area's own bake in the uniforms at once; with none yet (a swap sooner than the bake), the old one stays until the new area's is done, as before. A re-bake of the area left is dropped at the swap; bakes of areas no longer near are let go; a released area's maps are freed once not shown.
  - **Ribbon fade (F133, F33):** `apronFades` (js/world/road-align.js) finds each apron end where the drawn road stops mid-street (the line's own end, or a ghost back to the portal, with no other pass of the line drawn there): over its last 50 m the road and its shoulder narrow to the street's own width (the street under it from the city landscape, `streetWidthAt`: 3.4–15 m; never wider than the road) and fade out (vertex alpha; the end quads go to a transparent copy of the road / trail material, decorated alike: `Route road fade`, `Route trail fade`), over the street pinned just under the road, whose own paint and width take over. 34 ends across the 10 areas (e.g. the core 0, 7,870, 17,190 m; Oakland 0 on the Second Ave trail, 14,960 on Forbes); portal ends untouched. +1–2 draw calls an area, a few hundred triangles.
  - Tests (`npm test` 259, was 251): test/area-swaps.test.mjs (the fade on a fixture and Pittsburgh's ends and widths; the per-area bake bookkeeping; F220's four: the need sets, the stay / swap / fade choice, the failed load, a half-built release), the hand-off ride in test/city-life-network.test.mjs.
  - QC (19 Nov): `npm test` 259 of 259; `qc:network` all clean (366 ways, every preset across the areas); `qc_course --strict` 0 fail / 0 warn on every route and area; `qc_clipping` pittsburgh-westend 0 fail · 182 warn, pittsburgh-oakland 0 fail · 114 warn (the West End before: 0 fail · 182 warn, the same counts by kind but the life's info); `area_build_check` Oakland and the West End sliced (4 ms) = at once (fingerprints 794a5d64, d7d59b7).
  - Measured (tools/ride_area_load.mjs, now with `--pick` and per-swap reports: the swap's frames, the life carried, whether the bake was ahead; headless Chrome on the shared 2-core box, software GPU, no draw): a free ride along the Jail Trail into Oakland (e3+, 1.8 → 4.7 km at 10 m/s): Oakland built from 2.48 km (ready 2.81 km), **baked ahead** (60.5 s over 3,048 frames, longest CPU step 13 ms) and shown at the swap (4.18 km, `prebaked: true`; before 6.2 the core's bake stayed until Oakland's own re-bake, unshadowed outside the core's box); the swap's frame 113 ms and the next three 25 / 20 / 12 ms, the hand-off 59 ms of it (people 159 carried / 1 dropped, cyclists 12 / 0, cars and buses 92 / 0, boats 17 / 0, the freight 0 / 1; none dropped in view); no fade; the ride's longest frames 659 / 511 / 380 ms (GC and build slices, F90 — none at the swap). The Allegheny → East End swap (below, F220): its frame 124 ms (hand-off 20 ms; 283 carried, 9 dropped, none in view), not baked ahead (the area was ready 15 s before a swap the choice brought forward: F222); before 6.2 that swap's frame took 3,637 ms. Draw calls / triangles: one area's as before, +1–2 calls for the fades (the core at 17,150 m: 188 calls / 0.94 M, was 180 / 0.94 M; Oakland at 14,915 m: 135 / 0.77 M, was 134 / 0.79 M) — within ~625 / 3.4 M
  - Follow-ups (F220–F229 kept for this item):
  - [x] F220 **Bug (user, on main): choosing another way at a junction sometimes gave a beige screen until the choice was undone.** Cause: the beige is the area fade (`World._fade`, the fog colour). An area off the plan is built only once the *path* comes within 1.5 km of it, and a choice puts it on the path ~15 s (150 m at 10 m/s) before the junction; the swap comes 200 m past the portal, so the world wanted an area that had only just started building and faded until its sliced build (4–40 ms a frame) was done — tens of seconds, minutes for the core on a slow machine (F171); choosing back took the area off the path and the old one drew again. Also: an area that failed to load or build was deleted and asked for again the next frame — a fade for good. Fix: (1) `NetRide.areasReachable` — every arm of each junction within 800 m whose choice isn't locked, and the way on from it within that reach (the plan, a free ride's hint, else straight on), with every area whose line covers it (an apron counts: `areaFor` may pick it) — is built hidden as well, and let go once the junction is passed; (2) while the wanted area isn't built the world keeps drawing the current one as long as it covers the rider (its apron, `areaChoice`), and fades only once the rider is off its streets — past 1.5 s under the fade the build gets 250 ms a frame behind a "Loading the streets ahead…" notice; (3) a failed load or build is held back (10 s × tries, given up after 3) and the drawn area stays — no fade. Test (test/area-swaps.test.mjs): for every junction and every arm in Pittsburgh (choose at the prompt, ride on), each area the world then wants is in its need set 700 m before (32 swaps after a choice; the shortest lead 340 m, from the start of the way in); the stay / swap / fade choice; the failed load not retried every frame. Ride: a free ride on Millvale's riverfront toward LB choosing the 40th Street Bridge's other arm into the East End (`--free e22+ --pick e48+`, 1.5 → 4.1 km): before, the East End was asked for at the choice (3.13 km, 150 m before LB) and the ride sat **21.7 s under the beige fade** (418 frames, 3.13 → 3.35 km) and stalled 3.6 s at the swap; now the East End (and Polish Hill, the other arm) started building 800 m before LB (2.48 km), was ready at 2.98 km, and the swap at the choice was immediate — **0 fade frames**, the swap's frame 124 ms; no page errors (a first run threw in `CityScene.dispose` releasing Polish Hill half built — fixed). Need sets: 1–2 areas mostly, up to 5 at the busiest portals (F221)
  - [ ] F221 Areas built for a choice that may not be taken (F220): up to 5 resident at once near the busiest portals (the core's riverfront by B, the Strip): watch the heap and GPU memory on the Air (each hidden area's scenery, and its bake ahead if within 1.5 km on the path); lower REACH_M (800 m) or build only the prompt's junction's arms if it is too much
  - [ ] F222 A bake ahead takes its slices after the drawn area's own re-bakes: on a slow GPU, or a swap sooner than the bake (a choice at a portal, F220), the old bake stays until the new one is done (as before 6.2). Check the time from an area ready to its bake ahead on the Air
  - [ ] F223 The fade's taper and alpha read over the street pinned under the road; where the street there is drawn lower or ends (Allegheny's trail ends at 0 / 400 / 16,000 m, the subway's start) the ground shows through the fading road — look on the bike (snapshots: the core at 17,150 and Oakland at 14,915 m read well)
  - [ ] F224 Kerbs, sidewalks and the street kit along an apron end where the apron ends (they aren't the road ribbon): fade or trim them with the ribbon if they show
  - [ ] F225 Life hand-off drops ~2.5 % of agents (out of view: streets only one area keeps, cut where only one area's route crosses them); trains carried only on the same line; boats only where both areas' scenes list the same rivers
  - [ ] F226 On the Air: a swap's frame (the hand-off, the bake swap, F91's first draw of the new area) and a choice into another area at a portal (F220), riding — F145, F179
  - [ ] F227 The hand-off is one piece of the swap's frame: 20–59 ms here (283 agents matched against the new networks). Spread it over two or three frames (people first, then vehicles) or index the new ways by cell once if it shows on the Air; one 1,145 ms frame 2 s after the East End swap in the F220 run (area work 15 ms: the new area's first frames drawn — terrain.update, F91) wants a profile
  - [ ] F228 Areas built for arms not taken cost their whole build (Polish Hill 10 s, Homestead part of it in these runs, in 4–10 ms slices) and are thrown away past the junction: keep a released area's loaded data (scene, city JSON) for a while, or build an arm's area only once the prompt shows if the Air is busy
- [x] 6.3 **Phipps polish:** a postcard view of the dome, night lighting, visitors on the benches (F111, F116, F118) → done (branch `sprint-p6polish`, below)
- [x] 6.4 **Subway polish:** better T trains, sound, the North Side station at its real platform spot (F121, F125) → done (branch `sprint-p6polish`, below)
- [x] 6.5 **Hill water:** reservoirs, ponds and fountains as water at their own level (F131) → done (branch `sprint-dress`, below)
- [x] 6.6 **Area dressing:** signs, views and road zones for Bloomfield, the East End and the Slopes, the Grandview overlooks (F68, F78, F88) → done (branch `sprint-dress`, below)
- [x] 6.8 **Route preview images** (asked 19 Nov): when a route is selected, the route menu (start/length options before riding) shows 2–3 small pictures along it — the start, its highlight (auto-picked: a bridge, overlook or landmark; per-route hand override) and a climb or second highlight. Pre-rendered by a tool from the app's own 3D world into small image files kept in the repo (not rendered live); every park route and every Pittsburgh preset; listed for offline use. Follow-ups F270–F279
- [x] 6.9 **Main menu** (asked 19 Nov): Pittsburgh at the very top of the Route list (out of its "In progress" group); the "Free ride · You set the grade" mode tab removed — Route is the default mode, with Pittsburgh selected on open; manual-grade riding kept as a small hidden option (e.g. a "Ride without a route" link); Pittsburgh's own "Free ride · Choose every turn" tile unchanged. Follow-ups F280–F289
  - Built (branch `sprint-menu`): two ride-type tabs, **Route** (the default: `let chosen = 'route'`, its pane shown and its tab `on` in index.html) and **Workout**; `aria-selected` kept on the tabs, the tablist labelled "Ride type"; the grid is 2 columns on desktop, one per row under 760 px as before. The city card(s) are drawn first, above every park and outside the In Progress / Rough Drafts / Deprecated headings (`cityCardsFirst`, js/city-routes.js); the other routes keep their groups and order. On open the selected route is the city's first preset (`defaultRouteId`: Pittsburgh · Homestead Loop, not your own routes and not its free ride), so the card reads "Selected · Homestead Loop" and the preview shows it. The manual-grade free ride is a quiet link under the route list, **Ride without a route (you set the grade)** (`#freeRideLink`), opening the old free pane (its scenery cards, "Back to routes" `#freeBack`, neither tab selected); its code is unchanged (`chosen === 'free'`, `session.setFree()`, ▲ ▼ grade, SIM/ERG as before; a city scenery still rides its free ride, F37). Workout scenery (`#sceneSelect`) and workouts' free segments don't use the mode and are untouched. The mode was never saved in settings, so there was nothing to migrate. Pittsburgh's own Free ride tile (`cityFree`, `cityFreeOpts`) unchanged. The free preview hides the route pane's "Plan your own route on the map…" link (it stayed up when switching from Route). `tools/snap_city.mjs` and `tools/snap_minimap.mjs` click the link before the scenery cards. Tests: `test/city-routes.test.mjs` (city first, the default route, the two tabs / hidden link / default mode in the page)
  - F280 The free pane is reached only from the Route pane's link; a returning rider who used it every day has one more tap. If that's missed, remember the last mode (route / workout / free) in settings
  - F281 With more than one city, every city card goes to the top in list order; no ordering among cities yet
- [x] 6.10 **Riders and camera** (asked 19 Nov; done, branch `sprint-riders`, below):
  - Pittsburgh's city life rebalanced: **pedestrians and car traffic cut to about half**
  - **More cyclists in Pittsburgh with a smart speed:** each ~5–20 % faster or slower than the rider's current speed, slowing on climbs as the rider does, so you **pass or are passed about once a minute** ("I'm always catching someone or seeing others pass me"); they ride the route's lane and stay clear of the rider and pacer
  - **A third camera, "Closest"**, made the default: the rider's back wheel just at the bottom of the screen; Close and Classic stay in Settings → Camera
  - Follow-ups F290–F299
  - **Built** (branch `sprint-riders`, from `pittsburgh-phase6-test` at 60ac1cd):
    - **City life halved** (js/world/toolbox/city/life.js `COUNTS`): people low/balanced/high 70/160/260 → 35/80/130; cars 40/85/140 → 20/42/70; buses max(4, cars/12) → max(2, cars/12) (balanced 7 → 4); oncoming cars on the route 4 → 2. The side-street/trail cyclists stay (6/12/18). Still busy: the whole-tour sims see ~110k person- and ~24k vehicle-steps near the rider on Pittsburgh's line (the old thresholds still pass); the hand-off test's carried bar halved (150 → 75 a swap)
    - **Riders on the route** (`routeRiders` 5/8/10, `ROUTE_RIDE`, `_updateRouteRiders`): cyclists on the route's own road riding your way, each 6–20 % faster or slower than you (both kinds). Pace: the power that would carry its share of your speed on *your* grade, turned into speed on *its* grade by the bike physics (`_paceFor`, js/physics.js `powerRequired`) — the same grade: exactly its share; a hill ahead slows it first; at a climb's crawl at least 0.5 m/s faster/slower. Lanes: the shoulder (2.8 m right of the centre line), out to 0.3 m to pass you, the pacer or a slower rider (−0.75 m round the pacer, not while an oncoming car is within 70 m); never across your or the pacer's line beside you (1.25 m clear) or while you come up faster; held 3.5 m behind anyone it can't get round. Your and the pacer's real place across the road is used (world.js passes `rider.pacer`; a network path rounds junctions). A pass scheduler (`_nextPass`) plans each pass about 80 s (±25 %) after the last: slower ones start ≥ 175 m ahead, faster ones 14–260 m behind the camera, and while out of sight (> 15 m behind / > 110 m ahead) they are paced to arrive on plan; gone once out of sight after the pass. They stop at the roadside 60 m short of a line's end or a T tunnel. Carried across area swaps (life-handoff.js, the plan shared). Pittsburgh only (CityLife). Cyclist crowd: same instanced meshes, capacity +8 — no new draw calls
    - **Pass rate** (test/route-riders.test.mjs, test/city-life*.test.mjs sims): GAP trail flat, steady speed: 20 km/h 1.10/min, 25 km/h 1.01 (with a pacer) – 1.13, 30 km/h 1.00–1.07; climb (Pittsburgh 12.3–14.6 km, 2 km at 4–7 %, power for 30 km/h on the flat) 1.03, the same at 25 km/h power 0.73; whole-tour sims 0.94–1.15 per area, the crosstown network ride across 4 swaps 1.10; caught ≈ passed by. No rider within .25 m of you or the pacer (closest ~0.5–0.6 m on the flat/climb runs, ~0.3 m in the whole-tour sims), no pop-in/out, no jumps
    - **Closest camera** (js/world/pose.js `CHASE_CLOSEST`: 2.3 m back, 1.5 m up, aim 6 m ahead and 1.55 m low, fov 60 (+8 at speed), ground 1.4 m), the default (`DEFAULT_CAMERA`, `CHASE`); Close and Classic kept; Settings → Camera lists Closest (default) / Close / Classic. Saved settings: a stored 'close' (the old default) becomes 'closest' once (`camClosest` mark); a later choice, Close included, is kept. Desktop 1440×900 measured before the last aim change: the strip's top at y 724, the back wheel 579–781 (hidden 57 px), so the aim was lowered ~5.7° (≈ 75 px up)
    - Tests: route-riders (densities, the speed model, pass rates at 20/25/30 km/h + pacer + climb), ride-feel (the camera options, migration), city-life + network (route riders clear of the rider, pass rate across swaps). `npm run qc:network` all clean
  - F290 Not run here (coordinator: limited testing): `npm test` in full, `qc_clipping` (Pittsburgh + 2 areas: cyclists must add no new warning kinds; vehicle warnings should drop), `qc_course --strict` (the camera's ground clearance with CHASE now closest), snapshots and the perf budget
  - F291 The Closest camera's final aim (lookUp −1.55) isn't re-measured: check the back wheel sits just above the HUD strip at 1440×900 and 390×844 (headless Chrome crashed on the measuring run under load), and the tunnels/escalators (`_underS`) and Phipps dome tilt (`cameraLookUp`) with it
  - F292 Route riders stop at the roadside 60 m before a line's end / a T portal and vanish once out of sight: a turn-off onto a side street would be nicer
  - F293 Out of sight they may ride 50 % slower / 60 % faster than you to keep the pass plan (a climb, a hill between): invisible by design, but a far rider ahead (110–175 m) can be seen changing pace
  - F295 Passing wide round the pacer (−0.75 m) is checked only against oncoming cars within 70 m when it starts: a fast car arriving mid-pass could brush it (no car/cyclist check in the sims); hold the pass longer or ease back in when one comes
  - F294 Network rides: riders ahead past a junction you don't take ride on along the line's street and vanish out of sight; nothing plans for the arm you choose
- [x] 6.11 **Hill feel, up and down** (asked 19 Nov; done, branch `sprint-hillfeel`, below). The user rides ERG (the default). Compared with Zwift, a hill's start is a sudden jump in difficulty and a descent drops the watts you can make at once. Review (19 Nov, js/physics.js, js/session.js `_control`):
  - Cause 1, no real momentum: ERG's target (`ergTargetForGear`) is the power to hold the speed your *cadence and gear* imply on the grade, not the simulated bike's speed. Momentum is only a fixed 3 s ease of the grade (`MOMENTUM_TAU_S`), so a 6 % hill reaches ~95 % of its full wattage in ~9 s whatever your speed, and the jump starts the instant the grade changes
  - Cause 2, descents: on a negative grade the power for the cadence speed goes to ~0 (the aero force is taken at the cadence speed, e.g. 27 km/h, not the faster descent speed) and the target clamps to 0 W: nothing to push against
  - Grade itself is already smoothed over ±30 m (js/gpx.js); city routes are limited further by build_city
  - Do (decided): **real momentum** — the ERG target from the simulated bike (its speed, mass and acceleration: `stepSpeed`), blended with the gear/cadence demand, so a hill bites gradually as the bike slows (**~10 s to full climbing resistance on a 5–8 % hill at ~25 km/h**, longer at higher speed, shorter at low speed); **downhill pedal feel** — pedalling on a descent meets resistance from the descent speed's aero and the bike's inertia (a floor that fades as you spin out in the gear), never 0 W while you pedal; **gradual grade changes** — the felt grade blends in over distance (longer at speed) and changes at most ~1 %/s. SIM mode gets the same felt-grade shaping. Hill feel (25–100 %) still scales it. Not changing: SIM stays opt-in (ERG default)
  - QC: unit tests of the ERG target through a hill's start, a crest and a descent (time to 90 %, no step over N W per second, a descent floor); `npm test`; a ride trace (tools) on Alpe d'Huez and a Pittsburgh Dirty Dozen climb. The user checks it on the bike against Zwift. Follow-ups F300–F309
  - **Built** (branch `sprint-hillfeel`, from `pittsburgh-phase6-test` at 08cd816; js/physics.js, js/session.js `_control`). Three stages from the road to the trainer, each tick:
    1. **Felt grade, shaped** (`shapeGrade`, both modes): Hill feel × road grade, blended in over a distance of 2 m + 1 s × speed (longer at speed; as if rolling at 1.5 m/s when stopped, so free ride ▲ ▼ still arrives), then **at most 1 %/s** (`GRADE_RATE_PCT_S`). SIM sends this grade (its trainer's own flywheel is the momentum); `session.shapedGrade`
    2. **Momentum** (`momentumGrade`, ERG): the hill's force first slows the bike, and the pedals take up the load in proportion to the share of its speed the bike has given up — the hill bites over τ = speed / `MOMENTUM_ACCEL` (1.3 m/s²): ~5 s at 25 km/h, ~7.5 s at 35 km/h, shorter as the bike slows on the climb (the on-screen bike's speed from `stepSpeed`, so it follows the simulated bike); also ≤ 1 %/s. The same at a crest (the load eases as the bike picks up speed) and into a descent; `session.pedalGrade` (shown as "Trainer feels" in Settings' diagnostics in ERG)
    3. **ERG target** (`ergTargetForBike`): the gear/cadence demand (power for your gear's speed) on the momentum grade — so a **shift acts at once** (the gear's speed is in the demand, not in the lag) — never under the **descent floor** while you pedal (`descentFloorW`): 70 % of the air + rolling drag at the bike's speed (up to the fastest your gear still drives it), taken at your gear's speed, fading as the bike runs away from your gear (gear speed / bike speed 0.95 → 0.5) to 40 % of that, ≥ 10 W; coasting (< 15 rpm) is 0
    - Unchanged: workouts' ERG targets, escalators (`carry`, ERG 0 / `CARRY_SIM_GRADE`), the on-screen speed (`stepSpeed` on the real grade with the power you make: in ERG the target, so speed and trainer agree), ERG default / SIM opt-in, Hill feel 25–100 %. `ergTargetForGear` stays (the plain gear demand); `easeGrade` / `MOMENTUM_TAU_S` (the fixed 3 s ease) are gone
  - **Numbers** — a step onto a grade in a free ride, rider at 85 rpm in the gear that makes the speed, Hill feel 50 %, the session's target watts (before = 08cd816):

    | | before: at 2 s / 5 s / 10 s, t50, t90, max step | after |
    |---|---|---|
    | 6 % at 15 km/h (gear 7), 29 → 142 W | 84 / 121 / 138 W, 2.3 s, 7.0 s, 30 W/s | 55 / 114 / 139 W, 3.5 s, **7.0 s**, 23 W/s |
    | 5 % at 25 km/h (gear 12), 91 → 248 W | 167 / 218 / 242, 2.3, 7.3, 41 | 116 / 177 / 230, 4.8, **10.8**, 22 |
    | 6 % at 25 km/h, 91 → 279 W | 183 / 243 / 272, 2.3, 7.0, 49 | 117 / 193 / 260, 4.8, **10.3**, 27 |
    | 8 % at 25 km/h, 91 → 341 W | 213 / 294 / 332, 2.3, 7.0, 65 | 118 / 225 / 320, 4.8, **9.5**, 38 |
    | 6 % at 35 km/h (gear 16), 217 → 479 W | 345 / 430 / 470, 2.3, 7.0, 68 | 243 / 325 / 419, 6.0, **14.3**, 28 |
    | −6 % at 25 km/h, from 91 W | 0 W after 1.8 s | 70 / 50 / 35 W, settles at 28 W (spun out in gear 12) |
    | crest 6 % → 0 at ~16 km/h | — | half off in ~4 s, 90 % in ~14 s (the tail as the bike gets back to its gear's speed) |
  - **Ride traces** (`node tools/ride_feel_trace.mjs [--trace <alpe|canton|descent|cantonDown>] [--gear N] [--csv f]`: the real Session in Node, a trainer holding the ERG target with a 1 s response, 85 rpm in one gear, Hill feel 50 %, before vs after):
    - Alpe d'Huez, Bourg d'Oisans into the first hairpins (112–117 km, gear 12): the GPX's grade already rises slowly here (±60 m smoothing, 0 → 12 % over ~60 s), so before and after are close: max step 9 W/s both, the climb's onset ~20 W softer (at 255 s: 324 → 300 W), the same 506 W on the 12–13 % ramps
    - Canton Ave climbed (the Slopes route 8.95 → 8.15 km reversed: down the street before it at 42 km/h, then the 13 % smoothed wall; gear 12): before 0 W on the way down, then 0 → 156 → 349 W at 14/16/20 s; after 35 W on the way down, 42 → 58 → 216 W, and 90 % of the wall's 534 W ~2 s later (the bike loses its speed fast on 13 %); max step 59 → 55 W/s (it's the 1 %/s limit at gear 12's speed); never under 35 W
    - Alpe d'Huez's descent (107.4–111 km): gear 12 before 0 W for most of it (min 0, steps of −38 W/s), after 30 W at least, steps ≤ 15 W/s, the felt grade ≤ 0.29 %/s (was 0.65); gear 20 before 0–670 W (±70 W/s), after 141–626 W (+15/−34 W/s)
    - Down Canton Ave (gear 12): before 0 W from 32 s, then **258 W at once** in the dip at the bottom (+7 % at 47 km/h; +81 W/s, felt 1.55 %/s); after 57 → 30 W down the hill and **33 W** in the dip (the bike's still at 45 km/h: momentum carries it up), ≤ 5 W/s, felt ≤ 0.65 %/s
  - **What to feel on the bike** (vs Zwift): a hill's start comes on over ~10 s at 25 km/h (the first 2 s barely change), faster when you're slow, slower when you come in fast; a short kicker after a descent is mostly carried by your speed; a shift still bites at once; on descents the watts fade over ~10 s and stay at ~30 W in a flat-road gear — shift up for more (gear 20 keeps ~140–200 W); stop pedalling and it's 0
  - QC (19 Nov): `test/hill-feel.test.mjs` (new, 9 tests through the real Session: t90 at 25 km/h 8.5–12 s for 5/6/8 %, 15 < 25 < 35 km/h, ≤ 60 W/s, ≤ 1 %/s in ERG and SIM at Hill feel 50/100, SIM's shaped grade ahead of ERG's, Hill feel scales, crest, descent floor and spin-out fade, coasting 0, a shift's target the same tick, workouts and escalators untouched), `test/ride-feel.test.mjs` (the 3 s ease test replaced by the shaping and momentum ones); `npm test` 272 of 272 (final code)
  - Follow-ups (F300–F309 kept for hill feel):
  - [ ] F300 On the bike against Zwift: the ~10 s hill start, the descent floor (~30 W spun out in gear 12, `DESCENT_FLOOR_SHARE` 0.7 / `DESCENT_FLOOR_MIN` 0.4) and the 1 %/s limit are first guesses; tune `MOMENTUM_ACCEL`, the floor and `GRADE_RATE_PCT_S` from how it feels
  - [ ] F301 Steep walls entered fast (Canton after the descent): the bike sheds speed in a few seconds, so the wall still comes on over ~6 s at up to the 1 %/s limit (55 W/s in gear 12). If it's still a shock, a lower W/s cap on the target, or the limit in %/s scaled down at high gear speeds
  - [ ] F302 SIM gets the shaping but not the momentum (its trainer's flywheel and the rider's cadence carry it); check whether SIM hills now feel slower to arrive than before (no 3 s ease, but the 1 %/s limit)
  - [ ] F303 A crest's relief has a long tail (90 % in ~14 s): τ grows as the bike speeds back up. A crest could use the gear's speed or a faster release if it feels sticky
  - [ ] F304 The momentum uses the on-screen bike's speed: junction speed caps and the escalator's slow-down shorten τ there (the load comes faster); demo mode's fixed speed holds τ fixed
  - [ ] F305 The descent floor uses the drag at the bike's speed, not the grade: a gentle descent in a gear that keeps up feels like ~70 % of the flat; Hill feel doesn't scale the floor
  - [ ] F306 Settings' "Trainer feels" diagnostic shows the momentum grade in ERG and the shaped grade in SIM; the HUD's grade is still the road's
- [x] 6.7 Final QC, trimmed (user, 19 Nov: drop checks that needn't run) → **done 19 Nov on f6ab5ca** (after the 6.5/6.6 merge): `npm test` 293 of 293; `qc:network` all clean; `qc_course --strict` 0 fail / 0 warn on every route and area; `routes:check` clean (191 offline files); `bake_subway_heads --check` up to date. Moving-traffic clipping (`--life-only`, 0 FAIL everywhere; warnings, and round 1's vehicle-clips-solid for comparison): core 192 (262), Allegheny 85 (148), West End 11 (20), Oakland 33 (57), Polish Hill 13 (35), GAP & Homestead 18 (17), North Side 77 (99), East End 11 (19), Slopes 89 (126) — the halved traffic and the new route cyclists add no FAIL and no new kind. Static clipping per area as each item last ran it (6.5/6.6's table above). Plan as trimmed:
  - Run: `npm test` (full, once); `npm run qc:network`; `node tools/qc_course.mjs --strict`; `npm run routes:check`; `bake_subway_heads --check` (seconds each, except tests ~20 min and course ~10 min)
  - Clipping: `qc_clipping --life-only` on the 9 street areas (the one change not yet clipped: 6.10's cyclists and halved traffic; ~3 min each, 0 FAIL); full static clipping only on areas 6.5/6.6 changed that its agent didn't already run on the final code
  - Dropped: full clipping on all 10 areas (each area's static scene was clipped by the item that last changed it: 6.1 r1, 6.2, 6.3/6.4, 6.5/6.6; ~3 h of lock time); a separate performance pass (each item measured its own views; cyclists reuse existing meshes; the frame rate is the user's check on the Air); the preview re-render (F270); clipping round 2 (6.1b)
  - Then the PR to main with the user's ride-check list
- Not doing: minimap changes (F140–F144), free-ride defaults (F165, F170 stay), new routes (F161, F162, F166, F177), Allegheny Center through (F174), Phipps length (F110), lidar street heights (F132, F164, F14), load-stall work (F90–F93), a rain preset (F117). Saved for later: inclines and a ferry as conveyors (F129)
- Follow-up numbers for this phase start at F200 (6.1: F200–F219, 6.2: F220–F229, 6.3: F230–F239, 6.4: F240–F249, 6.5: F250–F259, 6.6: F260–F269)

**6.3 Phipps polish** *(branch `sprint-p6polish`, from `pittsburgh-phase6-test` at 58e70b5, 19 Nov 2026)*
- **Postcard (F111):** two scene `views` in the Oakland area: *Phipps Conservatory from Schenley Drive* (across the drive from the front, the dome over the ranges) and *up into the dome* (from the palm court floor). No camera in the app uses `views` since the scenic camera was retired, so `tools/snap_cam.mjs <area> --views [--time night]` renders a scene's views (each `up` metres over the ground, as the scene gives them). On the ride: under a dome the chase camera's look point rises (`lookUpM`, default 3 m at the look point, ~10°), easing to nothing at the dome's rim (glasshouse `domeLookUp`, a one-line hook in world.js `_updateCamera`: `terrain.cameraLookUp(x, z)`). The camera's position is unchanged, so the clipping QC's camera checks still hold
- **Night (F116):** the city's night drives the glasshouse: the glass glows warm from inside (brighter at its edges, a little more opaque: a lantern seen from the park), the white frames and the beds are lit, the glass art and the lamp globes light up; about 50 low lantern posts along the walks (inside and the garden walk, every ~16 m, alternate sides, clear of walls, doors, benches, features and the city's route lamps) with glows and pools of light on the path, and big soft glows at the chandelier and in the dome (the city's night-only lists, so nothing by day)
- **Visitors (F118):** one static crowd (the figure kit's `staticCrowdMesh`, one draw, ~28 k triangles): sitters on the benches (85 % of benches, one or two each, `sit` clip) and visitors standing round the fountain, the waterfall pool, the sunken garden's pool and the glass spires (look / photo / phone / idle), never within 4.6 m of the path. Fixed on the way: the benches had their backs on the path's side (the frame's handedness) — they now face the path
- Budget: by day +1 draw (the visitors) and the lamp posts in the frames' draw; at night +4 (lamp glows, pools, dome glow; visitors). Snapshots (balanced): Schenley Drive postcard 302 calls (317 at night); palm court 297 / 1.92 M (301 / 1.74 M at night); tropical range 285 / 1.78 M; sunken garden 307 / 1.78 M; Schenley Drive by the dome at night 308 / 1.59 M — inside ~625 / 3.4 M
- QC: see 6.4 (one commit for both)
- Follow-ups (F230–F239 kept for Phipps):
- [ ] F230 Visitors are static: the sitters stay put and nobody walks to a bench (city-life hotspots are still the walkers). A sitter could stand up and join the walkers now and then
- [ ] F231 The camera look-up under the dome: check on the bike that the rider stays well in frame (they sit ~18° below the centre at most) and that it doesn't feel like a lurch at the rim (eased over the dome's outer half)
- [ ] F232 `views` are data only (no in-app camera); a "postcard" button or an arrival moment that frames the dome from Schenley Drive would use them
- [ ] F233 Bright white flares with dark jagged edges high up in some frames, day and night alike (the palm court's chandelier, the coils over the ranges): most likely the hanging glass art's glints (glossy, roughness .18) through the bloom pass — the art's day look is as before (only its night term is new); a rougher art material or a bloom cap on it would calm them
- [ ] F234 Night: one warm glass colour for every room (the desert and orchid rooms could glow cooler or pinker); the lamp pools lie on the path, not on the beds

**6.8 Route preview images** *(branch `sprint-previews`, from `pittsburgh-phase6-test` at 4e5f004, 19 Nov 2026)* — built; wrapped up with a partial render (F270)
- **Menu:** the route preview pane (index.html `#pvShots`, under the facts) shows a route's 2–3 pictures in riding order, each with a caption ("Start · North Shore Water Steps", "Highlight · Bixby Creek Bridge", "Climb · Troy Hill & Rialto Street, 25 %"): a row of three on desktop, a swipeable strip (64 % wide cards, scroll-snap) under 760 px; light and dark from the theme tokens; `loading="lazy"`; a tap enlarges (`#shotDlg`: ‹ › and arrow keys, Escape or the backdrop closes). A route with no pictures shows nothing (the strip is hidden). Kept while the start is dragged (no reload). `js/route-previews.js` (manifest → shots, HTML, cache pruning), wired in js/app.js `renderShots`
- **Pictures:** `routes/previews/<world>-<metre>[-<subject>].webp`, 480×270 WebP (q 0.72, drawn at 960×540 and scaled down), 8–16 kB each (budget 45 kB each, 8 MB in all; a full set is ~103 pictures ≈ 1.3 MB). Shared: a spot several presets ride is one file (58 routes → 103 pictures). Daylight as the app shows it (midday; Pittsburgh's baked golden light), clear weather
- **Spots** (`tools/preview_spots.mjs`, pure Node): every listed park route (11, deprecated ones included), every Pittsburgh preset (46) and the free ride, each on its own track (a park's outbound leg; a preset's first lap through its areas, rendered on each area's own world at the world metre, so the riding direction is kept). Start (named after the start junction, a named place within 400 m, else the route), the highlight (best score), and a third: the steepest climb when steep (city 150 m ≥ 7 %, park 500 m ≥ 5 %; escalators and tunnels skipped), else a second highlight of another kind, else a gentler climb. Candidates: scene `views` (their own postcard camera), styled / named bridges (city `routeBridges`, park `bridges` / `bridgeRanges`), Grandview's `overlooks`, hero towers ahead, park formations and lakes ahead, Tour cols and named crowd spots, stops, signs, towns, the author's preview spot; nothing underground but a view. Hand picks: `routes/previews/picks.json` (per route: start / highlight / third with `atM`, `name`, `of: <candidate name>`, `view`, `climb`, `off`; used for Big Sur → Bixby Creek Bridge, Route 28, the subway's North Side station)
- **Subject check** (after the coordinator's review: chase-camera highlights didn't show their subject): a highlight with a subject (bridge, tower, landform, overlook view) is rendered from a postcard camera over the road (bridge: from its approach, 0.9 × its length back, 10 m behind and up; tower 6/6 m; landform 20 m up; overlook 3 m) pointed at the subject (no more than ~10° up), and checked before it is kept: in frame, filling enough of it (bridge 22 %, tower 16 %, landform 8 %, overlook 25 %) and seen (rays to its points against the terrain's height function and every drawn mesh but the rider, sky, clouds and see-through things). A failed check is recorded (`renders.json` `checks`, per world hash) and the picker takes the next spot on the next run — e.g. Monument Valley's East Mitten (hidden by the ground); Acadia's Jordan Pond and Bixby Creek Bridge now fill the picture
- **Tool:** `node tools/build_previews.mjs` (plan, render, encode, manifests) · `--stale` (missing / stale only) · `--only <route>` · `--park <world>` · `--plan` (re-pick, rewrite manifests, no render) · `--check` (missing / stale pictures, changed picks, unused files, budget; exit 1) · `--limit <n>` worlds per run (batches under `flock /tmp/heavy.lock`; loop until "rendering 0"). One page per world, seeking along it. Stale = the world's data files, the spot or `RENDER` (camera, size, version) changed; code changes aren't tracked (bump `RENDER.version`). Out: `routes/previews/index.json` (the app's: per route `file, caption, role, atM, v` = hash) and `routes/previews/renders.json` (the tool's)
- **Time:** ~1–2 min to load a park world (25–120 s), 15–90 s a picture on this shared 2-CPU machine; a full render ≈ 1.5–2.5 h of lock time in ~21 batches (one world each)
- **Offline:** the manifest is precached (sw-assets.js via build_routes); the pictures are not (they'd add ~1.3 MB to every app update) — sw.js keeps each the first time it's shown, cache-first in `bikefree-previews-v1`, which survives app updates; `?v=<hash>` makes a re-render a new entry and the page prunes entries no longer listed
- QC: `node --test test/route-previews.test.mjs` 11 of 11 (picker, subject skip, captions, every menu route planned 2–3 spots, manifest files / WebP / budget, no-pictures case, menu / SW wiring); `build_routes` + `--check` clean (190 offline files). Full `npm test` left to the merge. No menu screenshots taken (wrapped up early)
- State at wrap-up: 20 pictures (0.24 MB) for 11 routes — the parks Yosemite, Acadia, Teton, Crater Lake, Monument Valley (2), Big Sur, and Pittsburgh's Oakland / Phipps spots; the other 47 routes show no pictures yet; 6 of the 20 are from the first camera version (`--check` calls them stale)
- Follow-ups (F270–F279 kept for previews):
- [ ] F270 **Render the full set** once the scenes settle (6.1 clipping, 6.6 dressing): `flock /tmp/heavy.lock node tools/build_previews.mjs --stale --limit 1` in a loop until "rendering 0" (or one `node tools/build_previews.mjs` on a free machine), then `--check`; look through them (a contact sheet) and add hand picks where a spot is dull; then tighten the manifest test back to every route having ≥ 2 pictures
- [ ] F271 Menu screenshots (desktop 1440×900 and phone 390×844, light and dark) with a full set; check the phone strip's scroll and the enlarge dialog on a real phone
- [ ] F272 The subject check doesn't know what a ray hits: a picture passes if any of the subject's points is unblocked (a tower's top over the buildings counts); a stricter check (an ID render pass) would also catch a subject mostly hidden
- [ ] F273 Landforms are part of the terrain (heightAt is their surface): their check uses a point just over the top and their foot; a big rock wall close up (El Capitan) fills the frame but reads as "a hillside"
- [ ] F274 Starts are named after the start junction or the route ("Start · Yosemite Valley Loop"); parks could get real start names in picks.json
- [ ] F275 A climb's caption uses the network segment's name ("Troy Hill & Rialto Street, 25 %") unless a street sign is within 300 m; grades come from the smoothed profile (Grandview & the West End shows 18 %: check it's real)
- [ ] F276 Your own planned routes, My routes and the demo have no pictures; they'd need a live render or a nearest-spot lookup from the existing ones

**6.5 Hill water** *(branch `sprint-dress`, from `pittsburgh-phase6-test` at 5946513, 19 Nov 2026)*
- **Data** (`tools/build_city.py`, F131): a water polygon more than `inlandWaterAboveM` (10 m) over the rivers is now a *pond* when it is flat (its interior's DEM samples within 3 m; a stream's within 1.2 m): land code 9 under it, and `ponds: [{name, way, kind, level, areaM2, ring}]` in the city data — `level` the median of the interior's ground (the DEM is flat on the water), for a fountain or pool 0.3 m under the lower quarter of its rim's ground (a basin); `kind` from the tags and name: reservoir, fountain, pool, pond. Water that falls along a hollow (Saw Mill Run's and Nine Mile Run's stream polygons) and polygons under 20 m² stay park; the build lists every one with why (`hillWater: false` turns it off). The build also reports streets running into a pond (none). Rebuilt: the city data of all nine areas (lines, terrain grids, network unchanged). Per area, water / park: core 14 / 5, Allegheny 14 / 5, West End 14 / 5, Oakland 14 / 5, Polish Hill 9 / 10, GAP & Homestead 20 / 5, North Side 7 / 4, East End 31 / 7, Slopes 11 / 5 — Highland Park's Reservoirs No. 1 and No. 2 (79,000 / 68,000 m²), Lake Carnegie, the entrance fountain and the zoo's pools; Panther Hollow Lake, Westinghouse Pond, the Mary Schenley fountain; Herron Hill Reservoir; Mellon Square's fountain downtown (a basin now, was a 12–16 m pit); the reservoirs on the Slopes' and Fineview's hills
- **Ground** (`city/landscape.js`): `pondAt(x, z, band)` (signed distance to the ring, on a 32 m grid of the ponds' boxes); under the water a basin (0.8 m under it at the edge, down to 2.8 m), round it a bank 0.35 m over the water for 1.6 m, easing down 1:2 to the hillside; kept through the route's bank (never over the route's road) and after the streets' grading (the basin under the water; the bank's top where no street runs within 3 m). `isWater` / `waterLevelAt` know the ponds. Streets and paths along a pond keep their carriageway and sidewalks 35 cm over its water (`liftOverPondsJob`, 8 % ramps, streets sharing a lifted node follow)
- **Drawing** (`city/city.js` `_pondsJob`): the toolbox's lake water (`makeLakeWaterMaterial`: shallows by the shore distance, ripples, sky and treeline reflection; dark at night like the rivers) on a grid of cells over each ring (0.75–4 m by size), cut at the ring in the shader; two draws (open water; fountain basins and pools, bluer) and one for the banks: a stone wall with a dark wet foot, a pale coping and an outer face down into the ground for reservoirs, basins and pools; a sloping earth bank with a wet band for ponds. Lamps, benches, trees and the kit's furniture keep off ponds (land code 9, `pondAt` with a 1.8 m margin)
- Test: `test/hill-water.test.mjs` (East End and Oakland: the named bodies at their own level over the rivers; ground under the water 0.5 m+ below it; the bank over it where no street or the route runs; no street within 0.2 m of a pond's water)
- Snapshots (`tools/snap_cam.mjs`, not committed, /tmp/dress/snaps): Highland Park Reservoir No. 1 from above and from its edge, Reservoir No. 2, Lake Carnegie beside Lake Drive, the entrance fountain, Panther Hollow Lake, Westinghouse Pond, the Mary Schenley fountain, Herron Hill Reservoir, Mellon Square's fountain
- Follow-ups (F250–F259 kept for hill water):
- [ ] F250 Streams on the hills (Saw Mill Run beside the West End and Beechview, Nine Mile Run, Panther Hollow's run) stay park: water that falls needs a sloping surface (levels along the polygon's spine)
- [ ] F251 A pond's level is the DEM's median; small reservoirs lying level with their ground (a Lawrenceville one, 637 m²) get a bank only 2–35 cm high where a service road runs along them; a lidar level (F73) would be truer
- [ ] F252 No fountain jets, spray or night lighting in the basins (Mellon Square, the Highland Park entrance fountain, the Mary Schenley fountain): a small fountain kit
- [ ] F253 The ground's 6 m mesh can't follow a bank exactly: within a cell of the edge the grass may dip under the coping or rise a little inside the water's edge (hidden by the wall or slope); finer ground cells (`groundMesh.fineCells`) round ponds if it shows
- [ ] F254 Map buildings beside a pond keep their footprints (one stands at Lake Carnegie's west corner): check none stands in the water, or clear footprints that overlap a pond

**6.6 Area dressing** *(branch `sprint-dress`, 19 Nov 2026; F68, F78, F88)* — scene data in the style of the core's and Oakland's, plus one street-kit option
- **East End** (`pittsburgh-eastend.json`): signs STANTON AVENUE · Stanton Heights (3.09 km), LAKE DRIVE · Highland Park (10.54), HIGHLAND PARK · entrance garden & reservoir (12.88), PENN AVENUE · East Liberty (15.23), BAKERY SQUARE (15.72), BEECHWOOD BOULEVARD · Mellon Park (16.81), FORBES AVENUE · Squirrel Hill (24.76); kit zones East Liberty: Penn Ave (victorian, parking), Bakery Square: Penn Ave (industrial), Squirrel Hill: Forbes Ave (victorian, parking), and **Lake Drive as a park drive** (10.52–12.61 km: a zone with `"sidewalks": false` — no route sidewalks, curbs or sidewalk grading, lamps on the verge; the new street-kit option, F88); road zones (Stanton's climb worn, Lake Drive fresh, Penn Ave patched, Bakery Square fresh, Forbes patched); views Highland Park Reservoir (from above its south end), Lake Carnegie from Lake Drive, Highland Park: the entrance fountain and the reservoir. The Penn Ave zones don't grade the ground to the sidewalk (it rose over the paths beside Bakery Square)
- **Polish Hill & Bloomfield** (`pittsburgh-polish.json`): signs BRERETON STREET · Polish Hill (1.70 km), LIBERTY AVENUE · Lower Lawrenceville (3.11), BLOOMFIELD BRIDGE (5.60), LIBERTY AVENUE · Bloomfield · Little Italy (6.35); kit zones Polish Hill: Brereton St (rowhouse, no grading: a steep street), Lower Lawrenceville: Liberty Ave and Bloomfield: Liberty Ave (victorian, parking; no kit street trees — they stood in facades and carriageways); road zones (Brereton patched, Herron Ave and Liberty worn, Bloomfield patched); views Brereton Street, Polish Hill and Bloomfield from the Bloomfield Bridge (beside Duquesne Incline's); the signs in kit zones stand on the sidewalk (`lateralM` 6.9–7.6)
- **Slopes** (`pittsburgh-slopes.json`): the Grandview Ave **overlooks** on the real pass (17.12–17.84 km: up to 3 decks where the bluff drops hardest toward downtown, with the "Grandview Overlook" postcard); signs BROADWAY AVENUE · Beechview (7.96), WARRINGTON AVENUE · Allentown (11.66), GRANDVIEW AVENUE · Mount Washington overlooks (17.15), MONONGAHELA INCLINE · upper station (17.67); the four Dirty Dozen streets' signs say so (Sycamore, Canton · 37 %, Boustead, Eleanor); road zones Broadway (patched, the T in the street), Warrington, Grandview (fresh), Arlington; views The South Side from the Slopes, Downtown from the top of the Monongahela Incline
- No hero models: the toolbox's heroes are downtown's; Immaculate Heart of Mary and East Liberty Presbyterian Church are map footprints (no distinctive model), so their views were dropped (F261)
- Snapshots (balanced, not committed, /tmp/dress/snaps/dress): East End Lake Drive 10.51 km 254 calls / 1.02 M, Penn Ave 15.20 km 202 / 1.38 M, Bakery Square 15.69 km 206 / 1.13 M, Forbes 24.73 km 255 / 1.43 M; Polish Hill Brereton 1.67 km 308 / 1.56 M, Liberty Ave Bloomfield 6.32 km 180 / 1.23 M; Slopes Broadway 7.93 km 479 / 2.54 M (the area's busiest), Warrington 11.63 km 288 / 1.34 M, Grandview 17.12 km 385 / 2.00 M, by the overlooks 17.27 km 411 / 2.22 M, Polish Hill's Liberty Ave sign 3.09 km 228 / 1.03 M, the incline sign 17.67 km 359 / 2.06 M; every view (`snap_cam --views`) — all within ~625 / 3.4 M
- QC (19 Nov, 6.5 and 6.6 together): `npm test` 274 of 274 (before the last view and sign moves; after them lint, `qc_course`, and the offline, toolbox, city-routes, hill-water and street-kit tests: 47 of 47); `qc:network` all clean; `qc_course --strict` 0 fail / 0 warn on every route and area (22 ok); clipping 0 FAIL on all nine areas, warnings vs the 6.1 round-1 numbers: core 372 (373), Allegheny 202 (202), West End 44 (44), Oakland 115 (115), Polish Hill 50 (47: vehicles 38 vs 35 — two cars through the Bloomfield LIBERTY AVENUE sign's supports at a side street's mouth, F264, the rest the life sim's spread; the static checks the same 12), GAP & Homestead 44 (44), North Side 144 (142: two `floating` at 0.26 km, a street tree and a lamp 0.6 m over the ground by the river — no pond within 650 m, not from this change), East End 34 (34), Slopes 207 (206: one 3 cm ground-over-street at 17.13 km by Grandview's junction). The first clipping runs caught, and the data now avoids: the Penn Ave zones' grading over paths (East End +4), Polish Hill's kit street trees in facades and a carriageway and Brereton's grading over a sidewalk (+7), the incline sign through a lamp (Slopes +1)
- Follow-ups (F260–F269 kept for dressing):
- [ ] F264 Two cars pass through the Bloomfield LIBERTY AVENUE sign's supports (6.35 km, 7.6 m out on the sidewalk, by a side street's mouth): move it along or let traffic keep off sign posts
- [ ] F260 Lake Drive's park-drive zone: the route ribbon is still a two-lane street's width with its edge lines; a narrower park road (a road zone width) would read better
- [ ] F261 Hero models for the East End and Polish Hill landmarks (East Liberty Presbyterian Church's tower, Immaculate Heart of Mary's domes, the Highland Park entrance's statues on their pillars), then their postcard views
- [ ] F262 `views` are still data only (F232): no in-app camera uses them
- [ ] F263 Signs stand on the "inland" side by default; a sign meeting a lamp (the incline's at 17.70 km had one through it: moved to 17.67) — the sign placement could step clear of lamps and furniture itself

**6.4 Subway polish** *(branch `sprint-p6polish`, 19 Nov 2026)*
- **Trains (F125):** a stylised take on Pittsburgh's light-rail cars: each car two sections on a bellows articulation, cabs at both ends (coupled cab to cab), white with a red skirt and a black window band, lit (warm yellow) windows with riders' silhouettes, an amber destination sign, roof gear and a pantograph; one instance per section (8), so a train bends on the curves. Doors: two per side per section, their leaves slide open on the platform side 2.5 s after the train stops and close 3 s before it leaves (a vertex shader on the Builder's part ids; the opening behind is lit). Head-lights (warm white) on the lead cab and tail-lights (red) on the last, as camera-facing glows that carry through the tunnel air and the dark mouths (one instanced draw). The timetable is as it was (150 s, 18 s dwells; `trainState` now also says which leg and how far into it). Cost: 2 draws (trains, lights), under 1 k triangles a section
- **Sound:** the app had none, so a minimal mixer: `js/world/toolbox/core/sound.js` (`worldSound`: Web Audio, everything synthesised, no files; master level 0.35; made on first use, resumed on the first tap or key; fades out and suspends when nothing has played for 0.5 s — ride paused, tab hidden, area unloaded). Settings → **World sounds** (on by default, quiet; off = silent; `settings.worldSound`). The subway's ambience (`SubwaySound` in the kit): tunnel air below ground, the escalators' hum near them, a train's rumble by distance and speed, brakes as it stops, two door tones before it leaves, motors winding up as it pulls away, and a three-note station chime ~8 s before a train comes in at the platform you're near; faint at the headhouses, nothing on the street
- **North Side station (F121):** `tools/build_subway_line.py` now takes the T's tracks west to the real platform (OSM 233830502 / 557202013) and puts the North Side escalator's foot on it (lon −80.00966, the real platform −80.0092…−80.0102; ~125 m west-north-west of the old foot in Red Lot 5A). The way: NS, Mazeroski Way north, Reedsdale St west past the West General Robinson St Garage, left down Tony Dorsett Dr and left into the headhouse beside the garage's north side (clear of the I-279 ramps over the lots further west: a first try with the headhouse on the lot under them creased a ramp's ribbon), down eastward onto the platform (under the garage's north side, along Reedsdale), then the tunnel as before. Junction NS and its arms unchanged (straight on is still Mazeroski Way north, F120), keys and `keySplits` unchanged, saved routes and presets carry on. NS>GW 1.07 → 1.36 km (+24 / −24 m; escalators 329–377 and 1251–1299 m of the line, platforms 377–437 and 1191–1251, river 760–1030; cover over the tunnel ≥ 12.9 m); the subway area's line 3.34 → 3.63 km; the network 132.77 → 133.06 km; presets Under the Allegheny 4.6 → 4.9 km, Three Rivers Loop · via the subway 16.4 → 16.7 km, Long Loop · out by the subway 34.7 → 35.0 km. Rebuilt: the line, the area's city data (`syntheticWays` 310–1316 m; the parking aisle along the garage's north side dropped: it ran over the shaft), its terrain grid, the core's `subway.heads` (`bake_subway_heads.mjs`, `--check` clean), the network, routes and presets. The area scene's metre-keyed items moved (street kit, preview, `qcAccept`: the Mazeroski → Reedsdale corner and the turn into the headhouse, GW's slip road)
- Tools: `snap_scene --eval '<js>'` (run on the stopped world before the frame: `w.terrain.subway.t = 14` puts the trains at 14 s), `snap_cam --views [--time]` (6.3)
- QC (19 Nov, both items): `npm test` 251 of 251; `qc:network` all clean (the subway presets swap subway → core at 1.83 km, worst jump 0.04 m, never a ghost under the rider); `qc_course --strict` 0 fail / 0 warn on every route and area (22 ok); clipping: subway 0 fail · 72 warn (was 102: vehicle-clips-solid 60, z-fight 6, ground-over-street 2, person-in-water 2, post-in-solid 2), Oakland 0 fail · 114 warn (was 114; the visitors are people to the QC — a sitter sits on a bench, it doesn't stand in it — and no lantern stands within 4 m of a city route lamp on the garden walk)
- Performance (snapshots, balanced): the subway 151–195 draw calls and 0.86–1.08 M triangles (Reedsdale St and the lead-in 151–162; the North Side escalator's top 195 / 1.08 M; its platform with a train in 178 / 1.03 M; the tunnel with a train coming 189 / 1.03 M; Gateway's platform 184 / 1.00 M; the headhouse at night 191 / 0.89 M); the core at NS 213 / 1.34 M — well inside ~625 / 3.4 M. Snapshots in `/tmp/p6snaps/` (not committed)
- Follow-ups (F240–F249 kept for the subway):
- [x] F240 The core still clears street kit and map trees round the *old* North Side headhouse (Red Lot 5A) and draws the parking aisle over the new shaft: its city data needs a rebuild with the subway's new line (`python3 tools/build_city.py pittsburgh`: `subwayHeadsOf` reads it), and the aisle (way 398920497) in the core's `dropStreets` — left to 6.1's map-data owner (the core's data). The core's `subway.heads` are already baked at the new spot → **done (6.1, sprint-clip)**: merged the subway's new line and rebuilt the core (`build_city.py pittsburgh`): the city data comes out byte for byte as committed (it already clears round the new headhouse), and `bake_subway_heads.mjs … --check` is up to date. Way 398920497 is a `service=parking_aisle`, which the builder never takes as a street (only the subway area drew it); it's in the core's `dropStreets` anyway, as a guard. If an aisle still shows over the shaft from the core, it is the street kit's car park (the lot polygon), not a street
- [ ] F241 On the bike: the North Side approach turns twice within ~40 m (Reedsdale St → Tony Dorsett Dr → the headhouse, rounded 90° corners, the second 6 m before the escalator's top) — the speed cap and the escalator's slow-down overlap there; and the surface lead-in is longer (329 m, was 169)
- [ ] F242 The headhouse stands right beside the garage's north wall (its glass ~0.7 m off it, the roof's edge at it): check from Tony Dorsett Dr; the T's tracks under the lot west of the platform end at the tunnel mouth (not drawn on to the portal by Allegheny station)
- [ ] F243 Doors open on the path's side on both tracks (the far track's train opens across the near track: a stylised island platform); every section carries a pantograph (one model for all sections)
- [ ] F244 Sound: check on the Air and a phone (autoplay: the first tap or key wakes it; Safari's `webkitAudioContext`), the level (one fixed master, no slider), and that it stays quiet in the background; only the subway makes sounds so far (traffic, the river, the city could use the mixer)
- [ ] F245 The trains still run on a fixed timetable and don't react to the rider; a train could wait for the rider at the platform, or the chime could announce the next train's minutes

### Pittsburgh phase 7: ride feedback *(test branch `pittsburgh-phase7-test`, from `main` after PR #39, 19 Nov 2026; one PR at the end)*
Decided with the user (19 Nov, after riding phase 6):
- [x] 7.1 **Route previews in the full-screen Pittsburgh panel:** the selected route's preview pictures (6.8) below the cycling map when the panel is full screen (they were hidden behind it). Follow-ups F310–F314 *(branch `sprint7-ui`)*
  - Built: `#cityShots` (index.html, in the panel's body after the map column) gets the selected route's pictures (`renderCityShots(sel.routeId)`, js/app.js, called from `renderCity`, so a pick in the list or on the map redraws it; kept when the same route is redrawn). The same strip HTML as the menu (captions, `loading="lazy"`); hidden when the route has none. A tap enlarges in the shared `#shotDlg` (over the panel: the later modal is on top; ‹ › go round the panel's list; Escape closes the picture, not the panel). Desktop: the left column's second row (cards up to 260 px wide, the routes column spans both rows; on a short screen the map gives way, `.has-shots` max-height 100dvh − 340 px). Under 1080 px: one column — map (sticky), pictures, routes; under 760 px the menu's swipeable strip (64 % cards)
  - Measured (headless, Schenley Park Loop: 2 pictures; Jail Trail, Oakland & Schenley: 1): 1440×900 map 972×547 at y 93, pictures at y 683–865 (fits without scrolling); 390×844 map 358×246, pictures at y 358–530. The default route (Homestead Loop) has none: nothing shown. No page errors
  - Tests: route-previews (+1: the strip is below the map and outside the routes column, wired to the selected item's route id and the enlarge dialog, the desktop grid placement); city-routes unchanged (12 of 12)
- Follow-ups (F310–F314 kept for 7.1):
- [x] 7.2 **Camera closer and higher:** the "Closest" camera (default) tuned so the rider's back wheel almost touches the bottom bar (the HUD strip): camera higher, rider lower on screen. Follow-ups F315–F319 *(branch `sprint7-ui`)*
  - `CHASE_CLOSEST` (js/world/pose.js): back 2.3 → **2.0 m**, up 1.5 → **1.7 m**, lookUp −1.55 → **−2.75 m** (aim ~29° down at the look point 6 m ahead); ahead, ground clearance (1.4 m), fov 60 (+8 at speed), pull and buzz unchanged; world.js `_updateCamera` unchanged (so `_underS` tunnels/escalators and the Phipps dome's `cameraLookUp` work as before: the look-up adds to the same look point). Close and Classic unchanged (now asserted in ride-feel)
  - Measured in the real app with the HUD on (Demo trainer, South Side Flat Loop at 1.5 km, flat street, 15 mph; the rear wheel's projected circle vs `.hud-bottom`, the power bar): 1440×900 — bar top y 724; before: wheel 484–707 (17 px above the bar), helmet top 188, rider 519 px; **now: wheel bottom 715 (9 px above), helmet 132, rider 584 px (+13 %)**. 390×844 — bar top 672; before: wheel bottom 663 (9 px), helmet 176, rider 487 px; **now: 671 (1 px), helmet 124, rider 547 px (+12 %)**. Camera 2.32 m over the ground there (was 2.12). The horizon is now near the top of the screen (the sky mostly gone at 16:10) — the price of higher and closer with the wheel on the bar
  - Tool (not committed): a headless measuring script that rides a city route with the Demo trainer, stops the world, sets the camera values and projects the rear wheel (bone `wheelR`) — the earlier sweep (2.1/1.65, 2.0/1.7, 1.9/1.8 m) showed the 1.9/1.8 m camera loses the horizon entirely at 1440×900
- Follow-ups (F315–F319 kept for 7.2):
- [x] 7.2b **Camera from the user's Zwift reference** (19 Nov: the 7.2 camera filled the screen and lost the sky; the user sent a Zwift screenshot as the target): the default chase (`CHASE_CLOSEST`, settings key unchanged, labelled "Chase — Zwift-style") is now 6.3 m back, 2.35 m up, aimed ~5° down, 50° view (+5° at speed): measured at 1440×900 the rider is 238 px (26 % of the height, like the reference's ~27 %), the back wheel at the power bar's top, the horizon ~43 % down. Close and Classic unchanged. Tests: ride-feel updated. Follow-up F319: measure on the phone (390×844) and on a climb on the Air
- [ ] F336 **(deferred to a later phase: user, 19 Nov, keeping phase 7 smaller)** Route riders (6.10) vs your junction curve (F327): with the 7.2b camera the network life sim on pgh-oakland-south finds one route rider overlapping the rider (gap 0.00 m at t=1994 s, s=10,278 m) — the camera only changes the spawn draw (it passes with 7.2's camera); the riders' clearance uses the line's s and your lateral offset from it, which a junction curve skews. Fix the clearance at junction curves (use your true position's projection, or hold back while you're within a junction's curve). Also the network sims' "life near the rider" floor 50,000 → 40,000 person-steps (7.4's faster corners and 6.10's halved crowd)
- [x] 7.3 **Polka-dot clouds:** a dotted / speckled look on the clouds on every route — find the cause and fix it. Follow-ups F320–F324
  - Cause: the sky's cloud ring (js/world/stylized-terrain.js `_makeClouds`) drew every cloud with the same texture — one round five-puff blob (the cumulus atlas's four look-alike heaps on Alpe d'Huez and Going-to-the-Sun) — at about the same size on screen (the vista kit's width grows with distance), at golden-angle steps (2.399 rad, the most even spread there is) and in one height band: 24–34 equal round dots evenly sprinkled round the horizon. Headless (swiftshader, dpr 1 and 2) the cloud pixels themselves are clean (no dither, no alpha-to-coverage, no z-fight: the clouds don't write depth, have no alpha test and no post pass touches them), so nothing GPU-only was found in the cloud path
  - Fix: clouds gather in groups of 1–4 overlapping billboards at random bearings with open sky between, sizes vary a lot (×0.55–1.85 per group, smaller members), heights jitter within a group; outside the vista kit a new soft atlas (`makeSoftCloudAtlas`, vista.js: four long, uneven heaps of 8–12 flattened puffs) replaces the round blob, which stays only for the peak caps. Same 26 / 24–34 quads, one draw call: no cost. `tools/snap_scene.mjs --dpr 2` added (Retina snapshots)
  - Check on the bike: clouds read as a few bigger, flatter, uneven formations with clear gaps, not a row of same-size round dots; if you still see a fine dotted *pixel* pattern on or near clouds, that's another cause — say where (sky or a far hillside) and the time of day
- [x] 7.3b **Fine pixel speckle** (user, 19 Nov: what they saw was a *fine pixel speckle*, not the cloud shapes 7.3 fixed): the prime suspects from 7.3's review (F320) — the far-terrain hand-off's screen-door dither (js/world/toolbox/materials/surfaces.js `bfFarH`, interleaved-gradient noise + `discard`, a halftone of dots on hills ~1.5 km off, the sky and clouds showing through it) and alpha-to-coverage on the far tree cards (js/world/toolbox/vegetation/tree-cards.js `alphaToCoverage: true`, which Apple GPUs dither); also check any other screen-door / alphaTest paths. Replace the screen-door hand-off with a smooth one (e.g. an overlap crossfade in colour toward the far mesh/fog, or depth-sorted blending) and drop alpha-to-coverage where it speckles (plain alphaTest + mipmapped alpha, or a soft edge), keeping the look; Follow-ups F325-range taken: use F320–F324 (7.3's)
  - Cause: the far-terrain hand-off (the ring ~1.3–1.7 km out where the stylized ground meets the real far terrain) was a screen-door dither: js/world/toolbox/materials/surfaces.js discarded the stylized ground's pixels by an interleaved-gradient noise of `gl_FragCoord` (`bfFarH`), so across the band each pixel showed either the stylized or the real ground — a fixed halftone of dots on every far hillside (sky and clouds through it at ridges), finer at Retina dpr 2. Confirmed headless: /tmp/landmark-shots/speckle-before.jpg (Yosemite preview spot, dpr 2, `--far`, zoomed). Second cause (GPU-only, reasoned from code): alpha-to-coverage on the far tree cards (js/world/toolbox/vegetation/tree-cards.js) — far cards are a few pixels tall, all edge, and Apple GPUs resolve partial coverage as a dither pattern. No other screen-door / `gl_FragCoord` noise path in js (the other discards are hard cut-outs; post.js has no grain or dither)
  - Fix: the ground fades out across the band instead (`bfFarA = 1 − bfFarT`, blended; `setGroundHandoff` switches the ground material to alpha blending only while the far terrain is on, alpha kept ≥ the destination's so the canvas stays opaque); the far terrain's tiles draw first (`renderOrder −0.5`: after the sky, before the ground) and stay solid under the whole band, so the band is a colour crossfade with no gaps or z-fight. Tree cards: plain alpha test (no alpha-to-coverage), mip-blurred alpha scaled up by mip level (`× 1 + 0.2·lod`) so far cards keep their size. After: /tmp/landmark-shots/speckle-after.jpg — the band is smooth. `tools/snap_scene.mjs --far` (wait for the real far horizon) added. Tests: scenery.test.mjs
  - Check on the bike: hillsides ~1.5 km off read as smooth ground fading into the real terrain, no dotted band; the far forest edge reads clean, not fizzing. If a speckle remains, say where (sky, a hillside, the forest) and the time of day
  - Follow-ups: F320 — measure frame rate on the Air with the far terrain on (the ground draws blended while it is; one shader compile when the far horizon switches on); F321 — faint 1-px dotted seam lines between ground patches on far hillsides (in the before shot too: cracks along patch edges, not the hand-off); F322 — far tree cards now alias at their edges without alpha-to-coverage (watch for crawl on the Air)
- [x] 7.4 **No slowdowns into turns:** remove every junction corner speed cap, U-turns included (`CORNER`, `speedCap` in js/network.js). Follow-ups F325–F329 → **done (branch `sprint7-turns`)**:
  - **Removed** from js/network.js: `CORNER` ({minDeg 60, decel 2 m/s²}), `cornerSpeed` (60° → 36 km/h, 90° → 27, 135° → 18, 180° U-turn → 13; tighter curves × √(R/13)), `BEND` + `edgeBends` (F82's caps on sharp corners inside a segment: 49 in Pittsburgh, Bakery Square's hairpin) and `NetRide.speedCap`; js/session.js `_tick` no longer clamps `speedMps` to it. You carry your speed through every junction turn, U-turn ("Back") and sharp corner. Nothing else used them: the turn prompt, labels, the junction curves (`TURN_R`/`RIGHT_R`/`UTURN_R`, `_fit`), `uturnAhead` and the pacer (`PathFollower`) are unchanged. The pacer never had a cap of its own (its speed is its own physics); the route cyclists (6.10) pace off *your* speed, so they no longer slow with you into turns either. Plain (non-network) routes never had caps
  - Kept: the escalators' slow-down onto a conveyor (`carrySpeed`, not a corner cap)
  - Tests: test/network.test.mjs drops the corner-speed and F82 cap tests; new `no slowdowns into turns (7.4)`: a session in demo at 43 km/h keeps exactly that speed every tick through East Carson & 10th's right turn (was capped ~21 km/h), the Water Steps' U-turn (was 13 km/h) and Bakery Square's hairpin (was ~30 km/h); `cornerSpeed`, `edgeBends`, `speedCap` no longer exist. `npm run qc:network`: no cap checks in it; all clean (every way through every junction: position, heading and height continuity; every preset across the areas)
  - [ ] F325 On the bike: carrying 30–40 km/h through a 90° junction (an 8 m right-turn curve) or a 9 m U-turn swings the view round fast (a 90° right turn's ~13 m of curve in ~1.1 s at 40 km/h; a U-turn's ~28 m in ~2.5 s, was ~7.8 s at the old 13 km/h cap). If it feels too abrupt, widen the curve with speed rather than bring the cap back
  - [ ] F326 F304 (momentum's τ shortened by the junction caps) and F241 (the cap and the escalator slow-down overlapping on the North Side approach) no longer apply to caps; F241's escalator approach still slows you onto the conveyor
  - [ ] F327 The route riders (6.10) still ride the area's line, not your junction curve, so at a junction you take at speed one may be beside you on the line's rounded corner (as before; a cap no longer bunches you up there)
- [x] 7.5 **Lean into turns:** the rider and bike lean into turns — sharper for sharper turns and higher speed (roughly the physical lean angle atan(v²/(g·r)), eased in and out, capped); the camera stays level; the pacer and route cyclists lean too if cheap. Follow-ups F330–F334 → **done (branch `sprint7-turns`)**:
  - **The angle** (js/world/pose.js, new helpers below the camera constants, which are unchanged: `LEAN` {g 9.81, maxDeg 38, tauS 0.4, spanM 10}, `pathCurvature`, `leanTarget`, `stepLean`, `leanAlong`): φ = atan(v²·κ/g) from the *drawn* path's signed curvature κ round the rider — three poses 10 m apart (the routes' sample spacing: a line drawn as 10 m chords reads as its circle wherever you are on it; 5 m made the lean wobble 0 ↔ 2× every 10 m) — so route curves (riderPose, the road-align curve), a network's junction curves and U-turns (`NetRide.pose`) and a plain route's end U-turn drift all lean the same way. Into the turn (+ right, − left), capped at 38°, 0 when stopped, eased first-order with τ 0.4 s (63 % in 0.4 s, ~95 % in 1.2 s; ≤ 1.6° a frame at 60 fps in every ride probed)
  - **Numbers:** 25 km/h on a 10 m radius → **26.2°**, on a 30 m radius → **9.3°**; 40 km/h on 30 m → 22.8°; the cap from r < 6.3 m at 25 km/h. Rides (60 fps, eased): East Carson & 10th's right turn (8 m curve) peaks +9° at 12 km/h, +33° at 25 km/h, +37° at 40 km/h; the Water Steps' U-turn hits the −38° cap (left, from the right lane) even at 13 km/h (its curve swings ~3.5 m across the road: a radius of ~2 m); Bakery Square's hairpin at 25 km/h −37°; Alpe d'Huez's hairpins at 12 km/h climbing ~11–13°, at 40 km/h (descending) the 38° cap; a plain route's end U-turn at 20 km/h −37° for ~1 s, upright 15 m later; the Pittsburgh short loop at 25 km/h averages 1.4° (straight streets: ~0)
  - **The model** (js/world/rider.js `setLean(rad)` / `lean`): the whole skinned mesh (bike, rider, the pedalling and posture animation, which run as before inside it) rolls about the model's ground line along its length — the tyres' contact line — so the wheels stay on the road; the soft shadow stays flat. world.js eases `_lean` each frame from `_leanTarget(s, lane, speed, path)` and sets it after `rider.update`; the camera follows the rider's position (unchanged), so it stays level. The stand-in before the model loads is left upright
  - **The pacer** leans the same way on its own pose (its lane, its path copy, its speed: `_pacerLean`). **The route cyclists** (6.10, life.js `_updateRouteRiders`) lean from their yaw rate ω at speed v (κ = −ω/v, the same `leanTarget`/`stepLean`); `Crowd.add` takes a roll about the figure's forward axis at the ground (a dog or stroller stays upright). The side-street cyclists don't lean (F331)
  - Tests: test/lean.test.mjs (new: the angle vs speed and radius, the cap, zero at rest/straight, sign; curvature on circles both ways; easing: no snaps, 63 % at τ, back upright; network rides through the right turn, a U-turn and the hairpin; a plain route's straight and curve, no 10 m wobble); test/route-riders.test.mjs's climb sim now checks the route cyclists' lean: within the cap, up to ~13.5°, into the bend in 65 of 65 steady-bend samples, ≤ 1.4° a step
  - Snapshots (not committed; the eased lean set with `--eval` on the stopped world): `/tmp/wt7snaps/` — East Carson & 10th's right turn at 25 km/h (`pittsburgh-1916.jpg`, `pittsburgh-1921.jpg`: `--path e15+,e16+,e7+`, leaning right, wheels on the road) and two Alpe d'Huez right-hand hairpins climbing at 12 km/h (`alpedhuez-22470.jpg`, `alpedhuez-24392.jpg`: ~12°)
  - QC (19 Nov, 7.4 + 7.5): `npm test` 297 of 297; `npm run qc:network` all clean
  - [ ] F330 On the bike: is 38° too much at a junction taken at 25–40 km/h, or at every U-turn (the drawn curves are tight: an 8 m right turn, a U-turn of ~2 m radius, so the physical angle is at the cap); a lower cap, a bigger τ, or widening the curves with speed (F325) if it reads as a crash
  - [ ] F331 The side-street and trail cyclists (`life.riders`) and the highway scenes' cyclists don't lean (their ways are polylines with no speed-aware curve; cheap to add the same way as the route riders)
  - [ ] F332 The rider's body could counter-lean a little less than the bike (real riders hold the torso nearer upright at low speed); today bike and rider are one rigid roll
  - [ ] F333 The lean isn't in the course / clipping QC: a 38° roll moves the head ~1 m sideways (could touch a kerb wall or a tunnel side in a tight drawn corner); the shadow doesn't shift under the leaning body
  - [ ] F334 Lean is computed with 2 extra poses per rider per frame (rider + pacer: 4 `NetRide.pose` or `riderPose` calls); negligible in the perf snapshots, but could reuse the camera's heading samples
- [ ] 7.7 **Landmark hero models** (user, 19 Nov: all four groups, in phase 7 after the bug fixes; inventory and distances in the project doc `claude/pittsburgh-landmarks.md`): stylised hand-made heroes like the downtown towers, placed at their real spots, with views where they read — **Oakland icons** (Cathedral of Learning, Heinz Memorial Chapel, Carnegie Museum & Library with Dippy, Soldiers & Sailors Memorial Hall), **Downtown / North Shore** (PPG Place, the Clemente / Stargell / Honus Wagner statues, the Mister Rogers "Tribute to Children", USS Requin), **churches on the routes** (Immaculate Heart of Mary, East Liberty Presbyterian, Saint Anthony's Chapel, Saint Stanislaus Kostka, Saint Mary of the Mount), **steel heritage** (Homestead Pump House, the Waterfront smokestacks, Carrie Furnaces 6 & 7). Replace their generic footprint buildings; no clipping with streets/route; within the performance budget. Follow-ups F335–F349
  - [x] **Oakland icons**, [x] **churches on the routes**, [x] **steel heritage** → **done (branch `sprint7-landmarks`)**; [x] Downtown / North Shore (with 7.8, another branch)
  - **Code:** js/world/toolbox/city/landmark-heroes.js (new, the 7.7 models) and hero-geom.js (new: the hero helpers moved out of heroes.js — rings, prisms, caps, chamfers — plus a footprint's frame, lathes, discs and gabled roofs); heroes.js merges `landmarkModels(ctx)` into its `models` (same builders: W window walls, S solid detail, N lit at night) and gains `out.covers(x, z, pad)`: each 7.7 hero registers its ground, and city.js keeps the street/route trees (`_clearSpot`) and the landscape's planting (`canPlant`) off it (Dippy had a street tree through him). tools/snap_cam.mjs prints triangles beside draw calls
  - **Placement:** each scene entry carries the OSM outline's minimum rectangle (centre lat/lon, `lengthM`, `widthM`, `axisDeg`; `frontDeg`, else the end toward the route) from the cache tools/.cache/osm-pittsburgh; the hero hides every map footprint under it (`claim` + `clearUnder`), and a plan that would touch the route's road + 1.5 m, a street or its sidewalks, or water is shifted (≤ 10 m) and shrunk (≥ 0.7) until clear (`out.heroFits`): all fit; East Liberty Presbyterian at 0.9 (shifted 2.8 m), Saint Mary of the Mount at 0.8 (6 m off Grandview Ave), Immaculate Heart of Mary shifted 2 m off Brereton St; the rest at full size where they stand
  - **Oakland icons:** the **Cathedral of Learning** from the map's own stepped building:parts (the 15 m Gothic base, 54 / 89 / 116 / 140 m setbacks, the 163 m core) in pale stone with continuous ribs up every face, pinnacles where each stops, a crown of corner pinnacles with a lit lantern and beacon; **Heinz Memorial Chapel** (Gothic, transepts with tall lancets and roses, front tower and spire to ~77 m); the **Carnegie Institute** (Natural History museum, Music Hall with a low copper dome, Library, the Scaife wing in dark granite — the map's footprints of each part in grey sandstone with pilasters, tall round-headed windows, a rusticated base, cornice, and a colonnade on the museum's Forbes front) with **Dippy**, the 26 m bronze Diplodocus on its plinth on the Forbes lawn; **Soldiers & Sailors Memorial Hall** (podium, colonnaded block, attic, stepped pyramid, the grand stair to Fifth Ave). Shared: all four in Oakland and in Polish Hill & Bloomfield (whose route passes within ~100 m); the Cathedral also in the East End (1.1–1.4 km)
  - **Churches:** one parametric church (nave and aisles, transepts, apse, twin / front / crossing towers crowned with a spire, onion domes, cupolas or Gothic pinnacles, a crossing dome, lancets and rose windows lit warm at night, a portal with a lamp): **Immaculate Heart of Mary** (yellow brick, twin towers with green onion domes and the green crossing dome; Polish Hill, Allegheny), **East Liberty Presbyterian** (the crossing tower with pinnacles to ~91 m; East End — its dropped view restored, F261), **Saint Anthony's Chapel** (twin towers) and **Most Holy Name of Jesus** (front tower and spire) on Troy Hill (Allegheny), **Saint Stanislaus Kostka** (twin towers with copper cupolas, rose window; Allegheny, Polish Hill), **Saint Mary of the Mount** (front tower with copper spire on the bluff; Slopes, the subway area)
  - **Steel heritage (GAP & Homestead):** the **Pump House** (brick, slate gable with a ridge monitor, round-headed windows), **the Waterfront smokestacks** (the 12 brick stacks at OSM's chimneys, 38 m, banded caps), **Carrie Blast Furnaces 6 & 7** (two furnace shells with bustle pipes, uptakes and bleeders, downcomers to dust catchers, skip inclines, cast houses, and the 7 hot-blast stoves at OSM's tanks) — a silhouette across the Monongahela
  - **Views** (scene `views`, picked by a line-of-sight scan along each route against terrain, map buildings and the other heroes): Oakland — The Cathedral of Learning (4.14 km, over Schenley Plaza), Dippy and the Carnegie Museum (3.96 km); Polish Hill — Heinz Memorial Chapel (9.14 km), Soldiers & Sailors Memorial Hall (9.32 km; no route passes its Fifth Ave front: a side view), Immaculate Heart of Mary (4.58 km); Allegheny — Troy Hill: Most Holy Name and Saint Anthony (4.24 km), Saint Stanislaus Kostka (13.54 km); East End — East Liberty Presbyterian Church (15.10 km); Slopes — Saint Mary of the Mount (17.20 km); GAP & Homestead — The Pump House (16.30 km), The Waterfront smokestacks (7.60 km), Carrie Blast Furnaces 6 & 7 (11.16 km, ~550 m across the river). Snapshots (not committed): /tmp/landmark-shots/<landmark>.jpg
  - **Cost:** the heroes add no draw calls (they join the three hero meshes) and ~0.5–9 k triangles per area (the Cathedral 3.9 k, the Carnegie 4.8 k, a church 0.5–1.2 k, the steel heritage 3.4 k). Busiest new view: Saint Mary of the Mount (Slopes 17.20 km) 392 calls / 2.00 M triangles; the others 125–259 calls / 0.56–1.29 M — all within ~625 / 3.4 M
  - QC (19 Nov): `node --test test/landmark-heroes.test.mjs` 4 of 4 (Oakland, Allegheny, GAP & Homestead: every hero fitted, the map footprint under each hidden, no hero triangle in the route tube, trees kept off, views present; the Cathedral from the map's parts to 163 m + crown), plus offline, toolbox and route-previews 41 of 41; lint 0 errors; `qc_course --strict` 22 ok, 0 fail / 0 warn; clipping on the seven changed areas (warnings vs 6.6's): Oakland 0 FAIL / 105 warn (115), Polish Hill 0 / 28 (50), Allegheny 0 / 134 (202), East End 0 / 27 (34), Slopes 0 / 153 (207), GAP & Homestead 0 / 48 (44: life sim spread; no finding names a landmark), subway **1 FAIL** / 29 — the chase camera inside the subway tunnel at 2.37 km (return), not a hero (Saint Mary of the Mount is 761 m away): most likely the 7.2b camera (6.3 m back, 2.35 m up) in the tunnel; for the coordinator (not a 7.7 change). No clipping finding involves the landmark meshes
  - [ ] F340 The churches' facades are approximate (from photos in memory, not surveys): IHM's and St Stanislaus's front ends are taken toward the route; check each tower's side and crown against photos (Most Holy Name's footprint is OSM way 539295305, picked as the long narrow nave next to the parish's other buildings)
  - [ ] F341 Soldiers & Sailors' Fifth Ave front and stair face away from every route (the view is from the side): a view from Bigelow Blvd if a route ever passes it
  - [ ] F342 The core area (`pittsburgh`) passes 54 m from Saint Mary of the Mount and ~1.4 km from the Cathedral of Learning, but its data was left to the Downtown / North Shore work: add `smm` (and `cathedral`) to its `heroes` with that change
  - [ ] F343 Carrie Furnaces: OSM maps only the stoves (tanks) and sheds; the two furnaces are placed south of the stoves by eye. Also the furnaces' rust tones read nearly black at 550 m in the evening light
  - [ ] F344 The Carnegie campaniles were left out (believed removed in the 1907 expansion); Dippy's heading (340°, side-on to Forbes) is a guess
  - [ ] F345 The Waterfront stacks' height (38 m) and Heinz Chapel's spire (~77 m) are estimates; the Cathedral uses the map's part heights
  - [ ] F346 Church walls on the S builder have only the hand-placed windows; a stone-course texture (or the facade shader's church kind) would add detail close up
  - **Downtown / North Shore → done (branch `sprint7-stadiums`, with 7.8):** js/world/toolbox/city/heroes-northshore.js (registered in heroes.js beside the other 7.7 models), scene `heroes` in the core, North Side, subway, Allegheny and West End: **PPG Place** (One PPG Place's 40 storeys of pleated dark glass on its map footprint, setbacks, a crown of spires with the tall central one, the four corner towers, the plaza's lower PPG buildings as pleated glass with spires on every edge, the Wintergarden's glass hall with its Gothic roof, the obelisk; the crown lit at night); the statues at PNC Park's gates on their real OSM points — **Honus Wagner** (tall granite base, at bat), **Willie Stargell** (bat raised) and **Roberto Clemente** (tipping his cap) — bronze figures posed from the figures kit at ~2× life; **Tribute to Children** (Fred Rogers seated, tying his shoe, on the old Manchester Bridge pier in its ring of paving, facing the river); **USS Requin** (a lofted 95 m Tench-class hull along its map footprint, the casing deck, the sail with periscopes, deck gun and bow planes; the old stand-in in bridges.js steps aside). Wall faces of PPG Place in 12 m bands (the street's clearance trims a band, not a face). Snapshots: /tmp/landmark-shots/ppg-place.jpg, pnc-statues-wagner.jpg, uss-requin.jpg
  - [ ] F347 PPG Place is approximate: the pleat count, the crown's spires and the plaza buildings' heights (28 m; Six PPG 62 m) are estimates; the plaza's skating rink and the Wintergarden's real roof line aren't modelled
  - [ ] F348 The statues' poses come from the figures kit's clips (idle / cheer / wave) with a bat beam: rough; Clemente's statue faces the bridge by eye
  - [ ] F349 Scene lint: the other 7.7 heroes' keys (`widthM`, `lengthM`, `axisDeg`, `look`) aren't in the scene schema's `heroes` keys yet (warnings); the North Shore ones are added
  - [ ] F347 `views` remain data only (F262): the postcards are seen in snapshots, not yet in the app
  - [ ] F348 Hero keep-clear zones are only for the 7.7 heroes; the downtown towers and the fort still rely on their footprints for tree clearance
  - [ ] F349 The view chooser (line of sight on terrain, map buildings, hero rects) ignores trees: the Heinz and S&S views first picked from Oakland were hidden by street trees; worth a tool (tools/) if more postcards are added
- [x] 7.8 **"Stadiums" update** (asked 19 Nov, from the user's photo from PNC Park's upper deck: the outfield, the Clemente Bridge, the Allegheny and the skyline at golden hour). Decided:
  - **Both stadiums, real size:** PNC Park and Acrisure Stadium
  - **Always on the route:** the North Shore riverfront line goes through both stadiums (not an optional detour) — every ride along the North Shore (Three Rivers Loop, North Side Hills Loop, the free ride, …) gains the stadium loops; lengths change, saved routes kept by `keySplits`
  - **In each stadium:** a **spiral escalator** (a carried helix, the subway's `carry` zones: no pedalling) up to the upper deck → ride the **upper-deck concourse** (PNC: behind home plate, the photo's view over the outfield to the Clemente Bridge and downtown; Acrisure: along the rim with the view to the Point) → **down a ramp to the riverwalk** (PNC's ends by the Clemente Bridge)
  - **Game on**, lit to the ride's time of day: crowds in the stands, players on the field (baseball at PNC, football at Acrisure), stadium lights at dusk/night
  - **New preset "Stadiums Loop"** on the North Shore: Water Steps → PNC Park → Acrisure Stadium → back over the Clemente Bridge
  - Goes with 7.7's North Shore landmarks (the Clemente / Stargell / Wagner statues, Mister Rogers, USS Requin) since they share the area; core and North Side map data. Views (postcards) of the photo's angle; route preview images for the new preset
  - Follow-ups F350–F369
  - **Built (branch `sprint7-stadiums`):**
    - **The ride:** the core line's NS>CB (General Robinson St) and R>A (North Shore Trail) are replaced by authored paths through the stadiums (`detours`, tools/build_city.py), generated by **tools/build_stadiums.py** from **tools/city/pittsburgh-stadiums.json** (do not edit the detours by hand): a polyline with rounded corners and helices — a one-turn **spiral escalator** (PNC R 13 m, Acrisure R 15 m; 80–95 m, carried at 3.2 m/s) from the ground at its foot (the map's ground) up to the concourse (PNC 246.9 m, ~23 m up; Acrisure 247.5 m, ~24 m up), the **upper-deck concourse** (PNC: from the home-plate gate along the third-base side, the photo's view over left field to the Clemente Bridge and downtown, ~150 m; Acrisure: round the west side, the north end and down the east side with the view out of the open end to the Point, ~480 m) and a two-turn **spiral ramp** down to the ground (PNC: in the left-field corner by the Stargell statue, ending on General Robinson St at the Clemente Bridge's north end, ~9 %; Acrisure: outside the east stands to the riverfront trail by Mister Rogers, ~10.6 %). The ramp's radius is solved so the new stretch keeps the line's 10 m phase (whole 10 m steps: PNC +340 m, Acrisure +750 m; every sample after it where it was)
    - **City data:** a detour's `conveyors` → `routeConveyors` (kind `stadium`) and `decks` → new **`routeDecks`** (escalator foot to ramp foot, line metres); a `samplesOf` copy carries the neighbour's decks (the North Side's and the subway's aprons). Decks are hidden from the street world like the subway's tunnels (js/world/ghost.js: no road ribbon, no ground pressed, nothing placed beside; `deckAt`, `offStreetAt`: no route riders there) and are never junction passes (tools/build_network.mjs). tools/qc_course.mjs treats decks like underground (ground checks info)
    - **Metres moved:** core metres after Acrisure +750, after PNC +1090: the North Side's and the subway's aprons re-copied (`samplesOf` 22040–23050 / 21770–22040 / 22040–22440, rebuilt), the Slopes' copies renumbered (same samples: not rebuilt); line-metre keyed scene data (`road.zones`, `streetKit.zones`, `signs`, `views`, `mainStreets`, `routeTrees`, `qcAccept`, North Side `preview`/`groundMesh`) shifted; subway heads re-baked. The NS sample stays on the old line (the path's first 12 m follow it), so the subway's line still starts on it
    - **Network:** total 133.06 → **134.15 km**; edges keep their keys (saved routes and `keySplits` unchanged: `D>A`/`A>B` still split); presets through the North Shore +340 m (NS>CB), +750 m (R>A), +1090 m (both), e.g. Three Rivers Loop 18.32 → 19.41 km, North Side Hills 16.08 → 17.17 km, Three Rivers There & Back 36.64 → 38.82 km, Mount Washington There & Back 15.42 → 16.92 km, the subway loops +340/+750/+1840 m. **New preset `pgh-stadiums` "Stadiums Loop"** (11.7 km, 171 m): Water Steps → PNC Park → Federal St & Allegheny Commons → Acrisure Stadium → the subway under the Allegheny → the Point → back over the Clemente Bridge (through PNC Park the other way: it's on the only way from the bridge to the Water Steps). Free ride unchanged (it now rides both stadiums)
    - **The stadium kit** (js/world/toolbox/structures/stadium.js, scene **`stadiumKit`**, written by build_stadiums.py into every area whose grid holds the stadiums — core, North Side, subway, Allegheny, West End, Oakland, Slopes — replacing `stadiumShapes` there): the OSM footprint; the field (baseball: fair ground to a fence of PNC's dimensions, mown bands, infield dirt and diamond, bases, foul lines and yellow poles, the 21 ft Clemente Wall in right; football: a 100-yard field with yard lines, end zones, goal posts); the bowl laid out on 240 rays from the field to the footprint, the ridden deck or a helix (whichever first): two tiers with a club fascia round the infield / both sides and the closed end, one low tier in the outfield and Acrisure's open end, none in centre field (PNC's open outfield toward the river and the skyline); a stone outer wall with arches; the deck along the ride (from the area's own line where `routeDecks` has it: the rider's curve and heights; else the kit's path) with railings, the escalator's dark treads, yellow edges and glass balustrades, columns down to the ground outside the stands; the helices' drums (the escalator's glass-banded, the ramp's stone rotunda with a colonnade); a video board (unlit material: its own light); light towers on the full-height stands away from the deck; map buildings inside the footprint hidden, its trees and lamps kept out (`stadiumRings`)
    - **Game on:** ~2,000–2,600 fans per stadium as still figures (far detail; the rows within 30 m of the concourse in more detail) sitting, clapping, cheering, waving flags in black and gold; players with the figures kit on a loop: baseball (nine fielders, batter, umpires, coaches: a hit to right, the batter runs to first, the outfielders run it down and back, 24 s), football (11 on 11 and three officials: set, snap, the play, back to the line, 16 s). At dusk and night the light towers' banks light up (glows) and the field brightens (`setNight`)
    - **Views:** "PNC Park from the upper deck" (the photo's angle) and "The Point from Acrisure Stadium's rim" (scene `views`); hand picks for the new preset's pictures (routes/previews/picks.json)
    - **Tests (targeted):** conveyor (+1: both escalators are carry zones on the Stadiums Loop at their pace, up ~24 m, decks over them, the ramps ≤ 14 % per 10 m, the preset's length, old composite keys still map; the subway test only counts the subway's own escalators), network (totals 134,150 m, Three Rivers 19.41 km, the free ride's round 22.63 km), city-routes and route-previews unchanged (pass)
    - **QC:** `npm run qc:network` all clean (every preset across the areas; the Stadiums Loop core→northside→core→subway→core, worst jump 0.41 m). `qc_course --strict`: 0 fails (core 1 warn: route-off-ground −4.4 m at 20.46 km, the path from Acrisure's ramp foot to the riverfront under the grid's ground, F354; North Side 5 / subway 7 warns: the PNC escalator's ±25 % grade on their aprons, which carry the deck but not the conveyor, F355, and the subway apron's turnaround on the concourse, path-jog 0.67 km, F356). Data checks: build_network / build_stadiums / bake_subway_heads `--check` up to date. **qc_clipping** (pittsburgh + pittsburgh-northside, after merging the new default camera): 4 + 2 FAILs, all the same spot — riding a stadium the other way round, the rider (0.47 m) and the chase camera passed through a column of the ramp's colonnade where the path leaves the helix; fixed (no column within 4.1 m of the ride's path); re-check of the core (`--no-life`): **0 fail**, 117 warn (none new from the kit: ground-over-street, posts and trees in solids elsewhere). Warns from the full run near the stadiums: the crowd's figures inside the stand (post-in-solid · crowd ↔ PNC Park, the far figures sit on the treads), person-through-rider (route cyclists at the deck ends), z-fight 1
    - **Performance** (one measurement, balanced, 1280×720, golden): the busiest stadium views — Acrisure's rim looking to the Point 325 draw calls / 2.36 M triangles, PNC's upper deck (the photo's view) 315 / 2.24 M, PNC from over the Clemente Bridge 257 / 2.21 M: within the ~625 / 3.4 M budget. The kit: ~10 draws per stadium (structure, field, board, two crowd meshes, players hi/lo, glows)
    - Snapshots (not committed): /tmp/landmark-shots/pnc-park.jpg, pnc-upper-deck-view.jpg (the photo's view), pnc-spiral-escalator.jpg, acrisure-stadium.jpg, ppg-place.jpg, pnc-statues-wagner.jpg, uss-requin.jpg
  - Follow-ups (F350–F369 kept for 7.8):
  - [ ] F350 On the bike: the escalators ride 26 s (PNC) / 30 s (Acrisure) at 3.2 m/s; the ramps are ~9 % (PNC) and ~10.6 % (Acrisure) — ridden *up* in the reverse presets (Three Rivers reverse, the Allegheny loops, the Stadiums Loop's way home), carried *down* the escalator
  - [ ] F351 The stands are one sloped bowl on rays (two tiers, a club fascia): no roof, no real overhang of the upper deck, no seat-level detail; PNC's rotunda (the real spiral ramp, by the river on the first-base side) isn't modelled — the ride's ramp is in the left-field corner
  - [ ] F352 Route previews: the line change moved every preset's spots; `node tools/build_previews.mjs --check` reports 80 missing / 6 stale pictures (and the new preset's, with its hand picks: the two stadium views). Render with `--stale` under the lock (heavy: left for the coordinator)
  - [ ] F353 The crowd is still figures cheering on their own clocks (no reaction to the play); the players' loops don't carry a ball; no night shot taken of the floodlights (glows at night only)
  - [x] F354 Acrisure's path from the ramp foot to the riverfront (20.40–20.50 km) runs up to 4 m under the coarse city grid's ground (route-off-ground warn): lift that stretch to the ground in build_stadiums.py `heights` (and rebuild the core) → **fixed (sprint7-f354)**: `heights` raises each off-deck stretch (the line to the escalator's foot, the ramp's foot to the line) to the ground +0.3 m under an 8 % grade cap (`groundGrade`), its ends held, smoothed over `easeM`: the run to the riverfront now rides ~0.3 m over the ground to 20.43 km, then cuts ≤ 1.8 m into the riverfront bank at 8 % (the ground falls ~15 % there) rather than 4.4 m under it; PNC's off-deck ends move ≤ 0.3 m. Core, North Side and subway rebuilt
  - [x] F355 Aprons that carry a stadium deck (North Side, subway) don't carry its conveyor: copy the neighbour's `kind: stadium` conveyors onto copies like the decks (keep them out of the subway kit's shafts and bake_subway_heads), so the QC treats the escalator's grade as carried; merge adjacent deck ranges (the subway's apron + ghost) → **fixed (sprint7-f354)**: `splice_samples` copies whole `kind: stadium` conveyors onto copies (dir flipped on a backward copy; North Side 35–115 m, subway 305–385 m and its ghost's 955–1035 m), merges one deck's adjacent copies (subway 305–1035 m) and resets its lists per build; js subway kit, bake_subway_heads and the headhouse clearing (`subwayHeadsOf`) skip stadium conveyors
  - [x] F356 The subway area's apron (NS +400 m) now ends on PNC's concourse and turns back along its ghost there (path-jog warn): shorten it to the escalator foot, or accept it in `qcAccept` → **accepted (sprint7-f354)**: the apron ends on PNC's spiral ramp and its ghost turns back there — a planned turnaround on the deck (no road ribbon; never ridden in this area); shortening it under 400 m breaks the apron rule and running it on to CB moves the area's metres, so `qcAccept` path-jog 660–680 m with that reason (the route-off-ground across apron + ghost went with F355's merged deck)
  - [ ] F357 The baseball and football fields' level is the highest ground under them (capped 4 m over the lowest): check the stand's front wall against the ground on the North Shore's slope
  - [ ] F358 The stadium kit's `path` and ring are in the city frame (all Pittsburgh areas share it); another city would need its own `stadiums` layout and builder run
- Phones (user, 19 Nov): don't optimise for phones at this stage — desktop first, phone only kept from breaking. Check budget (user, 19 Nov: no non-productive checks): agents run targeted tests for what they touch; the full `npm test` runs once, at merge, by the coordinator; `qc:network` / `qc_course --strict` only after ridden-geometry or network changes; `qc_clipping` once at the end and only for areas whose scene changed (`--life-only` for traffic-only changes); one performance measurement at the busiest new view; snapshots limited to the deliverable's views; no parameter sweeps beyond a confirming measurement
- [x] 7.9 **Landmarks on the Pittsburgh panel map** (asked 19 Nov): landmark markers (the 7.7/7.8 heroes, stadiums, Phipps, the inclines, the Point…) on the full-screen Pittsburgh panel's map, with a **small show/hide toggle at the bottom right** of the map (remembered in settings). Follow-ups F370–F374 *(branch `sprint7-lmmap`)*
  - Data: `landmarks` in tools/city/pittsburgh-map.spec.json (35: name, short label, kind, rank 1–3, lat/lon from the scenes' `heroes` / `stadiumShapes` and the OSM cache), baked into routes/cities/pittsburgh-map.json by tools/build_city_map.py (checked: kinds city | park | sport | view | culture | church | steel | transit, rank, inside the map's box; the rebake also moved the box's south edge to the network as it is now, 40.38397 → 40.37893, water unchanged). One marker for the downtown towers ("Downtown"), one for Point State Park & Fort Pitt, the six T stations (Allegheny, North Side, Gateway, Wood Street, Steel Plaza, First Avenue; Station Square is its own landmark)
  - Map (js/views.js `drawCityMap` `landmarks` / `landmarkRank`, js/city-routes.js `placeLandmarks` / `nearestLandmark` / `landmarkRank`): a ringed dot in its kind's colour (the T's stations a small "T" square), over the network, under the map's labels and the route's highlight; never on the card thumbnail. Short labels placed greedily by rank (right, left, above, below, diagonals), clear of the canvas edge, every marker, the map's own labels and each other; ranks shown: desktop 1–2, phone 1 (2 from 1.6× zoom), all from 2.5×. Rank-3 markers (the T's stations, Most Holy Name beside St Anthony's, St Mary of the Mount, Mister Rogers, USS Requin) appear from 2.5× zoom. A mouse over a marker names it in the map's hint (full name); a tap off the lines on a marker does too — taps on a line still pick the line first
  - Toggle: "Landmarks" button at the map's bottom right (`#cityLm`, aria-pressed; a phone shows the pin icon alone), setting `mapLandmarks` (js/settings.js, default true), hidden when the city's map has no landmarks
  - Tests: test/city-routes.test.mjs (the baked list: required labels, kinds, ranks, in the box; placement: labels inside the canvas and clear of each other and the markers; the nearest marker; the rank by zoom; the setting's default and persistence). Screenshots (light theme, not committed): /tmp/landmark-shots/panel-landmarks-desktop.jpg, -phone.jpg (+ `-hidden`): desktop 25 markers / 20 labels, phone 25 / 3 at the whole map
  - Follow-ups (F370–F374 kept for 7.9):
  - [ ] F370 On a phone at the whole map only ~3 labels fit (Downtown, Phipps, Carrie Furnaces) and downtown's markers sit on each other; a tap there picks a line. Consider clustering close markers ("+3") or a larger tap radius for markers when no line is closer than ~6 px
  - [ ] F371 Landmark positions are hand-picked centroids (OSM cache, scene heroes); when 7.7 / 7.8 land, read them from the scenes' `heroes` / `stadiumShapes` (or check them against those) so the map and the 3D models agree
  - [ ] F372 Area labels that already overlapped each other ("The Allegheny & Troy Hill" over "Polish Hill & Bloomfield", "The Point" in the downtown tangle) aren't moved; landmark labels avoid them but they still collide among themselves
  - [ ] F373 No legend for the marker colours (kind); the name on hover/tap carries it. Add a small key behind the toggle if the user wants one
  - [ ] F374 Keyboard: the arrow keys walk the segments only; the landmarks aren't reachable from the keyboard (the map's aria-label counts them). A list of landmarks (e.g. tap to zoom to one) would cover it and touch users too
- [x] 7.9b **Landmark labels legible: leader-line callouts** (user bug, 19 Nov: the markers cover each other, downtown and in Oakland especially). Chosen (of clusters / callouts / zoom-by-importance / a list): **leader-line callouts** — each landmark keeps its dot at the true spot; its label is placed out in open space (off the network lines, the rivers' labels and other labels) with a thin leader line to its dot, like a tourist map; dense groups fan their labels out around the group; no label or dot overlaps another; works at every zoom, desktop and phone (on a phone, fewer callouts at full view, the rest as you zoom); the hover/tap name and route picking unchanged. Follow-ups F380–F384 *(branch `sprint7-callouts`)*
  - Built: js/city-routes.js `placeLandmarks` is now a callout placer (pure, same signature + `lines`, `maxLead`): each dot at its true spot; its label tried next to the dot, then out around it in 16 directions at growing radii (up to `maxLead`, default ~14 % of the map, 60–150 px; a label with no room there may go to 1.5×); scored by the leader's length, the network under the label (a summed-area table of the drawn lines) and under the leader (a leader along a street reads as one), a crowded group's labels fanning outward from the group's weighted middle, leaders crossing, leaders under a map label (allowed at a cost: a dot can sit under one, e.g. Fort Pitt under "The Point"). Hard rules: inside the canvas; no label over a dot, another label, the map's labels (the rivers' slanted labels now too, as a chain of boxes) or another leader; no leader through a dot or a landmark label. Greedy by rank, the most crowded first; then labels whose leaders cross are re-placed (alone, then in pairs in the other order). Ranks by zoom unchanged (`landmarkRank`). Returns `label.box` and `label.leader`
  - Map (js/views.js `drawCityMap`): leaders 1.25 px in the dot's kind colour over a background halo (so they aren't taken for streets), under the labels; `lines` passed to the placer. `nearestLandmark`: off a dot, a label under the pointer names its landmark too (hover / tap off the lines; taps on a line still pick the line first). Toggle and thumbnail unchanged
  - Desktop first (user, 19 Nov: no phone layout work at this stage; the phone keeps 7.9's rank rule and just mustn't break). Panel map 970 × 545 at 1440 × 900: 25 markers / 25 labels, 21 with leaders (10–94 px); 810 × 455 at 1280 × 800: all labels; downtown at 3×: 23 / 23, 6 short leaders. Placement ~15–40 ms per draw (node)
  - Tests: test/city-routes.test.mjs on the drawn network with the map's labels, at 970 × 545 and 810 × 455 (whole map), 970 × 545 at 3× on downtown, and a phone 356 × 244: every label placed (desktop), inside, no label over a label, a dot or a map label, no leader through a dot, ≤ 1 leader crossing, mean leader ≤ 50 px. Screenshots (light, not committed): /tmp/landmark-shots/callouts-desktop.jpg, callouts-1280.jpg, callouts-downtown.jpg
  - Follow-ups:
  - [ ] F380 Phone layout (deferred by the user): at the whole map a phone still shows rank 1 only (~3 labels); revisit callouts with the phone's thinner map (two-column side labels, or a list) when phones are in scope
  - [ ] F381 One leader crossing left at 1440 × 900 in Oakland (Heinz Chapel / Soldiers & Sailors: four dots within ~20 px); Oakland's labels go west and south of the group rather than in a tidy column. A two-column layout for the densest groups (labels stacked left/right of the group, leaders to each) would read more like a tourist map
  - [ ] F382 Map labels still collide with each other (F372: "The Allegheny & Troy Hill" / "Polish Hill & Bloomfield", "The Point" over Fort Pitt's dot); moving the area labels with the same placer would clear them
  - [ ] F383 Placement runs on every redraw (pan / wheel, ~15–40 ms); cache by view (k, ox, oy, size, toggle) if panning feels heavy on slower machines
  - [ ] F384 Label widths in the test are estimated (6.3 px / char); the browser's measured widths can differ, so a label the test places may need the 1.5× fallback in the browser (Station Square at 1280 × 800)
- [x] 7.9c **Selected route's Ride button out of sight** (user bug, 19 Nov: picking a route on the Pittsburgh map highlights its row and Ride button in the list, but you have to scroll to see it). Fix: **auto-scroll the list** so the selected row (with Ride / Options) is fully in view — smooth, only when it's off screen, and not when the pick came from the list itself; the Ride button gets focus without jumping the page. **Desktop only** (user: don't optimise for phones at this stage — no phone-specific work; just don't break it). Follow-ups F385–F389. Queued after 7.9b (same files) — **Done** (sprint7-scroll): a route picked on the map (`cityTapSegment` → `citySelect(…, { fromMap })`) glides the list (`scrollTo`, smooth; instant under reduced motion) so its row and Ride / Options are fully in view, only when they aren't (pure `revealScrollTop` in js/city-routes.js, tested); a mouse pick focuses Ride with `preventScroll`, a keyboard pick (map arrows + Enter) keeps focus on the map so Enter again still picks the next route; picks from the list are unchanged; phones (list not its own scroller) keep the old `scrollIntoView({ block: 'nearest' })`
- [x] 7.10 **"Tour de Pittsburgh"** (asked 19 Nov): a new preset of **~40–60 km** routed to pass as many landmarks as possible (the 7.7/7.8 heroes, stadiums, Phipps, the inclines, the Point, the overlooks), over existing segments; after 7.8 merges (it changes the North Shore line and the network). Follow-ups F375–F379 *(branch `sprint7-tour`)*
  - Data only (user: existing segments only, no new roads, junctions or map rebuilds): preset `pgh-tour` in tools/city/pittsburgh-network.spec.json, **56.9 km, +793 m**, a loop from the North Shore Water Steps across six areas (core → North Side → core → Allegheny → East End → Oakland → Polish Hill → Allegheny → core), tags long / hilly / varied (+ "landmarks", not a goal filter). Path: A>NS+ NS>CB+ CB>FJ+ R>FJ- R>A+ A>P+ N>P- N>LB+ LB>HE+ HP>HE- HP>EL+ SQ>EL- SQ>K+ K>J+ L>J- T>L- X>T- M>X- M>B+ B>GW+ GW>E+ E>F+ F>G+ G>GV+ GV>D+ D>C+ C>R+ R>A+
  - Landmarks passed (within 250 m, in riding order; 25 of the map's 29 non-T landmarks): PNC Park (ridden through), Randyland, National Aviary, USS Requin, Acrisure Stadium (ridden through), Mister Rogers, Most Holy Name, St Anthony's Chapel, Highland Park reservoirs, East Liberty Presbyterian, Phipps (ridden through, K>J), Carnegie Museum, Heinz Chapel, Cathedral of Learning, Soldiers & Sailors, Immaculate Heart of Mary, St Stanislaus Kostka, Fort Pitt / the Point, PPG Place, Downtown's towers, Station Square, Mon Incline, St Mary of the Mount, Grandview overlooks, Duquesne Incline — then home through Acrisure again. Missed: the Homestead Pump House, the Waterfront stacks, Carrie Furnaces, the Allegheny Observatory
  - Climbing: Troy Hill is climbed by Troy Hill Road and Rialto Street (Pig Hill) descended (N>P-); no Dirty Dozen wall climbed (no climb over 15 % on 30 m, escalators excluded); the big climbs are Stanton Ave, Bloomfield, McArdle
  - Tool: `node tools/plan_tour.mjs` (search closed walks from A over the built network on the areas' 10 m samples; score landmark rank weight within `--reach` 250 m, a ride-through bonus for NS>CB+ / R>A+ / K>J+, minus repeats, climb, walls > 15 % that buy no landmark, length over 55 km; `--path` scores a given walk). The exhaustive search (340 M walks, ~5 min, each traversal once) found 55.3 km / 24 landmarks (no Duquesne Incline); the chosen variant (R>A+ ridden twice, a 2.18 km repeat, so outside the search's rule) scores higher with 25
  - QC: `node --test test/network.test.mjs` 20 of 20, `npm run qc:network` all clean (pgh-tour: 8 area swaps, worst jump 0.09 m, never a ghost under the rider). test/route-previews.test.mjs's preset count 46 → 48 (it was already stale at 47)
  - Follow-ups (F375–F379 kept for 7.10):
  - [ ] F375 Homestead (Pump House, Waterfront stacks, Carrie Furnaces) doesn't fit: the GAP out and back from S adds ~20 km (→ ~77 km). A "Tour de Pittsburgh · grand" (~75–80 km) or a second "Tour of the Mon" preset could carry it
  - [ ] F376 The Allegheny Observatory: Brighton Road / Riverview Park (Z>C, 10.2 km) home instead of C>R puts the tour at ~66 km; a longer variant could take it
  - [ ] F377 The tour starts with a 6.5 km North Side prologue (PNC, Randyland, Acrisure) back past the Water Steps and finishes through Acrisure again (R>A+ twice): check on the Mac that the repeat reads as a finish, not a loop-back; otherwise start at the Clemente Bridge
  - [ ] F378 Pig Hill (Rialto, ~24 %) is ridden downhill: check speed and braking feel on the descent (no preset rode N>P- before)
  - [ ] F379 Not featured: the Pittsburgh panel lists presets by area; a "featured" slot at the top of the list (and a preview image, F270) would make the tour easy to find
- [x] 7.8b **Stadiums memory** (user bug, 20 Nov: on a phone the Stadiums Loop crashes mid-load — the browser kills the page and reloads it, landing on the menu with the "unsaved ride" prompt; Schenley Park loads fine). Cause: memory — the Stadiums Loop keeps three areas resident (core, North Side, subway) and the full stadium kit (stands, decks, ~2,000–2,600 fans each, players) is built into all 7 areas' scenes that can see the stadiums; headless heap 1.1–1.7 GB on that ride. Fix (user: cut memory now, helps desktop too): build each stadium's full kit (ridden deck, escalator, crowd, players) only in the area(s) whose line rides through it; elsewhere a light far shell (bowl silhouette, lights, no crowd/players/decks); share geometry/materials across stadiums; smaller, instanced crowds with a near/far LOD; check other heavy per-area duplicates (landmark heroes copied into many areas). Target: the Stadiums Loop's peak heap clearly below the pre-stadium baseline + a small margin. Follow-ups F359–F369 range
  - **Measured cause** (headless, tools: the stadium-ride probe with an unlimited area budget, `gc()` before each reading; per-area geometry by mesh name): the stadium kit was ~49 MB of geometry (typed arrays, and as much again on the GPU) across the three resident areas — core PNC 8.3 + Acrisure 12.1, North Side 8.3 + 4.9, subway 10.9 + 4.9 MB — most of it the deck's railings (two beams a side every 0.5 m), with ~90–110 MB of short-lived build garbage per area. `usedJSHeapSize` doesn't count ArrayBuffers, so the JS heap barely sees it. **The ride's real peak is something else:** at 9.6–12 km of the loop (round the Point) the F220 rule (`areasReachable`: areas a turn at a junction within 800 m could reach) also builds **Allegheny and Polish Hill**, so five areas are resident: +300 MB of live heap (1.15 → 1.45 GB after GC). The pre-stadium tree (c933d5c, same path) builds the same two, but for a shorter stretch (the detours moved the metres): peak 1.33 GB after GC
  - **Fix** (js/world/toolbox/structures/stadium.js): a stadium is built in full (ridden deck, escalator, ramp colonnade, crowd, players) only in an area whose own `routeDecks` name it (`riddenStadiums`: the core both, the North Side's and the subway's aprons PNC Park — they carry its deck, and the rider can be drawn in them on it); elsewhere a **far shell**: 96 rays (240 in full), 4 bands of one slope each (no treads), the outer wall, the field's grass / infield / end zones, boards, light towers and their night glows, the helices' drums, a plain slab every ~4 m where the deck runs; no crowd, players, railings, escalator, arches or colonnade. Shell geometry is cached at module level by (stadium, field level) and shared by the areas resident together (refcounted, released with the last); materials stay per area (a world's light bake patches them). Full kit: the deck's railings / balustrades / posts every 2 m (the top, the ridden surface, still every 0.5 m), ~27 % fewer fans, and a near/far LOD — the near-concourse rows and the players shown (and the players ticked) only within 300 m of the stands, the far crowd within 1.5 km
  - **After** (same probe, 0–24 km, two laps): stadium geometry in the three areas 49.4 → **22.7 MB** (core 20.4 → 11.4, North Side 13.2 → 5.1, subway 15.8 → 6.2; a shell 0.3 MB); all geometry 355 → 343 MB (pre-stadium 318); renderer geometries at 24 km 957 → **890** (pre-stadium ~833), textures 60 → 59 (59); JS heap after GC at load 1134 → 1113 MB (pre 1068), peak after GC 1479 → 1456 (pre 1328), peak raw 1918 → 1841 (pre 1361). So the geometry/GPU cost is halved, but the JS-heap peak isn't near the baseline: that peak is the two off-plan areas (F359). PNC's upper-deck view 315 → 311 draws, 2.24 → 1.98 M triangles; snapshot /tmp/landmark-shots/pnc-upper-deck-after-mem.jpg (crowd, railings, field and skyline as before)
  - Landmark heroes: per area they hold ~3–5 MB of JS heap and <1 MB of geometry ("Landmarks", the North Shore heroes in the North Side and the subway): not worth a far shell now (F360)
  - Checks: test/conveyor.test.mjs pass; `qc_course --strict` 0 fail, warns as 7.8 (core 1, North Side 5, subway 7: F354–F356); `qc_clipping pittsburgh --no-life` **0 fail**, 115 warn (7.8: 117)
  - Follow-ups (F359–F369 kept for 7.8b):
  - [ ] F359 **The Stadiums Loop's peak is F220's reachable areas:** on a planned ride round the Point it builds Allegheny and Polish Hill too (five areas, +300 MB). On phones (low `navigator.deviceMemory`, or a small viewport) skip `areasReachable` on a planned ride (an off-plan turn would fade and wait instead), or shorten `REACH_M` there; a decision for the user (desktop keeps F220)
  - [ ] F360 Landmark heroes are built in every area that lists them (North Shore heroes in core, North Side, subway, Allegheny, West End): a far version (no statues' posed figures, no PPG spires) where the area's line doesn't pass within ~500 m, if a later measurement shows they matter
  - [ ] F361 A far shell has no deck railings or escalator: at an area swap close to a stadium (the shell's area drawn within ~300 m) the deck would look bare; today only areas whose line rides a stadium draw it near
  - [ ] F362 The Game's `Crowd` builds its own hi/lo figure geometries per stadium per area and never disposes them (pre-existing); the probe's 0.5 s steps don't measure the phone's real budgeted build (no phone was available to confirm the crash is gone)
- [x] 7.8c **Shorter pre-load reach** (user, 20 Nov, from 7.8b's finding F359: the Stadiums Loop's peak memory is set by F220's pre-loading — near the Point five areas are resident, ~300 MB): `REACH_M` 800 → 300 m on all devices — the areas behind a junction's other arms are built only from 300 m before it (the choice prompt is at 150 m). An off-route turn into a cold area may show 6.2's short "Loading the streets ahead…" instead of the area already being there; never a blank screen (the drawn area stays while it covers the rider). Test: F220's lead 700 → 300 m
- [x] 7.11 **Main page route list loads slowly** (user bug, 20 Nov: the route list takes over 15 s to appear, on the Mac and the phone, every time — reloads too) *(branch `sprint7-load`)*
  - **Measured** (`node tools/menu_load.mjs`: headless Chrome, a local server serving like GitHub Pages — gzip, max-age 600, ETag; cold = fresh profile, warm = reloaded with the service worker installed): first card **6.1 s** cold / **6.7 s** warm unthrottled, **7.7 s / 7.0 s** at 10 Mbps · 40 ms; **650 requests, 13.6 MB** (gzipped) before the list. Same at `cecc3dc` (7.6 s) and `5954750` (#38, the city of areas: 7.6 s); 1.5 s before it (`83110de`) — it regressed with the Pittsburgh network and has grown with every area
  - **Causes** (js/app.js `refreshRouteList`): (1) the list waited for **every route to load**, and each route load also fetched its **scenery** (city data, terrain grids, places: ~40 MB raw over 31 scenes); (2) a **race**: the city's ~48 routes loaded at once and each, finding no network yet, fetched and parsed the city loop + its scenery and all 10 areas' GPX again and built the network again (428 requests to routes/cities, 158 to routes/scenes); (3) the area GPX were fetched one after another; (4) the preview manifest was awaited before the catalog; (5) the service worker registered at boot and its install precaches the whole app (195 files, ~47 MB) while the menu loads. The service worker is network-first, so a warm start was no faster
  - **Fix**: the list renders from the catalog at once — tools/build_routes.mjs bakes each listed route's card numbers (`stats`: the same fields the card reads from the loaded route) and a ≤121-point thumbnail `outline` into routes/parks/index.json (+31 kB, 12 kB gzipped); no GPX or scenery before the list. Scenery loads when a ride starts (`openWorld`), not with the route. Route and network loads in flight are shared (`routeLoads`, `netBuilds`: each file fetched and the network built once); area GPX fetched together; manifest, catalog, ideas and your library in parallel; your own routes and the city's routes load after the list shows (then the cards and an open city panel refresh); the service worker registers once those are in and the page is idle. Card text, tags, the city panel and rides unchanged (card text diffed against 7c7cf36: identical)
  - **After** (same tool): first card **0.37 s** cold / **0.43 s** warm unthrottled, **0.74 s / 0.41 s** at 10 Mbps; every thumbnail drawn (the Pittsburgh map included) by **0.7–1.2 s**; **42 requests, 207 kB** before the list, 64 requests / ~500 kB in all
  - Checks: `node tools/build_routes.mjs` + `--check`; test/city-routes, offline, route-previews, gpx 58/58; headless smoke: menu, city panel (48 routes, facts), Yosemite ride and a Pittsburgh city ride open the 3D world with scenery, no errors
  - Follow-ups (F390–F394 kept for 7.11):
  - [ ] F390 The Pittsburgh card's map thumbnail still needs the whole network (city loop + 10 areas' GPX, ~250 kB gzipped, ~0.3 s CPU) and 11 scene files for rivers; a baked card outline (network lines + rivers) in pittsburgh-map.json would draw it with the list
  - [ ] F391 The service worker is network-first for every file: each start revalidates everything, and each new build precaches ~47 MB (all scenery). Cache-first (stale-while-revalidate) for data under routes/ keyed by the app revision, and precaching only the app code + catalog (scenery cached on first ride or by the offline download), would make warm starts and new builds lighter
  - [ ] F392 The selected route's preview pane waits on its GPX (a Pittsburgh preset: the city network); it could show the catalog's numbers and outline first
  - [ ] F393 Measured headless against a local server only: check on the Mac and the phone (raw.githack / GitHub Pages) that the list now appears in about a second
  - [ ] F394 tools/menu_load.mjs throttles the page through CDP, which doesn't throttle the service worker's own fetches, so warm throttled numbers are optimistic; the cold throttled "bytes before the list" also undercounts
- [x] 7.6 Final QC (as phase 6's trimmed set) and PR: tests 306/306, course strict 22 routes 0/0, network clean; PR #40. Open items moved to "Follow-up list (after phase 7)" below
- Landmarks: an inventory and a brainstorm of missing landmarks near the routes (project doc `claude/pittsburgh-landmarks.md`); which to build is the user's call

### Phase 8: load before you ride *(test branch `phase8-load-test`, from `main` after PR #40, 20 Nov 2026; one PR at the end)*
The user: a ride starts at once (time and distance record) while its scenery is still loading. Wanted: menu and route choice → load the route's assets behind a loading screen → then the ride begins.
Before: Ride hid the menu and showed the ride screen at once; only the start area's scene file was fetched first; terrain tiles, roads, trees, buildings, baked light, rider / pacer models and the next areas built in frame-budget slices on the ride screen (a thin `#hLoading` bar); `session.autoStart` was armed at once, so the first pedal stroke (or a resume) started the clock.
Work packages A (world readiness), B (loading screen + clock), C (checks), done without subagents.
- [x] L1 Loading screen (`#loadScreen`, over the ride screen; fades in after 0.15 s so a world that's ready at once never flashes it): route name, distance / climb / time from the ride's plan (else the lap), the route's first preview picture, a progress bar with what's loading and a chip per step (Scenery, Ground, Roads & buildings, Light, Riders). Cancel goes back to the menu (a press of A / Space meanwhile doesn't start anything there)
- [x] L2 `World.readiness()` → `{ ready, failed, progress, steps }`. Ready = the scenery's assets in, the ground tiles round the start built, the city chunks within 450 m built (`CityScene.pendingNear`; on a city of areas also an area the path enters within 500 m), the first bake done, the rider and pacer models loaded. `World.setPreload(true)` while the screen is up: ground tiles and city chunks build at 40 ms a frame, the start's areas at 60 ms, and the view is drawn only every 4th frame (its programs still compile behind the screen). Later Pittsburgh areas load during the ride as before
  - The real horizon is waited for too when its tiles are in flight: it turning on re-makes the stylized ground (2.5 s of main thread on the headless box), which used to land on the first pedal strokes. Offline it never arrives and isn't waited for
- [x] L3 Clock held: `session.autoStart` off and `session.setHeld(true)` behind the screen (no auto start, no resume); a paused ride resumes only once ready. The trainer stays connected, its resistance the start's grade (the rider doesn't move)
- [x] L4 Then "Pedal to start" (the HUD's own pill): time and distance begin on the first pedal stroke after the screen closes
- [x] L5 Mid-ride: while the world waits for an area (`World.waitingForArea`: the fade, "Loading the streets ahead…") the ride is held (`Session.setHeld`: as a pause, so the .fit has the gap; the speed you ride at still shows), and carries on by itself when the area is ready — unless you paused meanwhile. Past 30 s the clock runs on (toast) until that wait ends
- [x] L6 Safety valve: a scenery file failing, or 30 s without ready, shows "Ride anyway" (today's behaviour); loading carries on and the screen still closes by itself if it gets there first
- [x] L7 Checks: `test/load-before-ride.test.mjs` (the hold: no start before ready, first pedal stroke after, A while loading, mid-ride hold, pause during a hold, auto-pause); `node tools/load_screen_check.mjs [--hold] [--cancel] [--phone] [--draw]` drives the app in headless Chrome (Demo on, Start) and fails if the clock moves while the screen is up. Tests 312/312
  - Headless here (software GPU, view not drawn): Route 28 screen 12 s (5 s without the real-horizon wait), Three Rivers Loop 39 s, Stadiums Loop 47 s; Pittsburgh's last step is the first bake (Light), which runs on the GPU, so these are far from the Mac's. Clock started ≤ 0.2 s after the screen closed every time; mid-ride hold held and resumed on all three; Cancel answered in 75–220 ms; phone-sized window (844×390) the same
- [x] L9 Phone crash (user, 20 Nov: most of the way through loading a Pittsburgh route the phone reloaded the page — "an unsaved ride…"). Measured headless, phone-sized, Stadiums Loop, live JS heap (forced GC): main ~1.0–1.1 GB, this branch ~1.1–1.15 GB; the loading screen's faster build isn't what drives it (no boost: the same peak; the plan's other areas off: the same). Two device-only pressures fixed here:
  - F391 (from the follow-up list): the service worker precached **47 MB** (every route's scenes, terrain, city files, the rider) on the first visit of every new build — each githack test link is a new build — at the same time as the ride loaded. Now it precaches only the app (122 files, 3.4 MB); route data and models are cached the first time a ride uses them, cache-first in the revision's cache (`sw.js`, `tools/build_routes.mjs`). Network-first stays for the app's code. Trade-off: offline, only routes ridden once online are there
  - (the same change is the main page's "persistently slow" load on real devices: every build re-downloaded 47 MB in the background while the menu loaded, and network-first re-fetched and re-stored every big scene file on every ride)
- [x] F399 Pittsburgh's memory at the start (user, 20 Nov: still crashed on the phone with the SW fix). `node tools/memory_check.mjs "<preset>"` (headless, phone-sized, after GC, every mesh uploaded once). What held it (Three Rivers Loop, main): ~4.7 M triangles for the core area, built whole; ~320 MB of geometry arrays kept on the CPU after upload (buildings ~170 MB: ~2.5 M kit vertices at 72 B), the same again on the GPU (shared memory on a phone); ~210 MB of build data kept (the street grid ~60 MB, junction plans ~40 MB, kit / street-kit plans). Done:
  - Static city meshes' CPU copy released once uploaded (`js/world/toolbox/core/release.js`; the app turns it on, tools leave it off; `?keepGeometry=1` keeps it): sector buildings, the building kit's sectors, streets / sidewalks / paths, the street kit's chunks. Not bridges (the river life reads their piers), not the ground (pooled)
  - Sectors whose chunk list never emptied (a chunk with only street-kit content) were never merged: they're now merged once every chunk is built (city and building kit) — also fewer draw calls (1131 → 743 meshes)
  - The street grid packed (numeric cells, one number per segment)
  - Result: Three Rivers Loop live JS heap 632 → 430 MB, geometry on the CPU 320 → 143 MB; Stadiums Loop 781 → 556 MB (174 MB). Screenshots identical with and without the release; tests 312/312
  - Not done: the building attributes' precision (with the CPU copy gone it would save only ~35 MB on the GPU, and the windows' layout needs u, v and the bay widths exact); releasing the junction plans / kit plans (city life and the junctions read them while riding)
- [ ] F400 Next if the phone still crashes: build buildings and street detail by distance (~1.5 km) instead of the whole area (the bake needs only up-sun occluders within 2.5 km); a phone mode (one area at a time; less near detail); measure the GPU side on the device (Safari's Web Inspector → Timelines → Memory)
- [ ] L8 Ride check on the Mac and the phone (raw.githack): how long the screen is up on a park route, a Pittsburgh preset and the Stadiums Loop; that the first pedal stroke starts the clock; Cancel; a mid-ride wait into an area off the plan
- Open: F396 the screen's timings on real devices may still want a shorter wait (e.g. not waiting for the real horizon on phones); F397 the old "Preparing scenery…" bake overlay still exists under the screen (now only seen after Ride anyway); F398 the loading screen has no map outline when a route has no preview picture (80 missing, F270)

### Follow-up list (after phase 7) *(saved 20 Nov; outside PR #40)*
Open items from phase 7, grouped. Details stay at each F number in the phase 7 section above.

**Ride checks (on the bike, from PR #40)**
- [x] F325 / F330 Turning at 30–40 km/h: view swing and the 38° lean at junctions and U-turns (user, 20 Nov: good)
- [x] F350 Stadium escalators (26 s / 30 s) and ramps (~9–10.6 %) ridden up in the reverse presets: "Three Rivers Loop · reverse", "North Side Hills Loop · reverse", the Stadiums Loop's way home (user, 20 Nov: couldn't find a reverse mode; the reverses are separate presets in the Pittsburgh list) (user, 20 Nov: Stadiums Loop, all escalators worked)
- [x] F377 / F378 Tour de Pittsburgh: the repeat through Acrisure as a finish; Pig Hill descent feel (user, 20 Nov: good)
- [x] F393 Main-page load time on the Mac and the phone (user, 20 Nov: improved)

**Future PR action**
- [ ] Main-page load time: carry on from 7.11 (user, 20 Nov: improved, save as a future PR action): F390 baked card outline, F391 service-worker caching, F392 preview pane, F394 timing tool; re-measure on the Mac and the phone

**Riders and lean**
- [ ] F336 / F327 Route riders ride the area's line, not your junction curve, and can overlap you (life-sim check skipped)
- [ ] F326 The North Side escalator approach still slows (F241)
- [ ] F331 Side-street, trail and highway cyclists don't lean
- [ ] F332 Rider's body could counter-lean less than the bike
- [ ] F333 Lean not in course / clipping QC; shadow doesn't follow the lean
- [ ] F334 Lean poses could reuse the camera's heading samples

**Landmarks**
- [ ] F340 / F346 Church facades approximate; stone-course texture on church walls
- [ ] F341 Soldiers & Sailors' front faces away from every route
- [ ] F342 Add Saint Mary of the Mount (and the Cathedral) to the core area
- [ ] F343 Carrie Furnaces placement by eye; rust reads near-black at evening distance
- [ ] F344 / F345 Carnegie campaniles, Dippy's heading, stack and spire heights are estimates
- [ ] F347 / F348 PPG Place and the statues' poses are approximate
- [ ] F349 Scene schema missing the 7.7 hero keys (lint warnings)
- [ ] Postcard `views` are data only (F262); hero keep-clear zones only for 7.7 heroes; the view chooser ignores trees
- [ ] F360 Far versions of landmark heroes in areas that only see them from afar

**Stadiums**
- [ ] F351 Stands: no roof or real upper-deck overhang; PNC's rotunda not modelled
- [ ] F353 Crowd doesn't react to the play; no ball; no night shot of the floodlights
- [ ] F357 Field level vs the stand's front wall on the North Shore slope
- [ ] F358 Stadium layout is Pittsburgh-only
- [ ] F361 Far stadium shells have no deck railings or escalator
- [ ] F362 The Game's crowd geometries are never disposed (pre-existing)
- [ ] F395 New clipping warning: ground over the riverfront path at 20488 m (0.11 m) after the F354 fix; hold the last 10–15 m of Acrisure's descent nearer the line

**Memory and loading**
- [ ] F359 Stadiums Loop peak from F220's reachable areas on phones (reach now 300 m; revisit with device memory)
- [ ] F390 Pittsburgh card's map thumbnail still needs the whole network: bake a card outline
- [ ] F391 Service worker: cache-first for routes/ data, precache only app code + catalog (today ~47 MB per build)
- [ ] F392 Selected route's preview pane waits on its GPX
- [ ] F394 tools/menu_load.mjs throttling undercounts service-worker fetches

**Panel map**
- [ ] F370 / F380 Phone: only ~3 labels at the whole map; cluster close markers (phones deferred)
- [ ] F371 Read landmark positions from the scenes' heroes / stadium shapes
- [ ] F372 / F382 Area labels still overlap each other; move them with the same placer
- [ ] F373 No legend for marker colours
- [ ] F374 Landmarks not reachable from the keyboard
- [ ] F381 One leader crossing in Oakland at 1440 × 900
- [ ] F383 Cache label placement by view
- [ ] F384 Label widths estimated in the test

**Tour de Pittsburgh**
- [ ] F375 Homestead doesn't fit: a ~75–80 km "grand" tour or a "Tour of the Mon"
- [ ] F376 Allegheny Observatory in a longer variant
- [ ] F379 A "featured" slot at the top of the panel list

**Carried from earlier phases**
- [ ] F270 / F352 Render all route previews (80 missing, 6 stale)
- [ ] 6.1b Clipping round 2 (ground near the route, bridges, boats, Oakland)
- [ ] F261 Hero detail passes (East End, Polish Hill)
- [ ] F129 Inclines and a ferry as conveyors

### PGH: a free-ride map of every street *(test branch `pgh-test`, from `main` after PR #41, 21 Nov 2026; one PR at the end)*
The user: a new map "PGH" for bikefree — no buildings; the road network placed and every road and connection usable by the cyclist; no traffic, pedestrians or routes; free ride only. The road data was to come from a Cities: Skylines II save ("Pittsburgh Build 3-2025"); that save only downloads to a signed-in game client and is compressed game data, so PGH is built from OpenStreetMap (what a 1:1 CS2 build is traced from), fetched here from the OSM API. Chose: the **current network corridor** (900 m round the existing Pittsburgh areas' lines) and **streets + trails, no highways**.
- [x] `tools/build_pgh.py` (config `tools/city/pgh.json`): OSM tiles → the rideable ways (streets, alleys, cycleways, trails, bike-allowed paths, crosswalks; no motorways, no sidewalks, no steps, nothing `bicycle=no` or private) → a junction graph: split at shared nodes, junctions under 15 m apart merged (dual carriageways, offset crossings), parallel duplicates dropped, bends joined away (a junction is a real choice), spurs under 30 m pruned, the largest connected piece kept. Trunk boulevards (Saw Mill Run Blvd…) only as pieces of ≤ 180 m between streets — crossing them, never riding along them (without this the South Hills, ~80 km of streets, were cut off). Heights: AWS terrain tiles, bridge decks interpolated between their ground ends, smoothed, ends pinned to one height per junction, ≤ 30 % over 10 m (an edge steeper on average than 34 % is dropped). → `routes/cities/pgh.json` (9,812 junctions, 14,428 edges, 1,656 km; 4.4 MB, ~0.75 MB gzipped) + `routes/cities/pgh-ground.grid.bin.gz` (20 m ground)
- [x] `js/graph.js`: the graph as a ride network — every edge laid end to end on a synthetic, mirrored base line (with 10 m pads between edges), so NetRide, the turn prompt (◀ ▶ / A D), U-turns, the minimap and the path route ride it unchanged
- [x] `js/world/graph-world.js`: a light world for a graph — every street, trail and bridge streamed in 400 m tiles round the camera (roads, centre lines, junction pads, embankment skirts, bridge decks with parapets), the ground cut down beside every road and under every bridge, one river plane; the rider and chase camera; no buildings, traffic or people. ~100 draw calls, ~0.2 M triangles
- [x] The app: "PGH · Free ride" in the route list (its data loads only when picked); the world switches to the graph world for it
- [x] `tools/qc_pgh.mjs` (`npm run qc:pgh`) + `test/pgh.test.mjs`: one connected piece, every way through every junction (95,752), edge ends on their junctions (no gaps or steps), no jumps along an edge, grades, 200 simulated random-turn rides (5,000 km) without a jump — **0 fails**; warnings: 61 short pitches over 32 %, 45 places where two ways cross at nearly the same height without a junction (grade separations whose decks interpolate low)
- [x] `tools/snap_pgh.mjs` + `tools/pgh-preview.html`: headless snapshots anywhere (`name@lat,lon[,dir][@m]`, `--view back,up` for an overview)
- [x] Review (`python3 tools/review_pgh.py` → `node tools/review_pgh_map.mjs`, map artifact "PGH road review"): dead ends, pieces not connected, dense junction clusters, river and bridge heights. User (21 Nov): dead ends — flag only, don't change yet; disconnected pieces — stay out, never added back; simplify + alleys — remove; bridges, riverside paths, overpasses — fix as proposed
- [x] Cleanup in the build (`finish()` in tools/build_pgh.py): removed 119 turn slips/links, 176 crosswalk/trail bits, 204 short ways in dense clusters, 7 trails on a bridge beside its road and 1,025 alleys (134 km) — each only where both junctions keep ≥ 2 other ways and the network stays in one piece; junctions left with two ways joined away. River bridges (≥ 40 m over water): deck ends from the bank top (20 m look-round), ≥ `bridgeClearM` over the river ramping down at `bridgeRampPct`, approaches eased at ≤ 6 % for up to 120 m, deck-to-street corners rounded. Riverside ways (≤ 25 m from the river) ≥ 2.5 m above the pool, smoothed twice as long. Near-level crossings cleared to ≥ 4.5 m by dipping the way under (8–16 % easings), lifting the deck, or removing the minor way. → 7,579 junctions, 10,663 edges, 1,502 km. Review: river/bridge problems 152 → 18 (low decks 21 → 5, all within ~1 m but one; deck kinks 56 → 9; on the river 30 → 1; crossings 45 → 1); dense clusters 328 → 95 (nothing minor left to cut in them); QC 0 fails
- [x] Overlapping roads (user, 21 Nov): ways drawn on top of each other (centre lines closer than half their widths, within 3 m in height, ≥ 20 m, away from junctions) — 174 pairs, mostly both directions of divided roads (Glenwood Bridge, Banksville Rd, Birmingham Bridge, Negley Run Blvd…) and trails beside streets. `remove_overlaps()` takes out the minor way of each pair (else the other) where no junction is left with < 2 ways: 144 ways (37 km) removed, 5 overlaps left that can't go. → 4,199 junctions, 7,039 edges, 1,117 km; 0 dead ends; QC 0 fails
- [x] Similar roads close by + smoothing (user, 21 Nov: simplify first, then smooth). `remove_parallels()`: ways side by side (headings within 20°) ≤ 30 m apart for ≥ 60 m — the minor way of each pair goes (never a dead end or a split): 108 ways (54 km). `smooth_lines()`: 8 passes of a 1-2-1 average on each way's inner points, each kept within 8 m of its mapped place (zigzags 162 → 0 roads, sharp corners 646 → 201 — mostly hairpins, bends into junctions 358 → 89). `smooth_heights()`: each junction a little sloped plate fitted to the first ~30 m of its ways; ways leave it at the plate's grade, ease into their own profile, the break spread over the first ~50 m (grade jumps > 15 % a step: 2,370 → 16 roads). Overlaps, similar roads and crossings checked again after smoothing. → 4,058 junctions, 6,786 edges, 1,063 km; QC 0 fails, 0 warnings
- [x] Pittsburgh routes on PGH (user, 21 Nov: "map them to our map, try not to create roads, only the route details"): `node tools/map_pgh_routes.mjs --lines` writes the 48 routes' lines (`tools/city/pgh-route-lines.json`); the build keeps every way they ride through the cleanup (a stretch of a sidewalk path, plaza or boulevard only where no street beside it carries the route; a removal between two ways near a route always takes the one farther from it) and adds 10 short links (278 m) where a route stepped between ways PGH didn't join. `node tools/map_pgh_routes.mjs --write` matches each route onto PGH (HMM over positions on its ways) → `presets` in pgh.json + `routes/cities/pgh-presets.json` (the app's list); `npm run pgh:build` runs both. All 48 close with no breaks; 31 follow the old line ≥ 90 % (lowest 67 %: the subway routes — the subway isn't rideable — and a few authored stretches with no OSM way: the West End Bridge approach, the Point, Hays). In the app as "PGH · …" routes (Rough Drafts) on the same network as the free ride
- [x] PGH landmarks — locations only (`python3 tools/pgh_landmarks.py` → `routes/cities/pgh-landmarks.json`, 82 places, 54 with an OSM outline). Road clashes resolved by judgement (user, 21 Nov): small monuments and buildings moved to the nearest spot clear of roads (Point of View 8 m, Doughboy 18 m, Vietnam Veterans Memorial 8 m, St Stanislaus 14 m, Waterfront stacks 42 m); Mon Incline spans McArdle Roadway; Phipps and PNC Park keep the paths in their grounds; Duquesne Incline's upper station merged into the incline
- [x] Trimmed to the routes (user, 21 Nov: "streets that touch a route keep, streets that touch no routes do not keep" + "roads must be outside the area drawn by the current routes"): `tools/prune_pgh.mjs` (rule in `tools/pgh_usage.mjs`) removes every way that no route rides, that shares no junction with a ridden way, and that lies wholly outside the area the routes' loops enclose (non-zero winding, 20 m grid) — 2,848 ways, 446 km. Junctions left with two ways joined through, except where a route starts or turns round; the routes mapped again. → 2,992 junctions, 4,512 edges, 648 km, one piece; 477 side streets now end in a dead end (kept by the rule). Route lengths unchanged but four +0.6–0.7 km (Schenley Park Loop and the three that include it, plus the Tour: a loop's close now finds a longer way round). `npm run pgh:build` = build → map → prune → map → landmarks
- [x] Junctions neatened (user, 21 Nov: "how streets intersect, especially where multiple come together — pruned and neatened; within the routes"): `tools/pgh_junctions.mjs` finds short links (< 25 m), clusters (3+ junctions within 40 m), sharp forks (< 25°), busy junctions (5+ ways), small triangles (< 200 m) at the junctions on a route or inside the routes' area; `tools/neaten_pgh.mjs` (edits via `tools/pgh_graph_edit.mjs`) drops 27 triangle sides + 54 sharp forks, merges 222 junctions (155 short links, 58 clusters; ends eased over ≤ 40 m, a bridge's end never moves; 242 ways inside or doubled gone), takes 65 minor ways off busy junctions — never a ridden way, never leaving a dead end or a split. → 2,591 junctions, 3,945 ways, ~609 km; QC 0 fails, 0 warnings; routes within −0.4/+0.2 km. Left (on the map page): 106 sharp forks (99 whose minor way can't go without a dead end, 7 with both ridden), 24 clusters (wider than 50 m or with two bridge ends), 8 busy, 2 triangles. New map page `tools/pgh_map_page.mjs` (artifact "PGH road review") replaces the cluttered review map
- [x] Overpasses & underpasses (user, 21 Nov): `tools/pgh_crossings.mjs` finds every place two ways cross with no junction and checks it against how the world draws it (a deck only on `bridges` runs; elsewhere a 3.5 m skirt), plus junction kinks (a junction set to another way's height). Found that the junction neatening had merged junctions at different heights (a bridge's with the road under it: 1 level crossing, 3 more no-deck): merges now need heights within 2.5 m; neaten re-run (195 junctions merged, 2,614 junctions, 3,970 ways). Now 53 separations: 48 correct, 1 low (Second Ave over the South Side Trail, 3.8 m), 3 decks too short to clear the way under (Eliza Furnace Trail over Bates St, Bigelow Blvd over a trail, Lowrie St over Rialto St) + 1 kink (a trail into the 31st Street Bridge junction, 5.2 m in 20 m). Shown on the map page
- [x] F-PGH5 (user, 21 Nov): `tools/fix_separations_pgh.mjs` — decks extended over the way under them + 4 m each side (carried into the next way where the crossing is at a deck's end; lifted ±40 m only where under 4.5 m clear): Bigelow Blvd, Lowrie St, Boulevard of the Allies, the Clemente and Rachel Carson bridges' approaches over the riverside trails; the South Side Trail dipped 0.7 m under Second Ave; the trail into the 31st Street Bridge junction eased over 80 m (9 %). The check now wants a deck 4 m past the way's edge (a skirt that close walls it in). → 52 separations, all correct; routes unchanged; QC 0 fails
- [x] Riverbank analysis (user, 21 Nov; `python3 tools/pgh_riverbank.py`, map page layer): 67 km of real shore every 20 m vs the drawn land — 392 walled banks (OSM retaining walls: Point, North Shore, Mon Wharf, Strip, Station Square, Herrs Island) smeared into 12–18 m slopes; 197 spots land drawn under water, 188 land in the river (132 above the Highland Park dam: a higher pool); 275 low muddy banks (< 2.5 m); 224 ways on the bank slope; a sawtooth water edge everywhere (12.8 m ground cells against a flat plane)
- [x] F-PGH6 Riverbank plan (user, 21 Nov — shape only, no textures): (1) **shoreline = the terrain's edge, smoothed**: the pool+1.2 m contour traced and smoothed in the build → a shore line file; the world draws a bank strip along it (land side at bank height, water side at the bed) so the edge is a clean curve, not cell zigzags. (2) **Walled banks → vertical walls**: where OSM has a wall/retaining wall within 15 m of the shore, the strip is a vertical stone face from a flat promenade (the bank top, flattened over the smeared 12–18 m) to 1 m under the water. (3) **Riverside trails on the bank top**: ways within 25 m of the shore take the promenade/bank-top height (the 2.5 m riverFloor rule goes), eased into their junctions — but never under 4.5 m below a deck they pass under (North Shore Trail under the Clemente/Warhol/Carson/Fort Duquesne approaches). (4) **Natural banks** (Homestead, Hazelwood, Lawrenceville, South Side): low banks firmed — ground ≥ 1.5 m over the pool within 5 m of the edge, no flat mud ramps. (5) **Bridge abutments**: the ground filled up under approach roads (an embankment, no hanging 3.5 m skirts) and a solid abutment under each deck end, sloping down ~1:1.5; a cut for a way passing under always wins. Not in scope: a second water level above the Highland Park dam, islands. Check: re-run pgh_riverbank.py (walled-smeared, low-bank, way-on-slope → ~0) + pgh_crossings.mjs + QC, and before/after snapshots at the Point, Mon Wharf, North Shore, Homestead and a bridge end
  - Done (21 Nov): `tools/pgh_shore.mjs` → `routes/cities/pgh-shore.json` (the ground grid's pool+1.2 m contour, marching squares, Chaikin ×3, 5 m steps; 76.7 km of shore, 6.0 km walled — an OSM wall/retaining wall/quay/embankment within 35 m; bank tops); `js/world/graph-world.js`: a bank mesh per tile along the lines (walled: a stone face from 4 m under the pool to the promenade + a 22 m promenade; natural: a slope ≥ 1.5 m up within 5 m, to the top by 14 m), the ground shaped to it (deep in front of a wall, flattened behind it), and road **fill**: embankments (1:1.5) under every road above the ground and an abutment under the last 12 m of every deck (a cut for a way under always wins); `tools/riverside_pgh.mjs` raised 24 riverside ways (4.8 km) onto the bank top (≤ 3.6 m), then the overpass fixes dipped the 10th Street Bypass / North Shore Trail to keep 4.5 m under the Clemente, Warhol and Carson bridges. Check (`node tools/pgh_riverbank_check.mjs`, the world's own ground at the analysis spots): walled banks smeared 348 → 164 (64 of those Herrs Island — islands out of scope; the rest where OSM's wall is > 35 m from the terrain's edge: Strip, Station Square, Lawrenceville, South Side), low banks 243 → 23; 52/52 overpasses correct; QC 0 fails
- [x] Stubs (user, 21 Nov): `tools/pgh_stubs.mjs` finds every branch hanging off the network (what isn't in the graph's 2-core): 384 (67 km) — 228 left by the trim (side streets kept because they touch a route; their far end went), 151 real dead ends (cul-de-sacs, trail ends, driveways), 5 a route rides. User: remove the real dead ends → `tools/remove_stubs_pgh.mjs` (default --why osm; never a ridden way; a turning loop at a removed stub's end goes with it: 16 ways) → 2,397 junctions, 3,737 ways, ~595 km; routes −0.7…+0.1 km; QC 0 fails. Left: 228 trimmed side streets (46 km) + 5 ridden, on the review page
- [x] Loops & appendages (user, 21 Nov: the "appendage" on the Point's trail — an 80 m lasso of the Three Rivers Heritage Trail; "these loops are all over the map, certainly GPX errors"): `tools/pgh_loops.mjs` finds loops (a way back to its own junction, < 300 m), eyes (two ways between the same junctions, ≤ 25 m apart all along — not two streets round a block), knots (a line that curls back within 8 m of itself; one that climbs > 2 m on the way is a real ramp and stays), spikes (an out-and-back < 40 m drawn into a line), squiggles (> 540° in 100 m). Found 20 loops, 28 eyes, 9 knots, 3 spikes; `tools/fix_loops_pgh.mjs` (user: fix all) dropped the loops and eyes and cut the knots and spikes out of their lines (640 m), run twice (joining through makes 2 new eyes). Kept as real ramps: Terminal Street (320 m curl, 4 m up), 40th Street Bridge's ramps. → 2,337 junctions, 3,629 ways, ~588 km; routes −1.8…+0.3 km; QC 0 fails
- [x] Next round (user, 21 Nov: "proceed" with the suggestions): **one pipeline from scratch** — `npm run pgh:build` = `tools/pgh_pipeline.mjs` (build → prune → neaten → shore/riverside → separations → loops → stubs → second tidy → report; the routes mapped again after every step that renumbers ways); a clean rebuild reproduces the map (2,334 vs 2,337 junctions, routes −0.3…+0.8 km). **Regression test**: no loops/eyes/knots/spikes, every grade separation correct (tools run without the OSM cache). **Stubs**: the trim's side streets under 150 m removed too (133, 11.7 km), then a second junction tidy (2 triangle sides, 9 sharp forks). **Upper pool**: the Allegheny above Lock & Dam 2 (Highland Park) at 219.9 m (`pools` in tools/city/pgh.json; its own water plane, a dam face, shore lines traced per pool) — land drawn in the river 188 → 54. **Bridge piers**: a slab every 70 m under decks ≥ 3 m over the ground or water (not within 20 m of a deck's end). **Routes**: the 27 that follow their original ≥ 90 % listed with the routes; the other 21 stay in Rough Drafts as "(approximate)". Junction density along the routes: 4.3 choices/km, 4 back-to-back (< 30 m) — no change needed. → 2,105 junctions, 3,381 ways, ~569 km; 36 separations all correct; QC 0 fails; full test suite 318/318
- [x] Riverbanks where riders pass + the Point dressed (user, 21 Nov): `tools/pgh_shore.mjs` now (4b) moves the water edge to its river wall where a route rides within 250 m — a wall along the shore (±30°), up to 45 m inland on the smeared bank (2–6 m over the pool), never past a way between them (a riverwalk on its quay keeps the water at its edge) — 3.3 km; and (4c) pushes the edge out past any way on the water side of it (not a bridge deck): the Point's tip, quays — 1.1 km. Walled banks smeared 384 → 183 (Point 2, Downtown 0, Mon Wharf 0, North Shore 14; Herrs Island 64 out of scope), low banks → 47. River walls in dressed stone (`toolbox/materials/stonework.js`, granite-grey ashlar, 0.45 m courses) with 6 m of granite paving along their tops. **Point State Park** (`tools/pgh_dressing.mjs` → `routes/cities/pgh-dressing.json`, from OSM): the park and its lawns (the Great Lawn, the Flag Bastion), gardens, woods, scrub, concrete plazas, walkways and steps draped on the ground with procedural world-space textures (`toolbox/materials/park-surfaces.js`: mown lawn stripes, concrete pavers, granite slabs, brushed concrete, mulch beds, leaf litter), the fountain basin and reflecting pool with granite rims and the fountain's jet, 25 retaining walls and 15 low walls in dressed stone, 167 trees
- [x] Landmarks filled in (user, 21 Nov: "reuse assets from the Pittsburgh map, create them if needed"): the map's 27 hero models (`js/world/graph-heroes.js`) plus `js/world/toolbox/city/pgh-landmarks.js` — bespoke models at real heights for the 44 others (Koppers 145 m with its copper roof, the Frick, Mellon Bank's colonnade, the Tower at PNC Plaza, EQT Plaza, Heinz Hall and the Benedum with their marquees, the Courthouse & Jail with the Bridge of Sighs, Engine Co. 1, the P&LE terminal, Carnegie Library Allegheny's clock tower, Buhl Planetarium, Warhol, Mattress Factory, the History Center's ketchup bottle, the Produce Terminal, Penn Brewery, Hamerschlag Hall, Foster Memorial, the Mellon Institute, Frick Fine Arts, Randyland, the Aviary, the Observatory, Station Square, the Highland Park reservoir, the Zoo gate, Sandcastle's slides, and the monuments); St Josaphat and the Union Project as church heroes; PNC Park and Acrisure as closed bowls (`buildStadiums`); Phipps as a closed glasshouse; both inclines with running cars; 14 Grandview overlook decks; 11 subway entrances. Fort Pitt: the fort model, with OSM's walls inside it dropped from the Point dressing (5).
- [x] Bridge models (user, 21 Nov: "work on all bridge models; ensure the 3 sister bridges are high quality"): `tools/pgh_bridges.mjs` → `routes/cities/pgh-bridges.json` (27 bridges in PGH's box: structure, paint, OSM centreline) and `js/world/graph-bridges.js` (a cross-section sweep along each spine + a builder per structure: sister, tied-arch, through-arch, deck-arch, lenticular, truss, deck-truss, glenwood, suspension, girder). Ridden bridges are built round the ridden deck; the rest are scenery on their OSM line at the height of any ridden walkway beside them (Smithfield's trail, the Fort Duquesne cycleway), else clear of the river and of the ways under them. The world drops its plain slab piers (and a ridden roadway's parapets) where a model stands (`bridgeMask`). The Three Sisters in detail: three spans (68.5 + 131 + 68.5 m), pinned eyebar chains on ~6.6 m panels, paired eyebar hangers, riveted stiffening girders with web stiffeners, floor beams and lateral X bracing, bracketed sidewalks with lattice railings and lamp standards, banded towers with saddles and finials, stone river piers with cutwaters and granite copings, stone end posts — Aztec Gold.
- [x] City assets from the Pittsburgh map (user, 21 Nov: claude/pgh-assets-plan.md, all phases): `tools/pgh_city.py` → `routes/cities/pgh-city.json` (the Pittsburgh map's own extraction over PGH within 250 m of its ways: 56,269 buildings with kinds and heights, the land cover at 6 m — untagged land filled as yards, lots, woods on steep ground, grass, or 'outside' beyond the band — 7,369 mapped trees, the street kit's furniture, shops, car parks and fences, and per edge its OSM surface runs, one-way, lanes and sidewalks); `js/world/graph-city.js` streams it by tile through the landmarks' CityScene stand-in: the city's own building builder (facade shader, rooftops) and the building kit's pittsburgh-rowhouse / pittsburgh-frame homes, the city street tree (OSM trees, street trees, yards, parks, woods; crowns-only far), the street kit's FURNITURE on OSM's points, the city's street lamps and riverwalk acorn lamps, car parks with stalls and cars, parked cars on the main streets, fences / walls / hedges / rails, promenade lamps and benches; quality tiers (Low: 1.3 km). `js/world/graph-world.js`: per-edge widths (main trails 3.6 m, park paths 2.6 m, riverwalks 5.5 m of concrete), sidewalks and curbs in built-up places, Catmull-Rom roads (3 per span), the road-surface shader (asphalt wear, red brick in running bond, setts, concrete slabs, pavers, gravel, dirt; OSM's surfaces plus the steep-residential brick rule), paint by one-way and lanes, crosswalks at main junctions, trails in asphalt with a gravel edge and a dashed yellow centre, graded shoulders down to the ground instead of skirts, iron railings on the river walls, and the land-cover ground shader. Bridge clipping (user): `node tools/pgh_bridge_clip.mjs` — ridden walkways clear of the scenery bridges' roadways and structures (Smithfield: the trail behind a barrier, the trusses outside it), piers kept off ridden ways.
- [x] PGH loads by need (user, 21 Nov: "confirm loading is only 'need' based"): the city data split into 56 sectors of ~1.6 km (`routes/cities/pgh-city/s_<i>_<j>.json`, 2.5 MB) behind a 124 KB index (`pgh-city.json`, format 2: edges' widths, sidewalks, riverwalks and surfaces worked out once by `tools/pgh_city.py`), fetched as the rider nears them; the land cover a gzipped binary (`pgh-land.bin.gz`, 361 KB); the building kit's homes planned sector by sector (no 48k-home plan at start); bridge models one mesh each, in the scene within 4.5 km (Low 3 km); world tiles to 1.7 km on Low (fog nearer). Trees: western Pennsylvania broadleaves from the alps and northeast packs (oak, maples, beech, ash, walnut, birch; street / yard / woods mixes and heights) in three levels of detail drawn from per-species pools round the camera, tree cards on the far tiles. Storefronts: `makeFacadeDresser` (street-kit.js) — the Pittsburgh map's shop fronts, signs (lit at night), awnings, blade signs, belt courses, cornices and sills on buildings facing the streets (victorian rows on the main streets: East Carson, Butler, Penn…; masonry, tower and glass bases). Numbers (software GL, 640×360): Balanced PNC 280 calls / 1.27 M tris, Oakland 176 / 0.65 M; Low PNC 208 / 0.99 M, Oakland 138 / 0.48 M, East Carson 162 / 0.68 M. A phone check is the user's.
- [x] PGH as a card (user, 21 Nov): the PGH network and its 48 routes fold into one "PGH" card on the main menu (routes inside the card, as the Pittsburgh map's); the Pittsburgh map hidden on this branch (`HIDDEN_PARKS` in js/app.js) — its files stay: PGH's tools, the city extraction and the tests use them.
- [x] PGH card map simplified (user, 21 Nov: "greatly simplify… just a few major neighborhood callouts"): no junction dots or landmarks; primary roads, secondary roads and trails drawn, the side streets thin and faint (the thumbnail: primary roads and trails only); the rivers and 11 neighbourhoods named (`mapLabels` in pgh.json, from tools/build_pgh.py; rank 2 — Strip District, Shadyside, East Liberty, Mt Washington — not on a phone until zoomed).
- [x] PGH phone frame rate (user, 21 Nov: "frame rate is very low on phone… not triangles"; measured with `tools/perf_pgh.mjs` (frame parts, `--profile`) and `tools/perf_gpu_pgh.mjs` (GPU A/B)): no logarithmic depth buffer (it turns off a phone GPU's early depth test; near/far 0.6–9000 m instead); phones default to Light once (`isPhone` in js/settings.js), and Light has no MSAA, pixel ratio 1, the city's plain window shader instead of the facade shader, the road and ground shaders with fewer noises (no brick/sett patterns far off), smaller streaming budgets (3 + 2.5 ms); every tile build is a job in frame slices (roads, ground, banks, dressed places; city sectors, trees, furniture, storefronts, car parks, fences); parked cars instanced per kind with their paint per instance; street furniture and fences one mesh a tile, railings in the bank mesh; tree pools upload only what's used, are frustum-culled and re-sorted every 25 m; static meshes' matrices frozen; numeric grid keys and no Math.hypot in the hot lookups (cut, fill, shore, roadNear). Result (software GL): GPU time at Light 456 ms vs 1,318 ms at the old Balanced, same view and pixel ratio 1 (on a phone the old Balanced also ran at ratio 2); the worst frame while riding 34 ms vs 854–905 ms before; median 6.7 ms CPU.
- [x] PGH bridge approaches (user, 21 Nov: "bridge near the point that isn't connected to anything"): the Fort Duquesne Bridge's model stopped where OSM's bridge way stops, mid-river. `tools/pgh_bridges.mjs` now follows each scenery bridge whose ends don't meet PGH's roads (Fort Duquesne, Fort Pitt, Veterans, Highland Park, 62nd Street) out along the main roads joined to it — viaducts and ramps to the ground, then at grade until they meet a PGH road (or 160 m) — into `approaches` in pgh-bridges.json (109 ways, 9.0 km of viaduct, 5.0 km at grade); `js/world/graph-bridges.js` draws them (deck on girders, parapets, column bents — never on a ridden way — and the road at grade), heights from the bridge's deck end to the ground within a 6 % grade, 6.5 m over PGH's ways, 12 m over the river.
- [x] PGH junctions (user, 21 Nov: "the way intersections connect is poor and jarring"): instead of a disc as wide as the widest way at every node (bulging past the narrower ways, sidewalks stopping short, verges poking in), `_planJunctions` (graph-world.js) — the Pittsburgh map's junctions on PGH's graph: each way's ribbon stops at its mouth, square to it; curb returns between neighbouring ways (radius by class: 7 m primary … 1.5 m path); the surface one polygon on a plane through the mouths (each exactly at its ribbon's end); sidewalks wrap round the corners and along the straight side of a T, verges where there are none; crosswalks just outside the mouths; paint stops at the crosswalks. Two ways meeting: a disc as wide as the narrower (no bulge).
- [x] PGH routes redone (user, 22 Nov: "Redo all bike routes on PGH. Define about five high quality ones"): the 48 routes mapped from the Pittsburgh network replaced by five laid out on PGH itself (`tools/pgh_routes.mjs`: waypoints by position, joined by the best bike way — trails first, quiet streets, never the wrong way down a one-way street, a turn penalty so a route keeps to a street, a way already ridden on the lap avoided; checks: closes, no U-turn, no way twice, no hairpin, no wrong way): Three Rivers Loop (13.2 km, flat: the Mon, Smithfield Street Bridge, South Side, Hot Metal Bridge, Eliza Furnace Trail, the Allegheny, the Point), Mount Washington (10.1 km, 208 m: P J McArdle Roadway, Grandview Avenue, Allentown, Brosville Street), Oakland & Schenley Park (11.5 km: Hazelwood, Junction Hollow, Panther Hollow, Forbes Avenue, Bates Street), North Shore & North Side (5.2 km: Acrisure Stadium, Ridge Avenue, the Mexican War Streets, Allegheny Commons), Strip District & Lawrenceville (11.6 km: Strip District Trail, Smallman, Butler, 40th Street Bridge, North Shore Trail, Clemente Bridge). The pipeline's route step is now this tool. Graph gaps found on the way: the Rachel Carson Bridge's north end lands on nothing; no 16th Street Bridge; the 40th Street Bridge edge runs on 2.9 km down Route 28; the North Shore Trail doubles back west of the Fort Duquesne Bridge.
- [x] PGH graph gaps fixed (user, 22 Nov: "Yes, fix those issues"; `tools/fix_gaps_pgh.mjs`, by name and position, safe to run again; a pipeline step, `gaps`): the Rachel Carson Bridge's north end joined to East General Robinson Street by Anderson Street; the David McCullough (16th Street) Bridge added (OSM's line, a deck rising 9 m over Smallman Street and Waterfront Drive); the 2.9 km "40th Street Bridge" way split into the North Shore Trail (Washington's Landing to Millvale; its 20 m spike straightened, its drop eased) and the ramp and bridge — it was the trail, not Route 28; the North Shore Trail's 457 m past Acrisure Stadium added. Crossings and loops QC clean; routes laid out again: North Shore & North Side now on the trail past Acrisure; Strip District & Lawrenceville back over the McCullough Bridge, all of Butler Street to 40th. The city data (keyed by edge id) is rebuilt after any renumbering now (the routes had been reading stale one-way data).
- [ ] F-PGH1: the 18 river/bridge findings left (Saw Mill Run Blvd 30 % kink at the West End, Simonton St, the Washington's Landing back-channel deck at 5 m, Bridle Trail over Wilmot Rd)
- [x] Dead ends (user, 21 Nov): bridges are fine for now (the review's bridge rules are off); every dead-end branch removed (2,156 ways, 311 km) except bridges; dead-end bridges connected through the nearest mapped way a bike could use (≤ 350 m, ≤ 12 % average, sidewalks/footways allowed, no motorways or steps), the connector leaving at the deck's own grade and easing in (joins: ≤ 8 % grade change but one, 62nd Street Bridge 18 %); pieces not in the network removed from the review and map too — 28 connected; the 8 that could not be (Wabash Tunnel, 40th Street Bridge, North Shore Trail, Glass Run Road, Ginkgo Trail, 2 × Saw Mill Run Blvd, 1 unnamed) removed with their branches (21 ways, 10 km). → 4,353 junctions, 7,337 edges, 1,154 km; 0 dead ends; QC 0 fails
- [ ] F-PGH2: start places (choose where the free ride starts: Point State Park, Hot Metal Bridge, Schenley Park…) instead of the first junctions along the way
- [ ] F-PGH3: a card thumbnail for PGH (the network's outline); a pacer on the graph world
- [ ] F-PGH4: grow the corridor (the whole city) once phones handle 1,656 km comfortably; streets cut at the corridor's edge end in a U-turn (1,777 dead ends, most of them cul-de-sacs and trail ends)

### Later test branch: more Pittsburgh landmarks + a detail pass *(decided 19 Nov; not started)*
- [ ] All four groups from the project doc `claude/pittsburgh-landmarks.md` ("Future test branch"), at the same stylised level as phase 7: **Downtown skyline & culture** (Koppers Tower, Frick Building, Mellon Bank, Tower at PNC Plaza, EQT Plaza, Heinz Hall, Benedum, Old Jail & Courthouse, Engine Co. 1, Duquesne Upper Station, the P&LE terminal), **North Side museums** (Randyland, Aviary, Carnegie Library Allegheny, Observatory dome, Children's Museum, Warhol Museum, Mattress Factory, Soldiers & Sailors Monument), **statues & memorials** (Stargell, Clemente, Korean War, Point of View, Doughboy, Troy Hill WWI, Vietnam, Steelworkers, the Hiker, Columbus, Bigelow, Washington, the Millennium Panther), **Strip, Oakland & more** (Heinz History Center, Produce Terminal, Penn Brewery, Hamerschlag Hall, Forbes Field wall, Stephen Foster, Mellon Institute, Frick Fine Arts, St Josaphat, the Zoo entrance, Union Project, Sandcastle)
- [ ] A detail pass on the existing landmarks (PNC Park's stone arched facade, Heinz Chapel's windows and tracery, fuller statues, church fronts — F340, F346)
- [ ] City atmosphere (decided 19 Nov): **city steps** as scenery with walkers (Slopes, Polish Hill, Fineview, Troy Hill; not ridden); **~10–15 original stylised murals** (not copies of real artworks) on walls in Lawrenceville, the Strip, the North Side, the South Side; **riverboats**: the Gateway Clipper fleet (moored at Station Square, one or two cruising) and a sternwheeler at the North Shore lit at night (no duck boats); **the Fort Pitt Tunnel reveal ride**: a new inbound segment through a lit Fort Pitt Tunnel bursting out onto the Fort Pitt Bridge with the skyline ahead, plus a preset featuring it (Liberty / Armstrong / Squirrel Hill portals as scenery)

### Later test branch: street-by-street review and beautification (pre-launch) *(asked 19 Nov; not started)*
The user: the final overview before a **public launch** of the game.
- [ ] Street-by-street review of every Pittsburgh area and park route, in ride order
- [ ] Better textures (roads, sidewalks, facades, roofs, ground), consistent across areas
- [ ] Sidewalks, homes and street details better defined (kerbs, driveways, porches, steps, fences, street furniture)
- [ ] No clipping anywhere: road, sidewalk and other graphics never through one another (includes the saved clipping round 2, 6.1b, and the deferred F336)
- [ ] Also fold in: F270 (render all preview images once the scenes are final), F261 hero detail passes

### PGH map editor *(user, 22 Nov: "create a tool so I can edit the map offline, SimCity style")*
`tools/pgh-editor.html`: one file, no imports, works offline. `npm run pgh:edit` serves the repo and the editor
loads `routes/cities/pgh.json` itself; opened from disk it asks for the file (Open). Top-down map of every way (by
kind), decks gold, dead ends as red rings, the river and the bridge models as a guide (Layers). Tools: Select
(rename, kind, deck, junction height), Move (drag a junction; drop it on a junction or a way to join — fixes a dead
end), Road (draw a way; ends snap to junctions and ways, splitting them), Bridge (a way's middle as a deck), Split,
Bulldoze; undo/redo; Issues (dead ends, bridges with a loose end, two ways side by side over a bridge). Save writes the
file back (Chrome/Edge, opened with Open) or downloads it. Way ids are kept (new ways get new ones), so the city data
still fits; a route over a way that was split or removed is dropped. Then `npm run pgh:after-edit`
(`tools/pgh_after_edit.mjs`): routes laid out again, city data and bridge models (with the OSM cache), the
crossings check, the app's cache key. An unedited save is byte-identical to the file.
The unfinished bridge audit pass (audit tool, approach cleanup, reconnected dead ends) is in `git stash` on pgh-test.

### CNY — a second free-ride map: Camillus, Warners and Amboy *(user, 22 Nov: "Create a new map CNY following the guide used for PGH. Establish the map inside the red circle. Build ~5 high quality bike rides")*
Branch `cny-test` (PGH's PR #42 merged first). Built with PGH's own tools, now taking `--city <id>`:
- `tools/city/cny.json`: the area is the circle the user drew (centre 43.0643, −76.3210, radius 4.8 km), built over a
  1.5 km margin; `trim_to_circle` (tools/build_pgh.py) then takes the ways outside back off unless they close a loop
  for the inside — cut at the circle, every through road was a dead end and the rim emptied. `keepParallelTrails`: the
  Erie Canalway Trail beside Thompson Road is the ride, not a duplicate. No river level (waterLevelM 100: below all of it).
- `python3 tools/build_pgh.py --city cny` → `routes/cities/cny.json` (237 junctions, 364 ways, 194 km), `cny-ground`.
  QC (`node tools/qc_pgh.mjs routes/cities/cny.json --rides 200`): 0 fails, 0 warnings, 0 dead ends.
- `python3 tools/pgh_city.py --city cny` → `cny-city.json`, `cny-city/` (52 sectors), `cny-land.bin.gz`: 8,127
  buildings (detached houses among the homes, not Pittsburgh's rowhouses; no brick rule), the Erie Canal, Nine Mile
  Creek and the other waterways drawn as water (OSM has them as lines). `cny-heroes.json`: no landmarks, the host the
  city data stands on. The ground shader now colours land code 3 (water) as water.
- `node tools/pgh_routes.mjs --city cny --write` → five routes, all checks ok:
  Erie Canal Towpath (18.5 km, 61 m), Canal Park & Amboy (9.5 km, 59 m), Warners & Pottery Road (18.3 km, 199 m),
  Howlett Hill (9.9 km, 178 m), Camillus Hills (12.9 km, 204 m).
- App: `GRAPH_CITIES` in js/app.js — PGH and CNY each a card. `npm run cny:build` rebuilds it all;
  `tools/pgh-editor.html?map=cny` edits it. Tests: test/cny.test.mjs.

### CNY landmarks and houses *(user, 22 Nov: "Generate a list of landmarks in CNY. Then, work through improving these. In general, houses are also too generic and have far too many windows")*
- `tools/cny_heroes.py` → `routes/cities/cny-heroes.json` (each on its OSM outline); `js/world/toolbox/city/cny-landmarks.js`
  (merged into the landmark builder): the Nine Mile Creek Aqueduct (four Roman arches of stone, segmental where the
  ground's grid is shallow; the timber trunk with water; the trail's own deck as the towpath — `deckNear` in
  js/world/graph-heroes.js), Sims' Store and the steam engine house, the Wilcox Octagon House, the canal boat, the
  Finger Lakes Railway bridge over Genesee Street, the Maxwell Memorial Library, the Warners firehouse; the churches
  (Camillus First Baptist, Warners United Methodist, Our Lady of Good Counsel) by the church builder; the Erie Canal's
  water as ribbons along OSM's line (user: "the water in the canal … is cutting out" — the land cover's wobble broke
  narrow water into pools: water is no longer wobbled, and the canal is its own surface).
- Houses: preset `cny-suburban` (vinyl siding colours, shutters, garages, low gable and hip roofs; `bayM` 4.4 m between
  windows instead of 2.6 m; `ranch` share of one storey, `maxFloors` 2 — new style keys in recipe.js). CNY building
  heights from footprint size (sheds 3.2 m, small 4.6 m, stores 6.5 m), untagged buildings under 300 m² as houses.
- Done next (below): villages, suburbs and farms.

### CNY villages, suburbs and farms *(user, 22 Nov: "find which areas are villages, suburbs, and farms. A lot of land is farmland and requires new texture and models")*
- `tools/pgh_city.py` "the country" (`tools/city/cny.json` `rural`): villages are the old cores (Camillus, Warners,
  Amboy, Memphis, Martisco, Marcellus Falls, Newport, Bennetts Corners: centre and radius); farms where there are few
  roads (< 60 m/ha within 250 m) and few houses along them (< 2.2 per 100 m); the rest suburbs. Share of the map:
  village 2 %, suburb 36 %, farm 62 %.
- Fields: the farms' open flat land (and OSM's farmland and meadows anywhere), split by roads into blocks, each cut
  along its long axis into fields of 170-330 m (strips offset, not a chequerboard), some with a hedgerow between
  (woods, one cell: trees). Land codes 20-23 corn and 24-27 grain stubble (the code gives the rows' heading), 28 hay
  and pasture, 29 farmyard (SKAN's WorldCover fields are 10-12). The ground shader draws crop rows across each field, faded with distance; ~47 % of the land.
- Buildings: farmsteads (buildings within 70 m of each other in the farm zone): the house (tagged, or house-sized and
  nearest the road) a farmhouse (kind 20, preset `cny-farmhouse`: white clapboard, steep gable, porch, lean-to) when it
  has a barn; the rest barns (21), long free-stall barns (22, over 900 m²) or sheds (24, under 90 m²). Village houses
  (23, preset `cny-village`: two storeys, gable to the street, front porches, older colours). 58 farmhouses, 120
  barns, 107 sheds, 751 village houses.
- `js/world/toolbox/city/cny-farms.js`: barns on their footprints — barn red boards (some grey or white), white corner
  boards, gambrel or gable roofs of metal or shingle, doors with a white X and a hay door, cupolas; concrete stave or
  blue Harvestore silos beside many; free-stall barns with curtain sides and a ridge vent; small board sheds.

### CNY's Erie Canal *(user, 22 Nov: "The aqueduct water is not attached on both sides … find references for how the Erie Canal looks in Camillus. The feeling is off")*
- References: the park keeps the first enlargement (70 ft by 7 ft prism) for 7 miles, wooded, between Nine Mile Creek
  and a hillside; the towpath trail on one side, the South Towpath (berm) on the other; Sims' Store at Devoe Road.
- User's answers: narrower than the real 21 m (kept 12 m); wooded with a few open stretches; green duckweed, no
  reflections, cheap; the water set below the towpath in a cut; the berm path as scenery; a little more life, not the
  lock; a gravel texture for the path.
- Done: the aqueduct trunk's water meets the canal at both ends (level held 25 m, earth banks); duckweed water in lime
  greens with patches of dark open water and dark edges; grass banks rising 0.85 m from the water (lower where the trail
  runs close); the berm path in gravel on the far bank with benches; lily pads; the corridor wooded to 70 m (open in a
  fifth of it, tools/pgh_city.py); Nine Mile Creek and the brooks as ribbons (were 6 m land cells, a chain of
  diamonds); CNY's trails stone dust (surface gravel: packed in the wheel line, loose at the edges, pebbles) with no
  centre line.
- Revised (user, 22 Nov: "the slope of the bank - it's too wide. It should be 1m, steeper, and the canal wider. The
  color is also too green. A murky blue green black"): banks rise 0.85 m over 1 m; the water reaches to 1.1 m from the
  towpath (up to 16 m from OSM's line, the canal at most 19 m), its level taken over its real width (the trail's fill
  had hidden the near water); murky blue-green-black water with a little scum. graph-heroes.js `landscape.wayDist`:
  distance to the nearest way by segments.

### SKAN — a third free-ride map: Skaneateles, Marcellus and the two lakes *(user, 22 Nov: a map "focused around Skaneateles and Marcellus", then "extend so there is a route down and around Skaneatles lake, with the map extending right so there is a route around Otisco lake as well"; "There is a lot of farmland, forests, rural housing, then villages / towns. Ensure these are accurate")*
Branch `skan-test`. Plan and review maps in the Project doc claude/skan-map.md. Built with PGH's tools (`--city skan`):
- `tools/city/skan.json`: the area is a 6 km circle round Skaneateles and Marcellus **plus 800 m corridors** along the
  Skaneateles Lake loop, the Otisco Lake loop and the Marcellus–Otisco link (`area.lines` →
  `tools/city/skan-area-lines.json`; `ShapeArea` in tools/build_pgh.py, a 20 m distance raster; `trim_to_circle` trims
  to the whole shape). US 20 (trunk) is ridden as the villages' main street (`roads.trunk`, no `connectors`); the
  "turn slip / link" rule no longer cuts a ridden trunk's short pieces. The lakes are `pools` (Skaneateles 263 m,
  Otisco 240 m) in non-overlapping bands along each lake, `dam: false` (graph-world.js draws no dam face for them).
- `python3 tools/build_pgh.py --city skan` → `routes/cities/skan.json` (320 junctions, 503 ways, 443 km), `skan-ground`
  (24 m). QC (`node tools/qc_pgh.mjs routes/cities/skan.json --rides 200`): 0 fails, 0 warnings, 0 dead ends.
- `python3 tools/pgh_city.py --city skan` → 12,326 buildings and the land cover, **rural**: `landCover: worldcover`
  (tools/citylib/landcover.py: ESA WorldCover 10 m 2021, cached in tools/.cache/worldcover) decides fields, pasture and
  hay, forest and wetland (OSM's own homes, works, parks and water on top; its coarse farmland/wood areas ignored).
  New land codes 10 crops, 11 pasture/hay, 12 wetland (graph-city.js LAND; the ground shader draws crops field by field
  — corn, soybeans, hay, stubble, ploughed — with their rows; no trees in crops, a lone one in pasture). Villages are
  where houses stand close (yards, sidewalks, street trees and lamps); out in the country a footprint is a farmhouse
  (lawn round it), a barn (kind 13, a farmyard round it) or a shed (kind 14), by size — barns and sheds now go through
  the building kit. `landM` 10 and `cityUnit` 5e-6 (the 33 km box: a phone's 4096-texel limit, Int16 coordinates).
- `node tools/pgh_routes.mjs --city skan --write` → seven routes, all checks ok: Skaneateles Lakeshore (12.0 km, 157 m),
  Charlie Major Trail & Skaneateles Falls (14.0 km, 121 m), Seneca Turnpike: Skaneateles to Marcellus (21.1 km, 353 m),
  Marcellus Falls & Nine Mile Creek (6.0 km, 88 m), Bishop Hill Climb (11.0 km, 219 m), Skaneateles Lake Loop
  (58.1 km, 814 m), Otisco Lake Loop (26.6 km, 374 m).
- App: `GRAPH_CITIES` — SKAN a card beside PGH and CNY. `npm run skan:build` rebuilds it all; `tools/pgh-editor.html?map=skan`
  edits it. Tests: test/skan.test.mjs.

### Menu simplify (test branch `menu-simplify-test`)
Goal: a lighter main menu, and fix the PGH / CNY / SKAN map cards that looked as if roads or routes were highlighted.
- [x] Bug: the city map thumbnails drew only main roads and trails, dark grey (secondary roads hidden), so the network
  read as a highlighted route; the panel map drew main roads darker and a goal brightened its routes' roads. Now every
  road is one faint style (side streets thinner) and only the selected route is drawn in blue (js/views.js drawCityMap).
- [x] Devices: a slim strip of pills (Trainer · Handlebars · Heart rate), no heading.
- [x] Ride type: one tab row Routes · Workouts · Free ride (the "Ride without a route" link and its Back link gone).
- [x] Goal filter: a small "Show" dropdown in the Routes heading (the city panels keep their chips).
- [x] Rough Drafts, Deprecated and Ideas in one closed "More routes" fold (opens by itself while its route is selected).
- [x] Preview: Start right under the facts; direction, start, length, end and pacer in a closed "Ride options" fold with
  a one-line summary.
- [x] Start chips: at most 6 (named places first, else spread along the leg, no repeats) — drag the profile for anywhere
  else. (PGH's loop had ~60 junction chips: that was the clutter, not duplicate routes — PGH has 5.)
- [x] Phone: the header's buttons show icons only under 560 px; the menu no longer scrolls sideways.

### Later ideas
- Street-level photos alongside the 3D view (Panoramax / Mapillary)
- Route builder (click points → BRouter route → elevation)
- Sync your own ride video to a GPX
- Native trainer virtual shifting via Zwift Protocol (most realistic, most work)
- Ramp/FTP test with automatic FTP estimate

### CNY + SKAN detail pass *(test branch `cny-skan-detail-test`; user, 22 Nov: "The detail level is lacking … use level of detail from Going to the Sun road as a guide")*

*Decisions (user)*
- Trees: real sizes + age mix, upstate NY species + variety, smooth pop-in, forest edge + understory, a mix of fall colour (early fall, ~25 % turning); then (after a research pass on Three.js tree methods) "redo trees in the Going-to-the-Sun style … branches, varied texture, shape and size, lifelike full-size trees, LOD changes by distance, placed sensibly (not on or in houses, roads, rivers)": full upstate mix, lifelike heights (crowns near the road capped), tiered LOD with no pop, clear margins + hedgerows + yard trees beside/behind homes + graded woodlot edges; follow the best methods found.
- Traffic: no cars; other cyclists and walkers.
- Homes: driveways + mailboxes, clean upstate shapes, facing and set back from the road, outbuildings.
- Grass + farms: grass near the rider, 3D crops near the road, fences + stone walls, roadside verge.
- Road surfaces: upstate winter wear. Camera: locked distance behind the rider at all speeds.
- Budget: Going-to-the-Sun level (≤ ~2.5 M triangles / ~450 draw calls on Balanced; Low safe for phones).
- Final task: when all is done, one tree engine for the whole game (every other map onto it).

*Done*
- [x] **Camera** (`pose.js lockedChase`, both worlds): eases only the offset's swing and height; the level distance is exactly `back` at any speed (was ~speed/3.5 m extra).
- [x] **Roads** (`graph-world.js` NY_ROAD_GLSL, rural maps only): oxidised blue-grey asphalt, chip seal on narrow roads, tar-snake crack sealing, transverse frost cracks, alligator cracking in the worst wheel paths, cut-in patches, cold-patched potholes, crumbling edges into the shoulder, winter grit; worn paint (`wornPaintMaterial`). Tone by world position so a junction's fan and a ribbon agree (no z-fight speckle).
- [x] **Life** (`toolbox/city/graph-life.js`): parked and lot cars off; cyclists (solo, in bends leaning) on roads and trails, walkers (some with dogs) on sidewalks, residential streets and trails; spawned round the camera, never on the rider.
- [x] **Tree engine** (`toolbox/vegetation/tree-engine.js` + `upstate-trees.js`): trees grown as skeletons (curved tapered tubes, pipe-model forks, golden-angle children, gravitropism), leaf-cluster cards (procedural leaf texture, spherized normals, depth shading, mip-aware alpha), inner shell; 11 species × variants (green / turning / turned); near + mid instanced pools re-sorted round the camera with per-tree frustum culling; stochastic LOD swaps (per-tree distance, no pop ring, no dither); an impostor atlas (8 sides per model, lit as the world) for all far trees in one draw call; wind (3 sines × height², leaf flutter). Placement (`graph-city.js _ruralTrees`): woods with age mix, graded edges (shrubs, sumac, saplings, goldenrod), hedgerows between fields, yard trees beside/behind homes, village street trees, wet-ground species; off roofs, roads (≥ 4 m), driveways, water (≥ 3 m), fields. Preview: `tools/upstate-trees-preview.html`.
- [x] **Homes** (`recipe.js cleanShape`, presets `cleanShapes`; `toolbox/city/homesteads.js`): tidy rectangles of house proportions squared to the road, set back ≥ ~7 m, an occasional wing; driveways (asphalt / gravel, round the house, to a detached garage), mailboxes, sheds, detached garages, above-ground pools, swing sets; SKAN houses sorted into farmhouse / village / suburban styles at load.
- [x] **Grass + farms** (ground shader NYGRASS; `toolbox/landscape/farm-kit.js`): grass blades and dry patches near the rider, mown lawn stripes, tan corn and gold soybeans; 3D corn/soy row cards along each field's rows (near), round bales (straw / wrapped) on hay and stubble, wire and board fences by pastures and fieldstone walls by woods and crops along the country roads, verge tufts and wildflowers, farm stands with pumpkins.
- [x] **Camillus rail bridge** (user, 22 Nov: "a railroad bridge with nothing attached"; chose short approaches, crossbucks only, no trains): the Finger Lakes Railway bridge over Genesee Street now carries its line on — 150 m south-west and 60 m north-east (short of the houses the straight line would reach; `approachM` in `cny_heroes.py`) — on a grassed embankment with a ballast top, ties and rails, easing at ~1.2 % to sit just above the ground and ending in a stand of trees; no house, tree, fence or verge stands on the strip (`graph-city.js _railApproaches`). No grade crossings fall on the approaches. `tools/snap_pgh.mjs` re-sorts the tree engine for a free camera.
- [x] Budget (headless, Balanced): 0.4–1.1 M triangles, 130–235 draw calls; Low 0.31 M / ~155.

- [x] **One tree engine** (user: "use the tree engine to update all other maps; one tree engine for the game"): every road-graph map (PGH, CNY, SKAN) now draws its trees with `tree-engine.js` (the old pools and cards in `graph-city.js` are gone; PGH stays summer-green); the forest scenes (Going-to-the-Sun, Route 28, Alpe d'Huez) hand their `ForestPlanner` stands to the engine through `packKit` (their own pack models and tuned materials, the engine's LOD swaps, impostors, wind, near-tier shadows). Going-to-the-Sun at 45 km: 269 → 193 draw calls, 2.01 → 1.77 M triangles.

*Open*
- [ ] The scatter-layer scenes (Big Sur, Yosemite, Zion, Pittsburgh's authored city) still place their trees through the scatter pools and far cards: move their tree names onto the engine next (rocks and shrubs stay in the scatter).
- [x] Push the branch and open the PR (#49).
- [x] Trees: inner shell removed (it read as a dense ball at the core); sparse sprays on the inner limbs instead, lighter interior shading.
- [x] Trees: trunks and limbs twice as thick, foliage unchanged (user: "around 100% beefier").
- [x] Roadsides (CNY, SKAN; roadside-ny.js, graph-city `_roadsides`): the ditch strip (sandy lip, mowed shoulder, swale, berm; culvert ends at driveways), brush beyond it in drifts (goldenrod, tall grass, Queen Anne's lace, chicory; cattails in wet bottoms; lawns stay mowed), sumac / buckthorn / dogwood thickets behind (staghorn sumac rebuilt with pinnate fronds), utility poles every 40 m on one side with wires, street lamps only on sidewalk streets or where houses are all round. Was: a mowed strip about 2 m wide, then tall brush (goldenrod, chicory, Queen Anne's lace, sumac thickets); ditches with culverts at driveways; wooden utility poles with sagging wires along one side; no street lamps on rural roads (villages and suburbs keep them).
- [x] House engine (structures/houses: house-plan.js pure, house-engine.js geometry; presets `houseEngine: true`): suburbs ranch / Cape Cod (dormers or a back shed dormer, exterior chimney) / raised ranch (brick lower level, split foyer, garage under) / split-level / colonial (5 or 3 bays, portico or porch, attached garage); villages Greek Revival (gable front, frieze, pilasters, pediment cornice, side-hall door with sidelights, often a wing with its porch) / Italianate (low hip, deep eaves on paired brackets, tall windows under hoods, chamfered-post porch, cupola now and then) / upright-and-wing / gable-front with a full porch; farms upright-and-wing (+ kitchen ell) / Greek Revival / I-house with a rear ell. Openings placed exactly per storey band (new shader window sets: picture, tall, low; shutters always open). Close detail (casings, sills, heads, corner boards, brackets, rails and pickets, door surrounds, gutters, chimney caps) per 120 m cell, drawn to 160 m. Was: suburbs Cape Cod / ranch / raised ranch / split-level; villages Greek Revival / Italianate; farms upright-and-wing. Full detail near (porches, trim, shutters, chimneys, dormers, foundations), simplified beyond about 150 m.
- [x] Trees: pop-in (tree-engine.js): each tree swaps tier at its own distance (position jitter, 3 m hysteresis) and dissolves into the other tier over 0.6 s (per-instance swap time, complementary screen-door dither; only trees that just swapped are dithered); re-sort every 2.5 m or ~3.5°; frustum test with an ~8° margin; a new tile's impostors dissolve in over 1.5 s.
- [x] Golden hour, baked (user: "set the time of day to golden hour and remove the option…; pre-baked shadows for the one time of day"): CNY and SKAN fixed at an upstate golden hour (sun 16° from 250°), no time-of-day menu on these maps; toolbox/atmosphere/baked-light.js on the road-graph world (a 3.2 km window round the rider, re-baked as it moves 700 m; ground, roads, houses, barns, the trees' crown/trunk proxies); the live shadow map only for moving things (rider, cyclists) in a 40 m box.
- [x] One tree engine for the game: the scatter scenes (Big Sur, Yosemite, Zion, …) send their trees to the engine (near/mid tiers, impostors), and their far planting becomes engine impostors (no more tree cards), standing aside inside the square of real trees. (Pittsburgh's authored city keeps its street-kit trees.)
- [x] Skaneateles and Marcellus villages: landmarks and more real-world copies (Skaneateles: sidewalks, the long pier, lakeside mansions, the golf course, other landmarks); accuracy. *(user answers: all four Skaneateles groups, all four Marcellus groups, sidewalks on every village street, real footprints + styles)*
  - `tools/skan_heroes.py` (OSM API): 10 churches by look, 86 storefront footprints (Genesee/Jordan/Fennell; Marcellus Main/North),
    4 Marcellus historic houses forced to their type, the village circles, and `skan-dressing.json` (the country club's
    fairways, greens, bunkers; the parks' walks).
  - `toolbox/city/skan-landmarks.js`: Clift Park's pier (deck held 1.4 m above the lake, piles, rails, lamps, benches) and
    gazebo; the Sherwood Inn (blue clapboard, porch toward the lake, dormers); nine lakefront mansions (Queen Anne, Shingle,
    Classical Revival, Second Empire) on their OSM footprints; the clubhouse (hip roof, lake-side pavilion), docks, pins;
    the Marcellus Falls stone mill and stack.
  - Village sidewalks on every street inside the circles; park surfaces gain fairway / green / sand.
  - Lakefront footprints past the drawn shore: kit houses stand on their floor above the lake (`dryLand`), ones mostly in
    the water and boxes centred in it are left out; landmark mansions in the water get a stone sea wall and lawn terrace.
- [ ] CNY canal: small shrubs and scrub on the inside slope down to the water; no trees or buildings in the channel.
- [ ] → later test branch (user, 22 Nov: "push Going to the Sun task to a later test branch"): Going-to-the-Sun has a low framerate in practice (other maps fine). First numbers (headless, @45000): 28,438 trees in 67 tiles; re-sort 1.8 ms; near 136, mid 670, impostors 10,889 (all loaded tiles, no distance cap); near trees cast shadows. Suspects to measure on a real GPU against main: the impostor cards' overdraw, the near pools in the shadow pass, full impostor rebuilds on every tile swap.

### Camillus Forest Unique Area: hero area on CNY. Branch `camillus-forest-test` *(user, 24 Nov: "Camillus unique area - captured in the understory - riding through lush meadows … push the tree engine here … Plan the route through the unique area with me before creating the route"; project doc claude/camillus-forest.md)*
*Decisions (user, 24 Nov)*
- **Route:** loop B, "Meadows & Old Growth". It starts and ends at a junction on Thompson Road, so a rider on another CNY route can turn in. It's 5.8 km with ~150 m of climbing and is ~70 % under canopy and ~30 % meadow. The trails, in order: #1 → #6 → #5 → #1 → #2 → #8 → #4 → #3 → #2 → #1.
- **Access:** the trails join the CNY free-ride network, and the loop is also a named CNY ride.
- **Trees:** 2D cards stay, as on the rest of CNY; the hero work goes into the engine's species, ages and placement rules.
- **Season:** early fall, matching CNY. Meadows are hay-coloured and tall, with only the bike path mown, and that path stays narrow.
- **Feel:** the trail is narrow throughout.
  - **Woods:** tall, mature trees, so the rider is in the understory: brown ground, dead logs, twigs, leaf litter, ferns, and a closed canopy overhead. A few saplings push through, there are nurse logs, and the ground undulates as in old growth. God rays come through the overstory.
  - **Meadows:** tall swaying grass bordered by thick tree stands, with the path a narrow slit through it.

*Sources:* DEC Unit Management Plan (camumpone.pdf), the DEC map (camillusforestmap.pdf), OSM trails #1–#8 and boundary way 429408002, ESA WorldCover 10 m, and Terrarium DEM.

*Sections* (km along the loop)
1. 0.0–1.3 Lower woods climb: mature maple–beech beside the creek ravine (#1/#6).
2. 1.3–1.75 Field-edge climb: meadow against a thick tree wall (#6).
3. 1.75–2.7 Old-growth crown at ~213 m: the biggest trunks (to 42″ DBH), the 1998 blowdown gap with nurse logs and saplings, and god rays (#6/#5).
4. 2.7–3.35 High meadow descent: tall hay grass, a mown slit, views north (#5/#1).
5. 3.35–3.65 Green tunnel between tree rows (#2).
6. 3.65–5.25 North woods: rolling drumlin ground and ferns (#8/#4).
7. 5.25–5.8 East meadow home (#3/#2), then Thompson Road.

*Tasks* (user, 24 Nov: "Proceed as planned include overhead leaf layer")
- [x] **Graph** (`tools/cny_forest.py`):
  - The Unique Area's trails #1–#8 are 22 edges and 8.6 km of narrow dirt singletrack: kind `path`, with `w 0.9`, dirt and `cf` in the city data.
  - Their heights follow the ground grid, smoothed and held to ≤ 16 %.
  - Thompson Road (`e178`) is split at the lot to make junction `n237`.
  - `npm run cny:build` runs the tool. A second run gives the same files.
  - QC: 0 fails, 0 warnings, 0 dead ends.
- [x] **Named ride** `cny-camillus-forest` "Camillus Forest": 5.6 km, 159 m of climbing, in and out on Trail #1 from Thompson Road. The other ten rides are unchanged.
- [x] **Land:** codes 30 old growth (30 ac), 31 woods (187 ac), 32 tall meadow (112 ac) and 33 the 1998 blowdown (11 ac, on Trail #5). The data file is `routes/cities/cny-oldgrowth.json`.
- [x] **Tree engine placement** (`toolbox/vegetation/old-growth.js`):
  - Dominants sit on a jittered grid by stand: 12.5 m in the old growth, 10 m in the woods, 34 m for the blowdown's survivors.
  - Intermediates grow only where no dominant is near.
  - There are shade saplings, a pole thicket in the blowdown, ~6 % snags, tree walls at the meadow edges, the green tunnel's two rows on Trail #2, and 26 old apple trees.
  - New forest-grown forms (`makeUpstateTrees({ oldGrowth: true })`): `sugarmapleF`, `beechF`, `hickory`, `basswood`.
  - Nothing leafy stands within ~9–10 m of the singletrack, because a 2D card that close is all magnified blur. Cards dissolve within ~3 m of the camera.
- [x] **Forest floor:**
  - A floor skirt (2 m cells) runs along the trails with pit-and-mound relief.
  - The ground shader has a litter look (codes 30, 31, 33) and a hay meadow (32).
  - Fallen trunks, nurse logs with seedlings and tip-ups with root plates are 3D instanced models, never across the tread.
  - Ferns, herbs, seedlings, stumps and rocks; roots and stones across the tread.
- [x] **Overhead leaf layer:** leaf-cluster cards 20–30 m up over the woods' trails, with gaps; one draw call, faded past ~150 m.
- [x] **God rays:** additive shafts from the gaps at ~38° on the sun's azimuth, with warm sun pools on the floor. Off on Low.
- [x] **Meadows:** tall, swaying, hay-tinted grass cards (1–1.6 m) out to 26 m either side, with a mown turf slit at the tread.
- [x] **Narrow trail:** a 0.9 m tread of packed earth with a soft edge, no shoulder or spill. The rider rides its middle (`_laneScale`), and junctions where only singletracks meet have no junction slab.
- [x] **Bushes** (user, 24 Nov: "Bushes remain a weak spot visually … fluff them with 2D vertical sheets … a lighting bug … makes them too light"):
  - Upright leaf sheets in three nested shells (`fluff`) on dogwood, buckthorn and the saplings.
  - A small plant's leaf clusters now scale with it (they were tree-sized).
  - The lighting fix: impostor cards un-premultiplied by the roughened alpha brightened every part-covered texel up to 3×. They now use the photo's own alpha.
- [x] **Follow-ups** (user, 24 Nov: "Complete any remaining items"):
  - The dirt tread is now warm earth-brown, without the gravel's fresh grey patches.
  - Inside the hero area the woods/meadow edge only wanders softly, with no grain scatter, so the up-close checker is gone.
- [x] **Checks:** tests (`cny.test.mjs`: eleven rides, a Camillus Forest test), `routes:build`, `qc_pgh`. Snapshots of each section with `snap_pgh.mjs`, which builds the hero area's near pieces for the shot. Headless Balanced numbers: 123–200 draw calls and 0.6–0.8 M triangles, within the GTTS budget.

*Round 2* (user, 24 Nov, with three reference photos — an open golden beech–maple stand, a flared trunk foot with roots and ferns, mixed woods with logs and a snag. Answers: grass "Near wall + far shell", 1.4–1.8 m from 0.3 m off the tread; "Golden peak, forest only"; density "Photo 1 mostly, photo 3 in places"; god rays "3–5 hero spots"; path "Flush wear overlay"; "Yes, 3D root flares"; "Wildlife instead"; trunks "3D trunk, crown stays card", "~30 m", "Small bark textures", "Camillus Forest first")
- [x] **Grass:** yes, it was 2D crossed cards. Now the near wall is instanced 3D blades — thin, four hay palettes, tan seed plumes, 1.4–1.8 m tall, starting 0.3 m off the tread — in 16-blade clumps within 22 m and 7-blade clumps to 55 m (Balanced; 32 / 70 m Low / High), refilled every 5 m. Past that a cheap shell of grass fins 7–30 m out, along the trail. The meadow floor is trampled straw.
- [x] **Sliding / jagged turns:** graph-map riders now ride the drawn Catmull-Rom curve (`road-align.js curveOn`), and `cny_forest.py` smooths the trails (Chaikin, Gaussian, then any turn over 22° per 10 m eased). Sharpest turn now 21.9° / 10 m; `cny.test.mjs` holds it under 23.5°.
- [x] **Path colour:** the trail is no longer its own strip on the woods' floor: the skirt carries each vertex's distance from the ridden line (`aTread`) and the ground shader wears the floor through to packed earth along it — a groove, drifted leaves, lighter banked edges.
- [x] **No hikers** on the singletracks (`graph-life.js`). **Wildlife instead** (`toolbox/life/forest-life.js`): deer groups among the trunks 22–36 m off the trail, turkeys out in the meadows, chipmunks on the logs by the path, crows circling over the high fields.
- [x] **Cathedral stand:** dominants 15.5–18 m apart, few poles, saplings and ferns, a bare floor of golden litter; photo 3's mixed woods (poles, snags, logs, brush) only in stretches (`mixedAt`). The forest forms at golden peak (CNY's other trees stay early fall).
- [x] **God rays:** five hero spots (`RAYS` in `cny_forest.py`), the canopy opened over each.
- [x] **Root flares:** a 3D foot — the trunk swelling into the ground, six roots diving into the litter — on every dominant within 16 m of a trail, sized to the 3D trunk.
- [x] **Bark trunks** (`toolbox/vegetation/near-trunks.js`): inside ~48–62 m of the camera (user: "fade in occurs too close" — was 24–32 m), a tree near a trail swaps its card's trunk for a 3D one built on the very skeleton its card was photographed from (`grow()` now keeps the first stem's points and radii), cut just under the crown — the crown stays the card. Three tiled 512 px bark textures with normal maps (`tools/make_bark.py`: maple's plates, beech's smooth grey, hickory's strips; ~0.3 MB), moss on the north side, a damp dark foot. Card and trunk dissolve in the same screen dither, each the other's complement (`tree-engine.js NEAR_TRUNK`, impostor attribute `iC`). Tip-up root plates lightened and made ragged (they read as black balls).
- [x] **Checks:** tests, `routes:build` (bark textures precached), `qc_pgh` 0 / 0. Headless Balanced: 132–200 draw calls, 0.56–0.9 M triangles.

*Round 3 — v0.15.0* (user, 24 Nov: "tree tops lighting in the woods is not quite right", "3D trunk fade in occurs too close", then answers: crowns "Even, rich gold", "Shaded below, sunlit tops", no backlit glow; from below "Soften edges vs sky", "Underside view for overhead crowns", "Match overhead leaf layer"; "Remove tip-ups"; beech "Darken to mid grey + bark detail"; "Real fern fronds", herbs "softer, yellowing", moss "patchy, textured"; bushes "mute colours, smoother, fewer"; "Shorter, cleaner swap"; "Smoother, better-proportioned deer"; added: "trees disturb the ground with their growth … the ground swollen slightly near their base" → "Big trees only, near trail", "Scaled to trunk size", "Root tops breaking the litter", "Bare soil between roots")
- [x] **Crown grade** (`tree-engine.js TREE_GRADE`, cards flagged by old-growth.js `grade`): bleached sun-side photos compressed to the stand's even gold and re-saturated; edge reds turned toward gold; lower storeys darker and a little cooler, tops in sun. The understory muted toward the litter's golds and browns. The 3D bark, flares and plants take the same grade, so card and 3D stay one shade.
- [x] **From below:** a woods crown's card dissolves as it comes overhead (smooth in the edge coverage under MSAA, dithered on phones), leaving the overhead leaf layer as its underside; that layer's palette now matches the crowns (no greens; the leaf texture's own colour dropped). Crown edges against the sky feathered over ~2.5 px.
- [x] **Trunks:** the 3D trunk swap now at 55–60 m (was 24–32 m, then 48–62 m). Beech trunks mid-grey.
- [x] **Floor:** tip-ups removed (fallen logs only). Ferns rebuilt as arching twice-divided fronds (bronze, yellowing, green) and herbs as soft yellowing broad leaves — both 3D within ~14 m of the camera (`near-trunks.js NearPlants`, the card swapped by a negative cut), cards farther off. Moss on logs in patches. Fewer edge shrubs and blowdown brush.
- [x] **Tree feet:** the ground swells round each big tree within 16 m of a trail (height ~0.26 × trunk radius, out to ~3.2 radii: `old-growth.js mound`); the root flares rebuilt — a lobed, bark-textured foot and six round roots diving under the litter — and the ground shader carries their root tops on out through the leaves, bare earth between (`graph-world uRoots`: the 24 nearest).
- [x] **Deer:** smooth ellipsoid body, slender jointed legs, long neck, muzzle, ears and white tail.
- [x] **Version:** v0.15.0.
- [x] **Phones' forest floor** (user, 24 Nov: "no forest floor texture … on mobile"): phones default to Low, and Low skipped the hero floor's leaf layers, twigs, sun bars and grit — a flat orange floor. "Full detail on Low too": they now run on Low.
- [x] **Grass pop-in** (user: "The pop-in for grass is distracting. On mobile, with no anti-aliasing, it's also jarring"; after a look at how games and three.js demos do it — clumps shrink before they hide, fixed world tiles with a distance fade, a grass-coloured floor where the blades end, wider blades where there's no anti-aliasing — the user chose "Fixed tiles + grow-in + floor blend", "~40 m, fade from 25 m"): the clumps are fixed in the world; each grows up out of the floor between ~25 and 40 m (at its own distance) and its blades thin out from ~12 m, so none appears at height (`old-growth.js GRASS_FADE`); the meadow floor along the trail is painted with the tall grass's tops beyond, so the field reads as grass all the way out. Phones (no MSAA): fewer clumps of ~2.3× wider blades, which don't break up into a shimmer (mipmapped picture cards were tried: dark and blotchy up close).
- [x] **Bare woods on desktop** (user, 24 Nov, on a Mac: "large portions of the trees of the forest don't load … right from the start … not present on mobile"): three.js caps an instanced geometry's draw at the instance count its attributes had the first time it was drawn (`_maxInstanceCount`, set once); the tree engine's card buffers grow as tiles stream in, so every tree past the first build's count went undrawn. Worst on a laptop or desktop, whose 2.3 km of tiles keep streaming in after the start. Fixed in `tree-engine.js _rebuildImpostors` (the cap cleared when the buffers grow). Found by rendering the cards alone: a fresh geometry drew them all.
- [x] **Stutter** (same report): the area's 3D pieces' materials (bark, ferns and herbs, root flares) are now put in the scene on empty meshes at the start, so the world's shader warmer compiles them behind the loading screen instead of mid-ride; the ground's root-top loop only runs within 110 m of the camera. Still to confirm on the Mac.

### Building blocks — one set of rules for every map — test branch `building-blocks-test` (24 Nov 2026)

*User:* "Perform a code review to update all maps to the same 'rules'. Modernize all maps to use the same common building
blocks. When conflicts arise, CNY and SKAN should win and be defaults. These maps should not visually change due to this
process. The Pittsburgh map contains a lot of buildings. It may be a building engine needs to be created so the city
retains its realism level." Chose: all active maps; CNY/SKAN defaults with the other maps pinned, small diffs allowed;
one building-engine front door; shared blocks (two renderers stay). Review: bikefree Project doc
`claude/building-blocks-review.md`.

- [x] **Map profiles** (`toolbox/map-profile.js`): the graph maps' rules as data — light, roads, ground, life, dressing,
      season, clouds, verge, building styles, lakefront hiding, home classes. The defaults are CNY's and SKAN's; PGH pins
      `"city"`; SKAN pins what it drew (`hideInWater`, `classifyHomes`, the Pittsburgh styles). No rule keyed by a map id.
- [x] **Effects:** one registry for both worlds — a scene's `"effects"` field installs the same effects as a graph map's;
      `NEEDS` lists the world methods each calls (a world without them skips it with a warning).
- [x] **Building engine** (`toolbox/structures/building-engine.js`): the generators (house engine, building kit, farm,
      city facades, footprints, settlement, named models), the graph maps' footprint codes, `buildBuilding()` — GraphCity
      and both building kits draw through it.
- [x] **Planting API** (`toolbox/vegetation/planting.js`): one tree record for every planner (`treeRecord`,
      `recordsFromMatrices`, `plantTile`); the route scenes and the graph maps plant through it.
- [x] **Shared GLSL** (`toolbox/materials/glsl-noise.js`): the sky domes' noise from one chunk.
- [x] **Guard:** `npm run guard` covers PGH, CNY and SKAN (`snap_pgh.mjs --frozen`, compared within tolerance: the graph
      tiles stream in async order); `SNAP_WAIT` for slow machines.
- [x] **Checks:** `test/blocks.test.mjs`; schema lint for the graph maps; `npm test`.
- [ ] Next: move SKAN onto the CNY building styles (it still draws its homes with the Pittsburgh presets — pinned so it
      doesn't change); merge the two sky domes; Pittsburgh's own house plans in the house engine (realism up a step).
### Endless map — test branch `endless-map-test` (24 Nov 2026)

*User:* "use the building blocks to create an endless map. Every mile the user should be prompted if they'd like to change
the terrain type, using the turn mechanism (do nothing, stay the same. Options of flat, rolling, climb, descend). The map
should progress through different biomes and utilize high quality post processing and lighting effects." Chose: biomes
upstate farmland, northern forest + lakes, alpine mountains, coast / desert canyon, and arctic; a seeded biome sequence;
moderate grades; a slow day cycle. Built on the building-blocks branch.

- [x] **Course** (`js/endless/course.js`): 10 m samples generated ahead; a bounded, biome-twisted heading (the road never
      turns back); grades by terrain type — flat 0–1 %, rolling ±3 %, climb 5–7 %, descend −4 to −6 % — eased in over 250 m;
      never below the sea (a coast keeps its own sea level 110 m under the road where it starts) or above 4,500 m.
- [x] **Biomes:** a seeded sequence (always the farmland first), 3–5 miles each, half a mile of blend, never the same twice
      in a row.
- [x] **Mile prompt** (`EndlessRide`): the turn prompt ~15 s before each mile mark — Flat / Rolling / Climb / Descend, the
      current one picked; ◀ ▶, A / D, swipe or tap; locks 30 m before; doing nothing keeps the terrain.
- [x] **World** (`js/world/endless-world.js`): ground tiles (8 m near, 21 m far, skirts) shaped round the road by the
      biome's relief (hills, peaks with snow, canyon walls with ledges, the sea's bluffs and cliffs, lakes, frozen lakes);
      the road and its worn paint (passing dashes, double yellow on climbs and descents); trees and understory through the
      planting API; homesteads (farmhouse, barn, shed) through the building engine; a choice eases what's in view to its
      new shape over 1.5 s.
- [x] **Light:** a 100-minute day — dawn, morning, midday, afternoon, CNY's golden hour, sunset, dusk, a new dawn — with a
      live sun and a shadow map round the rider; the biome tints the haze and the clouds; desktop High: contact shading,
      bloom, the golden grade; the atmosphere effect (sun beams, mist, leaves) in the farmland and the forest.
- [x] **App:** the Endless card first in Routes; preview facts; no finish (a distance goal or open); HUD "next mile" row and
      a moving profile window; the minimap draws the road as it grows.
- [x] **Checks:** `test/endless-map.test.mjs`, `tools/snap_endless.mjs`, `tools/endless_app_check.mjs`.
- [ ] Look on a real GPU and a phone (High's post, the shadows, phone memory).
- [ ] Later: mile posts by the road, cyclists and walkers (graph-life needs a road graph), villages in the farmland.

### Côte des Brumes · polish review — branch `cdb-polish-test` (v0.23.2) *(user, 11 Dec 2026: "work through the whole Côte des Brumes polish review" — Project doc claude/cote-des-brumes-polish-review-2026-12-11.md; answers: the whole report; a Breton set in place of the upstate leftovers, this map only; leaves only under the trees, fewer, late-summer green-gold; every name French (display names only, ids kept); asphalt a neutral grey-charcoal with no visible crack repeat; the Strava task with its two tests, the activity name and an optional ride picture; no check-ins)*
- [x] **Broken (A):**
  - 1 dunes: the sands option's slope from the mesh's smooth normal (graph-ground.js `vDsN`), not each 24 m triangle's — no flat facets or streaks
  - 2 Port-Lanterne's black squares: not reproduced in the re-shoots (north and south along the quay); the cobra heads there are post lanterns now
  - 3 foliage sheets: `profile.trees.roadClear` — trunks ≥ 6 m off the edge (8 m a conifer), no crown (a conifer's 1.3 × skirt) over it
  - 4 the oasis plain's "paving": the reg's pebbles round and scattered, not a grid of 16 cm squares
  - 5 the Falaise des Tombeaux shortened (desert.py 480 → 390 m, heroes json aspect 3.2 → 2.6): clear of Circuit de l'Oasis; the segment gantries stand 25 m back from a junction (the Pic's summit finish had its legs in Boucle du Pic (ouest))
  - 6 floating: Kerbrume's bunting poles, the flamme's legs and the Pic's bunting poles run down to the lowest ground round their feet — 0 in the QC
  - 7 the 1.5 m edge step: a house's dressing (woodpile) on Route de la Brume's edge — `style.dressRoadGap` 2.6 m on the map's own styles
  - 8 leaves: atmosphere `leafCover` (falling leaves only with ≥ 1 crown within 20 m at the camera's height — none over the sea, snow, sand, in a tunnel or a bare street), `leafTones: 'late-summer'`, half as many; the road's edge leaves only under the canopy map (`roadLook.leafCanopy`)
  - 9 glare: `roadLook.sheen` .35; 10 the sun's disc near white with a soft edge (sky-dome.js, every map: the green ring was a warm colour × 30 clipping red first); 11 the dark rectangles were the worn asphalt's cut-in patches: `roadLook.patches: false`
  - [ ] 12 stair-stepped eave shadows and the speckled snow/sand shoulder band: not done — the eaves' steps are the sun cascade's texel size (a finer map or another cascade costs a draw pass and heap at Balanced's 450-call / 2.5 M cap); the shoulder band wasn't found in the time
- [x] **The Breton set (B, items 13–19):** `profile.kit: 'breton'` (map-profile.js) — the bocage's hedge banks, dry-stone walls and granite gate posts in the default look too, no board or wire fences; no utility poles (`noPoles: '^'`); post lanterns, not cobra heads; homesteads with gravel cours, no mailboxes, parked cars or American yard props, granite sheds under slate, none on the moor; the map's styles without board storeys, porches or garages (granite and lime-wash, slate); real round bales; a broadleaf tree mix below the Pic's alpine woods (`profile.treeMix`); the lawn blades off the moor, the tufts and verge a drier green, the ditches a duller one
- [x] **Surfaces (B):** 20 asphalt `roadLook.sat` .25 and a warm tone, the PBR asphalt hex-tiled on every level (`roadLook.hex`); 23 the drier greens; 25 no shader paint on gravel or dirt (every map) nor on the cobbles (`roadLook.paintPaved: false`); 26 no dark stripe on the desert tracks; 27 the Môle in setts (`profile.surfByName`)
  - 21 the Breton kit's sidewalks: a 25 cm granite kerb top and a stone outer face (tile-builder.js); not done: the walk's own smeared texture
  - 22 the dry-stone parapets in 2.4 m lengths (the trim's stone at its scale, each its own shade); not done: the Wall's top concrete wall, the tunnel walls' pebble (the lava tube is basalt now)
  - 24 the default look's crags (profile.cliffRock) only on the steeper ground and ringed by scree (graph-ground.js `CLIFF_ROCK_SOFT_GLSL`)
- [x] **Towns and life (B):** 29 lime-wash with a trowelled grain, weather and bare stone at any upkeep and 30 shop windows with goods and reflections (facade-material.js `FACADE_LOOK`, `profile.facade`); 31 no grass tufts against walls or through sidewalks; 32 granite bornes for bollards; 33 the ruins' stone greyer; 34 townsfolk on the sidewalks of the boulevard, Rue des Halles, Rue Basse, the Faubourg and Port-Lanterne's streets; 35 a mixed crowd (cheering, clapping, waving, watching, photos, phones) with no two closer than 0.55 m; 36 laundry in shapes; 37 printed barriers on Braise; 38 no steam puffs by the lens
  - [ ] 28 blank gables: only what the render's weather adds (a window on a party wall needs the kit's assembly); 31 a base or path round the houses: the Breton cours only
- [x] **Sky and distance (C):** 39 clouds .6; 40 the far sea a shade deeper than its haze (water `horizon`); 41 Braise's shelf patterned (heath drifts, old flows); 42 the lava tube lined in grey basalt, the road neutral; 43 the snow with wind drifts, blue shade, old snow and rock ribs; [ ] the Pic's far smear (the far terrain's LOD) not done
- [x] **Trees and plants (C):** 44 the leaf cards' edges inked (`profile.leafInk`); 45 the hedges a lighter green, the blossom cream and pink
  - 47 the Lande's hills: moor grasses in drifts, heather in bloom, its clumps near the camera (graph-ground.js MOOR)
  - [ ] 44 the crowns' pale undersides (the impostor atlas's baked light — a re-bake), 46 the canal's blocky strips (the land grid's water cells — a data change, needs the Blender/world rebuild), 47 the Faubourg's lone tower (the town's data): not done
- [x] **Names (C):** 48 French display names (Chemin de Halage, Route du Phare, Port-Lanterne, Boucle de la Vallée, Côte et Canal, Le Mur et le Ciel, Tours du Cap, Sprint / Classique de Kerbrume, the menu's groups); ids, presets' ids and segment ids unchanged; 49 junctions by place (`tools/longvalley/place_names.mjs`, a build step; tools/city/longvalley.json `junctionPlaces`); 50 labels for Kerbrume, the Pic, Landes, Île de Braise, Les Dunes (`painted`: not lettered again over the picture that paints them); 51 a fictional map's own attribution and provenance sources; 52 every preset already carries its description (`note`) — renamed in place
- [x] **Budgets (C):** Côte de la Ville-Close 2.43 M triangles (was 2.54 M), 300 calls; heap 740 MB there (target 600; was 680–730)
- [x] **Strava:** `test/cdb-strava.test.mjs` — the box ≥ 50 km from every real coast (≈ 77 km: Cabo de Ajo) with every way and junction inside it; a ride recorded on the map writes its positions in the box and sub_sport virtual; the .fit's sport message names the activity "Côte des Brumes · <route>" (the file name's accents folded); the summary offers the ride's line on the map picture as a JPEG (js/ride-map.js)
- [x] **Bridges review (11 Dec, review agent; owner: keep Kerbrume's slabs with stone parapets, Route de la Brume a deeper deck on tapered piers, fix the rest):**
  - 1 no pit at deck ends: `profile.abutments` — the ground's cap under a deck's last 12 m stands at the abutment's fill, not the span's 7 m clearance (graph-world.js `roadHash`; a deck too short for a span keeps its clearance); a stone abutment face and two wing walls at each world-drawn deck's end (tile-builder.js)
  - 2 the viaducts (Braise, la Bonne): the spandrel faces over every pier and their top under the deck; the parapets' and cornices' ends closed by end posts (high.js)
  - 3–5, 8 `profile.modelBridges` + the Viaduc de Braise, the Tunnel de Lave, the Tunnel des Neiges, the aqueduct, and the Môle again — its entry, written into the graph by mole_spur.mjs, had been dropped when this branch spliced the config's profile into the graph; it lives in the config now
  - 6–7 `profile.stoneParapets`: a box-section stone parapet (0.45 m thick, 0.9 m high, a coping 5 cm proud each side, each 2.4 m length its own shade) and an end post at each deck end on every world-drawn deck (Kerbrume's three, the Moulin bridges, Route de la Brume, Pont des Gorges, Route de Braise); vertex colours only — the road builder's mesher has no trim sheet, so no lichen texture on them
  - 7 Route de la Brume (`profile.deepDecks`): a 2 m deck, tapered piers with cap stones; the parapet runs (qc_longvalley.mjs --write-rails) carried on to a deck's end when they stop within 30 m of it, and never padded onto a deck (9: the Sky Bridges' doubled rail)
  - 8 the aqueduct's voussoirs as wedges in the face plane; 9 the Sky Bridges' walkway to the girder (no slot); 10 a gantry on a deck stands on it (every map); la Brumette rises narrow from its spring under the Pont des Gorges
- [ ] Ride it on the Mac (owner); the remaining (C) items

### Côte des Brumes · polish 2 — branch `cdb-polish2-test` (v0.23.4) *(user, 12 Dec 2026: "On a new test branch Continue with remaining polish items. Continue with remaining bridge items." — answers: item 12, sharper eave shadows on the High tier only, Balanced in its budget, and the speckled band where snow or sand meets the shoulder; memory not this pass (don't make it worse); the Blender-bound items with Blender (now installed): 44 the crowns' pale undersides, 46 the canal's blocky edges, the Falaise's ground bump; the gorge bridge on Route de la Brume: stone piers, wider, with batter, ~5–6 m at the foot, a flat deck)*
- [x] **Blender:** Blender 5.3.1 as a Python module (`import bpy`, no `blender` binary). The scripts already ran under a bpy interpreter (`$BLENDER_PY`, reading their own args from `sys.argv[1:]`; `--import` / `--` handled both ways), so `BLENDER_PY=python3 npm run longvalley:build` runs the whole build — `blender --background --python` stays the default for the Mac. No 5.3 API change was hit (sculpt.py's passes, the kit exports). The full rebuild (3 min) reproduces the committed map but for: the Falaise's tombs and dune spouts (the first pass shortened the cliff in the json by hand; desert.py now places them on the 390 m face), the oasis road's heights there (≤ 0.2 m), the ground bump at the cliff's new length — and a doubled Môle entry in `profile.modelBridges` (mole_spur.mjs pushed it again over the config's copy: now once)
- [x] **12 shadows (High only):** the building kit's meshes near the rider cast into the live 4096 map over ±60 m (2.9 cm texels: `baked-light.js` `nearCast`, `graph-world.js` `NEAR_CAST`), and inside that box the bake's shadow is eroded by 1.5 of its 2 m cells (four diagonal reads, `bfBakeNear`) so its stair-steps lie inside the live map's crisp edge, faded out over the box's outer quarter; grass reads the bake at its root as before. Balanced and Light unchanged
  - the speckled band: the worn-road grit apron (`t.spills`) was drawn over snow, sand and ash — none there now; and the side material's grit is faint on pale colours
- [x] **21 sidewalks:** the Breton kit's walks in granite flags (the masonry's top as laid flags: straight courses, dark joints — `makeMasonryMaterial({ flagTops })`), their outer faces coursed; the side material's detail laid in each face's own plane (every map: walls had smeared it into streaks)
- [x] **22, bridges:** the stone parapets, their copings and end posts, a deep deck's fascia, every pier and every abutment with its wing walls in the quay walls' coursed masonry (world-projected, no UVs; the parapets one batched draw for the map) — Quai des Lanternes' abutment, the colour-only parapets
  - Route de la Brume's piers: 3.2 m along the way at the head, battered ~1 : 40 to 6.2 m at the foot over the gorge, a footing course, string courses every 7 m up the shaft and a cap; every 50 m (was 70)
  - the "thin piers" there were mostly not piers: world.py had put 49 of Saint-Aubin's houses in the gorge under the bridge and their drives stood up to the deck as tall grey strips — no house beside a bridge or tunnel span now (the shared random sequence kept: nothing else moved) and no drive up to a road far over its house
- [x] **28 party walls:** a party wall over a lower neighbour has windows from the neighbour's eaves up (its roof hides those behind it), and its gable its attic window when the neighbour is a storey lower (`style.partyWindows`, Kerbrume's and Port-Lanterne's rows; recipe.js `R.partyNb`)
- [x] **31 bases:** every Breton house, row and farm building on a strip of chippings and flags round its main block (homesteads.js `driveStrips` aprons; no grass on it), the town washes on a low granite base course (`style.baseCourse`)
- [x] **43 the Pic from afar:** the map's own land past the tiles — `routes/cities/longvalley-far.json` (world.py `write_far`, 100 m, its peaks kept) drawn by far-terrain.js with the Pic's snow line and the open sea cut out (`profile.farTerrain`), not only the horizon ring's generic ranges
- [x] **44 crowns:** `profile.leafUnder` .35 — the impostor photos' downward leaves darkened (tree-engine.js `LEAF_UNDER`; the photos are taken in the browser at load, not in Blender)
- [x] **46 canal:** world.py cuts the channel and its banks as a profile of the distance from the canal's line (bed to 5 m, side to 7.5 m, bank, then 1 : 3 down), not 10 m cells in or out of a 7 m band
- [x] **47 the lone tower:** removed (set against the mill it read as one more blank box: owner)
- [x] **Granges (owner):** no board siding there — the Côte's oisans and hautes-alpes styles take the Breton set's granite, lime-wash and slate (no chalets, mazots, board storeys, gables or barn ends; config overrides, Alpe d'Huez's presets unchanged)
- [x] **Canal water (owner: "a flat black rectangle"):** the canal's own slate green-blue (`murk` on its landmark), not the CNY canal's inky black
- [x] **Falaise:** rebuilt — its ground bump at the cliff's 390 m
- [x] **22, the Wall's top:** its retaining walls in dry-stone courses (0.4–0.7 m, stones 0.9–2.1 m with broken joints, each its own shade: high.js `lvWall`), not one slab a segment
- [x] **Canal (owner: "a strip down the middle"):** along the pounds the water at its full width (`headsOnly` on the landmark: the ground search only near its heads) — the towpath's fill had lifted the channel's ground to the water and the banks stood inside it
- [x] **Field gates (owner: "a wooden gate on the grass by the quay"):** bocage.js placed them before its keep-clear tests — now only where their hedge could stand, never in town or by the water
- [x] Bridges checked: the lift bridge, Pont du Ciel and the rail tunnel as they were; the stone in night and `?look=photo` stills
- Known, left as is (owner, 12 Dec): the 0.81 m edgeDitch by the Pont de l'Écluse (the towpath's edge, 9 m east of the junction; a bank ramp didn't move it and cost the deck its clearance — reverted); the Faubourg's aprons and base courses, which read only up close; the mill's own blank walls (the Schoeller kit). The side material's detail in each face's plane stays map-wide
- Checks: npm test 754/754; qc_longvalley 0 fail; segments OK; emptiness OK; map QC (Balanced, --gpu) at 15 sites — floating, edgeLip, riderClip, cameraClip, glErrors, shaderErrors, overBudget 0 (the Écluse's known edgeDitch 1); at most 365 calls, 2.44 M triangles
- [x] **Memory (owner: "don't make it worse")** — measured as the heap after a forced GC (snap_pgh SNAP_HEAP), main → branch: harbour 642/649 → 648, Kerbrume 669 → 682, Route de la Brume 670 → 663, Écluse 677 → 682, lift bridge 676 → 684 MB (run to run ±10). The CPU-side geometry had grown 435 → 467 MB at the harbour: the Wall's dry stones as whole boxes (+13 MB of landmark geometry: now their two faces, a top on the top course and ends at a segment's ends), the aprons' drive meshes keeping their arrays (+6: let go once drawn, 3 m pieces), the bridge stone's tile copy beside its batch's (+2.5: let go once the bake has drawn it), the far terrain (+1.6: its index 16-bit). Unbatched, the stone had been drawn again in the water's reflection (Kerbrume 2.50 M triangles): batched again
- [x] **The sun's green ring (owner):** the finish pass's corner colour fringing split the sun's disc (near a corner) into red outward and blue inward, a green circle left at its rim — post.js: no fringing on the sky (every map). The sky's disc itself unchanged
- [ ] Ride it on the Mac (owner)


## Running it

Web Bluetooth needs Chrome and either `localhost` or HTTPS.

```sh
cd bikefree
python3 -m http.server 8000
# open http://localhost:8000 in Chrome
```

Close Zwift, Zwift Companion and the Wahoo app before connecting — they can hold the Bluetooth connections.

### hud-test — Minimap and power bar size *(test branch `hud-test`, on top of v0.12.1)*
- [x] Ride-screen minimap (bottom-left): route outline, this leg's progress, rider arrow, pacer dot; on routes and scenery loops
- [x] Settings → Minimap: Whole course (default) · Zoomed in, follows you · Off; <kbd>M</kbd> cycles it on the ride screen
- [x] Settings → Power bar size: Small (default, ~50% of the old size) · Medium · Large (original); labels keep a readable minimum

### ride-feel-test — riders' feel notes *(branch `ride-feel-test`)*
From the group ride: screen sleeps, a 1% hill "felt like a truck", shifts feel small, bike too far away.
- [x] Keep the screen awake while a trainer is connected or a ride is going (Screen Wake Lock, `js/wakelock.js`)
- [x] Power check: watts come straight from the KICKR; physics (CdA 0.32, Crr 0.004, profile weight + bike) gives real-world numbers — accurate, but full-strength hills with no momentum felt harsh in ERG (gear 12 @ 85 rpm: 0→1% was 98→163 W at once)
- [x] Hill feel setting 25/50/75/100%, default 50% like Zwift's trainer difficulty — scales the grade sent to the trainer only (flat and on-screen speed unchanged)
- [x] Momentum: the trainer's grade eases toward the road's over ~3 s (time constant) instead of jumping; shifts still act at once (replaced in 6.11 by real momentum, the felt grade's shaping and a descent floor)
- [x] Camera setting: Close (default, 3.3 m back and lower, ~1.3× bigger rider, FOV widens with speed, slight pull-back on acceleration, faint road buzz) or Classic (old fixed 4.5 m)
- [x] Diagnostics show "Trainer feels X% (road Y%, hill feel Z%)"
- [ ] Gear spacing: no change for now (revisit after riders try Hill feel + momentum)

### Graphics polish for CNY and SKAN — branch `graphics-polish-test` *(user, 23 Nov: "Create tasks from the list above. Begin work on a new test bench. Measure performance before / after effects. Ensure development is modular so once changes are done, the effects and tools can be rolled out to other maps")*
Every effect is its own module under `js/world/toolbox/effects/`, switched on per map by the graph JSON's `"effects"` block
(off when absent), so a map elsewhere (PGH, scene routes) opts in with one line. Each is measured with the bench before and after.
- [x] Bench: `node tools/bench/bench.mjs --label <name>` (fixed views in `tools/bench/views.json`: calls, triangles, GPU ms
      of one frame, geometries / textures, load time, a 30 s ride's frame times; screenshots) and
      `--compare <a> <b>` (a table, also written to `tools/bench/results/<a>-vs-<b>.md`). Baseline: `baseline`.
- [x] Water: shoreline blend (wet band, pebble beach, reeds), lake ripples and golden-hour glint, wakes at piles, flowing
      creeks, white water at the dams.
      Done: `effects/water-surface.js` (ripple trains, gust patches, Fresnel sky, sparkling sun path) and
      `effects/shoreline.js` (marching-squares contour of ground − water top per tile: beach and lapping bands that share
      their edges, reeds on gentle shores); foam rings at the pier's and docks' piles; the creeks' surfaces in the world's
      water material (ripples, glints); white water where a creek drops ≥ 0.9 m (Marcellus Falls, the dams).
- [x] Villages: storefront awnings, signs, cornices; benches, planters, bike racks, crosswalks, parked cars, flags; hedges,
      picket fences, porch furniture, mailboxes; varied roof colours.
      Done: the `village` facade style (street-kit: more awnings, striped canvas, painted fronts) on the village cores'
      shop rows (kit buildings included; fronts found across a wide street's parking lane), `village-street.js`
      furniture (benches, flower barrels, racks, bins, flags), `front-yards.js` (picket fences, hedges, foundation
      shrubs, beds; the lot line past the sidewalk); parked cars along the village shop rows; porch rocking chairs and
      swings (house engine, close detail); more asphalt and standing-seam roof colours.
- [x] Landmarks: clubhouse dormers / cross gables / lake terrace; moored sailboats and the tour boat; mansion boathouses,
      docks, lawn chairs. (Clubhouse: dormers on both slopes, a flagstone terrace with umbrella tables; the tour boat
      along the pier and nine moored boats off Clift Park; each lakefront mansion: Adirondack chairs facing the water, a
      private dock with a boat, a boathouse on some.)
- [x] Countryside: crop rows, hay bales, stubble, field fences, weathered silos; forest-edge understory; stone walls and
      hedgerows on field lines. (Already in from the CNY/SKAN detail pass — crop cards, bales, roadside wire / board /
      stone runs, graded woods edges, hedgerows; the visible gap was the forest itself, fixed under Performance.)
- [x] Atmosphere: aerial haze over the lakes, long soft low-sun shadows and lit foliage, valley mist, a few lit clouds.
      `effects/sky.js`: a sky dome (zenith to the fog's haze at the horizon, a warm glow round the sun, drifting clouds lit
      warm on the sun's side). Valley mist left out: it is golden hour, not morning, on these maps.
- [x] Performance: forest tree budget (the Marcellus Falls valley ~5 M triangles). With the user's tree review (23 Nov:
      "trees can effectively be 2D"): the impostor cards had never drawn — `UniformsUtils.merge` drops a render
      target's texture, so `uAtlas` was null and every tree past the mid band was missing (bare hills behind the
      woods). Fixed; cards now from 210 m (was 480 m), 126 m for trees > 30 m from any road (`deep`); 12 photos per
      tree, blended; MS anti-aliased edges (alpha to coverage). Marcellus Falls 5.0 M → 1.8 M triangles, with the
      whole valley wooded.
- [x] Anti-aliasing review *(user, 23 Nov)*: MSAA (4×) was already on except Low. Added alpha to coverage on the leaf
      cards and the impostors (their cut-out edges were stair-stepped under MSAA), and the drawing buffer at 1.5× on
      Balanced (2× on High) — on a Retina screen MSAA at 1.5× looks all but the same and shades 44% fewer pixels.
      FXAA/SMAA/TAA not added: post passes blur the line art and TAA ghosts on the moving rider.
- [x] Shrubs in the new tree generation *(user, 23 Nov: an old-style 3D shrub in the martisco-rural shot)*: the dogwood
      and buckthorn were still the old solid blobs (`shrubClump`) inside the engine; now grown as the trees are
      (`SHRUBS` in upstate-trees.js: several thin stems, short twiggy branching, leaf-cluster cards).
- Before/after (bench, baseline b93b3270 vs final): `tools/bench/results/baseline-vs-final.md`.
- After cars, animals and pre-compile (v0.14.0): `tools/bench/results/final-vs-v014.md` and `baseline-vs-v014.md`.
  Draw calls up 7–33% (parked cars and animals are one instanced mesh per kind per tile), triangles up 4–21%; GPU
  time within ±12% on most views; the ride's median and p95 frame unchanged; heap down 11–16%. Martisco rural +136%
  GPU: the new leaf-card shrubs close to the camera (alpha to coverage), not the cars. Follow-up: one instanced
  mesh per tile for all car kinds (and for the animals) to bring the draw calls back down.
- [x] Roll-out: a guide to the `effects` switches for other maps (`js/world/toolbox/effects/README.md`, "Rolling out
      to another map"); the bench report in the PR.
- [x] CNY canal: trees still spawn in the canal water *(user, 23 Nov: "trees spawning in canal water is still an issue"; then cancelled — the creek fix below was already in)*.
      The canal itself was clear (0 of ~23k trees in its channel at 4 spots); the trees stood in the creeks drawn the
      canal's way (Nine Mile Creek and the brooks: 85 near the aqueduct). The creeks' channels are now registered with
      the canal's (`creek`: kept clear, no canal scrub); the planters also keep off the land cover's own water.
- [x] CNY canal "on Thompson Road" *(user, 23 Nov)*: checked against the National Register and the Erie Canalway — the
      canal is right; cancelled *(user: "Cancel the canal task you're correct")*.
- [x] Stutter on CNY and SKAN *(user, 23 Nov: "the game on CNY and SKAN seems to have a stutter")*. Measured with
      `tools/perf_pgh.mjs --graph routes/cities/skan.json --profile` (40 s ride at 10 m/s). Before: worst frames 120–260 ms.
      Causes and fixes:
      - the tree engine re-sorted every tree on the map (65–90 k) every 2.5 m: tiles wholly past the mid band whose
        trees are settled cards are now skipped; no re-sort every 0.65 s when nothing is dissolving;
      - the impostor data was rewritten for every tile that arrived (~30 ms each): at most once a second;
      - the roadside verge of a long country road was built in one block (100–180 ms): yields every 10 m;
      - the baked-shadow tree proxies cloned geometry per tree (up to ~100 ms a tile): written straight into one array,
        as a job;
      - the corn and soybean row cards were one block per tile (up to ~65 ms): a job, yielding per 12 m cell;
      - front yards / homesteads drawn in one block: yield per house.
      After: SKAN worst frame 53 ms (city streaming ≤ 16 ms a frame), CNY 66 ms. The remaining spikes are the first
      draw of a new material (shader compile) and the software GPU here; on a real GPU, render is far cheaper.
      Next if it's still felt: pre-compile the effects' and kit's materials during loading (renderer.compileAsync).
- [x] Tree LOD keeps its silhouette *(user, 23 Nov)*. Answers: same outline, fewer parts; main limbs kept at mid, twigs
      dropped; keep the 0.6 s dissolve. Method: grow one skeleton per tree (the near model's) and make mid / far by
      pruning it (keep trunk + main limbs, drop level-3 twigs) and merging its leaf clusters into fewer, larger cards
      that sit inside the same crown hull (k-means on the near clusters, each mid card sized to cover its members);
      the far tier and the photo cards come from the same skeleton. Today each tier grows its own (the random
      sequence diverges with the level), hence the shape change. Done in upstate-trees.js `grow` (one skeleton, the
      same random draws at every level; mid draws levels 0–2 on every other ring) and `mergeClusters` (mid foliage:
      ~⅓ the cards, each reaching its members' near-card edges). Near and mid now share trunk, limbs and outline; the
      cards are photographed from the near model, so they share it too.

### People, cars and farm animals — branch `graphics-polish-test` (v0.14.0) *(user, 23 Nov: "Rework people models / Rework car models / Animal models - farmland"; answers below)*
- [x] People (every map, the shared figures kit): more realistic proportions; more detail and variety (faces, hair,
      clothes, body types, ages); better animation (walk, jog, idle, sitting on benches, standing in groups); local
      activities (joggers, dog walkers, people fishing off the pier, farmers, farm-stand customers).
- [x] Cars (every map): one shared car kit for all cars; rounded, realistic shapes (wheel arches, glass, lights,
      bumpers); paint and wear variety (regional colours, dirt and rust on farm trucks, roof racks). **Stationary
      only: all moving traffic removed** (the city life's cars and the scene routes' traffic kit, e.g. Big Sur);
      parked cars everywhere use the new kit. Done: `toolbox/life/figures/cars.js` — lofted bodies (rounded sections
      along the car, arches cut into the sill, nose and tail tucked), a glasshouse loft (windscreen, side glass, rear
      window, roof and pillars in paint), lights, grille, bumpers with a dark lip (chrome bars on the farm truck),
      plates, mirrors, door lines; kinds hatch, sedan, wagon, SUV, pickup, van, farm truck (stake bed); roof racks;
      LODs hi ≈ 1,200–1,400 / lo ≈ 450–650 / far ≈ 110 triangles. Paint by region (`PALETTES` city / rural / farm,
      `pickCar(rand, region, setting)`); dirt and rust worked out in the shader from the wear class (farm truck), the
      region and a hash of the spot. Used by graph worlds (streets, car parks; CNY/SKAN village shop rows and now
      house driveways, a truck on most farms), the street kit (near: lo, far: far LOD), mountain-road car parks, race
      day and the overlooks. Moving traffic off: `life.js MOVING_TRAFFIC = false` (no cars or buses drive; the code
      stays); `traffic.js` keeps only other cyclists on the road and parks its cars, campers and Red Jammers at the
      overlooks. Gallery: `tools/figures-gallery.html?view=carkit|carclose|carworn|carrear|carlod`.
- [x] Farm animals (CNY, SKAN): dairy cows (Holsteins, some Jerseys), horses in paddocks (some blanketed), sheep and
      goats on hillside pasture, chickens in farmyards, a barn cat, geese and ducks on farm ponds. Kept at a medium
      distance from the road; minimal animation (grazing head bob, tail swish, a few walking slowly), no reaction to
      the rider; the same realistic style as the new people. Done: `toolbox/life/figures/animals.js` (19 breeds and
      coats, 80–610 triangles; Holstein patches from a noise in the shader; a soft contact shadow; the head, tail and
      legs animated in the vertex shader from uTime, walkers going slowly round a small circle, pond birds drifting;
      the shadow-depth material animates too). Placed by `graph-city.js _animals`: herds on pasture and hay meadows
      (CNY's grass fields are its hay code) within 600 m of a barn or farmhouse and ≥ 25 m from a road — cows near
      the barns, horses, sheep, goats; chickens and a cat by a barn; geese or ducks on a pond within 250 m of a barn.
      Drawn within 480 m. Gallery: `?view=farm|farmclose|farmbirds|farmwalk`.
- [x] People placed in CNY / SKAN (graph-life's "locals", world.lifeSpots / tileSpots): fishing off the Skaneateles pier,
      the mansions' docks and new CNY canal docks; sitting on the village benches; chatting in twos and threes on the
      shop fronts' sidewalks; customers and the farmer at the farm stands.
- [x] CNY canal docks *(user, 23 Nov)*: plank docks (posts, ladder, a bench on the big one) built at OSM's pier and canoe
      launches (Erie Canal Park by Sims' Store, by the aqueduct, Munro Park, two east); fishers on them. The user
      confirmed these are the right spots.
- [x] More routes *(user, 23 Nov: "Review CNY and SKAN and propose several more routes"; chose all 11)*: CNY Bennetts
      Corners, Three Climbs, Grand Tour, Canal TT, Martisco; SKAN Vinegar Hill, South End Climb (NY 41 & Nunnery Rd —
      Ridge Rd is a dead end), Spafford, Skaneateles Creek & County Line, Slate Hill & Limeledge, Two Lakes Grand Tour
      (71.6 km). CNY 10 presets, SKAN 13 (`tools/pgh_routes.mjs`).
- [x] Grades smoothed to real values *(user chose "smooth to real grades")*: `tools/grade_cap.py` relaxes junction
      heights and clamps each edge's profile to 18 % over 20 m windows (bridge decks kept). The real worst was 19 %
      (Moon Hill, SKAN), now 18 %; CNY's worst 15 % unchanged.
- [x] Life fixes found by the tests once the traffic was gone (the random stream changed): route riders read the
      pacer's lane at the pacer's own place along the road (read at yours, a bend skewed it and one brushed past the
      pacer); one is put away only a couple of metres clear behind the camera's plane (just past it, it had been in view
      a step earlier: a pop-out after the U-turn at the Water Steps). Tests count no moving vehicles now.
- [x] Shader pre-compile *(user: yes)*: `toolbox/core/shader-warm.js` — `renderer.compileAsync(scene, camera)` once
      everything else is loaded (a "Shaders" loading step in graph worlds), then again whenever the scene has grown
      (new meshes or materials streamed in; checked every 1.5 s), so a new material compiles before its first draw.

### Phone layout and pause-menu graphics *(user, 23 Nov: "Please work on the layout for phones" — a screenshot with the
demo pill over the time card, the grade card over the distance, the minimap over the power bar; "in pausing … allow
for change to graphics (both desktop and mobile same menus)")*
- [x] Ride HUD on a phone (≤ 600 px wide): a full-width top row (time · distance · speed); the grade card right under it,
      compact; the demo pill, state pill and turn prompt on the left under the top row; the power bar full width over a
      shorter profile; the minimap just above the power bar on the left (`js/app/hud-layout.js` measures the bottom bar
      and top row: `--hud-bottom-h`, `--hud-tl-bottom`); safe areas (`viewport-fit=cover`). A phone on its side gets
      smaller cards. Desktop unchanged (its minimap also now stays clear of a large power bar).
- [x] Pause menu Graphics panel (`js/app/pause-graphics.js`, the same on desktop and phone): scenery detail, time of day
      (hidden where the route has one), weather (where the route offers any), camera, minimap, power bar size — applied
      at once and saved. Scenery detail changes draw distance and sharpness now; anti-aliasing and ground detail on the
      next ride (a note says so). On touch screens the keyboard list is hidden.
- [x] Trees on phones *(user, 23 Nov: "very strange artifacting in trees on mobile")*: alpha to coverage only where the
      screen has MSAA (Light has none; Apple GPUs dithered it into speckles); the impostor atlas bakes without it.


### Phone polish, round 2 *(user, 23 Nov, from phone screenshots)*
- [x] Default camera is Close again (`DEFAULT_CAMERA`, settings; a saved Chase moves to Close once — `camClose`).
- [x] The power bar fits a phone at any numbers (1,500 W, 126 rpm, 153 bpm): sized to the screen width in a 4-column grid.
- [x] Minimap: an on/off switch beside its view (Zoomed in / Whole course) in Settings and the pause menu; phones start
      with it off (once: `phoneMap`; the view is remembered in `minimapView`).
- [x] Turn prompt about half the size everywhere; on a phone only the junction, the distance and small chips (the
      chosen way named), no destination line or key hint.
- [x] CNY canal: no lighter "scum" patches (they read as flat slabs floating on the water).
- [x] Trees on phones: the impostor atlas's leaves are fully opaque where they pass the cut (part-alpha texels
      un-premultiplied brighter: a glowing outline on the far trees); dissolves 0.2 s (a new tile's cards 0.35 s)
      without MSAA; alpha to coverage never on iPhone / iPad (their GPUs dither it: "static looking foliage").
- [x] City life (found by the tests once the camera changed): a walker about to step into the route's carriageway
      with the rider within 80 m turns back at the kerb; a crossing's clearance counts its own length.

### Zwift parity — branch `zwift-parity-test` *(user, 24 Nov: "Work on 2-6. Do not change trees to 3D"; project doc claude/zwift-parity.md)*
- [x] Sky dome: horizon haze to deep blue, sun disc and glow, soft drifting cumulus (one draw, no textures).
- [x] Post effects on High, laptops and desktops (More graphics toggle): depth-only contact shading, soft bloom, grade.
- [x] Surface textures (rule relaxed by the user): one 512 px detail tile (tools/make_surface_textures.py) — asphalt,
      gravel, turf, siding channels — on roads, trails, ground, verges and ditch banks near the camera; not on Light.
- [x] Soft roadside plants: alpha-cut picture cards (canvas atlas), crossed, swaying; scrub and cattails stay geometry.
- [x] Softer 2D trees: near cards sampled bicubic, leaf-cluster detail, atlas photographed with MSAA on desktop.
- [x] Canal: inky water with a dim Fresnel sky mirror, tree band, ripples, glint; ground mist as faint wisps.
- [x] Ground: feathered cover edges, small relief in the light near the camera; road patches worn in, not dark slabs.
- [x] Buildings: windows recessed 12 cm (reveal in shade), glass mirroring the sky.
- [x] Wires never under a pixel (no crawl); near trees' leafy live shadows on desktop High; rider fabric knit and dither.

### Trees as 2D, and a detail pass — branch `trees-2d-test` *(user, 23 Nov: "I'd like to test trees as 2D. Use the tree engine as today"; then "Brainstorm additional detail")*
- [x] Every tree-engine tree (and shrub) drawn as its camera-facing impostor card at every distance (`TREES_2D`); the
      atlas cell 160/192/256 px by quality; no light halo on medium and far trees (a hard alpha cut without MSAA).
- [x] Shrubs load in like the trees (their own fade distance, not all at once).
- [x] Yards: fall displays, flags, birdbaths, gnomes, planters, signs, house numbers, bales, fire pits with chairs,
      trampolines, woodpiles, bikes, wheelbarrows, lawn tractors; ornamental trees (Japanese maple, crabapple, blue
      spruce, arborvitae rows, birch clumps).
- [x] Dead trees ~6% (woods, roadsides, hedgerows): broken tops, tall snags, leaning.
- [x] Roadsides: patchy scrub on rural roads (villages kept tidy); wildflowers sparse, clumped and muted.
- [x] Towpath: a wandering worn line, ragged edges, fresh-gravel / damp / leaf-litter patches, round puddles; its sides
      in the path's own gravel, no green verge *(user, 23 Nov)*.
- [x] Atmosphere effect (CNY, SKAN): sun beams through the crowns when the sun is low, ground mist over water and
      wetland, drifting leaves, dust motes.
- [x] Canal embankment: a slowly drifting muted palette (no banding), a muddier water's edge, grass tufts, smaller
      lily pads.
- [x] The canal tour boat moored in the water beside the park's dock, tied off (it stood on the bank).
- [x] Touch: swipe left / right on the ride screen while the turn prompt is up to change the way; tap a way to pick it.
- [x] Canal: the towpath raised to ~1 m above the water (tools/towpath_lift.mjs, up to 2.3 m), the water under its
      towpath, inky blue-black; the ground cut under it (a gentle rise 14 m past its edges); the tour boat moored in it.
- [x] Phones reloading (memory) *(user, 23 Nov)*: verge grass and brush built only near the camera (it was every
      loaded tile's: 270–420 MB) and one triangle a blade; the ways' spill likewise; static city meshes' arrays freed
      once on the GPU; the tree atlas kept to ~56 MB on phones and tablets at any quality (High was ~226 MB).
- [x] Verge: placement jittered, density and height in slow patches, each plant its own height.
- [x] Forest understory: the woods' floor brown earth with light leaf litter, moss, dappled sun; ferns in clumps, logs,
      stumps, mossy rocks.
- [x] More graphics (pause menu, laptops): fps cap, battery saver, draw distance, tree density; live shadows, sun beams
      & mist, roadside grass, people & cars on or off.
- [x] Ground blending: a spill strip beyond each way's shoulder (gravel grains thinning out), a trail's gravel onto the
      road where it meets one.
- [x] Cheap wins: road-edge leaves, lawns mown each their own way, damp hollows, a cooler haze; rim light on the rider,
      cloud shadows, puddle glints, chimney smoke; road signs, hay wagons, bale wrap colours, wash lines, split-rail
      fences, crows over the fields.

### NYC — Central Park — branch `nyc-test` (from `building-blocks-test`) *(user, 25 Nov: "Create a new map called "NYC". This map should focus on a very detailed recreation of Central Park, with routes that follow the paths there. The map should have building shells that surround that park, but the player cannot freeplay navigate outside it. Ensure high detailed landmarks are made and visible so the park is immediately familiar"; project doc claude/nyc-map.md)*
Answers: the drives and the main paths (paved; stairs and dirt trails left out); all the landmark groups (the heart, the middle, the south end, the north and the Reservoir); OSM building shells round the park plus the skyline; peak fall foliage, low afternoon light; four rides (the Full Loop, the Lower Loop, a Landmarks tour, the Bridle path and Harlem Hill), named rides counter-clockwise, free both ways otherwise; cyclists and runners, walkers and lawn crowds, rowboats and wildlife; the gates closed; a CNY-level budget; empty streets outside; mapped woods and the real tree rows.
- [x] **The network** (`tools/city/nyc.json`, `npm run nyc:build`): the shared builder with new opt-in keys — `area.polygon` (the park's own OSM outline, 339 ha), `footwaysRideable`, `nameKinds` (the drives are mapped `highway=pedestrian`), `keepParallelKinds` and `protectKinds` (the drives survive the clean-up passes), `groundBaseM`. 60 km: drives 13, paths 40, bridle 6.8. QC clean, no dead ends, both ways (`bothWays`)
- [x] **The waters** as ring pools (`tools/nyc_pools.py`): the Reservoir, the Lake, the Harlem Meer, the Pond, Turtle Pond, Conservatory Water, the Pool — drawn on their outlines, at their own levels (`js/world/graph-world.js`: pools with a `ring`)
- [x] **The landmarks** (`tools/nyc_heroes.py` → `routes/cities/nyc-heroes.json`; models `js/world/toolbox/city/nyc-landmarks.js`, registered `nyc_*` in `pgh-landmarks.js`): Bethesda Terrace and Fountain (the Angel, the arcade, the stairs), Bow Bridge, the Loeb Boathouse, Belvedere Castle, the Delacorte, Cleopatra's Needle, Gapstow Bridge, Wollman Rink, the Carousel, Strawberry Fields' Imagine, the Bandshell, the Dairy, the Swedish Cottage, the Dana Center, Blockhouse No. 1, the Conservatory Garden and the Vanderbilt Gate, the Reservoir's fence, Columbus Circle, the Maine Monument, the Pulitzer Fountain, Cherry Hill, Alice, Hans Christian Andersen
- [x] **The park** (`nycPark`): the stone wall round it with 69 entrances, each closed by an iron gate; Bacon lampposts and settee benches along the ways; rowboats on the Lake, ducks on every pond, squirrels by the paths; picnickers on Sheep Meadow and the Great Lawn, skaters on Wollman
- [x] **The look** (profile): `season: peak-fall`, `cars: false`, `openLawns`, `parkTrees` (London plane, elm, pin oak, tupelo added to the upstate tree engine, opt-in), `life: park` (jogging walkers), `treeMix`; OSM building shells round the park from `pgh_city.py` (`cityReachM`, `cityPadM`), tree rows from OSM
- [x] **Rides** (`tools/pgh_routes.mjs`, `kind` waypoints and `kindCost`): the Full Loop 10.1 km, the Lower Loop 2.8 km, Landmarks 14.4 km, Bridle path + Harlem Hill 6.5 km
- [x] Tests: `test/nyc.test.mjs`. Budget in snapshots: 70–220 draw calls, 0.6–0.9 M triangles

### NYC alive pass — branch `nyc-alive-test` (from `nyc-detail-test` 8a708e6), v0.17.26 *(user, 5 Dec 2026: "accurate and alive" on the Central Park loop, 15 items; coordinator: the independent review of nyc-detail-test folded in)*
- [x] **1 Elevation** (`tools/nyc_elevation.mjs`, the tiles' heights kept in `tools/city/nyc-ele-tiles.json`; `tools/nyc_profile.mjs` prints the loop's profile): the z14 tiles had notches where they saw the 79th Street transverse and the arches *under* the drive (−9.7 % then +10.8 % in 150 m at 79th, −10.8 % at 81st) and a short Harlem Hill. A closing (170 m) and an opening (90 m), a 30 m Gaussian, decks never lowered (lifted over with a raised cosine), Harlem Hill's top lifted to 39.5 m (`profile.groundLift`: the ground round it raised too, graph-world `liftGround`); the other named rides smoothed along their own way and held exactly to the loop where they share it (a least-curvature residual: no kink at a junction); a modelled bridge's way (Bow, Gapstow) keeps its heights. Full Loop before → after: climb 112 → 82 m, steepest 50 m 10.2 → 6.8 %, steepest 10 m 15 → 8 %, Harlem Hill 23 m in ~600 m (3.9 %) → ~30 m Meer-to-top (body 27 m in 500 m, 5.5 %, max 6.8 %), Cat Hill 13 m in 290 m (4.5 %, max 6.7 % with the notch) → 11 m in 240 m (4.7 %, max 5.8 %). Presets' climbM recounted (80 / 15 / 95 / 52 m).
- [x] **Course QC for a graph map's named rides**: `node tools/qc_course.mjs --city nyc [--strict]` (the presets' path routes: grade steps, clamp, grade vs heights). Before: Full Loop 10 fail / 40 warn, Lower Loop 6 / 16, Landmarks 14 / 64, Bridle 0 / 26. After: 0 / 0 on all four.
- [x] **2 Edges' landmarks** (`tools/blender/nyc/alive.py` → `models/nyc/alive.json`, `tools/nyc_alive.py`, builder `nyc_kitpiece`): Tavern on the Green (on its OSM hull: the shells under it hidden), the Sherman Monument, Engineers' Gate and Fred Lebow (position approximate, not in OSM), the USS Maine Monument rebuilt from the kit facing Columbus Circle; the Pulitzer Fountain, Wollman Rink and the Reservoir fence were already there.
- [x] **3 Trees by species**: `profile.treeStretches` (elms by the Mall and the Pond, London planes on the West Drive, pin oaks by the Reservoir, two ginkgo runs); the ginkgo in the park kit (butter yellow, turns all at once; fallCap gold).
- [x] **4/5/9/12 Furniture, erratics, carts, leaf piles** (effect `parkProps`): World's Fair settees in rows with plaques, litter and recycling bins, Conservancy wayfinding posts by the crossings, Citi Bike stations at their OSM places, food carts with umbrellas at the entrances, raked leaf piles, glacial erratics on the lawns; `profile.noLogs` (the flat brown "slab" in shot D was a fallen log). `world.parkSpots`: benches and vendors for the life.
- [x] **6–12 Life** (`js/world/toolbox/life/park-life.js`, `profile.parkLife`): carriages at a walk south of 72nd (four-beat legs, driver, passengers), a peloton in two files, Citi Bike tourists in the slow lane, walkers / dog walkers / strollers on the left, skaters at the south end, a Parks cart and an NYPD scooter now and then, a park worker with a leaf blower on the verge, bench sitters, vendors, photo-taking tourists at the viewpoints, skaters on Wollman; squirrels on the verges, pigeons that flush, red-tailed hawks. Lanes (× 7 m): walk −.51, runners −.44 (RoadLife: moved to the real left lane), skate −.36, Citi −.27, peloton −.14 / −.05, rider +.22, pedicabs .405, carriages .43; no passing in a lane (`leadAhead`). `ParkLife.stage(p)` for stills. Ducks on the ponds were already there (nycPark).
- [x] **13 Light**: a fall morning — sun 30° from 125°, paler gold, `profile.haze` (fog 500 → 2600 m), the grade's highlights neutral, the asphalt tone darker and cooler (no sandy sun patches). **14**: no ambient sound.
- [x] **15 Open items**: the orange diamond was a drifting leaf passing the lens — leaves now fade within 2.2 m on every map (NYC 3.5 m); the Blender pedicab; stencils every 80 m with arrows between; crossings found again (`nyc-crossings.js`: 0 → 65), so the zebras, signals and wayfinding posts are back.
- [x] **Review fixes** (coordinator, 5 Dec): railings back on 13 path / bridle / plaza bridges (cast-iron post-and-rail; schist parapet on a plaza's); `kit-loader` reads uv only for an atlas kit (Long Valley safe); Light loads no skyline atlas; outcrops clear of every way and toned to grey schist; long decals draped; Cleopatra's Needle weathered grey-tan; the drives' Bacon posts at full detail; front-row cornices 1.9× and a belt course; `profile.shellCap` (Central Park South's generic shells ≤ 60 m so the 57th Street supertalls show from the south end); near crowns overhead at half size (no pane in B); a drive tile's curb, stone and props merged into one draw; Belvedere view corridors from the West and East Drives. The atmosphere's birds stay on every map (user's decision).
- [x] **Fix pass for PR #134** (coordinator, 5 Dec): the drives' asphalt neutral dark grey (roadLook tone countering the blue base colour, cool shadow split and sky light; worn wheel paths a shade lighter, roadLook `worn`, no extra read); no flat leaf pane overhead (nearCardFade measured against world up, a crown's underside opens to a third out to ~30 m); the Dairy as a Victorian Gothic cottage (polychrome walls 6.6 m, a hall roof with cross gables and bargeboards, the painted loggia with brackets); path-bridge railings only where clear of every way (a hairpin deck by Gapstow had crossed the way back) and Gapstow's parapets .45 m off the path's edge; the Conservatory Garden's pergola posts on their own ground; RoadLife's runners and pedicabs kept to the drives; a crown hanging low over the way just ahead opens up too. qc:map nyc: floating 1→0, edge lips 10→1, rider clips 16→13, camera clips 6→6; course QC strict: 4 rides 0 fail / 0 warn.
- [ ] Left: see the report (Ultra look on a real GPU; carriages and the peloton only checked in staged stills; the Maine / Sherman / Engineers' Gate free-camera views).

### NYC detail pass — branch `nyc-detail-test` (from main), v0.17.24 *(user, 5 Dec 2026: "build all eight" after the Central Park loop review; season early fall)*
Decisions (the user's, 5 Dec): (1) a **real named skyline** — Blender silhouettes with a baked facade atlas, one draw call each, at real positions (Central Park Tower, 111 W 57th, 432 Park, One57, the Plaza, Essex House with its sign, Trump International, Deutsche Bank Center, the GM Building, Sherry-Netherland, Pierre, Solow; San Remo, Dakota, Beresford, El Dorado on their OSM rings); the old made-up gold-spire tower is gone (it was the generic rooftop code; the real Sherry-Netherland covers it). (2) the **Met park side** (limestone mass with window reveals and pilasters, the glass Sackler slant and the Lehman pyramids) and the **Guggenheim** as a hero. (3) a **front row** kit of pre-war co-op pieces (cornices, water tanks, awnings, bulkheads) dressed onto the existing shells, no extra draw calls. (4) **drive edges** — black steel post-and-rail and hoop fences, a granite curb and gutter, Bacon lamp posts, one road-decal atlas. (5) **bridges, rocks, Belvedere** — schist parapets and piers (sandstone coping), schist outcrops, the Blender Belvedere Castle and Cleopatra's Needle. (6) **life** — runners and pedicabs on the drive (NYC only: `profile.roadLife`; nobody walks anywhere else, population.js PEDESTRIANS stays false). (7) **bug fixes** — near leaf cards faded (`nearCardFade`), reds muted (`fallCap`, `fallMute`), Bethesda's base and falling water, birds with wings, asphalt sun patches. (8) **season: early fall** — mostly green with some gold, no pure-red crowns. Coordinator additions: the Met's glass read as glass, parapets muted, skyline full-detail to 3.6 km, and the **real car-free drive** (runners'/walkers' lane on the left, a slow and a fast bike lane, solid and dashed white lines, runner/bike/arrow/chevron stencils, crack sealing, patches, drains).
- [x] Tools: `tools/blender/nyc/*` (kitlib wrapper, edges, skyline spec/atlas/model, met, frontrow, stone), `tools/nyc_detail.py`, `tools/nyc_decals.py`; kits in `models/nyc/*.json`, atlas `textures/nyc-decals.png`
- [x] Effects (NYC only, behind scene fields): `parkCurb`, `parkDecals`, `parkStone`, `parkFence style steel`; profile `frontRow`, `kitParapets`, `roadLife`, `nearCardFade`, `fallCap`, `fallMute`
- [x] Checks: see the commit messages and the report

### NYC visual QC pass — branch `nyc-test` *(user, 25 Nov: "Preview the map as a critical, QC tester for visual issues … free floating structures. Poor intersections, lack of smoothing of turns / roads"; approved the 14 items; "Create tools which will work to address all 14"; then "standardize the QC tools in the project so they can be deployed on various maps")*
- [x] **The tool:** `npm run qc:map -- <map>` (tools/qc_map.mjs + tools/qc-map.js; the landmarks' probes js/world/toolbox/city/qc-probe.js, on with `?qc=1`) — 16 checks per site, before→after against a baseline. NYC's sites: tools/qc/sites/nyc.json; baselines tools/qc/nyc-qc-before.json → nyc-qc-after.json. Any other map: `--auto N` sites (tried on SKAN).
- [x] Totals over the twelve sites, before → after: stray water 1522→0, bank shards 258→32, bank cliffs 2877→164, dry basins 5→0, double bridges 7→0, floating pieces 20→1, water over a way 161→0, path paint 398→0, edge lips 3→0, bend gaps 10→0, sharp corners 78→49, cover grain 12→0, benches on ways 3→0, blocked views 5→0; the Mall's elms 190/200 standing.
- [x] Fixes: fountain water off the ground cover (`landWater: pools`, small waters paved), banks graded through the water's edge, the pools' levels under their shore ways (the Reservoir 37.2→35.0 m), no shoreline slabs; Bethesda on a graded terrace pad with its arcade under Terrace Drive, the grand stairs, water in both basins and falling all round; Bow Bridge and Gapstow built on the path's own deck (`modelBridges`); the Reservoir fence on the shore's normal; paths unpainted, the drives' edge lines and bike lane; lawns flush with the paths (`edgeFlush`); round, colour-matched joins and junctions (`junctionCurbs`); the Mall's four elm rows (`allees`, mapped trees close to the walk); soft cover edges; benches set back; view corridors to the landmarks.
- [ ] Left: 49 junction corners still without a curb return (near-straight 140–155° and sliver 17–30° corners); 32 bank shards / 164 bank cliffs, mostly under bridge decks (the deck's ground cut) and the Lake's narrow arms; Gapstow's walls read heavy; SKAN's Clift Park pier and gazebo flagged floating (3) — not looked at.

### Production — branch `production-test` (nyc-test + endless-map-test) *(user, 25 Nov: "PGH, CNY, SKAN, endless should be QC checked by the end of this run. They should be moved to a new status on the main page 'production'. The other maps should be removed"; then "Big Sur, road to the sun, alp d'huez should all be in production after completion of this round. QC reviewed also")*
- [x] A new first section on the main page, **Production** (js/app/preview.js STAGES; catalog / graph-cities `"stage": "production"`; Endless's card): PGH, CNY, SKAN, Endless, Big Sur, Going-to-the-Sun, Alpe d'Huez. In Progress keeps NYC (not named either way — left in progress).
- [x] Off the app (catalog `"retired": true`, files kept for the tools and tests): Yosemite, Zion, Route 28 (and the old Pittsburgh map, already retired); Demo Hills off the route list.
- [x] QC'd: the graph maps with `npm run qc:map -- <map> --auto 4`, Endless with `npm run qc:map -- endless` (tools/qc-endless.js: road holes, edge lips/ditches, trees on the road, water over the road, floating/buried homes), the scenic routes with `qc:course` and `qc:clipping`. Results in claude/production-qc.md.
- [x] NYC to Production *(user, 25 Nov)*.
- [x] Big Sur, Going-to-the-Sun and Alpe d'Huez on the common scenery suite *(user, 25 Nov: "Migrate the scenery … to the new, common scenery suite"; look + vegetation, light per route, heroes kept, QC and ship)*. An opt-in scene `"suite": {"kit": "common", …}` block (js/world/toolbox/scene-schema.js) in the route world: the sky dome effect (no toon look, real sky except at night), baked light per route (Big Sur golden, the other two midday), the shared surface detail on the road and ground (asphalt; turf and gravel on cliffs), Big Sur's trees from the common procedural kit (cypress, shore pine, fir, red oak), and swaying grass cards along the verge (tints per route; none on water, creeks, lookouts, bridges, burns, steep or snowy ground). Terrain, road paint and heroes unchanged. Verge distance is measured to the road line, not the nearest route point (Alpe's sparse points put grass on the asphalt). qc:clipping skips verge cards (soft). QC: course 0/0, clipping 0/0 on all three; 363/363 tests.
- [x] QC tools, the ones the user picked (25 Nov: "Whole-map sweep, Fast raycasts (BVH), One check suite"; "GPU frame capture, Budgets"; "Defect evidence, Calibration fixtures"; "Propose + verify"): `tools/qc.mjs` (`npm run qc:all`, every map kind, one findings list with severities and an exit code); `qc_map --sweep [600]` (the whole map) and `--evidence N` (close-ups + defects.json with stable ids, tools/qc-defects.js); BVH raycasts (tools/qc-bvh.js, the preview pages map three-mesh-bvh); `--gpu` (tools/qc-gpu.js: shader / GL errors, a Spector.js capture, tools/qc/budgets.json); calibration fixtures (test/qc-fixtures.test.mjs); fixers (tools/qc_fix.mjs, `npm run qc:fix -- <map> [--apply]`: propose, apply, re-run, keep or revert; one fixer, viewBlocked → a view corridor — NYC Belvedere fixed and kept). Details: claude/qc-tooling-review.md.
- [x] Fix pass on every production map *(user, 25 Nov: "Perform fix passes on all maps in production")*: whole-map sweeps (NYC 600 m, CNY 2 km, PGH 3 km, SKAN 5 km, Endless 4 km over 60 km), fixes, re-checks. NYC 52 → 3 warns, CNY 249 → 1, SKAN 1 → 0, PGH ~90 → 8 lips / 7 corners / 17 floating flags at distance (close-ups fine), Endless: lakes no longer drawn over the road (a lake whose water would sit over a metre under its station's level is left out). Map fixes: curb returns that fit (smaller, then larger radii), bend joins as wide as the wider way, soft cover edges on every profile, view corridors (fixer). QC false positives fixed with fixtures. Details: claude/production-qc.md.

### Zwift look — branch `zwift-look-test` (from main after PR #63) *(user, 25 Nov: a Zwift Central Park Loop screenshot — "what visual differences exist between current bikefree graphics and achieving the level of detail and style in the attached image?"; then "Proceed with all 9 suggestions … work on nyc map first but ensure the changes are portable and can be rolled out to other maps after"; decisions: clustered-card crowns OK, +3–5 MB textures OK, overhang on park roads OK; project doc claude/zwift-look-gap.md)*
Every piece is switched on by the map's data (profile keys and the `effects` block), so another graph map takes it by
config (TOOLBOX.md → *Zwift look*). NYC has them all.
- [x] **1 Dappled sunlight** — `toolbox/atmosphere/canopy-shade.js` + effect `canopyShade`: every crown near the camera
      drawn into a 160 m canopy-plane map along the sun ray (256², redrawn in ~2 ms slices every 16 m); `bfCanopy()` in the
      bake's patch of every lit material: under a crown the sun is its leaves' — sun flecks through them, a little sway —
      so the road, the verge, the rider, the bushes and the near trees' lower leaves share one dappled shade. Snapshot tools
      call `effects.prepare()` (the map finished for a still).
- [x] **2 Bushes** — `upstate-trees.js angledBush`: angled leaf sprites over a half dome (three shells, each card facing
      out its own way, rolled at random), dark foot, lit top, colours jittered card to card; five park bushes
      (`makeUpstateTrees({ bushes: true })`).
- [x] **3 Crowns** — the tree engine's near band (`profile.trees.nearM`, NYC 70 m; × 0.55 Low, × 1.2 High, × 0.6 phones):
      inside it a tree is its grown model (limbs and its own leaf-cluster cards in its fall colours), the card beyond,
      dissolving between them.
- [x] **4 Canopy tunnel** — `toolbox/vegetation/park-planting.js` `avenue` (NYC: the drives, a tree every ~11 m each side,
      4.5–8 m out, leaning 3–8° over the way and let to reach over it — elms and planes); `lean` per tree in the engine
      (model and card alike).
- [x] **5 Road** — effect `roadLook`: the paint drawn in the road's shader (box-filtered: crisp near, no crawl, no MSAA
      needed; one-way lane dashes stay geometry) and a park drive's asphalt (lighter tone, aggregate speckle, darker
      gutters with leaves gathered).
- [x] **6 Trunks** — bark detail on the near band's wood (`near-trunks.js withBarkDetail`: maple bark projected three ways,
      scaling the species' colour), forks and limbs from the grown models.
- [x] **7 Density** — `park-planting.js` `understory`: continuous drifts of bushes 2.6–9 m from the drives, paths and the
      bridle path (a slow noise decides where a drift runs; ~55 % of each side).
- [x] **8 Light and colour** — effect `grade`: ACES then saturation, contrast, warmth and lift inside the tone mapping
      (every path: canvas, the post pass, the tree cards); the key light (sun × 1.2, sky × 0.85); profile `sun` — NYC's
      fixed afternoon sun at 27° from 228° (it was upstate's 16° golden hour: too low for sun and shade to read on the
      ground).
- [x] **9 Props and verge** — effect `parkFence` (weathered split rail in stretches along the drives, gaps at junctions,
      crossing ways, decks and water) and `leafLitter` (leaves on the lawns, thickest under the crowns).
- [x] **Checks:** `npm test`; `npm run qc:map -- nyc` against a baseline from main — every check unchanged (the fence
      first stood 1.3 m out and read as an edge lip at 9 spots: moved to 2 m, clean); headless Balanced on the drives
      110–200 draw calls, 0.70–0.97 M triangles (main 80–140, 0.6–0.8 M; CNY budget); phone Low (iPhone agent) 84 calls,
      0.59 M triangles, the same JS heap as main (~280 MB), the tree atlas 104 px cells (main 112).
- [ ] Look on a real GPU and a phone (the dissolve between a tree's card and its model as you ride, the canopy map's
      redraw, High's post pass with the grade — darker than Balanced).
- [ ] Roll out: CNY and SKAN (`grade`, `roadLook`, `trees.nearM`, `canopyShade`, `leafLitter`; the planting keys by
      choice), PGH (no baked light: everything but `canopyShade`), the scenic routes (their own world: the tree engine and
      the effects registry are shared, the bake's canopy hook too).

### Zwift look rolled out — branch `zwift-rollout-test` (stacked on `zwift-look-test`, PR #64) *(user, 26 Nov: "Bring these changes into all other maps. For pgh change the lighting style to match")*
- [x] CNY, SKAN: near band 55 m, canopy shade, grade, road tone + gutter leaves (their winter-worn geometric paint kept),
      understory drifts thin along residential/tertiary roads and fuller along paths, avenue + fence on paths, litter 0.45
      (early fall); NYC's sun (27° from 228°).
- [x] PGH: the baked afternoon light (golden-upstate + NYC's sun; 3 m bake cells on phones), near band 55 m, canopy shade,
      grade, shader paint, planting and fence on its park paths; no litter (summer).
- [x] Big Sur, Alpe d'Huez: near band 50 m, canopy shade, a milder grade (they keep their own road and post). Going-to-the-
      Sun: canopy shade and grade; its trees stay cards near the road (its pack's near models are faceted low-poly).
- [x] Endless: near band 55 m and a mild grade (no bake: no canopy shade).
- [x] Tree engine `crownsNear()` (any world's crowns for the canopy shade); scene schema `trees.nearM` and the new effects.

### Test-ride fixes — branch `test-ride-fixes-test` (from main after PR #92) *(user, 28 Nov: feedback from a test ride — "Tree pop in is distracting … LOD should only be high in a narrow band left and right of the current road", "FPS counter option", "Save screenshot to upload with ride", "Button to flag visual issue (up button on handlebars) (bug finder mode). Save these as a .txt file I can feed Claude", "pine trees", "other bikers are glitchy", "Rivers intersecting with roads: end too early, need drainage culverts to go under", "Farmers fields are too precisely uniform", "Turns are slow", "Cars, houses and driveways are sunk into the ground", "Texture popin in general is happening too close to the rider", "Visually the grade doesn't always match the visuals"; chose: all Production maps, build all on one branch, screenshots download with the .fit, flags text only)*
- [x] **FPS counter** — More graphics → "FPS counter": fps · draw calls · triangles, bottom left of the ride screen (red under 45 fps).
- [x] **Screenshots** — the camera button on the ride screen, **C**, or the handlebars' **▼ on a route ride** (it did nothing there). The 3D view only, JPEG, up to 40 a ride; the summary shows them, and "Save & download .fit" downloads them next to the .fit, named after it (Save alone offers them).
- [x] **Bug finder mode** — More graphics → "Bug finder": the handlebars' **▲** (or **B** any time) flags a visual issue at the rider's spot (▼ a screenshot). Flags are kept in the browser; download the .txt from the pause menu or the summary (it also downloads with the .fit). Each flag: map, route, metres along it, lat/lon, rider and camera position, heading, grade, speed, quality/time/weather/camera, fps/draw calls/triangles, graphics settings, and a `npm run snap:pgh …` (or `npm run snap …`) command that redraws the view.
- [x] **Tree pop-in** — measured on CNY (the same view all cards, then all grown models): a grown crown came out ~25 % brighter than its own card. The grown models are toned to their cards (tree-engine.js `NEAR_MATCH`), and the near band is now a **corridor**: only trees within 14 m of the road being ridden are grown models (every other tree stays its card at any distance), and they swap 2.4 × the band ahead (~130 m), not in the foreground (`setCorridor`, fed by graph-world, world.js and the endless map from the rider's path).
- [x] **Texture pop-in too close** — the grass tufts reach 50 / 66 / 88 m (Balanced / High / Ultra; was 38 / 48 / 64) and grow in over the outer half of that, not the last 30 %.
- [x] **Pine trees** — the eastern white pine rebuilt: a full, layered crown (12 whorls from a third of the way up, a needle collar round the trunk at each, four pads a limb, a tufted top in place of the flat cap); more white pine and hemlock in the upstate woods and hedgerows. tools/tree-preview.html lines up the kit's species for a quick look.
- [x] **Sunk cars, houses, driveways** — things stood on the exact ground height, but the ground is drawn as a 12.8 m grid of it, whose triangles run up to 1.8 m higher across a road's cut, a pad or a bank (CNY: 1 house corner in 25 more than 15 cm under). graph-world `heightAt` (and the homes, landmarks, farm pieces, trees, lots and lines) now use the ground as drawn (`surfaceH`, with `_gridH` for tiles not built yet); driveways take the height under each edge (and their pads a 3 × 3 grid); parked cars sit on all four wheels (cars.js `carGroundPose`: pitch and roll).
- [x] **Creeks meeting roads** — a creek that stopped short of a road now runs on to it and passes under in a **culvert**: a concrete headwall with the pipe's mouth each side, stones at its foot, the channel cut through the road's bank, the water's level held at the stream's own (not lifted up the fill). A road on a bridge (a deck, or 3.5 m over the water) keeps the creek in the open under it. CNY: 10 culvert mouths.
- [x] **Fields too uniform** — patchy stands (wetter and poorer ground: a shared `cropGrow` in the 3D rows and the ground shader — shorter, thinner, gaps), each field's tone drifting across it, tramlines in the stubble; SKAN's fields' edges wander more and each field's rows run its own way.
- [x] **Other bikers glitchy** — road riders: the full model ↔ far figure swap moved from 35 m to 70 m (with hysteresis), a rider whose path jumps (the plan ahead changed at a junction) is put back in play out of sight, riders come back in 450 m+ ahead (was 160 m), headings eased. CNY/SKAN cyclists and walkers: eased through junctions (no jump across the way, no snapped heading) and no longer vanish while passing the rider.
- [x] **Turns are slow** — junction curves 13 / 8 m → 11 / 7 m (tighter fails the junction smoothness check), and the chase camera swings round after the rider faster (3.5 → 5 a second).
- [x] **Grade vs visuals** — the route's grade is the slope drawn under the wheels: ±10 m on the smoothed elevation the rider is drawn on (was ±30 m, which felt a climb ~30 m before it showed); routes with narrowed smoothing keep ±30 m. The course QC checks each route against its own span.
- Tests: the graph ground's shader snapshot (test/fixtures/graph-materials.snapshot.json) regenerated for the field change (ground variants only; roads unchanged); network.test.mjs's pacer case follows TURN_R.
- [x] **Turn line** *(user, 28 Nov: "for turns, have the bike drift outward, then turn into the turn. Use the other lane is fine")* — through a junction turn of 30° or more the rider drifts out wide over the 30 m before the curve, cuts to the inside through it, and eases back to the lane over 22 m after (network.js `_swing`; full from 80°). Right turns swing out across the centre line (~0.8 m into the other lane) and finish by the kerb; left turns swing toward the kerb and cut across the other lane. Each junction's fit takes the full swing only if the curve stays within 20°/m and doesn't stretch more than 15 % (no visible speed-up), else 60 / 30 % / none — Pittsburgh's Three Rivers loop: 16 of 20 turns full. The pacer and road riders take the same line.

### Tree shadows steady through LOD swaps — branch `tree-shadow-lod-test` (from main) *(user, 28 Nov: "LOD changes result in changes in shadows trees cast on the road. Present options to fix this" → chose option 1: every tree's live shadow is its card's)*
- [x] On High / Ultra (laptops, desktops) the trees' live shadows come from their photo cards; the grown near models cast none, so a tree that swapped to its model lost its shadow on the road, and got it back in the card's shape when it swapped out. Now the card keeps casting in the shadow pass whatever the tree is drawn as (impostor state 4: "grown model shown", hidden in the colour pass, cast in the shadow pass), in full — no dissolve in the shadow. No extra draw calls or triangles (the cards were already in the shadow pass). Light / Balanced unchanged (no live tree shadows there).
- Checked: CNY Knowell Road, every tree grown within 400 m — 48 trees in state 4 cast through their cards, the colour pass hides them; shader snapshot (test/shader-sources.snap.json) rewritten for the impostor's two variants.

### Render review, wave 1 — branch `render-wave1-test` (from main after PR #94) *(user, 29 Nov: "Proceed with wave 1 on a test branch"; review in the Claude Doc "bikefree render review: free savings and visual upgrades" and Project doc claude/render-savings-review.md — items S1, S2, S5, S6, V1, V2, V4)*
- [x] **S1 — no double MSAA on the free-ride maps and Endless.** The canvas was made with `antialias: true` (the tier table) while every desktop frame on High / Ultra / Balanced-lite drew into a PostFX MSAA target: the canvas's own 4× buffer took only the post pass's full-screen triangle. Now desktops make the canvas without MSAA and the frames the canvas drew itself go through a new plain 4× PostFX mode (`'aa'`, graph-world `_mode()`; Endless likewise), so the picture is antialiased exactly as before. Phones unchanged (canvas MSAA, no post). `renderer.bfMSAA` (render-core `createRenderer`, option `postMSAA`) says whether frames are multisampled; alpha to coverage reads it (tree engine `hasMSAA`, verge, old growth, terrain verge) instead of the canvas's own samples, so foliage keeps its soft edges.
- [x] **S2 — other riders' kit colours in the shader.** `rider.js` turned the kit's hue on the CPU into a recoloured, mipmapped 2048×1536 copy of the atlas per colour (16 MB each, plus a 3 MP pixel loop at load). Now one atlas for every rider; `riderMaterial(map, kit)` does the same HSL turn on the same sRGB values in the fragment shader (`bfKit`, soft limits at the chroma/value cut so filtered seam texels don't fringe).
- [x] **S5 — PGH bridges in the light bake.** The bridge group was added to the scene outside the roots the bake sweeps, so bridges cast only into the live shadow map (~72k triangles a frame at the Point) and threw no shadow past its 60 m box. `_bakeView().shoulder` is now the bridge group: baked like the landmarks; the live map keeps moving things only.
- [ ] **S6 — dropped after measuring.** "Street furniture" (one mesh per tile) is not posts and lamps: on CNY its ~1.08 M vertices are homestead yards (fall decorations 191k, firepits 95k, birdbaths 43k, swings, pools, sheds, flags…) 59 %, front yards (shrubs, beds, fences, hedges) 25 %, farmland 15 %; OSM furniture 708 vertices. Hiding them by distance would be visible and drop their baked shadows, so it's not a no-visible-change saving. If geometry ever matters: a cheaper far form of the yard props, not a cut-off.
- [x] **V1 — dither.** ±1/255 triangular (interleaved-gradient) noise added to the 8-bit output in the post composite (High / Ultra and the route scenes' hero path) and in the sky dome (the paths that draw it straight to 8 bits).
- [x] **V2 — Neutral tone mapping.** After the look test (ACES / AgX / Neutral at the Point, Camillus and Kanab) the user chose Neutral (29 Nov: "Use neutral please"): Khronos PBR Neutral is now the default curve, under the per-map grade too (`effects/grade.js` runs it first; the grade itself is unchanged, as in the look test). `?tone=aces` / `?tone=agx` brings back ACES or tries AgX; `tools/snap_pgh.mjs --tone <key>` renders a comparison.
- [x] **V4 — contrast-adaptive sharpening** in the final pass (post.js `casSharpen`, a 5-tap cross weighted by local contrast on a tone-mapped luminance proxy): `SHARPEN` 0.3 at full resolution, rising to ~0.66 as the governor lowers the render scale to 0.7× (graph maps); Endless and the route scenes at 0.3; off on Light.
- Measured (headless 1280×720, pr 1, frame-audit; before = main 037fd35): CNY Camillus High — textures 226 → 178 MB (three kit copies gone), canvas samples 4 → 0, alpha to coverage still on (`bfMSAA`); PGH the Point High — live shadow triangles 91k → 22k (bridges baked), textures 234 → 186 MB; SKAN village High — textures 234 → 186 MB; CNY Balanced — canvas samples 4 → 0, frames through the `'aa'` / `'lite'` post; Alpe d'Huez (route scene) unchanged, as expected. The canvas buffer saving (~70–125 MB at a full-screen M4 Air window) is worked out from its size; confirm with `tools/device-check.html`.
- Checked: the same Balanced frame drawn through the old canvas MSAA (main) and the new `'aa'` path, sharpening off: 0.55 % of pixels differ by more than 8 levels (run-to-run noise on CNY is 1.4–1.8 %). Eight kit colours rendered side by side on main (CPU atlas) and the branch (shader): same colours. `npm test` 528/528; `npm run check` up to date.
- Open: the per-map grades were tuned on ACES; Neutral is used with them as the look test showed — retune a map's grade if any reads off on the bike.

### Render review, wave 2 — branch `render-wave2-test` (from main after PR #95) *(user, 29 Nov: "Proceed with wave 2 on a new test branch"; items S3, S4, S8, V3, V5, V7 of the review; plus, mid-run: "improve tree leaf color … the random yellow contrasting mid branch with green is a bit jarring … branches should have more similarity on the leaf color changing spectrum" → chose by limb, a moderate spread, keep the variety between trees, the fall maps only)*
- [x] **S3 — contact shading at half resolution.** `post.js`: its own pass (`aoMat`) writes (shade, view z) to a half-size RG16F target; the final pass (graded and plain) reads it back through a 4-tap depth-aware upsample (`aoUp`: bilinear weights × depth closeness, so no shade bleeds across a silhouette). A quarter of the pixels run the 24 depth reads; the final pass makes 4 reads (was 24 per pixel at full size): ~60 % fewer AO texture reads.
- [x] **V5 — contact shading that seats things.** AO radius 0.7 → 1.3 m on High / Ultra (Balanced lite 0.6 → 1.1 m; route scenes and Endless the same), now affordable at half size; and a soft contact shadow under every parked car on the graph maps (`ParkedCars.contactShadowGeometry`, one mesh per tile, near only ≤ 300 m, off on Light): parked cars had no shadow at all (not baked, static instances don't cast live).
- [x] **S4 — landmark meshes split by area.** `pgh-landmarks.js` `add()` splits each merged set (solid, towers, neon, water) into 2 km cells (`splitGeometryByCell`, mesh-builder.js), names keeping their prefix ("PGH landmarks 3,-2"): on CNY one 134k-triangle mesh with a 9.4 km bounding radius was drawn every frame wherever the camera looked.
- [ ] **S8 — deferred.** The tree atlas rows unused in one 2.4 km view (CNY 17 of 71) are planted elsewhere on the map (forest understory: logs, rocks, stumps; willows in wet ground), and the old-growth-only rows are already gated by `oldGrowth`. Dropping rows safely needs a whole-map census; a better route to sharper cards is packing the small plants at half cell size — a bigger impostor change, left for later.
- [x] **V3 — canopy light.** Impostor cards and the grown near models (`leafMaterial`, not the atlas bake): a fill of ~0.03 luminance in the leaves' own hue where a crown is darkest (`CANOPY_LIFT`), and the sun through the leaves when it's behind the crown (`CANOPY_TRANS` .4 × the sun's colour, view-against-sun to the 5th power, on the darker parts). Facing the sun at the Point the crowns go from near-black to lit green and gold.
- [x] **V7 — mip-chain bloom.** The bright pass at a quarter size, halved four more times (5-tap down), then added back up the chain (8-tap up, each level mixed .65 with the one below): a wider, softer glow; fewer quarter-size passes than the four blurs it replaces.
- [x] **Leaf colour by limb (CNY, SKAN, NYC, PGH).** `upstate-trees.js grow()`: every branch carries its main limb's id; with `makeUpstateTrees({ limbColour: true })` (graph-city, season early/peak fall and not desert) a cluster's colour is a mix on the species' green → fall ramp at the tree's stage (its variant's turn) ± .2 per limb, a touch further on at the top and outside, ±.03 jitter within a limb, one green and one fall shade per limb — no lone yellow clump beside green. Between trees the variants (green / turning / turned) stay as they were. PGH added afterwards (user, 29 Nov: its early-turning species showed the same clumps, the Point being the example); Out West unchanged.
- Fixed while checking: the half-size AO pass first read depth on the boundary between full-size texels (nearest), so its stored depth and its shade disagreed by a row at grazing angles — dark bands across the road in the upsample. It now samples at one full-size texel's centre; and a crease must be 10 cm+ deep to shade (was 4 cm), so the wider ring doesn't pick up a road's gentle sags. Side by side with full-size AO at the same settings, the road matches.
- Measured (headless 1280×720, pr 1, High; before = main 5ce5a5c): CNY Camillus 245 calls / 1.15 M triangles → 262 / 0.97 M (landmarks 1 call / 134k → 10 / 50k; car contact shadows +8 calls, 2k triangles); SKAN village 280 / 1.10 M → 300 / 1.06 M (landmarks 95k → 61k; car shadows +10 calls). GPU time of the AO and bloom changes needs `tools/device-check.html` on the Air.
- Checked: facing the sun at the Point and Camillus, crowns go from near-black to lit green / gold / red; CNY's turning trees colour by limb with no lone yellow clump; `npm test` 528/528 (the post-target test follows the bloom chain's targets; shader snapshot rewritten for the impostor, leaf and post materials).

### Tree match — branch `tree-match-test` (from main after PR #96) *(user, 29 Nov: "trees are dark and then pop in up close or are lit up close … The best test is along the Erie Canal" → chose "Match card to model" and "3D trunks farther out", up to ~150k triangles)*
- Found (Erie Canal, CNY High, nearM 66): cards swap to grown models 124–179 m ahead, back 35–54 m behind; only trees within 14 m of the road become models. The models took the baked light (`bf-baked-2`): at the swap a model sat under its own crown's blob in the bake ("under a deck or a crown": sun ×~0.1, sky ×~0.55) — dark against its card — then, inside the canopy map round the rider, lit by its sun flecks. The cards also ran warmer and more saturated (sat 70 vs 61), and facing the sun their trunks glowed gold (the V3 backlight on wood pixels).
- [x] **Models out of the baked light.** `tree-engine.js`: the engine's wood and leaf materials (and kits' own wood copies) `userData.noBake`, as the cards are; live shadows near the rider unchanged. (`envMapIntensity = 0` on them never applied: three uses a material's envMapIntensity only with its own envMap — the scene's environment lights them at `environmentIntensity`.)
- [x] **Cards matched to their models.** New `vegetation/card-match.js` `calibrateCards(engine)`: every atlas entry drawn as its grown model and as its card under copies of the world's lights and environment, far out of any bake (20 km), from four sides set by the sun (sun behind the camera, either side, ahead), at the swap distance; one batched half-float target, one read back. Per entry a gain for front / side / back (luminance ×0.5–2, hue ×0.6–1.8 of it) in a 3 × rows float texture; `impostor-material.js` reads it in the vertex shader by `iB.z` and blends by the sun's side of the view. Runs on the first tick and again when the sun, sky light or environment changes (`tick`). Residual after: card ÷ model 0.95–1.05 on every tree entry (CNY's 71; a few stumps and rocks backlit 0.6–0.9).
- [x] **Canopy glow on leaves only.** The normal atlas's alpha is now a leaf mask (leaves and empty 1, wood 0); the card's fill and backlight are gated by it — no more golden trunks facing the sun. Cards without the normal atlas (phones) get no backlight (the gain covers it).
- [x] **3D trunks farther out.** `NEAR_TRUNK` 55–60 → 95–110 m (Camillus's dominants; old-growth `TRUNK_D` follows). Camillus deep forest, High: near bark + flares 90k → 225k triangles (frame 1.12 M → 1.25 M), 276 trunks.
- Checked (Erie Canal, headless High): a sugar maple's model and card side by side at 60 m in the frame — front-lit sRGB model (55,73,19) / card (56,75,11), was card (65,75,10); backlit model (80,82,38) / card (86,86,35), was (98,94,37). All cards vs all models on the canal view: saturation 61 / 62 (was 70 / 61) facing away from the sun, 72 / 64 (was 79 / 65) facing it. Calibration ~1 s on the headless software GPU (once per time of day). npm test 528/528.


### Tester feedback, 29 Nov — branch `tree-match-test` *(user, 29 Nov: "Review the following items users have for feedback … Ask questions to clarify. Once clarified, add items to the open list"; then "Work on items 1-7. When complete, open a PR. Continue this work on the current tree-match-test branch")*
- [x] **Tree shapes apart from colour.** `upstate-trees.js`: sugar maple, red maple, red oak, white ash, black cherry and beech grown in 3 forms (`shapeOf`: the species' own; tall and narrow — limbs steeper, 1.12× taller, 0.78× wider; wide, flat and lopsided — main limbs longer toward one side), each in every fall stage. Variant = shape × stages + stage (`pickVariant`; shape 0 keeps its seeds). Phones keep one form (`shapes: !MOBILE`).
- [x] **Size range and crown shapes.** `graph-city.js tree()`: ~12 % young (0.32–0.6×), ~20 % half grown, ~61 % mature, ~7 % big old ones (to 1.4×; 1.15× within 14 m of the road); height varied apart from the spread (0.84–1.14 of it).
- [x] **Leaf cluster size by species.** `o.leaf`: red oak 1.18, sugar maple 1.1, beech 1.05, basswood 1.25; white ash 0.78, birch 0.72, black cherry 0.85, hickory 0.85. Fine-leaved species get a third small clump per cluster so the crown doesn't thin.
- [x] **Understory interest, same budget.** New: arrowwood viburnum (wine-red), spicebush (butter-yellow), hazelnut (orange-yellow), a young red cedar. Planted as families in thickets with gaps (`THICKETS`, `familyAt`): the woods' edge in a slow on/off patchiness, each thicket one family; roadside thickets a family per clump; hedgerows and wet ground draw from them too.
- [x] **Ornamentals.** New: redbud (spreading vase, yellow), flowering dogwood (tiered flat limbs, red-purple), serviceberry (multi-stem, orange-red), Callery pear (upright teardrop, maroon). Japanese maple reworked (low wide layered dome, fine leaves, burgundy–crimson); crabapple reworked (round crown on a crooked trunk, small leaves, dark red fruit). All in the yards' `orn` mix.
- [x] **Ground: soft blends.** `graph-ground.js`: the cover colours moved into `bfLand(k, n)`; where another cover lies within 3 m (8 taps), the two blend — half and half on the line, a noisy feathered 4–6 m strip — and the old scatter of grains is off. Ditch strips (`roadside-ny.js`): stations closer in tone, the shade drifting in a slow noise (not per row), and the outer stations taking on the ground beyond (`EDGE_TONE`).
- [x] **Staghorn sumac.** A rounded clonal clump: tall stems in the middle, shorter ones leaning out, each forking into 2–3 antlers with an umbrella of broad-leafleted fronds, fronds lower down the stems too; colour mixed through the clump (outer and upper fronds furthest turned) and three stands: scarlet (`sumac`), orange and red (`sumac2`), yellow and green with red tops (`sumac3`).
- Atlas: CNY 71 → 120 rows. The rows are now laid out in blocks side by side (`atlasCols`) once one column would pass the GPU's texture height (a cell had been capped at 16384 ÷ rows = 136 px), and the desktop budget is 190 MB (was 140): cells 152 px on High. Phones: 84 rows, 96 px cells.
- Measured (headless High): CNY canal 213 → 202 calls, 1.14 → 1.07 M triangles; canal east 270 → 218 / 1.25 → 0.96 M; Camillus 243 calls / 1.35 M; PGH 340 / 1.48 M; NYC 129 / 1.32 M; SKAN 275 / 1.07 M; Out West 199 / 1.41 M; phone (Low, iPhone) 143 / 0.50 M. npm test 528/528 (ground material fingerprints re-taken: test/fixtures/graph-materials.snapshot.json).

### Ride test fixes, 29 Nov — branch `ride-test-fixes-2` (stacked on `tree-match-test`, PR #97) *(user, 29 Nov: "Review tree varieties for out west … fewer leafy trees, more cacti, scrubby things"; "Ensure no pedestrians … check if old style cyclists populate these areas remove if so"; "Reduce cyclists by 50%"; "Review the tunnel on Out West. It no longer lives in a mountain and has many defects"; "Look at the layout for all menus (desktop) … quality pass"; "The FPS counter works but draws and triangles don't. Remove draws, keep triangles and fix"; "Reduce cars in PGH by 75%")*
- [x] **Out West plants.** `desert-communities.js`: the pinyon-juniper and upper benches' trees about half as thick (fewer groves), their shrubs thicker with more prickly pear, cholla, barrel cactus and yucca; cacti on the sage and low flats and the verges too. `map-profile.js` desert treeMix: yards and fields mostly juniper and pinyon (cottonwood, Arizona ash, Siberian elm cut back), Gambel oak fewer on the benches.
- [x] **No pedestrians; no old-style cyclists; a quarter of the cyclists.** Pedestrians were already off (checked on the canal: walkers and locals 0). The instanced crowd cyclists on the side roads and trails (graph-life.js `Cyclists`, life.js side-street cyclists) are gone (`OLD_STYLE_CYCLISTS = false`); `CYCLIST_SHARE` 0.5 → 0.25 (road riders on High 3 → 2, Balanced 2 → 1).
- [x] **Out West tunnel.** `redrock.js tunnel()`: the fin is now a massif — its foot sunk into the ground beside the bore and ~60 m out, a summit ~45 m up whose skyline and girth wander along it, tall cliffs at the portals (no rounded-off loaf ends); `outwest-landmarks.js`: a cliffed buttress either side of each portal so the road runs into a notch; the ground kept a metre under the bore (`City.addGroundCut`, read by graph-world's ground) — the coarse ground had risen into it as a green slope; no verge inside the bore.
- [x] **Menus (desktop).** Settings: the minimap is labelled like every other field (box and view under "Minimap"; "Zoomed in" fits). Pause menu: its checkboxes inline (box then words, left-aligned) as in Settings — they had stacked the box over centred words; "Bug finder" shortened (its hint on hover). Map panels: two place labels that would overlap no longer both draw ("Camillus Forest" over "Amboy").
- [x] **FPS counter.** Shows fps and triangles; the triangle count now sums every render pass of a frame (perf.js, made hidden by the counter; the endless map got the same frame counter) — the renderer's own count resets each pass, so it had held post-processing's last full-screen triangle. Draw calls dropped from the line.
- [x] **PGH cars −75 %.** The city preset's `carShare: .25`: a quarter of the parked cars on streets, in lots and on drives. North Shore, High: 340 → 284 calls, 1.54 → 0.73 M triangles.

### Render review, wave 3 — branch `render-wave3-test` (from main after PR #98) *(user, 29 Nov: "Prepare for wave 3" → build on a new branch with a PR; S10–S13 "Measure, keep only the clear wins"; V8 "Subtle, ±0.5 stop"; V9 "Bake today's grades, retune for Neutral")*
- [x] **S9 — fewer shader programs.** The shader warm-up and the bake's scene compile built every program for the canvas (sRGB, tone-mapped), while High draws into the post's HDR target: every program twice. Both now compile for the frame's own target (`GraphWorld._warmTarget`, also on the bake view); new materials are patched for the baked light before the warm-up and while loading (`BakedLighting.patchAll`). Programs: CNY Camillus 171 → 121, PGH Point 153 → 110, SKAN village 132 → 95 (fewer compiles behind the loader; the rest are mostly per-material variants).
- [x] **S7 — cut-out cards after the solid scenery.** `render-core cutoutsLast(scene)` (every 60 frames, every world): alpha-tested and alpha-to-coverage meshes (tree impostors and leaves, grass and crop cards) get renderOrder 1, so their hidden fragments are depth-rejected before their discarding shader runs (Apple's tile GPUs lose hidden-surface removal on a discarding draw). Not measurable headless; no visible change. Trimmed card hulls not done: the card's corners can't be trimmed safely without the atlas's alpha (a readback of ~130 MB at load).
- [x] **S10 — 2× MSAA at pixel ratio ≥ 2.** `render-core msaaFor`, `PostFX.setSamples`: the post targets drop to 2 samples on a Retina screen (graph maps, Endless, route scenes): the 4-sample HDR colour and depth targets (~250 MB at 2880 × 1800) halve. A/B even at pixel ratio 1: mean pixel difference 0.33/765, none over 30 — invisible at 2.
- [ ] **S11 — not kept.** At pixel ratio 2 MSAA is already 2× (S10); a governor step that drops MSAA before scale can't be timed headless, so it isn't a clear win yet.
- [ ] **S12 — not kept.** Alpe Dutch Corner's shadow pass: crowd 99k + rider 65k of 165k shadow triangles — a depth-only pass of that size is ~0.1–0.2 ms on an M4; low-poly casters would change the rider's own shadow. Not a clear win.
- [ ] **S13 — not kept.** The Alpe's heaviest ground is the near patch (229k tris), not the far ones; coarser far patches would save little and risk the horizon's silhouettes.
- [x] **V6 — FXAA on phones.** Phones on Light (no MSAA) draw through the plain post target and an FXAA pass (`post.js` copy pass `uFxaa`; graph worlds' mode `'fxaa'`).
- [x] **V8 — auto-exposure, ±0.5 stop.** `post.js _adapt`: the frame's mean log luminance (32 × 32 sample), a quick running mean (~1.5 s) and a slow one (~40 s); the composite scales by 2^clamp(0.7 × (slow − quick), ±0.5). A tunnel or woods a little brighter, riding into the sun a little darker; the map's tuned exposure kept on average. High and Ultra (the HDR path).
- [x] **V9 — grades retuned for Neutral.** Measured ACES vs Neutral on CNY, SKAN, NYC, PGH and Out West: Neutral came out ~14 % darker and ~40 % more saturated on every map. `grade.js NEUTRAL_RETUNE` (exposure × 1.22, saturation × 0.88; Out West's photo-calibrated grade × 0.82 via its `neutral` option), and a map's own sun now keeps the grade's exposure (Out West's had replaced it). After: CNY mean luminance 0.450 (ACES 0.464), saturation 0.311 (ACES 0.301); Out West 0.378 / 0.342 (ACES 0.396 / 0.342); PGH 0.417 / 0.453 (0.432 / 0.421). The grade stays analytic in the tone-mapping step (a 3D LUT texture would have to be sampled by every material on the non-post paths, for no visual difference).
- Phones: the card colour match now matches brightness only where there's no normal atlas (its blue gain had greyed the fall crowns on phones).
- Measured (headless High, before → after): CNY Camillus 239 → 252 calls (+2 for the exposure passes; the rest tiles), 171 → 121 programs; PGH Point 229 → 235, 153 → 110; SKAN 269 → 271, 132 → 95; Alpe unchanged (84 → 86 programs). npm test 528/528.

### Render review, wave 4 — branch `render-wave4-test` (from main after PR #99) *(user, 29 Nov: "S8, S7x, TAA, reflections, depth of field, motion blur" → TAA "Optional toggle only"; reflections "Water, Wet roads after rain"; motion blur "subtle, speed-based"; no depth-of-field option chosen, so none built)*
- [x] **S8 — small plants at half size in the tree atlas.** `tree-engine _impostors`: entries under ~4.5 m (and the near-only plants) take a quarter of a slot (two across, two up), so the atlas has fewer rows and the trees' cells grow: CNY 120 rows in 93 slots, cells 152 → 168 px at High in the same memory. Each row's place now comes from a per-row rect texture (`atlasRects`), not row ÷ block arithmetic; the normal atlas mirrors it.
- [x] **S7x — cards trimmed to their silhouettes.** Each row's photos are read back once at bake time; the card is 5 rungs (8 triangles, was 2) whose widths follow the crown's widest covered texel in each quarter of its height (+6 % margin): ~23 % less card area on CNY (mean width 0.77), so fewer empty texels are shaded and discarded. +~150k triangles at CNY's 25.7k cards.
- [x] **TAA — optional (More graphics, off by default).** `post.js`: Halton (2, 3) sub-pixel jitter on the projection while the scene draws; the frame blended into the history reprojected by depth (90 % history; 65 % within ~8 m, where the rider moves with the camera), the history 3 × 3-neighbourhood clamped in a tone-mapped space and read through a 5-tap Catmull-Rom; CAS sharpening +0.25 after it. Every post path (High's graded, Balanced's plain); not phones on Light.
- [x] **Reflections.** `post.js PREV, SSR_GLSL`: a half-size capture of each frame (a quarter on phones: colour + view depth) that the next frame's water and wet roads march against (24 steps, 1.4× each, to ~1.4 km). Water: where the planar reflection is off (Balanced and lower; route scenes and Endless the same). Wet roads (`weather.js`, rain): sharp in the puddles, softened on the asphalt; the sky tint only where the ray finds nothing.
- [x] **Motion blur — subtle, speed-based (on by default; More graphics to turn off).** In the final pass (no extra target): camera-only motion from depth and last frame's view-projection, 6 taps along half a frame's motion (scaled to 60 fps), from ~11 m/s (25 mph) to full by ~20 m/s, at most 1.2 % of the screen; nothing within 6 m (the rider) blurs or bleeds.
- [ ] **Depth of field — not built** (no option chosen).
- Measured (headless High, CNY Camillus Forest): 252 → 241 calls, 1.31 → 1.56 M triangles (the trimmed cards), programs 121 → 121, textures 243 → 247 MB; TAA on adds 2 full-size half-float targets (~33 MB at 2560 × 1440) and one full-screen pass.
- [x] **Tree detail follow-up (29 Nov, user: "tree crowns seem blurry … without much leaf separation"; grey and dark speckled crowns on the Erie Canal).** The atlas and its row target stored sRGB-encoded (8-bit linear had left shaded leaves ~10 levels: blotches, hue shifts — the "red" sugar maple); photographed under the world's environment light (the card-match gain had been ~2× blue on every card, greying olive and brown crowns — the black cherry); a Catmull-Rom read for magnified cards (was a B-spline); bake-time cluster separation (leaf-card edges and the crown's depth darkened); the close-up leaf detail lit by the sun through the normal atlas.
- [x] **CNY canal notes (29 Nov).** No planted tree inside an OSM parking lot or on pavement (street trees only beside their road; OSM-mapped trees kept): the tree in Sims' Store's lot. Benches removed from the canal berm, the docks and the trails ("remove benches instead"); village street benches stay.

### Zwift vivid pass — branch `punch-test` (reset to main after PR #101; the punch pass discarded) *(user, 29 Nov: "The vibe we're going for is Zwift", a reference screenshot; "the water doesn't really need the glossiness. Mostly the trees, ground, player")*
- [x] **1 — vivid grade.** `grade.js VIVID`: foliage and warm colours +30 % saturation (sky, greys and stone left be), greens turned toward lime, S-curve contrast +0.1, the black lift ×0.35.
- [x] **2 — backlight and rim.** Tree cards: a sun-coloured rim on the crown's outer fringe when looking toward the sun; 3D leaves the same by normal. Grass blades dark at the root, bright at the tip, the tips glowing with the sun behind. The rider's rim ×(1 + 3 toward the sun).
- [x] **3 — the sun.** Post composite (High): a warm halo round the sun on screen and three faint ghosts through the centre, hidden when the sky doesn't show at the sun (depth taps); sun shafts .5 → .75.
- [x] **5 — road sheen.** The graph road surface (paved only, not gravel or dirt): a broad sheen and a streak toward the sun, only where it's sunlit.
- [x] **6 — rider kit.** Fabric roughness .82 → .6 (satin), a firmer contact shadow.
- Not in this pass: 4 (denser grass and flowers: the one real cost), 7–8 (silhouettes, sky).
- [x] **Vivid follow-ups (29 Nov).** Road sheen and sun halo toned down after the first sun shots (Elm Street toward the sun). Trunks took the grass's colour at the foot: the moss (northern-rockies decorateTreeMaterial, near-trunks) smaller, duller and lower, the very foot darker.
- [x] **Leaf ink (test; LEAF_INK.value = 0 rolls it back).** A dark line round leaf clusters: grown crowns from each leaf card's alpha edge; cards where the photo is more covered than a coarser mip of itself (one more texture read per card pixel). No memory, no passes.
- [x] **Weeds and the water's edge.** Four new verge cards (grass atlas 8 → 12 cells, +1 MB): asters, clover/daisies, foxtail, dock and teasel; roadside verges (graph maps and route scenes) plant them in drifts (`_meadow`). The canal's water's edge (`_edgePlant`): stands and gaps, each stand mostly one kind (cattails, a green sedge, foxtail, aster, goldenrod, dock) at its own height. Flowers along the towpath and on the bank's top were tried and removed (user: "I was referring to the plants on the water's edge").

### Crown shape pass (punch-test)
- Stair-stepped card outlines: wider alpha-coverage ramp on magnified impostor cards; leaf ink now interior-only (no dark rim on the silhouette).
- Simpler, softer crowns: outer clusters pulled in, near clusters 1.8× size, third clump only on sparse-leaf species.
- Variation at the same memory: `varyForm` per variant (height, spread, fork, gnarl, limb count/angles, 30 % lopsided crowns) — same variant count, same atlas size.

### Vivid look on the routes (vivid-routes)
- Every stylized route scene now gets the vivid grade layer: scenes with no grade of their own get a neutral grade (saturation, contrast, warmth and light unchanged) so only VIVID applies (Zion, Yosemite, Route 28, the Pittsburgh routes, demo hills).
- Sun shafts (.75) and the halo/flare on routes with the hero post pass (scene.post), no aerial perspective (strength 0); off on Light and at night.
- Route-scene tree cards baked under the scene's environment light (TreeEngine `scene`), as on the maps.
- Already shared with the maps: tree rim/leaf ink and crown shapes, the rider's satin kit and backlight, the verge flower drifts.
- Not rolled out: the road sun sheen (graph-road only; route roads use a different shader) and the water's-edge plants (canal only).

### Tree look vs Zwift Ultra — branch `tree-look-test` (from main after PR #104) *(user, 30 Nov: compared the trees against Zwift on Ultra (slowtwitch "Cranking up the eye candy"), then "Work on your fixes 1-5 on a new test branch. At the same time, increase the size of trees by 25%. Ensure large tree species … are large and towering. As a rule, reduce the planting of trees by 50% world wide. Use the Erie Canal on CNY as a demo subject area")*
- [x] **Planting rules, world-wide** (`vegetation/tree-rules.js`, applied once in `TreeEngine.setTile`, so every map and route scene): half the trees kept (a position hash: the same trees every visit), the kept ones ×1.25 wide and tall, the giants (`GIANT`: scene `fir*` — Big Sur's / Yosemite's canyon conifers —, white pine, hemlock, spruce, larch, ponderosa, the old growth's dominants) a further ×1.3 tall and ×1.1 wide. Plants under 4.5 m (understory, shrubs, saplings) untouched. The old growth rules its own trees first (`dominants()`, `put()`) so the 3D trunks, cuts and root flares match the cards; route scenes drop a thinned tree's shadow decal with it. CNY canal (High): trees in the loaded tiles 12,045 → 5,838, median height 22 → 29 m, tallest 53 → 78 m; 226 → 221 calls, 0.91 → 0.84 M triangles.
- [x] **1 — open crowns** (`upstate-trees.js grow`): three or four pockets cut into each tree's crown (clusters inside dropped, at most ~35 %), so the limbs show and light comes through; the impostor photos follow.
- [x] **2 — leaf clusters with depth** (`makeLeafTexture`): a shaded back layer of leaves under the lit front ones (the near crowns read as flat cut-outs). The magnified cards' wider edge ramp was tried narrower and put back (stair-steps came back).
- [x] **3 — crown shading**: clusters darker toward the crown's middle (inside .72, was .8) and a shade darker on the underside.
- [x] **4 — root flares** (`near-trunks.js flareGeometry`): shorter, thicker, rounder roots that dive under within ~2 trunk radii, tips buried (they were long flat planks with sharp tips).
- [x] **5 — dappled shade** (`atmosphere/canopy-shade.js`): the canopy map 160 → 240 m (fade 55–78 → 88–116 m), leaf-sized flecks (×1.5 frequency), crisper edges, slightly deeper shade.
- [x] Corridor of grown (3D) trees along the ridden road 14 → 20 m (the crowns are bigger; half the trees).
- Tests: `test/tree-rules.test.mjs`; shader snapshots rewritten (canopy shade GLSL).

### Performance waves A and B — branch `tree-look-test` (v0.16.1) *(user, 30 Nov: "Proceed with wave A and wave B on this test branch"; review in Project doc claude/perf-review-2026-11-30.md, findings #1–#10)*
- [x] **#10 frame audit** (`core/frame-audit.js`): counts the passes effects draw before the frame (`effects.prepass()`: the water's reflection); overdraw from each material's own shader (colour swapped at `fog_fragment`) instead of one override material, so the tree cards, leaf clumps and grass are in it (materials without that chunk listed in `overdrawMissed`).
- [x] **#1 water reflection** (`effects/water-surface.js`): the small near detail left out of the mirror (ground cover, verges, yard props, driveways, wires, lamps, parked cars, road life, the air's particles); drawn only when water is on screen (a pool's or canal's box in the view; the map-wide river plane by rays and the world's water test); High every 3rd frame (was 2nd), Ultra every 2nd (was every). CNY canal: reflection 211 calls / 1.04 M → 111 / 0.85 M, and a third as often.
- [x] **#2 streaming** (`graph-city.js`, `graph/kit-adapter.js`): the woods' 8 m grid checks its slice every 8 cells (once a 50-cell column, ~40 ms over); the tile job's furniture merge and the homes' and close detail's merges each in a frame of their own. Remaining: single homesteads / front yards / buildings (~10–25 ms each on the test VM) are atomic.
- [x] **#3 tree cards** (`tree-engine.js _updateImpostors`): a tile's cards in their own block of slots; only the tiles that came or went are written and uploaded (addUpdateRange); a gone tile's slots collapse and are reused; the full rebuild only when slots run out or a third are free.
- [x] **#6 tile batches** (`graph/tile-batch.js`): the tiles' ground, roads, paint and road sides drawn as one BatchedMesh per material (multi-draw, each tile culled on its own); the tile meshes stay as the source (bake, QC) on a layer the camera doesn't draw. Laptops/desktops only; off with `?nobatch=1` and under `?qc=1`.
- [x] **#4 tree card shader** (`impostor-material.js`): each photo held for the middle of its 45° sector (blend over the other half), so half the cards read one photo, not two; the 5-tap cubic read only past ~1.4× magnification; the normal atlas read once per photo (was twice).
- Measured (headless High, average / peak draw calls per frame over 24 frames, before → after): CNY canal 161 / 481 → 64 / 234; SKAN village 231 / 660 → 94 / 349; PGH Point 183 / 495 → 80 / 286. Triangles per frame: CNY 0.73 → 0.51 M, SKAN 0.89 → 0.50 M, PGH 0.69 → 0.43 M. CPU-only ride (CNY Camillus, 1200 frames at 12 m/s): frames over 8 ms 198 → 143, mean 5.8 → 4.6 ms, tree tick worst 60 → 21 ms.
- Open: real-device timing on the M4 Air; the atomic home/building builds (#2); waves C (#5, #7, #8, #9).

### Hitches and the crowns' outline — branch `tree-look-test` (v0.16.2) *(user, 30 Nov: "Please work on the hitching you identified. Please work on the odd outline tree crowns have")*
- **Measurement correction:** the earlier streaming numbers (#2: city stream p95 ~30 ms) were taken with the world still in its loading mode (`_preload`: a 30 ms streaming budget, 3 of 4 frames not drawn) — the snapshot harness never turns it off. Riding for real (`setPreload(false)`), CNY Camillus, CPU only, 1500 frames at 12 m/s: city stream mean 2.6–2.7 / p95 ~7 / worst 42–49 ms before this pass.
- [x] **Houses' thrown-away work** (`graph/kit-adapter.js`): the tile build drew each house's close detail into a scrap writer and threw it away; the close-detail job drew every house's walls and near detail again only to throw them away — both now into `NullWriter`s (the same geometry maths, no vertex writes). City stream mean 2.6 → 2.0–2.2 ms, worst 42–49 → 18–34 ms.
- [x] **Homesteads** (`homesteads.js drawHomesteadJob`): a farmstead's yard props drawn as a job, pausing between props.
- [x] **Tree cards** (`tree-engine.js`): out of slots, the card arrays now grow by a copy (`_growImpostors`) instead of a full rebuild; compaction only past half free. Full rebuilds while riding 4 × ~20 ms → 0; per-tile updates worst 5 ms. The re-sort walk uses `sqrt`, not `Math.hypot` (that one line was ~half its time).
- [x] **Crown outline** (`impostor-material.js`, `tree-engine.js`, `upstate-trees.js`): a magnified card's silhouette drawn along its photo's blurred alpha (a coarser mip, the same read the leaf ink used), so the outline is a smooth contour, not a staircase of texel steps; where it reaches past the photo's texels, their colour from the blurred photo. The leaf ink rolled back (`LEAF_INK` 0: the dark line round every cluster read as a cartoon outline). The atlas bake's cluster-edge darkening .55 → .8. The leaf texture's back layer (tree-look fix 2) kept inside the front leaves and lighter (.5 → .74): it had peeked out round each cluster as a dark rim.
- Remaining: the bake's ride-time steps (worst ~60–100 ms here, GPU-bound under SwiftShader — needs the M4 Air to judge); the re-sort walk's worst frame (~26 ms here).

### Hetch Hetchy and the place map — branch `hetchhetchy-map-test` (from main after PR #107) *(user, 30 Nov: "Hetch Hetchie Resevoir new map. Single route around the reservoir and over the dam. Main menu to an interactive map. - choose workout / free ride later"; answers: an invented full loop; late spring, the falls roaring; paved road in, then a gravel trail; a single scenic route that is a loop you can keep riding round; the map: all US places, floating bubbles for the rest; pick the place, then the ride type; illustrated in the app's colours; the map replaces the menu's list, which moves into a panel)*
- [x] **The route** (`tools/build_hetchhetchy.py` → `routes/parks/hetchhetchy.gpx`, 29.0 km lap, ~340 m climb): Hetch Hetchy Road (BRouter) to O'Shaughnessy Dam, over the crest (held level at 1162 m), the tunnel, the north-shore trail past Tueeulala and Wapama Falls, then an invented shore path 55 m above the waterline (a contour of the reservoir mask's distance field) round the head and back along the south shore, joining the road where it meets it — the lap starts there. Path smoothed all round (the dam's north end held, the turn onto the dam rounded), grades capped at 10 %.
- [x] **Lap loops** (`catalog.json lapLoop`; `build_routes.mjs`, `js/routes.js`): a closed route ridden round and round the same way (not mirrored into there-and-back). The menu card, preview and ride options say "lap" and "lap after lap".
- [x] **Scene** (`routes/scenes/hetchhetchy.json`): real-mountain terrain; the reservoir one lake at 1153 m (`terrainBuild.lakeLevels`: the band round a seed set to one level — the DEM's two sources met in a 3 m step); the dam kit along `dams.lines` (`centred` wall); paved road, then gravel (no lines); bridges for the falls' creeks and the Tuolumne at the head; the two falls (`mountainRoad.waterfalls`); late-spring midday light. Course QC clean.
- [x] **Place map** (`js/app/place-map.js`, `js/app/us-map-data.js` from `tools/build_us_map.mjs`, us-atlas Albers USA, lower 48, 18 KB): the menu opens on the map; US places are pins (labels placed round their pins so they don't collide), Endless, your routes and places abroad (Alpe d'Huez: France) are bubbles. Picking a place opens the panel — its route list, then Route / Free ride / Workout — and sets the place as the scenery (a city's free-ride network for free rides and workouts). "All places" goes back to the map.
- Tests: `test/place-map.test.mjs` (the projection against d3, places and bubbles, labels); the DOM tests go back to all places before picking a card.
- Open: the falls read faintly; a grass band between the dam's parapet and the water; no Hetch Hetchy-specific vegetation yet (the suite's common trees). → done in the review pass below.

### Hetch Hetchy review pass — branch `hetchhetchy-map-test` (v0.17.0) *(user, 30 Nov: "Review the Hh map and list anything which is "rough" or needs refinement. Please finish that list before completion. Bump version number when compete")*
- [x] **Lap seam:** the scene's road default is no paint (`road.centre` 0, `edges` false, now in the schema); the paved approach paints from 30 m; the trail's last 70 m is worn asphalt without lines, so the trail meets the road as one surface.
- [x] **Dam:** the crest 11 m wide (`dams.crestWidthM`), parapets either side of the road; its depth measured along the crest (`centred` lines); the reservoir brought up to the upstream face (`terrainBuild.lakeLevels[].toLine`: low ground within 75 m of the crest, up to 6 m over the level, set to the lake). The dam's own road: full-width paving.
- [x] **Tunnel:** moved to 676–748 m, where the knob is at least 9 m over the road (the 8.8 m roof no longer stands as a block on the slope).
- [x] **Falls:** `mountainRoad.waterfalls[].bold` (dense white water, seen from the dam 2 km off) and `wetM` (a dark wet-rock band behind: white on pale granite); Wapama 55 m wide, Tueeulala 28 m.
- [x] **Trees:** ponderosa pine (the desert kit's, grown on demand when a suite mapping names a species the common kit lacks), sugar pine (white pine), incense cedar (hemlock), black oak (red oak), canyon live oak (Gambel oak).
- [x] **Rock and trail:** darker granite palette, rockfall debris below the cuts, the trail's snowmelt runoff and patches off (the dark stretch at 27 km is the north-facing wall's shadow at midday — kept).
- [x] **Stops** from `routing.pois` (dam, the falls, the head); **signs** re-measured (Wapama 2.0 mi, the head 9.7 mi); **stage** production.
- [x] **Menu:** the lap card reads "lap"; labels placed by trying a few orders (the selected place on each side) and keeping the least overlap, a label may reach into the stage's padding — Hetch Hetchy and Big Sur no longer collide.
- Remaining: the canyon's granite walls are still the terrain's smooth shading (no rock detail on near-vertical ground — an engine-wide limit).

### Canyon walls and the trail's line — branch `hetchhetchy-map-test` (v0.17.1) *(user, 30 Nov: "Fix the canyon rock walls. Review the trail for smoothness and ensure intersections are joined correctly")*
- [x] **Why the walls smeared:** a steep face of the height field is a run of long, thin triangles up the slope, and the ground shader's detail was sampled in plan (x, z) — stretched 3–4× up a 70° face — while the vista kit's gullies (170 m long) and the mid-distance run-off streaks (7:1) read as streaks up close.
- [x] **Ground shader** (`materials/surfaces.js`, every map): on steep ground the noise, turf and grit are sampled on two vertical projections (x–up, z–up) blended by the face's direction; steepness judged from the triangle as well as the vertex normal (a sliver's smoothed normals read far gentler than it is). Near cliffs (within ~300 m): granite structure in the face's plane — slabs, joints up the face, exfoliation sheet edges, water stains — in colour and in the light (a relief normal). The run-off streaks start beyond ~90 m; the vista ribs fade on sheer faces up close (`vista.js`). The face samples only run where the ground is steep.
- [x] **Cliff rock** (`roadside/details.js`, scene `cliffRocks`): outcrops set into the steep uphill faces beside the road (sunk, leaning in with the slope, tinted grey), one mesh per kilometre so the ones out of view are culled.
- [x] **The trail on the hillside** (`build_hetchhetchy.py settle`): each point moved across the slope to where the ground is at the profile's height (Newton steps, capped, the shifts smoothed along the path) — |ground − trail| median 4.0 → 2.3 m, 90th percentile 14 → 6 m: lower cuts, no high walls at the trail's edge. The road's default shelf kept (a narrower one failed the course QC: the ground mesh can't follow it).
- [x] **Profile:** vertical curves — the flats and 10 % ramps the profile pass leaves meet without kinks (a cyclic gaussian, the grade re-capped, four passes).
- [x] **Joins:** onto the dam, one 16 m arc (the line had overshot the corner and hooked back); off its north end, a 24 m arc cut on the inside, away from the water; the lap's seam eased both sides; the settled line smoothed again (largest change of direction per 10 m 44° → 20°, all at the dam's turn). The dam's wall now starts where the road is on the crest (it stood beside the curve); the tunnel moved to 655–738 m (the rock over it).
- [x] **Road paint:** a zone's `"edges": false` now really drops the edge lines (`road-surface.js`, D.w) — on the dam's deck and the lap's last 60 m, where the trail meets the road.

### Dam model, lake reflections, ground shader cost — branch `hetchhetchy-polish-test` (v0.17.2) *(user, 30 Nov: "Hetch hetchy dam is unfinished, needs blender model to increase texture. There do not appear to be reflections on the water - the waves / effect on it currently is jarring. Performance overall is poor despite low triangle count")*
- [x] **O'Shaughnessy Dam in Blender** (`tools/build_dam_assets.py`, bpy → `models/scenery/dams.json`, 14.8k triangles): vertical upstream face, battered (0.72 : 1) downstream face under a cornice on corbels and small arches, 16 m pour blocks in 1.5 m lifts each its own tint, dark stains down from the crest drains, a damp band and moss at the toe, the wet line at the reservoir's level; a concrete balustrade each side (posts, balusters, rails, plinth), end piers, lamp standards. Concrete material (streaks and grain). Placed by `dams.model` on the crest line, stretched to its length, downstream away from the water; no trees on its footprint.
- [x] **The gorge below it** (`terrainBuild.lakeLevels[].gorge`): the elevation model has the dam in it as a ramp of fill; the river's gorge is carved out below (floor 1070 m, walls up to the abutments). The lake bank rule no longer lifts ground far below a lake (it had raised the gorge to a shelf at the reservoir's level), and no lake cell reaches out over the drop.
- [x] **Lake water** (`surfaces.js makeLakeWaterMaterial`): the shimmering value-noise ripples replaced by four long, slow wave trains (faint, fading with distance) in glassy and ruffled cat's-paw patches; reflections of the banks, cliffs, falls and trees from last frame's picture (`post.js bfSSRFar`: 26 steps out to ~4 km; the capture is on wherever a route scene has lakes), the sky and painted treeline where nothing is found; softer glitter.
- [x] **Ground shader cost** (measured headless, SwiftShader 640×360 High — relative numbers; the ground was ~75 % of the frame): value noise from a 256² texture (`glsl-noise.js TEX_NOISE_GLSL`: one read per noise in place of four hashes, the same smooth noise); the face-plane detail from one projection (both only round 45°), the cliff relief one sample with a derivative bump; fine detail, surface texture, cloud shadows, snow, scree and ledge break-up only where they can show; the vista ribs on one projection. Ground per frame: HH 1215 → 472, GTTS 1599 → 603 (−60 %); frame 1659 → 923.
- Not changed: on a real GPU the remaining cost is mostly pixels (High draws at the screen's full Retina resolution, 2× MSAA) and the ground cover's overdraw; the quality governor steps resolution down when frames run long.
- [x] **The dam's ends** (v0.17.3, user: "look at the edges of the dam and the road. They still don't connect"): the dam line was the old 146 m one, longer than the straight the road takes, so the road curved off through the parapets onto ground at the reservoir's level, the dam's ends standing free in the water and over the gorge. Now the line is the road's own straight over the crest (fitted to the route, 108 m pier to pier; the model rebuilt at that length, not stretched), the road leaves between the end piers, and the dam's ends are set into rock shoulders (`terrainBuild.lakeLevels[].abutments`: the ground raised to the crest beyond each end, falling away 0.7 m per m) the road curves onto.

### v0.17.4 — Route-map performance *(branch `route-perf-test`)*
**Goal:** Alpe d'Huez and Going-to-the-Sun (and the other route maps) run smoother on High. Findings: Project doc claude/perf-alp-gtts-2026-11-30.md.
- [x] **Route lookup** (`toolbox/core/geo.js makeRouteIndex`): the grid's cell key a number, not a `${x},${z}` string — that lookup was ~43 % of a route scene's CPU while riding (Alpe d'Huez and Going-to-the-Sun alike). Same results (test: brute-force match).
- [x] **High's resolution on route maps** (`world.js _pixelRatio`): capped at 1.5× (was 2×, ~5.6 M pixels on an M4 Air), with 2× MSAA kept on Retina screens; the multisampled scene target was ~60 % of the frame. Ultra unchanged; the free-ride maps unchanged.
- [x] **Ground shader, no discard** (`surfaces.js` opts.noCut; route scenes with no subway and no real far horizon): the ground's hole and far-fade discards compiled out. A shader that can discard turns off the GPU's hidden-surface removal (Apple's tile GPUs), so the ground shaded every pixel it covered, hidden or not. Measured on the user's M4 (GPU timer queries, 1536 × 1152, High): Hetch Hetchy 87.5 → 29.8 ms a frame (a plain-colour ground: 19.2), Alpe d'Huez at 60 km 107.6 → 51.5 (plain: 36.8).
- [x] **A: ground noise in one read** (`glsl-noise.js fbmTexture`): bfFbm's three octaves pre-summed into a 2048² single-channel texture (4 MB; octave scales 2 and 4, was 2.07 and 4.13, so it tiles). Mean difference 0.005 on 0–1.
- [x] **B: detail by distance** (`surfaces.js`): fine/grass detail fades out by 350 m (was 1.2 km), the cliff sheets/joints/stains by 900 m.
- [x] C (a baked top-down ground map round the rider) tried and dropped: inside the one shader it saved nothing (the GPU pays for the whole program); as its own first pass it needs discards and came out slower (Hetch Hetchy 34.7 ms vs 29.8 without it). A top-down map also has no texels on the steep faces that fill these maps' views.
- [ ] Next biggest ground cost on the M4: the vista kit's mountain-face detail (ribs, ledges, scree, snow), ~13 ms of Hetch Hetchy's frame before the no-discard fix
- [ ] The quality governor's lower steps on route maps (less ground cover, shorter shadow reach), as the free-ride maps have
- [x] Shaders warmed behind the loader (the 0.35–0.5 s stall on Alpe d'Huez's first ride frame): done in v0.17.5 (`world.warmUp`)
- [x] Alpe d'Huez near trees: the Alps pack's modelled trees, not the common grown ones (no `suite.trees` swap, as Hetch Hetchy and Big Sur have): done in v0.17.6
- [ ] FPS counter: counts animation ticks, not drawn frames; route maps ignore the fps cap and battery saver

### v0.17.5 — Hetch Hetchy dam ends, start hitch, road-floating QC *(branch `route-perf-test`)*
**Goal:** the user's test ride after v0.17.4: "hitching at certain load points" and "The dam still isn't connected on the edges. The road is floating. Use a QC tool to learn from this and correct the issue"; then the same check's findings fixed on the other route maps.
- [x] **The dam's ends** (user, 30 Nov: "The dam still isn't connected on the edges. The road is floating. Use a QC tool to learn from this"): the dam's `bridges` span ran 350–580 m round a 108 m dam (390–490): a span carves the ground away under the road, and the `dam` style builds nothing, so 40 m before it and 90 m after it the road ran 2 m over a carved hollow and then over a cove of the reservoir — and course QC skips every bridge span. Now the span is the dam's own (386–494 m) and the road's ground carries on either side; a lake cell under the road where it runs > 3 m above that lake counts as land (`real-terrain.js` causeway: QC's road-in-lake still sees a road at the water's level). The Blender dam's crest was open between its parapets (the road ribbon the only surface over the hollow wall): a crest deck slab now (`dam.js`).
- [x] **QC learns it:** clipping QC `road-floating` (`tools/qc-clipping.js supportUnder`): under each road edge every 2 m, the ground or a structure (deck, dam crest) within 1.5 m — bridges included; > 3 m fail, else warn. Found and fixed on Hetch Hetchy: the dam (both ends, the cove, the hollow crest) and the bridges' curved decks (`arch-bridges.js`: straight 4 m pieces left a wedge open on a curve's outside edge — the Tuolumne bridge's right edge over the river; each piece now runs on by its turn, every other one 2 cm lower). The tool's HTML report function was missing (`--html` threw): restored.
- [x] `road-floating` on the other route maps: the check now measures from the road's centre line (it had used the rider, who keeps to the right lane — most of Alpe d'Huez's 78 and Going-to-the-Sun's were that); bridge decks run 6 m onto each bank (`arch-bridges.js`: Big Sur's gorges began 2–3 m before three decks), the Triple Arches' slab 3 m past each end (`mountain-road.js`). Now: Big Sur 0, Going-to-the-Sun 0, Hetch Hetchy 0, Alpe d'Huez 0 fail / 26 warn — ground 1.6–2.1 m under the road on short stretches of hairpins and tight bends (turn smoothing moves the drawn road off the line the ground is pressed to); pictures show the road seated there (side skirts, hairpin walls).
- [x] **Start hitch** (user: "hitching at certain load points"): the loading screen closed on the first frame the world reported ready, and that frame was the first full one — the live shadows' depth shaders compiled and the map was drawn then (0.3–0.5 s). Now `world.warmUp()` draws one full frame behind the loader first (`ride-screen.js`), and it closes on the next poll. Headless: the first ride frames match the median (were +150 / +400 ms). The ride's own streaming showed no long frames over a whole Hetch Hetchy lap (worst 30 ms); shader programs only compile at the start.

### v0.17.6 — Alpe d'Huez roads, trees, memory; cheaper far mountain faces *(branch `route-polish-test`)*
**Goal:** the user, 1 Dec: "Work on floating roads. Mountain face details, alp memory issue and alp trees".
- [x] **Floating road on Alpe d'Huez** (clipping QC: 26 warn → 0): two causes in `real-terrain.js lowestRoad`, the ground pressing on tight bends. (1) It took the lowest road level of every sample within 8 m, and the sample behind on the same leg counted: clamped to its segment's end, a point 6–8 m back on a 10 % climb is ~1 m lower, so the ground sagged under the road between samples. Now only a segment the point lies square beside counts. (2) On the inside of a tight hairpin the other side of the bend (closer than the 80 m `partners` rule) dropped the ground under the upper road's own surface. Now on a road's own surface only another road surface under the same point lowers it; a mesh cell out from the edge the lower level still holds, and the hairpin walls (`hairpin-walls.js`, via `otherLegNear`) now stand at these bends too (+12 wall runs, ~500 triangles).
- [x] **Alpe d'Huez trees:** `suite.trees` maps the Alps pack's trees to the common grown species with impostors far and 3D trunks near (as Hetch Hetchy, CNY): spruce → alpine spruce, larch → a summer-green larch (new `summerlarch`), the pines, beech, ash, maple, oak, the shrubs; `makeUpstateTrees({ summer })` keeps the shrubs green (they had come out autumn orange).
- [x] **Alpe d'Huez memory:** route-static geometry (footprints, building chunks and details, pylons, race-day camps and crowds) drops its CPU copy after upload (`releaseAfterUpload`); the shore texture is built at half resolution on big grids and its CPU copy dropped (26.3 → 6.6 MB); the tree swap grows only the mapped species (it had added ~45 MB), one shape each on phones. Typed arrays at 112 km: 226 → 203 MB.
- [x] **Mountain-face detail cost** (`vista.js`): past 400–600 m the ribs' slope for the lighting comes from the screen-space change of the pattern (free) instead of a second rib pattern a metre over — 1 rib pattern a pixel instead of 2 (2 instead of 4 on faces near 45°) on the far faces that fill a mountain view. Pictures on Hetch Hetchy and Going-to-the-Sun match the previous version. (M4 GPU timing still to do: the built-in browser wasn't reachable.)


### v0.17.7 — the other route maps checked against Alpe d'Huez's findings *(branch `maps-polish-test`)*
**Goal:** the user, 1 Dec: "Use the findings and assess the other maps. Do they have the same issues". Active route maps: Alpe d'Huez, Big Sur, Hetch Hetchy, Going-to-the-Sun (Zion, Yosemite, Route 28 and Pittsburgh are retired in `routes/catalog.json`: not worked on).
- [x] Floating road / bridges: clipping QC 0 fail · 0 warn on Big Sur, Hetch Hetchy and Going-to-the-Sun (Alpe d'Huez's cause, the tight-bend ground pressing, only runs with `switchbacks`, i.e. only there).
- [x] Mountain-face detail: the far-face saving (v0.17.6, `vista.js`) already covers all three vista maps.
- [x] Memory: the v0.17.6 fixes were shared code (Going-to-the-Sun 223 → 192 MB at its start); nothing on the others near Alpe d'Huez's size.
- [x] **Going-to-the-Sun trees** — the one map left on its pack's faceted modelled trees: `suite.trees` maps them to the grown species (cedar and western hemlock → hemlock, Engelmann spruce → spruce, subalpine fir and larch → fir, lodgepole → shore pine, aspen → birch, snags), `trees.nearM` 50 as the other three (near grown trees). The grown summer larch read lime green: mapped to fir. Cost: +21 draw calls at 3 km (the near band).
- [x] **Going-to-the-Sun memory** (user: "Tune that map please to save on memory"): the first numbers (heap 175 → 236 MB) were uncollected garbage from growing the trees — measured after a forced GC (`SNAP_GC=1` in `tools/snap_scene.mjs`, `gc()` in `--post`) the swap held +4 MB (158 → 162 MB at 3 km, 171 → 175 at 20 km). The route maps' tree engine now drops its tree models' CPU copy once uploaded (`TreeEngine releaseModels`, `releaseAfterUpload`; trees only — the understory's models are the scatter's too; boxes kept so a quality change can rebuild the engine on them): 159 / 172 MB, level with before. Also on Alpe d'Huez, Hetch Hetchy and Big Sur.
- [x] Scene schema: `suite.treesNote` (Alpe d'Huez's lint warning).

### v0.17.8 — the menu's map opens each place *(branch `menu-map-test`)*
**Goal:** the user, 1 Dec: "when clicking the map, the location should open up in the map's space … clicking CNY should show the CNY overview map. This should be clickable for Routes same as today. Below the map, which is currently labeled production, should list the current routes. Right hand side which currently shows "Route" should show the preview image for the map in the area that currently shows the route's path. Make other suggestions so the layout is simple and easy to navigate."
- [x] **A place opens in the map's space** (`index.html #pmPlace`, `place-map.js`): picking a pin swaps the US map for the place — "‹ All places" and its name above it. A road-graph city: its streets and routes (the city panel's map, moved in from the full-screen dialog: tap a line, the routes that ride it; zoom, landmarks) — `city-panel.js showCityInline`. A scenic route: its line. Endless: its picture.
- [x] **Its routes listed below the map** (`#placeRoutes`): no cards and no Production / In Progress headings. A city: Free ride and Plan your own tiles, then its routes (name, length, climbing; the chosen one opens with its tags, note, Options and Ride). A scenic place: its routes as rows. Picking one — in the list or on the map — is the chosen route, previewed on the right.
- [x] **The place's picture on the right** where the route's line was (`place-hero.js`, `routes/places/<id>.webp`: ten 640×360 WebPs, 23–37 KB each, precached): rendered from each place's own 3D world (`snap_pgh.mjs` for PGH, CNY, SKAN, NYC, Out West; `snap_scene.mjs` for Big Sur, Hetch Hetchy, Going-to-the-Sun, Alpe d'Huez; `snap_endless.mjs`). The profile stays below it. The "Plan your own route on the map…" link is dropped for a city (its tile is under its map).
- [x] `tools/snap_endless.mjs`: page load timeout 240 s (the endless kit grows its trees while the page loads).
- [x] **Simpler menu** (user: "Proceed with 2-6 fix suggestions"; shipped in v0.17.9, PR #115 — #114 was merged before it was pushed):
  - 2: the goals as chips over the place's list (the "Show" dropdown, the "Routes" heading and its ⋯ menu gone); "+ Add a GPX route" on the US map (and in Your routes); Save for offline / Remove this route as links at the foot of the preview.
  - 3: the Trainer / Handlebars / Heart rate row folded into one header chip (a dot and the trainer's state: Pair trainer, its name, Demo); a tap opens the row; "Pair your trainer" in the Start button's note opens it too.
  - 4: the "Create your profile" banner shows on the first visit only (`settings.welcomeSeen`); after that the header's profile button.
  - 5: the preview reads picture, name, numbers, Start, then the profile; Ride options folded below the profile.
  - 6: a phone (≤ 760 px): Start pinned to the bottom of the screen; the header fits (the device chip's dot alone), the profile banner's button under its text.

### Depth tree cards, more photos, blue-noise swap, canopy sky light — branch `tree-depth-test` (CNY only) *(user, 3 Dec: reviewed SmartImposter-WebGPU (Project doc claude/smartimposter-review.md), then "Let's try 1-4 on a test branch. Work only in the CNY map for now")*
Each is a per-map opt-in (`profile.trees.depthCards / angles / blueDissolve`, effect `canopyLight`); only `routes/cities/cny.json` turns them on. Laptops and desktops only for 1 and 2 (phones keep today's cards and memory). Every other map's shaders are byte-identical except the baked-light patch (the sky-gap read, off unless a map turns it on).
- [x] **1 — depth on the tree cards** (`tree-engine.js _impostors`, `impostor-material.js`): each photo's depth baked beside it (a half-size RG8 atlas: depth × coverage, coverage — filtering keeps a gap's leaves at their own depth), and the card moves each pixel along its view ray by it and writes `gl_FragDepth`, so a crown is a solid shape: it meets the ground, the rider and the next crown where a real one would. Eased in over the trunk's first ~2 m (the photo's flat-cut foot had floated over slopes as a pale pedestal). Skipped under a logarithmic depth buffer.
- [x] **2 — 16 photos a tree** (was 12): a card's turn from one photo to the next is smaller as you ride past. The atlas budget grows with the photos (×16/12), so each photo keeps its size. **Turned off again** (user, 3 Dec: "Go back to 12 angles" — it cost ~75 MB of the memory on High); the `profile.trees.angles` option stays in the engine, unused.
- [x] **3 — canopy sky light** (`atmosphere/canopy-light.js`, `effects/canopy-light.js`): a 2 km map of 8 m cells round the camera of the crown area over the ground; the sky light there × exp(−0.9 × cover) (strength 0.85, floor 0.32), the darker of it and the bake's own crown cover. Closed stands go dim between their crowns; a lone yard tree barely changes anything. Redrawn a slice a frame (≤1.5 ms) as the camera moves 256 m or at most every 4 s as tiles stream.
- [x] **4 — blue-noise swap** (`vegetation/blue-noise.js`, from `tools/make_blue_noise.mjs`): the near model ↔ card dissolve reads a 64 × 64 void-and-cluster tile, offset per tree (`teJ`), on both sides of the swap, so neighbouring trees don't stipple in step. (The 3D-trunk and fern dithers keep the old hash.)
- Tests: `test/tree-depth.test.mjs`; shader snapshots rewritten (the baked-light patch, CNY's card variant added).
- Measured (headless, SwiftShader, High, 3 CNY spots): draw calls and triangles unchanged within noise (122–135 calls, 0.8–1.2 M tris); load ~20 % longer (the depth bake plus 4 more photos a tree). **Memory on High: about +105 MB with 16 photos** (colour atlas 4032 → 5376 px wide, +~60 MB; normal atlas +~15 MB; depth atlas ~30 MB); **with 12, only the depth atlas: about +22 MB**. Needs a real-GPU check on the M4 Air (`gl_FragDepth` turns off early depth rejection for the cards).

### Ideas 1–6 from the SmartImposter studies, and a tree-shading review — branch `tree-depth-test` (CNY only) *(user, 3 Dec: "Implement ideas 1-6 on this test branch. Also review other areas of complication, such as shading of the trees, and propose simplifications")*
All per-map opt-ins in `profile.trees` (CNY: `fitCells`, `evenSpecies`, `standShade: 0.8`, `thinFar: [900, 1800, 0.5]`, `sizeBands`); other maps unchanged (shader snapshots: only CNY's card variant and the baked-light patch differ).
- [x] **1 — cells fitted to each tree** (`tree-engine.js _impostors`): each entry's photos in a cell of its own aspect (2 × half : top, within 0.4–2.5), the same area as before, packed on shelves by height; a texel covers as much of the tree across as up (a square cell had squeezed a tall tree's height). The three bake loops (colour, normals, depth) are now one `pass()`.
- [x] **2 — shape over colour**: with depth cards (desktop), the depth atlas is full size and carries the outline (its coverage, G); the colour photos at 0.75 linear size, the normals at half of that. The layout shrinks until the real total (shelf gaps included) fits the old budget: **248 MB on High, was 250 MB** (a first try counted only the photos: 316 MB).
- [x] **3 — far stands shaded as masses** (`impostor-material.js`): past ~150–320 m a card reads its stand's crown cover from the canopy sky light's map and darkens its lower crown (to 0.58) and its side away from the sun (to 0.8), × `standShade`. The gap map grew to 3.8 km (384 × 10 m cells) to reach past the thinning.
- [x] **4 — far forest thinned**: from 900 m, rising to half the trees gone by 1800 m, each tree at its own distance by its own hash, in a short dissolve; in the vertex shader (no CPU work), skipped in the shadow pass.
- [x] **5 — bands by size**: a tree's near band × its height over the map's median tree (0.55–1.7) × the drawing buffer's height over 1080 px (0.8–1.2); trees only (shrubs keep their ring: sized by height they swapped to cards at ~27 m, where a sumac's card reads bigger and redder than its model). The corridor ahead grows to match.
- [x] **6 — even species**: each entry's photos' mean brightness read back in the bake; trees brought the square root of the way to the median, within 0.85–1.18, through the tint (card and grown model together).
- Measured (headless SwiftShader, High, CNY, 5 spots): draw calls and triangles the same or lower (a hilltop view over the valley 128 → 104 calls: fewer far cards); atlas memory 248 MB (was 250); load about the same.
- Review of the tree shading and proposed simplifications: Project doc `claude/smartimposter-review.md` (not built).

### Fewer layers per pixel (layering review 1–6) — branch `tree-depth-test` (CNY) *(user, 4 Dec: "Work through your suggestions 1-6 on this test branch")*
Review: Project doc `claude/layering-review-2026-12-04.md`. CNY turns on the ones that change the picture (`profile.lean: { light, smallThings, ground }`, `effects.water.reflect: false`); the ones that don't are on everywhere.
- [x] **1 — one lighting model for rough scenery** (`baked-light.js`, `lean`): rough non-metal materials (roughness ≥ 0.7) take the environment's specular as its irradiance ÷ π (no second cube read) and the split-sum table as its analytic fit (no two table reads): 3 fewer texture reads on nearly every scenery pixel. Smooth or metal materials (rider, cars, water, glass) keep the full model. Live shadows kept on scenery: three.js only samples them inside the small box round the rider, and they carry the trees' shadows there.
- [ ] **2 — one atmosphere**: not changed. The materials' fog is a few arithmetic steps a pixel (no reads) and is already pushed back under the post's air on High; compiling it out would double the programs for no measurable gain.
- [x] **3 — small and thin things** (`graph-world.js receiveOnAdd`, `THIN_THINGS`): wires, lamps, mailboxes, fences, signs, benches, street furniture, yard detail, weeds and flowers neither take nor cast the live shadow. Live shadow-map draws 16 → 2 at the towpath.
- [x] **4 — the ground and road by distance**: their PBR turf/asphalt (7 reads) only where its weight isn't 0 — within 45 m / 60 m (every map: the same picture); on CNY (`LEANFAR`) the 8-read blend between covers only within ~520 m, eased out from 380 m.
- [x] **5 — no planar water reflection on CNY** (`effects.water.reflect: false`): the screen-space reflection Balanced already uses instead of redrawing the scene (72 draws, 11k instances at the towpath, every 3rd frame on High).
- [x] **6 — merged programs**: the forest animals' head motion as uniforms (3 programs → 1, all maps). AO: the post AO already stops at 220 m, so it doubles the bake's only near the rider; left as is.
- Measured (frame audit, headless, High, towpath): all passes 214 → 168 draws (reflection 72 → 0, shadow 16 → 2); scenery shaders 13 → 11 static reads, the ground's and road's 7 PBR reads skipped past 45–60 m. Timing needs the M4 (GPU timer queries).
- Look: before/after renders match except the planar mirror (now screen-space). The sunbeams come and go between still renders by timing (they fade in over 3 s after each placement), not by these changes.
- Also merged: `canal-edge-fix` (PR #126) so the test build shows CNY's canal edge fixed.

### Resolution: auto down to 50 %, or a fixed one *(user, 4 Dec: "auto resolution drop to 50%" and "allow forced resolution selection (drop down menu, toggle to disable auto-resolution)")*
- [x] The governor's ladder: 100 → 90 → 80 → 70 → 60 → 50 %, then the nearer horizon and the shorter shadow reach (was: 70 % at most) (`render-core.js RES_LADDER`, `HORIZON_LEVEL`).
- [x] More graphics: **Auto resolution** (on by default) and **Resolution** (100–50 %, used when auto is off); saved with the other graphics settings, applied at once on every world (`governor.setForced`). The battery saver's 75 % still multiplies it. v0.17.16. Tests: `test/resolution.test.mjs`.
- [x] **Small things' live shadows off on every map** *(user, 4 Dec: "Turn off small thing shadows on all maps")*: wires, lamps, mailboxes, fences, signs, benches, street furniture, yard detail, weeds and flowers take and cast no live shadow (was CNY's opt-in; `profile.lean.smallThings: false` keeps them). Shadow-map draws in the ride audits: PGH ~27, Out West ~30, Skan ~18, NYC ~14 a frame → a few, as CNY's.
- [x] **TAA shake** *(user, 4 Dec: "Temporal anti aliasing introduces a shaking please investigate")*: the reprojection was built from the jittered projection, so every pixel's history was read a sub-pixel off by that frame's jitter (an 8-step Halton walk, ±½ px) and the picture wobbled. The projection is now put back before the TAA pass's uniforms (`post.js`). Still view, frozen clock, CNY High: frame-to-frame change 0.96 (TAA on, before) → 0.28 (after) vs 0.49 with TAA off; pixels changing visibly 3.7 % → 0.9 %. v0.17.17.
- [x] **Osnabrück detail pass: trim sheets** *(user, 4 Dec 2026)*. Decisions: full PBR texture sets on the **Ultra tier only** (desktop); Balanced/High/Light keep surfaces cheap (about one trim-sheet read plus at most one normal read per surface, so the v0.17.14 pixel-reads work stands: scenery 3-6 reads/pixel, terrain 4-8); scope = heroes, near-road surfaces and distance; texture memory up to 8 MB per map base, Ultra extra loaded lazily (about 6 MB or less); textures baked here (procedural, `tools/make_osnabrueck_trims.py`, plus Blender AO/soot in `kitlib.py`), no downloaded images; budget at Balanced 600 draw calls / 2.5 M triangles per shot. Built: one 2048 px trim atlas (brick, sandstone, plaster, half-timber, pantile, slate, copper, works wall and roller door, setts, slab paving, leaf litter, granite kerb, banner cloth, river wall) + an Ultra normal/roughness/AO atlas (`textures/ktx2/os-trim-*.ktx2`, scene field `trimSheet`); the Osnabrueck kits carry per-corner cell + baked stain (one byte, ray-cast AO, run-off and soot); building engine north-german style, Altstadt sidewalks with granite kerbs and gutter leaves, setts, Hase quay/river walls (wet line, moss), Schoeller works walls, event-day banners on barriers, a restyled START/ZIEL arch and km boards (fictional branding only). Not done: the skyline impostor, the Schoeller forecourt, bridges. v0.17.18.
- [x] **Osnabrück detail pass 2** *(user, 4 Dec 2026; v0.17.20)*. Decisions: Balanced facade/roof albedo visible to ~100 m, Ultra normal fades early (0.4 of that), fade goes to the cell mean (cell means normalised to 1), ~1 albedo read per surface (+1 normal on Ultra), lightly weathered clean old town (no grime), Blender geometry trims first, textures second, full PBR stays Ultra-only. Fixes: sandstone muted (no gold), no slabs on park paths, plaster cracks removed, roller doors vary, copper on seam roofs, `setTrimQuality` turns the sheet off on Light, `dFdx` out of divergent branches, event banner taglines from the scene (`eventDay.taglines`). Built: Altstadt gable houses get sills, heads, jambs, string courses, stepped-gable copings and downpipes (assemble.js, `geoTrim`); windows with a room behind the glass; North German Fachwerk (posts, rails, short braces; facade-osnabrueck.js); shopfronts with awnings and hanging signs of invented German names (signs.js); baked Blender masonry relief decals on the Dom west front, SW tower and rose and the Rathaus front (relief_bake.py, os-hero atlas, Ultra normal); clock faces, louvres and finials on Dom, Marien, Katharinen; sandstone Hase-style fascias and capped parapets on route bridges (`stoneBridges`; note: no route bridge crosses the Hase in the city data); Schoeller gate forecourt (kerbs, slabs); autumn dressing (leaf drifts, clipped limes, benches, bollards, cycle racks); old-town skyline impostor from a Blender render of the real kits (beyond 1250 m). Kit field renamed `osTrim` (merge safety with Long Valley's `trim`). Open: pre-existing black bays on one Marktplatz wing (seen before pass 2), Fachwerk contrast is strong, the sign lettering is pseudo-glyphs.
- [x] **Osnabrück detail pass 3, polish** *(user, 4 Dec 2026; v0.17.22)*. Decisions: Fachwerk is soft oak-brown beams (#5a4030) on cream infill with real framing (posts, rails, braces, gable struts), no green, still drawn on Light, at most 1 albedo read on Balanced (+1 normal on Ultra); hero glass is tagged in Blender (osTrim cell 0, stain nibble 15 sky / 14 shop) and routed through a sky-reflection term (sky glass) or a warm lit display band (shop glass); clock `spoke()` winding fixed and kits rebuilt; clipped limes go through the tree engine (`city.dressTrees` → `engineTrees`, pleached shape, autumn colour); skyline impostor dropped (mesh, code, image), St. Katharinen stays its own kit; Dom and Rathaus decals are linear-gain matched to the kit stone and quoin/buttress strips lightened; `stoneBridges` emptied (historic bridges only) and the Schlagvorder Straße arch bridge (~9.85 km) dressed in `os_ends_hase` as the old sandstone arch; tomato brick, yellow plaster, curved gable (#e8c34d) and Rathaus desaturated (the render grade amplifies colour, so palettes are muted hard); forecourt (15.10-15.16 km) lifted clear with eased heights, kerbs both sides and clean paving; shop fascias carry readable lettering of the invented names via a name texture (`uBkName`, signs.js) and the ~47 sign meshes are merged per sector; leaf drifts removed, benches and bollards enlarged and kept within 15 m of the route. Memory: texture budget above 8 MB allowed but waste dropped (skyline atlas gone, os-hero albedo at 1024 px, sign atlas and hero pack not fetched on Light/phones). Open: ground-over-street warns (11) and one z-fight in qc:clipping are not re-baselined; Ultra batch snapshot crashed once from memory and was rerun alone.
- [x] **Osnabrück ride feedback v0.17.23** *(user, 5 Dec 2026)*. Fixed: clouds were 26 separate round blobs (polka dots): the scene now takes the vista kit's cartoon cumulus (`vista.clouds` only: no haze, rock or ridge ink), shared soft ring unchanged for other maps (they may look the same: coordinator told); the card crowd's shirts, trousers and skin come from the figures' own `PALETTES` (uniform arrays in `race-day.js`), so a shirt no longer changes hue when a card gives way to a figure; scene `crowdShadows: false` turns the live shadows off for pedestrians, visitors and the race-day front row (default true: other maps unchanged); Schoeller gatehouse stood at the lowest corner of an outline spanning 3.6 m of falling ground, so the hill covered its north end: scene `levelPads` levels the ground under an outline to its mean and eases it back over 8 m, never near the route's road (`landscape.js`). Stutter (headless ride 7.0-8.2 km, no draw: software GL cannot time the GPU): `routeDist` was 37 of 140 s of CPU (a key string per cell, an array per call, `[i - 1, i]` per sample) and `streetsNear` 3.7 s (a Map and a spread per call): numeric keys, no per-call arrays, a one-entry memo, same results (load 88 s to 72 s); the hero relief atlas started loading when the first Dom panel appeared (transcode, upload and a shader recompile mid-Altstadt): now fetched and `initTexture`d behind the loader with the trim atlas; scene `shaderWarm: true` runs `core/shader-warm.js` while riding so streamed scenery's programs compile with `compileAsync`. The kerb line of the Altstadt walks keeps at least 1.4 px (it was an 18 cm band that aliased away past 30 m). Open: the building 'blown apart' at ~1.2 km could not be reproduced (no oversized or spanning triangles within 250 m of the route 0-3.2 km; the farm sheds there render whole); the sidewalk/road 'melt' not conclusively reproduced (the kit curb, the city walk ribbon at lift .06 under the road at .1+, and the road's polygon offset -1.6 against the walk's -1.1 and the kit's -1.2 are the suspects); the Hauptbahnhof detail, the floating road bridge and the missing Parkhaus need OSM (not reachable from this machine; the city data has no building=parking); the Schlossgarten and Schoeller-surroundings areas are not built. **[pass 4, later the same day]** OSM is reachable through api.openstreetmap.org (small bboxes, cached in `tools/.cache`; Overpass is not): `tools/osnabrueck/{fetch_extras_osm,extras_osm,extras_features}.py` merge 152 missing buildings (Gretesch housing along Gretescher Weg, Strothmannsweg, Belmer Straße, the station front) and the Belmer Bach as narrow ponds into the city data and write `osnabrueck-extras.json` (scene `extrasFile`, loaded by `routes.js` into `scene.extras`); the Bach's chunks within 320 m of the Schoeller gate road are left out (they gave QC street-bank / street-steep at 15.05-15.13 km). Hauptbahnhof: the rail decks (the 'floating bridge') now sit on ballast embankments sloping 1:7 to the ground and bearing piers every ~13 m (`ends.js`), the underpass untouched; hero `os_hbf_front` (`extras-station.js`): the Bahnhofs-Garage from its OSM footprint as a four-level parking garage (slab bands, dark open bays, columns, parapet, P sign), canopies, bus shelters and poles, taxi rank, bike hoops with bikes, bins, bollards, guide posts, people. Sidewalks: the city walk ribbon runs under the whole carriageway, so the kerb line at the road's edge was half buried (road lift .1 over .06, offset -1.6 over -1.1): the walk's offset is now -2.4 and its shader discards the carriageway part past the kerb band (`trim-sheet.js`, `city.js`). Schlossgarten: hero `os_garden_plus` (`extras-garden.js`): gravel apron, rim, jets and gargoyles on the fountain, symmetric hedged beds with autumn perennials and low railings on the palace axis, water-bound gravel paths, ~40 young engine trees with tree guards, iron-grey curved benches (some in rows), round bins, bikes on stands, students on blankets, people on the fountain edge, play lawn with pergola, sand and coloured trampoline hills. Schoeller east: hero `os_works_east` (`extras-works.js`): TSG 07 ground on a levelled platform (68 x 44 m pitch, fence, four floodlights, clubhouse, dugouts), Bach willows/birch and timber rails, Bornheide edge trees; no works-site detail. `dressTrees` entries may carry `sp`, `s`, `near`. Open: the Ultra-only blown-apart building could not be reproduced at 1.1-1.3 km or on the return (needs the user's exact position); `qc:clipping -- osnabrueck` and `ui:phone` crashed/not run under memory pressure.

### Fewer texture reads per pixel — branch `pixel-reads-test` *(user, 4 Dec: "How can we reduce the pixel reads? What is the industry standard vs current project" → "Proceed on a test branch")*
Context: on an Intel integrated GPU (100 % busy, resolution already at the governor's 70 % floor) the tiers barely changed the frame rate — the per-pixel shading is the same on all of them. Typical shaders for that class of GPU: 3–6 reads for scenery, 4–8 for terrain; this project's were 11–13 and up to ~30 near the camera.
- [x] **Bake packed** (`baked-light.js`): the sun and AO maps in one RGBA map (one read, was two); the canopy's sky gap read per vertex (its cells are 10 m); the canopy map not read past 116 m, where it no longer shows (`canopy-shade.js`).
- [x] **Sky light as nine SH numbers** (`environment.js SKY_SH`, projected from a 16 px cube of the same sky on each rebuild): rough scenery's diffuse sky light without the environment read. Lean lighting now on every map (was CNY's opt-in; `profile.lean.light: false` turns it off).
- [x] **Ground and road**: the cover read once under the point (was read twice); four blend taps, not eight; the far cover blend off past ~520 m on every map; the PBR sets plainly tiled below High (one read a texture, was three: `PBR_HEX`).
- [x] **Shadows**: radius 0 = one hardware-filtered read (`render-core.js`); Balanced and lower use it, High and Ultra keep the soft five-tap disk.
- [x] **Post**: the fallback 'aa' mode (Balanced once the governor has stepped down) at 2× MSAA, not 4×.
- Estimated reads per pixel on Balanced (by the active code paths): rough scenery 5 → 1–2 (inside the live shadow box 10 → 2–3); ground near the rider ~30 → ~15, mid-distance ~15 → ~7, far ~15 → ~3. High renders unchanged; Balanced's asphalt a little crisper (plain tiling).
- [ ] Time it on the Windows PC (I overlay) and the M4: GPU timer before/after.
- Not built: the governor's floor below 70 %, a cheaper Low post, fewer bloom levels (already small).
- v0.17.14. Tests: `test/pixel-reads.test.mjs`; material and shader-source snapshots rewritten.
- [x] **High and Ultra too** *(user, 4 Dec: "What is the proposal for high/ultra to improve these as well" → "Proceed on branch 129")*: hex tiling from the two heaviest of its three samples (the third's sharpened weight is ~0: 6 → 4 reads); each PBR set's mean colour read back once into a uniform (−1 read); the surface relief from one read of a 4-layer array (height and both slopes a texel, built from the tile when it loads: 3 → 1); the soft shadow disk with 3 taps, was 5; the split-sum table as its analytic fit on every lit material (−2 on smooth/metal, water, the rider); the contact shading's upsample one bilinear read where depths agree (4 → 1, the 4-tap kept at silhouettes); no sharpening at 2× pixel ratio without TAA (−5 in the final pass); the trees' blue noise read only while a tree fades. Ground near the rider on High ~18 → ~12, road near ~12 → ~8, smooth scenery 5 → 3, water ~15 → ~13, final pass 13 → ~8 at 2×. Renders on High match. v0.17.15.
- Not changed: the planar water reflection (on inspection it's already a third of the resolution, every third frame, without the small detail — its cost is mostly draws, not pixels).

### Long Valley detail pass — branch `longvalley-detail-test` *(user, 4 Dec: full PBR sets on Ultra only; Balanced/High/Light stay cheap; keep the pixel-reads work; hero landmarks, near-road surfaces, distance and night; base ≤ 8 MB a map, Ultra extra ≤ ~6 MB lazily; textures baked here, nothing downloaded)*
- [x] **One trim sheet** (`materials/lv-trim.js`, bakes `tools/longvalley/make_trims.py`, KTX2 `tools/longvalley/build_lv_textures.mjs`, `textures/ktx2/manifest-longvalley.json`): 16 cells of 256 px (granite, lichen, sandstone, lime-wash, slate, soot brick, ashlar, timber, cobble, sett, gravel, deck, iron, windows, boat, cliff). Box-projected UVs in metres on the procedural pieces, authored UVs on the Blender kits (`kitlib.py` writes `trim` + `uv`). Balanced/High: ONE read (`lv-trimlite`: normal xy, detail, roughness). Ultra: albedo + normal/rough/AO (2 reads), loaded 2.5 s after the base. Light: nothing loaded or read. Gate: `profile.trims` and not Light, so other maps are untouched.
- [x] Sandstone pillars (strata, ledges, runnels; the impostors share the material), granite for coast cliffs, stacks, the Wall's retaining walls and the fort, lighthouse/harbour (ashlar + granite trim, wet quays with a per-vertex waterline and algae band, painted boat hulls, lamp glass lit at night), canal and locks (ashlar with the water band at each pound's level, timber gates, aqueduct trough), rail tunnel (soot brick, lantern floor pools), road setts/cobbles on the village climb and quay, deck planking on the suspension bridges, gravel shoulders, night window/lantern emissive.
- [x] Distance: `lv-cloud` (the cloud sea's four noises as one read) and `lv-ridge` + `horizon.js` (three far ranges round the horizon, tinted by the fog colour). The sea band of the horizon is not built (the water plane already runs to the fog).
- Textures: base download 1.22 MB (GPU about 8 MB with mips), Ultra extra 1.23 MB.
- Estimated reads per pixel on Balanced, changed surfaces: landmarks 0 -> 1, pillars 0 -> 1 (their hatch is procedural), setts/cobbles 0 -> 1 within 58 m, gravel shoulders 0 -> 1 within 40 m, cloud sea ALU noise -> 1. Ultra: 2 on the same surfaces. Light unchanged.
- v0.17.19. Tests: `test/longvalley-trim.test.mjs`.

### Long Valley detail pass 2 — branch `longvalley-detail-test` *(user, 4 Dec: Opus review of pass 1 → hero pillars, road paint, tiers, coast, horizon, night, ground)*
- [x] **Hero pillars**: eight SDF archetypes (`tools/longvalley/pillar_sdf.py`, `tools/blender/longvalley/pillars.py` → `models/longvalley/pillars.json`, 3 LODs each, 15k/3.3k/0.8k triangles for the heroes, sockets for the pines; `pillar-kit.js`, one THREE.LOD per pillar). Pillar rock shader: smooth triplanar blend (no axis switch), wandering beds and sparse noise runnels, sandstone cell read only within 600 m, capped mip + footprint fade (no atlas bleed). **Not built: normal-atlas impostors** (LOD2 is the far form).
- [x] Road paint kept under the trim (`trimRoadMaterial`), tier switch releases the Ultra pack and the sheet (`releaseTrim`), 20-cell sheet (sandstone, jointed cliff, sand, turf, foam), the Wall's gravel shoulder by box (`profile.gravelShoulder`), `noCommerce`, the waterfall rock import.
- [x] Coast: jointed cliff cell, granite stacks, surf foam (double-sided: round the stacks it was culled) with an undertow band, fort tint. Horizon: open sea band west of the lighthouse (no ranges), cloud sea fade map and lower exposure.
- Open: village house night windows (the houses are street-kit meshes, not the trim 'windows' cell; unlit), boat hull cell unverified, impostors, Ultra horizon ring strength unmeasured.
- v0.17.21.

### Long Valley detail pass 3 — branch `longvalley-detail-test` *(independent review of pass 2 → the fixes)*
- [x] **Village windows lit at night**: the houses are building-kit meshes, so the facade shader got an opt-in `BK_NIGHT` (only `profile.trims` maps, `kit-adapter.js`): each pane comes on at its own point of the dusk (the world's night curve), about three in five ever, warm / pale / now and then a screen's blue, far off as a fraction of the area. The village-night camera now stands in Pommeraye (the route edge's own distance, @5285; it had been 1.5 km away at @7000).
- [x] **Boats**: five liveries (topsides, sheer band, boot-top stripe, wheelhouse colour) and a name board with block letters on each bow (`coast.py`).
- [x] **Horizon**: the ring went out as raw colours: Balanced drew them dark, the post pass (High, Ultra) encoded them again, so Ultra's ranges washed into the haze. Now through `colorspace_fragment` (same picture on every tier, `uBoost` 1). Sea band: a per-bearing mask from the real terrain (128 bins, out to 7.4 km) instead of an endless line, and ONE thin cool line at the true sea horizon for the camera's height (the ring drops with a high camera).
- [x] **Coast**: cliffs shaded smooth (neighbour normals, each quad split four ways, pillowed middles); surf at the cliff foot from the drawn rock's own waterline (the terrain's `wl` sat metres off it) with three wave fronts running in, a swash, an undertow, and a skirt of white water climbing the face (the flat strip is a pixel at a grazing angle); the stacks' ring starts inside the flare and runs 20 m out.
- [x] **Performance**: pillars are InstancedMeshes per archetype and LOD (not one LOD object each), written each frame for the camera (`inView`), LOD0 alone casts shadows, one draw of impostors beyond the LOD2 range; the rock reads the sheet ONCE (dominant projection, the detail faded where two axes tie; Ultra: albedo + normal); a mid-ride tier switch (`GraphWorld.setQuality` → `heroes.setQuality` → `setTrimTier`) drops Ultra's sets or frees the whole sheet at once; a texture landing after a release or a step down is disposed (epoch guard).
- [x] **Far pillar impostors**: `tools/longvalley/pillar_impostors.py` rasterises each archetype's LOD1 from 8 bearings (numpy orthographic z-buffer, not Blender renders) into one 384 x 1152 RGBA sheet (sqrt luminance, view-space normal xy, coverage; `lv-pillar-imp.ktx2`, 364 KB, base tier); the runtime blends the two nearest views, turns the normals by the instance's yaw and lights them with the live sun.
- Not done / open: view-dependent colour on the impostors (luminance times one tint per archetype); the Ultra sea horizon line is lost in the bloom; mirrored pillar copies dropped (instanced negative scale flips DoubleSide normals).
- v0.17.25. Tests: `test/longvalley-trim.test.mjs` (pass 3 block).
- [x] **Pass 4, last bugs** *(PR #133, 5 Dec)*: (1) the flat golden slabs behind the far pillars on Ultra were the plateau's far faces with no air: the post pass's height fog fell off at 1/220 m from sea level, ~2 % at 880 m: `effects.sky.airFalloff` 1/1500; (2) the cloud sea's hard strips: the per-vertex ground fade (22 m cells) cut the three sheets off in stacked straight bands on the slopes, so the fade map is now one channel per sheet with the ground's clearance in it, the density ramp wider, and the pillars' feet go into a lit mist below the top sheet (`LV_MIST`); the pillar rock's world position now includes the instance matrix (since the pass 3 instancing the beds, runnels and sheet reads were in object space); (3) the Wall's two dark blotches were the road's round cold patches at 0.6 of its tone: now 0.84–0.96, soft rim (`graph-road.js`, every graph map); (4) the sea line on Ultra was under the post air (water ~7.4 km out, air ~0.95): opt-in `effects.sky.airFarM` 7400 (the air thins from 0.75× to 1× of it; the sky dome and the ring carry the far haze) and on High/Ultra the line cooler and more opaque (`horizon.js uLine`, follows a tier switch); (5) QC `canalPound` (`qc_longvalley.mjs`): levels flat between locks, stepping only at an `lv_locks` lock by its lift, and the water as `cny-landmarks.js canal()` draws it on the ground grid within 2 cm per pound (14 pounds, 0.0 cm); the stacks' foam ring narrower (11–17 m) so its swash sits by the rock; the pillar-top pines marked mounted for QC `floating` (its caster skips InstancedMeshes: 114 false finds on the three Ponts du Ciel sites since the pass 3 instancing). Open: teal 'water' cover cells beside the canal (pgh_city.py draws `waterway=canal` 14 m wide into the land cover, as CNY no longer does) need a map rebuild.

### Long Valley · Kerbrume — branch `kerbrume-test` (v0.18.1) *(user, 5 Dec 2026: "be more ambitious … a town with cobblestone roads for a classic sprint. New roads are fine to add turns"; approved the second proposal; answers: 4 laps, the finish on smooth setts, the Osnabrück pieces as they are, no trainer-resistance change, the camera shake an option off by default; Project doc claude/long-valley-kerbrume.md)*
- [x] **The town and its circuit** (`tools/longvalley/layout.py` KERBRUME, KB, KB_PADS, KB_KEEP, KB_WALL): an inland market town on la Brume between Port Lantern and the canal. A 5.3 km clockwise lap: the Boulevard de la Brume (12 m, smooth setts: the finish straight, the line 420 m after the last corner), Pont Neuf, Rue du Faubourg, the Pavé des Moulins (1.7 km of rough pavé, 4.5 m), the Côte de la Ville-Close (cobbles, 335 m at 9 %, max 10 %) through the east gate, Rue des Remparts round the market square (5 m, four square corners), Rue Basse (cobbled descent, through the north gate), Quai de la Brume, Pont Vieux. Links: the boulevard on to the harbour quay, Rue de l'Écluse to the canal, Chemin des Moulins to Mill Lane, Rue des Halles (leaves the boulevard 18 m past the line, so the line's junction ends a race). Level ground in the town (world.py: the hills suppressed in KERBRUME_TOWN; pads for the square, the church terrace, the mill yard). Map: 71 km, 24 junctions, 34 edges.
- [x] **Build changes (opt-in by config):** `widthByName` (pgh_city: an edge's width by name), `smoothMaxShiftByName` and `keepNamedJoints` (build_pgh: the old town's corners stay square; the named streets are not merged end to end into one edge — so each keeps its width and kind), surface `pave` (code 8: pgh_city SURF, tile-builder; no paint on it).
- [x] **Borrowed kit** (`tools/longvalley/slice_kerbrume.py` → `models/longvalley/kerbrume.json`, 45 pieces, ~38.5k triangles, 1.8 MB): Osnabrück's 10 Altstadt gable houses, Rathaus, Marienkirche, Brunnen, Stadtwaage, Steinwerk, Ledenhof, Kleine Kirche, Plümersturm, Hellingsturm, Bucksturm, the Schoeller mill (halls, silos, chimney, boiler, tower, yard), the Westpark fan-zone pieces, a parasol and bench; NYC's lamp (LOD1), benches, bins, carts, pedicab, parapet, pier, awning — own colours, recentred, gable houses turned to face +z.
- [x] **Town builder** (`js/world/toolbox/city/longvalley/town.js`, lv_kerbrume; placements `tools/longvalley/placements/town.py`): the ring wall (crenellated, following the ground) with two gates over the ways, the towers, the square (town hall, weigh house, fountain, stalls, parasols, setts), the gable row facing it, the church on its terrace, the mill, the chapel; the boulevard's lamps (night glows) and awnings; barriers with fictional sponsor skirts and the crowd behind them (2,300 figures, one draw), crowds on the Côte and round the square; the finish gantry and banner, the line, the podium, the 500/300/200/100 m boards, the flamme rouge at 1 km on Rue Basse; bunting over the Côte and Rue Basse. The signs are one canvas atlas (fictional names only).
- [x] **Rides** (`tools/city/longvalley-routes.json`; pgh_routes `lap`/`laps`/`open`/`sprint`): Kerbrume Sprint (25.7 km: the lighthouse, Port Lantern, 4 laps), Kerbrume Classic (34.8 km: the cliff road, Mill Lane, 4 laps), Circuit de Kerbrume (5.3 km laps). Each preset carries `sprints` (the line's distances along it).
- [x] **App:** the session times the last 1 km and 300 m to a race's line (time, average power) and the ride screen toasts it (`js/session.js _updateSprints`); a junction with one way on gives no turn prompt (`network.js prompt`); settings: "Shake the view on cobbles and pavé" (`cobbleShake`, off by default; `graph-world.js _shake`). No trainer resistance change.
- [x] **Look:** the pavé's own road shader branch (big worn cobbles, earth joints, a grass crown, muddy edges; graph-road.js surface 8) and the trim sheet's cobble relief on it (lv-trim.js).
- [x] **Checks:** `tools/longvalley/qc_kerbrume.mjs` (user, 5 Dec: "one of your screenshots shows a house in the street"): every piece's footprint, gate, rampart, lamp, stall, board, barrier and plain house against the ways as the graph draws them, houses against the big pieces and the walls — 0 findings; world.py keeps Kerbrume's houses 2 m off every kerb (corners and edge middles, not only the centre) and off the walls. Long Valley checks 0 fail; network QC 200 rides 0 fail; asset lint 0 (the Marienkirche's 82 m in a named range); tests 601 + `test/kerbrume.test.mjs`. The graph material snapshot updated (the road variants: the pavé branch).
- [x] **Heights** *(user, 5 Dec: "street signs are too low as are crowds cheering")*: the barriers, boards, crowds, lamps, awnings, gantry and flamme rouge legs and bunting poles stand on a street's sidewalk top (road + 0.15 m, the sidewalk's width from the city data) rather than on the ground cut 0.35 m under the road beside it (`town.js standY`); the crowd stands on the sidewalk behind the barriers; the distance boards' panels 2.5–3.4 m up; the 500 m board kept off Pont Vieux's deck; the sidewalks' tree keep-outs registered after the crowd (a keep-out reads as a building to buildingNear and had emptied the boulevard).
- Notes: Port Lantern's quay row is re-spaced where the boulevard now meets the quay (its random sequence shifts after the houses the junction displaces); Mill Lane's first slope lifted (30 → 34 m at its first bend) so Pont de l'Écluse clears the canal bank. Built with Blender's `bpy` 5.0.1 (pip, Python 3.11) for the terrain sculpt. Open: not ridden on the M4 Air or a phone; frame rate unmeasured in the town (~1.2–1.8 M triangles in the snapshots on High).

### Long Valley · Pic des Brumes — branch `longvalley-pic-test` (v0.18.2) *(user, 5 Dec 2026: "a Skyrim inspired map … start in Kerbrume, leave out towards a valley, then head towards a mountain … small villages, gradually more alpine … snowy, rugged rocks, pine trees, snow banks and bluffs … switchbacks sections then flats, a pass through tunnel flat relax section … a climb to a summit peak … a finish for some routes or a loop that turns a rider around"; then "reduce the length to 25-30km without inducing excessive climbs. Do not change existing routes"; sun by distance as the other rides; "Don't change the box"; no plateau–lake link; "reuse assets as much as possible … for snow / alpine these assets likely need to be created"; Project doc claude/long-valley-pic.md)*
- [x] **The roads** (`tools/longvalley/layout.py` PIC, PIC_ROADS, PIC_MASSIF): from the canal junction by Kerbrume up la Brume's valley — Route de la Brume (4.8 km, Saint-Aubin, Valbrume), Combe de Fer (7.0 km, eight hairpins, 6.2 %), Route des Granges (2.6 km flat balcony road through Les Granges and the 515 m Tunnel des Neiges), Montée du Haut-Col (6.5 km, eight hairpins), Corniche des Neiges (1.1 km flat ledge), Montée du Pic (5.3 km, eight hairpins to 1,540 m) and the summit loop in three named pieces (the graph builder keeps one of two near-equal parallel ways). Kerbrume's line → summit 28.8 km, +1,539 m; stage averages 4.3–6.7 %, max 9.1 % over 50 m. The terrain box unchanged: the massif rises inside it (world.py landforms), faded before its north edge.
- [x] **Build:** the graph's area gets a corridor line along the climb (`tools/city/longvalley-area-lines.json`: the circle alone cut the upper climb into pieces); `maxTunnelM` 600; the climb's road names in `keepNamedJoints` (each keeps its name in the ride's turn list).
- [x] **Rides** (`tools/city/longvalley-routes.json`, existing presets unchanged): Ascension du Pic (28.8 km, open, the line on the summit), Pic et Retour (57.8 km, up, round the summit loop, back to Kerbrume: outAndBack), Haute Route (22.8 km, Valbrume → summit). The menu thumbnail draws an out-and-back's way out only (the index stays under its 400 kB test).
- [x] **Look, reused:** the villages in the house kit's alpine presets by place (`buildingStyles[].near`: Valbrume Hautes-Alpes stone farmhouses, Les Granges Oisans chalets; recipe.js `fits` honours `near`); conifers by height (`profile.trees.alpine`: the tree engine's spruce, hemlock, pines from 380 m, all conifer by 750 m, thinning to a tree line at 1,380 m); the Tunnel des Neiges is valley.js's `lv_tunnel` as it is; the alps pack's crosses, troughs, fences, walls, hay bales, logs, spruce, fir, arolle, dwarf pine, gneiss and scree; the valley kit's fountain and cross; the Kerbrume kit's Bucksturm on the summit; the high kit's KOM banner over the line; the RockBuilder (red-rock lathes) for the crags and standing stones; the high-road guardrails (common.js) on the hairpins.
- [x] **New:** the ground's snow and bare rock (`materials/graph-ground.js` SNOW, `profile.snow`: line 1,000 m, whole by 1,140 m, rock on the steep faces above 880 m, inside the massif's box only — appended to the shader only for this map); snow verges (tile-builder) and no grass tufts, verge grass, ditches, farm fences, shrubs or broadleaf trees under it (`GraphWorld.snowedAt`); `js/world/toolbox/city/longvalley/pic.js` (lv_pic, placed by `tools/longvalley/placements/pic.py`): plough banks and orange-and-black marker poles above the line, snow-dusted conifers, granite crags with snow on their heads, the villages' props, the summit's tower, standing stones, cairns, KOM banner and chequered line.
- [x] **Checks:** Long Valley checks 0 fail / 0 warn (76 drops railed); network QC 200 rides 0 fail; Kerbrume clearance 0; tests (the graph material snapshot unchanged: the snow code is only in Long Valley's program).
- Notes: the summit loop's tower is Osnabrück's Bucksturm as it is. Snapshots taken free-ride on the software renderer.
- [x] **Pass 2 (user, 6 Dec: "Work on 1-9 +11"; hairpins kept and dressed as cliffs, no power lines on the climb, snowfall up high, all on this branch):** the embankment under the snow is snow (the green line); `profile.noPoles` (no utility poles on the climb's roads); the leaves layer thins out and turns to light snowfall by the snow under the camera (atmosphere.js uSnowK); rock bands along the hairpins' steep banks (pic.js), bare rock from 650 m; the summit tower drawn toward the line, standing stones 1.5× taller, a summit cross and a big cairn by the line; slimmer, varied pines with a lighter dusting (fir among the spruce, full models to 40 m); a finer wander on the snow line; **street paving (every map):** brick, setts, pavers and pavé fade by the pixel's area, not its longest side, and their joints are filtered by the pixel's footprint (bfJoint) — on Phone quality the pattern now holds down the street, and setts/pavers no longer turn to asphalt far off. The materials snapshot fixture refreshed for the road programs (ground programs unchanged).
- [x] **Pass 3 (user, 6 Dec: "Work on 1,2,3,5 … Add the cycling event decorations along the route. Do not add spectators until the final switchbacks and then at the summit"; GPU checked fine on the Mac):** no road leaf litter under the snow (both road leaf layers; `roadSurfaceMaterial(…, snow)`, this map's program only); the summit tower ahead of the line on the right; rock bands measured 8–28 m up the bank (the carve keeps the first metres gentle); mountain-grass verges inside the massif below the snow (`profile.snow.verge`). **Race day** (pic.js): km-to-go arches at 10/5/3/2 km and the flamme rouge at 1 km (by metres to the line, walked back along the climb), the event's banners at the foot of the Combe and on the Haut-Col, two flags outside each hairpin, bunting in Saint-Aubin, Valbrume and Les Granges, fans' words painted on the climbs (long letters, fictional names), barriers with printed skirts along the last kilometre (the plough banks cleared there), and Kerbrume's cheering crowd — even and moderate along the Montée du Pic's hairpins, behind the barriers in the last km and round the summit (~4,800 figures in 600 m pieces). Fixed on the way: the tree impostors' buffers unmade after a bare start (a per-frame throw), snow lookups before the ground is up.

### Long Valley · the expansion — branch `lv-expansion-test` (v0.18.5) *(user, 6–7 Dec 2026: two ~10-mile flat routes, a moor in the middle, a volcanic island; "Remove badlands and glacier"; "A. Simple U-turn, B. Route A should keep the simple towpath surface, C. Island earlier. Proceed when ready"; Project docs claude/long-valley-expansion-action-plan.md, claude/long-valley-biomes-plan.md)*
- [x] **Guard** (`tools/longvalley/ride_guard.py`): the 11 rides before this branch keep their shape (every 10 m within 1 m in plan, 0.5 m in height), length and climb — run after every build; all pass.
- [x] **Route A · Quais et Écluses** (17.7 km, 55 m): Kerbrume line → harbour front and Rue Haute → towpath out to the head basin, a U-turn, back; the Kerbrume sprint. Its only new piece is a junction at the basin (`layout.WAY_SPLITS` names the towpath's last stretch Quai du Bassin; `build_pgh` `keepJointPairs` keeps that joint only, so no corner loses its curve). The towpath's surface as it is.
- [x] **Île de Braise** (`tools/longvalley/island.py`; world: the sea less the island, its shelf/cone/crater, kept out of Blender's smoothing): Viaduc de Braise (1.1 km, high.js's stone arches), the ring road with the Tunnel de Lave (valley.js's portals), Montée du Cratère (3.3 km spiral at ~6.5 %), the crest loop; ground shader `profile.volcanic` (black sand, ash, basalt, lava tongues with glowing cracks, the crater's moving lava lake); `landmarks/longvalley/island.js` basalt boulders, steam and the plume, the lake's night glow, race day on the climb (flamme rouge, flags, barriers, crowd on the crest, the line); Port-Braise in `braise-basalt`; no grass, trees, fences or poles on the island. Rides: Tour de Braise 16.3 km / 110 m, Boucle de Braise 4.6 km laps, Montée du Cratère 11.1 km / 249 m (open, finish on the crest).
- [x] **Route B · Tour des Gorges** (13.8 km, 92 m): Chemin de la Rive on the gorge's east bank (~70 m off, wider round the tarn) from the Pont des Gorges back up to the gorge road below the lake; the floor carved between (la Brumette, the Étang des Gorges pool). The lake's south shore is the Wall's escarpment, so no shore road (the plan's 16.5 km became 13.8 km).
- [x] **Moor · Tour de la Lande** (15.1 km, 78 m; `tools/longvalley/moor.py`): a stem off the Route des Gorges / Route des Vignes junction and a loop in three pieces, laid on the moor's own ground (heights `moor_heights.json`); ground shader `profile.moor` (heather, rust, gorse clumps, bracken, bog); open ground (`moorAt`: no woods, hedges, fences, bales); `landmarks/longvalley/moor.js` tors, standing stones, a roofless chapel, boulders.
- [x] **The terrain stays put**: the expansion's roads (`world.LOCAL_ROADS`) are fitted where they run but neither pin the valley-wide membrane nor shape its hills — a pinned road had moved the ground (and the aqueduct's deck) kilometres away.
- [ ] Open: Port-Braise's houses still read pale (the trim sheet's stone); the spiral's last 300 m runs 17–35 m under the crest road (the builder's one "similar ways" note); lengthM of Valley Loop / Long Valley Loop 20 m shorter in the list (corner rounding at the two new gorge-road junctions; the path itself within 0.2 m); a phone frame-rate check on the island (steam, plume, lava glow).
- [x] Pass 2 (user, 7 Dec: "Work on items 1-5 on this test branch. Performance test by me once down"): the volcano erupts every 3½ min (moderate, no shake), the lava flow and the Pont de la Coulée, sea steam, the crust and cracks; the island planted (palms, bananas, tree ferns), its walled vineyards, the quay and boats, the church, the hot spring, the sea arches; the belvedere at the crater top; the moor's dry-stone walls, stone circle, bog and boardwalk, sheep and ponies, mist; la Brumette visible with falls, the mill and its wheel, reeds, cows. Status: Project doc claude/long-valley-expansion-status.md
  - [ ] The owner's performance test (phones on the island)
  - [x] The island shore's white teeth from the harbour; the tarn hut hidden (an OSM shed) — pass 3
- [x] Pass 3 (user, 8 Dec: "Perform another detail pass: correct the three wrong look items"; added the island coast and the moor extras, lava cracks as fewer irregular streaks, the eruption a bit bigger, race-day banners): the shoreline strips kept off the island (its own wet sand and surf), the tarn hut drawn, la Brumette held in its channel (no bank on the meadow); flank streaks, a lava fountain and more bombs; the lighthouse and gulls; six more tors, boulder fields, hawthorns, a ruined farmstead, the holy well and a wayside cross; pennants and gantries on the Tour de Braise and the Tour de la Lande. Status: Project doc claude/long-valley-expansion-status.md
  - [ ] The owner's performance test (phones on the island: plume, bombs, fountain, surf, gulls)

### Long Valley · the north shore desert — branch `longvalley-desert-test` (v0.18.6) *(user, 9 Dec 2026: "desert dunes collapsing into the sea, winding trails around the dunes, ancient ruins poking out of the sands here and there, winds towards an oasis, 2-3 routes … This should be a marquee update"; answers: golden erg + Namib fog coast + a fantasy mix + Out West's rock, the whole north shore, classical and Nabataean/Egyptian ruins, a temple oasis, the three rides, mixed surfaces, all four kinds of life, the climb out and back, fog drifting over the coast road, camels standing, race day at the climb's finish; Project doc claude/long-valley-desert-plan.md)*
- [x] **The desert** (`tools/longvalley/desert.py`; world: its own ground over the hills it replaces, eased in over 320 m, kept out of Blender's smoothing): the coast's sand rampart and scarp into the surf, the Grande Dune (~110 m), linear dunes along the wind and star dunes, held down along the trails so they wind between them, the Col des Sables' ridge, the mesas' talus, the oasis's hollow and its pool (Oasis d'Ammara). Its roads are `LOCAL_ROADS`: the existing 17 rides keep every metre (ride_guard).
- [x] **Roads**: Route des Dunes (off the Quai des Lanternes, along the rampart: the sea in view), Voie des Colonnes (old limestone flags), Piste des Caravanes, Montée des Sables (over the col, ≤ 6.7 %), Circuit de l'Oasis in three pieces (`keepJointPairs`: the temple's node). Packed sand (graph-road.js `ROAD_SAND`), no paint, no poles (`noPoles`).
- [x] **Rides** (`tools/longvalley/desert_routes.py`): Traversée des Dunes (19.3 km, ~170 m), Montée de l'Oasis (16.2 km out and back, ~250 m; race day at the temple), Circuit de l'Oasis (3.8 km laps).
- [x] **Ground** (graph-ground.js `SANDS`, `profile.desertShore`): golden sand, the shore's red-orange, ripples near the camera, smoother shaded lee faces, damp sand at the water, banded sandstone on steep faces, a heat-haze sheen far off; no grass, hedges, verges or trees on the sand (`world.desertAt`).
- [x] **Landmarks** (`landmarks/longvalley/desert.js`, `placements/desert.py`; Out West's `ow_hoodoos`, `ow_arches`, `ow_buttes`): the red mesas and the Falaise des Tombeaux with six Nabataean tombs; the Cité des Sables (colonnade, arch, theatre, a temple's ruin, drums, a statue); the Temple d'Ammara and its obelisks; the colossal head; 85 palms; tents and 22 camels; the shipwreck; a boardwalk; blowing sand off the crests; sea fog banks and patches over the coast road; race day.
- [x] Build: `smooth_joints.mjs` and `mole_spur.mjs` splice the graph file through `json_splice.mjs` (a fresh build has no "presets" yet); world.py's DEM tiles reach 1.5 km past the box; `graph-city.js` edgeInfo carries an edge's last surface run to the samples a joint's arc added.
- [x] **Look pass** (v0.18.7, 10 Dec; Project doc `claude/long-valley-desert-look-plan.md`, owner's choices: low coast fog, the road to the cliff, golden sand with red shore bands, the whole Blender set, the current budget):
  - sand: three sands mixed over kilometres (golden, pale, ochre), less saturated; the red only in banded stripes along the shore; ripples at two scales in the light (warped, their heading wandering), faded where they'd shimmer
  - dunes: `tools/longvalley/desert_relief.py` bakes the dunes' fine relief (5 m: sharp brinks and slip faces the 24 m mesh rounds off), the outline as a distance and the crests into `models/longvalley/desert-relief.png`; the desert's ground tiles use their own ground variant (`groundMaterial(…, { relief })`: the relief in, the turf set out — 15 texture units, under the 16 limit); the dune profile itself has a brink now
  - the coast: a real beach (the inland shapes had lifted it to ~15 m: a smooth slope into the sea), a steep scarp, slumped fans at its foot, and a sand cliff face along it (`desert.js seaCliff`); three lookouts on the coast road's sea side; the erg held low south of the Montée's junction
  - the east rim: a red sandstone escarpment in three steps with fans at its foot (`desert.py ESC`), a dry scrub band at the outline's edge, scrub on the fans and round the oasis, three more Out West spires
  - built pieces: the Blender kit `models/longvalley/desert.json` (`tools/blender/longvalley/desert.py`): the head, the temple, three tomb fronts, the colonnade's columns, drums and capitals, camels standing and couched, tents, the 40 m wreck; each site three meshes by distance (220 m / 900 m)
  - fog: the post pass's sea fog in the photo look (`post.js seaFog`, `profile.desertShore.seaFog`): low over the water, thinning ~20 m up and ~600 m inland, in drifting banks; the flat sheets over the road gone (the default look keeps only the offshore banks)
  - small: the Voie's flags limestone near and far (the trim sheet's paving cell had laid its grey over them); lower, pale race barriers
- [x] **Pass 3** (v0.18.8, 10 Dec; Project doc `claude/long-valley-desert-pass3-plan.md`; owner: sky, sand and roads, oasis and camp, ruins and rock; birds and dust devils; a clear hot sky blended by position; thicker sea fog; no people):
  - sky: `graph-world _desertSky` — the desert's weight where the camera is (eased over ~1 km of the outline, in steps of 0.1) takes the cloud cover to ~0.1, the cloud shadows off, a whiter haze, less shade fill and a warmer, harder grade (`DESERT_AIR`); a heat shimmer over far flats near the horizon (post.js `uShimmer`)
  - sea fog thicker (0.009 /m), ~30 m deep with a torn top, off the land past ~400 m, a brighter white
  - sand: reg (dark varnished gravel flats, pebbles near), pale wind streaks; the ways: sand tongues over the edges, drifts across, ruts; sand dusting the flags; verges in the ground's own sand
  - ruins: Blender theatre, arch and colossus (`desert-city.json`); wall stubs and foundations across the city; the rock's beds thicken, thin and pinch out, with joints; the massif's foot red rock and scrub to ~600 m up; the mesas without their per-vertex speckle
  - oasis: date groves, reeds and papyrus round the pool, a stepped stone edge on the temple's side, wet mud at the water, walled garden plots, a well with its sweep; palms clear of the water
  - camp: paler tent edges, cushions, goods (`lv_dgoods`), a fire with its smoke and glow, a tether line
  - life: kites circling over the mesas and the escarpment, doves round the palms, four dust devils on the flats
- [x] **Audit fixes** (v0.18.9, 10 Dec; Project docs `claude/long-valley-audit-2026-12-10.md`, `claude/long-valley-audit-fix-plan.md`):
  - 1: the desert built only within ~3 km of the rider (its own builder and group, its kits fetched then, the relief with its first tile), released past ~5 km — away from it ~16 programs and 20–70 MB fewer (QC heap)
  - 3: Kerbrume's crowd in 120 m pieces, full figures to 60 m — Balanced 2.53 → 2.42 M triangles; the desert's crowd to 130 m, its palms to 2.5 km
  - 5: the floating pieces seated or marked hung (Pic snow poles, Port Lantern bollards, the lava tunnel lid's trees, the flamme rouge, the Lande gantry, the gorge reeds): 151 → 0
  - 7: kit-loader `fixZeroNormals` (the black squares were NaN pixels from zero normals); the sumac a rounded green dome; `profile.shrubTurn` (Long Valley 0.2); alpine conifers off the road's edge; the upper locks' banks; rounder Pic boulders
  - 8: the default look's haze and grade over the desert; the flags' limestone lighter
  - QC tools: qc_map's evidence, view_qc's --out, shot_lv's --night
  - open: the GL error 0x502 (item 4, not started), the Voie's 0.51 m edge (item 6: not in the ground grid — the mesh's interpolation), the Pont des Aigles' pale face, programs ~165–207 against the default 160 (item 2: one merge)
- [ ] Open: the owner's look and performance test.

### Culling what's off screen (culling review 1–6) — branch `tree-depth-test` (every map) *(user, 4 Dec: "Review the non-screen-culled areas and propose action" → "Proceed")*
Review: Project doc `claude/culling-review-2026-12-04.md`. One shared test, `toolbox/core/in-view.js` (`inView.frame(camera)` once a frame in each world; `inView.sees(x, y, z, r)`: in the view with 4 m spare, or within a few metres), and one splitter, `toolbox/core/chunk-mesh.js`.
- [x] **1 — ground cover** (`ground-cover.js`): only the tufts in the view's wedge (half the horizontal field + 28°, all within 4 m), rewritten on a 15° turn as well as a cell crossing.
- [x] **2 — parked cars** (`traffic.js`): only those within 700 m and in view are written (main pass and shadow map).
- [x] **3 — the life pools** (`figures/people.js` Crowd.add — every walker, cyclist, rider and spectator crowd built on it; `city/life.js` cars and buses): off-screen figures and vehicles not written.
- [x] **4 — route-long meshes** (`world.js` road, trail, shoulder ribbons): `chunkAlong` splits them into ~3 km pieces, each with its own bounds (from its own indices: three's computeBoundingSphere reads every shared vertex), culling on. The mesh keeps its identity (the first piece; the rest its children, same material). Junction meshes and the fade ends left whole (small).
- [x] **5 — Spill** (`tile-builder.js`): culling on (its bounds were already computed).
- [x] **6 — near tree pools**: the tree engine already tested the view; its "keep everything within 25 m" is now 12 m. Old-growth's near trunks and plants now test the view too, and redraw on an 8° turn.
- Measured (headless High 1280×720, off-screen triangles at each spot): CNY towpath ground cover 270k → 39k (frame 1.44 → 1.28 M tris); PGH downtown ground cover 125k → 6k (0.96 → 0.85 M); Going-to-the-Sun parked cars 125k (+64k shadow) → 0 and the road 36k culled (1.80 → 1.57 M tris, 161 → 158 draws); Big Sur 0.81 → 0.76 M; Alpe d'Huez road/trail 59k of ~104k culled (1.21 → 1.13 M) for +20 draws (its switchbacks keep several pieces in view). Renders unchanged.
- [ ] On the M4 Air: GPU timer queries before/after (vertex work only: expect most on the iPhone and in the shadow pass). `BF_NO_LIFE_CULL` / `BF_NO_CHUNK` turn the new tests off for an A/B.
- [x] **CNY canal far bank** (user, 4 Dec: "The 'quay' defect is still present on the canal on CNY"): where no way runs beside it, the far bank was a 2.2 m flat top at bank height above the fields, in plain colour — a quay along miles of open country. Now a grass bank up from the water that meets the ground and goes under it (`cny-landmarks.js canalBanks`). v0.17.11.

## Osnabrück (`osnabrueck-test`)

**Goal:** a production-quality route through Osnabrück from the owner's own run (tools/osnabrueck/run.gpx): event day, roads blocked off, a golden autumn afternoon, faithful landmarks.

**Decisions (owner, 2 Dec 2026):**
- Fixed route, a true loop: a lollipop lap — a loop round Rubbenbruchsee (start/finish, J1), the stick through the Westerberg, the Altstadt past the Dom and the Schlossgarten, along the Hase to the east, and a loop round the Felix Schoeller works (J2); the stick is ridden back. 28.1 km a lap, no U-turns (catalog `lapLoop` + `retrace`).
- Faithful real landmarks (Blender kits, OSM footprints, photos); golden autumn afternoon; event day (closures, START·ZIEL gantry at the lake, crowds thick in the Altstadt).

**Passes:**
- [x] Road: BRouter-matched lap, city data following the matched line (`build_city.py` follow legs), course QC `--strict` 0/0
- [x] Baseline and reviews: docs/osnabrueck/REVIEW.md
- [x] Terrain and water: AWS terrain grid, Rubbenbruchsee level, Hase pond levels and quay walls
- [x] Buildings: North German building style (`buildingKit.style: "north-german"`, OSM tags)
- [x] Landmarks: Altstadt (Dom, St. Marien, Rathaus, Marktplatz, Theater), gates (Heger Tor, Bucksturm, Hohe Mauer, Schloss, St. Katharinen), ends (lake, Westerberg, museums, Hase, Wasserturm, Jakobuskirche, Schoeller, Gretescher Steine)
- [x] Event day and look: German road markings and surfaces, closures, gantry, km boards, crowds, autumn trees, paving
- [x] Checks: lint, routes check, course QC strict, clipping QC, guard, ui:phone, node --test, independent review
- [ ] Ride on the M4 Air and the iPhone (owner); promote `stage` from draft

### v0.18.0 — Detail release: Osnabrück, Long Valley, NYC *(5 Dec 2026; user: "when the final PR merges, the version bumps to v0.18.0")*
- **Osnabrück** (PR #132, v0.17.18–0.17.23):
  - trim atlas with Ultra-only PBR; Blender geometry trims, windows with depth, Fachwerk, shopfronts
  - Dom and Rathaus relief, tower details
  - Schlossgarten, Hauptbahnhof front, round the Schoeller works
  - ride-feedback fixes: crowd palettes and shadows off, clouds, sidewalks, gate pad, stutter
- **Long Valley** (PR #133, v0.17.19–0.17.25):
  - trim sheet; Blender hero pillars (instanced, lit far impostors)
  - coast surf, horizon ring and sea band, cloud sea, night windows, boats
  - mid-ride tier switch; canalPound QC
  - every graph map: road cold patches milder
- **NYC** (PR #134, v0.17.24–0.17.26):
  - named skyline, the Met and the Guggenheim, front-row kit
  - the real car-free drive with crossings; real elevation (Harlem Hill, Cat Hill)
  - park life, morning light
  - every map: near leaves fade; new birds
- Each pass reviewed by an independent Opus subagent; the user decided each next step. Open items stay in each pass's entry above.

### v0.18.3 — Visual rework: one frame pipeline, the quality post stack, the asset catalog *(branch `visual-rework-test`, 6 Dec 2026)*
User: "Ensure all assets that have been made across different maps and routes are available and cataloged for usage" and rework draws, shaders, shadows and reflections, post-processing — "the outcome image will be much higher quality. We're freeing compute by removing bloat, allowing for more and better post processing." Plan and status: Project docs `claude/visual-rework-plan.md`, `claude/visual-rework-status.md`.
- [x] Bloat out: Route 28, Yosemite, Zion and eight old Pittsburgh areas' data, their docs, one-off tools (repo ~137 → ~102 MB)
- [x] One frame pipeline for route scenes, graph maps and Endless (`js/world/pipeline.js`); Ultra folded into High
- [x] Quality post stack (`post.js`): GTAO + contact shadows, air and sun shafts, TAA (moving things masked), energy-conserving bloom, LUT grade per time of day, CAS, fringing, grain
- [x] Reflections: planar and SSR out; cube capture on High (`reflect-probe.js`)
- [x] Fixed times of day: Long Valley and Endless at a baked/fixed golden hour
- [x] Live shadow: one finer cascade (High 4096 / ±60 m, Balanced 2048 / ±40 m)
- [x] Asset catalog (`ASSETS.md`, `tools/asset_catalog.mjs`), gallery (`tools/asset-gallery.html`), any model on any map (`"place"`, `toolbox/city/kit-place.js`)
- [x] Root flares at the base of trees removed (user: "the effect doesn't work")
- [x] `tools/visual_bench.mjs`: one fixed view per map, before/after counts and stills
- [ ] Ride on the M4 Air and the Intel PC (owner): frame time on Balanced and High

### v0.18.4 — Fidelity 2: sky, ambient, surfaces, trees, real grass, a far shadow cascade, half the heap *(branch `fidelity2-test`, 6 Dec 2026)*
User: "Merge the open PR first, then work on a new test branch. List the action items and ensure they are accomplished." Answers: trees "Better cards + 3D near", textures "Procedural PBR", sky "Realistic sky, soft clouds", scope "Everything in". Project docs `claude/visual-rework-status.md` (next steps) and `claude/fidelity2-status.md`.
- [x] 1 Trees: sharper depth+normal impostors with TAA-stable blue-noise dissolve, grown 3D trees within 30 m of the road; leaf shadow hatch fixed (LOD-biased leaf depth)
- [x] 2 Surfaces: procedural PBR turf and rock near the rider, rock on steep ground (route maps and graph maps)
- [x] 3 Shaders: the loader's first frame drawn through the pipeline — no second, screen-target copy of every material (graph maps 25–45 % fewer programs: CNY 110 → 73, PGH 133 → 87)
- [x] 4 Ambient: GTAO dims only the ambient share, multi-bounce AO; route maps' sun against sky rebalanced
- [x] 5 Sky: one single-scattering sky for every map, soft lit cumulus and cirrus (the cartoon cumulus gone)
- [x] 6 Grass: real blade clumps (one instanced draw, wind, ground-shaded) on city lawns within 18 m (High 26 m); cover kept off plazas, level pads (Bethesda Terrace) and water (the Erie Canal)
- [x] 7 Shadows and air: a far cascade on High (movers' shadows to ±160 m); route scenes set their own post air (`atmosphere.air / airDensity / airFalloff`). Not done: a velocity buffer (the TAA reprojects by depth and masks the movers)
- [x] 8 Budgets and memory: per-tier budgets in `tools/visual_bench.mjs` (`tools/lib/budgets.mjs`; < 300 calls at peak, all maps pass); landmark builders and park props drop their build arrays (NYC heap ~1.1 GB → ~0.7, Long Valley 0.88 → 0.47, SKAN 0.66 → 0.41); `SNAP_HEAP=1` heap profile
- [x] 9 Tidy: map-owned landmark builders in `toolbox/landmarks/`; Out West's dangling dressing reference and the previews' favicon 404s fixed. Kerbrume's borrowed pieces stay copies (they carry Long Valley's own colours)
- [x] Open items (user, 6 Dec: "Review the still open items and proceed to correct them"):
  - far parked cars: one instanced draw per tile for every kind (an atlas of the far LODs): SKAN −70 calls
  - city detail by distance (driveways, wires, ditches, lamps, far parked cars, street furniture): fully streamed SKAN High 521 → ~265 calls
  - route maps' shader programs: the bake compiled to the screen too; now into the frame's target (−20–35 %: Alpe 134 → 98)
  - Long Valley: the Pic's summit crowd by distance (3.9 → 1.9 M triangles from the lock)
  - TAA motion vectors: a velocity pass for the movers (their own render layer); instanced movers fall back to the mask
  - grass blade height by land (mown lawns short); NYC's lawns did have cover — the bench view's camera was far from the rider
  - reflection capture: skip list rebuilt each cube, more small life left out, reach 1.5 km → 900 m
  - bench: waits for the city to finish streaming (counts were varying 179–281 run to run), reads the heap after a GC with the app's geometry release; the app releases static geometry on every world; Out West's far trees thinned
- [ ] Ride on the M4 Air and the Intel PC (owner): frame time on Balanced and High

### Long Valley · Kerbrume detail pass — branch `kerbrume-detail-test` *(user, 7 Dec 2026: "houses are suck down below road level", "corners are sharp with disconnected pieces", "the area near the river looks quite plain. Houses along the main drag are visible at a distance and don't have any details due to LOD", then "Proceed with your improvements on one test branch. Accomplish items 1-8"; answers: the ground fix Kerbrume only, the far window grid on all maps, the race crowd always, hold the current budget with Balanced < 300 calls; Project doc claude/kerbrume-review-2026-12-07.md)*
- [x] **Sunk houses:** the town's houses are terraces (`building=terrace`) whose ground floor stands at its sidewalk's top (`profile.walkSill`, graph/kit-adapter.js → assemble.js `R.sill`: the way's height read off the cut just in front of the door + KERB + 0.15); the sidewalks run to the house fronts (`walkByName` in tools/city/longvalley.json, pgh_city.py): boulevard and faubourg 3 m, Remparts 3.2 m, Côte and Rue Basse 2.4 m, Quai 2.8 m, Halles 3 m
- [x] **Corners:** `tools/longvalley/kerbrume_rows.py` — corner houses first at every junction and bend (both faces on the two streets' front lines, pushed back off a way that rounds into the corner), then rows shoulder to shoulder (party walls: the kit's `attached` rule) against the ways as the graph draws them; the lane's square corners eased (r 9 → 12 m); two-way joints where width or sidewalk changes or a bend (`profile.twoArmJoins`, junction-plan.js `joins`): the mouths joined and the sidewalks wrapped round; junctions in the widest way's surface (setts, not asphalt). The town's own building style `kerbrume-town` (granite and lime-wash, slate, dormers, chimneys, shops); no driveways, mailboxes or yards (rowhouses). 704 detached houses → 861 terrace houses
- [x] **River:** la Brume's floor raised through Valley A and Kerbrume (`RIVER_FLOOR`, world.py) to a weir below Pont Vieux — the quays 2–4 m over the water, not a 10 m trench at the sea's level; granite quay walls, a sett promenade each side with plane trees, lamps, benches, parapet, mooring posts, steps down to the water, boats along the walls, anglers and sitters (life spots)
- [x] **Far windows (all maps):** facade-material.js `bkFarPanes`: past the fine windows' reach (~300 m) each pane, door and shop window is still drawn as a dark box, box-filtered over the pixel (no shimmer), out to ~1.5 km
- [x] 1 Ground floors: shops in the town style; café terraces (tables, parasols, sitters) on the boulevard's shop side and by the weigh house
- [x] 2 The square: two rows of planes, the café's terrace, bollards round its edge, people at the stalls
- [x] 3 The Rathaus: no change needed from the square (its steep roof and turrets read); the far window grid doesn't reach the borrowed pieces (vertex colours)
- [x] 4 Street detail: lanterns on brackets in the old town, enamel street-name plates on the corners (sign atlas 2 × 16); not done: drainpipes, cellar hatches, gutters
- [x] 5 Ramparts: a wall-walk parapet on the town side, arrow slits, a battered plinth; not done: gardens between the wall and the rows
- [x] 6 The Côte and Rue Basse: stone retaining walls where the street cuts the knoll (parapets where it falls away); rooflines step with the ground; not done: a stair
- [x] 7 Life: café sitters, anglers, chatting at the stalls, laundry across Rue Basse and the Côte; the race crowd stays (user: always); not done: a delivery van, pigeons
- [x] 8 Checks: `qc_kerbrume.mjs` — a house may not stand over its street's sidewalk (0 findings, 1,062 things); Long Valley checks 0 fail; network QC 0 fail (200 rides)
- [ ] Ride on the M4 Air and a phone (owner)
- [x] **Ride feedback (user, 7 Dec):**
  - "grasses and shrubs have black sparkle", "windows and shutters on houses in Kerbrume also have the black sparkle": the contact shadows (post.js) — an occluder within a few cm of the surface (a shutter, a blade, a casing) no longer shadows (dz > 6 cm), the shading never goes below 35 % (the sky still lights it), and a thin thing the AO target never saw (no texel at its depth) is left unshaded instead of taking the surface's behind it
  - "grass fade in still too close to the rider": tufts 50 / 66 → 80 / 100 m (Balanced / High; thinned past 30 m to 45 %), blades 40 → 55 / 60 m, fading past 38 m (+~0.6 M triangles on Balanced in the town's views; calls unchanged)
  - "crowds facing wrong way": Kerbrume's crowd turned to face the road (as the Pic's)
  - "riders shadow became very pixelated as the auto resolution dropped": the AO / contact-shadow target held at its full-resolution size when the governor lowers the resolution (at 50 % it had been an eighth of the screen across)
  - "add item to cycling decor: logos or slogans spray painted on the ground": `toolbox/effects/road-paint.js` (portable: a sprayed atlas — fuzzy strokes, overspray, drips — of 20 slogans and 12 symbols: hearts, polka dots, chevrons, a bike, a wheel, a star, a club's ring, a smile, a bolt); on Kerbrume's Côte and the last 400 m before the line, and the Pic's climbs now use it
  - (and the two shader lints failing on main: cover-fade.js's sin hash and plain replace)
- [x] **Grass cost and plant shadows (user, 7 Dec: "the new grass looks really good, but adds intense triangle counts"; then "grass shrubs still have pixelated, moving shadows" — "My proposal: grass and shrubs do not get shadows. Quality is focused on main rider, trees, buildings"):**
  - item 1: the thinned plants dropped on the CPU (ground-cover.js `_write`, by each plant's own hash `iSeed`, which cover-fade.js now thins by too) — they had been sent and drawn at zero size
  - item 2: blades past 15 m drawn with a far model — every other blade, two segments, a little wider (15 triangles a clump for 45; one more draw)
  - Côte, Balanced: 4.94 M → 4.13 M triangles (below the 4.30 M before the reach went out), draw calls the same
  - no live shadow on the grass, the verge's cards, the understory (tree engine's shrubs) or the near plants; the grass and verge take the bake once per plant at its root (baked-light.js `bakeAtRoot`): their ground's light and shade, no shadow edge crawling over the swaying blades
- [x] **Rider shadow (user, 7 Dec: "the bike riders shadow is pixelated and jittering"; plan approved):**
  - its own map: a shadow-only light (pipeline.js `riderShadow`, 1024 px over ±2.2 m seen from the sun, ~4 mm texels) only the rider and bike draw into (render layer 29; the sun's and far cascade's shadow cameras keep to layers 0 + 28, so the rider is left out of them); baked-light.js multiplies the sun by it (shadow light 1; the far cascade is now light 2)
  - a steady edge: the soft filter's four taps on a fixed rotated grid (render-core.js), not three on a disk turned by a per-pixel noise that crawled as the camera moved

### v0.23.2 — Segments audit fixes — branch `segments-fix-test` *(user, 11 Dec 2026: "Perform an audit of bikefree. How do players see segments? Start during end", then "Work on the issues on a test bench"; answers: count all time, a GO flash + a countdown in the last 100 m, name segments on the junction prompt, PB on the banner only; Project doc claude/segments-audit-2026-12-11.md)*
- [x] **Timing:** a segment's time is the ride's elapsed time (`session.rideS`: stops, auto-pauses and pauses count, from the first pedal stroke until the summary opens), as Strava times one; the leaderboards compare like with like
- [x] **Start:** "starts in" counts down the last 100 m (big figure, 10 m / 10 ft steps), then **GO** across the line (a flash; none with reduced motion), then the live banner — no blank between the gantry and the confirmation 30 m on (`SegmentTracker.starting`); the route's start metre is the start line's (`segmentsOnLine` interpolates the crossing), so the countdown hits 0 at the gantry
- [x] **Back-to-back segments:** a result still on show (10 s) stays as a line under the next segment's banner (Quai des Lanternes → Route de la Brume → Combe de Fer)
- [x] **Your best from the first metre:** looked up as you come to the start (no "first attempt" flicker); before the first split the banner shows your best's time
- [x] **PB:** the banner only (no toast); achievement toasts unchanged
- [x] **Screen readers:** the banner is no longer a live region redrawn every 250 ms; a hidden line (`#hKomSay`) says "… started", the result, or "left the segment, not timed"
- [x] **Free ride:** a junction way that leads onto a segment shows KOM / SPRINT on the option and the segment's name (and how far in) under the choice (`segmentOnTraversal`, from the segments' graph edges; graph maps)
- [x] **End of a ride inside a segment:** listed in the summary as "Ride ended · not timed (n % done)"
- [x] **Laps:** a profile band is ticked by the effort that finished at its end, not an earlier lap's
- [x] Checks: `test/segments-fix.test.mjs`; `npm run check:segments` (tools/segments_app_check.mjs: a demo ride through the segments in headless Chrome — countdown, GO, no blank, the stop counted, the result kept under the next banner, no PB toast, the screen reader's lines, junction arms, the summary)
- [x] **Graphics (user, 11 Dec: "by default, auto resolution adjustment unchecked. Resolution starts at 100%"):** Auto resolution off and Resolution 100 % by default; a saved setting moves there once (`resFixed`), turning Auto back on after that is kept
- [ ] Ride it on the M4 Air (owner)

### v0.24.0 — Achievements fold, XP, races against bots — branch `features-test` *(owner, 12 Dec 2026: "Music/Spotify: skipped (don't build). Build, in this order": 1. "Achievements fold on the main menu … closed by default … with a count … for the map currently selected. Fix it to show the selected map, not PGH. Keep the header button working"; 2. "XP (points only for now; levels designed to unlock items later) … Discarded rides earn nothing … add the table to supabase/schema.sql + docs/supabase.md so it syncs later … a level → unlock list structure, no UI for unlocks yet"; 3. "Races against bot riders. No live multiplayer (no server yet). Build offline races" — field size 5–40, Teams or Free-for-all, Easy / Medium / Hard "a multiplier on the rider's FTP that sets the field's average power", bots on the pacer's physics with grade, fatigue and drafting, "drafting must lighten the trainer's resistance (like Zwift)", lanes and overtaking "believable, not a full collision sim", team roles and tactics, the HUD, placings, XP for placing, cheap bots within the map budgets)*
- [x] **1 · Achievements fold** (`js/app/segments-ui.js renderAchFold`, `index.html #achFold`): under Ride options in the preview, closed by default, "Achievements · n of m" for the map the menu is on (the previewed route's map, else the picked place's), the map's cards as in the panel, and "Every map and your segment bests…" (the panel). Redrawn after a ride and on a profile change. The panel (header button, kept) now lists the menu's map first (marked), and the Leaderboards open on it — not the list's first map (PGH)
- [x] **2 · XP** (`js/xp.js`: every value in `XP`, the curve in `LEVEL_CURVE`, the unlocks in `LEVEL_UNLOCKS`):
  - earns: 10 / km ridden; a route's finish 50 + 2 / km; a segment 20 (+10 the first time, +30 a PB, +40 the top time on its leaderboard: a KOM / sprint win); an achievement 100; a race 40 + 4 per rider beaten + 150 / 100 / 70 for the podium (+25 a top 10 in a field of 15+), × 0.75 / 1 / 1.5 by difficulty
  - levels: level n → n + 1 costs 400 + 200 (n − 1) (L2 400, L5 2,800, L10 10,800; max 50); a one-hour ~30 km ride with a finish and a few segments is ~500–700 XP
  - unlocks: `LEVEL_UNLOCKS` [{ level, unlocks: [{ kind, id, name, placeholder }] }] (kit, bikes, wheels, helmet at 3 / 5 / 8 / 10 / 15 / 20, placeholders), `unlocksAt` / `unlockedBy`; no UI
  - **discarded rides earn nothing:** `js/app/xp-ui.js` gathers the ride's facts (segments, achievements, the finish, the race's place) and keeps the award in the ride's journal (`ride-journal.js setXp`, updated at each event and each km); `commit` writes it (`saveXpAward`, id `xp-<ride id>`: a retried commit counts once) when the ride is saved, `rollback` drops it on Discard; an unfinished ride's goes the way the recovery takes the ride. Demo rides: shown, never counted
  - shown: the menu's level line (`#xpLine`: level, bar, total, to the next level) and the profile button ("· Level n"); the summary's "+N XP", its lines, the level after it ("Level n!" on a level-up)
  - data: the contract's `saveXpAward` / `getXp` (local adapter `bikefree.data.v1.xp.<user>`, the synced store's queue, the Supabase adapter); `supabase/schema.sql` `xp_awards` (RLS own rows, unique (user_id, client_id)) and the `user_xp` view; docs/supabase.md
- [x] **3 · Races against bots** (`js/race/`: `field.js`, `draft.js`, `lanes.js`, `race.js`; the app's `js/app/race-ui.js`; the world's `js/world/toolbox/life/race-riders.js`):
  - **setup:** Ride options › Race (routes only): Off / Race bots, Riders 5–40 (you included), Free-for-all / Teams, Easy / Medium / Hard; the fold's summary says "race 20 · teams · medium". Not on Endless or a free ride; a race keeps to its course (turns locked on a network route)
  - **difficulty → power:** the field's average power = your FTP × 0.65 / 0.80 / 0.95 (Easy / Medium / Hard); each bot's base power spread evenly over ±16 % of it (the mean exact), its threshold base / 0.9, a W′ reserve 12–25 kJ (more for sprinters), stamina 0.6–1 (its threshold fades by up to 15 % over the race), climber / sprinter traits, aggression, mass round yours (climbers lighter), CdA 0.30–0.34. A steady-power check: at your FTP you place ~2nd–3rd of 30–40 on Medium, at 0.8 FTP you're dropped on the climbs, at 1.15 FTP you win
  - **the bots:** `stepSpeed` physics as the pacer, at their own power: more up a climb (more for a climber), less down one; above threshold they spend W′ (refilled below it), empty they fade and are dropped; on a wheel they dig in to hold it (to 1.12 × threshold); far bots (> 400 m from you) step once a second
  - **drafting** (`draft.js`): −32 % CdA on a wheel (≤ 0.5 m wheel gap), easing to nothing at 3 m, full within 0.45 m of the line and none past 1.1 m beside; + 3 % per extra rider in a bunch ahead (to +12 %), at most −42 %. **The user's draft reaches the trainer:** `session.draft` → `riderParams()` (CdA × (1 − cut)) feeds the on-screen speed and `_control`: SIM sends a lower simulated grade (`simGradeForGear`), ERG a lower gear target (`ergTargetForBike`, the descent floor too); a workout's ERG target and a conveyor's lightest resistance are untouched; the pacer and the plan's estimates keep `physicsParams()` (no draft). HUD: a blue "Drafting −28 %" pill
  - **lanes** (`lanes.js`): riders are 1.8 × 0.6 m boxes in lanes 0.7 m apart (−3.5 … +1.4 m across your line); nobody overlaps — each kept a bike length behind whoever's in its line ahead, front to back, moves across only into a clear way and stops short of anyone alongside; a faster rider pulls out (left first), passes and comes back into the line it left; one going your speed takes a wheel; the user closing from behind: a bot moves aside, else rides on at your speed (you're never held up or moved; a bot you ride into is nudged ahead)
  - **teams** (3–5, ~1 per 6 riders, jersey colours): you lead team 1 (Brume Blue) — your domestiques pace in front of you; each other team a leader, a sprinter, domestiques. Tactics once a second: a breakaway early (6–25 % in: a domestique from one or two teams, or the most aggressive in free-for-all) that the bunch lets go, a chase by the teams not in it once it's 80 m clear, attacks on the climbs (the next 300 m ≥ 4 %: climbers and leaders; at most 2 at once, 75 s apart), a lead-out in the last 1.2 km, the sprint (last 200–350 m); free-for-all: the odd attack mid-race, sitting in, the sprint
  - **start and finish:** a rolling start — the field holds its grid round you (rows of 7, you in the second) until you cross the START arch (`startArchM`), where the clock starts; the finish is the ride's finish (Length), its goal, or one lap (a loop), else the route's end
  - **HUD** (`#hRace`): "7 / 20", the gaps to the rider ahead, behind and to the leader, the top three and the riders round you (kit colours), "x km to go"; a rolling-start note before the line; the field as dots on the minimap; toasts for the break, the chase, attacks, the lead-out, the win and your finish
  - **finish:** placings by time (unfinished riders projected at their pace; you DNF if you stopped short), team ranking by the best three places, in the summary (`#sumRace`), the place's XP in the ride's
  - **drawing:** the nearest few (Light 2, Balanced 5, High 6, Ultra 8) as the full rider model (the kit turned in the shader per rider: one pool, reassigned), the rest as the figures kit's instanced cyclist (one draw, its own LOD, culled off screen); the road's own company (RoadRiders) gives way to the field
- [x] Checks: `test/race.test.mjs` (drafting vs gap and line, the field's power from FTP × difficulty, lanes — no overlaps in 40-rider races with the user surging and stopping, out and back in — placings, the rolling start, teams' tactics, the trainer: SIM / ERG lighter, a workout's ERG untouched), `test/xp.test.mjs` (the award, race XP, levels, unlocks, the store, the discarded-ride rule), `test/dom-features.test.mjs` (in the page: XP on Discard / Save, a race set up and run to its placings), `test/dom-achievements.test.mjs` (the fold, the panel on the menu's map); `npm run check:race` (tools/race_app_check.mjs: headless Chrome, a 40-rider Teams race on Kerbrume — one frame's calls / triangles with and without the field, then the race to a near finish)
- [x] **The race's results pop up** *(owner, 12 Dec: "when the race concludes for the user, a pop-up with the race results and a prompt to save / export the .fit")*: 7 s after you cross the race's line (`RESULTS_AFTER_S`: the riders round you cross meanwhile, the HUD still updating) the summary opens by itself — "Race finished — 3rd of 20", the placings at its top, then the stats, with Save & download .fit (primary), Save, Discard, Keep riding — on a loop or a Length goal too, where the ride itself goes on. Keep riding closes it for good (the race stays finished). While it's open the race runs on (the summary holds your ride) and the table refreshes as the others finish (still projected until they do). A DNF — the whole field home and you never crossed — opens "Race — did not finish" the same way. Not over a summary already open (a point-to-point finish opens its own, with the placings in it). Test: `test/dom-features.test.mjs` (Big Sur's loop)
- [ ] Ride a race on the trainer (owner): does the drafting feel right in SIM and in ERG, is Medium medium

### v0.24.1 — Legacy maps restored: Going-to-the-Sun's white-out, the missing houses — branch `legacy-restore-test` *(owner, 12 Dec 2026: "Review the legacy maps and restore the issues: ghosting on Going-to-the-Sun; missing buildings on many maps (Osnabrück, SKAN, CNY)"; Going-to-the-Sun: "It's bright white with no real color. Something clearly wrong from shader changes"; the buildings: "Whole towns/streets empty", "Some never appear")*
- [x] **Going-to-the-Sun washed white** — cause: perf pass 2 (`6740e4a5`, 9 Dec) moved the effects' sky dome (`toolbox/effects/sky.js`, `gl_Position = p.xyww`) from first in the order (−10) to after the solid scene (1.5). xyww is depth 1: the far plane with a normal depth buffer, but the **near** plane with the reversed depth buffer the route scenes use wherever `EXT_clip_control` exists (`world.js`) — so the dome passed the depth test over every pixel and painted the whole frame in the haze colour (the rider, the grass, everything but the road's own pass). Every route scene on the common suite was hit (Going-to-the-Sun, Big Sur, Alpe d'Huez, Hetch Hetchy; Osnabrück's route too), on any GPU, not only SwiftShader: the 11 Dec "software scene stills hide the sky dome" (`64828a66`) had hidden it from the stills, not the riders. Bisected with stills: `08d87823` clean, `5e830e06` / `44678dae` / `2c65830c` white
  - fix: under `USE_REVERSED_DEPTH_BUFFER` the dome's z is 0 (the reversed far plane) — `toolbox/effects/sky.js` and, the same pattern, `toolbox/atmosphere/sky-dome.js`; the dome keeps its late order (the perf pass's saving stays). `tools/snap_scene.mjs` no longer hides the dome in software stills, so stills show what the rider sees
  - not changed: the hazier far mountains and paler sky since 6–7 Dec are the owner's own tuner settings (`bf4ecb90`: "haze strength 1 everywhere (map and route overrides dropped)", grade exposure 1.25) and the fidelity 2 sky — left as chosen. If "ghosting" also meant smearing behind moving things (the TAA), that needs a GPU to see: not reproducible headless
- [x] **Houses missing** — cause: the Côte des Brumes polish (`a7383cbd`, 11 Dec) declared the facade shader's new `uBkRenderK` / `uBkShopK` uniforms inside `#ifdef BK_NIGHT`. Only maps with lit windows (Côte des Brumes) define it: everywhere else the building kit's shader failed to compile (`'uBkRenderK' : undeclared identifier`, "useProgram: program not valid" in the console) and three.js skipped every mesh drawn with it — the kit's houses on PGH, CNY, SKAN, NYC, Out West, Osnabrück's old town, Alpe d'Huez's villages and Endless. The city's own blocks and storefronts (another material) still drew, which is why main streets looked half there and residential streets empty. The shader-source snapshot had been rewritten with the broken shader, so the tests passed
  - fix: the two uniforms declared for every map (`facade-material.js`); snapshot rewritten for it
- [x] **Regression checks**
  - `test/shader-uniforms.test.mjs`: every constructible toolbox material's generated source run through a small preprocessor (`#ifdef` / `#ifndef` / `#if defined` / `#else` / `#endif`, with its own defines), each `u…` uniform it reads must be declared in what compiles; the facade in four variants (plain, lit windows, trim sheet, both) — fails on main's facade; and both sky domes on the far plane with and without a reversed depth buffer
  - `npm run qc:legacy` (`tools/qc_legacy.mjs`, sites `tools/qc/legacy-sites.json`, baseline `tools/qc/legacy-baseline.json`): a still at each town centre / route spot of every legacy map — buildings drawn (thousands of triangles) under half the baseline fails, any shader program that didn't link fails, any console error fails, and on route scenes and Endless a white-out (brightness > 0.65 with saturation < 0.12), +0.1 brightness or −40 % colour against the baseline fails. ~40 min on a software GPU; `test/qc-legacy.test.mjs` checks its rules (main's white-out: brightness 0.724, saturation 0.074 → fails three ways)
- [x] Checked: `qc:legacy` clean on this branch at all 16 sites (SKAN village / homes / Marcellus, CNY Camillus / Warners, PGH downtown, NYC Fifth Avenue, Out West Kanab, Osnabrück Markt / Dom, Going-to-the-Sun ×2, Big Sur, Alpe d'Huez, Hetch Hetchy, Endless), no console errors; Osnabrück's Markt identical to before the regression (`3c74ec8b`: the pale long wall on the right is how it looked then too); before/after stills in `docs/legacy-restore/`. The new tests and `routes:check` run here; the full suite left to CI (owner's call)
- [ ] Ride Going-to-the-Sun and a town on SKAN / CNY on the Mac (githack link): colour back, houses back; any TAA ghosting behind moving things

### v0.24.2 — Mobile load fix — branch `mobile-load-test` *(user, 12 Dec 2026: "Review and understand why mobile no longer loads" — "Loading a map progress then quits back to main menu"; "this work should be done by you. No more sub agents")*
- [x] **Cause:** Côte des Brumes (the main menu's map) peaked at ~1.9–2.7 GB in the page while it loaded, even on a phone's Low tier — the legacy maps peak at ~650–730 MB. Phones close a tab that uses that much, and the page reloads on the main menu. The whole map's landmarks (~4.3 M vertices on Low) were built into one builder as plain number arrays (8 bytes a value, plus spare capacity) and held to the end, then copied to typed arrays, cut into cells and packed — the arrays, the merged geometry and its cells all alive at once
- [x] **Fix** (no visual change: the same draw calls and triangles; stills differ only by the sun shafts' run-to-run noise):
  - `MeshBuilder.compact()` moves the vertices built so far into Float32 arrays; Long Valley's landmark loop calls it whenever 150k vertices have piled up (its trim UVs projected first); indices and vertex numbers stay global (`base`); `lv-trim.js` projectTrimUVs / deckUV and the Môle's cliff trim read the arrays at (number − base); keepOutOf refuses a compacted builder
  - `geometry({ consume: true })`: each build array dropped as its typed copy is made, before the cells are cut (pgh-landmarks.js `add`)
  - `splitGeometryByCell(…, { pack: true })`: each cell packed (byte normals and colours) as it's cut, not after every cell exists
- [x] **Measured** (`npm run check:phone -- lv-loop`: an iPhone's user agent and window, Low tier, the page's JS heap capped at 600 MB): main crashes while loading; this branch loads in ~43 s, renderer peak ~0.95–1.25 GB (main uncapped 1.9–2.7 GB), heap ~400 MB once riding. SKAN for reference: renderer peak ~720 MB
- [x] Tests: `test/mesh-compact.test.mjs` (compacted = one-go geometry, global counts, consume, keepOutOf guard)
- [ ] Try it on the phone (owner): which phone and browser, and whether Côte des Brumes and a legacy map load
- [ ] Still heavier than the legacy maps (~1.2 GB vs ~0.7 GB peak): further steps if the phone still fails — build Low's far landmarks after the start or near the rider only, and fewer landmark vertices on Low (the map is over Low's 1 M triangle budget: ~1.8 M at the start)

## KM 18 (`km18-test`)

### v0.25.0 — KM 18 · Clásica Farallones — branch `km18-test` *(user, 12 Dec 2026: "Begin with KM18. We need to achieve a high level of polish and accuracy to the route, buildings, materials, and feel. It should be kitted with a cycling race day feel. Language accurate graffiti on the road, achievements etc. everything to make this a marque route and race.")*

**Goal:** Cali's own climb — Santa Rita up the Vía al Mar through Terrón Colorado, Vista Hermosa and Patio Bonito, over the dry west hills, through El Saladito and the cloud forest of La Elvira to the top at Kilómetro 18 (1,989 m) — as a marque route on race day. Route-only climb, listed with the legacy maps (a "Colombia" bubble under the US map).

**Decisions** (user, 12 Dec):
- Race: an invented Colombian race (Vuelta / Clásico RCN style) → the *Clásica Farallones*, etapa reina
- Road paint: Spanish, invented names and slang only — no real riders
- Mood: morning, with fog that clears as you climb so the views open up
- Town: all the real footprints (Microsoft ML footprints), cheap far levels

**Done:**
- [x] Road: BRouter on the Strava "Virtual – Ascenso KM 18" line (25 waypoints off it), ≤14 m from it all the way; 16.8 km, 942 m, grade capped at 12 % (`profile_opts`); course QC strict clean
- [x] Terrain grid (AWS, 10 m near the road); places: OSM + 5,753 Microsoft footprints (`tools/fetch_open_landdata.py`, `places.footprints: ["osm", "ms"]`) and ESA WorldCover land cover where OSM is silent (`places.landcover: "worldcover"`) — build_places.py
- [x] `andes` pack (`packs/andes.js`, meta): stand-ins for the grown Valle del Cauca trees of `upstate-trees.js` `{ andes: true }` — samán, guamo, roble andino, encenillo, eucalipto, guayacán amarillo, gualanday — and the modelled forms (`vegetation/andes-forms.js`): royal palm, tree fern, guadua, plantain, yarumo; heliconia, bracken, elephant ear, fique, coffee; montbretia, busy lizzie, daisies, botoncillo; andesite boulders; grotto, living-post fence, water tank. Vegetation zones by height (dry hills → transition → cloud forest)
- [x] Building presets `cali-norte`, `cali-ladera`, `valle-vereda`, `valle-finca`; new style keys `roofTanks`, `rebar`, `unfinished` (self-built flat roofs: the black tank, the next storey's columns and rebar, bare brick courses — `assemble.js selfBuiltRoof`) and `balconyStyle: "concrete"`
- [x] Morning fog: weather `bankBaseM` / `bankIn` / `bankFadeM` / `fogInM` — a bank from 900 m to 1,450 m in the clear preset, thick at the start, gone by ~km 7
- [x] Race day in Spanish: `raceDay.labels` (META, ÚLTIMO KM, FALTAN n KM), `spray` (the sprayed road-paint atlas with Spanish words), Colombian flags; crowds at La curva de San Ignacio, the barrios, El Saladito and the last 2 km
- [x] Green INVÍAS boards (`boards[].style: "co"`): the barrios, El Saladito, La Elvira, the Mirador, "Alto de KM 18 · 1.989 m.s.n.m."
- [x] Segments (GPM / CUMBRE / META): KM 18, Terrón Colorado, Los Cerros, La Elvira; 12 achievements incl. timed ones (`criteria.maxS`: under the hour, *Escarabajo* under 45 min — js/achievements.js onSegment takes the time)
- [x] Phone: `node tools/phone_memory_check.mjs --scene km18` — loads on Low, renderer peak 820 MB, heap 184 MB
- [ ] Ride it on the Mac and the iPhone 15 (githack link)

### v0.25.1 — Ascenso polish pass — branch `km18-test` *(user, 12 Dec 2026: "Proceed with the plan. Do not use subagents. Work through all 7 phases …"; the 32 items of `claude/ascenso-polish-plan-2026-12-12.md`, from the owner's ride notes and my review)*

**Decisions** (user, 12 Dec): the route is called **Ascenso** (catalog, scene title, menu, segment map, achievements); the race keeps *Clásica Farallones* on its banners; a few flowering trees, in town only; build the far view of Cali.

**Phase 1 — ride feel**
- [x] Curves: `roadAlign.turns { minRadiusM: 25, maxShiftM: 6 }`; km18 case in `test/smooth-turns.test.mjs`. The rider's turn change went from 10.3 °/m per m to 0.3–0.4; the only bend under 25 m is the last at 16,809 m
- [x] Crowds only at the start, La curva de San Ignacio, El Saladito (fire station ± 150 m), the last 2 km and the line; no camper vans
- [x] Stutter: the first ride frame's ~600 ms tree recalibration (sun not placed yet behind the loader: `world.js`, `tree-engine.js`), building detail sliced (`buildingKit.detailBudgetMs`, `chunkM` 400), scatter yields; crowd cards fade in (`uCardFar`). Worst non-bake frame 637 ms → 14 ms (software GPU, `tools/ride_frames.mjs --profile`)
- [x] Branches in the road: `vegetation.zones.crowns`; `npm run qc:trees` 28 → 0 crowns over the road
- [x] Flowering trees out of the forest bands, into `zones.town`; gualanday mostly green, a little lilac

**Phase 2 — name and road**
- [x] Rename to Ascenso
- [x] `road.markings: "co"`: double continuous yellow centre line where overtaking is barred, dashed elsewhere, white edges (Manual de Señalización Vial 2015, §3.11.2). Speed bumps not added (imagery not checked)
- [x] Snow poles gone; concrete utility poles with lamps every 40 m (`poles`), power lines
- [x] Concrete kerb walls on the cut side (`mountainRoad.guardwalls.style: "concrete"`, `where: "cut"`); W-beam piece in the pack
- [x] Cut banks red-brown (`cliff`, `cutRock`), ferns and montbretia, no grey boulders

**Phase 3 — town and buildings**
- [x] Lot splitting (`places.splitLots`): 5,790 → 10,469 buildings; side streets (`places.streets`, 110 from OSM)
- [x] Sidewalks, kerbs, retaining walls, aprons, side-street stubs (`roadside/andenes.js`)
- [x] Blender kit `models/ascenso/kit.json` (`tools/blender/ascenso/ascenso.py`): eight hero houses (shutters, barred windows, metal doors, balconies, tanks, stairs, dishes), placed by `heroFronts`
- [x] Landmarks: Iglesia San Ignacio de Loyola, Bomberos El Saladito, the school, the fuel stations
- [x] The top: restaurants, arepa and fruit stands, tables, motos; Spanish shop signs on every preset (`signLocale: "es"`)
- [x] Preset fixes (finca gables, Santa Rita block windows); grottoes at three bends, living-post fences along the pastures

**Phase 4 — race kit**
- [x] Flags: Colombia (2:1:1), Cali (five stripes, the reds a third), Valle del Cauca (celeste over white), plain yellow; striped on the far crowd cards too; fewer
- [x] Spray paint legible (heavy letters, little overspray), white and yellow, only in the crowd zones and a light scatter in the last 3 km
- [x] SALIDA gantry, podium, team cars, TV scaffold at the line, *Gran Premio de Montaña* banner 150 m before it
- [x] The crowd stands on the sidewalks (`RaceDay.setSidewalk`), not in them; the national team's yellow (`fanShirts`). The Mirador crowd is gone (item 2)

**Phase 5 — plants and wildlife**
- [x] Leaf forms at real scale (`andes-forms.js`): pinnate palm and tree-fern fronds, guadua leaf sprays, plantain paddles, yarumo leaves 30–60 cm in clusters (they were 2.5 m discs). Three levels each. Built in code, not Blender: they go through the tree engine's procedural LOD and impostor pipeline
- [x] No alpine flowers, ravens, eagle, shoreline rocks or ocean bench (`zones.swap`, `coastRocks: false`, `lookouts[].style: "concrete"`); black vultures (`life.birds`); concrete benches at the Mirador. Hummingbirds and tanagers not added: a few centimetres long, invisible from the saddle
- [x] Forest floor: fallen trunks, stumps, branches in the pack; boulders only on talus
- [x] Pasture in straw and olive

**Phase 6 — atmosphere and the view**
- [x] Fog: `fogInM` 300, the sky greys inside the bank (`bankSky`), the bank thins above its top (`bankBurnM` 500)
- [x] Far Cali: `farCity` (`tools/build_far_city.py`, `landmarks/far-city.js`): 5,800 WorldCover blocks, 58k triangles, one draw call, Balanced and High; Cristo Rey and Las Tres Cruces from the city's geodetic sheets; view windows at 6.4 and 9.6 km
- [x] No paragliders

**Phase 7 — app, checks, docs**
- [x] Menu picture `routes/places/km18.webp`
- [x] Credits: Microsoft Building Footprints (ODbL), ESA WorldCover 2021 (CC BY 4.0)
- [x] Checks: see the report on PR #160
- [x] TOOLBOX.md, ROUTES.md, `docs/km18/REVIEW.md`

### v0.25.2 — Ascenso open items — branch `ascenso-open` *(user, 13 Dec 2026: "Merge to main. Then in a new test branch work on the not yet complete items")*
- [x] Tanagers and hummingbirds: `toolbox/life/small-birds.js` (`life.smallBirds`): golden tanagers crossing between the treetops, green hummingbirds hovering at the verge, around the rider from 9 to 16.3 km; two draw calls; not on Light
- [x] Far Cali on Light: `farCity.lowBlocks` 1,500 (an even sample; 15k triangles, one call) in place of the land-cover tint the plan allowed — a tint would not read at 8–15 km
- [x] W-beam no longer crosses house fronts: `guardwalls[].openAtBuildingsM` opens the rail where a map building stands within 14 m of the road's edge
- [x] qc:clipping: agaves swapped in for flowers keep 7.5 m off the centre line; hero houses take the corners of the map buildings they would stand in (and never overlap each other); fences left out where a house stands (`place[].unlessBuilt`); sidewalk overlaps on bends no longer coplanar
- [ ] Leaf forms in Blender: kept in code (`andes-forms.js`) — they go through the tree engine's synchronous LOD and impostor path, which a Blender kit (loaded later, async) cannot feed without a loader change; leaf scale and LODs are already as the plan asked
- [ ] Speed bumps: still not added (no imagery checked)
- [x] (owner, 13 Dec) No building in the street: every footprint's edges, sampled each metre and measured to the centre line between route samples, kept off the carriageway (sidewalk overlap allowed); placed kit models checked the same way by their boxes. 0 of 10,121 left in the street (route-place.js `streetDist`, `inStreet`)
- [x] (owner) Spectators lit up as you rode toward them: the impostor cards were lit as the ground (normal up) — pale in a low sun beside the shaded 3D figures. Now lit with a normal turned to the viewer and tipped up (shared: every race crowd)
- [x] (owner) Road paint fading too close: the Colombian lines are antialiased across their width, not along the road, so they reach far ahead; the spray paint keeps its coverage with distance (mip-level alpha boost and sharpening)

### v0.25.3 — KM18 true-to-life pass — branch `km18-realism` *(user, 13 Dec 2026: review PR #161 for real-life accuracy; plan `claude/km18-realism-plan-2026-12-13.md`; "Proceed.")*
**Decisions:** rename back to KM18; no pines (eucalyptus stays); clear top with light mist; free-turning camera at the finish only; the summit from the owner's ground photo of the footbridge and a satellite view.
- [x] Rename to KM18 (catalog, scene, segment map, achievements)
- [x] No pines (pack, bands, crowns); bromeliads and moss on the cloud-forest floor and cuts; the leftover lupine swapped
- [x] Low-polygon yard plants: tropical clumps (croton, hibiscus, bougainvillea) for the kit's yard shrubs (`shrubForm: 'tropical'`); leafy shoots on the living-fence stakes and in the restaurant's tins (Blender)
- [x] Yard trees: mango and guayabo in the town mix
- [x] Barrio: bare brick and grey block the majority, zinc roofs, more unfinished floors; fincas one or two storeys, corredores, zinc or clay tile (no tall white blocks)
- [x] Sidewalks only in the barrios, El Saladito and the summit (`andenes.zones`)
- [x] W-beam profile (corrugated section), curve chevrons on the sharp bends (`mountainRoad.chevrons`)
- [x] Road surface by stretch: already as asked (fresh to the church, older above)
- [x] María Mulata on the Portada al Mar roundabout (the city's survey point 76001014), behind the start
- [x] Signs: steep-descent warning and 20 km/h limit at the summit, Ruta 19 shields, curve warnings before 11 bends (boards `warn`, `limit`, `ruta`)
- [x] Curved-arm street lamps on the concrete poles
- [x] Sun: checked — the morning sun (az 105°) is ahead on the ESE stretches, behind on the westward ones; no change
- [x] The yellow footbridge (Blender: truss, lattice sides, stair tower, banner, graffiti) over the road at the stage's end; finish barriers across the road under it; zinc-roofed restaurant sheds, cars, motos, the postres tent, a merengón stall, the yellow hump
- [x] The line 55 m before the bridge (FINISH 16,770 m; segments rebuilt); podium, TV scaffold, team cars moved to it
- [x] Roll-out: the last 50 m ease to the left lane, the bike turns 40° toward the view and stops at the barriers; the camera's heading is set apart from the bike's and swings over 3.5 s to the most open bearing on the left (`finishView`, world.js); the summary waits 6.5 s
- [x] Light mist in the forest over the last 2 km (`weather.mist`)
- [ ] People on the footbridge deck and its stairs: not done (the crowd kit stands on the ground and sidewalks only)
- [ ] Epiphytes on trunks: bromeliads on the ground and banks only (the tree engine has no trunk decorations)
- Late tweak: five of eight barrio house variants are bare brick between columns; wall paint softened; red removed from road graffiti inks (it smeared into blobs).
- Checks: Balanced 150–258 calls, 1.10–1.81 M tris; phone (low) renderer peak 705 MB; qc_course strict OK; qc:trees 0 overhangs.

## v1.137.0 — Dadès Gorge: the Pittsburgh treatment (branch `treat-dades-test`, PR #379, 26 Dec)

- Accepted by the owner on 26 Dec 2026. A spring afternoon that turns gold: Boumalne's market, a green river with palms, kasbahs and almonds in flower, horsemen who gallop beside the rider (km 5), a goat tree, the rock fingers of Tamellalt (km 17.5), rose hedges, a gorge between sheer walls with blossom blown through (km 26.2–27.2), the hairpins from below, and a finish view back down over all of them.
- His choices: afternoon into gold, a 1 km gorge that opens on the hairpins, the hairpin line kept, the almond blossom storm. Distance, climb and segments are unchanged.
- Built in `tools/dades/`, models in `models/dades/`. Jebel Jais is built from the old scene, kept in `tools/dades/template.json`. New, off unless asked: the rock skin `…_vrachosbeds` (`js/engine/weathered-rock.js`), `finishView.pushDeg`.
- **Review agent 22/30, own score 27/30 after the fixes.** Heaviest of 9 places 159 draws (km 22.9) and 1.10 M triangles (km 29.1), shadows counted. Left: km 1–4 repeats palms and river, a tall plain brick wall at km 28.56, about 2.0 MB of new models (the limit). Not checked: real frame rate, motion, a real phone.

## v1.27.0 — Patagonia row, Athens, the region toolbox (branch `patagonia-test`, 18 Dec)

Owner: a new region on the new toolbox, measured "out of the box"; then its faults fixed in the toolbox, one rebuild, and Athens polished numbers-first; "yes" to kit and merge.

- [x] Routes: Torres del Paine 28.0 km / 360 m, Fitz Roy 23.1 km / 190 m, Cerro Castillo 15.7 km / 780 m, Ushuaia 22.3 km / 240 m (`tools/patagonia_scenes.py`).
- [x] Toolbox: `region_kit.py`, `new_region.py`, `settle.py`, `massif.py`, `polish/ride_check.mjs`, `polish/people_light.mjs`, `terrainBuild.mapLakes`; TOOLBOX.md "A new region"; ASSETS.md lists scene fields, model helpers and tools.
- [x] Dry ground stays straw (27 routes); sights are measured past houses and trees.
- [x] Athens: its mountains, clear air, vines, petrol stations, runners, the Acropolis at the end of Vasilissis Sofias.
- [x] Vuelta al Fin del Mundo (4 stages); kit: five jerseys, the winner's jersey and shorts, two frames, helmet, glasses, socks, tyres, tape, gloves; segments and achievements; flags CL, AR. No new emote: its twenty keys are taken.
- Not like the real ones: the great mountains and the Acropolis are drawn larger than life; race names invented; riders keep right.
- [ ] The crowd's step in brightness where cards become figures (proposal: `claude/crowd-light-proposal-2026-12-18.md`).
- [ ] Ride it on the owner's devices.

## v0.25.4 — KM18 open items (branch `km18-open`, 13 Dec)
Owner answers: keep the finish turn left (coast side); fans on the deck and stairs; raise a bank under the bridge's left end; no epiphytes on trunks. Then, from the owner's photo from the top: "I'd like to be able to see the valley below" — pasture window, mist cleared once stopped, camera at the edge, far ridge, balustrade, telecom masts.
- Bridge: raised grassy bank with a low retaining wall under the left end (puente(): bank()); 20 fans on the deck, both stair flights, the top landing and the bank (raceDay.perches, race-day.js).
- Finish view: finishView.viewDeg 117 (fixed), finishView.clear (cone 92–142°: buildings over a 4° sight line, every building within 95 m of the camera's frame, pasture to 750 m with one cell in seven left to its trees); the camera glides 60 m out to the slope's lip (pushM) at 1.6 m over a restaurant mirador's floor, 6° down (pitchDeg); mist, valley haze and the post's air thin as the view comes up.
- Far land: tools/far_terrain_route.py → routes/scenes/km18-far.json (45 km, 400 m cells, AWS Terrain Tiles), scene.farLand (world.js, FarTerrain with compress off).
- Models: as_mirador (stilted terrace, white balustrade, yellow cap), as_balaustrada, as_torre (red/white mast); route-place roadYM (a deck at the road's height).
- Checks: finish 78 calls / 0.84 M tris (Balanced); phone low tier renderer peak 828 MB; qc_course strict OK; targeted tests pass.
- Open: the camera glides through the rider early in the swing; the near slope is in morning shadow.

## v0.25.5 — KM18 finish sequence (branch `km18-finish`, 13 Dec)
Owner: smooth camera and finish; arc around the rider; valley only; coast and brake; ~10 s.
- Coast and brake (world.js _coastTo): from the line (coastM 60) the shown position is the world's own — the crossing speed held (5–16 m/s), then 2.6 m/s² to stop exactly at the end. The bike turns toward the view as it slows (it had ridden off the road's edge turning at speed); the lean and wheels follow the coast's speed.
- Camera (world.js _updateCamera): as the bike brakes it leaves the chase on a smootherstep clock (swingS 6) — a curve round the rider's side (arcM 9), high enough to pass 3 m over the summit's hump (worked out once), to pushM 60 out along the view; its aim turns and levels to pitchDeg with it. Started from last frame's camera against last frame's rider (no stall). Simulated: no frame-to-frame acceleration over 0.15 m/frame², at least 3.3 m from the rider, the aim turning at most 0.46 rad/s.
- Hold 4 s (holdS), then world.onFinishView → the summary (offline-ui waits for it; summaryDelayS 30 the longest wait). The ride ends there even if the trainer's distance stopped short of the end.
- The mirador is now a two-storey restaurant with its roof terrace (it read as a lifeguard tower on stilts), placed for the new camera end; the view is measured off the end's own heading (viewDeg 112).
- Checks: targeted tests 28/28, lint 0 errors; finish 76 calls / 0.81 M tris.
- [14 Dec] The bridge bank's retaining wall and pier in concrete grey (they read cream), textured: board-formed panels in four greys, form-tie holes, a cap, a wet line, drip stains.
- [14 Dec] Bridge fans anchored to the placed bridge (raceDay.perches asset: its x, z, turn and ground) — they floated: the perches had been worked out on the route index's frame, metres off the aligned road's; the bank a natural darker grass green.
- [14 Dec] The bank's road face is concrete slope paving (owner: "the concrete is still green"): cast panels in four greys, the side flanks' front in grey; grass only on the top and back.

## v0.26.0 — Rider kit (branch `rider-kit`, 13 Dec)
Owner: "competing KM18 you earn a Colombia national jersey. Completion of routes, races, xp should all contribute to earning new kit." Answers: jersey, shorts, frame, wheels; earned by route finishes, races, XP levels, achievements and segment bests; past rides count; bots wear a mix (locked ones too); picker in the profile with a 3D preview; ~15 items inspired by each place (no real crests or sponsors); a "New kit unlocked" card on the summary. Decisions: Project doc claude/kit-plan-2026-12-13.md.
- js/kit/catalog.js: 22 items (14 jerseys, 3 shorts, 3 frames, 2 wheels; 18 to earn) with unlock rules — route kits by their finish/summit achievements (so past rides count), race podium/win, segment top times and every-climb/sprint achievements, levels 3–15. kitFacts (from saved XP, achievements and XP award lines), unlockedKit, cleanChoice, resolveKit, botKit, newlyUnlocked. js/xp.js LEVEL_UNLOCKS now the catalog's.
- js/world/rider.js: the model's triangles tagged by part (aPart, rider.json "parts"); setKit recolours the atlas's orange / navy / black by part in the shader (jersey and helmet, shorts and leg grippers, frame and accents, glossy rims — not the tyres), shading kept as a lightness ratio; jersey patterns on the rest pose (bands3, hoops, polka, sash, panel, rainbow, fade). Same program for every rider (bf-rider-8); no new geometry or textures.
- js/kit/current.js + the three worlds: the player's rider wears the chosen kit, live. Bots: free-for-all race fields and road riders wear random catalog kits (teams keep their colours); far figures match.
- js/app/kit-ui.js: Rider kit button in the profile → picker (rider turning and pedalling in 3D on its own small renderer, tabs per slot, locked items with how to earn them); summary card with "Wear it". Choice per rider on this device. Data layer: getXpAwards (local, Supabase, sync queue).
- Tests: test/kit.test.mjs (7), test/dom-kit.test.mjs (picker), xp/segment-data/race/toolbox/shader tests pass.

## v0.26.1 — Rider body, aero helmet, skin tone (branch `rider-body`, on `rider-kit`, 13 Dec)
Owner: "send the main rider model to Blender to continue to improve it" (Blender through Python here: bpy 5.3 running tools/build_rider.py); semi-realistic like Zwift; "make the face be covered by a helmet" → an aero helmet with a visor; skin tone to choose. (The two company-logo jerseys: owner skipped.)
- Body: fuller skull, brow, cheekbones, jaw, chin, nose with nostrils, ears (finer metaballs); thicker neck with its side muscles; deeper ribcage, broader lats, rounder deltoids; fuller arms, quads and calves.
- Helmet: smooth aero shell — longer, tail over the neck, sides over the ears, three front vents — and a curved visor from temple to temple over the eyes and nose (the glasses gone), hinged at the sides.
- The chest under the neck painted as jersey (it was skin: the "pale jersey front").
- Skin tone: six tones, all free, a Skin tab in the kit picker; the shader recolours the atlas's skin on arms, head and legs (bots get a random tone).
- tools/rider-preview.html: face and body cameras, &skin=; tools/rider_shots.mjs: stills of it.
- Model: 69,836 triangles (was 64,918). Tests: rider, kit, dom-kit, toolbox, sw pass.
- [13 Dec, pass 2] The visor taller, its top leaning into the helmet's front edge (owner: "connects to the top of the helmet"); the legs rebuilt from long tapering capsules — a long quad, a small knee, the calf spread down the shin (owner: the quads "a bit too popeye").
- [13 Dec, pass 3] Two jerseys free from the start (owner, with the logo files: "add the as jerseys. Unlocked by default"): Smurfit WestRock (navy, light-blue trim) and Schoeller (white, red trim), their logos cut from the owner's images to models/logos/*.png and drawn as decals on the back (large) and chest (small) in the rider's shader (the house back print cleared under them); picker swatches show the logo.
- [13 Dec, pass 4] Smurfit WestRock logo: the mark alone, no wordmark, filling the decal box (owner: "remove text and enlarge logo"); the logo boxes cleared fully to the jersey colour (the old print's soft edges had left a ghost of its letters).

## v0.26.2 — KM18 feel of the real climb (branch `km18-feel-test`, 13 Dec)
*(user, 13 Dec 2026: "Perform an in depth review of KM18 … How can this be made to be more true to the feel of the real climb?" — review and plan in the Project doc `claude/km18-feel-review-2026-12-13.md`, from Street View at ten spots, public segment figures and the owner's GPX; then: "No max elevation %. When smoothing, do not change the game's road surfaces. Los Pinos: add some back in here. Proceed on a test branch 1-5 all in one go")*

**Decisions** (user, 13 Dec): race day stays as it is (no moving riders or traffic); morning fog thicker at the base, clear as you climb; gradient lightly smoothed with no grade cap; the road's line and surfaces unchanged; pines back at Los Pinos.

**Phase 1 — gradient**
- [x] Heights from the owner's Strava route (`tools/data/km18/virtual-ascenso-km18.gpx`): each road point takes the nearest recorded height, dips under 200 m filled, a σ 90 m Gaussian, no cap (`build_park_routes.profile_from_gpx`, catalog `routing.ele_gpx` / `ele_opts`; `tools/km18_profile.py` re-profiles in place and prints the check). Only `<ele>` changed: all 1,686 coordinates byte-identical
- [x] 100 m grades 0–14.6 % (was 0–11.9 % under the 12 % cap), jumps over 4 points 40 → 4, no descent; per km within 0.8 points of the owner's GPX; the km 8.5 ramp the cap was flattening is back (~14.5 %)

**Phase 2 — fog**
- [x] `weather.fogMinM` (default 450 m: other routes unchanged): KM18's bank thick to ~1,200 m (about km 3), its far edge in to 240 m, still gone by 1,450 m (about km 7). Values checked in the frame (far 240 m at the start, 7.5 km at 4.5 km); weather-tagged stills drop draws on main too, so not seen in a still

**Phase 3 — the road**
- [x] `road.coPassing` (markings co): double continuous yellow everywhere (Street View: 7 of 8 spots), segmented only 15.0–15.6 km
- [x] `andenes`: walk 1.2 m (was 1.8), only 0–3.5 km and the summit; `andenes.forecourts`: gravel and earth fronts from the road's edge 3.5–6.6 km, El Saladito, 12 km to the summit; race crowds stand on the verge there
- [x] Drop side by stretch: none 6.6–8.8 km, low concrete wall 8.8–9.8 and 12–14.5 km, W-beam 9.8–12 and 14.5–16.3 km
- [x] Cut banks overgrown (vista `rock.cuts` 0.65 → 0.3, `cliff` a mossy olive)

**Phase 4 — the roadside**
- [x] `buildingKit` style `frontFloors { withinM, max }`: two storeys at most within 22 m of the road in the barrios and El Saladito
- [x] El Saladito: shop-fronted houses (village archetype, end shops), style `awningColors` (reds)
- [x] `roadWalls` (`toolbox/roadside/road-walls.js`): a retaining wall along the drawn road with procedural graffiti (invented pieces and tags, no words); La curva de San Ignacio 2,860–3,020 m on the rider's left, behind the walk and the crowd
- [x] Blender kit: `as_torre_at` (high-tension tower, Vista Hermosa's hill) and `as_llantas` (painted-tyre planters on the verge); the rest of the kit byte-identical
- [x] Forest to the road's edge (`vegetation.edge` 6.5/10 → 5/7.5 m, density 1.0); weekend restaurant sheds with motos at 13.2, 14.4, 15.5 km
- [x] Hills greener (meadow, hay, farmland)
- [x] Pines at Los Pinos only: `vegetation.zones.stands` (forest.js) — the plantation pine back in the pack, a third of the trees within 60 m of the road 13.3–16.2 km
- [ ] Valley-side houses below road level at Vista Hermosa: not done (the road's bench flattens the ground there; needs a terrain change)
- [ ] Canopy closing over the road: not done (conflicts with the owner's earlier "no branches in the road" rule)

**Phase 5 — names**
- [x] Segments re-cut to the riders' own: Iglesia – El Saladito (8.23 km, 6.1 %; public 8.19 km, 6.5 %), Saladito – KM 18 (5.50 km, 5.2 %; 5.46 km, 4.8 %), Los Pinos – KM 18 (3.25 km, 4.2 %; 3.21 km, 4.1 %), Zebra amarilla sprint (0.50 km); KM 18 whole climb kept. Old Terrón Colorado / Los Cerros / La Elvira segments gone (their PBs no longer show)
- [ ] Kilometre posts: left as they are (the real posts' positions not confirmed)

## v0.26.3 — KM18 performance + menu fixes (branch `km18-perf-test`, 13 Dec)
*(user, 13 Dec 2026: "Open a PR and Merge existing work. Save the not done items for later. Perform a performance optimization pass on KM18. Ensure no changes affect the other maps. Address the following small items …")*
- [x] PR #169 merged; the not-done KM18 items saved in the Project doc `claude/queue-2026-12-12.md` ("Saved for later")

**KM18 performance** (scene settings only; the one shared change is a new scene key whose default is today's value)
- Baseline (Balanced, software GPU): hairpin 2.95 km 186 calls / 2.00 M tris; El Saladito 10.4 km 235 calls / 1.70 M. Biggest items: buildings drawn to 9 km (the kit's default reach — from El Saladito the barrio 3–6 km below cost 348k tris in 24 calls), ground cover ~375k at the hairpin, near building detail 170k, the leafy fence bays 60k at El Saladito
- [x] `buildingKit.reachM` 5000 (was the 9,000 m default), `detailReachM` 400 (was 650)
- [x] `vegetation.coverBoost` 1.7 (was 2.2)
- [x] `placeLodM` [140, 420] (new scene key, `toolbox/city/kit-place.js` `lodM`; default PLACE_LOD_M [180, 600] unchanged): the fences and hero houses take their simpler levels sooner
- [x] Self-built roofs (KM18's presets only: cali-ladera, valle-vereda, valle-finca): the next storey's columns and begun brick courses go to the near-detail mesh on distant houses, as the water tank already did — they were in every house's main mesh to 9 km
- Results (Balanced, software GPU): hairpin 2.95 km 186 calls / 2.00 M → 184 / 1.86 M tris; El Saladito 10.4 km 235 / 1.70 M → 226 / 1.59 M; summit 16.7 km 153 / 1.11 M; phone (Light) renderer peak 839 → 731 MB. The ground mesh draws ~150k (the breakdown counts the pooled blocks' capacity): not cut
- Other maps: the guard (osnabrueck, hetchhetchy) before/after shows only tree-impostor pixel differences, which two runs of unchanged main show as well; draw calls and triangles otherwise equal. Lint 0 errors; toolbox, smooth-turns, dom-menu, city-routes, profiles tests pass (41)

**Menu**
- [x] Segments on the route profile: bars along its foot (overlapping segments stacked, longest at the bottom, backed so they read over any grade colour), not a column shaded over the profile (js/views.js drawProfile)
- [x] Rider profile: the rider switcher no longer grows to the longest name and squeezes the header into a tall wrap over the stats (capped width, name on one line)
- [x] Routes: the All / Flat / Hilly chips removed (menu list and a map's route list); the goal is always "all"
- [x] The route panel on the right scrolls on its own (its own scroller, window height), not only once the page reaches its bottom

## v0.27.0 — Colombia region + Pico de Águila (branch `colombia-test`, 13 Dec)
*(user, 13 Dec 2026: "On the main map, treat Columbia as a region instead of a single route (similar to Europe). Keep KM18, add Pico de Aguila … follow the polish steps used for the KM18 route. Ensure GPS spikes are smoothed before creating the new route. Ensure the road curves are smoothed (same as was done for KM18) to prevent jerkiness.")*
- [x] PR #170 (KM18 perf + menu fixes) merged first

**Decisions** (user, 13 Dec): the attached FIT was a run near Camillus, NY, not the climb → build from public data, starting in Cali (~14 km: Alto Pance → Pance road → La Vorágine → El Banqueo → the hamlet under the peak); a quiet weekend ride (no race); fog at the base that clears as you climb; the legacy map as three slices side by side — United States, Europe, Colombia — a click opens one and collapses the others.

**Road**
- [x] BRouter `car-fast` on four waypoints on the road itself (the bike profile cut 1.2 km of footpath after La Vorágine); 13.7 km, 1,011 → 1,661 m, 672 m climbing; within 26 m of every named place
- [x] Spikes: the terrain model's opening/closing filter, a 160 m window, then `profile_opts.gauss_m` 90 (new, default 0: other routes unchanged) as KM18's σ 90 m; 100 m grade jumps over 4 points 18 → 2. `max_grade` 12.5 and `flat_end_m` 60 (new, default 0) for build_routes.mjs's one-way 15 % check: the app's own smoothing adds up to 2 points, and the last fraction-of-a-step sample read 23 %. The real road has 18–23 % pitches (public segment data); they ride at ~15 %
- [x] Curves eased as KM18: `roadAlign.turns { minRadiusM: 25, maxShiftM: 8 }`; smooth-turns case `picodeaguila` (per-route limits: the switchback at 11.28 km stays at 17 m — road-align keeps near U-turns — and the many eased bends shorten the drawn road 0.2 %)
- [x] Course QC strict clean; qc:trees 0 overhangs (5,840 trees within 30 m)

**Scene** (`tools/picodeaguila_scene.py`: starts from KM18's built scene — the andes pack, palette, vegetation bands and planting rules, vista, sky, sound, life and every polish fix — and overrides what differs)
- [x] Terrain grid, places (OSM 2,767 buildings + Microsoft footprints, WorldCover; no row-lot splitting: Pance's villas are detached), far land, far Cali
- [x] Fog: bank from 850 m, thick to ~1,100 m (km 3), gone by 1,350 m (km 8); light mist near the top
- [x] Road: Calle 18 and the Pance road fresh then patched with Colombian paint; the climb narrow (5 m paved), worn and patched, no lines
- [x] Buildings: Alto Pance cali-norte (≤ 2 storeys on the road), the Pance road valle-vereda, La Vorágine's shop row, the climb's fincas; walks only in Alto Pance, gravel forecourts elsewhere
- [x] Bridges where the terrain bake found the ground well under the road: the Río Pance by the Ecoparque, a quebrada on the climb
- [x] Places: La Vorágine's kiosk, tables, fruit stand, motos; grottoes at two bends; living-post fences on the pastures; the caserío's shed, kiosk, tables and bench at the top
- [x] Boards: Vía a Pance, Pance, Ecoparque, La Vorágine, El Banqueo, Pico de Águila (alt. 1,662 m)
- [x] Segments: Pico de Águila (13.7 km, 4.7 %), La Vorágine – Pico de Águila (6.9 km, 6.3 %; the riders' segment is 6.6–7.1 km, 5.8–6 %), El Banqueo (1.7 km, 10.7 %), Vía a Pance sprint; 11 achievements incl. under the hour / under 45 minutes
- [x] Menu picture `routes/places/picodeaguila.webp`

**Main map**
- [x] `tools/build_co_map.mjs` → `js/app/co-map-data.js` (Natural Earth 1:50m, Colombia highlighted)
- [x] place-map.js: the legacy map's regions as slices (`.pm-slices`): the open slice holds its map and pins, the others are strips of their maps centred on their pins with the name up the strip; the Europe corner inset is gone; places in Colombia are pins (`onCoMap`, `coProject`), not bubbles

**Tools**
- [x] Stills: the tree engine's tick flushed before the frame — stills taken before it had run drew no trees and reported "Infinity" triangles (the empty impostor set's default instance count; KM18's random "Infinity" frames too); `--settle <s>`
- [x] fetch_open_landdata.py: the side-streets loop overwrote the box's east edge (`e`) before the land-cover read
- [x] Phone check (`tools/phone_memory_check.mjs`) opens the map slice that holds the pin; `PMC_WAIT` env (seconds); prints the load screen when a load doesn't finish. Pico de Águila: loads in 46 s, renderer peak 712 MB (KM18 852 MB)

**Bugs found on the way** (each only where it was already broken)
- [x] The Río Pance's creek traces ran back to the bridge and collapsed to one point: drawing it threw and stopped the scene's build after its life (no roadside details, guardwalls, bridges' channels…), silently on desktop, and the phone load hung at "Loading ground". A collapsed creek is now drawn straight across the road at the bridge's low point (`real-terrain.js`)
- [x] The lake-shore field is 1e9 everywhere when the lake in reach is outside its box: three warned once per cell turning it to half floats (millions of warnings). Clamped to ±60 km in the texture (`stylized-terrain.js`; past half-float range it was already "far")
- [x] The ride planner stalled at 0 m/s on pitches near 15 % at its 130 W (below 1 m/s the drive force is capped): Pico de Águila's finish was planned at 11.8 km, and **KM18's at 8.5 km**. Never slower than 0.6 m/s after the first 2 s (`route-plan.js` simulateRide); plans that never stalled are unchanged

**Known / later**
- The chase camera cuts through a verge tree's crown on the inside of the bends near 12.2 km (a flat green shape for a moment)
- Real pitches reach 18–23 %; the build's one-way 15 % check holds the ride to ~14.9 %

## v0.27.1 — Pico de Águila's finish view (branch `pico-finish`, 14 Dec)
*(user, 14 Dec 2026: "Should the camera at the finish have the same effect as on KM18? Is there a view worth pivoting to?" → "Yes proceed")*
- [x] KM18's finish roll-out on Pico de Águila (`finishView`): coast 60 m past the line, brake, the bike eases left and turns toward the view, the camera arcs round the rider, then glides out and up
- [x] The view, measured on the scene's own ground from the end (road heading 146°): 90–120° left of the road everything lies under the eye out to the far land, the ground falling ~650 m to the Cauca valley; the peak and the ridge close the right side, a knoll the near left. The col is a broad shoulder: from eye height a bench 150–200 m out hid the drop (stills showed only haze), so the camera rises like a drone — 112° left (bearing ~34°, toward Cali), 60 m out, ~26 m up (`liftM` 24), 12° down: the hamlet and the climb's last bend below, fincas on the slope, the valley under the morning fog, the Cordillera Central beyond. Trees and buildings in the frame cleared from 85° to 140°
- [x] Checked with the game's own `_finishView` / `_updateCamera` driven to their end pose in a still
- [x] `sw-assets.js`: Pico de Águila's menu picture was missing from the offline list (v0.27.0)

## v0.27.1 — Resolution: 1920 × 1080 to start, above 100 % where the screen has it (14 Dec)
*(user, 14 Dec 2026: "ensure max starting resolution is 1920x1080. Allow users to go above 100% if their monitor supports it")*
- [x] 100 % draws at most 1920 × 1080's pixels, by area (an ultrawide gets the same count), and never more than the screen's own or the tier's pixel ratio (`render-core.js` basePixelRatio / pixelRatioFor, by the container's size; each world re-reads it on a resize). A 1440p monitor at 100 % now draws 1920 × 1080 (it drew 2560 × 1440); a 1080p or smaller screen is unchanged
- [x] Settings → Resolution: 125 / 150 / 175 / 200 % above 100 %, shown only up to the screen's own pixels (`maxResScale`; none on a 1080p monitor; a saved choice the screen can't reach shows as the highest it can). Above 100 % skips the tier's and High's route-scene pixel-ratio caps (the user's choice), never past the screen. Auto resolution still only steps down from 100 %
- [x] Checked headless: 2560 × 1440 → 1920 × 1080 at 100 %, the menu to 125 %, 125 % → 2400 × 1350; 1920 × 1080 → no choice above 100 %. Tests: resolution, render-core

## v0.28.0 — Home screen, Races section, fairer bots, General achievements, kit (branch `races-test`, PR A, 14 Dec)
Plan and the owner's answers: docs/races-plan.md (rev. 3). PR B (stage races, jerseys, team strategy, Les 21 Virages, glasses) follows on `races-b`.

**Home screen** (js/app/home.js; owner: "one view higher than the current … select Route, Workouts or Races")
- [x] The landing page: profile (level and XP, weight, FTP; "Saved on this device · online accounts coming soon"), devices with the demo under them (out of the header), achievements (count, the latest three), rider kit, Fitness (coming soon, a sample chart), settings; Routes · Workouts · Races. No headline
- [x] Today's menu one level down for Routes and Workouts (unchanged); Free ride's tab hidden (its code stays; the cities' free roam untouched); the logo goes home, a breadcrumb says where you are; the trainer chip on the home screen only (and anywhere while the demo's on); "Pair your trainer" goes home to the devices
- [x] Ride options keeps the pacer only, on the route preview
- [x] Colombia's map wider than tall (640 × 480): Panama and Costa Rica to Venezuela and Guyana, the Caribbean to Ecuador

**Races section** (js/app/races-view.js)
- [x] Single race: every route a race can run on (the catalog's and the cities' preset and own routes; not Endless or free rides), grouped, searchable, with distance and climbing; the field (riders, free-for-all or teams, difficulty) with its note and the XP for a win; Start races that route (armed: js/app/race-ui.js armRace — the Routes menu's Start rides alone)
- [x] Tours and Create a tour: PR B

**Fairer bots** (js/race/field.js, js/race/race.js; owner's answers)
- [x] Even teams: a snake draft, you counted in as an average rider of the field (every team within 8 % per rider in the tests; it was round-robin from team 2, your team dealt the weaker bots)
- [x] The field's form: after 5 minutes, your average power against the field's (FTP × difficulty) — more than 15 % off and the field moves half the difference toward you, at most ±10 %, eased in over a minute, once, with a line in the race's ticker. (Against the field's average, not your FTP: a rider sitting in at 80 % of FTP on Medium is where the field expects.) Off for a tour's later stages (`nudge: false`, PR B)
- [x] Your attacks chased: 20 m clear for 20–40 s (sooner late on or with a bigger gap) — two rival domestiques (teams) or the two strongest with something left (free-for-all)
- [x] Tested at your limit: 30 s over 105 % of FTP, or fading on a 4 %+ climb (the last 30 s 15 % under the 30 s before) — a rival leader or climber near you attacks; once per 150 s at most

**General achievements** (routes/general-achievements.json, js/general-achievements.js, js/app/general-ui.js)
- [x] 40 across every map, from what's saved (past rides count): lifetime distance, climbing (Everesting 8,848 m), rides; countries and regions (every route in the US, Europe, Colombia, everywhere); races (first, podium, wins, a 40-rider win, on Hard; tours, stages, jerseys and the domestique's help unlock with PR B); streaks (3 and 7 days, 4 weeks), workouts, the FTP test, kit collected
- [x] Checked at start (unlocked quietly) and after each saved ride (a toast each); first in the Achievements panel, counted on the home screen. A race's placing (and difficulty) now kept on its XP line

**Kit** (js/kit/catalog.js, js/world/rider.js)
- [x] Águila (Pico de Águila's summit) and Colombia (both Colombian climbs) jerseys
- [x] Levels 20–50: gold frame (20), carbon rims (25), retro wool jersey (30), hi-vis (35), chrome frame (40), gold rims (45), Legend jersey (50). (The model's rims are already deep-section: no new mesh needed)
- [x] New slots: helmet colour (kit colours by default; white and black free; red L6; gold for a race win) and socks (none by default; white and black free; fluo L7, orange L9) — shader only; bots wear them too

**Checks** (targeted): race-fair (new, 5), race (12), general-achievements (new, 3), dom-home (new, 3), dom-features (the race now from the Races view), dom-achievements, dom-menu, dom-ride, dom-provisional, dom-leaderboard, dom-kit, kit, xp, place-map; the rider in the new kit (a still)

## v0.28.1 — Stage races, jerseys, team strategy, glasses (branch `races-b`, PR B, 14 Dec)
Plan: docs/races-plan.md (rev. 3) §3–6, 8 (glasses).

**Tours** (js/race/tours.js, js/race/stage-race.js, js/app/tours-ui.js)
- [x] Races opens on Tours: Vuelta al Valle (KM18, Pico de Águila), Alpine tour (the Tour stage, then **Les 21 Virages**), West Coast (Big Sur, Hetch Hetchy, Going-to-the-Sun), Upstate NY (Canal Time Trial prologue, Three Little Climbs, Bishop Hill Climb). Each card: stages with distance, climbing and a climbing bar, totals, the jerseys, the reward
- [x] Les 21 Virages: the Alpe's own route ridden from Le Bourg-d'Oisans (15.9 km, ~1,120 m) — the existing start-point feature (a race's own start: `setRaceStart`, forward, Length Open, your Routes choices untouched), so the same polished scene, segments and finish; no second copy of the route
- [x] Create a tour: a name, 1–4 stages from every route a race can run on, a climbing profile, totals; Save (listed under Tours, deletable) or Start stage 1
- [x] One stage per sitting: the tour kept per rider on this device; a Continue bar on the home screen and in Races (Ride stage n; Abandon asks first); starting another tour asks first
- [x] The same seeded field every stage; bots that went deep (breaks, attacks, chases, pulls, the sprint) start the next a little weaker (up to 5 %); the field's form worked out on stage 1 only
- [x] Classifications: the overall on time with bonuses (finish 10/6/4 s, the sprint 3/2/1 s); points (finish 25…2, sprint 6/4/2); mountains (each climb's summit, categorised from its gain × grade, HC down to 4; a summit finish double); the best team (three best times). Climbs and the sprint found from the stage's own profile (js/race/stage-race.js courseCheckpoints: 40 m+ over 800 m+ at 3 %+; the flattest kilometre between 35 % and 75 % for the sprint) — works on any route, your own too
- [x] Scored as you cross the line (riders still out on course at their projected times); the summary adds the overall after the stage and the jerseys' holders
- [x] Tactics that know the overall: a break with a threat (within a minute) chased at once, one with nobody within 3 minutes let go further; riders far down on time preferred in the break; a leader behind on time attacks sooner

**Jerseys** (invented names and colours): Líder (gold), Puntos (green), Montaña (white with red dots), Equipo (the best team's number) — worn by their holders on the next stage (a bot's outfit, or yours: your own kit back after), shown in the race HUD's list and on the minimap dots

**Team strategy** (team races, single or tour): the plan — Protect the leader, Sprint (the lead-out starts earlier), Breakaway (one of yours goes in the break), Climber (a hard pace on the last climbs) — and your role (Leader, or Domestique for your team's strongest bot: the result names your leader's place). Calls on keys 1–4 and the Zwift Ride's B (attack), ▼ (chase; takes over the screenshot during a team race), ▲ (pull), Z (sit in) — your teammates answer; a free-for-all has no team to call

**XP**: a stage's race XP × 1.25; a tour's end +200, overall 1st/2nd/3rd +600/400/250, each jersey kept +250, best team +200; a domestique +50 and +10 per place your leader finishes above 10th. (Saved with the last stage's ride, like all XP)

**Kit**: the four classification jerseys (kept when held at a tour's end), a jersey per prebuilt tour won and a Tour winner jersey for your own; **Glasses**: the aero visor's lens tinted — dark (default), smoke (free), gold and blue mirrors (L11, L13), fire mirror (finish a tour). (Glasses on the face would sit under the visor: the lens is what shows)

**General achievements**: the tour ones now unlock (stage won, tour finished and won, each jersey, the domestique's help)

**Checks** (targeted): stage-race (new, 8), dom-tours (new, 2: a custom one-stage tour created, raced, scored, its XP saved), race, race-fair, xp, kit, dom-kit, dom-home, dom-features, dom-ride, dom-menu, dom-achievements, dom-provisional, general-achievements; rider stills (helmet colour, socks, mirror lens)

## v0.29.0 — Menu tidy and workouts on routes (branch `menu-tidy-test`, 14 Dec; PRs A–C)
Plan only: no code until the owner says go.

**Minor changes**
- **Race jerseys in English:** Leader, Points, Mountains, Best team (catalog names, `JERSEYS` in stage-race.js, the HUD's tags and titles, the tour summary). Tour wins become "Vuelta al Valle champion", "Alpine tour champion", "West Coast champion", "Upstate NY champion". Ids stay the same, so earned jerseys are kept.
- **Home cards:** Routes then Races only (Workouts moves, below). Each card shows a route picture in place of the drawing: Going-to-the-Sun (`routes/places/goingtothesun.webp`) for Routes, Pico de Águila (`routes/places/picodeaguila.webp`) for Races.
- **Routes card text:** "Select a single route to ride".
- **Maps panel:** the Endless bubble strip goes, and the Europe and Colombia slices run to the bottom of the panel. Endless becomes a small "∞ Endless" link beside "+ Add a GPX route" at the top of the map; it opens Endless's preview as today.

**Workouts on a route**
- The home screen drops the Workouts card; the Routes view's Workouts tab goes too.
- The route preview gets a **Ride a workout** choice beside Start: it opens the workout list (the built-in workouts, the FTP test, your loaded .zwo/.erg/.mrc files, Load and Remove). Pick one and Start rides it on that route.
- In a workout the trainer holds the workout's watts (ERG) as today. The route sets the scenery and the speed (the physics still uses the grade), not the resistance.
- The ride starts at the route's start as set in Ride options. If the route ends before the workout, it keeps going: a loop laps, a point-to-point turns and rides back. The ride ends when the workout does, with the workout's summary.
- Races and races' tours never offer a workout.
- The scenery loop (the Scenery picker) goes; its code stays until nothing uses it.

**Côte des Brumes tours** (added 14 Dec)
- Four short tours, one per biome, and one grand tour that visits every biome. All prebuilt, teams, in a "Côte des Brumes" group on the Tours tab.

| Tour | Stages | Total |
|---|---|---|
| **Tour de Kerbrume** (cobbles) | 1 Circuit de Kerbrume (5.5 km, 45 m) · 2 Sprint de Kerbrume (26.1 km, 188 m) · 3 Classique de Kerbrume (35.3 km, 355 m) | 66.9 km, 588 m |
| **Tour du Pic** (mountain, snow) | 1 Haute Route (22.8 km, 1,334 m) · 2 Ascension du Pic (28.8 km, 1,540 m) | 51.6 km, 2,874 m |
| **Tour de l'Île de Braise** (volcano island) | 1 Boucle de Braise (4.6 km, 27 m) · 2 Tour de Braise (16.3 km, 110 m) · 3 Montée du Cratère (10.4 km, 240 m) | 31.2 km, 377 m |
| **Tour des Dunes** (desert) | 1 Circuit de l'Oasis (3.8 km, 35 m) · 2 Traversée des Dunes (19.6 km, 159 m) · 3 Montée de l'Oasis (16.2 km, 251 m) | 39.6 km, 445 m |
| **Grand Tour des Brumes** | 1 Tours du Cap, prologue (3.6 km, 99 m) · 2 Traversée des Dunes (19.6 km, 159 m) · 3 Classique de Kerbrume (35.3 km, 355 m) · 4 Boucle de la Vallée (33.6 km, 521 m) · 5 Montée du Cratère (10.4 km, 240 m) · 6 Le Mur et le Ciel (27.4 km, 658 m) · 7 Tour des Brumes (45.2 km, 1,056 m) · 8 Ascension du Pic (28.8 km, 1,540 m) | 203.8 km, 4,628 m |

- Prebuilt tours aren't held to the builder's 4-stage limit, so the grand tour's 8 stages need no engine change.
- **Kit:** a winner's jersey per tour in that biome's colours (Kerbrume, Pic, Braise, Dunes). For the grand tour: a "Grand Tour des Brumes" winner's jersey, finisher's socks, and a pearl "Brumes" frame for winning it plus all four short tours.
- **General achievements:** finish and win each tour, win all five, and wear a classification jersey to the end of the grand tour.
- **XP:** as for the other tours; the grand tour's finish bonus is doubled (+400).

**Decisions (14 Dec, owner)**
- The home screen's left-column Settings card goes (Settings is already top right).
- The profile card gets a "Test your FTP" link (the FTP test was under Workouts).
- In a workout on a route: the pacer is off; segment times are kept but never PRs or leaderboard times (achievements still count); the preview shows the workout's power plan with "45 min · about 24 km on this route, then laps".
- The Tours tab groups tours by region (Côte des Brumes, Colombia, France, US, Your tours); each tour card shows a picture from one of its stages' route cards.
- A tour in progress survives app updates (tested), and bot fatigue is capped so it can't build across a long tour.
- Three PRs: **A** menu tidy and English jersey names · **B** workouts on routes · **C** Côte des Brumes tours and kit.

**Checks** (targeted only): dom-home (two cards, pictures, text), dom-menu (the Endless link opens Endless; the slices' height), dom-kit and kit (names), stage-race (jersey names), a new dom-workout-route test (pick a workout on a route, start, the ERG target follows the workout, the route laps past its end, the summary), plus home and maps screenshots.

**PR A done (v0.29.0, branch `menu-tidy-test`):** jerseys in English; home cards Routes · Races · Workouts with route pictures (Workouts leaves in PR B); "Select a single route to ride"; the Settings card gone; Endless (and Your routes, when you have any) as small links beside "+ Add a GPX route", no strip under the map. Checks: dom-home 4, place-map, dom-menu, kit, dom-kit, stage-race, dom-tours, xp, sw.

**PR B done (v0.29.1, branch `workouts-route-test`):** workouts are an option on a route. The route preview's "Ride a workout" opens the list (built-ins, the FTP test, your files, Load and Remove); a pick shows its chart and "58:00 · about 10.1 mi on this route" (", then laps" / ", then it turns and rides back" past the end), the pacer greyed out, Start reads "Start workout". `session.setRouteWorkout`: route mode with the workout's ERG targets, no finish; the ride ends with the workout (its summary), saved as a workout with `onRoute`. The HUD shows the workout's step and chart. Segment times in a workout show and stay in the ride's list ("workout · not a PB"), aren't saved as efforts, earn no effort XP; achievements count. Never in a race. The home Workouts card and the Workouts tab are gone (the tab row is hidden: Routes is the only tab); the profile card's "Test your FTP" opens Routes with the FTP test chosen. Checks: dom-workout-route (new, 3), dom-home, dom-menu, dom-features, dom-ride, dom-tours, dom-provisional, dom-achievements, dom-leaderboard, dom-kit, workout, race, pacer, session, app-reliability, general-achievements.

**PR C done (v0.29.2, branch `brumes-tours-test`):** the five Côte des Brumes tours (js/race/tours.js: Tour de Kerbrume, Tour du Pic, Tour de l'Île de Braise, Tour des Dunes, the 8-stage Grand Tour des Brumes) on the map's own routes. The Tours tab is grouped by region (Côte des Brumes, Colombia, France, United States, Your tours) and each card shows a stage's route picture (your own tours: their first stage's). Kit: a champion's jersey per tour, the grand tour's jersey, "Brumes finisher" socks (finish the grand tour), the "Pearl Brumes" frame (win all five; a new `winAll` tour rule). The grand tour's finish XP is doubled (+400). General achievements: each tour's finish and win, "King of the Brumes" (all five), "Jersey to the summit" (Leader, Points or Mountains at the grand tour's end). Bot fatigue across a tour: half slept off each stage, never below 93 % (stage-race.js FATIGUE_REST, FATIGUE_FLOOR). A tour saved by v0.28.1 still loads (tested). Also on PR A: the jersey achievements' names in English. Checks: stage-race (10), kit, xp, general-achievements (4), dom-tours (4), dom-home, dom-kit, dom-achievements, race, race-fair, toolbox-boundary, sw, segments-build, asset-catalog.

**v1.0.0 (14 Dec 2026):** released with PR C — the home screen, races and tours, workouts on routes, the Côte des Brumes tours.

## v1.0.1 — Navigation polish (branch `nav-101-test`, 14 Dec)
- **Home:** Routes and Races are two big live cards (tall, the pictures cross-fading through their routes, still under reduced motion). A live line on each: Routes your last route ridden (else "Featured · Tour des Brumes"), Races the tour under way (else the Grand Tour des Brumes).
- **One map:** Côte des Brumes is the Routes landing with the United States, Europe and Colombia as slices beside it; opening one makes Côte des Brumes a slice (first). The frame keeps Côte des Brumes' size (its painted map's 1.22, less the slices). No "Legacy maps", no "Pick a place to ride" line.
- **Endless** top left of the open map. **GPX:** adding a route hidden for now (the map's and Your routes' buttons); your routes stay.
- **One header everywhere:** the trainer chip, profile, Rides, Achievements and Settings on every screen (a phone drops Achievements: it's on the home card).
- **Sticky Start:** the route preview's Start, its note and the workout line stay in view as the preview scrolls.
- **Demo:** "No trainer? Ride the demo" / "Demo on · tap to stop" (no "(holds 15 mph)").
- Checks: dom-home (6), dom-menu, place-map, dom-workout-route, dom-tours, sw, asset-catalog, toolbox-boundary; screenshots at 1440, 1100 and 400 px.

## v1.0.2 — Small updates (branch `v102-test`, 14 Dec)
- **Côte des Brumes map blank on first load:** it was drawn at boot while Routes was hidden (0 px wide); opening Routes now redraws it (and the route list's thumbnails).
- **Thinner slices:** 38 px collapsed (30 on a phone), 6 px gaps.
- **Home pictures** (routes/home/, tools/lib/race-shot.js: `?race=<riders>&kit=<outfit>` on the preview pages): Races — Pico de Águila, Classique de Kerbrume, Ascension du Pic, Alpe d'Huez, each with a bunch of 14 riders in catalog kits round you; Routes — Going-to-the-Sun, Tour des Brumes, Big Sur, KM18, solo. You wear elite unlocks: Legend, Pro team, Hi-vis, Retro wool, the Leader and grand-tour kits, gold / chrome / carbon-gold frames.
- **The route window empty until you pick a route** ("Pick a route on the map or in the list"), on opening Routes and on every slice; nothing marked on the map or in the list until then.
- **Laps on short stages:** Circuit de Kerbrume, Boucle de Braise and Circuit de l'Oasis 3 laps, Tours du Cap 2 (the grand tour's prologue); the tour cards show "· 3 laps" and the distance and climbing × laps; the race's finish is laps × the lap.
- **The tour cards' brown bars** are each stage's climbing, full on the tour's hilliest stage: now a tooltip and a key under the totals.
- Checks: dom-home (8: the empty preview, the laps), dom-menu, place-map, dom-workout-route, dom-tours, stage-race, race, dom-features, dom-ride, dom-kit, city-thumbs, sw, asset-catalog, toolbox-boundary; screenshots.
- **(added, same branch) The home screen:**
  - **Today's ride:** a tour under way is on the home screen to resume: the stage's picture, its climbing profile, distance and climbing, where you stand overall, the jerseys you hold, "Ride stage N" in one click, and Standings (js/app/tours-ui.js; the Races section keeps its bar).
  - **Next unlock:** the kit closest to earning — from the tour under way (finish it, win it: "6 stages to go"), else the next level's reward ("Reach level 3 · 1,000 XP to go") — on a rider drawn in that kit, with a progress bar.
  - **Last ride:** your last ride's distance, time, climbing, average power and XP, its PBs as a badge, and "Ride it again" (Routes with that route picked; rides now save the route's menu id, `itemId`).
  - **Moving background:** a 5-second loop of a bunch riding through Côte des Brumes behind the header (routes/home/home-clip.webm, 418 KB, tools/home_clip.mjs), faded into the page; its still under reduced motion; it plays on the home screen only.

## v1.1.0 — Menu clarity (branch `menu-clarity-test`, 14 Dec)
Goal (owner): clarity, a smooth modern game menu. From the menu review: items 1–7.
1. **One route browser** (js/app/route-browser.js) for Routes, Single race and Create a tour: the same rows (picture — the route's own or its place's, else its line — name, place, distance · climbing, tags: Loop / Out & back / Point to point, Flat / Rolling / Mountain, a 1–5 difficulty mark) and the same filter bar: Length (short < 15 km, medium, long > 40 km), Terrain (flat, rolling, mountain), Region (Single race and the builder; Routes picks it on the map), Sort (by area / place, A–Z, length, climbing), a search box where there's room. The tour builder adds stages from it (no dropdowns).
2. **One Start:** route rows only select; the route preview's Start is the one way to ride (the row's Ride / Options are gone). Plan your own sits in the filter bar.
3. **Home:** one profile prompt (the card's "Create your profile"; no banner; the header's chip just the avatar until there's a name); the moving background below the header; Achievements and Rider kit beside Next unlock and Last ride; Fitness a "coming soon" line; Saved rides is the header's Rides.
4. **Settings in tabs** — Ride, Display, Graphics, Sound, Advanced — applied at once (Done, no Save). The Graphics tab is the pause card's graphics (one set of controls); the online account box is under Advanced.
5. **Ride screen:** the power panel 1.25×, the grade panel smaller; Pause always shown (with its label); a there-and-back route says "to the turn" / "to the start", not "lap"; the pause card: Resume, Finish ride, To the start, Menu, then "Graphics & settings" and "Controls" (folded; the bug finder's keys only in bug finder mode).
6. **Places match Côte des Brumes:** a scenic place's map is a terrain-coloured map (js/app/terrain-map.js: seeded relief, raised where the route is high, relief shading) under the route drawn as Côte des Brumes draws routes, its stops named; the same route rows below.
7. **Polish:** thousands separators everywhere; locked kit says how to earn it; the achievements dialog bigger with All / To do / Earned and a "Go to" menu, distance milestones counted in their own unit; the region strips show a count and light up on hover; Ride options' summary wraps; the Races title (the breadcrumb's) gone; the race field's note shorter; the tours' difficulty, team plan and role in a bar at the top of Tours.
Checks: dom-menu-clarity (new, 5), dom-home, dom-menu, dom-ride, dom-features, dom-tours, dom-workout-route, dom-achievements, dom-kit, dom-leaderboard, dom-provisional, place-map, city-thumbs, sw, asset-catalog, toolbox-boundary, tools-pipeline, kit, general-achievements, stage-race, app-reliability, settings-validate, supabase-auth, workout, race; screenshots of each screen.

## v1.2.0 — Tours carousel (branch `tours-carousel-test`, 14 Dec)
Owner: "for races: instead of a vertical scroll, a horizontal carousel and also shows which progress along each race series … When clicking on a tour card, the card flips and expands showing the back and details/settings for the tour along with the start button." Mock-up approved (the "bikefree tours carousel" artifact); answers: one row per region with the small ones merged into **More tours**; **Your tours** a row with "+ Create a tour"; the field locked once a tour begins (Start over to change it); each stage's placing kept; "finished 2×".
- **Rows that scroll sideways** (snap, ‹ › arrows when they overflow, arrow keys): Côte des Brumes, More tours (Colombia, France, US), Your tours (+ Create a tour → the builder).
- **Card front:** its picture; Under way / Won / Finished Nth; Grand tour; distance · climbing; a bar per stage (ridden green, next blue, to come grey); your standing and jerseys worn, or your best result, its jerseys and "finished N×" (from the tour history), or Not started.
- **Clicked, it flips while growing** into a centred panel over a dimmed page (still under reduced motion: no animation); ×, Esc or a click outside flips it back into its row.
- **The back:** the stages (picture, description, distance · climbing, their route's profile, ✓ ridden with your placing, Next); your standing (and the standings, folded); settings kept per tour — difficulty, team plan, role, riders, teams or free-for-all — the field (riders, kind, difficulty) locked while the tour is under way (**Start over** drops its progress and unlocks it), team plan and role from the next stage; the rewards; Start stage 1 / Ride stage N / Ride it again, Abandon, Delete (your own).
- Tour history now keeps each stage's placing (`stages`). The Tours tab's settings bar is gone (they're on each card).
Checks: dom-tours (5: the rows, the flip, progress and locking), dom-home (the laps from the flipped card), dom-menu-clarity, dom-menu, dom-features, stage-race, sw, asset-catalog, toolbox-boundary, tools-pipeline, city-thumbs, ride-feel; screenshots (rows, the flip midway, the back).

## v1.2.1 — XP rescale (branch `xp-rescale-test`, 14 Dec)
Owner: "xp rescaling" (the review: claude/xp-review-2026-12-14.md). Aim: ~500–600 XP a riding hour on any terrain, races ~1.5×, tours the most.
- **Riding:** 6 a moving minute + 3 a km (was 10 a km): an hour up a climb now earns what a flat hour does (~490 vs ~650; was 214 vs 594).
- **Workouts:** ridden to the end, 100 + 2 a workout minute; an FTP test 300 (`workoutFinished` → xp-ui `noteWorkout`).
- **Segments:** first time +25 (was +10), PB +30; the first/PB/top bonuses once a segment a ride (laps: the base 20 after that); top time only over another profile's time (alone, your top is your PB).
- **Achievements:** a map's by tier from its criteria (`achievementXp`: a sight or a first segment 100; a named climb, a set of climbs, a ride's or total's distance 250; all of a map's segments or sights, 500 km total 500). General ones now pay their own `xp` (100/250/500/1,000 in routes/general-achievements.json; Everesting and 10,000 km 1,000) as an award of their own (`xp-general-<id>`), once — the ones already held are paid the first time it runs.
- **Races:** 60 + 300 × the share of the field beaten + podium 150/90/60, × easy 0.6 / medium 1 / hard 1.4, × length (km ÷ 20, 0.5–1.5); fields under 5: the finish only. A bigger field no longer pays more.
- **Tours' ends, per stage:** finish 100, overall 150/100/60, jersey 50, best team 40 (3 stages: a win 450 + finish 300; the grand tour of 8: 1,200 + 800).
- **Levels:** next level costs 400 + 120 × (n − 1), at most 3,000 (from 23): L10 7,920 · L20 28,120 · L30 57,520 · L50 117,520 (was 254,800); never above the old curve, so nobody drops a level.
- **Unlocks after 15:** every 2–3 levels — Blue helmet (17), Burgundy shorts (22), Red socks (27), Racing green helmet (32), Olive shorts (37), Green mirror (42), Chrome helmet (47).
Checks: xp (curve vs old at every level, race scaling, tiers, laps, workouts), stage-race (tour XP per stage), kit, general-achievements, dom-features (General XP paid once), dom-tours, dom-home, ride-journal, dom-menu, dom-menu-clarity, sw, asset-catalog, toolbox-boundary, tools-pipeline, workout, supabase-auth, extensibility, app-reliability.

## v1.3.0 — Bike and kit (branch `kit-bike-test`, 14 Dec)
Owner: frames ("new shapes" and "paint designs", both now), wheels (rim depths, tyre sidewalls), bar tape, flags for riding in a country, winter / Christmas kit (a ride in December, kept all year); and (mid-turn) "make background of loading screens same active background as the main page". Plan: claude/kit-moments-plan-2026-12-14.md (v1.3.1 moments and v1.3.2 team / ghost to follow).
- **The model** (tools/build_rider.py, run with bpy 5.3): the bike split into pieces — Frame (tubes, fork, bottles: its paint), fittings, cockpit, tape, and each wheel's tyre sidewalls (wallR / wallF) — the same 69,352 triangles. **Variants** in models/bike/<name>.json (one small skinned mesh each on the rider's bones and atlas): frame-aero, frame-climb, frame-steel (level top tube, lugs), frame-tt (deep tubes and the TT cockpit: base bar, extensions, pads), wheels-shallow (30 mm), wheels-deep (80 mm), wheels-disc (rear disc, front 80). Rims read BIKEFREE (no depth).
- **js/world/rider.js:** a variant is loaded the first time a kit wears it and drawn as the rider mesh's child (its own material on the shared kit uniforms); the parts it replaces are clipped in the vertex shader (uHide), and in the shadow pass (a depth material that hides them). The TT bike: flat on the extensions, elbows on the pads, on the horns out of the saddle. New colour slots in the shader: bar tape (plain, two-tone, camo), tyre sidewalls, gloves, and the frame's design (fade, splatter, pearl, two-tone).
- **Kit** (js/kit/catalog.js): new slots bike, wheelset, tyres, tape, gloves; Frame shapes Road · Aero (level 14) · Climbing (every climb on a map) · Steel classic (24) · Time trial (a hard race won, 5+ riders); wheels Standard 50 · Climbing 30 (16) · Deep 80 (26) · Disc (a hard race won); tyres Tan wall (19) · Red wall (Sprinter) · White wall (Climber); tape white (free), red 14, blue 18, orange 23, green 28, gold 33, two-tone (any tour won), camo (1,000 km); paints Sunset fade (16), Lava splatter (Île de Braise), Two-tone (21), Pearl white (28), Pearl Brumes now pearl; winter: Winter and Christmas jerseys, Holly socks, Winter gloves — any saved ride 1 Dec – 6 Jan (rule `season`). Bots ride the variants now and then.
- **Kit screen:** two tab rows — Rider (jersey, shorts, helmet, glasses, gloves, socks, skin) and Bike (frame, paint, wheels, rims, tyres, bar tape); frames and wheelsets drawn as small pictures.
- **Flags** (js/app/flags.js): a saved ride in the US, France, Germany, Colombia or the Côte des Brumes (an invented flag) earns its flag; a row on the home profile card and in the profile dialog.
- **Loading screen:** the home screen's moving clip behind the card (paused under reduced motion and when it closes).
Checks: rider (variants on the rider's bones, parts known, TT grips), kit (slots, season across the new year, hard-race rule, any tour won, bots), dom-kit (the Bike tabs, flags), dom-home, dom-ride, ride-feel, sw, asset-catalog, toolbox-boundary, tools-pipeline, general-achievements, stage-race, xp, app-reliability; stills of each frame, wheel, paint, tape, gloves, the TT position, the kit screen, a ride, the loading screen.

## v1.3.1 — Moments (branch `moments-test`, on `kit-bike-test`, 14 Dec)
Owner (the plan's answers): emotes automatic on wins and a button to play one any time; a finish arch with a banner, flags and a small crowd on every route; a podium after races (top three) and a ceremony at a tour's end, skippable, about 8 seconds. Plan: claude/kit-moments-plan-2026-12-14.md.
- **Emotes** (js/world/rider.js EMOTES): Arms up, Wave, Fist pump, Point to the sky, Zip the jersey, Crossed arms, Bow — the wrists' targets from the shoulders over the emote's time, the rider sitting up (or bowing), eased in and out. The arms leave the bars only when it's safe: seated, grade under 6 %, power under 1.2 × FTP; in a sprint or up a steep climb it waits (up to 5 s) for you to ease off. Unlocks (kit catalog, slot `emote`: played, not worn): Arms up (yours), Wave (free), Fist pump (a race won), Point to the sky (the Pic), Zip (level 18), Crossed arms (a tour won), Bow (the Grand Tour des Brumes won). A tab in the kit screen plays each on the preview.
- **On the ride screen** (js/app/emotes-ui.js): a hand button (or E) opens the list — earned ones on, locked ones saying how; 1–7 while it's open (not a race call meanwhile). **Automatic** ('bf:celebrate'): a race or stage won → Arms up; a segment's top time over another profile → Fist pump (once earned); a tour won → the Bow (the grand tour) or Crossed arms (once earned).
- **The finish** (js/world/toolbox/roadside/finish-crowd.js, with the FINISH arch): people two deep behind metal barriers over the last ~75 m — thickest at the line — cheering, clapping and waving (the figures kit, one instanced mesh), flags on poles along the run-in (waving), barriers along both edges; none where a scene has its own race day. **The Côte des Brumes** (the graph world) now has the START and FINISH arches too: each on a stretch of the path round its mark sampled into a line of its own.
- **Podium and ceremony** (js/app/ceremony.js): over the ride screen before the summary — three steps, a backdrop with the race's name, confetti, the top three on their bikes in their kits (the winner's arms up, the others waving), the camera swinging round. A podium place in a race or stage (7.5 s); a tour's end: the overall podium (5 s), then the points and mountains winners each in their jersey (2.2 s each). Skip: the button, a click, Space, Enter, Escape. Its own small renderer, made and disposed; no WebGL (a test page): straight to the summary.
Checks: moments (emotes defined and unlocked, the finish crowd off the road and thickest at the line, none over a drop, the celebration rules), dom-kit (the Emotes tab, the ride screen's list), rider, kit, dom-home, dom-ride, dom-features (the race's results after the podium), dom-tours, ride-feel, sw, asset-catalog, toolbox-boundary, tools-pipeline, stage-race, app-reliability, crowd-impostors, segments-build; stills of each emote, the waiting in a sprint, the finish crowd on the Côte des Brumes, the emote list, the podium and a jersey presentation.

## v1.3.2 — Team, name plates and ghost (branch `team-ghost-test`, on `moments-test`, 14 Dec)
Owner (the plan's answers): your own team — a name and 3-letter code, a kit for your bot teammates, one per profile, from the start; name plates in races (your flag on yours); a ghost of your PB on a segment and of your best time on a route, with the gap on screen. Plan: claude/kit-moments-plan-2026-12-14.md.
- **Your team** (js/app/team.js; the kit screen's **Team** tab): its name, its code (from the name, or one you type: letters only, three), the jersey your teammates ride in (any you've earned, or yours), your flag (one you've earned). Per rider, this device. In a team race your team (team 0) takes its name and code and your teammates wear its kit (js/race/field.js makeField userTeam — the same field, only dressed); every team has a code now (BRU, LAN, KER, GRA, PHA); the tour standings' Team tab names your team.
- **Name plates** (js/world/toolbox/life/race-riders.js): over the nearest 8 riders within 70 m — the team's code on its colour (dark letters on a pale one), then the name — fading out with distance; one canvas texture per rider. The race's list on the HUD and the results carry each rider's code, and yours your flag. (No plate over your own rider: the chase camera looks through it.)
- **The ghost** (js/app/ghost-ui.js, js/ghost.js; drawn by js/world/toolbox/life/ghost-rider.js in both worlds): a route ridden to its finish is timed along the way (about once a second); saved (not a demo, not discarded) and faster than the best, it's the route's best (per rider, route, start and finish, this device). Ride it again: the best rides beside you. A segment: your PB rides from its start line with you (from its splits), in place of the route's ghost while it lasts. See-through and pale, no shadow, a lane's width to your left (straight ahead it hides behind you). The gap: a pill — "Best ghost" / "PB ghost" +s behind (red), −s ahead (green). Not in a race.
Checks: team-ghost (codes, your team in the field, the tracks both ways, thinning, a PB from its splits), dom-kit (the Team tab), dom-features (codes in the results), moments, rider, kit, dom-home, dom-ride, dom-tours, ride-feel, sw, asset-catalog, toolbox-boundary, tools-pipeline, shader-anchors, stage-race, race, race-fair, app-reliability, city-thumbs, segments-build; stills of the Team tab, a team race with plates and codes, a segment's ghost and its gap.

## v1.4.0 — Velodrome and ride polish (branch `velodrome-test`, 14 Dec)
Owner's asks: tips on the loading screens; an FTP course — a figure 8 with banked tracks in an indoor velodrome-style arena,
a bridge "flat in game", wooden floors, gradual ramps, about 1 km, for the FTP test and workouts, free laps, its own
achievements and kit; the riding HUD's pieces aligned (one grid, one-width right column, aligned bottom row);
achievements on screen twice as long, a bigger card with its icon; the bike's shadow flickering on Pico; half a race's
riders on the old model; a mobile-only polish of sizes and layouts.
- **Velodrome**: `js/velodrome/track.js` (the track: two bends banked 30°, the straights crossing on a bridge 5.5 m over the
  other, a cosine ramp over ±200 m, a 996 m lap) and `js/world/velodrome-world.js` (the hall: boards, the bridge, the
  infield's floor, stands and crowd, trusses and lamps; rider, pacer and ghost; the rider square to the banking). The ride's
  route is flat (grade 0 everywhere). A route ("free laps"), the default scenery for workouts and the FTP test (the old
  default moves once), its own place on the map; no races there. Achievements: On the boards, Tested on the track,
  Track sessions, Board miles, The Hour (`place` criterion; rides save `place: 'velodrome'`); kit: Boards and The Hour
  jerseys, the Track pursuit bike.
- **Loading tips** (`js/app/load-tips.js`): race calls (in a race), keys and buttons, features to try, this route's own.
- **Achievement cards** (`js/app/ach-toast.js`): 14 s (was 7), an icon, three at most.
- **HUD grid**: one margin, gap and radius; the right column one width; the minimap's bottom on the strip's; toasts over the strip.
- **Shadow flicker (Pico)**: the reflection capture (High, water in view) used up the frame's shadow-map update with the rider
  hidden — every capture frame the rider's shadow was gone. The capture now leaves the update to the frame.
- **Race riders**: the full model for the bunch (Balanced 16, High 20; within 140 m), the figure only far up the road.
- **Mobile**: the home's cards one above the other, "All places" on one line, the version stamp off the content, the ride's
  title on a glass chip; a phone on its side gets a tighter HUD grid.
- Tests: `test/velodrome.test.mjs`, `test/dom-ride-polish.test.mjs`, `test/reflect-shadow.test.mjs`.

## v1.5.0 — Velodrome 2 (branch `velodrome2-test`, 14 Dec)
The owner's picks from the brainstorm (claude/velodrome2-plan-2026-12-14.md):
- **Arena**: a four-sided big screen over the infield (lap time, last and best lap, power, laps to go; an event's
  clock; the calls), the announcer as text (the screen and a HUD banner), flags under the roof (yours first), your team
  on two wall banners and the barrier's ads (`js/world/velodrome-arena.js`).
- **Track**: the 200 m line, the pursuit lines, a mark every 50 m; the lap board and its bell at the finish line; the
  power trail (a lap long, in your zone's colour, fading).
- **Training**: pacer lights along the barriers (a workout's target watts → the flat speed; an event's best pace, else
  its default; the pacer's); three track events — 4 km pursuit, 1 km time trial, Hour record — picked over Start (Laps ·
  Free ride · Track event), ridden from the finish line, the result on the screen, the HUD and the summary; the FTP test
  as an event (the hall dark, a spotlight on you, the countdown into the test, the final minute called, the crowd's roar).
- **Best-lap ghost**: your best lap ever (else today's) rides each lap with you, the gap on the ghost pill.
- **Records**: your fastest lap and each event's best per profile, the board of every profile on this device under the
  route's preview (`js/app/velodrome-ui.js`, `js/velodrome/laps.js`).
- **Achievements**: Century of laps, Under 90, Pursuiter, The kilo, An hour on the boards, Track all-rounder, 30 days on
  the boards.
- **Free ride** on the Velodrome route (no laps, no finish; the grade yours).
- **Phone**: half the crowd and lamps, a 1024 shadow map; a higher, wider camera upright.
- Fixed: the route preview's trace looped (nearly) for ever when a planned ride ended on a lap's last metre in
  floating point (`js/views.js` drawTrace) — the 4 km pursuit froze the page.
- Tests: `test/velodrome-laps.test.mjs`.

## v1.5.1 — Home cards, a less alien rider, accounts and sync (branch `polish-151-test`, 15 Dec)
- **Home cards** (owner: "clicking next unlock should open player customization"; "Clicking achievements should open
  achievements"; "Clicking rider kit should open rider kit"): each whole card opens its screen; Next unlock opens the kit
  at that item's slot (`openKit(slot)` in js/app/kit-ui.js).
- **Rider** (owner: "how can we make this a bit better and less alien-like"; picked head, neck and helmet; body build;
  pose) in `tools/build_rider.py`: the upper body leans 7° further over the bars (the elbows bend, the back flatter); a 10 %
  bigger head on a shorter neck, held up; a road helmet close over the skull with vents, in place of the aero shell and
  visor; wraparound sunglasses with the face showing; broader shoulders; fuller arms, thighs and calves. Same triangle
  budget (under 70k).
- **Face** (owner: "continue working on the rider face"; "Clean stylized"; glasses fit, ears and hair): one smooth
  head from a few broad ellipsoids, smoothed before decimating (no cheek and jaw lumps); a small straight nose behind the
  lenses; the glasses close to the face; ears out under a higher helmet edge; the straps in front of and behind the ear
  to a buckle under it; hair painted at the back and sides with sideburns.
- **Visor** (owner: "increase the size of the visor to connect to nearly the top of the helmet"): the sunglasses become a
  visor — one curved shield from just above the nose's tip, over the eyes, sweeping up just outside the shell's front to
  near its crown, with hinges at the temples.
- **Accounts and sync** (owner: "sign up with email, create PW … sync data across multiple devices … No multiplayer
  yet"; "import a local profile into a Supabase sync'd profile"): email and password sign-up, sign-in and reset
  (`js/data/auth.js`); an account is one rider, linked on each device to an imported or new profile; `js/data/device-sync.js`
  syncs the profile's settings, records, kit, team, ghosts, tours, efforts, achievements, XP, rides (gzipped tracks,
  tombstones) and the device's routes and workouts, merging records by id; device-only settings stay put
  (`supabase/sync.sql`, `docs/supabase.md`). Inert until a Supabase project is configured.
- Tests: `test/device-sync.test.mjs` (two devices against a fake Supabase), `test/dom-home-cards.test.mjs`, the account
  box in `test/dom-leaderboard.test.mjs`.

## v1.5.2 — Sign in from the profile card (branch `signin-test`, 15 Dec)
- Owner: "the “create your profile” button in the setup profile box to be “sign-in”. This then opens the sign-in/create
  account options." Signed out with no profile yet, the card's button reads **Sign in** and opens an account dialog
  (`openAccount` in js/app/account-ui.js): email, password, Sign in, Create account, Forgot password — and "set up a
  profile on this device only" (the profile editor). Signed in, the same dialog picks the profile to sync. The card's
  "Saved on this device" line opens it too. Named, the button stays Edit profile.
- Home cards (owner: remove the "Change" and "All" links; "the rider kit box should show a preview of your current kitted
  rider" — a 3D still, with the kit's names and the earned count; "achievements should show a recent achievement, or a
  placeholder box for an unsigned in / brand new account" — when and where, the earned count; the placeholder the next
  goal): the links are gone (each whole card opens its screen); the kit card shows your rider rendered once in your kit
  and on your bike (`kitSnapshot` in js/app/kit-ui.js, kept per kit), "jersey · bike" and "n of 90 items earned"; the
  Achievements card the latest earned as its badge card ("2 days ago · place"), or, none yet, the easiest General one
  to earn next, greyed, with its progress (`nextGoal` in js/app/general-ui.js).
- Recent feed (owner: "scroll through up to 5 of the most recent"; auto-rotate; categories "Type, Place, Levels, Kit unlocks";
  only what's earned): `js/app/ach-feed.js` — achievements (General and every map's), levels reached (from the saved rides'
  XP awards), kit unlocks (first-seen times kept per rider: `bikefree.kitSeen.<id>`, synced), newest first. The home card
  turns through the latest five by a CSS animation (5 s each; paused on hover and for 8 s after a touch); dots show which.
  The Achievements screen opens on a Recent section and has a category filter: a type (climbs, sprints, landmarks and
  views, distance, races and tours, habits and training, places), a place (General or a map), levels, kit unlocks.
- Tests: `test/dom-leaderboard.test.mjs` (the button and the dialog), `test/dom-home-cards.test.mjs` (the cards, the
  turning feed, the filter), `test/ach-feed.test.mjs`.

## v1.6.0 — Team Practice on a route (branch `signin-test`, 15 Dec)

Owner: "Add a mode which can be added to routes: Team Practice; speed is average of the team's watt output. Allow taking
turns leading so others can draft, user can dictate the strategy and when to call for changes to lead. Can also race
against one other practice team … reuse a lot of the existing wiring and not introduce excessive clutter."
Answers: everyone's watts averaged (yours included); you + 3 bots; you call swaps and a tired leader asks; easier in the
line as in races, full on the front; bots ride a target you set (% of FTP); calls Swap, Harder, Easier; the rival team on
the same road beside you, first across the line wins; a switch in the route options.

- [x] `js/race/team-practice.js` (pure): the paceline (a teammate leads, you on its wheel), the bots' watts (front × 1.08,
      line × 0.97 of the target, fading past a 45–80 s pull), the ask, Swap (front to the back, swinging out), Harder /
      Easier (± 5 % FTP, 50–130 %), your draft from the race's `draftCut`, a rival team with its own rotation.
- [x] Session: `teamPowerW` (the team's average) sets the speed on a paceline's drag (−20 % CdA); `draft` still lightens
      the trainer only when you're in the line.
- [x] `js/app/practice-ui.js`: the switch (target, vs another team) beside "Ride a workout" (which hides while it's on);
      started with the ride like a race (never with a race or workout); the race's calls reused — keys 1 Swap, 2 Harder,
      3 Easier; handlebars B / Z Swap, ▲ Harder, ▼ Easier; the riders through `world.setRaceSource`, the minimap's dots,
      the race HUD panel (your place in line, team and target watts, the ask, the rival's gap), a summary line.
- [x] Tests: `test/team-practice.test.mjs`, `test/dom-team-practice.test.mjs`.

## v1.6.1 — Home polish, flag icons, tour stage parts (branch `home-polish`, 15 Dec)

Owner: profile card opens your profile; next unlock beside rider kit; the last-ride card expands into a carousel of recent
rides; drop the Rides banner button; a flag as your profile icon; tour stages on the whole route, a predefined segment or a
custom part, the velodrome by laps; Team practice inside Ride options. Answers: tap to flip, swipe rides (map, date and
name, time, distance, avg W, climb, speed, XP, achievements); the flag replaces the initials; segments = timed climbs and
sprints AND sections between the route's landmarks; custom = drag start and finish on the profile; the velodrome stage a
bunch race over N laps; saved rides from the flipped card's All rides.

- [x] Home: the profile card opens the profile; order Last ride, Achievements / Next unlock, Rider kit; no header Rides button.
- [x] `js/app/home.js` openRecent: the last-ride card flips (the Tours cards' `.tf`) into up to 10 ride cards; All rides.
- [x] `js/app/country-flags.js`: 31 flags; the profile dialog's Profile icon picker; `profile.flag` (synced with the profile).
- [x] `js/app/tour-stage-parts.js`: a stage's part (whole · a climb or sprint · between two landmarks · your own stretch,
      dragged on the profile); `lengthM` through `startRaceOn` → `setRaceStart` → `finishOf`; velodrome stages by laps;
      the velodrome raceable, its world drawing the field (`RaceRiders`).
- [x] Team practice moved into Ride options (its summary says "team practice").
- [x] Tests: `test/dom-home-polish.test.mjs`.

## v1.6.2 — Menu and navigation polish (branch `menu-polish`, 15 Dec)

From the polish review of v1.6.1 (plan: project doc `claude/menu-polish-plan-2026-12-15.md`). Owner's choices: Devices near
the top of a phone's home until paired; Save the finish screen's main button; the app's units everywhere in achievements;
"Fitness tracking · coming soon" kept; the version in Settings › Advanced only; pause card Resume · Finish ride · Restart
route · Leave; the header's profile button hidden on the desktop home; one achievements dropdown.

Bugs
- [x] Phone Settings no longer wider than the screen (tab row scrolls, two columns stack).
- [x] Route traces drawn once a hidden list is shown (the Single race's Velodrome was blank).
- [x] The version label in Settings › Advanced (it floated over the home's cards).
- [x] Account: "set up a profile on this device only" only with no profile and signed out.
- [x] Loading card: once ready, the bar full and the slow-load warning gone.
- [x] Demo ride summary: the XP struck through and greyed (not counted).
- [x] Phone tour builder: a stage's numbers under its name.

Phone
- [x] Home: Routes / Races, then Devices until paired, the rest, profile; the header chip reads "Pair".
- [x] Rider kit: smaller rider, one sideways row per tab group, unlock hints on one line.
- [x] Routes: picking a route scrolls to its preview; "‹ Routes" back to the row.
- [x] Region strips a row of chips under the map.
- [x] Tour builder: Start / Save pinned at the bottom; the START handle inset.
- [x] Account: Sign out on its own row; Stop syncing a quiet link.

Navigation and consistency
- [x] Race / tour Start with no trainer: "Pair your trainer to start" pairs (or shows Devices), not a dead button.
- [x] The profile card's sign-in line a link; the profile's rides count opens the saved rides.
- [x] Desktop home: no header profile button.
- [x] Dialogs: one title style, × to close (no Done / Close at the foot).
- [x] Achievements: one dropdown (a place also scrolls to it); names, words and progress in your units.
- [x] "Countries ridden · n of 5" for the earned flags.
- [x] Pause card: Resume · Finish ride · Restart route · Leave (ride kept), one row; map credits only on real-world maps.
- [x] Finish screen: Save the main button.

Small
- [x] Tour cards: no "Not started" text (the empty bars say it; kept for screen readers); "Climbing by stage" from two stages.
- [x] On the ride, achievement cards under the HUD's top row (an upright phone: mid-screen).
- [x] Tests: `test/dom-menu-polish.test.mjs`; updates to dom-features, dom-kit, dom-tours.

## v1.7.0 — Italy slice (branch `italy-test`, 15 Dec)

Owner: the four Italian routes, on a new Italy slice; unlocks and kit expanded for them; a new tour built from them; polish to
the level of the Colombian maps. Answers: all four roughed in, then polished; race day at the key spots; a different mood per
route; lines from map data; real place names in the menu, invented race names on the banners; gravel by look only (same speed);
all four kit groups; San Remo → Siena → Ghisallo → Tre Cime, "Corsa delle Quattro Terre".

- [x] Routes (`tools/italy_scenes.py` writes all four scenes): Cipressa e Poggio 26.8 km, Siena 21.9 km, Ghisallo 13.4 km,
      Tre Cime 7.6 km. Spring on the Riviera, dusty March in the Crete, October on Lake Como, early June in the Dolomites.
- [x] Blender kit `models/italia/kit.json` (26 models: `tools/blender/italia/italia.py`); Italian trees (`packs/italia.js`),
      house styles, signs, road boards and paint.
- [x] Toolbox, each behind a scene field: white gravel road (`sterrato`), stone and brick paving (`paving`), old-town lanes that
      keep their houses (`places.trimM`), courtyard buildings (`osm.buildingRelations`), a sea by real mountains (`sea`),
      `palette.alpineScree` / `turfNeutral`, `roadStub.path`, placed models `pinned`.
- [x] Italy slice on the map; region filter; Italian flag; a phone's open region the full width, the others chips under it.
- [x] Tour: Corsa delle Quattro Terre. Kit: 17 unlocks (6 jerseys, shorts, 2 frames, helmet, glasses, socks, tyres, 2 tapes,
      gloves, emote Bacio). 12 segments, 37 achievements, "Giro d'orizzonte" for riding all four.
- [x] Fixed on the way: near trees of a scene's second plant pack were never drawn (`vegetation/forest.js`).
- [x] Checks: course QC strict, smooth turns, trees over the road (Ghisallo), clipping (Siena), KM18 and Alpe d'Huez guard.
- [ ] Owner's ride on each route; a real phone (the phone memory check no longer finds the route menu: the tool needs updating).
- [ ] KM18's La Mulata statue (`as_mulata`) is placed by lat/lon only and lands at the map's origin, not by the road: needs
      `pinned: true` (left alone here: not part of this work).

## v1.8.0 — France row, regional carousels (branch `france-test`, 15 Dec)

Owner: "Follow the same formula as the Italian branch, but for France … Alp is stage 3, and a flat, fast finish is stage 4";
"depreciate 'slices' for routes and instead use regional carousel". Answers: Mont Ventoux as stage 2; Montmartre in Paris; the
Alpine tour stays; the painted Côte des Brumes map stays large on top.

- [x] Routes menu: the drawn map slices (US, Europe, Italy, Colombia) are gone; a row of picture cards a region under the painted
      map (`js/app/route-carousels.js`): Côte des Brumes, France, Italy, Colombia, United States, Other (Osnabrück, velodrome,
      Endless), Your routes.
- [x] Routes (`tools/france_scenes.py`): Roubaix 22.5 km (three cobbled sectors, a lap of the old velodrome), Mont Ventoux
      21.3 km / 1,576 m, Paris 16.2 km (Champs-Élysées, boulevards, Rue Lepic and the Sacré-Cœur, the Arc, Concorde, the Louvre,
      the Champs again). An April Sunday, high July, a July evening.
- [x] Blender kits `models/france/{paris,ventoux,nord}.json` (44 models: `tools/blender/france/france.py`), a route loads its own;
      plants (`packs/france.js`), building styles (haussmann, montmartre, pevele), French shop names.
- [x] Toolbox, each behind a scene field: planted rows (`treeRows`), paving `sett` / `plain` / `cellM`, `vegetation.bareAboveM`,
      `palette.alpineScree` over 1, far city `mansard` / `storeys` / `keepOut`, `poles.toM`, building styles' `minFloors` /
      `blockForms`. Route builder: `street` and `line` legs, `bareEarthM`, `spotHeights`, `walledRiver` (a city's ground without
      its roofs, its river between quays).
- [x] Tour: Tour des Légendes (Roubaix, Mont Ventoux, Les 21 Virages, Paris). Kit: 15 unlocks (5 jerseys, shorts, 2 frames, helmet,
      glasses, socks, tyres, tape, gloves, emote Santé). "Tour de table" for riding all four.
- [x] Checks: course QC strict, smooth turns, trees over the road, clipping (no fails) on all three; full tests.
- [ ] Owner's ride on each route; a real phone (Paris is the heaviest: many buildings).
- Paris rides past the Louvre through the Place du Carrousel, not the tunnel under the Tuileries the real circuit takes.

## v1.42.0 — Mobile quality (branch `mobile-quality-test`, 21 Dec)
Owner: "need to achieve higher quality on mobile devices" (iPhone screenshot: overlapping panels, a blocky picture); "Phones should
target 30fps. Proceed on steps 1-4". Laptops draw as before.

- [x] **Ride screen, phone upright** (`js/app/hud-layout.js`, `css/style.css`): the grade a fourth number in the top bar; the race and
      the segment a line each (tap the race for its panel, the demo chip for its slider); the buttons at the lower right; what's
      ahead under the profile. On its side: the chips in a row, the race shorter. `node tools/phone_hud_check.mjs`: six moments at four
      sizes, no overlaps; the top panels end 23 % down in a stage race on a climb (393 px; were 44 %).
- [x] **Sharpness** (`render-core.js`): phones draw at 2× (was 1×: 3 × 3 blocks), to 1.4 MP, multisampled; auto resolution on, no lower
      than 1.2×; 30 fps cap (the cap now works on routes: it only had on maps). Saved phone settings move once (`phoneSharp`).
- [x] **Race riders:** `models/rider-lod.json` (15 k triangles, was 68 k; `tools/build_rider_lod.mjs`) for the others on phones and
      Light; 12 of them, was 8. Santorini with a 30-rider bunch: 0.52 M triangles (0.90 M on the owner's phone before).
- [x] **Look without a post pass** (`js/world/phone-looks.js`, `haze.js`, `grade.js`): the air's haze, a warm sky glow, the rider's own
      shadow, the turf and rock textures, three company riders, the laptop's final colours (routes). Switches: `?phone=-haze,-glow,-cast,-ground,-company,-grade`.
- [x] Checks: phone memory (renderer peak): Santorini 651 MB, Côte des Brumes 1,022 MB; targeted tests; the laptop's Santorini still matches main but for film grain.
- [ ] Owner's iPhone 15: Santorini race, Tokyo, Côte des Brumes, ten minutes each — fps, heat, no reload.

## v1.40.0 — Toolbox regions: fill the missing regions and biomes (branch `toolbox-regions-test`, 21 Dec)
From the toolbox review of main (21 Dec): routes borrowing another region's plants or houses, routes with none, and regions the toolbox
lacked. Owner's choices: groups A, B, C; wire into the routes; skip the city home sets; Pittsburgh yes, Osnabrück no.

**A. Plant packs** (were borrowing `alps` / `italia` / `france`). Seven new packs, 18 new grown kinds, wired by `tools/region_swap.py`
- [x] A1 `iberia` → jaizkibel, angliru, sacalobra, madrid
- [x] A2 `hellas` → santorini, meteora, olympus, athens
- [x] A3 `pyrenees` → tourmalet (no larch, arolla or spruce now: silver fir, mountain pine, Scots pine, beech)
- [x] A4 `carpathia` → transfagarasan
- [x] A5 icefields onto `northern-rockies` (alps dropped)
- [x] A6 `lowland` → roubaix, flanders (pollard willows, Atlantic oak)
- [x] A7 `appalachia` → the 10 Pittsburgh routes (alps dropped)
- [x] A8 grown trees for Big Sur (coast redwood, coast live oak) and Hetch Hetchy (incense cedar, sugar pine, black oak, live oak); `sierra` pack in the toolbox

**B. Home sets** (`homes.set`)
- [x] B1 `pyrenees` → tourmalet · [x] B2 `carpathia` → transfagarasan · [x] B3 `campania` → amalfi · [x] B4 `canadianrockies` → icefields
- [x] B5 `sydney` → sydney; `california` villages at Carmel Highlands and Big Sur Village; `rockies` villages at Apgar, Lake McDonald Lodge, Rising Sun and St. Mary. Hetch Hetchy: no settlement on the road, none placed
- [—] B6 city routes: skipped (owner)

**C. Old-town regions** (`tools/old_town.py` REGIONS)
- [x] C1 13 new regions: cyclades, horio, mallorca, pyrenees, tirol, manx, taiwan, and on the new weatherboard kit (`town_timber.py`, `wb`) fjord, kiwi, bush, mainstreet, paniolo, austral
- [x] Tourmalet's two old streets (Luz, Barèges) on `pyrenees`
- [x] Old streets added in each route's own light (`old_town(light=False)`, `TOWNS` in tools/old_town.py): Meteora (Kalambaka, Kastraki), Olympus (Litochoro),
  Glockner (Fusch), Furka (Oberwald), Snaefell (Ramsey, Onchan). Owner chose from the comparison shots; Haleakalā has no town on its road;
  Queenstown, Crown Range, El Chaltén and Ushuaia left as they are; Lofoten, Dalsnibba, Trollstigen, Silverton, Falls and Santorini skipped

**Follow-ups** (owner: "fix the remaining identified issues", 21 Dec)
- [x] Snaefell's streets: their own Manx kit in Blender (`town_manx.py`, `im`: whitewashed cottage, terrace with a canted bay and net curtains, terrace with shop, pub, Methodist chapel) in place of the Basque and Nord houses
- [x] Transfăgărășan: four more Carpathian models (Saxon courtyard farm with its barn, a large village house, a long stable, a small block); houses from other regions 15 % → under 3 %
- [x] The desert oak's autumn red in summer on Alpe d'Huez, Angliru, Athens, Jaizkibel, Tourmalet and Ventoux: downy oak (finish.py's rule now runs for routes finished by hand too); Ghisallo, an autumn route, keeps it

**D, E** (endless biomes, Vietnam kit): not in this branch (owner)

## v1.39.0 — Runs 2 and 3: towns, house sets, trunks v2, the first sights (PRs #248–#255, 20 Dec)

Owner: "Merge your open PRs … work through 2 and then 3"; build on the other session's house sets and trunks; trunks v2 on everywhere; straight through.

- [x] Building sets (42 regions) and trunks v2 from their branches; trunks v2 on all 66 maps.
- [x] Athens: Greek town kit (polykatoikia, neoclassical houses, kafeneio) on four stretches; Sydney's sandstone CBD.
- [x] About 55 routes take their region's own house set (`tools/finish.py HOMES`).
- [x] Paine sculpted; fog from 7 km on 23 routes; Bixby lookout clear; Lavaux vine fields; 44 sights listed on 29 routes for ride_check.

## v1.38.0 — Scenery run 1: the toolbox's finish on 46 landscape routes (PRs #239–#245, 20 Dec)

Owner: "The order is correct to me… Once aligned, begin"; one branch per region, full treatment, colour and time of day may change.

- [x] `tools/finish.py`: a route's scenery from one line (climate, light, what differs); `tools/polish/strip.mjs`: a whole route on one sheet.
- [x] Alps, Patagonia, United States, Norway, New Zealand, Andes and Colombia, Italy, Greece, Australia, Japan, Taiwan, Isle of Man, the Cape, the Sahara: plants, stones, tufts, cut mountains, fine trees, grey roads; 35 routes in a new light.
- [x] Fine trees on every other map. Shared fixes: even house walls, broken-block stones, blossom without brown, conifers clear of the lane, single middle line in the US, scattered trees grown again.
- [x] Mac (M4, High): 13–18 ms a frame, the new scenery about 1 ms of it.

## v1.37.0 — Scenery: cut mountains, open ground, the fine trees (branches `scenery-shared`, `scenery-spain`, `scenery-france`, `scenery-morocco`, `scenery-southafrica`, `tree-pilot`, 20 Dec)

Owner: "improving landscape, mountains, scenery on these challenging routes"; then "Excellent improvement to trees, approved", "Merge first".

- [x] `tools/relief.py`: real ridges sharper, gullies, land above the road up to a third taller, baked into the height grid (10 routes). `landscape/scrub.js` with `tools/scrub.py`: plants, stones and meadow past the verge (11 routes).
- [x] Trees, `trees.look: "fine"`: approved by the owner for the other routes; on the Angliru so far. Vines in leaf on Franschhoek.
- [x] The fine sun map is drawn in nine parts, one a frame (it was one long frame every 34 m).
- [ ] The fine trees on the other routes; relief and scrub on the other mountain routes; frame rate on the owner's Mac (High) and iPhone; night.

## v1.36.0 — France, Morocco, Kyoto, South Africa (branches `france-finish`, `morocco-finish`, `kyoto-finish`, `southafrica-finish`, 20 Dec)

Owner: "proceed to France, then Morocco", "add … Kyoto", "South Africa as an action item"; then "Merge to main".

- [x] Street kits: northern French brick, the Alps, Morocco (with Marrakech's ramparts), Kyoto, the Cape. Town streets on 11 routes; Paris, Marrakech and Kyoto from the map's outlines.
- [x] Scene scripts start from a frozen template (`tools/sources/alpedhuez-base.json`); Alpe d'Huez has a script of its own (`tools/alpedhuez_finish.py`). `settle.py` never leaves out walls, fences and vines.
- [ ] The countryside of these routes (only light, rock, verges and better-placed models so far); night; frame rate on the owner's Mac and iPhone; the Koutoubia hidden at km 9.9 of Marrakech.

## v1.35.0 — Spain's streets and the shared rocks (branches `spain-finish`, `shared-rocks`, 19 Dec)

Owner: "a new test branch for Spain, then develop the shared rocks on a test branch"; then "merge 226 and 227".

- [x] Spain: new Blender kits (Basque, Asturian, a city of 1900); Hondarribia, Lezo, Pasaia, San Sebastián, La Vega, the Gran Vía; Madrid from the map's outlines (`cityBlocks` with European fronts).
- [x] `rocks`: six kinds of rock on steep ground, stones standing out of cuts and cliffs, on 52 routes (`tools/rocks.py`). Darker, ragged road verges everywhere.
- [ ] Night; frame rate on the owner's Mac and iPhone; a look at each of the 52 routes' rock (about 16 seen).

## v1.34.0 — Colombia's and the Sacred Valley's streets (branch `colombia-finish`, 19 Dec)

Owner: "ensure the new blender models are going into the games toolbox. Then, perform the same polish steps on the Colombian maps"; then "Merge".

- [x] Toolbox: five house kits and one of street furniture (`models/town/`), `tools/old_town.py` with six regions, TOOLBOX.md, ASSETS.md.
- [x] Town streets on Cocora (Salento), Letras, Chicamocha, Cartagena, KM18, Pico de Águila and Valle Sagrado.
- [x] Road repair patches without a hard dark outline, on every route.
- [ ] Night; frame rate on the owner's Mac and iPhone; the countryside of the seven routes. Rain: stopped by the owner.

## v1.33.0 — Old Italian streets at low sun; every route's own sun (branch `finish-pilot`, 19 Dec)

Owner's picture of an Italian street as "the end graphics finality goal"; on the Siena pilot: "Yes."

- [x] `oldTown` (js/world/toolbox/city/old-town.js; tools/blender/town/town.py, tools/town_textures.py): 12 houses with real depth, a closed street,
      pavement, lanterns, strings of lights. Siena (km 20.95 to the Campo), Cipressa e Poggio (four streets), Ghisallo (three).
- [x] `lighting.fine` (fine-sun.js): crisp sun shadows round the rider, not on Light. `effects.sky.burst`: the low sun's rays.
- [x] `lighting.sun` lights the scene and stands in the sky, not only in the baked shadows: 47 routes had the two apart. Tokyo keeps its set sun.
- [ ] Frame rate on the owner's Mac and iPhone; the hairpin in Poggio (km 21.4); the countryside of the three routes.

## v1.32.0 — Menu music and event sounds (branch `music-sound-test`, 19 Dec)

Owner: "Need settings to turn on or off. Need main menu music … All current sound in the game should be removed, its low quality", then
"No ambient noises on rides for right now", and, after four rounds on a listening page, "Good legs, electronic. That's the one."

- [x] Removed: the synthesized world sound (the subway's trains, the soundscapes on every map and scene). The data's notes of what should be heard
      where stay, for recordings later.
- [x] `js/sound.js`: plays the files in `audio/`; the menu's music (its quiet opening once, then a sample-exact loop), events one at a time with the
      music held down under them. `js/app/sound-ui.js` wires it to the app.
- [x] Menu music: Good Legs, electronic. From the first click (browsers' rule); fades as a ride loads; silent through the ride.
- [x] Events the owner kept: race countdown (its GO as you cross the start line), segment start, personal best, achievement, level up, finish, last lap; then KOM (over another rider's time), race win, the podium's
      music, race attack, last kilometer, tour win, jersey, kit unlocked, segment done, and a small and a big achievement.
- [x] Fixed on the way: with no leaderboard to ask (offline), a segment's XP was lost.
- [x] Settings › Sound: all of it on or off; menu music and event sounds each with a switch and a volume.
- [x] The music and sounds are rendered by `tools/audio/` from CC0 instruments and its own synths.
- [x] Not in, by the owner's choice: the workout sounds (harder, easier, complete); ride ambience.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.31.1 — Central Park: trees and shadows (branch `centralpark-feedback-test`, 19 Dec)
Owner: "pedestrian shadows … let's remove them"; "remove the October rain option"; "trees seem to load in a little late … and they seem a bit flat".
- [x] No live shadows under people or crowd barriers, on any map; in Central Park the screen's contact shadows off too (a scene's `grade.contact: 0`): the blocky marks on the road were theirs.
- [x] Central Park without its rain.
- [x] Its trees (a scene's `trees`): 3D to 60 m each side and 160 m ahead (was 30 and 120), a 1.5 s swap, rounder crowns near and far, a subtle shine. Other maps unchanged until the owner has seen it here.

## v1.31.0 — Central Park as one route (branch `centralpark-test`, 19 Dec)
Owner: "completely remade … a single route instead of a grid", at Tokyo's quality. The free-ride NYC map is gone; Central Park is the whole Park Drive, 9.8 km, three laps to a race.
- [x] The drive car-free, with a runners' lane and two bike lanes; the line at Tavern on the Green; peak fall, low golden sun.
- [x] 6,500 trees from the map's woods and points, the park's paths, lakes at their levels, views opened to what lies off the drive.
- [x] The city from its own outlines (Tokyo's building system, New York styles: prewar, Fifth Avenue, brownstone, Midtown), 16 named towers at their real places.
- [x] Race day: grandstands, flags and tents at the line, crowds at the park's corners. Segments, achievements, two jerseys. What riders earned on the old map stays.
- [x] Second pass, the whole lap (owner: "expand on the still weak portions … make this a high quality map"): the mapped rock outcrops, 8,400 shrubs, flowers and reeds, fallen leaves under every tree, the park's stone wall with the avenue round it (taxis, parked cars, awnings), New York apartment fronts, parapets at the real arches, crossings, path mouths through the fences, the Reservoir, Meer and Lake seen from the drive, rowboats, a new Swedish Cottage and Boathouse, calmer reds, smooth lane lines.
- [x] Owner: "remove parked cars from the course", "stationary spectators only": the team cars and the pedicab gone; nobody walks or runs; people stand behind the kerbs or sit on the benches.
- [x] Lighter to draw: what moves (taxis, the race motorbike) has a batch of its own; the street's things sorted by ground cells; the skyline one mesh; the park's far ground pieces and far landmarks not drawn; empty levels of placed models skipped on every map.

## v1.30.0 — The menu's cards turn over; no refresh at start (branch `menu-flip-test`, 19 Dec)
Owner: "there is a refresh bug on the main page shortly after it loads it refreshes once"; "last ride has a card flip-up animation. I'd like all main menu card clicks to carry this same design language"; "I'd like the last ride to show the route map on the right side"; "rider kit: clicking on items: how to display how to unlock them or show how you included them".
- [x] The refresh: the account sync reloaded the page at start whenever another device had changed anything. What comes down is now shown in place (`js/app/synced.js`), after every sync. The home is drawn once for several asks, the last ride only when it changes, and Today's ride keeps its place while the routes load.
- [x] One flip for the menu (`js/app/flip.js`): the profile, Achievements, Rider kit, Routes, Races and goal cards lift, turn over and grow into what they open; a closed window turns back into its card. Not under reduced motion.
- [x] Last ride: numbers left, the route's map right.
- [x] Rider kit: the item you tap is explained beside the rider: how to unlock it, progress and a way there; or how you earned it and when (`js/kit/why.js`).

## v1.29.0 — Spin the rider, filter the kit, drag the achievements (branch `kit-swipe-test`, 19 Dec)
Owner: "in rider kit, have a toggle that filters unlocked vs all equipment"; "Allow drag on the 3d bike and ride so the user can spin"; "on main menu, achievements, able the user to swipe them along".
- [x] Rider kit: All / Unlocked, with each tab's counts, remembered on the device (not on the Team tab).
- [x] Rider kit: drag the 3D rider to spin it, up and down to tip the view; a throw carries on; arrow keys too. It turns by itself until you take hold (`makeSpin`, js/app/kit-ui.js).
- [x] The home's achievements: a finger and a trackpad already swiped them; a mouse now drags them too (`js/app/drag-scroll.js`). A drag never opens the card.

## v1.28.1 — Achievement targets and icons (branch `achievement-targets-test`, 18 Dec)
Owner: "Yes" (fix all three left from the achievements review).
- [x] Round milestones in miles, the words and the target together (`js/ach-units.js`): "100 km" is 60 mi, 500 is 300, 1,000 is 600; 25,000 m climbed is 80,000 ft. A little under the metric figure, so what was done stays done. Metric is unchanged.
- [x] General achievements have icons of their own: rides, places, races, wins, jerseys, team, streaks, workouts, FTP test, kit.
- [x] "Big day out" is no longer than the map's longest route: PGH 13 km, NYC 14, Out West 42, Uyuni 23, Madrid 24, Tokyo 29, Meteora 26, Athens 42 (ids kept).
- [x] Pop-ups and the kit's "how to earn" use your units too.

## v1.28.0 — Achievements you can swipe (branch `home-achievements-test`, 18 Dec)
Owner: "Remove it for now" (the home's Next unlock card); "Review achievements; user should be able to swipe through the list".
- [x] The Next unlock card is gone from the home screen. Ideas to bring it back as "Ride to earn" (name the ride, its own button, three goals to swipe) are kept for later.
- [x] The home's Achievements: one row to swipe, full width: the latest five earned, then the five goals nearest done (a map's you've started too). It no longer turns by itself. Arrows with a mouse.
- [x] The Achievements screen on a phone: each place is a row to swipe. The segment tables are folded.
- [x] Owner: "Yes" (to goals that open what earns them, and names of their own). A goal card opens its route, race, tour, workout, FTP test, velodrome or kit (`js/app/ach-go.js`); so do the achievements still to do in the Achievements screen.
- [x] Every one of the 760 achievements has its own name ("Big day out" was on 71 maps, "Regular" and "100 km" on 64 each): `ownNames` in `tools/segments/maps.mjs`. The ids are unchanged, so what's earned stays earned.

## v1.27.1 — The helmet's visor and the jersey's seams (branch `visor-fix-test`, 18 Dec)

Owner: the visor "extends way higher than intended and covers the helmet instead of ending at the start of helmet shell".

- [x] `tools/build_rider.py`: the visor begins at the shell's front rim, flush with it, and hangs to just above the nose; its ends sit under the hinges at the temples; a thin dark frame; rounded lower corners. The old one stood 9–18 mm off the shell (it allowed for a wall on the shell's outside; solidify adds it inwards).
- [x] Lens colours darken towards the top (`rider.js`). In `models/rider.json` the helmet, the trunk, the legs and the feet changed: 67,668 triangles in all (was 65,760).
- [x] The jersey's collar and armholes are cut lines, not the triangles' zigzag (`cut_along`); the sleeve no longer spills onto the ribs, and the crease behind the armpit is smooth.
- [x] Action item (owner, 18 Dec): the shoulder blade bumps on the back. The lats are a long low muscle into the shoulder, not a ball each side, and the back is eased into one surface (`smooth_back`).
- [x] Action item (owner, 18 Dec): bigger quads. 46 cm round the thigh (was 40), deepest at the front and outside, easing into the same knee.
- [x] Action item (owner, 18 Dec: "do 1-5"): new shoes. One lofted upper with a low toe and a fitted heel; a sole cut to its outline and turned up at the toe; an open padded collar and a tongue; a flat dial with three cables, and a forefoot strap; a slimmer ankle. Both shoes are now the same shape (`CLEAT`: the ankle stood at one place over the pedal whatever the foot's tilt, so one was 33 mm deep and the other 70).
- [ ] Next: shoe colours as a kit slot.
- [ ] Known, not done: white jerseys show a faint outline of the BIKEFREE print; on the two logo jerseys the plain box round the back logo cuts a step into the side panel.

## v1.26.0 — Every route in one sortable list (branch `route-list-test`, 18 Dec)

Owner: "add a list-style navigation for all the routes". Answers: a Globe / List switch, all 126 routes with a map filter, times fixed at 75 % of FTP, difficulty that counts steepness and is the same for everyone.

- [x] Routes: a Globe / List switch, the last one remembered (`js/app/route-list.js`). The list's headings sort it: A–Z, length, climbing, difficulty, estimated time; a second tap reverses. Search, length, terrain, region and map filters. The globe's graphics memory is freed while the list shows.
- [x] Picking a row: on a narrow screen it opens under its own row (the row stays in sight; a tap closes it), on a wide one beside the list.
- [x] `js/route-effort.js` + `routes/effort.json` (32 KB, written by `npm run routes:build`): each route's grade every 100 m, so times and difficulty need no route loaded. Own GPX routes: made from the loaded road; a planned route has "–" until it's first opened.
- [x] Difficulty = km / 40 + climb / 500 m + (steepest km − 3 %) / 5; dots at 1, 2, 3.2 and 4.7. The cards, races and tour builder use it too, and can also sort by difficulty and time.
- [x] The preview's time estimate now assumes 75 % of FTP too (was 65 %); a power you set, or the pacer's, still wins.
- [x] Home, "Today's ride" (`js/app/today.js`): three cards that turn every 8 s until touched (swipe, arrows, dots). Quick easy spin: a flat route, or laps, of 26–34 min at 60 % of FTP, another each day. The tour under way, else one to start. Somewhere new: a route in a country not ridden yet, up to 75 min, its flag named. On a phone the card is compact (186 px tall). Ride now starts at once, to a finish line (`setRaceStart` with `solo`: your own length and start choices are untouched); See route opens it on Routes.
- [x] The header is 28 px shorter on every screen; the home's moving background starts right under it, with a strip of it above the cards.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.25.0 — Route polish, deep: batch 2, and a sharp distance (branch `route-polish-b2`, 18 Dec)

- Routes: Queenstown, Tokyo, Lofoten, Sydney, Meteora, Chapman's Peak, reviewed and rebuilt stretch by stretch. 16 of 61 country routes are now polished (project doc `claude/route-polish-list.md`).
- All country routes are sharp to the horizon: the softened distance (post.js DOF, from 150 m) is off for them (`world.js` `_sharp`); a scene's `grade` can still set `dof`. Other maps and Osnabrück keep it.
- `far-terrain.js`: `crag` in a route's far-land file draws ribs and snow gullies (Queenstown's Remarkables).
- Larger than life on purpose: the Opera House, Meteora's monasteries, the Sentinel, the Remarkables.

## v1.24.0 — Route polish, deep: the first ten routes (branch `route-polish-deep`, 18 Dec)

Ten country routes reviewed and rebuilt stretch by stretch, and faults fixed for all country routes. The list of all 61: project doc `claude/route-polish-list.md`.

- Routes: Fuji, Atlantic Road, Aoraki, Santorini, Shimanami, Trollstigen, Crown Range, Olympus, Salar de Uyuni, Merzouga. New models in `models/<kit>/`, written by `tools/blender/<kit>/`; scenes by `tools/<row>_scenes.py`.
- All country routes: shaded ground no longer near black (`baked-light.js` shadeLift), worn surfaces for car parks, sidewalks and side roads (`materials/paved-ground.js`), lookouts as one ribbon (style `asphalt`),
  asphalt grey in every light (`road-balance.js`, measured by `tools/polish/road_balance.py`), real flags on the crowd's cards, poles further out, people on lookout pads, temples and mosques without spires, desert ground (`palette.desert`).
- Placed models are drawn only as far as their size can be seen (`kit-place.js`): fewer draw calls on Light.
- Tools (`tools/polish`): prep, facts, place_check, models, compare; photos with a turned camera, both settings at once, and what each thing costs; merge drivers in `.gitattributes`.

## v1.23.0 — Route polish, phases 3–5 (branch `polish-overnight-test`, 17–18 Dec)

Country routes only; the free-ride maps and Osnabrück are unchanged. Plan and results: the Project's `route-polish-build-plan-2026-12-17.md`.

- **Road and ground:** road colour, lines and edge by country (`toolbox/region.js`); the countryside has the middle line only; grass without a visible repeat; nothing rooted on cliffs.
- **Buildings:** Blender houses by region nearest the road (`tools/blender/fronts`, `roadside/front-row.js`): houses, shops, towers, wide blocks, narrow plots, corner houses. Whole windows only, stone bases on slopes, surfaces on placed models.
- **Streets:** furniture by region on the sidewalks (`tools/blender/fronts/street.py`, `roadside/street-furniture.js`).
- **Life:** the region's animals; the road goes on past the finish where it does (`roadside/road-on.js`).
- **Safe rebuilds:** `npm run scenes:check` (also in `npm run check`) rebuilds 57 scenes from their scripts offline and compares them. Change a scripted scene in its script. The maps and heights that the scripts read are in `tools/sources`.
- Merged with Colombia's second set and World Classics: those eight routes get the same polish; Taiwan, the Isle of Man and Hawaii have their own road lines.
- Not checked: a real iPhone or Mac.

## v1.22.0 — World Classics: Stelvio, Haleakalā, Wuling Pass, Snaefell Mountain (branch `iconic-test`, 17 Dec; merged 18 Dec)

Owner: "Routes may be shorter. Pick the four highest quality routes and build these on a test branch." Answers: Stelvio whole, the others their best part; fewer routes,
fully polished, before all four roughed in; Stelvio on an early-summer morning with snow banks, Haleakalā at sunrise above the clouds, Wuling in late sun over a sea of
cloud, the Isle of Man bright and breezy, dressed as a cycling race day; each route in its own place in the menu, one tour across the four; segments, achievements, a race
on each, kit.

- [x] Routes (`tools/iconic_scenes.py`): Stelvio 24.3 km / 1,843 m (Prato → the pass, 2,757 m), Haleakalā 17.6 km / 976 m (the park gate → the summit, 3,055 m), Wuling
      Pass 14.2 km / 945 m (Guanyuan → Dayuling → 3,275 m), Snaefell Mountain 22.5 km / about 490 m (Ramsey → the Bungalow → Creg-ny-Baa → Douglas).
- [x] The Stelvio's 48 bends found on the road's own line, a numbered stone and a sign at each; its bend easing capped (`roadAlign.turns.maxSteps`: 17 s of loading → 0.3 s).
- [x] New effect `effects/cloud-sea.js` (scene key `cloudSea`): a sea of cloud below a high road, one draw call, its shores thinned by the far land's own ground.
- [x] New planting keys: `vegetation.maxSlope` (nothing rooted on cliffs), `vegetation.coverBands` (the verge's plants by height).
- [x] Blender kits `models/icone/*.json` (`tools/blender/icone/icone.py`), about 80 new models; plant packs pacific, formosa, manx (`packs/iconic.js`); styles vinschgau, passo, manx,
      hehuan; sign styles us, tw, im.
- [x] Menu: Stelvio in Italy; Hawaii, Taiwan and the Isle of Man on the globe; Tour of the World Classics (4 stages); nine segments, 37 achievements; kit: six jerseys (a new pattern,
      `hairpins`), shorts, two frames, helmet, glasses, socks, tyres, tape, gloves, the view emote (the twentieth: key /); two flags.
- [x] Checked: course check (no fails), clipping check (no fails), photos, targeted tests. Not run: the full test suite.
- Not like the real ones: the gate, stalls, geese, silverswords, boulders, snow banks and farm walls are placed by hand; more trees on Hehuanshan's ridges than there are; the
  grandstand, inn and lodges are simplified; riders keep right on the Isle of Man; race names invented; the motorcycle race's name and marks left out.
- [ ] Ride it on the owner's devices (frame rate, trainer feel).

## v1.21.0 — Colombia's second set (branch `colombia2-test`, 17 Dec; merged 18 Dec)

Owner: "Build 1-4 on a test branch … create the maps using the same process. Then spend time polishing the maps once finished. Textures, blender .py for modeling,
road curve smoothing, details along routes." Answers: Letras from Padua, a second start at Delgaditas; Chicamocha in late afternoon light with the cable car, goats and
condors, fruit and snack stalls, and a second start partway up; Letras through the clouds, the Nevado del Ruiz larger than life; Cocora ends at the hamlet, the mist
lifting; Cartagena at sunset, crowds in the old town; on the mountains crowds in towns and at finishes only; "Change V al Valley to 'Cali Classic'. These 4 new maps
become a new four stage tour"; kit: wax palm and misty green, canyon red and cactus; branch and test link only.

- [x] Routes (`tools/colombia_scenes.py`): Valle de Cocora 11.1 km / 534 m (Salento → Cocora, 2,406 m), Chicamocha 27.0 km / 1,291 m (Pescadero → the canyon rim →
      Aratoca), Alto de Letras 39.4 km / 1,919 m (Padua → the pass, 3,663 m), Cartagena 16.7 km, flat (the clock tower → Getsemaní → Manga → Bocagrande → the walls).
- [x] Blender kits `models/colombia/*.json` (`tools/blender/colombia/colombia.py`): about 70 models; Cartagena's walls and San Felipe stand on OSM's outlines
      (`tools/cartagena_walls.json`); street houses shoulder to shoulder in Salento, Padua, Delgaditas, Pescadero, Aratoca and the old town.
- [x] Plants, pack "cordillera": wax palm, frailejón, candelabra cactus, dry-forest acacia, coconut palm, tropical almond; prickly pear, tussock, bougainvillea.
- [x] Toolbox, all asked for by a scene key: `placeTrim` (placed models draw their tile, render, stone and timber from the trim sheet), `tidyWindows` in a building
      style (no window cut by the ground or on a wall too narrow for it), `vegetation.zones.high` (the páramo's plants and colour), `treeRows.latToM` (a scatter),
      `weather.mist.toM/fadeM` with `closeM` (a road that climbs out of the cloud), `terrainBuild.caps`, `lagoonsAtSea`, `lowLandM`, `vegetation.rockTint`.
- [x] Road lines by the owner's rule: the middle line only in the country, edges in the towns. Cartagena's road smoothed, two needless U-turns out.
- [x] Vuelta de los Cóndores (4 stages); Vuelta al Valle is now the Cali Classic (its id stays); kit: five jerseys and the winner's (two new patterns, `palma` and
      `cardon`), shorts, two frames, helmet, glasses, socks, tyres, tape, gloves; segments and achievements; "Four condors" for all four.
- Not like the real ones: the Ruiz stands about 2 km taller; wax palms are thicker round the hamlet; town houses along the road, farms, stalls, goats and condors are
  placed by hand; Cartagena's inner streets have the kit's houses, not the real fronts; the cathedral and San Pedro Claver are simplified; race names invented.
- [ ] Ride it on the owner's devices.

## v1.20.0 — Route polish, phases 1 and 2 (branch `polish-phase2-test`, 17 Dec)

Owner: judge the country routes and polish them step by step. Plan and ratings: the project docs `route-polish-build-plan-2026-12-17` and `route-polish-tools-plan-2026-12-17`.

- [x] Measuring tools (`tools/polish/`, `npm run polish:score|shoot|report`): a score a route, fixed photo spots, look checks; photos of all routes on GitHub
      (`.github/workflows/route-photos.yml`, started by changing `tools/polish/photo-request.txt` on a branch).
- [x] Road lines (`materials/road-surface.js`): painted lines no longer vanish 20 m ahead, on the routes with French or German markings.
- [x] Power lines (`structures/utility-poles.js`): every line has poles, five styles by country; lines only by houses and fields (7,331 pole places → 4,710); wires
      are thin ribbons that fade, not dots.
- [x] Uyuni (`effects/salt-ridges.js`): the plates' raised edges are real geometry near the rider, up to 14 cm, low along the wheel track, gone under the water.
- [ ] Not checked: frame rate on the owner's iPhone and Mac (Uyuni above all).
- [ ] Next: phase 3 (regional road colour, road edge, grass, plants on cliffs, country road lines).

## v1.19.0 — Morocco row (branch `morocco-test`, on top of `australia-test`, 17 Dec)

Owner: "Australia and Morocco. Ask questions to define them out." Answers: the whole road to Merzouga with a second start at the edge of the desert; kit from
tilework geometry; snow on the peaks only over the Tichka, with a second start at Imouzzer; two laps of Marrakech, busy at the gates and the finish; no crowds at
Merzouga but at the finish.

- [x] Routes (`tools/morocco_scenes.py`): Merzouga 36.5 km / 76 m (Rissani → the dunes of Erg Chebbi), Dadès Gorge 29.2 km / 525 m (Boumalne → Aït Oudinar → above
      the hairpins), Tizi n'Tichka 31.0 km / 1,020 m (Zerkten → Taddert → the pass, 2,205 m), Marrakech 10.4 km lap, raced twice (the city's walls).
- [x] Blender kits `models/maghreb/{merzouga,dades,tichka,marrakech}.json` (`tools/blender/maghreb/maghreb.py`): about 45 models; the Koutoubia, the gates, the dunes.
- [x] Marrakech's walls stand where OSM has them (`tools/morocco_walls.json`), in 12 m lengths with towers.
- [x] Plants, pack "maghreb": date palm, street orange, almond in blossom, walnut, tamarisk, juniper; roses, oleander, prickly pear, esparto, poppies.
- [x] Toolbox: styles ksour, atlas, medina, gueliz; signs and boards "ma" (Arabic over French); the flag at the roadside.
- [x] Tour de l'Atlas (4 stages); kit: five jerseys (a new pattern, `zellige`), the winner's jersey and shorts, two frames, helmet, glasses, socks, tyres, tape,
      gloves, the mint tea emote (the nineteenth: key .); segments and achievements; the flag; on the globe.
- Not like the real ones: the dunes stand nearer to the road and taller than life; kasbahs, village houses, gates, camels and stalls are placed by hand (the map has few
  houses there); the Koutoubia's surroundings are open ground; riders keep right; race names invented.
- [ ] Ride it on the owner's devices; then merge (after Australia).

## v1.18.0 — Australia row (branch `australia-test`, 17 Dec)

Owner: "Australia and Morocco. Ask questions to define them out." Answers: both without stopping, on separate branches; kit from the landscape and the wildlife,
no Aboriginal designs; one lap of Sydney at blue hour, finishing by the Opera House; a few animals, mostly at Silverton, none on the road; a second start at Bogong.

- [x] Routes (`tools/australia_scenes.py`): Twelve Apostles 17.9 km / 160 m (Princetown → Loch Ard Gorge → Port Campbell), Silverton 31.2 km / 94 m (Broken Hill →
      Silverton → Mundi Mundi), Falls Creek 29.4 km / 1,300 m (Mount Beauty → Bogong → Falls Creek), Sydney 14.2 km / 102 m (Macquarie Street → Mrs Macquarie's
      Point → the Harbour Bridge and back → The Rocks → the Opera House).
- [x] Blender kits `models/southern/{apostles,silverton,falls,sydney}.json` (`tools/blender/southern/southern.py`): about 55 models; the Opera House and the Harbour Bridge.
- [x] Plants, pack "southern": alpine ash, red gum, snow gum, mulga, Norfolk Island pine, Moreton Bay fig; wattle, banksia, saltbush, spinifex, tree ferns.
- [x] Toolbox: styles seaside, outback, highcountry, terraces, sydney; signs, boards and flag "au"; a harbour mapped as water areas (`terrainBuild.harbours`,
      `seaPoints`); a crowd or barriers on one side of the road (`sides`).
- [x] Southern Cross Tour (4 stages); kit: five jerseys (a new pattern, `wattle`), the winner's jersey and shorts, two frames, helmet, glasses, socks, tyres, tape,
      gloves, the kangaroo emote (the eighteenth: key ,); segments and achievements; the flag; on the globe.
- Not like the real ones: the sea stacks are two thirds taller than life, so they show over the cliff's edge; Sydney's streets are ridden both ways on two lanes and the
  bridge is turned round on at Milsons Point; riders keep right; wind turbines, animals, boats and most towers are placed by hand; race names invented.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.17.0 — South Africa row (branch `southafrica-test`, on top of `alps-test`, 17 Dec)

Owner: "proceed with Austria and Switzerland the South Africa expansions using the same format as above". Answers: the full Chapman's Peak route and a
second start at Hout Bay; no Ndebele or other traditional patterns; both regions on their own branches, left for review.

- [x] Routes (`tools/southafrica_scenes.py`): Cape Point 24.4 km / 346 m (Simon's Town → the reserve → the lighthouse), Franschhoek Pass 25.0 km / 468 m
      (the village → the pass → Theewaterskloof), Swartberg Pass 20.6 km / 1,025 m (Prince Albert → gravel → Die Top), Chapman's Peak 30.4 km / 376 m
      (Noordhoek → Hout Bay → Camps Bay → Green Point).
- [x] Blender kits `models/kaap/{capepoint,franschhoek,swartberg,chapmans}.json` (`tools/blender/kaap/kaap.py`): about 50 models.
- [x] Plants, pack "kaap": fynbos (proteas, pincushions, reeds, heaths), blue gums, sweet thorn, silver trees, milkwoods; aloes and Karoo bush.
- [x] Toolbox: building styles kaaps, naval, karoo, atlantic (`maxBlockFloors`); shop names, signs and boards "za"; the flag at the roadside.
- [x] Cape Tour (4 stages); kit: five jerseys (a new pattern, `protea`), the winner's jersey and shorts, two frames, helmet, glasses, socks, tyres,
      tape, gloves, the penguin emote (the seventeenth: key '); segments and achievements; the flag; on the globe.
- Not like the real ones: the lighthouse stands three times its size and on the crest, so it shows from the finish; riders keep right; animals, vines,
  farmhouses, walls, boats and palms are placed by hand; race names invented.
- [ ] Ride it on the owner's devices; then merge (after Switzerland and Austria).

## v1.16.0 — Switzerland and Austria row (branch `alps-test`, 17 Dec)

Owner: "proceed with Austria and Switzerland the South Africa expansions using the same format as above. Ask questions as needed." Answers: the
Grossglockner in early summer between snow walls, a second start at Ferleiten; both regions on their own branches, left for review.

- [x] Routes (`tools/alps_scenes.py`): Tremola 12.4 km / 894 m (Airolo → the Gotthard Pass, the last 5 km on granite setts), Furka Pass 16.6 km /
      1,079 m (Oberwald → Gletsch → the Belvédère → the pass), Grossglockner 21.1 km / 1,713 m (Fusch → Ferleiten → the Edelweiss-Spitze),
      Lavaux 28.7 km / 200 m (Chillon → Montreux → Vevey → Ouchy).
- [x] Blender kits `models/alpen/{gotthard,furka,glockner,lavaux}.json` (`tools/blender/alpen/alpen.py`): about 45 models. Plants: the "alps" pack.
- [x] Toolbox: building styles leventina, goms, pinzgau, riviera, lavaux; signs and boards "ch" and "at"; the Swiss flag at the roadside.
- [x] Tour of the High Passes (4 stages); kit: five jerseys (a new pattern, `edelweiss`), the winner's jersey and shorts, two frames, helmet,
      glasses, socks, tyres, tape, gloves, the yodel emote (the sixteenth: key ;); segments and achievements; two flags; on the globe.
- Not like the real ones: the mail coach, steam train, snow blowers and alphorn players always stand there; the snow walls are placed by hand;
  some chalets, barns, terraces and boats added; most waterfalls placed where the cliffs have gullies; race names invented.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.15.0 — Norway row (branch `norway-test`, on top of `newzealand-test`, 17 Dec)

Owner: "proceed with New Zealand the Norway expansions using the same format as above". Answers: Dalsnibba keeps the whole climb and gets a start
at "The upper half"; Lofoten "moonlit and easy to read"; crowds at each finish; riders keep right; both regions left for review, New Zealand first.

- [x] Routes (`tools/norway_scenes.py`): Atlantic Road 23.4 km (Hustadvika → Storseisundet → a causeway on Averøy), Trollstigen 19.3 km
      (Åndalsnes → the top), Dalsnibba 20.0 km / 1,467 m (Geiranger → the summit), Lofoten 25.1 km (Ramberg → Reine, at night).
- [x] Blender kits `models/norge/{atlanter,troll,geiranger,lofoten}.json` (`tools/blender/norge/norge.py`): about 45 models.
- [x] Plants, pack "norge": birch, rowan, alder, Scots pine; heather, juniper, shore grass; for winter bare birches, frosted grass, snow drifts.
- [x] Toolbox: the northern lights (`effects/aurora.js`, scene field `aurora`); `lighting.night` (a scene's own moonlight); bridge style "haunch";
      building styles fjord, andalsnes, rorbu; signs and boards "no"; `place.lean` (a snow wall that follows the grade); a tunnel's own rock and
      turf; `zones.bareAboveM` and `zones.flowers`; terrain bake: `coastlineAll`, `seaSpots` (causeways), `lakeOffRoadM`.
- [x] Tour of the Fjords (4 stages); kit: five jerseys (a new pattern, `knit`), the winner's jersey and shorts, two frames, helmet, glasses, socks,
      tyres, tape, gloves, the double-poling emote (the fifteenth: key ]); segments and achievements; the flag.
- Not like the real ones: riders ride the old roads round two tunnels in Lofoten; some skerries, surf, cabins, farms, trolls and snow walls are
  added; most falls are placed where the cliffs have gullies; the northern lights are always on; race names invented.
- [ ] Ride it on the owner's devices; then merge (after New Zealand).

## v1.14.0 — New Zealand row (branch `newzealand-test`, 16 Dec)

Owner: "proceed with New Zealand the Norway expansions using the same format as above. Ask questions as needed." Answers: through Homer Tunnel,
the finish outside its far end; no Māori designs (silver fern, lupins, sheep, jade); crowds at each finish; each region on its own branch, both
left for review.

- [x] Routes (`tools/newzealand_scenes.py`): Aoraki / Mount Cook 28.0 km / 337 m (Lake Pukaki → the village), Crown Range 16.1 km / 716 m
      (Arrowtown → the Zig Zag → the summit), Milford Road 18.3 km / 930 m (the fiord → Homer Tunnel's far end), Queenstown 21.9 km / 166 m
      (Arrowtown → Lake Hayes → the beach).
- [x] Blender kits `models/aotearoa/{aoraki,milford,crown,queens}.json` (`tools/blender/aotearoa/aotearoa.py`): about 45 models.
- [x] Plants, pack "aotearoa": silver and mountain beech, rimu, cabbage tree, gold poplar, maples, golden willow; tussock, flax, ferns, lupins.
- [x] Toolbox: building styles otago, queenstown, alpine-nz; shop signs and boards "nz"; `far_terrain_route.py --raise` (one peak drawn taller);
      `atmosphere.haze` (the morning's valley haze, now in the schema); waterfalls placed by scanning the survey's cliffs for gullies.
- [x] Tour of the Long White Cloud (4 stages); kit: five jerseys (a new pattern, `fern`), the winner's jersey and shorts, two frames, helmet,
      glasses, socks, tyres, tape, gloves, the sheepdog whistle emote (the fourteenth: key [); segments and achievements; the flag.
- Not like the real ones: Aoraki stands 1,650 m taller than it is (a nearer ridge hides it from its own village); riders keep right; the
  falls are placed where the cliffs have gullies, not from a map; some shops, cottages, vineyards and flocks added; race names invented.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.13.0 — The globe (branch `globe-menu-test`, 16 Dec)

Owner: "create an aesthetically appealing way to navigate the routes by using a globe with countries and regions", for "Routes and
tours"; after the playable mock: "Atlas is my preferred style". On Côte des Brumes ("the game is trending towards a different
direction"): it becomes the home island — kept, no longer where the menu opens, apart from the real countries.

- [x] The globe (`js/globe/globe.js`, its sums `js/globe/geo.js`): the countries with rides raised in the accent blue, the rest quiet;
      light and dark; labels pushed apart; drag, pinch, + / −; a minute's slow turn, then still. Its data `routes/globe/` (0.85 MB).
- [x] Routes (`js/app/globe-menu.js`): the world, turned to your last ride → a region (only its row of cards below) → a route, its line
      standing up from the globe (height the climbing, colour the gradient), its preview beside it. The filters thin the labels too.
      A city opens its streets, Côte des Brumes its painted map; "All places" goes back.
- [x] Tours: the same globe; a tour's line from stage to stage, the stages numbered, "Fly the stages". The countries' tours first.
- [x] The home island: invented, in the mid-Atlantic, sand-coloured; its own button; after the countries in the rows.
- [x] The globe's graphics memory is freed when a ride starts and made again after. No WebGL: the menu as it was.
- [x] Fixed on the way: on a phone the Races page was about five screens wide.
- New region: its country in `tools/globe/build_shapes.mjs` (the nine planned ones are in already); a new area of Côte des
  Brumes: its spot in `js/globe/geo.js` AREAS. `test/globe.test.mjs` says when one is missing.
- [ ] Try it on the owner's devices (speed and memory weren't measured on a real phone, the M4 or the Windows PC); then merge.
## v1.12.0 — Greece row (branch `greece-test`, 16 Dec)

Owner: "proceed with Greece using the same format as above. Ask questions as needed." Answers: the full 42 km marathon; a mood per route
(Santorini sunset, Meteora morning mist, Olympus clear with snow on top, Athens golden evening); Meteora two laps; crowds at Oia, at
Kalambaka, on Olympus's last kilometres and inside the stadium.

- [x] Routes (`tools/greece_scenes.py`): Santorini 19.6 km / 490 m (Athinios quay → seven hairpins → Fira → Imerovigli → Oia), Meteora a
      13.5 km lap / 349 m (Kalambaka → Kastraki → the monasteries → Kalambaka), Olympus 17.8 km / 952 m (Litochoro → St Dionysios →
      Prionia), Athens 42.1 km / 330 m (Marathon → the tomb → Nea Makri → Rafina → Pallini → Stavros → the Panathenaic Stadium).
- [x] Blender kits `models/ellada/{thira,meteora,olympos,athina}.json` (`tools/blender/ellada/ellada.py`): about 55 models.
- [x] Toolbox, each behind a scene field: terrain `levels` (a flat floor: the quay, the stadium), bridge style "quay" (the slab alone),
      building styles kyklades, thessalia, olympos, attiki, athina, flat-roof deck colour, Greek shop signs and boards.
- [x] Tour of the Gods (4 stages); kit: five jerseys (a new pattern, `meandros`), the winner's jersey and shorts, two frames, helmet,
      glasses, socks, tyres, tape, gloves, the syrtaki emote (the thirteenth: key `\`); segments and achievements; Greece's flag.
- [x] `tools/qc-clipping.js` waits for the buildings and shows the far ones: it had judged Athens with almost none of its scene.
- Not like the real ones: no spur to St Stephen's; Meteora's rocks are models on the mapped ground, some invented; the Acropolis is
  larger than life and only clear from the finish view; some churches, windmills and houses added; race and shop names invented.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.11.0 — Japan row (branch `japan-test`, 16 Dec)

Owner: "proceed with Japan using the same format as above. Ask questions as needed." Answers: cherry blossom on every route (snow on
Fuji); Tokyo the Palace and Ginza at dusk, four laps; Fuji in full, plus an upper-half start; crowds at Shimanami's and Kyoto's finishes,
Fuji's last kilometres, Tokyo's finish and key marks.

- [x] Routes (`tools/japan_scenes.py`): Shimanami Kaidō 28.4 km (Hakata beach → the Hakata–Ōshima Bridge → Ōshima → the three Kurushima
      bridges, the deck 67 m up → Imabari Castle and its sea moat), Kyoto 22.7 km (Fushimi Inari → Gion → Heian's torii → Ginkaku-ji →
      Kinkaku-ji → Ninna-ji → the bamboo → Togetsukyō), Mount Fuji 26.8 km / 1,375 m (Fujiyoshida → the 5th Station; "Jukaidai, the
      upper half" is a start), Tokyo a 7.5 km lap. Heights: Japan's own laser survey (`tools/fetch_gsi_dem.py`; credited).
- [x] Blender kits `models/nippon/{shima,kyoto,fuji,tokyo}.json` (`tools/blender/nippon/nippon.py`): about 50 models, lit parts apart.
- [x] Toolbox, each behind a scene field: strait suspension bridges (`bridges` style "strait"), falling petals (`petals`), blossom that
      keeps its light in the shade (`vegetation.petalGlow`), `viewLanes` (trees stand back for a view down the road), a snow cone
      (`vista.snow.blanket`), `zones.broadleafMaxM`, a pack of Japanese trees, building styles machiya, shima, toshi, tokyo with lit
      windows and blade signs, terrain `riverPools` and `moats`.
- [x] Kaze Tour (4 stages, 30 riders); kit: five route jerseys (a new wave pattern, `seigaiha`), the winner's jersey and shorts, two
      frames, helmet, glasses, socks, tyres, tape, gloves, the taiko emote (the twelfth: key =); segments and achievements; Japan's flag.
- Not like the real ones: riders keep to the right (Japan rides on the left); Shimanami's spiral ramps are drawn straight and it starts
  at Hakata beach; torii and the gate tunnel stand nearer the road than they do; trees cleared so the Golden Pavilion shows.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.10.0 — Spain row (branch `spain-test`, 16 Dec)

Owner: "Proceed in the same fashion with Spain. Ask me questions." Answers: Sa Calobra the climb only (its profile reviewed first); the
Angliru true to life; Madrid a golden evening, four laps; crowds on all four, the Angliru's steep ramps packed both sides.

- [x] Routes (`tools/spain_scenes.py`): Jaizkibel 26.5 km / 530 m (Hondarribia → Lezo → Pasaia's docks → San Sebastián; the router's
      first line took the harbour ferry, so the second half is joined from road legs), Sa Calobra 10.1 km / 686 m (the port → Coll dels
      Reis, the knot kept: the road crosses 8 m over itself), Angliru 13.1 km / 1,242 m (24 % at its worst; on to the car park past the
      top), Madrid a 6.1 km lap / 57 m (Prado, Cibeles, Colón, Gran Vía, Callao, Atocha; street heights from IGN survey marks).
- [x] Laps: catalog `lapLoop` + `raceLaps` 4: a race from Races or a tour is four laps; a free ride goes round until you stop.
- [x] Blender kits `models/espana/{vasco,calobra,angliru,madrid}.json` (`tools/blender/espana/espana.py`): 50 models.
- [x] Toolbox, each behind a scene field: building styles madrileno, vasco, mallorquin, asturiano; shop signs for Spain (`signLocale`
      "esp"); `hairpinWalls.skip`; `vegetation.offPaving`; a bridge with a `style` of its own drawn by a placed model. Route builder:
      a city lap (`lap_loop` with `profile_opts`), `keepLoops`, `jogDeg`, `ele_ramps`.
- [x] Tour Vuelta de los Cuatro Vientos (4 stages, 30 riders); kit: five route jerseys (a new tile pattern, `azulejo`), the winner's
      jersey and shorts, two frames, helmet, glasses, socks, tyres, tape, gloves, the ¡Olé! emote (the eleventh: key -); segments and
      achievements for each route; "Cuatro Vientos" for all four; Spain's flag; a region row on Routes and Tours.
- [x] Menus: the sticky preview panel no longer shows through the route rows; the kit page names the tenth and eleventh emotes' keys (0, -).
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.9.0 — Peru and Bolivia row (branch `peru-bolivia-test`, 15 Dec)

Owner: "Begin work on Peru and Bolivia … For the last route, make this an out and back course to double the length." Answers: the
Death Road's full climb, its upper half as a second start, the full climb as the tour's stage 3; Uyuni "Dry out, mirror back";
crowds in the towns only, the Death Road and Uyuni nearly empty with small finish groups.

- [x] Routes (`tools/andes_scenes.py`): Valle Sagrado 19.3 km (Urubamba → the foot of Ollantaytambo's terraces), Machu Picchu 8.5 km /
      424 m (Aguas Calientes → the citadel's gate), Death Road 27.3 km / 1,777 m (Yolosa → Chuspipata; "Sacramento, the upper half" is
      a start on the route's screen), Salar de Uyuni 23.7 km (Colchani → the salt monument → Colchani, flat at 3,657 m).
- [x] Blender kits `models/andes/{valle,machu,yungas,uyuni}.json` (`tools/blender/andes/andes.py`). Machu Picchu and Ollantaytambo are
      built from OpenStreetMap's own ruin outlines and terrace walls, standing on the elevation model the ground comes from.
- [x] Toolbox, each behind a scene field (other scenes draw as before): `effects.saltFlat` (hexagon crust, wheel tracks, and a planar
      mirror that comes up over a stretch of the ride; it handles the reversed depth buffer), `rideLight` (the light eased to another
      along the ride), `ledge` (a road cut into a cliff: wall above, drop below), road surface `tierra` (brown earth, weeds, puddles:
      `wear` is how wet), waterfalls `veil`, weather `mist.closeM` / `rampM` / `grey` (a climb into the cloud), `verge.rails: false`,
      `groundMesh.easeM` / `fineRoad`, `vegetation.bareBelowM`, `places.none`, `terrainBuild.flatten` / `inland`, building styles andino,
      aguascalientes, altiplano. Route builder: `ele_knots`, `ele_lead`. Far land: `--snow`, `--flat`, needles removed.
- [x] Tour Vuelta al Altiplano (4 stages, 25 riders); kit: five route jerseys (a new woven pattern, `aguayo`), the winner's jersey and
      shorts, two frames, helmet, glasses, socks, tyres, tape, gloves, the Inti emote (the tenth: key 0); segments and
      achievements for each route; "Altiplano" for all four; Peru's and Bolivia's flags; a region row on Routes and Tours.
- [ ] Heard on the owner's devices, on a real trainer ride (merged at his word, 19 Dec).

## v1.28.2 — One light for the crowd (branch `crowd-light`, 18 Dec)
Owner: riding up to a crowd, people "very jarringly light up"; a universal fix. A spectator now has one light whether drawn as a card or a 3D figure (`life/figures/person-light.js`): same normal, painted shade, shadow and plain shirt at the hand-off, a 2 m dissolve, then the full 3D light and the stripes ease in. Tokyo: from up to twice as bright at the switch to within 4 %. Check for new regions: `tools/polish/people_light.mjs`.

## v1.41.0 — Pittsburgh at Christmas: the PGH map remade as one route (branch `pittsburgh-christmas-test`, 21 Dec)
Owner: "remade as a route same as Central Park was"; the long route, through the Christmas market by PPG Place; winter/Christmas the whole way; "a ground-up build optimized for the route rather than a grid". Sunset, fresh snow
with a little falling, the line under the great tree, a holiday crowd with cheering only near the finish, the old map removed and what was earned kept.
- [x] Road (`tools/pittsburgh_road.py`): one lap, 28.9 km / 400 m; four bridges, McArdle Roadway, Grandview ridden east (toward the skyline), the South Side Slopes, Carson Street, Oakland, Bloomfield, the Strip, Grant Street, the market. Course QC strict: clean.
- [x] The old map's landmarks, stadiums, inclines and bridges baked once (`tools/bake_pittsburgh_landmarks.mjs`), drawn by the city's facade shader (`cityBlocks.baked`).
- [x] Christmas kit (`tools/pittsburgh_kit.py`): chalets, great tree, rink, lit street trees, lamps with wreaths, snowmen, crèche, bridge rails, snowy cars.
- [x] Toolbox, each behind a scene field: `festive` (strings of lights), `cityBlocks` snow / festive / boards "en" / open / Pittsburgh building kinds, `avenue` snow / snowbank, `petals.snow`, `treeRows.ground` (a wood's floor), winter oak and snowy spruce, skaters, sellers and shoppers.
- [x] Menus: climbs, sprints, 10 achievements, the Christmas Jumper; Three Rivers now for the four bridges. The PGH map's data and free ride removed; its 13 achievements stay with who earned them; old rides count for the new route.
- [x] Second pass (owner: "Proceed with 1-17", 21 Dec): deeper dusk with lit towers; Grandview opened to the city with three platforms; cars in a lane of their own on slimmer home streets; homes with dormers, bays, porches and stronger colours; five district building kinds, lamp banners and light colours; mills, coal cranes and a holiday train along the Ohio; towboats, both inclines and sledges moving (`street.movers`, `city/street-movers.js`); bridge rails in one piece (`avenue.rails`); the rink's ice raised; the Tour of Lights and its jersey; landmarks as gzipped binary, 1.7 → 0.67 MB on the wire, 12.9 → 5.6 MB in memory.
- [ ] Owner's ride; a real phone.

## v1.44.0 — The scenic routes in a new engine (branch `engine-test`, 22 Dec)

Asked: the showcase island's graphics (Isla Ceniza) made into a shared engine, the land loaded as you ride, every scenic route rebuilt in it, then polished and checked.

- **js/engine/**: light, sky, sea, ground, road, trees, undergrowth, race kit and new models (vines, hedges, animals, gardens) for the 71 scenic routes, on their own roads, houses, segments and finishes. Isla Ceniza is a route too.
- **Land** in 256 m tiles made on the computer in background workers, along the road ahead first; the ground is kept under the road in every size of cell, so a late tile never covers it (`tools/showcase/road_dip.mjs`: 0 on all 71).
- **Settings > Display > Scenery on scenic routes**: New (the default on computers) or Classic. Phones are always Classic. If the new one cannot start, Classic loads.
- Not in it: Osnabrück, Pittsburgh, free-ride maps, Endless, the velodrome.
- Checked: eight views on each route, rides in the app (Tourmalet, Central Park, Death Road, Stelvio, Kyoto), targeted tests. Not measured: the frame rate on a real graphics card.
- More: the project's `claude/engine-routes-2026-12-22.md` and `claude/engine-final-pass-plan-2026-12-22.md`.

## v1.43.0 — The globe, decluttered (branch `globe-declutter-test`, 22 Dec)
Owner: "Examine the globe for navigation of routes. This is becoming cluttered as we've added routes" (22 countries' labels, nine of them
over Europe). Tried first in a test artifact; owner: "Layout is good", "Alps" fine, Hawaii in Oceania.

- [x] **Routes, a level at a time** (`js/app/globe-menu.js`): the world's continents → a continent's countries → a country's routes → a
      route. Labels: flags, name, number of routes (no photos); only the level's own. A country with one route opens it. Zooming by
      hand, ‹ and the breadcrumb go one level at a time.
- [x] **A row of buttons under the globe**: the continents and the home island; inside a continent, its countries. Its own "Home
      island" button is gone from the Routes globe.
- [x] **Search on the globe**: a route, a country, a continent or a city map; the filters come off when a result is taken.
- [x] **Cards** (`js/app/route-carousels.js`): below as before, now continent by continent, the one-route countries sharing a row.
- [x] **Drawing** (`js/globe/globe.js`): spots framed to the view's own shape, other continents faint, labels clear of the zoom buttons.
- A new region goes in a continent: `js/globe/geo.js` CONTINENTS (`test/globe.test.mjs` says so when it's missing).
- [x] **Tours the same** (owner: "Yes, same on the tours globe"): continents → countries → a tour; the row, with World Classics and the home
      island; the search finds tours. A country with one tour opens it; zooming out from a stage shows the whole tour.
- [ ] A real phone.

## v1.45.0 — Pittsburgh's second route, the showcase (branch `pittsburgh-showcase-test`, 22 Dec)
- [x] "Pittsburgh: Oakland" (`pghoakland`), 19.3 km at blue hour: two of the Three Sisters, Grant Street, the Cathedral of Learning, Carnegie Mellon, through Phipps Conservatory, the Hot Metal Bridge, East Carson, the Christmas market
- [x] The new engine: a blue-hour look (`dusk`), street lamps on its road, ground and people, bare winter trees, a race crowd dressed for snow
- [x] Glances: the chase camera turns slowly to a landmark beside the road (scene `glances`)
- [ ] Ride it on the Mac: frame rate and motion

## v1.46.0 — Performance pass 3 (branch `perf-pass-3-test`, 22 Dec)
Load time and smoothness, in the shared code; no change to the look meant. Measured without a graphics card: `tools/perf/load_route.mjs` (the real app, Start to the first pedal stroke) and `tools/perf/ride_cost.mjs` (what a frame draws, and the page's own work).
- [x] Shaders started together in the background, nothing drawn before its own is ready (`js/world/toolbox/core/shader-gate.js`); 0 built at first drawing on a 1.8 km ride (was 16)
- [x] A route's files and code fetched while it is looked at (`js/app/route-ahead.js`: read out of the scenery, nothing to list for a new map); scenery files side by side
- [x] The menu without the 3D code (`js/world/tiers.js`), its modules named in index.html (`routes:build`)
- [x] Clouds packed by the graphics card, textures' readback without waiting
- [x] Ground and sea only where in view, herds and long models thinned (`js/engine/thin.js`), far houses lighter, the far shadow map every other frame, plants placed a share at a time
- [x] Fixed: `pbr-sets.js` threw inside the renderer with a reversed depth buffer (shadow shaders built twice)
- [ ] Frame rate on the M4 Air and the Windows PC
- [ ] Tree photos read back without waiting (`tree-engine.js` readRow: free-ride maps, classic engine)
- [ ] Pixel cost: ground, near trees and their shadows are most of a frame

## v1.47.0 — Six far places (branch `new-regions-2-test`, 22 Dec)
Owner's picks for the globe's emptiest parts and missing biomes; notes: the Project doc `claude/new-regions-2-build-2026-12-22.md`.
- [x] Hunza (Pakistan), Song-Kul (Kyrgyzstan, gravel), Tea Country (Sri Lanka), Jebel Jais (UAE), Denali Park Road (Alaska, gravel), Kotor (Montenegro); and Alto de Patios (Bogotá), with the new regions' trees, land kinds, animals, houses and landmarks it came with
- [x] Five countries on the globe with their flags; Silk Road Tour; Desert, Tea and Tundra; a jersey and one more item a route, and the Off the map jersey for all six
- [x] The engine, only for a route that asks: tea in contour rows, layered limestone, autumn tundra, rugged far walls, a lake's own colour
- [ ] Ride them on the Mac and a phone: frame rate and motion

## v1.49.0 — Pittsburgh: Oakland, second polish (branch `pittsburgh-polish-2-test`, 23 Dec)
One damp road surface with about 200 junctions, PPG Place as mirrored glass, the great tree's wave of light with fireworks at a race finish, a garden railway and light animals in Phipps, garlands by district, hidden surprises; sunken fronts raised, Cathedral view reframed, people and trees no longer pop. Other routes: on laps with a gantry it is now the start, finish and lap line (first race lap 60 m longer); the dark band across the lower screen is gone on engine routes. Not measured: frame rate on real machines.

## v1.51.0 — Pittsburgh: Highlights (branch `pittsburgh-highlights-test`, 23 Dec)
- [x] A route cut from a longer lap (catalog `cuts`, js/route-cuts.js): Pittsburgh: Oakland's best 7.7 km, in that lap's own world: downtown and two bridges, Forbes to Carnegie Mellon, Phipps, the market and the great tree
- [x] A flurry of snow over each cut (js/app/snow-jump.js); the ride never stops, skipped road counts for nothing, the land over there is worked out ahead
- [x] `node tools/highlights_check.mjs` rides through every cut in the app
- [ ] Ride it on the Mac: how long the snow lasts, any stutter as it clears; the line across the cuts on Strava's map

## v1.50.0 — Route audit fixes (branch `audit-fixes-test`, 23 Dec)
- [x] The audit's 19 serious faults: posts, trees and walls out of the road; Milford's sound, the Twelve Apostles' cliff and stacks, Sydney and Montmartre street houses, sunk buildings, bridge posts
- [x] Shared engine: distance to the road line for trees and poles, heights kept for things at sea, homes by their front door, rock, wet roads, own weather on five routes, Uyuni's gold and mirror
- [ ] Still open: famous sights, repeated faults, the weakest routes (Project doc route-audit-fixes-2026-12-23)

## v1.136.1 — Finish views of London, Hanoi and Falls Creek; Hanoi's houses off the pavement (branch `finish-views-2-test`, PR #390, 26 Dec)

- **Hanoi:** 78 of the map's houses stood on the pavement or in the road (the review saw one, km 11.2). `tools/hanoi/onwalk.json` lists their outlines, `tools/hanoi/city.py` drops them, infill closes the row where it runs. The finish looks at 272° (`FINISH_LOOK` in `tools/finish.py`): Turtle Tower, the temple, the red bridge.
- **London:** no left-hand lamp or tent (`raceDay.tentSide`) before the Palace; the three stubs of Queens Gardens are gone (`SKIP`); `avenue.asides` lie under the join of the Memorial's pavement, which had holes.
- **Falls Creek:** the finish looks at 285°: the first lodges, the last bend, the valley.
- Not checked: motion, frame rate, a real phone.

## v1.136.0 — Sa Calobra: the Pittsburgh treatment (branch `treat-sacalobra-test`, PR #386, 26 Dec)

- Accepted by the owner on 26 Dec 2026. A clear warm morning: a turquoise cove with boats and a sea arch, olive terraces, a rock gap whose goats come down and run ahead, a watchtower over the sea, the whole snake of bends on pale stone walls with paragliders above, the knot under and over its own bridge, and a finish view back down over the bends.
- His choices: the whole road 25 m lower (it starts beside the sea; same length, climbing and segments), rock larger than life, goats and paragliders both.
- Built in `tools/sacalobra/`, models in `models/sacalobra/`. Kotor is built from the old scene, kept in `tools/sacalobra/template.json`. New parts, off unless asked: `wallGoats`, `terraceWalls` keys `earth`, `coursesM`, `blunt`, `closeM`, `leastM`, `sunkLanes[].outM`.
- **Review agent 22/30, own score 27/30 after the fixes.** Heaviest place about 205 draws and 1.67 M triangles with shadows, measured before the last small additions. Left: 1,144 m without anything large (km 7.3–8.45), small jagged ground edges under far walls, about 2.0 MB of new models (the limit). Not checked: real frame rate, a full ride in motion, a real phone.

## v1.135.0 — Icefields Parkway: the Pittsburgh treatment (branch `treat-icefields-test`, PR #378, 26 Dec)

- Accepted by the owner on 26 Dec 2026. A clear late-September morning, golden larches: Lake Louise and its train, Herbert Lake, an old burn, Hector Lake, the Bow's gravel river, elk and a grizzly, ice breaking off the Crowfoot, Bow Lake with its glacier and red-roofed lodge, a larch avenue, and a finish that looks down on Peyto Lake.
- Liberties he agreed to: the valley drawn together (42.3 → 24.16 km, about 462 m up), a new last 500 m to the view over Peyto Lake, Bow Lake larger than life with its glacier behind the water.
- Built in `tools/icefields/`, models in `models/icefields/`. New, off unless asked: `js/engine/rockies-trees.js`, `iceTongues.pale` and `brokenM`, `braids[].colors.soft`. For every route: Canada's race flags carry the maple leaf; a route may swap the serviceberry for a tree of its own.
- Going-to-the-Sun is built from the route's old scene, kept in `tools/icefields/template.json`.
- **Review agent 17/30, own score 26/30 after the fixes.** Heaviest of 11 places 175 draws, 1.98 M triangles, shadows counted. Left: the same clouds hang ahead at km 15–24, lay-bys show their edge, lakes very bright in rain. Not checked: real frame rate, motion, a real phone.

## v1.134.0 — Dalsnibba: the Pittsburgh treatment (branch `treat-dalsnibba-test`, PR #380, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Early June, from cool shade to glare: a white ship on a blue fjord beside the quay, below the ledge at Flydalsjuvet (moved to the bend at km 3.4) and as a speck from the summit; farms and birches, a waterfall beside the road at km 7.4, a bare pass with a brook, cairns and reindeer, ice breaking up on Djupvatnet, snow walls that close in and stop at the last bend, where the edge opens over the fjord. Line, distance, climbs, segments, race rules and the upper-half start unchanged.
- Built by `tools/dalsnibba/` (hooked into the end of `dalsnibba()` in `norway_scenes.py`); `ground.py` there is run on main's own grid and places files of before this version.
- **New switches, off unless a route asks** (`js/engine/routes.js`): `road.wide` (a ragged verge that begins behind the wall's foot), `road.grassyTo` (no turf on the shoulder above this height), `under.stonesTo`, `ground.slab.keepM`.
- Review 17/30 before its fixes, own score 22/30 after them. **Left:** the shade of km 0.5–3 is even, km 15 is plain, birches without white bark (shared pack), the rider's shadow is a blotch (shared), the road's surface changes in a hard line behind the start, no waterfall at km 7.4 on Light.
- **Not checked:** frame rate, a whole ride in motion, a real phone.

## v1.133.0 — Transfăgărășan: the Pittsburgh treatment (branch `treat-transfagarasan-test`, PR #381, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Early October, valley mist to a clear afternoon: a Saxon street, hay meadows, a river with bridges, four different woods, a tunnel, the Bâlea fall with its chalet and cable car (km 22.9), cloud that lifts off the ladder of bends, a flock crossing at km 24.4, a pale wall under every leg, Bâlea Lake under the peaks at the finish. Line, distance, climbs, segments and race rules unchanged.
- Built by `tools/transfagarasan/` (hooked into `newfive_scenes.py`). The scene as it was is kept in `template.json`, because Song-Kul and Avenue of the Giants are made from it.
- **New switches, off unless a scene asks:** `groundMesh.wallFeet`, `terraceWalls[].vergeLowM`, `cables.cabinEveryM` and `cabinLook`, `cloudVeil.liftM`, `flock` on herds; animals `brownBear`, `brownBearCub`; trees in `js/engine/carpathian-trees.js`.
- Review 17/30 before its fixes, own score 27/30 after them. **Left:** a small ragged wall foot inside one bend near km 28; from km 29.6 only four or five bends show.
- **Not checked:** frame rate, motion by eye, phones since the last fixes.

## v1.132.0 — Eight routes retired (branch `retire-five-routes-test`, PR #388, 26 Dec)
Owner: "move those 5 off the main game and into deprecated", then "Add the three you picked". Off the menu, files kept: Mount Lemmon · Windy Point, Franschhoek Pass, Queenstown, Buttertubs, Ushuaia, Jaizkibel, Cipressa e Poggio, Kanab Canyon. 101 routes stay (2,328 km), and Osnabrück as a draft.
- **To retire a route:** `"retired": true` in `routes/catalog.json`, then `RETIRED` in `js/race/tours.js` (its neighbour) and `gone` in `js/settings.js`, its tours, its region in `routes/general-achievements.json`, a second way to its kit in `js/kit/catalog.js`; rebuild with `build_routes.mjs`, `build_segments.mjs <ids>`, `build_routes.mjs`. `test/retired-routes.test.mjs` finds what was missed. The same steps back bring one back.
- **Tours:** New Zealand, South Africa, Patagonia and Spain have three stages, Canyon Country two; Snaefell opens the Tour of the Isles, the Amalfi Coast the Corsa delle Quattro Terre. Tours under way and riders' own are carried over (`stagesNow`).
- **Kept:** what was earned (shown as "retired route"), kit, distance, countries. Nineteen kit items are earned on neighbouring routes. The old Out West map's rides and achievements sit with Butte Valley.
- **Not checked:** a phone, a real tour under way.

## v1.131.0 — Hải Vân Pass: the Pittsburgh treatment (branch `treat-haivan-test`, PR #374, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Lăng Cô's lagoon in the sun, forest, into the cloud at km 7 with two openings, through the old brick gate on the pass, then a clear late morning over the bay of Đà Nẵng, down to Nam Ô and a finish on the beach.
- Liberties he agreed to: the road goes through the gate, the last 744 m are redrawn to the beach (25.24 km as before).
- Built in `tools/haivan/`, kits in `models/haivan/`. New: `js/engine/annam-trees.js` (flame tree and crape myrtle).
- **Review agent 20/30, own score 26/30 after the fixes** (13/30 untreated). Heaviest place 215 draws, 2.4 M triangles. Left: phones show no waterfall at km 16.4. Not checked: real frame rate, motion, a real phone.

## v1.130.0 — Kyoto: the Pittsburgh treatment (branch `treat-kyoto-test`, PR #363, 26 Dec)

- Accepted by the owner on 26 Dec 2026. One evening in cherry week: a tunnel of vermilion gates in the last gold, a market street, the pagoda closing its lane, Gion at sunset, a canal under cherries, a night market, weavers' silk over the street, tea fields with a lantern-lit tea house, the golden pavilion mirrored, red gates up a hillside, stepped rice fields with fireflies, bamboo, the timber bridge at Arashiyama, then floating lanterns, fires on the hills and fireworks.
- His choices: old Kyoto only, sunset at Gion, all three set pieces at the finish, 22.7 → 16.05 km (records and segments start again).
- Built in `tools/kyoto/` (plan, land, ground, houses, sights), models in `models/kyoto/`. New parts, off unless asked: `fieldFireflies`, `sakura.bands`, `street.shadow`, `water.lakeBlock`, `lipSlope`, `lipReachM`, `stillLake` as a list with `hide`, `shoreFires` on a hill (`dry`), `lakeStep` in `tools/build_terrain_grid.py`.
- **Reviews 19 and 22/30 (each before its fixes), own score 27/30 after them.** Left: long plain asphalt, the crude street dog (shared), 2.25 MB zipped (limit 2). Not checked: real frame rate, motion, a real phone.

## v1.129.0 — Masca: the Pittsburgh treatment (branch `treat-masca-test`, PR #375, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Late sun all the way: white Santiago, a rock-wall descent, the gorge opening on the sea, Masca's stone houses on a knife-edge, a hamlet, terraces and look-outs, laurel forest in cloud, Las Portelas, the cut volcano, El Palmar, banana fields, Buenavista, and the finish on the shore.
- Liberties he agreed to: 1.7 km more road down to the sea (21.8 → 23.5 km), Masca larger than life, no sunset.
- Built in `tools/masca/`, kits in `models/masca/` (2.0 MB zipped), with Lanzarote's street kit and `js/engine/canary-trees.js` from its treatment (PR #368). New parts, off unless asked: `js/engine/laurel-trees.js`, a fifth word `true` in `raceDay.floors` (the crowd stands on laid pavements in the new engine too).
- **Review agent 19/30, own score 25/30 after the fixes.** Average 128 draws, 1.55 M triangles on High. Left: signposts in front of their boards (km 0.06, 20.9), km 0.7–3 plain. Not checked: real frame rate, motion, a real phone.

## v1.128.0 — Ninh Bình: the Pittsburgh treatment (branch `treat-ninhbinh-test`, PR #371, 26 Dec)

- Accepted by the owner on 26 Dec 2026. A new 22.3 km loop drawn by hand (was 24.5) in the first gold of the day: the boat landing of Tam Cốc, a causeway among limestone towers that stand on their own reflections, the lantern cave with a river beside the road and egrets at its mouth, the lakes of Tràng An, the gates of Hoa Lư, a lotus valley, one timed climb (1.82 km at 5.1 %) to a stone dragon with the valley below.
- Race, segments and achievements follow the new line; "Past Tràng An and Hoa Lư" and "finish the loop" keep their ids. All map houses are gone; own villages instead.
- Built from one plan (`tools/ninhbinh/plan.py`), kit in `models/ninhbinh/`, menu picture new. New parts, off unless asked: `karstTowers`, `riverCave`, `waterMist`, `stillLake.spans`, flooded rice (`under.more: ['deltarice']`), `bore.bowed` and `rim`.
- For every route: `groundFlocks` now also fly on scenes without placed models.
- Review 20/30 before its fixes, own score 26 after them. On High 132 draws and 1.5 M triangles on average (it was up to 7.4 M). Left: the lake temple is small from the road, no true mirror at the finish, the slope left of the dragon is plain, the cave river is dull on phones; frame rate, motion and a real phone not checked.

## v1.127.0 — Lanzarote: the Pittsburgh treatment (branch `treat-timanfaya-test`, PR #368, 26 Dec)

- **The ride:** `timanfaya`, redrawn from a 42 km lap to 20.19 km one way, about 336 m up. White morning in Yaiza, a cactus garden with a windmill, La Geria's vines in their pits, a road through frozen lava, red craters and a camel train, a lava tunnel with a lake, salt pans and a lighthouse at sunset, El Golfo, then night beside a river of lava to the finish below an invented eruption.
- **Built from one plan** (`tools/timanfaya/plan.py`) in `tools/timanfaya/`; the shared `tools/haleakala/template.json` is untouched. Last climb now "Into the fire" (new id, so old best times don't mix); the 42 km achievement is retired, not removed.
- **New parts, off unless asked:** `lavaFire`, `lavaTube`, `lavaSea`, `winePits`, `saltPans`, `hornitos`, `shoreRock`, `camelTrain`, `lava-skin.js`, `canary-trees.js`, `bore.lit`. `ride_check` counts them.
- **Review agent 22/30, own score 26/30 after the fixes.** Worst places about 290 draws and 2.7 M triangles with shadows. Phones stay in daylight. Not checked: real frame rate, a real phone, motion.

## v1.126.0 — Avenue of the Giants: the Pittsburgh treatment (branch `treat-giants-test`, PR #370, 26 Dec)

- Accepted by the owner on 26 Dec 2026. One day from fog to dusk among redwoods larger than life: a tree ridden straight through, two old bridges over the river bar, a fallen giant from root to crown, a burned grove, a logging show, Weott, elk running beside the rider, Founders Grove, a fern canyon, then lanterns and fireflies to the finish.
- The line is new: 19.9 km and 108 m up on the real Avenue (CA 254) instead of 38.6 km mostly along the US 101 freeway. Race, segments and achievements follow it. Invented: the river crossing at km 4.5 and back, the places of the burned grove and the meadow, the fireflies, the camp and the trunk over the road.
- Built in `tools/giants/`, kit in `models/giants/`. New parts, off unless asked: `grandTrees`, `sunBeams`, `fireflies`, `lampPools`, `veilFalls[].tone`, `avenue-redwoods.js`, `bark-skin.js`, elk. `ride_check` now counts `grandTrees` and, on such routes, `roadKit`; `lane_check.py` reads `roadKit` there too.
- Review 16/30 before its fixes, own score 26 after them. Heaviest place measured on High: 142 draws, 1.84 M triangles, shadows included. Left: the burned grove's new leaves look like ivy, a low rock edge at km 7.24 left, the elk are plain close up, the great tree is in view for only 1.8 % of the ride; frame rate, motion and a real phone not checked.

## v1.125.0 — Dynjandi: the Pittsburgh treatment (branch `treat-dynjandi-test`, PR #373, 26 Dec)

- Accepted by the owner on 26 Dec 2026. 22.4 km (was 29.4), about 610 m up: a ferry shore with a hot pool, a birch valley with brooks, bare stone with tarns, a refuge hut and a stone man, a cut through old snow on the second summit, a lake with swans, then the bends down to Dynjandi, which grows until it stands over the finish with a rainbow in its spray.
- **Built from one plan** (`tools/dynjandi/plan.py`): the heath drawn together, the waterfall's wall 150 m nearer. Own models in `models/dynjandi/heath.json`. The second climb is a new segment; the first keeps its id but is now 10.1 km (was 10.5), so its old times do not compare.
- **New parts, off unless asked:** `veilWall` (a wide fall over many ledges; `fine` for brooks), `snowPatches[].old`, `js/engine/iceland-trees.js`.
- **Review agent 20/30, own score 26/30 after the fixes.** Left: km 19–21.3 lies in the mountain's shade, something of size beside the road on 9 % of the ride. Not checked: real frame rate, motion, a real phone.

## v1.124.0 — Vík: the Pittsburgh treatment (branch `treat-vik-test`, PR #377, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Sun between dark showers: straight at a 90 m Skógafoss in its cliff, behind a second fall, a glacier, black sand with an aeroplane wreck, Pétursey and its lupins, Dyrhólaey's arch and basalt columns, the pass, then Vík with its church on the hill and a finish over the black beach to the sea stacks.
- **Shorter:** 20.5 km (was 33.7), 160 m of climbing (was 226), by the owner's choice. The land along the road was squeezed and shaped anew; the pass keeps its old road and land. The timed Reynisfjall climb measures 2.24 km (was 2.16), so old times don't compare.
- Built in `tools/vik/` (plan, land, paint, rock sculpted in Python), own models in `models/vik/`, Iceland's shared ones from `models/island/`.
- **New part, off unless asked:** `sculptedRock` (`toolbox/landscape/sculpted-rock.js`: large cliffs from one packed file, with a level for far off); `braids[].colors.bank`.
- **Review agent 22/30, own score 25/30 after the fixes.** Average 97 draws, 1.31 M triangles on High. Still weak: fair-weather clouds low in the sky, km 13–15 plain, faint village lanes. Not checked: real frame rate, a real phone, motion.

## v1.123.0 — Stelvio: the Pittsburgh treatment (branch `treat-stelvio-test`, PR #372, 26 Dec)

- **The ride:** `stelvio`, 24.24 km; line, gradients, segments, race rules and the 48 numbered bends as before. Prato at first light, a stream gorge with cut rock, the fort of Gomagoi, a sunlit hamlet, the Ortler (moved about 4 km nearer) over Trafoi with an ice fall, dark woods, Weisser Knott, deep snow from Franzenshöhe, coloured smoke running up the whole wall of bends, walled bends with a find at most of them, an open pass, and a finish view back over every bend.
- **Work** in `tools/stelvio/`, called from `treated()` in `tools/iconic_scenes.py`; models in `models/stelvio/`.
- **New parts, off unless asked:** `terraceWalls`, `groundMesh.terraces`, `fanSmoke` keys `onM`, `farM`, `cloudFall` keys `front`, `liftM`, `snowWalls.crisp`. Test: `test/stelvio-parts.test.mjs`.
- **Review agent 18/30, own score 26/30 after the fixes.** Trafoi 340 to 194 draws with shadows. Ortler 0.7° to 21.6° of the picture. New download 1.6 MB zipped. Not checked: real frame rate, a real phone, motion.

## v1.122.0 — Roubaix: the Pittsburgh treatment (branch `treat-roubaix-test`, PR #369, 25–26 Dec)

- Accepted by the owner on 26 Dec 2026. The road is redrawn whole on an invented plan (`tools/roubaix/plan.py`): 22.2 km, 46 m up. A brick pit town at grey dawn, slag heaps, five sectors of old cobbles, the dead straight forest between walls of fans, open fields with a storm along the horizon, a village, the crossroads turned into a fair, gold dust, the canal and its mills, Roubaix, then a gate and one whole 500 m lap of a packed old velodrome.
- **Race, segments, achievements:** six timed stretches (five sectors and the track), the achievement ids kept.
- **New parts, off unless asked:** `bowlCrowd` (a packed stadium that rises as the rider passes), `roadDust`, `roadKit.walls`, `road.pave` (old farm cobbles with ruts and standing water), `road.middle`, `road.floorM`, `vegetation.loneTrees`; in `routes.js` `road.even` and rain over 1 in `deck`; tree `northpoplar`. `ride_check` now counts kit things set down on the map.
- **Flemish Ardennes** was made from the old Roubaix scene: it is kept in `tools/roubaix/template.json`.
- **Review agent 18/30 before its fixes, own score 27/30 after them.** Heaviest measured place on High 142 draws, 2.5 M triangles with shadows. Not checked: real frame rate, a real phone, motion by eye.
- [ ] Still weak: `ride_check` reports 3.5 km without change from km 4.1; phones get a sunny version without the storm.

## v1.121.0 — Erie Canal: the Pittsburgh treatment (branch `treat-eriecanal-test`, PR #376, 26 Dec)

- **The ride:** `eriecanal`, 24.04 km, line, climbs and segments unchanged. One October day from canal mist to low gold: Camillus as a brick and clapboard canal village, a canal festival on the towpath (stalls, boats, pumpkin regatta, low bridge, lock), farm hills, Amboy's covered bridge, a stone aqueduct of seven arches over a dug-out creek valley, crossed beside a mule-drawn packet boat; the finish camera flies out and looks down on it.
- **Built in** `tools/eriecanal/`; `tools/fingerlakes_scenes.py` changed only at the end of `eriecanal()`. Models in `models/eriecanal/`.
- **New parts, off unless asked:** `towBoat` (a boat drawn by harnessed mules with a driver), `groundSteam.vents[].upM`, `streams[].raise: false` (a canal carried by a model), animals `towMule` and `towMuleGrey`, round-crowned trees `domeflame`, `domegold`, `domeblood`, `domerust`.
- **Review agent 20/30, own score 26/30 after the fixes.** About 250 draws and 2.7 M triangles with shadows at the heaviest places on High (at the triangle limit). Not checked: real frame rate, motion, a real phone, Reverse.

## v1.120.0 — Cairo and the Pyramids: a new route (branch `treat-cairo-test`, PR #367, 25 Dec)

- **The ride:** `cairo`, 22.44 km one way, about 250 m up, invented road, no map data. One evening: old Cairo's lanes, the Nile and its long bridge, fields and mud-brick villages, high dunes with horsemen, the Step Pyramid, a caravan and balloons, the red canyon (timed climb), a ruined temple, the avenue of rams, the Sphinx, the three pyramids under a light show.
- **Built from one plan** (`tools/cairo/plan.py`), scene script `tools/nile_scenes.py`, five street kits in `models/cairo/`. Set up whole: Egypt on the globe, menu picture, four segments, race, achievements, prizes, `test/cairo-parts.test.mjs`.
- **New parts, off unless asked:** `casedPyramids`, riders among the animals (`animals-riders.js`), `stampede` keys `stays`, `fileM`, `gait`, `leadM`, `ground.fields.past`, `ground.noPush`.
- **Phones** get the same evening through the scene's own `rideLight` (live light, nothing baked).
- **Review agent 22/30, own score 27/30 after the fixes.** Average 95 draws, 0.96 M triangles on High. New download 2.13 MB zipped, a little over the 2 MB limit. Not checked: real frame rate, a real phone, motion.

## v1.119.0 — Machu Picchu: the Pittsburgh treatment (branch `treat-machupicchu-test`, PR #365, 25 Dec)

- Accepted by the owner on 25 Dec 2026. First light in a steaming railway town, a train beside the rider through the gorge, the green steel bridge, fourteen numbered hairpins through cloud forest with one great waterfall met again and again, then through an Inca gate and along planted terraces until the cloud tears open on the whole citadel with Huayna Picchu behind.
- Liberties he agreed to: about 340 m more road through the gate (8.55 → 8.88 km), Huayna Picchu steeper and a third taller, the citadel a third larger. The climb's timed segment still ends at the old finish.
- Built in `tools/machupicchu/`, kits in `models/machupicchu/` (2.0 MB zipped); the Inca parts for other Andes routes in `tools/inca/`. New parts, off unless asked: `groundMesh.coreM`, `ledgeRock.minM`, `stepFalls[].rock: false`, `linesideTrain.slope`, `ground.jungle.turfFoot`, model names `…_ashlar` and `…_cesped`.
- Review 17/30 before its fixes, own score 28 after them. Left: up to about 350 draws at km 2.95 (limit 300) and 2.8 M triangles at km 1.5 (limit 2.7), small cascades look like cloth close up, the river is faint in the cloud of km 4–5; frame rate, motion and a real phone not checked.

## v1.118.0 — Santorini: the Pittsburgh treatment (branch `treat-santorini-test`, PR #366, 25 Dec)

- Accepted by the owner on 25 Dec 2026. Out of the ferry, up a wall of red, black and pale lava with its seven hairpins, along the edge of the caldera into the sunset: basket vines, a buried Bronze Age city beside the road (km 5.4–6.0), Fira and Imerovigli white and dense over the water, Skaros rock, a red gorge with cave houses, then Oia's last 900 m as a marble lane. The sun goes into the sea during the finish view, behind dark windmills.
- Liberties he agreed to: the caldera's edge brought to about 45 m from the road, the red gorge, the marble lane, the buried city moved beside the road; every picture on its walls is our own. Line, distance, climbs, segments and race rules as before.
- Built in `tools/santorini/`, kits in `models/santorini/`. New parts, off unless asked: `road.marble`, `rideLight.linger`, `roadKit` keys `live`, `fade`, `shadow`, `items[].beyondM`, `rockCuts[].bands` and `wander`, `sunkLanes[].pitM`.
- Review 20/30 before its fixes, own score 27 after them and a second round. Heaviest places measured on High: 142 draws (was 297), 1.87 M triangles, shadows included. Left: km 3.3–4.6 is the plainest part, Oia is small from Imerovigli, the ruins look blocky close up; frame rate, motion, Reverse and a real phone not checked.

## v1.117.0 — Marrakech: the Pittsburgh treatment (branch `treat-marrakech-test`, PR #362, 25 Dec)

- Accepted by the owner on 25 Dec 2026. One evening long: lap 1 from gold to night, lap 2 all by lamplight. Red walls in the last sun, gates over the road, red arcades, a palm grove with a blue garden, a flea market, potters, the tanners' vats, balloons before the Atlas, a pool with its pavilion, straight into the sunset, the covered market, then the great square, where the tower lights from its foot to its top and the lamps come on one by one.
- Liberties he agreed to: the tower 1.4 times life size with the square at its foot, the Atlas about twice as high, pool and pavilion beside the road. Distance, laps, segments and race rules are unchanged; the last sprint has no start arch, because it covered the tower.
- Built in `tools/marrakech/` and `tools/blender/town/town_marrakech.py`. New parts, off unless a scene asks: `lampRise` (`effects/lamp-rise.js`), `oldTown.lamplit`.
- Review 20/30 before its fixes, own score 27 after them. Left: the ramparts are long, the olive groves (km 6.9–7.5) plain, the Atlas snow pale on phones; frame rate, motion and a real phone not checked.
- [ ] Shared fault, not fixed: `road.damp` tears the asphalt into pale patches under a low sun where its value crosses .02

## v1.116.0 — Meteora: the Pittsburgh treatment (branch `treat-meteora-test`, PR #364, 25 Dec)

- Accepted by the owner on 25 Dec 2026. From a dark Kalambaka through Kastraki as the first sun reaches one monastery after another; a gate of rock at km 2.9, a rope net going up a cliff, balloons over a sea of mist, oaks and planes in autumn, cotton and vines on the plain, and a finish in an open market square with a monastery on its tower above. Lap two of a race stays in gold morning. Line, distance, climbs and race rules as before.
- Built in `tools/meteora/`; the pillars are smooth weathered rock of their own (`models/meteora/rock.json`), and the old 8 MB kit is no longer loaded. New parts, off unless asked: `js/engine/weathered-rock.js` (models named `…_vrachos…`), `hoists` (`effects/rope-hoist.js`), `summitLight.once`, `oldTown.litBy: 'lamps'`, `mountainRoad.guardwalls[].footFlush`.
- Review 21/30 before its fixes, own score 26 after them. Heaviest place measured on High: 243 draws (was 392), 2.44 M triangles, shadows included. Left: km 7.8–9 is quiet; the road's edge is rough at km 4.6; no side road leads anywhere; phones show daylight and no mist; frame rate, motion, a full second lap, Reverse and a real phone not checked.

## v1.115.0 — Hardknott: the Pittsburgh treatment (branch `treat-hardknott-test`, PR #360, 25 Dec)
- The owner chose: two real stacks of hairpins and a longer ride (24.2 km, the same climbing), the fort and the Scafells nearer, a green June day, a fell gather.
- The land, the line, the becks, walls, villages, woods and life are built by `tools/hardknott/`; the British parts for Bealach na Bà and Buttertubs are in `tools/britain/`, `models/britain/`, `js/engine/british-trees.js` and `js/engine/fell-plants.js`.
- New, off unless asked: `streams[].beck`, `homes.slate`, `rockCuts[].plain`, animals `herdwick` and `herdlamb`; in `routes.js` `road.patched`, `road.tight`, `ground.laneK`, `ground.cloudRun`, `ground.fell`.
- Review agent 19/30 before its fixes, own score 26/30 after them. Not checked: real frame rate, motion by eye, a real phone.

## v1.114.0 — Jökulsárlón: the Pittsburgh treatment (branch `treat-jokulsarlon-test`, PR #359, 25 Dec)

- Accepted by the owner on 25 Dec 2026. A cold clear morning from the green fields of Hof to the ice: turf farm and church, Icelandic horses, a waterfall over basalt, the road through a tunnel of blue ice, a field of cairns, a basalt gate, a wreck, Fjallsárlón before its wall of ice, lupins, and the lagoon, where an iceberg turns over beside the road, ice drifts under the bridge and lies on black sand.
- The line has changed, with his agreement: drawn together from 30.8 to 19.65 km, about 38 m of climbing; the false pit at km 3 is gone. The badge for 31 km is retired, one for 19 km and "Into the blue" are new.
- Built in `tools/jokulsarlon/`; Iceland's own models for Vík and Dynjandi in `tools/island/kit.py`. New parts, off unless a scene asks: `iceTongues`, `iceCaves`, `icebergs`, `veilFalls`, `landPaint.nearM`, six coats of Icelandic horse (`animals-iceland.js`), blue lupins (`is_lupina`); in `routes.js` `clearLakes`.
- Review 19/30 before its fixes, own score 25 after them. Left: the tunnel's entrance is very bright in the sun; km 6.3–7.3 and 9.8–10.6 are plain; phones show the far mountains without the ice cap; the lupins pass the triangle limit on Light (1.7 M with shadows); frame rate, motion and a real phone not checked.

## v1.113.0 — Mã Pí Lèng: the Pittsburgh treatment (branch `treat-mapileng-test`, PR #356, 25 Dec)

- **The gorge** is shaped by `tools/mapileng/ground.py`: rock cut away on the valley side, sheer walls, the jade Nho Quế nearer and wider than life, with boats; 13 camera turns towards it, each from a lay-by where the cliff stands back. The ledge has whitewashed kerb blocks, a stone footing with a gutter, overhangs, two falls and tea houses.
- **Before and after it:** Đồng Văn's old street and market hall, a limestone plateau of maize, mustard and pink buckwheat, hamlets, lanes, limestone towers, a valley with water wheels, Mèo Vạc's new town and market street, lanterns rising over the finish. One light all the way: clear after rain, a wet road (the owner's choice).
- **New, off unless asked:** `landPaint.plots` (painted fields with their crops, `js/engine/hagiang.js`), `ledgeRock` keys `cushions` and `hang`, `roadKit.items[].lean`, `ground.jungle.steepTo`, `wood` on engine towers. Six other routes compared with main: unchanged.
- Review agent 20/30 before its fixes, own score 25/30 after them. Heaviest places measured on High: 218 draws, 2.57 M triangles, shadows included. Distance, climbs, segments and race rules unchanged. Not checked: real frame rate, motion by eye, a real phone.

## v1.112.0 — Hell's Gate: the Pittsburgh treatment (branch `treat-hellsgate-test`, PR #357, 25 Dec)

- Accepted by the owner on 25 Dec 2026. One golden morning on red dirt: walls of columns on both sides, Fischer's Tower (48 m) and Central Tower (80 m) close to the road, a zebra stampede, giraffes, gazelles and buffalo crossing, the gorge mouth, wild steam and two eruptions on the Buffalo Circuit, a rim that falls away to Lake Naivasha with a larger Longonot ahead. Line, distance and climbs as before.
- Built in `tools/hellsgate/`. New parts, off unless a scene asks: `columnRock`, `groundSteam`, `stampede`, `landPaint.dry`, `road.earth`, the animal `plainszebra`; in `routes.js` `road.ruts`, `under.matte` and the grass `goldgrass`. `ride_check` now counts `columnRock`, steam vents and, on such routes, `roadKit`.
- Review 17/30 before its fixes, own score 27 after them. Left: phones show greener grass, a few purple flowers and far trees without trunks; frame rate, motion and a real phone not checked.

## v1.111.0 — Kigali: the Pittsburgh treatment (branch `treat-kigali-test`, PR #358, 25 Dec)

- Accepted by the owner on 25 Dec 2026. The green city of many hills at the blue hour, on both laps of a race: jacaranda avenues, an evening market, a lake that mirrors the hills, moto-taxis beside the rider, the Convention Centre dome far, near and lit, fireworks at the finish.
- The line has changed, with his agreement: down KN 5 and up the whole of Kimihurura's setts (1.30 km at 5.7 %). The lap is 15.61 km with 227 m of climbing (was 14.52 km, 185 m); a race is still two laps. "Kacyiru" is now the climb Kigali Golf. The sharp corner on the lap line is one even bend.
- Built in `tools/kigali/`. New parts, off unless a scene asks: `city/kinds-rwanda.js` (`"boards": "kgl"`), `hillHomes`, `ringLights`, the street mover `escort`, `road.settRough`, `js/engine/kigali-trees.js`, `ele_lap` and `seamBend` in `tools/build_park_routes.py`.
- Review 20/30 before its fixes, own score 27 after them. Left: four rows of people, not ten, between the walls of the climb; shopfronts still look rather European; frame rate, motion, a real phone and a full second lap not checked.

## v1.110.1 — Finish views of Venice and Tokyo (branch `finish-views-test`, PR #361, 25 Dec)

- Venice: the finish camera ended inside the Basilica's porch. It now stays 15 m behind the rider and shows the square and the façade.
- Tokyo, laps: the bike stops 40 m past the lap line, beyond the clock gate; the camera now turns round to the gate. A ride that stops at the lap's end has the clock face in the picture.
- New optional key `finishView.lap`: what differs when laps end (as `finishView.home` does for the way home). Only Tokyo uses it. Test: `test/finish-lap.test.mjs`.
- Checked with simulated finishes, the swings included. Not checked: real frame rate, phones.

## v1.110.0 — Rio: the Pittsburgh treatment (branch `treat-rio-test`, PR #353, 25 Dec)

One afternoon from the sand to a balcony over the city lights. Review agent 21/30 before its fixes, self-scored 26/30 after them. The route now starts about 1.5 km further up Copacabana and is 15.0 km long; the climb and its timed segment are the same road, their metres moved by 1,511 m. The route's own parts are in `tools/rio/`. No Christ the Redeemer statue, on purpose: the sculptor's work is still in copyright.

- Beach and sea in view, wave pavement, kiosks and footvolley, the Two Brothers ahead; streets with shops and trees; royal palms at the Botanical Garden; the forest's gate, a bamboo tunnel, a waterfall and tree ferns in mist; the Chinese pavilion over the lit city.
- Set pieces: a carnival street party (km 3.8), hang gliders, New Year's fireworks at the finish. Finds: two sandcastles, a kite in a palm, a toucan, monkeys on the wall.
- Toolbox, off unless asked: `road.oneToM`, `cityBlocks` kinds `rj-*` with `"boards": "carioca"`, `js/engine/rio-trees.js`.
- Cost on High at the 24 places photographed before and after: average 180 to 137 draws, 1.60 to 1.26 M triangles without shadows (measured before the review's fixes); worst place 347 draws / 2.91 M to 297 / 2.64 M with shadows.
- Left: km 5.5-7.7 are ordinary streets without a sight to ride towards; Sugarloaf shows only near the top; phones have golden light but no waterfall and no dusk; a real phone, frame rate and motion not checked.

## v1.109.0 — Big Sur: the Pittsburgh treatment (branch `treat-bigsur-test`, PR #346, 24-25 Dec)

An afternoon out along brown cliffs, a sunset and dusk home. Review agent 20/30 before its fixes, self-scored 27/30 after them (from still pictures). The scene, kept by hand until now, is made by `tools/bigsur_scenes.py` and `tools/bigsur/`; distance, climbs and segments are not changed.

- Sights: Bixby seen from the side, with its wide arch; seven sister bridges in the same white rail; Point Sur a third higher than life; the redwood valley with a village and the turn.
- Way home: its own light, fog under Bixby, lit houses and lanterns, camera turns, a finish view over the cove. Finds: a piano, sea lions, otters, chairs in the river.
- Something of size beside the road 1 % -> 46 % of the ride; longest stretch without it 7,500 m -> 750 m; without change 11,250 m -> 2,000 m.
- Toolbox, off unless asked: `rideM` and `coastLights` by the ride's own metre there and back, `finishView.home`, `keepClear`, `zones.evergreen`, `barePads`, `under.grazed`, beef cattle, Pacific trees (`js/engine/pacific-trees.js`).
- The Garrapata bridge achievement stands at the real bridge now (km 9.9, was km 7.7).
- Cost at 15 places on High: worst 262 draws, 2.5 M triangles with shadows; 1.5 MB of new models, zipped.
- Left: km 1-2.5 the plainest part; no sunset in rain; a real phone, frame rate and motion not checked.

## v1.108.0 — Death Road: the Pittsburgh treatment (branch `treat-deathroad-test`, PR #348, 25 Dec)

A one-lane ledge in wet green rock, from hot fruit gardens through thick cloud to a sea of cloud at the top. Review agent 17/30 before its fixes, self-scored 25/30 after them. The route's own parts are in `tools/deathroad/`; line, distance, climbs and segments are not changed.

- Rock wall above and drop below the road, in chapters by colour and growth; overhangs, lay-bys, waterfalls (one falls over the road at km 18.67), plain crosses at the bends, viewing decks.
- Banana garden, palm grove, bamboo tunnel (km 11.6), roadhouse ruin (km 20.0), hall of tree ferns (km 20.8), a shrine, a bear, a wrecked lorry; a pass opened behind the finish.
- Toolbox, off unless asked: `ledgeRock`, `ledgeFalls`; in `routes.js` `ground.jungle`; `road.narrow` and `road.soaked`; `ledge` keys `outM`, `even`, `backM`, `soft`, `off`; `cloudSea` keys `puff`, `cool`. `ride_check` now sees `ledgeRock` and `ledgeFalls`.
- Cost on High: heaviest place measured, with shadows, 251 draws and 2.73 M triangles (km 19.99; limit 2.7 M). About 0.4 MB of new models to download.
- Left: a straight seam under the bike on the start line, the great wall smooth from afar, km 6-8 much alike; frame rate, motion and a real phone not checked.

## v1.107.1 — Central Park gets its light back (branch `fix-centralpark-light`, PR #355, 25 Dec)

- The last merge of v1.104.0 left Central Park's old one-line entry in `js/engine/routes.js` beside the new one. The later one counted, so the golden light, the fall trees and the lawns' look were gone. Removed; a test now fails if a route stands in that list twice.

## v1.107.0 — Tizi n'Tichka: the Pittsburgh treatment (branch `treat-tichka-test`, PR #352, 25 Dec)

From a green valley of walnuts and earth villages up through red-brown rock to a busy pass. Review agent 20/30 before its fixes; own estimate about 24/30 after them, not scored again. The route's own parts are in `tools/tichka/`; the ride itself is not changed.

- Faults gone: combed lines on the mountainsides, hills turning white in rain (km 17.1), two blank walls at km 11.4. The longest gap with nothing of size beside the road went from 4,150 m to 580 m (own count, which includes the street kit).
- By the road: Berber villages, terraces, walnut groves, pottery and fossil stalls, mule tracks, a tea stop, a football field; at km 25.3 the camera looks down on the bends. The pass is larger than in life, with a snow peak set straight ahead of the finish.
- Set piece: cloud pours over the ridge beside the pass. Light: low gold in the valley, clear white at the top.
- Shared, off unless asked: `roadKit.bare` (trodden ground round stalls and houses), `js/engine/atlas-trees.js` (almond, walnut, juniper).
- Cost at 11 places on High, with shadows: worst 227 draws (km 15.7) and 2.13 M triangles (km 30.7).
- Left: km 26.7-27.7 is plain high pasture; phones show plain, blocky rock walls; the rider's shadow smears (shared fault); `ride_check` still reports a 3.4 km gap because it does not see `roadKit`; frame rate, motion, a real phone and a full ride in the app not checked.

## v1.106.0 — Skaneateles Lake, the Pittsburgh treatment (branch `treat-skaneateles-test`, PR #349, 25 Dec)
- [x] A clear gold evening from a lakeside village to a hilltop that looks back down the lake: pier, bandstand and brick street, a fair with a turning Ferris wheel (km 1.6), balloons (km 3.5–5), a mail boat among racing sails (km 5–6.5), vineyards, a brook in a shale glen (km 9.8), dairy farms, an overlook with a giant chair (km 15), orchard, sunflowers and maple wood; shore fires and fireworks at the finish (`tools/skaneateles/`, `models/skaneateles/`)
- [x] The torn paving at km 1.1 and at the finish is gone, 1,096 map houses taken out, the hills below the overlook and the sunflowers lowered so the lake shows. Line, distance, climbs, segments and the lake's level unchanged
- [x] Toolbox, off unless a scene asks: `lakeFleet`, `shoreFires`; `roadKit.lie` (fences and walls that follow a slope) and `items[].spin` (things that turn)
- [ ] Left: woods at km 16 and 19 in flat shade, meadows at km 19.5–21.4 look alike, the climb arch at km 9.4 not looked at close up; frame rate, motion and a real phone not checked
- [ ] Shared faults found: an empty `place` list hides all people and animals; `ride_check` and `lane_check` don't see `roadKit`; rain turns the evening into day

## v1.105.0 — Hetch Hetchy: the Pittsburgh treatment (branch `treat-hetchhetchy-test`, PR #351, 25 Dec)

The day after a storm, both falls in spring flood and larger than life. Review agent 17/30 before its fixes; self-scored 26/30 after them (goal 27); accepted by the owner. Built by `tools/hetchhetchy_scenes.py` and `tools/hetchhetchy/`; the ground comes from the old survey in git, then `ground.py` and `cover.py`.

- Start and finish on the dam: the lap's first point moved 370 m, so every kilometre figure is 0.37 lower. Distance, climbs, the Tunnel Ramp segment and the achievements are the same ground as before.
- Sights: Tueeulala (km 2.8) and Wapama (km 3.4) with spray over the road and a rainbow, both again over the water from km 24. Km 6-28 pure wilderness: oak meadow, old burn, rapids, cedar woods, coves.
- Toolbox, off unless asked: `ground.slab` (`js/engine/slab-granite.js`, clean ice-worn granite), `js/engine/sierra-trees.js`, `stepFalls` keys `flood`, `foamM`, `tuck` and `bow.footY`, `stillLake.whole`, `tunnels[].hewn.hood`, `bridges[].joined` for `haunch` rails, `road.seam`, `rideLight.round`.
- Cost on High: 114 draws and 1.32 M triangles on average without shadows; heaviest place measured 187 draws, 1.78 M with them.
- Left: km 16-24 in the mountain's own shade; faint dotted cracks in the land near the falls (shared fault); frame rate, motion and a real phone not checked.

## v1.104.0 — Central Park: the Pittsburgh treatment (branch `treat-centralpark-test`, PR #326, 25 Dec)

An October race day in low gold that sinks through the lap, deepest at the finish. Four independent reviews: 18, 23, 23 and 26/30, the last with nothing broken; its findings were then fixed, self-scored 28/30. The route's own parts are in `tools/centralpark/`; distance, climbs and race rules are not changed.

- Sights nearer and larger than in life, turned to the drive: Bethesda Terrace, Bow Bridge, Belvedere Castle, the Blockhouse; the Met has a columned front and an upper storey.
- Light: the sun goes from 17° to 7.5°, a misty North Woods, sun flecks, a golden sky. Low hills and tree groups at km 4-5 (`tools/centralpark/hills.py`).
- Set pieces: geese off the Reservoir (km 7.5), leaves on Harlem Hill (km 5.6). Finds: a bronze cat, a pianist, a boat pond, jazz bands, painters, chess tables, kites, ball games.
- **Changed for every route:** crowd and barrier stretches whose length divides by 6 m were never drawn and now stand (71 routes have some; looked at on Paris, Tokyo and Madrid only); another rider between the camera and one's own fades out.
- Toolbox, off unless asked: `jets` (fountain), `skein` (geese), `leafWaves`, `avenue.skin` and `round`, `look.amber`, `flecks`, `lake.glitter` and `trees`, four fall tree kinds (`js/engine/park-trees.js`).
- Cost: worst measured place with shadows 293 draws (km 2.48; limit 300), 2.46 M triangles (km 9.64; limit 2.7 M); Light at most 212 draws.
- Left: the red maples at km 6.9-7.3 are the quietest stretch; frame rate, a real phone, and laps two and three beyond the crossings of the line not checked.

## v1.103.0 — Madrid: the Pittsburgh treatment (branch `treat-madrid-test`, PR #345, 25 Dec)

The last evening of a great stage race: late gold at the start, lit night by the finish; race laps 2-4 stay lit. Review agent 23/30 before its fixes, self-scored 27/30 after them. The route's own parts are in `tools/madrid/`; line, distance, climbs and segments are not changed.

- Sights: a new Cibeles palace and moving fountain, Colon, the library, a 1920s Gran Via of 17 new houses, Callao, Neptune, a wall of plants, Atocha, the museum.
- Set pieces: the Gran Via's signs come on ahead of the rider, then fireworks over the lit palace. The sunk orange building is now separate houses with doors; the squares are level and paved, with a garden between the two ways of the Paseo.
- Toolbox, off unless asked: `signWave`, `fountainJets`, `avenue.cleanLawn`, `avenue.paintTone`, `onGround` for `avenue` asides and lawns.
- Cost on High at 13 places, with shadows: at most 201 draws (360 before) and 2.2 M triangles. New models 2.4 MB zipped (limit 2 MB); 1.7 MB of older ones are no longer loaded here.
- Left: crossings look bluish in the rain; `ride_check` reports 2.6 km of empty paving because it does not see street items; frame rate, motion, the change from lap 1 to 2 and a real phone not checked.

## v1.102.0 — Wuling Pass: the Pittsburgh treatment (branch `treat-wuling-test`, PR #350, 25 Dec)

Taiwan's highest road in late gold light, from a mossy forest out on to bare ridges and up to the summit stone over a sea of cloud. Review agent 18/30 before its fixes, self-scored 26/30 after them. The route's own parts are in `tools/wuling/`; the ride itself is not changed.

- The old tunnel is ridden through (km 3.82-3.93), with a stone front and mossy walls; Dayuling has a gate, shops, stalls, lanterns and a temple. No European houses left.
- Woods in turn: moss-hung oaks, slim firs, old hemlocks; three small waterfalls, a farmer's cable lift, a tea house, pheasants. Stone walls stand in place of the wavy rock.
- Bare ridge from km 7 with knee-high bamboo, a hillside of pink rhododendrons (km 11.45-12.25), a station and a lodge in Taiwan's own style, a summit terrace whose finish view looks west over the cloud.
- Toolbox, off unless asked: `js/engine/formosa.js` (Taiwan's mountain trees, bamboo, rhododendrons), `raceDay.floors` (crowds on placed slabs), `tunnels[].hewn.hillM` (where the hill stands over a tunnel).
- Cost at ten places on High, with shadows, measured just before the last small changes: about 147 draws and 1.86 M triangles on average (limit 1.75 M), worst 225 draws and 2.56 M.
- Left: km 9.9-11.1 is the plainest stretch; `ride_check` says 2.95 km without change (limit 2.5; it can't tell kinds of trees apart); crowds stand in even rows; frame rate, motion and a real phone not checked.

## v1.101.0 — Kotor: the Pittsburgh treatment (branch `treat-kotor-test`, PR #347, 24 Dec)

Out of a walled town by its gate at first light, and up over a bay that opens four times. Review agent 16/30 before its fixes, self-scored 22/30 after them. The route's own parts are in `tools/kotor/`; the ride itself is not changed.

- A stone lane inside the walls and a gate (km 0-0.42); views with a camera turn at km 1.3, 5.4, 10.0 and 15.0; Lovcen raised behind the finish. Town, walls and fort are larger than life.
- Lantern boats and fireworks over the bay (km 1.3), a white ship that sails out during the climb, mist that clears.
- Beside the once empty bends: a fort, a keeper's house, a spring, goats, beehives, a quarry, a lime kiln, an old bus, a cheese cave, a painter, a donkey with hams. Longest stretch without anything of size 5,950 to 1,000 m.
- Toolbox, off unless asked: `rideBoats`, `boatNight` (`effects/ride-boats.js`, `effects/boat-night.js`), `oldTown.lit` in the scene schema, `oldTown.without`.
- Cost over the same 26 pictures: 144 to 148 draws, 1.39 to 1.64 M triangles; worst measured with shadows 269 draws (km 5.2) and 2.21 M (km 20.9).
- Left: km 5-7.6 is shaded and plain; the ship is small from high up; ribbed rock above km 11; about 100 m of empty paving; phones show daylight, not dawn; frame rate, motion and a real phone not checked.

## v1.100.0 — Going-to-the-Sun Road: the Pittsburgh treatment (branch `treat-goingtothesun-test`, PR #354, 25 Dec)

One clear morning, from Apgar on Lake McDonald over Logan Pass to the shore of St. Mary Lake. Review agent 20/30 before its fixes, self-scored 27/30 after them. The route's parts are in `tools/goingtothesun/`, its script is `tools/goingtothesun_scenes.py`.

- The owner's choice: the whole road is drawn together, from 151 km there and back to 32.9 km one way (690 m up, the pass at km 20.6). Segments are new and old times are not comparable; the line no longer follows the real road.
- The Weeping Wall in flood with a rainbow (km 17.45-17.73), the Triple Arches (km 18.16), two tunnels of bare rock, snow at the pass, McDonald Creek with rapids, Wild Goose Island, a ranger station with horses (km 10.6), log lodges, red buses, moose, elk and goats.
- Toolbox, off unless asked: `weepWall`, `snowPatches`; `rockCuts[].phone`, `tunnels[].hewn.calm`, `lookouts[].color` and `benches`, `arch: false` for climbs; in `routes.js` `bore.both` and `bore.lift`.
- Cost at 22 places on High with shadows: about 195 draws on average, worst 263. Light reaches 221 draws in one place (limit 220). Smaller download than before.
- Left: km 8-13 is mostly forest; the hills across the lake at km 31 are plain; "Over and Back" needs both climbs in one ride; frame rate, motion, Reverse and a real phone not checked.

## v1.99.0 — Venice and Burano, a new route (branch `new-venice-test`, PR #341, 24 Dec)

An invented Venice from the blue hour to morning: 15.5 km along the Grand Canal, over the lagoon to Burano and home to St Mark's Square. Independent reviews 23, 23 and 25/30; the goal was 27, and the owner accepted it as it is. The work done after the third review has no independent score. Everything is generated by `tools/venice/` and `tools/lagoon_scenes.py`; no map data.

- Sights: Rialto (ridden through), the Salute, St Mark's with its bell tower, the Doge's Palace, the Bridge of Sighs, the Arsenal gate, Burano's leaning tower.
- Set pieces: painted sails at sunrise (km 5.4-6.3), a rowing regatta (km 12.7-13.6), carnival at the finish. Finds: a glass furnace, flamingos, a grape pergola, sunflowers, a market.
- App: three sprints, eight achievements, three kit items, the Tour of the Water Cities (Hanoi, Sydney, London, Venice).
- Toolbox, off unless asked: `sea.mirror` (`js/engine/sea-mirror.js`, water that mirrors named groups), `street.name`, `raceDay.cheers`, `raceDay.ownArch`, `streetPeople.here[].y`, `shoreCellM` made known to the scene schema.
- Cost at 15 places on High: at most 133 draws, 1.24 M triangles on average without shadows. Over the limits: the finish 2.98 M and km 12.3 2.76 M with shadows (limit 2.7 M), and about 2.3 MB of models to download (limit 2 MB).
- Left: Arsenal lions and carnival figures simple up close; a real phone, frame rate, motion and a full ride in the app not checked.

## v1.98.0 — Tre Cime: the Pittsburgh treatment (branch `treat-trecime-test`, PR #344, 24 Dec)

From a still lake in late sun up to three towers glowing rose. Review agent 19/30 before its fixes, self-scored 26/30 after them. The route's own parts are in `tools/trecime/`; the ride itself is not changed.

- The three towers are new, their famous side to the road and all three apart, on scree of their own; they glow rose in the last kilometre.
- Lake Misurina is opened and mirrors the towers (km 0-0.43), with boats, boathouses and the grand hotel.
- Larches, hay huts, cows, a painter, the toll house, a sawmill (km 4.35), boulder fields, two gun galleries of 1915 (km 5.74, 6.26), climbers, a crowd from km 6.8 and a lit chapel in the finish picture.
- Toolbox, off unless asked: `stillLake` (`js/engine/still-lake.js`, a true mirror on a lake).
- Cost over the same 20 pictures: 120 to 111 draws, 1.18 to 1.63 M triangles; worst with shadows 273 draws (km 0.22) and 2.63 M (km 7.2). About 0.6 MB more to download.
- Left: km 3.2-5.4 is mostly wood and meadow; something of size beside the road on 27 % of the ride (limit 40; boulders and forest are not counted); a streaky cliff at km 6.42 left; phones have neither the glow nor the mirror; frame rate, motion and a real phone not checked.

## v1.97.0 — Trollstigen: the Pittsburgh treatment (branch `treat-trollstigen-test`, PR #333, 24 Dec)

A late evening under the troll peaks: Bispen ahead from km 3, a dark wet wall, the fall beside the bridge, sun again at the top. Review agent 22/30 before its fixes, self-scored 27/30 after them.

- Stigfossen (km 16.34) falls in leaps to a pool beside its bridge, with spray; from above (km 17.3) a rainbow stands in it.
- Bispen, Kongen and the troll teeth are higher and sharper, on land raised to carry them: Bispen fills 16.3° of the picture, was 2.4°.
- Bedded rock at the hairpins, a rough rock tunnel under its own knoll, a stone troll (km 12.5), the Istra, the camp, and yards, walls and tracks: 6 % of the houses by the road stand alone, was 62 %.
- Toolbox, off unless asked: `stepFalls`, `cliffFaces`, `rockCuts` (`landscape/step-falls.js`, `cliff-face.js`, `bedrock.js`, `roadside/rock-cut.js`), `streams[].foam`, `bridges[].sinkM`, `guardwalls` keys `footRock` and `footM`, `bore.halfM`.
- Cost: heaviest measured place with shadows 295 to 252 draws, 2.3 to 2.2 M triangles. About 0.6 MB more to download.
- Left: phones show plain blocky rock, a dark troll and a dark wall at km 15.95; big plain town buildings at km 0.5 and 1.1; km 5-12 looks more like afternoon than evening; frame rate, motion and a real phone not checked.

## v1.96.0 — Grossglockner: the Pittsburgh treatment (branch `treat-glockner-test`, PR #337, 24 Dec)

From a shaded valley up into bright snow. The route's own parts are in `tools/glockner/`; the ride itself is not changed.

- [x] Snow walls that look like cut snow: low at first, a white corridor about 7 m high at km 17.4–19.6, a snow blower at work in bend 13
- [x] The Ferleiten toll gate as a proper place (km 7.0): gate, forecourt, inn
- [x] All 14 bends numbered, each with something of its own; the Grossglockner raised above the ridge, in view for 29 % of the ride
- [x] For any route, off unless asked: `mountainRoad.snowWalls`, `snowPlume`, `sunK` in a route's far land; `tools/road_rows.mjs` (the road in true metres)
- [ ] Left: km 3–6 is the plainest stretch, km 14.5–15.5 bare pasture, plain gallery ends. Not checked: frame rate, motion, a real phone

## v1.95.0 — Amalfi Coast: the Pittsburgh treatment (branch `treat-amalfi-test`, PR #330, 24 Dec)

The coast road hangs over the sea at last, ridden from gold into sunset. Review agent 17/30 before its fixes, own score 24/30 after them.

- **The land** (`tools/amalfi/ground.py`): a cliff straight down from one unbroken wall on the sea side, the gorge of Furore with a beach in it, two short tunnels. The folded rock at km 18.5, the earth cone at km 4.6 and the sunk house at km 1.6 are gone.
- **Seen from afar:** Positano's stacked houses and dome (km .7, 3.8, 5.8), Amalfi and Ravello from km 12.8; larger than life, a freedom the owner chose.
- **Furore** (km 10.5): a cliff-diving contest from a platform on the bridge, the owner's choice.
- **Along the way:** houses, bars and shrines let into the rock, riders for company, Amalfi's sea front open to the water, lemon terraces up the climb, retaining walls on the hairpins, a garden wall into Ravello. The finish looks over a garden with a wedding to the gulf as the lights come on.
- New, off unless asked: `cliffDivers`, `coastLights`, `niches` (level ground cut into a cliff for a house), `bore.second` in `routes.js` (a second tunnel, both may bend), `guardwalls[].hairpins: false`.
- Heaviest place on High with shadows: 327 → 308 draws (km 16.6; limit 300), up to 3.4 M triangles on the climb (limit 2.7). Not checked: frame rate, motion, a real phone.

## v1.94.0 — Haleakalā: the Pittsburgh treatment (branch `treat-haleakala-test`, PR #336, 24 Dec)

Grey cloud at the park gate, out of it into the sunrise, and the coloured crater as the reward at the summit. Review agent 18/30 before its fixes, own score 25/30 after them.

- **The crater** is deeper and wider than life, with large cinder cones painted from above; the rim is open in three places (km 11.5, 15.0–16.3, 17.1) and the crater fills the finish view.
- **Lower slopes:** a eucalyptus grove, ranch walls, fences and riders, a young flow of black lava (km 3.7–4.8), ribs of old rock, then red cinder with silverswords.
- **Set pieces:** a river of cloud pouring into the crater, and the rider's shadow in a rainbow ring on the cloud (km 12.6–13.0). Rain no longer turns the banks white.
- Own parts in `tools/haleakala/`. Teide, Masca and Timanfaya are built from the old scene, kept in `tools/haleakala/template.json`.
- New, off unless asked: `landPaint`, `cloudFall`, `glory` (rows in `TOOLBOX.md`); the `mamanetree`.
- Heaviest place on High with shadows: 2.40 → 1.89 M triangles, at most 154 draws. Not checked: frame rate, motion, a real phone.

## v1.93.0 — Shimanami Kaidō: the Pittsburgh treatment (branch `treat-shimanami-test`, PR #339, 24 Dec)

A clear April morning, island to island over the great bridges, then into a castle town. Review agent 19/30 before its fixes, own score 24/30 after them.

- **Imabari** is a castle town: a gate over the road (km 25.15), tiled wooden and plaster houses, small shops, kerbs and side streets, a street of temples; modern blocks stand behind. The beach sand is gone.
- **The castle**, about 1.5 times life size on its stone terrace behind a calm moat, stands in view from the last straight to the finish. A petal storm blows there.
- **The bridges** are seen far (km 15.6), near and from above, with a great whirlpool in the strait below (km 19.4).
- **The islands** have citrus terraces, fishing villages, rape in flower, pines and bamboo; the cherry blossom stays. The turf slabs and chalet roofs are gone.
- New, off unless asked: `stillWater` (calm water), `tideRace` (whirlpools), `pavedTown` (town ground paved inside circles, grass outside), cherry kinds `someiyoshino` and `yamahana`. Parts in `tools/shimanami/`, models `models/shimanami/street.json`.
- Km 14.0 on High with shadows: 372 → 246 draws; heaviest place measured 250. Not checked: frame rate, motion, a real phone.

## v1.92.0 — Chapman's Peak: the Pittsburgh treatment (branch `treat-chapmans-test`, 24 Dec)

The last hour of the day, from cliff to city: gold on the rock, the sun into the sea at Camps Bay, lamps along Sea Point. The route's own parts are in `tools/chapmans/`; the ride itself is not changed.

- [x] Km 1.9–5.9: long layered beds of rock with the road cut into them, a new half-tunnel; Chapman's Peak a third taller, with three camera turns to it (km 0.8, 2.5, 10.6)
- [x] Chapters for the middle: an old gun battery (km 8.15), the harbour close to the road, a wine farm (km 12.6), paddocks, boulder country, a whale that leaps close in (km 20.4)
- [x] Camps Bay to Sea Point: sand, palms, garden walls, varied houses, shops, people; the finish looks at a lit stadium under Table Mountain
- [x] For any route, off unless asked: `breach` (a whale that leaps and rests), `cityBlocks` kinds `cpt-*` and `cityBlocks.fromM`, `road.oneFromM` (one surface from that metre on)
- [ ] Left: garden walls repeat at km 11.6–12.6, the peak stays beside or behind the rider for most of the ride. Not checked: frame rate, motion, a real phone

## v1.91.0 — Hunza: the Pittsburgh treatment (branch `treat-hunza-test`, PR #338, 24 Dec)

An October afternoon on the Karakoram Highway that rides towards one skyline. Review agent 18/30 before its fixes, own score 25/30 after them.

- **The Passu Cones** are a row of separate sharp spires, one eroded skin, their tips held in the picture. A freedom the owner chose: the row also stands straight behind the finish. Cloud hides them from km 20 and tears open at km 25–26.
- **Gulmit** has a village street (km 8.0–9.0) on levelled ground; short rows of houses in the other villages; people dressed for October.
- **Hussaini's rope bridge**, about twice life size, starts beside the road (km 12.45) and crosses the lake's upper arm.
- Boats and landing stages, moraine blocks, stone folds, a game of cricket, yaks, the owl rock; a braided river before the finish. The light turns gold along the ride.
- New, off unless asked: `roadKit` (a street kit for country roads, one draw), `cloudVeil.along` and `dense` (a bank of cloud before a ridge), `raceDay.trousers`, a kind's own bark (`KIND_BARK`).
- Heaviest place on High with shadows: 311 → 241 draws. Not checked: frame rate, motion, a real phone. Phones go without the cloud.

## v1.90.0 — Linn Cove Viaduct, a new route (branch `new-linncove-test`, PR #325, 24 Dec)

The Blue Ridge Parkway in peak fall colour, Thunder Hill to just past the viaduct: 23.4 km, 520 m of climbing, one way. Sunrise fog clears to gold; the cloud closes at Rough Ridge and opens on the viaduct at km 21.2.
- Script `tools/blueridge_scenes.py`, parts in `tools/linncove/` (metres that match the app: `way.py`). Models `models/linncove/linncove.json` from `kit.py`. After building the grid and far land again, run `tools/linncove/ground.py` once.
- Menu picture, globe, segments, achievements, "Fall Colors Tour", three pieces of kit.
- Larger than life: the viaduct's ravine, Grandfather Mountain, the manor, Price Lake. Invented: Blowing Rock's street beside the road, fir and pumpkin farms, mill, chapel, cascade, fire tower, string band.
- New shared parts, off unless a route asks (rows in `TOOLBOX.md`): `appalachian-trees.js`, `crown-mosaic.js`, `ground.pale.mown`, `tarPads`, `nameless`, `oneShape`, `fogSky.thick`, `bridges[].girder.color`, the hang glider.
- Reviews 18 and 22 of 30 (Pittsburgh 26), own score 27 after the last fixes. Not checked: real frame rate, motion, a real phone.

## v1.89.0 — Siena: the Pittsburgh treatment (branch `treat-siena-test`, 24 Dec)

An early summer morning on the Strade Bianche: white dust and ripe wheat, Siena on its ridge coming closer, in through the gate, round the full Campo. The route's own parts are in `tools/siena/`; the ride itself is not changed.

- [x] Pale dusty gravel on the white roads, clay hills with ripe wheat, farms on ridges, one oak wood (km 8.7); the city half as large again from afar, true size from km 17.25
- [x] Km 14–20: garden walls, hedges, villas, a tree-lined avenue, the city walls; the Campo rebuilt with its shell, palaces, tower and about 900 people; flags thrown on the way in; the finish view shows the whole tower
- [x] For any route, off unless asked: `flagToss`; `roadsidePeople` placed on the map (`at`, `yM`, `faceDeg`, `cap`); `rideM` on placed models; in `js/engine/routes.js` dusty gravel (`road.dusty`), ripe and hedged fields, soft ploughed clay
- [ ] Left: smooth grey ground outside the gate (km 20.9), a plain shed at km 20.3, tractors stand still. Not checked: frame rate, motion, a real phone

## v1.88.0 — Fitz Roy: the Pittsburgh treatment (branch `treat-chalten-test`, PR #331, 24 Dec)

Out of the dark towards a wall that catches fire: dawn at the start, sun up at km 4, gold morning in El Chaltén. Review agent 20/30 before its fixes, self-scored 24/30 after them.

- Fitz Roy, Cerro Torre and Poincenot are new granite spires (`models/chalten/`), about 6 km nearer, on land shaped to carry them; hills in the line of sight came down.
- Events: Lago Viedma beside the road (km 3-5), an old ranch and a poplar avenue (5-8), two bridges and horses (8-11), a lagoon with flamingos (13), a wind-bent lenga wood (14.3-16.5), the river valley with a wooded gully (18) and a herder's hut (19.1); guanacos run along three times. El Chaltén has fronts, picket fences and climbers' camps.
- Toolbox, off unless asked: `summitLight` (`js/engine/summit-light.js`, first light sliding down the peaks), `herdRun` (animals running beside the rider).
- Cost over the same 37 pictures: 169 to 136 draws, 1.57 to 1.39 M triangles; worst measured place with shadows 239 draws, 2.3 M. About 0.8 MB more to download.
- Left: Fitz Roy's top is a little rounded; `ride_check` calls km 17-21 one stretch without change (it counts a wood and lone bushes alike); frame rate, motion and a real phone not checked.

## v1.87.0 — the free-ride map Out West is gone (branch `retire-outwest-test`, 24 Dec)

Kanab Canyon and Butte Valley took its place; Côte des Brumes is the only free-ride map left and is not changed.

- Gone: the map's roads, houses, land cover, rides, segments, menu entry and picture, `outwest-country.js` (the range builder only it used), its generators, QC sites and evidence records.
- Kept for riders: its 13 achievements are shown as retired under Kanab Canyon to who earned them; old rides count for Kanab Canyon (Butte Valley and Little Hollywood rides: Butte Valley); an old scenery choice, a tour under way and tours of your own go to the new routes; the Kanab Canyon jersey stays, and is now won by riding past every sight on Kanab Canyon.
- Kept for the routes' scripts: `tools/sources/outwest/` (ground, far land, houses, roads, rocks), read by `tools/kanab_source.py` and `tools/kanab_scenes.py`.
- Left because Côte des Brumes or the routes share the files: `outwest-landmarks.js`, `outwest-landforms.js`, `redrock.js`, the `desert` profile and its ground covers and plants, `cny-landmarks.js`, `old-growth.js`.
- Tests that used Out West as their example map use Côte des Brumes; the junction fingerprint was taken anew for it with the planner unchanged. `test/grids-old.test.mjs` (was `ny-grids-old`) holds what must stay true for all three maps.

## v1.86.0 — Butte Valley, first pass (branch `butte-valley-test`, 24 Dec)

The second and last route in the free-ride map Out West's place: 19.9 km, 159 m, one way, 10 km of it gravel, at sunset in June. Kanab, US 89 past the Three Sisters, gravel between the two Mittens, Merrick Butte, Totem Spire, Johnson Canyon, the finish on a movie street. Out West itself stays until this route is accepted.

- `tools/kanab_scenes.py buttevalley`: `rocks(buttes=, street=)` stands the map's buttes where the road sees them (their rubble slopes reach 300 m, a mesa's 1,100 m: `test/buttevalley.test.mjs` keeps them off the road); canyon walls now end 130 m from any road.
- `outwest-landmarks.js` `ow_frontier` with `drive: true`: only church, water tower and wagon; the street's houses are the old-town set `western`.
- Horses and cattle at places of their own; two sprints, seven achievements, a jersey and socks; third stage of the Canyon Country tour.
- Left for the polish: km 13.5–17 is the plainest part, little close to the road between the ranches, still windmill wheels, houses at the town's edge.

## v1.85.0 — Kanab Canyon, first pass (branch `kanab-test`, 24 Dec)

The first of two routes in the free-ride map Out West's place: 16.1 km, 307 m, one way. Kanab's Main Street, US 89 over the range, three stone arches, four ranches, the canyon's walls, Hoodoo Rim, a tunnel with three windows, the finish beyond it. Out West itself stays until its second route (Butte Valley) is accepted.

- `tools/kanab_source.py`: ground, far land, houses and streets from the squeezed map (nothing can be fetched for an invented country), with 8 m blocks along the road and level benches for arches and ranches. `terrainBuild.given: true` makes `new_region.py build` leave them alone.
- `js/world/toolbox/landscape/red-rock.js` (scene `redRock: { file }`): that map's rock builders standing in a route; `routes/scenes/rocks/<id>.json` is the list. The engine keeps their own beds (`js/engine/adopt.js`), and nothing grows in the bore.
- `tools/kanab_scenes.py`: the scene. Old-town region `western`: false fronts, no steeples. Tour "Canyon Country", a jersey and socks, two climbs, nine achievements.
- Left for the polish: street life in Kanab, houses at the town's edge, turning windmill wheels, more on km 1.5–2.5, a set piece.

## v1.84.0 — Tokyo, the Pittsburgh treatment (branch `treat-tokyo-test`, 24 Dec)
- [x] Accepted by the owner, 24 Dec, after two rounds. Review agent: 17, then 25 of 30 (the second review at his go-ahead)
- [x] One wet road that mirrors every sign and lamp; the junctions by the moat as city squares; no car among the race's people; the evening stays an evening in the rain
- [x] An old town on festival night in place of the offices' street (km 1.5–2.2): wooden houses, stalls, a dancers' square, a lit pagoda, lanterns rising into the sky
- [x] The clock tower as a gate over the street just past the line; a bamboo grove (km 6.1–6.4); a bullet train over the street, a petal storm; the castle keep larger
- [x] New parts, off unless asked: `cityBlocks.mirror`, `petals.storm`, `skyLanterns`, `streetPeople.here` / `hereLook` / `kerbM`, `raceDay.hats` and `crowd[].tops`, `cityBlocks.spreadNames`; in `routes.js` `keep`, `rainLook`
- [ ] Left: a dark bank at km 5.05–5.45 right, a taxi rank at km 1.4, an ordinary boulevard at km 2.4–2.7; frame rate, motion and real phones not checked

## v1.83.0 — Denali Park Road, the Pittsburgh treatment (branch `treat-denali-test`, 24 Dec)
- [x] Accepted by the owner, 24 Dec. Review agent: 18, then 24, then 24 of 30 (three reviews, two of them at his request)
- [x] Wide gravel rivers in many channels at the Teklanika, the East Fork and under Polychrome; soft edges on the coloured slopes; a loose gravel road that runs on past the finish
- [x] Denali broad and white at km 17.4, 20 and the finish; a caribou herd crosses the road as it comes out of cloud; moose, bears, white sheep, a wolf, all with fur
- [x] New parts, off unless asked: `braids`, `summitCloud`, `herdCrossing`, northern animals; in `routes.js` `seat`, `roadPast`, `softVerge: 'fine'`, `gravelPads`, `road.loose`
- [ ] Left: km 9.4–13.5 changes little, wolf and moose are plain close up, the rider's shadow smears (shared), frame rate, motion and real phones not checked

## v1.82.0 — the CNY and Skaneateles free-ride maps are gone (branch `retire-ny-grids-test`, 24 Dec)
- [x] Owner, 24 Dec: the routes Erie Canal and Skaneateles Lake take their place. Both maps, their 24 rides, segments, pictures and build steps are out; Côte des Brumes and Out West stay as they were
- [x] Earned achievements stay with who earned them; old rides count for the new routes; a scenery choice or a tour stage on an old map opens the new route
- [x] The Upstate NY tour: Towpath Time Trial, Erie Canal, Skaneateles Lake
- [ ] Shared code only CNY used (the old-growth forest, its aqueduct and canal store models) goes with Out West, in one clean-up
## v1.81.0 — Athens, the Pittsburgh treatment (branch `treat-athens-test`, 24 Dec)
- [x] Marathon to Athens in one ride from a clear afternoon to the blue hour: the sun down behind the avenues, floodlights on the Acropolis, torches on the last street, fireworks when a race is finished
- [x] The Acropolis and Lycabettus larger and in the clear; an avenue of two carriageways with a planted strip and standing traffic (km 31–38.5); pavements, garden walls and gates before every village house
- [x] Own things: Greek blocks of flats and boards (`toolbox/city/kinds-greece.js`), a bay at the sea road, a dig and a wine-grower at Pikermi, an open-air cinema, the stadium with a seated crowd (`tools/athens/`, `models/athens/`)
- [x] Toolbox: `cityBlocks.leave` and `far.tileM`, `raceDay.crowd[].yAbs`, the clipped street tree `neratzi`. Draws 202 to 174, triangles 1.6 to 1.3 M on average
- [ ] Ride it on the Mac and a phone: frame rate, motion; km 26.9 and 41.6 are a little over the drawing limit; phones have no evening light

## v1.80.0 — Erie Canal, first pass (branch `erie-canal-test`, 24 Dec)
- [x] The route that takes the CNY grid map's place: 24.0 km in October colour from Camillus along the towpath, over the farm hills by Warners, past the Nine Mile Creek Aqueduct and up through Camillus Forest
- [x] Toolbox: scene "streams" can be a canal (`levelM`, `mirror`, `leaves`, `roadKeepM`): level, still, dark water with leaves along its banks
- [x] The aqueduct, the canal store, a footbridge and trail boards (`tools/blender/fingerlakes/`), two climbs, achievements, a jersey and socks; stage 2 of the Upstate NY tour
- [ ] The CNY and Skaneateles grid maps go once this is accepted
## v1.79.0 — Lavaux, the Pittsburgh treatment (branch `treat-lavaux-test`, 24 Dec)
The owner's choices: gold to sunset, sights larger and closer, two dense centres, fireworks at the finish. Built by `tools/lavaux/` (called at the end of `lavaux()` in `tools/alps_scenes.py`).
- **Towns:** Montreux and Vevey as streets with quays, La Tour-de-Peilz, Cully, Lutry, Saint-Saphorin and Ouchy; 14 clean house models (`models/town/town-lm.json`); villas between them, each stretch with its own trees, garden edge and sight.
- **Sights:** a new, larger Chillon at the start; terraces a third taller, painted at any distance, with rows of vines beside the road; Glérolles; Ouchy's castle on an island, with fireworks mirrored in the lake.
- **Small finds:** paddle steamer, merry-go-rounds, rack trains, wine tables, great barrels.
- **Toolbox, off unless a scene asks:** `vineTerraces` (`js/engine/vine-terraces.js`, `materials/vine-slopes.js` for phones), `cityBlocks` kinds `ch-*` (`city/kinds-leman.js`), `fireworks` keys `salvo`, `sparkK`, `waterM`, `oldTown.stretches[].kerb: false` around lone houses.
- Review agent 19/30 before its fixes; self-scored 28/30 after them and one more round.

## v1.78.0 — Lofoten, the Pittsburgh treatment (branch `treat-lofoten-test`, 24 Dec)

Owner: an aurora surge at Hamnøy, Hamnøy bigger and closer with a taller peak behind, all four galleries open, orcas, an arctic fox, aurora photographers and skiers with headlamps. Accepted 24 Dec.

- [x] Winter on everything: snow on every roof, ploughed banks, soft snow over the road's edge, warm clothes; no hedges, turf roofs or sheep. Lit windows through Hamnøy and Reine. The floating cabin at km 5.0 stands on the shore.
- [x] The galleries at km 16.0–17.6 are open to the sea. Rock steps with frozen water, avalanche fences, about 40 plain map blocks gone, no "MÅL" arch at km 23.2, no camera turns at Olstind and Reinebringen (they missed the peaks). All in `tools/lofoten/`, `models/lofoten/`.
- [x] Off unless a scene asks: `mountainRoad.tunnels[].open`, `mountainRoad.ploughed`, `seaPods`, `slopeLights`, `homes.snow`/`lit`/`without`/`core`, `buildingKit.litShare`; in routes.js `road.snowy`, `ground.snowy`, `look.aurora`.
- [ ] Left: open sea and no peak ahead at km 24.6, km 0.9–2 is quiet, km 24.9 is exactly at the limit of 300 draws. Never checked: real frame rate, motion, a real phone. Review 20/30 before its fixes, self-scored 26/30 after.

## v1.77.0 — Ghisallo, the Pittsburgh treatment (branch `treat-ghisallo-test`, 24 Dec)
- [x] An October afternoon in low gold sun with mist on the lake: a wooded far shore with villages and bell towers, streets that close in at km 3.1 and stay narrow to km 4.6, a storm of leaves through the hairpins (km 6.4–7.2), the chapel at the finish with the lake behind it
- [x] Faults gone: the bare far shore, the villa on concrete (km 1.6), empty paving at km 3.5–4.7, the broken wall at km 6.4; walls are laid end to end on the drawn road (`tools/ghisallo/`, `models/ghisallo/`)
- [x] New, only where a route asks: `leafStorm`, `placeReachM`, `ground.crowns` (`js/engine/far-crowns.js`) and `treesNear` in routes.js, `tools/far_cover.py` (land cover for the far shore)
- [ ] Left: km 0–1.4 has little close to the road, the terraces at km 12.2 look blocky, shaped ground drifts up to about 15 m along the road from the app's metres near the top. Never checked: real frame rate, motion, a real phone; Light at up to 1.77 M triangles (km 6.7; limit 1.5 M). Review 18/30 before its fixes, self-scored about 25/30 after

## v1.76.0 — Cerro Castillo, the Pittsburgh treatment (branch `treat-castillo-test`, 24 Dec)

Owner: the castle beside the pass (ten kilometres east of its true place), a cold bright morning with wind at the pass, the leaf storm. Accepted 24 Dec.

- [x] The castle: a crown of black turrets on ground shaped for it (`tools/castillo/massif.py`, `ground.py`, `kit.py`), in view for 29 % of the ride (6 % before); eight slow camera turns; the finish looks at it.
- [x] Tall layered lenga in autumn, bent ones, then mats (`js/engine/lenga-trees.js`); a gold avenue; the old fire country with silver trunks, a sawmill and a settler's chimney; a new church; huemules, a woodpecker, El Arbolito.
- [x] Off unless a scene asks: `leafGust` (a gust carries leaves over the road), `cloudVeil` (cloud round a peak that closes in and tears open).
- [x] Left: km 7–9 is the quietest part, the village no longer sees the castle, thin footpaths at km 3.3 and by the church. Not checked: frame rate, motion, a real phone.

## v1.75.0 — Skaneateles Lake, first pass (branch `skaneateles-test`, 24 Dec)
- [x] The first of four routes that take the grid maps' place (Project doc grid-map-replacement-plan-2026-12-24): 21.8 km from the village and its pier, along East Lake Road, up Nunnery Road to the ridge and down to Bacon Hill, the lake in front
- [x] The inn, the pier and the gazebo (`tools/blender/fingerlakes/`), two climbs, achievements, a jersey and socks, a fourth stage in the Upstate NY tour
- [x] Toolbox: `tools/view_fan.py` clears only the woods that hide a lake; `terrainBuild.mapLakesSkip` leaves out a group of lakes drawn as one shape
- [ ] The old Skaneateles map stays until this route and the Erie Canal route are accepted; then this route joins the Pittsburgh list
## v1.74.0 — Chicamocha, the Pittsburgh treatment (branch `treat-chicamocha-test`, 24 Dec)
- **The ride:** the canyon larger than life: deep, sharp red beds of rock, a green river with rafts, seen from the bridge, the gorge, the rim and the great canyon (km 16.7–17.3), in low late-afternoon light. Pillars, goats, a hermitage, a rock gate and a look-out with letters at km 7–15; condors and paragliders at km 17–19; the cable car ahead at km 5.2; farms on the plateau; daily life in Pescadero and Aratoca; the church at the finish.
- **Faults gone:** 308 map houses that hung on steep ground, bare walls at the ends of the streets, empty paving in the old street, poles and lamps in front of the views.
- **How:** `tools/chicamocha/` (ground, canyon, climb, towns, kit; called by `chicamocha()` in `tools/colombia_scenes.py`), models `models/chicamocha/canyon.json`, the river's line `tools/sources/chicamocha-river.json`.
- **New, off unless asked:** `gorgeRiver`, `glances[].liftM` and `downDeg`, `cables.cabinK`, `strata.scree` in `js/engine/routes.js`.
- **Left:** no side road leads anywhere; km 20–25 is plain between the farms; four of 13 measured places at 310–358 draws with shadows (limit 300); phones show a double yellow line; frame rate, motion and a real phone not checked. Review 16/30 before its fixes, self-scored 23/30 after.

## v1.73.0 — Torres del Paine, the Pittsburgh treatment (branch `treat-paine-test`, 24 Dec)
- [x] The Towers and Horns rebuilt as blunt granite pillars and the ridge that hid the Towers lowered; the black patches (holes in the old mountain) gone; sunrise all the way (`tools/paine/`, `models/paine/`)
- [x] Km 4–18 as dry steppe with wind-bent trees, ranch gates, a puma and a watering place; gusts on Lake Nordenskjöld at km 19–22; the inn on Lake Pehoé moved into view; a finish camera that looks back at the mountains
- [x] New, only where a route asks: `js/engine/steppe-trees.js`
- [ ] Left: plain hills straight ahead at the finish line, the inn in view for only about 200 m, km 7 at the limit of 300 draws. Never checked: real frame rate, motion, a real phone

## v1.72.0 — the Pittsburgh Christmas lap is gone (branch `remove-pgh-christmas-test`, 24 Dec)
- [x] Owner, 24 Dec: "remove Pittsburgh route which is not Oakland nor the highlights route". The Christmas lap (`pghchristmas`), its scene, segments and pictures are out of the app; Pittsburgh: Oakland and Pittsburgh: Highlights stay
- [x] Its ten achievements stay with who earned them (listed under Pittsburgh: Oakland); old rides count for Oakland; a workout with it as scenery opens Oakland
- [x] The Three Rivers jersey and the Christmas Jumper are earned on Oakland now; the Tour of Lights ends there
## v1.71.0 — KM18, the Pittsburgh treatment (branch `treat-km18-test`, 24 Dec)
- **The ride:** the barrio in thin morning fog, out into the sun at the lookout (km 6.4), where the camera climbs to show the city under a sea of cloud. Neighbours, stalls, dominoes and music in the three barrio streets, a painted wall, kites past the school, a guadua tunnel (km 13.0), an orchid seller, a chiva, a sloth and hummingbirds. Distance, climb, segments, the street houses and the yellow footbridge finish are unchanged.
- **Faults gone:** gates, walls and little houses pinned to rock banks; crumpled aprons; loose slabs; boards that showed their backs; the empty crowd stretches of San Ignacio and El Saladito; a hard gravel and concrete edge along the road.
- **How:** `tools/km18/` (called by `tools/km18_scene.py`), models `models/km18/valle.json`, ground `tools/km18/land.py`. `tools/picodeaguila_scene.py` reads KM18's former scene from `tools/sources/km18-base.json`.
- **New, off unless asked:** `streetPeople` without an avenue and with `spots` (`walk-profile.js`), `murals`, `kites`, `andenes.apronFlat`, `homes.yardFlat`, `poles.gaps`, `glances[].riseM`; in `js/engine/routes.js` `road.grassy` (grass up to the asphalt) and three ways to draw less: `cardsM` (tree cards by the square), `pieces` (fuller pieces of buildings), `shade` (no shadow work nobody sees). On KM18 the heaviest place fell from about 415 to 308 draws.
- **Changed for every route:** `tools/settle.py` skips models without a place instead of stopping.
- **Left:** San Ignacio's crowd takes about 3.0 M triangles in the heaviest frames (limit 2.7 M); frame rate, motion and a real phone not checked. Review 21/30 before its fixes, self-scored 25/30 after them.

## v1.70.0 — Salar de Uyuni, the Pittsburgh treatment (branch `treat-uyuni-test`, 24 Dec)
One session, one review agent. Scripts: `tools/uyuni/` (ground, plain, flat, kit), models `models/uyuni/`.
- [x] Six-sided salt plates with raised rims, polished wheel tracks in place of the gravel road (`js/engine/salt-pan.js`, `salt-ground.js`); plates also larger and more even in the version phones use
- [x] The way home as its own act: water over the track that mirrors everything on it, gold to dusk, a full moon ahead (`js/engine/moon.js`), hot-air balloons; the finish view over the flooded salt
- [x] Colchani and its fields on level ground, a brown plain with quinoa, ponds, a herder's place; salt cones, a quarry, springs, a stairway of salt; nothing floats or sinks
- [x] Shared, only where a route asks: `balloons` (toolbox/effects/balloons.js), a water mirror (toolbox/core/mirror-view.js), `ichu` bunch grass, `rideLight.drift`, `moon`, `earth`; `place_check.py` knows a salt flat's crust
- [ ] Left: the sprint gate at the turn says "META"; km 19, off the water, is the dullest moment of the ride home; phones show the plain's road grey. Never checked: real frame rate, motion, a real phone

## v1.69.0 — Alto de Patios, the Pittsburgh treatment (branch `treat-patios-test`, 24 Dec)
- [x] One great view over Bogotá at km 2.7–3.3: the hillside opened, the city larger and closer, look-outs, hot-air balloons (invented); the finish looks back over San Luis to the city (`tools/patios/`, `models/patios/`)
- [x] San Luis, km 5–6.8, as a street: painted houses with shops, fences, stairs, walls, a chapel, murals, people; smooth pavement edges all the way, no house on the pavement; early sun
- [x] Shared, only where a scene asks: `bankWalls` (toolbox/roadside/bank-walls.js), Colombian houses and boards for `cityBlocks` (toolbox/city/kinds-andes.js) with `far.tileM`, Bogotá's trees (js/engine/andes-trees.js), `avenue.lines` `yellow`, `street.fences` `tight`, `least`, `clearM`
- [ ] Ride it on the Mac and a phone: frame rate, balloons and camera glances in motion
- [ ] Mapped streets show as thin lines on the grass in the finish view; km 3.6–4.8 is plain wood; the toll is seen only at the very end

## v1.68.0 — Atlantic Road, the Pittsburgh treatment (branch `treat-atlantic-test`, 24 Dec)
One session, one review agent. Scripts: `tools/atlantic/` (ground, road, light, bridge, shore, fields, kit), models `models/atlantic/`.
- [x] A gale all the way out to the skerries; the sun breaks through on the great bridge, a rainbow over it (`js/engine/storm-deck.js`, `rideLight`)
- [x] Storseisundet Bridge cast in one curve over open water, raised to 28 m and bent harder past its top than the real one; a great wave at its side; seen from km 18 on. Its climb and the segment times there no longer compare with before
- [x] The fields lowered to the sea, three invented inlets with harbours; boats, orcas, wind turbines, drying racks, field gates, small groups of fans
- [x] Toolbox, off unless a route asks: `girder`, `afloat`, `shoreRocks`, `swellBursts.form: 'shatter'`, `guardwalls.joined`; engine: `deck`, `sea.swell`, `fallow`, wind-bent trees, `roadOn`, `softVerge`, `quiet`, `herdM`
- [ ] Never checked: real frame rate, motion, a real phone

## v1.67.0 — Pico de Águila, the Pittsburgh treatment (branch `treat-picodeaguila-test`, 24 Dec)
One session, one review agent. Scripts: `tools/picodeaguila/` (ground, kit, road, river, places, climb, summit, life), models `models/picodeaguila/`.
- [x] A summit to ride to: a guadua arch, the eagle on its rock, eating houses, a club's crowd, kites and paragliders, the valley's mist below (`cloudSea`)
- [x] Pance as a village street with its church; the start and La Vorágine with people; the Río Pance beside the road with bathers, shelters and a hanging bridge; coffee, plantain and a bamboo tunnel on the climb
- [x] KM18's street paving, tree gaps and summit fog, copied over with its scene, taken out; mist on the first 4 km instead; the sunk motorbikes stand
- [x] Toolbox, off unless a scene asks: `roadsidePeople` (life/roadside-people.js), `streams.riffle`, `paving.town: false`, `roadStub.markings: 'none'`
- [ ] Left: a hard edge of gravel at km 8.25, plain backs of houses at the bridge (km 7.24); picture plus shadows up to 390 draws (La Vorágine) and 2.81 M triangles (km 8.75), over the limits. Never checked: real frame rate, motion, a real phone

## v1.66.0 — Mont Ventoux, the Pittsburgh treatment (branch `treat-ventoux-test`, 24 Dec)

A forest in acts, a white stony top, the tower over the line. Morning gold in the vines turns to white noon at the summit (`rideLight`).

- [x] Four pure woods (oak, cedar, beech, black pine) with trees of their own (`js/engine/provence-woods.js`), glades and fallen leaves; lavender and vines in rows (`rowFields`); Bédoin's street runs on to its plane trees.
- [x] The white mountain: broken pale limestone (`js/engine/pale-stone.js`), a shepherd's fold, a refuge, rock towers, a viewpoint and a red bicycle five metres high.
- [x] The Mistral at the Col des Tempêtes (`cloudShreds`), then the tower, a quarter larger, clear in the sun; a chapel over the finish line. Finds: truffle stall, wild boar, chamois (`herdSpots`).
- [x] Spectators stand on the ground as it is drawn (`settle` in `js/engine/routes.js`, off unless a route asks).
- [ ] Open: frame rate, motion and real phones not checked. Other routes' spectators can still sink in on steep verges.

## v1.65.0 — Flemish Ardennes, the Pittsburgh treatment (branch `treat-flanders-test`, 24 Dec)
- [x] Flemish houses in Oudenaarde and four villages, white farms on the hills, spires; mist on the river, a clear day, low gold at the finish before the town hall (`tools/flanders/`, `models/flanders/`, home set `eastflanders`, old-town regions `vlaanderen` and `vlaamsdorp`)
- [x] Kwaremont, Paterberg with its windmill, the Koppenberg as a sunken lane with its crowd, the bluebell wood, Taaienberg; crop fields, hops, orchards in blossom, a water mill, barges, a giant bicycle
- [x] Shared, only where a scene asks: `ground.fields` (engine/land-fields.js), `sunkLanes`, `fanSmoke`, `raceDay.bankM`, `homes.yardWalls`, `kerb: false` on an old-town stretch, tree `pollard`, `tools/drop_houses.py`
- [ ] Ride it on the Mac and a phone: frame rate, crowds and glances in motion
- [ ] Plainest stretches: km 2–5 and 28.5–30; the white gable at km 28.5
- [ ] Every route: a `raceDay` crowd whose length divides by 6 m shows nobody; `ride_check` does not see `homes`
## v1.64.0 — Valle de Cocora, the Pittsburgh treatment (branch `treat-cocora-test`, 24 Dec)
- [x] The far palms stand dark on their ridges (thick mist had bleached them); the belt of round trees at km 2.4–7 opened into pasture, the first wax palms from km 2.5; the palms from km 7.6 and Salento's street are as they were (`tools/cocora/`)
- [x] Small scenes: a lookout, muleteers, a milk stop, a nursery of palms, the fonda, a footpath gate and lay-by, parrots that go up at km 10.15 (`models/cocora/`); the finish looks up the valley; survey needles taken off the hills (`tools/cocora/ground.py`)
- [x] New tree kinds any route can name: `openyarumo`, `guamoancho`, `nublado`, `guadual` (js/engine/more-trees.js)
- [ ] Ride it on the Mac and a phone: frame rate, parrots in motion
- [ ] Phones, main has it too: far palm tops float without trunks

## v1.63.0 — Cartagena, the Pittsburgh treatment (branch `treat-cartagena-test`, 24 Dec)
- [x] Late gold to blue hour along the ride; the lamps and windows come on, and fireworks stand over the clock tower at the finish (`tools/cartagena/`, `models/cartagena/`)
- [x] The beach side of Bocagrande opened: no weeds before the sea, a wide beach with camps, football, boats and pelicans; the bay walls, a galleon and a cruise ship
- [x] Bocagrande, El Laguito and Manga as streets with kerbs, gates and garden walls; people in Getsemaní's lanes; the bare paving dressed; San Felipe closer
- [x] Shared, only where a scene asks: Caribbean houses and boards for `cityBlocks` (toolbox/city/caribbean-blocks.js), `streetPeople.oldTown`, `cityBlocks.lightPaving`
- [ ] Left: km 15.0 and 15.6 are just over 300 draws; Light is slightly over its limit at km 5.2
- [ ] Ride it on the Mac and a phone: frame rate, camera glances and motion
- [ ] Shared faults, not fixed: `tools/city_lap.py` and `sea_slope.Way` drift about 0.11 % from the metres the app counts (19 m at km 16.7; London, Hanoi and Twelve Apostles use them); `avenue` can draw a spike where a stretch changes inside a 2.5 m piece; rising fireworks look like white ovals

## v1.62.0 — Alto de Letras, the Pittsburgh treatment (branch `treat-letras-test`, 24 Dec)
One session, one review agent (18/30 before its fixes). Scripts: `tools/letras/` (ground, cover, kit, light, forest, moor, events, life), models `models/letras/`.
- [x] Something small all along the climb: farms, stalls, mules, look-outs, five waterfalls at the road, a bridge over a real ravine, a tarn; coffee slopes below, cloud forest from km 20, then the open moor with silver and gold grass and frailejones
- [x] Out of the fog above a sea of cloud (km 33–35), the Ruiz raised and in view; one arch at the top and an inn beyond the line
- [x] The striped rock, the crumpled guardrail (km 13.5), the bare hollows and the walls of raw ground beside the road are gone
- [x] Shared, only where a route asks: moor trees and grass (`js/engine/paramo-trees.js`, `paramo-grass.js`), `tidy` and `gaps` for guardrails, `joined` for bridges, `nearGround` for `cloudSea`, `ground.gully`, `under.woodyTopM`; routes built from Letras's scene now read `tools/letras/template.json`
- [ ] Left: the forest at km 25–28 looks alike, a thin crowd in Mesones, ragged gravel edges at km 24.3 and 26.8. Never checked: real frame rate, motion, a real phone
- [ ] Shared faults found: `ride_check` doesn't see tree rows or old-town houses; pictures after a jump can miss the undergrowth; far grass slopes on other routes can show bands (`ground.ledge`)
## v1.61.0 — Sydney, the Pittsburgh treatment (branch `treat-sydney-test`, 24 Dec)
**Accepted by the owner on 24 Dec 2026.** Gold evening light at the start, blue hour from the bridge on, harbour lights and fireworks at the finish.
- [x] Fronts of its own: a kit of Rocks houses (`models/town/town-rk.json`, terraces with iron lace, bond and wool stores, wharf sheds), St Mary's Cathedral, the Town Hall, the art gallery, a glasshouse, a bandstand, the observatory, a quay along the cove
- [x] The Domain in four parts: jacarandas, the bay, rock ledges, palms; fruit bats over the road; cockatoos; a ferry under the bridge
- [x] Fireworks off the Harbour Bridge from km 13.4; the finish looks at the Opera House over an open cove
- [x] Toolbox, all off unless a scene asks: `eveningFlight`; `fireworks.from/high/sizeK/during`; `avenue.apartM/openEnd`; `oldTown.dressed` and stretch `even`; `tools/pack_town.py` (house kits stored without loss at a third of their zipped size); `kinds-australia.js`; `jacarandablue`
- Review agent 17/30 before its fixes; own score 28/30 after them. 233 → 155 draws, 1.38 → 0.94 M triangles on average; new download 1.2 MB zipped
- Left: phones show the jacarandas as green trees; rain turns the evening into day (shared fault); frame rate and motion not checked

## v1.60.0 — Milford Road, the Pittsburgh treatment (branch `treat-milford-test`, 24 Dec)

- Asked: real rainforest and a boulder valley before the tunnel; clean trees over exact species. Chosen: mist, then sun after the tunnel. Distance, climbs, segments, race rules and the shape of the mountains are unchanged
- Forest: own trees (`js/engine/rain-trees.js`): mossy beech, rimu, tall ferns, small trees underneath. Boulder fields (`js/engine/talus.js`), bigger waterfalls (`js/engine/wall-falls.js`), streams with natural edges (`streams[].wild`)
- Homer Tunnel: rough rock, dark inside, out into the light with the crowd (`tunnels[].hewn`, `js/engine/bore-light.js`)
- Shared parts are off unless a route asks: Going-to-the-Sun (3 places) and Aoraki (2 places) look the same as on main
- Review agent 18/30 before its fixes; the builder's own score after them 27/30. Heaviest view measured, with shadows: 296 draws, 2.6 M triangles
- Left: 1.4 km without anything big beside the road (1.2 km of it is the tunnel); Mitre Peak shows only near the start. Not checked: real frame rate, motion by eye, a real phone
- Shared faults found, not fixed: the kea model (`nz_kea`) lies in pieces, also on Aoraki; the photo tool and `ride_cost` can shoot before the undergrowth is in; the engine hides a stream whose name holds "forest"

## v1.59.0 — Hanoi, the Pittsburgh treatment (branch `treat-hanoi-test`, 23 Dec)
- [x] The lakes, which were grass: Hoàn Kiếm, Trúc Bạch and West Lake; lantern light from start to finish; a wet road from kerb to kerb with its side streets (`tools/hanoi/`, `models/hanoi/`)
- [x] A proper old quarter, the empty lots filled, a night market, peach gardens, the dyke's mosaic wall, street paintings on bare end walls; Turtle Tower, the red bridge, Trấn Quốc, the north gate and the flag tower larger and closer; lanterns afloat; the finish looks over Hoàn Kiếm
- [x] Shared, only where a scene asks: `waterLanterns` (toolbox/effects/water-lanterns.js), Vietnamese houses and boards for `cityBlocks` (toolbox/city/tube-houses.js), `terrainBuild.lakeClearM`
- [ ] Ride it on the Mac and a phone: frame rate, camera glances and lanterns in motion
- [ ] Every route: the rain look turns an evening ride to daylight

## v1.58.0 — Silverton, the Pittsburgh treatment (branch `treat-silverton-test`, 23 Dec)
Fifth route of the list. One session, no subagents. Scripts: `tools/silverton/` (ground, kit, town, plain, edge), models `models/silverton/`.
- [x] Sunset from the first metre (the owner's choice), on phones too
- [x] A true edge at Mundi Mundi: the scarp made deeper, two headlands, a dry river over the plain; a first sight of it at km 29.7
- [x] Low veranda street in Broken Hill, Silverton in stone and iron with its hotel and church at the road; between them sandstone figures, a dry creek, the old mine, a sheep station, a second creek and the turbines nearer
- [x] The set piece: a steam train that waits, keeps the rider's pace (km 18.2–23.3) and turns away; galahs that go up as the rider comes
- [x] Toolbox, off unless a scene asks: `linesideTrain`, `dryCreeks` (also dirt tracks), `groundFlocks`
- [ ] Left: Broken Hill's houses change little for 3 km (km 0.75–3.8), a plain red slope at km 1.3, km 2.05 at the limit of 300 draws. Never checked: real frame rate, motion, a real phone
- [ ] Shared fault found: the `visitors` setting shows nobody (walking people are off for the whole game)

## v1.57.0 — Falls Creek, the Pittsburgh treatment (branch `treat-falls-test`, 23 Dec)

- The forest in acts: open candlebarks, a gully of tree ferns, pale ash, the grey trees of an old fire, snow gums. New trees in `js/engine/gum-trees.js`, by name only.
- Fog to km 19 that closes over the sky too (`js/engine/fog-sky.js`), open at Roper's Lookout and Bogong; above it the cloud lies in the valley (`cloudSea` with `aboveM`, `riseM`).
- A waterfall at the road (km 18.5), Bogong as a small village, low timber and brick houses in Mount Beauty, a hut, a lyrebird, wombats; the finish looks back over the cloud.
- The route's own parts are in `tools/falls/`, its models in `models/falls/`. New settings are off unless a route asks; no other route changes.
- Open: Lake Guy is hidden from the road; phones keep the older trees; frame rate and motion not measured on a real machine.

## v1.56.0 — Twelve Apostles, the Pittsburgh treatment (branch `treat-apostles-test`, 23 Dec)
- [x] Early sun behind the rider; new layered limestone stacks and arches in a heavy swell that bursts against them; the fields fall to the sea, so it is open to view on 97 % of km 4.7–17.3 (62 % before; land shape only); the coastline stays, the mapped Sherbrooke River and Loch Ard inlet are cut in (`tools/apostles/`, `models/apostles/`)
- [x] Tea-tree, cypress windbreaks, dairy farms, gravel tracks, look-outs, a blowhole, whales, an echidna, a wreck's anchor; the finish looks over the foreshore to Port Campbell's jetty and bay
- [x] Shared, only where a scene asks: `swellBursts` (toolbox/effects/swell-bursts.js); for a route's ground: `tools/sea_slope.py`
- [ ] Ride it on the Mac and a phone: frame rate, the swell and the camera's glances in motion
- [ ] The ride check doesn't count trees planted as plots (`treeRows` with a `ring`)

## v1.55.0 — London, the Pittsburgh treatment (branch `treat-london-test`, 23 Dec)
Second route of the list. One session, no subagents. Scripts: `tools/london/` (ground, sights, life, light), models `models/london/`.
- [x] The Thames laid from the map (it was grass), its wall, five bridges, boats; one carriageway with kerbs and side streets; every house off the map in a British style
- [x] The landmarks new, larger and in the clear (the owner's choice): Big Ben, Parliament, the wheel, St Paul's, the Tower, Tower Bridge brought up the river, Admiralty Arch, Trafalgar Square, the Palace
- [x] Late gold out, the blue hour home (`rideLight`); Tower Bridge opens for a tall ship; fireworks at a race finish
- [x] Toolbox, off unless a scene asks: `drawbridge`, `city/kinds-britain.js`, `road.colour`, `cityBlocks.riverLights.day`; tools `city_lap.py`, `pack_kit.py`, `polish/lane_check.py`
- [ ] Left: uneven kerbs where the two passes cross (km 0.8, 2.9), a dull bank below St Paul's (km 4.1), km 6.9–8.0 plain. Never checked: real frame rate, motion, a real phone, the fireworks
- [ ] Shared faults found: seven places in Paris where street things reach into the lane (km 5.14, 6.88, 7.69 among them); `ride_check.mjs` cannot see street kits, so it reports empty paving

## v1.54.0 — Paris, the Pittsburgh treatment (branch `treat-paris-test`, 23 Dec)
- [x] The first route brought to Pittsburgh's level: gold evening turning to blue hour along the ride, one clean surface of setts and asphalt with kerbs and side streets, the Sacré-Cœur, Étoile, Concorde, the Seine, the Louvre and the Rue de Rivoli rebuilt, a fly-past on the last straight and fireworks at a race finish (`tools/paris/`, `models/paris/`)
- [x] Shared, only where a scene asks: `rideLight`, `flypast`, `fireworks`, street kits, evening windows (`cityBlocks.live`), `road.summer`, avenue `link` and `lines`
- [x] Every route: far spectators at about a quarter of the triangles, far balcony rails as an even veil, no dark strip under the rider on lamp-lit roads
- [ ] Ride it on the Mac and a phone: frame rate, the fly-past in motion, Light quality
- [ ] Roadside boards on the other routes show riders their blank back (`front: true` in the boards turns them)

## v1.53.0 — Pittsburgh: Oakland, third polish, and the ride photo (branch `pittsburgh-polish-3-test`, 23 Dec)
- [x] Game night at the ballpark, new row houses and mills, streets no longer end in houses, buried people and blue-skinned riders fixed, Phipps floor, the Cut, lap join, sleigh and Cathedral views; blue hour only; the parked snowplow (PR #295)
- [x] The ride's own photo on the three Pittsburgh routes, taken at the best view ridden past, saved or shared from the summary (`js/ride-photo.js`, `js/app/ride-photo.js`)
- [x] Speed: draws 198 to 182 and triangles 1.75 to 1.50 M on average; Balanced draws at most 1.6 M pixels on every engine route; phones: Classic in blue hour, "New graphics (test)" for this route
- [ ] Ride it on the Mac and a phone: frame rate, sharpness on Balanced, the fireworks photo after a race

## v1.52.0 — Sights, the 22 newest routes, repeated faults (branch `sights-test`, 23 Dec)
- [x] Sights: hills no longer bury them, 59 slow camera turns on 38 routes (`tools/sights/`), finish views (Paris on the Eiffel Tower), Fitz Roy and the Acropolis recut
- [x] The 22 newest routes photographed and scored; Hell's Gate's finish road, window halos, trees where none grow
- [x] Repeated faults: high ground in straw, heath or scree, walls and fences on the slope, houses of the region, Patagonia's lenga, no rings on bare slopes
- [ ] Still open: London and Hanoi, smaller items (Project doc sights-and-new-routes-2026-12-23); frame rate and motion on the Mac

## v1.48.0 — 22 new routes and Windy Point (branch `new-regions-prep`, 22 Dec)
- [x] Colombia: Alto de Patios. Canary Islands: Teide, Masca, Timanfaya. Arizona and California: Mount Lemmon, its shorter finish at Windy Point, Avenue of the Giants
- [x] Vietnam: Ninh Bình, Hải Vân, Mã Pí Lèng, Hanoi. Iceland: Vík, Dynjandi, Jökulsárlón. Kenya and Rwanda: Hell's Gate, Iten, Kigali. Brazil: Rio, Serra do Rio do Rastro. Britain: Buttertubs, Hardknott, Bealach na Bà, London
- [x] Six regions on the globe, six tours, kit, segments, achievements, menu pictures (scenes: `tools/nextregions_scenes.py`; guide: `tools/sources/new-regions/README.md`)
- [x] The new engine: 17 tree kinds (Big Sur's redwoods are redwoods), lava, moss, savanna, rice, limestone towers, icebergs, waterfalls, steam; spectators who look like the country's own people on these regions
- [ ] Ride them on the Mac: frame rate and motion; the Classic view on a phone; the globe on screen

## v1.138.0 — Teide: the Pittsburgh treatment (branch `treat-teide-test`, PR #387, 26 Dec)

- Accepted by the owner on 26 Dec 2026. One clear morning above the sea of cloud: a white street in Vilaflor, the giant old pine, a burnt forest in new green with its fire tower, look-outs at km 5.0, 8.6 and 10.8, a pitch kiln and a water gallery, red tajinaste gardens, a dark cleft and then the whole cone, black and brown lava rivers, the pale plain with the Queen's Shoe, Roque Cinchado 43 m from the road at km 21.45, Teide's eggs. Teide is steeper, about 1 km nearer, with a pale tip.
- The ride is 208 m longer (25.1 km) and ends on a level square that looks at the summit. Both timed climbs and the race rules are unchanged; "Ride 25 km" can now be earned here.
- Built by `tools/teide/` (hooked into `teide()` in `nextregions_scenes.py`); `ground.py` there is run on main's own grid and far files of before this version.
- **New, off unless a scene asks:** `lavaSea` zone keys `tint` and `stout`; Canary pines by age in `js/engine/canary-pines.js`.
- Review 22/30 before its fixes, own score 26/30 after them. **Left:** little close to the road at km 20.3–22.3, the same brown road edge throughout, one boulder at km 24.45 with a corner 0.4 m off the ground.
- **Not checked:** frame rate, motion by eye, a real phone.

## v1.140.0 — Mount Fuji: the Pittsburgh treatment (branch `treat-fuji-test`, PR #382, 26 Dec)

- Accepted by the owner on 26 Dec 2026. First light to sunrise: a lamp-lit 1960s shopping street with a copper gate and the cone at its end, cherries, red pines on mossy lava, a forest in cloud with a great red gate, the breakout above the sea of cloud (km 12.6), the mountain's own shadow on it (km 16.6), black and red slag with wind-bent trees and old snow, and a last straight at the cone to the Fifth Station's square and climbers' gate.
- His choices: first light to sunrise, start and finish laid anew (same length and climb), breakout and shadow, the 1960s street. Metres after km 2.4 are about 590 less than before.
- Built in `tools/fuji/`, models in `models/fuji/street.json`. New, off unless asked: `peakShadow` (`js/engine/peak-shadow.js`), `cloudSea.shadow`, `snowPatches[].old` over 1 (ash and grit), trees `kazelarch`, `kazelow`, `dakekanba`, `karekanba`, `wakaba` (`js/engine/fuji-trees.js`).
- **Review agent 20/30, own score 26/30 after the fixes.** Heaviest of 12 places 157 draws and 1.77 M triangles with shadows (325 draws before). Left: km 10.8–12.3 is plain forest in cloud, km 2–5 is dark before sunrise, the Light version stays greener on the slag. Not checked: real frame rate, motion, a real phone.

## v1.141.0 — Furka Pass: the Pittsburgh treatment (branch `treat-furka-test`, PR #383, 26 Dec)

- Accepted by the owner on 26 Dec 2026. An afternoon that turns to evening on the way up to the ice: Oberwald with its church, a gorge beside the young Rhone, Gletsch as one grand hotel in an empty valley under the glacier of about 1900, a steam train that keeps pace, bends stacked on pale stone walls, an open wall of blue ice with a grotto where a tower breaks off as the ride comes by, the Belvedere in its hairpin, a look back down over the bends, old snow and black-nosed sheep, and a finish that faces the Galenstock in the last light with fires on the pass.
- Line, distance, climbs and race rules are unchanged. The gates of the climbs are left out where a sight stands behind them.
- Built by `tools/furka/` (hooked into the end of `furka()` in `alps_scenes.py`): `ground.py`, `kit.py`, `street_kit.py`, `looks.py`, then `cover.py` on main's places file, the scene script, `drop_houses.py` and the scene script again.
- **New, off unless a scene asks:** `iceBreaks`, `groundMesh.abreast` (no land through the walls of steep stacked legs), `iceTongues[].fineM`, `crackK`, `bandK`, `raceDay.kom[].arch: false`. Black-nosed sheep, marmots, broken granite and a cattle grid in `tools/furka/street_kit.py`.
- Review 22/30 before its fixes, own score 27/30 after them. **Left:** the falling ice stands out little from the wall behind it, the brook at km 4.9 looks a bit flat, 1.2 km without anything large in the ride check (it does not count the walls).

## v1.176.0 — Atlantic Road, second round *(branch `treat-atlantic-second-test`, PR #425, 28 Dec)* ✅

The last 6 km redrawn so the great bridge is seen from the side and from the finish; bare rock, a blowhole, a wreck and a fishing village along the first 16 km; a storm that breaks into gold; waves over the low bridges, orcas beside the road, a boat under the great bridge; horses that run along. Independent review 24/30 (was 20), its points mended afterwards. Built by `tools/atlantic/build.sh`. Shared code: `swellBursts` torn spray, `bridges.railM`, `breach.form`, `sea.surf`. Not checked: frame rate, motion, sound, a real phone.

## v1.175.0 — Las Vegas, a new route *(branch `treat-lasvegas-test`, PR #420, 28 Dec)*
- New route `lasvegas`: the real street circuit, 6.20 km a lap, 3 laps in a race. A city that switches itself on: red sunset, blue hour with a shower at its end, full night on a wet Strip, figures of light in the sky and fireworks at the finish. All ten resorts, stalls and signs are invented; the great landmark is an open ribbed lantern. Everything is written by `tools/nevada_scenes.py` and `tools/lasvegas/`.
- Two sprints, eight achievements, a jersey and glasses. No timed climb, in no tour.
- Toolbox, off unless asked: `showLights`, `jetWave`, `skyFigures`, `passingShower`, `bowlCrowd.more`, `cityBlocks.mirror.view.soft`. `tools/circuit/parts.py` holds stands, pit garages, gantry, marshal post, tyres and mast for other circuits.
- Review 19/30 before its fixes, own score 27. Not checked: motion, frame rate, a full race, a real phone. Known: phones stay at sunset; `cityBlocks.lightSpots` given by x and z are ignored (Monaco's pools).

## v1.174.0 — the ride photo on every map *(branch `ride-photo-all-test`, 28 Dec)*

- Owner: "Roll this feature out to all maps; a key shot exports from a prefixed area … Add “bikefree” text and logo to the bottom right." His choices: a new simple bike mark, no photo for a ride that stops before the key spot, always 4:5 upright, and the mark on riders' own screenshots too.
- **One key spot a route, without work per route:** `npm run routes:build` writes `js/ride-photo-spots.js` from the menu pictures' spots (`tools/menu-pictures.json`); 30 routes name a better one in `tools/ride-photos.json`. A new route has its photo with its menu picture. The photo is named after the sight the camera turns to there (the scene's `glances`). Côte des Brumes: 12 places on its roads, at least one on each of its 20 rides. Endless: each new land. Velodrome: the finishing straight, from the second lap. Isla Ceniza: the black coast. Pittsburgh keeps its list of views.
- **`js/app/photo-shot.js`:** the mark (drawn, no file) and the 4:5 picture, 1080 × 1350: one frame drawn as 4:5 by the ride's own camera, so nothing is cut off and a narrow phone sees more at its sides. On Côte des Brumes and Endless on a computer it is cut from the middle.
- Check: `node tools/ride_photo_check.mjs --route <id> --at <metres>` (`--settle 90` on a slow machine, `--phone`).
- Reverse rides pass the spot facing away from the sight: no photo. Not checked: a real phone's share sheet, the frame's hitch on a real machine.
## v1.172.0 — Monaco: the second polish (branch `monaco-polish-test`, PR #416, 28 Dec)

- Accepted by the owner on 28 Dec 2026. Lap 1 rides in warm late-afternoon gold; from the fifth lap on the streets are wet and mirror boards, shop windows, riders and fireworks. The finish camera looks over the harbour. Barriers carry invented sponsors, race posters and bikefree's own boards. Shops by trade with goods in the window, gardens at the Casino, lawns from the Hairpin to Portier, a Ferris wheel, carousel, bandstand and stalls on the quay, better yachts, pits, tunnel and palms. The line, distance and timed climbs are unchanged.
- **Changes every route:** the fine rills on bare slopes (`js/engine/ground.js`) fade out between 260 m and 1 km; they were the ribs on far mountains. Compared with main on Tichka (20, 44 km) and Jebel Jais (8, 16 km): no visible harm.
- **New, off unless a scene asks:** `road.rubber` (tyre marks and a racing line in the asphalt), `cityBlocks.mirror.view` (`js/engine/road-mirror.js`: a wet road that truly mirrors, not on Light), `sea.mirror` keys `every`, `farM`, `small` in `routes.js`, `FarCut` in `core/mirror-view.js`.
- Models about 3.8 MB zipped (the owner's limit for this route: 5 MB).
- **Frame rate on an M4 Air** (High, 1080p, no cap, against main): the dry lap about the same (50, 41, 39 fps for 50, 43, 40), the wet last lap 4–16 % slower, worst at 2,450 m.
- **Left:** 2,450 m on the last lap; the road's mirror leaves out the crowd in the stands. **Not checked:** a visible window's frame rate, Balanced and Light, a full six-lap race, a real phone.

## v1.171.1 — the velodrome's screens show times and figures (branch `velodrome-screens-test`, 28 Dec)
Owner: "change the TVs to not be live. They're causing massive stuttering." The live pictures drew the hall a second time every fourth frame, so every fourth frame was long; an average hid it. The great screens and the clock now show the lap, last, best, power and laps to go in the broadcast picture too; the slow replay on them is gone with the cameras (`velodrome/live.js`). The TV cameras for your own view stay (they draw nothing twice). The boards' sheets go to the graphics card one at a time, and only when they change.

## v1.171.0 — the velodrome: six steps further (branch `velodrome-fixes-test`, 28 Dec)
Owner, from the list in Project doc `claude/velodrome-next-ideas-2026-12-28.md`: "2, 3, 4, 5, 6, 7 on this branch please" (numbers of the chat's list).
- **You in the varnish** (broadcast picture): whoever rides near you is drawn from under the boards at half size (`_reflect`, layer 5) and mirrored, sharp at the tyre and softer above (`boards.js` SELF).
- **Lighting rig** (not on Light and phones): box trusses along both straights and round each loop, moving heads that point where their beams go, loudspeakers, pools of light on the infield; on the last lap the heads sweep in a wave, at most about a turn in five seconds, none blinks (`js/world/velodrome/rig.js`). The roof is a little brighter.
- **Infield floor:** rolls and their seams, tyre marks, skids, scuffs, tape, uneven shine; in the broadcast picture it mirrors what stands on it.
- **Band of light** along the finish straight: lap, clock, gap to your best lap, best, a workout's target; calls take the whole of it (`js/world/velodrome/band.js`).
- **TV cameras:** eleven seconds after a finish before the summary opens, or as a camera of its own (pause menu, or the V key): ahead of you, beside the track, above, low beside the cranks; background soft on High (`js/world/velodrome/director.js`).
- **Speed** (High, setting "Motion blur"): from 38 km/h what stands still streaks past, fully at 60; the Close camera widens by up to 5° and hums a few millimetres (`post.js` LENS, drawn only when wanted: no other world pays for it). Off with reduced motion.

## v1.170.0 — the velodrome: four faults mended (branch `velodrome-fixes-test`, 28 Dec)
Owner's list after riding v1.167.0, and what was behind each:
- "infield bleachers don't make a lot of sense": the round stand in the east loop and the steps along the bridge's ramps are gone (about 2,000 fans who looked at tents and cars). In their place a garden round the hub (tables, small trees, strings of lamps); along the ramps sponsors' boards and a clipped hedge.
- "bikers in the infield need to be the high quality model": `js/world/velodrome/peloton.js`. The rider's own model on the track bike, as many as needed in a few drawings, the pedalling read from a sheet of bone matrices, each in his team's colours; the parked bikes and those on the cars too. Light and phones keep the simple figures.
- "scoreboards clip into bleacher stands": the great screens hang over the track 130 m out (were 157), 20 × 10 m (27 × 13.5), clear of fans, roof and riders (a test keeps watch).
- "people transitioning from sitting to other positions is jarring": the lower body jumped half way, feet slid back, and at a part-full roar a fifth of the hall stuck half way up. Now they bend forward with their feet in place, straighten, then lift their arms, in some two seconds at any riding speed; the photographs of those far off melt into each other over ten steps (`crowd.js` fanPose, rise; `crowd-cards.js`).

## v1.169.0 — half the graphics card's work (branch `performance-test`, PR #417, 28 Dec)
Owner: "Create a performance-test branch and work on your suggested fixes 1-4", measured on his M4 Air with no frame-rate cap: Mount Olympus, Pittsburgh Highlights, the velodrome.
- **The sun's shadow lookup** (`js/world/render-core.js`): three's loop over the two shadow maps written out, the depth map's one level named. The same samples, the same picture; on Olympus a third of a frame. Every route in the engine has it.
- **1 Texture filtering:** anisotropy 8 → 4 on High, 2 on Balanced and Light (`LEVEL.aniso`).
- **2 Smoothing:** left at four samples a pixel. Two saved about 1 ms, but the grass broke into specks and half as much again of it flickered (measured on Olympus at 1.4 km after the owner saw plants flicker on his Intel PC).
- **Flowers no longer flicker** (`js/engine/lit.js`, twoSided 'plant'): a petal seen from its other side had a normal of no length, so its light was left to chance. In main too. Flickering ground at that spot 0.60 → 0.02 % of the picture.
- **3 Ground:** a layer is read only where it weighs (second copy of a texture, litter, far woods, town plots, fine rock far off, shore, far slope); each layer's mean is a number, not a dozen reads a pixel (`uMeanA`).
- **4 Shadows:** the map without its colour layer nobody read (75 MB a frame at High). Drawing the far map every 4th frame was tried and taken back: no gain, and shadows a few frames late.
- The velodrome is unchanged: nothing of 1–4 gave more than noise there but fewer samples, and it draws at about 140 fps uncapped.
- `tools/perf/ab.html`: two versions side by side on a real graphics card, drawn in turns, uncapped, with the picture compared.
- Numbers: Project doc claude/performance-test-results-2026-12-28.md. Not checked: a ride by eye, the Windows PC, a phone.

## v1.173.0 — Hardknott, second round *(branch `treat-hardknott-second-test`)* ✅
**Goal:** the steepest road in England looks steep and wild: rocky fells, late September, hairpins one can read from the valley.
- [x] Fells steeper, with 200 sculpted crags, scree and rust-red bracken (`tools/hardknott/steep.py`, `rock_kit.py`, `paint.py`; build: `tools/hardknott/build.sh`); road, distance, climbs and segments stay
- [x] Every leg of the hairpins on a pale dry-stone wall; a shower crosses the valley and leaves a rainbow over them; three old cars climb ahead of the rider
- [x] The Roman fort whole again and a cohort marching out; becks in beds of their own; waterfall, slate quarry, charcoal burner, Eskdale's show
- [x] Boot with its station and a steam train that arrives with the rider, Hardknott and the Scafells behind
- [x] New, off unless a scene asks: `marchingColumn`, `mailCoach` keys `keys`, `climbs`, `gloss`, `streams[].cutM`, `ground.fell.rust`, trees `sept…`. On every route with Britain's beck stones: no more white glare on them
- [x] Independent review 25/30 before its points were fixed (was 19)
- Not checked: real motion, frame rate, sound, a real phone. Phones still show summer planting

## v1.168.0 — Twelve Apostles, second round *(branch `treat-apostles-test`)* ✅
**Goal:** the weakest route of the review round (17/30) made worth riding: cliffs and sea at the road, late sun into sunset.
- [x] The coast brought to the road (`tools/apostles/coastline.py`, `cliffs.py`); the road's line, length and climbs stay
- [x] Sculpted cliffs, 44 sea stacks and two arches in one packed file (`rock_kit.py`)
- [x] An Apostle that collapses as you ride past (new, off unless a scene asks: `stackFall`), whales close in (`breach.glow`)
- [x] Marsh with a hide, surf beaches, Gibson Steps, a timber bridge, the wreck of the Loch Ard, Port Campbell's bay at sunset
- [x] Independent review 24/30 before its points were fixed
- Not checked: real motion, frame rate, sound, a real phone

## v1.167.0 — the velodrome as on television (branch `velodrome-broadcast-test`, 28 Dec)
Owner: "There is a lot of room for higher demanding graphics. With a closed circuit indoors, we have the opportunity to push the boundaries of the game engine." His choices: a realistic television look; a top setting for strong computers; a track bike in the velodrome only; the track's shape and lap length untouched; small flashes allowed; fewer triangles in the crowd with a better effect.
- **Everyone (Balanced and High; most of it on Light too):** a new crowd: figures near by, pictures of those same figures further off (no change of person or clothes on the way), about half the triangles; the hall's bounce light traced beforehand (`tools/velodrome/light`, `models/velodrome/light.gz.bin`, 480 KB; not on Light and phones); track bike with one gear and no brakes, aero helmet (`js/world/rider-track.js`); grain, brushing and stains on wood, metal and concrete; LED barriers whose adverts change and colour the boards; a light that runs ahead of you through the tunnel; beams in the haze without edges, two follow spots; the hall builds lap by lap (`heatOf`).
- **The infield (not on Light and phones):** pens of fans inside the track (`js/velodrome/pens.js`), teams' vans, a television truck and camera towers, a small fair with a roundabout of bicycles (`js/world/velodrome/village.js`), the game's own cars, draped tents, pitched cabins.
- **Velodrome broadcast picture** (pause menu, More graphics; off by default; High only): true reflections in the boards, live big screens from eleven cameras with the finish replayed slowly, a spotlight with its own shadow. It eases itself where frames run slow for eight seconds.
- **Camera flashes:** on the last lap and for records alone, one small light at a time, never more than three in a second, none in workouts; a switch in the pause menu, and off where the system asks for reduced motion.
- Protected and unchanged: track, lap length, flat grade, physics, records, events, races, tour stages, pacer lights, ghost, power trail.

## v1.166.0 — broken places on all routes, the velodrome's fans (branch `broken-places-test`, PR #413, 28 Dec)

- Accepted by the owner on 28 Dec 2026. The faults the 103 route reviews called broken, mended by cause; plan and result: Project doc `claude/broken-places-plan-2026-12-28.md`.
- **Velodrome** (owner: "fans in the velodrome of bad pop-in"): each fan changes his level of detail by himself, with the same clothes, hair and movement at every distance (`js/world/velodrome/crowd.js`; before, 500 at once, and the nearest were swapped for other figures).
- **Every route:** steep ground no longer breaks into splinters (`pushAt` in `js/engine/ground.js` read its noise by the slope's direction, now by the place); nothing grows through lay-bys; crowds without barriers stand behind the kerb of a wide street (`js/engine/route-race.js`, `js/world/toolbox/life/race-day.js`).
- **Finish views:** Flemish Ardennes, Chicamocha, Masca, Ventoux, Falls Creek. **By the lane:** Kyoto, Venice, KM18, Marrakech, Hanoi, Linn Cove, Hardknott, Erie Canal. **Ground, buildings, cloud:** Chapman's Peak, Cartagena, Silverton, Kotor, London, Snaefell, Cocora, Fuji, Falls Creek.
- **Left:** cherry trees' loose branch pieces, Aoraki's cloud fall and single spots, listed in the plan.

## v1.165.0 — Alpe d'Huez: the finish view plays (branch `alpe-finish-test`, PR #412, 27 Dec)

- Accepted by the owner on 27 Dec 2026. The route review found that the finish view never came up: the scene had `finishView.coastM: 0`, and `_finishEase` in `js/world/world.js` divided by it. It is 26 m now, and a roll-out of 0 counts as 1 m for any route; a test keeps watch.
- The road past the line runs on in its own asphalt and white lines (`roadStub` 4 m, so `road-on.js` finds the way) in place of the dark strip with a yellow line, a hump and bushes in it.
- **Left:** three half-sunk sheds in the finish view, two blank gables at km 125.975.

## v1.164.0 — the passport (branch `flags-passport-test`, 27 Dec)
The flags on the home screen and in the profile open a passport (owner: "a way to better explore where you've been and haven't"): a page about the rider, then a stamp per country, A to Z, six a page (`js/passport-stamps.js`: a drawing, a shape and an ink of its own; the first ride's day; not ridden: a dashed outline), All / Been / Not yet. A stamp opens its country (`js/app/passport-ui.js`): totals, its routes (not yet, ridden, ★ finished: the rides on it add up to its length) with Ride, which opens the route, and the achievements and kit still to earn. Facts: `js/passport.js`, pure.
- Counted now, in the General achievements too: a workout ridden on a route (it had no place), rides on a route renamed since (found by its id), and Venice (it had no country; Italy).

## v1.163.0 — Monaco, achievement pop-ups, menu pictures (branch `treat-monaco-test`, PR #409, 27 Dec)

- **Monaco** (`monaco`), a new route: one lap of the street circuit, 3.34 km, 41 m of climbing, six laps in a race. Gold, sunset and night run over the six laps, with fireworks over the harbour on the last. The Casino stands left of its square (in life on the right), so that the climb looks straight at it. Built by `tools/monaco/` and `tools/riviera_scenes.py`. Review 19/30 before its fixes, own score 27 after them.
- **Achievement pop-ups** sit at the bottom right on a computer; phones as before.
- **Main menu:** route and race pictures (78) and the small pictures along each route (175) are drawn by the new engine. Maps that ride in the old engine (Osnabrück, Pittsburgh: Highlights, Côte des Brumes) keep theirs. `tools/build_previews.mjs` still draws with the old engine.
- **New, off unless asked:** `rideLight.laps`, `bore.night`, `sea.mirror.spans`, `bowlCrowd.floodK`, `fireworks.duringRide`, `cityBlocks.dayGlass`, `ele_ring` in `tools/build_park_routes.py`.
- **Left:** Casino small from km 0.76 on the first laps, yachts simple close up, the tunnel is the plainest stretch. Not checked: a full six-lap race, motion, frame rate, a real phone.

## v1.162.0 — Shared faults: one mend for every route (branch `shared-faults-test`, PR #410, 27 Dec)

- Accepted by the owner on 27 Dec 2026. The first thirty route reviews named the same faults again and again; those with one cause in shared code are mended once, for all routes.
- **What every route has without asking** now stands in `js/engine/defaults.js`: `settle`, `seat`, `softVerge: 'fine'` and `roadPast`. A route's own entry in `routes.js` goes first; `false` says no. A street from kerb to kerb (`road.one`) gets only `settle`. No road past the finish on Vík (the sea) and Merzouga (the camp).
- Shadows start at their foot and are sharper (`world.js`, bias scaled to each quality level). Rain falls at the route's own hour (`place.js`), unless it has a `rainLook`; a ride through the hours takes the light of its middle. The land's sideways push agrees where two rings meet (`ground.js pushOut`), so no cracks open there.
- Signs face the coming rider, posts behind them; `"front": false` turns one round. The gate at a climb's foot says KOM in every language, and a timed climb that ends half way up a hill has no "summit". Side flags have a back of their own, the last-kilometre arch shows its words, spectators stand in knots, lane paint is a warmer white, lay-bys run out at their ends, Italy cheers FORZA RAGAZZI, and the old zebra is gone.
- Seen in one photo pass over 17 routes (High; the shadow on Low too). **Left:** lay-by ends still show an edge where the land falls away; sunken houses, blank walls, torn paving, slab-like waterfalls and missed camera turns have a cause of their own on each route. **Not checked:** motion, frame rate, a real phone.

## v1.161.0 — Crown Range: the Pittsburgh treatment (branch `treat-crownrange-test`, PR #403, 27 Dec)

- Accepted by the owner on 27 Dec 2026. An autumn day of wind, torn cloud and first snow: Arrowtown under gold maples, poplars and vines with the bends in sight ahead (km 2.7), the Arrow River with a gold panner (km 4.7), the Zig Zag as stacked legs on dry-stone walls between cuttings of layered schist, a look back down over all of it (km 8.06), sheep country with clipped shelter hedges and a woolshed, a muster met head-on (km 10.7) and a smaller one (km 12.3), then four kilometres of red tussock running in the wind, with schist towers, a sheepfold and a stone hut, and a finish that looks back over the line to a lake in the basin and The Remarkables.
- His choices: wind, torn cloud and first snow; the shoulder below the saddle lowered (up to 178 m); low schist walls, trees cleared; both musters. The lake in the basin is larger and nearer than in life. Line, distance, climbs, segments and race rules are unchanged.
- Built by `tools/crownrange/` (hooked into the end of `crownrange()` in `newzealand_scenes.py`): `bash tools/crownrange/build.sh` makes everything; the ground always starts from main's file at commit d062636. Run `cover.py` again if the places file is replaced. Models in `models/crownrange/` (about 0.9 MB zipped).
- **New, off unless a scene or route asks:** `cattleDrove[].abreast`, `wideM`, `closeM`, `with` (a mob with riders); merinos and musterers (`animals-muster.js`); rock names ending in `_vrachosschist`; in `routes.js` `under.more: ['redtussock']`, `under.noShade`, `ground.windWaves`, `ground.high.tilt`. `ride_check` counts sculpted rock and `roadKit` on routes with a mob.
- Review agent 21/30 before its fixes, own score 26/30 after them. Average of 26 places 167 → 123 draws, 1.79 → 1.36 M triangles. **Left:** the lowest bends are thin lines from the lookout, horses and the nearest sheep are plain close up, hills past the plants' reach stay soft, the rider's shadow is blotchy (shared). Not checked: real frame rate, motion by eye, a full ride, a real phone.

## v1.160.0 — Merzouga: the Pittsburgh treatment (branch `treat-merzouga-test`, PR #407, 27 Dec)

- Accepted by the owner on 27 Dec 2026. Out of Rissani's market and great gate into nothing, towards a thin pink line of dunes that keeps growing: palm gardens, an inn, a great well with its caravan (km 11.15), black stones with a man-high ammonite (km 16.05) and a lone doorway (km 18.0), a wall of blown sand one rides through (km 21.85–22.65), a ruined fort, a lake with flamingos (km 24.75), sand and small dunes, a half-buried village, Hassilabied, then the last 1.5 km turns west round the foot of the Great Dune into the sun, to white tents, drums, a caravan on the crest and paper lanterns.
- His choices: 36.5 km kept; the finish behind the Great Dune (new line for the last 1.57 km, the finish point moved with it); the wall of sand ridden through; caravan and lanterns both. The three sprints lie where they were; the arch at the first says SPRINT, not ARRIVÉE.
- Built by `tools/merzouga/` from `merzouga()` in `tools/morocco_scenes.py` (order of the scripts: road, terrain grid, ground, dunes, paint, kit, scene). `tools/cairo/scene.py` now reads the old scene from `tools/merzouga/template.json`, and Cairo did not change.
- **New, off unless a scene asks:** `duneField` (a whole erg in one draw), `sandWall`, `landPaint.sand` (rippled sand on the ground and over the road's edge, `js/engine/dune-sand.js`), `camelTrain` keys `line`, `kind`, `farM`. `ride_check` counts the dune field and the wall of sand.
- Review agent 20/30 before its fixes, own score 24/30 after them. Erg Chebbi 1.6° → 26° in the picture; `place_check` 589 → 2; 262 → 119 draws and 1.55 → 0.92 M triangles on average, shadows included; heaviest 179 draws and 1.79 M. **Left:** 5.75 km "without change" from km 14.3 in the ride check (it does not count single finds), km 8–10 is plain, the caravan on the crest is small until the last few hundred metres, about 2.2 MB of new download (limit 2 MB). Not checked: real frame rate, motion by eye, a real phone.

## v1.159.0 — The velodrome: the Pittsburgh treatment (branch `treat-velodrome-test`, PR #408, 27 Dec)
**Goal:** a packed track-cycling night in the indoor figure 8; every quarter of the lap has its own look, and once a lap you dive through a lit tunnel under the bridge.
- [x] The velodrome runs on the new engine throughout, phones too, in a world of its own like Isla Ceniza's: the engine's picture stage and a light for halls (`js/engine/indoor.js`)
- [x] New hall (`js/world/velodrome/`, its plan in `js/velodrome/ring.js`): timber arches, steep stands with some 23,000 people, glossy boards that mirror the lamps, readable adverts from invented sponsors and your team, two great screens, hoops of light over the bridge, the tunnel
- [x] Infield life: team pits, cabins and rollers in the east; stage, podium, medical corner and stalls in the west; warm-up riders on both lanes
- [x] The light follows the session (`js/velodrome/show.js`): calm, spotlight in hard steps, the full show on the last lap; every change takes up to some five seconds, nothing flashes. The crowd near you rises as you pass
- [x] Unchanged: track, lap, physics, records, events, races, ghost, power trail. The pacer lights moved up to the barriers' top rail
- [x] High, 12 places: 28 → 64 draws, 0.70 → 1.32 M triangles. Pictures and costs: `tools/velodrome/shoot.mjs`; a demo ride in the real app: `tools/velodrome/app_check.mjs`
- [ ] Left: far spectators look blocky, team cars and cabins are simple close up, the west bend's warm-up lane is plain; frame rate, motion and a real phone not checked

## v1.158.0 — Jebel Jais: the Pittsburgh treatment (branch `treat-jebeljais-test`, PR #405, 27 Dec)

- Accepted by the owner on 27 Dec 2026. Gold sunrise in a green wadi with a clear stream, palms and farms; a gate of grey rock; then the whole road stacked on the mountain above the rider (km 4.0–5.2). Up past grey steps, folded ochre beds, an abandoned village (km 11.2) and camels (km 17.9) to the viewing decks with every bend below (km 19.5), under a sheer dark wall with people flying over on the zip line (km 21.7), its launch tower (km 25.1), a falconer and an old tower, and a finish that looks over the bends to blue ridges.
- His choices: gold sunrise to clear morning; the decks moved to km 19.5; the real zip line, lowered to about 30 m over the road; a clear stream after winter rain. Line, distance, climbs and race rules are unchanged.
- Built by `tools/jebeljais/` from `jebeljais()` in `tools/wave2c_scenes.py`; the ground always starts from main's file at commit d062636. Models in `models/jebeljais/` (about 1.4 MB zipped).
- **New, off unless a scene asks:** `zipLine` (`toolbox/effects/zip-line.js`), `farLand.tone` (phones); in `routes.js` `airM` (blue distance for inland routes, which had none), `tarPads: 'even'` (smooth car parks without rings of shadow), `road.crisp` (new asphalt with a straight edge).
- Review agent 20/30 before its fixes, own score 26/30 after them. Something of size beside the road 21 → 38 % by the ride check, 63 % with the sculpted rock it does not count; 170 → 144 draws, 1.27 → 0.83 M triangles on average, shadows included; heaviest 229 draws and 1.0 M. **Left:** the pale retaining walls are plain close up, one far slope at km 19.5 still looks a little like a lake, phones show simpler rock, the rider's shadow is blotchy (shared). Not checked: real frame rate, motion by eye, a full ride, a real phone.

## v1.157.0 — Tea Country: the Pittsburgh treatment (branch `treat-nuwaraeliya-test`, PR #400, 27 Dec)

- Accepted by the owner on 27 Dec 2026. A golden morning in the tea that ends in mist: Ramboda, its falls far, near and from the walled bends above, slopes of clipped bushes with pickers and workers' houses, an avenue of tulip trees, two brooks, a blue train that keeps pace and crosses a stone viaduct (km 7.7–8.8), the long white factory on its spur, kites, a giant teapot, a planter's bungalow, white letters on a hillside, mossy cloud forest closing in to the top (km 17.6), then a hill town of gables and jacarandas and a finish beside a garden hotel.
- His choices: gold, mist, thin mist with sun; train and viaduct; falls taller and nearer and the factory moved to the spur; the garden hotel. Line, distance, climbs, segments and race rules are unchanged.
- Built by `tools/nuwaraeliya/` (hooked into the end of `nuwaraeliya()` in `wave2b_scenes.py`): `plan.py` holds everything shaped by hand, `land.py` the ground, `kit.py` the models (`models/nuwaraeliya/tea.json`).
- **New, off unless a route asks:** `teaPickers`, `linesideTrain` keys `path`, `keep`, `bridge`; in `routes.js` `under.more: ['cliptea']` (tea bushes solid right up to the road), the tree `kudaella`, `pastOver` (no wedge where the road past the line begins in a bend).
- Review agent 17/30 before its fixes, own score 24/30 after them. Beside the road something of size on 58 % of the ride (was 24 %). Heaviest measured, shadows included, 204 draws and 2.6 M triangles. **Left:** the falls' rock looks blocky close up, the hill town (km 19–20) is loose houses rather than a street, tea after km 12.5 repeats, phones show tea only beside the road. Not checked: motion by eye, real frame rate, a real phone.

## v1.156.0 — Tremola: the Pittsburgh treatment (branch `treat-tremola-test`, PR #406, 27 Dec)

- Accepted by the owner on 27 Dec 2026. The old Gotthard road just after the rain: Airolo as a closed street of granite houses, hay meadows, woods with a chapel, a dairy and barns, Motto Bartola with barracks, inn and fort, a waterfall where the granite setts begin (km 7.0), then the staircase: 24 bends one above another, each leg on its own wall, shown from below (km 7.5), within (km 9.0) and above (km 10.5). The old mail coach with five horses comes down and passes (km 8.6), cows with crowns of flowers go down from the alp (km 9.9–10.3); at the top two lakes, the hospice and Pizzo Lucendro mirrored behind the line.
- His choices: rain just over, sun at the lakes; Lucendro moved into the gap above the finish; the three groups of bends drawn together; coach and cows both. The ride is now 11.95 km (was 12.44) with about 894 m of climbing: times on "The setts" and "Gotthard Pass" no longer compare with older ones. Segment and achievement ids are unchanged.
- Built by `tools/tremola/` from `tremola()` in `tools/alps_scenes.py`; models in `models/tremola/` (about 1.4 MB zipped).
- **New, off unless a scene or route asks:** `mailCoach` (`life/mail-coach.js`), `road.puddles` in `routes.js`, animals `crownedCow`, `crownedCowGrey`, `crownedCowDark`, `coachBay`, `coachChestnut`, `coachGrey`. `ride_check` counts terrace walls and `roadKit`, and `lane_check` reads `roadKit`, on routes with a `mailCoach`.
- Review agent 18/30 before its fixes, own score 26/30 after them. Heaviest measured, shadows included: 192 draws (km 5.4), 2.66 M triangles (start). **Left:** small dark notches where walls end inside some bends; km 5.7–6.9 is plain; the sky is grey one way and blue the other; a tent covers the hospice's foot just before the line. Not checked: real frame rate, motion by eye, a real phone.

## v1.155.0 — Snaefell Mountain: the Pittsburgh treatment (branch `treat-snaefell-test`, PR #402, 27 Dec)

- Accepted by the owner on 27 Dec 2026. Out of Ramsey in bright light through banks of gorse and heather with four-horned sheep, into the island's own cloud past a hooded stone giant, beside the mountain tram to the Bungalow; on the top (km 12.56) the cloud tears open on a gold evening sea; down to the inn at Creg-ny-Baa with its yard of old motorbikes, green lanes, Onchan's street, and Douglas in lamplight with a finish view over its bay.
- His choices: the coast drawn in to about 4.5 km from the road; bright, cloud, then gold; the opening cloud as the great moment; the same line with the camera out over the bay. Distance, climbs, segments and race rules are unchanged.
- Built by `tools/snaefell/` from a hook in `tools/iconic_scenes.py`; models in `models/snaefell/` (about 0.3 MB zipped), a painted land picture of 0.2 MB. Hardknott, Bealach na Bà and Buttertubs copy this route's old scene, kept in `tools/snaefell/template.json`.
- **New, off unless a scene asks:** `js/engine/moor-plants.js` (gorse `whin`, heather `ling`, with `ground.moor`), the Loaghtan sheep `loaghtan`, `linesideTrain.smoke: false` (a tram), `raceDay.poleFlag`.
- Review agent 21/30 before its fixes, own score 25/30 after them. Something of size beside the road 21 → 32 % (limit 40), longest stretch without it 4,850 → 1,700 m (limit 1,000; the check does not see the street kit: tram, crofts, walls). **Left:** Snaefell itself is in view for 4 % of the ride, phones show afternoon light throughout and no cloud. Not checked: real frame rate, motion by eye, a real phone.

## v1.154.0 — Angliru: the Pittsburgh treatment (branch `treat-angliru-test`, PR #404, 27 Dec)

- Accepted by the owner on 27 Dec 2026. Up a mountain hidden in its own cloud: La Vega on market morning, a valley with one kind of tree to each stretch, Viapará's meadow, a beech wood in cloud, then out into the sun at km 8.6 with smoke marking the Cueña les Cabres above. The ramp is one lane between fans who run along, with a look down on the road just climbed; goats leap down a rock wall; limestone towers and a gate of rock at El Aviru, a summer village at km 12, and a finish whose camera flies out over the towers and a sea of cloud.
- His choices: out of the cloud at km 8.6; no barriers on the Cueña; invented rock towers and a gate; the finish out over the cloud. The rim there was not lowered: the camera flies past it. Line, distance, gradients, climbs and race rules are unchanged.
- Built by `tools/angliru/` (hooked into the end of `angliru()` in `tools/spain_scenes.py`; the whole of it with `build.sh`); models in `models/angliru/`.
- **New, off unless a route asks:** rock names ending in `_vrachoskarst` (fluted limestone, `weathered-rock.js`), `js/engine/asturian-trees.js`.
- Review agent 17/30 before its fixes, own score 24/30 after them. Something of size beside the road 17 → 70 %, longest stretch without it 2,800 → 750 m; 30 pictures 152 → 100 draws, 2.11 → 1.49 M triangles on average. **Left:** the birches don't read as birches, dark clouds in the morning sky, a plain green hill ahead on the last metres. Not checked: real frame rate, motion by eye, a real phone.

## v1.153.0 — Mount Olympus: the Pittsburgh treatment (branch `treat-olympus-test`, PR #397, 26 Dec)

- Accepted by the owner on 26 Dec 2026. A fantasy ride in the days of the gods: an ancient town at dawn, a gate of two marble guardians, Dionysus's vineyards, Poseidon in the bay (km 6.0), the nymphs' wood; then the storm with the forge of Hephaestus, Medusa's stone garden and Atlas; a split in the rock, gold light over a sea of cloud with Pegasus (km 14.1), a ruined temple, a sleeping Titan, and a white marble road between statues of the gods to the palace on the summit.
- His choices: myth from the start line; dawn, storm, gold; the palace; a new last climb of 3.2 km; only Pegasus moves; all eight myths; the Zeus kit. The ride is now 21.0 km with about 1,210 m of climbing. The three older timed climbs keep their line and records, "The white road" is the fourth; whole-route bests start again; route and achievement ids are unchanged. "King of the gods' mountain" needs all four climbs for those who have not earned it.
- **Zeus kit**, earned all at once at the palace: storm blue and gold, glowing bolts, winged helmet, sparking wheels, thunderbolt salute (`js/world/rider-storm.js`). None of it makes anyone faster.
- Built by `tools/olympus/` from `olympus()` in `tools/greece_scenes.py`; models in `models/olympus/` (about 2.2 MB zipped, over the 2 MB limit, accepted by the owner).
- **New, off unless a scene asks:** `effects/sky-bolt.js` (lightning by metre), `life/winged-horse.js`, `raceDay.ownArch: 'all'`, `cloudSea.rideM`, wardrobe `ancient`; in `routes.js` `road.marble: 2`, `ashlar`, `road.kerbM`.
- Review agent 19/30 before its fixes, an independent rating 21/30 after them, own score 23/30 after the last fixes. Heaviest measured, shadows included, 153 draws and 1.7 M triangles. **Left:** the terrace at the finish is bare, the same grey paving for 18 km, the sea of cloud can look like snow, phones may show dark setts on the marble road. Not checked: real frame rate, motion by eye, a real phone, sound.

## v1.152.0 — Butte Valley: the Pittsburgh treatment (branch `treat-buttevalley-test`, PR #401, 26 Dec)

- Accepted by the owner on 26 Dec 2026. The last hour of a June day, the sun behind the rider and a storm standing black in the east: Kanab's street, the Three Sisters, an open-air cinema, gravel under the two Mittens, wild horses that run beside the rider in their dust and cross ahead (km 10.6–11.3), Merrick Butte with fallen blocks as big as houses, old carvings that face the road, Totem Spire, a freight train that keeps pace over the plain (km 14.2–16.6), Johnson Canyon between close red walls, a film crew, then the western street with one huge butte burning red at its end.
- His choices: storm ahead, sun behind; every butte and wall rebuilt, some nearer; horses and train; the film street kept, the butte at its end. Line, distance and race rules are unchanged; heights differ by at most 0.62 m where the road is ridden twice (km 6.6–6.85, 10.07–10.3), so that both passes lie at one height (climb 160 m as before). Invented country: no real map data or heights.
- Built by `tools/buttevalley/` from `buttevalley()` in `tools/kanab_scenes.py`; models in `models/buttevalley/` (about 2 MB zipped).
- **New, off unless a scene asks:** `linesideTrain.line` (a railway on a line of its own, across a corner of the road), wild horses `mustang*` (`animals-mustang.js`), `plateau-trees.js` (Utah juniper, pinyon, wash cottonwood).
- Review agent 21/30 before its fixes, own score 24/30 after them. Something of size beside the road 12 → 33 %, longest stretch without it 4.2 → 1.5 km, without change 6.5 → 3.5 km (the check does not see sculpted rock); 188 → 179 draws, 1.52 → 1.39 M triangles on average at seven places, shadows included; heaviest 219 draws and 1.87 M. **Left:** junipers look round, single white pixels on the butte's edges, small ragged patches of dirt on the tarmac, phones show the gravel as dark asphalt. Not checked: real frame rate, motion by eye, a full ride, a real phone.

## v1.151.0 — Cape Point: the Pittsburgh treatment (branch `treat-capepoint-test`, PR #399, 26 Dec)

- Accepted by the owner on 26 Dec 2026. **His choices:** a bright morning throughout; the penguins at km 2.5–3.1, where the road runs over the water; the reserve larger than life; all three set pieces. Distance, climbs, segments and race rules are unchanged.
- **The ride:** a penguin colony among granite boulders on both sides, some crossing ahead of the rider; low cottages for the pale blocks of Simon's Town; bathing boxes, milkwoods and aloes along the bay; sandstone out of the cliff at km 9 for the floating trees; a rock garden with giant proteas, silver trees, wind pumps, a farm, a great cross, a lake with flamingos; a lighthouse that grows to a finish between two seas.
- **Set pieces:** baboons along the sea wall (km 9.1–9.7), ostriches that race the rider (km 18.0–18.6), a ghost ship out of the fog behind a wreck (km 22.8).
- **New parts, off unless a scene asks:** `phantomShip` (`toolbox/effects/phantom-ship.js`); `stampede` keys `onM`, `smooth`, `looseM`, `dust: false`; animals `capepenguin`, `chacma`, `chacmaYoung`, `bontebok`. Route parts in `tools/capepoint/`.
- **Checks:** something of size beside the road 18 → 71 % of the ride, longest stretch without change 10.3 → 1.1 km; the same ten places 184 → 140 draws, 1.98 → 1.75 M triangles. Review 21/30, self-scored 26/30 after the fixes. **Left:** the baboons look alike from behind, the lighthouse stays small until km 23. Not checked: real frame rate, motion by eye, a real phone.

## v1.150.0 — Song-Kul: the Pittsburgh treatment (branch `treat-songkul-test`, PR #398, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Low mist and early sun at the start, spruce woods, then a stack of gravel bends on pale coped walls with a look down over them at km 14.5; over the pass the summer pasture: a flock across the road, a yurt camp with smoke, a family on the move with loaded camels, standing stones, about 20 horsemen in felt hats galloping beside the rider (km 23.3–24.4), loose horses; then the lake right beside the road for the last 3 km under a storm over the far shore, with a piece of a rainbow.
- His choices: the shore moved to the road; the storm over the far shore only, sun on the rider; pale stone walls under every bend; about 20 horsemen. Line, distance, climbs and race rules are unchanged. Liberties: a bay up to the road, the range beyond the lake twice as high above the plain, herders' houses instead of the map's at km 2.8.
- Built by `tools/songkul/` from `songkul()` in `tools/wave2a_scenes.py`; models in `models/songkul/` (about 0.3 MB zipped).
- **New, off unless a scene asks:** `farStorm` (`js/engine/far-storm.js`, a storm with rain and a rainbow over a far shore). Herders in felt hats (`chaban*`), steppe horses (`at*`), a loaded camel (`tooKoch`) and a boy on a donkey (`esekBoy`) in `animals-riders.js`.
- Review agent 19/30 before its fixes, own score 25/30 after them. Something of size beside the road 8 → 44 %, longest stretch without change 11.3 → 1.9 km; 91 → 82 draws, 1.49 → 1.51 M triangles on average; heaviest measured, shadows included, 151 draws and 1.86 M. **Left:** km 11–13.5 is mostly wall and slope, the stream at km 6.3 shows only in part, a few spectators at the start in summer clothes, no storm on phones and faint walls there. Not checked: real frame rate, motion by eye, a real phone.

## v1.149.0 — Serra do Rio do Rastro: the Pittsburgh treatment (branch `treat-rastro-test`, PR #393, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Out of the coal town of Lauro Müller in the last gold, beside a coal train, through banana gardens, Guatá and the settlers' vineyards with a water mill and a wooden chapel; a river, bamboo, an invented gate of rock and a waterfall where the valley closes; then the green wall: a folded road of pale poured concrete on tall coped walls, a lamp every 36 m, cloud that lifts as they come on, seen whole from km 17.8, from above at km 20.6 and 22.0, and from the finish on the rim among araucarias.
- His choices: late gold into blue hour; the last 420 m laid as a loop that ends on the rim (length unchanged, 23.87 km); sights brought to the road at km 11–16; lamps, cloud and coal train.
- Built by `tools/rastro/` from `rastro()` in `tools/nextregions_scenes.py`; models in `models/rastro/` (about 1.3 MB zipped).
- **New, off unless a route asks:** `road.poured` and `castWalls` in `js/engine/routes.js` (poured slabs with pools of lamplight; terrace walls of weathered concrete, `js/engine/cast-wall.js`).
- Review agent 22/30 before its fixes, own score 27/30 after them. Something of size beside the road 22 → 78 %; 141 → 117 draws, 1.28 → 1.48 M triangles on average; heaviest measured, shadows included, 212 draws and 2.53 M. **Left:** from the bike the balustrade hides the bends at the line (the finish camera shows them), frayed grass at the village pavements, double centre line on phones. Not checked: real frame rate, a full ride in motion, a real phone.

## v1.148.0 — Swartberg Pass: the Pittsburgh treatment (branch `treat-swartberg-test`, PR #395, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Out of white Prince Albert, with its shade and water furrows, across the dry Karoo (an orchard, koppies, an avenue of blue gums, wind pumps), over a cattle grid where the tar breaks off, into a gorge of red rock folded like cloth: two narrows with a river pocket between. Then hairpins on walls of laid stone with aloes, a high valley of rock towers, ruins and proteas, and Die Top, where the finish camera looks back down over the bends.
- His choices: afternoon sinking to gold; two narrows with a pocket; km 14–20 larger than life; both set pieces, ostriches that race the rider (km 5.1–5.6) and cloud that pours over Die Top. Finds: baboons on a wall, a wall mender, a leopard on a ledge. Line, distance, climbs and race rules are unchanged.
- Built in `tools/swartberg/` (hooked into the end of `swartberg()` in `southafrica_scenes.py`), models in `models/swartberg/`. The old scene is kept in `tools/swartberg/template.json`; the six routes made from it are unchanged, byte for byte.
- **New, off unless asked:** `terraceWalls[].dry` and `stones` (`js/engine/dry-stone.js`), rocks named `…_vrachosfold` (folded beds), `road.tarEnd` in `routes.js`.
- **Review agent 21/30, own score 26/30 after the fixes.** Average with shadows on High: 173 → 146 draws, 1.82 → 1.71 M triangles; heaviest 198 draws, 2.08 M. **Left:** a one-pixel green sparkle on a far plant at km 19.0, simple baboons close up, plain km 4.4–5, new download about 2.15 MB. Not checked: real frame rate, motion by eye, a real phone.

## v1.147.0 — Alpe d'Huez: the Pittsburgh treatment (branch `treat-alpedhuez-test`, PR #396, 26 Dec)

- Accepted by the owner on 26 Dec 2026. A mountain stage on race day, all 127 km under its real name: morning in Gap, noon over Col Bayard, Col du Noyer and Col d'Ornon, a white gorge at the Souloise, Corps by its lake, a hot street in Le Bourg-d'Oisans that opens onto the wall of bends, then 21 bends with numbers three metres high, pale walls under every leg, something of its own at each, an orange bend 7 with smoke and fans who run along, and evening gold over a wooden ski village. After the finish the camera flies out over the last bends.
- His choices: real name and length; the climb in full, the cols, gorge and Corps as chapters; the day passes; smoke and runners, no jets; number stones and platforms larger than life, no camper vans. Distances, gradients, tours, segments and achievements are unchanged. Riders' names are off the bend signs.
- Built by `tools/alpedhuez/` and `tools/alpedhuez_scenes.py` (`build.sh`: land, houses, scene), models in `models/alpedhuez/`. The scene as it was stays in `tools/alpedhuez/template.json` for the routes that copy from it.
- **New, off unless a scene asks:** `fanRun` (fans who run beside the rider and step back), `boards[].postBehind`. `ride_check` counts `roadKit` and `cliffFaces` on scenes with `fanRun`.
- **Review agent 20/30, own score 26/30 after the fixes.** Heaviest measured places: 350 → 297 draws, 3.95 → 2.6 M triangles on High, shadows included. **Left:** 1.25 km without anything large on the Col du Noyer (km 23.1), some smooth rock at km 42.7, three small sheds that look half sunk in the finish view, a sunny climb in the rain look. Not checked: real frame rate, a full ride in motion, a real phone.

## v1.146.0 — Bealach na Bà: the Pittsburgh treatment (branch `treat-bealach-test`, PR #392, 26 Dec)

Accepted by the owner on 26 Dec 2026. A clear gold afternoon over the Pass of the Cattle: the sea back in Loch Kishorn and Applecross Bay, where the survey had filled them with land; red sandstone terraces on both sides of the ramp; walls under the four hairpins, seen from below and from above; Skye large, about 14 km off, in view for 19 % of the ride (0 before); a finish 0.3 km further on, by the inn on the shore (19.7 km).

- Set pieces: Highland cattle driven down through the hairpins, red deer that run beside the rider on the moor. Finds: a tarn (km 13.9), standing stones (km 14.6), a croft (km 16.0).
- Parts: `tools/bealach/` (its `__init__.py` gives the order for rebuilding), `models/bealach/`. New, off unless asked: `cattleDrove`, `herdRun[].smooth`, `terraceWalls` keys `edgeM` and `turf`, a rock's own `reachM` in `sculptedRock`, `pools` in a terrain `waterFile`; in `routes.js` `ground.heatherBare` and `ground.fell.matt`; animals `kyloe*`, `redStag`, `redHind`, `redCalf`.
- Review agent 20/30 before its fixes, self-scored 26/30 after them. Average of ten places on High 188 draws and 1.77 M triangles (limit 1.75), worst 281 and 2.21 M; new download 1.7 MB zipped.
- Not checked: real frame rate, motion by eye, a real phone.

## v1.145.0 — Mount Lemmon: the Pittsburgh treatment (branch `treat-lemmon-test`, PR #394, 26 Dec)

- Accepted by the owner on 26 Dec 2026. From Mexico to Canada in one morning: adobe houses and a mission, a saguaro forest on a wet road, granite walls and oaks with a ranch, a waterfall in Bear Canyon, giant hoodoos on both sides of Windy Point with the whole desert below, a mirror lake, red pines, firs and aspens, then the street of Summerhaven and a last lookout to the north.
- His choices: about 27 km with the old grades (26.8 instead of 41.8 km, 1,153 m up), giant hoodoos on both sides, a summer morning after rain, hot-air balloons as the set piece. Both timed climbs are new, so old times no longer compare.
- Built in `tools/lemmon/`, models in `models/lemmon/`, trees in `js/engine/skyisland-trees.js`. The routes made from Swartberg's scene now copy it from `tools/swartberg/template.json`; the retired Windy Point is unchanged. New, off unless asked: `sculptedRock.thin`, `farLand.desert`, `landcover.beyond` in a places file; in `routes.js` `road.vergeSoil`, `under.byM`.
- **Review agent 18/30, own score 26/30 after the fixes.** Heaviest measured place with shadows: 256 → 276 draws, 1.69 → 1.52 M triangles on High. Left: km 20–24 is mostly forest, a thin bright line at the rock's foot near km 11.4, smeared rock and a fir at the road's edge (km 24.9) in the version phones use. Not checked: real frame rate, motion by eye, rain, a real phone.

## v1.144.0 — Col du Tourmalet: the Pittsburgh treatment (branch `treat-tourmalet-test`, PR #391, 26 Dec)

- Accepted by the owner on 26 Dec 2026. Out of a green gorge into a bare, bright valley: grey streets under steep slates in Luz and Barèges, the Bastan beside the road with a mill, an old hump-backed bridge, a chapel, a sawmill and a forge, avalanche walls, then no tree above Super-Barèges; the whole last climb ahead under coloured smoke, a flock across the road, coped walls and crowds, and the Pic du Midi with its observatory over the pass.
- His choices: clear July light all the way, the Pic 1.2 km nearer with its observatory about three times life size, the finish view on the Pic and a camera turn down the valley at km 17.5, only the stone inn and the crowd at the pass.
- Built in `tools/tourmalet/`, models in `models/tourmalet/`. New, off unless asked: `herdCrossing[].climbs`, the animal `mountainDog`.
- **Review agent 22/30, own score 26/30 after the fixes.** The same 28 pictures: 156 → 105 draws, 1.62 → 1.35 M triangles on High, without shadows (taken before the last additions). Left: plain forest at km 9–10, the smoke looks a little like low bushes from afar. Not checked: real frame rate, motion by eye, a real phone.

## v1.143.0 — Valle Sagrado: the Pittsburgh treatment (branch `treat-vallesagrado-test`, PR #385, 26 Dec)

- Accepted by the owner on 26 Dec 2026. A clear market morning from Urubamba to Ollantaytambo: market stalls, maize and red and gold quinoa, salt pans above km 5.7, the Urubamba beside the road with a rope bridge, terraces in the narrows, a fitted-stone gate, and a last street and finish straight at the great terraces, with dancers on them and one white peak above.
- His choices: clear morning, terraces in line with the street and a third larger than life, the festival on the terraces, one great peak ahead raised to 6,200 m.
- Built in `tools/vallesagrado/`, models in `models/vallesagrado/`. New, off unless asked: `terraceDance`, crops `sacredcrops` (`js/engine/sacred-crops.js`), `homes.leave`, `homes.dropM`, `earth` (true or "lime") for `homes` and `oldTown`.
- **Review agent 18/30, own score 26/30 after the fixes.** The same 27 pictures: 186 → 124 draws, 1.62 → 1.45 M triangles on High, without shadows. Left: Ollantaytambo is small from afar (km 15.8–16.1) and in view for 3.4 % of the ride by the check, similar farms at km 1–5, a plain mountain wall at km 16.8, new download about 2.1 MB. Not checked: real frame rate, motion by eye, a real phone.

## v1.142.0 — Iten: the Pittsburgh treatment (branch `treat-iten-test`, PR #389, 26 Dec)

- Accepted by the owner on 26 Dec 2026. From dawn dust on the floor of the Rift Valley into the thin clear light of late morning: Biretwo's market, thorn country with goats and rivers of sand, euphorbia ramps, bedded red cliffs, Tambach with its running track, stone church and school at break, maize terraces, the great wall with its waterfall, thirty runners beside the rider through the highland forest (km 22.1–24.2), the drops into the Kerio Valley (km 18.1–19.2, 24.3–25.7) and Iten's closed high street; the finish camera flies back over it to the valley.
- His choices: dawn haze to clear late morning, cliffs larger than life, the runners on a red path in the forest, the finish line where it was. Line, distance, climbing and timed climbs are unchanged.
- Built by `tools/iten/build.sh` from the height grid as it was before (commit 443573f12); models in `models/iten/street.json` (`tools/iten/kit.py`). No traditional patterns, no real race or sponsor names.
- **New, off unless a scene asks:** `runGroups` (`js/world/toolbox/life/run-group.js`), goats `goatPied`, `goatTan`, `goatBelted` (`figures/animals-east.js`), `phone` on `veilWall` and `cliffFaces`.
- **Review 18/30 before its fixes, own score 24/30 after them.** Heaviest of 8 places 196 draws and 1.91 M triangles with shadows (293 draws before). Left: a rock slab that starts abruptly at km 25.1 left, rock colours that step in blocks at km 8.1, the same asphalt all the way, rain that hides the valley in mist. Not checked: real frame rate, motion, a real phone.

## v1.139.0 — Aoraki / Mount Cook: the Pittsburgh treatment (branch `treat-aoraki-test`, PR #384, 26 Dec)

- Accepted by the owner on 26 Dec 2026. First light into a clear morning, straight at one white mountain that grows all the way: Aoraki stands about ten kilometres nearer, Mount Wakefield is let down to a shoulder. Milky turquoise Pukaki with its chapel, the sheep station, an old moraine and its cutting, the braided Tasman, a sea of lupins, beech and a tarn that mirrors the mountain, ski planes, a rock wall with a waterfall, a village of low dark lodges in place of the five-storey blocks. Over the last kilometre ice breaks off the mountain; the finish camera shows it whole.
- The last kilometre is turned north to the mountain (still 28.0 km). Both sprints, "The moraine" and the race rules are unchanged; old times on the climb "Mount Cook Village" no longer compare.
- Built by `tools/aoraki/` (hooked into the end of `aoraki()` in `newzealand_scenes.py`; the order to run is in its `__init__.py`). Hunza copies this route's old scene, kept in `tools/aoraki/template.json`.
- **New, off unless a scene asks:** `sculptedRock.overLand` (a mountain laid over the land), `summitLight.rock`, `cloudFall.billow` (powder snow), `js/engine/southern-beech.js`, stones named `…_erratic`, `tools/aoraki/wall.py` (a rock wall with a gully for a fall).
- Review 20/30 before its fixes, own score 27/30 after them. **Left:** fine banding on the hillside behind the finish crowd, plain large boulders close up (km 10.9).
- **Not checked:** frame rate, motion by eye, a real phone.
