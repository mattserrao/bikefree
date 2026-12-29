#!/usr/bin/env python3
"""Writes Monza's models: models/monza/park.json (houses, things, finds), ways.json (what is laid along the road).      python3 tools/monza/kits.py [-v]"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from monza import forms, houses, things, ways      # noqa: F401 (they fill forms.THINGS)


def write(name, A, note, reach, foot, glow):
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; Q = {}
    for n, (a, b) in A.items(): q = [a.pack(), b.pack()]; Q[n] = q[:1] if q[0] == q[1] else q
    if '-v' in sys.argv: print({n: [(p['n'], len(m.I) // 3) for p, m in zip(q, A[n])] for n, q in Q.items()})
    out = os.path.join(ROOT, f'models/monza/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': Q, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)
if __name__ == '__main__':
    T = forms.THINGS; A = {n: (T[n](False), T[n](True)) for n in T}
    write('park', A, "Monza's park: the pits, the old scoreboard, the farm, the temple, benches, lamps and finds: tools/monza/", forms.REACH, forms.FOOT, forms.GLOW)
    B = {'wy_' + n: q for n, q in ways.build().items() if q[0].V}
    for a, b in B.values(): b.V or b.box(0, -50, 0, .01, .01, .01, '#808080')
    write('ways', B, "Monza's start straight, kerbs, gravel and steel rails, laid along the road: tools/monza/ways.py", {n: 2400 if n[3:5] == 'fl' else 420 for n in B}, {n: 0 for n in B}, {})
    json.dump({'wy_' + k: [round(v, 2) for v in p] for k, p in ways.PIECES.items()}, open(os.path.join(ROOT, 'tools/monza/pieces.json'), 'w'), separators=(',', ':'))
