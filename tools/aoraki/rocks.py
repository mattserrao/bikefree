#!/usr/bin/env python3
"""The great stones the glaciers left (placed models, so that they wear the engine's own stone skin): a, b, c by themselves, d a heap.      python3 tools/aoraki/rocks.py      → models/aoraki/rocks.json"""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from britain import rocks as B
from linncove.kit import M, rgb, write
S = B.S
B.GREY, B.DARK, B.PALE, B.TURF, B.STRAW = '#807e78', '#56554f', '#a09d94', '#7d7a45', '#a3935c'


def _skin(m, P, C):      # smooth, its faces outward whichever way they look
    n, k = P.shape[:2]; V = P.reshape(-1, 3); a = (np.arange(n - 1)[:, None] * k + np.arange(k - 1)).ravel(); I = np.concatenate([np.stack([a, a + 1, a + k], 1), np.stack([a + 1, a + k + 1, a + k], 1)]); mid = V.mean(0); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); turn = (f * (V[I].mean(1) - mid)).sum(1) < 0; I = np.where(turn[:, None], I[:, ::-1], I); f = np.where(turn[:, None], -f, f)
    N = np.zeros_like(V); [np.add.at(N, I[:, i], f) for i in range(3)]; G = N.reshape(n, k, 3); G[:, 0] = G[:, -1] = G[:, 0] + G[:, -1]; N = G.reshape(-1, 3); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; m.add(V, N, C.reshape(-1, 3), I.ravel().tolist())


def erratic(seed, a, b, c):      # a stone as big as a shed, rounded by the ice: a few broad worn faces, one crack, lichen, a damp foot well under the turf
    def f(far):
        m = M(seed); n, k = ((22, 34), (12, 18), (7, 9))[far]; t, p = np.meshgrid(np.linspace(.02, math.pi * .80, n), np.linspace(0, math.tau, k), indexing='ij'); d = np.stack([np.sin(t) * np.cos(p), np.cos(t), np.sin(t) * np.sin(p)], 2); R = np.random.default_rng(seed); Q = [np.full(t.shape, 1.10)]
        for _ in range(11): q = R.normal(size=3); q[1] = abs(q[1]) * .7; q /= np.linalg.norm(q); Q.append(R.uniform(.80, 1.0) / np.maximum(d @ q, .10))
        r = -np.log(sum(np.exp(-34 * np.minimum(q, 3)) for q in Q)) / 34; w = lambda s, e: B.waves(d[..., 0] * a, d[..., 1] * b + d[..., 2] * c, s, e); u = d @ (lambda v: v / np.linalg.norm(v))(np.array([R.normal(), .25, R.normal()])) + .05 * w(seed + 5, 1.3) - .18; crack = np.exp(-(u / .030) ** 2) if far == 0 else 0 * u; r = r + .030 * w(seed + 1, 1.9) + .020 * w(seed + 2, .6) - .045 * crack
        P = d * r[..., None] * [a, b, c]; y = P[..., 1] + b * .30; g = .5 + .5 * w(seed + 3, 1.5); h = .5 + .5 * w(seed + 4, .55); C = rgb('#4d4c48') + (rgb('#7b7870') - rgb('#4d4c48')) * np.clip(.55 * g + .45 * h, 0, 1)[..., None]; mix = lambda C, o, s: C + (rgb(o) - C) * np.clip(s, 0, 1)[..., None]
        C = mix(C, '#a3a08f', S(.58, .74, h * .7 + g * .3) * .8); C = mix(C, '#8a7440', S(.66, .85, 1 - g * .7 - h * .3) * .55); C = mix(C, '#6f6f3e', S(.70, .96, d[..., 1]) * S(.35, .7, g) * .75); C = mix(C, '#45443f', S(b * .55, 0, y) * .55); C = mix(C, '#3a3936', crack * .8); _skin(m, np.stack([P[..., 0], y, P[..., 2]], 2), C); return m
    return f


def heap(far):
    m = M(77)
    for s, (a, b, c), (x, z) in ((71, (2.6, 1.9, 2.2), (0, 0)), (72, (1.7, 1.2, 1.5), (3.4, .8)), (73, (1.3, .9, 1.2), (-2.9, -1.0)), (74, (.9, .7, .9), (1.4, -2.4)), (75, (.8, .5, .7), (-1.2, 2.3)), (76, (.6, .45, .6), (4.6, -1.3))):
        q = erratic(s, a, b, c)(far); k = len(m.V); m.V += [v + [x, 0, z] for v in q.V]; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [i + k for i in q.I]
    return m


def lupins(far):      # a drift of them, 14 m along x (the engine draws its own flowers in its place: js/engine/prop-models.js)
    import numpy as np
    m = M(88); R = np.random.default_rng(88)
    for k in range((90, 44, 20)[far]): x, z, h = R.uniform(-7, 7), R.uniform(-1.6, 1.6), R.uniform(.6, 1.05); w = (.07, .10, .16)[far]; m.box(x, 0, z, w * 2.4, h * .5, w * 2.4, '#5f8a42'); m.box(x, h * .42, z, w, h * .6, w, ('#7a55b8', '#5a4fb0', '#c8609c', '#e6a0c4', '#8a6ac8', '#f0e8f2')[int(R.integers(6))])
    return m


KIT = {'ak_lupins': lupins, 'ak_erratica': erratic(61, 3.1, 2.7, 2.7), 'ak_erraticb': erratic(62, 4.6, 4.3, 4.0), 'ak_erraticc': erratic(63, 1.9, 1.35, 2.3), 'ak_erraticd': heap}
if __name__ == '__main__': write(os.path.join(ROOT, 'models/aoraki/rocks.json'), KIT, 'Aoraki: erratics — tools/aoraki/rocks.py')
