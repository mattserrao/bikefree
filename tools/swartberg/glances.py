#!/usr/bin/env python3
"""The camera turns of the Swartberg Pass, put into tools/sights/glances.json (only this route's block; the file is every route's).      python3 tools/swartberg/glances.py && python3 tools/southafrica_scenes.py swartberg"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from swartberg import way as W
F = os.path.join(W.ROOT, 'tools/sights/glances.json')
def g(name, a, b, to, **o): la, lo = W.at(*to); return {'name': name, 'fromM': a, 'toM': b, 'lat': round(la, 6), 'lon': round(lo, 6), 'topM': 2, 'maxDeg': 20, 'backM': 2, 'clearM': 0, 'wideDeg': 0, 'easeM': 34, **o}
LIST = [g('The ostriches', 5180, 5440, (5475, 13), topM=2, maxDeg=16, wideDeg=-6, easeM=60), g('Beds folded like cloth', 8715, 8775, (8800, 24), topM=20, maxDeg=44, wideDeg=4, easeM=34), g('The second narrows', 9560, 9640, (9720, 6), topM=52, maxDeg=16, wideDeg=6, backM=3), g('The walls, seen from below', 11905, 12005, (12700, 0), topM=22, maxDeg=34, wideDeg=2, backM=4, easeM=40), g('Baboons on the wall', 12062, 12092, (12100, -4.3), topM=1.5, maxDeg=26, wideDeg=-18, easeM=18), g('The man who mends the wall', 13730, 13766, (13776, 8.4), topM=1.5, maxDeg=40, wideDeg=-16, easeM=22),
        g('Down over the walls', 12985, 13050, (12330, 0), topM=0, maxDeg=118, liftM=6, downDeg=3, backM=8, wideDeg=8, easeM=36), g('The leopard on the ledge', 14440, 14488, (14506, 10.5), topM=8, maxDeg=32, wideDeg=-16, easeM=26), g('The high valley opens', 15905, 16010, (17100, 0), topM=60, maxDeg=26, wideDeg=4, liftM=3, backM=5, easeM=45), g('The old toll house', 18736, 18792, (18810, 14), topM=4, maxDeg=34, wideDeg=-4, easeM=30), g('Back over the bends', 20262, 20330, (19500, 0), topM=0, maxDeg=110, liftM=7, downDeg=5, backM=6, wideDeg=8, easeM=34)]


def main():
    t = open(F).read(); body = json.dumps(LIST, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if ' "swartberg": [' in t: a = t.index(' "swartberg": ['); b = t.index('\n ]', a) + 3; t = t[:a] + ' "swartberg": ' + body + t[b:]
    else: a = t.rstrip().rindex('}'); t = t[:a].rstrip() + ',\n "swartberg": ' + body + '\n}' + t[t.rstrip().rindex('}') + 1:]
    assert json.loads(t)['swartberg'] == LIST; open(F, 'w').write(t); print(len(LIST), 'camera turns')      # (nothing else in the file is touched)


if __name__ == '__main__': main()
