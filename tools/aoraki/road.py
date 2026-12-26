#!/usr/bin/env python3
"""Writes the road of plan.py: routes/parks/aoraki.gpx (the real road to km 26.3, then the village and a last kilometre straight at the mountain), and its entry in routes/catalog.json.      python3 tools/aoraki/road.py"""
import json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aoraki import plan
from aoraki.plan import ll, ROOT
if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/parks/aoraki.gpx'); t = open(p).read(); x, y, z = plan.road(); la, lo = ll(x, y); rows = re.findall(r'    <trkpt.*?</trkpt>\n', t); n = plan.KEEP // 10 + 1
    new = ''.join(rows[:n]) + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la[n:], lo[n:], z[n:])); a = t.index(rows[0]); b = t.index(rows[-1]) + len(rows[-1]); head = t[:a]
    if 'tools/aoraki/road.py' not in head: head = head.replace('elevation from AWS Terrain Tiles.</desc>', 'elevation from AWS Terrain Tiles. From km 26.3 drawn by hand (tools/aoraki/road.py).</desc>')
    open(p, 'w').write(head + new + t[b:])
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); e = next(q for q in json.loads(t) if q['id'] == 'aoraki'); e['routing'] = {'note': 'the real road to km 26.3, then drawn by tools/aoraki/road.py', **{k: v for k, v in e['routing'].items() if k != 'note'}}
    e['routing']['waypoints'][-1] = [round(float(la[-1]), 6), round(float(lo[-1]), 6)]; e['routing']['pois']['Aoraki / Mount Cook Village'] = e['routing']['waypoints'][-1]; a = t.index('  {\n    "id": "aoraki"'); b = t.index('\n  }', a) + 4; open(p, 'w', encoding='utf8').write(t[:a] + '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')) + t[b:])
    print(len(x) / 100, 'km, up', round(float(np.maximum(np.diff(z), 0).sum())), 'm; finish', z[-1], ll(x[-1], y[-1]))
