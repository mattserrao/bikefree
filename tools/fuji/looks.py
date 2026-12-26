#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json, nothing else in it (python3 tools/fuji/looks.py, then tools/japan_scenes.py fuji).
From about km 6 the summit stands higher than the plain camera shows, so a look at it tips up and widens; where the land leaves the snow free was worked out from the ground (see the route's plan)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fuji import way
PEAK = (35.3606, 138.7274)
def far(m, bearing, d): x, z = way.plan(m); a = math.radians(bearing); return tuple(round(v, 6) for v in way.latlon(x + math.sin(a) * d, z - math.cos(a) * d))
def cone(name, a, b, deg, **o): return (name, a, b, PEAK, 8, deg, {'backM': 5, 'wideDeg': 7, 'easeM': 60, 'clearM': 110, **o})
LOOKS = [
    cone('Red Fuji', 3630, 3880, 44, wideDeg=2),
    ('Gates in the pines', 3285, 3342, tuple(round(v, 6) for v in way.at(3349, 24)), 4, 62, {'backM': 5, 'wideDeg': 2, 'easeM': 30}),
    cone('The cone over the oaks', 5640, 5880, 40, wideDeg=4),
    cone('The last of it before the cloud', 7300, 7560, 40),
    ('The sea of cloud', 12520, 12740, far(12620, 330, 9000), 700, 72, {'backM': 11, 'liftM': 4.5, 'downDeg': 1, 'wideDeg': 6, 'easeM': 60}),
    cone('Fuji above the cloud', 12920, 13290, 48, wideDeg=8, easeM=70),
    cone('Over the birches', 14080, 14300, 74, wideDeg=8),
    ('The serow', 15575, 15632, tuple(round(v, 6) for v in way.at(15640, 8.8)), 2.2, 46, {'backM': 3, 'wideDeg': -10, 'easeM': 30}),
    ("The mountain's shadow", 16620, 17160, far(16900, 264, 14000), 900, 84, {'backM': 15, 'liftM': 7, 'downDeg': 1, 'wideDeg': 10, 'easeM': 90}),
    cone('The snow from Ōsawa', 18420, 18800, 58, wideDeg=12, backM=6, easeM=80),
    ('The gate on the crater', 21415, 21500, tuple(round(v, 6) for v in way.at(21560, -106.5)), 14, 62, {'backM': 5, 'wideDeg': -4, 'easeM': 35}),
    cone('Black slag, white snow', 21790, 22030, 60, wideDeg=11),
    cone('Into the sun', 23660, 23900, 48, wideDeg=11, easeM=70),
    cone('The last straight', 26440, 26762, 10, wideDeg=13, backM=4.5, easeM=60, outM=6),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in sorted(LOOKS, key=lambda q: q[1])]
    raw = open(p).read(); a = raw.index(' "fuji": ['); b = raw.index('\n ]', a) + 3; raw = raw[:a] + ' "fuji": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + raw[b:]
    assert json.loads(raw)['fuji'] == out; open(p, 'w').write(raw)
