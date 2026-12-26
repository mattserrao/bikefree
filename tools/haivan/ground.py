#!/usr/bin/env python3
"""[haivan treatment, 25 Dec 2026] The land beside the road, shaped in the baked ground so that the rider sees what this road is ridden for: the lagoon's shore drawn up to the road, its mouth opened under a bridge, the valley-side
shoulders let down where they hid the sea, a level seat for the gate, and at the end a beach. The survey calls every water 0 m, so its floor showed through as flats of mud: here it lies deep.
Run on the grid as it is in main (it refuses a second time):   git checkout origin/main -- routes/scenes/haivan-terrain.grid.bin.gz && python3 tools/haivan/ground.py"""
import os, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from haivan import way
PATH = os.path.join(way.ROOT, 'routes/scenes/haivan-terrain.grid.bin.gz'); NOTE = 'tools/haivan/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
BRIDGE = (1596, 2084)      # over the lagoon's mouth
GATE = 12640
# the beach of Nam Ô: its water's edge, metres east and south of the plan's middle, from the north; it bends out to the east beyond the finish
SHORE = [(1810, 5150), (1800, 5300), (1782, 5430), (1768, 5540), (1778, 5650), (1806, 5760), (1846, 5860), (1880, 5960), (1908, 6060), (1936, 6160), (1966, 6260), (2004, 6370), (2060, 6490), (2140, 6620), (2250, 6750), (2390, 6880), (2560, 7000)]


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = ndimage.map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


def valley(T, x, z):
    """on which side the land falls, by metre: −1 left, +1 right, 0 where it does neither (from the land as it was)"""
    m = np.arange(0, len(way.M), 10); r = []
    for sd in (-1, 1): q = np.array([[way.plan(k, sd * o) for o in (34, 48, 62)] for k in m]); r.append(ndimage.map_coordinates(T, [(q[..., 1] - z[0, 0]) / (z[1, 0] - z[0, 0]), (q[..., 0] - x[0, 0]) / (x[0, 1] - x[0, 0])], order=1).mean(1) - way.Y[m])
    l, g = r; v = np.where((l < g - 9) & (l < 3), -1., np.where((g < l - 9) & (g < 3), 1., 0.)); return np.interp(way.M, m, ndimage.median_filter(v, 9))


def upper(m):
    """(height, distance) of the other leg of the road beside metre m"""
    x, z = way.plan(m); d = np.hypot(way.X - x, way.Z - z) + 1e5 * (np.abs(way.M - m) < 200); i = int(d.argmin()); return float(way.Y[i]), float(d[i])


def shape(G, A):
    H = G.H; ny, nx = A.shape; la = np.linspace(H['north'], H['south'], ny); lo = np.linspace(H['west'], H['east'], nx); X, Z = way.xz(la, lo)
    w = (slice(*np.searchsorted(Z, (way.Z.min() - 900, way.Z.max() + 1300))), slice(*np.searchsorted(X, (way.X.min() - 900, way.X.max() + 900)))); x, z = np.meshgrid(X[w[1]], Z[w[0]]); O = A[w].copy(); T = O.copy(); d, m, side, own = way.near(x, z); END = way.END
    # 1. the shoulder on the valley side falls away from 8 m out, or a level strip hides everything below it; never more than 9 m deep, and not in the towns
    v = valley(O, x, z)[np.clip(m, 0, len(way.M) - 1).astype(int)]; on = (np.sign(v) == side) * np.interp(m, [3250, 3350, 12080, 12180, 12900, 13000, 21500, 21700], [0, 1, 1, 0, 0, 1, 1, 0]); own_ = own
    lip = own - .45 - .52 * np.maximum(0, d - 8); T += (np.maximum(np.minimum(T, lip), T - 9) - T) * on * S(5.5, 8.5, d) * S(95, 60, d)
    # (once more where the sea itself lies ahead: a rise in the line to it goes too)
    for a, b, far, deep in ((3380, 3960, 260, 14), (4520, 4680, 150, 14), (5140, 5420, 150, 12), (8990, 9240, 200, 16), (11520, 11880, 170, 14), (13120, 13480, 190, 12), (15560, 15700, 170, 12), (16900, 17120, 190, 14), (17360, 17480, 170, 12), (18160, 18260, 160, 12), (18560, 18680, 150, 12), (19540, 19880, 170, 12), (21140, 21260, 150, 10)):
        q = (m > a) * (m < b) * (np.sign(v) == side); q = ndimage.gaussian_filter(q.astype(float), 1.6); lip2 = own - .8 - .40 * np.maximum(0, d - 9); T += (np.maximum(np.minimum(T, lip2), T - deep) - T) * q * S(7, 10, d) * S(far, far * .6, d)
    # the bowl of the waterfall at km 16.4: a level floor to the foot of a wall
    fx, fz = way.plan(16392, 40); r = np.hypot(x - fx, z - fz); fl = way.ele(16392); T += (np.minimum(T, fl - 3.4 + .05 * r) - T) * S(40, 30, r) * S(6, 12, d); q = S(16270, 16300, m) * S(16440, 16410, m) * (side > 0); T += (np.minimum(T, own - .3 - .03 * np.maximum(0, d - 8)) - T) * q * S(6, 9, d) * S(64, 46, d); bx, bz = way.plan(16392, 100); r = np.hypot(x - bx, z - bz); T += (np.maximum(T, fl + 34) - T) * S(30, 16, r)
    # (no hollow at the foot of the cliff at km 13.7)
    q = S(13560, 13600, m) * S(13800, 13760, m) * (side > 0); T += (np.maximum(T, own - .1 + .9 * np.maximum(0, d - 7)) - T) * q * S(40, 26, d)
    # 2. Lăng Cô: a level street, the lagoon's shore on its right 34 m off
    town = np.interp(m, [0, 1380, 1480], [1, 1, 0]); T += (own - .06 - T) * town * S(30, 16, d); bank = own - .10 - .085 * np.maximum(0, d - 13); T += (np.minimum(T, np.maximum(bank, -3.2)) - T) * np.interp(m, [0, 1560, 1600], [1, 1, 1]) * (m < 1640) * (side > 0) * S(12, 15, d) * S(420, 300, d)
    #    its mouth: open water under the bridge, a firm bank at both ends
    mouth = S(BRIDGE[0] + 8, BRIDGE[0] + 34, m) * S(BRIDGE[1] - 8, BRIDGE[1] - 34, m) * S(330, 230, d); T += (np.minimum(T, -3.6) - T) * mouth
    #    past it the road runs between the foot of the hills and the water
    q = np.interp(m, [2100, 2180, 3180, 3330], [0, 1, 1, 0]) * (side < 0); bank = np.maximum(own - .4 - .24 * np.maximum(0, d - 9), -3); T += (np.minimum(T, bank) - T) * q * S(7, 9, d) * S(260, 170, d)
    # 3. the gate's court: level from wall to wall, the hill behind the wall as it was
    q = S(GATE - 46, GATE - 30, m) * S(GATE + 66, GATE + 48, m); T += (own - .06 - T) * q * np.where(side < 0, S(40, 32, d), S(42, 34, d))
    #    beyond it a knoll stood before the bay: out of the second arch he looks straight down on it
    ex, ez = way.plan(GATE + 40); dx, dz = x - ex, z - ez; r = np.hypot(dx, dz); br = np.degrees(np.arctan2(dx, -dz)) % 360; low = way.ele(GATE + 60) - .9 - .30 * np.maximum(0, r - 42); T += (np.minimum(T, low) - T) * S(84, 100, br) * S(238, 220, br) * S(18, 40, r) * S(560, 420, r) * S(7, 11, d)
    # 4. Nam Ô: a level street, and from km 24.2 on the land goes down to a beach
    q = S(21900, 22100, m); T += (own - .06 - T) * q * S(34, 17, d); bank = own + .62 * np.maximum(0, d - 15); T += (np.minimum(T, bank) - T) * q * S(150, 90, d); T += (ndimage.gaussian_filter(T, 1.8) - T) * q * S(14, 20, d) * S(160, 110, d)      # (the cut hillside there stood in saw teeth: a slope of grass)
    #    where the road comes back below itself the bank between the two is a wall (street_kit.retain): level with the upper road behind it
    for a, b in ((22334, 22516),):
        M_ = np.arange(a, b + 1.); pl = np.array([way.plan(k, -7.6) for k in M_]); up = np.array([upper(k) for k in M_]); tr = cKDTree(pl); rr, ii = tr.query(np.c_[x.ravel(), z.ravel()]); rr, ii = rr.reshape(x.shape), ii.reshape(x.shape); zone = (rr < 20) & (((x - pl[ii, 0]) * -way.FZ[a + ii] + (z - pl[ii, 1]) * way.FX[a + ii]) < 0) & (ii > 0) & (ii < len(M_) - 1); T = np.where(zone & (rr < np.maximum(3, up[ii, 1] - 12)), up[ii, 0] - .1, T)
    P = np.array(SHORE, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.arange(0, s[-1], 5.); C = np.stack([np.interp(u, s, P[:, k]) for k in (0, 1)], 1); C = ndimage.gaussian_filter1d(C, 9, axis=0, mode='nearest'); t = np.gradient(C, axis=0); t /= np.hypot(*t.T)[:, None]
    r, k = cKDTree(C).query(np.c_[x.ravel(), z.ravel()]); r, k = r.reshape(x.shape), k.reshape(x.shape); inland = np.where((x - C[k, 0]) * t[k, 1] - (z - C[k, 1]) * t[k, 0] < 0, r, -r); on = S(4, 26, k) * S(len(C) - 6, len(C) - 60, k)
    beach = np.interp(inland, [-400, -120, -30, 0, 26, 44, 60, 120, 260, 420], [-14, -6, -1.7, 0, .95, 1.7, 2.3, 5.0, 11, 24]); keep = S(9, 14, d)
    T += (np.where(inland < 62, beach, np.minimum(T, beach)) - T) * on * S(420, 300, inland) * S(-420, -260, inland) * np.where(m > 24560, S(6, 9, d), keep)
    T += (own - .06 - T) * S(24300, 24420, m) * S(15, 10, d)
    # (behind the finish: a level place by the sea)
    ex, ez = way.X[-3] + way.FX[-3] * 34, way.Z[-3] + way.FZ[-3] * 34; q = S(74, 44, np.hypot(x - ex, z - ez)) * S(40, 52, inland); T += (way.Y[-1] - .06 - T) * q
    # 5. every water's bed: deeper the further from its shore
    wet = T < .32; lab, n = ndimage.label(wet); big = np.isin(lab, np.where(np.bincount(lab.ravel()) > 500)[0][1:]); r = ndimage.distance_transform_edt(big) * 10; bed = -np.interp(r, [0, 10, 30, 90, 260, 700], [.3, .9, 1.9, 4, 8, 14]); T = np.where(big, np.minimum(T, bed), T); (print('waters', int(big.sum())))
    T += (ndimage.gaussian_filter(T, .8) - T) * S(9, 14, d) * (np.abs(T - O) > .4)
    D = np.zeros_like(A); D[w] = T - O; return D, dict(w=w, x=x, z=z, T=T, O=O, d=d, m=m, side=side)


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    A = full(G); D, i = shape(G, A); H, F, st = G.H, G.H['fine'], G.H['coarse']['step']; ny, nx, B, R = F['ny'], F['nx'], F['block'], G.R; Z = A + D
    J, I = np.mgrid[0:G.coarse.shape[0], 0:G.coarse.shape[1]] * st; pick = lambda j, q: Z[np.minimum(j, ny - 1), np.minimum(q, nx - 1)]; dc = pick(J, I) - A[np.minimum(J, ny - 1), np.minimum(I, nx - 1)]; G.coarse = G.coarse + dc
    far = lambda la, lo: G.coarse
    jj, ii = np.mgrid[0:R, 0:R]; G.fine = np.stack([pick(jj + b // F['bnx'] * B, ii + b % F['bnx'] * B) for b in F['blocks']]).astype(float); G.save(NOTE); print('lowest cut', round(float(D.min())), 'highest fill', round(float(D.max())), 'cells changed', int((np.abs(D) > .3).sum()))
