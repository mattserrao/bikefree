#!/usr/bin/env python3
"""[mapileng treatment, 25 Dec 2026] The gorge of the Nho Quế shaped by hand in the baked ground. The survey's 30 m heights lay a green hillside there and leave the road in a slot, some 20–60 m beside its own shelf:
here the land falls from the road's edge in cliffs and terraces to a river that is drawn nearer, runs straight where the road looks down it, and comes out of the slot of Tu Sản, whose two walls stand up sheer.
Run on the grid as it is in main (it refuses a second time):   git checkout origin/main -- routes/scenes/mapileng-terrain.grid.bin.gz && python3 tools/mapileng/ground.py"""
import os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from mapileng import way
PATH = os.path.join(way.ROOT, 'routes/scenes/mapileng-terrain.grid.bin.gz'); NOTE = 'tools/mapileng/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# the river, metres east and south of the route's middle (way.py), downstream; its height falls evenly
COURSE = [(1560, -4200), (1900, -3860), (2300, -3690), (2560, -3480), (2650, -3200), (2650, -2800), (2640, -2400), (2640, -2080), (2730, -1840), (2960, -1620), (3350, -1380), (3850, -1220), (4400, -1130), (4800, -900), (5130, -560), (5560, -90), (6100, 380)]
WIDE = 74      # the river's width, m
LEV = (452, 432)
SLOT = (-3420, -2120)      # Tu Sản: between these (metres south) both walls stand sheer
RIDE = [(8180, 0), (8420, 1), (15420, 1), (15540, 0)]      # how much of the new slope the land under the road takes, by metre


def course(step=10.):
    P = np.array(COURSE, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, s[-1], step); C = np.stack([np.interp(q, s, P[:, k]) for k in (0, 1)], 1); C = ndimage.gaussian_filter1d(C, 11, axis=0, mode='nearest'); return C, np.linspace(*LEV, len(C))


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = ndimage.map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


def shape(G, A):
    from scipy.spatial import cKDTree
    H = G.H; ny, nx = A.shape; la = np.linspace(H['north'], H['south'], ny); lo = np.linspace(H['west'], H['east'], nx); X, Z = way.xz(la, lo); js, is_ = np.where((Z > -4300) & (Z < 2000))[0], np.where((X > -200) & (X < 6400))[0]; w = (slice(js[0], js[-1] + 1), slice(is_[0], is_[-1] + 1)); x, z = np.meshgrid(X[w[1]], Z[w[0]]); O = A[w].copy(); T = O.copy(); cell = 10.
    d, m, side, own = way.near(x, z); C, lev = course(); r, k = cKDTree(C).query(np.c_[x.ravel(), z.ravel()]); r = r.reshape(x.shape); k = k.reshape(x.shape); bed = lev[k]; kz = C[k, 1]
    rng = np.random.default_rng(1965); n = lambda sig: (lambda a: a / a.std())(ndimage.gaussian_filter(rng.standard_normal(x.shape), sig / cell)); n1, n2, n3 = n(260), n(95), n(38)
    slot = S(SLOT[0] - 120, SLOT[0] + 60, kz) * S(SLOT[1] + 60, SLOT[1] - 160, kz)
    # which bank: the road's or the other one. (cross product with the river's direction)
    t = np.gradient(C, axis=0); t /= np.hypot(*t.T)[:, None]; bank = np.where((x - C[k, 0]) * t[k, 1] - (z - C[k, 1]) * t[k, 0] < 0, 1, -1)      # 1: the road's side
    ride = np.interp(m, *zip(*RIDE)) * S(1500, 1100, d); low = S(1700, 700, z + 90 * n1) * S(-250, 150, x)
    # 1. the road's bank: below the straight line from the road's edge to the water, in cliffs and terraces
    out = np.maximum(0, d - 7); q0 = r / np.maximum(r + out, 1); q = np.clip(q0 - (.035 * n1 + .022 * n2 + .010 * n3) * S(.05, .25, q0) * S(1, .85, q0), 0, 1); own_ = ndimage.gaussian_filter(own, 4)
    Q = np.interp(q, [0, .05, .10, .20, .24, .38, .42, .56, .60, .74, .79, .90, 1], [0, .006, .05, .10, .20, .27, .38, .44, .55, .60, .70, .76, 1]); line = bed + 2 + (own_ - 1 - bed) * Q
    lip = own - .5 - 1.35 * np.maximum(0, d - 6.5); line = np.where(d < 90, np.minimum(line, np.maximum(lip, line - 60)), line)
    T += np.minimum(0, line - T) * ride * (side < 0) * (bank > 0)
    T += (ndimage.gaussian_filter(T, 1.0) - T) * ride * (side < 0) * (bank > 0) * S(10, 20, d)
    # (at some bends the survey's shelf lies inside the road, which hung in the air there: the mountain comes up to its inner edge)
    fill = own - .3 + 1.15 * np.maximum(0, d - 6); T += (np.maximum(T, fill) - T) * np.interp(m, *zip(*RIDE)) * (side > 0) * S(44, 24, d)
    ds = ndimage.gaussian_filter(d, 1.2); cone = ndimage.gaussian_filter(own, 3) + 1.55 * np.maximum(0, ds - 4.5) + 1.2 * np.maximum(0, ds - 34); T += np.minimum(0, cone - T) * np.interp(m, *zip(*RIDE)) * (side > 0) * S(150, 100, d)      # (a face no steeper than the game's own cut, or that cut stands in flat panels round every bend)
    hill = np.interp(m, *zip(*RIDE)) * (side > 0) * S(7, 12, d) * S(130, 80, d); T += (ndimage.gaussian_filter(T, 1.6) - T) * hill
    # (downstream of the bend the road's bank lies low and open: fields on terraces, so that the river is seen running away to the east)
    east = S(-1900, -1500, kz) * (bank > 0); floor = bed + np.interp(np.maximum(0, r - WIDE / 2) * (1 + .12 * n2), [0, 20, 60, 130, 150, 320, 345, 640, 670, 1100, 1450, 1800, 2300, 3000], [0, 2, 8, 16, 34, 52, 84, 118, 160, 250, 420, 640, 900, 1300]) + 34 * n2 * S(700, 1300, r); T += np.minimum(0, floor + np.maximum(0, 420 - d) * 1.1 - T) * east * low * S(250, 420, d)
    seam = S(3000, 3400, x) * S(-900, -600, z) * S(1700, 1300, z) * S(500, 800, r) * S(500, 800, d); T += (ndimage.gaussian_filter(T, 5) + 20 * n3 + 26 * n2 - T) * seam      # (the survey has a seam there: a wall 500 m high, dead straight)
    # 2. both walls of the slot, and a lower inner cliff along the rest
    r1 = np.maximum(0, r - WIDE / 2 - 6) * (1 + .22 * n1 + .16 * n2 + .08 * n3); wall = bed + np.interp(r1, [0, 6, 30, 46, 74, 104, 118, 190, 214, 420, 700, 1300], [0, 5, 170, 196, 318, 336, 440, 480, 590, 660, 800, 1150]); near_ = np.minimum(wall, np.minimum(bed + 190 + 170 * S(-2250, -2500, kz) + .05 * r1, np.where(ride > .5, line + 60, 9e3))); T += (np.where(bank > 0, near_, wall) - T) * slot * np.where(bank > 0, S(190, 110, r1), S(520, 260, r1)) * S(40, 160, d)
    open_ = bed + np.interp(r1, [0, 12, 46, 76, 205, 236, 520, 566, 900, 1500], [0, 3, 20, 150, 225, 390, 480, 680, 800, 1300]); T += np.minimum(0, open_ - T) * (1 - slot) * (bank < 0) * S(1500, 900, r1)
    T += (np.maximum(T, open_ * .92 + T * .08) - T) * (1 - slot) * (bank < 0) * S(620, 420, r1) * S(300, 600, d)      # (the survey rounds the far bank off: its cliffs stand)
    T += (np.minimum(T, own - .4) - T) * S(12, 8.8, d) * np.interp(m, *zip(*RIDE))      # (never through the road)
    # 3. the bed
    T += (np.minimum(T, bed - 16) - T) * S(WIDE / 2 + 12, WIDE / 2 - 4, r)      # (deep, so that the phones' wide cells don't cover the water)
    D = np.zeros_like(A); D[w] = T - O; return D, dict(w=w, x=x, z=z, O=O, T=T, d=d, r=r, C=C, lev=lev)


def beside(G, A):
    """The land close to the road: the two towns level from wall to wall, a level seat under every house, the banks of the valley's streams laid low, rock pushed back where a tower or a field needs its foot."""
    from mapileng import layout
    H = G.H; ny, nx = A.shape; la = np.linspace(H['north'], H['south'], ny); lo = np.linspace(H['west'], H['east'], nx); X, Z = way.xz(la, lo); w = (slice(*np.searchsorted(Z, (way.Z.min() - 300, way.Z.max() + 300))), slice(*np.searchsorted(X, (way.X.min() - 300, way.X.max() + 300)))); x, z = np.meshgrid(X[w[1]], Z[w[0]]); O = A[w].copy(); T = O.copy(); d, m, side, own = way.near(x, z); own_ = own
    # 1. the plateau's and the valley's banks close to the road are eased, so that fields and walls find a foot: nothing steeper than 24° within 30 m, but on the ledge
    k = np.interp(m, [0, 8080, 8300, 15420, 15560, way.END], [1, 1, 0, 0, 1, 1]) * S(64, 26, d); lim = .8 + .42 * np.maximum(0, d - 7) + .9 * np.maximum(0, d - 26); T = T + (np.clip(T, own - lim, own + lim) - T) * k
    gate = S(7560, 7640, m) * S(7800, 7750, m); T += (O - T) * gate * S(10, 16, d)
    # 2. the towns
    for a, b, wide in layout.TOWN: q = S(a - 60, a, m) * S(b + 70, b, m) if a else S(b + 70, b, m); q = q * S(wide + 34, wide, d); T += (own - .05 - T) * q
    ex, ez = way.X[-3] + way.FX[-3] * 36, way.Z[-3] + way.FZ[-3] * 36; q = S(86, 52, np.hypot(x - ex, z - ez)); T += (way.Y[-1] - .05 - T) * q      # (the market place behind the finish)
    # 3. streams: a low bank down to each
    from scipy.spatial import cKDTree
    for path in layout.STREAMS.values():
        P = np.array([way.plan(*p) for p in path]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, s[-1], 4.); C = ndimage.gaussian_filter1d(np.stack([np.interp(q, s, P[:, i]) for i in (0, 1)], 1), 5, axis=0, mode='nearest'); r, i = cKDTree(C).query(np.c_[x.ravel(), z.ravel()]); r = r.reshape(x.shape); lev = np.minimum.accumulate(ndimage.gaussian_filter1d(way.near(C[:, 0], C[:, 1])[3], 8)) - 1.7; lev = lev[i].reshape(x.shape); T += (np.minimum(T, lev + .10 * np.maximum(0, r - 6)) - T) * S(30, 16, r) * S(8, 13, d)
    # 4. seats
    for m0, sd, a, b, half, up in layout.seats():
        j = way.idx(m0); cx, cz, fx, fz = way.X[j], way.Z[j], way.FX[j], way.FZ[j]; dx, dz = x - cx, z - cz; near_ = (np.abs(dx) < 90) & (np.abs(dz) < 90); u, v = dx * fx + dz * fz, (-dx * fz + dz * fx) * sd; e = np.hypot(np.maximum(0, np.abs(u) - half), np.maximum(0, np.maximum(a - v, v - b))); q = S(15, 0, e) * near_ * S(4.5, 7.5, d); T += (way.Y[j] + up - .1 - T) * q
    D = np.zeros_like(A); D[w] = T - O; return D


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    A = full(G); D, i = shape(G, A); D = D + beside(G, A + D); H, F, st = G.H, G.H['fine'], G.H['coarse']['step']; ny, nx, B, R = F['ny'], F['nx'], F['block'], G.R; Z = A + D
    J, I = np.mgrid[0:G.coarse.shape[0], 0:G.coarse.shape[1]] * st; pick = lambda j, q: Z[np.minimum(j, ny - 1), np.minimum(q, nx - 1)]; dc = pick(J, I) - A[np.minimum(J, ny - 1), np.minimum(I, nx - 1)]; G.coarse = G.coarse + dc
    # more fine blocks where the gorge is looked at: its river and its walls
    near = np.full(A.shape, 1e9, np.float32); near[i['w']] = np.minimum(i['r'], np.where(np.abs(D[i['w']]) > 4, i['r'] * .5, 1e9)); have = set(F['blocks']); more = [b for b in range(F['bnx'] * F['bny']) if b not in have and (b // F['bnx'] + 1) * B < ny and (b % F['bnx'] + 1) * B < nx and near[b // F['bnx'] * B:(b // F['bnx'] + 1) * B, b % F['bnx'] * B:(b % F['bnx'] + 1) * B].min() < 260]
    # (only as far down the river as the road sees it)
    ok = lambda b: -3700 < i['z'][:, 0][np.clip((b // F['bnx']) * B + 32 - i['w'][0].start, 0, i['z'].shape[0] - 1)] < 500 and i['x'][0][np.clip((b % F['bnx']) * B + 32 - i['w'][1].start, 0, i['x'].shape[1] - 1)] < 5300; more = [b for b in more if ok(b)]
    F['blocks'] = sorted(have | set(more)); jj, ii = np.mgrid[0:R, 0:R]; G.fine = np.stack([pick(jj + b // F['bnx'] * B, ii + b % F['bnx'] * B) for b in F['blocks']]).astype(float); print(len(have), 'fine blocks and', len(more), 'more'); G.save(NOTE); print('lowest', round(float(D.min())), 'highest', round(float(D.max())))
