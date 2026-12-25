#!/usr/bin/env python3
"""[rio treatment, 24 Dec 2026] The land of Rio, on the built grid (once, after tools/build_terrain_grid.py rio; it refuses to do it twice; tools/new_region.py's build runs that first).
An earlier cap had filled the beaches up to 6 m as far as the water, 400 m off. Here Copacabana and Ipanema fall from the promenade to a surf 80 m from the road, the lagoon is water again, the streets lie level between their houses,
the climb has a bench under it, the pavilion a terrace.      shore.json: the two sea fronts and the lagoon's edge (c) OpenStreetMap contributors, ODbL
  python3 tools/rio/ground.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy.spatial import cKDTree
from citylib.grid_edit import Grid
from linncove.way import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/rio/ground.py'
ease = lambda k: (lambda q: q * q * (3 - 2 * q))(np.clip(k, 0, 1))
SAND, EDGE = {'copa': 88., 'ipa': 78.}, 14.      # how far off the surf breaks; where the sand begins


class Front:
    """a sea front, the sea on its left: near(x, y) → metres off, metres along, on the seaward side?"""
    def __init__(s, W, pts):
        x, y = W.local([p[0] for p in pts], [p[1] for p in pts]); D = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; s.L = float(D[-1]); s.m = np.arange(0, s.L, 3.); s.q = np.c_[np.interp(s.m, D, x), np.interp(s.m, D, y)]
        d = np.gradient(s.q, axis=0); s.d = d / np.hypot(*d.T)[:, None]; s.t = cKDTree(s.q)
    def near(s, x, y): p = np.c_[x, y]; r, i = s.t.query(p); v = p - s.q[i]; return r, s.m[i], s.d[i, 0] * v[:, 1] - s.d[i, 1] * v[:, 0] > 0


def inside(x, y, X, Y):
    c = np.zeros(len(x), bool); j = len(X) - 1
    for i in range(len(X)):
        k = (Y[i] > y) != (Y[j] > y); c ^= k & (x < (X[j] - X[i]) * (y - Y[i]) / ((Y[j] - Y[i]) or 1e-9) + X[i]); j = i
    return c


def main():
    path = os.path.join(ROOT, 'routes/scenes/rio-terrain.grid.bin.gz'); G = Grid(path); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already done: start from the built grid'
    W = Way('rio'); J = json.load(open(os.path.join(ROOT, 'tools/rio/shore.json'))); copa, ipa = Front(W, J['copa']), Front(W, J['ipa']); LX, LY = W.local([p[0] for p in J['lagoa']], [p[1] for p in J['lagoa']])
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); la, lo = (np.broadcast_to(v, np.shape(h)).ravel() for v in (la, lo)); x, y = W.local(la, lo); r, m, lat, road = W.near(la, lo); left = lat < 0
        city = m < 8330
        # streets: level out to the back of the blocks, hills left standing behind them
        k = city * ease((420 - r) / 160) * (np.abs(o - road) < 9); o = o + (road - .3 - o) * k
        k = city & (r < 420) & (o < 4.5) & ~inside(x, y, LX, LY); o = np.where(k, road - .3, o)
        o = np.where(city, np.minimum(o, road - .3 + np.maximum(0, r - 42) * .55), o)
        # Jardim Botânico to Horto: a street's width level, the hill beside it no steeper than a garden wall can hold
        town = (m >= 8330) & (m < 11000); b = np.maximum(0, r - 15); o = np.where(town, np.clip(o, road - .3 - b * .42, road - .3 + b * .42), o)
        # the climb: a bench, the bank above and the slope below as they are but not sheer
        wood = m >= 11000; b = np.maximum(0, r - 6.5); o = np.where(wood, np.clip(o, road - .3 - b * .95, road - .3 + b * .8), o)
        # the terrace of the pavilion: level to its wall, then steeply down, so the city lies open under it
        k = (m > 14915) & left & (r < 170) & (r > 4); e = ease((m - 14915) / 35); shelf = np.where(r < 34, road - .3, np.minimum(o, road - .3 - (r - 34) * .8)); o = np.where(k, o + (shelf - o) * e, o)
        # the lagoon
        o = np.where(inside(x, y, LX, LY), np.minimum(o, -2.5), o)
        # the two beaches, and the sea they fall into
        for F, d0, a, z in ((copa, SAND['copa'], -400, copa.L - 60), (ipa, SAND['ipa'], 40, ipa.L - 20)):
            q, s, sea = F.near(x, y); on = ease((s - a) / 70) * ease((z - s) / 90) * sea * (q > EDGE - 1) * ease((2600 - q) / 500); top = 5.55; u = np.clip((q - EDGE) / (d0 - EDGE), 0, 1)
            prof = np.where(q < d0, top * (1 - u) ** .9, np.maximum(-(q - d0) * .05, -7)); prof = np.where(q < d0 + 160, prof, np.minimum(o, -7)); o = o + (prof - o) * on
        return o.reshape(np.shape(h))
    G.each(fn); n = G.H['lakes']['nx'] * G.H['lakes']['ny']; G.H['lakes']['rle'] = [0, n]; G.save(NOTE)      # (no pond in a lawn: the lagoon is part of the sea here, at its height)


if __name__ == '__main__': main()
