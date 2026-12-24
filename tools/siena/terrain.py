#!/usr/bin/env python3
"""The ground under the Campo: level under the ring's paving, a hollow under the shell (kit.py's conca lies in it), the palaces' feet; the road keeps its height. Run once, after tools/build_terrain_grid.py siena:   python3 tools/siena/terrain.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from siena import way
from siena.kit import HUB, LOW, HIGH, RING, rim, level, near_edge
from siena.square import plan
NOTE = 'tools/siena/terrain.py'; S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def square(h, la, lo):
    """h with the square laid in it        pure, but for the road's line"""
    u, f = plan(la, lo); du, df = u - HUB[0], f - HUB[1]; r = np.hypot(du, df); t = np.degrees(np.arctan2(df, du)); t = np.where(t < -120, t + 360, t); T = np.clip(t, -7, 187)
    out = np.where(t > 16, RING(T) + 4, 124.); up = np.where(r < rim(T) - 1, level(r, T) - 1.5, HIGH - .12); up = np.where(f < 11, np.minimum(up, LOW - .2 + 0 * f), up)
    q, m, sd, road = way.near(la, lo); q, road = np.reshape(q, np.shape(h)), np.reshape(road, np.shape(h)); k = S(out + 16, out, r) * np.where((t > -25) & (t < 200) | (f > -14) & (np.abs(u) < 36), 1., 0.); up = np.where((u > 20) & (f < near_edge(u) + 1), np.minimum(HIGH - .3, road - .2), up); up = up + (road - .25 - up) * S(13, 5, q)
    return h + (up - h) * k


if __name__ == '__main__':
    G = Grid(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'routes/scenes/siena-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'done already'
    G.each(lambda h, la, lo: square(h, *np.broadcast_arrays(la, lo))); G.save(NOTE)
