#!/usr/bin/env python3
"""Writes Kyoto's models: models/kyoto/town.json (houses, roofs), sights.json (the great sights), things.json (street, river, garden and grove), ways.json (canal walls, bridges and floors laid along the road: ways.py).
  python3 tools/kyoto/kits.py [-v] [town sights things ways]"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from kyoto import forms


def write(name, T, note, reach, foot, glow):
    ref = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json'))); A = {}
    for n, f in T.items():
        A[n] = [f(False).pack(), f(True).pack()]; A[n] = A[n][:1] if A[n][0] == A[n][1] else A[n]
        if '-v' in sys.argv: print(f"  {n:16s} {[q['n'] for q in A[n]]}")
    out = os.path.join(ROOT, f'models/kyoto/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': ref['format'], 'note': note, 'sheet': ref['sheet'], 'assets': A, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)
    import gzip; print(name, len(A), 'things,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


NOTES = {'town': "old Kyoto's houses and roofs: tools/kyoto/houses.py", 'sights': "Kyoto's great sights: tools/kyoto/sights.py", 'things': "Kyoto's streets, rivers, gardens and bamboo: tools/kyoto/things.py"}
def main():
    want = [a for a in sys.argv[1:] if a[0] != '-'] or ['town', 'sights', 'things', 'ways']; import importlib
    for name, mod in (('town', 'houses'), ('sights', 'sights'), ('things', 'things')):
        before = set(forms.THINGS); importlib.import_module(f'kyoto.{mod}'); mine = [n for n in forms.THINGS if n not in before]
        if name in want: pick = lambda D: {n: D[n] for n in mine if n in D}; write(name, pick(forms.THINGS), NOTES[name], pick(forms.REACH), pick(forms.FOOT), pick(forms.GLOW))
    if 'ways' in want:
        from kyoto import ways
        A, reach = ways.build(); write('ways', A, "Kyoto's canal walls, bridges and floors, laid along the road: tools/kyoto/ways.py", reach, {n: 0 for n in A}, {}); json.dump({n: [round(float(v), 2) for v in p] for n, p in ways.PIECES.items() if n in A}, open(os.path.join(ROOT, 'tools/kyoto/pieces.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
