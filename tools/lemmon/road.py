#!/usr/bin/env python3
"""Writes the shorter road of plan.py: routes/parks/lemmon.gpx, and its entry in routes/catalog.json.      python3 tools/lemmon/road.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lemmon import plan
from lemmon.squeeze import ll, ROOT
GPX = 'routes/parks/lemmon.gpx'
if __name__ == '__main__':
    x, y, z = plan.road(10.); a, b, c = plan.road(1.); x, y, z = np.r_[x, a[-1]], np.r_[y, b[-1]], np.r_[z, c[-1]]; la, lo = ll(x, y)      # (to its very end)
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Mount Lemmon</name><desc>Tucson → Molino Canyon → Windy Point → Summerhaven, Arizona. The Catalina Highway drawn together round Windy Point, with a street of its own at Summerhaven (tools/lemmon/plan.py, squeeze.py). After © OpenStreetMap contributors, ODbL; heights lowered with the length.</desc></metadata>
  <trk><name>Mount Lemmon</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, np.round(z, 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'lemmon'); at = lambda m: [round(float(v), 6) for v in ll(np.interp(m, np.arange(len(x)) * 10., x), np.interp(m, np.arange(len(x)) * 10., y))]
    e.update(expectedKm=[26.4, 27.8]); e['routing'] = {'note': 'drawn by tools/lemmon/road.py: the real road, squeezed', 'profile': 'car-fast', 'expect_km': [26.4, 27.8], 'waypoints': [at(0), at(5000), at(11000), at(plan.WINDY), at(20000), at(1e6)], 'pois': {'Tucson': at(60), 'Windy Point': at(plan.WINDY), 'Summerhaven': at(1e6)}, 'profile_opts': {}}
    a = t.index('  {\n    "id": "lemmon"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:]);      # (its own lines only)
    g = np.convolve(np.diff(z), np.ones(10) / 10, 'valid') * 10; h = np.convolve(np.diff(z), np.ones(50) / 50, 'valid') * 10; print(len(x) / 100, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm, steepest 100 m', round(float(g.max()), 1), '%, 500 m', round(float(h.max()), 1), '%, down', round(float(g.min()), 1), '%, top', round(float(z.max())))
