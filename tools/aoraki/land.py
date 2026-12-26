#!/usr/bin/env python3
"""The land: the survey's valley as it stood in the game (BASE, read from git), then the mountain ten kilometres nearer, the peaks before and beside it let down, Pukaki's bed dug, the Tasman's gravel brought to the road, a tarn, a terrace with a lake under the glacier past the finish.
One run writes everything, from BASE each time: routes/scenes/aoraki-terrain.grid.bin.gz and routes/scenes/aoraki-far.json.      python3 tools/aoraki/land.py [--near]      (network once for the far land: AWS Terrain Tiles, kept in tools/.cache)"""
import base64, functools, json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aoraki import plan
from aoraki.plan import ll, xy, S, KX, KY, ROOT, PEAK
from jokulsarlon.land import Line, soft, inside, noise
BASE = '07d7ac0'      # the commit whose baked ground this one is made from (the survey with tools/relief.py's ribs)
W, E, SO, N = -11500., 9150., -8990., 35500.; CELL = 10.; CACHE = os.path.join(ROOT, 'tools/.cache')
CFG = {'coarseM': 40, 'fineM': 1000, 'fineCellM': 10, 'floorM': -45}


@functools.lru_cache(None)
def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])


def base(X, Y):
    p = os.path.join(CACHE, 'aoraki-base.npz')
    if os.path.exists(p): q = np.load(p); return q['h'].astype(float), q['lake']
    import tempfile
    from citylib.grid_edit import Grid
    with tempfile.NamedTemporaryFile(suffix='.gz') as f: f.write(subprocess.run(['git', 'show', f'{BASE}:routes/scenes/aoraki-terrain.grid.bin.gz'], cwd=ROOT, capture_output=True, check=True).stdout); f.flush(); G = Grid(f.name)
    H = G.H; F = H['fine']; la, lo = ll(X, Y); j = np.clip((H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1), 0, F['ny'] - 1); i = np.clip((lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1), 0, F['nx'] - 1); st = H['coarse']['step']; h = ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest')
    near = np.zeros(h.shape); B = {b: k for k, b in enumerate(F['blocks'])}; a, b = (j // F['block']).astype(int), (i // F['block']).astype(int); k = a * F['bnx'] + b
    for q in np.intersect1d(np.unique(k), list(B)): m = k == q; h[m] = ndimage.map_coordinates(G.fine[B[q]], [(j - a * F['block'])[m], (i - b * F['block'])[m]], order=1)
    L = H['lakes']; ids = np.repeat(L['rle'][1::2] if False else L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); lake = (ndimage.map_coordinates((ids == 1).astype(float), [j / (F['ny'] - 1) * (L['ny'] - 1), i / (F['nx'] - 1) * (L['nx'] - 1)], order=1, mode='nearest') > .5) & (Y < 9000); os.makedirs(CACHE, exist_ok=True); np.savez_compressed(p, h=h.astype(np.float32), lake=lake); return h, lake


def river(R):
    """the Tasman's gravel: x, y, half width, height of its bed, downstream; between plan.BRAIDS' metres it lies beside the road, below them where plan.BELOW says, on the valley's own floor"""
    P = []
    for m, off, half, down in plan.BRAIDS: i = int(np.clip(m / 5, 0, len(R.P) - 1)); g = R.g[i]; P.append((R.P[i, 0] + g[1] * off, R.P[i, 1] - g[0] * off, half, R.P[i, 2] - down))
    z = P[-1][3]; n = len(plan.BELOW); P += [(x, y, h, z + (plan.LAKE + 1.2 - z) * ((k + 1) / n) ** .85) for k, (x, y, h) in enumerate(plan.BELOW)]
    q = soft(np.array(P), 25); q[:, 3] = np.minimum.accumulate(ndimage.gaussian_filter1d(q[:, 3], 6, mode='nearest')); return q


def tarn(R): return beside(R, plan.TARN)
def beside(R, ring): return np.array([(R.P[int(m / 5), 0] + R.g[int(m / 5)][1] * o, R.P[int(m / 5), 1] - R.g[int(m / 5)][0] * o) for m, o in ring])


def shape(X, Y, h, lake):
    from aoraki import mountain
    R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]; km = m / 1000; right = r * side
    # the ranges on both sides of the new mountain stay lower than it; before it nothing stands higher than a sill
    k = S(-2600, -4600, X) * S(23500, 27500, Y); h = h - np.maximum(h - 1500, 0) * .52 * k; k = S(1500, 3000, X) * S(26500, 29500, Y); h = h - np.maximum(h - 1400, 0) * .45 * k
    rough = 1 + .30 * noise(X, Y, 900, 31) + .16 * noise(X, Y, 330, 32)
    for m0, sill, wide in ((9500, 3.1, 9), (14200, 3.2, 10), (17000, 3.3, 11), (20300, 3.6, 12), (23500, 4.0, 14), (25000, 4.2, 16), (26400, 4.2, 20), (27950, 3.2, 30)):
        ex, ey, ez = R.P[min(int(m0 / 5), len(R.P) - 1)][:3]; dx, dy = X - ex, Y - ey; d = np.hypot(dx, dy); a = np.degrees(np.arctan2(dx, dy)) - math.degrees(math.atan2(PEAK[0] - ex, PEAK[1] - ey)); a = np.abs((a + 180) % 360 - 180); lid = ez + 2 + d * np.tan(np.radians(np.minimum(sill * rough + np.maximum(a - wide, 0) * 1.7, 60))); on = S(500, 1100, d) * (dy > 0) * S(75, 55, a) * (Y > 20000); h = h - np.maximum(h - lid, 0) * on * .93
    b = Y > 24000; low = np.full(h.shape, -1e9); low[b] = mountain.under(X[b], Y[b]); h = np.where(low > h, low, h); foot = low > 700
    # Pukaki: a deep bed (the engine heaves the ground a little away from the road: a shallow one came through the water; under 25 m the game takes it for a gorge and draws no lake), an even shore
    ids = np.zeros(h.shape, np.uint8); dw = ndimage.distance_transform_edt(lake) * CELL; ds = ndimage.distance_transform_edt(~lake) * CELL; lv = plan.LAKE
    h = np.where(lake, lv - 2 - np.minimum(dw * .35, 22), np.where(ds < 90, np.maximum(np.minimum(h, lv + .8 + ds * .30 + np.maximum(ds - 40, 0) * .6), lv + .6), h)); ids[lake] = 1
    # the road's own land: an even fall to the lake, no steps
    o = np.maximum(r - 8, 0); cap = road - .5 + .32 * o + np.maximum(o - 60, 0) * .5; h = np.where((r < 220) & (km < 25), h - np.maximum(h - cap, 0) * S(220, 90, r), h)
    fall = S(.1, .4, km) * S(3.7, 3.3, km) * (side > 0); h = h - np.maximum(0, h - np.maximum(road - .6 - .24 * np.maximum(r - 11, 0), lv + 1.2)) * fall * S(420, 260, r) * ~lake
    # the moraine: heaps of boulder clay on both sides, a cutting where the road breaks through its crest
    heap = 9 * np.maximum(0, noise(X, Y, 120, 41) + .10) ** 1.1 + 3.2 * noise(X, Y, 46, 42); h = h + heap * S(10.2, 10.9, km) * S(13.9, 13.2, km) * S(17, 60, r) * S(900, 500, r)
    cut = S(11620, 11740, m) * S(12420, 12280, m); wall = road - .4 + np.clip((r - 9.5) * 1.05, 0, 11.5 + 3.5 * noise(X, Y, 70, 43)) + np.maximum(r - 40, 0) * .04; h = np.where((r < 95) & (r > 8), h + (np.maximum(h, wall) - h) * cut * S(95, 50, r) * np.where(side > 0, S(12000, 11900, m), 1), h)
    # the river
    q = river(R); L = Line(q); d, al, _, V = L.near(X, Y); half, z = V[..., 2] + 14 * noise(X, Y, 140, 51), V[..., 3]; end = S(0, 500, al) * S(L.d[-1], L.d[-1] - 500, al); bed = z + .15 * noise(X, Y, 60, 52); k = S(half + 70, half + 2, d) * S(16, 48, r) * end * ~lake; h = h + (bed + np.maximum(d - half, 0) * .06 - h) * k
    bank = (side > 0) & (r < 260) & (km > 13.9) & (km < 17.2); h = np.where(bank & (d > half * .9), np.minimum(h, np.maximum(road - .55 - .21 * np.maximum(r - 10, 0), z)), h)
    # the tarn that mirrors the mountain
    ring = tarn(R); w = inside(X + 14 * noise(X, Y, 110, 61), Y + 14 * noise(X, Y, 110, 62), ring) & (r > 17); lt = plan.TARN_LEVEL; di = ndimage.distance_transform_edt(w) * CELL; do = ndimage.distance_transform_edt(~w) * CELL; h = np.where(w, lt - 1.2 - np.minimum(di * .16, 14), np.where(do < 160, h + (np.clip(h, lt + .35 + do * .010, lt + .5 + do * .085) - h) * S(160, 70, do) * S(9, 14, r), h)); ids[w] = 2
    # level ground: the airfield, the village along the road
    for a, b, l, rt, up in plan.LEVELS: k = S(a - 45, a, m) * S(b + 45, b, m) * np.where(side > 0, S(rt + 45, rt, r), S(l + 45, l, r)); h = h + (road + up - h) * k * ~w
    for m0, o, rad, up in plan.PADS: i = int(m0 / 5); g = R.g[i]; d = np.hypot(X - R.P[i, 0] - g[1] * o, Y - R.P[i, 1] + g[0] * o); h = h + (R.P[i, 2] + up - h) * S(rad + 20, rad, d) * S(10, 15, r)
    # past the finish the terrace ends: the outwash plain, the lake under the ice
    ex, ey, ez = R.P[-1][:3]; dy = Y - ey; cx = X - ex + 40 * noise(Y, 0 * Y, 300, 71); plain = ez - 27 - 7 * S(100, 1500, dy) + 2.4 * noise(X, Y, 150, 72); edge = 34 + 9 * noise(X, 0 * X, 120, 73); k = S(edge, edge + 95, dy) * S(-1300, -900, cx) * S(1200, 800, cx) * ~foot; h = h + (np.minimum(h, plain) - h) * k; h = np.where((k > .5) & (h < plain - 6), plain - 6 + (h - plain + 6) * .2, h)
    lk = inside(X + 45 * noise(X, Y, 260, 74), Y + 45 * noise(X, Y, 260, 75), np.array(plan.ICELAKE)); into = _snout(X, Y); lk &= Y < 27900; li = plan.ICE_LEVEL; di = ndimage.distance_transform_edt(lk) * CELL; do = ndimage.distance_transform_edt(~lk) * CELL
    h = np.where(lk, np.minimum(h, li - 2 - np.minimum(di * .25, 22)), np.where((do < 200) & ~foot, h + (np.clip(h, li + .6 + do * .02, li + 1 + do * .16) - h) * S(200, 90, do), h)); ids[lk] = 3
    for sg in (-1, 1):      # old side moraines that lead the eye to the ice
        c = plan.ICE[0] + sg * (560 + .10 * (27800 - Y)); g = 58 * np.exp(-((X - c) / 95) ** 2) * S(26250, 26700, Y) * S(28700, 28100, Y) * (1 + .3 * noise(X, Y, 170, 76)); h = np.where(~lk, np.maximum(h, np.where(g > 3, ez - 34 + g, h)), h)
    # the walls beside the village: buttresses and gullies in place of one smooth face
    b = (Y > 20500) & (Y < 27200) & (X > -3600) & (X < 1500); hb = h[b.any(1)][:, b.any(0)]; from relief import ribs; rn = np.random.default_rng(5); g0 = np.gradient(ndimage.gaussian_filter(hb, 5), CELL); st = S(.55, 1.0, np.hypot(*g0)) * S(110, 260, r[b.any(1)][:, b.any(0)])
    for size, dp in ((260, .30), (120, .34)): g = np.gradient(ndimage.gaussian_filter(hb, size * .22 / CELL), CELL); q = ribs(hb.astype(np.float32), g[0].astype(np.float32), g[1].astype(np.float32), size, CELL, rn); hb = hb + np.where(q > 0, q * .5, q * 1.25) * size * dp * .5 * st
    h[np.ix_(b.any(1), b.any(0))] = hb
    # the road's seat
    h = h + (road - .5 - h) * S(16, 10.5, r); ids[r < 14] = 0; return h, ids


def _snout(X, Y): return Y - plan.ICE[1]


@functools.lru_cache(None)
def baked():
    from citylib.grid_edit import Grid
    return Grid(os.path.join(ROOT, 'routes/scenes/aoraki-terrain.grid.bin.gz'))


def height(x, y):
    """the baked ground, its fine blocks where there are any"""
    G = baked(); H, F = G.H, G.H['fine']; shape_ = np.shape(np.asarray(x) + np.asarray(y)); x, y = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))); la, lo = ll(x, y); j = np.clip((H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1), 0, F['ny'] - 1.001); i = np.clip((lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1), 0, F['nx'] - 1.001); st = H['coarse']['step']
    out = np.atleast_1d(ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest')); j, i = np.atleast_1d(j), np.atleast_1d(i); a, b = (j // F['block']).astype(int), (i // F['block']).astype(int); k = a * F['bnx'] + b
    if not hasattr(G, 'own'): G.own = {v: n for n, v in enumerate(F['blocks'])}
    for q in np.unique(k):
        if q in G.own: m = k == q; out[m] = ndimage.map_coordinates(G.fine[G.own[q]], [(j - a * F['block'])[m], (i - b * F['block'])[m]], order=1)
    return out.reshape(shape_) if shape_ else float(out[0])


def near_land():
    import build_terrain_grid as B
    n, west = ll(W, N); so, ea = ll(E, SO); nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h, ids = shape(X, Y, *base(X, Y)); R = road_line(); pts = np.array([ll(x, y) for x, y in R.P[::2, :2]])
    lakes = [{'id': i, 'level': lv, 'areaHa': round(float((ids == i).sum()) * CELL * CELL / 1e4, 1), 'name': nm} for i, lv, nm in ((1, plan.LAKE, 'Lake Pūkaki'), (2, plan.TARN_LEVEL, 'Birch Hill tarn'), (3, plan.ICE_LEVEL, 'Hooker Lake'))]
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('aoraki', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, ids, lakes)
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h, ids


def far_land(half=45000, cell=300):
    from citylib import dem
    p = os.path.join(ROOT, 'routes/scenes/aoraki-far.json'); d = json.load(open(p)); c = xy(-43.845973, 170.114881); n = 2 * half // cell + 1; v = (np.arange(n) - (n - 1) / 2) * cell; X, Y = np.meshgrid(v + c[0], v[::-1] + c[1]); la, lo = ll(X, Y); z = 11; NN = 2 ** z * 256; px = (lo + 180) / 360 * NN - .5; q = np.radians(la); py = (1 - np.log(np.tan(q) + 1 / np.cos(q)) / np.pi) / 2 * NN - .5; tiles = {}
    i, j = np.clip(px, 0, NN - 2).astype(int), np.clip(py, 0, NN - 2).astype(int); h = np.zeros(i.shape)
    for k in set(zip((i // 256).ravel().tolist(), (j // 256).ravel().tolist())): m = (i // 256 == k[0]) & (j // 256 == k[1]); h[m] = dem.tile_heights(z, *k)[j[m] % 256, i[m] % 256]
    h = np.maximum(h, 0); r = np.hypot(X - xy(-43.595, 170.1418)[0], Y - xy(-43.595, 170.1418)[1]); h = h - np.maximum(h - 1900, 0) * .55 * S(16000, 9000, r)      # (the old place: an ordinary range behind the new one)
    nl = (X > W + 100) & (X < E - 100) & (Y > SO + 100) & (Y < N - 100); g = height(X[nl], Y[nl]); h[nl] = g
    from aoraki import mountain
    XX, YY, H, *_ = mountain.heights(); b = (X - PEAK[0] > mountain.BOX[0] + 300) & (X - PEAK[0] < mountain.BOX[1] - 300) & (Y - PEAK[1] > mountain.BOX[2] + 300) & (Y - PEAK[1] < mountain.BOX[3] - 200); s = ndimage.maximum_filter(ndimage.gaussian_filter(H, 3), 13); h[b] = np.maximum(h[b], ndimage.map_coordinates(s, [(Y[b] - PEAK[1] - mountain.BOX[2]) / mountain.CELL, (X[b] - PEAK[0] - mountain.BOX[0]) / mountain.CELL], order=1) - 60)
    d.update(h=base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(), n=n, cellM=float(cell), note='GENERATED by tools/aoraki/land.py: the survey, Aoraki in its new place'); d['snow'] = [1250.0, 1700.0]; json.dump(d, open(p, 'w'), separators=(',', ':')); print('far', n, h.max())


if __name__ == '__main__':
    near_land(); baked.cache_clear()
    if '--near' not in sys.argv: far_land()
