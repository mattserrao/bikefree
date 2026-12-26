#!/usr/bin/env python3
"""Writes the road of plan.py: routes/parks/fuji.gpx, and its places in routes/catalog.json; then the road as the app draws it (line.json, way.py).      python3 tools/fuji/road.py"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fuji import plan
from fuji.plan import ll, ROOT

if __name__ == '__main__':
    A, a, b = plan.road(); la, lo = ll(A[:, 0], A[:, 1]); s = plan.run(A) * plan.RODE
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Mount Fuji</name><desc>Fujiyoshida → Fuji Subaru Line → Mount Fuji 5th Station, Yamanashi, Japan. The Subaru Line routed with BRouter on OpenStreetMap data (© OpenStreetMap contributors, ODbL), elevation from AWS Terrain Tiles; the town's street and the last kilometre are drawn (tools/fuji/plan.py).</desc></metadata>
  <trk><name>Mount Fuji</name><trkseg>
'''
    open(os.path.join(ROOT, 'routes/parks/fuji.gpx'), 'w').write(head + ''.join(f'    <trkpt lat="{p:.6f}" lon="{q:.6f}"><ele>{h:.1f}</ele></trkpt>\n' for p, q, h in zip(la, lo, np.round(A[:, 2], 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); e = next(q for q in json.loads(t) if q['id'] == 'fuji'); at = lambda m: [round(float(np.interp(m, s, v)), 6) for v in (la, lo)]
    e['routing'] = {'note': 'drawn by tools/fuji/road.py: the Subaru Line as OpenStreetMap has it, with a street of its own at the start and a last kilometre round the spur before the Fifth Station', 'profile': 'trekking', 'expect_km': [26, 29], 'waypoints': [at(0), at(a), at(9000), at(18000), at(b), at(1e9)], 'pois': {'Fujiyoshida': at(0), 'Jukaidai, the upper half': e['routing']['pois']['Jukaidai, the upper half'], '5th Station': at(1e9)}}
    i = t.index('  {\n    "id": "fuji"'); j = t.index('\n  }', i) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:i] + new + t[j:])      # (its own lines only)
    subprocess.check_call([sys.executable, os.path.join(ROOT, 'tools/fuji/way.py')]); print(round(s[-1]), 'm, the old road from', round(a), 'to', round(b))
