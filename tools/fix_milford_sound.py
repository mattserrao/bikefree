#!/usr/bin/env python3
"""[route audit, 23 Dec 2026] Milford Sound's water. The elevation tiles (AWS Terrain Tiles) hold most of the fiord as +230…+340 m: a rock wall stood where Mitre Peak's
reflection should be. The water's own outline is ESA WorldCover's (class 80, 10 m): inside it the ground becomes a shelving sea floor and the lake raster becomes the sound
(lake 1, level 0). The land round it is put right from Copernicus GLO-30. Run it after tools/build_terrain_grid.py milford; needs the network and rasterio.

    python3 tools/fix_milford_sound.py
"""
import gzip, json, os, struct, urllib.request
import numpy as np, rasterio
from rasterio.merge import merge
from rasterio.windows import from_bounds
from scipy import ndimage
from scipy.interpolate import griddata
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'routes/scenes/milford-terrain.grid.bin.gz')
COVER = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S45E165_Map.tif'


def alone(A, jump, most=400):
    idx = np.arange(A.size).reshape(A.shape); r, c = [], []
    for a, b, x, y in ((A[:, :-1], A[:, 1:], idx[:, :-1], idx[:, 1:]), (A[:-1], A[1:], idx[:-1], idx[1:])): m = np.abs(a - b) < jump; r.append(x[m]); c.append(y[m])
    r, c = np.concatenate(r), np.concatenate(c); lab = connected_components(coo_matrix((np.ones(len(r), np.int8), (r, c)), (A.size, A.size)), False)[1]; ok = ~np.isnan(A)
    return ndimage.binary_dilation((np.bincount(lab)[lab].reshape(A.shape) <= most) & ok, iterations=2) & ok


def fill(A, m):
    if not m.any(): return A
    out, good = A.copy(), ~m & ~np.isnan(A); rim = ndimage.binary_dilation(m, iterations=3) & good; out[m] = griddata(np.argwhere(rim), A[rim], np.argwhere(m), 'nearest')
    for _ in range(60): t = np.where(np.isnan(out), 0, out); w = (~np.isnan(out)).astype(float); k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]]); out[m] = (ndimage.convolve(t, k) / np.maximum(1, ndimage.convolve(w, k)))[m]
    return out


def main():
    raw = gzip.decompress(open(F, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); start = 8 + n + (4 - (8 + n) % 4) % 4; base, scale = H['base'], H['scale']
    def rows(q, w): o, l = H[q]['h']['$bin']; a = np.frombuffer(raw, '<u2', l // 2, start + o).reshape(-1, w); return (np.cumsum(a.astype(np.int64), 1) & 0xffff) * scale + base
    B = H['fine']['block']; R = B + 1; coarse = rows('coarse', H['coarse']['nx']); fine = rows('fine', R).reshape(-1, R, R).copy(); coarse = coarse.copy(); fnx, fny = H['fine']['nx'], H['fine']['ny']
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache', os.path.basename(COVER)); os.makedirs(os.path.dirname(here), exist_ok=True); os.path.exists(here) or urllib.request.urlretrieve(COVER, here)
    with rasterio.open(here) as src: C = src.read(1, window=from_bounds(H['west'], H['south'], H['east'], H['north'], src.transform), boundless=True, fill_value=0, out_shape=(fny, fnx), resampling=rasterio.enums.Resampling.nearest)
    # the ground's own height again, from the Copernicus 30 m model (© DLR/Airbus, provided under COPERNICUS by the EU and ESA)
    tifs = []
    for e in (167, 168): n = f'Copernicus_DSM_COG_10_S45_00_E{e}_00_DEM.tif'; t = os.path.join(os.path.dirname(here), n); os.path.exists(t) or urllib.request.urlretrieve(f'https://copernicus-dem-30m.s3.amazonaws.com/{n[:-4]}/{n}', t); tifs.append(rasterio.open(t))
    D = merge(tifs, bounds=(H['west'], H['south'], H['east'], H['north']))[0][0].astype(float); D = ndimage.zoom(D, (fny / D.shape[0], fnx / D.shape[1]), order=1, grid_mode=True, mode='nearest')[:fny, :fnx]; D = np.maximum(D, .8)
    largest = lambda m: (lambda q: q == 1 + int(np.argmax(np.bincount(q.ravel())[1:])))(ndimage.label(m)[0])      # (the sound is by far the largest water here)
    sea = largest(ndimage.binary_closing(C == 80, iterations=2)); assert .005 < sea.mean() < .3, sea.mean()
    # not up the rivers: what is left of the sound after a 25 m opening, let back out to its own shore
    core = largest(ndimage.binary_opening(sea, iterations=3)); sea &= ndimage.binary_dilation(core, iterations=4)
    off, land = ndimage.distance_transform_edt(sea) * 10, ndimage.distance_transform_edt(~sea) * 10; floor = -(1.2 + np.minimum(off * .12, 42))
    # within 1.5 km of the water the tiles are 200 m and more too high in places (the wharf's flats, the delta): there the ground is Copernicus's, with this grid's own relief (about 1.15 of it)
    def mend(h, j, i): t = D[j, i] * 1.15 + .4; return np.where(sea[j, i], floor[j, i], np.where((land[j, i] < 1500) & (h > D[j, i] * 1.35 + np.where(D[j, i] < 25, 10, 45)), t, h))
    st = H['coarse']['step']; J, I = np.mgrid[0:coarse.shape[0], 0:coarse.shape[1]]; c2 = mend(coarse, np.minimum(J * st, fny - 1), np.minimum(I * st, fnx - 1)); moved = int((np.abs(c2 - coarse) > 1).sum()); coarse = c2
    for k, b in enumerate(H['fine']['blocks']):
        j, i = np.mgrid[0:R, 0:R]; j = np.minimum(j + b // H['fine']['bnx'] * B, fny - 1); i = np.minimum(i + b % H['fine']['bnx'] * B, fnx - 1); fine[k] = mend(fine[k], j, i)
    # what still stands (or lies) alone: a few cells that jump 40 m from every neighbour are the same bad tiles, filled from the ground round them
    M = np.full((fny + B, fnx + B), np.nan); at = lambda b: (b // H['fine']['bnx'] * B, b % H['fine']['bnx'] * B)
    for k, b in enumerate(H['fine']['blocks']): j, i = at(b); M[j:j + R, i:i + R] = fine[k]
    lone = alone(M, 40); M = fill(M, lone)
    for k, b in enumerate(H['fine']['blocks']): j, i = at(b); fine[k] = M[j:j + R, i:i + R]
    q = M[np.minimum(J * st, fny - 1), np.minimum(I * st, fnx - 1)]; coarse = np.where(np.isnan(q), coarse, q); c3 = alone(coarse, 40 * st); coarse = fill(coarse, c3); print(int(lone.sum()), 'fine and', int(c3.sum()), 'coarse cells stood alone')
    L = H['lakes']; ids = np.concatenate([np.full(c, v, np.uint8) for v, c in zip(L['rle'][::2], L['rle'][1::2])]).reshape(L['ny'], L['nx']); Jl = np.linspace(0, fny - 1, L['ny']).round().astype(int); Il = np.linspace(0, fnx - 1, L['nx']).round().astype(int); w = sea[np.ix_(Jl, Il)]
    ids[(ids == 1) & ~w & ~ndimage.binary_dilation(w, iterations=2)] = 0; ids[w] = 1; L['list'][0]['areaHa'] = round(float((ids == 1).sum()) * .04, 1); L['list'] = [q for q in L['list'] if q['id'] == 1 or (ids == q['id']).any()]
    f = ids.ravel(); e = np.flatnonzero(np.diff(f)) + 1; e = np.concatenate([[0], e, [f.size]]); L['rle'] = [int(v) for a, b in zip(e, e[1:]) for v in (f[a], b - a)]
    def pack(a): q = np.clip(np.round((a - base) / scale), 0, 65535).astype(np.int64); return np.diff(q, axis=1, prepend=0).astype(np.int64).astype('<u2').tobytes()
    c, d = pack(coarse), pack(fine.reshape(-1, R)); H['coarse']['h'] = {'$bin': [0, len(c)]}; H['fine']['h'] = {'$bin': [len(c), len(d)]}; H['provenance']['mended'] = 'tools/fix_milford_sound.py: the sound from ESA WorldCover 2021 (CC BY 4.0), the shore from Copernicus GLO-30'
    js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = b'BFTG' + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4)
    with open(F, 'wb') as out: out.write(gzip.compress(head + c + d, 9, mtime=0))
    print(f'the sound: {sea.sum() * .01:.0f} ha, {moved} coarse cells mended, {os.path.getsize(F) // 1024} KB')


main()
