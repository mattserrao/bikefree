#!/usr/bin/env python3
"""Writes the shorter road of plan.py: routes/parks/vik.gpx, and its entry in routes/catalog.json.      python3 tools/vik/road.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vik import plan
from vik.squeeze import ll, ROOT
GPX = 'routes/parks/vik.gpx'
if __name__ == '__main__':
    x, y, z = plan.road(10.); la, lo = ll(x, y)
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Vík</name><desc>Skógafoss → Dyrhólaey → Reynisfjall → Vík, South Iceland. The Ring Road drawn together to three fifths of its length, with bends of its own; the pass over Reynisfjall is the real one (tools/vik/plan.py, squeeze.py). After © OpenStreetMap contributors, ODbL; heights by hand, over the pass from the survey.</desc></metadata>
  <trk><name>Vík</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, np.round(z, 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'vik'); at = lambda m: [round(float(v), 6) for v in ll(np.interp(m, np.arange(len(x)) * 10., x), np.interp(m, np.arange(len(x)) * 10., y))]
    e.update(park='Skógafoss → Dyrhólaey → Reynisfjall → Vík, South Iceland, Iceland', expectedKm=[20, 21.2]); e['routing'] = {'note': 'drawn by tools/vik/road.py: the real road, squeezed; the pass as it is', 'profile': 'car-fast', 'expect_km': [20, 21.2], 'waypoints': [at(0), at(5540), at(11000), at(15300), at(1e6)], 'pois': {'Skógafoss': at(550), 'The road behind the fall': at(2120), 'Dyrhólaey': at(11000), 'Reynisfjall': at(15300)}, 'profile_opts': {}}
    a = t.index('  {\n    "id": "vik"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:])      # (its own lines only)
    print(len(x) / 100, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm, steepest', round(float(np.abs(np.diff(z)).max()) * 10, 1), '%')
