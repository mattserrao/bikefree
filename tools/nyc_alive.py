#!/usr/bin/env python3
"""NYC alive pass (user, 5 Dec 2026; PLAN.md "NYC alive pass"): routes/cities/nyc-heroes.json's additions, run after
tools/nyc_heroes.py and tools/nyc_detail.py (idempotent): the alive kit (models/nyc/alive.json, tools/blender/nyc/alive.py),
the Maine monument turned to Columbus Circle, and the edge landmarks at their OSM places (tools/.cache/osm-alive):
Tavern on the Green (relation 7459068), the Sherman Monument (way 988716842), Engineers' Gate (node 12346955500) and
Fred Lebow by it (not in OSM: placed by the gate).
    python3 tools/nyc_alive.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, 'routes/cities/nyc-heroes.json')
h = json.load(open(path))
if 'models/nyc/alive.json' not in h['kits']: h['kits'].append('models/nyc/alive.json')
for l in h['landmarks']:
    if l['model'] == 'nyc_maine': l['face'] = [40.7680742, -73.9819019]
    # (review, user 5 Dec: "Belvedere: open a sightline so it shows from the drive") — two corridors from the West Drive by
    # the Great Lawn and one from the East Drive at the 79th Street transverse, trees kept 6 m off each line
    if l['model'] == 'nyc_belvedere':
        for v in ([40.780615, -73.970056], [40.779816, -73.971353], [40.778638, -73.966068]):
            if v not in l['views']: l['views'].append(v)
        l['viewM'] = 6
h['landmarks'] = [l for l in h['landmarks'] if l['model'] != 'nyc_kitpiece']
h['landmarks'] += [
    {"label": "Tavern on the Green", "model": "nyc_kitpiece", "kit": "nyc_tavern", "osm": "r7459068", "note": "1870 sheepfold, Victorian Gothic; the restaurant since 1934 (alive pass)", "center": [40.77220, -73.97762], "face": [40.77225, -73.97640], "footM": 22, "base": [44.5, 26.5], "clearM": 30, "ring": [[40.7721201, -73.9779362], [40.7719372, -73.9776645], [40.7718866, -73.9774574], [40.7719876, -73.9773714], [40.7720549, -73.9773235], [40.7722471, -73.9772196], [40.7723127, -73.9771946], [40.7724923, -73.9774945], [40.7725025, -73.9775291], [40.7723618, -73.9778395]], "views": [[40.7724, -73.9768]], "viewM": 60},
    {"label": "Sherman Monument", "model": "nyc_kitpiece", "kit": "nyc_sherman", "osm": "w988716842", "note": "Saint-Gaudens, 1903, gilded; Grand Army Plaza (alive pass)", "center": [40.764810, -73.973061], "face": [40.7640, -73.9731], "footM": 4, "clearM": 8, "scale": 1.4, "views": [[40.7655, -73.9733]], "viewM": 40},
    {"label": "Engineers' Gate", "model": "nyc_kitpiece", "kit": "nyc_engineers", "osm": "n12346955500", "note": "Fifth Avenue at 90th Street (alive pass)", "center": [40.784156, -73.958739], "yawDeg": 61, "footM": 4, "clearM": 6},
    {"label": "Fred Lebow", "model": "nyc_kitpiece", "kit": "nyc_lebow", "note": "the Marathon's founder, checking his watch, by Engineers' Gate (position approximate: not in OSM)", "center": [40.78433, -73.95905], "face": [40.7843, -73.9585], "footM": 1, "clearM": 3},
]
json.dump(h, open(path, 'w'), separators=(',', ':'))
print('nyc-heroes.json: alive kit, the Maine turned, 4 edge landmarks')
