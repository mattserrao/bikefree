#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/tourmalet/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tourmalet import plan, way
from tourmalet.peak import PEAK
P, UPPER, DOWN = PEAK[:2], way.at(17400), way.at(14900)
PIC = lambda n, a, b, most, **o: (n, a, b, P, o.pop('top', 0), most, {**dict(backM=5, liftM=1.5, downDeg=-5, easeM=50, clearM=110), **o})
LOOKS = [
    ('Sainte-Marie’s castle', 690, 830, plan.ll(*plan.CASTLE[:2]), 12, 30, dict(backM=3, wideDeg=-8, downDeg=-3, easeM=40)), ('The mill on the Bastan', plan.MILL - 60, plan.MILL - 16, way.at(plan.MILL, -31), 1, 44, dict(backM=2.5, liftM=2, wideDeg=-2, easeM=26)),
    ('The smith and the broken fork', plan.FORGE - 34, plan.FORGE - 8, way.at(plan.FORGE, 10), 1, 46, dict(backM=2, wideDeg=-10, easeM=22)),
    ('The old bridge', plan.BRIDGE - 62, plan.BRIDGE - 18, way.at(plan.BRIDGE, -23), 5, 34, dict(backM=3, liftM=1.6, wideDeg=0, downDeg=-1, easeM=26)),
    PIC('The first sight of the Pic', 8580, 8800, 24, wideDeg=-26, liftM=3, downDeg=-13), ('The whole climb ahead', 12980, 13380, UPPER, 40, 20, dict(backM=8, liftM=5, wideDeg=-22, downDeg=-4, easeM=60)),
    PIC('The Pic du Midi', 15610, 15720, 30, wideDeg=0, downDeg=-11), PIC('The flock and the Pic', 15735, 15872, 56, wideDeg=8, liftM=3.5, downDeg=-11, easeM=34), PIC('Under the Pic', 16310, 16540, 34, wideDeg=5, downDeg=-15),
    ('Back down the valley', 17430, 17620, DOWN, 0, 125, dict(backM=3, liftM=26, downDeg=12, wideDeg=6, easeM=46)), PIC('The Pic over the pass', 18420, 18732, 48, wideDeg=7, liftM=3.6, downDeg=-11, easeM=40),
]


def block(): return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); t = open(p).read(); d = json.loads(t); i = t.index('"tourmalet": ['); j = t.index(']', i)
    new = '"tourmalet": ' + '\n'.join(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')).replace('\n', '\n '); open(p, 'w').write(t[:i] + new + t[j + 1:]); q = json.load(open(p)); assert {k: v for k, v in q.items() if k != 'tourmalet'} == {k: v for k, v in d.items() if k != 'tourmalet'}; print(len(q['tourmalet']), 'looks')
