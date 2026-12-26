#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/teide/looks.py, then tools/nextregions_scenes.py teide)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from teide import land, way
TOP = way.latlon(*land.TOP); at = way.at; ROCK = at(*land.CINCHADO)
# name, from, to, the place looked at (lat, lon), its height over the ground there, turn at most, the rest
LOOKS = [
    ('The old pine of Vilaflor', 1120, 1172, at(1182, 15.5), 24, 34, dict(backM=5, wideDeg=8, downDeg=-7, liftM=.5, easeM=26)),
    ('The sea of cloud', 4915, 4992, at(4990, -900), 260, 62, dict(backM=3, liftM=3.2, wideDeg=4, downDeg=2, easeM=36)),
    ('Over the clouds to the horizon', 8515, 8622, at(8640, -900), 300, 66, dict(backM=3, liftM=3.4, wideDeg=6, downDeg=2, easeM=40)),
    ('The last sight of the sea', 10730, 10802, at(10800, -900), 300, 58, dict(backM=3, liftM=3, wideDeg=4, downDeg=2, easeM=32)),
    ('Teide, all at once', 14566, 14985, TOP, 0, 62, dict(backM=4, liftM=1.2, wideDeg=11, downDeg=-3, easeM=48)),
    ('Teide between the flows', 15690, 15800, TOP, 0, 64, dict(backM=3, liftM=1.6, wideDeg=5, easeM=50)),
    ('Teide over the black lava', 16190, 16300, TOP, 0, 66, dict(backM=3, liftM=2, wideDeg=2, easeM=50)),
    ('The chimneys and Teide', 17330, 17475, TOP, 0, 80, dict(backM=3, liftM=1.8, wideDeg=6, easeM=46)),
    ('Teide over the pale plain', 19020, 19200, TOP, 0, 66, dict(backM=3, liftM=1.6, wideDeg=4, easeM=60)),
    ('Roque Cinchado', 21330, 21424, ROCK, 26, 34, dict(backM=5, wideDeg=8, downDeg=-3, easeM=40)),
    ('Teide over the straight', 21640, 22470, TOP, 0, 14, dict(backM=3, wideDeg=7, easeM=110)),
    ('Up to the summit', 22640, 23400, TOP, 0, 22, dict(backM=5, wideDeg=11, easeM=100)),
    ('Teide over the square', 24945, 25112, TOP, 0, 88, dict(backM=4, liftM=5.2, wideDeg=14, downDeg=-6, easeM=34)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "teide": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if ' "teide": [' in raw: a = raw.index(' "teide": ['); b = raw.index('\n ]', a) + 3; raw = raw[:a] + block + raw[b:]
    else: b = raw.rindex('\n ]') + 3; raw = raw[:b] + ',\n' + block + raw[b:]
    assert json.loads(raw)['teide'] == out; open(p, 'w').write(raw)
