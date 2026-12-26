#!/usr/bin/env python3
"""[sacalobra treatment, 26 Dec 2026] The land shaped by hand (land.py says how), always from the grid as surveyed (git: BASE), so it can be run again:   python3 tools/sacalobra/ground.py"""
import os, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sacalobra import way as W
GRID = 'routes/scenes/sacalobra-terrain.grid.bin.gz'; PATH = os.path.join(W.ROOT, GRID); NOTE = 'tools/sacalobra/ground.py'; BASE = '443573f1283ba9668c16f2f6d1fdc473ffe6ded0'


def sampler(G):
    """the grid as a function of places on the plan, the fine blocks where there are any"""
    H, F = G.H, G.H['fine']; B = {b: k for k, b in enumerate(F['blocks'])}; st, n = H['coarse']['step'], F['block']
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); la, lo = W.LA - z / W.K, W.LO + x / W.KX; j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); out = ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest')
        a, b = np.floor(j / n).astype(int), np.floor(i / n).astype(int); k = a * F['bnx'] + b
        for q in np.unique(k):
            if q in B: s = k == q; out[s] = ndimage.map_coordinates(G.fine[B[q]], [(j - a * n)[s], (i - b * n)[s]], order=1, mode='nearest')
        return out
    return f


def surveyed():
    p = os.path.join('/', 'dev', 'shm', 'sacalobra-before.gz'); open(p, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{GRID}'], cwd=W.ROOT, capture_output=True, check=True).stdout); G = Grid(p); os.remove(p); G.path = PATH; return G


if __name__ == '__main__':
    from sacalobra import land
    G = surveyed(); f = land.shaper(sampler(surveyed())); G.each(lambda h, la, lo: f(h, *W.xz(*np.broadcast_arrays(la, lo)))); G.save(NOTE)
