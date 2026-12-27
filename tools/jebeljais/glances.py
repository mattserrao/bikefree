#!/usr/bin/env python3
"""The camera turns of Jebel Jais, put into tools/sights/glances.json (only this route's block; the file is every route's).      python3 tools/jebeljais/glances.py && python3 tools/wave2c_scenes.py jebeljais"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jebeljais import plan as P, way as W
F = os.path.join(W.ROOT, 'tools/sights/glances.json')
def g(name, a, b, to, **o): la, lo = W.at(*to); return {'name': name, 'fromM': a, 'toM': b, 'lat': round(la, 6), 'lon': round(lo, 6), 'topM': 2, 'maxDeg': 20, 'backM': 2, 'clearM': 0, 'wideDeg': 0, 'easeM': 40, **o}
LIST = [g('The falconer', 1150, 1202, (1218, -8.6), topM=3, maxDeg=26, wideDeg=-12, easeM=26),
        g('The bends, first sight', 3965, 4110, (9300, 0), topM=60, maxDeg=24, wideDeg=-20, backM=5, liftM=1.2, downDeg=-4, easeM=45),
        g('The bends stacked on the mountain', 4425, 4600, (12350, 0), topM=30, maxDeg=44, wideDeg=-14, backM=9, liftM=4.6, downDeg=-6, easeM=50),
        g('The bends from their foot', 5120, 5262, (9950, 0), topM=60, maxDeg=30, wideDeg=-4, backM=8, liftM=3.4, downDeg=-9, easeM=45),
        g('First look down over the bends', 14700, 14930, (7900, 0), topM=0, maxDeg=78, wideDeg=-20, backM=7, liftM=8, downDeg=1, easeM=40),
        g('The bends stacked below, from the viewing decks', 19415, 19650, (15690, 0), topM=0, maxDeg=116, wideDeg=-26, backM=8, liftM=9.5, downDeg=1, easeM=55),
        g('People fly over the bend', 21540, 21680, (21715, 8), topM=24, maxDeg=50, wideDeg=2, backM=7, liftM=.8, downDeg=-9, easeM=45),
        g('The tower of the zip line', 24975, 25062, (25100, 16), topM=12, maxDeg=36, wideDeg=2, backM=4, easeM=30)]


def main():
    t = open(F).read(); a = t.index(' "jebeljais": ['); b = t.index('\n ]', a) + 3; body = json.dumps(LIST, indent=1, ensure_ascii=False).replace('\n', '\n '); t = t[:a] + ' "jebeljais": ' + body + t[b:]; assert json.loads(t)['jebeljais'] == LIST; open(F, 'w').write(t); print(len(LIST), 'camera turns')


if __name__ == '__main__': main()
