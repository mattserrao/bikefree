#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/dynjandi/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dynjandi import land
from dynjandi.squeeze import ll, ROOT
# name, from, to, x, y (plan.py's metres), height looked at over the ground there, most degrees, and what differs
_f = land.fall_xy(60, 0)
FOSS = lambda n, a, b, most, **o: (n, a, b, *_f, 74, most, dict(o))
TURNS = [('The hot pool', 560, 622, 0, 0, 1, 24, dict(at=(630, -19), easeM=26, wideDeg=-8, backM=0)), ('Horses along the fence', 1160, 1400, 0, 0, 2, 16, dict(at=(1480, 20), easeM=40, wideDeg=-6, backM=0)), ('A brook in its niche', 1800, 1925, 0, 0, 9, 26, dict(at=(1950, -40), easeM=40, wideDeg=0, backM=1)), ('Water down the hillside', 2900, 3060, 0, 0, 14, 30, dict(at=(3080, -60), easeM=45, wideDeg=-2, backM=1)),
         ('The old fold', 4580, 4690, 0, 0, 2, 26, dict(at=(4700, 38), easeM=40, wideDeg=-6, backM=0, riseM=1.6)), ('Between two tarns', 5800, 5930, 0, 0, 1, 34, dict(at=(5960, -120), easeM=45, wideDeg=2, backM=1, riseM=1.5)), ('The refuge', 7510, 7585, 0, 0, 3, 18, dict(at=(7600, 25), easeM=30, wideDeg=-6, backM=0)),
         ('The stone man', 10130, 10235, 0, 0, 7, 22, dict(at=(10250, 24), easeM=40, wideDeg=-6, backM=0)), ('The sky in the tarn', 12500, 12800, 0, 0, 2, 42, dict(at=(12860, -170), easeM=60, wideDeg=4, backM=2, riseM=1.2)), ('Out over Arnarfjörður', 15200, 15620, -1500, 1300, 0, 46, dict(easeM=70, wideDeg=2, backM=2, riseM=2)),
         ('A fox', 16100, 16150, 0, 0, 1, 16, dict(at=(16160, 11.5), easeM=20, wideDeg=-14, backM=0)), ('Swans on Afréttarvatn', 17280, 17420, 0, 0, 1, 38, dict(at=(17450, -90), easeM=50, wideDeg=0, backM=1, riseM=1.4)),
         ('A brook from the snow', 19210, 19350, 0, 0, 14, 26, dict(at=(19380, 44), easeM=40, wideDeg=2, backM=1)),
         FOSS('First sight of Dynjandi', 19700, 19920, 50, easeM=50, wideDeg=5, backM=3), FOSS('Dynjandi over the valley', 20260, 20620, 36, easeM=70, wideDeg=0, backM=2), FOSS('Dynjandi from the last slope', 21150, 21330, 56, easeM=60, wideDeg=-2, backM=1), FOSS('Dynjandi, nearer', 21650, 21930, 24, easeM=60, wideDeg=-2, backM=1), FOSS('Under the veil', 21990, 22235, 54, easeM=60, wideDeg=2, backM=2)]


def block():
    from dynjandi import way as W; out = []
    for n, a, b, x, y, top, most, o in TURNS:
        if o is None: continue
        o = dict(o); la, lo = W.at(*o.pop('at')) if 'at' in o else ll(x, y); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': most, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "dynjandi": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    if '"dynjandi"' in t: a = t.index(' "dynjandi"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index('{\n') + 2; t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
