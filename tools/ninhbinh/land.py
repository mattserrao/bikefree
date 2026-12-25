#!/usr/bin/env python3
"""The land of the redrawn loop, made whole from plan.py (no survey is read: the plain is two metres over the sea): level fields, the lakes' and rivers' beds, the dragon's ridge laid under its road, limestone hills round the horizon.
Writes routes/scenes/ninhbinh-terrain.grid.bin.gz and routes/scenes/ninhbinh-far.json.      python3 tools/ninhbinh/land.py [picture.png]"""
import base64, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ninhbinh import plan, towers
from ninhbinh.plan import KX, KY, ROOT, ll
from paine.ground import noise
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
CELL = 5.; W, E, SO, N = -8200., 4600., -3900., 11300.
CFG = {'coarseM': 40, 'fineM': 900, 'fineCellM': 5, 'floorM': -20}
PLAIN = 1.75


def raster(geom, x0, y1, nx, ny, cell=CELL):
    """how much of each cell's surroundings a shape covers"""
    k = 2; im = Image.new('L', (nx * k, ny * k), 0); d = ImageDraw.Draw(im); at = lambda P: [((x - x0) / cell * k + .5, (y1 - y) / cell * k + .5) for x, y in P]
    for g in getattr(geom, 'geoms', [geom]):
        if g.geom_type != 'Polygon' or g.is_empty: continue
        d.polygon(at(g.exterior.coords), fill=255); [d.polygon(at(h.coords), fill=0) for h in g.interiors]
    return np.asarray(im.resize((nx, ny), Image.BOX), float) / 255


_T = cKDTree(plan.L); _Z = plan.height(plan.S)
def road(x, y):
    """metres from the road, metres along it, side (+ right), the road's height there"""
    q = np.c_[np.ravel(x), np.ravel(y)]; r, i = _T.query(q, workers=-1); v = q - plan.L[i]; u = plan._u[i]; sh = np.shape(x); return r.reshape(sh), plan.S[i].reshape(sh), np.where(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0] > 0, -1, 1).reshape(sh), _Z[i].reshape(sh)


# the ridge: its spine [x, y, height]
SPINE = [(1010, 4060, 12), (1060, 3860, 46), (1050, 3700, 88), (1090, 3520, 104), (1130, 3300, 112), (1165, 3120, 116), (1185, 2960, 119), (1212, 2800, 122), (1222, 2660, 116), (1230, 2520, 100), (1220, 2360, 76), (1170, 2220, 46), (1100, 2080, 18)]
def ridge_field():
    P, Z = [], []; a, b = plan.FOOT - 60, plan.DOWN + 30
    for m in np.arange(a, b, 26.): P.append(plan.at(m)); Z.append(float(plan.height(m)))
    s = np.array(SPINE, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(s[:, :2], axis=0).T))]
    for q in np.arange(0, d[-1], 45.): P.append((np.interp(q, d, s[:, 0]), np.interp(q, d, s[:, 1]))); Z.append(np.interp(q, d, s[:, 2]))
    for x, y in [(1420 + 60 * math.sin(k), 1900 + 150 * k) for k in range(16)] + [(480, 3900 - 160 * k) for k in range(6)] + [(560, 2900), (640, 2700), (700, 2500), (660, 2300), (520, 2240), (900, 1900), (1150, 1850), (1300, 4100), (900, 4200), (640, 4150)] + [(220, y) for y in range(1900, 4300, 200)] + [(1700, y) for y in range(1700, 4400, 200)]: P.append((x, y)); Z.append(PLAIN)
    return RBFInterpolator(np.array(P, float), np.array(Z, float), kernel='linear', smoothing=.0)


def shape(X, Y):
    r, m, side, z = road(X, Y); h = PLAIN + .16 * noise(X, Y, 140, 1) + .10 * noise(X, Y, 43, 2); dx = CELL if X.shape[1] > 1 and abs(X[0, 1] - X[0, 0] - CELL) < 1e-6 else abs(X[0, 1] - X[0, 0]); nx, ny = X.shape[1], X.shape[0]; x0, y1 = X[0, 0], Y[0, 0]
    # hills round the horizon, steep and close together, none nearer than a kilometre and a half
    far = S(1500, 2600, r); k = noise(X, Y, 620, 11) * .6 + noise(X, Y, 270, 12) * .5; hump = S(.02, .30, k) * (70 + 150 * S(1700, 4200, r)) * (.75 + .5 * noise(X, Y, 900, 13)) + 16 * noise(X, Y, 90, 14) * S(.05, .3, k); h = h + far * np.maximum(hump, 0)
    # the dragon's ridge
    b = (X > 200) & (X < 1720) & (Y > 1640) & (Y < 4340)
    if b.any():
        F = ridge_field(); st = max(1, round(15 / dx)); J, I = np.where(b); j0, j1, i0, i1 = J.min(), J.max() + 1, I.min(), I.max() + 1; xs, ys = X[0, i0:i1], Y[j0:j1, 0]; gx, gy = np.meshgrid(np.r_[xs[::st], xs[-1]], np.r_[ys[::st], ys[-1]]); q = F(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
        jj, ii = np.meshgrid(np.arange(len(ys)) / st, np.arange(len(xs)) / st, indexing='ij'); q = ndimage.gaussian_filter(ndimage.map_coordinates(q, [np.minimum(jj, q.shape[0] - 1), np.minimum(ii, q.shape[1] - 1)], order=1), 3 * CELL / dx)
        x, y, rr, mm, sd, zz = (v[j0:j1, i0:i1] for v in (X, Y, r, m, side, z)); up = np.maximum(q - PLAIN, 0); q = PLAIN + up * (1 + .13 * noise(x, y, 120, 21) * S(14, 60, rr)) + (4.5 * noise(x, y, 58, 22) + 2.2 * noise(x, y, 24, 23)) * S(14, 46, rr) * S(6, 40, up)
        crest = S(plan.CREST[0] - 120, plan.CREST[0] - 40, mm) * S(plan.CREST[1] + 60, plan.CREST[1] - 10, mm) * (sd > 0); crest = crest + (ndimage.gaussian_filter(crest, 75 / dx) - crest) * S(10, 70, rr) * (sd > 0); q = np.where(crest > 0, q + (np.minimum(q, zz - .7 - .85 * np.maximum(rr - 9, 0)) - q) * crest, q)      # (the land falls away on the valley's side)
        edge = S(200, 300, x) * S(1720, 1620, x) * S(1640, 1740, y) * S(4340, 4240, y); h[j0:j1, i0:i1] += (np.maximum(q, h[j0:j1, i0:i1]) - h[j0:j1, i0:i1]) * edge
    # water
    ids = np.zeros(h.shape, np.uint8)
    for n, (name, g) in enumerate(plan.water()):
        w = raster(g, x0, y1, nx, ny, dx); on = w > .5; ids[on] = n + 1; d = ndimage.distance_transform_edt(~on) * dx; di = ndimage.distance_transform_edt(on) * dx; bank = plan.WATER + .42 + np.maximum(d - 4, 0) * .10; near = (d < 22) & ~on & (h < 8); h = np.where(near, np.minimum(h, bank), h); h = np.where((d < 5) & ~on & (r > 6), np.maximum(h, plan.WATER + .30), h); h = np.where(on, plan.WATER - .9 - np.minimum(di * .22, 2.2), h)
    # the towers' feet: a rim of rubble that comes out of the water, so that none seems to hang in it
    # under the road: its own bank, level for a cart's width; under a bridge the water runs on
    wet = np.zeros(h.shape, bool)
    for a, b_ in plan.UNDER: wet |= (m > a) & (m < b_)
    keep = S(12.5, 6.0, r) * ~wet; h = h + (z - .42 - h) * keep; mid = (m > plan.FOOT - 40) & (m < plan.DOWN + 40); k2 = S(24, 9, r) * mid; h = h + (z - .45 - .02 * r - h) * k2; ids[(r < 6) & ~wet] = 0
    a, b_ = plan.CAVE; inn = (m > a - 2) & (m < b_ + 2); h = np.where(inn & (r < 250), np.where((side < 0) & (r > 6.8), np.where(r < 26, -1.2, 1.7), np.where(r < 9, z - .42, 1.7)), h); ids[inn & (r < 250)] = 0      # (the cave: its floor and its river's bed; the mountain over it is a model, js/engine/karst-cave.js)
    # the finish and the landing's quay, Hoa Lư's court, lie level with the road
    for a0, b0, sd, wide in plan.LEVEL: k3 = S(a0 - 14, a0, m) * S(b0 + 14, b0, m) * S(wide + 8, wide, r) * (side == sd) * (ids == 0); h = h + (z - .42 - h) * k3
    return h, ids


def near_land():
    import build_terrain_grid as B
    nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h, ids = shape(X, Y); n, west = (float(v) for v in ll(W, N)); so, ea = (float(v) for v in ll(E, SO)); pts = np.array([[float(v) for v in ll(*p)] for p in plan.L[::5]])
    lakes = [{'id': i + 1, 'level': plan.WATER, 'areaHa': round(float((ids == i + 1).sum()) * CELL * CELL / 1e4, 1), 'name': nm} for i, (nm, _) in enumerate(plan.ZONES)]
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('ninhbinh', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, n, west, so, ea, nx, ny, KY, KX, ids, lakes)
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h, ids


def far_land(half=26000, cell=260):
    c = (-1500., 3700.); n = 2 * half // cell + 1; v = (np.arange(n) - (n - 1) / 2) * cell; X, Y = np.meshgrid(v + c[0], v[::-1] + c[1]); r = road(X, Y)[0]; k = noise(X, Y, 1500, 31) * .6 + noise(X, Y, 640, 32) * .55; h = PLAIN + S(.0, .34, k) * S(2500, 6500, r) * (150 + 260 * S(5000, 16000, r)) * (.8 + .5 * noise(X, Y, 2600, 33)) + 60 * np.maximum(noise(X, Y, 520, 34), 0) * S(4000, 9000, r); h = np.maximum(h, 1)
    la0, lo0 = (float(q) for q in ll(*c)); json.dump({'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/ninhbinh/land.py: invented limestone hills round the plain', 'attribution': 'Invented', 'center': [round(la0, 6), round(lo0, 6)], 'n': n, 'cellM': cell, 'base': 0.0, 'h': base64.b64encode(np.clip(np.round(h), 0, 32767).astype('<i2').tobytes()).decode(), 'snow': [9000.0, 600.0]}, open(os.path.join(ROOT, 'routes/scenes/ninhbinh-far.json'), 'w'), separators=(',', ':')); print('far land', n, h.min(), h.max())


def picture(X, Y, h, ids, path, box=(-4700, 1900, -600, 8300), s=.2):
    x0, x1, y0, y1 = box; a, b, c, d = int((x0 - W) / CELL), int((x1 - W) / CELL), int((N - y1) / CELL), int((N - y0) / CELL); H, I = h[c:d, a:b], ids[c:d, a:b]; gy, gx = np.gradient(H, CELL); sh = np.clip(.62 + (gx - gy) * 1.2, .05, 1.25); im = np.stack([sh * (120 + np.clip(H, 0, 130) * .8), sh * (140 + np.clip(H, 0, 130) * .5), sh * 90], -1); im[I > 0] = (70, 150, 190); im = Image.fromarray(im.clip(0, 255).astype('uint8')).resize((int((x1 - x0) * s), int((y1 - y0) * s))); g = ImageDraw.Draw(im); p = lambda q: ((q[0] - x0) * s, (y1 - q[1]) * s); g.line([p(q) for q in plan.L], fill=(255, 60, 40), width=1); im.save(path)


if __name__ == '__main__':
    X, Y, h, ids = near_land(); far_land()
    if len(sys.argv) > 1: picture(X, Y, h, ids, sys.argv[1]); picture(X, Y, h, ids, sys.argv[1].replace('.', '_ridge.'), (200, 1800, 1700, 4300), .5)
