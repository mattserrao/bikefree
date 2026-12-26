#!/usr/bin/env python3
"""[capepoint treatment, 26 Dec 2026] The sandstone of the Cape as the wind leaves it: pillows of rock stacked bed on bed, joints that part them into towers, caps that hang over, an arch you look through. Closed skins cut from a field, three levels each; drawn in their own colours with a close grain (names "…_erratic": js/engine/adopt.js).
kit(): name → packed model, for tools/capepoint/kit.py, which writes models/capepoint/place.json."""
import base64, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora.rock_kit import noise
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); SCALE = 50
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
GREY, PALE, RUST, DARK, LICHEN = (rgb(q) for q in ('#8a8274', '#a79b86', '#94694a', '#4c4841', '#a8a06a'))
# towers: (x, z, half width, half depth, height) stood together; bed: thickness of its pillows; seed
SHAPES = {'a': dict(t=[(-2.6, 0, 2.5, 2.2, 7.4), (1.6, .5, 2.0, 2.0, 5.2), (4.6, -.2, 1.5, 1.5, 3.1)], bed=1.35, seed=3), 'b': dict(t=[(0, 0, 2.7, 2.4, 10.6), (-3.9, .8, 1.7, 1.8, 6.0), (3.6, -.4, 1.4, 1.5, 3.6)], bed=1.6, seed=11), 'c': dict(t=[(-4.4, .3, 2.0, 2.0, 12.6), (-.2, 0, 2.4, 2.2, 9.2), (3.9, .6, 1.9, 1.9, 11.0), (7.2, 0, 1.3, 1.4, 4.4)], bed=1.7, seed=19),
          'd': dict(t=[(-8.2, .2, 2.6, 2.6, 4.4), (-3.7, 0, 3.0, 3.0, 6.8), (1.7, .4, 3.0, 2.8, 5.4), (6.6, -.1, 2.6, 2.4, 7.6), (10.3, .4, 1.5, 1.6, 2.8)], bed=1.45, seed=27), 'e': dict(t=[(0, 0, 1.9, 1.7, 3.5), (2.7, .3, 1.2, 1.2, 1.9)], bed=1.0, seed=35), 'arch': dict(t=[(-7.4, 0, 3.0, 2.9, 11.6), (7.6, .2, 3.3, 3.0, 10.4), (11.8, 0, 1.6, 1.7, 5.2)], bed=1.7, seed=43, span=(-7.4, 7.6, 8.3, 11.4, 2.3))}


def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def field(X, Y, Z, q):
    """under 0: rock; −z is its face to the road"""
    sd, bed = q['seed'], q['bed']; D = np.full(np.broadcast(X, Y, Z).shape, 9.); R = np.random.default_rng(sd); lift = Y + .16 * bed * noise(X, Z, 5.5, sd + 1); i = np.floor(lift / bed); f = lift / bed - i; tab = R.random(64); wide = tab[(i.astype(int) + 9) % 64]; groove = S(.80, 1.0, np.abs(f * 2 - 1)) ** 1.5
    for n, (x, z, a, b, h) in enumerate(q['t']):
        own = R.random(64)[(i.astype(int) + 9) % 64]; k = 1.02 + .26 * (own - .5) + .10 * (wide - .5) + .10 * S(h * .55, h * .9, Y) - .15 * S(h * .3, h * .05, Y) * (Y > 0) + .35 * S(.8, -2.5, Y); u, w = (X - x - .35 * (own - .5)) / (a * k), (Z - z - .35 * (own[::1] - .5)) / (b * k)
        side = ((np.abs(u) ** 3.0 + np.abs(w) ** 3.0) ** (1 / 3.0) - 1) * min(a, b) * .92 + .34 * bed * groove * (1 - .4 * (own > .7)); roof = Y - h * (1 + .05 * noise(X, Z, 3, sd + n)); m = -smin(-side, -roof, .7); D = smin(D, m, .22)
    if 'span' in q:
        x0, x1, lo, hi, dp = q['span']; mid = (x0 + x1) / 2; t = np.clip((X - mid) / ((x1 - x0) / 2), -1, 1); under = lo - 3.6 * np.abs(t) ** 2.4 + .4 * noise(X, Z, 2.6, sd + 7); over = hi - .5 * t + .5 * noise(X, Z, 3.4, sd + 8); s = np.maximum(np.maximum(under - Y, Y - over), np.maximum(np.abs(Z - .1) - dp, np.abs(X - mid) - (x1 - x0) / 2 - .5)) + .22 * bed * groove; D = smin(D, s, .8)
    D = D + .26 * noise(X + Y * .7, Z, 1.9, sd + 21) * .6 + .20 * noise(X, Z + Y * 1.1, .95, sd + 22) * .5
    for c in range(2 if len(q['t']) > 2 else 1):      # (hollows the wind has scooped)
        x, z, a, b, h = q['t'][c % len(q['t'])]; g = R.uniform(-.7, .7); p = (x + a * math.sin(g) * 1.0, h * R.uniform(.3, .8), z - b * math.cos(g) * 1.12); r = R.uniform(.5, .95); D = np.maximum(D, r - np.sqrt((X - p[0]) ** 2 + ((Y - p[1]) * 1.5) ** 2 + (Z - p[2]) ** 2))
    return D


def mesh(q, c):
    from skimage.measure import marching_cubes
    lo = min(x - a for x, _, a, _, _ in q['t']) - 2.2; hi = max(x + a for x, _, a, _, _ in q['t']) + 2.2; H = max(t[4] for t in q['t']) + 2; dz = max(abs(z) + b for _, z, _, b, _ in q['t']) + 2; g = [np.arange(a, b + c, c) for a, b in ((lo, hi), (-3.2, H), (-dz, dz))]; X, Y, Z = np.meshgrid(*g, indexing='ij'); D = field(X, Y, Z, q); raw = D.copy()
    for k in (0, -1): D[k] = np.maximum(D[k], .3); D[:, k] = np.maximum(D[:, k], .3); D[:, :, k] = np.maximum(D[:, :, k], .3)
    V, I, _, _ = marching_cubes(D, 0., spacing=(c, c, c)); V += [x[0] for x in g]; I = I[V[:, 1][I].max(1) > -2.8]; f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); n = np.zeros_like(V); [np.add.at(n, I[:, k], f) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    probe = lambda d: ndimage.map_coordinates(raw, [(V[:, k] + n[:, k] * d - g[k][0]) / c for k in range(3)], order=1, mode='nearest')
    if probe(.6).mean() < 0: n, I = -n, I[:, [0, 2, 1]]
    x, y, z = V.T; sd = q['seed']; a = np.clip(.5 + .8 * noise(x + z, y * 2.2, 3.4, sd + 51), 0, 1)[:, None]; C = GREY + (PALE - GREY) * a; r = np.clip(1.6 * noise(x - z, y * 1.3, 2.6, sd + 52) - .15, 0, 1)[:, None]; C = C + (RUST - C) * r * .55; l = (S(.35, .8, n[:, 1]) * np.clip(1.5 * noise(x, z, 1.3, sd + 53), 0, 1))[:, None]; C = C + (LICHEN - C) * l * .5
    b = (y + .16 * q['bed'] * noise(x, z, 5.5, sd + 1)) / q['bed']; i = np.floor(b); tone = np.random.default_rng(sd + 5).uniform(.80, 1.16, 64)[(i.astype(int) + 9) % 64]; f = b - i; run = np.clip(1.7 * noise(x * 2.2 + z * 2.2, y * .16, 1.5, sd + 54) - .35, 0, 1) * S(.75, .2, np.abs(n[:, 1])); C = C * (tone * (1 - .34 * S(.80, .98, np.abs(f * 2 - 1))))[:, None]; C = C + (DARK - C) * (run * .55)[:, None]      # (a tone to every bed, a dark seam between two, streaks of water)
    hol = np.clip(probe(.8) / .75, 0, 1); C = C * (.45 + .55 * hol)[:, None] * (.80 + .20 * S(-.4, 1.4, y))[:, None]; return V, I, n, C


def packed(V, I, n, C):
    I = np.asarray(I).ravel(); e = lambda v, t: base64.b64encode(v.astype(t).tobytes()).decode(); return {'position': e(np.round(V[I] * SCALE), '<i2'), 'normal': e(np.round(n[I] * 24) * 5, 'i1'), 'color': e(np.clip(np.round(C[I] / 5) * 5, 0, 255), 'u1'), 'triangles': len(I) // 3, 'osTrim': base64.b64encode(bytes(len(I))).decode()}


SKIN = {'a': '_wornrock', 'c': '_wornrock'}


def kit():
    A = {}
    for k, q in SHAPES.items():
        big = k in ('c', 'd', 'arch')
        for l, c in enumerate((.52, 1.0, 1.9) if big else (.42, .82, 1.5)): A[f'kp_klip{k}{SKIN.get(k, "_erratic")}' + ('' if not l else f'-lod{l}')] = packed(*mesh(q, c))
        print(k, [A[f'kp_klip{k}{SKIN.get(k, "_erratic")}' + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    return A
