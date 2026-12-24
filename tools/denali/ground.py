#!/usr/bin/env python3
"""[denali treatment, 24 Dec 2026] The river beds laid into the baked ground: flat floors that fall evenly downstream, some metres lower than surveyed so that the saddle looks down on them (owner: "rivers larger"),
clear of the bridges' decks; Igloo Creek's bed under its bridge. The road and the land 14 m either side of it stay as they are, bridges apart.
Run once after tools/build_terrain_grid.py denali (it refuses a second time):   python3 tools/denali/ground.py"""
import os, sys
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from denali.way import Way, R
from denali import rivers
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/denali/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
DROP = {'Teklanika River': 7., 'East Fork': 6.}; DECK = {'Teklanika River': (rivers.TEKB, 6.4), 'East Fork': (rivers.EFB, 14.2)}      # (how far under the survey; how far under the deck where the road crosses)


def main():
    G = Grid(os.path.join(ROOT, 'routes/scenes/denali-terrain.grid.bin.gz')); H = G.H
    if NOTE in H.get('provenance', {}).get('edits', []): sys.exit('done already: build the grid again first')
    w = Way(); ny, nx = G.coarse.shape; F = H['fine']; st = H['coarse']['step']; C0 = G.coarse.copy(); la0, lo0 = w.at(0)
    high = lambda la, lo: map_coordinates(C0, [np.atleast_1d(H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1) / st, np.atleast_1d(lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1) / st], order=1, mode='nearest')
    beds = []
    for name, P in rivers.lines(w):
        if name not in DROP: continue      # (the plain below Polychrome lies as surveyed)
        Q = np.array([((lo - lo0) * w.kx, (la - la0) * R, a, b) for la, lo, a, b in P]); L = rivers.smooth(Q, 8.); d = np.gradient(L[:, :2], axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[d[:, 1], -d[:, 0]]      # (n: to the right of the flow)
        lows = np.array([[np.median(high(la0 + (y + ny_ * o) / R, lo0 + (x + nx_ * o) / w.kx)) for o in np.linspace(-.6 * a, .6 * b, 7)] for (x, y, a, b), (nx_, ny_) in zip(L, n)]); z = np.median(lows, axis=1)
        (m0, m1), under = DECK[name]; mid = (m0 + m1) / 2; r, m, _, _ = w.near(la0 + L[:, 1] / R, lo0 + L[:, 0] / w.kx); on = (r < 30) & (np.abs(m - mid) < 90); i0 = int(np.flatnonzero(on)[np.argmin(r[on])]); s = np.arange(len(L)) * 8.; far = np.abs(s - s[i0])
        want = z - DROP[name] * S(120, 500, far); want = np.where(far < 120, w.ele(mid) - under, want + (w.ele(mid) - under - want) * S(420, 120, far))
        # it falls evenly, never up again: both ways from the bridge
        for i in range(i0 + 1, len(want)): want[i] = min(want[i], want[i - 1] - .02)
        for i in range(i0 - 1, -1, -1): want[i] = max(want[i], want[i + 1] + .02)
        k = np.hanning(41); k /= k.sum(); want = np.convolve(np.pad(want, 20, 'edge'), k, 'valid'); beds.append((name, L, n, want, cKDTree(L[:, :2]))); print(name, len(L) * 8, 'm, bed', want[::40].round(1), 'deck', round(w.ele(mid), 1), 'bed under it', round(want[i0], 1))
    # Igloo Creek crosses square to the road
    im = sum(rivers.IGLB) / 2; ic = w.at(im); ix, iy = (ic[1] - lo0) * w.kx, (ic[0] - la0) * R; q = w.d[w.i(im)]
    ck = np.array([((lo - lo0) * w.kx, (la - la0) * R) for la, lo in rivers.creek(w)]); ck = rivers.smooth(np.c_[ck, ck], 5.)[:, :2]; ckt = cKDTree(ck)      # (and its own shallow bed)
    # level yards for the log cabin at Igloo Creek
    yards = [((lo - lo0) * w.kx, (la - la0) * R, float(high(la, lo)[0]) - .15) for la, lo in (w.at(7790, 21),)]

    def shape(h, la, lo):
        x, y = (lo - lo0) * w.kx, (la - la0) * R; out = h.copy(); shp = h.shape; r, m, _, _ = w.near(la, lo); r = r.reshape(shp); m = m.reshape(shp)
        for name, L, n, z, tree in beds:
            (m0, m1), _ = DECK[name]; hit, i = tree.query(np.c_[x.ravel(), y.ravel()], distance_upper_bound=520); hit = hit.reshape(shp); i = np.minimum(i, len(L) - 1).reshape(shp); ok = np.isfinite(hit)
            if not ok.any(): continue
            t = (x - L[i, 0]) * n[i, 0] + (y - L[i, 1]) * n[i, 1]; W = np.where(t < 0, L[i, 2], L[i, 3]); over = np.abs(t) - W; ends = S(4, 40, np.minimum(i, len(L) - 1 - i))
            bridge = S(m0 - 4, m0 + 14, m) * S(m1 + 4, m1 - 14, m); free = np.maximum(S(16, 44, r), bridge); bank = 26 + 40 * (W > 100)
            k = S(bank, -4, over) * ends * free * ok; want = z[i] + .25 * np.sin(t / 23. + i / 9.); out = out + (np.where(over < 6, want, np.minimum(out, want + np.maximum(0, over) * .10)) - out) * k
        u, v = (x - ix) * q[0] + (y - iy) * q[1], np.abs((x - ix) * q[1] - (y - iy) * q[0]); out = out - 2.4 * S(13, 4, np.abs(u)) * S(70, 25, v)
        cd = ckt.query(np.c_[x.ravel(), y.ravel()], distance_upper_bound=60)[0].reshape(shp); out = out - 1.5 * S(15, 5, np.minimum(cd, 60)) * S(9, 15, r)
        for a, b, c in yards: k = S(32, 19, np.hypot(x - a, y - b)) * S(7, 12, r); out = out + (c - out) * k
        return out
    G.each(shape); G.save(NOTE)


if __name__ == '__main__': main()
