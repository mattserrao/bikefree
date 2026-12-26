#!/usr/bin/env python3
"""Writes the drawn road of plan.py: routes/parks/timanfaya.gpx, and its entry in routes/catalog.json.      python3 tools/timanfaya/road.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from timanfaya import plan
from timanfaya.plan import ll, ROOT
GPX = 'routes/parks/timanfaya.gpx'
if __name__ == '__main__':
    x, y, z = plan.road(10.); la, lo = ll(x, y)
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Lanzarote</name><desc>Yaiza → La Geria → the lava sea → El Golfo → the Fire Mountains, Lanzarote. A road of its own past the island's real places, drawn closer together (tools/timanfaya/plan.py).</desc></metadata>
  <trk><name>Lanzarote</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, np.round(z, 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'timanfaya'); d = np.arange(len(x)) * 10.; at = lambda m: [round(float(v), 6) for v in ll(np.interp(m, d, x), np.interp(m, d, y))]
    e.update(park='Yaiza → La Geria → El Golfo → Fire Mountains, Lanzarote, Canary Islands', expectedKm=[19.5, 20.8], outAndBack=False, oneWay=True); e.pop('lapLoop', None); e['routing'] = {'note': 'drawn by tools/timanfaya/road.py: an invented road past real places', 'profile': 'car-fast', 'expect_km': [19.5, 20.8], 'waypoints': [at(0), at(3400), at(8640), at(10800), at(13300), at(1e6)], 'pois': {'Yaiza': at(700), 'La Geria': at(3400), 'Caldera Roja': at(8640), 'The lava tunnel': at(10800), 'El Golfo': at(13300)}, 'profile_opts': {}}
    a = t.index('  {\n    "id": "timanfaya"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:])      # (its own lines only)
    print(len(x) / 100, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm, steepest', round(float(np.abs(np.diff(z)).max()) * 10, 1), '%')
