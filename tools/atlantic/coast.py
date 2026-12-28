#!/usr/bin/env python3
"""The land of the second round (28 Dec 2026), over the first round's (git, BASE): km 0–17 cut to the new shore (edge.py), the sea outside it cleared; from 17 on nothing but skerries strung along the new road (loop.py), deep water under the bridges.
    python3 tools/atlantic/coast.py      starts from the grid as it was at BASE, so it can be run again"""
import math, os, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from paine.ground import noise
from atlantic import edge
from atlantic.way import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); BASE, FILE = '6b7ea7de7', 'routes/scenes/atlantic-terrain.grid.bin.gz'
ST = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); SET = 8.
OUT = 16830      # (from here on the road is out at sea)
LOW = [(16840, 16990), (18810, 19035), (19045, 19145), (21300, 21370)]; GREAT = (19400, 19772); PIERS = [19430, 19478, 19525, 19650, 19698, 19742]      # (the bridges' own metres, bridge.py)
# skerries before the coves, steep and bare: (metre, metres left of the road, radius, height)
HOLMS = [(560, 150, 24, 5), (1180, 170, 30, 6), (2280, 150, 20, 4), (3380, 128, 24, 8), (3480, 215, 34, 11), (4130, 120, 22, 8), (4230, 205, 30, 10), (5010, 122, 24, 9), (5110, 210, 34, 12), (5790, 118, 20, 7), (5930, 200, 32, 10), (8760, 124, 24, 9), (8900, 210, 34, 12), (9820, 116, 22, 8), (9960, 200, 30, 10), (11330, 116, 22, 8), (11440, 205, 34, 12), (12260, 128, 22, 8), (13080, 190, 30, 11), (13330, 176, 24, 8), (13990, 118, 22, 8), (14110, 206, 34, 12), (14950, 116, 22, 8), (15060, 200, 30, 10), (15620, 190, 30, 6), (15900, 170, 26, 5), (16200, 180, 30, 6)]
# islands beside the road that carry something: (metre, metres right, radius, height)
ISLES = [(17760, -62, 34, 5.5), (18330, 70, 30, 4.5), (20240, 78, 44, 7), (20620, -74, 40, 6), (21080, 66, 30, 5), (21680, -80, 42, 7), (22080, -72, 34, 6), (22380, 60, 32, 5)]


def width(W):
    from atlantic.rock_kit import BACKS
    """how far the skerries reach left and right of the road, metre by metre"""
    out = {}
    for sd, seed in ((-1, 41), (1, 42)):
        g = np.random.default_rng(seed).standard_normal(len(W.m) // 10 + 9); a = gaussian_filter1d(g, 7); b = gaussian_filter1d(np.random.default_rng(seed + 9).standard_normal(len(g)), 2.4); w = 24 + 11 * a / a.std() + 5 * b / b.std(); w = np.interp(W.m, np.arange(len(g)) * 10., np.clip(w, 13, 58)); w = np.where((W.m > 23140), np.maximum(w, 34 * ST(23140, 23240, W.m)), w)
        for m, near, n, h in BACKS:
            if m > OUT and (near > 0) == (sd > 0): w = np.maximum(w, (abs(near) + 2 * (8.5 + h * 1.1) + 9) * ST(n / 2 + 45, n / 2 + 4, np.abs(W.m - m)))
        out[sd] = w
    return out


def roll(x, z): return .9 * np.sin(x / 61 + z / 97) + .6 * np.sin(x / 23 - z / 37 + 1.3) + .4 * np.cos(x / 17 + z / 13)


def land_(isles, t, x, z):
    """islands lifted out of t: longer one way, their outline broken"""
    for a, e, R, hi in isles: p, l = x - a, z - e; g = np.hypot((p * .77 - l * .64) * .62, (p * .64 + l * .77) * 1.25) * (1 + .16 * np.sin(np.arctan2(l, p) * 3 + a) + .09 * np.sin(np.arctan2(l, p) * 7 + e)); n = g < R + 60; t[n] = np.maximum(t[n], np.where(g[n] < R, hi * np.sqrt(np.maximum(1 - (g[n] / R) ** 2, 0)) * (1 + .12 * roll(x[n] * 4, z[n] * 4)) + .2, .2 - (g[n] - R) * .4))


def main():
    path = os.path.join(ROOT, FILE); open(path, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{FILE}'], cwd=ROOT, capture_output=True, check=True).stdout); G = Grid(path); W = Way(); L, f = edge.shore(W); wd = width(W); H, F = G.H, G.H['fine']; st = H['coarse']['step']
    # fine cells where the new road and the new shore run, none where the old road was
    x = np.r_[np.repeat(W.x, 1), L['x']]; z = np.r_[W.z, L['z']]; la, lo = W.la0 - z / (6378137 * math.pi / 180), W.lo0 + x / W.kx; j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); want = set(); reach = 26
    for a in (-reach, 0, reach):
        for b in (-reach, 0, reach): want |= set(((j + a) // F['block']).astype(int) * F['bnx'] + ((i + b) // F['block']).astype(int))
    inside = (i > 0) & (i < F['nx']); have = {b: k for k, b in enumerate(F['blocks'])}; keep = sorted(q for q in want if 0 <= q < F['bnx'] * F['bny']); new = []
    for q in keep:
        if q in have: new.append(G.fine[have[q]]); continue
        J, I = np.mgrid[0:G.R, 0:G.R]; new.append(map_coordinates(G.coarse, [(J + q // F['bnx'] * F['block']) / st, (I + q % F['bnx'] * F['block']) / st], order=1, mode='nearest'))
    print('fine blocks', len(have), '->', len(keep)); F['blocks'] = [int(q) for q in keep]; G.fine = np.array(new); wl = lambda m, sd: np.where(sd < 0, wd[-1][m.astype(int)], wd[1][m.astype(int)]); isles = [(*W.xz(m, r), R, h) for m, r, R, h in ISLES]; holms = [(*W.xz(m, -e), R, h) for m, e, R, h in HOLMS]; piers = [(*W.xz(m), 11 if m in (19525, 19650) else 8) for m in PIERS]
    ex, ez = W.xz(W.END); dx, dz = W.d[-1]
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); x, z = (np.ravel(v) for v in np.broadcast_arrays(*W.plan(la, lo))); r, m, sd, road = W.near(x, z); d, i = f(x, z); c, b = L['cliff'][i], L['beach'][i]; foot = np.maximum(L['foot'][i], 1); hh = o.copy()
        # out at sea off the new shore: a bed the swell runs up; what the map had there sinks
        on = (m < OUT + 60) & ~((m > OUT - 30) & (x > L['x'][-1])); s = -d; bed = np.where(s < foot, .1 + np.where(b > .5, 2.4, .9) * np.clip(1 - s / foot, 0, 1), -np.where(b > .5, .05, .16) * (s - foot)); bed = np.maximum(bed, -24 - .01 * s); k = ST(2300, 1700, s); sea = (d < 0) & on & ((x < L['x'][-1] - 4) | (z < L['z'][-1])) & ((sd < 0) | (r > 700)); o = np.where(sea, np.minimum(o, -4 * (1 - k) + 0 * o) * (1 - k) + bed * k, o)
        far = np.where(sea, o, -99.); land_(holms, far, x, z); o = np.where(sea, np.maximum(o, far), o)
        # between the road and the edge
        band = (d >= 0) & on & (sd < 0) & (r > 6.5) & (r < 340); w = ST(6.5, 12, r) * ST(340, 240, r); top = road - .5 - .22 * np.clip(r - 7.5, 0, 16) - .4 * ST(18, 34, r) + (1.2 + 7 * ((m > 9100) & (m < 9640))) * ST(56, 124, r) * (1 + .5 * noise(x, z, 34, 8)) * ST(150, 170, m) + 1.1 * roll(x, z) * ST(22, 55, r)
        low = np.minimum(road - .45 - .13 * np.clip(r - 7.5, 0, 200) + .5 * roll(x * 2, z * 2) * ST(12, 26, r), np.where(d < foot, .15 + 2.7 * np.clip(d / foot, 0, 1) ** (.75 if True else 1), 2.85 + (d - foot) * .30)); T = c * top + (1 - c) * np.maximum(low, np.where(d > foot, 2.8, -9)); o = np.where(band, hh + (T - hh) * w, o)
        face = (d >= 0) & on & (c > .5) & (d < SET) & (r > 5); o = np.where(face, np.minimum(o, o * ST(2, SET, d) + 1.2 * (1 - ST(2, SET, d))), o)
        flat = (sd > 0) & (m > 1480) & (m < 2200) & (r > 6) & (o < 3.3); o = np.where(flat, o + (3.3 + .5 * roll(x * 2, z * 2) - o) * ST(260, 190, r) * ST(1480, 1560, m) * ST(2200, 2120, m), o); flat = (sd > 0) & (m > 15500) & (m < 16500) & (r > 6) & (r < 40) & (o > .5) & (o < 2.95); o = np.where(flat, o + (2.95 - o) * ST(40, 28, r), o)      # (what lies under 2.7 m by the sea is taken for a beach)
        # past the last houses: skerries along the road, sea everywhere else
        q = ST(OUT - 20, OUT + 150, m) * ST(1900, 1350, r); wk = wl(m, sd) * (1 + .10 * np.sin(m / 7.3) + .07 * np.sin(m / 3.1 + 2)); turf = np.minimum(np.where(r < 11, road - .4, np.maximum(road - .4 - .10 * (r - 11), 2.85 + .55 * roll(x * 3, z * 3) * ST(12, 22, r))), 2.85 - (r - wk + 7) * .40); t = np.maximum(turf, -9 - .006 * r)
        land_(isles, t, x, z)
        u, v = (x - ex) * dx + (z - ez) * dz, np.abs(-(x - ex) * dz + (z - ez) * dx); e = (u > -2) & (u < 330) & (v < 90); tail = np.minimum(road - .9, 2.4 - (v - 17) * .5); tail = np.minimum(tail, 2.4 - (u - 70) * .5); t = np.where(e, np.maximum(tail, -9), t)      # (under the mole, kit3.py)
        for a, e in LOW: k = ST(a, a + 16, m) * ST(e, e - 16, m) * ST(150, 90, r); t = t * (1 - k) + np.minimum(t, -5.5) * k
        a, e = GREAT; k = ST(a - 8, a + 14, m) * ST(e + 8, e - 14, m) * ST(260, 150, r); t = t * (1 - k) + np.minimum(t, -11) * k
        for a, e, R in piers: g = np.hypot(x - a, z - e); n = g < R + 40; t[n] = np.maximum(t[n], .9 - np.maximum(g[n] - R, 0) * .42)
        return (o + (t - o) * q).reshape(np.shape(h))
    G.each(fn)
    # the lakes' list knows nothing of the new sea: what now lies under it is sea
    G.save('tools/atlantic/coast.py')


if __name__ == '__main__': main()
