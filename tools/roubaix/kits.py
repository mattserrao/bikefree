#!/usr/bin/env python3
"""Writes Roubaix's models: models/roubaix/arena.json (the velodrome), crowd.json (its people's places), town.json, land.json.      python3 tools/roubaix/kits.py [-v] [arena|town|land …]"""
import base64, gzip, importlib, json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from roubaix import forms, plan
NOTES = {'arena': 'The old velodrome of Roubaix: tools/roubaix/arena.py', 'town': "The pit town, the village, Roubaix's streets and mills: tools/roubaix/houses.py", 'land': 'What stands along the road and at the crossroads: tools/roubaix/things.py'}
MODS = {'arena': 'arena', 'town': 'houses', 'land': 'things'}


def write(name):
    before = set(forms.THINGS); importlib.import_module(f'roubaix.{MODS[name]}'); L = [n for n in forms.THINGS if n not in before]; A = {}; sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']
    for n in L:
        f = forms.THINGS[n]; A[n] = [f(False).pack(), f(True).pack()]; A[n] = A[n][:1] if A[n][0] == A[n][1] else A[n]
        if '-v' in sys.argv: print(f"  {n:16s} {[q['n'] for q in A[n]]}")
    out = os.path.join(ROOT, f'models/roubaix/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True); fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; pick = lambda D: {n: D[n] for n in L if n in D}
    json.dump({'format': fmt, 'note': NOTES[name], 'sheet': sheet, 'assets': A, 'glow': pick(forms.GLOW), 'reach': pick(forms.REACH), 'foot': pick(forms.FOOT)}, open(out, 'w'), separators=(',', ':')); pack(out)
    if name == 'arena':
        from roubaix import arena; Q = arena.seats(); q = np.c_[np.round(Q[:, :3] * 50), np.round(Q[:, 3] / np.pi * 8192), np.round(Q[:, 4] * 255)].astype(np.int32); d = np.diff(q, axis=0, prepend=0).astype(np.int16).T.copy(); f = os.path.join(ROOT, 'models/roubaix/crowd.json')
        json.dump({'format': 'bikefree-crowd-places-1', 'note': "Everyone's place in the velodrome: tools/roubaix/arena.py seats()", 'n': len(q), 's': 50, 'q': base64.b64encode(d.tobytes()).decode(), 'flags': arena.flags()}, open(f, 'w'), separators=(',', ':')); print('people', len(q), os.path.getsize(f) // 1024, 'KB', len(gzip.compress(open(f, 'rb').read(), 6, mtime=0)) // 1024, 'zipped')


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in MODS] or [n for n in MODS if os.path.exists(os.path.join(ROOT, 'tools/roubaix', MODS[n] + '.py'))]
    for n in want: write(n)
