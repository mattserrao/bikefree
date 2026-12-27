#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/crownrange/glances.py, then the scene script)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from crownrange import way
def off(m, bearing, d): x, z = way.plan(m); a = math.radians(bearing); return way.latlon(x + d * math.sin(a), z - d * math.cos(a))      # a place so far from the road at m, by the compass
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The Zig Zag from afar', 2640, 2900, way.at(7050), 60, 30, dict(backM=4, liftM=2.2, downDeg=-9, wideDeg=-36, easeM=80, clearM=1900)),
    ('The Zig Zag from the river', 4505, 4592, way.at(6900), 30, 30, dict(backM=5, liftM=3.0, downDeg=0, wideDeg=-20, easeM=45, clearM=700)),
    ('Gold in the Arrow', 4648, 4716, way.at(4736, 20), 0, 74, dict(backM=3, liftM=3.0, downDeg=6, wideDeg=-14, easeM=24)),
    ('Down over the Zig Zag', 8000, 8110, off(8060, 235, 5200), 0, 72, dict(backM=2, liftM=21, downDeg=9, wideDeg=4, easeM=50)),
    ('The basin', 14115, 14225, off(14180, 247, 7000), 0, 84, dict(backM=5, liftM=4.5, downDeg=3, wideDeg=2, easeM=55)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(q[0]), 6), 'lon': round(float(q[1]), 6), 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "crownrange": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"crownrange": [' in raw: a = raw.index(' "crownrange": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + block + raw[a:]; assert json.loads(raw)['crownrange'] == out; open(p, 'w').write(raw)
