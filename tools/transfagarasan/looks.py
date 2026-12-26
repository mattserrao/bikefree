#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/transfagarasan/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from transfagarasan import plan, way
from transfagarasan.life import BEAR
FALL = plan.ll(*plan.fall(18, 0)); LADDER = way.at(28800); LOW = way.at(26000); LAKE = plan.ll(*plan.LAKE)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The walled church', 640, 690, way.at(705, 38), 12, 34, dict(backM=2, wideDeg=2, easeM=30)), ('The mill', 5690, 5722, way.at(5742, 31), 2, 42, dict(backM=2.5, wideDeg=-4, easeM=26)), ('The fold in the beeches', 10500, 10544, way.at(10574, -15), 1, 36, dict(backM=2.5, wideDeg=-4, easeM=26)),
    ('The bear', BEAR[0] - 40, BEAR[0] - 7, way.at(BEAR[0], -7.4 if BEAR[1] == 'left' else 7.4), 1, 34, dict(backM=2.5, wideDeg=-14, easeM=20)),
    ('The Bâlea fall', 22690, 22840, FALL, 40, 34, dict(backM=3, liftM=2, wideDeg=-18, downDeg=0, easeM=40)), ('Under the chalet', 22900, 23150, FALL, 30, 52, dict(backM=2, liftM=13, wideDeg=-10, downDeg=5, easeM=50)),
    ('The whole ladder', 23560, 23810, LADDER, 60, 26, dict(backM=8, liftM=24, wideDeg=-36, downDeg=-11, easeM=60)), ('The ladder, close', 24850, 25060, LADDER, 30, 24, dict(backM=5, liftM=14, wideDeg=-24, downDeg=-12, easeM=50)),
    ('Down over the bends', 27990, 28070, LOW, 0, 120, dict(backM=3, liftM=34, downDeg=13, wideDeg=8, easeM=40)), ('The whole road below', 29560, 29650, LOW, 0, 150, dict(backM=3, liftM=42, downDeg=15, wideDeg=8, easeM=40)),
    ('The lake', 30484, round(way.END) - 1, LAKE, 0, 58, dict(backM=3, liftM=3.5, wideDeg=4, easeM=12)),
]


def block(): return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); t = open(p).read(); d = json.loads(t); i = t.index('"transfagarasan": ['); j = t.index(']', i)
    new = '"transfagarasan": ' + '\n'.join(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')).replace('\n', '\n '); open(p, 'w').write(t[:i] + new + t[j + 1:]); q = json.load(open(p)); assert {k: v for k, v in q.items() if k != 'transfagarasan'} == {k: v for k, v in d.items() if k != 'transfagarasan'}; print(len(q['transfagarasan']), 'looks')
