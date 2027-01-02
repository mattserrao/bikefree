#!/usr/bin/env python3
"""Writes Monaco's models: models/monaco/city.json (houses, sights), harbour.json (boats, stands, things), ways.json (what is laid along the road and the shore).      python3 tools/monaco/kits.py [-v] [ways]"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from monaco import forms, houses, sights, things


FAR = lambda v: v if v >= 1500 else 1500 if v >= 800 else max(560, v * 1.8)      # (the engine shows the near model inside .16 x .35 of the reach: city.py 'fade')
LESS = {'mt_': 3000, 'mv_': 2000, 'tr_palm': 1000, 'tr_pine': 1000, 'gd_bed': 560, 'st_oleander': 560, 'gd_trough': 600, 'gd_ribbon': 600, 'mc_a': 1100, 'gr_stand': 900, 'gr_standb': 900, 'gr_standc': 900}      # (measured on an M4 Air, 28 Dec: this town's cost is its corners, and over half of them stood past 240 m)
def write(name, A, note, reach, foot, glow):
    reach = {n: LESS.get(n[:3] if n[:3] in LESS else n.rstrip('0123456789'), round(FAR(v))) for n, v in reach.items()}
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; Q = {}
    for n, (a, b) in A.items(): q = [a.pack(), b.pack()]; Q[n] = q[:1] if q[0] == q[1] else q
    if '-v' in sys.argv: print({n: [p['n'] for p in q] for n, q in Q.items()})
    out = os.path.join(ROOT, f'models/monaco/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': Q, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)
if __name__ == '__main__':
    from monaco import ways
    if 'ways' not in sys.argv:
        T = forms.THINGS; town = [n for n in T if n[:3] in ('mc_', 'mt_', 'mv_', 'ms_')]; pick = lambda D, L: {n: D[n] for n in L if n in D}
        for name, L, note in (('city', town, "Monaco's houses and sights: tools/monaco/"), ('harbour', [n for n in T if n not in town], "Monaco's yachts, stands and street things: tools/monaco/")): write(name, {n: (T[n](False), T[n](True)) for n in L}, note, pick(forms.REACH, L), pick(forms.FOOT, L), pick(forms.GLOW, L))
    A = {'wy_' + n: q for n, q in ways.build().items()}; write('ways', A, "Monaco's quays, walls, kerbs, barriers and tunnel, laid along the road: tools/monaco/ways.py", {n: 2600 if n[3:5] in ('qu', 'wl', 'tu') else 900 for n in A}, {n: 0 for n in A}, {})
    from monaco import dress; json.dump(dress.PLANTS, open(os.path.join(ROOT, 'tools/monaco/plants.json'), 'w'), separators=(',', ':'))
    json.dump({'wy_' + k: [round(v, 2) for v in p] for k, p in ways.PIECES.items()}, open(os.path.join(ROOT, 'tools/monaco/pieces.json'), 'w'), separators=(',', ':'))
