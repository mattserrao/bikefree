#!/usr/bin/env python3
"""The map calls the valley floors "farmland" (drawn as ploughed earth) and every garden "built" (drawn as bare plots): in Lakeland it is all grass. Run again whenever the places file was taken from main:
  python3 tools/hardknott/cover.py && python3 tools/drop_houses.py hardknott"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/scenes/hardknott-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses']; print(K, {K[i]: int((C == i).sum()) for i in range(len(K)) if (C == i).any()})
    grass = K.index('meadow'); bad = np.isin(C, [K.index(k) for k in ('built', 'farmland', 'orchard', 'vineyard') if k in K]); C[bad] = grass; out = bytearray(body); out[o:o + n] = C.tobytes(); write(p, magic, H, bytes(out), 'tools/hardknott/cover.py') if bad.any() else None; print(int(bad.sum()), 'cells made grass')
