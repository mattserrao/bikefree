#!/usr/bin/env python3
"""Which of the map's houses go (none.json, read by base.py; tools/drop_houses.py takes them out): the long blank blocks, all of the bowl of Masca (the village there is built by hand), whatever stands where a street of ours, the shore road, a look-out or the sliced volcano is.
Needs the downloaded map once: python3 tools/fetch_osm_corridor.py masca && python3 tools/masca/none.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from masca import land, way
STREETS = [(0, 340, 34), (4700, 5300, 60), (5820, 6020, 30), (7150, 7330, 30), (12380, 12680, 32), (12900, 13350, 36), (15840, 16360, 36), (20820, 21600, 30), (21600, 22120, 34)]

if __name__ == '__main__':
    F = json.load(open(os.path.join(way.ROOT, 'tools/.cache/osm-masca/features.json'))); out = []; n = 0
    for b in F['buildings']:
        r = b['ring']; r = np.array(json.loads(r) if isinstance(r, str) else r, float); la, lo = r.mean(0); x, z = way.xz(la, lo); X, Z = way.xz(r[:, 0], r[:, 1]); p = np.c_[X, Z] - [X.mean(), Z.mean()]; L = np.ptp(p @ np.linalg.svd(p, full_matrices=False)[2].T, axis=0)
        d, m, side, _ = (float(q) for q in way.near(np.array(x), np.array(z))); e, s = x - land.O[0], z - land.O[1]
        go = L.max() > 20.5 or L[0] * L[1] > 300 or (-430 < e < 440 and -90 < s < 620) or any(a <= m <= c and d < w for a, c, w in STREETS) or (m > 21800 and d < 46) or (m > 23000 and d < 320) or np.hypot(x - land.CUT[0], z - land.CUT[1]) < 235 or d < 27
        if go and d < 1700: out.append([round(float(la), 6), round(float(lo), 6), 2]); n += 1
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json'), 'w'), separators=(',', ':')); print(n, 'of', len(F['buildings']), 'go')
