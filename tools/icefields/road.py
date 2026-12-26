#!/usr/bin/env python3
"""Writes the shorter road of plan.py: routes/parks/icefields.gpx, and its entry in routes/catalog.json.      python3 tools/icefields/road.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from icefields import plan
from icefields.squeeze import ll, ROOT
GPX = 'routes/parks/icefields.gpx'
if __name__ == '__main__':
    x, y, z = plan.road(10.); la, lo = ll(x, y)
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Icefields Parkway</name><desc>Lake Louise → Bow Lake → Bow Summit, Alberta. The Parkway drawn together south of the Crowfoot Glacier, with bends of its own and a finish over Peyto Lake (tools/icefields/plan.py, squeeze.py). After © OpenStreetMap contributors, ODbL; heights by hand.</desc></metadata>
  <trk><name>Icefields Parkway</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, np.round(z, 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'icefields'); at = lambda m: [round(float(v), 6) for v in ll(np.interp(m, np.arange(len(x)) * 10., x), np.interp(m, np.arange(len(x)) * 10., y))]
    e.update(expectedKm=[23.6, 24.8], park='Lake Louise → Bow Lake → Bow Summit, Alberta, Canada'); e['routing'] = {'note': 'drawn by tools/icefields/road.py: the real road, squeezed', 'profile': 'car-fast', 'expect_km': [23.6, 24.8], 'waypoints': [at(0), at(8500), at(13000), at(18900), at(1e6)], 'pois': {'Lake Louise': at(100), 'Bow Lake': at(17000), 'Bow Summit': at(1e6)}, 'profile_opts': {}}
    a = t.index('  {\n    "id": "icefields"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:]);      # (its own lines only)
    g = np.convolve(np.diff(z), np.ones(10) / 10, 'valid') * 10; print(len(x) / 100, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm, steepest 100 m', round(float(g.max()), 1), '%')
