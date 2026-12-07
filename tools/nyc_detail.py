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
KITS = ['models/nyc/edges.json', 'models/nyc/skyline.json', 'models/nyc/museums.json', 'models/nyc/frontrow.json', 'models/nyc/stone.json', 'models/nyc/monuments.json']
d['kits'] = KITS
# the named skyline: one landmark each (model nyc_sk, js/world/toolbox/landmarks/nyc-detail.js); its ring hides the OSM shells under it
d['landmarks'] = [l for l in d['landmarks'] if l.get('model') != 'nyc_sk']
meta = json.load(open(os.path.join(ROOT, 'tools/blender/nyc/skyline_meta.json')))
for k, m in meta.items():
    d['landmarks'].append({'label': m['name'], 'model': 'nyc_sk', 'sk': k, 'note': 'named skyline building (tools/blender/nyc/skyline.py)', 'center': m['anchor'], 'ring': m['cover']})
# the museums (model nyc_museum): the Met's park side and the Guggenheim — each anchored at its OSM outline's middle
osm = json.load(open(os.path.join(ROOT, 'tools/blender/nyc/skyline_osm.json')))
d['landmarks'] = [l for l in d['landmarks'] if l.get('model') not in ('nyc_museum', 'nyc_cover')]
for asset, label, keys, note in (('nyc_met', 'The Metropolitan Museum of Art', ['met'], 'the park side: limestone mass, window reveals, the Sackler Wing glass, Lehman Wing pyramids'),
                                 ('nyc_gugg', 'Solomon R. Guggenheim Museum', ['gugg_rot', 'gugg_tower'], 'Wright\'s rotunda and the 1992 annex tower, by the Reservoir stretch')):
    o = osm[keys[0]]
    d['landmarks'].append({'label': label, 'model': 'nyc_museum', 'asset': asset, 'note': note, 'center': o['center'], 'ring': o['ring']})
    for k in keys[1:]:
        d['landmarks'].append({'label': label + ' (annex)', 'model': 'nyc_cover', 'note': 'hides the OSM shell under the Blender model', 'center': osm[k]['center'], 'ring': osm[k]['ring']})
# room round the castle and the Needle for their bigger models (the trees keep off them)
for l in d['landmarks']:
    if l.get('model') == 'nyc_belvedere': l['clearM'] = 45
    if l.get('model') == 'nyc_obelisk': l['clearM'] = 30
json.dump(d, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
print(f'nyc-heroes.json: kits {KITS}, {len(meta)} skyline landmarks')
