# KM 18 — review

Preset: `mountain` → rebuilt as the Valle del Cauca (`andes` pack). Fixed spots: 300, 2950 (La curva de San Ignacio),
4500 (Vista Hermosa), 6800, 8240 (Mirador), 9300, 12500 (La Elvira), 16650 (the last metres).

## Baseline (12 Dec 2026, the preset on the real road)

| Spot | Problem | Measured | Confidence |
| --- | --- | --- | --- |
| all | Rockies conifers and wildflowers on a tropical Andean slope | snapshots 300 / 2500 / 8000 / 16500 | high |
| 0–6 km | Terrón Colorado nearly empty: OSM maps 7 buildings within 120 m of the road | Overpass, 12 Dec | high |
| all | land cover unknown (OSM has almost no landuse here) | build_places: 0 % known before WorldCover | high |
| all | alpine Rocky-Mountain houses (gables, shutters) in Cali's barrios | snapshot 2500 | high |

## After

| Spot | Now |
| --- | --- |
| 2950 | guayacán and gualanday in flower over the hairpin crowd, Colombian flags, spray paint |
| 4500 | painted barrio houses (cali-ladera), "¡DALE PUES!" sprayed on the road |
| 8240 | dry hills, red-earth cut bank, the Mirador pad |
| 12500 | cloud forest, a whitewashed finca under clay tile, guardwalls |
| 16650 | the last metres' crowd behind barriers |

Sources: OSM (ODbL), Microsoft Global ML Building Footprints (ODbL), ESA WorldCover 2021 (CC BY 4.0), AWS Terrain
Tiles; Esri World Imagery for reference only (not shipped). Places along the road: cali.gov.co (the Vía al Mar
repaving, Oct 2026; the corregimientos), Strava GPX from the owner.

## Polish pass — Ascenso, v0.25.1 (12–13 Dec 2026)

The 32 items of `claude/ascenso-polish-plan-2026-12-12.md` (the owner's ride notes and my review). Stills on Balanced,
software GPU, at the fixed spots: `polish-<metres>.jpg` in this folder.

| Owner's note | Before | After |
| --- | --- | --- |
| Curves too sharp | 10.3 °/m per m turn change on the drawn road | 0.3–0.4; one bend under 25 m radius (16,809 m) |
| Pop-in, stutter | worst non-bake frame 637 ms (200–6,400 m), 587 ms (9,800–16,700 m) | 14 ms and 14 ms; the frames over 25 ms are all baked-light frames on the software GPU |
| Building detail poor | procedural presets only | Blender kit (eight hero houses, church, fire station, school, fuel station, stalls, race furniture), lots split along the street, sidewalks, kerbs, aprons |
| Branches in the road | 28 crowns over the road (`npm run qc:trees`) | 0 |
| Crowds too big | crowd along the whole barrio and on the open hills | start, San Ignacio, El Saladito, last 2 km, the line |
| Road paint | French-style paint | Colombian: double continuous yellow where overtaking is barred, dashed elsewhere, white edges |
| Purple trees | jacaranda in the forest bands | a few in town, mostly green |
| Camper vans | yes | none |

Pieces: `kit-gallery.jpg` (the Blender kit, fronts, with a 1.8 m figure in red) and `andes-forms.jpg` (palm, tree
fern, plantain, guadua, yarumo; LOD 0 in front, 1 and 2 behind).

Road-marking sources: Manual de Señalización Vial 2015, §3.11.2, as cited in Colombian court filings and the press
(double continuous yellow: no overtaking or left turns; segmented: may be crossed). Flags: cali.gov.co (Santiago de Cali,
five stripes), Valle del Cauca ordinance 146 of 1960 (celeste over white). Landmarks: Cristo Rey (3.43639, −76.56512,
26 m) and Las Tres Cruces (the city's geodetic sheet: 3.467405, −76.544266; crosses of 26 m and 22 m).
