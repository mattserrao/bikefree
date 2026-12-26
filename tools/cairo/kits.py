#!/usr/bin/env python3
"""Writes Cairo's models: models/cairo/town.json, river.json, desert.json, giza.json and ways.json (walls, bridge and canals laid along the road: ways.py).   python3 tools/cairo/kits.py [-v] [town river …]
Needs scikit-image, fast-simplification, uharfbuzz, fonttools, mapbox_earcut and the open font Cairo (Bold): CAIRO_FONT=…/Cairo_700Bold.ttf"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pack_kit import pack
from cairo.models import FOOT, GLOW, KIT, REACH, THINGS


def write(name, A, note, reach, foot, glow):
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; out = os.path.join(ROOT, f'models/cairo/{name}.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': fmt, 'note': note, 'sheet': sheet, 'assets': A, 'glow': glow, 'reach': reach, 'foot': foot}, open(out, 'w'), separators=(',', ':')); pack(out)


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a != '-v'] or ['town', 'river', 'desert', 'giza', 'ways']; v = '-v' in sys.argv
    for k in want:
        if k == 'ways':
            from cairo import ways
            A, reach = ways.build(); write('ways', A, "Cairo's river wall, bridge, canals and floors, laid along the road: tools/cairo/ways.py", reach, {n: 0 for n in A}, {}); continue
        L = [n for n in THINGS if KIT[n] == k]; A = {}
        for n in L: A[n] = [THINGS[n](False).pack(), THINGS[n](True).pack()]; v and print(f"  {n:16s} points {[q['n'] for q in A[n]]}")
        write(k, A, f"Cairo's models ({k}): tools/cairo/{k}_kit.py", {n: REACH[n] for n in L}, {n: FOOT[n] for n in L}, {n: GLOW[n] for n in L if n in GLOW})
