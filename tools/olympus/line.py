#!/usr/bin/env python3
"""Writes the road of plan.py: routes/parks/olympus.gpx (the real road to km 17.9, then the new last climb), and its entry in routes/catalog.json.      python3 tools/olympus/line.py && python3 tools/olympus/way.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from olympus import plan
from olympus.plan import ll, ROOT
if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/parks/olympus.gpx'); t = open(p).read(); x, y, z = plan.road(); la, lo = ll(x, y); rows = re.findall(r'    <trkpt.*?</trkpt>\n', t); n = plan.OLD
    new = ''.join(rows[:n]) + ''.join(f'    <trkpt lat="{a:.6f}" lon="{b:.6f}"><ele>{c:.1f}</ele></trkpt>\n' for a, b, c in zip(la[n:], lo[n:], z[n:])); a = t.index(rows[0]); b = t.index(rows[-1]) + len(rows[-1]); head = t[:a]
    if 'tools/olympus/line.py' not in head: head = head.replace('elevation from AWS Terrain Tiles.</desc>', 'elevation from AWS Terrain Tiles. From km 17.9 drawn by hand (tools/olympus/line.py).</desc>')
    open(p, 'w').write(head + new + t[b:]); end = [round(float(la[-1]), 6), round(float(lo[-1]), 6)]
    p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); e = next(q for q in json.loads(t) if q['id'] == 'olympus'); e['expectedKm'] = [20.3, 21.8]; e['park'] = 'Litochoro → Enipeas gorge → the palace of the gods, Mount Olympus, Greece'
    e['routing'] = {'note': 'the real road to km 17.9, then drawn by tools/olympus/line.py', **{k: v for k, v in e['routing'].items() if k != 'note'}}; e['routing']['pois']['The palace of the gods'] = end; a = t.index('  {\n    "id": "olympus"'); b = t.index('\n  }', a) + 4
    open(p, 'w', encoding='utf8').write(t[:a] + '\n'.join('  ' + q for q in json.dumps(e, ensure_ascii=False, indent=2).split('\n')) + t[b:]); print((len(x) - 1) / 100, 'km; finish', end, z[-1])
