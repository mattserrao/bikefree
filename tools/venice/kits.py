#!/usr/bin/env python3
"""Writes Venice's models: models/venice/city.json (palaces, houses, sights), lagoon.json (boats, posts, Burano, street things), ways.json (quays and bridges laid along the road: ways.py).
  python3 tools/venice/kits.py [-v]"""
import gzip, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from venice import houses, sights, things


def write(name, T, note, reach, foot, glow):
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; A = {}
    for n, f in T.items():
        A[n] = [f(False).pack(), f(True).pack()]; A[n] = A[n][:1] if A[n][0] == A[n][1] else A[n]      # (one model where near and far are the same)
        if '-v' in sys.argv: print(f"  {n:16s} {[q['n'] for q in A[n]]}")
    out = os.path.join(ROOT, f'models/venice/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']
    json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': A, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)


if __name__ == '__main__':
    T, R, F, G = houses.THINGS, houses.REACH, houses.FOOT, houses.GLOW; town = [n for n in T if n[:3] in ('ve_', 'sm_', 'sa_', 'gi_', 'ar_', 'ri_')]; pick = lambda D, L: {n: D[n] for n in L if n in D}
    for name, L, note in (('city', town, "Venice's palaces, houses and sights: tools/venice/"), ('lagoon', [n for n in T if n not in town], "Venice's boats, posts and street things, Burano: tools/venice/")): write(name, pick(T, L), note, pick(R, L), pick(F, L), pick(G, L))
    from venice import ways
    A, reach = ways.build(); A = {'wy_' + n: q for n, q in A.items()}; reach = {'wy_' + n: q for n, q in reach.items()} if isinstance(reach, dict) else reach; write('ways', A, "Venice's quays, bridges and causeway, laid along the road: tools/venice/ways.py", reach, {n: 0 for n in A}, {})
    json.dump({n: [round(v, 2) for v in p] for n, p in (('wy_' + k, v) for k, v in ways.PIECES.items()) if n in A}, open(os.path.join(ROOT, 'tools/venice/pieces.json'), 'w'), separators=(',', ':'))
