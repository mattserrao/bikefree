#!/usr/bin/env python3
"""Where the camera turns to a sight on the way: writes Kyoto's own block in tools/sights/glances.json, nothing else in that file.      python3 tools/kyoto/looks.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kyoto import city, land, plan, way
from kyoto.plan import HALL, KINB, KIN1, STONE, NINNA, QUAY, PALACE, TOGE, LAST, BANK, KAMO, off, river
hm, pm = (HALL[0] + HALL[1]) / 2, (PALACE[0] + PALACE[1]) / 2
def look(name, a, b, p, top, turn, **o): la, lo = plan.ll(*p); return {'name': name, 'fromM': round(way.m(a)), 'toM': round(way.m(b)), 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': turn, **o}
LOOKS = [look('The long hall', hm - 95, hm - 4, off(hm, 40), 13, 34, backM=2, wideDeg=8, easeM=40), look('The palace gate', pm - 70, pm - 8, off(pm, 21), 9, 30, backM=2, wideDeg=6, easeM=30),
         look('The red gates on the hillside', 11600, 11690, tuple(np.array(land.STAIR[0]) + np.array(land.STAIR[1]) * 70), 90, 40, backM=3, wideDeg=4, easeM=40, riseM=.8), look('The tea house', 8860, 8968, land.KNOLL[:2], round(plan.height(9000)) + 13, 48, backM=3, wideDeg=4, easeM=44, riseM=.8), look('The golden pavilion', KINB - 30, KINB + 44, land.PAV, 30, 60, backM=5, wideDeg=8, easeM=46, riseM=1.2), look('The stone garden', STONE - 34, STONE + 2, off(STONE + 4, 22), 6, 42, backM=1, wideDeg=8, easeM=26, riseM=1.4), look('Ninna-ji’s gate', NINNA - 74, NINNA - 8, off(NINNA, 27), 18, 36, backM=3, wideDeg=6, easeM=34),
         look('Togetsukyō', QUAY[0] + 60, QUAY[0] + 210, river(-10, -100), 6, 26, backM=2, wideDeg=10, easeM=50, riseM=2.6)]
if __name__ == '__main__':
    f = os.path.join(plan.ROOT, 'tools/sights/glances.json'); s = open(f).read(); i = s.index('"kyoto": ['); j = s.index('[', i); d = 0
    for k in range(j, len(s)):
        d += (s[k] == '[') - (s[k] == ']')
        if d == 0: break
    s = s[:j] + '[\n  ' + ',\n  '.join(json.dumps(q, ensure_ascii=False, separators=(',', ':')) for q in LOOKS) + '\n ]' + s[k + 1:]; json.loads(s); open(f, 'w').write(s); print(len(LOOKS), 'looks')
