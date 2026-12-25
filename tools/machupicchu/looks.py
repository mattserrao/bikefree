#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/machupicchu/looks.py, then tools/andes_scenes.py machupicchu)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from machupicchu import fall, land, way
BRIDGE = way.at(1752); at = way.at
# name, from, to, the place looked at (lat, lon), its height over the ground there, turn at most, the rest
LOOKS = [
    ('The river, first time', 2650, 2800, BRIDGE, 0, 46, dict(backM=2, liftM=3.4, downDeg=9, wideDeg=5, easeM=42)),
    ('The orchids', 3452, 3500, at(3496, -9), 2.4, 34, dict(backM=0, wideDeg=2, easeM=20)),
    ('The bridge, smaller', 4372, 4520, BRIDGE, 0, 46, dict(backM=2, liftM=3.6, downDeg=11, wideDeg=5, easeM=42)),
    ('Straight down', 6430, 6580, BRIDGE, 0, 48, dict(backM=2, liftM=4.4, downDeg=15, wideDeg=6, easeM=42)),
    ('The first walls', 7000, 7100, land.latlon(20, 60), 10, 44, dict(backM=3, liftM=2, wideDeg=2, easeM=34)),
    ('The river from high up', 7390, 7535, BRIDGE, 0, 48, dict(backM=2, liftM=4.6, downDeg=17, wideDeg=6, easeM=42)),
    ('Huayna Picchu in the clouds', 7890, 8000, land.latlon(*land.HUAYNA), 40, 40, dict(backM=3, liftM=1.6, wideDeg=3, easeM=36)),
    ('The cloud tears open', 8704, 8800, land.latlon(-10, 300), 60, 34, dict(backM=4, riseM=2.6, wideDeg=6, easeM=34)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); a = raw.index(' "machupicchu": ['); b = raw.index('\n ]', a) + 3; raw = raw[:a] + ' "machupicchu": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + raw[b:]; assert json.loads(raw)['machupicchu'] == out; open(p, 'w').write(raw)
