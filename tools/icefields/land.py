#!/usr/bin/env python3
"""The land: the Bow valley's real heights through squeeze.py, its floor raised to the south, then road, lakes, river, meadow, the glaciers' beds and the notch at Bow Summit of plan.py shaped into it. One run writes everything, from the survey each time:
routes/scenes/icefields-terrain.grid.bin.gz and routes/scenes/icefields-far.json.      python3 tools/icefields/land.py      (network once: AWS Terrain Tiles, kept in tools/.cache)      --look <png>: a map of it"""
import base64, json, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from icefields import plan
from icefields.squeeze import unsqueeze, ll, LAT0, LON0, KX, KY, ROOT
from jokulsarlon.land import Line, soft, inside, S
from paine.ground import noise
from relief import ribs
W, E, SO, N = -9500., 15000., -17500., 12500.; CELL = 10.; CACHE = os.path.join(ROOT, 'tools/.cache')
CFG = {'coarseM': 40, 'fineM': 1250, 'fineCellM': 10, 'floorM': -45}
LIFT = ([-90000, -14000, -13000, -12000, -11000, -10000, -9000, -8000, -7000, -6000, -5000, -4000, -3300, 90000], [132, 132, 121.5, 99, 68, 42.5, 33, 30.5, 26, 23.5, 18, 7, 0, 0])
gauss = ndimage.gaussian_filter


def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])
def spot(R, m, right):
    """x, y of a place `right` metres right of the road at metre m"""
    i = int(np.clip(round(m / 5), 0, len(R.P) - 1)); return R.P[i, 0] + R.g[i, 1] * right, R.P[i, 1] - R.g[i, 0] * right
def beside(R, a, b, off, wob=7., seed=3):
    """the road's own line pushed to its left by `off` metres (values spread from a to b), with small bays"""
    i = np.arange(int(a / 5), min(int(b / 5), len(R.P)), 4); o = np.interp(R.d[i], np.linspace(a, b, len(off)), off) + wob * noise(R.d[i], 0 * i, 150, seed) + wob * .5 * noise(R.d[i], 0 * i, 53, seed + 1); g = R.g[i]; return np.c_[R.P[i, 0] - g[:, 1] * o, R.P[i, 1] + g[:, 0] * o]


def rings(R):
    """the shores drawn by hand"""
    a, b = plan.HERBERT_AT; h1 = beside(R, a, b, [40, 25, 19, 17, 17, 20, 30, 48], 3); h2 = beside(R, a - 40, b + 30, [60, 150, 215, 240, 225, 170, 70], 14, 9)
    p, q = plan.POND_AT; p1 = beside(R, p, q, [80, 58, 50, 54, 82], 4, 13); p2 = beside(R, p - 30, q + 30, [100, 165, 190, 170, 100], 9, 15)
    t0, t1 = plan.TARN_AT; t = np.r_[beside(R, t0, t1, [70, 40, 27, 24, 27, 44, 78], 4, 21), beside(R, t0 - 20, t1 + 20, [90, 150, 185, 175, 150, 100], 10, 23)[::-1]]
    s = beside(R, 15230, 18720, [120, 52, 40, 35, 34, 35, 37, 35, 34, 36, 42, 52], 5, 5)
    bow = np.r_[s, [(120, -440), (-240, -330), (-640, -440), (-1000, -640), (-1175, -880), (-1180, -1310), (-680, -1500), (-200, -1640), (330, -1640), (780, -1900), (1120, -2330), (1480, -2760), (1850, -3060), (2280, -3140), (2620, -3090)]]
    return {'Herbert Lake': (plan.HERBERT, np.r_[h1, h2[::-1]]), 'Moose Pond': (plan.POND, np.r_[p1, p2[::-1]]), 'Bow Lake': (plan.BOW, bow), 'Larch Tarn': (plan.TARN, t)}


def river(R): return soft([(*spot(R, m, off), half, float(R.P[int(m / 5), 2]) - 3.3) for m, off, half in plan.BOW_RIVER], 15)
def creek(R): q = plan.MOSQUITO; z = float(R.P[int(q['at'] / 5), 2]) - 3.1; return soft([(*spot(R, q['at'], r), h, z + max(r, -40) * (.022 if r > 0 else .010) + max(r - 60, 0) * .13) for r, h in q['line']], 10)


def ice(name, x, y):
    """height of a glacier's surface at a place, and how far in from its margin (landscape/ice-tongues.js does the same sum)"""
    T = Line(soft(plan.TONGUES[name], 30)); r, d, side, P = T.near(x, y); half = P[..., 2]; ex, ey, gx, gy = T.P[-1, 0], T.P[-1, 1], T.g[-1, 0], T.g[-1, 1]; end = (np.asarray(x) - ex) * gx + (np.asarray(y) - ey) * gy
    w = plan.RAGGED[name]; rag = w * noise(x, y, w * 4.2, 11) + w * .4 * noise(x, y, w * 1.7, 12); lat = np.where(end > 0, np.abs((np.asarray(x) - ex) * gy - (np.asarray(y) - ey) * gx), r); into = np.minimum(half - lat, -end) + rag; into = np.where((d < 6) & (end < 0), np.minimum(into, half - r), into); e = np.clip(1 - into / np.maximum(half * .75, 60), 0, 1); f = plan.FOOT[name]
    return f + np.clip(P[..., 3] - f, 0, None) * (1 - plan.EDGE[name] * e ** 3), into


def rock(X, Y, h):
    """the great walls as the Rockies have them: gullies down them, and long level beds, cliff over ledge"""
    c = float(X[0, 1] - X[0, 0]); g = gauss(h, 60 / c); gy, gx = np.gradient(g, c); sl = np.hypot(gx, gy); high = S(1990, 2180, g + 60 * noise(X, Y, 700, 5)) * S(.34, .62, sl); R = np.random.default_rng(37); out = h
    for size, dp in ((620, .15), (310, .19), (150, .16)):
        if size < c * 3.5: continue
        q = gauss(out, size * .2 / c); y1, x1 = np.gradient(q, c); r = ribs(out.astype(np.float32), y1.astype(np.float32), x1.astype(np.float32), size, c, R); out = out + np.where(r > 0, r * .6, r * 1.25) * size * dp * .5 * high
    b = 96.; t = (out + 60 * noise(X, Y, 2600, 6) + 16 * noise(X, Y, 520, 7) + .035 * X) / b; t = t + .34 * np.sin(t * 1.9); f = t - np.floor(t); step = np.clip((f - .30) / .42, 0, 1); step = step * step * (3 - 2 * step); return out + (step - f) * b * .72 * high * S(2.4, 1.3, sl) * (.22 + .78 * S(-.35, .30, noise(X, Y, 1300, 8) + .4 * noise(X, Y, 480, 9)))


def shape(X, Y, h):
    """the squeezed survey → the ride's land, and the lake each cell lies in"""
    c = float(X[0, 1] - X[0, 0]); h = h + np.interp(Y[:, 0], *LIFT)[:, None]; g = gauss(h, 45 / c); gy, gx = np.gradient(g, c); sl = np.hypot(gx, gy); h = h + (gauss(h, 34 / c) - h) * S(.42, .22, sl) + (gauss(h, 14 / c) - h) * S(.22, .42, sl)      # (the tiles' own steps go)
    h = rock(X, Y, h); R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]; past = (X - R.P[-1, 0]) * R.g[-1, 0] + (Y - R.P[-1, 1]) * R.g[-1, 1]; before = (R.P[0, 0] - X) * R.g[0, 0] + (R.P[0, 1] - Y) * R.g[0, 1]
    left = side < 0; hump = 1.5 * noise(X, Y, 70, 1) + .7 * noise(X, Y, 31, 2) + 2.2 * noise(X, Y, 260, 3)
    # the glaciers' beds, and the cliff the Crowfoot hangs over
    for n in plan.TONGUES:
        z, into = ice(n, X, Y); up = Line(soft(plan.TONGUES[n], 30)).near(X, Y)[1]; f = plan.FOOT[n]; bed = np.where(into > 45, gauss(z, 20 / c) - 7, f - 2 + (gauss(z, 20 / c) - 7 - f + 2) * S(8, 45, into))
        h = np.where(into > 0, np.where(up < 200, h + (bed - h) * S(0, 200, up), bed), h); T = plan.TONGUES[n]
        if n[0] == 'C':
            ex, ey = T[-1][0], T[-1][1]; q = Line(soft(T, 30)); fx, fy = q.g[-1]; out = (X - ex) * fx + (Y - ey) * fy; lat = np.abs((X - ex) * fy - (Y - ey) * fx); w = T[-1][2]; o = np.maximum(-into, 0); near = (into <= 0) & (out > -260)
            wall = f - 3 - 2.6 * np.clip(o - 6, 0, 78) - .62 * np.maximum(o - 84, 0) + 16 * noise(X, Y, 85, 31) * S(10, 60, o); k = S(w + 330, w + 40, lat) * S(620, 460, o); h = np.where(near, h + (np.minimum(np.maximum(wall, 1959), np.maximum(h, wall - 40)) - h) * k, h)
        else: h = np.where((into <= 0) & (into > -330), h + (np.minimum(h, plan.BOW + 1.6 + .02 * -into + 6 * np.exp(-((into + 70) / 30) ** 2) * (.6 + noise(X, Y, 90, 33)) + hump * .3) - h) * S(-330, -190, into) * S(-1800, -1450, X), h)      # (gravel before the snout)
    # the meadow: level, with old channels
    a, b = plan.MEADOW; k = S(a, a + 260, m) * S(b, b - 260, m) * left * S(420, 250, r); h = h + (np.maximum(road - 1.2 - 3.2 * S(12, 70, r), plan.POND + .6) + .35 * hump - h) * k
    # the bench over Hector Lake: the slope falls from the road's edge
    k = S(6480, 6700, m) * S(7620, 7450, m) * left; h = np.where(r > 9, h - np.maximum(0, h - np.maximum(road - .5 - .30 * np.maximum(r - 9, 0), plan.HECTOR + 2)) * k * S(700, 480, r), h)
    # lakes by hand
    ids = np.zeros(h.shape, np.uint8); info = []
    def pour(i, name, level, w, deep, slope, dam=None):
        nonlocal h
        if not w.any(): return
        d = ndimage.distance_transform_edt(~w) * c; dw = ndimage.distance_transform_edt(w) * c; bank = level + .35 + d * slope + np.maximum(d - 45, 0) * .5; near_ = (~w) & (d < 260); h = np.where(near_ & (r > 13), h - np.maximum(h - np.maximum(bank, level + .3), 0) * S(260, 70, d), h)
        if dam: h = np.where(~w & (d < 160), np.maximum(h, level + .55 - np.maximum(d - dam, 0) * .22), h)
        else: h = np.where(~w & (d < 30), np.maximum(h, level + .3), h)
        h = np.where(w, level - .5 - np.minimum(dw * .16, deep), h); ids[w] = i; info.append((i, name, level))
    rg = rings(R); bend = lambda k: (X + 16 * noise(X, Y, 130, 51) * S(60, 200, r) * k, Y + 16 * noise(X, Y, 130, 52) * S(60, 200, r) * k)
    pour(1, 'Herbert Lake', plan.HERBERT, inside(*bend(.8), rg['Herbert Lake'][1]) & (r > 15), 7, .12, 60); pour(2, 'Moose Pond', plan.POND, inside(*bend(.4), rg['Moose Pond'][1]), 3, .03)
    pour(3, 'Bow Lake', plan.BOW, inside(*bend(1.2), rg['Bow Lake'][1]) & (r > 27) & (ice('Bow Glacier', X, Y)[1] < -60), 14, .10)
    pour(6, 'Larch Tarn', plan.TARN, inside(*bend(.5), rg['Larch Tarn'][1]) & (r > 17), 4, .06, 40)
    s0 = gauss(SURVEY(X, Y), 12 / c)
    def flat(level, tol, box): return ndimage.binary_opening((np.abs(s0 - level) < tol) & (X > box[0]) & (X < box[1]) & (Y > box[2]) & (Y < box[3]), iterations=max(1, int(20 / c)))
    hec = flat(1800, 2.2, (4300, 6900, -7560, -6500)) | (inside(X, Y, [(6500, -7560), (6700, -6950), (7060, -6820), (7230, -7020), (7250, -7330), (7080, -7600), (6700, -7700)])); hec = gauss(hec.astype(float), 40 / c) > .5; pour(4, 'Hector Lake', plan.HECTOR, hec & (r > 200), 12, .10)
    pe = flat(1878, 1.5, (-4700, -3100, 2500, 6100)); lab, n = ndimage.label(pe); pe = lab == lab[tuple(np.unravel_index(np.argmin(np.hypot(X + 3800, Y - 4300)), X.shape))]; pe = gauss(pe.astype(float), 26 / c) > .5; pour(5, 'Peyto Lake', plan.PEYTO, pe, 12, .10)
    # the river's floor of gravel and the creek that joins it
    for q, wide in ((river(R), 60), (creek(R), 24)):
        L = Line(q); d, along, _, V = L.near(X, Y); half, z = V[..., 2], V[..., 3]; free = np.abs(m - plan.MOSQUITO['at']) < 16 if wide == 24 else False; k = S(half + wide, half + 3, d) * np.where(free, 1, S(11, 19, r)) * (S(175, 105, r) if wide == 24 else 1); bed = z + .22 * noise(X, Y, 50, 41) + np.maximum(d - half * .85, 0) * .03; h = np.where(ids == 0, h + (bed - h) * k, h)
    # the road's own strip: level at its edge, no wall on either side
    rise = np.interp(m, [0, 2300, 2600, 5800, 6500, 7500, 8200, 10300, 11000, 13600, 14300, 23300, 23600, 24200], [.10, .16, .34, .34, .42, .42, .16, .20, .34, .16, .10, .12, .20, .20]); drop = np.interp(m, [0, 6400, 6700, 7500, 7800, 14600, 15000, 18900, 19500, 23500], [.34, .34, .46, .46, .34, .30, .52, .52, .32, .32])
    out = np.maximum(r - np.where(left & (m > 15100) & (m < 18700), 6.9, 8.5), 0); hi, lo = road - .5 + rise * out + .012 * np.maximum(out - 40, 0) ** 1.5, road - .5 - drop * out - .010 * np.maximum(out - 55, 0) ** 1.6; gap = np.abs(m - plan.MOSQUITO['at']) < plan.MOSQUITO['half'] + 3; k = S(230, 90, r) * ~(gap & (r < 40)); dry = ids == 0
    h = np.where(dry, h + (np.clip(h, np.where(r < 60, lo, np.minimum(lo, h)), np.maximum(hi, lo)) - h) * k, h); h = np.where(dry & ~gap, h + (road - .5 - h) * np.where(left & (m > 15200) & (m < 18600), S(9.5, 6.5, r), S(15, 9.5, r)), h)
    for m0, m1, sd, reach, low in plan.PADS: k = S(m0 - 26, m0, m) * S(m1 + 26, m1, m) * (side == sd) * S(reach + (150 if m0 == 5690 else max(22, reach * .55)), reach, r) * (S(10, 20, r) if low < 0 else 1); h = np.where(dry & (r > 9), h + (road - .5 - low + .10 * hump - h) * k, h)
    k = S(15000, 15350, m) * S(18900, 18500, m); h = np.where(dry & (side > 0) & (r > 9) & (r < 420) & (k > 0), np.maximum(h, road - .9 + .035 * r + .4 * hump - 60 * (1 - k) - np.maximum(r - 170, 0) * .16), h)      # (Bow Lake: the mountain's foot on the right, not a causeway)
    # a rib of rock on the right, the gap below Bow Summit, the wall Helen Creek falls over
    a, b = plan.CUT; k = S(a, a + 70, m) * S(b, b - 90, m) * (side > 0); h = np.where(dry & (r > 8), np.maximum(h, road - .5 + (14 + 3 * noise(X, Y, 90, 61)) * S(8.5, 15.5, r) * S(110, 50, r) * k - 900 * ((k <= 0) | (r > 110)) - .6 * np.maximum(r - 50, 0)), h)
    a, b = plan.NOTCH; k = S(a, a + 110, m) * S(b, b - 60, m); h = np.where(dry & (r > 8), np.maximum(h, road - .5 + (12 + 4 * noise(X, Y, 120, 62)) * S(8.5, 21, r) * S(120, 56, r) * k - 900 * ((k <= 0) | (r > 120)) - .6 * np.maximum(r - 56, 0)), h)
    q = plan.HELEN; z = float(R.P[int(q['at'] / 5), 2]); u = np.abs(m - q['at']); back = q['off'] + 6 + 11 * S(52, 36, u); wall = S(back, back + 11, r + 5 * noise(X, Y, 40, 63) * S(36, 60, u)); k = S(q['halfM'] + 55, q['halfM'], u) * (side > 0) * S(230, 130, r); h = np.where(dry & (r > 13), h + (z - 1. + (q['high'] + .16 * np.maximum(r - 46, 0) - 3.2 * S(10, 0, u)) * wall - h) * k * S(13, 19, r), h)
    # the ledge at the end: a few metres of level ground, then the slope down to Peyto Lake, and nothing before the view
    e = (past > -30) & (r < 900) & dry; o = np.maximum(past, 0); lat = np.abs((X - R.P[-1, 0]) * R.g[-1, 1] - (Y - R.P[-1, 1]) * R.g[-1, 0]); lip = R.P[-1, 2] - .5 - .52 * np.maximum(np.hypot(o, lat * .35) - 24, 0); far = np.hypot(o, lat); h = np.where(e & (past > 0), h - np.maximum(h - np.maximum(lip, plan.PEYTO + .5), 0) * S(860, 420, far) * S(1.9, 1.2, lat / np.maximum(o + 30, 1)), h)
    s = (before > 0) & (r < 120) & dry; h = np.where(s, h + (R.P[0, 2] - .5 - h) * S(60, 16, r), h)
    return h, ids, info


def survey(X, Y):
    p = os.path.join(CACHE, 'icefields-survey.npy')
    if os.path.exists(p) and np.load(p, mmap_mode='r').shape == X.shape: return np.load(p).astype(float)
    import build_terrain_grid as B
    B.Z = 13; la, lo = unsqueeze(*ll(X, Y)); M = B.Mosaic(float(la.max()) + .02, float(lo.min()) - .02, float(la.min()) - .02, float(lo.max()) + .02); h = M.sample(la, lo); os.makedirs(CACHE, exist_ok=True); np.save(p, h.astype(np.float32)); return h


_KEPT = {}
def SURVEY(X, Y):
    if 'a' not in _KEPT: _KEPT['a'] = survey(*np.meshgrid(np.linspace(W, E, int((E - W) / CELL) + 1), np.linspace(N, SO, int((N - SO) / CELL) + 1)))
    a = _KEPT['a']; return a if a.shape == X.shape else ndimage.map_coordinates(a, [(N - Y) / CELL, (X - W) / CELL], order=1, mode='nearest')


def near_land():
    import build_terrain_grid as B
    (n, west), (so, ea) = ll(W, N), ll(E, SO); nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h, ids, info = shape(X, Y, SURVEY(X, Y)); R = road_line(); pts = np.array([ll(x, y) for x, y in R.P[::2, :2]])
    lakes = [{'id': i, 'level': lv, 'areaHa': round(float((ids == i).sum()) * CELL * CELL / 1e4, 1), 'name': nm} for i, nm, lv in info]; print([(q['name'], q['areaHa']) for q in lakes])
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('icefields', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, ids, lakes)
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h, ids


def far_land(half=45000, cell=300):
    from citylib import dem
    c = (2500., -2500.); n = 2 * half // cell + 1; v = (np.arange(n) - (n - 1) / 2) * cell; X, Y = np.meshgrid(v + c[0], v[::-1] + c[1]); la, lo = unsqueeze(*ll(X, Y)); z = 11; NN = 2 ** z * 256; px = (lo + 180) / 360 * NN - .5; q = np.radians(la); py = (1 - np.log(np.tan(q) + 1 / np.cos(q)) / np.pi) / 2 * NN - .5; tiles = {}
    def g(i, j):
        o = np.zeros(i.shape)
        for k in set(zip((i // 256).ravel().tolist(), (j // 256).ravel().tolist())):
            if k not in tiles: tiles[k] = dem.tile_heights(z, *k)
            m = (i // 256 == k[0]) & (j // 256 == k[1]); o[m] = tiles[k][j[m] % 256, i[m] % 256]
        return o
    i, j = np.floor(px).astype(int), np.floor(py).astype(int); a, b = px - i, py - j; h = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b; h = h + np.interp(Y[:, 0], *LIFT)[:, None]
    base = float(np.floor(h.min())); la0, lo0 = ll(*c)
    json.dump({'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/icefields/land.py: the Rockies beyond the route’s ground, through the same squeeze', 'attribution': 'Elevation: AWS Terrain Tiles (SRTM, NASA and others)', 'center': [round(float(la0), 6), round(float(lo0), 6)], 'n': n, 'cellM': cell, 'base': base,
               'h': base64.b64encode(np.clip(np.round(h - base), 0, 32767).astype('<i2').tobytes()).decode(), 'snow': [2450.0, 2150.0]}, open(os.path.join(ROOT, 'routes/scenes/icefields-far.json'), 'w'), separators=(',', ':')); print('far land', n, h.min(), h.max())


def picture(X, Y, h, ids, box, path, s=.12):
    from PIL import Image, ImageDraw
    x0, x1, y0, y1 = box; a, b, c, d = int((x0 - W) / CELL), int((x1 - W) / CELL), int((N - y1) / CELL), int((N - y0) / CELL); H, I = h[c:d, a:b], ids[c:d, a:b]; gy, gx = np.gradient(H, CELL); sh = np.clip(.62 + (gx - gy) * .8, .05, 1.25); t = np.clip((H - 1700) / 1300, 0, 1); im = np.stack([sh * (90 + 140 * t), sh * (115 + 110 * t), sh * (80 + 155 * t)], -1)
    for n in plan.TONGUES: im[ice(n, X[c:d, a:b], Y[c:d, a:b])[1] > 0] = (225, 240, 255)
    im[I > 0] = (40, 170, 190); im = Image.fromarray(im.clip(0, 255).astype('uint8')).resize((int((x1 - x0) * s), int((y1 - y0) * s))); g = ImageDraw.Draw(im); R = road_line(); p = lambda x, y: ((x - x0) * s, (y1 - y) * s); g.line([p(*q) for q in R.P[:, :2]], fill=(255, 60, 40), width=2); g.line([p(*q[:2]) for q in river(R)], fill=(120, 160, 255), width=3)
    for k in range(0, len(R.P), 200): g.text(p(*R.P[k, :2]), str(k // 200), fill=(255, 255, 0))
    im.save(path)


if __name__ == '__main__':
    X, Y, h, ids = near_land()
    if '--near' not in sys.argv: far_land()
    if '--look' in sys.argv: o = sys.argv[sys.argv.index('--look') + 1]; picture(X, Y, h, ids, (-5200, 11800, -14600, 6600), o, .085)
