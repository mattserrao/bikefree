#!/usr/bin/env python3
"""Where the map's houses still stand beside the road (after tools/drop_houses.py siena), for the walls to stop short of them: [metre, m off the road, −1 left 1 right, its half length]. Run after it:   python3 tools/siena/built.py      → tools/siena/built.json"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read
from siena import way
HERE = os.path.dirname(os.path.abspath(__file__)); _, H, _ = read(os.path.join(HERE, '../../routes/scenes/siena-places.bin.gz')); out = []
for b in H['buildings']:
    p = np.array(b[2], float).reshape(-1, 2) / 10; la, lo = b[0] + p[:, 1] / 111320, b[1] + p[:, 0] / 81000; r, m, s, _h = way.near(la, lo)
    if r.min() < 24 and m.min() > 13000: out.append([round(float((m.min() + m.max()) / 2)), round(float(r.min()), 1), int(s[r.argmin()]), round(float(m.max() - m.min()) / 2 + 1.5, 1)])
json.dump(sorted(out), open(os.path.join(HERE, 'built.json'), 'w')); print(len(out), 'houses within 24 m')
