#!/usr/bin/env python3
"""[bealach treatment, 26 Dec 2026] The red sandstone of the corrie: one unbroken face for every band of rock that ground.py has cut into the two hills (walls.json), as far as the road sees it. Each lies on the land's own step: its foot in the grass below,
its top a worn shoulder that goes back into the ledge above. Three levels each; packed for the scene's "sculptedRock"; skin: js/engine/weathered-rock.js ("…_vrachosbeds").
   python3 tools/bealach/rock_kit.py      → models/bealach/rock.bin.gz (after ground.py)"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, minimum_filter1d
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from dades import rock_kit as D
from bealach import ground as G, plan as P, way
noise = D.noise; S = G.S; OUT = os.path.join(way.ROOT, 'models/bealach/rock.bin.gz')
RED, ROSE, SAND, DEEP, STAIN, TURF, STRAW = map(D.rgb, ('#7e604c', '#8f6f58', '#a68b72', '#5f483c', '#4a3c36', '#5d6a34', '#83763f'))
D.W = type('Way', (), {'ll7': staticmethod(lambda x, y: [round(float(way.LA + y / way.K), 7), round(float(way.LO + x / way.KX), 7)])})      # (the writer's own frame: x east, y north)


def even(c, step, soft):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; n = max(8, int(d[-1] / step)); t = np.linspace(0, d[-1], n + 1); q = np.c_[np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])]; e = gaussian_filter1d(q, soft / step, axis=0, mode='nearest'); return e


def seen(L, c, eyes):
    """which points of a line the road sees, and how near the nearest eye that does stands"""
    out = np.full(len(c), 1e9); t = np.linspace(.03, .94, 46)
    for ex, ey, ez in eyes:
        d = np.hypot(c[:, 0] - ex, c[:, 1] - ez); on = np.nonzero((d < 1750) & (d < out))[0]
        if not len(on): continue
        x, z = ex + (c[on, 0, None] - ex) * t, ez + (c[on, 1, None] - ez) * t; y = ey + (c[on, 2, None] - ey) * t; free = (L.at(x, z) < y + 1.5).all(1); out[on[free]] = d[on[free]]
    return out


def runs(on, gap, least):
    i = np.nonzero(on)[0]; out = []
    for k in i:
        if out and k - out[-1][1] <= gap: out[-1][1] = k
        else: out.append([k, k])
    return [(a, b) for a, b in out if b - a >= least]


def wall(F, L, c, name, seed, step):
    """c: x, z along the wall, evenly spaced: one face in pieces of about 100 m"""
    n = len(c); g = lambda q, s: gaussian_filter1d(q, s / step, axis=0, mode='nearest'); t = np.gradient(g(c, 9), axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; o = np.c_[-t[:, 1], t[:, 0]]; up = L.at(*(c - o * 14).T) - L.at(*(c + o * 14).T)
    if np.median(up) < 0: o = -o; up = -up
    X, Z = c.T; ox, oz = o.T; out_ = lambda q: L.at(X + ox * q, Z + oz * q); foot = np.minimum(out_(13), out_(10)); foot = g(minimum_filter1d(foot, 5), 5) - 2.6; top = g(np.maximum(out_(-13), out_(-18)), 6); s = np.arange(n) * step; run_ = min(75, s[-1] * .38); ends = S(0, run_, s) * S(s[-1], s[-1] - run_, s); high = np.maximum(top - foot, 4) * (1 + .07 * noise(s, 0 * s, 46, seed)) + 1.2; high = 3 + (high - 3) * (.06 + .94 * ends)
    rows = max(8, int(np.percentile(high, 90) / (2.0 if step < 3 else 3.8))); v = np.linspace(0, 1, rows); A = np.repeat(s[:, None], rows, 1); V = np.repeat(v[None], n, 0); Y = foot[:, None] + high[:, None] * V; bz = Y + P.DIP[0] * (X[:, None] - 1800) + P.DIP[1] * (Z[:, None] - 1300) + 2.5 * noise(A, 0 * A, 160, 3)
    lie = 12.5 - 15.5 * V; e = 2.0 * noise(A, Y * .25, 44, seed + 3) + 1.3 * noise(A, Y * .5, 19, seed + 4) + .6 * noise(A, Y, 7.5, seed + 5)
    for thick, k_, dep, sh in ((9.4, 1.9, 1.2, 31), (3.5, .75, .5, 47)):      # beds, thick and thin: each its own face, a shadowed line between two
        b = bz / thick; j = np.floor(b); fr = b - j; e += k_ * noise(A * .5, j * 71., 30, sh + 1) - dep * S(.15, .0, np.minimum(fr, 1 - fr))
    cr = np.zeros_like(A); R = np.random.default_rng(seed + 9); at_ = 8.      # upright clefts and gullies
    while at_ < s[-1]: w, dp, le = R.uniform(2.6, 6.5), R.uniform(1.2, 4.6), R.uniform(-.10, .10); q = at_ + le * (Y - foot[:, None]) + .8 * noise(Y, 0 * Y + at_, 24, seed + 10); cr = np.maximum(cr, dp * np.exp(-np.abs((A - q) / w) ** 1.5)); at_ += R.uniform(20, 58)
    e = (e - cr) * (.4 + .6 * ends[:, None]) - 3.2 * S(.86, 1, V) ** 2; F_ = lie + e; r = way.near(X, Z)[0]; assert r.min() > 9, (name, r.min()); F_ = np.minimum(F_, (r - 8.5)[:, None])
    PX, PZ = X[:, None] + ox[:, None] * F_, Z[:, None] + oz[:, None] * F_
    n1, n2, band = noise(A, Y * .4, 40, seed + 20), noise(A, Y, 9, seed + 21), noise(0 * A + 5, bz, 8.5, 44); C = RED + (ROSE - RED) * np.clip(.5 + .6 * n1 + .35 * band, 0, 1)[..., None]; C = C + (SAND - C) * (np.clip(band * 1.35 - .1, 0, 1) * .5)[..., None]; C = C + (DEEP - C) * (np.clip(-band * 1.3 - .2, 0, 1) * .55)[..., None]
    st = S(.05, .42, noise(A, Y * .06, 9, seed + 22)) * S(.10, .5, V) * .30 * S(-.1, .4, n1); C = C + (STAIN - C) * st[..., None]; fine = noise(0 * A + 9, bz, 3.4, 51); C = C * (1 + .09 * np.clip(fine * 1.6, -1, 1) + .07 * n2)[..., None] * (1 - .26 * np.clip(cr / 4, 0, 1))[..., None]
    b = bz / 9.4; tuft = S(.16, .04, b - np.floor(b)) * S(.0, .35, noise(A, Y, 13, seed + 60)) * .8; C = C + (TURF * .9 - C) * tuft[..., None]      # (grass on the ledges)
    foot_ = S(.10, .0, V) * .7; C = C + ((TURF + STRAW) / 2 * .85 - C) * foot_[..., None]; pieces = max(1, round(s[-1] / (230 if step < 3 else 800))); behind = {q: g(np.minimum(L.at(PX[:, -1] - ox * q, PZ[:, -1] - oz * q), Y[:, -1] + .5), 6) for q in (4, 10, 17)}
    for j in range(pieces):
        i0, i1 = round(j * (n - 1) / pieces), round((j + 1) * (n - 1) / pieces); k = (i0 + i1) // 2; x0, y0, z0 = float(X[k]), float(foot[k]), float(Z[k]); r_ = F.rock(f'{name}{j}_vrachosbeds', x0, -z0, y0); q = slice(i0, i1 + 1); ext = [np.stack([PX[q] - x0, Y[q] - y0, PZ[q] - z0], -1)]; cc = [C[q]]; tone = C[q][:, -3:].mean(1)
        for back, dip in ((4, .15), (10, .6), (17, 1.0)):      # (its top: a shoulder that goes grassy and down into the ledge)
            bx, bz_ = PX[q, -1] - ox[q] * back, PZ[q, -1] - oz[q] * back; h = Y[q, -1] + (behind[back][q] - (.3 + 3.0 * (dip == 1.0)) - Y[q, -1]) * dip; ext.append(np.stack([bx - x0, h - y0, bz_ - z0], -1)[:, None]); cc.append((tone + ((TURF + STRAW) / 2 - tone) * (.35 + .65 * dip))[:, None])
        Q, c_ = np.concatenate(ext, 1), np.concatenate(cc, 1)
        face = np.cross(Q[1:, :rows - 1] - Q[:-1, :rows - 1], Q[:-1, 1:rows] - Q[:-1, :rows - 1]); face = (face[..., 0] * ox[i0:i1, None] + face[..., 2] * oz[i0:i1, None]).sum()
        if face < 0: Q, c_ = Q[::-1], c_[::-1]      # (its faces look out from the hill: test/bealach-parts.test.mjs)
        F.level(r_, Q.reshape(-1, 3), c_.reshape(-1, 3), grid=Q.shape[:2]); r_['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]
    return n * rows


def island(F):
    """Skye (skye.py) in tiles, drawn from everywhere along the road; the low green land before it is the ground's own"""
    from bealach import skye as K; X, Z, H, kind, deep = K.heights(); C = K.colours(); j_ = np.arange(0, H.shape[0], 1); i_ = np.nonzero(X[0] <= -12560)[0]; rows = np.arange(0, len(j_), 110)
    for a in rows[:-1] if len(j_) - rows[-1] < 40 else rows:
        b = min(a + 110, len(j_) - 1) if a + 150 < len(j_) else len(j_) - 1; J, I = np.ix_(np.arange(a, b + 1), i_[::-1]); h = H[J, I]
        if h.max() < K.FROM: continue
        y = np.where(h > K.FROM - 40, h, h - 26 - .5 * np.maximum(0, K.FROM - 40 - h)); x0, z0 = float(X[J, I].mean()), float(Z[J, I].mean()); r = F.rock(f'skye{a}_skye', x0, -z0, 300.); r['reachM'] = 26000; Q = np.stack([X[J, I] - x0, y - 300., Z[J, I] - z0], -1); c_ = C[J, I]
        if np.cross(Q[1, 0] - Q[0, 0], Q[0, 1] - Q[0, 0])[1] < 0: Q, c_ = Q[::-1], c_[::-1]      # (its faces look up)
        F.level(r, Q.reshape(-1, 3), c_.reshape(-1, 3), grid=Q.shape[:2]); r['levels'] += [{'thin': [1, 1]}, {'thin': [1, 1]}]


def main():
    L = G.Land(Grid(G.PATH)); F = D.File(); lines = json.load(open(G.LINES)); eyes = [(*(lambda p: (p[0], way.ele(m) + 3.2, p[1]))(way.plan(m)),) for m in range(4300, 10500, 60)]; total, verts, k = 0, 0, 0
    for i, c in enumerate(lines):
        c = even(np.array(c, float), 3., 10.); y = L.at(*c.T); r = way.near(*c.T)[0]; far = seen(L, np.c_[c, y + 12], eyes); far = minimum_filter1d(far, 9)
        ok = (far < 1700) & (r > 24); near = gaussian_filter1d((far < 330).astype(float), 12, mode='nearest') > .5
        for on, step in ((ok & near, 2.6), (ok & ~near, 6.5)):      # (fine where the road passes close by)
            for a, b in runs(on, 12, 14):
                q = c[max(0, a - 3):b + 4]; q = q[way.near(*q.T)[0] > 24]; q = even(q, step, 6.); verts += wall(F, L, q, f'bn{k}w', 100 + 17 * k, step); total += len(q) * step; k += 1
    island(F); F.save(OUT); print(k, 'walls', round(total), 'm', verts, 'corners')


if __name__ == '__main__': main()
