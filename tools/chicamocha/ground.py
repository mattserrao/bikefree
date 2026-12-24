#!/usr/bin/env python3
"""[chicamocha treatment, 24 Dec 2026] The canyon shaped by hand in the baked ground (owner: "larger than life": the road's shoulder cut away, steeper and sharper red walls, a river one can see):
the Río Chicamocha's bed, falling evenly from the canyon's far end under the bridge of Pescadero and away; on its banks a valley that steps up in cliffs and benches to the road on one side and
to the far rim on the other; the lie of the river drawn nearer to the road where the ride looks at it (BEND). Within 11 m of the road nothing changes, but for the gorge under the bridge.
Run once, on the grid as it was with its relief (tools/relief.py; in git: the version before this file's commit); it refuses a second time:   python3 tools/chicamocha/ground.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from chicamocha import way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/chicamocha/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
BRIDGE = (925, 1085)      # the bridge of Pescadero, over the river
WIDE = 72                 # the river's width, m
# where the river is drawn toward the road: (metre on the road, side −left/right, how far off the road it then runs, how much of the river's length bends)
BEND = [(4560, 1, 420, 900), (9700, -1, 1150, 900), (14650, -1, 1250, 1500), (17150, -1, 1350, 1700)]
SPOTS = [(m, w) for m, w in ((1500, 0), (2000, .9), (6600, .9), (7600, .5), (8800, .5), (9300, .9), (11400, .9), (12300, .6), (13000, .7), (13500, 1), (19500, 1), (20600, .35), (21500, 0))]      # how much of the canyon's new shape the slope below the road takes, by metre


# level places cut into the hill or built out over the drop: (metre, side, from, to: m off the road, half its length, how high over the road, how it falls outward)
PADS = [(1250, -1, 8, 27, 14, .2, 0), (4040, -1, 8, 27, 13, .3, 0), (5830, 1, 8, 27, 12, .3, 0), (7020, -1, 8, 26, 12, .3, 0), (9700, 1, 7, 26, 16, .1, 0), (9985, -1, 7, 40, 17, .2, 0), (11090, 1, 8, 26, 12, .3, 0), (11300, -1, 7, 24, 12, 0, -.02),
        (14180, 1, 8, 27, 13, .3, 0), (15190, -1, 5, 22, 30, 0, 0), (15190, 1, 7, 27, 36, .1, 0), (16810, 1, 8, 26, 12, .3, 0), (17255, -1, 5, 19, 20, 0, 0), (18560, 1, 8, 27, 13, .3, 0), (18752, -1, 5, 36, 30, 0, -.09),
        (2640, -1, 8, 29, 22, .2, 0), (3520, -1, 8, 27, 15, .2, 0), (21330, -1, 8, 44, 55, 0, -.05), (22150, -1, 8, 42, 52, 0, -.05), (23200, 1, 8, 46, 62, 0, -.05), (25868, 1, 4, 24, 34, 0, -.02), (25868, -1, 4, 24, 34, 0, 0),
        (26284, -1, 4, 28, 26, 0, 0), (way.END - 62, -1, 4, 26, 62, 0, 0), (way.END - 62, 1, 4, 26, 62, 0, 0), (way.END + 40, -1, -20, 20, 32, .05, 0)]
CHURCH = way.straight(way.END - 105, 118, 9)      # where the last straight points: x, y, its direction

STREETS = [(520, 870), (25870, way.END)]


def course():
    """The river as it lies here: (x, y) every 20 m downstream, its water's height."""
    P = np.array([way.local(*p) for p in way.river()]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); q = np.arange(0, s[-1], 20.); P = np.stack([np.interp(q, s, P[:, k]) for k in (0, 1)], 1); base = P.copy()
    for m, sd, off, long_ in BEND:
        tx, ty = way.xy(m, sd * off); d = np.hypot(base[:, 0] - tx, base[:, 1] - ty); k = d.argmin()
        if d[k] < 60: continue
        w = np.exp(-((q - q[k]) / (long_ * .55)) ** 2)[:, None]; P += (np.array([tx, ty]) - base[k]) * w
    P = ndimage.gaussian_filter1d(P, 3, axis=0, mode='nearest'); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); bx, by = way.xy(1000); at = np.hypot(P[:, 0] - bx, P[:, 1] - by).argmin()
    up = s[at] - s; return P, np.where(up > 0, 486 + .0024 * up, 486 + .0052 * up), at


def shaped(G):
    """The whole box at the fine step: before → after."""
    H, F, st = G.H, G.H['fine'], G.H['coarse']['step']; ny, nx, B, R = F['ny'], F['nx'], F['block'], G.R
    yy, xx = np.minimum(np.arange(ny) / st, G.coarse.shape[0] - 1), np.minimum(np.arange(nx) / st, G.coarse.shape[1] - 1); Z = ndimage.map_coordinates(G.coarse.astype(np.float32), np.meshgrid(yy, xx, indexing='ij'), order=3, mode='nearest').astype(np.float32)
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; h = G.fine[k][:ny - j, :nx - i]; Z[j:j + h.shape[0], i:i + h.shape[1]] = h
    la = H['north'] - np.arange(ny) / (ny - 1) * (H['north'] - H['south']); lo = H['west'] + np.arange(nx) / (nx - 1) * (H['east'] - H['west']); X, Y = ((lo - way.L[0][1]) * way.KX).astype(np.float32), ((la - way.L[0][0]) * way.KY).astype(np.float32); cell = float(X[1] - X[0]); O = Z.copy()
    def spread(P, V):      # distance to a line, and its values there
        off = np.ones((ny, nx), bool); val = [np.zeros((ny, nx), np.float32) for _ in V]
        for k, (x, y) in enumerate(P):
            j, i = int(round((Y[0] - y) / cell)), int(round((x - X[0]) / cell))
            if 0 <= j < ny and 0 <= i < nx: off[j, i] = False; [v.__setitem__((j, i), q[k]) for v, q in zip(val, V)]
        d, (a, b) = ndimage.distance_transform_edt(off, return_indices=True); return (d * cell).astype(np.float32), [v[a, b] for v in val]
    P, lev, at = course(); t = np.arange(0, len(P) - 1, .25); fine = lambda a: np.interp(t, np.arange(len(P)), a)
    r, (bed,) = spread(np.stack([fine(P[:, 0]), fine(P[:, 1])], 1), [fine(lev)]); ms = np.arange(0, way.END, 4.); rq = ndimage.gaussian_filter1d(np.array([np.hypot(P[:, 0] - x, P[:, 1] - y).min() for x, y in map(way.xy, ms)]), 12); C = np.array([way.xy(v) for v in ms]); legs = np.array([np.hypot(C[:, 0] - x, C[:, 1] - y)[np.abs(ms - v) > 160].min() for v, (x, y) in zip(ms, C)]); d, (road, m, rr, legs) = spread(C, [[way.high(v) for v in ms], ms, rq, legs]); below = S(-.15, .35, (rr - r) / np.maximum(d, 6)); own = road; road = ndimage.gaussian_filter(road, 6); bed = ndimage.gaussian_filter(bed, 4)
    rng = np.random.default_rng(1712); n = lambda sig, pw=1: (lambda a: a / a.std())(ndimage.zoom(ndimage.gaussian_filter(rng.standard_normal((ny // 4 + 2, nx // 4 + 2)), sig / cell / 4), (ny / (ny // 4 + 2), nx / (nx // 4 + 2)), order=1)[:ny, :nx]).astype(np.float32)
    n1, n2, n3 = n(330), n(120), n(48); detail = O - ndimage.gaussian_filter(O, 260 / cell)
    # 1. between the river and the road: t from 0 (water) to 1 (45 m below the road's edge); cliffs and benches, never above the straight line of sight from the road to the water
    out_ = np.maximum(0, d - 42); t0 = r / np.maximum(r + out_, 1); t1 = np.clip(t0 - (.045 * np.abs(n1) + .030 * np.abs(n2) + .012 * n3) * S(.04, .2, t0) * S(1, .80, t0), 0, 1)
    Q = np.interp(t1, [0, .04, .10, .125, .27, .30, .47, .50, .69, .72, .855, .90, .95, 1], [0, .004, .03, .085, .13, .245, .30, .415, .48, .59, .64, .77, .86, 1]); cap = bed + 2 + (road - 3 - bed) * Q + detail * .30 * S(.1, .3, t0) * S(1, .85, t0)
    near = ndimage.minimum_filter(np.where(d < 60, r, 1e6)[::4, ::4], 151); D = np.minimum(ndimage.zoom(near, (ny / near.shape[0], nx / near.shape[1]), order=1)[:ny, :nx], 3600); k = S(1.75, 1.22, (r + d) / np.maximum(D, 60)) * np.interp(m, *zip(*SPOTS)) * S(3300, 2700, D) * below      # (below: 1 on the river's side of the road, 0 on the hill's)
    fall = np.clip(1.5 * (road - bed) / np.maximum(D, 60), .2, .85); u = np.maximum(0, d - 11); verge = own - .4 - fall * u * u / (u + 20); Z += np.minimum(0, verge - Z) * k * S(11, 16, d) * S(62, 40, d)      # (the shoulder: from the rail to the edge it only falls)
    k = k * S(30, 62, d)
    Z += np.minimum(0, cap - Z) * k
    # 2. the river's own gorge, both banks: a flat bed, a low cliff, a talus, the inner wall; and across the water a wall that climbs in steps to a far rim
    r1 = np.maximum(0, r - WIDE * .5 - 8) * (1 + .20 * n2 + .08 * n3); gorge = bed + np.interp(r1, [0, 14, 40, 58, 120, 190, 222, 420, 470, 800, 860, 1200, 1500, 2100], [-1, 2, 7, 24, 40, 84, 150, 205, 300, 390, 520, 760, 1080, 1800]) + detail * .35 * S(60, 260, r1)
    side = S(40, 130, d) * S(2300, 1450, r) * S(24200, 22500, m); Z += np.minimum(0, gorge - Z) * side
    # 3. sharp rock everywhere past the road: beds of unequal thickness that stand out as cliffs, benches between them
    th = 74.; q = (Z + 13 * n1 + 5 * n2) / th; f = q - np.floor(q); step = np.where(f < .62, f * .42, .2604 + (f - .62) * (1 - .2604) / .38); gz = np.hypot(*np.gradient(ndimage.gaussian_filter(Z, 2), cell)); Z += (step - f) * th * .85 * S(.28, .55, gz) * S(70, 260, d) * S(40, 150, r) * S(5200, 3800, r) * S(200, 1800, np.minimum(np.minimum(np.arange(ny)[:, None], ny - 1 - np.arange(ny)[:, None]), np.minimum(np.arange(nx)[None], nx - 1 - np.arange(nx)[None])) * cell)
    # 4. the streets' benches, the banks, softer lips; then the level places
    for a, b in STREETS: Z -= np.maximum(0, Z - own - .02) * S(34, 18, d) * S(3, 5.5, d) * S(a - 26, a, m) * S(b + 26, b, m)      # (the hill stood in the street's houses: a bench under both rows)
    up = np.maximum(0, Z - own); Z -= up * (1 - S(10, np.clip(legs * .5, 13, 30), d)); down = np.maximum(0, own - .3 - Z); Z += down * S(13, 8.5, d) * ((m < BRIDGE[0] - 8) | (m > BRIDGE[1] + 8))      # (the bank begins softly, so that the scene's own easing (groundMesh.easeM) can be short and the shoulder over the drop stays steep)
    # (a cliff's lip across the grid came out as a saw: a breath of softness past the road)
    Z += (ndimage.gaussian_filter(Z, .85) - Z) * S(11, 19, d) * S(5200, 3800, r); Z += (ndimage.gaussian_filter(Z, 1.7) - Z) * S(12, 24, d) * S(260, 90, d) * below
    for m0, sd, a, b, half, up_, tilt in PADS:
        (cx, cy), (fx, fy) = way.xy(m0), way.heading(m0); j, i = int((Y[0] - cy) / cell), int((cx - X[0]) / cell); w = (slice(j - 14, j + 15), slice(i - 14, i + 15)); dx, dy = X[w[1]][None] - cx, Y[w[0]][:, None] - cy; u, v = dx * fx + dy * fy, (dx * fy - dy * fx) * sd
        e = np.hypot(np.maximum(0, np.abs(u) - half), np.maximum(0, np.maximum(a - v, v - b))); top = np.interp(m0 + u, ms, [way.high(q) for q in ms]) + up_ + tilt * np.maximum(0, v - 6); q = S(13, 0, e) * np.where(a < 0, 1, S(4, 7, v)) * S(3, 6.5, d[w]); Z[w] += (top - Z[w]) * q
    x, y = np.meshgrid(X, Y, sparse=True); e = np.maximum(0, np.hypot(x - CHURCH[0], y - CHURCH[1]) - 27); Z += (way.high(way.END) + .05 - Z) * S(24, 0, e) * S(3, 6.5, d)      # (the church's square)
    # (between the two legs of the bend at km 5.3, closer together than the map's cells: one even bank from the upper to the lower)
    (da, (ha,)), (db, (hb,)) = (spread(C[g], [[way.high(v) for v in ms[g]]]) for g in ((ms > 4600) & (ms < 5262), (ms > 5278) & (ms < 6120))); a, b = np.maximum(0, da - 9), np.maximum(0, db - 9); Z += ((ha * b + hb * a) / np.maximum(a + b, .1) - .15 - Z) * S(84, 62, da + db) * (da + db < 84)
    # 5. the bed itself, level across, and the gorge under the bridge
    Z += (np.minimum(Z, bed - 3) - Z) * S(WIDE * .5 + 22, WIDE * .5 + 8, r) * S(24, 46, d)
    s = np.abs(m - 1005); u = np.interp(s, [0, 30, 40, 55, 78, 90], [0, 0, 5, 17, 40, 52]) + n3 * 1.2; under = (m > BRIDGE[0] - 6) & (m < BRIDGE[1] + 6) & (d < 75) & (r < 260); Z = np.where(under, np.minimum(Z, bed - 1.5 + np.maximum(np.interp(np.maximum(0, r - WIDE * .5), [0, 10, 22, 40, 60, 90], [0, 6, 20, 40, 54, 60]), 0)), Z)
    return O, Z.astype(np.float32), dict(X=X, Y=Y, d=d, r=r, m=m, cell=cell, P=P, lev=lev, D=D, k=k)


def write(G, Z, d, r, m):
    H, F, st = G.H, G.H['fine'], G.H['coarse']['step']; ny, nx, B, R = F['ny'], F['nx'], F['block'], G.R
    pick = lambda j, i: Z[np.minimum(j, ny - 1), np.minimum(i, nx - 1)]
    J, I = np.mgrid[0:G.coarse.shape[0], 0:G.coarse.shape[1]] * st; G.coarse = pick(J, I).astype(float)
    # more fine blocks where the canyon is looked at from close by: its walls and the river within 1.7 km of the road
    have = set(F['blocks']); more = []
    for b in range(F['bnx'] * F['bny']):
        j, i = b // F['bnx'] * B, b % F['bnx'] * B
        if b in have or j + B >= ny or i + B >= nx: continue
        q = (slice(j, j + B), slice(i, i + B)); near = d[q].min(); mm = np.median(m[q])
        if near < 1650 and r[q].min() < 900 and (13200 < mm < 18800 or 2000 < mm < 6200 or 9200 < mm < 11600): more.append(b)
    F['blocks'] = sorted(have | set(more)); jj, ii = np.mgrid[0:R, 0:R]; G.fine = np.stack([pick(jj + b // F['bnx'] * B, ii + b % F['bnx'] * B) for b in F['blocks']]).astype(float); print(len(more), 'more fine blocks'); G.save(NOTE)


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/chicamocha-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid from before first'
    O, Z, i = shaped(G); q = i['d'] < 11; print(f"changed within 11 m of the road (the bridge apart): {np.abs(Z - O)[q & ((i['m'] < BRIDGE[0] - 60) | (i['m'] > BRIDGE[1] + 60))].max():.1f} m; lowest {(Z - O).min():.0f} m, highest {(Z - O).max():.0f} m"); write(G, Z, i['d'], i['r'], i['m'])
