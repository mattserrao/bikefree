#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/nuwaraeliya/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nuwaraeliya import plan as P, way as W
FALL, VIA, FAC, HOT = P.fall_xy(30, 0), tuple(P.BRIDGE_MID[:2]), P.FACTORY['xy'], P.HOTEL['xy']; by = lambda m, lat: W.xy(m, lat)
# name, from, to, place, height looked at over the ground there, most degrees, and what differs
TURNS = [('Ramboda Falls', 1030, 1400, FALL, 118, 40, dict(easeM=60, wideDeg=8, backM=6, liftM=-1.3, downDeg=-7)), ('Ramboda Falls, close', 1760, 1890, FALL, 118, 38, dict(easeM=40, wideDeg=16, backM=7, liftM=-1.4, downDeg=-11)), ('Down on the falls', 2280, 2330, FALL, 118, 50, dict(easeM=30, wideDeg=4, backM=3)),
         ('The blue train', 7830, 7960, by(7900, 16), 2, 26, dict(easeM=40, wideDeg=2, backM=1, riseM=1.5)), ('The viaduct', 8360, 8730, VIA, 6, 72, dict(easeM=60, wideDeg=4, backM=2, liftM=4, downDeg=5)), ('The tea factory', 8080, 8230, FAC, 10, 24, dict(easeM=40, wideDeg=-16, backM=0)),
         ('Labookellie', 9000, 9090, FAC, 9, 34, dict(easeM=30, wideDeg=4, backM=2)), ('A brook by the road', 5390, 5455, by(5480, 22), 9, 28, dict(easeM=30, wideDeg=4, backM=1)), ('A brook in the tea', 7070, 7130, by(7160, -22), 8, 28, dict(easeM=30, wideDeg=4, backM=1)), ('A pot of tea', 11890, 11972, by(11990, 19), 3, 34, dict(easeM=30, wideDeg=4, backM=1)), ('Kites over the tea', 10130, 10230, by(10270, 40), 22, 24, dict(easeM=35, wideDeg=2, backM=1, upDeg=4)), ('The garden', 20296, 20440, HOT, 6, 56, dict(easeM=45, outM=3, wideDeg=-2, backM=1)), ('Monkeys on the wall', 12770, 12815, by(12830, 5.4), 1, 12, dict(easeM=18, wideDeg=-14, backM=0)), ('Deer in the mist', 16350, 16400, by(16420, 11), 1, 16, dict(easeM=20, wideDeg=-12, backM=0)), ('The hill club', 20020, 20250, HOT, 7, 18, dict(easeM=60, wideDeg=-12, backM=0))]


def block():
    out = []
    for n, a, b, (x, y), top, most, o in sorted(TURNS, key=lambda q: q[1]): la, lo = W.ll(x, y); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(la, 6), 'lon': round(lo, 6), 'topM': top, 'maxDeg': most, 'backM': 2, 'clearM': 90 if top > 5 else 20, 'wideDeg': 0, 'easeM': 40, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(W.ROOT, 'tools/sights/glances.json'); raw = open(p, encoding='utf8').read(); new = ' "nuwaraeliya": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    i = raw.index(' "nuwaraeliya": ['); j = raw.index('\n ]', i) + 3; raw = raw[:i] + new + raw[j:]; json.loads(raw); open(p, 'w', encoding='utf8').write(raw); print(len(TURNS), 'turns')
