#!/usr/bin/env python3
"""The land: the real heights through squeeze.py, cleaned of the survey's steps, then the fjords, the tarns, the waterfall's wall and its river of plan.py shaped into them. One run writes everything, from the survey each time:
routes/scenes/dynjandi-terrain.grid.bin.gz and routes/scenes/dynjandi-far.json.      python3 tools/dynjandi/land.py [--near] [--look out.png]      (network once: AWS Terrain Tiles, kept in tools/.cache)"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dynjandi import plan
from dynjandi.squeeze import unsqueeze, ll, KX, KY, ROOT
from jokulsarlon.land import Line, soft, inside, S, noise
W, E, SO, N = -11400., 12000., -22600., 10800.; CELL = 10.; CACHE = os.path.join(ROOT, 'tools/.cache')
CFG = {'coarseM': 40, 'fineM': 1100, 'fineCellM': 10, 'floorM': -45}
_b = math.radians(plan.FALL['bearing']); UX, UY = math.sin(_b), math.cos(_b); LX, LY = plan.FALL['lip']


def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])
def fall_uv(x, y): dx, dy = np.asarray(x) - LX, np.asarray(y) - LY; return dx * UX + dy * UY, dx * UY - dy * UX      # (metres on from the lip as the water runs, metres to its right)
def fall_xy(s, u): return LX + UX * s + UY * u, LY + UY * s - UX * u
def tarn_place(R, t): i = int(t[1] / 5); g = R.g[i]; return R.P[i, 0] + g[1] * t[3] * t[2], R.P[i, 1] - g[0] * t[3] * t[2], g, float(R.P[i, 2]) - t[6]


def survey(X, Y):
    p = os.path.join(CACHE, 'dynjandi-survey.npy')
    if os.path.exists(p) and np.load(p, mmap_mode='r').shape == X.shape: return np.load(p).astype(float)
    import build_terrain_grid as B
    B.Z = 12; la, lo = unsqueeze(*ll(X, Y)); M = B.Mosaic(float(la.max()) + .02, float(lo.min()) - .02, float(la.min()) - .02, float(lo.max()) + .02); h = M.sample(la, lo); os.makedirs(CACHE, exist_ok=True); np.save(p, h.astype(np.float32)); return h


# where the survey was mended with other heights (steps of 10 to 60 m along a ragged edge): x0, x1, y0, y1; filled again from the land round them
PATCHES = [(-60, 130, 720, 1160), (280, 480, 610, 1000), (-50, 262, 30, 545), (350, 550, 85, 315), (-790, -600, 1180, 1460), (-640, -380, 1130, 1400), (-420, -190, 1080, 1380), (-230, -55, 930, 1330), (-1160, -600, 1900, 2220)]


def clean(h):
    X, Y = np.arange(h.shape[1]) * CELL + W, N - np.arange(h.shape[0]) * CELL; m = np.zeros(h.shape, bool)
    for x0, x1, y0, y1 in PATCHES: m[np.ix_((Y > y0) & (Y < y1), (X > x0) & (X < x1))] = True
    b = np.ix_((Y > -100) & (Y < 2400), (X > -1300) & (X < 700)); q, k = h[b], m[b]; f = ndimage.distance_transform_edt(k, return_distances=False, return_indices=True); q = np.where(k, q[tuple(f)], q)
    for s in (12, 6, 3) + (1.2,) * 160: q = np.where(k, ndimage.gaussian_filter(q, s), q)
    z = S(9, 2, ndimage.distance_transform_edt(~k)); q = q + (ndimage.gaussian_filter(q, 4) - q) * z; h[b] = q; low = ndimage.grey_closing(ndimage.grey_opening(h, size=9), size=9); return np.where(np.abs(h - low) > 22, low, h)


def shape(X, Y, h):
    """the squeezed survey → the ride's land, and the lake each cell lies in"""
    h = np.maximum(clean(h.copy()), 1.); sea = np.full(h.shape, -1e4)
    for ring in plan.FJORDS.values():
        q = np.array(ring, float); c = Line(np.r_[q, q[:1]]); w = 26 * noise(X, Y, 300, 21) + 9 * noise(X, Y, 90, 22); sub = 4; d = c.near(X[::sub, ::sub], Y[::sub, ::sub])[0] * np.where(inside(X[::sub, ::sub], Y[::sub, ::sub], ring), 1, -1); j, i = np.indices(h.shape); sea = np.maximum(sea, ndimage.map_coordinates(d, [j / sub, i / sub], order=1, mode='nearest') + w)
    h = np.where(sea > 0, -(1. + np.minimum(sea * .06, 30)), np.maximum(np.minimum(h, 1.2 - np.minimum(sea, 0) * .9 + np.maximum(-sea - 120, 0) * 2), .9 - np.minimum(sea, 0) * .01))
    # the wall of the waterfall comes 150 m nearer, the whole of it, and the meadows below give way
    u, v = fall_uv(X, Y); u = u + 75; hi = S(430, 215, u) * S(-700, -350, u) * S(900, 420, np.abs(v)); d = 150 * hi; jj, ii = (N - (Y - UY * d)) / CELL, (X - UX * d - W) / CELL; b = (np.abs(X - LX) < 1500) & (np.abs(Y - LY) < 1500); g = h.copy(); g[b] = ndimage.map_coordinates(ndimage.gaussian_filter(h, .8), [jj[b], ii[b]], order=1); h = np.where(b & (sea < -20), g, h)
    c, d = np.abs(X[0]) < 5200, (Y[:, 0] > -15600) & (Y[:, 0] < 3600); b = np.ix_(d, c); ids = np.zeros(h.shape, np.uint8); out = h; out[b], ids[b] = _shape(X[b], Y[b], h[b], sea[b]); return out, ids


def _shape(X, Y, h, sea):
    R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]; km = m / 1000; land = sea < -14
    heath = S(8.8, 10.4, km) * S(19.2, 18.2, km); h = h + (ndimage.gaussian_filter(h, 4) - h) * heath * .8 * S(900, 500, r)      # (drawn together, its small steps would stand too steep)
    # its relief about the road is lowered with it, and it never falls or rises sheer beside the road
    h = h + (road - h) * heath * .30 * S(620, 240, r)
    # stony ground is never smooth: low swells and hummocks, on the heath most
    bump = np.interp(km, [0, 1.2, 4.5, 6, 9, 12, 15, 18, 19, 21, 22.5], [.2, .4, .5, 1., 1., 1.1, 1.2, 1., .5, .5, .3]); hump = 3.4 * np.maximum(0, noise(X, Y, 120, 1) + .1) ** 1.2 + 1.5 * noise(X, Y, 46, 2) + 2.6 * noise(X, Y, 300, 3); h = h + hump * bump * S(16, 70, r) * S(2600, 1400, r) * land
    up = np.interp(km, [0, 1, 5, 9, 10.5, 18, 19, 22.5], [.45, .6, .5, .32, .26, .26, .5, .34]); dn = np.interp(km, [0, 1, 5, 9, 10.5, 18.5, 19.2, 20.5, 22.5], [.12, .5, .40, .28, .24, .30, .5, .42, .10])
    o = np.maximum(r - 9, 0); lo, top = road - .5 - dn * o - np.maximum(o - 200, 0) * .8, road - .45 + up * o + np.maximum(o - 90, 0) * .6
    # a road half way up a long side, not on a dam: on its right the slope goes on upwards for a while (the climb out of the dip, the way down from the second summit)
    kept = np.maximum(S(12.3, 12.7, km) * S(14.0, 13.7, km), S(14.75, 15.1, km) * S(17.3, 16.9, km)) * (side > 0); lift = road - .5 + .075 * np.minimum(o, 170) + .5 * hump * S(12, 60, r) - .34 * np.maximum(o - 170, 0); lo = np.maximum(lo, lo + (lift - lo) * kept); top = np.maximum(top, lo + .5)
    h = np.where(land, np.clip(h, lo, top), h)
    for m0, sd, lat, rad, *dz in plan.SEATS:      # (level ground for a house, a fold, a cairn)
        i = int(m0 / 5); g = R.g[i]; x, y = R.P[i, 0] + g[1] * lat * sd, R.P[i, 1] - g[0] * lat * sd; d = np.hypot(X - x, Y - y); z = float(R.P[i, 2]) + float(np.clip(h[np.unravel_index(d.argmin(), d.shape)] - R.P[i, 2], -.12 * lat, .10 * lat)) if not dz else float(R.P[i, 2]) + dz[0]; h = h + (z - h) * S(rad + 16, rad, d) * S(10, 17, r)
    for m0, sd, foot, half in [(*q[:3], plan.NICHES[q[0]]) for q in plan.CASCADES if q[0] in plan.NICHES]:      # (the niches of the small falls: a level floor by the road, a sheer back, sides that close in)
        i = int(m0 / 5); g = R.g[i]; dx, dy = X - R.P[i, 0], Y - R.P[i, 1]; a = dx * g[0] + dy * g[1]; b = (dx * g[1] - dy * g[0]) * sd; f = float(R.P[i, 2]) - .4 + .03 * np.maximum(b - 12, 0) + 3.2 * np.maximum(b - foot, 0) + 1.5 * np.maximum(np.abs(a) - half * S(foot + 30, foot - 10, b) - 3 * noise(X, Y, 40, 91), 0); h = np.where((b > 9) & (b < foot + 60) & (np.abs(a) < half + 60), np.minimum(h, f), h)
    h = np.where(land | (r > 30), h, h + (road - .5 - h) * S(30, 14, r))
    # the last bends: no bank beside the road on the side of the fall
    fu, fv = fall_uv(X, Y); tail = S(20150, 20350, m) * (side < 0) * S(420, 260, r); h = h + (np.minimum(h, np.maximum(road - .9, 0) + .09 * np.maximum(r - 12, 0) + .22 * np.maximum(r - 120, 0)) - h) * tail
    # the waterfall's own bed: the wall opens round it, wider at the foot, and its floor lies under the water
    L = np.array([(-60, 219, 14), (-14, 215, 24)] + [tuple(q) for q in plan.LINE] + [(100, 50.2, 60), (126, 49.5, 34)], float); f = np.interp(fu, L[:, 0], L[:, 1]); w = np.interp(fu, L[:, 0], L[:, 2]); off = np.maximum(np.abs(fv) - w - 6, 0); bed = f - 6.5 - 2 * S(0, 90, fu) + off * (1.15 + .5 * noise(X, Y, 70, 41)) + 7 * S(8, 40, off) * noise(X, Y, 48, 42)
    zone = S(-130, -70, fu) * S(165, 118, fu) * S(190, 120, off); h = h + (np.minimum(h, bed) - h) * zone; low = (fu > -40) & (fu < 100) & (off < 60); h = np.where(low, np.maximum(h, bed - 9), h)
    cheek = S(-160, -40, fu) * S(24, 4, fu) * S(300, 200, np.abs(fv)); h = np.where(cheek > 0, h + (np.maximum(h, 214 + .10 * np.abs(fv) + 4 * noise(X, Y, 80, 43) + np.minimum(off * .5, 9) - np.where(np.abs(fv) < w + 5, 7, 0)) - h) * cheek * (np.abs(fv) > w - 2), h)
    low = 54 + .45 * np.maximum(np.abs(fv + 0) - 125, 0) + .5 * np.maximum(-fv - 60, 0); h = h + (np.minimum(h, low) - h) * S(92, 120, fu) * S(430, 330, fu) * S(420, 330, fv) * (fv > -200)      # (the toe of the wall does not stand before the waterfall's foot)
    rim = S(-90, -50, fu) * S(40, 22, fu) * S(230, 150, np.abs(fv)); h = h + (np.minimum(h, 217 + .05 * np.abs(fv) + 2 * noise(X, Y, 60, 44)) - h) * rim      # (no horn beside the lip)
    # the river: a bed a little under its water, banks of turf and stone
    Q = plan.RIVER; pts = []; 
    for a, c in zip(Q, Q[1:]): n = max(1, int(math.hypot(c[0] - a[0], c[1] - a[1]) / 4)); pts += [tuple(p + (q - p) * k / n for p, q in zip(a, c)) for k in range(n)]
    T = Line(np.array(pts + [Q[-1]])); d, along, _, V = T.near(X, Y); z, half = V[..., 3], V[..., 2]; o = np.maximum(d - half, 0); fin = (Y > np.interp(X, T.P[::-1, 0], T.P[::-1, 1])) & (fu > 150); bed = z - 1.6 * S(3, -5, d - half) + np.where(fin, .5 * S(0, 5, o) + .045 * o + .25 * np.maximum(o - 110, 0), np.minimum(o * .22, 40)); far = np.where(fin, S(190, 120, o), S(60, 26, o)); on = far * (fu > 88); h = h + (np.minimum(h, bed) - h) * on; h = np.where((o < 14) & (fu > 88) & (sea < -4), np.maximum(h, z - 1.7), h)
    ids = np.zeros(h.shape, np.uint8)
    for i, t in enumerate(plan.TARNS):
        x, y, g, level = tarn_place(R, t); dx, dy = X - x, Y - y; a, c = dx * g[0] + dy * g[1], dx * g[1] - dy * g[0]; q = np.hypot(a / t[4], c / t[5]) + .16 * noise(X, Y, 90, 50 + i) + .08 * noise(X, Y, 34, 60 + i); wet = (q < 1) & (r > 15.5) & (ids == 0); near = np.hypot(a, c) < t[4] + 430
        o = ndimage.distance_transform_edt(~wet) * CELL; dw = ndimage.distance_transform_edt(wet) * CELL; bank = level + .35 + o * .05 + np.maximum(o - 50, 0) * .16; k = near & (o < 170) & ~wet; h = np.where(k & (r > 12) & (ids == 0), np.minimum(h, np.maximum(bank, level + .3)), h); keep = near & ~wet & (ids == 0) & (o < 420) & (r > 12); h = np.where(keep, np.maximum(h, level + .35 + .03 * np.minimum(o, 90) - .22 * np.maximum(o - 90, 0)), h)
        h = np.where(wet, level - .5 - np.minimum(dw * .09, 4), h); ids[wet] = i + 1
    h = h + (road - .5 - h) * S(17, 11.5, r); return h, ids


def near_land():
    import build_terrain_grid as B
    nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h, ids = shape(X, Y, survey(X, Y)); R = road_line(); n, west = ll(W, N); so, ea = ll(E, SO)
    pts = np.array([ll(x, y) for x, y in R.P[::2, :2]]); lakes = [{'id': i + 1, 'level': round(tarn_place(R, t)[3], 2), 'areaHa': round(float((ids == i + 1).sum()) * CELL * CELL / 1e4, 1), 'name': t[0]} for i, t in enumerate(plan.TARNS)]
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('dynjandi', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, ids, lakes)
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h, ids


def far_land(half=45000, cell=400):
    from citylib import dem
    c = (0., -6000.); n = 2 * half // cell + 1; v = (np.arange(n) - (n - 1) / 2) * cell; X, Y = np.meshgrid(v + c[0], v[::-1] + c[1]); la, lo = unsqueeze(*ll(X, Y)); z = 10; NN = 2 ** z * 256; px = (lo + 180) / 360 * NN - .5; q = np.radians(la); py = (1 - np.log(np.tan(q) + 1 / np.cos(q)) / np.pi) / 2 * NN - .5; tiles = {}
    def g(i, j):
        o = np.zeros(i.shape)
        for k in set(zip((i // 256).ravel().tolist(), (j // 256).ravel().tolist())):
            if k not in tiles: tiles[k] = dem.tile_heights(z, *k)
            m = (i // 256 == k[0]) & (j // 256 == k[1]); o[m] = tiles[k][j[m] % 256, i[m] % 256]
        return o
    i, j = np.floor(px).astype(int), np.floor(py).astype(int); a, b = px - i, py - j; h = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
    nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; Xn, Yn = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); hn, _ = shape(Xn, Yn, survey(Xn, Yn)); near = (X > W) & (X < E) & (Y > SO) & (Y < N); h = np.where(near, ndimage.map_coordinates(ndimage.gaussian_filter(hn, 8), [(N - Y) / CELL, (X - W) / CELL], order=1, mode='nearest'), h); h = np.where(h < .5, 0, h); la0, lo0 = ll(*c)
    json.dump({'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/dynjandi/land.py: the Westfjords beyond the route’s ground, through the same squeeze', 'attribution': 'Elevation: AWS Terrain Tiles (SRTM, NASA and others)', 'center': [round(float(la0), 6), round(float(lo0), 6)], 'n': n, 'cellM': cell, 'base': 0.0,
               'h': base64.b64encode(np.clip(np.round(h), 0, 32767).astype('<i2').tobytes()).decode(), 'snow': [560.0, 430.0]}, open(os.path.join(ROOT, 'routes/scenes/dynjandi-far.json'), 'w'), separators=(',', ':')); print('far land', n, h.min(), h.max())


if __name__ == '__main__':
    X, Y, h, ids = near_land(); np.save(os.path.join(CACHE, 'dynjandi-land.npy'), h.astype(np.float32))
    if '--near' not in sys.argv: far_land()
