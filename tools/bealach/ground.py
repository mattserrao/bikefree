#!/usr/bin/env python3
"""[bealach treatment, 26 Dec 2026] The land of the ride shaped by hand in the baked ground (plan.py):
  corrie   Meall Gorm drawn nearer and taller on the left of the long ramp, Sgùrr a' Chaorachain nearer on the right, and both cut into level bands: ledge, wall, ledge, wall (rock_kit.py stands sculpted rock before each wall)
  loch     Loch Coire nan Arr drawn down to the road, under the buttress
  moor     the knolls let down that hide the sea on the way down
  skye     Skye laid into the sea (skye.py), Raasay and the old far Skye taken out; for phones in the far land too
  banks    no cutting beside the road where there is none, nothing over the road's edge
Run once after  python3 tools/build_terrain_grid.py bealach && python3 tools/far_terrain_route.py bealach --snow 9000,9000  (it refuses a second time):   python3 tools/bealach/ground.py"""
import base64, functools, json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hardknott.ground import full, noise, S
from bealach import plan as P, skye, way
PATH = os.path.join(way.ROOT, 'routes/scenes/bealach-terrain.grid.bin.gz'); FAR = os.path.join(way.ROOT, 'routes/scenes/bealach-far.json'); NOTE = 'tools/bealach/ground.py'; LINES = os.path.join(way.ROOT, 'tools/bealach/walls.json')
tab = lambda T, m: np.interp(m, *np.array(T, float).T)


class Land:
    """the whole land as one ten-metre sheet, with its places on the plan"""
    def __init__(s, G):
        H = s.H = G.H; s.A = full(G); ny, nx = s.A.shape; s.la, s.lo = np.linspace(H['north'], H['south'], ny), np.linspace(H['west'], H['east'], nx); s.x, s.z = way.xz(s.la, s.lo)
    def ij(s, x, z): return (np.asarray(z, float) - s.z[0]) / (s.z[-1] - s.z[0]) * (len(s.z) - 1), (np.asarray(x, float) - s.x[0]) / (s.x[-1] - s.x[0]) * (len(s.x) - 1)
    def at(s, x, z): j, i = s.ij(x, z); q = map_coordinates(s.A, [np.atleast_1d(j), np.atleast_1d(i)], order=1, mode='nearest'); return q if np.ndim(j) else q[0]
    def box(s, x0, x1, z0, z1): (j0, j1), (i0, i1) = (np.clip(np.round(v).astype(int), 0, n - 1) for v, n in zip(s.ij(np.array([x0, x1]), np.array([z0, z1])), s.A.shape)); return np.s_[j0:j1 + 1, i0:i1 + 1]


def shore(poly, x, z):
    from scipy.spatial import cKDTree
    import shapely
    q = np.array(poly + poly[:1], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(0, d[-1], 4.); L = np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]
    for _ in range(26): L = .5 * L + .25 * (np.roll(L, 1, 0) + np.roll(L, -1, 0))      # (round its corners)
    r = cKDTree(L).query(np.c_[x.ravel(), z.ravel()])[0].reshape(x.shape); return np.where(shapely.contains_xy(shapely.Polygon(L), x, z), -r, r), L


def corrie_mask(x, z, r, m, side):
    """1 where the bands are cut: both sides of the ramp, the buttress that looks down on the loch"""
    k = S(6650, 7000, m) * S(9800, 9560, m) * S(1080, 860, r); east = S(1100, 800, np.hypot((x - 2960) / 1.0, (z - 700) / 1.1)); return np.maximum(k, east)


def bands(h, x, z, q0=0.):
    """a slope → ledges and walls: (the new height, how far up its own band 0–1, the band's number)"""
    lean = P.DIP[0] * (x - 1800) + P.DIP[1] * (z - 1300) + q0; q = (h + lean) / P.BED; j = np.floor(q); f = q - j; g = np.where(f < P.LEDGE, P.RISE * f / P.LEDGE, P.RISE + (1 - P.RISE) * S(0, 1, (f - P.LEDGE) / (1 - P.LEDGE))); return (j + g) * P.BED - lean, f, j


def corrie(L):
    s = L.box(-900, 4300, -500, 3700); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r, m, side, e = way.near(x, z); f = np.array(way.plan(9000)) - np.array(way.plan(7200)); f = f / np.hypot(*f); left = np.array([f[1], -f[0]])
    # drawn nearer: each place takes the height of one further out
    far = S(110, 340, r) * S(2600, 1500, r); sl = tab(P.NEAR_LEFT, m) * (side < 0) * far * S(6600, 6900, m) * S(9700, 9400, m); sl = gaussian_filter(sl, 7); B = L.at(x + left[0] * sl, z + left[1] * sl)
    sr = gaussian_filter(tab(P.NEAR_RIGHT, m) * (side > 0) * S(34, 120, r) * S(900, 520, r), 4); B = np.where(sr > .5, L.at(x + left[0] * sl - left[0] * sr, z + left[1] * sl - left[1] * sr), B)
    floor = gaussian_filter(np.where(side < 0, e - 60, e), 12); tall = 1 + (P.TALL_LEFT - 1) * gaussian_filter((side < 0) * S(260, 460, r) * S(6700, 7100, m) * S(9500, 9000, m) * S(2300, 1000, r), 8); B = np.where(tall > 1.001, floor + (B - floor) * np.where(B > floor, tall, 1), B)
    B = gaussian_filter(B, 1.5) * S(40, 90, r) + B * (1 - S(40, 90, r)); q = B + 9 * noise(B.shape, 34, 5) + 4 * noise(B.shape, 13, 6)
    slope = gaussian_filter(np.hypot(*np.gradient(gaussian_filter(B, 3), 10.)), 3); k = corrie_mask(x, z, r, m, side) * S(.26, .46, slope) * S(26, 58, r); C, *_ = bands(q, x, z); L.A[s] = B + (C - (q - B) * .6 - B) * k
    # the lines along which the walls stand, for rock_kit.py
    from skimage.measure import find_contours
    F = (q + P.DIP[0] * (x - 1800) + P.DIP[1] * (z - 1300)) / P.BED; out = []
    for j in range(int(F.min()), int(F.max()) + 1):
        for c in find_contours(F, j + .80, mask=k > .55):
            X, Z = np.interp(c[:, 1], range(x.shape[1]), x[0]), np.interp(c[:, 0], range(x.shape[0]), z[:, 0])
            if np.hypot(np.diff(X), np.diff(Z)).sum() > 70: out.append([[round(float(a), 1), round(float(b), 1)] for a, b in zip(X, Z)])
    json.dump(out, open(LINES, 'w'), separators=(',', ':')); print(len(out), 'lines of wall,', round(sum(np.hypot(*np.diff(np.array(c), axis=0).T).sum() for c in out)), 'm'); return s, k


def loch(L):
    s = L.box(2900, 4400, -300, 1500); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); d, line = shore(P.LOCH, x, z); A = L.A[s]; r = way.near(x, z)[0]; bank = P.LOCH_Y + .5 + np.where(d < 30, .05 * np.maximum(d, 0), 1.5 + .16 * (d - 30)) + .0006 * np.maximum(0, d - 60) ** 2; B = np.minimum(A, bank); B = np.where(d < 0, P.LOCH_Y - .4 - np.minimum(6, -d * .12), B); B = np.where((d >= 0) & (d < 16), np.maximum(B, P.LOCH_Y + .4), B)
    # its burn, down to the bridge
    bx, bz = way.plan(4737, 0); a = np.array([(3905, 1100), (3960, 1130), (4030, 1165), (bx, bz)], float); t = np.linspace(0, 3, 60); q = np.c_[np.interp(t, range(4), a[:, 0]), np.interp(t, range(4), a[:, 1])]; lev = np.interp(t, [0, 3], [P.LOCH_Y - .6, way.ele(4737) - 3.4]); dd = np.hypot(x[..., None] - q[:, 0], z[..., None] - q[:, 1]); i = dd.argmin(-1); g = np.maximum(0, dd.min(-1) - 3); B = np.minimum(B, lev[i] + .45 * g + (g > 30) * 1e3)
    keep = S(5, 11, r); L.A[s] = A + (B - A) * keep


def tarn(L):
    """a hollow with level water in the bend at km 14, open towards Skye"""
    s = L.box(-2300, -1500, -1500, -800); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); d, line = shore(P.TARN, x, z); A = L.A[s]; r = way.near(x, z)[0]; Y = P.TARN_Y; e = np.maximum(d, 0)
    top = Y + .5 + .045 * e + .0011 * np.maximum(0, e - 40) ** 2; low = Y + .45 - .16 * np.maximum(0, e - 14); B = np.maximum(np.minimum(A, top), low); B = np.where(d < 0, Y - .4 - np.minimum(3, -d * .10), B); L.A[s] = A + (B - A) * S(6, 24, r)


def moor(L):
    """from the pass to the shore: nothing beside the road stands before the sea and Skye where the rider looks at them"""
    s = L.box(-6900, 700, -2400, 1500); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s].copy(); r, m, side, e = way.near(x, z)
    for a, b, sd, up, fall, out in P.OPEN:
        k = S(a - 90, a + 50, m) * S(b + 90, b - 50, m) * (side == (1 if sd == 'right' else -1) if sd != 'both' else 1) * S(out, out * .72, r); line = e + up - fall * np.maximum(0, r - 9); A = A - gaussian_filter(np.maximum(0, A - line) * k, 1.0)
    # and straight ahead: the sight lines themselves
    for m0, brg, wide, reach, clear in P.LINES:
        X, Z = way.plan(m0); y = way.ele(m0) + 2.0; d = np.hypot(x - X, z - Z); g = (np.degrees(np.arctan2(x - X, -(z - Z))) - brg + 180) % 360 - 180; off = np.maximum(0, np.abs(g) - wide) * math.pi / 180 * d; line = y - clear * d + .30 * off; A = A - gaussian_filter(np.maximum(0, A - line) * S(20, 60, d) * S(reach, reach * .75, d) * S(5, 12, r) * (np.abs(g) < 80), 1.0)
    L.A[s] = A


def banks(L):
    s = L.box(way.X.min() - 300, way.X.max() + 300, way.Z.min() - 300, way.Z.max() + 300); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s].copy(); r, m, side, e = way.near(x, z); sea = A < .5
    B = A
    for a, b, k in ((0, 6900, .42), (9400, 10500, .62), (10300, 14900, .34), (14700, 17200, .5), (17000, way.END + 90, .31)):
        on = S(a, a + 120, m) * S(b, b - 120, m) * (r < 95) if a else S(b, b - 120, m) * (r < 95); line = e + .3 + k * np.maximum(0, r - 7) + .004 * np.maximum(0, r - 40) ** 2; B = B - np.maximum(0, B - line) * on
    # beside the ramp a slope of fallen stone up to the first wall
    on = S(6800, 7000, m) * S(9560, 9400, m) * (side > 0) * S(62, 44, r); line = e + .3 + .62 * np.maximum(0, r - 6.5); B = B - np.maximum(0, B - line) * on
    # the hairpins: on its falling side every leg stands on a wall, the land seven metres down right behind it
    a, b = P.STACK; i = np.clip(np.round(m).astype(int), 0, len(way.M) - 1); k = S(a, a + 50, m) * S(b, b - 40, m) * np.min([S(12, 34, np.abs(m - t)) for t in P.TIPS], 0) * P.falls(m, side); deep = k * S(0, 1.0, r) * S(58, 26, r); B = B - np.maximum(0, B - (e - 6.0 - .04 * r - 6.5 * S(9.5, 3.5, r))) * deep; up = S(a, a + 50, m) * S(b, b - 40, m) * (1 - P.falls(m, side)) * S(19, 11, r); B = B + (np.maximum(B, e + 1.6 + .11 * r) - B) * up; HAIR = np.maximum(deep, up)
    low = e - .5 - .80 * np.maximum(0, r - 5.2); low = np.where(HAIR > .01, -99., low); B = np.where((r < 42) & ~sea, np.maximum(B, low), B); B = np.where(r < 120, gaussian_filter(B, .8) * S(8, 18, r) * S(120, 80, r) + B * (1 - S(8, 18, r) * S(120, 80, r)), B); B = np.where((r < 10) & (B > e - .3) & (up < .3), e - .3, B); B = np.where((r < 6.5) & (HAIR < .3), e - .35, B); L.A[s] = np.where(sea & (r > 9), A, B)


def coast(L):
    """the survey's tiles end in steps along the shore: an even fall to the water instead, where the road passes"""
    from scipy.ndimage import distance_transform_edt
    for x0, x1, z0, z1 in ((4300, 6900, -200, 3400), (-7600, -4900, -2600, 200)):
        s = L.box(x0, x1, z0, z1); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; sea = A < .3; d = distance_transform_edt(~sea) * 10.; r, m, side, e = way.near(x, z); line = .9 + .11 * d + .0010 * np.maximum(0, d - 30) ** 2; k = S(230, 130, d) * S(1000, 700, r); B = A - gaussian_filter(np.maximum(0, A - line) * k, .8); B = np.where(sea, A, np.maximum(B, .6)); L.A[s] = B


def seats(L):
    """level ground under every house, a croft's terrace cut into the slope"""
    s = L.box(way.X.min() - 300, way.X.max() + 300, way.Z.min() - 300, way.Z.max() + 300); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r = way.near(x, z)[0]
    for a, m, sd, off in P.HOUSES:
        g = -1 if sd == 'left' else 1; cx, cz = way.plan(m, g * (off + 4.5)); fx, fz = way.FX[way.idx(m)], way.FZ[way.idx(m)]; near = np.abs(x - cx) + np.abs(z - cz) < 120; u, v = (x[near] - cx) * fx + (z[near] - cz) * fz, -(x[near] - cx) * fz + (z[near] - cz) * fx; long_ = 15 if a in ('hl_terrace', 'hl_inn', 'hl_kirk', 'hl_lodge') else 11.5
        d = np.hypot(np.maximum(0, np.abs(u) - long_), np.maximum(0, np.abs(v) - 9.5)); y = .5 * float(L.at(cx, cz)) + .5 * way.ele(m); A[near] += (y - A[near]) * S(30, 1, d) * S(4.6, 7.5, r[near])
    L.A[s] = A


def seam(L):
    """past the finish the survey's tiles meet in a row of needles, one 33 m high: taken down to the land beside them"""
    from scipy.ndimage import median_filter
    fx, fz = way.plan(19700); s = L.box(fx - 900, fx + 300, fz - 300, fz + 900); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s].copy(); r = way.near(x, z)[0]
    for _ in range(3): m = median_filter(A, 5); A = np.where((A - m > 1.6) & (r > 12) & (A > .3), m, A)
    L.A[s] = A


def sky(L):
    s = L.box(L.x[0], -9300, L.z[0], L.z[-1]); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; h = skye.surface(x, z, 1.2); low = np.where(h > skye.FROM, h - 9 - 30 * S(skye.FROM, 420, h), h); L.A[s] = np.where(h > -1e8, np.maximum(np.minimum(A, -14), low), np.minimum(A, -14))


def phones():
    f = json.load(open(FAR)); n, c = f['n'], f['cellM']; h = np.frombuffer(base64.b64decode(f['h']), '<i2').astype(float).reshape(n, n) if isinstance(f['h'], str) else np.array(f['h'], float).reshape(n, n); cx, cz = way.xz(*f['center']); q = (np.arange(n) - (n - 1) / 2) * c; x, z = np.meshgrid(q + cx, q + cz)
    gone = (x < -9000) & (z > -30000) & (z < 11500); h = np.where(gone, 0, h); k = skye.surface(x, z, 6); h = np.where((k > 2) & gone, k, h); f['h'] = base64.b64encode(np.round(h).astype('<i2').tobytes()).decode(); f['note'] = f['note'] + ' [bealach treatment, 26 Dec 2026] Skye nearer: ' + NOTE; json.dump(f, open(FAR, 'w'), separators=(',', ':'), ensure_ascii=False)


def shape(L):
    A0 = L.A.copy(); corrie(L); loch(L); coast(L); moor(L); banks(L); tarn(L); seam(L); seats(L); sky(L); return A0


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: build the grid and the far land again first'
    L = Land(G); A0 = shape(L); D = L.A - A0; H = G.H; ny, nx = D.shape
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); print('raised', D.max().round(), 'lowered', D.min().round(), 'top', L.A.max().round()); G.save(NOTE)
    phones() if 'Skye nearer' not in open(FAR).read()[:3000] and 'nofar' not in sys.argv else None
