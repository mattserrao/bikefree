#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/lemmon/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lemmon import way as W
from lemmon.squeeze import ll, ROOT
# name, from, to, where: (metre, right of the road) or 'xy' and plan.py's metres; height over its foot; most degrees; what differs
TURNS = [('The mission', 330, 440, (505, 50), 9, 30, dict(easeM=50, wideDeg=-4, backM=0)), ('Last night’s rain', 10950, 11098, (11117, 30), 13, 62, dict(easeM=55, wideDeg=8, backM=4, liftM=.8)), ('The tower on the bend', 13640, 13850, (14020, 22), 18, 26, dict(easeM=70, wideDeg=2, backM=2, downDeg=-2)),
         ('The gate of hoodoos', 14990, 15110, (15234, 0), 20, 14, dict(easeM=60, wideDeg=5, backM=5, liftM=.5, downDeg=-5)), ('The desert opens', 15400, 15590, ('xy', -500, -5600), 0, 52, dict(easeM=60, wideDeg=4, backM=6, liftM=5, downDeg=7)), ('Balloons over the desert', 15700, 15880, ('xy', -900, -3600), 60, 44, dict(easeM=60, wideDeg=3, backM=6, liftM=4, downDeg=3)),
         ('The whole desert', 16100, 16330, ('xy', -1500, -5200), 0, 66, dict(easeM=70, wideDeg=6, backM=8, liftM=9, downDeg=9)), ('Rose Canyon Lake', 17120, 17330, (17380, -70), 4, 40, dict(easeM=60, wideDeg=4, backM=3, liftM=2.2)), ('Back at the hoodoos', 17740, 17900, ('xy', 300, 40), 20, 60, dict(easeM=60, wideDeg=2, backM=3, liftM=3)), ('A black bear', 21020, 21105, (21143, 13), 2, 26, dict(easeM=35, wideDeg=-9, backM=0)), ('Desert from the aspens', 23000, 23200, ('xy', -900, -2600), 0, 50, dict(easeM=70, wideDeg=4, backM=4, liftM=4, downDeg=4)),
         ('The fire lookout', 24540, 24640, (24690, -30), 20, 26, dict(easeM=50, wideDeg=0, backM=0, liftM=.6)), ('The bears', 21050, 21122, (21143, 13), 2, 22, dict(easeM=40, wideDeg=-10, backM=0)), ('Molino Creek', 5020, 5098, (5120, -26), 0, 30, dict(easeM=45, wideDeg=2, backM=2, liftM=3.2, downDeg=7)), ('A giant cookie', 26045, 26085, (26111, 13), 8, 12, dict(easeM=28, wideDeg=-6, backM=0, downDeg=-3))]


def block():
    out = []
    for n, a, b, at, top, most, o in TURNS: la, lo = ll(*at[1:]) if at[0] == 'xy' else W.at(*at); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': most, 'clearM': 120, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "lemmon": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    if ' "lemmon"' in t: a = t.index(' "lemmon"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index(' "icefields"'); t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
