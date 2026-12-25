#!/usr/bin/env python3
"""Writes the shorter road of plan.py: routes/parks/jokulsarlon.gpx, and its entry in routes/catalog.json.      python3 tools/jokulsarlon/road.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jokulsarlon import plan
from jokulsarlon.squeeze import ll, ROOT
GPX = 'routes/parks/jokulsarlon.gpx'
if __name__ == '__main__':
    x, y, z = plan.road(10.); la, lo = ll(x, y)
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Jökulsárlón</name><desc>Hof → Kvíárjökull → Fjallsárlón → Jökulsárlón, South Iceland. The Ring Road drawn together to under two thirds of its length, with bends of its own (tools/jokulsarlon/plan.py, squeeze.py). After © OpenStreetMap contributors, ODbL; heights by hand.</desc></metadata>
  <trk><name>Jökulsárlón</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, np.round(z, 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'jokulsarlon'); at = lambda m: [round(float(v), 6) for v in ll(np.interp(m, np.arange(len(x)) * 10., x), np.interp(m, np.arange(len(x)) * 10., y))]
    e.update(park='Hof → Kvíárjökull → Fjallsárlón → Jökulsárlón, South Iceland, Iceland', expectedKm=[19, 20.5]); e['routing'] = {'note': 'drawn by tools/jokulsarlon/road.py: the real road, squeezed', 'profile': 'car-fast', 'expect_km': [19, 20.5], 'waypoints': [at(0), at(6050), at(11600), at(18480), at(1e6)], 'pois': {'Hof': at(200), 'The ice tunnel': at(6050), 'Fjallsárlón': at(11600), 'The lagoon bridge': at(18480)}, 'profile_opts': {}}
    a = t.index('  {\n    "id": "jokulsarlon"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:]);      # (its own lines only)
    print(len(x) / 100, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm, steepest', round(float(np.abs(np.diff(z)).max()) * 10, 1), '%')
