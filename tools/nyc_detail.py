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
KITS = ['models/nyc/edges.json', 'models/nyc/skyline.json']
d['kits'] = KITS
# the named skyline: one landmark each (model nyc_sk, js/world/toolbox/city/nyc-detail.js); its ring hides the OSM shells under it
d['landmarks'] = [l for l in d['landmarks'] if l.get('model') != 'nyc_sk']
meta = json.load(open(os.path.join(ROOT, 'tools/blender/nyc/skyline_meta.json')))
for k, m in meta.items():
    d['landmarks'].append({'label': m['name'], 'model': 'nyc_sk', 'sk': k, 'note': 'named skyline building (tools/blender/nyc/skyline.py)', 'center': m['anchor'], 'ring': m['cover']})
json.dump(d, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
print(f'nyc-heroes.json: kits {KITS}, {len(meta)} skyline landmarks')
