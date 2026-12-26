#!/usr/bin/env python3
"""The land: the Santa Catalinas' real heights through squeeze.py, then the road's own strip, the canyon under Windy Point, the shelves the hoodoos stand on, Summerhaven's level street and the edge behind the finish shaped into it. One run writes everything, from the survey each time:
routes/scenes/lemmon-terrain.grid.bin.gz and routes/scenes/lemmon-far.json.      python3 tools/lemmon/land.py      (network once: AWS Terrain Tiles, kept in tools/.cache)      --near: without the far land; --look <png>: a map of it"""
import base64, json, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lemmon import plan
from lemmon.squeeze import unsqueeze, ll, lower, KX, KY, ROOT
from jokulsarlon.land import Line, S
from paine.ground import noise
W, E, SO, N = -6400., 6400., -8800., 9200.; CELL = 10.; CACHE = os.path.join(ROOT, 'tools/.cache')
CFG = {'coarseM': 40, 'fineM': 1000, 'fineCellM': 10, 'floorM': -45}
gauss = ndimage.gaussian_filter
km = lambda *q: (np.array(q[0::2], float) * 1000, np.array(q[1::2], float))
# how fast the land may climb and fall away beside the road (rise over run), by kilometre; left and right
RISE_L = km(0, .03, .75, .04, 1.1, .22, 4.4, .25, 4.7, .55, 5.6, .55, 5.9, .20, 8.8, .20, 9.1, .30, 12.4, .22, 14.0, .22, 14.4, .10, 16.9, .10, 17.3, .20, 23.4, .20, 24.2, .14, 25.6, .14, 25.9, .05, 27, .05)
RISE_R = km(0, .03, .75, .04, 1.1, .22, 4.4, .25, 4.7, .45, 5.6, .45, 5.9, .22, 8.8, .24, 9.1, .62, 12.3, .62, 12.7, .34, 14.2, .34, 16.9, .34, 17.3, .22, 23.4, .20, 24.2, .16, 25.6, .14, 25.9, .05, 27, .05)
FALL = km(0, .04, .75, .06, 1.1, .20, 4.5, .24, 8.9, .24, 9.2, .40, 12.6, .40, 14.4, .55, 17.2, .55, 17.6, .30, 24.0, .26, 25.9, .06, 27, .06)
FLAT = km(0, 44, .7, 40, .85, 11, 14.3, 11, 14.6, 15, 16.9, 15, 17.1, 11, 25.7, 11, 26.0, 46, 27, 46)      # level ground beside the road, metres from its middle
# level places: from, to, side (−1 left), how far out, how much over (+) or under the road
PADS = [(7340, 7430, 1, 26, -.4), (16220, 16420, -1, 40, -.3), (18360, 18440, 1, 28, .4), (23880, 23990, -1, 30, -.4)]


def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])


def shape(X, Y, h):
    """the squeezed survey → the ride's land"""
    c = float(X[0, 1] - X[0, 0]); g = gauss(h, 45 / c); gy, gx = np.gradient(g, c); sl = np.hypot(gx, gy); h = h + (gauss(h, 24 / c) - h) * S(.45, .2, sl) + (gauss(h, 9 / c) - h) * S(.2, .45, sl)
    R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]; left = side < 0; hump = 1.3 * noise(X, Y, 70, 1) + .6 * noise(X, Y, 31, 2) + 2.0 * noise(X, Y, 260, 3)
    # the desert at the foot: a level plain with low swells, no steps
    h = h + (gauss(h, 120 / c) + .8 * hump - h) * S(900, 860, h) * .85
    # Windy Point: the mountain falls away on the desert's side, from the road's edge down to Bear Canyon
    i0, i1 = int(14450 / 5), int(16480 / 5); V = Line(R.P[i0:i1]); q, d, sd, Z = V.near(X, Y); out = q - 17 - 9 * noise(X, Y, 85, 11); drop = Z[..., 2] - .8 - .62 * np.maximum(out, 0) - .0006 * np.maximum(out, 0) ** 2; k = (sd < 0) * S(430, 330, q) * S(0, 260, d) * S(V.d[-1], V.d[-1] - 160, d); h = h - np.maximum(h - drop, 0) * k
    # the road's own strip: level at its edge, then no steeper than the tables say; the hills keep their own shape further out
    L = lambda t: np.interp(m, *t); flat = L(FLAT); o = np.maximum(r - flat, 0); rise = np.where(left, L(RISE_L), L(RISE_R)) * (1 + .25 * noise(X, Y, 190, 21)); fall = L(FALL) * (1 + .2 * noise(X, Y, 170, 22))
    hi = road - .5 + rise * o + .010 * np.maximum(o - 45, 0) ** 1.6 + .5 * hump * S(4, 26, o); lo = road - .5 - fall * o - .010 * np.maximum(o - 60, 0) ** 1.6 + .5 * hump * S(4, 26, o); windy = left & (m > 14450) & (m < 16500); lo = np.where(windy, -1e4, lo)
    k = S(250, 110, r); h = h + (np.clip(h, np.minimum(lo, hi), hi) - h) * k; h = h + (road - .5 + .12 * hump * S(10, 24, r) - h) * S(flat + 7, flat - .5, r)
    for a, b, sg, reach, over in PADS: k = S(a - 24, a, m) * S(b + 24, b, m) * (side == sg) * S(reach + 26, reach, r); h = np.where(r > 8, h + (road - .5 + over + .1 * hump - h) * k, h)
    # the ribs the road is cut through, and the wall last night's rain falls over
    rib = np.full(h.shape, -1e4); away = S(4, 9, np.abs(m - plan.CREEK) - 24)
    for a, b, sg, hi_ in plan.CUTS: k = S(a, a + 60, m) * S(b, b - 60, m) * (side == sg); rib = np.maximum(rib, np.where((k > 0) & (r < 120), road - .5 + (hi_ + 3 * noise(X, Y, 90, 61)) * S(8.5, 15.5, r) * S(120, 48, r) * k * away - .5 * np.maximum(r - 48, 0), -1e4))
    h = np.where(r > 8, np.maximum(h, rib), h)
    q = plan.FALL; z = float(R.P[int(q['at'] / 5), 2]); u = np.abs(m - q['at']); back = q['off'] + 6 + 10 * S(38, 26, u); wall = S(back, back + 11, r + 5 * noise(X, Y, 40, 63) * S(30, 50, u)); k = S(q['halfM'] + 40, q['halfM'], u) * (side > 0) * S(230, 130, r); h = np.where(r > 13, h + (z - 1. + (q['high'] + .16 * np.maximum(r - 46, 0) - 3.2 * S(10, 0, u)) * wall - h) * k * S(13, 19, r), h)
    # Molino's creek: a hollow across the road, a culvert's width below it
    cx, cy, cz = R.P[int(plan.CREEK / 5)]; gx, gy = R.g[int(plan.CREEK / 5)]; along = (X - cx) * gx + (Y - cy) * gy; across = (X - cx) * gy - (Y - cy) * gx; along = along + 7 * np.sin(across / 23) * S(12, 40, np.abs(across)); bed = cz - 3.4 + np.where(across < 0, across * .03, across * .02); k = S(13, 4, np.abs(along)) * S(190, 120, np.abs(across)); h = h + (np.minimum(h, bed + np.maximum(np.abs(along) - 4, 0) * .4) - h) * k
    # behind the finish: a few metres of meadow, then the mountain falls to the desert in the north
    ex, ey, ez = R.P[-1]; gx, gy = R.g[-1]; past = (X - ex) * gx + (Y - ey) * gy; lat = np.abs((X - ex) * gy - (Y - ey) * gx); far = np.hypot(np.maximum(past, 0), lat); lip = ez - .6 - .34 * np.maximum(past - 46 - .10 * lat, 0) - .00004 * np.maximum(past - 46, 0) ** 2; k = (past > 0) * S(1.9, 1.1, lat / (past + 60)); h = h - np.maximum(h - np.maximum(lip, lower(1000)), 0) * k; k = S(52, 22, past) * (past > -5) * S(95, 60, lat); h = h + (ez - .5 + .08 * hump - h) * k
    lake = lake_at(X, Y, r, m, side); dw = ndimage.distance_transform_edt(lake) * c; d = ndimage.distance_transform_edt(~lake) * c; lv = plan.LAKE['level']; hill = lv + .4 + d * .09 + np.maximum(d - 40, 0) * .30; k = S(150, 70, d) * (side < 0); h = np.where(~lake & (r > 13) & (d < 150), h + (np.clip(h, lv + .4, hill) - h) * k, h); h = np.where(lake, lv - .5 - np.minimum(dw * .16, 7), h)
    before = (R.P[0, 0] - X) * R.g[0, 0] + (R.P[0, 1] - Y) * R.g[0, 1]; return np.where((before > 0) & (r < 160), h + (R.P[0, 2] - .5 - h) * S(160, 40, r), h)


def lake_at(X, Y, r, m, side):
    """the cells of Rose Canyon Lake: a bay-shored water beside the road, its near bank some 16 to 26 m off"""
    a, b = plan.LAKE['at']; t = np.clip((m - a) / (b - a), 0, 1); bow = np.sin(np.pi * t) ** .6; w = 9 * noise(X, Y, 75, 81) + 4 * noise(X, Y, 28, 82); return (side < 0) & (m > a) & (m < b) & (r > 60 - 40 * bow + .5 * w) & (r < 62 + 88 * bow + w)


def survey(X, Y):
    p = os.path.join(CACHE, 'lemmon-survey.npy')
    if os.path.exists(p) and np.load(p, mmap_mode='r').shape == X.shape: return np.load(p).astype(float)
    import build_terrain_grid as B
    B.Z = 13; la, lo = unsqueeze(*ll(X, Y)); M = B.Mosaic(float(la.max()) + .02, float(lo.min()) - .02, float(la.min()) - .02, float(lo.max()) + .02); h = lower(M.sample(la, lo)); os.makedirs(CACHE, exist_ok=True); np.save(p, h.astype(np.float32)); return h


def near_land():
    import build_terrain_grid as B
    (n, west), (so, ea) = ll(W, N), ll(E, SO); nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h = shape(X, Y, survey(X, Y)); R = road_line(); pts = np.array([ll(x, y) for x, y in R.P[::2, :2]]); r, m, side, _ = R.near(X, Y); ids = lake_at(X, Y, r, m, side).astype(np.uint8)
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('lemmon', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, ids, [{'id': 1, 'level': plan.LAKE['level'], 'areaHa': round(float(ids.sum()) * CELL * CELL / 1e4, 1), 'name': 'Rose Canyon Lake'}])
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h


def far_land(half=45000, cell=300):
    from citylib import dem
    c = (0., 0.); n = 2 * half // cell + 1; v = (np.arange(n) - (n - 1) / 2) * cell; X, Y = np.meshgrid(v + c[0], v[::-1] + c[1]); la, lo = unsqueeze(*ll(X, Y)); z = 10; NN = 2 ** z * 256; px = (lo + 180) / 360 * NN - .5; q = np.radians(la); py = (1 - np.log(np.tan(q) + 1 / np.cos(q)) / np.pi) / 2 * NN - .5; tiles = {}
    def g(i, j):
        o = np.zeros(i.shape)
        for k in set(zip((i // 256).ravel().tolist(), (j // 256).ravel().tolist())):
            if k not in tiles: tiles[k] = dem.tile_heights(z, *k)
            m = (i // 256 == k[0]) & (j // 256 == k[1]); o[m] = tiles[k][j[m] % 256, i[m] % 256]
        return o
    i, j = np.floor(px).astype(int), np.floor(py).astype(int); a, b = px - i, py - j; h = lower((g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b)
    base = float(np.floor(h.min())); la0, lo0 = ll(*c)
    json.dump({'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/lemmon/land.py: Arizona beyond the route’s ground, through the same squeeze', 'attribution': 'Elevation: AWS Terrain Tiles (SRTM, NASA and others)', 'center': [round(float(la0), 6), round(float(lo0), 6)], 'n': n, 'cellM': cell, 'base': base,
               'h': base64.b64encode(np.clip(np.round(h - base), 0, 32767).astype('<i2').tobytes()).decode(), 'snow': [9000.0, 9000.0]}, open(os.path.join(ROOT, 'routes/scenes/lemmon-far.json'), 'w'), separators=(',', ':')); print('far land', n, h.min(), h.max())


def picture(X, Y, h, path, s=.09):
    from PIL import Image, ImageDraw
    gy, gx = np.gradient(h, CELL); sh = np.clip(.65 + (gx - gy) * .7, .05, 1.3); t = np.clip((h - 800) / 1200, 0, 1); im = Image.fromarray(np.stack([sh * (200 - 110 * t), sh * (160 - 10 * t), sh * (110 - 10 * t)], -1).clip(0, 255).astype('uint8')); w = (int((E - W) * s), int((N - SO) * s)); im = im.resize(w); g = ImageDraw.Draw(im); R = road_line(); p = lambda x, y: ((x - W) * s, (N - y) * s); g.line([p(*q) for q in R.P[:, :2]], fill=(255, 40, 30), width=2)
    for k in range(0, len(R.P), 200): g.text(p(*R.P[k, :2]), str(k // 200), fill=(255, 255, 0))
    im.crop((int(2800 * s), int(3600 * s), w[0] - int(3400 * s), w[1] - int(3400 * s))).save(path)


if __name__ == '__main__':
    X, Y, h = near_land()
    if '--near' not in sys.argv: far_land()
    if '--look' in sys.argv: picture(X, Y, h, sys.argv[sys.argv.index('--look') + 1])
