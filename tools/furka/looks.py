#!/usr/bin/env python3
"""Where the camera turns for the rider: writes this route's block of tools/sights/glances.json, and no other (python3 tools/furka/looks.py, then the scene script)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from furka import belvedere, galenstock as G, plan, way
at = lambda x, y: way.ll(x, y); FALL, BEL, WALL, BENDS, DOWN = at(2262, 4900), (46.576667, 8.388364), at(2600, 4862), at(2900, 4640), at(1500, 3700)
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The young Rhône', 3895, 3975, way.at(4030, 27), -6, 34, dict(backM=4, liftM=3, downDeg=3, wideDeg=2, easeM=40)), ('The Rhône in its gorge', 4690, 4775, way.at(4850, 25), -6, 30, dict(backM=4, liftM=3, downDeg=3, wideDeg=2, easeM=40)),
    ('The ice over Gletsch', 6170, 6345, at(2500, 4860), 40, 14, dict(backM=5, wideDeg=-16, easeM=60)), ('Where the ice stood in 1600', 6410, 6432, way.at(6436, -10.5), 3, 34, dict(backM=3, wideDeg=-4, easeM=24)),
    ('The ice fall', 7230, 7420, at(2450, 4830), 0, 16, dict(backM=5, wideDeg=-18, easeM=60)), ('Ice, hotel and bends', 7650, 7790, at(2450, 4830), 0, 24, dict(backM=5, wideDeg=-14, easeM=50)), ('Up the glacier', 8660, 8840, at(2430, 4830), 0, 26, dict(backM=5, wideDeg=-12, easeM=60)), ('The great fall of the Rhone Glacier', 9660, 9790, FALL, -20, 34, dict(backM=5, wideDeg=-2, easeM=60)),
    ('The blue wall', 12960, 13098, WALL, 11, 26, dict(backM=7, liftM=-.4, downDeg=-8, wideDeg=-10, easeM=50)), ('Hotel Belvédère', 13680, 13780, BEL, 14, 14, dict(backM=5, liftM=-.3, downDeg=-6, wideDeg=-12, easeM=40)),
    ('Down over the bends', 13330, 13450, at(3150, 4350), 0, 60, dict(backM=3, liftM=20, downDeg=9, wideDeg=4, easeM=44)), ('All the way to Gletsch', 14310, 14395, at(2000, 3900), 0, 66, dict(backM=3, liftM=27, downDeg=6, wideDeg=5, easeM=40)),
    ('The Galenstock', 16230, 16420, G.PEAK[:2], 200, 26, dict(backM=4, wideDeg=-6, easeM=70)),
]


def block(): return [{'name': n, 'fromM': a, 'toM': b, 'lat': round(float(p[0]), 7), 'lon': round(float(p[1]), 7), 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]


if __name__ == '__main__':
    p = os.path.join(way.ROOT, 'tools/sights/glances.json'); t = open(p).read(); d = json.loads(t); i = t.index('"furka": ['); j = t.index(']', i)      # (no lists inside a glance)
    new = '"furka": ' + '\n'.join(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')).replace('\n', '\n '); open(p, 'w').write(t[:i] + new + t[j + 1:]); q = json.load(open(p)); assert {k: v for k, v in q.items() if k != 'furka'} == {k: v for k, v in d.items() if k != 'furka'}; print(len(q['furka']), 'looks')
