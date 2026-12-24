#!/usr/bin/env python3
"""[athens treatment, 24 Dec 2026] The far city, nearest first: the list ran from north to south and the scene draws only so many, so the centre round the Acropolis and the stadium was missing. Leaves the two hills, the garden and the stadium's own hill free;
low roofs where the Acropolis stands over them.  python3 tools/athens/farcity.py      (after tools/build_far_city.py; may be run again)"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from athens import lap
from athens.sights import ACRO, LYK
F = os.path.join(ROOT, 'routes/scenes/athens-farcity.json'); d = json.load(open(F)); M = lap(); A, L = np.array(M.xy(*ACRO)), np.array(M.xy(*LYK)); S = M.at(42085); out = []
G = [M.off(s, l) for s, l in ((41285, 0), (41720, 0), (41720, 330), (41285, 330))]


def inside(p, P): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2
for q in d['blocks']:
    p = np.array(M.xy(q[0], q[1])); near = float(np.min(np.hypot(*(M.X - p).T)))
    if np.hypot(*(p - A)) < 640 or np.hypot(*(p - L)) < 560 or np.hypot(*(p - S)) < 330 or inside(p, G) or near > 5200: continue
    low = np.hypot(*(p - A)) < 1900; out.append((near, [q[0], q[1], q[2], 2 if low else q[3], q[4]]))
d['blocks'] = [q for _, q in sorted(out, key=lambda t: t[0])]; json.dump(d, open(F, 'w'), separators=(',', ':')); print(len(d['blocks']), 'blocks')
