#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/iten/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from iten import way
# name, from, to, the metre and the metres right of the road it looks at, that thing's top (m), most degrees, and what differs
TURNS = [('First look into the valley', 9640, 9800, 9720, 4000, 1200, 34, dict(easeM=70, wideDeg=2, backM=2, liftM=4, downDeg=4)), ('Over the red bends', 11180, 11330, 11250, 3000, 1250, 34, dict(easeM=70, wideDeg=2, backM=2, liftM=5, downDeg=5)),
         ('Tambach’s track', 13740, 13870, 13905, -52, 0, 40, dict(easeM=50, wideDeg=2, backM=2, liftM=6, downDeg=5)), ('The valley beyond Tambach', 14160, 14330, 14250, 4000, 1200, 40, dict(easeM=70, wideDeg=2, backM=3, liftM=5, downDeg=4)),
         ('School at break', 15580, 15650, 15675, -32, 0, 26, dict(easeM=30, wideDeg=-4, backM=0, liftM=1, downDeg=2)), ('The edge', 18300, 18620, 18500, 2600, 1300, 46, dict(easeM=90, wideDeg=4, backM=3, liftM=7, downDeg=9)),
         ('The waterfall', 20330, 20700, 20900, -150, 2260, 30, dict(easeM=90, wideDeg=6, backM=6, liftM=.6, downDeg=-9)), ('The thirty', 22700, 23100, 23500, 14, 0, 10, dict(easeM=60, wideDeg=-6, backM=0, liftM=.6, downDeg=1)),
         ('The great drop', 24560, 24900, 24760, 3000, 1250, 48, dict(easeM=100, wideDeg=4, backM=4, liftM=9, downDeg=10)), ('Round the edge', 25200, 25380, 25330, 3000, 1250, 48, dict(easeM=80, wideDeg=4, backM=3, liftM=7, downDeg=8)),
         ('The last look-out', 26620, 26800, 26710, 3500, 1250, 48, dict(easeM=80, wideDeg=4, backM=4, liftM=9, downDeg=8))]


def main():
    f = os.path.join(way.ROOT, 'tools/sights/glances.json'); g = json.load(open(f)); out = []
    for name, a, b, m, right, top, deg, o in TURNS: la, lo = way.at(m, right); out.append({'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': top, 'maxDeg': deg, **o})
    t = open(f).read(); block = json.dumps({'iten': out}, indent=1, ensure_ascii=False)[2:-2]      # (put in as text: every other route's lines stay as they are)
    if 'iten' in g: i = t.index('\n "iten": ['); j = t.index('\n ]', i) + 3; t = t[:i] + '\n' + block + t[j:]
    else: j = t.rindex('\n}'); t = t[:j] + ',\n' + block + t[j:]
    assert {k: v for k, v in json.loads(t).items() if k != 'iten'} == {k: v for k, v in g.items() if k != 'iten'}; open(f, 'w').write(t); print(len(out), 'turns')


if __name__ == '__main__': main()
