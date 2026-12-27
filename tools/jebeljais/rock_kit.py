#!/usr/bin/env python3
"""[jebeljais treatment, 26 Dec 2026] The great walls beside the road up Jebel Jais (plan.py WALLS), each one unbroken face on the app's own road line: grey limestone in steps, ochre beds folded like cloth (in their colours and ledges), a sheer dark wall, pale rock worn by the wind near the top.
Three levels each, packed for the scene's "sculptedRock"; after tools/dades/rock_kit.py.      python3 tools/jebeljais/rock_kit.py      → models/jebeljais/rock.bin.gz (after ground.py)"""
import os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dades.rock_kit as D
from meteora.rock_kit import noise
from jebeljais import plan as P, way as W
S, rgb = W.S, D.rgb; OUT = os.path.join(W.ROOT, 'models/jebeljais/rock.bin.gz'); D.W = W
#        main, lighter, palest, darkest, stain; thick and thin beds; how far beds step out; how sheer (metres back for each metre up); suffix
LOOK = {P.GREY: (*map(rgb, ('#8f8a82', '#a39c90', '#beb6a6', '#68645f', '#57524d')), (6.4, 2.2), 1.5, .16, '_vrachosbeds'),
        P.OCHRE: (*map(rgb, ('#a38d6e', '#b8a382', '#d3c2a0', '#84705a', '#6c5d4e')), (9.5, 2.6), .8, .07, '_vrachosbeds'),
        P.DARK: (*map(rgb, ('#6f6c69', '#838079', '#9d978f', '#524f50', '#424145')), (13, 4.1), .9, .03, '_vrachosbeds'),
        P.PALE: (*map(rgb, ('#c0b49e', '#d2c7b0', '#e6ddc9', '#98897a', '#8d7f6c')), (4.2, 1.5), 1.7, .20, '_vrachosbeds')}


def wall(F, name, sd, kind, table, seed):
    MAIN, LIGHT, TOP, DEEP, STAIN, thick, step_, back_, suffix = LOOK[kind]; a, z = table[0][0], table[-1][0]; m = np.arange(a, z + .1, 2.3); g = lambda q, s: ndimage.gaussian_filter1d(q, s, mode='nearest'); foot, high = g(P.side(m, table, 1), 5), g(P.side(m, table, 2), 6); i = np.arange(len(W.M)); k = np.clip(m / W.STEP, 0, len(i) - 1); f = lambda q: np.interp(k, i, q)
    rx, ry = g(f(W.RX), 6), g(f(W.RY), 6); q = np.hypot(rx, ry); rx, ry = sd * rx / q, sd * ry / q; X, Y, H = f(W.X) + rx * foot, f(W.Y) + ry * foot, f(W.H); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))])
    rows = 46; v = np.linspace(0, 1, rows) ** 1.18; V = np.repeat(v[None], len(m), 0); A = np.repeat(s[:, None], rows, 1); low = g(np.minimum(H, W.ground(X - rx * 1.5, Y - ry * 1.5)), 3) - 3.0
    land = g(np.maximum(W.ground(X + rx * 16, Y + ry * 16), W.ground(X + rx * 24, Y + ry * 24)), 3); rim = np.minimum(H + high * (1 + .12 * noise(s, 0 * s, 58, seed) + .07 * noise(s, 0 * s, 17, seed + 1)), land + .8 + 1.4 * noise(s, 0 * s, 40, seed + 40)); Z = low[:, None] + np.maximum(rim - low, 1)[:, None] * V; t = Z - H[:, None]; big = S(5, 24, high)[:, None]
    lean = {P.OCHRE: .34, P.DARK: .05, P.PALE: -.10}.get(kind, .03); bz = Z + 3.0 * noise(A, 0 * A, 130, seed + 2) + lean * 21 * np.sin(A / 27. + seed + Z / 40.) * (kind == P.OCHRE) + (kind != P.OCHRE) * lean * A
    out = 2.2 * noise(A, Z * .25, 40, seed + 3) + 1.3 * noise(A, Z * .5, 17, seed + 4) + .6 * noise(A, Z, 7.5, seed + 5) + .3 * noise(A, Z * 1.4, 3.6, seed + 6)
    for th, kk, dep, sh in ((thick[0], step_, .9, 31), (thick[1], step_ * .34, .42, 47)): b = bz / th + .3 * noise(A, 0 * A, 90, seed + sh); j = np.floor(b); fr = b - j; out += kk * noise(A * .6, j * 71., 26, seed + sh + 1) - dep * S(.14, .0, np.minimum(fr, 1 - fr))
    cr = np.zeros_like(A); R = np.random.default_rng(seed + 9); at_ = 6.
    while at_ < s[-1]: w, dp, le, lo, hi = R.uniform(2.4, 5.0), R.uniform(.8, 3.2), R.uniform(-.1, .1), R.choice((-.1, -.1, .15, .3)), R.choice((.75, 1.2, 1.2)); c = at_ + le * (Z - low[:, None]) + .7 * noise(Z, 0 * Z + at_, 24, seed + 10); cr = np.maximum(cr, dp * np.exp(-np.abs((A - c) / w) ** 1.5) * S(lo - .08, lo + .1, V) * S(hi + .08, hi - .12, V)); at_ += R.uniform(22, 50)
    ledge = 0 * A
    if kind in (P.GREY, P.PALE): ledge = back_ * np.floor(np.maximum(t, 0) / (thick[0] * 1.5) + .25 * noise(A, 0 * A, 60, seed + 70)) * thick[0] * 1.5      # (it goes back in steps)
    out = (out - cr) * (.35 + .65 * big) - back_ * .3 * np.maximum(0, t) - ledge * .8 - 4.0 * S(.82, 1, V) ** 2; F_ = foot[:, None] - out; least = np.where(t < 7.5, 5.9, 5.9 - 1.2 * S(8, 26, t)); F_ = np.maximum(F_, least + .5 * noise(A, Z, 6, seed + 13) * (t > 0)); PX, PY = f(W.X)[:, None] + rx[:, None] * F_, f(W.Y)[:, None] + ry[:, None] * F_
    n1, n2, band = noise(A, Z * .4, 40, seed + 20), noise(A, Z, 9, seed + 21), noise(0 * A + 5, bz, 5.5 if kind == P.OCHRE else 7.5, 44); C = MAIN + (LIGHT - MAIN) * np.clip(.5 + .6 * n1 + .35 * band, 0, 1)[..., None]; C = C + (TOP - C) * (np.clip(band * 1.35 - .15, 0, 1) * .6)[..., None]; C = C + (DEEP - C) * (np.clip(-band * 1.3 - .2, 0, 1) * .55)[..., None]
    st = S(.10, .42, noise(A, Z * .06, 9, seed + 22)) * S(.12, .5, V) * (.5 if kind == P.DARK else .3); C = C + (STAIN - C) * st[..., None]; hol = np.clip((ndimage.gaussian_filter(F_, (3.5, 2.5)) - F_) * -.35, 0, 1); C = C * (1 - .36 * hol - .22 * np.clip(cr / 4, 0, 1))[..., None] * (1 + .06 * n2)[..., None] * (.88 + .12 * S(0, 6, t))[..., None]
    fine = noise(0 * A + 9, bz + .5 * noise(A, 0 * A, 40, seed + 50), 2.8, 51); C = C * (1 + .26 * np.clip(fine * 1.6, -1, 1) + .08 * n1)[..., None]; behind = {b_: g(np.minimum(W.ground(PX[:, -1] + rx * b_, PY[:, -1] + ry * b_), Z[:, -1] + .4), 5) for b_ in (4, 11, 19)}; n = max(1, round((z - a) / 112))
    for j in range(n):
        i0, i1 = round(j * (len(m) - 1) / n), round((j + 1) * (len(m) - 1) / n); c = (i0 + i1) // 2; ox, oy, oz = float(X[c]), float(Y[c]), float(H[c]); r = F.rock(f'jais{name}{j}{suffix}', ox, oy, oz); q = slice(i0, i1 + 1); ext = [np.stack([PX[q] - ox, Z[q] - oz, -(PY[q] - oy)], -1)]; cc = [C[q]]; ex_, ey_, ez_ = PX[q, -1], PY[q, -1], Z[q, -1]; tone = C[q][:, -3:].mean(1)
        for back, dip in ((4, .15), (11, .6), (19, 1.0)): bx, by = ex_ + rx[q] * back, ey_ + ry[q] * back; gr = behind[back][q] - (.3 + 3.2 * (dip == 1.0)); hz = ez_ + (gr - ez_) * dip + (1 - dip) * .7 * noise(s[q], 0 * s[q] + back, 9, seed + 30); ext.append(np.stack([bx - ox, hz - oz, -(by - oy)], -1)[:, None]); cc.append((tone * (1.0 - .06 * back / 15))[:, None])
        Q, c_ = np.concatenate(ext, 1), np.concatenate(cc, 1)
        if sd > 0: Q, c_ = Q[::-1], c_[::-1]      # (so that its faces look at the road)
        F.level(r, Q.reshape(-1, 3), c_.reshape(-1, 3), grid=Q.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]
    print(name, n, 'pieces, nearest to the road under 5 m:', round(float(F_[(t > 0) & (t < 5)].min()), 2), 'up to', round(float(t.max())), 'm high')


if __name__ == '__main__':
    F = D.File()
    for i, (name, s, kind, t) in enumerate(P.WALLS): wall(F, name, 1 if s == 'right' else -1, kind, t, 100 + 60 * i)
    F.save(OUT)
