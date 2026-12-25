#!/usr/bin/env python3
"""[trecime treatment, 24 Dec 2026] The land shaped by hand, in the baked ground:
  the old smeared mountain taken away and the towers' own scree laid in its place (massif.py scree); what stands behind them let down so that they stand against the sky;
  the even ripples that tools/relief.py cut into the far cliffs smoothed out, and big uneven couloirs put there instead;
  the finish set on a level shelf.
Run once after tools/build_terrain_grid.py trecime and tools/relief.py trecime (it refuses a second time):
  python3 tools/trecime/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from trecime import massif, way
from trecime.massif import noise, S
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/trecime-terrain.grid.bin.gz'); NOTE = 'tools/trecime/ground.py'


def under(u, v, h, r, m, side):
    """The towers' own land, let out into the old land all round; the road's neighbourhood keeps its height."""
    open_ = S(6950, 7280, m) * (side > 0); lo, hi = 230 - 204 * open_, 480 - 390 * open_; k = S(-1500, -900, u) * S(1750, 1150, u) * np.maximum(S(-1230, -820, v), open_ * S(-1330, -1240, v)) * S(0, 1, (r - lo) / (hi - lo)); f = massif.scree(u, v); f = np.where(v > 260, np.minimum(f, h), f)
    back = S(240, 420, v) * S(-1700, -1200, u) * S(1900, 1400, u) * S(3400, 2600, v); h = np.where(v > 240, h - np.maximum(0, h - (2470 - .05 * (v - 240))) * back, h); return h + (f - h) * k * S(900, 420, v)


def main():
    from scipy import ndimage
    G = Grid(PATH); H = G.H; assert NOTE not in H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'; W = way(); c0 = G.coarse.copy(); F = H['fine']; B = F['block']; J, I = np.mgrid[0:F['ny'], 0:F['nx']]; full = ndimage.map_coordinates(c0, [J * (c0.shape[0] - 1) / (F['ny'] - 1), I * (c0.shape[1] - 1) / (F['nx'] - 1)], order=1)      # (all of the land at 10 m)
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; n, m = min(B, F['ny'] - j), min(B, F['nx'] - i); full[j:j + n, i:i + m] = G.fine[k][:n, :m]
    soft = ndimage.gaussian_filter(full, 8.)
    pick = lambda a, la, lo: ndimage.map_coordinates(a, [(H['north'] - la) / (H['north'] - H['south']) * (a.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (a.shape[1] - 1)], order=1, mode='nearest')
    gy, gx = np.gradient(soft, 9.98, 9.98); steep = ndimage.gaussian_filter(np.hypot(gx, gy), 6)
    def fn(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = massif.xy(la, lo); u, v = massif.uv(x, y); r, m, side, road = (q.reshape(h.shape) for q in W.near(la, lo))
        s, st = pick(soft, la, lo), pick(steep, la, lo); k = S(.30, .55, st) * S(70, 260, r)
        # (walls in big uneven steps: a face, a shelf, a face; a few wide couloirs)
        z = s + 26 * noise(x, y, 520, 21); step = 74.; q = z / step - np.floor(z / step); stair = (np.floor(z / step) + S(.42, .95, q)) * step - z; coul = np.clip(noise(x, y, 380, 24) - .25, 0, 1) * 60; h = h + (s + stair * .55 * S(.55, 1.0, st) - coul * S(.5, .9, st) + 9 * noise(x, y, 130, 22) - h) * k
        # the skyline of the Dolomites: horns, notches and sheer steps where the blurred survey left domes
        alp = S(2120, 2420, s) * S(1100, 2100, r) * S(.12, .32, st); tooth = lambda c, k: 1 - 2 * np.abs(noise(x + 40 * noise(x, y, 150, k + 5), y, c, k)); h = h + alp * (210 * np.maximum(tooth(460, 31), -.05) + 125 * np.maximum(tooth(230, 32), -.25) + 45 * tooth(120, 33) - 70)
        h = under(u, v, h, r, m, side); q = np.maximum(S(7380, 7470, m) * S(64, 26, r), S(6760, 6830, m) * S(26, 13, r)); q = np.maximum(q, S(7455, 7540, m) * S(170, 95, r) * S(-1262, -1236, v)); h = h + (road - .15 - h) * q * (r > 5)
        # Misurina: the bank falls straight from the road to the water, so the lake lies open
        b = (side > 0) * S(40, 90, m) * S(720, 660, m) * S(120, 90, r); plane = np.maximum(road - .3 - .75 * np.maximum(r - 8.5, 0), 1741.5); return np.where(h > plane, h - (h - plane) * b * (r > 7), h)
    G.each(fn); G.save(NOTE)


if __name__ == '__main__': main()
