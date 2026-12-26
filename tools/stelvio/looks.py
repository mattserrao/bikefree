#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/stelvio/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stelvio import ortler, way
PEAK, WALL, BELOW, FAN = ortler.PEAK[:2], (46.5313, 10.4590), (46.5316, 10.4745), (46.5318, 10.4690)
ORT = lambda n, a, b, most, **o: (n, a, b, PEAK, o.pop('top', -500), most, {**dict(backM=5, liftM=-.4, downDeg=-7, easeM=70, clearM=120), **o})
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The fort of Gomagoi', 6318, 6352, way.at(6372, 16), 12, 26, dict(backM=3, wideDeg=2, downDeg=-3, easeM=24)),
    ORT('The tip of the Ortler', 3480, 3860, 18, wideDeg=-12, downDeg=-5), ORT('The Ortler over the hay meadows', 8880, 9120, 14, wideDeg=-4), ORT('The Ortler burns', 9480, 9900, 16, wideDeg=-4), ORT('Over the roofs of Trafoi', 10060, 10360, 22, wideDeg=0), ORT('The face, close', 11240, 11740, 20, wideDeg=-8, downDeg=-9),
    ORT('A window in the woods', 12080, 12260, 18, wideDeg=6, downDeg=-9), ORT('Between the larches', 13830, 14070, 22, wideDeg=7, downDeg=-10), ORT('Weisser Knott', 14300, 14620, 34, wideDeg=8, downDeg=-10),
    ('The wall of bends', 17360, 17660, WALL, 40, 18, dict(backM=10, liftM=-.8, wideDeg=-24, downDeg=-4, easeM=50)), ('Franzenshöhe', 17800, 17900, WALL, 0, 16, dict(backM=7, wideDeg=-18, downDeg=-3, easeM=36)), ('All forty-eight', 18170, 18480, WALL, 60, 16, dict(backM=14, liftM=-1, wideDeg=-28, downDeg=-5, easeM=50)), ('Under the wall', 19050, 19270, WALL, 0, 16, dict(backM=6, wideDeg=-14, downDeg=-3, easeM=50)),
    ('Down over the bends', 20985, 21185, BELOW, 0, 66, dict(backM=3, liftM=20, downDeg=10, wideDeg=4, easeM=46)), ('Down again', 21930, 22070, BELOW, 0, 74, dict(backM=3, liftM=24, downDeg=10, wideDeg=4, easeM=40)), ('The whole ladder below', 22595, 22725, BELOW, 0, 70, dict(backM=3, liftM=26, downDeg=9, wideDeg=4, easeM=40)), ('One last look down', 23655, 23775, BELOW, 0, 72, dict(backM=3, liftM=26, downDeg=9, wideDeg=5, easeM=36)),
    ('Marmots on the snow', 18655, 18700, way.at(18702, -6.1 if way.uphill(18700) == 'left' else 6.1), 2.4, 30, dict(backM=3.6, wideDeg=-10, easeM=22)), ('The old roller', 19490, 19540, way.at(19542, -10.4), 1.5, 42, dict(backM=2.5, wideDeg=-6, easeM=22)),
    ('The bearded vulture', 20745, 20830, way.at(20860, -50 if way.uphill(20800) == 'right' else 50), 4, 15, dict(backM=3, wideDeg=-6, easeM=30)), ('Bread at bend fourteen', 19660, 19705, way.at(19716, 12), 1.5, 40, dict(backM=2.5, wideDeg=-6, easeM=22)),
]


def block():
    return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); t = open(p).read(); d = json.loads(t); i = t.index('"stelvio": ['); j = t.index(']', i)      # (no lists inside a glance)
    new = '"stelvio": ' + '\n'.join(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')).replace('\n', '\n '); open(p, 'w').write(t[:i] + new + t[j + 1:]); q = json.load(open(p)); assert {k: v for k, v in q.items() if k != 'stelvio'} == {k: v for k, v in d.items() if k != 'stelvio'}; print(len(q['stelvio']), 'looks')
