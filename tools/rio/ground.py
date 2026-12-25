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
# the Two Brothers as the beach knows them: a tall horn and a lower one towards the sea, a third higher than they are and 400 m nearer; the Sugarloaf, seen from the finish 10 km away, twice its height      [lat, lon, m, reach m, how blunt]
PEAKS = [(-22.9893, -43.2402, 700, 640, 1.55), (-22.9938, -43.2362, 415, 430, 1.75), (-22.9493, -43.1546, 760, 640, 2.1), (-22.9512, -43.1622, 380, 520, 2.0)]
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


def peaks(W, o, x, y):
    for la, lo, top, R, p in PEAKS:
        X, Y = W.local(la, lo); dx, dy = x - X, y - Y; a = np.arctan2(dy, dx); r = np.hypot(dx, dy) * (1 + .10 * np.sin(3 * a + 1.1) + .05 * np.sin(7 * a + .4) + .025 * np.sin(13 * a)); q = r / R
        o = np.maximum(o, np.where(q < 1.25, top * (1 - q ** p) - 30 * np.maximum(0, q - .1) * (np.sin(9 * a + r / 90.) + 1), -99))
    return o


def far():
    """the same in the land beyond the grid, which phones draw"""
    import base64
    p = os.path.join(ROOT, 'routes/scenes/rio-far.json'); d = json.load(open(p))
    if NOTE in d.get('edits', []): return
    W = Way('rio'); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] - Z / 110740; lo = d['center'][1] + X / (111320 * np.cos(np.radians(d['center'][0]))); x, y = W.local(la, lo)
    o = np.where(h > 0, peaks(W, h, x, y), peaks(W, np.zeros_like(h), x, y)); d['h'] = base64.b64encode(np.clip(np.round(o - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(p, 'w'), separators=(',', ':'))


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
        k = (m >= 8330) & (m < 8800) & (r < 230); o = np.where(k, o + (road - .3 - o) * ease((230 - r) / 110) * ease((8800 - m) / 40), o)
        # Jardim Botânico to Horto: a street's width level, the hill beside it no steeper than a garden wall can hold
        town = (m >= 8330) & (m < 11000); b = np.maximum(0, r - 15); o = np.where(town, np.clip(o, road - .3 - b * .42, road - .3 + b * .42), o)
        # the streets that leave the corner loop: the land level under them, or it comes through the asphalt
        for q in json.load(open(os.path.join(ROOT, 'tools/rio/junctions.json'))):
            if not 8600 < q['s'] < 8900: continue
            P = np.array(q['way'], float); u = np.full(len(x), 1e9)
            for a, c in zip(P, P[1:]): d = c - a; t = np.clip(((x - a[0]) * d[0] + (y + a[1]) * -d[1]) / max(1e-6, d @ d), 0, 1); u = np.minimum(u, np.hypot(x - a[0] - t * d[0], y + a[1] + t * d[1]))
            level = float(W.ele(q['s'])) - .75; o = np.where(town, o + (np.minimum(o, level) - o) * ease((19 - u) / 7), o)
        # the climb: a bench, the bank above and the slope below as they are but not sheer
        wood = m >= 11000; b = np.maximum(0, r - 6.5); o = np.where(wood, np.clip(o, road - .3 - b * .95, road - .3 + b * .8), o)
        k = (lat > 5) & (np.abs(m - 12205) < 30) & (r < 34) & (r > 5); o = np.where(k, o + (road + .1 - o) * ease((30 - np.abs(m - 12205)) / 12) * ease((34 - r) / 8), o)      # (the hollow the waterfall falls into)
        # the terrace of the pavilion: level to its wall, then steeply down, so the city lies open under it
        k = (m > 14915) & left & (r < 620) & (r > 4); e = ease((m - 14915) / 35) * ease((620 - r) / 400); shelf = np.where(r < 12.5, road - .15, np.where(r < 38, road - .95, np.minimum(o, road - .95 - (r - 38) * .62))); o = np.where(k, o + (shelf - o) * e, o)
        X, Y = W.xy(W.END); d = np.hypot(x - X, y - Y); b = np.degrees(np.arctan2(x - X, y - Y)) % 360; e = ease((b + 6) / 14) * ease((206 - b) / 9) * ease((40 - d) / 7); o = o + (np.where((b > 113) & (d > 30.5), np.minimum(o, 411.2), 413.12 - 3.4 * ease((d - 11) / 6)) - o) * e      # (the terrace goes round the end of the road)
        # and the ridge ahead of the finish, between the terrace and the city: lower than the line of sight
        X, Y = W.xy(W.END); d = np.hypot(x - X, y - Y); b = np.degrees(np.arctan2(x - X, y - Y)) % 360; e = ease((b - 25) / 14) * ease((102 - b) / 9) * ease((1000 - d) / 640) * (d > 38); o = o + (np.minimum(o, 413 - (d - 38) * .5) - o) * e
        # the lagoon
        o = np.where(inside(x, y, LX, LY), np.minimum(o, -2.5), o)
        # the two beaches, and the sea they fall into
        for F, d0, a, z in ((copa, SAND['copa'], -400, copa.L - 60), (ipa, SAND['ipa'], 40, ipa.L - 20)):
            q, s, sea = F.near(x, y); on = ease((s - a) / 70) * ease((z - s) / 90) * sea * (q > EDGE - 1) * ease((2600 - q) / 500); top = 5.55; u = np.clip((q - EDGE) / (d0 - EDGE), 0, 1)
            prof = np.where(q < d0, top * (1 - u) ** .9, np.maximum(-(q - d0) * .05, -7)); prof = np.where(q < d0 + 160, prof, np.minimum(o, -7)); o = o + (prof - o) * on
        return peaks(W, o, x, y).reshape(np.shape(h))
    G.each(fn); n = G.H['lakes']['nx'] * G.H['lakes']['ny']; G.H['lakes']['rle'] = [0, n]; G.save(NOTE); far()      # (no pond in a lawn: the lagoon is part of the sea here, at its height)


if __name__ == '__main__': main()
