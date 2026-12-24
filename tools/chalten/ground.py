#!/usr/bin/env python3
"""[chalten treatment, 24 Dec 2026] The land shaped by hand, in the baked ground:
  the mountain's foot raised under the wall (massif.py), the hills before it let down to the line of sight, their own shape kept;
  Lago Viedma's bay brought to within 600 m of the road at km 3–6 (the real shore lies five kilometres off and cannot be seen), the fields falling to it;
  the two river beds of km 8.8 and 10.2 cut, gravel flats beside the water; the fields right of km 16.8–20.9 falling away, so that the Río de las Vueltas shows below.
The coarse land the phones' version draws far off gets the same mountain. Run once after tools/build_terrain_grid.py chalten, tools/relief.py chalten and tools/far_terrain_route.py chalten (it refuses a second time):
  python3 tools/chalten/ground.py"""
import base64, json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from paine.ground import noise
from chalten import massif, way
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PATH = os.path.join(ROOT, 'routes/scenes/chalten-terrain.grid.bin.gz'); FAR = os.path.join(ROOT, 'routes/scenes/chalten-far.json'); NOTE = 'tools/chalten/ground.py'; S = massif.S; LAKE = 252.
RIVERS = {'vueltas': dict(at=10191, half=17, flat=58, below=3.9), 'brazo': dict(at=8785, half=8, flat=30, below=3.3), 'valle': dict(half=17, flat=62)}      # (valle: the same river two hours' walk upstream, far below the road at km 15–22.4)
# from where the wall shall be seen, and the height at its foot that must stay clear
EYES = [(m, 900) for m in range(300, 11200, 700)] + [(m, 850) for m in range(11200, 20800, 400)] + [(m, 800) for m in range(20800, 23121, 160)]


def raise_foot(x, y, h):
    """The land under the wall: the apron's own surface, 70 m lower, let out into the old land all round."""
    u, v = massif.uv(x, y); k = S(-6400, -5000, u) * S(3900, 2600, u) * S(-3700, -2300, v) * S(2600, 900, v); f, _ = massif.foot(u, np.minimum(v, 420)); smooth = f - 70 - .25 * np.maximum(0, v - 420); return h + (smooth - h) * k


def sight(x, y, h, r, E):
    cut = np.zeros(np.shape(h))
    for ex, ey, eye, clear in E:
        D = math.hypot(ex, ey); fx, fy = -ex / D, -ey / D; dx, dy = x - ex, y - ey; along = dx * fx + dy * fy; right = dx * fy - dy * fx; t = np.clip(along / D, 0, 1.2)      # (right of the line to Fitz Roy; Cerro Torre stands 3.6 km to its left)
        wl, wr = 160 + 4100 * t, 160 + 1900 * t; k = S(-wl - 500, -wl, right) * S(wr + 500, wr, right) * S(60, 330, along) * S(D - 1700, D - 2900, along); plane = eye + (clear - eye) * along / D; cut = np.maximum(cut, np.maximum(0, h - plane) * k)
    return h - cut * .94 * S(40, 220, r)


def shore(m, r):
    """How far inside the bay (metres, positive on the water): 600 m off the road at km 4.6, falling back both ways."""
    out = 600 + 1500 * np.maximum(0, np.abs(m - 4650) / 2500 - .42) ** 1.5; return r - out


def lines(W, reach=860):
    J = json.load(open(os.path.join(HERE, 'rivers.json'))); o = {}
    P = [tuple(p) for p in J['vueltas']]; r, m, s, _ = W.near([a for a, _ in P], [b for _, b in P]); o['valle'] = [[a, b] for (a, b), k, d in zip(P, m, r * s) if 15150 < k < 22350 and 60 < d < 900]
    for n, q in RIVERS.items():
        if n == 'valle': continue
        P = [tuple(p) for p in J['vueltas' if n == 'vueltas' else n]]; r, m, s, _ = W.near([a for a, _ in P], [b for _, b in P]); off = r * s; c = next(i for i in range(len(P)) if off[i] < 26 and abs(m[i] - q['at']) < 260 and r[i] < 400); P = P[max(0, c - 40):c] if n == 'vueltas' else P[:c]
        for d in (22, 0, -22, -60, -110, -170, -260, -370, -500, -640, -800): P.append(W.at(q['at'] - (.25 * abs(min(0, d)) if n == 'vueltas' else -.12 * abs(min(0, d))), d))      # (square under its bridge, then away over the plain)
        X = np.array([massif.xy(a, b) for a, b in P]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; i0 = int(np.argmin(W.near([a for a, _ in P], [b for _, b in P])[0])); P = [p for p, l in zip(P, L) if abs(l - L[i0]) < reach]      # (no farther than its bed is cut: the water takes its level from the lowest ground above)
        o[n] = [[round(float(a), 6), round(float(b), 6)] for a, b in P]
    return o


def beds(W, land):
    """Each river as points 6 m apart with the height of its bed, falling all the way, a kilometre above its bridge to a kilometre below."""
    o = []
    for n, P in lines(W, 1150).items():
        q = RIVERS[n]; X = np.array([massif.xy(a, b) for a, b in P]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; u = np.arange(0, L[-1], 6.); X = np.c_[np.interp(u, L, X[:, 0]), np.interp(u, L, X[:, 1])]; X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4
        la, lo = massif.latlon(X[:, 0], X[:, 1]); r, m, s, road = W.near(la, lo); 
        if n == 'valle':      # (its own fall, evened out: up or down where the survey jumps)
            z = land(X[:, 0], X[:, 1]); k = 60; z = np.convolve(np.pad(z, k, 'edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid'); z = np.minimum((np.minimum.accumulate(z) + np.maximum.accumulate(z[::-1])[::-1]) / 2, road - 14) - 1; z = np.minimum.accumulate(z) - .0004 * u; o.append((q, cKDTree(X), z, np.zeros(len(u)))); continue
        i0 = int(np.argmin(r)); du = u - u[i0]; z = road[i0] - q['below'] - np.where(du > 0, .0045, .0030) * du; k = np.abs(du) < 1150; o.append((q, cKDTree(X[k]), z[k], np.abs(du[k])))
    return o


def carve(x, y, h, B, r, m, side, road):
    was = h
    for q, tree, z, u in B:
        d, i = tree.query(np.c_[np.ravel(x), np.ravel(y)], distance_upper_bound=520); d = d.reshape(h.shape); w = np.isfinite(d); i = np.minimum(i, len(z) - 1).reshape(h.shape); bed = z[i]; f = q['flat'] * (1 + .35 * noise(x, y, 130, 3))
        flat = bed + .55 * S(q['half'] - 3, q['half'] + 9, d) + .45 * noise(x, y, 26, 4) * S(q['half'], q['half'] + 14, d); o = np.where(w, d, 0) - f; k = np.where(w, S(1150, 900, u[i]), 0); lay = np.where(o < 0, flat, np.clip(h, bed + .5 - o * .30, bed + .5 + o * .24)); h = h + (lay - h) * k * S(330, 180, o)
    # (beside the road the land keeps its own height: on the left all of it, on the right as far as the slope that opens the valley)
    far = (m > 14600) & (m < 22700); keep = np.where(side < 0, was, np.where(m > 16650, np.minimum(was, road - .35 - .27 * np.maximum(r - 8.5, 0)), was - 200 * S(90, 190, r))); return np.where(far, np.maximum(h, keep), h)


def fall_right(h, r, m, side, road):
    on = S(16650, 17150, m) * S(21000, 20700, m) * (side > 0) * S(330, 230, r); plane = road - .35 - .27 * np.maximum(r - 8.5, 0); return h - np.maximum(0, h - plane) * on * S(8, 13, r)


POND = dict(m=12950, r=118, along=235, out=70, level=321.4)      # (a lagoon of the steppe on a terrace of its own, left of km 13)
def pond(h, r, m, side, x, y):
    q = np.hypot((m - POND['m']) / POND['along'], (r - POND['r']) / POND['out']) + .10 * noise(x, y, 60, 11); on = (side < 0) & (np.abs(m - POND['m']) < 460) & (r < 330); lv = POND['level']
    bed = np.where(q < 1, lv - .3 - 2.2 * np.clip((1 - q) * 2.2, 0, 1), lv + .5 + 1.2 * np.clip(q - 1, 0, 1)); k = S(1.95, 1.30, q) * S(10, 34, r); return np.where(on, h + (bed - h) * k, h), on & (q < 1)


def level(h, r, m, side, road):
    """The village street: the ground under its houses level with the road, eased out behind them."""
    k = S(22862, 22886, m) * S(9999999, 9999998, m) * S(52, 30, r); return h + (road - .12 - h) * k


def main():
    from scipy import ndimage
    G = Grid(PATH); H = G.H; assert NOTE not in H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'; W = way(); c0 = G.coarse.copy(); E = [(*massif.xy(*W.at(m)), W.ele(m) + (3 if m < 22900 else 12), z) for m, z in EYES]
    land = lambda x, y: (lambda la, lo: ndimage.map_coordinates(c0, [(H['north'] - la) / (H['north'] - H['south']) * (c0.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c0.shape[1] - 1)], order=1, mode='nearest'))(*massif.latlon(x, y)); B = beds(W, land)
    def bay(h, r, m, side, x, y):
        q = shore(m, r) + 55 * noise(x, y, 260, 7) + 16 * noise(x, y, 70, 8); on = (side < 0) * S(1900, 2500, m) * S(7700, 7000, m); far = shore(m, r) > 5200
        slope = np.where(q > 0, LAKE - .4 - np.minimum(q * .05, 7), LAKE + .5 - q * .062); slope = np.where(q > 0, slope, np.minimum(slope, 1e9)); return np.where((on > 0) & ~far, np.minimum(h, h + (slope - h) * on * S(24, 110, r)), h), (on > .5) & (q > 0) & ~far
    def fn(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = massif.xy(la, lo); r, m, side, road = (q.reshape(h.shape) for q in W.near(la, lo)); k = S(1500, 2600, r)
        h = h + (raise_foot(x, y, h) - h) * k; h = sight(x, y, h, r, E); h = fall_right(h, r, m, side, road); h, _ = bay(h, r, m, side, x, y); h = level(h, r, m, side, road); h, _ = pond(h, r, m, side, x, y); return carve(x, y, h, B, r, m, side, road)
    G.each(fn)
    # the lakes' picture: the bay added to Viedma, the tarns where the wall now stands taken out
    lk = H['lakes']; v = lk['rle']; a = np.concatenate([np.full(v[k + 1], v[k], np.int32) for k in range(0, len(v), 2)]).reshape(lk['ny'], lk['nx']); J, I = np.mgrid[0:lk['ny'], 0:lk['nx']]; la = H['north'] - J / (lk['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + I / (lk['nx'] - 1) * (H['east'] - H['west']); x, y = massif.xy(la, lo)
    u, w = massif.uv(x, y); gone = (a > 1) & (u > -6200) & (u < 3900) & (w > -3800) & (w < 2700); near = np.hypot(x, y) < 40000; r, m, side, _ = (q.reshape(a.shape) for q in W.near(la, lo)); _, wet = bay(np.full(a.shape, 300.), r, m, side, x, y); a[gone] = 0; a[wet] = 1; pool = pond(np.full(a.shape, 300.), r, m, side, x, y)[1]; new = int(a.max()) + 1; a[pool] = new; pc = W.at(POND['m'], -POND['r']); lk['list'].append({'id': new, 'level': POND['level'], 'areaHa': round(float(pool.sum()) * lk['cellM'] ** 2 / 1e4, 1), 'lat': pc[0], 'lon': pc[1]}); f = a.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; lk['rle'] = [int(q) for p, e in zip(cut[:-1], cut[1:]) for q in (f[p], e - p)]
    left = set(np.unique(a).tolist()); print('lakes taken out:', [q['id'] for q in lk['list'] if q['id'] not in left]); lk['list'] = [q for q in lk['list'] if q['id'] in left]
    G.save(NOTE)
    d = json.load(open(FAR)); assert NOTE not in d.get('edits', []); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] + Z[::-1] / 110540; lo = d['center'][1] + X / (111320 * math.cos(math.radians(d['center'][0]))); x, y = massif.xy(la, lo)
    r = W.near(la, lo)[0].reshape(h.shape); up = raise_foot(x, y, h); h = h + (np.minimum(up, h + 1e9) - h) * S(1500, 2600, r); h = sight(x, y, h, r, E) - 40 * (up != h) * 0; u, v = massif.uv(x, y); h = np.where((np.abs(u + 1100) < 5200) & (v > -3300) & (v < 900), h - 90, h); d['h'] = base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
