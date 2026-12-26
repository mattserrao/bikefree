#!/usr/bin/env python3
"""Where the camera turns on the Avenue (scene "glances"): writes this route's own block into tools/sights/glances.json and leaves the others as they are.      python3 tools/giants/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from giants import plan, way
FILE = os.path.join(way.ROOT, 'tools/sights/glances.json')


def look(name, a, b, m, right, top, deg, **o): la, lo = way.at(m, right); return {'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': top, 'maxDeg': deg, 'backM': 3, 'clearM': 0, 'easeM': 45, **o}


LIST = [look('The South Fork from the far bank', 4640, 4980, 5000, 130, 6, 30, wideDeg=8, riseM=2.6, easeM=70), look('The fallen giant', 6640, 6706, 6720, 10, 9, 16, wideDeg=10, easeM=36), look('The elk run', 12690, 13180, 13240, -16, 8, 13, wideDeg=4, easeM=70),
        look('The Founders Tree', 15200, 15296, plan.GROVE + 14, 14.6, 60, 20, backM=6, wideDeg=14, upDeg=16, easeM=40), look('The Eel from Dyerville Bridge', 15650, 15764, 16080, 250, 6, 36, wideDeg=10, riseM=2.2, easeM=36), look('The fall in the fern canyon', 17070, 17124, (plan.CANYON[0] + plan.CANYON[1]) / 2, -9, 10, 24, wideDeg=8, easeM=26)]
if __name__ == '__main__':
    import re
    t = open(FILE, encoding='utf8').read(); row = ' "giants": [\n' + ',\n'.join('  ' + json.dumps(g, ensure_ascii=False) for g in LIST) + '\n ]'; old = re.search(r' "giants": \[\n.*?\n \]', t, re.S)
    t = t.replace(old.group(0), row) if old else t.rstrip()[:-1].rstrip() + ',\n' + row + '\n}' + ('\n' if t.endswith('\n') else ''); assert json.loads(t)['giants']; open(FILE, 'w', encoding='utf8').write(t); print(len(LIST), 'glances')
