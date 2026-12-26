#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/vik/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vik import plan
from vik import way
from vik.squeeze import ll, ROOT
# name, from, to, x, y (plan.py's metres), height looked at, most degrees, and what differs
TURNS = [('Skógafoss', 400, 585, *plan.FOSS['at'], 58, 56, dict(easeM=80, wideDeg=12, backM=4)), ('The turf farm of Skógar', 1030, 1110, 0, 0, 4, 18, dict(at=(1130, 26), easeM=35, wideDeg=-4, backM=0)), ('Horses along the fence', 1320, 1560, 0, 0, 2, 16, dict(at=(1640, 22), easeM=40, wideDeg=-6, backM=0)),
         ('Out through the falling water', 2086, 2150, 0, 0, 13, 34, dict(at=(2136, 15), easeM=36, wideDeg=8, backM=2)), ('The tongue of Sólheimajökull', 3560, 3980, -10110, 8420, 95, 42, dict(easeM=70, wideDeg=4, backM=2)), ('Down the Jökulsá', 5470, 5570, -9460, 6250, 2, 24, dict(easeM=40, wideDeg=6, backM=2)),
         ('The aeroplane on the sands', 6090, 6225, 0, 0, 5, 22, dict(at=(6260, 44), easeM=40, wideDeg=-6, backM=0)), ('Pétursey', 6900, 7120, -8060, 5190, 160, 30, dict(easeM=70, wideDeg=4, backM=2)),
         ('Dyrhólaey', 9560, 9900, -5500, 2560, 60, 16, dict(easeM=80, wideDeg=-10, backM=1)), ('Through the great arch', 10300, 10800, -5520, 2560, 48, 74, dict(easeM=80, wideDeg=2, backM=2, riseM=1.6)), ('Puffins below the columns', 11150, 11225, 0, 0, 1.2, 24, dict(at=(11242, -12.5), easeM=30, wideDeg=-12, backM=0)), ('Reynisfjall and the surf', 11900, 12250, -3050, 2250, 60, 40, dict(easeM=70, wideDeg=5, backM=2)),
         ('The trolls in the sea', 18420, 18800, *plan.STACKS['at'], 40, 22, dict(easeM=70, wideDeg=-8, backM=1, riseM=1.2)), ('The church on its hill', 19560, 19900, plan.CHURCH[0], plan.CHURCH[1], 56, 26, dict(easeM=60, wideDeg=-4, backM=1))]


def block():
    from vik import way as W; out = []
    for n, a, b, x, y, top, most, o in TURNS:
        if o is None: continue
        o = dict(o); la, lo = W.at(*o.pop('at')) if 'at' in o else ll(x, y); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': most, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "vik": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    if '"vik"' in t: a = t.index(' "vik"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index('{\n') + 2; t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
