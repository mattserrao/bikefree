#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/masca/looks.py, then tools/nextregions_scenes.py masca)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from masca import land, way
def on(u, r=0): x, z, y, _ = land.crest(u, r); return way.latlon(x, z)
O = land.O; ROCK = way.latlon(O[0] + land.ROCK[0], O[1] + land.ROCK[1]); at = way.at
# name, from, to, the place looked at (lat, lon), its height over the ground there, turn at most, the rest
LOOKS = [
    ('Masca, far below', 3966, 4096, on(330), 4, 34, dict(backM=16, riseM=8.5, wideDeg=-19, easeM=34)),
    ('Masca over the sea', 4560, 4690, on(400), 6, 34, dict(backM=7, liftM=2.4, wideDeg=-16, downDeg=3, easeM=40)),
    ('The village on its edge', 4800, 4960, on(250), 5, 52, dict(backM=5, liftM=2.2, wideDeg=-14, downDeg=1, easeM=40)),
    ('The square and the ridge', 4984, 5128, on(190), 5, 74, dict(backM=7, riseM=7, wideDeg=-2, easeM=34)),
    ('Masca, looking back', 6496, 6600, on(200), 5, 50, dict(backM=8, liftM=4.5, wideDeg=-24, downDeg=1, easeM=30)),
    ('The gorge of Juan López', 8090, 8200, at(8190, -900), 0, 30, dict(backM=4, riseM=2, wideDeg=-6, easeM=34)),
    ('Montaña Cortada', 14130, 14330, (28.33905, -16.84865), 60, 50, dict(backM=2, liftM=1, wideDeg=-14, downDeg=-2, easeM=60)),
    ('The volcano cut open', 14960, 15130, (28.33905, -16.84865), 60, 56, dict(backM=3, liftM=1, wideDeg=2, downDeg=-3, easeM=50)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "masca": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if ' "masca": [' in raw: a = raw.index(' "masca": ['); b = raw.index('\n ]', a) + 3; raw = raw[:a] + block + raw[b:]
    else: b = raw.rindex('\n ]') + 3; raw = raw[:b] + ',\n' + block + raw[b:]
    assert json.loads(raw)['masca'] == out; open(p, 'w').write(raw)
