#!/usr/bin/env python3
"""Shapes the land, each time from main's own files: a bay of the lake brought up to the road for the last three and a half kilometres (the real shore lies 1–1.6 km off over flat meadows), a tongue of land in it, a tarn on the steppe,
level ground for the camps, the flock and the horsemen, the falling side of the climb's legs cut back to their walls' feet.
  python3 tools/songkul/ground.py      → the grid, the places file (its land cover); then tools/wave2a_scenes.py songkul"""
import base64, json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from songkul import way
ROOT = way.ROOT; NOTE = 'tools/songkul/ground.py'; RAW = '21511e9'; K, KX = way.K, way.KX; GRID, PLACES = (f'routes/scenes/songkul-{n}' for n in ('terrain.grid.bin.gz', 'places.bin.gz'))
main = lambda p: subprocess.check_output(['git', '-C', ROOT, 'show', f'{RAW}:{p}'])
if __name__ == '__main__': open(os.path.join(ROOT, GRID), 'wb').write(main(GRID))
from songkul import plan, BENDS
from citylib.grid_edit import Grid
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
M = np.arange(len(way.A)) * way.STEP; UPHILL = np.array([way.side_up(m) for m in M]); T = cKDTree(way.XY); SEAT = (M, way.A[:, 2] - .14); L_ = plan.LEVEL
C = plan.CAMP
TURN = np.array([((way.head(m + 22) - way.head(m - 22) + 180) % 360) - 180 for m in M]); INNER = np.array([min(abs(m - b) for b in BENDS) < 36 for m in M])      # (inside a bend's tip the ground stays a plain bank)
W_ = np.array([(q[0], q[1]) for q in STREAM]) if (STREAM := __import__('json').load(open(os.path.join(ROOT, 'tools/sources/new-regions/wave2a-rivers.json')))['songkul/Kurtka']) else None; W_ = np.c_[(W_[:, 1] - way.LO0) * KX, (W_[:, 0] - way.LA0) * K]; WT = cKDTree(W_)
# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = [(plan.VIEW - 40, plan.VIEW + 70, 3, 15, -.10, 10), (17640, 17790, 3, 22, -.2, 14), (17660, 17760, -20, -3, -.2, 14), (18080, 18420, -40, -3, -.3, 26), (17990, 18060, 3, 34, -.3, 20), (22530, 22630, 3, 40, -.3, 24), (18670, 18712, -18, -3, -.2, 14), (19020, 19130, -46, -3, -.3, 26), (plan.FLOCK - 110, plan.FLOCK + 50, -44, 44, -.2, 30), (C[0] - 30, C[1] + 30, -64, 60, -.25, 34), (22060, 22560, -44, -3, -.4, 30),
        (plan.GALLOP[0] - 60, plan.GALLOP[1] + 160, 3, 34, -.2, 40), (27120, 27230, 4, 44, -.3, 26), (28440, 28640, 4, 52, -.2, 26), (29700, 29860, 4, 48, -.3, 22), (30560, way.END, 3, 58, -.2, 26), (30900, way.END + 60, -24, -3, -.2, 16)]


def near(x, y):
    d, i = T.query(np.c_[x.ravel(), y.ravel()], workers=-1); r = way.A[i]; v = np.c_[x.ravel(), y.ravel()] - way.XY[i]; side = v[:, 0] * r[:, 3] - v[:, 1] * r[:, 4]; q = lambda a: a.reshape(x.shape); return q(d), q(i * way.STEP), q(side), q(r[:, 2])


def bay(G):
    """the lake's cells with the bay in them, and how far each cell lies from the shore (+ on land)"""
    H = G.H; L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = H['north'] - J / (L['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + I / (L['nx'] - 1) * (H['east'] - H['west']); x, y = (lo - way.LO0) * KX, (la - way.LA0) * K
    st = G.coarse; g = ndimage.map_coordinates(st, [(H['north'] - la) / (H['north'] - H['south']) * (st.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (st.shape[1] - 1)], order=1); g = ndimage.gaussian_filter(g, 7); d, m, side, road = near(x, y)
    left = (side < 0); edge = np.interp(m, *plan.EDGE) + 7 * np.sin(m / 63.) + 4 * np.sin(m / 21. + 1); west = 2150 - .10 * (y - 15600) + 190 * np.sin(y / 330.) + 90 * np.sin(y / 118. + 2); east = way.XY[-1][0] + 520 + 130 * np.sin(y / 95.) + .35 * (y - way.XY[-1][1]); new = left & (m > 26000) & (d > edge) & (g < L_ + 19) & (x > west) & (y > 14900) & (y < 19400) & (x < east)
    wet = (ids > 0) | new; soft = ndimage.gaussian_filter(wet.astype(np.float32), 1.1) > .5; wet = np.where((d < 90) | (ids > 0), wet, soft); wet &= plan.spit(x, y) > 1
    lab, n = ndimage.label(wet); wet = lab == np.bincount(lab[lab > 0]).argmax(); land, n = ndimage.label(~wet); size = np.bincount(land.ravel()); keep = plan.spit(x, y) < 1; wet |= (size[land] < 160) & (land > 0) & ~keep      # (no crumbs of land in the water)
    out = np.where(wet, 1, 0); tarn = plan.pond(x, y) < 1; out[tarn] = 2; D = ndimage.distance_transform_edt(~wet) - ndimage.distance_transform_edt(wet); return out, ndimage.gaussian_filter(D * L['cellM'], .8)


def shores(h, lat, lon, x, y, r, m, side, road):
    """beds that lie well under the water, banks that rise gently out of it, nothing higher than the eye between it and the road"""
    H = G.H; ny, nx = FIELD.shape; D = ndimage.map_coordinates(FIELD, [(H['north'] - lat) / (H['north'] - H['south']) * (ny - 1), (lon - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')
    bed = L_ - .7 - np.minimum(8.5, np.maximum(0, -D) * .09); h = np.where(D < 0, np.minimum(h, bed), h)
    lid = (D >= 0) & (y > 13200) & (x < way.XY[-1][0] + 1500); k = S(12500, 14500, y) * S(1500, 900, np.where(D > 0, D, 0)) * lid * S(0, np.where(m > way.END - 20, -420, -70), side) * S(1500, 500, x - way.XY[-1][0]); cap = L_ + .5 + D * .035 + np.maximum(0, D - 700) * .05; h = h + (np.minimum(h, cap) - h) * k * S(7, 40, r)      # the meadows round the bay, west and south of it
    on = (side < 0) & (m > 27300) & (D >= 0) & (r < 150); t = np.clip(D / np.maximum(D + r - 6, 1), 0, 1); even = L_ + .45 + (road - .25 - L_ - .45) * np.clip(t, 0, 1) ** 1.25; k = S(27300, 27800, m) * S(150, 90, r) * on * S(5, 9, r); h = h + (even - h) * k      # from the road's edge evenly down to the water
    q = plan.spit(x, y); h = np.where((q < 1.7) & (D > -90), np.maximum(h, L_ + 1.9 * S(1.02, .62, q) + .4 * S(1.1, .95, q) - 5 * S(1.0, 1.5, q)), h)
    p = plan.pond(x, y); out = (p - 1) * 100; z = plan.PONDL + np.where(out < 0, np.maximum(-4, out * .12), np.minimum(out * .06, 3)); h = h + (z - h) * S(110, 26, out) * S(7, 16, r)
    # the valley's stream where the road looks over it: the meadow falls evenly to its bank
    on = (m > 5850) & (m < 7250) & (side < 0) & (r < 130)
    if on.any(): d = WT.query(np.c_[x.ravel(), y.ravel()], workers=-1)[0].reshape(h.shape); t = np.clip((r - 7) / np.maximum(r - 7 + d - 3, 1), 0, 1); low = road - .3 - 3.2 * t; h = np.where(on & (d < 90), h + (np.minimum(h, low) - h) * S(7, 14, r) * S(5850, 5950, m) * S(7250, 7150, m), h)
    return h


DEEP = lambda m: (7.6 + 1.8 * np.sin(m / 170.)) * S(plan.WALLS[0] - 24, plan.WALLS[0] + 60, m) * (1 - .45 * S(14700, 15000, m)) * (1 - S(plan.WALLS[1] - 90, plan.WALLS[1], m))
def terraces(h, x, y, r, m, road):
    """the falling side of every leg cut back to its wall's foot, never lower than the leg below's own bank (as tools/transfagarasan/ground.py)"""
    out = h.copy(); near_ = (r < 32) & (m > plan.WALLS[0] - 20) & (m < plan.WALLS[1] + 20); p = np.c_[x[near_], y[near_]]
    if not len(p): return out
    d, i = T.query(p, k=48, distance_upper_bound=30, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); A = way.A[i]; v = p[:, None] - way.XY[i]; right = v[..., 0] * A[..., 3] - v[..., 1] * A[..., 4]; deep = DEEP(i * way.STEP); fall = (right * UPHILL[i] < 0) & ok & (np.abs(right) > d * .82) & (deep > .5) & (np.abs(UPHILL[i]) > 3)
    want = np.where(fall, A[..., 2] - deep - .35 * np.maximum(0, d - 8), 1e9); tip = INNER[i] & (right * TURN[i] > 0); fall &= ~tip; want = np.where(fall, want, 1e9); k = S(.4, 3.6, d) * S(30, 19, d); g = h[near_]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[near_] + .10 * np.maximum(0, r[near_] - 7); own = np.take_along_axis(fall, np.zeros((len(p), 1), int), 1)[:, 0]
    out[near_] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return out


def pads(h, x, y, r, m):
    for a, b, r0, r1, up, slope in PADS:
        P = np.arange(a - 40, b + 41, 4.); Q = np.array([way.row(np.clip(s, 0, way.END)) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; box = (x > X[:, 0].min() - 120) & (x < X[:, 0].max() + 120) & (y > X[:, 1].min() - 120) & (y < X[:, 1].max() + 120)
        if not box.any(): continue
        f = np.c_[x[box], y[box]]; i = cKDTree(X).query(f, workers=-1)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]; off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - P[i], P[i] - b), 0))
        k = S(slope, 0, off) * np.where((m[box] < a - 6) | (m[box] > b + 6), S(20, 30, r[box]), 1); h = h.copy(); h[box] = h[box] * (1 - k) + (Q[i, 2] + up) * k
    return h


def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K; r, m, side, road = near(x, y); h = pads(h, x, y, r, m); h = shores(h, lat, lon, x, y, r, m, side, road); smooth = np.interp(m, *SEAT)
    h = h + (smooth - h) * np.where((m > 17300), S(26, 8.0, r), S(15.5, 9.0, r)); return terraces(h, x, y, r, m, road)      # (the steppe: shoulders that go over gently into the grass; last: the land drops right behind the walls)


def cells(G, ids):
    L = G.H['lakes']; L['list'] = [{**L['list'][0], 'areaHa': round(float((ids == 1).sum()) * L['cellM'] ** 2 / 1e4, 1)}, {'id': 2, 'level': plan.PONDL, 'areaHa': round(float((ids == 2).sum()) * L['cellM'] ** 2 / 1e4, 1), 'lat': round(plan.ll(*plan.xy(*plan.POND[:2]))[0], 5), 'lon': round(plan.ll(*plan.xy(*plan.POND[:2]))[1], 5)}]
    f = ids.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; L['rle'] = [int(v) for a, b in zip(cut, cut[1:]) for v in (f[a], b - a)]; print(L['list'])


def cover():
    """water where the bay is; plots, bare and built ground to grass"""
    from far_cover import read, write
    p = os.path.join(ROOT, PLACES); open(p, 'wb').write(main(PLACES)); magic, H, body = read(p); L = H['landcover']; a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); print('cover before', np.unique(a, return_counts=True)); a[np.isin(a, (5, 10, 12))] = 4
    J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; W = G.H; ny, nx = IDS.shape; j = np.round((W['north'] - la) / (W['north'] - W['south']) * (ny - 1)).astype(int); i = np.round((lo - W['west']) / (W['east'] - W['west']) * (nx - 1)).astype(int); ok = (j >= 0) & (j < ny) & (i >= 0) & (i < nx); wet = ok & (IDS[np.clip(j, 0, ny - 1), np.clip(i, 0, nx - 1)] > 0); a[wet] = 11; a[~wet & (a == 11) & ok] = 4
    H['power'] = []; write(p, magic, H, a.tobytes(), NOTE)


def far():
    """the range beyond the lake twice as high as in life, so that its snow is seen from the shore"""
    p = 'routes/scenes/songkul-far.json'; d = json.loads(main(p)); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; ky, kx = 110540., 111320. * math.cos(math.radians(d['center'][0])); s = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(s, s)
    y = -Z - (way.A[-1, 0] - d['center'][0]) * ky; x = X - (way.A[-1, 1] - d['center'][1]) * kx; k = S(12500, 18000, y) * S(-26000, -20000, x) * S(46000, 38000, x); up = np.maximum(h - 3060, 0); h = h + up * 1.0 * k
    d['h'] = base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d['snow'] = [3500., 4250.]; d['raised'] = NOTE; json.dump(d, open(os.path.join(ROOT, p), 'w'), separators=(',', ':')); print('far range', h.max())


if __name__ == '__main__':
    far(); G = Grid(os.path.join(ROOT, GRID)); IDS, FIELD = bay(G); G.each(shape); cells(G, IDS); G.save(NOTE); cover()
