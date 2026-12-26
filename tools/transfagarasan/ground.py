#!/usr/bin/env python3
"""Shapes the land, each time from main's own files: the river's and the brooks' beds, the wall and the bowl of the Bâlea fall, level ground for the village, the chalet and the crowds, the falling side of the ladder's legs cut back to their walls' feet, and the Bâlea lake in its basin under the peaks.
  python3 tools/transfagarasan/ground.py      → the grid, the places file (its cover, the cable car); then tools/newfive_scenes.py transfagarasan and tools/drop_houses.py transfagarasan"""
import json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from transfagarasan import way, plan, BENDS
from citylib.grid_edit import Grid
from scipy.spatial import cKDTree
ROOT = way.ROOT; NOTE = 'tools/transfagarasan/ground.py'; K, KX = way.K, way.KX; GRID, PLACES = (f'routes/scenes/transfagarasan-{n}' for n in ('terrain.grid.bin.gz', 'places.bin.gz'))
if __name__ == '__main__':      # (the raw land first: the waters are measured on it)
    open(os.path.join(ROOT, GRID), 'wb').write(subprocess.check_output(['git', '-C', ROOT, 'show', f'3075e44:{GRID}'])); json.dump({k: np.round(v, 2).tolist() for k, v in plan.measure().items()}, open(os.path.join(way.HERE, 'water.json'), 'w'), separators=(',', ':'), ensure_ascii=False); plan.waters.cache_clear()
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
RAW = '3075e44'      # main before the treatment: the raw land
UPHILL = np.array([way.side_up(m) for m in np.arange(len(way.A)) * way.STEP]); T = cKDTree(way.XY); SEAT = (np.arange(len(way.A)) * way.STEP, way.A[:, 2] - .14)
# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = [(24, 1300, -34, 34, -.16, 34), (10556, 10622, -26, -3, -.1, 16), (23880, 23930, -30, -3, -.1, 16), (14628, 14653, 3, 16, -.25, 10), (5730, 5757, 29, 40, -1.0, 8), (plan.TERRACE[0], plan.TERRACE[1], -11, -3, -.10, 10), (plan.CHALET[0], plan.CHALET[1], 3, 46, -.4, 20), (30290, 30395, -12, -3, -.1, 12), (30296, 30400, 3, 24, -.12, 14), (30380, 30650, 3, 15, -.12, 10), (30470, 30650, -24, -3, -.12, 18), (26095, 26165, -14, 14, -.12, 9)]


def near(x, y):
    d, i = T.query(np.c_[x.ravel(), y.ravel()], workers=-1); r = way.A[i]; v = np.c_[x.ravel(), y.ravel()] - way.XY[i]; side = v[:, 0] * r[:, 3] - v[:, 1] * r[:, 4]; q = lambda a: a.reshape(x.shape); return q(d), q(i * way.STEP), q(side), q(r[:, 2])


W = [(cKDTree(q[:, :2]), q) for q in plan.waters().values()]
def streams(h, x, y, r):
    p = np.c_[x.ravel(), y.ravel()]
    for t, q in W:
        d, i = t.query(p, workers=-1); d, half, z = d.reshape(h.shape), q[i, 2].reshape(h.shape), q[i, 3].reshape(h.shape); cut = z - .5 + np.maximum(0, d - half - .8) * .42; k = S(44, 28, d) * np.where(d < half + 3, S(3.5, 6, r), S(4.5, 9, r)); h = h + (np.minimum(h, cut) - h) * k
    return h


def falls(h, x, y, r):
    """the step in the valley the water comes down over: a wall 120 m high, a bowl at its foot, the gorge running on"""
    dx, dy = x - plan.LIP[0], y - plan.LIP[1]; f = plan._f; s, u = dx * f[0] + dy * f[1], dx * f[1] - dy * f[0]
    face = np.interp(s, [-6, 2, 9, 30, 36, 70, 130, 210, 300], [plan.TOP - 1.4, plan.TOP - 4, plan.TOP - 46, plan.FOOT - 6, plan.FOOT - 7, plan.FOOT - 12, 1424, 1392, 1362]); face = face + np.maximum(0, np.abs(u) - 40 - .12 * np.maximum(s, 0)) * .62 * S(20, 60, s)
    h = h + (np.minimum(h, face) - h) * S(-5, 1, s) * S(330, 240, s) * S(150, 96, np.abs(u)) * S(30, 62, r)
    lip = plan.TOP - 1.3 + .03 * np.maximum(0, -s) + np.maximum(0, np.abs(u) - 9) * .10; k = S(2, -3, s) * S(-60, -20, s) * S(26, 48, r) * np.where(h > lip, S(46, 24, np.abs(u)), S(120, 70, np.abs(u)))      # (the lip itself: a level sill of rock from side to side)
    return h + (lip - h) * k


DEEP = lambda m: (8.2 + 1.8 * np.sin(m / 170.)) * S(plan.LADDER[0] - 24, plan.LADDER[0] + 50, m) * (1 - S(plan.LADDER[1] - 90, plan.LADDER[1], m))
def terraces(h, x, y, r, m, road):
    """the falling side of every leg cut back to its wall's foot, never lower than the leg below's own bank (as tools/stelvio/ground.py)"""
    out = h.copy(); near_ = (r < 32) & (m > plan.LADDER[0] - 20) & (m < plan.LADDER[1] + 20); p = np.c_[x[near_], y[near_]]
    if not len(p): return out
    d, i = T.query(p, k=48, distance_upper_bound=30, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); A = way.A[i]; v = p[:, None] - way.XY[i]; right = v[..., 0] * A[..., 3] - v[..., 1] * A[..., 4]; deep = DEEP(i * way.STEP); fall = (right * UPHILL[i] < 0) & ok & (np.abs(right) > d * .82) & (deep > .5)
    want = np.where(fall, A[..., 2] - deep - .35 * np.maximum(0, d - 8), 1e9); k = S(.4, 3.6, d) * S(30, 19, d); g = h[near_]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[near_] + .10 * np.maximum(0, r[near_] - 7); own = np.take_along_axis(fall, np.zeros((len(p), 1), int), 1)[:, 0]
    out[near_] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return out


def niches(h, x, y, r, m, side, road):
    """a level floor by the road, a sheer back, sides that close in: where the small falls come down"""
    for m0, sd, half in plan.SPOUTS:
        a, u = np.abs(m - m0), side * (1 if sd == 'right' else -1); on = (a < 30) & (u > 5) & (u < 34)
        if not on.any(): continue
        z = road - .7 + np.maximum(0, a - half * 1.5) * 1.5 + np.maximum(0, u - 13.5) * 3.2; h = np.where(on, h + (np.minimum(h, z) - h) * S(6, 8, u) * S(30, 24, u), h)
    return h


def pads(h, x, y, r, m):
    for a, b, r0, r1, up, slope in PADS:
        P = np.arange(a - 40, b + 41, 4.); Q = np.array([way.row(np.clip(s, 0, way.END)) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; box = (x > X[:, 0].min() - 90) & (x < X[:, 0].max() + 90) & (y > X[:, 1].min() - 90) & (y < X[:, 1].max() + 90)
        if not box.any(): continue
        f = np.c_[x[box], y[box]]; i = cKDTree(X).query(f, workers=-1)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]; off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - P[i], P[i] - b), 0))
        k = S(slope, 0, off) * np.where((m[box] < a - 6) | (m[box] > b + 6), S(20, 30, r[box]), 1); h = h.copy(); h[box] = h[box] * (1 - k) + (Q[i, 2] + up) * k
    return h


def lake(h, x, y, r):
    """the tarn's basin: a bed well under the water, shores that rise gently out of it, a moraine that holds it where the survey's land falls away, and nothing higher than the eye between it and the road"""
    q = plan.lake(x, y); out = (q - 1) * (plan.LONG + plan.WIDE) / 2; L = plan.LEVEL; shore = L + np.where(out < 0, np.maximum(-9, out * .22), np.minimum(out * .13, 2.6 + np.maximum(0, out - 20) * .03)); far = np.hypot(x - plan.LAKE[0], y - plan.LAKE[1])
    e = way.XY[-1]; toward = S(-30, 60, (x - plan.LAKE[0]) * -math.sin(math.radians(155)) + (y - plan.LAKE[1]) * -math.cos(math.radians(155)) - 30)      # 1 on the road's side
    lid = np.minimum(h, shore + .5) * toward + np.minimum(h, shore + np.maximum(0, out - 14) * .34) * (1 - toward); dam = np.maximum(lid, np.where(out < 74, shore, shore - (out - 74) * .42)); inside = np.where(out < 2, shore, dam); g = h + (inside - h) * S(190, 60, out)
    ix, iy, a, b = plan.ISLE; t = np.hypot((x - ix) / a, (y - iy) / b); g = np.where(t < 1.6, np.maximum(g, L + 2.2 * S(1.35, .8, t) - 5 * S(1.2, 1.6, t)), g)
    return np.where(far > 520, h, h + (g - h) * S(8, 14, r))


def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K
    if x.max() < way.XY[:, 0].min() - 700 or x.min() > way.XY[:, 0].max() + 700 or y.max() < way.XY[:, 1].min() - 700: return h
    r, m, side, road = near(x, y); h = falls(h, x, y, r); h = pads(h, x, y, r, m); h = niches(h, x, y, r, m, side, road); h = streams(h, x, y, r); h = lake(h, x, y, r); smooth = np.interp(m, *SEAT)
    tun = np.zeros(h.shape, bool)
    for a, b in plan.TUNNELS: tun |= (m > a + 2) & (m < b - 2)
    seat = np.where(((m > 22360) & (m < plan.TUNNELS[1][0])) | ((m > plan.TUNNELS[1][1]) & (m < 22760)), S(48, 9.0, r), S(15.5, 9.0, r)); seat = np.where((m > 23500) & (m < plan.LADDER[0] - 10), S(38, 9.0, r), seat);      # (the cut before the second tunnel laid back, not sheer; before the ladder: open grass that falls away gently, no cut banks)
    h = h + (smooth - h) * np.where(tun, S(7, 5.5, r), seat); return terraces(h, x, y, r, m, road)      # (last: the land drops right behind the walls)


def cells(G):
    """the lake in the grid's own list of waters"""
    H = G.H; L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = H['north'] - (J + .5) / L['ny'] * (H['north'] - H['south']); lo = H['west'] + (I + .5) / L['nx'] * (H['east'] - H['west']); x, y = (lo - way.LO0) * KX, (la - way.LA0) * K
    wet = (plan.lake(x, y) < 1.02) & (np.hypot((x - plan.ISLE[0]) / plan.ISLE[2], (y - plan.ISLE[1]) / plan.ISLE[3]) > 1.02); k = max(q['id'] for q in L['list']) + 1; ids[wet] = k; c = plan.ll(*plan.LAKE); L['list'].append({'id': k, 'level': plan.LEVEL, 'areaHa': round(float(wet.sum()) * L['cellM'] ** 2 / 1e4, 1), 'lat': round(float(c[0]), 5), 'lon': round(float(c[1]), 5), 'name': 'Lacul Bâlea'}); f = ids.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; L['rle'] = [int(v) for a, b in zip(cut, cut[1:]) for v in (f[a], b - a)]; print(L['list'][-1])


def cover():
    """village plots and ploughed earth to grass; high heath; the cable car from the chalet by the fall to the lake"""
    from far_cover import read, write
    p = os.path.join(ROOT, PLACES); open(p, 'wb').write(subprocess.check_output(['git', '-C', ROOT, 'show', f'{RAW}:{PLACES}'])); magic, H, body = read(p); L = H['landcover']; a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); a[np.isin(a, (5, 10, 12))] = 4; J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; x, y = (lo - way.LO0) * KX, (la - way.LA0) * K; a[(plan.lake(x, y) < 1.05) & (np.hypot((x - plan.ISLE[0]) / plan.ISLE[2], (y - plan.ISLE[1]) / plan.ISLE[3]) > 1.02)] = 11; H_ = np.vectorize(way.ground)(la[::4, ::4], lo[::4, ::4]).repeat(4, 0).repeat(4, 1)[:a.shape[0], :a.shape[1]]; a[(H_ > 1290) & np.isin(a, (1, 3))] = 2      # (no beech above 1,300 m)
    from transfagarasan.cable import LINE
    H['lifts'] = [{'kind': 'gondola', 'name': 'Telecabina Bâlea', 'pts': [list(q) for q in LINE]}]; H['power'] = []; write(p, magic, H, a.tobytes(), NOTE); print('cover, cable car')


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, GRID)); G.each(shape); cells(G); G.save(NOTE); cover()
