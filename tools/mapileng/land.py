"""The shaped land, asked by metre: over(m, right) → how high the ground lies over the road there (m)."""
import os
import numpy as np
from . import way


class Land:
    def __init__(s):
        from citylib.grid_edit import Grid
        from . import ground
        G = Grid(ground.PATH); s.A = ground.full(G); s.H = G.H
    def h(s, x, z):
        from scipy.ndimage import map_coordinates
        H = s.H; ny, nx = s.A.shape; x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); return map_coordinates(s.A, [(H['north'] - (way.LA - z / way.K)) / (H['north'] - H['south']) * (ny - 1), (way.LO + x / way.KX - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')
    def over(s, m, right): return float(s.h(*way.plan(m, right))[0]) - way.ele(m)
