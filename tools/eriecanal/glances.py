#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/eriecanal/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eriecanal import AQ, way
from eriecanal.layout import LOCK, STORE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# name, from, to, (metre, right of the road) looked at, height looked at, most degrees, and what differs
TURNS = [('The octagon house', 404, 446, (452, 23), 8, 26, dict(easeM=18, wideDeg=-4, backM=1)), ('The giant pumpkin', 2120, 2190, (2196, 14), 5, 22, dict(easeM=26, wideDeg=-6, backM=1)), ('The pumpkin regatta', 2640, 2790, (2800, -13), 2, 26, dict(easeM=40, wideDeg=-8, backM=1, riseM=1.6)),
         ('The lock', 3990, 4070, (4066, -14), 2, 42, dict(easeM=32, wideDeg=2, backM=1, riseM=2.6)), ('The wide water', 4600, 4880, (4960, -60), 6, 34, dict(easeM=70, wideDeg=2, backM=2, riseM=1.6)), ('The mill at Amboy', 14842, 14864, (14912, -22), 10, 6, dict(easeM=10, wideDeg=0, backM=0)),
         ('Over the aqueduct', AQ - 86, AQ + 92, (AQ + 20, -420), 0, 80, dict(easeM=52, wideDeg=4, backM=27, liftM=5.5, downDeg=9)), ('The aqueduct ahead', 19640, 20330, (AQ, -8), 126, 14, dict(easeM=90, wideDeg=-20, backM=2, riseM=1.0)), ('The arches', 20550, 20790, (AQ - 4, -8), 124, 118, dict(easeM=62, wideDeg=-12, backM=2, riseM=1.2))]


def block():
    W = way(); out = []
    for n, a, b, at, top, most, o in TURNS: la, lo = W.at(*at); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': top if top < 100 else top - 114, 'maxDeg': most, 'clearM': 0, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "eriecanal": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    if '"eriecanal"' in t: a = t.index(' "eriecanal"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index('{\n') + 2; t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
