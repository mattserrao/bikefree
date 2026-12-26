"""The baked ground's height: at_xy(x, y) at a place east and north of the start, at(m, right) beside the road."""
import functools, os
import numpy as np
from citylib.grid_edit import Grid
from . import way as W


@functools.lru_cache(1)
def _grid(): G = Grid(os.path.join(W.ROOT, 'routes/scenes/nuwaraeliya-terrain.grid.bin.gz')); return G, {b: k for k, b in enumerate(G.H['fine']['blocks'])}


def at_xy(x, y):
    G, ix = _grid(); H, F = G.H, G.H['fine']; la, lo = W.LA0 + y / W.K, W.LO0 + x / W.KX; j, i = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1), (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); B = F['block']; k = ix.get(int(j // B) * F['bnx'] + int(i // B)); s = H['coarse']['step']
    a, v, u = (G.fine[k], j % B, i % B) if k is not None else (G.coarse, j / s, i / s); q, p = min(int(v), a.shape[0] - 2), min(int(u), a.shape[1] - 2); v, u = v - q, u - p; return float((a[q, p] * (1 - u) + a[q, p + 1] * u) * (1 - v) + (a[q + 1, p] * (1 - u) + a[q + 1, p + 1] * u) * v)


def at(m, right=0.): return at_xy(*W.xy(m, right))
