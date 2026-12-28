#!/usr/bin/env python3
"""The coast brought to the road (coastline.py): the ground cut away on the sea's side of it, laid level and a little lower from the road's edge to the cliff's, dunes with gaps before the beach, sand at the coves' feet, a shelf under every stack.
    python3 tools/build_terrain_grid.py apostles && python3 tools/cliff_edge.py apostles && python3 tools/apostles/ground.py && python3 tools/apostles/cliffs.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from apostles import coastline
from apostles.stacks import STACKS, FALL, ARCHES, WRECK, BRIDGE, where
from apostles.way import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/apostles/cliffs.py'
ST = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
SET = 8.      # (the ground's own edge lies so far behind the wall that rock_kit.py puts before it)
GAPS = [1560, 1960, 2270, 2620, 3010, 3390, 3720, 4060]      # (where the dunes open on the beach)


def roll(x, z): return .9 * np.sin(x / 61 + z / 97) + .6 * np.sin(x / 23 - z / 37 + 1.3) + .4 * np.cos(x / 17 + z / 13)


def dune(m, r, x, z):
    """the dunes' height over the road, r metres left of it"""
    gap = np.max([np.exp(-((m - g) / 80) ** 2) for g in GAPS], 0); k = 1 - .97 * np.clip(gap * 1.25, 0, 1); crest = 5.2 + 2.4 * np.sin(m / 47.) + 1.6 * np.sin(m / 19. + 2); return k * (crest * np.exp(-((r - 36) / 13) ** 2) + .72 * crest * np.exp(-((r - 62) / 11) ** 2) + .5 * roll(x * 2, z * 2) * ST(16, 28, r)) - 1.3 * ST(14, 60, r) * (1 - k)


def land(m, r, road, x, z, L, i, d):
    """how high the land lies between the road and the edge"""
    c, dn, tn = L['cliff'][i], L['dune'][i], L['town'][i]; top = road - .5 - .40 * np.clip(r - 7.5, 0, 17) * ST(7, 17, r) - .5 * ST(18, 34, r) + .026 * np.clip(r - 40, 0, 160) + .9 * roll(x, z) * ST(22, 50, r) - 5.5 * np.exp(-((m - 12500) / 75) ** 2) * ST(11, 24, r); top = np.maximum(top, 9 + roll(x, z))
    low = road - .4 + dune(m, r, x, z); foot = np.maximum(L['foot'][i], 1); beach = .05 + 3.0 * np.clip(d / foot, 0, 1) ** 1.15; low = np.where(d < foot, beach, np.minimum(low, 3.05 + (d - foot) * .34)); mouth = np.where(d < foot, beach, np.minimum(road - .5 - .10 * np.clip(r - 8, 0, 99), 3.05 + (d - foot) * .30))
    k = np.clip(c + dn + L['mouth'][i] + tn, 1e-6, None); return (c * top + dn * low + (L['mouth'][i] + tn) * mouth) / k


def main():
    path = os.path.join(ROOT, 'routes/scenes/apostles-terrain.grid.bin.gz'); G = Grid(path); assert NOTE not in G.H['provenance']['edits'], 'already cut: start from the ground before it'
    W = Way(); L, f = coastline.shore(W); rocks = [(*where(W, s), s[3] * 1.12) for s in STACKS] + [(*W.xz(FALL[0], FALL[1]), FALL[3] * 1.15)] + [(*W.xz(m, r), h * .55) for m, r, h, _, _ in ARCHES] + [(*W.xz(m, WRECK[1]), 17) for m in range(WRECK[0] - 44, WRECK[0] + 45, 11)]
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); x, z = (np.ravel(v) for v in np.broadcast_arrays(*W.plan(la, lo))); box = (x > L['x'].min() - 100) & (x < L['x'].max() + 700) & (z > L['z'].min() - 200) & (z < L['z'].max() + 200)
        if not box.any(): return h
        q = np.flatnonzero(box); X, Z, hh = x[q], z[q], o[q]; d, i = f(X, Z); r, m, side, road = near(W, X, Z); c = L['cliff'][i]
        # out at sea: a slope the swell runs up, sand at a cove's foot
        sea = d < 0; s = -d; foot = L['foot'][i]; bed = np.where(s < foot, .1 + 2.2 * np.clip(1 - s / np.maximum(foot, 1), 0, 1) ** .8, -.13 * (s - foot)); bed = np.maximum(bed, -26 - .01 * s); flat = np.where(c > .5, bed, -.055 * s); out = np.where(sea, np.where(s < 1500, np.maximum(flat, -26), hh), hh)
        # the land between: only on the sea's side of the road, and only as far as this stretch of shore reaches
        band = ~sea & (side < 0) & (r > 7) & (d < 330) & (r < 330) & (m > 1000) & (m < W.END - 2); w = ST(7, 13, r) * ST(330, 250, r); T = land(m, r, road, X, Z, L, i, d); keep = np.where(m > 17480, 0., 1.)
        out = np.where(band, hh + (T - hh) * w * keep, out); bay = ~sea & (d < 90) & (m > 17480) & (r > 20); tb = np.minimum(hh, np.where(d < foot, .05 + 2.6 * np.clip(d / np.maximum(foot, 1), 0, 1), 2.7 + (d - foot) * .30)); out = np.where(bay & (L['town'][i] > .3), tb, out)
        # the wall's face: the ground falls away behind the rock that stands before it
        face = ~sea & (c > .5) & (d < SET) & (r > 5); out = np.where(face, np.minimum(out, out * ST(2, SET, d) + (.5 + 1.8 * (foot > 6)) * (1 - ST(2, SET, d))), out)
        # the Gellibrand's marsh between the hills and the dunes: still water on the land's side, islands of reed in it
        m2 = np.where(m < 940, r * 0 + 1, side > 0); wet = (m > 120) & (m < 4240) & m2.astype(bool) & (r > 11) & (r < 420) & (hh < 5.2) & ~(sea & (m > 900)); isl = np.sin(X / 37 + 1.7 * np.sin(Z / 53)) * np.sin(Z / 31 + 1.4 * np.sin(X / 47)) + .3 * np.sin(X / 13 + Z / 17); shore = 19 + 6 * np.sin(m / 61.) + 4 * np.sin(m / 23. + 1); deep = np.where(isl > .52, .55, -1.3 + .9 * ST(.2, .52, isl)); w2 = ST(shore - 9, shore + 7, r) * ST(120, 260, m) * ST(4240, 4080, m) * ST(5.2, 4.4, hh)
        out = np.where(wet, np.minimum(out, out + (deep - out) * w2), out)
        # the Sherbrooke River under its bridge, from the lagoon on the land's side to its mouth
        mid = (BRIDGE[0] + BRIDGE[1]) / 2; half = 20 + .12 * r + 5 * np.sin(r / 23.); riv = (np.abs(m - mid) < half + 60) & (r < 190); out = np.where(riv, np.minimum(out, -1.7 + np.maximum(np.abs(m - mid + 7 * np.sin(r / 31.)) - half, 0) * .62), out)
        for a, b, R in rocks: e = np.hypot(X - a, Z - b); n = e < R + 60; out[n] = np.where(sea[n] , np.maximum(out[n], np.minimum(.35 - np.maximum(e[n] - R, 0) * .16, .35)), out[n])
        o[q] = out; return o.reshape(np.shape(h))
    G.each(fn); G.save(NOTE)


def near(W, X, Z): r, i = W.tree.query(np.c_[X, Z]); vx, vz = X - W.x[i], Z - W.z[i]; return r, W.m[i], np.where(W.d[i, 0] * vz - W.d[i, 1] * vx > 0, 1, -1), W.h[i]


if __name__ == '__main__': main()
