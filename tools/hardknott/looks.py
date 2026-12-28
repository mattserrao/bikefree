#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/hardknott/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hardknott import way
P = lambda x, z: way.latlon(x, z)
PIKE, STACK = P(-5710, -2990), P(-3900, 1062)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The charcoal burner', 4662, 4706, way.at(4722, -13), 2, 26, dict(backM=1, wideDeg=-6, easeM=34, clearM=30)),
    ('The slate quarry', 5300, 5376, way.at(5398, -19), 3, 28, dict(backM=2, liftM=.8, downDeg=1, wideDeg=-4, easeM=44, clearM=95)),
    ('Colwith Force', 6570, 6666, way.at(6690, 30), 8, 26, dict(backM=2, wideDeg=-6, easeM=50, clearM=60)),
    ('Little Langdale Tarn', 8560, 8860, way.at(8980, -190), 6, 40, dict(backM=3, liftM=1.6, downDeg=2, wideDeg=5, easeM=70)),
    ('The Three Shire Stone', 12250, 12298, way.at(12296, 5.2), 3, 24, dict(backM=1, wideDeg=-5, easeM=30)),
    ('The gather', 14020, 14420, way.at(14900, -26), 3, 20, dict(backM=4, liftM=2.0, downDeg=5, wideDeg=5, easeM=90)),
    ('The phone box in the bracken', 14856, 14896, way.at(14905, -7.4), 2, 30, dict(backM=1, wideDeg=-6, easeM=30)),
    ('The Scafells beyond Cockley Beck', 15832, 15896, PIKE, 1000, 26, dict(backM=3, liftM=2, downDeg=-9, wideDeg=-18, easeM=34)),
    ('The wall of hairpins', 15930, 16090, STACK, 170, 22, dict(backM=3, liftM=7, downDeg=-6, wideDeg=-30, easeM=60)),
    ('Under the hairpins', 16210, 16500, STACK, 190, 16, dict(backM=6, liftM=10, downDeg=-2.5, wideDeg=-22, easeM=90)),
    ('Down over the bends', 17278, 17402, way.at(16880, 0), 0, 125, dict(backM=3, liftM=44, downDeg=12, wideDeg=4, easeM=44)),
    ('Eskdale', 18030, 18200, way.at(19500, -200), 20, 24, dict(backM=3, liftM=3, downDeg=5, wideDeg=6, easeM=70)),
    ('The Scafells', 18346, 18420, PIKE, 1020, 22, dict(backM=3, wideDeg=4, easeM=36)),
    ('The Scafells again', 18606, 18680, PIKE, 1020, 22, dict(backM=3, wideDeg=4, easeM=36)),
    ('The fort and the Scafells', 19130, 19330, way.at(19390, 96), 9, 58, dict(backM=3, liftM=5.5, downDeg=3, wideDeg=7, easeM=80)),
    ('The little railway', 23040, 23330, way.at(23560, 30), 3, 15, dict(backM=3, liftM=1.6, downDeg=2, wideDeg=3, easeM=80)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "hardknott": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"hardknott": [' in raw: a = raw.index(' "hardknott": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + block + raw[a:]; assert json.loads(raw)['hardknott'] == out; open(p, 'w').write(raw)
