#!/usr/bin/env python3
"""The land: the survey's coast and gorge as they stood in the game (BASE, read from git), then a bay under the town, the ridges that hid the mountain let down, the valley's head opened for the new last climb, the mountain of the gods beyond it.
One run writes everything, from BASE each time: routes/scenes/olympus-terrain.grid.bin.gz and routes/scenes/olympus-far.json.      python3 tools/olympus/land.py"""
import base64, functools, json, math, os, subprocess, sys, tempfile
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from olympus import plan
from olympus.plan import ll, xy, S, KX, KY, ROOT, PEAK
from jokulsarlon.land import Line, soft, inside, noise
BASE = '8a00904'      # the commit whose baked ground this one is made from
W, E, SO, N = -16900., 9300., -10700., 7300.; CELL = 10.; CFG = {'coarseM': 40, 'fineM': 1000, 'fineCellM': 10, 'floorM': -45}
_git = lambda f: subprocess.run(['git', 'show', f'{BASE}:{f}'], cwd=ROOT, capture_output=True, check=True).stdout


@functools.lru_cache(None)
def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])


def sample(G, x, y):
    """a baked ground at plan metres, its fine blocks where there are any"""
    H, F = G.H, G.H['fine']; la, lo = ll(x, y); j = np.clip((H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1), 0, F['ny'] - 1.001); i = np.clip((lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1), 0, F['nx'] - 1.001); st = H['coarse']['step']; j, i = np.atleast_1d(j), np.atleast_1d(i)
    out = np.atleast_1d(ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest')); a, b = (j // F['block']).astype(int), (i // F['block']).astype(int); k = a * F['bnx'] + b
    if not hasattr(G, 'own'): G.own = {v: n for n, v in enumerate(F['blocks'])}
    for q in np.intersect1d(np.unique(k), list(G.own)): m = k == q; out[m] = ndimage.map_coordinates(G.fine[G.own[q]], [(j - a * F['block'])[m], (i - b * F['block'])[m]], order=1)
    return out


def base(X, Y):
    from citylib.grid_edit import Grid
    with tempfile.NamedTemporaryFile(suffix='.gz') as f: f.write(_git('routes/scenes/olympus-terrain.grid.bin.gz')); f.flush(); G = Grid(f.name)
    return sample(G, X, Y).astype(float)
@functools.lru_cache(None)
def baked():
    from citylib.grid_edit import Grid
    return Grid(os.path.join(ROOT, 'routes/scenes/olympus-terrain.grid.bin.gz'))
def height(x, y): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); q = sample(baked(), np.atleast_1d(x), np.atleast_1d(y)); return q.reshape(x.shape) if x.shape else float(q[0])


def ridges(X, Y, size, seed): q = noise(X, Y, size, seed); q = np.abs(q) / max(1e-6, float(np.abs(q).max())); return np.clip(q * 2.2, 0, 1)      # 0 along winding lines (crests), up to 1 between them


def shape(X, Y, h):
    from olympus import mountain
    from olympus import way
    R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]; m = m * way.END / R.d[-1]; at = lambda q: R.P[int(np.clip(q * R.d[-1] / way.END / 5, 0, len(R.P) - 1))]
    h = np.where(r < 1500, h, ndimage.gaussian_filter(h, 2.2))      # (the survey's fine steps far off: they read as corrugated card)
    # the sea comes in under the town
    ring = np.array(plan.BAY); wob = 90 * noise(X, Y, 700, 11) + 30 * noise(X, Y, 230, 12); sea = inside(X + wob, Y + wob * .7, ring) | (h < .5); out = ndimage.distance_transform_edt(~sea) * CELL; into = ndimage.distance_transform_edt(sea) * CELL; east = S(-900, 500, X)
    slope = 2 + 12 * S(0, 60, out) + np.maximum(out - 60, 0) * .20; h = np.where(sea, -3 - np.minimum(into * .06, 34), h - np.maximum(h - slope, 0) * S(2300, 1100, out) * east * S(40, 200, r))
    # nothing nearer hides the mountain
    rough = 1 + .22 * noise(X, Y, 900, 41) + .12 * noise(X, Y, 330, 42)
    for m0, sill, wide in plan.SILLS:
        x0, y0, z0 = at(m0)[:3]; dx, dy = X - x0, Y - y0; d = np.hypot(dx, dy); q = np.degrees(np.arctan2(dx, dy)) - math.degrees(math.atan2(PEAK[0] - x0, PEAK[1] - y0)); q = np.abs((q + 180) % 360 - 180); lid = z0 + 2 + d * np.tan(np.radians(np.minimum(sill * rough + np.maximum(q - wide, 0) * 1.5, 60))); k = S(40, 170, d) * S(70, 50, q) * S(14, 60, r); h = h - np.maximum(h - np.maximum(lid, road - 1), 0) * k * .96
    # the basin the clouds lie in: from the gorge to the mountain's foot, its shores wandering, a few rocks left standing in it
    wx, wy = X + 420 * noise(X, Y, 1500, 51) + 170 * noise(X, Y, 520, 52), Y + 420 * noise(X, Y, 1500, 53) + 170 * noise(X, Y, 520, 54); inn = ndimage.distance_transform_edt(inside(wx, wy, np.array(plan.BASIN))) * CELL; rib = ridges(X, Y, 300, 55); k = S(0, 620, inn + 150 * rib) * np.where(m < 17500, S(50, 420 + 120 * rib, r), 1); floor = 815 + 60 * noise(X, Y, 420, 56); h = h - np.maximum(h - floor, 0) * k
    for x0, y0, top, wide in plan.ISLES: d = np.hypot(X - x0, Y - y0) * (1 + .5 * noise(X, Y, 260, 57) + .25 * ridges(X, Y, 110, 58)); h = np.maximum(h, top - np.maximum(d - wide * .18, 0) * (top - 800) / (wide * .82) - 40 * ridges(X, Y, 150, 59) * S(0, wide * .4, d))
    # the last climb runs up a spur between two seas of cloud
    flat = 34 + 16 * noise(X, Y, 210, 61) + 46 * S(20350, 20700, m) + 30 * S(18600, 18300, m); o = np.maximum(r - flat, 0); spur = road - .4 - .05 * np.maximum(r - 12, 0) - o * (.62 + .5 * S(30, 160, o)) - 46 * ridges(X, Y, 190, 62) * S(10, 130, o); q = S(17560, 17900, m); h = h + (np.maximum(h * 0 + spur, np.minimum(h, floor)) - h) * q * S(900, 700, r)
    low = np.full(h.shape, -1e9); b = (np.abs(X - PEAK[0]) < 4400) & (np.abs(Y - PEAK[1]) < 4400); low[b] = mountain.under(X[b], Y[b]); h = np.where(low > h, low, h)
    p = at(plan.TITAN); g = R.g[int(np.clip(plan.TITAN * R.d[-1] / way.END / 5, 0, len(R.P) - 1))]; d = np.hypot(X - p[0] - g[1] * (plan.FACE + 42), Y - p[1] + g[0] * (plan.FACE + 42)); h = np.maximum(h, p[2] + 40 - np.maximum(d - 24, 0) * .9)      # the hill he sleeps in
    # the land beside the road: an even seat, no steps; open to the sea where the road looks at it
    o = np.maximum(r - 8, 0); cap = road - .5 + .62 * o + np.maximum(o - 45, 0) * .6; h = np.where(r < 200, h - np.maximum(h - cap, 0) * S(200, 90, r), h)
    for a, b, l, rt, up in plan.LEVELS: k = S(a - 45, a, m) * S(b + 45, b, m) * np.where(side > 0, S(rt + 40, rt, r), S(l + 40, l, r)); h = h + (road + up - h) * k
    for m0, off, rad, up in plan.PADS: p = at(m0); g = R.g[int(np.clip(m0 * R.d[-1] / way.END / 5, 0, len(R.P) - 1))]; d = np.hypot(X - p[0] - g[1] * off, Y - p[1] + g[0] * off); h = h + (p[2] + up - h) * S(rad + 26, rad, d) * S(10, 15, r)
    return h + (road - .5 - h) * S(16, 10.5, r), sea


def near_land():
    import build_terrain_grid as B
    n, west = ll(W, N); so, ea = ll(E, SO); nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h, sea = shape(X, Y, base(X, Y).reshape(X.shape)); h = np.round(h, 2); R = road_line(); pts = np.array([ll(x, y) for x, y in R.P[::2, :2]])
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('olympus', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, sea.astype(np.uint8), [])
    except IndexError as e: print('(report skipped)', e)


def far_land():
    from olympus import mountain
    d = json.loads(_git('routes/scenes/olympus-far.json')); n, c = d['n'], d['cellM']; x0, y0 = xy(d['center'][0], d['center'][1]); v = (np.arange(n) - (n - 1) / 2) * c; X, Y = np.meshgrid(v + x0, v[::-1] + y0); h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']
    nl = (X > W + 100) & (X < E - 100) & (Y > SO + 100) & (Y < N - 100); h[nl] = height(X[nl], Y[nl]); r = np.hypot(X - PEAK[0], Y - PEAK[1]); h = np.where(nl, h, h - np.maximum(h - 1700, 0) * .5 * S(14000, 7000, r)); B_ = mountain.BOX
    XX, YY, H, *_ = mountain.heights(); b = (X - PEAK[0] > B_[0] + 300) & (X - PEAK[0] < B_[1] - 300) & (Y - PEAK[1] > B_[2] + 300) & (Y - PEAK[1] < B_[3] - 300); s = ndimage.maximum_filter(ndimage.gaussian_filter(H, 3), 11); h[b] = np.maximum(h[b], ndimage.map_coordinates(s, [(Y[b] - PEAK[1] - B_[2]) / mountain.CELL, (X[b] - PEAK[0] - B_[0]) / mountain.CELL], order=1) - 60)
    d.update(h=base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(), note='GENERATED by tools/olympus/land.py: the survey, the mountain of the gods in its place'); d['snow'] = [2100., 2700.]; json.dump(d, open(os.path.join(ROOT, 'routes/scenes/olympus-far.json'), 'w'), separators=(',', ':')); print('far', n, h.max())


if __name__ == '__main__': near_land(); baked.cache_clear(); far_land()
