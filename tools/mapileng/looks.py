#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's part of tools/sights/glances.json (python3 tools/mapileng/looks.py, then tools/nextregions_scenes.py mapileng). A target is a place on the river (its index in ground.course()) or beside the road."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mapileng import ground, way
C, _ = ground.course(); river = lambda x, z: min(range(len(C)), key=lambda j: (C[j][0] - x) ** 2 + (C[j][1] - z) ** 2)
# name, from, to, target (river point as metres on the plan, or metre and lat of the road), height over the ground there, turn at most, the rest
LOOKS = [
    ('Đồng Văn’s market', 252, 292, ('road', 322, 14), 6, 30, dict(backM=1, wideDeg=2, easeM=26)),
    ('The builders’ stone', 8196, 8236, ('road', 8252, -16), 8, 40, dict(backM=1, wideDeg=-4, easeM=26)),
    ('First sight of the river', 9540, 9690, ('plan', 3000, -1590), 0, 44, dict(backM=4, liftM=5, riseM=2, downDeg=9, wideDeg=3, easeM=60)),
    ('The river from the bend', 10450, 10570, ('plan', 3500, -1330), 0, 40, dict(backM=4, liftM=5.5, riseM=2, downDeg=9, wideDeg=3, easeM=50)),
    ('Nho Quế', 10690, 10815, ('plan', 3600, -1290), 0, 46, dict(backM=6, liftM=7, riseM=3, downDeg=11, wideDeg=6, easeM=56)),
    ('Along the gorge', 11290, 11470, ('plan', 3900, -1210), 0, 62, dict(backM=4, liftM=5, riseM=2, downDeg=8, wideDeg=4, easeM=60)),
    ('The wall over the river', 11910, 12340, ('plan', 3700, -1260), 0, 50, dict(backM=5, liftM=6, riseM=2, downDeg=9, wideDeg=5, easeM=80)),
    ('Down to the boats', 12790, 12870, ('plan', 3300, -1410), 0, 58, dict(backM=4, liftM=5, riseM=2, downDeg=9, wideDeg=4, easeM=44)),
    ('Tu Sản', 13530, 13620, ('plan', 2640, -2300), 120, 68, dict(backM=5, liftM=7, riseM=3, downDeg=8, wideDeg=5, easeM=50)),
    ('The river runs east', 13980, 14150, ('plan', 4300, -1140), 0, 56, dict(backM=5, liftM=6, riseM=2, downDeg=8, wideDeg=5, easeM=60)),
    ('A last look', 14690, 14750, ('plan', 4900, -800), 0, 56, dict(backM=4, liftM=5, riseM=2, downDeg=7, wideDeg=4, easeM=40)),
    ('Asleep on a buffalo', 17866, 17894, ('road', 17906, 9), 1, 30, dict(backM=0, wideDeg=-9, easeM=20)),
    ('Water wheels', 18996, 19050, ('road', 19068, -22), 4, 40, dict(backM=2, wideDeg=-4, easeM=34)),
]

if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = []
    for name, a, b, t, top, deg, more in LOOKS: la, lo = way.latlon(*C[river(*t[1:])]) if t[0] == 'plan' else way.at(*t[1:]); out.append({'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': top, 'maxDeg': deg, **more})
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "mapileng": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"mapileng": [' in raw: a = raw.index(' "mapileng": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + block + raw[a:]; assert json.loads(raw)['mapileng'] == out; open(p, 'w').write(raw)
