#!/usr/bin/env python3
"""The limestone, sculpted: the cliffs along the whole new shore (coastline.py), the sea stacks (stacks.py), two arches. Beds hard and soft, buttresses and gullies, a foot cut in by the sea, red earth and turf on top. Three levels each.
Local axes: x east, y up, z south, metres; every rock's zero is the sea.      python3 tools/apostles/rock_kit.py      → models/apostles/rock.bin.gz (after cliffs.py; the scene's sculptedRock)"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from paine.ground import noise
from apostles import coastline
from apostles.stacks import STACKS, ARCHES, where
from apostles.way import Way
import vik.rock_kit as V
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'models/apostles/rock.bin.gz'); W = Way()
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); ST = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); mix = lambda a, b, k: a + (b - a) * np.asarray(k)[..., None]
BUSH = rgb('#5d6238'); PALE, GOLD, OCHRE, BROWN, SOIL, WET, TURF, TURF2 = map(rgb, ('#f4e6c4', '#ebcf9a', '#d8ac70', '#a98256', '#a8693f', '#4d4336', '#a09f56', '#aca25c'))


class File(V.File):
    def rock(s, name, x, z, y=0., reach=None): la, lo = W.ll(x, z); s.rocks.append({'name': name, 'at': [la, lo], 'y': y, **({'reachM': reach} if reach else {}), 'levels': []}); return s.rocks[-1]
    def faces(s, r, I): I = np.ravel(I).astype(np.int64); D = np.diff(I, prepend=0); wide = I.max() > 65000; q = r['levels'][0]; r['levels'].append({'v': q['v'], 'c': q['c'], 'i': [s.put(D.astype('<i4') if wide else ((D + 32768) % 65536 - 32768).astype('<i2')), len(I), 4 if wide else 2]})


# the beds, the same all along the coast: how far each stands out, its colour
R0 = np.random.default_rng(31); T = [-6.]
while T[-1] < 150: T.append(T[-1] + R0.uniform(1.6, 6.2) * (.62 if len(T) % 2 else 1.2))
T = np.array(T); HARD = np.array([R0.uniform(.35, 1.) if i % 2 else -R0.uniform(.15, .95) for i in range(len(T))]); TONE = [mix(PALE, GOLD, R0.uniform(0, .6)) if i % 2 else (mix(GOLD, OCHRE, R0.uniform(.3, 1)) if R0.random() > .25 else mix(OCHRE, BROWN, .55)) for i in range(len(T))]; TONE = np.array(TONE)


def beds(y):
    i = np.clip(np.searchsorted(T, y), 1, len(T) - 1); u = (y - T[i - 1]) / (T[i] - T[i - 1]); return HARD[i - 1] + (HARD[i] - HARD[i - 1]) * ST(0, .32, u), mix(TONE[i], TONE[i] * .80, ST(.74, 1, u))


def paint(col, y, top, u, g, side=None):
    """the rock's colour: beds, dark runs of water, wet foot, red earth under the turf"""
    n1, n2, n3 = noise(u, y * 2.2, 27, 71), noise(u, y * .12, 7.5, 72), noise(u, y * .5, 90, 73); c = col * (1 + .13 * n1 + .10 * n3)[..., None]; c = mix(c, BROWN * .8, ST(.30, .75, n2) * .42 * ST(4, 14, y)); c = c * (1 - .38 * np.clip(g, 0, 1))[..., None]; c = mix(c, WET, ST(5.2 + 1.8 * n1, .8, y) * .9); return mix(c, SOIL, ST(top - 7.5, top - 1.6, y + 1.6 * n1) * .72)




def ground():
    G = Grid(os.path.join(ROOT, 'routes/scenes/apostles-terrain.grid.bin.gz')); H, F = G.H, G.H['fine']; B = {b: k for k, b in enumerate(F['blocks'])}; st = H['coarse']['step']
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); la, lo = W.la0 - z / 111319.49, W.lo0 + x / W.kx; j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); out = ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest'); a, b = (j // F['block']).astype(int), (i // F['block']).astype(int); k = a * F['bnx'] + b
        for q in np.unique(k):
            if q in B: m = k == q; out[m] = ndimage.map_coordinates(G.fine[B[q]], [(j - a * F['block'])[m], (i - b * F['block'])[m]], order=1)
        return out
    return f


def walls(F, STEP=3.4, ROWS=26, PIECE=250.):
    """the cliffs, piece by piece along the shore"""
    h = ground(); L = coastline.line(W); on = L['cliff'] > .45; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); tot = 0; near = lambda x, z: W.tree.query(np.c_[x, z])[0]
    for a, b in zip(e[::2], e[1::2]):
        if L['u'][b - 1] - L['u'][a] < 60: continue
        n = max(1, round((L['u'][b - 1] - L['u'][a]) / PIECE)); cut = np.linspace(L['u'][a], L['u'][b - 1], n + 1); u = np.concatenate([np.linspace(p, q, int(round((q - p) / STEP)) + 1)[:-1] for p, q in zip(cut[:-1], cut[1:])] + [cut[-1:]]); at = lambda k: np.interp(u, L['u'], L[k]); x, z, nx, nz = at('x'), at('z'), at('nx'), at('nz'); q = np.hypot(nx, nz); nx, nz = nx / q, nz / q
        # as high as the land behind it
        top = ndimage.gaussian_filter1d(np.maximum(h(x - nx * 12, z - nz * 12), 2.5), 1.6) + .12; back = np.minimum(near(x, z) - 6.5, 15.); back = np.maximum(back, 6); hb = h(x - nx * back, z - nz * back); endk = ST(0, 26, np.minimum(u - u[0], u[-1] - u)); U = u[:, None]; k = np.linspace(0, 1, ROWS); lo = -3.
        Y = lo + (top[:, None] - lo) * k[None, :] ** 1.05; low = (Y + 3.5 * noise(U + 0 * Y, Y * 0, 210, 5) + .9 * noise(U + 0 * Y, Y, 38, 6)); o, col = beds(low); UU = np.repeat(U, ROWS, 1)
        big = 5.4 * noise(UU, Y * .25, 58, 11) + 2.6 * noise(UU, Y * .5, 21, 12) + 1.1 * noise(UU, Y * 1.3, 8.5, 13); gully = np.clip(1 - np.abs(noise(UU, Y * .10, 31, 14)) / .17, 0, 1) ** 1.5 * ST(.05, .5, k)[None, :]; H_ = np.maximum(top, 6)[:, None]
        cave = np.exp(-((Y - 3.) / 3.2) ** 2) * (1.6 + 5.5 * ST(.15, .55, noise(UU, Y * 0, 26, 15))); batter = (1 - k[None, :]) ** 1.4 * (2.5 + .07 * H_); fallen = 7 * ST(.35, .7, noise(UU, Y * 0, 47, 16)) * ST(.34, .04, Y / H_); size = ST(5, 26, H_)
        out = (3.2 + big * (.35 + .65 * size) + o * 1.5 * (.3 + .7 * size) + batter * size - gully * 5.2 * size - cave * size + fallen * size); out = out * endk[:, None] - 5 * (1 - endk[:, None]); out[:, -1] -= 1.6; out[:, -2] -= .5; room = near(x, z)[:, None] - 9; out = np.maximum(out, -np.maximum(room, 0) * .4)
        C = paint(col, Y, top[:, None], UU, gully * size); C[:, -1] = mix(C[:, -1], TURF2, np.full(len(u), .75)); rim = [(1.6, top + .25), (back * .3, top * .8 + hb * .2 + .22), (back * .6, top * .45 + hb * .55 + .14), (back, hb - 1.1)]; X, Z = x[:, None] + nx[:, None] * out, z[:, None] + nz[:, None] * out; tr = mix(np.repeat(TURF[None], len(u), 0), TURF2, np.clip(.5 + noise(u, u * 0, 14, 17), 0, 1)); worn = lambda s: mix(mix(tr, SOIL * 1.05, np.clip(noise(u, u * 0 + s, 23, 18) * 1.7 - .25, 0, .75)), BUSH, np.clip(noise(u, u * 0 + s * 3, 7.5, 19) * 2.6 - .7, 0, .85))      # (bare clay and low bushes in the turf)
        ins = np.minimum(out[:, -1], 0); PX, PY, PZ, PC = [X], [Y], [Z], [C]
        for ri, (d, y) in enumerate(rim): PX.append((x + nx * (ins - d))[:, None]); PZ.append((z + nz * (ins - d))[:, None]); PY.append(np.broadcast_to(y, u.shape)[:, None]); PC.append(worn(ri * 40.)[:, None])
        PX, PY, PZ, PC = (np.concatenate(q, 1) for q in (PX, PY, PZ, PC)); tot += len(u) * PX.shape[1]
        for j in range(n):
            i0, i1 = np.searchsorted(u, cut[j] - .01), np.searchsorted(u, cut[j + 1] - .01) + 1; s = slice(i0, i1); mid = (i0 + i1) // 2; ox, oz = float(x[mid]), float(z[mid]); r = F.rock(f'cliff{len(F.rocks)}_vrachosbeds', ox, oz); P = np.stack([PX[s] - ox, PY[s], PZ[s] - oz], -1)[::-1]; F.level(r, P.reshape(-1, 3), PC[s][::-1].reshape(-1, 3), grid=P.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [4, 5]}]
    print('walls', tot, 'corners')


def stack(seed, H, R, n=60, m=46):
    """one sea stack: (corners [n, m, 3], colours): longer one way, its beds level, gullied, a shoulder broken off, a cap of red earth and turf"""
    g = np.random.default_rng(seed); a = np.linspace(0, math.tau, n, endpoint=False); t = np.linspace(0, 1, m); A, K = np.meshgrid(a, t, indexing='ij'); per = lambda cell, s, stretch=1.: noise(np.cos(A) * R / cell * 1. + 50 + seed, np.sin(A) * R / cell + 50 + Y * stretch / cell, 1., s)
    f = g.integers(2, 5, 3); ph = g.uniform(0, 6.28, 3); rag = sum(np.cos(a * q + p) for q, p in zip(f, ph)) / 3; cutat, wide = g.uniform(0, 6.28), g.uniform(.5, .95); shoulder = np.exp(-(np.angle(np.exp(1j * (a - cutat))) / wide) ** 6) * g.uniform(.05, .16) * (g.random() < .6); top = H * (1 + .022 * rag - shoulder); body = .90
    kb = np.clip(K / body, 0, 1); Y = -4 + (top[:, None] + 4) * kb; low = Y + 2.2 * np.sin(A + seed) * .5 + .8 * np.cos(2 * A); o, col = beds(low); long = g.uniform(1.12, 1.6); sq = 1 / (np.abs(np.cos(A)) ** 2.9 + np.abs(np.sin(A)) ** 2.9) ** (1 / 2.9)
    lean = g.uniform(-.05, .05, 2); big = per(R * .95, seed + 1, .22); mid = per(R * .36, seed + 2, .45); fine = per(R * .15, seed + 3, 1.1); gul = np.clip(1 - np.abs(per(R * .6, seed + 4, .06)) / .16, 0, 1) ** 1.4; h = Y / H
    r = R * (.55 + .45 * sq) * (1.02 - .30 * np.clip(h, 0, 1) ** 1.2 + .10 * ST(.55, .9, h) * g.uniform(0, 1)) + R * (.20 * big + .11 * mid + .05 * fine) + o * (.8 + .022 * R) * 1.25 - gul * R * .16 * ST(.06, .4, h); r -= np.exp(-((Y - 3.4) / 3.4) ** 2) * R * .17; r += R * .10 * ST(.10, 0., h); r = np.maximum(r, R * .28)
    kt = np.clip((K - body) / (1 - body), 0, 1); r = r * np.sqrt(np.clip(1 - (kt * .999) ** 2.6, 0, 1)); Y = Y + (H * 1.012 - Y) * ST(0, .9, kt) + kt * .8 * mid; r = np.where(K >= 1, 0, r); q = math.sqrt(long); turn = g.uniform(0, 6.28); X, Z = np.cos(A) * r * q, np.sin(A) * r / q; X, Z = X * math.cos(turn) - Z * math.sin(turn), X * math.sin(turn) + Z * math.cos(turn); X, Z = X + lean[0] * Y, Z + lean[1] * Y; Y[:, -1] = Y[:, -1].mean(); X[:, -1] = X[:, -1].mean(); Z[:, -1] = Z[:, -1].mean()
    C = paint(col, Y, top[:, None], A * R, gul); C = mix(C, mix(np.broadcast_to(TURF, C.shape), TURF2, np.clip(.5 + mid, 0, 1)), ST(.12, .55, kt)); return np.stack([X, Y, Z], -1), C


def around(n, m, sa=1, sk=1, at=0):
    """the faces of a ring of n columns and m rows, every sa-th and sk-th kept, wound to look outwards"""
    I = list(range(0, n, sa)); K = [k for k in range(m) if k % sk == 0 or k >= m - 3]; I = np.array(I); J = np.roll(I, -1); out = []
    for c, d in zip(K[:-1], K[1:]): p, q = I * m, J * m; out.append(np.stack([p + c, q + d, q + c, p + c, p + d, q + d], 1).ravel())
    return np.concatenate(out) + at


def stacks(F):
    groups = {}; [groups.setdefault(s[4], []).append((i, s)) for i, s in enumerate(STACKS)]
    for name, S in groups.items():
        P = [where(W, s) for _, s in S]; ox, oz = (float(np.mean([p[k] for p in P])) for k in (0, 1)); r = F.rock(f'apostles_{name}_vrachosbeds', ox, oz, reach=6500); V_, C_, I = [], [], [[], [], []]; at = 0
        for (i, (m, right, H, R, _)), (x, z) in zip(S, P):
            v, c = stack(400 + i, H, R); n, k = v.shape[:2]; v = v + [x - ox, 0, z - oz]; V_.append(v.reshape(-1, 3)); C_.append(c.reshape(-1, 3)); [I[j].append(around(n, k, a, b, at)) for j, (a, b) in enumerate(((1, 1), (2, 2), (4, 4)))]; at += n * k
        F.level(r, np.concatenate(V_), np.concatenate(C_), I=np.concatenate(I[0])); [F.faces(r, np.concatenate(q)) for q in I[1:]]


def arch(F, i, m, right, half, high, turn, cells=(1.9, 3.0, 5.4)):
    """a block of the old cliff left out at sea, worn through: a gate the swell runs under"""
    from skimage.measure import marching_cubes
    x, z = W.xz(m, right); r = F.rock(f'arch{i}_vrachosbeds', x, z, reach=5000); yaw = math.radians(W.head(m) + turn - 90); ca, sa = math.cos(yaw), math.sin(yaw); gate = half * .12
    def field(X, Y, Z):
        o = beds(Y + 1.6 * noise(X, Z, 60, 5))[0]; w = noise(X + 9, Y * .4, 26, 81 + i) * 3.2 + noise(X + Z, Y, 9, 82 + i) * 1.2; end = 1 - .35 * ST(half * .5, half, np.abs(X)); body = np.maximum(np.abs(Z) - (high * .36 * end + .06 * (high - Y)), np.abs(X) - half + .10 * Y) + w - o * .9; body = np.maximum(body, (Y - high * (1 + .05 * np.sin(X / 11 + i)) + 9 * ST(half * .55, half, np.abs(X))) ); body = body + 2.6 * np.exp(-((Y - 3) / 3.2) ** 2)
        spring = high * .40; q = np.where(Y < spring, np.abs(X - gate) - half * .40, np.hypot(X - gate, (Y - spring) * 1.25) - half * .40) + noise(Z * 1.3, Y, 13, 83 + i) * 2 - o * .5; return np.maximum(body, -q)
    for c in cells:
        gx, gy, gz = np.arange(-half - 14, half + 14 + c, c), np.arange(-6, high + 8 + c, c), np.arange(-high * .7, high * .7 + c, c); X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij'); D = field(X, Y, Z)
        for s in (np.s_[[0, -1]], np.s_[:, -1], np.s_[:, :, [0, -1]]): D[s] = np.maximum(D[s], .5)
        D[:, 0] = np.maximum(D[:, 0], .5); P, I, N, _ = marching_cubes(D, 0., spacing=(c, c, c), gradient_direction='ascent'); P += [gx[0], gy[0], gz[0]]; a, y, b = P.T; f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); nn = np.zeros_like(P); [np.add.at(nn, I[:, k], f) for k in range(3)]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        col = beds(y + 1.6 * noise(a, b, 60, 5))[1]; C = paint(col, y, high, a + b, 0 * y); up = ST(.55, .8, nn[:, 1]) * ST(high * .72, high * .84, y); C = mix(C, mix(np.broadcast_to(TURF, C.shape), TURF2, np.clip(.5 + noise(a, b, 9, 84), 0, 1)), up); F.level(r, np.stack([a * ca - b * sa, y, a * sa + b * ca], -1), C, I=I)


if __name__ == '__main__':
    F = File(); walls(F); stacks(F); [arch(F, i, *q) for i, q in enumerate(ARCHES)]; F.save(OUT)
