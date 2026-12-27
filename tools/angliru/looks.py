#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/angliru/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from angliru import plan as P, way as W
RAMP = W.at(10540)
LOOKS = [
    ('Out of the cloud', 8640, 8860, RAMP, 20, 24, dict(backM=6, liftM=1.5, wideDeg=-6, downDeg=-3, easeM=60)),
    ('The Cueña above', 9230, 9330, RAMP, 20, 44, dict(backM=6, liftM=1.5, wideDeg=2, downDeg=-3, easeM=40)),
    ('Down on the road just climbed', 10476, 10576, W.at(9640), 0, 92, dict(backM=2, liftM=10, downDeg=9, wideDeg=-14, easeM=34)),
    ('The gate of El Aviru', 11150, 11225, W.at(P.GATE), 12, 20, dict(backM=4, liftM=.5, wideDeg=0, downDeg=-5, easeM=30)),
    ('The sea of cloud', 12160, 12240, W.at(5200), 0, 100, dict(backM=3, liftM=6, downDeg=4, wideDeg=8, easeM=36)),
]


def block(): return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]


if __name__ == '__main__':
    p = os.path.join(W.ROOT, 'tools/sights/glances.json'); t = open(p).read(); d = json.loads(t); new = json.dumps(block(), ensure_ascii=False, indent=1).replace('\n', '\n ')
    if '"angliru": [' in t: i = t.index('"angliru": ['); j = t.index('\n ]', i) + 3; t = t[:i] + '"angliru": ' + new + t[j:]
    else: i = t.rindex(']'); t = t[:i + 1] + ',\n "angliru": ' + new + t[i + 1:]
    open(p, 'w').write(t); q = json.load(open(p)); assert {k: v for k, v in q.items() if k != 'angliru'} == {k: v for k, v in d.items() if k != 'angliru'}; print(len(q['angliru']), 'looks')
