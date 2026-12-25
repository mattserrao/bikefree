#!/usr/bin/env python3
"""[meteora treatment, 25 Dec 2026] The land shaped by hand, in the baked ground: the survey's blurred lumps (where the real towers stand, 30 m between two heights) taken off, so that towers of our own (towers.py) rise from gentle slopes;
the comb of ribs smoothed; shelves under the square, the rock gate and the car park of the view; the bank before the Great Meteoron's view let down; the high road's outer side falling away from it.
Run once after tools/build_terrain_grid.py meteora and tools/relief.py meteora (it refuses a second time):      python3 tools/meteora/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from meteora import Road, SQUARE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/meteora-terrain.grid.bin.gz'); NOTE = 'tools/meteora/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# (from, to, side, slope from 8 m out, how far) banks let down so that the ride sees over them
OPEN = [(2990, 3130, -1, -.02, 70), (5700, 7000, 1, -.32, 130), (7300, 7760, 1, -.10, 120), (3380, 3720, 1, -.14, 90)]


def main():
    from scipy import ndimage
    G = Grid(PATH); H = G.H; assert NOTE not in H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'; W = Road(); c0 = G.coarse.copy(); F = H['fine']; B = F['block']; J, I = np.mgrid[0:F['ny'], 0:F['nx']]; full = ndimage.map_coordinates(c0, [J * (c0.shape[0] - 1) / (F['ny'] - 1), I * (c0.shape[1] - 1) / (F['nx'] - 1)], order=1)
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; n, m = min(B, F['ny'] - j), min(B, F['nx'] - i); full[j:j + n, i:i + m] = G.fine[k][:n, :m]
    disc = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3
    opened = ndimage.grey_dilation(ndimage.grey_erosion(full, footprint=disc(12)), footprint=disc(12)); opened = ndimage.gaussian_filter(np.minimum(opened, ndimage.gaussian_filter(full, 2)), 4.); soft = ndimage.gaussian_filter(full, 1.6)
    pick = lambda a, la, lo: ndimage.map_coordinates(a, [(H['north'] - la) / (H['north'] - H['south']) * (a.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (a.shape[1] - 1)], order=1, mode='nearest')
    near = np.zeros_like(full, bool); np.save('/dev/shm/meteora_open.npy', opened) if os.environ.get('LOOK') else None
    def fn(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); r, m, side, road = W.near(la, lo); x, y = W.xy(la, lo); here = np.hypot(x, y) < 3600
        k = S(26, 105, r) * S(3600, 2700, np.hypot(x, y)); o, s = pick(opened, la, lo), pick(soft, la, lo); h = h + (o - h) * k; h = h + (s - h) * S(8, 30, r) * (1 - k) * here
        for a, b, sd, sl, far in OPEN: q = (side == sd) * S(a - 60, a + 20, m) * S(b + 60, b - 20, m) * S(far * 1.7, far, r); lid = road - .4 + sl * np.maximum(r - 8, 0); h = np.where(h > lid, h - (h - lid) * q * (r > 6.5), h)
        # level: the square on the bend past the line, the road's own height all over it
        px, py = W.pos(*SQUARE); q = S(88, 61, np.hypot(x - px, y - py)) * (r > 5); h = h + (W.ele(SQUARE[0]) - .35 - h) * q
        # beside the houses' rows the ground lies level with the road
        for a, b, sd, far in ((960, 1180, -1, 20), (1010, 1130, 1, 20), (1240, 1494, -1, 20), (1330, 1494, 1, 20), (1724, 1990, 1, 20), (1730, 1960, -1, 20), (2010, 2170, -1, 20), (2016, 2200, 1, 20), (2230, 2600, -1, 20), (2250, 2575, 1, 20), (12410, 12850, -1, 22), (12460, 12850, 1, 22), (10395, 10480, -1, 22), (10485, 10550, 1, 22)): q = (side == sd) * S(a - 14, a + 4, m) * S(b + 14, b - 4, m) * S(far + 22, far, r) * (r > 4); h = h + (road - .12 - h) * q
        # a shoulder of ground either side of the gate, so that the towers' feet stand near the road's height
        px, py = W.pos(2905); q = S(75, 38, np.hypot(x - px, y - py)) * (r > 6); h = h + (road - .5 - .03 * r - h) * q * .85
        return h
    G.each(fn); G.save(NOTE)


if __name__ == '__main__': main()
