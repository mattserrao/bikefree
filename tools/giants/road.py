#!/usr/bin/env python3
"""Writes the ride's road from plan.py: routes/parks/giants.gpx and its entry in routes/catalog.json.      python3 tools/giants/road.py      (network once: AWS Terrain Tiles, kept in tools/.cache)"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib import dem
from giants import plan
from giants.plan import ROOT, ll
GPX = 'routes/parks/giants.gpx'
# heights held by hand, [metre of the ride, m above the sea]: the bridges' decks, the town's bench, the meadow, Founders Grove's flat; between them the land's own, evened over some 500 m
HOLD = [(4120, 54), (4480, 53.5), (4640, 53), (4850, 50.5), (5100, 53), (5420, 53.5), (10950, 53), (11300, 50.5), (11700, 53), (12250, 46.5), (12800, 49.5), (13350, 46), (13900, 49.5), (14250, 48), (14500, 52), (14760, 52), (15150, 49.5), (15560, 51.5), (15820, 51.5)]


def heights(x, y):
    S = dem.Sampler(14); la, lo = ll(x, y); h = np.array([S(a, b) for a, b in zip(la, lo)]); m = np.arange(len(x)) * 10.
    def even(v, s): r = int(3 * s / 10); w = np.exp(-.5 * (np.arange(-r, r + 1) * 10 / s) ** 2); return np.convolve(np.pad(v, r, mode='edge'), w / w.sum(), 'valid')
    z = even(h, 140); a = np.array(HOLD, float); on = np.zeros_like(m); want = np.interp(m, a[:, 0], a[:, 1])
    for p, q in ((4120, 5420), (10950, 15820)): on = np.maximum(on, np.clip(np.minimum((m - p) / 420 + 1, (q - m) / 420 + 1), 0, 1))
    on = on * on * (3 - 2 * on); z = z + (want - z) * on; return even(z, 70), h


if __name__ == '__main__':
    P = plan.road(10.); x, y = P.T; la, lo = ll(x, y); z, h = heights(x, y); z[-7:] = z[-7]; g = np.diff(z) * 10
    open(os.path.join(ROOT, GPX), 'w').write('''<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>Avenue of the Giants</name><desc>Myers Flat → Weott → Founders Grove, California, United States. The old Redwood Highway (CA 254) at life size, with a crossing of the river of its own (tools/giants/plan.py). After © OpenStreetMap contributors, ODbL; elevation from AWS Terrain Tiles, evened.</desc></metadata>
  <trk><name>Avenue of the Giants</name><trkseg>
''' + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.2f}</ele></trkpt>\n' for a, b, c in zip(la, lo, z)) + '  </trkseg></trk>\n</gpx>\n')
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); e = next(q for q in C if q['id'] == 'giants'); at = lambda m: [round(float(la[int(m / 10)]), 6), round(float(lo[int(m / 10)]), 6)]; n = (len(x) - 1) / 100; km = [round(n - .6, 1), round(n + .6, 1)]
    e.update(park='Myers Flat → Weott → Founders Grove, California, United States', expectedKm=km); e['routing'] = {'note': 'drawn by tools/giants/road.py: the Avenue itself, not the freeway beside it', 'profile': 'car-fast', 'expect_km': km, 'waypoints': [at(0), at(4800), at(11300), at(15300), at(len(x) * 10 - 10)], 'pois': {'Myers Flat': at(2350), 'The river bar': at(4800), 'Weott': at(11300), 'Founders Grove': at(15300)}, 'profile_opts': {}}
    a = t.index('  {\n    "id": "giants"'); b = t.index('\n  }', a) + 4; new = '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')); open(p, 'w', encoding='utf8').write(t[:a] + new + t[b:])      # (its own lines only)
    print(n, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm, steepest', round(float(np.abs(g).max()), 1), '%'); print('road − land every 200 m', [round(float(v)) for v in (z - h)[::20]]); print('height', [round(float(v)) for v in z[::20]])
    if '-j' in sys.argv: json.dump({'x': [float(v) for v in (x * 111320 / plan.K)], 'y': [float(v) for v in (y * 111320 / plan.K)]}, open(sys.argv[-1], 'w'))
