#!/usr/bin/env python3
"""[hetch hetchy treatment, 24 Dec 2026] The land shaped by hand. It starts from the survey as it was before an older pass baked gullies into it (that pass made the granite hang like cloth): the walls are rounded to domes and slabs, Wapama's gorge is filled so that the water comes over the front, both falls
get their beds, the bank beside the road lies back far enough to have a foreground, the lake is deep right up to its shore.
Always from the same first grid (git blob BASE), so it can be run again:      python3 tools/hetchhetchy/ground.py && python3 tools/hetchhetchy_scenes.py"""
import json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hetchhetchy import way as W, falls as FL
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = W.ROOT; GRID = os.path.join(ROOT, 'routes/scenes/hetchhetchy-terrain.grid.bin.gz'); BASE = '76d57d43ad4f0f2bd938200545c305e29cf64de5'; LAKE = 1153.
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
noise = lambda x, y, w, seed=0: np.sin(x / w + seed + 1.7 * np.sin(y / w * .7 + seed * 2)) * .5 + np.sin(y / w * 1.3 + 2 * np.sin(x / w * .6 + seed)) * .5
# the bank on the hill's side: from, to, how far out it stays gentle, its rise (m per m) there, how far out the old wall is back
BANK = [(130, 285, 16, .5, 60), (370, 1500, 20, .42, 80), (1500, 2640, 26, .34, 95), (2640, 3240, 40, .30, 110), (3240, 3520, 26, .30, 70), (3520, 4000, 24, .38, 90), (4000, 6300, 26, .40, 100), (6300, 7600, 42, .22, 130), (7600, 9200, 34, .26, 120), (9200, 11200, 30, .34, 110), (11200, 13200, 34, .30, 120),
        (13200, 16900, 34, .28, 120), (16900, 19400, 30, .32, 110), (19400, 22300, 24, .38, 100), (22300, 24300, 30, .32, 110), (24300, 25300, 20, .42, 80), (25300, 27300, 14, .5, 55), (27300, 28960, 26, .32, 90)]
# lines kept open: from (metre, right, m over the road) to a place on a fall (fall, along, height), half the width at the far end
SEEN = [((70, 3, 3), (FL.WAPAMA, -368, 1600), 60), ((70, 3, 3), (FL.WAPAMA, -160, 1390), 60), ((70, 3, 3), (FL.WAPAMA, -110, 1250), 60), ((70, 3, 3), (FL.TUEEULALA, -186, 1480), 40), ((70, 3, 3), (FL.TUEEULALA, -168, 1320), 40)] + [((m, -1, 3), (FL.WAPAMA, a, y), 26) for m in (2960, 3060, 3160) for a, y in ((-108, 1250), (-160, 1360))] + [((m, -1, 3), (FL.TUEEULALA, -168, 1312), 20) for m in (1950, 2150, 2350, 2550)]


def raster(G):
    F, st = G.H['fine'], G.H['coarse']['step']; ny, nx = F['ny'], F['nx']; J, I = np.meshgrid(np.minimum(np.arange(ny) / st, G.coarse.shape[0] - 1), np.minimum(np.arange(nx) / st, G.coarse.shape[1] - 1), indexing='ij'); Z = ndimage.map_coordinates(G.coarse, [J, I], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): a, c = b // F['bnx'] * F['block'], b % F['bnx'] * F['block']; h, w = min(G.R, ny - a), min(G.R, nx - c); Z[a:a + h, c:c + w] = G.fine[k][:h, :w]
    return Z, G.H['north'] - np.arange(ny) / (ny - 1) * (G.H['north'] - G.H['south']), G.H['west'] + np.arange(nx) / (nx - 1) * (G.H['east'] - G.H['west'])


def back(G, Z):
    F, st = G.H['fine'], G.H['coarse']['step']; ny, nx = F['ny'], F['nx']; q = lambda n, k: np.minimum(np.arange(n) * k, 10 ** 9)
    G.coarse = Z[np.minimum(q(G.coarse.shape[0], st), ny - 1)][:, np.minimum(q(G.coarse.shape[1], st), nx - 1)]
    for k, b in enumerate(F['blocks']): a, c = b // F['bnx'] * F['block'], b % F['bnx'] * F['block']; G.fine[k] = Z[np.minimum(a + np.arange(G.R), ny - 1)][:, np.minimum(c + np.arange(G.R), nx - 1)]


def lake(H):
    """the lakes' own mask (20 m cells), drawn to the raster's size"""
    L = H['lakes']; v = np.zeros(L['nx'] * L['ny'], np.uint8); i = 0
    for a, n in zip(L['rle'][::2], L['rle'][1::2]): v[i:i + n] = a; i += n
    return v.reshape(L['ny'], L['nx'])


def main():
    p = '/dev/shm/hetch.gz'; open(p, 'wb').write(subprocess.run(['git', 'cat-file', 'blob', BASE], cwd=ROOT, capture_output=True, check=True).stdout); G = Grid(p); os.remove(p); Z, la, lo = raster(G); LA, LO = np.meshgrid(la, lo, indexing='ij'); X, Y = W.xy(LA, LO); Z0 = Z.copy()
    r, m, side, road = (np.asarray(q).reshape(Z.shape) for q in W.near(LA, LO)); wet = (Z < LAKE + .35) & (LA < 37.972) & (LO > -119.7892); wet = ndimage.binary_opening(wet, iterations=1)
    # Wapama's gorge filled to the wall on both its sides
    nx, ny = W.xy(37.9663, -119.7655); k = np.clip((420 - np.hypot(X - nx, Y - ny)) / 160, 0, 1); Z += (ndimage.gaussian_filter(ndimage.grey_closing(Z, size=(27, 27)), 2.5) - Z) * k * ~wet
    # domes and slabs: the steeper, the rounder; the ribbed south shore most
    dry = np.where(wet, LAKE + 1, Z); s1, s2 = ndimage.gaussian_filter(dry, 2.4), ndimage.gaussian_filter(dry, 5.5); gy, gx = np.gradient(s1, 10); sl = np.hypot(gx, gy); k = S(.30, .75, sl) * S(26, 90, r); south = S(16700, 17200, m) * S(28700, 28300, m) * (r < 2600) * S(2600, 2000, r) * S(60, 170, r) * S(.25, .55, sl)
    Z = Z + (s1 - Z) * k * ~wet; Z = Z + (s2 - Z) * south * ~wet
    # the bank beside the road: a foreground first, then the wall
    for a, b, flat, q, far in BANK:
        w = S(a - 45, a + 35, m) * S(b + 45, b - 35, m) * (side < 0) * (r > 5.5) * (r < far + 60)
        if not (w > 0).any(): continue
        f = flat * (1 + .35 * noise(X, Y, 37, 2)); cap = road + .2 + np.minimum(np.maximum(r - 7, 0), f) * q + np.maximum(r - 7 - f, 0) * 1.9 + .8 * noise(X, Y, 11, 5) * S(10, 24, r); low = np.where(Z > cap, cap, Z); Z = Z + (low - Z) * w * S(far + 60, far, r)
    # the lines of sight
    for (m0, r0, dy), (f, s, y), half in SEEN:
        ex, ey = W.xy(*W.at(m0, r0)); tx, ty = FL.frame(f)[1](s, 0); dx, dy2 = tx - ex, ty - ey; L = math.hypot(dx, dy2); u = ((X - ex) * dx + (Y - ey) * dy2) / L; v = np.abs((X - ex) * dy2 - (Y - ey) * dx) / L; z = W.ele(m0) + dy; cap = z + (y - z) * u / L - 4 - .004 * u; on = (u > 12) & (u < L - 30) & ~wet; wide = 5 + half * u / L; t = S(wide + 45, wide, v) * on * S(5.5, 11, r); Z = Z + (np.minimum(Z, np.maximum(cap, LAKE + 1.5)) - Z) * t
    # the falls' beds: some metres under the rock that is drawn over them
    for f in FL.ALL:
        s, u = FL.frame(f)[0](X, Y); L = np.array(f['line'], float); on = (s > L[0, 0]) & (s < L[-1, 0]) & (np.abs(u) < 90); low = np.full(Z.shape, 1e9)
        for d in (-13, -6, 0, 6, 13): low = np.minimum(low, np.interp(s + d, L[:, 0], L[:, 1]))
        reach = np.interp(s, L[:, 0], L[:, 3]); e = np.abs(u) / reach; want = low - 5 + .10 * np.maximum(0, np.abs(u) - 8); t = S(.94, .62, e) * S(L[0, 0], L[0, 0] + 30, s) * S(6.5, 12, r); Z = np.where(on, Z + (np.minimum(Z, want) - Z) * t, Z)
    # the lake: deep from its shore on (its bed used to show through as yellow shoals)
    d = ndimage.distance_transform_edt(wet) * 10; Z = np.where(wet, LAKE - 1.2 - np.minimum(16, d * .22), Z); shore = ~wet & (ndimage.distance_transform_edt(~wet) * 10 < 14) & (Z < LAKE + .6) & (r > 6); Z = np.where(shore, LAKE + .6, Z)
    Z = np.where(r < 5.5, Z0, Z); back(G, Z); G.path = GRID; G.save('tools/hetchhetchy/ground.py')
    # what lies beside the road, for the parts that stand things there: the land over the road every 10 m, both sides
    h = lambda q: float(ndimage.map_coordinates(Z, [[(la[0] - q[0]) / (la[0] - la[1])], [(q[1] - lo[0]) / (lo[1] - lo[0])]], order=1)[0]); rel = {n: [[round(h(W.at(a, k * b)) - W.ele(a), 1) for b in RS] for a in range(0, W.END, 10)] for n, k in (('left', -1), ('right', 1))}
    # where the walls run after rain: hollows in steep rock that the road can see over the water or beside it
    z = ndimage.gaussian_filter(Z, 1.5); gy, gx = np.gradient(z, 10); sl = np.hypot(gx, gy); hol = ndimage.gaussian_filter(z, 6) - z; ok = (side < 0) & (r > 130) & (r < 620) & (sl > .95) & (z > road + 70) & (hol > -2); J, I = np.nonzero(ok); o = np.argsort(-(hol[J, I] + 3 * sl[J, I] - r[J, I] / 260)); T = []
    for j, i in zip(J[o], I[o]):
        if any(math.hypot(X[j, i] - x, Y[j, i] - y) < 900 for x, y, *_ in T) or any(abs(m[j, i] - f['atM']) < 380 for f in FL.ALL): continue
        T.append((X[j, i], Y[j, i], round(float(la[j]), 6), round(float(lo[i]), 6), int(190 + (j * 7) % 90), int(z[j, i] - road[j, i] - 24), int(17 + (i * 3) % 12)))
        if len(T) >= 15: break
    json.dump({'threads': [q[2:] for q in T], 'rel': rel}, open(os.path.join(HERE, 'land.json'), 'w'), separators=(',', ':')); print('changed at most', round(float(np.abs(Z - Z0).max())), 'm'); return Z, la, lo


RS = (6.5, 9, 13, 20, 28, 40, 55, 70, 90, 130)
if __name__ == '__main__': main()
