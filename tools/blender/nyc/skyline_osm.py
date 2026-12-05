#!/usr/bin/env python3
"""Footprints for NYC's named skyline buildings (user, 5 Dec 2026, item 1): the OSM outlines in the repo's city cache
(routes/cities/nyc-city/s_*.json) — the Dakota, San Remo, Beresford, El Dorado, the GM Building, Deutsche Bank Center's
podium — written to skyline_osm.json with the outline's own height. The supertall slabs and the rest are authored in
skyline.py (OSM's building:part stacks for them are cut into dozens of fragments), anchored by lat/lon.

    python3 tools/blender/nyc/skyline_osm.py
"""
import base64, glob, json, math, os, struct
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
idx = json.load(open(os.path.join(ROOT, 'routes/cities/nyc-city.json')))
lat0, lon0 = idx['origin']; U = idx['unit']
PICK = {   # id: (lat, lon of the outline's middle, name or None, min height, min area m2)
    'dakota': (40.77674, -73.97618, 'The Dakota'), 'san_remo': (40.77804, -73.97522, 'The San Remo'), 'beresford': (40.78260, -73.97195, 'The Beresford'),
    'eldorado': (40.78841, -73.96776, 'El Dorado'), 'gm': (40.76356, -73.97231, None), 'dbc_podium': (40.76817, -73.98267, 'Deutsche Bank Center'),
    'met': (40.77955, -73.96371, None), 'gugg_rot': (40.78292, -73.95897, None), 'gugg_tower': (40.78351, -73.95859, None),
}
out = {}
ky = 111000.0; kx = 111000.0 * math.cos(math.radians(40.77))
for f in glob.glob(os.path.join(ROOT, 'routes/cities/nyc-city/s_*.json')):
    d = json.load(open(f)); B = d['buildings']
    n = B['count']; h = struct.unpack('<%dH' % n, base64.b64decode(B['h'])); st = struct.unpack('<%dI' % (n + 1), base64.b64decode(B['starts']))
    raw = base64.b64decode(B['xy']); xy = struct.unpack('<%dh' % (len(raw) // 2), raw)
    for q in range(n):
        ring = [(lat0 + xy[2 * i] * U, lon0 + xy[2 * i + 1] * U) for i in range(st[q], st[q + 1])]
        la = sum(p[0] for p in ring) / len(ring); lo = sum(p[1] for p in ring) / len(ring)
        for k, (pla, plo, name) in PICK.items():
            dist = math.hypot((la - pla) * ky, (lo - plo) * kx)
            if dist < 25 and (name is None or B['names'].get(str(q)) == name):
                if k not in out or dist < out[k]['dist']:
                    out[k] = {'dist': round(dist, 1), 'name': B['names'].get(str(q), ''), 'h': h[q] / 10, 'center': [round(la, 7), round(lo, 7)], 'ring': [[round(a, 7), round(b, 7)] for a, b in ring]}
for k, v in out.items(): print(f"{k}: {v['name'] or '-'} h={v['h']} n={len(v['ring'])} {v['dist']} m off")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skyline_osm.json'), 'w'), separators=(',', ':'))
