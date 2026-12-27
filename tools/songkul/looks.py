#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/songkul/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from songkul import plan, way
WALL = way.at(9900); LOW = way.at(10600); FIRST = way.at(28600, -900); BAY = way.at(29700, -1100); FAR = way.at(30600, -1500)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The wall of bends', 6180, 6420, WALL, 60, 24, dict(backM=6, liftM=1.2, wideDeg=-4, downDeg=-5, easeM=70, clearM=700)),
    ('Down over the bends', 14470, 14590, LOW, 0, 96, dict(backM=3, liftM=15, downDeg=9, wideDeg=6, easeM=60)),
    ('The last look down', 15560, 15680, LOW, 0, 110, dict(backM=3, liftM=12, downDeg=8, wideDeg=4, easeM=50)),
    ('The eagle hunter', 18625, 18668, way.at(18690, -11), 4, 34, dict(backM=2.5, wideDeg=-10, upDeg=2, easeM=26)),
    ('The swing', 20752, 20792, way.at(20812, -17), 2.5, 34, dict(backM=2.5, wideDeg=-8, easeM=28)),
    ('Rolling the felt', 20826, 20853, way.at(20866, 12), .6, 34, dict(backM=2.5, wideDeg=-14, easeM=22)),
    ('Milk for the lowlands', 21800, 21826, way.at(21840, 10.5), 1, 34, dict(backM=2.5, wideDeg=-16, easeM=24)),
    ('The foals', 22280, 22330, way.at(22365, -17), 1, 34, dict(backM=2.5, wideDeg=-12, easeM=30)),
    ('The gallop', 23520, 24080, way.at(23900, 14), 1, 0, dict(backM=2.5, liftM=.9, wideDeg=4, easeM=60)),
    ('The tarn', 25690, 25790, way.at(25800, -70), 0, 40, dict(backM=3, liftM=3, downDeg=2, wideDeg=-4, easeM=50)),
    ('First sight of the lake', 26640, 27120, FIRST, 0, 30, dict(backM=4, liftM=5, downDeg=0, wideDeg=2, easeM=90)),
    ('Beside the water', 27960, 29420, BAY, 0, 27, dict(backM=3, liftM=3.6, downDeg=3, wideDeg=5, easeM=110)),
    ('The wide lake', 29680, 30440, FAR, 0, 38, dict(backM=4, liftM=5, downDeg=4, wideDeg=6, easeM=100)),
    ('The yurts in the bay', 30640, 31000, way.at(way.END - 72, -172), 0, 38, dict(backM=3, liftM=4, downDeg=2, wideDeg=5, easeM=70)),
]


def block(): return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); t = open(p).read(); d = json.loads(t); i = t.index('"songkul": ['); j = t.index(']', i)
    new = '"songkul": ' + '\n'.join(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')).replace('\n', '\n '); open(p, 'w').write(t[:i] + new + t[j + 1:]); q = json.load(open(p)); assert {k: v for k, v in q.items() if k != 'songkul'} == {k: v for k, v in d.items() if k != 'songkul'}; print(len(q['songkul']), 'looks')
