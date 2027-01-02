# Route polish tools

One route, every check, in one command: `npm run qc:route -- <id>` (`tools/qc/route.py`).
The order of checks for a route session is in the Project's `claude/route-enhancement-playbook.md`, section 8; the table below says what each tool does.

**Start here (18 Dec 2026): numbers first, photos last.** For one route, in this order, seconds each:

| Command | What it says or does |
|---|---|
| `node tools/polish/people_light.mjs <id>:<m>,… [--out dir] [--max 1.08]` | Does the crowd light up as you reach it? The same people as cards and as 3D figures at the hand-off (12 m), on their own pixels; fails above 8 %. Before the shared light (`life/figures/person-light.js`) Tokyo jumped by up to 98 % |
| `node tools/polish/ride_up.mjs <id>:<m>,…` | Does anybody light up as you ride at them? Follows people from 20 m to 6 m as in a ride; fails above 15 % within three metres. Run it where the crowd is densest |
| `python3 tools/polish/built_in.py [ids]` | People or trees built into placed models near the road (they are pegs beside the game's own figures, and pop in). Must be none on a polished route |
| `node tools/polish/ride_check.mjs <ids…> [--brief]` | What a rider would miss: sights (size, clear air, how long), haze, coloured light, empty and unchanging stretches, bare paving, lone houses. The 16 polished routes went from 3.6 faults to 1.7 |
| `python3 tools/settle.py <id>` | Moves every placed model to the nearest level, free spot and keeps the moves beside the script. On Patagonia's first build 431 things to look at became 130 |
| `python3 tools/polish/place_check.py <id>` | What is still in the road, in the air, buried or in another |
| `python3 tools/polish/facts.py <id>` | What really stands at each metre |
| `python3 tools/polish/models.py <kit> out.jpg name…` | Pictures of models without a browser |
| `bash tools/polish/photos.sh <folder> <ids> both` | Nine photos a route, Balanced and Light, from GitHub: about five minutes. Once, at the end |
| `python3 tools/finish.py <id>` | A route's scenery from one line (climate, light, what differs): plants, stones, tufts, cut mountains, fine trees, hour of the day, snow, grey road |
| `node tools/polish/strip.mjs <id> out.jpg [--every 3000] [--at m@turn,…] [--q low]` | A whole route on one sheet, with its highest draws and triangles; one to two minutes |

To polish an old route this way: name its sights in its script, run the checks, fix what they say, photograph once.

The older score, below, counts things along the road and compares pictures with Côte des Brumes. It is good for budgets and before/after, and poor at ranking.

They answer three questions for the 54 fixed routes: how good is each one, what is wrong with it, and which fix helps the
most routes. Côte des Brumes is the quality bar (owner, 17 Dec 2026): 100 = as good as Côte des Brumes.

| Step | Command | What it does |
|---|---|---|
| 1 | `npm run polish:score` | What stands along every route: something to see, something new, landmarks, textured buildings, life. Picks nine photo spots a route (`spots.json`), which then stay put. Seconds. |
| 2 | change `photo-request.txt` on a branch and push | GitHub photographs every route at its spots and runs the look checks, on 18 machines, in about 20 minutes (`.github/workflows/route-photos.yml`). Unpack the run's artifacts into `tools/polish/out`. |
| 2b | `npm run polish:shoot -- dades siena` | The same for a few routes, here. `--checks-only` skips the photos. |
| 3 | `npm run polish:report -- --page tools/polish/out/page` | One score a route, the fixes sorted by how many routes each helps, and the page to look at and rate. |

**Before and after a polish pass:** `npm run polish:report -- --save before`, make the changes, photograph again, then
`npm run polish:report -- --compare before`. It fails when a route fell by more than 3 points or gained a kind of fault.

**The look checks** (`shoot.mjs`): plants on sheer cliffs or in the road, plants too tall for the roadside, raw strong colours,
placed buildings with air under a corner, models buried in the ground, the same building repeated in a row.

**Where a fix belongs** (`report.py`): *shared* when three or more countries have the fault, *country* when two or more routes of
one or two countries do, else *route*. Do shared ones first.

**What the numbers can't say:** whether a place is beautiful, or whether an empty desert is empty on purpose. The page asks a
person about the photos where the numbers are unsure or disagree. The photo measures are comparisons with Côte des Brumes'
photos, not truths; change their weights in `report.py` when the owner's ratings disagree with them. Photos are drawn without
a graphics card: no frame rates.
