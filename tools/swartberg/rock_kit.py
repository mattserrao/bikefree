#!/usr/bin/env python3
"""[swartberg treatment, 26 Dec 2026] The gorge of the Swartberg, sculpted: sheer walls of red quartzite on both sides of the road, their beds folded like cloth (plan.py fold: the same folds the engine's skin draws, js/engine/weathered-rock.js "…_vrachosfold").
Each wall follows the outline of the gorge's floor (plan.py floors), so the inside of a bend is a clean spur; three levels each, one packed file for the scene's "sculptedRock".
   python3 tools/swartberg/rock_kit.py      → models/swartberg/rock.bin.gz (after ground.py)"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora.rock_kit import noise
from dades import rock_kit as DK
from swartberg import plan as P, way as W
S = W.S; OUT = os.path.join(W.ROOT, 'models/swartberg/rock.bin.gz')
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
RED, RUST, OCHRE, CREAM, DEEP, STAIN = map(rgb, ('#a25e48', '#b27252', '#c4976e', '#d8c2a2', '#744236', '#4c3d39'))


class File(DK.File):
    def rock(s, name, x, y, z): la, lo = W.ll7(x, y); s.rocks.append({'name': name, 'at': [la, lo], 'y': round(float(z), 2), 'levels': []}); return s.rocks[-1]


def beds(y, h, thick, seed):
    """which bed a spot lies in, how far into it (0–1); y north, h height over the sea"""
    b = (h - P.fold(P.south(y), h)) / thick + seed; j = np.floor(b); return j, b - j


def paint(x, y, h, face):
    """the folds in the corners' own colours too: phones have no other skin"""
    R = lambda j, s: np.random.default_rng(s).random(4096)[(j.astype(int) * 7 + s) % 4096]
    j0, f0 = beds(y, h, 9.5, 3.); j1, f1 = beds(y, h, 2.9, 11.); a, b = R(j0, 5), R(j1, 6); n = noise(x + y, h * .6, 34, 41); C = RED + (RUST - RED) * np.clip(.25 + .8 * a + .3 * n, 0, 1)[..., None]
    C = C + (OCHRE - C) * (S(.55, .85, b) * .62)[..., None]; C = C + (CREAM - C) * (S(.86, .97, b) * .68)[..., None]; C = C + (DEEP - C) * (S(.30, .06, b) * .62)[..., None]
    line = S(.17, .02, np.minimum(f1, 1 - f1)); C = C * (1 - .30 * line)[..., None]; st = S(.12, .46, noise(x * 1.1 + y, h * .07, 9, 45)) * face * .42; return C + (STAIN - C) * st[..., None]


def run(line, wall):
    """a wall's run: its foot's outline as evenly spaced points (x, y), the way into the rock, its rim's and its foot's height"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]; n = int(d[-1] / 2.05); s = np.linspace(0, d[-1], n); g = lambda a, k: ndimage.gaussian_filter1d(a, k, mode='nearest'); x, y = g(np.interp(s, d, line[:, 0]), 1.6), g(np.interp(s, d, line[:, 1]), 1.6); return s, x, y


def wall(F, i, N, which, seed):
    from shapely.geometry import LineString, Point
    g = P.floors()[i]; C = np.array(g.exterior.coords)[:-1]; t = N[which]; sd = -1 if which == 'left' else 1; r, m, s_, _ = W.near(C[:, 0], C[:, 1]); a, z = t[0][0], t[-1][0]
    # the outline cut where it passes the ends of the road: this side's part of it, from the lower end up
    ends = [np.hypot(*(C - W.pos(q, sd * P.side(q, t, 1))).T).argmin() for q in (a + 12, z - 12)]; k0, k1 = ends; ring = lambda p, q: np.arange(p, q + (len(C) if q < p else 0) + 1) % len(C); A, B = ring(k0, k1), ring(k1, k0)[::-1]; mean = lambda I: np.mean((s_[I] == sd) & (r[I] > 3)); I = A if mean(A) > mean(B) else B; print(f"  {N['name']} {which}: {len(I)} corners, {mean(I):.2f} on its side")
    s, X, Y = run(C[I], which); n = len(s); G = lambda a, k: ndimage.gaussian_filter1d(a, k, mode='nearest'); tx, ty = G(np.gradient(X), 2.4), G(np.gradient(Y), 2.4); q = np.hypot(tx, ty) + 1e-9; nx, ny = -ty / q, tx / q      # (into the rock)
    if float(np.mean(P.outside(X + nx * 3, Y + ny * 3, i) > 0)) < .5: nx, ny = -nx, -ny
    r, mm, _, H = W.near(X, Y); H = G(H, 4); ref = G(np.interp(mm, W.M, ndimage.gaussian_filter1d(W.H, 26, mode='nearest')), 4); high = G(np.interp(mm, *np.array([(q[0], q[2]) for q in t], float).T), 5)
    far = np.array([P.outside(X + nx * o, Y + ny * o, i) for o in (4., 8., 12., 16., 22.)]); deep = np.where((far[1:] < far[:-1] + 1.).any(0), np.array([4., 8., 12., 16., 22.])[np.argmax(far[1:] < far[:-1] + 1., 0)], 22.); deep = np.maximum(3., G(ndimage.minimum_filter1d(deep, 9), 4))      # (how far back the rock goes before it meets its own other face: a spur is thin)
    rows = 50; V = np.linspace(0, 1, rows) ** 1.18; low = np.minimum(H, W.ground(X - nx * 2, Y - ny * 2)); d, half, lev = P.river(X, Y); low = np.where(d < 14, np.minimum(low, lev - 1.4), low); low = G(ndimage.minimum_filter1d(low, 7), 3) - 3.
    land = G(np.maximum(W.ground(X + nx * 23, Y + ny * 23), W.ground(X + nx * 30, Y + ny * 30)), 5); rim = np.maximum(ref, H - 4) + high * (1 + .15 * noise(s, 0 * s, 46, seed) + .09 * noise(s, 0 * s, 15, seed + 1)) + S(10, 40, high) * 7 * (np.random.default_rng(8).random(4096)[(np.floor((s + 4 * noise(s, 0 * s, 30, seed + 2)) / 9.7).astype(int) * 7) % 4096] - .5); rim = np.minimum(rim, land + 3 + 3.2 * noise(s, 0 * s, 34, seed + 40)); rim = np.maximum(rim, low + 1)
    Z = low[:, None] + (rim - low)[:, None] * V; t_ = Z - H[:, None]; AA = np.repeat(s[:, None], rows, 1); XX, YY = np.repeat(X[:, None], rows, 1), np.repeat(Y[:, None], rows, 1); big = S(6, 34, high)[:, None]
    out = 1.8 * noise(AA, Z * .3, 38, seed + 3) + 1.0 * noise(AA, Z * .7, 14, seed + 4) + .45 * noise(AA, Z, 5.5, seed + 5)      # (+: towards the road)
    for thick, k, dep, sh in ((9.5, 1.25, 1.05, 3.), (2.9, .62, .50, 11.)):      # each bed a step of its own, hard ones stand out, a shadowed line between two
        j, f = beds(YY, Z, thick, sh); tone = np.random.default_rng(int(sh)).random(4096)[(j.astype(int) * 7) % 4096]; out += k * (tone * 2 - 1) * S(0, .2, np.minimum(f, 1 - f)) - dep * S(.15, 0, np.minimum(f, 1 - f))
    cr = np.zeros_like(Z); R = np.random.default_rng(seed + 9); at = 5.
    while at < s[-1]:      # clefts across the beds, leaning, that die away
        w, dp, le, lo, hi = R.uniform(1.8, 4.4), R.uniform(.8, 3.0), R.uniform(-.16, .16), R.choice((-.1, -.1, .2, .4)), R.choice((.7, 1.2, 1.2)); c = at + le * (Z - low[:, None]) + 1.1 * noise(Z, 0 * Z + at, 19, seed + 10); cr = np.maximum(cr, dp * np.exp(-np.abs((AA - c) / w) ** 1.4) * S(lo - .08, lo + .1, V) * S(hi + .08, hi - .12, V)); at += R.uniform(20, 46)
    out -= cr; belly = 2.2 * S(.12, .44, V) * S(.96, .60, V) * (.5 + .8 * noise(AA, 0 * AA, 62, seed + 11)) * big; hollow = -1.6 * S(6, 1.5, np.abs(t_ - 3)) * S(0, .45, noise(AA, 0 * AA, 26, seed + 12))
    back = (out + hollow) * (.35 + .65 * big) + belly - 2.2 * S(.86, 1, V) ** 2 - .05 * np.maximum(0, t_); back = np.maximum(back, -(deep[:, None] * .55 + 1.5))
    room_ = np.interp(mm, *np.array([(q[0], q[1]) for q in t], float).T)[:, None]; most = np.where(t_ < 6.5, np.maximum(.6, room_ - 5.7), np.maximum(.6, room_ - 5.7) + 1.9 * S(7.5, 24, t_)); back = np.minimum(back, most)      # (never over the lane below head height, a little higher up)
    PX, PY = XX - nx[:, None] * back, YY - ny[:, None] * back; rr = W.near(PX, PY)[0]; face = S(0, .3, V)
    C_ = paint(PX, PY, Z, face); hol = np.clip((back - ndimage.gaussian_filter(back, (3.5, 2.5))) * -.38, 0, 1); C_ = C_ * (1 - .40 * hol - .20 * np.clip(cr / 3.5, 0, 1))[..., None] * (.88 + .12 * S(0, 6, t_))[..., None]
    behind = {b: G(np.minimum(W.ground(PX[:, -1] + nx * b, PY[:, -1] + ny * b), Z[:, -1] + .4), 5) for b in (4, 10, 17)}; PIECE = 96; npc = max(1, round(s[-1] / PIECE))
    for c in range(npc):
        i0, i1 = round(c * (n - 1) / npc), round((c + 1) * (n - 1) / npc); k = (i0 + i1) // 2; ox, oy, oz = float(X[k]), float(Y[k]), float(H[k]); rock = F.rock(f"{N['name']}{which[0]}{c}_vrachosfold", ox, oy, oz); w = slice(i0, i1 + 1); Q = [np.stack([PX[w] - ox, Z[w] - oz, -(PY[w] - oy)], -1)]; K = [C_[w]]; tone = C_[w][:, -3:].mean(1)
        for b, dip in ((4, .15), (10, .6), (17, 1.0)):
            e = np.minimum(b, deep[w] * .9); bx, by = PX[w, -1] + nx[w] * e, PY[w, -1] + ny[w] * e; hz = Z[w, -1] + (behind[b][w] - (.3 + 3. * (dip == 1.0)) - Z[w, -1]) * dip + (1 - dip) * .7 * noise(s[w], 0 * s[w] + b, 9, seed + 30); Q.append(np.stack([bx - ox, hz - oz, -(by - oy)], -1)[:, None]); K.append((tone * (1 - .06 * b / 15))[:, None])
        Q, K = np.concatenate(Q, 1), np.concatenate(K, 1)
        look = lambda v: float((np.cross(v[1:, :-1] - v[:-1, :-1], v[:-1, 1:] - v[:-1, :-1]) * np.stack([-nx[w], 0 * nx[w], ny[w]], -1)[:-1, None]).sum())
        if look(Q[:, :rows]) < 0: Q, K = Q[::-1], K[::-1]; w = slice(i1, i0 - 1 if i0 else None, -1)      # (its faces look at the road)
        F.look = getattr(F, 'look', []) + [look(Q[:, :rows])]
        F.level(rock, Q.reshape(-1, 3), K.reshape(-1, 3), grid=Q.shape[:2]); rock['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]
    low_ = (t_ > .2) & (t_ < 5); print(f"    {s[-1]:.0f} m, {npc} pieces, nearest to the road's middle under 5 m: {rr[low_].min():.2f}, median foot {np.median(rr[low_]):.1f}, rim over the road median {np.median((rim - H)[high > 20]):.0f}")


if __name__ == '__main__':
    F = File()
    for i, N in enumerate(P.NARROWS): wall(F, i, N, 'left', 100 + 37 * i); wall(F, i, N, 'right', 300 + 37 * i)
    print('faces looking at the road:', sum(v > 0 for v in F.look), 'of', len(F.look)); F.save(OUT)
