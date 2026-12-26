#!/usr/bin/env python3
"""The white mountain that closes the valley: Wakaywillque (Nevado Verónica) turned and moved into line with the road and raised to 6,200 m (owner, 26 Dec 2026). A pyramid of ice with fluted faces, long rock ridges, two lower heads.
One skin, only what the road can see of it; its foot is sunk into the survey's own mountains.      after ground.py:   python3 tools/vallesagrado/peak.py      → models/vallesagrado/peak.json"""
import base64, functools, gzip, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vallesagrado import land, way
BEAR, AWAY, TOP = math.radians(283.), 9500., 6200.; HX, HZ = land.xz(165, 0); PX, PZ = float(HX) + AWAY * math.sin(BEAR), float(HZ) - AWAY * math.cos(BEAR); AT = way.latlon(PX, PZ)
MIDY, K, CELL, SCALE = 4700., 8., 22., 50; BOX = (-4600, 4600, -900, 3700)      # (a: + right as the rider sees it; b: + towards him. The model is an eighth of its size.)
F_, R_ = (math.sin(BEAR), -math.cos(BEAR)), (math.cos(BEAR), math.sin(BEAR)); plan = lambda a, b: (PX + a * R_[0] - b * F_[0], PZ + a * R_[1] - b * F_[1])
S = land.S; rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
# crests: (a, b, height, how far its top is level)
CRESTS = [[(0, 0, 6200, 10), (260, 90, 5930, 8), (560, 160, 5690, 8), (900, 230, 5560, 14), (1250, 210, 5640, 8), (1560, 260, 5480, 10), (2000, 420, 5180, 14), (2600, 640, 4950, 20), (3300, 980, 4500, 30), (4300, 1500, 3900, 60)],
          [(0, 0, 6200, 10), (-230, 60, 5960, 8), (-520, 160, 5600, 8), (-820, 250, 5330, 8), (-1180, 280, 5400, 6), (-1420, 330, 5230, 10), (-1900, 560, 4900, 14), (-2600, 900, 4560, 24), (-3500, 1350, 4050, 40), (-4400, 1800, 3500, 60)],
          [(0, 0, 6200, 10), (40, 330, 5760, 8), (70, 700, 5330, 10), (120, 1100, 5010, 12), (100, 1600, 4620, 16), (180, 2300, 4100, 30), (240, 3300, 3400, 60)],
          [(900, 230, 5560, 14), (960, 700, 5080, 10), (1080, 1300, 4640, 14), (1200, 2200, 4050, 30), (1300, 3200, 3400, 60)],
          [(-820, 250, 5330, 8), (-880, 760, 4900, 10), (-960, 1400, 4420, 16), (-1100, 2300, 3850, 30), (-1200, 3300, 3300, 60)],
          [(2000, 420, 5180, 14), (2150, 1100, 4640, 16), (2350, 2100, 3950, 40)], [(-1900, 560, 4900, 14), (-2050, 1300, 4350, 18), (-2300, 2300, 3700, 40)]]


def noise(s, cells, seed): n = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(s), cells / 2.6, mode='wrap'); return n / (2.1 * n.std())


@functools.lru_cache(None)
def heights():
    from relief import ribs
    a = np.arange(BOX[0], BOX[1] + 1, CELL); b = np.arange(BOX[2], BOX[3] + 1, CELL); X, Y = np.meshgrid(a, b); s = X.shape; best = np.full(s, -1e9); warp = noise(s, 22, 71) * 70 + noise(s, 8, 72) * 26 + noise(s, 3.4, 73) * 9
    for line in CRESTS:
        P = np.array(line, float)
        for p, q in zip(P, P[1:]):
            n = max(4, int(np.hypot(*(q - p)[:2]) / 40))
            for t in np.linspace(0, 1, n, endpoint=False):
                c = p + (q - p) * t; d = np.hypot(X - c[0], Y - c[1]); e = np.maximum(0, d + warp * S(20, 260, d) - c[3]); best = np.maximum(best, c[2] - np.where(e < 260, 1.42 * e, 369 + 1.02 * np.minimum(e - 260, 700) + .62 * np.maximum(0, e - 960)))
    H = best.copy(); deep = np.zeros(s); R = np.random.default_rng(7)
    for size, dp in ((520, .15), (230, .24), (110, .30)):      # the flutes of the ice faces, gullies in the rock
        g = ndimage.gaussian_filter(H, size * .22 / CELL); gz, gx = np.gradient(g, CELL); t = np.hypot(gx, gz); r = ribs(H.astype(np.float32), gz.astype(np.float32), gx.astype(np.float32), size, CELL, R); k = S(.4, 1., t); H = H + np.where(r > 0, r * .5, r * 1.1) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * .4
    return X, Y, H, np.clip(deep, 0, 1)


def ground():
    from vallesagrado import ground as G; g = G.Grid(G.PATH); A = G.full(g); f = json.load(open(os.path.join(way.ROOT, 'routes/scenes/vallesagrado-far.json'))); n = f['n']; h = np.frombuffer(base64.b64decode(f['h']), '<i2').reshape(n, n).astype(float) + f['base']; cx, cz = way.xz(*f['center'])
    def at(x, z):
        la, lo = way.LA - z / way.K, way.LO + x / way.KX; inn = (la < g.H['north']) & (la > g.H['south']) & (lo > g.H['west'] + .001) & (lo < g.H['east']); far = ndimage.map_coordinates(h, [((z - cz) / f['cellM'] + (n - 1) / 2).ravel(), ((x - cx) / f['cellM'] + (n - 1) / 2).ravel()], order=1, mode='nearest').reshape(x.shape); return np.where(inn, G.sample(A, g.H, x, z), far)
    return at


def model(k):
    X, Y, H, deep = heights(); low = ground()(*plan(X, Y)); Z = np.maximum(H, low - 90); gy, gx = np.gradient(ndimage.gaussian_filter(Z, .7), CELL); wide, close = ndimage.gaussian_filter(Z, 400 / CELL), ndimage.gaussian_filter(Z, 90 / CELL); s = H.shape
    at = lambda f, x, y: ndimage.map_coordinates(f, [(y - BOX[2]) / CELL, (x - BOX[0]) / CELL], order=1, mode='nearest'); R = np.random.default_rng(3); a, b = X[::k, ::k].copy(), Y[::k, ::k].copy(); j = .24 * k * CELL; a[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape); b[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape)
    P = np.dstack([a, b, at(Z, a, b)]); keep = at(H, a, b) > at(low, a, b) - 30; I, J = np.nonzero(keep[:-1, :-1] | keep[1:, :-1] | keep[1:, 1:] | keep[:-1, 1:]); A, B, C, D = P[I, J], P[I, J + 1], P[I + 1, J + 1], P[I + 1, J]; T = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
    eyes = []
    for m in range(0, 19250, 700): dx, dz = way.X[way.idx(m)] - PX, way.Z[way.idx(m)] - PZ; eyes.append((dx * R_[0] + dz * R_[1], -(dx * F_[0] + dz * F_[1]), way.ele(m) + 10))
    eyes = np.array(eyes); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n *= np.sign(n[:, 2:3]); mid = T.mean(1); see = (((eyes[:, None] - mid[None]) * n[None]).sum(2) > 0).any(0); T = T[see]
    q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T[q[:, 2] < 0] = T[q[:, 2] < 0][:, ::-1]; x, y, z = T[..., 0], T[..., 1], T[..., 2]; N = np.stack([-at(gx, x, y), -at(gy, x, y), np.ones(x.shape)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-9; N = N * .5 + f[:, None] * .5; N /= np.linalg.norm(N, axis=2, keepdims=True)
    mx = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones((*x.shape, 3)); steep = np.hypot(at(gx, x, y), at(gy, x, y)); hollow = np.clip((at(wide, x, y) - z) / 420, -.6, 1) * .5 + np.clip((at(close, x, y) - z) / 60, -.7, 1) * .5; dp = at(deep, x, y)
    C = mx(one * rgb('#5d5148'), rgb('#83705f'), .5 + .5 * np.sin(z / 47 + x / 900 + np.sin(y / 400))); C = C * np.clip(1 - .35 * hollow - .3 * dp, .5, 1.2)[..., None]; line = z + 190 * at(noise(s, 11, 92), x, y) + 90 * at(noise(s, 4, 93), x, y)
    lie = S(4550, 5050, line) * S(2.5, 1.75, steep + .35 * at(noise(s, 5, 91), x, y) - .8 * S(5100, 5700, z)); lie = np.maximum(lie, S(.35, .7, dp) * S(4350, 4700, line) * .9); lie = S(.32, .58, lie); white = mx(one * rgb('#f3f6fa'), rgb('#a9c3de'), np.clip(.12 + 1.1 * hollow + .55 * dp, 0, .9)); C = mx(C, white, lie); C *= R.uniform(.98, 1.02, (len(T), 1, 1))
    px, pz = x * R_[0] - y * F_[0], x * R_[1] - y * F_[1]; V = np.stack([px, z - MIDY, pz], 2) / K; W = np.stack([N[..., 0] * R_[0] - N[..., 1] * F_[0], N[..., 2], N[..., 0] * R_[1] - N[..., 1] * F_[1]], 2)
    g = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); bad = (g * W.mean(1)).sum(1) < 0; V[bad] = V[bad][:, ::-1]; W[bad] = W[bad][:, ::-1]; C[bad] = C[bad][:, ::-1]; e = lambda q: base64.b64encode(q.tobytes()).decode(); assert np.abs(V).max() * SCALE < 32767
    return {'position': e(np.round(V.reshape(-1, 3) * SCALE).astype('<i2')), 'normal': e(np.round(W.reshape(-1, 3) * 127).astype('i1')), 'color': e(np.clip(C.reshape(-1, 3), 0, 255).astype('u1')), 'triangles': len(V)}


if __name__ == '__main__':
    A = {'vs_nevado_wornrock' + t: model(k) for t, k in (('', 3), ('-lod1', 3), ('-lod2', 3))}; A = {'vs_nevado_wornrock': A['vs_nevado_wornrock']}
    p = os.path.join(way.ROOT, 'models/vallesagrado/peak.json'); json.dump({'format': json.load(open(os.path.join(way.ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Valle Sagrado: the white mountain at the head of the valley — tools/vallesagrado/peak.py', 'assets': A}, open(p, 'w'), separators=(',', ':')); print({k: v['triangles'] for k, v in A.items()}, len(gzip.compress(open(p, 'rb').read(), mtime=0)) // 1024, 'kB zipped at', AT)
