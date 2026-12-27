#!/usr/bin/env python3
"""[bealach treatment, 26 Dec 2026] The ribs and fallen blocks of this hill: Britain's own (tools/britain/rocks.py) in Torridon's red-brown sandstone, lichen grey on top.      python3 tools/bealach/blocks.py      → models/bealach/rocks.json"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from britain import rocks as R
from linncove.kit import write
R.GREY, R.DARK, R.PALE, R.TURF, R.STRAW = '#8a6654', '#5a4238', '#a98a76', '#5d6a34', '#83763f'


def skin(m, X, Y, Z, C):
    """as rocks.skin, but every face turned the way its whole sheet goes: there a face under an overhang was turned inwards and left a hole"""
    n, k = X.shape; V = np.stack([X, Y, Z], 2).reshape(-1, 3); I = []
    for j in range(n - 1):
        for i in range(k - 1): a = j * k + i; I += ((a, a + k, a + 1), (a + 1, a + k, a + k + 1)) if (i + j) % 2 else ((a, a + k, a + k + 1), (a, a + k + 1, a + 1))
    I = np.array(I); fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
    if fn[:, 1].sum() < 0: I = I[:, ::-1]; fn = -fn
    N = np.zeros_like(V); [np.add.at(N, I[:, i], fn) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; f = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-9); C = C.reshape(-1, 3)
    for q, d in zip(I, f): m.add(V[q], N[q] * .55 + d * .45, C[q], [0, 1, 2])


R.skin = skin
KIT = {'be_craga': R.crag(31, 11., 3.4, 7., 3), 'be_cragb': R.crag(32, 16., 5.0, 9.5, 4), 'be_cragc': R.crag(33, 7.5, 2.3, 5.5, 2), 'be_cragd': R.crag(34, 22., 7.2, 13., 5), 'be_rocka': R.boulder(41, 1.5, 1.25, 1.2), 'be_rockb': R.boulder(42, 1.0, .75, 1.2), 'be_rockc': R.boulder(43, 2.2, 1.7, 1.8),
       'be_rocktalla': R.boulder(51, .95, 3.3, .50), 'be_rocktallb': R.boulder(57, 1.15, 2.7, .55), 'be_rocktallc': R.boulder(62, .80, 3.9, .55)}      # (the standing stones)
if __name__ == '__main__': write('bealach/rocks.json', KIT, 'Torridonian sandstone, ribs and blocks — tools/bealach/blocks.py')
