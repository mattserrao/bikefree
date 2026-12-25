#!/usr/bin/env python3
"""[machupicchu treatment, 25 Dec 2026] The land shaped by hand, in the baked ground: the valley side of every hairpin leg falls from the road's edge (the survey left a level shelf there that hid the gorge), the ridge under the citadel,
the farming hill with the road's new end round it, Huayna Picchu and its smaller brother as the teeth they are, the heights behind them drawn back so that they stand against the sky; the far land for the phones likewise.
Run once on the committed files (it refuses a second time):   git checkout origin/main -- routes/scenes/machupicchu-terrain.grid.bin.gz routes/scenes/machupicchu-far.json && python3 tools/machupicchu/ground.py"""
import base64, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
from scipy.spatial import cKDTree
from citylib.grid_edit import Grid
from machupicchu import fall, land, way
S = land.S; PATH = os.path.join(way.ROOT, 'routes/scenes/machupicchu-terrain.grid.bin.gz'); FAR = os.path.join(way.ROOT, 'routes/scenes/machupicchu-far.json'); NOTE = 'tools/machupicchu/ground.py'
BENDS = [2006, 2456, 2851, 3511, 4131, 4719, 5269, 5819, 6279, 6614, 7114, 7559, 8019]
EASE = (7., 17.)      # (the scene's groundMesh.easeM: how the game lets the land come up to the road)


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=3, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


def shoulders(A, x, z, q):
    """Each leg of the climb sees over its edge: the land on its valley side is no higher than a line that falls at once; on its hill side it rises no steeper than rock stands, and no leg loses the ground it lies on."""
    legs = [1850] + BENDS + [8470]; h = A.copy(); bed = 1990 + .42 * np.maximum(0, q - 14); box = (np.abs(x - np.median(way.X[2000:8400])) < 700) & (np.abs(z - np.median(way.Z[2000:8400])) < 700); X, Z, H, bed = x[box], z[box], A[box], bed[box]; cap, floor, lim = np.full(X.shape, 1e9), np.full(X.shape, -1e9), np.full(X.shape, 1e9)
    for a, b in zip(legs, legs[1:]):
        m = np.arange(a + (0 if a == 1850 else 16), b - (0 if b == 8470 else 16)); t = cKDTree(np.c_[way.X[m], way.Z[m]]); r, i = t.query(np.c_[X, Z], distance_upper_bound=150); ok = np.isfinite(r); i = m[np.minimum(i, len(m) - 1)]; side = (X - way.X[i]) * -way.FZ[i] + (Z - way.Z[i]) * way.FX[i]; e = way.Y[i]
        up = 1 if np.median(sample(A, way.X[m] - way.FZ[m] * 30, way.Z[m] + way.FX[m] * 30)) > np.median(sample(A, way.X[m] + way.FZ[m] * 30, way.Z[m] - way.FX[m] * 30)) else -1; valley = side * up < 0; end = np.minimum(i - m[0], m[-1] - i); fade = S(0, 30, end)
        c = e - .5 - (.55 + .55 * fade) * np.maximum(0, r - 6.5); cap = np.where(ok & valley & (r < 150), np.minimum(cap, np.maximum(c + 60 * S(95, 150, r), np.minimum(bed, H))), cap); f = e - .5 - .35 * np.maximum(0, r - 6); floor = np.where(ok & (r < 16), np.maximum(floor, f), floor); lim = np.where(ok & ~valley & (r < 60), np.minimum(lim, e + .5 + 1.55 * np.maximum(0, r - 6.5) + 40 * S(38, 60, r)), lim)
    H = np.minimum(H, np.minimum(cap, lim)); h[box] = np.maximum(H, np.where(floor > -1e8, floor, -1e9)); return h


RIVER = np.array([way.xz(*p) for p in json.load(open(os.path.join(way.ROOT, 'tools/machupicchu/river.json')))])


def river(x, z):
    """metres to the middle of the Urubamba, and how far off it runs beside each metre of the road's first part"""
    P = np.concatenate([np.linspace(a, b, max(2, int(np.hypot(*(b - a)) // 2))) for a, b in zip(RIVER, RIVER[1:])]); t = cKDTree(P); return t.query(np.c_[np.ravel(x), np.ravel(z)])[0].reshape(np.shape(x)), t.query(np.c_[way.X, way.Z])[0]


def gorge(A, x, z):
    """The gorge's floor: a level bench right of the road for the town, the railway and the train, the bank falling to the river on the left, the far shore's wall beyond it. The survey is off by up to thirty metres down here."""
    r, m, side, e = way.near(x, z); q, R = river(x, z); i = np.clip(np.round(m).astype(int), 0, len(R) - 1); own = gaussian_filter(R, 25)[i]; bench = np.interp(m, [0, 420, 520, 1330, 1400, 1540, 1552, 1600, 1700], [44, 44, 17.5, 17.5, 26, 39, 12, 10, 8]); on = (m < 1690) & (r < 170); lev = e - .45
    right = np.clip(A, np.where(r < 60, lev, np.minimum(lev, A + S(110, 60, r) * 1e3)), lev + 1.25 * np.maximum(0, r - bench)); edge = np.interp(m, [0, 280, 292, 332, 345, 440, 470], [11, 11, 20, 20, 11, 11, 7.8]); edge = np.minimum(edge, own - 13); bank = lev - 5.2 * S(edge, np.maximum(edge + 2.5, own - 12), r); over = np.clip(A, lev - 5.2, lev - 5.2 + 1.5 * np.maximum(0, q - 15)); left = np.where(r < own, bank, over); h = np.where(side > 0, right, left); k = S(170, 120, r) * S(1690, 1640, m); nose = lev + 15 * S(18, 27, r) * S(74, 52, r) * S(1545, 1553, m) * S(1690, 1650, m); h = np.where((side > 0) & (m > 1545), np.maximum(h, nose), h); h = np.where(on, A + (h - A) * k, A)
    h = np.where(q < 160, np.clip(h, 1988.5, 1e4), h); return h, q


def sample(A, x, z):
    H = sample.H; la, lo = way.LA - np.asarray(z) / way.K, way.LO + np.asarray(x) / way.KX; return map_coordinates(A, [(H['north'] - la) / (H['north'] - H['south']) * (A.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (A.shape[1] - 1)], order=1, mode='nearest')


def summit(h, e, n, far=False):
    """The mountain top (land.py) laid into the survey's."""
    want = land.top(e, n); b = land.built(e, n); r, m, side, y = land.road(e, n); k = S(0, .5, b)      # under stone and lawn the ground lies a terrace's height lower: nothing of it shows between them
    low = want - land.STEP - 1.6; w = 1 - S(*EASE, r); on = (m > 8545) & (r < 40) & ((side > 0) | (n > land.RN[-1])); low = np.where(on & (w < .93), np.minimum(low, (want - land.STEP - .8 - w * (y - .65)) / np.maximum(1 - w, .07)), low); low = np.maximum(low, want - 26)
    soft = np.clip(1.5 * np.maximum.reduce([np.zeros_like(e), -e - 120, e - 150, -n - 300, n - 432]) / 90, 0, 1); blend = 1 - S(0, 1, soft); ring = np.where(far, want - 2, want - 2.4 * (b > 0)); out = h + (ring - h) * blend; out = out + (low - out) * k
    # below the terraces' foot the mountain falls away on both sides, as it does
    t, link = land.huayna(e, n); rough = 5 * np.sin(e / 17. + n / 41.) * np.cos(n / 23.) + 3 * np.sin(e / 7.3 - n / 9.1); d = np.hypot(e + 90, n - 830); peak = np.maximum(t, link) + rough * S(20, 60, d); g = S(430, 300, d)
    # the survey's own shapeless hump goes, down to a cone under the new peak
    base = np.minimum(h, np.maximum(peak, 2395 - .72 * np.maximum(0, d - 210))); out = out + (np.maximum(base, peak) - out) * g * S(425, 452, n) + 0; lk = S(425, 445, n) * S(770, 740, n) * (np.abs(e + 40) < 90); return np.where(lk > 0, np.maximum(out, link), out)


def behind(h, e, n):
    """What stands behind Huayna Picchu, seen from the end of the road, keeps below its shoulders: 14 degrees of sky on either side of the tooth."""
    x, y = e - 30, n + 12; d = np.hypot(x, y); az = np.degrees(np.arctan2(x, y)); k = S(24, 13, np.abs(az + 6)) * S(1150, 1700, d); line = 2447 + d * np.tan(np.radians(10.5)); return h + (np.minimum(h, line + .18 * np.maximum(0, h - line)) - h) * k


def corridors(h, x, z):
    r, m, *_ = way.near(x, z); return r, m


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    sample.H = H = G.H; A = full(G); ny, nx = A.shape; la = np.linspace(H['north'], H['south'], ny)[:, None]; lo = np.linspace(H['west'], H['east'], nx)[None]; x, z = way.xz(np.broadcast_to(la, A.shape), np.broadcast_to(lo, A.shape)); e, n = land.en(x, z)
    A0 = A; A, q = gorge(A, x, z); B = shoulders(A, x, z, q); B = B + (gaussian_filter(B, .7) - B) * (np.abs(B - A0) > .3); B = fall.bed(x, z, B, way.near(x, z)[0]); B = behind(B, e, n); w = (np.abs(e) < 620) & (n > -520) & (n < 1400); B[w] = summit(B[w], e[w], n[w]); print('lowest', (B - A0).min().round(1), 'highest', (B - A0).max().round(1))
    F, st, R, bl = H['fine'], H['coarse']['step'], G.R, H['fine']['block']; pick = lambda j, i: B[np.minimum(j, ny - 1), np.minimum(i, nx - 1)]; J, I = np.mgrid[0:G.coarse.shape[0], 0:G.coarse.shape[1]] * st; G.coarse = pick(J, I).astype(float)
    have = set(F['blocks']); more = [b for b in range(F['bnx'] * F['bny']) if b not in have and w[b // F['bnx'] * bl:, b % F['bnx'] * bl:][:bl, :bl].any()]; F['blocks'] = sorted(have | set(more)); jj, ii = np.mgrid[0:R, 0:R]; G.fine = np.stack([pick(jj + b // F['bnx'] * bl, ii + b % F['bnx'] * bl) for b in F['blocks']]).astype(float); print(len(have), 'fine blocks', len(more), 'more'); G.save(NOTE)
    d = json.load(open(FAR)); q = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(q, q).astype(float) + d['base']; c = (np.arange(q) - (q - 1) / 2) * d['cellM']; X, Z = np.meshgrid(c, c); e, n = land.en(*way.xz(d['center'][0] - Z / 110540, d['center'][1] + X / (111320 * np.cos(np.radians(d['center'][0]))))); print('far cell', d['cellM'])
    out = behind(h, e, n); w = (np.abs(e) < 620) & (n > -520) & (n < 1400); out[w] = summit(out[w], e[w], n[w], True); d['h'] = base64.b64encode(np.clip(np.round(out - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))
