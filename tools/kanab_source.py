#!/usr/bin/env python3
"""The Kanab routes' ground, far land and houses, from the squeezed free-ride map Out West (its country does not exist: the empty middles were cut out in Nov 2026, so nothing can be fetched for it). [grid replacements, 24 Dec 2026]

    python3 tools/kanab_source.py <route>      → routes/scenes/<route>-terrain.grid.bin.gz, -far.json · tools/.cache/osm-<route>/features.json (then: python3 tools/build_places.py <route>)

Reads tools/sources/outwest/ (that map's own files: it is gone from the app since v1.87.0). Don't run fetch_osm_corridor, build_terrain_grid or far_terrain_route on these routes: they would bring the real Kanab."""
import base64, gzip, json, os, shutil, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(ROOT, 'tools', 'sources', 'outwest'); rid = sys.argv[1]; SC = os.path.join(ROOT, 'routes', 'scenes', rid)
BENCH = {'kanab': [(2790, 78, 44, 3), (4150, 62, 40, 3.5), (9000, 84, 46, 4), (6000, -46, 26, None), (7450, -46, 26, None), (10050, 46, 26, None), (13400, 46, 26, None)],
         'buttevalley': [(2500, 46, 26, None), (5750, -46, 26, None), (11500, 46, 26, None), (15650, -46, 26, None), (19800, 0, 34, 0), (19710, 0, 34, 0)]}      # metre, metres to the right, radius, height over the road (None: the land's own there); the last four are ranches
KIND = {13: 'barn', 14: 'shed', 20: 'farm', 4: 'commercial', 5: 'commercial', 2: 'commercial'}


def ground():
    """The map's 24 m ground, with 8 m blocks along the road (a smooth curve through the map's own heights, and low gullies away from the road: slickrock and washes aren't flat)."""
    import re
    from scipy.ndimage import gaussian_filter, zoom
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import build_terrain_grid as B
    from outwest.ground import Ground
    G = Ground(); H, K, N = G.h, 3, 64; ny, nx = H.shape; fny, fnx = (ny - 1) * K + 1, (nx - 1) * K + 1
    P = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(f'{ROOT}/routes/parks/{rid}.gpx').read())]); fm = 8; rx, rz = (P[::3, 1] - G.w) / (G.e - G.w) * (fnx - 1), (G.n - P[::3, 0]) / (G.n - G.s) * (fny - 1)
    F = zoom(H, (fny / ny, fnx / nx), order=3, mode='nearest', grid_mode=False); R = np.random.default_rng(34); n = gaussian_filter(R.standard_normal(F.shape), 5); n2 = gaussian_filter(R.standard_normal(F.shape), 14)
    from scipy.ndimage import distance_transform_edt
    M = np.ones(F.shape, bool); M[np.clip(rz.round().astype(int), 0, fny - 1), np.clip(rx.round().astype(int), 0, fnx - 1)] = False; off = np.clip((distance_transform_edt(M) * fm - 30) / 60, 0, 1); gully = lambda q: -np.clip(1 - np.abs(q / q.std()) * 2.2, 0, 1)
    F = F + off * (1.3 * gully(n) + 2.6 * gully(n2))
    for m, o, r, up in BENCH.get(rid, ()):      # (a level bench for an arch, so many metres over the road)
        a, b = P[m // 10 - 1], P[m // 10 + 1]; dx, dy = (b[1] - a[1]) * 88800, (b[0] - a[0]) * 111320; q = np.hypot(dx, dy); la, lo = P[m // 10][0] - dx / q * o / 111320, P[m // 10][1] + dy / q * o / 88800
        cx, cz = (lo - G.w) / (G.e - G.w) * (fnx - 1), (G.n - la) / (G.n - G.s) * (fny - 1); Y, X = np.mgrid[0:fny, 0:fnx]; d = np.hypot(X - cx, Y - cz) * fm; t = np.clip((r + 45 - d) / 45, 0, 1); t = t * t * (3 - 2 * t); F = F * (1 - t) + (float(F[int(cz), int(cx)]) if up is None else float(G.at(*P[m // 10])) + up) * t
    bnx, bny = (fnx - 2) // N + 1, (fny - 2) // N + 1; Q = np.pad(F, ((0, bny * N + 1 - fny), (0, bnx * N + 1 - fnx)), mode='edge'); blocks, data = [], []
    for j in range(bny):
        for i in range(bnx):
            cx, cz = (i + .5) * N, (j + .5) * N
            if np.sqrt(np.min(np.maximum(np.abs(rx - cx) - N / 2, 0) ** 2 + np.maximum(np.abs(rz - cz) - N / 2, 0) ** 2)) * fm <= 800: blocks.append(j * bnx + i); data.append(Q[j * N:j * N + N + 1, i * N:i * N + N + 1])
    out = {'format': 'bikefree-terrain-grid-1', 'rowDelta': True, 'attribution': 'Elevation: AWS Terrain Tiles (USGS 3DEP, NOAA and others)', 'provenance': {'tool': 'tools/kanab_source.py', 'sources': ['tools/sources/outwest/outwest-ground.grid.bin.gz: AWS Terrain Tiles (USGS 3DEP), squeezed and shaped for the free-ride map Out West']},
           'north': G.n, 'west': G.w, 'south': G.s, 'east': G.e, 'base': B.BASE, 'scale': B.SCALE, 'floorM': -45, 'coarse': {'nx': nx, 'ny': ny, 'step': K, 'h': B.pack(H, -45)},
           'fine': {'cellM': fm, 'block': N, 'bnx': bnx, 'bny': bny, 'nx': fnx, 'ny': fny, 'blocks': blocks, 'h': B.pack(np.stack(data), -45)}}
    open(f'{SC}-terrain.grid.bin.gz', 'wb').write(B.pack_terrain_grid(out)); print(len(blocks), 'fine blocks')
    f = json.load(open(f'{C}/outwest-far.json')); f['snow'] = [9000.0, 9000.0]; json.dump(f, open(f'{SC}-far.json', 'w'), separators=(',', ':'))


def features():
    I = json.load(open(f'{C}/outwest-city.json')); (la0, lo0), U, u8 = I['origin'], I['unit'], base64.b64decode; out = []
    for f in sorted(os.listdir(f'{C}/outwest-city')):
        B = json.load(open(f'{C}/outwest-city/{f}'))['buildings']; st, xy, h = np.frombuffer(u8(B['starts']), '<u4'), np.frombuffer(u8(B['xy']), '<i2').reshape(-1, 2), np.frombuffer(u8(B['h']), '<u2')
        for k in range(B['count']):
            ring = [[round(la0 + p[0] * U, 6), round(lo0 + p[1] * U, 6)] for p in xy[st[k]:st[k + 1]].tolist()]
            if len(ring) > 2: out.append({'id': len(out) + 1, 'ring': ring + [ring[0]], 'tags': {'building': KIND.get(B['kind'][k], 'house')}})
    J = json.load(open(f'{C}/outwest.json')); L = []
    for e in J['edges']:
        la, lo = np.cumsum(e['lat']) * 1e-6, np.cumsum(e['lon']) * 1e-6; L.append({'pts': [[round(x, 6), round(y, 6)] for x, y in zip(la.tolist(), lo.tolist())], 'tags': {'highway': {'alley': 'service', 'plaza': 'footway'}.get(e.get('kind'), e.get('kind') or 'residential'), 'name': e.get('name', '')}})
    box = [36.98, -112.75, 37.22, -112.34]; A = [{'ring': [[box[0], box[1]], [box[0], box[3]], [box[2], box[3]], [box[2], box[1]], [box[0], box[1]]], 'tags': {'natural': 'scrub'}}]
    d = os.path.join(ROOT, 'tools', '.cache', f'osm-{rid}'); os.makedirs(d, exist_ok=True); json.dump({'buildings': out, 'areas': A, 'lines': L, 'points': [], 'provenance': {'tool': 'tools/kanab_source.py', 'sources': ['tools/sources/outwest (OpenStreetMap, ODbL)'], 'bbox': box}}, open(f'{d}/features.json', 'w')); print(len(out), 'houses', len(L), 'roads')


ground(); features()
