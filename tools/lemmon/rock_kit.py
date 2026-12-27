#!/usr/bin/env python3
"""[lemmon treatment, 26 Dec 2026] The golden granite of the Catalinas, sculpted: hoodoos (columns of rounded blocks, each on the shoulders of the one below, joints dark between them, a cap that ought to have fallen long ago), domes and heaps of the same blocks.
A dozen shapes, each standing in two or three places (SPOTS): the packed file holds its corners once.      python3 tools/lemmon/rock_kit.py      → models/lemmon/rock.bin.gz (after land.py; the scene's sculptedRock)"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lemmon import plan, way as W
from lemmon.squeeze import ROOT, LAT0
from paine.ground import noise
import vik.rock_kit as V
OUT = os.path.join(ROOT, 'models/lemmon/rock.bin.gz'); SKIN = '_wornrock'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
GOLD, HONEY, PALE, SHADE, RUST, INK, LICHEN = map(rgb, ('#c39a62', '#ad7f4c', '#d8b988', '#7d6147', '#a8693c', '#57493d', '#8f9062'))
V.ll = lambda x, y: tuple(round(float(q), 7) for q in W.ll(x, y))


def column(R, H, G, lean=.05, cap=None):
    """blocks from the ground to the top: (x, y, z, half wide, half high, half deep, turned)"""
    out, y, x, z = [], -.4 * R, 0., 0.; a = G.uniform(0, 6.3)
    while y < H:
        t = max(0., y / H); r = R * (1.18 - .50 * t) * G.uniform(.82, 1.14); h = R * G.uniform(.34, .66) * (1.1 - .25 * t); out.append((x, y + h, z, r, h * 1.10, r * G.uniform(.80, 1.02), G.uniform(0, 1.57))); y += h * 1.82; x += math.cos(a) * lean * R + G.uniform(-.10, .10) * R; z += math.sin(a) * lean * R + G.uniform(-.10, .10) * R
    if cap: r = R * cap; out.append((x, y + r * .42, z, r, r * .5, r * .86, G.uniform(0, 1.57)))
    return out


def group(seed, spires, heap=0, wide=0., deep=0.):
    """spires: [(x, z, radius, height, cap)] on a foot of fallen blocks"""
    G = np.random.default_rng(seed); B = []
    for x, z, R, H, cap in spires: B += [(q[0] + x, q[1], q[2] + z, *q[3:]) for q in column(R, H, G, .06, cap)]
    for _ in range(heap): r = G.uniform(1.5, 4.2); B.append((G.uniform(-wide, wide), r * G.uniform(-.1, .45), G.uniform(-deep, deep), r, r * G.uniform(.55, .8), r * G.uniform(.7, 1.), G.uniform(0, 1.57)))
    return B


# name: blocks. The tallest, close to the road, first
SHAPES = {
    'gate': group(3, [(0, 0, 4.6, 25, 1.05), (7.5, 2.5, 3.6, 17, None), (-7, 3, 3.9, 14, .95), (2.5, 8.5, 4.4, 20, None), (-11.5, -1, 2.8, 8, None)], 12, 13, 8),
    'tower': group(5, [(0, 0, 5.2, 31, 1.12), (6.8, 4, 4.0, 20, None), (-6.5, 4.5, 3.5, 23, 1.0), (0, 9, 4.6, 16, None)], 10, 11, 10),
    'row': group(8, [(-19, 0, 3.7, 15, .95), (-11.5, 1.5, 4.2, 21, None), (-3.5, -.5, 3.9, 26, 1.1), (4.5, 1.5, 4.4, 19, None), (12.5, 0, 3.6, 23, 1.0), (19.5, 1.5, 3.6, 12, None)], 14, 22, 6),
    'pair': group(13, [(-4.5, 0, 3.6, 22, 1.08), (4.8, 1, 3.2, 16, None)], 8, 9, 6),
    'finger': group(21, [(0, 0, 3.0, 19, 1.25)], 6, 6, 5),
    'crown': group(34, [(0, 0, 5.4, 14, None), (8, -2, 4.4, 18, 1.0), (-8.5, -1, 4.6, 11, None), (3, 8, 5.0, 21, .95), (-5, 9, 4.2, 16, None)], 14, 14, 12),
    'balance': group(55, [(0, 0, 3.4, 6.5, 1.55), (6.5, 1.5, 3.0, 5, None)], 7, 8, 5),
    'heap': group(89, [(0, 0, 4.4, 5.5, None), (6.5, 1, 3.6, 4, None), (-6, 1, 3.8, 5, None)], 12, 11, 6),
    'dome': group(144, [(0, 0, 8.5, 9, None), (11, 2, 7.0, 7, None), (-11.5, 3, 7.4, 8, None), (2, 11, 8.0, 14, None)], 12, 18, 9),
}
CELLS = {'balance': (.7, 1.3, 2.6), 'heap': (.75, 1.4, 2.8), 'finger': (.75, 1.4, 2.8), 'dome': (1.15, 2.1, 4.0)}
# where they stand: shape, metre, side, how near its foot comes to the road's middle, how far let into the ground
SPOTS = [('tower', 14020, 1, 8.5, 1.0), ('pair', 13560, -1, 8, .8), ('heap', 13150, 1, 8, .8), ('finger', 12860, -1, 8, .6), ('crown', 14330, -1, 9, 1.2),
         ('balance', 14600, 1, 8, .6), ('row', 14830, 1, 7.6, 1.0), ('pair', 14930, -1, 8, .8), ('finger', 15080, 1, 8, .6), ('gate', 15230, 1, 7.2, .8), ('tower', 15236, -1, 8.5, .8), ('row', 15470, 1, 7.6, 1.0), ('balance', 15590, -1, 8, .5), ('crown', 15690, 1, 9, 1.0),
         ('gate', 15905, 1, 7.2, .8), ('finger', 15800, -1, 8, .6), ('pair', 15985, -1, 8, .6), ('tower', 16130, 1, 8.5, .8), ('heap', 16215, -1, 8, .8), ('row', 16365, 1, 7.6, 1.0), ('finger', 16452, -1, 8, .5), ('gate', 16590, -1, 7.2, .8), ('tower', 16630, 1, 8.5, .8), ('crown', 16850, 1, 9, 1.0), ('pair', 16905, -1, 8, .8), ('balance', 17070, -1, 8, .5),
         ('row', 15320, 1, 34, 1.0), ('crown', 15560, 1, 44, 1.2), ('tower', 15760, 1, 46, 1.0), ('pair', 15610, 1, 11, .8), ('tower', 15420, -1, 46, 1.0), ('crown', 15640, -1, 40, 1.0), ('pair', 15150, -1, 9, .8), ('heap', 14720, -1, 8, .8), ('gate', 14760, 1, 30, 1.0), ('finger', 15400, 1, 9, .6), ('row', 15990, 1, 9, 1.0), ('crown', 16040, 1, 40, 1.0), ('tower', 16060, -1, 52, 1.0), ('gate', 16260, 1, 14, .8), ('tower', 16440, 1, 26, 1.0), ('pair', 16500, 1, 9, .8),
         ('pair', 14890, 1, 8, .8), ('finger', 14985, -1, 8, .5), ('gate', 15120, 1, 16, .8), ('balance', 15345, -1, 9.5, .5), ('pair', 15530, 1, 8, .8), ('finger', 15745, 1, 8, .5), ('gate', 15460, 1, 32, 1.0), ('row', 15840, 1, 30, 1.0), ('pair', 16075, 1, 8, .6), ('tower', 16290, -1, 44, 1.0), ('pair', 16200, -1, 50, .8), ('finger', 16385, -1, 26, .5), ('balance', 16420, -1, 9, .5), ('crown', 16545, 1, 40, 1.0), ('gate', 16790, -1, 9, .8),
         ('tower', 15900, -1, 95, 1.0), ('gate', 15975, -1, 128, 1.0), ('crown', 15790, -1, 118, 1.0), ('row', 16030, -1, 92, 1.0), ('tower', 15840, -1, 165, 1.0), ('gate', 15700, -1, 88, 1.0), ('tower', 16120, -1, 120, 1.0),
         ('dome', 11070, 1, 21, 1.6), ('dome', 11160, 1, 21, 1.6), ('heap', 11097, 1, 19, .9), ('heap', 11134, 1, 19, .9), ('crown', 11082, 1, 34, 1.0), ('crown', 11150, 1, 34, 1.0),
         ('row', 16700, -1, 9, 1.0), ('finger', 16740, 1, 9, .6), ('tower', 16960, 1, 11, .8), ('gate', 14180, 1, 12, .8), ('row', 14440, 1, 10, 1.0), ('heap', 13760, 1, 8, .8), ('finger', 13360, -1, 9, .6), ('pair', 17230, 1, 10, .8), ('crown', 17300, -1, 118, 1.0), ('pair', 17180, -1, 128, .8), ('heap', 17600, -1, 15, .8), ('balance', 17470, -1, 100, .5), ('dome', 12050, 1, 13, 1.6), ('tower', 11930, -1, 30, 1.0), ('crown', 10080, -1, 24, 1.2),
         ('dome', 4790, 1, 8, 1.6), ('heap', 4900, -1, 8, .8), ('dome', 5330, -1, 8, 1.6), ('balance', 5480, 1, 8, .6), ('heap', 6150, 1, 8, .8), ('heap', 8480, -1, 8, .8), ('dome', 9140, 1, 8, 1.6), ('heap', 9820, -1, 8, .8), ('dome', 10420, 1, 8, 1.6), ('balance', 10880, -1, 8, .6), ('dome', 11620, 1, 8, 1.6), ('heap', 12150, -1, 8, .8), ('heap', 12420, 1, 8, .8),
         ('heap', 17560, 1, 8, .8), ('balance', 18150, 1, 8, .6), ('heap', 19420, 1, 8, .8), ('heap', 21420, 1, 8, .8), ('balance', 22620, -1, 8, .6), ('heap', 24080, 1, 8, .8),
         ('dome', 24900, 1, 8, 1.6), ('crown', 25210, -1, 9, 1.2), ('heap', 25330, 1, 8, .8), ('tower', 12560, -1, 26, 1.0), ('pair', 12640, -1, 9, .8), ('heap', 6480, 1, 8, .8), ('dome', 6560, -1, 9, 1.6), ('heap', 2380, -1, 8, .8), ('dome', 2980, 1, 9, 1.6), ('heap', 18560, 1, 8, .8), ('balance', 18620, 1, 9, .5), ('heap', 19330, -1, 9, .8),
         ('dome', 9410, -1, 9, 1.6), ('tower', 9560, -1, 10, 1.0), ('gate', 9610, 1, 9, 1.0), ('crown', 9720, 1, 9, 2.4), ('crown', 10680, -1, 9, 1.0), ('heap', 10770, -1, 8, .8), ('pair', 10850, -1, 9, .8), ('row', 11790, 1, 9, 1.0), ('crown', 11900, 1, 10, 1.0),
         ('finger', 16180, -1, 17, .6), ('pair', 16238, -1, 24, .8), ('row', 16250, -1, 60, 1.0), ('crown', 16190, -1, 40, 1.0), ('heap', 25680, 1, 8, .8)]
# the last lookout has its own hoodoos below it: shape, compass bearing from the end of the road, how far, sunk
LAST = [('gate', 303, 96, 1.), ('tower', 291, 128, 1.), ('pair', 317, 128, .8), ('row', 347, 108, 1.), ('tower', 357, 112, 1.), ('finger', 309, 74, .6)]


def field(B, X, Y, Z, seed):
    D = np.full(X.shape, 99.)
    for x, y, z, a, b, c, t in B:
        near = (np.abs(X - x) < a * 1.5 + 2) & (np.abs(Y - y) < b * 1.5 + 2) & (np.abs(Z - z) < max(a, c) * 1.5 + 2)
        if not near.any(): continue
        p, q, u = X[near] - x, Z[near] - z, Y[near] - y; ct, st = math.cos(t), math.sin(t); p, q = p * ct + q * st, -p * st + q * ct; k = 3.2
        d = ((np.abs(p) / a) ** k + (np.abs(u) / b) ** k + (np.abs(q) / c) ** k) ** (1 / k) - 1; D[near] = np.minimum(D[near], d * min(a, b, c))
    return D + .34 * noise(X + Z * .6, Y + Z * .3, 5.5, seed) + .16 * noise(X - Z * .7, Y * 1.2 + X * .2, 2.1, seed + 1)


def paint(P, n, seed):
    e, u, s = P.T; q = e * .8 + s * .6; t1, t2, t3 = noise(q, u + s * .4, 13, seed + 2), noise(q, u * .16, 3.4, seed + 3), noise(e + s, u * 2, 6, seed + 4)
    C = GOLD + (HONEY - GOLD) * np.clip(.35 + .9 * t1, 0, 1)[:, None]; C = C + (PALE - C) * (S(.05, .45, t3) * .5 + S(.5, .9, n[:, 1]) * .35)[:, None]; C = C + (RUST - C) * (S(.15, .45, -t1) * .35)[:, None]
    C = C + (INK - C) * (S(.22, .48, t2) * S(.6, .2, np.abs(n[:, 1])) * .45)[:, None]; C = C + (LICHEN - C) * (S(.2, .45, t3) * S(.1, .5, n[:, 1]) * .35)[:, None]; return C + (SHADE - C) * (S(-.15, -.75, n[:, 1]) * .55)[:, None]


def build(F, name, B, seed):
    from skimage.measure import marching_cubes
    A_ = np.array(B); lo = (A_[:, :3] - np.c_[A_[:, 3], A_[:, 4], A_[:, 3]]).min(0) - 2; hi = (A_[:, :3] + np.c_[A_[:, 3], A_[:, 4], A_[:, 3]]).max(0) + 2; lo[1] = -5.; out = []
    for c in CELLS.get(name, (1.05, 1.95, 3.7)):
        gx, gy, gz = (np.arange(lo[k], hi[k] + c, c) for k in range(3)); X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij'); D = field(B, X, Y, Z, seed)
        for k in (0, -1): D[k] = np.maximum(D[k], .5); D[:, k] = np.maximum(D[:, k], .5); D[:, :, k] = np.maximum(D[:, :, k], .5)
        A, I, _, _ = marching_cubes(D, 0., spacing=(c, c, c), gradient_direction='ascent'); A += [gx[0], gy[0], gz[0]]; f = np.cross(A[I[:, 1]] - A[I[:, 0]], A[I[:, 2]] - A[I[:, 0]]); vol = (A[I[:, 0]] * f).sum()
        if vol < 0: I = I[:, [0, 2, 1]]; f = -f
        I = I[A[I][:, :, 1].max(1) > -3.4]; keep = np.unique(I); new = np.zeros(len(A), int); new[keep] = np.arange(len(keep)); A, I = A[keep], new[I]; f = np.cross(A[I[:, 1]] - A[I[:, 0]], A[I[:, 2]] - A[I[:, 0]]); n = np.zeros_like(A); [np.add.at(n, I[:, k], f) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        mean = A
        for _ in range(max(1, round(1.7 / c))):
            N = np.zeros_like(A); k = np.zeros(len(A))
            for a, b in ((0, 1), (1, 2), (2, 0)):
                for p, q in ((a, b), (b, a)): np.add.at(N, I[:, p], mean[I[:, q]]); np.add.at(k, I[:, p], 1)
            mean = N / np.maximum(k, 1)[:, None]
        hollow = ((mean - A) * n).sum(1) / c; shade = np.clip(1 - 1.7 * hollow, .36, 1.06); r = {'levels': []}; F.level(r, A, paint(A, n, seed) * shade[:, None], I=I); out += r['levels']
    return out


def wall(F, i, a, b, sg, high, seed):
    """a rib of granite the road was cut through, on the road's own line: long beds five to eleven metres from joint to joint, every edge worn round, each bed a little further back than the one below; its head and both ends go down into the hill"""
    from scipy.ndimage import gaussian_filter1d as soft
    m = np.arange(a + 14, b - 14 + .1, 1.35); f = lambda q: np.interp(m, np.arange(len(W.P)) * 2., q); rx, ry = soft(f(W.D[:, 1]) * sg, 5, mode='nearest'), soft(-f(W.D[:, 0]) * sg, 5, mode='nearest'); k = np.hypot(rx, ry); rx, ry = rx / k, ry / k; X, Y, H = f(W.Q[:, 0]), f(W.Q[:, 1]), f(W.H); R = np.random.default_rng(seed)
    end = S(a + 8, a + 58, m) * S(b - 8, b - 58, m); tall = .15 - 3.2 * (1 - end) ** 2 + high * end ** .8 * (1 + .16 * noise(m, 0 * m, 31, seed) + .08 * noise(m, 0 * m, 9, seed + 1)); rows = 27; v = np.linspace(0, 1, rows) ** 1.08; low = -5.; T = low + (tall[:, None] - low) * v[None]; A = np.repeat(m[:, None], rows, 1)
    beds = [-2.]; 
    while beds[-1] < high * 1.4: beds.append(beds[-1] + R.uniform(1.5, 3.3))
    beds = np.array(beds); wav = T + 1.1 * noise(A, 0 * A, 70, seed + 2) + .02 * (A - a) * R.choice((-1, 1)); j = np.clip(np.searchsorted(beds, wav) - 1, 0, len(beds) - 2); up = wav - beds[j]; down = beds[j + 1] - wav; edge = np.minimum(up, down); joint = np.full(A.shape, 9.)
    for q in range(len(beds) - 1):
        J = [a - R.uniform(0, 9)]
        while J[-1] < b + 9: J.append(J[-1] + R.uniform(5, 11))
        J = np.array(J); on = j == q; joint[on] = np.abs(A[on][:, None] - J[None]).min(1)
    round_ = lambda d, w, k: k * np.clip(1 - d / w, 0, 1) ** 2; back = round_(edge, .85, .75) + round_(joint, 1.1, .85); out = .55 * noise(A, j * 37., 17, seed + 3) + .45 * noise(A, T, 7, seed + 4) + .16 * noise(A, T * 1.3, 2.7, seed + 5) - back
    foot = np.maximum(6.9 + 4.5 * (1 - end)[:, None] + .20 * np.maximum(T, 0) - out, 5.5); PX, PY, PZ = X[:, None] + rx[:, None] * foot, Y[:, None] + ry[:, None] * foot, H[:, None] - .5 + T
    pts = np.stack([A.ravel(), T.ravel(), foot.ravel()], -1); n = np.zeros_like(pts); n[:, 1] = np.where(up.ravel() > down.ravel(), .55, -.25) * (edge.ravel() < .8); C = paint(pts, n, seed).reshape(A.shape + (3,)) * (1 - .55 * np.clip(back / 1.2, 0, 1))[..., None] * (.92 + .16 * ((j * 7) % 5) / 4)[..., None]
    layers = [np.stack([PX, PZ, PY], -1)]; cols = [C := np.clip(C * (1.3 - .75 * np.clip(1 - T / .9, 0, 1))[..., None], 0, 255)]; tone = C[:, -3:].mean(1)
    for d, dip in ((2.2, .10), (6, .6), (11, 1.)):
        bx, by = PX[:, -1] + rx * d, PY[:, -1] + ry * d; g = soft(np.array([W.ground(*W.ll(p, q)) for p, q in zip(bx, by)]), 3, mode='nearest') - (.2 + 2.6 * (dip == 1.)); z = PZ[:, -1] + (np.minimum(g, PZ[:, -1] + .8) - PZ[:, -1]) * dip + (1 - dip) * .5 * noise(m, 0 * m + d, 7, seed + 6); layers.append(np.stack([bx, z, by], -1)[:, None]); cols.append((tone * (1.02 - .02 * d / 4))[:, None])
    L, C = np.concatenate(layers, 1), np.concatenate(cols, 1); n = max(1, round((b - a) / 105))
    for q in range(n):
        i0, i1 = round(q * (len(m) - 1) / n), round((q + 1) * (len(m) - 1) / n); c = (i0 + i1) // 2; ox, oy, oz = X[c], Y[c], H[c]; V_ = np.stack([L[i0:i1 + 1, :, 0] - ox, L[i0:i1 + 1, :, 1] - oz, -(L[i0:i1 + 1, :, 2] - oy)], -1); c_ = C[i0:i1 + 1]
        if sg > 0: V_, c_ = V_[::-1], c_[::-1]      # (so that its faces look at the road)
        r = {'name': f'wall{i}q{q}_vrachos', 'at': [round(float(oy) / W.R, 7), round(float(ox) / W.KX, 7)], 'y': round(float(oz), 2), 'levels': []}; F.level(r, V_.reshape(-1, 3), c_.reshape(-1, 3), grid=V_.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [6, 5]}]; F.rocks.append(r)
    return A.size


def turned(name, deg):
    """a shape's blocks, its x along a road that heads to this bearing"""
    a = math.radians(deg - 90); c, s = math.cos(a), math.sin(a); return [(x * c - z * s, y, x * s + z * c, a_, b, c_, t + a) for x, y, z, a_, b, c_, t in SHAPES[name]]


def room(B, x, y):
    """how near its blocks (those lower than 8 m) come to the road's middle, stood at x, y"""
    P = np.array([(x + q[0], y - q[2], q[3]) for q in B if q[1] - q[4] < 8]); return float((W.near(P[:, 1] / W.R, P[:, 0] / W.KX)[0] - P[:, 2]).min())


if __name__ == '__main__':
    F = V.File(); made = {}; got = []
    for i, (n, m, sd, gap, sunk) in enumerate(SPOTS):
        deg = round(W.head(m) / 45) * 45 % 180 if n in ('row', 'dome') else {'tower': 0, 'crown': 0, 'gate': 45}.get(n, (i % 2) * 90); key = (n, deg)
        if key not in made: B = turned(n, deg); made[key] = (B, build(F, n, B, 100 + 7 * len(made)))
        B, L = made[key]; off = 4.
        while off < 170 and room(B, *W.xy(*W.at(m, sd * off))) < gap: off += .5
        la, lo = W.at(m, sd * off); x, y = W.xy(la, lo); z = min(W.ground(*W.ll(x + a * 5, y + b * 5)) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))); F.rocks.append({'name': f'{n}{i}{SKIN}', 'at': [la, lo], 'y': round(z - sunk, 2), 'levels': L}); got.append((off, n, m, round(z - W.ele(m), 1)))
    for i, (n, deg_, far, sunk) in enumerate(LAST):
        deg = 45 if n == 'gate' else 90 if n == 'row' else 0; key = (n, deg)
        if key not in made: B = turned(n, deg); made[key] = (B, build(F, n, B, 100 + 7 * len(made)))
        ex, ey = W.xy(*W.at(W.END, 0)); x, y = ex + far * math.sin(math.radians(deg_)), ey + far * math.cos(math.radians(deg_)); la, lo = W.ll7(x, y); z = min(W.ground(*W.ll(x + a * 5, y + b * 5)) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))); F.rocks.append({'name': f'{n}last{i}{SKIN}', 'at': [la, lo], 'y': round(z - sunk, 2), 'levels': made[key][1]}); print('last', n, round(z - W.ele(W.END), 1))
    print('walls:', sum(wall(F, i, *c, 300 + 11 * i) for i, c in enumerate(plan.CUTS)), 'corners')
    print(len(made), 'shapes; middle, metres out, over the road:', got); F.save(OUT)
