#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/sacalobra/looks.py, then tools/spain_scenes.py sacalobra)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sacalobra import land, way as W
at = W.at; isle = W.latlon(*land.ISLET); knot = at(9500)
# name, from, to, the place looked at (lat, lon), its height over the ground there, turn at most, the rest
LOOKS = [
    ('The cove', 62, 150, isle, 4, 62, dict(backM=3, liftM=2.2, wideDeg=6, downDeg=2, easeM=30)),
    ('Goats on the rock gap', 2070, 2172, at(2208, 9), 13, 16, dict(backM=3, wideDeg=-13, liftM=-.3, downDeg=-4, easeM=30)),
    ('Over the pines to the sea', 2640, 2745, at(2900, -700), 0, 44, dict(backM=4, liftM=2.5, wideDeg=2, easeM=36)),
    ('The bends below and the sea', 6755, 6845, at(5170), 0, 74, dict(backM=6, riseM=6, wideDeg=6, easeM=32)),
    ('The knot, high above', 7290, 7400, knot, 14, 34, dict(backM=9, liftM=-.5, wideDeg=-12, downDeg=-8, easeM=34)),
    ('The arch, from the bends below', 8818, 8912, at(9364), 14, 108, dict(backM=9, liftM=-.5, wideDeg=-24, downDeg=-7, easeM=30)),
    ('Under the arch', 9215, 9330, at(9502), 2, 30, dict(backM=5, wideDeg=-16, easeM=34)),
    ('The whole climb', 9402, 9492, at(6900), 0, 88, dict(backM=5, liftM=13, wideDeg=10, downDeg=5, easeM=30)),
    ('The knot, looking back', 9590, 9690, at(9455), -4, 178, dict(backM=8, liftM=15, wideDeg=4, downDeg=9, easeM=40)),
]

if __name__ == '__main__':
    p = os.path.join(W.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "sacalobra": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if ' "sacalobra": [' in raw: a = raw.index(' "sacalobra": ['); b = raw.index('\n ]', a) + 3; raw = raw[:a] + block + raw[b:]
    else: b = raw.rindex('\n ]') + 3; raw = raw[:b] + ',\n' + block + raw[b:]
    assert json.loads(raw)['sacalobra'] == out; open(p, 'w').write(raw)
