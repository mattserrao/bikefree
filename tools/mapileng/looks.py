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
    ('Over the brow', 8500, 8586, ('plan', 2029, -3807), 0, 58, dict(backM=5, liftM=5.5, riseM=0, downDeg=6, wideDeg=4, easeM=40)),
    ('The gorge opens', 9112, 9172, ('plan', 1901, -3880), 0, 60, dict(backM=5, liftM=5.5, riseM=0, downDeg=6, wideDeg=4, easeM=40)),
    ('First sight of the river', 9540, 9690, ('plan', 3000, -1590), 0, 44, dict(backM=4, liftM=3.6, riseM=0, downDeg=4, wideDeg=3, easeM=60)),
    ('The river from the bend', 10450, 10570, ('plan', 3500, -1330), 0, 42, dict(backM=4, liftM=4, riseM=0, downDeg=4, wideDeg=3, easeM=50)),
    ('Nho Quế', 10738, 10816, ('plan', 3350, -1380), 0, 52, dict(backM=6, liftM=5, riseM=0, downDeg=5, wideDeg=7, easeM=34)),
    ('Along the gorge', 11290, 11470, ('plan', 3900, -1210), 0, 62, dict(backM=4, liftM=3.6, riseM=0, downDeg=4, wideDeg=4, easeM=60)),
    ('The wall over the river', 11886, 11964, ('plan', 3700, -1260), 0, 50, dict(backM=4, liftM=4.2, riseM=0, downDeg=4, wideDeg=5, easeM=36)),
    ('The river from the brow', 12262, 12346, ('plan', 3000, -1590), 0, 50, dict(backM=4, liftM=4.2, riseM=0, downDeg=5, wideDeg=5, easeM=38)),
    ('Down to the boats', 12780, 12858, ('plan', 3300, -1410), 0, 58, dict(backM=4, liftM=3.6, riseM=0, downDeg=4, wideDeg=4, easeM=44)),
    ('Under the overhang’s end', 12950, 13030, ('plan', 2813, -1767), 0, 56, dict(backM=4, liftM=4.2, riseM=0, downDeg=5, wideDeg=4, easeM=40)),
    ('Tu Sản', 13536, 13630, ('plan', 2640, -2300), 120, 68, dict(backM=5, liftM=5, riseM=0, downDeg=4, wideDeg=5, easeM=50)),
    ('The river runs east', 13980, 14150, ('plan', 4300, -1140), 0, 56, dict(backM=5, liftM=4.2, riseM=0, downDeg=4, wideDeg=5, easeM=60)),
    ('A last look', 14690, 14750, ('plan', 4900, -800), 0, 40, dict(backM=2, liftM=2.6, riseM=0, downDeg=2, wideDeg=4, easeM=40)),
    ('Asleep on a buffalo', 17866, 17894, ('road', 17906, 9), 1, 30, dict(backM=0, wideDeg=-9, easeM=20)),
    ('Water wheels', 18996, 19050, ('road', 19068, -22), 4, 40, dict(backM=2, wideDeg=-4, easeM=34)),
]


def layby():
    """where the raised camera swings over the inner side of the ledge the rock stands back: (from, to)"""
    return [(a - 12, b + 6) for _, a, b, t, _, deg, _ in LOOKS if t[0] == 'plan' and deg > 41 and a != 14690]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); out = []
    for name, a, b, t, top, deg, more in LOOKS: la, lo = way.latlon(*C[river(*t[1:])]) if t[0] == 'plan' else way.at(*t[1:]); out.append({'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': top, 'maxDeg': deg, **more})
    # (only this route's block is written: the rest of the file stays as it is, to the letter)
    raw = open(p).read(); block = ' "mapileng": ' + json.dumps(out, indent=1, ensure_ascii=False).replace('\n', '\n ') + ',\n'
    if '"mapileng": [' in raw: a = raw.index(' "mapileng": ['); raw = raw[:a] + raw[raw.index('\n ],', a) + 4:].lstrip('\n')
    a = raw.index('{\n') + 2; raw = raw[:a] + block + raw[a:]; assert json.loads(raw)['mapileng'] == out; open(p, 'w').write(raw)
