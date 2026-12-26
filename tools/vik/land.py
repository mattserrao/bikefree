#!/usr/bin/env python3
"""The land: Iceland's real heights through squeeze.py, then the old sea cliffs, the glacier's bed, the shore, Dyrhólaey, the church's hill and the rivers of plan.py shaped into them; over the pass main's own land as it was (pass-land.bin.gz). One run writes everything, from the survey each time:
routes/scenes/vik-terrain.grid.bin.gz and routes/scenes/vik-far.json.      python3 tools/vik/land.py [--near] [--look file.png]      (network once: AWS Terrain Tiles, kept in tools/.cache)"""
import base64, gzip, json, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jokulsarlon.land import Line, soft, S
from paine.ground import noise
from vik import plan
from vik.squeeze import unsqueeze, ll, KX, KY, ROOT
W, E, SO, N = -17500., 3200., -4200., 13200.; CELL = 10.; CACHE = os.path.join(ROOT, 'tools/.cache'); HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {'coarseM': 40, 'fineM': 1100, 'fineCellM': 10, 'floorM': -45}


def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])
def coast_line(): return Line(soft(plan.COAST, 40))


def rivers(R):
    """{name: points [x, y, half width, bed height]} downstream"""
    out = {}
    for n, q in plan.RIVERS.items():
        if 'bed' in q: out[n] = soft(q['bed'], 12); continue
        bx, by, bz = R.P[int(round(q['at'] / 5))]; pts = [(bx, by, 40) if p is None else p for p in q['line']]; k = q['line'].index(None); P = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; at = d[k]
        z = np.where(d <= at, bz - plan.BED + (at - d) * .0055, np.maximum((bz - plan.BED) * (1 - (d - at) / (d[-1] - at)), .25)); out[n] = soft(np.c_[P, z], 15)
    return out


def ice(name, x, y):
    """height of the glacier's surface at a place, and how far in from its margin (landscape/ice-tongues.js does the same sum)"""
    T = Line(soft(plan.TONGUES[name], 30)); r, d, side, P = T.near(x, y); half = P[..., 2]; end = (np.asarray(x) - T.P[-1, 0]) * T.g[-1, 0] + (np.asarray(y) - T.P[-1, 1]) * T.g[-1, 1]; wide = 64; rag = wide * noise(x, y, wide * 4.2, 11) + wide * .4 * noise(x, y, wide * 1.7, 12)
    lat = np.where(end > 0, np.abs((np.asarray(x) - T.P[-1, 0]) * T.g[-1, 1] - (np.asarray(y) - T.P[-1, 1]) * T.g[-1, 0]), r); into = np.minimum(half - lat, -end) + rag; into = np.where((d < 6) & (end < 0) & (lat > half * .2), np.minimum(into, half - lat), into); e = np.clip(1 - into / np.maximum(half * .75, 60), 0, 1); foot = plan.TONGUE_FOOT
    return foot + np.clip(P[..., 3] - foot, 0, None) * (1 - .55 * e ** 3), into


def pass_land(x, y):
    """main's own land round Reynisfjall, as it was: its height, and how much of it holds here"""
    a = np.cumsum(np.frombuffer(gzip.decompress(open(os.path.join(HERE, 'pass-land.bin.gz'), 'rb').read()), '<i2').reshape(631, 481).astype(np.int64), 1) / 10; j, i = (5700 - y) / 10, (x + 4100) / 10
    return ndimage.map_coordinates(a, [np.clip(j, 0, 630), np.clip(i, 0, 480)], order=1), (x > -4100) & (x < 700) & (y > -600) & (y < 5700)


def shape(X, Y, h):
    c, d = (X[0] > -16500) & (X[0] < 2900), (Y[:, 0] > -3800) & (Y[:, 0] < 10600); C = coast_line(); cr, _, cs, _ = C.near(X[::4, ::4], Y[::4, ::4]); j, i = np.indices(h.shape); sea = ndimage.map_coordinates(cr * cs, [j / 4, i / 4], order=1, mode='nearest')
    out = np.where(sea > 0, -(1. + np.minimum(sea * .05, 30)), np.clip(h, 1., 1.5 - np.minimum(sea, 0) * .05 + np.maximum(-sea - 300, 0) * .9)); b = np.ix_(d, c)
    if d.any() and c.any(): out[b] = _shape(X[b], Y[b], h[b])
    return out


def _shape(X, Y, h):
    R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]; km = m / 1000; a, b = plan.parts(); K = np.array(plan.LEVEL); out_ = np.where(side < 0, np.interp(km, K[:, 0], K[:, 1]), np.interp(km, K[:, 0], K[:, 2])); C = coast_line(); cr, _, cs, _ = C.near(X, Y); sea = cr * cs; sea = sea + (14 * noise(X, Y, 420, 21) + 5 * noise(X, Y, 130, 22)) * S(60, 160, r)      # (metres out to sea; under 0 on land)
    med = ndimage.median_filter(h, size=9); h = np.where(np.abs(h - med) > 14, med, h); h = np.where(h > 60, ndimage.gaussian_filter(h, 1.2), h)
    # the survey's tiles met in trenches 25 m deep and its patches in steps: the low land forgets both
    h = np.maximum(h, 1.0); full = ndimage.gaussian_filter(ndimage.grey_opening(ndimage.grey_closing(np.minimum(h, 300), size=31), size=7), 2.2); h = h + (full - h) * S(190, 110, full)
    hump = 2.2 * np.maximum(0, noise(X, Y, 95, 1) + .15) ** 1.3 + .9 * noise(X, Y, 37, 2) + 2.6 * noise(X, Y, 330, 3); calm = np.interp(km, [0, 2, 2.6, 4, 4.6, 5.4, 6.6, 7.4, 9.4, 10.4, 13], [.3, .3, .6, .7, 1.3, .35, .6, .7, .6, .3, .3])
    west = m < a; tilt = np.where(side < 0, .008, -.011) * np.maximum(r - 25, 0); flat = np.maximum(road - .55 + tilt + hump * calm * S(14, 90, r), .9); k = S(out_ * 1.9 + 30, out_ * .55, r) * west; h = h + (flat - h) * k
    # the old sea cliffs: the plain in front, a wall, and turf above it that rises to the ice
    for F in plan.CLIFFS:
        F = Line(soft(F, 25)); fr, fm, fs, V = F.near(X, Y); near_ = S(170, 60, np.hypot(X - plan.FOSS['at'][0], Y - plan.FOSS['at'][1])); d = -fr * fs + (24 * noise(X, Y, 190, 71) + 9 * noise(X, Y, 66, 72)) * (1 - near_); high = V[..., 2] * (1 + .10 * noise(X, Y, 340, 73)); gorge = np.exp(-((X - plan.FOSS['at'][0] - 10) / 20) ** 2) * 13 * S(-20, 40, d)
        foot = V[..., 2] * 0 + np.minimum(np.where(west, road - .5, 40), 48); g1, g2 = 18 * noise(X, Y, 170, 76), .05 * noise(X, Y, 230, 77); steps = (.26 + g2) * S(-34, 10, d) + .33 * S(4, 18, d) + .08 * S(18, 34, d) + (.25 - g2) * S(32 + .4 * g1, 45 + .4 * g1, d) + .08 * S(45, 74, d); wall = foot + high * (steps * (1 - near_) + (.06 * S(-8, 10, d) + .94 * S(9, 32, d)) * near_) + .20 * np.maximum(d - 44, 0) + (5 * noise(X, Y, 150, 74) + 9 * noise(X, Y, 380, 75)) * S(60, 260, d) - gorge * (d > 0); ends = S(0, 60, fm) * S(0, 60, F.d[-1] - fm)
        h = h + (np.minimum(h, foot + 3 + .055 * np.abs(d)) - h) * (d < 0) * S(-760, -420, d) * ends * west
        k = S(-30, 0, d) * S(900, 420, d) * ends; h = np.where(k > 0, h + (np.maximum(wall, np.where(d > 200, h * .96, wall)) - h) * k, h)
    # where the road runs in behind the fall, the rock begins at its edge
    m0, m1 = plan.BEHIND; t = t2 = S(m0 - 46, m0 + 4, m) * S(m1 + 46, m1 - 4, m) * (side < 0); rise = road + 46 * S(5, 27, r) + .3 * np.maximum(r - 34, 0); h = np.where((t > 0) & (r < 120), h + (np.maximum(rise, h) - h) * t * S(120, 70, r), h)
    # over the pass, main's own land as it was
    own, on = pass_land(X, Y); far = np.minimum.reduce([X + 4100, 700 - X, Y + 600, 5700 - Y]); k = on * S(0, 260, far) * S(a - 260, a + 60, np.where(r < 900, m, 1e9)) * np.where(r < 900, S(b + 40, b - 160, m), 1); wild = own + (h - own) * 0; h = h + (wild - h) * k
    # through Vík: level land that falls to the beach
    t = S(b - 60, b + 120, m) * S(420, 230, r); town = road - .55 + .35 * noise(X, Y, 120, 31) * S(14, 60, r) + np.maximum(r - 120, 0) * .03 * (Y > 250); h = h + (np.minimum(np.maximum(town, 1.6), np.maximum(h, town)) - h) * t * np.where(Y > 330, S(560, 330, Y), 1)
    cx, cy, up, rad = plan.CHURCH; q = np.hypot(X - cx, Y - cy) + 7 * noise(X, Y, 60, 33); base = 10.5; h = np.maximum(h, base + up * S(rad, 26, q)) * (q < rad + 60) + h * (q >= rad + 60)
    # the glacier's bed, and grit heaped before it
    for n in plan.TONGUES:
        z, into = ice(n, X, Y); up = Line(soft(plan.TONGUES[n], 30)).near(X, Y)[1]; bed = plan.TONGUE_FOOT - 1.5 + (ndimage.gaussian_filter(z, 2) - 6. - plan.TONGUE_FOOT) * S(8, 44, into); k = S(0, 12, into); h = h + (np.where(up < 1200, z - 7, bed) - h) * k; bank = 13 * np.exp(-((into + 46) / 30) ** 2) * np.clip(.62 + 1.1 * noise(X, Y, 90, 41), .12, 1.3) + 5 * np.exp(-((into + 125) / 26) ** 2) * np.clip(.5 + 1.2 * noise(X, Y, 70, 42), 0, 1.2); h = np.where(into <= 0, h + np.maximum(bank, 0) * S(40, 140, r) * S(300, 1100, up), h)
    # Pétursey, the green mountain that stands alone on the plain
    cx, cy, up, ra, rb = plan.PETURSEY; u, v = (X - cx) * .94 + (Y - cy) * .34, (Y - cy) * .94 - (X - cx) * .34; q = np.hypot(u / ra, v / rb) + .07 * noise(X, Y, 210, 61) + .035 * noise(X, Y, 80, 62); hill = 26 + up * (.24 * S(1.3, .92, q) + .30 * S(.98, .86, q) + .06 * S(.86, .80, q) + .22 * S(.80, .70, q) + .18 * S(.72, .1, q)) + 7 * noise(X, Y, 120, 63) * S(1, .6, q); h = np.where((q < 1.3) & (r > 60), np.maximum(h, hill), h)
    # the columns beside the shore road stand before a green hill
    B = Line(soft(plan.BASALT, 12)); br, bm, bs, V = B.near(X, Y); d = -br * bs; e = S(0, 40, bm) * S(0, 40, B.d[-1] - bm); wall = road + V[..., 2] * S(2, 11, d) * (d > 0) + .22 * np.maximum(d - 11, 0); k = (d > 0) * S(260, 120, d) * e; h = h + (np.maximum(h, wall) - h) * k
    # beside the shore road the land drops to the beach, so that the surf is seen from the saddle
    fall = S(9300, 9900, m) * S(a + 60, a - 260, m) * (side > 0); h = h - np.maximum(0, h - np.maximum(road - .6 - .085 * np.maximum(r - 9, 0), 1.8 + .2 * hump)) * fall * S(900, 600, r)
    beach = np.where(sea < 0, .15 + .034 * np.minimum(-sea, 95) + .25 * np.exp(-((-sea - 78) / 26) ** 2) + np.maximum(-sea - 130, 0) * .05 + np.maximum(-sea - 330, 0) * .9, 0); low = (X < -3300) | (X > -560); h = np.where((sea < 0) & low, np.minimum(h, np.maximum(beach, .15)), h); h = np.where((r < 34) & (sea < 0) & (west | (m > b)), h + (road - .55 - h) * S(34, 15, r), h)
    # the mountain ends in cliffs over the sea
    drop = S(-46, 4, sea) * ~low; floor = -(1.0 + np.minimum(np.maximum(sea, 0) * .05, 30)); h = h + (floor - h) * drop; h = np.where(sea >= 0, floor, h)
    F = Line(soft(plan.SEAWALL, 25)); fr, fm, fs, V = F.near(X, Y); d = -fr * fs + 14 * noise(X, Y, 190, 111) + 5 * noise(X, Y, 60, 112); e = S(0, 120, fm) * S(0, 200, F.d[-1] - fm); wall = V[..., 2] * (1 + .12 * noise(X, Y, 300, 113)) * (.12 * S(-30, 8, d) + .40 * S(2, 34, d) + .10 * S(34, 60, d) + .38 * S(60, 100, d)); h = np.where((d > -30) & (d < 520) & (r > 60), np.maximum(h, h + (np.maximum(wall * S(520, 300, d), h) - h) * e), h)
    # Dyrhólaey
    G = Line(soft(plan.CAPE, 15)); r2, d2, _, V = G.near(X, Y); e = np.maximum(d2 * 0, (r2 + 9 * noise(X, Y, 70, 81) + 4 * noise(X, Y, 26, 82)) / V[..., 2]); cape = V[..., 3] * S(1.28, .72, e) * (1 + .05 * noise(X, Y, 90, 83)) - 2.5 * S(.9, 1.3, e); h = np.where((e < 1.3) & (r > 20), np.maximum(h, cape), h)
    # rivers: a level floor of gravel, its banks falling to it; under the road only at the bridge
    for n, q in rivers(R).items():
        L = Line(q); d, _, _, V = L.near(X, Y); half, z = V[..., 2], V[..., 3]; bed = z + .22 * noise(X, Y, 60, 91) + np.maximum(d - half * .8, 0) * .02; at = plan.RIVERS[n]['at']; free = np.abs(m - at) < 58 if at else r > 1e9; ease = 46 if at else 20
        k = S(half + ease, half + 4, d) * np.where(free, 1, S(15, 42, r) if n != 'Kverná' else S(6.5, 11, r)); h = np.where(sea < -8, h + (np.minimum(bed, h) - h) * k + np.maximum(bed - h, 0) * k * .8, h)
    q = np.hypot(X - plan.FOSS['at'][0], (Y - (plan.FOSS['at'][1] - 20)) * 1.1); h = np.where(q < 60, np.minimum(h, 22.4 + 2.2 * S(26, 40, q) + np.maximum(q - 41, 0) * 3.6), h)      # (the pool)
    keep = S(17, 11.5, r); at = plan.RIVERS['Jökulsá']['at']; keep = keep * ~(np.abs(m - at) < 49); keep = np.where(west | (m > b), keep, S(13, 9, r)); keep = keep * (1 - t2 * (r > 6.5)); h = h + (road - .5 - h) * keep; return h


def survey(X, Y):
    p = os.path.join(CACHE, 'vik-survey.npy')
    if os.path.exists(p) and np.load(p, mmap_mode='r').shape == X.shape: return np.load(p).astype(float)
    import build_terrain_grid as B
    B.Z = 12; la, lo = unsqueeze(*ll(X, Y)); M = B.Mosaic(float(la.max()) + .02, float(lo.min()) - .02, float(la.min()) - .02, float(lo.max()) + .02); h = M.sample(la, lo); os.makedirs(CACHE, exist_ok=True); np.save(p, h.astype(np.float32)); return h


def near_land():
    import build_terrain_grid as B
    (n, west), (so, ea) = ll(W, N), ll(E, SO); nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h = shape(X, Y, survey(X, Y)); R = road_line(); pts = np.array([ll(x, y) for x, y in R.P[::2, :2]]); ids = np.zeros(h.shape, np.uint8)
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('vik', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, ids, [])
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h


def far_land(half=42000, cell=400):
    from citylib import dem
    c = (-6000., 4600.); n = 2 * half // cell + 1; v = (np.arange(n) - (n - 1) / 2) * cell; X, Y = np.meshgrid(v + c[0], v[::-1] + c[1]); la, lo = unsqueeze(*ll(X, Y)); z = 10; NN = 2 ** z * 256; px = (lo + 180) / 360 * NN - .5; q = np.radians(la); py = (1 - np.log(np.tan(q) + 1 / np.cos(q)) / np.pi) / 2 * NN - .5; tiles = {}
    def g(i, j):
        o = np.zeros(i.shape)
        for k in set(zip((i // 256).ravel().tolist(), (j // 256).ravel().tolist())):
            if k not in tiles: tiles[k] = dem.tile_heights(z, *k)
            m = (i // 256 == k[0]) & (j // 256 == k[1]); o[m] = tiles[k][j[m] % 256, i[m] % 256]
        return o
    i, j = np.floor(px).astype(int), np.floor(py).astype(int); a, b = px - i, py - j; h = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
    near = (X > W) & (X < E) & (Y > SO) & (Y < N); yy, xx = np.where(near); C = coast_line(); cr, _, cs, _ = C.near(X, Y); s = shape(*np.meshgrid(X[0, xx.min():xx.max() + 1], Y[yy.min():yy.max() + 1, 0]), h[yy.min():yy.max() + 1, xx.min():xx.max() + 1]); h[yy.min():yy.max() + 1, xx.min():xx.max() + 1] = s; h = np.where(cr * cs > 0, 0, np.maximum(h, 1)); la0, lo0 = ll(*c)
    json.dump({'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/vik/land.py: the land beyond the route’s ground, through the same squeeze', 'attribution': 'Elevation: AWS Terrain Tiles (SRTM, NASA and others)', 'center': [round(float(la0), 6), round(float(lo0), 6)], 'n': n, 'cellM': cell, 'base': 0.0,
               'h': base64.b64encode(np.clip(np.round(h), 0, 32767).astype('<i2').tobytes()).decode(), 'snow': [880.0, 620.0]}, open(os.path.join(ROOT, 'routes/scenes/vik-far.json'), 'w'), separators=(',', ':')); print('far land', n, h.min(), h.max())


def picture(X, Y, h, box, path, s=.1):
    from PIL import Image, ImageDraw
    x0, x1, y0, y1 = box; a, b, c, d = int((x0 - W) / CELL), int((x1 - W) / CELL), int((N - y1) / CELL), int((N - y0) / CELL); H = h[c:d, a:b]; gy, gx = np.gradient(H, CELL); sh = np.clip(.62 + (gx - gy) * .8, .05, 1.25); im = np.stack([sh * (95 + np.clip(H, 0, 900) / 7), sh * (118 + np.clip(H, 0, 900) / 8), sh * (90 + np.clip(H, 0, 900) / 7)], -1); im[H < 0] = (45, 75, 130)
    im = Image.fromarray(im.clip(0, 255).astype('uint8')).resize((int((x1 - x0) * s), int((y1 - y0) * s))); g = ImageDraw.Draw(im); R = road_line(); p = lambda x, y: ((x - x0) * s, (y1 - y) * s); g.line([p(*q) for q in R.P[:, :2]], fill=(255, 60, 40), width=2)
    for k in range(0, len(R.P), 100): g.text(p(*R.P[k, :2]), str(k / 200), fill=(255, 255, 0))
    im.save(path)


if __name__ == '__main__':
    X, Y, h = near_land()
    if '--near' not in sys.argv: far_land()
    if '--look' in sys.argv: o = sys.argv[sys.argv.index('--look') + 1]; picture(X, Y, h, (-15000, 2000, -2500, 10500), o)
