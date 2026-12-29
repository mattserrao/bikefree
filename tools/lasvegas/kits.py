#!/usr/bin/env python3
"""Writes Las Vegas's models: models/lasvegas/city.json (resorts, sights, things), ways.json (what is laid along the road), and tools/lasvegas/neon.json (each model's own tubes and bulbs, which city.py sets down in the scene).      python3 tools/lasvegas/kits.py [-v]"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from lasvegas import canyon, forms, grand, relics, resorts, resorts2, sights, things, ways      # noqa: F401 (they fill forms.THINGS)


def write(name, A, note, reach, foot, glow):
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; Q = {}
    for n, (a, b) in A.items(): q = [a.pack(), b.pack()]; Q[n] = q[:1] if q[0] == q[1] else q
    if '-v' in sys.argv: print({n: [(p['n'], len(m.I) // 3) for p, m in zip(q, A[n])] for n, q in Q.items()})
    out = os.path.join(ROOT, f'models/lasvegas/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': Q, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)
if __name__ == '__main__':
    T = forms.THINGS; DROP = ('lv_mountain', 'lv_geode', 'lv_kites', 'sg_mountain', 'sg_geode', 'sg_kites'); A = {n: (T[n](False), T[n](True)) for n in T if n not in DROP}; r3 = lambda P: [[round(v, 3) for v in p] for p in P]
    write('city', A, "Las Vegas's invented resorts and what stands on its streets: tools/lasvegas/", forms.REACH, forms.FOOT, forms.GLOW)
    json.dump({n: [[*s[:3], round(s[3], 4), round(s[4], 5), round(s[5], 3), s[6], s[7], r3(s[8]), s[9]] for s in a.lamps] for n, (a, _) in A.items() if a.lamps}, open(os.path.join(ROOT, 'tools/lasvegas/neon.json'), 'w'), separators=(',', ':'))
    B = {'wy_' + n: q for n, q in ways.build(*ways.SPAN).items()}; write('ways', B, "Las Vegas's barriers, kerbs, paint and forecourts, laid along the road: tools/lasvegas/ways.py", {n: 2600 if n[3:5] == 'fl' else 900 for n in B}, {n: 0 for n in B}, {})
    json.dump({'at': {'wy_' + k: [round(v, 2) for v in p] for k, p in ways.PIECES.items()}, 'neon': [[*s[:3], round(s[3], 4), round(s[4], 5), s[5], s[6], s[7], r3(s[8]), round(s[9])] for s in ways.NEON]}, open(os.path.join(ROOT, 'tools/lasvegas/pieces.json'), 'w'), separators=(',', ':'))
