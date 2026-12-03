# Osnabrück — review

Preset: `city`. A lollipop lap from the owner's run (28.1 km, catalog `lapLoop` + `retrace`): Rubbenbruchsee loop (START·ZIEL at J1) → Westerberg → Heger Tor → Altstadt past the Dom → Schlossgarten → Hase-Ufer-Weg → Hauptbahnhof underpass → Schinkel → Felix Schoeller loop (J2) → the stick back.

Fixed spots, snapshotted on every pass: 0, 300, 1300, 2700, 5000, 5500, 6900, 7240, 7385, 7550, 7620, 7700, 7900, 8300, 9000, 9600, 9850, 10340, 10700, 13300, 15400, 16080 m out; 18000, 22000, 28050 back.

## Baseline (base commit 2f93c4a, generic city look)

| Spot | Problem | Measured | Confidence |
| --- | --- | --- | --- |
| all | US double-yellow paint, 7 m asphalt everywhere, flat-roofed US building kit, "BANK / TATTOO" signs | snapshots | high |
| 9.85–9.96 km | Hase ponds at path height: road flooded 0.47 m, buried | course QC FAIL | high |
| 0.00 / 28.10 km | lap turn at J1 buried 1.2 m | course QC FAIL | high |
| road meets | 278 near-route issues (no junction planning) | course QC | high |

## Wave 1 (packages A–F)

- A Altstadt heroes, B gates/Schloss/Katharinen, C event day + German road look + autumn, D lake/Westerberg/museums/Hase/Schoeller + QC fixes, E course QC strict clean, F North German buildings.
- Shared bug found and fixed: scene `kits` hung the at-once build (`city.js` wait → `yield {wait}`); `build_city.py` deck heights clamped below 150 m (`deckBaseM`); `build_routes.mjs` didn't copy `retrace` into the parks index.

## Independent review (d4a5a84) and wave 2 (packages G–K)

| Finding | Fix | Package |
| --- | --- | --- |
| Hase-Ufer-Weg broken (prisms, slab, trench, floating wedge) | path as ground (`groundBridges`), sandstone quay wall + railing, far wall where the bank stands high, banks re-graded | H |
| Draw calls 231–249 at 4500/5500/16080/18000 | city far cut (`cityLod`), hero far LODs hidden past 1.4 km (towers kept as skyline) → 108–157 | J |
| Altstadt setts with grass beside them | shoulder kept and paved (`road.shoulder`), setts wall to wall (`cityPaving`) | K |
| Street trees as hexagon boards | clumped crowns, muted autumn palette (`streetTrees`) | K |
| Alpine spruces and boulders | `vegetation.rocks: false`, Scots pine for spruce | K |
| Two arches at the start, finish stacked on the gantry | app arches dropped within 80 m of the event gantry | I |
| Russian-looking tricolour | German, Lower Saxony, Osnabrück and VfL flags (`eventDay.flags`) | I |
| Spectators in benches / shopfronts; sparse start and east loop | furniture, trees, eaves and water in the crowd's clear test, 0.9 m off facades; dense start/finish, crowd and marshals on the east loop | I |
| Menu said "Hilly" | lap loop measured by its lap; Forward/Reverse hidden on lap loops; lollipop-lap tests | J |
| Clipping 43 warn | overlapping OSM parts snapped, lamps off heroes and rails, tree gaps in hedges, life-rider NaN bug, lake shore height, junction surfaces under the road, quay wall clear of houses → 11 warn | G + coordinator |

## Final checks (see the PR for numbers)

- `qc --strict osnabrueck`: 0 fail, 0 warn (4 Hase quay-wall warnings accepted in `qcAccept`, with reasons).
- `qc:clipping osnabrueck`: 0 fail; remaining warnings: ground-over-street ≤ 0.22 m on lake paths and four 5–8 cm ones, one z-fight at 8.17 km.
- Guard: no visual change on any other route (CNY graph shots' −2 draw calls reproduce on unmodified main: environmental).
- `ui:phone` ok; `node --test` green.

## Open

- Card-impostor flags far off are single-colour squares; 2 of 5 Altstadt banners find no pole spot.
- 15.7 km: two side carriageways beside the route; 16.08 km: a dark junction surface and a raised street stub.
- No birch / lime / hornbeam in the packs (ash and field maple stand in).
- Real-device ride (M4 Air, iPhone) and promotion from `draft` are the owner's.
