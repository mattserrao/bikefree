# Route QC (20 Dec 2026)

One route, every check, in one command: `npm run qc:route -- <id> [<id> …] [--no-photos] [--clip] [--phone]`.
It writes `out/qc/<id>/summary.md`, one text file per check, and `strip.jpg` (a picture every kilometre). The plan and the
log of what each route needed are in the bikefree Project: `claude/route-qc-plan-2026-12-20.md`, `claude/route-qc-log.md`.

| Tool | What it does |
|---|---|
| `route.py` | Runs lint and course QC, placement, street things in the lane, the ride check, built-in people, houses, trees over the road, roofs, the photo strip (and clipping and phone memory when asked). |
| `../polish/lane_check.py` | Does anything of a street kit or a road kit stand in the ridden lane? `route.py` runs it with `--full` on routes that have `street` or `roadKit`. |
| `roof_check.py` | Can a rider see into a building? Rays come in from outside on 16 bearings and 6 slopes (35° down to 40° up). A ray that first meets the back of a face above the walls' top has found a gap: a slot between roof and wall, a ridge whose two slopes don't meet, an eave with no underside. `npm run qc:roofs -- <kit.json> [names] [--pic out.jpg]`. Over 0.4 % of rays is a fail. |
| `two_sided.py` | Gives a back to every face a rider can see from behind (an awning seen from below, a flag from behind, the inside of a roof through a slot). The game draws models one-sided, so without a back the sky shows through. The writers call it themselves (`town.pack`, `homelib` through it, `kitlib.export`). `npm run qc:backs -- <kit.json> [--dry]`. Rocks, plants, animals and vehicles are left out. |
| `view_model.py` | Pictures of one model at its three levels, from a rider's eye, without a browser. |
| `rays.c` | The ray caster (a bounding-volume tree). It is compiled on first use to `/tmp/qc_rays.so`. |

**What was wrong at Chicamocha (the owner's report):**
- The old-town houses' roofs sat 0.3 m above the walls with nothing between them. The same slot ran under the back slope, and the gables stopped short of it (`town.py eaves`).
- Every pitched roof in the home sets left a slit along the ridge, open to the sky when seen from a road above (`homelib.ridge`).
- Far roofs (L2) had no edge boards, so the slot between the two sheets showed.
- A fruit stand's awning had no underside.
