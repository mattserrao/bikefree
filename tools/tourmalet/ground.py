#!/usr/bin/env python3
"""Shapes the land, each time from main's own files: the Pic du Midi stood nearer, the ridges before it let down, the bank at the pass cut open towards it; the Bastan's beds; level ground for the streets, the lift, the flock and the pass; the falling side of the upper legs cut back to their walls' feet; no trees above Super-Barèges.
  python3 tools/tourmalet/ground.py      → the grid, the far land, the places file (its cover); then tools/tourmalet/kit.py pic, tools/newfive_scenes.py tourmalet and tools/drop_houses.py tourmalet"""
import base64, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tourmalet import way, plan, peak
from citylib.grid_edit import Grid
from scipy import ndimage
from scipy.spatial import cKDTree
RAW = '30cafd62b'      # main before the treatment: the raw land
ROOT = way.ROOT; NOTE = 'tools/tourmalet/ground.py'; K, KX = way.K, way.KX; GRID, PLACES, FAR = (f'routes/scenes/tourmalet-{n}' for n in ('terrain.grid.bin.gz', 'places.bin.gz', 'far.json'))
raw = lambda p: subprocess.check_output(['git', '-C', ROOT, 'show', f'{RAW}:{p}'])
if __name__ == '__main__': open(os.path.join(ROOT, GRID), 'wb').write(raw(GRID)); json.dump({k: np.round(v, 2).tolist() for k, v in plan.measure().items()}, open(os.path.join(way.HERE, 'water.json'), 'w'), separators=(',', ':'), ensure_ascii=False); plan.waters.cache_clear()
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
UPHILL = np.array([way.side_up(m) for m in np.arange(len(way.A)) * way.STEP]); T = cKDTree(way.XY); SEAT = (np.arange(len(way.A)) * way.STEP, way.A[:, 2] - .14); PX, PY = plan.PIC; OLD = plan.xy(42.9366, .1420)
# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = [(plan.CHAPEL - 9, plan.CHAPEL + 9, 25, 50, .12, 26), (4, 500, -30, 30, -.16, 30), (900, 960, 5, 40, -.3, 20), (2180, 2245, 3, 16, -.25, 10), (plan.FORGE - 14, plan.FORGE + 32, 3, 24, -.2, 16), (6900, 7490, -30, 28, -.16, 30), (plan.SKI[0], plan.SKI[1], -38, -3, -.12, 22), (13140, 13190, -20, -3, -.12, 12), (plan.FLOCK - 60, plan.FLOCK + 60, -24, 22, -.3, 30), (17395, 17470, -16, -3, -.12, 10), (18585, 18745, -44, 26, -.12, 34)]


for _m, _l in plan.HUTS: _s, _l = plan.hut(_m, _l); PADS.append((_m - 6, _m + 6, *((-_l - 7, -_l + 3) if _s == 'left' else (_l - 3, _l + 7)), .5 if plan.hut(_m, 1)[0] == _s else -.4, 9))


def near(x, y):
    d, i = T.query(np.c_[x.ravel(), y.ravel()], workers=-1); r = way.A[i]; v = np.c_[x.ravel(), y.ravel()] - way.XY[i]; side = v[:, 0] * r[:, 3] - v[:, 1] * r[:, 4]; q = lambda a: a.reshape(x.shape); return q(d), q(i * way.STEP), q(side), q(r[:, 2])


def _soft():
    X, Y, H, _ = peak.heights(); return ndimage.gaussian_filter(H, 4) - 34 - 40 * S(.7, 1.4, ndimage.gaussian_filter(np.hypot(*np.gradient(H, peak.CELL)), 3))
SOFT = _soft()
# eyes: metre, the land before the Pic no higher than so many degrees over them, how wide to each side, from how far off
EYES = [(8750, 11.0, 7, 900), (15700, 9.5, 24, 500), (16100, 9.5, 24, 480), (16430, 10., 26, 420), (18450, 6., 34, 60), (18640, 5., 36, 40), (18735, 4., 40, 22)]
def mountain(h, x, y):
    h = h - np.maximum(0, h - 2560) * .80 * S(3000, 1500, np.hypot(x - OLD[0], y - OLD[1]))      # (the survey's own Pic: a shoulder of the new one)
    for m0, deg, half, r0 in EYES:
        e = plan.xy(*way.at(m0)); dx, dy = x - e[0], y - e[1]; r = np.hypot(dx, dy); b = np.degrees(np.arctan2(dx, dy)); c = math.degrees(math.atan2(PX - e[0], PY - e[1])); far = math.hypot(PX - e[0], PY - e[1]); w = S(half, half * .55, np.abs((b - c + 180) % 360 - 180)) * S(r0, r0 * 2.2, r) * S(far - 250, far - 700, r); h = h - np.maximum(0, h - (way.h(m0) + 1 + r * math.tan(math.radians(deg)))) * w * .92
    q = ndimage.map_coordinates(SOFT, [(y - PY - peak.BOX[2]) / peak.CELL, (x - PX - peak.BOX[0]) / peak.CELL], order=1, cval=-1e9); return np.maximum(h, q)


W = [(cKDTree(q[:, :2]), q) for q in plan.waters().values()]
def streams(h, x, y, r):
    p = np.c_[x.ravel(), y.ravel()]
    for t, q in W:
        d, i = t.query(p, workers=-1); d, half, z = d.reshape(h.shape), q[i, 2].reshape(h.shape), q[i, 3].reshape(h.shape); cut = z - .5 + np.maximum(0, d - half - .8) * .42; k = S(44, 28, d) * S(4.5, 9, r); h = h + (np.minimum(h, cut) - h) * k
        low = z - .6; k = S(half + 9, half + 1, d) * S(6, 11, r); h = np.maximum(h, h + (low - h) * k * (h < low))      # (and never a hole beside the water)
    return h


_f = np.array([S(.2, -2.0, min(way.beside(m, 14), way.beside(m, -14))) if m > 14200 else 1. for m in np.arange(len(way.A)) * way.STEP]); FALLS = ndimage.uniform_filter1d(ndimage.minimum_filter1d(_f, 7), 7)      # (0 where the land rises on both sides: no ditch is dug there)
DEEP = lambda m: np.interp(m, SEAT[0], FALLS) * sum((7.4 + 1.6 * np.sin(m / 170.)) * S(a - 20, a + 50, m) * (1 - S(b - 70, b, m)) for a, b in plan.TERRACES)
def terraces(h, x, y, r, m, road):
    """the falling side of every leg cut back to its wall's foot, never lower than the leg below's own bank (as tools/transfagarasan/ground.py)"""
    out = h.copy(); near_ = (r < 32) & (m > 14200); p = np.c_[x[near_], y[near_]]
    if not len(p): return out
    d, i = T.query(p, k=48, distance_upper_bound=30, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); A = way.A[i]; v = p[:, None] - way.XY[i]; right = v[..., 0] * A[..., 3] - v[..., 1] * A[..., 4]; deep = DEEP(i * way.STEP); fall = (right * UPHILL[i] < 0) & ok & (np.abs(right) > d * .82) & (deep > .5)
    want = np.where(fall, A[..., 2] - deep - .35 * np.maximum(0, d - 8), 1e9); k = S(.4, 3.6, d) * S(30, 19, d); g = h[near_]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[near_] + .10 * np.maximum(0, r[near_] - 7); own = np.take_along_axis(fall, np.zeros((len(p), 1), int), 1)[:, 0]
    out[near_] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return out


def pads(h, x, y, r, m):
    for a, b, r0, r1, up, slope in PADS:
        P = np.arange(a - 40, b + 41, 4.); Q = np.array([way.row(np.clip(s, 0, way.END)) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; box = (x > X[:, 0].min() - 90) & (x < X[:, 0].max() + 90) & (y > X[:, 1].min() - 90) & (y < X[:, 1].max() + 90)
        if not box.any(): continue
        f = np.c_[x[box], y[box]]; i = cKDTree(X).query(f, workers=-1)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]; off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - P[i], P[i] - b), 0))
        k = S(slope, 0, off) * np.where((m[box] < a - 6) | (m[box] > b + 6), S(20, 30, r[box]), 1); h = h.copy(); h[box] = h[box] * (1 - k) + (Q[i, 2] + up) * k
    return h


def castle(h, x, y):      # Sainte-Marie's hill: a round grassy knoll, level on top
    cx, cy, top = plan.CASTLE; d = np.hypot(x - cx, y - cy); return np.maximum(h, np.where(d < 190, top + .4 - .62 * np.maximum(0, d - 21) - .0012 * np.maximum(0, d - 21) ** 2 * 0, -1e9)) + 0.


def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K; h = np.asarray(h, float)
    r, m, side, road = near(x, y); g = mountain(h, x, y); h = h + (g - h) * S(8, 22, r)
    if r.min() < 200:
        up = np.sign(side) == np.sign(UPHILL[np.clip((m / way.STEP).astype(int), 0, len(UPHILL) - 1)]); cap = road + .8 + .34 * np.maximum(0, r - 7); k = S(90, 45, r) * up * ((m > 1000) & (m < 10900)); h = h + (np.minimum(h, cap) - h) * k * .8      # (no sheer banks in the gorge: grass runs up from the verge)
        k = castle(h, x, y); h = h + (k - h) * S(12, 40, r); h = pads(h, x, y, r, m); h = streams(h, x, y, r); h = h + (np.interp(m, *SEAT) - h) * S(15.5, 9.0, r); h = terraces(h, x, y, r, m, road)
    return h


def cover():
    """village plots and ploughed earth to grass; nothing that needs a tree above Super-Barèges; bare rock where it is steep up there"""
    from far_cover import read, write
    p = os.path.join(ROOT, PLACES); open(p, 'wb').write(raw(PLACES)); magic, H, body = read(p); L = H['landcover']; a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); a[np.isin(a, (5, 10, 12))] = 4; J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']
    H_ = np.vectorize(way.ground)(la[::3, ::3], lo[::3, ::3]).repeat(3, 0).repeat(3, 1)[:a.shape[0], :a.shape[1]]; x = (lo - way.LO0) * KX; a[((H_ > 1520) | (x > plan.xy(*way.at(11080))[0])) & np.isin(a, (1, 2, 3))] = 4; a[(H_ > 1240) & np.isin(a, (1, 3))] = 2; m = plan.SKI[0] + 66; s = 1 if plan.hut(m, -1)[0] == 'right' else -1
    H['lifts'] = [{'kind': 'chair_lift', 'name': 'Télésiège', 'pts': [[round(float(v), 7) for v in way.at(m, s * q)] for q in (21, -140, -330, -560)]}]; H['power'] = []      # (one chairlift, from the house at Super-Barèges over the road and up the slope: the map's twenty-three stood about as white sheds)
    write(p, magic, H, a.tobytes(), NOTE); print('cover, one lift')


if __name__ == '__main__':
    F = json.loads(raw(FAR)); n, c = F['n'], F['cellM']; a = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]; la0, lo0 = F['center']; lat = la0 - (J - (n - 1) / 2) * c / K; lon = lo0 + (I - (n - 1) / 2) * c / (K * math.cos(math.radians(la0)))
    b = mountain(a, (lon - way.LO0) * KX, (lat - way.LA0) * K); F['h'] = base64.b64encode(np.round(b - F['base']).astype('<i2').tobytes()).decode(); F['edits'] = [NOTE]; json.dump(F, open(os.path.join(ROOT, FAR), 'w'), separators=(',', ':'))
    G = Grid(os.path.join(ROOT, GRID)); G.each(shape); G.save(NOTE); way.land.cache_clear(); way._fine.cache_clear(); cover()
