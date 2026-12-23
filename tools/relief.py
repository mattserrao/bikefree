#!/usr/bin/env python3
"""The mountains' relief. [scenery, 20 Dec 2026]

The elevation tiles are soft: a 30 m radar picture or a smoothed survey, so a real gullied wall came out as a smooth lump.
(Owner: "improve landscape, mountains"; "real shape, some drama", peaks up to about a third taller.) This works on the baked
height grid, so it costs nothing while riding, and trees, crags, sheep and houses all stand on the same ground.

  python3 tools/relief.py <route> [<route> …]        reads the scene's "relief", rewrites routes/scenes/<id>-terrain.grid.bin.gz
  python3 tools/relief.py <route> --dry              only the numbers

  "relief": { "amount": 0–1.5 (the gullies), "drama": 0–0.35 (how much taller what stands above the road is), "sharpen": 0–1.5 (the real ridges and
              valleys, stronger), "gullyM": 420 (the widest gullies), "depth": .22 (how deep one is to its width), "clearM": [45, 260] (from no relief to all of it, from the road),
              "hold": [{lat, lon, radiusM}] (the land under a pinned sight keeps its own shape: tools/finish.py HOLD),
              "peaks": [{lat, lon, scale ≤ 1.5, radiusM}] (a named sight made taller above its own foot),
              "spires": [{box: [south, west, north, east], aboveM, spacingM, riseM: [least, most], slope, seed}] (a wall of rock needles the survey has rounded: a pointed, ribbed spire on every
              crest and rib in the box above aboveM, spacingM apart — the Passu Cones), "lakeBedM": 7 (how deep the bed of a lake laid flat from the map goes) }

1. drama: the land above the road's own height near by, taller, from 250 m off the road, easing out again toward the box's edge, where the far land is real.
2. sharpen: the real shape against its own blur, at 100 and 350 m.
3. gullies: ribs running down the slope in four sizes, each size steered by the slope the larger ones have made, so they branch.
Never on the road's strip, on water, at the sea's edge, nor on flat ground (villages, fields, valley floors).

Run again after a change: it starts from the grid as it was before any relief (the header's "relief.from", that file's git blob),
so nothing is laid on twice. build_terrain_grid.py makes a new grid without relief: commit that one, then run this."""
import gzip, json, math, subprocess, sys
from pathlib import Path

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
git = lambda *a, **k: subprocess.run(['git', *a], cwd=ROOT, capture_output=True, check=True, **k).stdout
ease = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def unpack(raw):
    b = gzip.decompress(raw); n = int.from_bytes(b[4:8], 'little'); head = json.loads(b[8:8 + n]); at = 8 + n + (4 - (8 + n) % 4) % 4
    rows = lambda k: np.frombuffer(b, '<u2', head[k]['h']['$bin'][1] // 2, at + head[k]['h']['$bin'][0])
    return head, rows('coarse'), rows('fine')


def pack(head, coarse, fine):
    c, f = coarse.astype('<u2').tobytes(), fine.astype('<u2').tobytes(); head = {**head, 'coarse': {**head['coarse'], 'h': {'$bin': [0, len(c)]}}, 'fine': {**head['fine'], 'h': {'$bin': [len(c), len(f)]}}}
    j = json.dumps(head, separators=(',', ':'), ensure_ascii=False).encode(); pad = (4 - (8 + len(j)) % 4) % 4
    return gzip.compress(b'BFTG' + len(j).to_bytes(4, 'little') + j + b'\0' * pad + c + f, 9, mtime=0)


undiff = lambda d, n: np.cumsum(d.reshape(-1, n).astype(np.uint32), axis=1).astype(np.uint16)
diff = lambda a: np.diff(a.astype(np.int64), axis=1, prepend=0).astype(np.uint16)


def ribs(H, gy, gx, size, cell, rng):
    """One size of gullies: in every cell of a grid `size` wide a stripe pattern that runs down the slope there, blended with its neighbours'."""
    ny, nx = H.shape; g = np.hypot(gx, gy) + 1e-6; ux, uy = (-gy / g).astype(np.float32), (gx / g).astype(np.float32)      # (along the contour)
    Y, X = np.mgrid[0:ny, 0:nx].astype(np.float32) * (cell / size); Y, X = Y + 3.7, X + 9.1; iy, ix = np.floor(Y).astype(np.int32), np.floor(X).astype(np.int32)
    J = rng.random((2, int(Y.max()) + 5, int(X.max()) + 5), np.float32); out, W = np.zeros_like(H), np.zeros_like(H)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            dy, dx = Y - (iy + a + J[0][iy + a + 1, ix + b + 1]), X - (ix + b + J[1][iy + a + 1, ix + b + 1]); w = np.maximum(0, 1 - (dx * dx + dy * dy) / 2.25) ** 3
            out += w * np.cos((dx * ux + dy * uy) * 2 * math.pi); W += w
    return out / np.maximum(W, 1e-4)


def spires(H, sp, cell, north, west, mlat, mlon, d):
    """[Hunza, 22 Dec 2026] needles where the real crests are: on local tops of the softened land (so they stand in the mountain's own rows), in clusters with gaps between, some slim and tall, some stumps; ribs run from each tip
    down the wall, and the wall under them is cut by gullies that start between two tips."""
    R = np.random.default_rng(sp.get('seed', 1)); s, w, n, e = sp['box']; j0, j1, i0, i1 = int((north - n) * mlat / cell), int((north - s) * mlat / cell), int((w - west) * mlon / cell), int((e - west) * mlon / cell)
    B = H[j0:j1, i0:i1].copy(); g = ndimage.gaussian_filter(B, 45 / cell); far = ndimage.gaussian_filter(B, 420 / cell); gap = max(3, int(sp.get('spacingM', 320) / cell)); crest = g - far + ndimage.gaussian_filter(R.standard_normal(B.shape), 60 / cell) * 60 / cell * 6      # (a rib stands out from the wall round it; the noise breaks an even spacing)
    T = [tuple(t) for t in np.argwhere((crest == ndimage.maximum_filter(crest, gap)) & (g > sp['aboveM']) & (g - far > sp.get('standM', 20)))]; lo, hi = sp.get('riseM', (140, 420)); Y, X = np.mgrid[0:B.shape[0], 0:B.shape[1]].astype(np.float32); top = max((g[t] for t in T), default=1); reach = int(1700 / cell); out = B.copy()
    gro = ndimage.gaussian_filter(R.standard_normal(B.shape), 520 / cell); gro /= gro.std(); S_ = []      # (where they crowd)
    for j, i in T:
        c = gro[j, i]
        if c < -.45 and R.random() < .6: continue
        hgt = np.clip((g[j, i] - sp['aboveM']) / max(1, top - sp['aboveM']), 0, 1) ** .6; up = lo + (hi - lo) * hgt * np.clip(.52 + .30 * c + R.normal(0, .20), .10, 1.15); slim = R.uniform(1.3, 1.9) if up < .45 * hi else R.uniform(2.1, 3.0); S_.append((j, i, up, slim))
        for _ in range(R.integers(0, 3) if c > 0 else 0):      # its lesser neighbours, close by on the same crest
            a, q = R.uniform(0, 6.283), R.uniform(70, 150) / cell; u, v = int(j + math.sin(a) * q), int(i + math.cos(a) * q)
            if 0 <= u < B.shape[0] and 0 <= v < B.shape[1] and g[u, v] > g[j, i] - 130: S_.append((u, v, up * R.uniform(.45, .85), R.uniform(1.9, 2.7)))
    for j, i, up, sl in S_:
        a0, a1 = max(0, j - reach), max(0, i - reach); q = (slice(a0, j + reach), slice(a1, i + reach)); y, x = (Y[q] - j) * cell, (X[q] - i) * cell; tip = g[j, i] + up; lean = R.uniform(-.18, .18, 2); r = np.hypot(x, y); th = np.arctan2(y, x) + .0011 * r * R.choice((-1, 1)); k = R.integers(3, 6)
        f = .78 + .34 * np.abs(np.sin(th * k / 2 + R.uniform(0, 6.3))) ** .8 + .20 * np.abs(np.sin(th * (k + 2) / 2 + R.uniform(0, 6.3))) + lean[0] * np.cos(th) + lean[1] * np.sin(th); fall = sl * r * f / (1 + r / 1500) + .25 * np.maximum(0, r - 200)      # (steep at the tip, easing into the wall)
        out[q] = np.maximum(out[q], tip - fall)
    # gullies down the whole wall, deepest just under the tips
    for size, dp in ((300, .26), (150, .30), (84, .26)):
        g0 = ndimage.gaussian_filter(out, size * .20 / cell); gy, gx = np.gradient(g0, cell); t = np.hypot(gx, gy); r = ribs(out.astype(np.float32), gy.astype(np.float32), gx.astype(np.float32), size, cell, R); out = out + np.where(r > 0, r * .6, r * 1.3) * size * dp * .5 * ease(.35, 1.0, t) * ease(sp['aboveM'] - 1100, sp['aboveM'], g)
    edge = np.minimum(np.minimum(Y, B.shape[0] - 1 - Y), np.minimum(X, B.shape[1] - 1 - X)) * cell; k = ease(0, 700, edge) * ease(500, 1300, d[j0:j1, i0:i1]); H = H.copy(); H[j0:j1, i0:i1] = B + (out - B) * k; print(f"  spires: {len(S_)}, up to {(out - B).max():.0f} m"); return H


def relief(rid, dry=False):
    S = json.loads((ROOT / f'routes/scenes/{rid}.json').read_text()); cfg = {'amount': 1, 'drama': .25, 'sharpen': .7, 'gullyM': 420, 'depth': .22, 'clearM': [45, 260], **(S.get('relief') or {})}
    path = ROOT / S['terrainGridFile']; raw = path.read_bytes(); head, _, _ = unpack(raw); src = (head.get('relief') or {}).get('from')
    if src: raw = git('cat-file', 'blob', src)
    else: src = git('hash-object', str(path)).decode().strip(); git('cat-file', '-e', src)      # (it must be committed: there is no other copy to start from next time)
    head, cd, fd = unpack(raw); C, F = head['coarse'], head['fine']; B, R, st, base, scale = F['block'], F['block'] + 1, C['step'], head['base'], head['scale']
    co, fi = undiff(cd, C['nx']).astype(np.float32) * scale + base, undiff(fd, R).reshape(-1, R, R).astype(np.float32) * scale + base; ny, nx = F['ny'], F['nx']
    north, west, south, east = (head[k] for k in ('north', 'west', 'south', 'east')); mlat = 111320.; mlon = mlat * math.cos(math.radians((north + south) / 2)); cell = (north - south) * mlat / (ny - 1)
    # the whole box at the fine step
    yy, xx = np.minimum(np.arange(ny) / st, C['ny'] - 1), np.minimum(np.arange(nx) / st, C['nx'] - 1); H = ndimage.map_coordinates(co, np.meshgrid(yy, xx, indexing='ij'), order=3, mode='nearest').astype(np.float32); fine = np.zeros((ny, nx), bool)
    for k, b in enumerate(F['blocks']):
        j, i = b // F['bnx'] * B, b % F['bnx'] * B; h = fi[k][:ny - j, :nx - i]; H[j:j + h.shape[0], i:i + h.shape[1]] = h; fine[j:j + h.shape[0], i:i + h.shape[1]] = True
    H0 = H.copy()
    # the road, its height near by, and how far off it everything is
    from region_kit import line
    P = line(rid); road = np.ones((ny, nx), bool); e = np.zeros((ny, nx), np.float32); n = np.zeros((ny, nx), np.float32)
    for a, b in zip(P, P[1:]):
        for t in (0, .25, .5, .75):
            la, lo, el = (a[k] + (b[k] - a[k]) * t for k in range(3)); j, i = int(round((north - la) * mlat / cell)), int(round((lo - west) * mlon / cell))
            if 0 <= j < ny and 0 <= i < nx: road[j, i] = False; e[j, i] += el; n[j, i] += 1
    d, (nj, ni) = ndimage.distance_transform_edt(road, return_indices=True); d = (d * cell).astype(np.float32); q = 8
    near = (e / np.maximum(n, 1))[nj, ni][::q, ::q]; ref = ndimage.zoom(ndimage.gaussian_filter(near, 500 / cell / q), (ny / near.shape[0], nx / near.shape[1]), order=1)[:ny, :nx]
    ej, ei = np.ogrid[:ny, :nx]; edge = np.minimum(np.minimum(ej, ny - 1 - ej), np.minimum(ei, nx - 1 - ei)).astype(np.float32) * cell
    far = S.get('farLand'); keep = (ease(200, 3200, edge) if far else 1.)
    # water and the sea's edge stay as they are
    wet = np.zeros((ny, nx), bool); L = head.get('lakes')
    if L:
        ids = np.repeat(np.array(L['rle'][1::2]) * 0 + np.array(L['rle'][0::2]), L['rle'][1::2]).reshape(L['ny'], L['nx']) > 0
        wet |= ids[np.minimum((np.arange(ny) * (L['ny'] - 1) / (ny - 1)).round().astype(int), L['ny'] - 1)][:, np.minimum((np.arange(nx) * (L['nx'] - 1) / (nx - 1)).round().astype(int), L['nx'] - 1)]
    sea = bool(S.get('sea')) or S['terrain'] != 'real-mountain'; wet |= (H < .6) if sea else False
    dry_ = ease(25, 190, ndimage.distance_transform_edt(~wet) * cell).astype(np.float32) if wet.any() else 1.
    k = ease(*cfg['clearM'], d) * dry_ * keep
    H += cfg['drama'] * np.maximum(0, H0 - ref - 12) * ease(250, 1700, d) * dry_ * keep
    for pk in cfg.get('peaks', []):      # ([still rough, 21 Dec] a named sight that reads small: what it stands above its own foot, up to 1.5× — the owner's rule for sights)
        j, i = (north - pk['lat']) * mlat / cell, (pk['lon'] - west) * mlon / cell; R = pk.get('radiusM', 1800); sc = min(1.5, pk.get('scale', 1.3))
        Y, X = np.ogrid[:ny, :nx]; r = np.hypot(Y - j, X - i) * cell; foot = ndimage.gaussian_filter(H0, R / cell / 2)
        H += (sc - 1) * np.maximum(0, H0 - foot) * (1 - ease(R * .45, R, r)) * ease(250, 900, d) * dry_ * keep
    if cfg['sharpen']:
        for m, g in ((100, .55), (350, .45)): H += np.clip(H0 - ndimage.gaussian_filter(H0, m / cell), -.28 * m, .28 * m) * g * cfg['sharpen'] * k
    for sp in cfg.get('spires', []): H = spires(H, sp, cell, north, west, mlat, mlon, d)
    rng = np.random.default_rng(S.get('seed', 1)); size = cfg['gullyM']
    here = np.clip(1 + .42 * ndimage.zoom(ndimage.gaussian_filter(rng.standard_normal((ny // 16 + 2, nx // 16 + 2)), 4) * 14, (ny / (ny // 16 + 2), nx / (nx // 16 + 2)), order=1)[:ny, :nx], .35, 1.6).astype(np.float32)      # (some faces are cut deep, some hardly)
    while cfg['amount'] and size >= 48:
        s = size / cell; g0 = ndimage.gaussian_filter(H, max(1.2, s * .22)); gy, gx = np.gradient(g0, cell); t = np.hypot(gx, gy)
        r = ribs(H, gy, gx, size, cell, rng); r = np.where(r > 0, r, r * 1.25)                                         # (a gully is cut deeper than a rib stands up)
        a = size * cfg['depth'] * .5 * cfg['amount'] * ease(.12, .75, t) * (1 if size > 150 else 1 - ease(480, 860, d)) * here * (size / cfg['gullyM']) ** .3 * k; H += r * a; size *= .5
    for h in cfg.get('hold', []):      # ([sights] under a model that stands at its own height the land stays as it was, and eases into the relief over as far again)
        Y, X = np.ogrid[:ny, :nx]; r = np.hypot(Y - (north - h['lat']) * mlat / cell, X - (h['lon'] - west) * mlon / cell) * cell; H = (H0 + (H - H0) * ease(h['radiusM'], h['radiusM'] * 1.8, r)).astype(np.float32)
    if sea: H = np.where(wet, H0, np.maximum(H, np.minimum(H0, .8)))
    if cfg.get('lakeBedM') and L: H = np.where(wet, H0 - np.minimum(cfg['lakeBedM'], .06 * np.maximum(0, ndimage.distance_transform_edt(wet) * cell - 12)), H).astype(np.float32)      # (a lake laid flat from the map lies in its own ground: far off, where the land is drawn coarsely, it broke through the water)
    s0, s1 = (np.hypot(*np.gradient(v, cell)) for v in (H0, H)); up = H - H0
    print(f'{rid}: box {nx}×{ny}; top {H0.max():.0f} → {H.max():.0f} m; change within 45 m of the road {np.abs(up[d < 45]).max():.2f} m; 5–95 % {np.percentile(up, 5):.0f} … {np.percentile(up, 95):.0f} m; slope past 300 m, mean {s0[d > 300].mean():.2f} → {s1[d > 300].mean():.2f}, 99 % {np.percentile(s0[d > 300], 99):.2f} → {np.percentile(s1[d > 300], 99):.2f}')
    if dry: return H0, H, d, cell
    u = lambda v: np.clip(np.round((v - base) / scale), 0, 65535).astype(np.uint16); Hp = np.pad(H, ((0, R), (0, R)), mode='edge')
    nf = u(np.stack([Hp[b // F['bnx'] * B:b // F['bnx'] * B + R, b % F['bnx'] * B:b % F['bnx'] * B + R] for b in F['blocks']])).reshape(-1, R); jj, ii = np.minimum(np.arange(C['ny']) * st, ny - 1), np.minimum(np.arange(C['nx']) * st, nx - 1)
    out = pack({**head, 'relief': {'from': src, **cfg}}, diff(u(ndimage.uniform_filter(H, 3))[jj][:, ii]), diff(nf)); path.write_bytes(out); print(f'  {len(raw) // 1024} → {len(out) // 1024} KB')
    return H0, H, d, cell


if __name__ == '__main__':
    for rid in [a for a in sys.argv[1:] if not a.startswith('-')]: relief(rid, '--dry' in sys.argv)
