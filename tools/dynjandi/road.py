#!/usr/bin/env python3
"""Writes the shorter road of plan.py: routes/parks/dynjandi.gpx, and its entry in routes/catalog.json.      python3 tools/dynjandi/road.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dynjandi import plan
from dynjandi.squeeze import ll, ROOT
GPX = 'routes/parks/dynjandi.gpx'
if __name__ == '__main__':
    x, y, z = plan.road(10.); la, lo = ll(x, y)
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Dynjandi</name><desc>Flókalundur → Dynjandisheiði → Dynjandi, Westfjords, Iceland. The real road up and down; the heath between its two summits drawn together, by hand (tools/dynjandi/plan.py, squeeze.py). After © OpenStreetMap contributors, ODbL; heights from AWS Terrain Tiles, on the heath by hand.</desc></metadata>
  <trk><name>Dynjandi</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, np.round(z, 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'dynjandi'); at = lambda m: [round(float(v), 6) for v in ll(np.interp(m, np.arange(len(x)) * 10., x), np.interp(m, np.arange(len(x)) * 10., y))]
    e['expectedKm'] = [21.5, 23]; e['routing'] = {'note': 'drawn by tools/dynjandi/road.py: the real road, its heath squeezed', 'profile': 'car-fast', 'expect_km': [21.5, 23], 'waypoints': [at(0), at(6060), at(10300), at(14600), at(17480), at(1e6)], 'pois': {'Flókalundur': at(100), 'Þverdalsvatn': at(6060), 'The first summit': at(10300), 'The second summit': at(14600), 'Dynjandi': at(1e6)}, 'profile_opts': {}}
    a = t.index('  {\n    "id": "dynjandi"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:]);      # (its own lines only)
    print(len(x) / 100, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm, steepest 100 m', round(float(np.abs(z[10:] - z[:-10]).max()), 1), '%, steepest km', round(float((z[100:] - z[:-100]).max() / 10), 1), round(float((z[100:] - z[:-100]).min() / 10), 1))
