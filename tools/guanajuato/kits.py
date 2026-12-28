#!/usr/bin/env python3
"""Writes Guanajuato's models: models/guanajuato/town.json (houses, sights), feast.json (altars, stalls, people, street things), ways.json (what is laid along the road).      python3 tools/guanajuato/kits.py [-v] [ways|things]"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from guanajuato import forms, houses
for part in ('sights', 'things'):
    try: __import__(f'guanajuato.{part}')
    except ModuleNotFoundError as e:
        if part not in str(e): raise
FAR = lambda v: v if v >= 1500 else 1500 if v >= 800 else max(560, v * 1.8)      # (the engine shows the near model inside .16 x .35 of the reach: city.py 'fade')
def write(name, A, note, reach, foot, glow):
    reach = {n: round(FAR(v)) for n, v in reach.items()}
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; Q = {}
    for n, (a, b) in A.items(): q = [a.pack(), b.pack()]; Q[n] = q[:1] if q[0] == q[1] else q
    if '-v' in sys.argv: print({n: [p['n'] for p in q] for n, q in Q.items()})
    out = os.path.join(ROOT, f'models/guanajuato/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': Q, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)
if __name__ == '__main__':
    if 'ways' not in sys.argv:
        T = forms.THINGS; town = [n for n in T if n[:3] in ('gf_', 'gh_', 'gs_')]; pick = lambda D, L: {n: D[n] for n in L if n in D}
        for name, L, note in (('town', town, "Guanajuato's houses and sights: tools/guanajuato/"), ('feast', [n for n in T if n not in town], "Guanajuato's altars, stalls, people and street things: tools/guanajuato/")):
            if L and not ('things' in sys.argv and name == 'town'): write(name, {n: (T[n](False), T[n](True)) for n in L}, note, pick(forms.REACH, L), pick(forms.FOOT, L), pick(forms.GLOW, L))
    if 'things' not in sys.argv:
        from guanajuato import ways
        A = {'wy_' + n: q for n, q in ways.build().items()}; write('ways', A, "Guanajuato's sunk streets, walls, bridges and dam, laid along the road: tools/guanajuato/ways.py", {n: 3000 if n[3:5] in ('wl', 'dk', 'dm') else 1500 if n[3:5] == 'tu' else 700 for n in A}, {n: 0 for n in A}, {})
        json.dump({'wy_' + k: [round(v, 2) for v in p] for k, p in ways.PIECES.items()}, open(os.path.join(ROOT, 'tools/guanajuato/pieces.json'), 'w'), separators=(',', ':'))
