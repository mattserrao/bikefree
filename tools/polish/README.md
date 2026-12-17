# Route polish tools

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
