#!/usr/bin/env python3
"""[paine treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: the mountain under the Horns and the Towers raised, the summit that hid the Towers lowered (massif.py shoulders), and the open
country of km 4–18 given its moraines, hollows and rock steps in place of one smooth hill after another (steppe).
Run once after tools/build_terrain_grid.py paine and tools/relief.py paine (it refuses a second time):   python3 tools/paine/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import Way
from paine import massif
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/paine-terrain.grid.bin.gz'); NOTE = 'tools/paine/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
KM = [(1200, 18900, 1.0), (20400, 27000, .55)]      # (from, to, how strong)


def noise(x, y, cell, seed):
    """smooth noise, −1 to 1, by the metre: the same in the coarse grid and the fine        pure"""
    i, j = np.floor(x / cell), np.floor(y / cell); u, v = x / cell - i, y / cell - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def h(a, b): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + seed * 1442695041) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v


def steppe(x, y, h, r, m, water):
    """Humps and hollows of old moraine, combed long by the ice and the west wind, and steps of bare rock on the higher ground; none on the road's strip, near water, nor on the great slopes."""
    on = np.zeros(h.shape)
    for a, b, k in KM: on = np.maximum(on, k * S(a - 300, a + 300, m) * S(b + 300, b - 300, m))
    on = on * S(16, 70, r) * S(2600, 1500, r) * water; wx, wy = x + 60 * noise(x, y, 420, 5), y + 60 * noise(x, y, 420, 6)
    long = noise(wx / 2.1, wy, 95, 1); hump = 7.5 * np.maximum(0, long + .1) ** 1.2 + 3.2 * noise(wx / 1.7, wy, 41, 2) + 11 * noise(wx, wy, 300, 3); q = noise(wx / 1.8, wy, 170, 4); step = 9 * S(.18, .30, q) + 6 * S(.46, .54, q)      # (roches moutonnées: a smooth back, a broken lee)
    return h + on * (hump * S(18, 120, r) + step * S(26, 90, r))


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    way = Way('paine'); H = G.H; lk = H['lakes']; mask = np.zeros(lk['nx'] * lk['ny'], np.uint8); i = 0
    v = lk['rle']
    for k in range(0, len(v), 2): n = v[k + 1]; mask[i:i + n] = 1 if v[k] else 0; i += n
    from scipy import ndimage
    dist = ndimage.distance_transform_edt(mask.reshape(lk['ny'], lk['nx']) == 0) * lk['cellM']
    def fn(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = massif.xy(la, lo); r, m, _, _ = way.near(la, lo); r, m = r.reshape(h.shape), m.reshape(h.shape)
        j = (H['north'] - la) / (H['north'] - H['south']) * (lk['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (lk['nx'] - 1); d = ndimage.map_coordinates(dist, [j, i], order=1, mode='nearest')
        out = steppe(x, y, h, r, m, S(25, 140, d)); far = np.hypot(x - 1500, y - 1500) < 14000; far &= (r > 5200) & (d > 30); s = np.where(far, massif.shoulders(x, y, h), h); return np.where(far, out + (s - h) * S(5200, 6400, r) * S(30, 260, d), out)
    G.each(fn); G.save(NOTE)


if __name__ == '__main__': main()
