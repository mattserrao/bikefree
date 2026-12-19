#!/usr/bin/env python3
"""[central park, 19 Dec 2026] What stands along the Park Drive, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw).
The park's own pieces come from the Blender kits models/nyc/{edges,alive,stone,frontrow}.json; what any city has (a team car, the race motorbike, bicycles,
café tables, hydrants) from Tokyo's street kit, as the owner asked ("many models can be borrowed from there").
  python3 tools/centralpark_kit.py      → models/nyc/park-street.json"""
import base64, json, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
# name in the kit: (asset, what its bright parts are): 'globe' lights cream glass, 'paint' takes a colour, 'gloss' shines
PARK = {
    'edges': {'parklamp': ('nyc_lamp', 'globe'), 'parkrail': ('nyc_fence_rail', ''), 'parkhoop': ('nyc_fence_hoop', '')},
    'alive': {'parkbench': ('nyc_bench', ''), 'parkbin': ('nyc_bin', ''), 'parkrecycle': ('nyc_bin_rec', ''), 'parksign': ('nyc_sign', ''), 'citibike': ('nyc_dock', ''), 'pretzels': ('nyc_cart_pretzel', ''), 'hotdogs': ('nyc_cart_hotdog', ''),
              'icecream': ('nyc_cart_icecream', ''), 'carriage': ('nyc_carriage', ''), 'horse': ('nyc_horse', ''), 'horse2': ('nyc_horse_b', ''), 'pedicab': ('nyc_pedicab', ''), 'parkscart': ('nyc_parkscart', ''), 'leafpile': ('nyc_leafpile', 'small'),
              'erratic1': ('nyc_erratic_a', ''), 'erratic2': ('nyc_erratic_b', ''), 'erratic3': ('nyc_erratic_c', '')},
    'stone': {'schist1': ('nyc_rock_a', ''), 'schist2': ('nyc_rock_b', ''), 'schist3': ('nyc_rock_c', ''), 'schist4': ('nyc_rock_d', ''), 'schist5': ('nyc_rock_e', ''), 'parapet': ('nyc_parapet', '')},
    'frontrow': {'watertank': ('nyc_fr_tank', '')},
}
CITY = ['teamcar', 'motobike', 'bikes', 'cafe', 'cones', 'shokasen', 'planter', 'sedan', 'suv', 'hatch', 'bus', 'shitsugaiki']
b64 = lambda a: base64.b64encode(a.tobytes()).decode()


def lod(a, scale, what):
    p = np.frombuffer(base64.b64decode(a['position']), np.int16).reshape(-1, 3) / scale; m = np.frombuffer(base64.b64decode(a['normal']), np.int8).reshape(-1, 3); c = np.frombuffer(base64.b64decode(a['color']), np.uint8).reshape(-1, 3)
    if a.get('index'): i = np.frombuffer(base64.b64decode(a['index']), np.uint16); p, m, c = p[i], m[i], c[i]
    p = p * (-1, 1, -1) * (.62 if what == 'small' else 1); m = (m.astype(np.int16) * (-1, 1, -1)).astype(np.int8)      # (these kits face +z, a street kit's things −z)
    n = len(p); s = min(400, int(32000 / max(.1, np.abs(p).max()))); k = np.zeros((n, 4), np.uint8)
    if what == 'globe': k[(c.min(1) > 150), 0] = 150
    V = np.concatenate([np.round(p * s).astype(np.int16), np.zeros((n, 1), np.int16), m.astype(np.int16), c.astype(np.int16), k.astype(np.int16)], 1); U, idx = np.unique(V, axis=0, return_inverse=True); idx = idx.reshape(-1); assert len(U) < 65536
    one = lambda a, b, t, pad: np.concatenate([U[:, a:b], np.full((len(U), 4 - (b - a)), pad, np.int16)], 1).astype(t)
    return {'s': s, 'n': len(U), 'p': b64(one(0, 4, np.int16, 0)), 'm': b64(one(4, 7, np.int8, 0)), 'c': b64(one(7, 10, np.uint8, 255)), 'k': b64(one(10, 14, np.uint8, 0)), 'u': '', 'i': b64(idx.astype(np.uint16))}


def main():
    out = {}
    for f, names in PARK.items():
        d = json.load(open(P('models/nyc', f + '.json'))); S = d['positionScale']
        for name, (asset, what) in names.items():
            near, far = d['assets'][asset], d['assets'].get(asset + '-lod1') or d['assets'][asset]; out[name] = [lod(near, S, what), lod(far, S, what)]
    T = json.load(open(P('models/nippon/tokyo-street.json')))
    for n in CITY: out[n] = T['assets'][n]
    json.dump({'format': T['format'], 'note': 'Central Park’s drive: tools/centralpark_kit.py', 'sheet': T['sheet'], 'assets': out}, open(P('models/nyc/park-street.json'), 'w'))
    print(len(out), 'things,', os.path.getsize(P('models/nyc/park-street.json')) // 1024, 'KB')


if __name__ == '__main__': main()
