#!/usr/bin/env python3
"""The land: Öræfi's real heights through squeeze.py, then the coast, the two lagoons, the glaciers' beds, the moraines and the rivers of plan.py shaped into them. One run writes everything, from the survey each time:
routes/scenes/jokulsarlon-terrain.grid.bin.gz and routes/scenes/jokulsarlon-far.json.      python3 tools/jokulsarlon/land.py      (network once: AWS Terrain Tiles, kept in tools/.cache)"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jokulsarlon import plan
from jokulsarlon.squeeze import unsqueeze, ll, LAT0, LON0, KX, KY, ROOT
from paine.ground import noise
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
W, E, SO, N = -22000., 8800., -19000., 9600.; CELL = 10.; CACHE = os.path.join(ROOT, 'tools/.cache')
CFG = {'coarseM': 40, 'fineM': 1300, 'fineCellM': 10, 'floorM': -45}


class Line:
    """distance to a line of points, how far along it, on which side (+ right), and its own values there"""
    def __init__(s, P):
        P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.arange(0, d[-1], 5.); s.P = np.stack([np.interp(u, d, P[:, i]) for i in range(P.shape[1])], 1); s.d = u; g = np.gradient(s.P[:, :2], axis=0); s.g = g / np.maximum(np.hypot(*g.T), 1e-9)[:, None]; s.t = cKDTree(s.P[:, :2])
    def near(s, x, y, reach=np.inf):
        q = np.c_[np.ravel(x), np.ravel(y)]; r, i = s.t.query(q, distance_upper_bound=reach, workers=-1); ok = i < len(s.P); i = np.where(ok, i, 0); v = q - s.P[i, :2]; side = np.where(s.g[i, 0] * v[:, 1] - s.g[i, 1] * v[:, 0] > 0, -1, 1); sh = np.shape(x)
        return r.reshape(sh), s.d[i].reshape(sh), side.reshape(sh), s.P[i].reshape(sh + (s.P.shape[1],))


def soft(P, step=20.):
    """a smooth curve through the points, every column (Catmull-Rom)"""
    P = np.asarray(P, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; n = max(2, int(math.hypot(*(c - b)[:2]) / step))
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])
def coast_line(): return Line(soft(plan.COAST, 40))


def rivers(R):
    """{name: points [x, y, half width, bed height]} downstream; None in plan.RIVERS is the bridge"""
    out = {}
    for n, q in plan.RIVERS.items():
        i = int(round(q['at'] / 5)); bx, by, bz = R.P[i]; pts = [(bx, by, q.get('half', 21)) if p is None else p for p in q['line']]; k = [j for j, p in enumerate(q['line']) if p is None][0]; P = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; at = d[k]
        B = q.get('bed', plan.BED)
        z = np.where(d <= at, bz - B + (at - d) * .012, np.maximum((bz - B) * (1 - (d - at) / (d[-1] - at)), .25)); out[n] = soft(np.c_[P, z], 15)
    return out


def inside(x, y, ring):
    X, Y, Q = np.ravel(np.asarray(x, float)), np.ravel(np.asarray(y, float)), np.asarray(ring, float); hit = np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(Q, np.roll(Q, -1, 0)):      # (how often a line to the east crosses the ring)
        if ay == by: continue
        hit ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
    return hit.reshape(np.shape(x))


def shore(R, a, b, off, side=-1, wob=9., seed=3):
    """the road's own line pushed `off` metres to one side from metre a to b, with small bays"""
    i = np.arange(int(a / 5), min(int(b / 5), len(R.P)), 4); o = np.interp(R.d[i], np.linspace(a, b, len(off)), off) + wob * noise(R.d[i], 0 * i, 170, seed) + wob * .5 * noise(R.d[i], 0 * i, 61, seed + 1); g = R.g[i]; return np.c_[R.P[i, 0] + g[:, 1] * o * side, R.P[i, 1] - g[:, 0] * o * side]


def lagoons(R):
    """the rings of the two lagoons; where a glacier stands in one, the water runs on under the ice"""
    f = shore(R, 10700, 12700, [44, 34, 30, 34, 60]); L = shore(R, 16420, plan.BRIDGE[0] + 5, [130, 56, 36, 30, 32, 40]); e = shore(R, plan.BRIDGE[1] - 5, 19660, [40, 34, 34, 40, 46, 60])
    mouth = [(-52, 105), (-30, 20), (8, -60), (50, -110), (170, -110), (142, -40), (108, 40), (96, 150)]      # (the river under the bridge, down to the surf)
    fj = np.r_[f, [(-5760, -1200), (-6100, -900), (-7100, -900), (-7900, -1500), (-7900, -3000), (-7000, -3420), (-6560, -3560), (-6330, -3500)]]
    return [('Fjallsárlón', plan.FJALLS, fj), ('Jökulsárlón', plan.LAGOON, np.r_[L, mouth, e, [(760, 1700), (1050, 2300), (700, 3200), (-200, 4200), (-1500, 4600), (-3300, 3000), (-3400, 1200), (-2750, 350), (-2420, -60)]])]


def ice(name, x, y):
    """height of a glacier's surface at a place, and how far in from its margin (metres; under 0: outside)"""
    T = Line(soft(plan.TONGUES[name], 30)); r, d, side, P = T.near(x, y); half = P[..., 2]; end = (np.asarray(x) - T.P[-1, 0]) * T.g[-1, 0] + (np.asarray(y) - T.P[-1, 1]) * T.g[-1, 1]
    wide = {'Kvíárjökull': 26, 'Fjallsjökull': 95, 'Breiðamerkurjökull': 170}[name]; rag = wide * noise(x, y, wide * 4.2, 11) + wide * .4 * noise(x, y, wide * 1.7, 12)
    lat = np.where(end > 0, np.abs((np.asarray(x) - T.P[-1, 0]) * T.g[-1, 1] - (np.asarray(y) - T.P[-1, 1]) * T.g[-1, 0]), r); into = np.minimum(half - lat, -end) + rag; into = np.where((d < 6) & (end < 0) & (lat > half * .2), np.minimum(into, half - lat), into); e = np.clip(1 - into / np.maximum(half * .75, 60), 0, 1); foot = {'Kvíárjökull': 13., 'Fjallsjökull': plan.FJALLS, 'Breiðamerkurjökull': 10.}[name]
    # (a wall at the snout, a steep shoulder at the sides, nearly level on its back)
    low = np.clip(P[..., 3] - foot, 0, None); return foot + low * (1 - .55 * e ** 3) , into


def shape(X, Y, h):
    """the squeezed survey → the ride's land; and the lake each cell lies in (1, 2). Shaped only round the ride; beyond it the land is the survey's, down to the coast"""
    c, d = np.abs(X[0] + 5700) < 8300, np.abs(Y[:, 0] + 3000) < 9700; out, ids = np.maximum(h, 1.), np.zeros(h.shape, np.uint8); cr, _, cs, _ = coast_line().near(X[::4, ::4], Y[::4, ::4]); sea = cr * cs; j, i = np.indices(h.shape); sea = ndimage.map_coordinates(sea, [j / 4, i / 4], order=1, mode='nearest')
    out = np.where(sea > 0, -(1. + np.minimum(sea * .05, 30)), np.minimum(out, 1.5 - np.minimum(sea, 0) * .05 + np.maximum(-sea - 520, 0) * .8)); b = np.ix_(d, c); out[b], ids[b] = _shape(X[b], Y[b], h[b]); return out, ids


def _shape(X, Y, h):
    R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]; km = m / 1000; K = np.array(plan.LEVEL); out_ = np.where(side < 0, np.interp(km, K[:, 0], K[:, 1]), np.interp(km, K[:, 0], K[:, 2]))
    C = coast_line(); cr, _, cs, _ = C.near(X, Y); sea = cr * cs + 26 * noise(X, Y, 420, 21) + 9 * noise(X, Y, 130, 22)      # (metres out to sea; under 0 on land)
    # the survey's lakes lay in pits and its tiles meet in trenches: the low land forgets both
    h = np.maximum(h, 1.0); full = ndimage.gaussian_filter(ndimage.grey_opening(ndimage.grey_closing(np.minimum(h, 260), size=45), size=7), 2.5); h = h + (full - h) * S(150, 60, full)
    hump = 2.6 * np.maximum(0, noise(X, Y, 95, 1) + .15) ** 1.3 + 1.1 * noise(X, Y, 37, 2) + 3.2 * noise(X, Y, 330, 3); calm = np.interp(km, [0, 1.6, 2.4, 6.6, 7.2, 8, 8.6, 10.2, 12.8, 13.6, 15.7, 16.2, 21], [.3, .3, .5, .7, 1.7, .9, .35, .5, 1.1, 1.8, 1.6, .5, .3])
    tilt = np.where(side < 0, .010, -.012) * np.maximum(r - 25, 0); flat = np.maximum(road - .55 + tilt + hump * calm * S(14, 90, r), .9)
    k = S(out_ * 1.9 + 30, out_ * .55, r); h = h + (flat - h) * k
    # the spur that ends in the black fall's wall of basalt (places.py puts the wall before it)
    q = plan.FALL; dx, dy = X - q['at'][0], Y - q['at'][1]; deep = -(dx * q['look'][0] + dy * q['look'][1]); t = np.abs(dx * q['look'][1] - dy * q['look'][0]); end = S(q['halfM'] + 62, q['halfM'] - 14, t + 14 * noise(X, Y, 90, 71)); foot = float(R.P[int(plan.RIVERS['Svartá']['at'] / 5), 2]) - 2.4
    spur = foot + (q['highM'] * S(9, 24, deep) + .42 * np.maximum(deep - 24, 0) + 10 * noise(X, Y, 150, 72) * S(40, 160, deep)) * end; h = np.where((deep > 4) & (deep < 420) & (r > 40), np.maximum(h, spur * S(420, 300, deep) + h * S(300, 420, deep)), h)
    # beside the last kilometres the land drops from the road to the sands, so that the surf is seen from the saddle
    fall = S(16300, 16900, m) * (side > 0); h = h - np.maximum(0, h - np.maximum(road - .6 - .085 * np.maximum(r - np.where((m > 18630) & (m < 18850), 9 + 38 * S(18630, 18650, m) * S(18850, 18820, m), 9), 0), 1.7 + .25 * hump)) * fall * S(1200, 800, r)
    # the land falls to the beach, a low bar of black sand before the surf
    beach = np.where(sea < 0, .15 + .034 * np.minimum(-sea, 95) + .25 * np.exp(-((-sea - 78) / 26) ** 2) + np.maximum(-sea - 130, 0) * .05 + np.maximum(-sea - 520, 0) * .8, 0); h = np.where(sea < 0, np.minimum(h, np.maximum(beach, .15)), h); h = np.where((r < 34) & (sea < 0), h + (road - .55 - h) * S(34, 15, r), h)
    floor = -(1.0 + np.minimum(np.maximum(sea, 0) * .05, 30)); h = np.where(sea >= 0, floor, h)
    # glaciers: the bed under the ice, and moraine heaped before and beside it
    under = np.full(h.shape, -1e4)
    for n in plan.TONGUES:
        z, into = ice(n, X, Y); up = Line(soft(plan.TONGUES[n], 30)).near(X, Y)[1]; top = S(250, 900, up); on = into > 0; under = np.maximum(under, into); foot = {'Kvíárjökull': 13., 'Fjallsjökull': plan.FJALLS, 'Breiðamerkurjökull': 10.}[n] - 1.5; bed = foot + (ndimage.gaussian_filter(z, 2) - 6. - foot) * (S(8, 44, into) if n[0] == 'K' else S(45, 130, into));      # (never through the wall of ice)
        h = np.where(on, np.where(top < 1, h + (bed - h) * top, bed), h)
        ridge = {'Kvíárjökull': 22, 'Fjallsjökull': 9, 'Breiðamerkurjökull': 8}[n]; w = {'Kvíárjökull': 46, 'Fjallsjökull': 60, 'Breiðamerkurjökull': 85}[n]; bank = ridge * np.exp(-((into + w * 1.25) / (w * .62)) ** 2) * (.65 + .5 * noise(X, Y, 120, 31)); h = np.where(~on & (sea < -60), h + np.maximum(bank, 0) * S(34, 120, r) * S(300, 900, up), h)
    ids = np.zeros(h.shape, np.uint8); rv = rivers(R)
    for i, (n, level, ring) in enumerate(lagoons(R)):
        far = S(60, 260, r); w = inside(X + far * (55 * noise(X, Y, 310, 51) + 22 * noise(X, Y, 90, 52)), Y + far * (55 * noise(X, Y, 310, 53) + 22 * noise(X, Y, 90, 54)), ring) & ~((r < 15.5) & ~((m > plan.BRIDGE[0] - 10) & (m < plan.BRIDGE[1] + 10))); w = w & (under <= 0); d = ndimage.distance_transform_edt(~w) * CELL; dw = ndimage.distance_transform_edt(w) * CELL; ids[w & ((sea < 0) | (i == 1))] = i + 1
        if i == 1: h = np.where(~w & (under <= 0) & (d < 900) & (Y > 1500), np.minimum(h, level + 2 + d * .10 + 6 * np.maximum(noise(X, Y, 210, 57), 0) * S(20, 200, d)), h)      # (a stub of a hill the glacier's bed had cut off)
        bank = level + .25 + d * .055 + np.maximum(d - 40, 0) * .12; near = (d < 110) & ~w & (under <= 0); h = np.where(near & (r > 12), np.minimum(h, np.maximum(bank, level + .25)), h); h = np.where(near & (d < 90), np.maximum(h, level + .2), h); h = np.where(w, level - np.where(i == 0, .55, .45) - np.minimum(dw * .09, 5 if i == 0 else .35), h)      # (the great lagoon's bed lies over the sea, or the sea shows through it)
    ids[sea > -2] = 0; h = np.where((sea >= -4) & (ids == 0) & (h < .5), np.minimum(h, floor), h)
    # rivers: a level floor of gravel, its banks falling to it; under the road only at the bridge
    for n, q in rv.items():
        L = Line(q); d, along, _, V = L.near(X, Y); half, z = V[..., 2], V[..., 3]; bed = z + .25 * noise(X, Y, 60, 41) + np.maximum(d - half * .8, 0) * .02; at = plan.RIVERS[n]['at']; free = np.abs(m - at) < half + 6; k = S(half + 46, half + 4, d) * np.where(free, 1, S(15, 42, r)); h = np.where((sea < -8) & (ids == 0), h + (np.minimum(bed, h) - h) * k + np.maximum(bed - h, 0) * k * .8, h)
    for m0, m1 in ((5540, 5590), (11480, 11520), (11690, 11720), (18636, 18800)): h = h + (road - .62 - h) * (S(m0 - 22, m0, m) * S(m1 + 22, m1, m) * S(40, 27, r) * (side > 0))      # (level gravel where cars stand)
    keep = S(17, 11.5, r) * (~((m > plan.BRIDGE[0] + 6) & (m < plan.BRIDGE[1] - 6))); 
    for n, q in plan.RIVERS.items(): keep = keep * ~(np.abs(m - q['at']) < q.get('gap', 23))
    a, b = plan.CAVE; keep = np.maximum(keep, S(29, 20, r) * (m > a - 40) * (m < b + 40))      # (room for the vault)
    h = h + (road - .5 - h) * keep; ids[(r < 13) & (keep > 0)] = 0
    return h, ids


def survey(X, Y):
    p = os.path.join(CACHE, 'jokulsarlon-survey.npy')
    if os.path.exists(p) and np.load(p, mmap_mode='r').shape == X.shape: return np.load(p).astype(float)
    import build_terrain_grid as B
    B.Z = 12; la, lo = unsqueeze(*ll(X, Y)); M = B.Mosaic(float(la.max()) + .02, float(lo.min()) - .02, float(la.min()) - .02, float(lo.max()) + .02); h = M.sample(la, lo); os.makedirs(CACHE, exist_ok=True); np.save(p, h.astype(np.float32)); return h


def near_land():
    import build_terrain_grid as B
    n, west = ll(W, N)[0], ll(W, N)[1]; so, ea = ll(E, SO); nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h = survey(X, Y); print('survey', h.min(), h.max()); h, ids = shape(X, Y, h)
    R = road_line(); pts = np.array([ll(x, y) for x, y in R.P[::2, :2]]); lakes = [{'id': i + 1, 'level': lv, 'areaHa': round(float((ids == i + 1).sum()) * CELL * CELL / 1e4, 1), 'name': nm} for i, (nm, lv, _) in enumerate(lagoons(R))]
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    B.finish('jokulsarlon', CFG, pts, '', Raw, h, n, west, so, ea, nx, ny, KY, KX, ids, lakes) if False else None
    try: B.finish('jokulsarlon', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, ids, lakes)
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h, ids


def far_land(half=42000, cell=400):
    from citylib import dem
    c = (-6200., -4700.); n = 2 * half // cell + 1; v = (np.arange(n) - (n - 1) / 2) * cell; X, Y = np.meshgrid(v + c[0], v[::-1] + c[1]); la, lo = unsqueeze(*ll(X, Y)); z = 10; NN = 2 ** z * 256; px = (lo + 180) / 360 * NN - .5; q = np.radians(la); py = (1 - np.log(np.tan(q) + 1 / np.cos(q)) / np.pi) / 2 * NN - .5; tiles = {}
    def g(i, j):
        o = np.zeros(i.shape)
        for k in set(zip((i // 256).ravel().tolist(), (j // 256).ravel().tolist())):
            if k not in tiles: tiles[k] = dem.tile_heights(z, *k)
            m = (i // 256 == k[0]) & (j // 256 == k[1]); o[m] = tiles[k][j[m] % 256, i[m] % 256]
        return o
    i, j = np.floor(px).astype(int), np.floor(py).astype(int); a, b = px - i, py - j; h = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
    C = coast_line(); cr, _, cs, _ = C.near(X, Y); sea = cr * cs > 0; near = (X > W) & (X < E) & (Y > SO) & (Y < N); h = np.where(near, shape(X, Y, h)[0], h); h = np.where(sea, 0, np.maximum(h, 1)); la0, lo0 = ll(*c)
    json.dump({'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/jokulsarlon/land.py: Öræfi beyond the route’s ground, through the same squeeze', 'attribution': 'Elevation: AWS Terrain Tiles (SRTM, NASA and others)', 'center': [round(float(la0), 6), round(float(lo0), 6)], 'n': n, 'cellM': cell, 'base': 0.0,
               'h': base64.b64encode(np.clip(np.round(h), 0, 32767).astype('<i2').tobytes()).decode(), 'snow': [800.0, 600.0]}, open(os.path.join(ROOT, 'routes/scenes/jokulsarlon-far.json'), 'w'), separators=(',', ':')); print('far land', n, h.min(), h.max())


def picture(X, Y, h, ids, box, path, s=.2):
    from PIL import Image, ImageDraw
    x0, x1, y0, y1 = box; a, b, c, d = int((x0 - W) / CELL), int((x1 - W) / CELL), int((N - y1) / CELL), int((N - y0) / CELL); H, I = h[c:d, a:b], ids[c:d, a:b]; gy, gx = np.gradient(H, CELL); sh = np.clip(.62 + (gx - gy) * 1.6, .05, 1.25); im = np.stack([sh * (95 + np.clip(H, 0, 1200) / 9), sh * (108 + np.clip(H, 0, 1200) / 10), sh * (95 + np.clip(H, 0, 1200) / 9)], -1)
    im[(H < 0) & (I == 0)] = (45, 75, 130); im[I > 0] = (70, 150, 190); im = Image.fromarray(im.clip(0, 255).astype('uint8')).resize((int((x1 - x0) * s), int((y1 - y0) * s))); g = ImageDraw.Draw(im); R = road_line(); p = lambda x, y: ((x - x0) * s, (y1 - y) * s); g.line([p(*q) for q in R.P[:, :2]], fill=(255, 60, 40), width=2)
    for k in range(0, len(R.P), 100): g.text(p(*R.P[k, :2]), str(k / 200), fill=(255, 255, 0))
    im.save(path)


if __name__ == '__main__':
    X, Y, h, ids = near_land()
    if '--near' not in sys.argv: far_land()
    if '--look' in sys.argv: o = sys.argv[sys.argv.index('--look') + 1]; picture(X, Y, h, ids, (-14000, 1500, -11500, 3000), o)
