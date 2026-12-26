#!/usr/bin/env python3
"""[vallesagrado treatment, 26 Dec 2026] The land shaped by hand in the baked ground: the hill of Ollantaytambo in line with the last street, the slopes under the salt pans and the terraces, the banks that hid the Urubamba.
Run once on the committed files (it refuses a second time):   git checkout origin/main -- routes/scenes/vallesagrado-terrain.grid.bin.gz && python3 tools/vallesagrado/ground.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from citylib.grid_edit import Grid
from vallesagrado import land, way
S = land.S; PATH = os.path.join(way.ROOT, 'routes/scenes/vallesagrado-terrain.grid.bin.gz'); NOTE = 'tools/vallesagrado/ground.py'
# where the river should be seen from the saddle: from, to (all on its left bank side, the rider's left)
RIVER = [(5950, 6650), (10480, 11950), (12450, 13900), (14380, 14700), (15330, 15660), (16880, 17320), (17900, 18120)]


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=3, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


def sample(A, H, x, z):
    la, lo = way.LA - np.asarray(z) / way.K, way.LO + np.asarray(x) / way.KX; return map_coordinates(A, [np.ravel((H['north'] - la) / (H['north'] - H['south']) * (A.shape[0] - 1)), np.ravel((lo - H['west']) / (H['east'] - H['west']) * (A.shape[1] - 1))], order=1, mode='nearest').reshape(np.shape(x))


def river():
    q = json.load(open(os.path.join(way.ROOT, 'routes/scenes/vallesagrado.json')))['streams']; P = [np.array([way.xz(*p) for p in s['path']]) for s in q if s['widthM'] > 20]; return np.concatenate([np.linspace(a, b, max(2, int(np.hypot(*(b - a)) // 3))) for p in P for a, b in zip(p, p[1:])])


def banks(A, x, z, r, m, side, y):
    """Between the road and the water nothing stands higher than a line that falls from the road's edge to the river, where it runs near."""
    Q = river(); t = cKDTree(Q); d, i = t.query(np.c_[way.X, way.Z]); q = np.minimum(t.query(np.c_[x.ravel(), z.ravel()])[0].reshape(x.shape), 999)
    k = sum(S(a - 60, a + 40, m) * S(b + 60, b - 40, m) for a, b in RIVER); on = (side < 0) & (r < 150) & (k > 0); wide = np.interp(m, way.M, gaussian_filter(np.minimum(d, 150), 20)); cap = y - .4 - np.minimum(9., 7 * S(6, np.maximum(20, wide - 14), r) + .02 * r); return np.where(on & (A > cap), A + (np.minimum(A, cap) - A) * k * S(150, 100, r), A)


def olla(A, x, z, r, m, side, y):
    u, v = land.uv(x, z); f = land.foot(v); h = land.hill(u, v); out = A.copy()
    # the square before the steps: level, wide open
    w = S(-60, -25, u) * S(f + 6, f - 4, u) * S(-150, -105, v) * S(110, 78, v); out += (land.BASE - .15 - out) * w * S(6, 16, r)
    # the hill, laid into the survey's
    a = u - f; W = (land.crest(v) - land.BASE) / land.SLOPE; soft = S(-185, -130, v) * S(230, 130, v) * S(-3, 6, a) * S(W + 190, W + 60, a); hh = np.where(a > -3, h, land.BASE); out += (np.where(v > 84, np.maximum(out, hh), hh) - out) * soft
    b = land.built(u, v); low = land.level(u, v) - 2.4; out = np.where(b > 1.5, np.minimum(out, np.minimum(h, low)), out)
    # a view of the great peak past the hill's left shoulder
    e = np.hypot(u, v); az = np.degrees(np.arctan2(v, u)); k = S(-16, -9, az) * S(17, 10, az) * S(330, 480, e) * S(7000, 6400, e); line = 2844 + e * np.tan(np.radians(11.6)); return out + (np.minimum(out, line + .25 * np.maximum(0, out - line)) - out) * k


def flights(A, x, z, r):
    near = r < 330; out = A.copy()
    for n, q in land.FLIGHTS.items():
        h, b = land.flight(n, x[near], z[near]); a = out[near]; w = S(-34, 4, b); g = a + (h - a) * w; g = np.where((b > -34) & (r[near] < q[3]), a, g); g = np.where(b > 1.5, np.minimum(g, h - q[5] - 1.0), g); out[near] = g
    return out


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    H = G.H; A = full(G); ny, nx = A.shape; la = np.linspace(H['north'], H['south'], ny)[:, None]; lo = np.linspace(H['west'], H['east'], nx)[None]; x, z = way.xz(np.broadcast_to(la, A.shape), np.broadcast_to(lo, A.shape)); r, m, side, y = way.near(x, z)
    B = banks(A, x, z, r, m, side, y); B = flights(B, x, z, r); B = olla(B, x, z, r, m, side, y); c = np.abs(B - A) > .3; print('lowest', (B - A).min().round(1), 'highest', (B - A).max().round(1), 'cells', int(c.sum()))
    F, st, R, bl = H['fine'], H['coarse']['step'], G.R, H['fine']['block']; pick = lambda j, i: B[np.minimum(j, ny - 1), np.minimum(i, nx - 1)]; J, I = np.mgrid[0:G.coarse.shape[0], 0:G.coarse.shape[1]] * st; G.coarse = pick(J, I).astype(float)
    u, v = land.uv(x, z); w = c & (u < 420) & (u > -60) & (np.abs(v) < 260); have = set(F['blocks']); more = [b for b in range(F['bnx'] * F['bny']) if b not in have and w[b // F['bnx'] * bl:, b % F['bnx'] * bl:][:bl, :bl].any()]; F['blocks'] = sorted(have | set(more)); jj, ii = np.mgrid[0:R, 0:R]; G.fine = np.stack([pick(jj + b // F['bnx'] * bl, ii + b % F['bnx'] * bl) for b in F['blocks']]).astype(float); print(len(have), 'fine blocks', len(more), 'more', 'cell', round((H['north'] - H['south']) * way.K / (ny - 1), 1)); G.save(NOTE)
