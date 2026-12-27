#!/usr/bin/env python3
"""[crownrange treatment, 26 Dec 2026] The schist of the Crown Range, sculpted: a face of tipped slabs beside the road at every cutting (plan.py CUTS), and tors, stacks of the same slabs that stand out of the tussock (plan.py TORS).
Slabs lie along the leaves that the engine's skin draws (js/engine/weathered-rock.js "…_vrachosschist", leafAt). Three levels each, one packed file for the scene's "sculptedRock".
   python3 tools/crownrange/rock_kit.py      → models/crownrange/rock.bin.gz (after ground.py)"""
import math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from dades import rock_kit as D
from crownrange import ground as G, plan as P, way
noise, S = D.noise, G.S; OUT = os.path.join(way.ROOT, 'models/crownrange/rock.bin.gz')
GREY, PALE, DARK, RUST, LICHEN, STRAW, TURF = map(D.rgb, ('#8f8c88', '#b0aca3', '#5e5d60', '#9a7a58', '#a9a878', '#8d7448', '#6f6a35'))
D.W = type('Way', (), {'ll7': staticmethod(lambda x, y: [round(float(way.LA + y / way.K), 7), round(float(way.LO + x / way.KX), 7)])})      # (the writer's own frame: x east, y north)
leaf = lambda x, y, z: y * .93 + x * .26 + z * .20 + .42 * np.sin(x / 23. + z / 31.) + .10 * np.sin((x - z) / 5.3 + y / 9.)
_r = np.random.default_rng(77).random(65536)
def rnd(i, j, s): return _r[(np.asarray(i, np.int64) * 7919 + np.asarray(j, np.int64) * 104729 + s * 611) % 65536]


def slabs(q, u, seed, big=1.):
    """how far each slab stands out, from its leaf (q) and its place along the face (u): thick beds split into blocks, thin leaves between them"""
    out = 0
    for thick, wide, k, dep, sh in ((2.9, 6.5, .75, .42, 3), (1.45, 3.4, .52, .30, 1), (.62, 1.7, .22, .12, 2)):
        b = q / thick; j = np.floor(b); f = b - j; w = u / (wide * (.7 + .8 * rnd(j, 0, sh + seed))) + 9 * rnd(j, 1, sh + seed); i = np.floor(w); g = w - i
        out = out + big * k * (2 * rnd(j, i, sh + 5 + seed) - 1) + big * k * 1.5 * ((g - .5) * (rnd(j, i, 60 + sh) - .5) + (f - .5) * (rnd(j, i, 70 + sh) - .5)) - big * dep * np.maximum(S(.16, 0, np.minimum(f, 1 - f)), .8 * S(.06, 0, np.minimum(g, 1 - g)) * (rnd(j, i, 40 + sh) > .35))
    return out


def paint(x, y, z, u, seed):
    q = leaf(x, y, z); j = np.floor(q / 1.45); t = rnd(j, 3, seed); n1, n2 = noise(u, y * .5, 21, seed + 1), noise(u, y, 5, seed + 2); C = GREY + (PALE - GREY) * np.clip(1.5 * t - .45 + .3 * n1, 0, 1)[..., None]; C = C + (DARK - C) * (S(.30, .05, t) * .55)[..., None]
    C = C + (RUST - C) * (S(.05, .55, n1 + .4 * n2) * .42)[..., None]; C = C + (LICHEN - C) * (S(.35, .75, noise(u + 90, y, 9, seed + 3)) * .35)[..., None]; return C * (1 + .06 * n2)[..., None]


def turned(Q, C, look):      # look: which way out, for each column
    f = np.cross(Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1])
    return (Q, C) if float((f * look[:-1, None] if look.ndim == 2 else f * look).sum()) > 0 else (Q[::-1], C[::-1])


def cutting(F, L, i, a, b, sd, high):
    g = 1 if sd == 'right' else -1; step = .42; m = np.arange(a, b + step / 2, step); n = len(m); X, Z = (np.interp(m, way.M, v) for v in (way.X, way.Z)); fx, fz = np.interp(m, way.M, way.FX), np.interp(m, way.M, way.FZ); ox, oz = -fz * g, fx * g      # (into the hill)
    e = np.interp(m, way.M, way.Y); u = m - a; ends = S(0, 15, u) * S(u[-1], u[-1] - 15, u); foot = 5.75 + .5 * noise(u, 0 * u, 17, 60 + i) + 2.6 * (1 - ends) ** 1.5
    land = L.at(X + ox * 16, Z + oz * 16) - e; top = np.minimum(high * (1 + .16 * noise(u, 0 * u, 24, 70 + i) + .10 * noise(u, 0 * u, 7, 71 + i)), gaussian_filter1d(land, 8) + 1.3); top = np.maximum(.3, .3 + (top - .3) * (.05 + .95 * ends)); top = gaussian_filter1d(top + .5 * (rnd(np.floor(u / 1.9), i, 33) - .5) * S(.5, 2.5, top), .8)      # (its rim breaks off slab by slab)
    rows = max(10, int(high / .29)); V = np.linspace(0, 1, rows); lo = -.9; Y = e[:, None] + lo + (top[:, None] - lo) * V; h = Y - e[:, None]; U = np.repeat(u[:, None], rows, 1); lie = foot[:, None] + .21 * np.maximum(0, h) + .010 * np.maximum(0, h - 3) ** 2
    bx, bz = X[:, None] + ox[:, None] * lie, Z[:, None] + oz[:, None] * lie; k = (.55 + .45 * ends)[:, None]; out = slabs(leaf(bx, Y, bz), U, 11 * i) + .50 * noise(U, h, 15, 80 + i) + .16 * noise(U, h, 4.5, 81 + i); belly = .5 * S(.2, .5, V) * S(1, .6, V); R = lie - (out + belly) * k; R = np.maximum(R, 5.15 + .10 * np.maximum(0, h)); R = R + 1.0 * S(.90, 1, V) ** 2 * k
    PX, PZ = X[:, None] + ox[:, None] * R, Z[:, None] + oz[:, None] * R; C = paint(PX, Y, PZ, U, 100 + i); C = C * (.72 + .28 * S(-.2, 1.4, h))[..., None]; d = np.array([way.near(PX[:, q], PZ[:, q])[0] for q in range(0, rows, 4)]); assert d.min() > 4.9, (a, d.min())
    Q, K = [np.stack([PX, Y, PZ], -1)], [C]; tone = C[:, -2:].mean(1)      # (over its rim and down into the grass behind)
    for back, dip in ((.5, .12), (1.05, .5), (1.7, 1.)): q = R[:, -1] + back * (.45 + .55 * ends); x, z = X + ox * q, Z + oz * q; gr = L.at(x, z) - (.25 + 1.1 * (dip == 1.)); y = Y[:, -1] + .10 * back * (1 - dip) + (np.minimum(gr, Y[:, -1] + 1.2) - Y[:, -1]) * dip; Q.append(np.stack([x, y, z], -1)[:, None]); K.append((tone * .8 + (TURF - tone * .8) * (.08 + .22 * dip))[:, None])
    Q, K = np.concatenate(Q, 1), np.concatenate(K, 1); c = n // 2; o = np.array([X[c], e[c], Z[c]]); r = F.rock(f'cut{i}_vrachosschist', o[0], -o[2], o[1]); q, w = turned(Q - o, K, np.stack([-ox, 0 * ox, -oz], -1)); F.level(r, q.reshape(-1, 3), w.reshape(-1, 3), grid=q.shape[:2]); r['levels'] += [{'thin': [3, 2]}, {'thin': [8, 5]}]; return q.shape[0] * q.shape[1]


def tor(F, L, i, m, sd, off, high, wide):
    """a stack of slabs, two to four pillars grown together, each its own height"""
    cx, cz = way.plan(m, off if sd == 'right' else -off); R = np.random.default_rng(300 + i); total = 0; k = 2 + (wide > 8) + (wide > 11); t0 = R.uniform(0, 6.3); base = float(L.at(cx, cz))
    for p in range(k):
        a = t0 + p * 2.4; d = 0 if p == 0 else wide * R.uniform(.26, .36); x0, z0 = cx + math.cos(a) * d, cz + math.sin(a) * d; h = high * (1 if p == 0 else R.uniform(.45, .8)); w = wide * (R.uniform(.24, .28) if p == 0 else R.uniform(.17, .23)); long_ = R.uniform(1.15, 1.6); turn = R.uniform(0, 3.1); lean = R.uniform(-.06, .06, 2)
        n = max(26, int(2 * math.pi * w * 1.3 / .5)); rows = max(12, int((h + 2.5) / .36)); T = np.linspace(0, 2 * math.pi, n + 1); V = np.linspace(0, 1, rows); g0 = min(float(L.at(x0 + math.cos(q) * w, z0 + math.sin(q) * w)) for q in np.linspace(0, 6.3, 9)) - 1.2; Y = g0 + (base + h - g0) * V; t, y = np.meshgrid(T, Y, indexing='ij')
        c, s = np.cos(t - turn), np.sin(t - turn); box = 1 / ((np.abs(c) / long_) ** 3.6 + np.abs(s) ** 3.6) ** (1 / 3.6); prof = 1.16 - .30 * V + .10 * np.sin(V * 9 + p) ; r = w * box * prof; ux, uz = np.cos(t), np.sin(t); q = leaf(x0 + ux * r, y, z0 + uz * r); U = np.arctan2(np.sin(t), np.cos(t)) * w; U = np.abs(U) * 1.0 + 40 * (np.sin(t) > 0)
        r = r + slabs(q, U, 200 + 7 * i + p, 1.15) * np.clip(w / 2.2, .55, 1) + .25 * noise(ux * 9, y + uz * 9, 6, 90 + i); r = np.maximum(r, .35 * w); r[-1] = r[0]; cap = S(1.0, .965, V); r = r * cap      # (its head closed by the last rows)
        y = y + (np.where(V > .95, .25 * noise(ux * r, uz * r, 2.4, 95 + i), 0)); PX, PZ = x0 + ux * r + lean[0] * (y - g0), z0 + uz * r + lean[1] * (y - g0); assert way.near(PX, PZ)[0].min() > 6.0, (m, way.near(PX, PZ)[0].min()); C = paint(PX, y, PZ, U, 500 + 3 * i + p); C = C + (STRAW * .8 - C) * (S(1.6, .4, y - L.at(PX, PZ)) * .5)[..., None]
        o = np.array([x0, base, z0]); Q = np.stack([PX, y, PZ], -1) - o; f = np.cross(Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1]); mid = .5 * (t[1:, 1:] + t[:-1, 1:]); out = (f[..., 0] * np.cos(mid) + f[..., 2] * np.sin(mid)).sum(); Q, C = (Q, C) if out > 0 else (Q[::-1], C[::-1]); rk = F.rock(f'tor{i}{"abcd"[p]}_vrachosschist', x0, -z0, base); F.level(rk, Q.reshape(-1, 3), C.reshape(-1, 3), grid=Q.shape[:2]); rk['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]; total += Q.shape[0] * Q.shape[1]
    return total


def fallen(F, L, i, u, sd, lat, size, seed):
    """one block that came down: flat faces cut along its leaves and across them, lying a little sunk"""
    R = np.random.default_rng(seed); cx, cz = way.plan(u, lat if sd == 'right' else -lat); base = float(L.at(cx, cz)); a, b, c = size * R.uniform(.85, 1.25), size * R.uniform(.42, .62), size * R.uniform(.6, .9); t, p = np.meshgrid(np.linspace(.03, math.pi * .66, 12), np.linspace(0, math.tau, 21), indexing='ij'); d = np.stack([np.sin(t) * np.cos(p), np.cos(t), np.sin(t) * np.sin(p)], 2); r = np.full(t.shape, 1.25)
    for n, q in [((R.uniform(-.25, .25), 1, R.uniform(-.25, .25)), .62)] + [((math.cos(w), R.uniform(-.1, .35), math.sin(w)), R.uniform(.72, .95)) for w in R.uniform(0, 6.28) + np.arange(7) * .9 + R.uniform(-.25, .25, 7)] + [((math.cos(w), 1.1, math.sin(w)), R.uniform(.74, .92)) for w in R.uniform(0, 6.28, 4)]: n = np.array(n) / np.linalg.norm(n); k = d @ n; r = np.where(k > .1, np.minimum(r, q / np.maximum(k, .1)), r)
    q = d * r[..., None] * [a, b / .62, c]; w = R.uniform(0, 6.28); X, Z = cx + q[..., 0] * math.cos(w) - q[..., 2] * math.sin(w), cz + q[..., 0] * math.sin(w) + q[..., 2] * math.cos(w); Y = base + q[..., 1] + b * .28; assert way.near(X, Z)[0].min() > 4.4, (u, way.near(X, Z)[0].min()); X[:, -1], Y[:, -1], Z[:, -1] = X[:, 0], Y[:, 0], Z[:, 0]; C = paint(X, Y, Z, X + Z, 900 + seed) * (.7 + .3 * S(-.1, b, Y - base))[..., None]
    Q = np.stack([X - cx, Y - base, Z - cz], -1); f = np.cross(Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1]); Q, C = (Q, C) if float((f * Q[:-1, :-1]).sum()) > 0 else (Q[::-1], C[::-1]); k = F.rock(f'fall{i}_vrachosschist', cx, -cz, base); k['reachM'] = 210; F.level(k, Q.reshape(-1, 3), C.reshape(-1, 3), grid=Q.shape[:2]); k['levels'] += [{'thin': [1, 2]}, {'thin': [3, 4]}]


def falls(F, L):
    R = np.random.default_rng(41); i = 0
    for a, b, sd, high in P.CUTS:
        for u, lat, s in ((a - 5, 7.6, .95), (a + 2, 6.6, .5), (b + 4, 7.4, 1.15), (b - 1, 6.4, .45)): fallen(F, L, i, u + R.uniform(-2, 2), sd, lat + R.uniform(0, .8), s * R.uniform(.8, 1.2), 700 + i); i += 1


if __name__ == '__main__':
    L = G.Land(Grid(G.PATH)); F = D.File(); n = sum(cutting(F, L, i, *c) for i, c in enumerate(P.CUTS)); k = sum(tor(F, L, i, *c) for i, c in enumerate(P.TORS)); falls(F, L); F.save(OUT); print('corners: cuttings', n, 'tors', k)
