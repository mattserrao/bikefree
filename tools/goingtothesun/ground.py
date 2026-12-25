#!/usr/bin/env python3
"""The land beside the road shaped by hand, on the squeezed survey that land.py keeps in tools/.cache (so it can be run again): banks a hillside can have, the Loop's two legs on ground of their own, a pebble shore between the road and Lake McDonald,
the creek near enough to be seen, the wall of the Weeping Wall, open meadows on Logan Pass, and at St. Mary a low point of land in the lake for the finish.      python3 tools/goingtothesun/ground.py"""
import json, os, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from goingtothesun import way as W, LODGE, AVALANCHE, LOOP, WEST, WEEPING, PASS, EAST, SIYEH, JACKSON, SUNPOINT, GOOSE, RISING, FOOT
from goingtothesun.land import GRID, KEPT
HERE = os.path.dirname(os.path.abspath(__file__)); NOTE = 'tools/goingtothesun/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
noise = lambda x, y, w, seed=0: np.sin(x / w + seed + 1.7 * np.sin(y / w * .7 + seed * 2)) * .5 + np.sin(y / w * 1.3 + 2 * np.sin(x / w * .6 + seed)) * .5
WALL = (17450, 17725)
MCD, STM = 961.35, 1212.98      # the two lakes
# how steep a bank may be, by metre: up on the left, down on the left, up on the right, down on the right; between two lines they pass over into each other
BANK = [(0, .4, .3, .35, .3), (500, .4, .5, .42, .3), (4800, .4, .5, .42, .4), (7700, .45, .4, .45, .4), (11800, .5, .5, .55, .5), (LOOP - 900, .5, .62, .62, .5), (LOOP - 80, .5, .6, .6, .5), (LOOP + 80, .62, .5, .5, .6), (LOOP + 560, .8, .5, .5, .7), (14600, 1.15, .6, .5, .85), (16800, 1.3, .6, .5, .95), (20050, 1.1, .6, .5, .9),
        (20250, .30, .22, .28, .25), (20900, .30, .22, .28, .3), (21150, .8, .4, .5, .7), (22700, .9, .5, .5, .7), (23100, .5, .4, .5, .5), (25700, .5, .4, .5, .5), (27200, .55, .4, .4, .6), (28500, .42, .4, .4, .5), (31900, .4, .4, .4, .4), (32200, .2, .2, .2, .25), (W.END, .2, .2, .2, .25)]
bank = lambda k, m: np.interp(m, [q[0] for q in BANK], [q[k] for q in BANK])
# level ground: metre, right of the road, level to, ends at, height over the road
SEATS = [(120, 20, 13, 30, .1), (190, 22, 13, 30, .1), (260, 22, 13, 30, .1), (60, -24, 14, 30, -.3), (150, -26, 14, 30, -.5), (230, -26, 12, 26, -.5), (LODGE - 40, -30, 26, 46, -.4), (LODGE + 10, -32, 28, 48, -.4), (LODGE + 60, 24, 14, 32, .2), (AVALANCHE, 26, 20, 40, .2), (AVALANCHE + 40, 26, 20, 40, .2),
         (PASS - 60, 34, 24, 50, .3), (PASS - 10, 40, 30, 60, .5), (PASS + 40, 34, 24, 50, .3), (JACKSON, 14, 10, 24, 0), (SUNPOINT, 15, 11, 26, -.1), (GOOSE, 15, 12, 26, -.2), (RISING + 60, -26, 18, 36, .3), (RISING + 110, -26, 18, 36, .3)]


def pieces(): return [(a, min(a + 240, W.END)) for a in range(0, W.END, 240)]


def conform(h, la, lo, r):
    """No bank steeper than BANK near the road, whichever leg of the road it belongs to; the survey's own land again from 150 m out."""
    x, y = W.xy(la, lo); near = r < 170
    if not near.any(): return h
    X, Y, h0 = x[near], y[near], h[near]; top, bot = np.full(X.shape, 1e9), np.full(X.shape, -1e9); own = np.zeros(X.shape, int); pts = np.c_[X, Y]
    for a, b in PIECES:
        i0, i1 = a // 2, b // 2 + 1; q = W.Q[i0:i1]
        if X.min() > q[:, 0].max() + 175 or X.max() < q[:, 0].min() - 175 or Y.min() > q[:, 1].max() + 175 or Y.max() < q[:, 1].min() - 175: continue
        d, k = cKDTree(q).query(pts, distance_upper_bound=175.); ok = np.isfinite(d); k = np.where(ok, k, 0) + i0; v = pts - W.Q[k]; left = W.D[k, 0] * v[:, 1] - W.D[k, 1] * v[:, 0] > 0; m = k * 2.; z = W.H[k]; out = np.maximum(d - 7.2, 0)
        up, dn = np.where(left, bank(1, m), bank(3, m)), np.where(left, bank(2, m), bank(4, m)); wob = 1 + .16 * noise(X, Y, 23, 2) + .08 * noise(X, Y, 9, 5)
        t = z - .35 + out * up * wob + (out / 62) ** 2 * 12; l = z - .55 - out * dn * wob - (out / 62) ** 2 * 12
        top = np.where(ok, np.minimum(top, t), top); bot = np.where(ok, np.maximum(bot, l), bot)
    clash = bot > top; mid = (bot + top) / 2; new = np.where(clash, mid, np.clip(h0, bot, top)); far = S(165, 95, r[near]); out = h.copy(); out[near] = h0 + (new - h0) * np.where(clash, 1, far); return out


CREEK = [(5000, 62), (5150, 48), (5300, 37), (5450, 31), (5600, 27), (5750, 25), (5900, 28), (6050, 33), (6200, 29), (6350, 25), (6500, 24), (6650, 26), (6800, 31), (6950, 27), (7100, 30), (7250, 40), (7400, 34), (7550, 28), (7700, 27), (7850, 33), (8000, 44), (8150, 60)]      # McDonald Creek, left of the road: metre, how far out


def creek():
    ms = np.arange(CREEK[0][0], CREEK[-1][0] + 1, 14.); rr = np.interp(ms, *zip(*CREEK)) + 2.2 * np.sin(ms / 61) + 1.4 * np.sin(ms / 23); p = np.array([W.xy(*W.at(m, -r)) for m, r in zip(ms, rr)]); lv = np.minimum.accumulate((np.array([W.ele(m) for m in ms]) - 4.2)[::-1])[::-1]; lv = np.maximum(ndimage.gaussian_filter1d(lv, 5), MCD + .3); return ms, p, lv


def shape(h0, la, lo):
    shp = np.shape(h0); h = np.array(h0, float).ravel(); la, lo = np.broadcast_to(la, shp).ravel(), np.broadcast_to(lo, shp).ravel(); r, m, side, road = W.near(la, lo)
    if r.min() > 900: return h.reshape(shp)
    x, y = W.xy(la, lo); lat = r * side; h = conform(h, la, lo, r)
    # the hills over Lake McDonald and along the creek a little lower than the squeeze leaves them: the morning sun gets down to the road
    w = np.interp(m, [0, 700, 3900, 4600, 5400, 8900, 9800], [.62, .52, .52, .42, .42, .42, 0]) * (side > 0) * S(1900, 1100, r) * S(12, 60, r); h = h - np.maximum(h - road - 4, 0) * w
    # the Weeping Wall: a cliff beside the road, a shelf over it (the rock and the water are drawn: rockCuts, weepWall)
    w = S(WALL[0] - 14, WALL[0] + 22, m) * S(WALL[1] + 14, WALL[1] - 22, m) * (side < 0) * (r < 90); up = road + 25.5 * S(10, 19.5, r) + .55 * np.maximum(r - 20, 0); h = h + (np.maximum(up, np.where(r > 45, h, up)) - h) * w * S(8.6, 10.5, r) * S(90, 60, r)
    # Lake McDonald: a strip of grass, a pebble beach, then the water
    on = S(420, 560, m) * S(4120, 4040, m) * (side < 0) * (r < 90); shore = np.maximum(MCD - 1.6, np.minimum(road - .45 - .02 * np.maximum(r - 7, 0), MCD + .7 - .16 * (r - 17 - 2.2 * noise(x, y, 31, 3)))); h = np.where(on > 0, h + (np.where(r < 34, shore, np.minimum(h, MCD - 1.6)) - h) * on * S(5, 8, r), h)
    # St. Mary Lake, right of the road: the bank falls evenly to the water, no hump that hides it
    for a, b, k in ((26850, 27500, .5), (27780, 28330, .36), (28480, 31980, .34)):
        w = S(a - 60, a + 60, m) * S(b + 60, b - 60, m) * (side > 0) * (r < 240); cap = np.maximum(road - .6 - k * np.maximum(r - 8, 0), STM + .5); h = np.where((w > 0) & (h > cap), h + (cap - h) * w, h)
    # the creek: its bed, and banks low enough to see it over
    d, i = CT.query(np.c_[x, y]); near = d < 70
    if near.any(): lv = CL[i]; bed = lv - 1.1 + np.maximum(d - 6.5 - 1.5 * noise(x, y, 17, 1), 0) * .30; toward = (side < 0) & (r < np.interp(m, *zip(*CREEK)) + 4) & (r > 8); cap = np.where(toward, np.minimum(road - .5 - (road - lv - .4) * S(8, np.interp(m, *zip(*CREEK)) - 6, r), 1e9), 1e9); h = np.where(near, h + (np.minimum(np.minimum(h, bed + S(16, 60, d) * 40), cap) - h) * S(70, 40, d) * S(6, 10, r), h)
    # the Triple Arches' gully under the bend, and Baring Creek's ravine: something for each bridge to cross
    for c, hw, up, dn in ((18158, 19, 0, 12.5), (26239, 9, 6.5, 10)):
        w = S(4.8, 9.5, r) * S(95, 55, r); wide = hw + .10 * r; far = np.maximum(np.abs(m - c) - wide, 0); left = side < 0
        if (far < 40).any(): deep = np.where(left, up - .30 * np.maximum(r - 10, 0), dn + .30 * np.maximum(r - 12, 0)); h = np.where(np.where(left, up, dn) > 0, h + (np.minimum(h, road - deep + far * 1.15) - h) * w, h)
    # Logan Pass: a wide meadow in low swells, nothing beside the road that stands in front of the peaks
    w = S(20180, 20380, m) * S(20980, 20800, m) * S(260, 120, r) * S(7, 14, r); cap = road + .4 + .085 * np.maximum(r - 14, 0) + 1.1 * noise(x, y, 37, 6) * S(14, 50, r); low = road - .35 - .05 * np.maximum(r - 24, 0); h = h + (np.maximum(np.minimum(h, cap), np.where(r < 90, low, -1e9)) - h) * w
    # the finish: a low green point running out beside the last straight, the shore a few metres from the road
    w = S(32480, 32600, m) * (side > 0) * (r < 90); sh = np.maximum(STM - 1.6, np.minimum(road - .45, STM + .8 - .15 * (r - 19 - 2 * noise(x, y, 27, 2)))); h = np.where(w > 0, h + (np.where(r < 42, sh, np.minimum(h, STM - 1.6)) - h) * w * S(5, 8, r), h)
    # past the finish the land lies low, so that the peaks stand over the arch
    ex, ey = W.xy(*W.at(W.END - 4)); a = np.radians(W.head(W.END - 4)); fw, rt = (x - ex) * np.sin(a) + (y - ey) * np.cos(a), (x - ex) * np.cos(a) - (y - ey) * np.sin(a); w = S(8, 40, fw) * S(1100, 700, fw) * S(-150, -70, rt) * S(420, 300, rt); cap = STM + 1.4 + .012 * np.maximum(fw, 0); h = h + (np.minimum(h, cap) - h) * w
    return h.reshape(shp)


ISLE = (W.at(28010, 262), 34, 15, 5.2)      # Wild Goose Island: where, half its length and width, how high over the water


def beds(G):
    """Every lake's bed well under its water, falling away from the shore; Wild Goose Island on it."""
    H = G.H; L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); deep = np.minimum(7, .5 + .10 * np.maximum(ndimage.distance_transform_edt(ids > 0) * 20 - 16, 0)) * (ids > 0); lev = np.zeros(max(ids.max(), 60) + 1)
    for q in L['list']: lev[q['id']] = q['level']
    want = np.where(ids > 0, lev[ids] - deep, 1e9); near = ndimage.minimum_filter(want, 3); ix, iy = W.xy(*ISLE[0]); a = np.radians(W.head(28010) + 40)
    def f(h, la, lo):
        shp = h.shape; la, lo = np.broadcast_to(la, shp), np.broadcast_to(lo, shp); j = np.clip((H['north'] - la) / (H['north'] - H['south']) * L['ny'], 0, L['ny'] - 1).astype(int); i = np.clip((lo - H['west']) / (H['east'] - H['west']) * L['nx'], 0, L['nx'] - 1).astype(int); w = want[j, i]; h = np.where(ids[j, i] > 0, np.minimum(h, w), h)
        x, y = W.xy(la, lo); dx, dy = x - ix, y - iy; u, v = dx * np.sin(a) + dy * np.cos(a), dx * np.cos(a) - dy * np.sin(a); e = np.sqrt((u / ISLE[1]) ** 2 + (v / ISLE[2]) ** 2) * (1 + .10 * np.sin(3 * np.arctan2(v, u) + 1)); return np.maximum(h, np.where(e < 1.6, STM + ISLE[3] * (1 - e ** 1.6), -1e9))
    G.each(f)


BUILT = {'gs_cottage': (12, 25), 'gs_cottageb': (12, 25), 'gs_store': (16, 30), 'gs_camp': (12, 24), 'gs_wornrocka': (3, 7), 'gs_wornrockb': (3.4, 8), 'gs_wornrockc': (4, 9)}


def seats(G):
    """Level ground under every house, camp and boulder of the scene as it stands (tools/goingtothesun_scenes.py first), at the height the hillside has there; the yards of SEATS at the road's own."""
    from amalfi.ground import sampler
    P = json.load(open(os.path.join(os.path.dirname(GRID), 'goingtothesun.json')))['place']; h = sampler(G); L = [(*W.xy(*W.at(m, l)), r0, r1, W.ele(m) + dy) for m, l, r0, r1, dy in SEATS]
    for q in P:
        if q['asset'] in BUILT and q.get('atM') is not None: l = q['lateralM'] * (1 if q['side'] == 'right' else -1); a = W.at(q['atM'], l); r0, r1 = BUILT[q['asset']]; e = W.ele(q['atM']); k = max(1, q.get('scale', 1)); L.append((*W.xy(*a), r0 * k, r1 * k, min(max(float(h(*a)), e - 4), e + 6)))
    T = cKDTree(np.array([q[:2] for q in L]))
    def f(z, la, lo):
        shp = z.shape; x, y = W.xy(np.broadcast_to(la, shp), np.broadcast_to(lo, shp)); cx, cy = float(np.mean(x)), float(np.mean(y)); reach = float(np.hypot(np.ptp(x), np.ptp(y))) / 2 + 60; near = T.query_ball_point((cx, cy), reach)
        if not near: return z
        r = np.asarray(W.near(np.broadcast_to(la, shp), np.broadcast_to(lo, shp))[0]).reshape(shp)
        for i in near: a, b, r0, r1, lv = L[i]; z = z + (lv - z) * S(r1, r0, np.hypot(x - a, y - b)) * S(6.5, 8.5, r)
        return z
    G.each(f)


def lakes(G):
    """The lakes' own cells follow the new shores."""
    H = G.H; L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = H['north'] - (J + .5) / L['ny'] * (H['north'] - H['south']); lo = H['west'] + (I + .5) / L['nx'] * (H['east'] - H['west']); r, m, side, road = (np.asarray(q).reshape(ids.shape) for q in W.near(la, lo))
    F = H['fine']; B = F['block']; at = {b: k for k, b in enumerate(F['blocks'])}; pick = (r < 110)
    for j, i in zip(*np.nonzero(pick)):
        a = int((H['north'] - la[j, i]) / (H['north'] - H['south']) * (F['ny'] - 1)); b = int((lo[j, i] - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1)); k = at.get(a // B * F['bnx'] + b // B)
        if k is None: continue
        z = G.fine[k][a % B, b % B]; n = 1 if 400 < m[j, i] < 4200 and side[j, i] < 0 else 2 if m[j, i] > 26800 and side[j, i] > 0 else 0
        if n: lv = (MCD, STM)[n - 1]; ids[j, i] = n if z < lv + .25 and r[j, i] > 13 else 0 if ids[j, i] == n else ids[j, i]
        elif ids[j, i] in (1, 2) and r[j, i] < 14: ids[j, i] = 0
    ix, iy = W.xy(*ISLE[0]); a = np.radians(W.head(28010) + 40); x, y = W.xy(la, lo); dx, dy = x - ix, y - iy; ids[np.hypot((dx * np.sin(a) + dy * np.cos(a)) / (ISLE[1] + 9), (dx * np.cos(a) - dy * np.sin(a)) / (ISLE[2] + 9)) < 1] = 0
    f = ids.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; L['rle'] = [int(v) for a, b in zip(cut, cut[1:]) for v in (f[a], b - a)]


PIECES = pieces(); CM, CP, CL = creek(); CT = cKDTree(CP)
if __name__ == '__main__':
    G = Grid(KEPT); G.path = GRID; G.each(shape); seats(G); lakes(G); beds(G); G.save(NOTE)
    from amalfi.ground import sampler
    h = sampler(G); json.dump({'rel': {n: [[round(float(h(*W.at(m, k * r))) - W.ele(m), 1) for r in (6.5, 9, 13, 20, 28, 40, 55, 70, 90, 130)] for m in range(0, W.END + 1, 10)] for n, k in (('left', -1), ('right', 1))}, 'creek': [[*W.ll(*p), round(float(z), 1)] for p, z in zip(CP, CL)][::3]}, open(os.path.join(HERE, 'land.json'), 'w'), separators=(',', ':'))
