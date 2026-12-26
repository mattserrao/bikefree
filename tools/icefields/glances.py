#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/icefields/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from icefields import way as W
from icefields.squeeze import ll, ROOT
# name, from, to, where: (metre, right of the road) or 'xy' and plan.py's metres; height over its foot; most degrees; what differs
TURNS = [('Herbert Lake', 1610, 1880, (2060, -130), 60, 34, dict(easeM=70, wideDeg=6, backM=3, liftM=1.5)), ('The fire lookout', 3700, 3890, (4060, 30), 20, 24, dict(easeM=50, wideDeg=-4, backM=0)), ('Down to Hector Lake', 6560, 6960, ('xy', 6300, -7130), 20, 60, dict(easeM=90, wideDeg=6, backM=5, liftM=3)),
         ('The Bow in many arms', 8240, 8620, (8900, -88), 4, 24, dict(easeM=80, wideDeg=4, backM=6, liftM=4.5, downDeg=3)), ('Helen Creek', 10960, 11095, (11130, 32), 12, 34, dict(easeM=45, wideDeg=2, backM=1)), ('Elk', 12090, 12330, (12450, -24), 3, 26, dict(easeM=60, wideDeg=-7, backM=0)), ('A grizzly and her cubs', 12560, 12670, (12704, 20), 4, 24, dict(easeM=40, wideDeg=-9, backM=0)), ('A moose in the pond', 12740, 12880, (12965, -52), 3, 36, dict(easeM=40, wideDeg=-10, backM=0)),
         ('The ice lets go', 13240, 13860, ('xy', 3040, -4420), 200, 56, dict(easeM=80, wideDeg=3, backM=7, liftM=.4, downDeg=-7)), ('Bow Lake opens', 15340, 15800, ('xy', -500, -1080), 60, 26, dict(easeM=90, wideDeg=6, backM=8, liftM=6, downDeg=1)), ('Along the bank', 15960, 16700, ('xy', -300, -1150), 40, 13, dict(easeM=110, wideDeg=4, backM=4, liftM=3.2)), ('Canoes on Bow Lake', 17350, 18380, ('xy', -650, -950), 40, 20, dict(easeM=120, wideDeg=4, backM=4, liftM=3.2)), ('The glacier over the water', 16780, 17230, ('xy', -1500, -1100), 180, 54, dict(easeM=90, wideDeg=5, backM=5, liftM=3)),
         ('The red-roofed lodge', 18520, 18840, (19010, -34), 12, 24, dict(easeM=70, wideDeg=-5, backM=1)), ('The tarn among the larches', 20180, 20400, (20560, -95), 6, 26, dict(easeM=60, wideDeg=4, backM=3, liftM=1.5)), ('Peyto Lake below', 23985, 24110, ('xy', -3900, 4600), 2, 22, dict(easeM=45, wideDeg=5, backM=5, liftM=5)), ('Bighorn', 21260, 21390, (21440, 11), 2, 22, dict(easeM=40, wideDeg=-8, backM=0))]


def block():
    out = []
    for n, a, b, at, top, most, o in TURNS: la, lo = ll(*at[1:]) if at[0] == 'xy' else W.at(*at); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': most, 'clearM': 120, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "icefields": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n'))); a = t.index(' "icefields"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]; json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
