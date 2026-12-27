#!/usr/bin/env python3
"""The camera turns of Butte Valley, put into tools/sights/glances.json (only this route's block; the file is every route's).      python3 tools/buttevalley/glances.py && python3 tools/kanab_scenes.py buttevalley"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from buttevalley import plan as P, way as W
F = os.path.join(W.ROOT, 'tools/sights/glances.json')
def g(name, a, b, to, **o): la, lo = P.latlon(to) if isinstance(to, str) else W.at(*to); return {'name': name, 'fromM': a, 'toM': b, 'lat': round(la, 6), 'lon': round(lo, 6), 'topM': 2, 'maxDeg': 24, 'backM': 2, 'clearM': 0, 'wideDeg': 0, 'easeM': 45, **o}
LIST = [g('The trading post', 2030, 2084, (2112, 15), topM=3, maxDeg=22, wideDeg=-6, easeM=26), g('The open-air cinema', 5780, 5850, (5885, 34), topM=8, maxDeg=30, wideDeg=-6, easeM=30), g('The arch', 7960, 8230, (8318, 0), topM=26, maxDeg=8, wideDeg=-14, backM=1), g('The Three Sisters', 4400, 4590, 'sisters', topM=90, maxDeg=34, backM=4), g('West Mitten Butte', 7120, 7520, 'westmitten', topM=150, maxDeg=26, backM=3), g('East Mitten Butte', 9080, 9420, 'eastmitten', topM=150, maxDeg=30, backM=3), g('The wild horses', 10560, 10960, (10990, 14), topM=3, maxDeg=16, backM=3, liftM=1.2, downDeg=2, wideDeg=6), g('The horses go over the road', 11070, 11270, (11390, -4), topM=2, maxDeg=10, wideDeg=-26, backM=1, liftM=.6, easeM=40), g('Merrick Butte', 11800, 12260, 'merrick', topM=140, maxDeg=30, backM=4),
        g('The old carvings', 13060, 13106, (13120, -11), topM=4, maxDeg=30, backM=1.5, wideDeg=-10, easeM=24), g('Totem Spire', 13180, 13262, 'totem', topM=110, maxDeg=20, backM=5), g('The freight train', 14500, 14950, (15050, 36), topM=3, maxDeg=18, backM=3, liftM=1.5, downDeg=1), g('The freight train again', 15820, 16560, (16700, 36), topM=3, maxDeg=16, backM=3, liftM=1.5, downDeg=1), g('The film crew', 18850, 18912, (18935, 12), topM=2, maxDeg=26, wideDeg=-10, easeM=26), g('Sundown Butte', 19440, 19640, 'sundown', topM=190, maxDeg=16, backM=4)]
LIST.sort(key=lambda q: q['fromM'])


def main():
    t = open(F).read(); body = json.dumps(LIST, indent=1, ensure_ascii=False).replace('\n', '\n ')
    if ' "buttevalley": [' in t: a = t.index(' "buttevalley": ['); b = t.index('\n ]', a) + 3; t = t[:a] + ' "buttevalley": ' + body + t[b:]
    else: a = t.index('\n') + 1; t = t[:a] + ' "buttevalley": ' + body + ',\n' + t[a:]
    assert json.loads(t)['buttevalley'] == LIST; open(F, 'w').write(t); print(len(LIST), 'camera turns')


if __name__ == '__main__': main()
