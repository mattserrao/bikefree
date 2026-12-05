#!/usr/bin/env python3
"""NYC's detail pass (user, 5 Dec 2026; PLAN.md "NYC detail pass"): the Blender kits and the real named buildings carried
into routes/cities/nyc-heroes.json after tools/nyc_heroes.py has written the OSM landmarks (idempotent: it replaces what
it added before). Reads the footprint extract tools/blender/nyc/skyline_osm.json (tools/blender/nyc/skyline_osm.py).

  python3 tools/nyc_detail.py
"""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
path = os.path.join(ROOT, 'routes/cities/nyc-heroes.json')
d = json.load(open(path))
KITS = ['models/nyc/edges.json']
d['kits'] = KITS
json.dump(d, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
print(f'nyc-heroes.json: kits {KITS}')
