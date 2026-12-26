#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json and nothing else in it (python3 tools/vallesagrado/looks.py, then tools/andes_scenes.py vallesagrado)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vallesagrado import land, layout, way
at = way.at; F = lambda n, d=0: at(layout.FINDS[n][0], layout.FINDS[n][1] * (layout.FINDS[n][2] + d)); HERO = land.latlon(165, 0)
# name, from, to, the place looked at, height over the ground there, turn at most, the rest
LOOKS = [
    ('The market', 296, 396, at(404, 17), 2, 30, dict(backM=1, liftM=1.6, downDeg=2, wideDeg=2, easeM=30)),
    ('Foot ploughs', 3592, 3636, F('yunta'), 1.4, 30, dict(backM=0, wideDeg=-6, easeM=20)),
    ('The salt pans', 5486, 5620, at(5780, 90), 30, 26, dict(backM=3, downDeg=-4, wideDeg=-14, easeM=46)),
    ('Salt workers', 5650, 5694, F('salineros'), 1.4, 30, dict(backM=0, wideDeg=-4, easeM=20)),
    ('Red and gold', 7090, 7172, at(7230, 46), 0, 30, dict(backM=2, liftM=4.5, downDeg=5, wideDeg=4, easeM=36)),
    ('The weaver', 9552, 9596, F('tejedora'), 1.4, 30, dict(backM=0, wideDeg=-6, easeM=20)),
    ('The bridge of ropes', 10690, 10772, F('puente', 26), 2, 34, dict(backM=2, liftM=3.2, downDeg=2, wideDeg=2, easeM=34)),
    ('Down on the river', 11180, 11380, at(11560, -84), 0, 24, dict(backM=3, liftM=5, downDeg=4, wideDeg=3, easeM=46)),
    ('Corn and cheese', 12512, 12556, F('choclo'), 1.4, 30, dict(backM=0, wideDeg=-6, easeM=20)),
    ('The river in the narrows', 13330, 13470, at(13640, -74), 0, 32, dict(backM=3, liftM=5, downDeg=4, wideDeg=3, easeM=42)),
    ('Terraces, far off', 15800, 16110, HERO, 60, 20, dict(backM=5, downDeg=-7.5, wideDeg=-38, easeM=60)),
    ('Under the festival', 18520, 18720, HERO, 90, 8, dict(backM=3, downDeg=-5, wideDeg=-14, easeM=50)),
    ('The great steps', 19090, 19214, HERO, 56, 18, dict(backM=3, liftM=2.2, wideDeg=3, easeM=36)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = [{'name': n, 'fromM': a, 'toM': b, 'lat': q[0], 'lon': q[1], 'topM': top, 'maxDeg': deg, **more} for n, a, b, q, top, deg, more in LOOKS]; raw = open(p).read(); K = ' "vallesagrado": '; block = K + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if K in raw: a = raw.index(K); b = raw.index('\n ]', a) + 3; raw = raw[:a] + block + raw[b:]
    else: i = raw.rindex('\n ]') + 3; raw = raw[:i] + ',\n' + block + raw[i:]
    was = json.load(open(p)); now = json.loads(raw); assert now['vallesagrado'] == out and {k: v for k, v in was.items() if k != 'vallesagrado'} == {k: v for k, v in now.items() if k != 'vallesagrado'}; open(p, 'w').write(raw); print(len(out), 'looks')
