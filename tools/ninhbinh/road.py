#!/usr/bin/env python3
"""Writes the redrawn loop of plan.py: routes/parks/ninhbinh.gpx and its entry in routes/catalog.json.      python3 tools/ninhbinh/road.py      (then node tools/build_routes.mjs and python3 tools/ninhbinh/way.py)"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ninhbinh import plan
from ninhbinh.plan import ROOT, ll
GPX = 'routes/parks/ninhbinh.gpx'
if __name__ == '__main__':
    s = np.unique(np.r_[np.arange(0, plan.END, 10.), np.arange(plan.FOOT, plan.TOP, 4.), plan.END]); s = s[(np.r_[9, np.diff(s)] > 1.5) | (s == plan.END)]; P = np.array([plan.at(m) for m in s]); P[-1] = P[0]; z = plan.height(s); z[-1] = z[0]; la, lo = ll(P[:, 0], P[:, 1])
    head = '''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Ninh Bình</name><desc>Tam Cốc → Tràng An → Hoa Lư → the dragon’s ridge → Tam Cốc, Ninh Bình, Vietnam. A loop drawn by hand between the real places (tools/ninhbinh/plan.py): the road, the water and the heights are invented.</desc></metadata>
  <trk><name>Ninh Bình</name><trkseg>
'''
    open(os.path.join(ROOT, GPX), 'w').write(head + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la, lo, np.round(z, 2))) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'ninhbinh'); at = lambda m: [round(float(v), 6) for v in ll(*plan.at(m))]
    km = plan.END / 1000; e.update(park='Tam Cốc → Tràng An → Hoa Lư → Tam Cốc, Ninh Bình, Vietnam', expectedKm=[round(km - .8, 1), round(km + .8, 1)]); e['routing'] = {'note': 'drawn by tools/ninhbinh/road.py: a loop of its own between the real places', 'profile': 'car-fast', 'expect_km': e['expectedKm'], 'waypoints': [at(0), at(plan.HOA), at(plan.TOP), at(0)], 'pois': {}, 'min_ele': 1}
    a = t.index('  {\n    "id": "ninhbinh"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:])      # (its own lines only)
    print(len(P), 'points,', round(plan.END), 'm, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm')
