#!/usr/bin/env python3
"""Writes Chicago's models: models/chicago/city.json (buildings, sights, street things), ways.json (the railway, the lower road, bridges, walls).      python3 tools/chicago/kits.py [-v] [ways|city]"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
def write(name, A, note, reach, foot, glow):
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; Q = {}
    for n, (a, b) in A.items():
        if not a.V and not b.V: continue
        q = [a.pack(), (b if b.V else a).pack()]; Q[n] = q[:1] if q[0] == q[1] else q
    if '-v' in sys.argv: print({n: [p['n'] for p in q] for n, q in Q.items()})
    out = os.path.join(ROOT, f'models/chicago/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': Q, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)
if __name__ == '__main__':
    from chicago import forms, houses
    for extra in ('sights', 'things'):
        try: __import__(f'chicago.{extra}')
        except ModuleNotFoundError as e:
            if f'chicago.{extra}' not in str(e): raise
    if 'ways' not in sys.argv: T = forms.THINGS; write('city', {n: (T[n](False), T[n](True)) for n in T}, "Chicago's buildings, sights and street things: tools/chicago/", forms.REACH, forms.FOOT, forms.GLOW)
    if 'city' not in sys.argv:
        from chicago import ways
        R = {'el': 900, 'es': 700, 'lo': 700, 'mb': 1100, 'qu': 2600, 'sa': 2600, 'br': 1500}; A = {'wy_' + n: q for n, q in ways.build().items()}; write('ways', A, "Chicago's elevated railway, lower road, bridges and river walls: tools/chicago/ways.py", {n: R.get(n[3:5], 900) for n in A}, {n: 0 for n in A}, {})
        json.dump({'wy_' + k: [round(v, 2) for v in p] for k, p in ways.PIECES.items()}, open(os.path.join(ROOT, 'tools/chicago/pieces.json'), 'w'), separators=(',', ':'))
