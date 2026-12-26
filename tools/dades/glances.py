#!/usr/bin/env python3
"""The camera turns of the Dadès, put into tools/sights/glances.json (only this route's block; the file is every route's).      python3 tools/dades/glances.py && python3 tools/morocco_scenes.py dades"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dades import plan as P, way as W
F = os.path.join(W.ROOT, 'tools/sights/glances.json')
def g(name, a, b, to, **o): la, lo = W.at(*to); return {'name': name, 'fromM': a, 'toM': b, 'lat': round(la, 6), 'lon': round(lo, 6), 'topM': 2, 'maxDeg': 20, 'backM': 2, 'clearM': 40, 'wideDeg': 0, 'easeM': 40, **o}
LIST = [g('The boy who fishes', 19372, 19428, (19440, 32), topM=1.5, maxDeg=34, wideDeg=-10, easeM=26), g('Storks on the tower', 20216, 20284, (20304, -13), topM=21, maxDeg=24, wideDeg=-4, backM=4, easeM=30), g('The goats in the argan tree', 14372, 14432, (14440, -13), topM=5, maxDeg=30, wideDeg=-12, easeM=26), g('Laundry by the river', 20972, 21036, (21062, 27), topM=2, maxDeg=30, wideDeg=-12, easeM=26), g('The fingers of Tamellalt over the shoulder', 16850, 16990, P.FINGERS, topM=80, maxDeg=26, wideDeg=-12, easeM=45), g('The fingers of Tamellalt', 17290, 17470, P.FINGERS, topM=95, maxDeg=26, backM=4, easeM=45), g('Under the fingers', 17545, 17700, P.FINGERS, topM=95, maxDeg=62, backM=5, wideDeg=8, easeM=50),
        g('The hairpins, out of the gorge', 27085, 27262, (28640, 0), topM=60, maxDeg=22, wideDeg=-14, backM=5, liftM=.6, downDeg=-3, clearM=0, easeM=50), g('The hairpins from below', 27800, 27985, (28560, 0), topM=22, maxDeg=30, wideDeg=-10, backM=8, liftM=4.5, downDeg=-3, clearM=0, easeM=50), g('Back down over the bends', 28826, 28908, (28470, 0), topM=0, maxDeg=126, liftM=9, downDeg=7, backM=8, wideDeg=8, clearM=0, easeM=30)]

LIST.sort(key=lambda q: q['fromM'])


def main():
    t = open(F).read(); a = t.index(' "dades": ['); b = t.index('\n ]', a) + 3; body = json.dumps(LIST, indent=1, ensure_ascii=False).replace('\n', '\n '); t = t[:a] + ' "dades": ' + body + t[b:]; assert json.loads(t)['dades'] == LIST; open(F, 'w').write(t); print(len(LIST), 'camera turns')      # (nothing else in the file is touched)


if __name__ == '__main__': main()
