#!/usr/bin/env python3
"""Writes Philadelphia's models into models/philadelphia/.      python3 tools/philadelphia/kits.py [-v] [market|town|ways …]      (needs trimesh and embreex: bake.py)"""
import json, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
def write(name, A, note, reach, foot, glow):
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; Q = {}
    for n, (a, b) in A.items():
        if not a.V and not b.V: continue
        q = [a.pack(), (b if b.V else a).pack()]; Q[n] = q[:1] if q[0] == q[1] else q
    if '-v' in sys.argv: print({n: [len(__import__('base64').b64decode(p['i'])) // 6 for p in q] for n, q in Q.items()})
    out = os.path.join(ROOT, f'models/philadelphia/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': Q, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)
KITS = {'market': (('mk_', 'ms_'), "The market's stalls, shops and fires"), 'town': (('ro_', 'st_', 'si_', 'tr_', 'pa_', 'fl_', 'ci_', 'bn_', 'mu_'), 'Rowhouses, street things, trees and sights'), 'works': (('gi_', 'cn_', 'co_', 'ml_', 'hb_', 'br_', 'el_', 'ca_', 'bh_', 'ro8_', 'bk_', 'bd_', 'pk_', 'nn_'), 'Shops and lofts, mills, the harbour, the railway, everything on wheels')}
if __name__ == '__main__':
    from philadelphia import forms, houses, market, park, rows, sights
    for extra in ('things', 'east', 'marks', 'more'):
        try: __import__(f'philadelphia.{extra}')
        except ModuleNotFoundError as e:
            if f'philadelphia.{extra}' not in str(e): raise
    T = forms.THINGS; want = [a for a in sys.argv[1:] if a in KITS or a == 'ways']; pick = lambda D, L: {n: D[n] for n in L if n in D}
    for k, (pre, note) in KITS.items():
        L = [n for n in T if n.startswith(pre) and (k != 'town' or not n.startswith('ro8_'))]
        if not L or (want and k not in want): continue
        t = time.time(); write(k, {n: (T[n](False), T[n](True)) for n in L}, f'{note}: tools/philadelphia/', pick(forms.REACH, L), pick(forms.FOOT, L), pick(forms.GLOW, L)); print(k, len(L), 'models', round(time.time() - t), 's')
