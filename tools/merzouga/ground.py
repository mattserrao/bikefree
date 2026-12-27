#!/usr/bin/env python3
"""[merzouga treatment, 26 Dec 2026] The land under the ride (plan.py): the survey made calm, its worn-down dunes taken off, a level bed along the road's new end, the lake's bed, and under the Erg Chebbi's own skin (dunes.py) the same dunes a little lower, so that nothing of the coarse land pokes through.
    python3 tools/build_terrain_grid.py merzouga && python3 tools/merzouga/ground.py      (it refuses a second time)      then dunes.py, paint.py"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from merzouga import plan as P, way as W
NOTE = 'tools/merzouga/ground.py'; PATH = os.path.join(W.ROOT, 'routes/scenes/merzouga-terrain.grid.bin.gz'); FAR = os.path.join(W.ROOT, 'routes/scenes/merzouga-far.json'); BASE = os.path.join(W.ROOT, 'tools/merzouga/base.bin.gz'); SM = P.SM
C = 80.      # the calm plain, stored once at cells of 80 m (base.bin.gz), so that the dunes, their colours and the land all stand on the same


def store(G):
    """the plain without its dunes: the survey's low ground, softened"""
    import gzip
    H = G.H; st = 2; g = G.coarse[::st, ::st]; low = ndimage.percentile_filter(g, 22, 15); low = ndimage.gaussian_filter(low, 5); x0, z0 = W.xz(H['north'], H['west']); x1, z1 = W.xz(H['south'], H['east']); ny, nx = g.shape
    F = H['fine']; q = H['coarse']['step'] * st; dx, dz = (x1 - x0) / (F['nx'] - 1) * q, (z1 - z0) / (F['ny'] - 1) * q; head = json.dumps({'x0': float(x0), 'z0': float(z0), 'dx': float(dx), 'dz': float(dz), 'nx': nx, 'ny': ny}).encode()
    open(BASE, 'wb').write(gzip.compress(len(head).to_bytes(4, 'little') + head + np.round(low * 20).astype('<i2').tobytes(), 9, mtime=0)); print('the plain', low.min().round(), low.max().round(), os.path.getsize(BASE) // 1024, 'KB')


_B = None
def plain(x, z):
    """the calm plain's height at places"""
    global _B
    if _B is None:
        import gzip
        b = gzip.decompress(open(BASE, 'rb').read()); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); _B = h, np.frombuffer(b, '<i2', h['nx'] * h['ny'], 4 + n).reshape(h['ny'], h['nx']) / 20.
    h, a = _B; return ndimage.map_coordinates(a, [(np.asarray(z) - h['z0']) / h['dz'], (np.asarray(x) - h['x0']) / h['dx']], order=1, mode='nearest')


def floor(x, z, survey=None):
    """what the sand and the stones lie on: the survey by the road and in the gravel country, the calm plain further on; level by the camp; the lake's bed"""
    r, m, side, road = W.near(x, z); cal = plain(x, z); s = cal if survey is None else survey; k = np.maximum(SM(16500, 21500, m), SM(5000, 9000, r)); out = s + (cal - s) * k
    bed = road - .12 + .35 * P.noise(x, z, 90, 4) * SM(10, 40, r); wide = np.where(m > P.TURN - 300, 420., np.where(m > 21000, 150., 60.)); out = out + (bed - out) * SM(wide, wide * .22, r)      # (the road's own height carries out over the plain)
    lx, lz, l, w, a, lev = P.lake()
    if np.min(np.hypot(x - lx, z - lz)) < 1500: q = P.in_lake(x, z); shore = lev + .12 + np.maximum(-q, 0) * .012; out = np.where(q < 0, out + (np.minimum(out, np.maximum(shore, out - 3)) - out) * SM(-120, -10, q) * SM(6, 12, r), out); out = np.where(q >= -4, np.minimum(out, lev - np.interp(q, [-4, 0, 6, 30, 80], [-.10, .06, .25, .6, 1.4])), out); out = np.where((q < 0) & (q > -160), np.maximum(out, lev + np.interp(q, [-160, -4], [.5, .1])), out)
    return out


_L = {}
def sand(x, z, r):
    """the dunes as the land has them: a little under their skin, more where the land is drawn in coarse cells"""
    D = P.raster()
    if not _L: _L.update({k: ndimage.minimum_filter(D, 2 * k + 1) for k in (2, 4, 8)})
    d = P.look(D, x, z); near = d - 1.3 * SM(.3, 2.5, d)
    if d.max() < .3: return near
    lo = [d, *(P.look(_L[k], x, z) for k in (2, 4, 8))]; t = np.interp(r, [150, 700, 1500, 3200], [0, 1, 2, 3]); i = np.clip(t.astype(int), 0, 2); low = np.choose(i, lo[:3]) * (1 - t + i) + np.choose(i, lo[1:]) * (t - i); return near + (np.maximum(0, low - 1.5) - near) * SM(150, 420, r) * SM(.3, 2.5, d)


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: run tools/build_terrain_grid.py merzouga first'
    if not os.path.exists(BASE) or '--base' in sys.argv: store(G)
    def fn(h, la, lo):
        la, lo = (np.broadcast_to(q, np.shape(h)).copy() for q in (la, lo)); x, z = W.xz(la, lo); r = W.near(x, z)[0]; s = ndimage.gaussian_filter(np.asarray(h, float), 1.2, mode='nearest') if h.shape[0] < 80 else np.asarray(h, float); return floor(x, z, s) + sand(x, z, r)
    G.each(fn); lakes(G); G.save(NOTE)


def lakes(G):
    """which cells are water: the lake after rain (20 m cells)"""
    H, F = G.H, G.H['fine']; st = 1; ny, nx = F['ny'], F['nx']; lx, lz, l, w, a, lev = P.lake(); la = H['north'] - np.arange(ny) / (ny - 1) * (H['north'] - H['south']); lo = H['west'] + np.arange(nx) / (nx - 1) * (H['east'] - H['west']); ids = np.zeros((ny, nx), np.uint8); X, _ = W.xz(np.full(nx, 31.2), lo); _, Z = W.xz(la, np.full(ny, -4.14))
    j, i = np.nonzero(np.abs(Z - lz) < l + 60)[0], np.nonzero(np.abs(X - lx) < l + 60)[0]; ids[np.ix_(j, i)] = P.in_lake(X[i][None], Z[j][:, None]) > .5; f = ids.ravel(); cut = np.r_[0, np.nonzero(np.diff(f))[0] + 1]; run = np.diff(np.r_[cut, f.size]); c, d = W.latlon(lx, lz)
    H['lakes'] = {'cellM': F['cellM'], 'nx': nx, 'ny': ny, 'rle': [int(v) for q in zip(f[cut], run) for v in q], 'list': [{'id': 1, 'level': lev, 'areaHa': round(float(ids.sum()) * F['cellM'] ** 2 / 1e4, 1), 'lat': c, 'lon': d, 'name': 'Dayet Srij'}]}; print('the lake', H['lakes']['list'])


def far():
    """the land beyond, for the horizon: 250 m cells, the erg a good way under its skin; the survey's own heights elsewhere"""
    f = json.load(open(os.path.join(W.ROOT, 'tools/merzouga/far-survey.json'))); n, c = f['n'], f['cellM']; A = np.frombuffer(base64.b64decode(f['h']), '<i2').reshape(n, n).astype(float); cx, cz = W.xz(*f['center'])
    N, K = 321, 280.; g = (np.arange(N) - (N - 1) / 2) * K; X, Z = np.meshgrid(cx + g, cz + g); s = ndimage.map_coordinates(A, [(Z - cz) / c + (n - 1) / 2, (X - cx) / c + (n - 1) / 2], order=1, mode='nearest') + f['base']; r = W.near(X, Z)[0]; inside = SM(17000, 9000, r); low = ndimage.gaussian_filter(ndimage.percentile_filter(s, 22, 7), 2.0)
    d = P.look(P.raster(), X, Z); mn = ndimage.minimum_filter(d, 3); h = s + (low - s) * inside; h = h + np.maximum(0, mn * .8 - 6) - 2.5 * (r < 9000); base = 636.; f.update(n=N, cellM=K, base=base, h=base64.b64encode(np.round(h - base).astype('<i2').tobytes()).decode()); json.dump(f, open(FAR, 'w'), separators=(',', ':'), ensure_ascii=False); print('far land', h.min().round(), h.max().round(), os.path.getsize(FAR) // 1024, 'KB')


if __name__ == '__main__': main(); far()
