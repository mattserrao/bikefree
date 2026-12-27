#!/usr/bin/env python3
"""The camera turns of Cape Point, put into tools/sights/glances.json (only this route's block; the file is every route's).      python3 tools/capepoint/glances.py && python3 tools/southafrica_scenes.py capepoint"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from capepoint import plan as P, way as W
from capepoint.life import off
F = os.path.join(W.ROOT, 'tools/sights/glances.json')
def g(name, a, b, to, **o): la, lo = to if isinstance(to, tuple) and abs(to[0]) < 90 and to[0] < 0 else W.at(*to); return {'name': name, 'fromM': a, 'toM': b, 'lat': round(la, 6), 'lon': round(lo, 6), 'topM': 2, 'maxDeg': 20, 'backM': 2, 'clearM': 0, 'wideDeg': 0, 'easeM': 34, **o}
LIST = [g('Penguins on the rocks', 2600, 2665, (2700, -24), topM=0, maxDeg=34, liftM=2.4, downDeg=5, backM=2, easeM=36), g('The colony on its beach', 2835, 2900, (2925, -46), topM=0, maxDeg=46, liftM=4.5, downDeg=9, backM=3, wideDeg=4, easeM=40), g('Baboons on the wall', 9270, 9560, (9640, -4.6), topM=1, maxDeg=9, wideDeg=-10, backM=0, easeM=60), g('Back over False Bay', 12585, 12640, (11900, -900), topM=0, maxDeg=74, liftM=4, downDeg=3, backM=3, wideDeg=6, easeM=44),
        g('Through the arch', 16010, 16042, (16062, 21), topM=6, maxDeg=36, easeM=26), g('The light', 17560, 17700, P.LIGHT, topM=60, maxDeg=16, wideDeg=-20, backM=0, easeM=60), g('Ostriches', 18200, 18480, (18560, 11), topM=2, maxDeg=11, wideDeg=-2, easeM=70), g('The Dias Cross', 20060, 20120, (P.CROSS[0], P.CROSS[1]), topM=12, maxDeg=30, easeM=36), g('Flamingos', 21655, 21715, (21760, 58), topM=0, maxDeg=44, liftM=3.4, downDeg=4, backM=2, easeM=36),
        g('The wreck, and what sails behind it', 22700, 22900, tuple(off(22750, 186, 700)), topM=0, maxDeg=62, liftM=6, downDeg=2, backM=2, wideDeg=-9, easeM=50),
        g('Under the light', 24190, 24419, P.LIGHT, topM=70, maxDeg=30, liftM=1.5, downDeg=-8, backM=6, easeM=45)]


def main():
    t = open(F).read(); body = json.dumps(LIST, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if ' "capepoint": [' in t: a = t.index(' "capepoint": ['); b = t.index('\n ]', a) + 3; t = t[:a] + ' "capepoint": ' + body + t[b:]
    else: a = t.rstrip().rindex('}'); t = t[:a].rstrip() + ',\n "capepoint": ' + body + '\n}' + t[t.rstrip().rindex('}') + 1:]
    assert json.loads(t)['capepoint'] == LIST; open(F, 'w').write(t); print(len(LIST), 'camera turns')


if __name__ == '__main__': main()
