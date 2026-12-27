#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/snaefell/looks.py, then the scene script)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from snaefell import way
def off(m, deg, d):      # a place d metres from the road at m, on compass bearing deg
    x, z = way.plan(m); a = math.radians(deg); return way.latlon(x + math.sin(a) * d, z - math.cos(a) * d)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('Ramsey Bay', 1440, 1610, off(1540, 62, 3000), 0, 46, dict(backM=3, liftM=3, downDeg=4, wideDeg=6, easeM=70)),
    ('Back over Ramsey', 2850, 3230, off(3000, 18, 5200), 0, 104, dict(backM=4, liftM=5.5, downDeg=4, wideDeg=8, easeM=120)),
    ('The northern plain and the sea', 4140, 4430, off(4280, 338, 5200), 0, 88, dict(backM=4, liftM=5, downDeg=5, wideDeg=8, easeM=110)),
    ('The ram on his rock', 6120, 6184, way.at(6206, -25), 4, 40, dict(backM=1, wideDeg=-10, easeM=36)),
    ('The giant in the cloud', 8800, 8874, way.at(8905, -27), 16, 40, dict(backM=2, wideDeg=2, easeM=44)),
    ('The tram sets off', 9400, 9660, way.at(9600, -13), 3, 26, dict(backM=4, liftM=1.5, downDeg=2, wideDeg=5, easeM=90)),
    ('The cloud opens', 12592, 13120, off(12800, 226, 5200), 0, 46, dict(backM=5, liftM=8, downDeg=5, wideDeg=10, easeM=130)),
    ('The west coast', 14500, 14900, off(14700, 246, 5000), 0, 56, dict(backM=4, liftM=5.5, downDeg=5, wideDeg=8, easeM=120)),
    ('A cat without a tail', 16296, 16322, way.at(16330, 5.4), 2, 30, dict(backM=0, wideDeg=-14, easeM=26)),
    ('The inn at Creg-ny-Baa', 16440, 16700, way.at(17205, -10), 8, 10, dict(backM=5, liftM=3, downDeg=1, wideDeg=-22, easeM=110)),
    ('Douglas Bay', 21560, 21790, off(21700, 158, 1500), 0, 60, dict(backM=4, liftM=6, downDeg=5, wideDeg=8, easeM=90)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "snaefell": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"snaefell": [' in raw: i = raw.index(' "snaefell": ['); j = raw.index('\n ]', i) + 3; j += raw[j] == ','; j += raw[j] == '\n'; raw = raw[:i] + raw[j:]
    k = raw.index('\n') + 1; open(p, 'w').write(raw[:k] + block + raw[k:]); json.load(open(p)); print(len(out), 'looks')
