#!/usr/bin/env python3
"""Writes Santorini's models: models/santorini/town.json (houses, churches, lanes), isle.json (quay, lava, vines, cave houses, windmills, boats, finds).      python3 tools/santorini/kits.py [-v]"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from santorini import houses


def write(name, T, note, reach, foot, glow):
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; A = {}
    for n, f in T.items():
        A[n] = [f(False).pack(), f(True).pack()]; A[n] = A[n][:1] if A[n][0] == A[n][1] else A[n]
        if '-v' in sys.argv: print(f'  {n:10s}', [len(q['i']) // 8 for q in A[n]])
    out = os.path.join(ROOT, f'models/santorini/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']
    json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': A, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)


if __name__ == '__main__':
    write('town', houses.THINGS, 'Santorini: white houses, churches, terraces over the caldera (tools/santorini/houses.py)', houses.REACH, houses.FOOT, houses.GLOW)
    try: from santorini import isle
    except ImportError: sys.exit()
    write('isle', isle.THINGS, 'Santorini: the quay, lava, vines, cave houses, windmills, boats, small finds (tools/santorini/isle.py)', isle.REACH, isle.FOOT, isle.GLOW)
    from santorini import dig; write('dig', dig.THINGS, 'Santorini: the buried city, its ruins, painted walls and ash banks, our own pictures (tools/santorini/dig.py)', dig.REACH, dig.FOOT, dig.GLOW)
