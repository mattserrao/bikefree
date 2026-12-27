#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/tremola/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tremola import lucendro as G, plan, way
at = way.xy; ll = way.ll
MIDDLE, LOW, HIGH_, FOOT = ll(-2640, 1800), ll(-2560, 1640), ll(-2720, 2000), ll(-2420, 1500)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The staircase from below', 7440, 7625, MIDDLE, 10, 46, dict(backM=5, liftM=5, downDeg=-3, wideDeg=-6, easeM=60)),
    ('Within the staircase', 8990, 9050, LOW, 0, 90, dict(backM=3, liftM=24, downDeg=8, wideDeg=4, easeM=40)),
    ('Down over the bends', 10530, 10600, ll(-2560, 1650), 0, 80, dict(backM=3, liftM=30, downDeg=8, wideDeg=2, easeM=44)),
    ('Pizzo Lucendro', 11290, 11440, G.PEAK[:2], 200, 24, dict(backM=4, wideDeg=-8, easeM=60)),
    ('The hospice and its lake', 11800, 11900, G.PEAK[:2], 120, 40, dict(backM=4, liftM=2.2, wideDeg=-2, easeM=50)),
]


def block(): return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); t = open(p).read(); d = json.loads(t); i = t.index('"tremola": ['); j = t.index(']', i)      # (no lists inside a glance)
    new = '"tremola": ' + '\n'.join(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')).replace('\n', '\n '); open(p, 'w').write(t[:i] + new + t[j + 1:]); q = json.load(open(p)); assert {k: v for k, v in q.items() if k != 'tremola'} == {k: v for k, v in d.items() if k != 'tremola'}; print(len(q['tremola']), 'looks')
