#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/aoraki/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aoraki import plan
from aoraki.plan import ll, ROOT
UP = lambda n, a, b, most, down, wide, **o: (n, a, b, None, -600, most, {'backM': 5, 'liftM': -.4, 'downDeg': down, 'wideDeg': wide, 'easeM': 80, **o})      # (at the mountain, looking up to its head)
AT = lambda n, a, b, at, top, most, **o: (n, a, b, at, top, most, {'easeM': 40, 'backM': 0, 'wideDeg': -4, **o})
TURNS = [UP('First light on Aoraki', 420, 900, 16, -1, -16), AT('Pukaki', 1080, 1230, (1330, 260), 0, 46, easeM=60, wideDeg=4, backM=2, riseM=2.2), AT('The chapel by the lake', 1900, 2030, (2080, 46), 1, 30, easeM=50, wideDeg=-8), AT('Out over the lake', 3000, 3200, (3300, 260), 0, 44, easeM=70, wideDeg=4, backM=2, riseM=2.4),
         AT('The yards', 6680, 6770, (6796, 27), 1, 26, easeM=40), AT('The flock', 8080, 8230, (8300, 26), 1, 20, easeM=50, wideDeg=-6), AT('The stone', 12860, 12915, (12930, 16), 3, 20, easeM=30), AT('A hundred arms', 14340, 14640, (14900, 260), 0, 44, easeM=80, wideDeg=5, backM=2, riseM=3.0), AT('Kea at work', 15720, 15752, (15764, 9), 1, 16, easeM=26, wideDeg=-14),
         UP('Over the lupins', 17500, 18000, 14, -2, -14), UP('The mountain twice', 20180, 20560, 32, 1, -6, riseM=1.6, liftM=0), AT('The ski planes', 23440, 23548, (23582, 38), 1, 30, easeM=50, wideDeg=-6), UP('Aoraki over the airfield', 24260, 24480, 40, -5, -8), UP('Between the lodges', 25240, 25560, 24, -6, 0), UP('Aoraki from the village', 25900, 26240, 24, -8, 2), UP('Ice falls', 26960, 27860, 10, -9, 3, easeM=120)]


def block():
    from aoraki import way as W; out = []
    for n, a, b, at, top, most, o in TURNS:
        la, lo = ll(*plan.PEAK[:2]) if at is None else W.at(at[0], at[1] if (n not in ('The yards', 'The stone')) else -at[1]); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': most, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "aoraki": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n'))); a = t.index(' "aoraki"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]; json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
