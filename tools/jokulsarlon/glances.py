#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/jokulsarlon/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jokulsarlon import plan
from jokulsarlon.ice import ROLL
from jokulsarlon.squeeze import ll, ROOT
# name, from, to, x, y (plan.py's metres), height looked at, most degrees, and what differs
TURNS = [('The turf church of Hof', 380, 440, 0, 0, 4, 20, dict(at=(470, -25), easeM=30, wideDeg=-6, backM=0)), ('Horses along the fence', 1160, 1420, 0, 0, 2, 16, dict(at=(1500, -20), easeM=40, wideDeg=-6, backM=0)),
         ('Down the Stigá', 2470, 2600, -10900, -9800, 4, 20, dict(easeM=40, wideDeg=8, backM=2)), ('The tongue of Kvíárjökull', 5080, 5420, -8900, -7060, 70, 24, dict(easeM=70, wideDeg=4, backM=2)),
         ('Svartifoss', 4030, 4200, *plan.FALL['at'], 44, 34, dict(easeM=50, wideDeg=-2, backM=1)), ('The wreck on the sands', 9230, 9385, 0, 0, 16, 20, dict(at=(9420, 40), easeM=45, wideDeg=-4, backM=0)),
         ('Over Fjallsárlón to the wall of ice', 11020, 11420, -6500, -2100, 45, 40, dict(easeM=80, wideDeg=6, backM=3)), ('The still lagoon', 11800, 12080, -6500, -1700, 45, 46, dict(easeM=70, wideDeg=5, backM=3)), ('The front of Breiðamerkurjökull', 13180, 13480, -3700, 100, 40, 26, dict(easeM=70, wideDeg=5, backM=2)),
         ('First sight of the lagoon', 15800, 16080, -1500, 500, 4, 22, dict(easeM=70, wideDeg=5, backM=2, riseM=2.2)), ('Ice beside the road', 17000, 17320, -900, 260, 6, 26, dict(easeM=70, wideDeg=5, backM=2)), ('A berg turns over', 18120, 18340, ROLL['x'], ROLL['y'], 12, 40, dict(easeM=45, wideDeg=5, backM=2, riseM=1.4)),
         ('Out to the black beach', 18590, 18760, 250, -60, 0, 0, None), ('Seals on a floe', 18800, 18890, 0, 0, 1, 24, dict(at=(18905, -46), easeM=30, wideDeg=-5, backM=0)), ('The lagoon and its glacier', 19080, 19330, -1300, 900, 20, 42, dict(easeM=60, wideDeg=6, backM=3))]


def block():
    from jokulsarlon import way as W; out = []
    for n, a, b, x, y, top, most, o in TURNS:
        if o is None: continue
        o = dict(o); la, lo = W.at(*o.pop('at')) if 'at' in o else ll(x, y); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': most, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "jokulsarlon": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    if '"jokulsarlon"' in t: a = t.index(' "jokulsarlon"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index('{\n') + 2; t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS) - 1, 'turns')
