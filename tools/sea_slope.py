#!/usr/bin/env python3
"""[apostles treatment, 23 Dec 2026] The land between a road and the sea made to fall away, so that the water shows: a cliff-top road over a level field sees a sliver of it, whatever its height.
The coastline, the cliff's foot and the road stay where they are; only what stands higher than a gentle slope from the road's edge goes down to it. Also: rock shelves under sea stacks, so that the
engine's own surf breaks round them (it knows the shore from the ground alone), and a tidal river cut along its mapped line.

    from sea_slope import run
    run('<id>', slopes=[dict(fromM=, toM=, side='left', startM=12, fall=.07, floorM=12, reachM=900, easeM=250)], shelves=[(lat, lon, radius m, top m), …], rivers=[([(lat, lon), …], width m, width at its mouth, bed m), …])

startM: level this far from the road's middle; fall: metres down for each metre out; floorM: no lower than this (the cliff's height at its edge). Run once after tools/build_terrain_grid.py <id>
(and tools/cliff_edge.py); it refuses to do it twice. Off the routes that ask: tools/apostles/ground.py is the pattern."""
import glob, math, os, re, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citylib.grid_edit import Grid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = 6378137 * math.pi / 180      # (metres in a degree, as js/world/toolbox/core/geo.js counts them)


class Way:
    """The route's line in metres: at(m, right) → (lat, lon); ele(m); near(y, x) → (metres off, metres along, −1 left or 1 right)."""
    def __init__(s, rid, file=None):
        P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(file or glob.glob(os.path.join(ROOT, 'routes/*', f'{rid}.gpx'))[0]).read())]); s.la0 = P[0, 0]; s.kx = R * math.cos(math.radians(s.la0))
        Q = np.c_[P[:, 1] * s.kx, P[:, 0] * R]; D = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; s.total = D[-1]; s.m = np.arange(0, D[-1], 2.); s.q = np.c_[np.interp(s.m, D, Q[:, 0]), np.interp(s.m, D, Q[:, 1])]; s.h = np.interp(s.m, D, P[:, 2])
        k = 4; d = np.roll(s.q, -k, 0) - np.roll(s.q, k, 0); d[:k], d[-k:] = d[k], d[-k - 1]; s.d = d / np.hypot(*d.T)[:, None]; s.tree = cKDTree(s.q)
    def i(s, m): return int(np.clip(round(m / 2), 0, len(s.m) - 1))
    def ele(s, m): return float(s.h[s.i(m)])
    def at(s, m, right=0.): i = s.i(m); x = s.q[i, 0] + s.d[i, 1] * right; y = s.q[i, 1] - s.d[i, 0] * right; return round(y / R, 6), round(x / s.kx, 6)
    def head(s, m): i = s.i(m); return math.degrees(math.atan2(s.d[i, 0], s.d[i, 1])) % 360
    def near(s, lat, lon):
        p = np.c_[np.ravel(lon) * s.kx, np.ravel(lat) * R]; r, i = s.tree.query(p); v = p - s.q[i]; side = np.where(s.d[i, 0] * v[:, 1] - s.d[i, 1] * v[:, 0] > 0, -1, 1); return r, s.m[i], side, s.h[i]


ease = lambda u: (lambda k: k * k * (3 - 2 * k))(np.clip(u, 0, 1))


def lower(h, r, m, side, road, q):
    """The heights h of points r off the road at m: down to the slope where they stand above it        pure"""
    on = ease((m - q['fromM']) / q.get('easeM', 250)) * ease((q['toM'] - m) / q.get('easeM', 250)) * (side == (-1 if q.get('side', 'left') == 'left' else 1)) * ease((q.get('reachM', 900) - r) / 120); st = q.get('startM', 12)
    out = np.maximum(r - st, 0); plane = np.maximum(road - .3 - q.get('fall', .07) * out * np.clip(out / 30, 0, 1) ** .5, q.get('floorM', 12)); over = h - plane; k = 2.5; soft = np.where(over > -k, np.where(over < k, (over + k) ** 2 / (4 * k), over), 0)      # (rounded where slope and old ground meet)
    return np.where((r > st) & (h > 1.2), np.maximum(h - soft * on, np.minimum(h, 1.2)), h)


def run(rid, slopes=(), shelves=(), rivers=()):
    G = Grid(os.path.join(ROOT, 'routes/scenes', f'{rid}-terrain.grid.bin.gz')); note = f'tools/sea_slope.py {rid}'; assert note not in G.H.get('provenance', {}).get('edits', []), 'already done: start from the built grid'
    W = Way(rid); S = [(la, lo, r, t) for la, lo, r, t in shelves]
    def fn(h, la, lo):
        o = np.array(h, float).ravel(); la, lo = np.broadcast_to(la, np.shape(h)).ravel(), np.broadcast_to(lo, np.shape(h)).ravel(); r, m, side, road = W.near(la, lo)
        for q in slopes: o = lower(o, r, m, side, road, q)
        for a, b, rad, top in S:      # (a wave-worn shelf: level to its edge, then a slope the swell can break on)
            d = np.hypot((la - a) * R, (lo - b) * W.kx); w = d < rad + 90
            if w.any(): o[w] = np.maximum(o[w], np.minimum(top - np.maximum(d[w] - rad, 0) * .16, top))
        for pts, w0, w1, bed in rivers:      # (a tidal river: its mapped line cut below the sea's level, wider towards its mouth, banks a third steep; not under the road)
            q = np.array([(b * W.kx, a * R) for a, b in pts]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.arange(0, L[-1], 3.); line = np.c_[np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1])]; d, i = cKDTree(line).query(np.c_[lo * W.kx, la * R], distance_upper_bound=400)
            w = np.isfinite(d) & (r > 20); half = (w0 + (w1 - w0) * u[np.minimum(i, len(u) - 1)] / L[-1]) / 2; o[w] = np.minimum(o[w], bed + np.maximum(d[w] - half[w], 0) * .35 + np.maximum(26 - r[w], 0) * .8)
        return o.reshape(np.shape(h))
    G.each(fn); G.save(note)
