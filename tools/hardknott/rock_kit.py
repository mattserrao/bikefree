#!/usr/bin/env python3
"""[hardknott, second round, 28 Dec 2026] The crags of the two passes: old volcanic rock, blue-grey and nearly black where it is wet, broken upright into ribs and buttresses with grass on the ledges between. One sculpted wall before every step that steep.py
cut into the fells (crags.json), as far as the road sees it; three levels each, packed for the scene's "sculptedRock"; skin: js/engine/weathered-rock.js ("…_vrachos").
   python3 tools/hardknott/rock_kit.py      → models/hardknott/rock.bin.gz (after steep.py)"""
import json, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from dades import rock_kit as D
from hardknott import steep as G, way
noise, S, OUT = D.noise, G.S, os.path.join(way.ROOT, 'models/hardknott/rock.bin.gz')
BLUE, ASH, NIGHT, RUST, LICHEN, TURF, BRACKEN = map(D.rgb, ('#565d61', '#7a7f7d', '#33393c', '#6d5c4a', '#8d8f7c', '#5d6230', '#7c5a30'))
D.W = type('Way', (), {'ll7': staticmethod(lambda x, y: [round(float(way.LA + y / way.K), 7), round(float(way.LO + x / way.KX), 7)])})      # (the writer's own frame: x east, y north)


def even(c, step, soft):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; n = max(8, int(d[-1] / step)); t = np.linspace(0, d[-1], n + 1); return gaussian_filter1d(np.c_[np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])], soft / step, axis=0, mode='nearest')


def seen(L, c, eyes, out_to):
    """how near the nearest place on the road that sees each point stands"""
    out = np.full(len(c), 1e9); t = np.linspace(.03, .94, 40)
    for ex, ey, ez in eyes:
        d = np.hypot(c[:, 0] - ex, c[:, 1] - ez); on = np.nonzero((d < out_to) & (d < out))[0]
        if not len(on): continue
        x, z = ex + (c[on, 0, None] - ex) * t, ez + (c[on, 1, None] - ez) * t; y = ey + (c[on, 2, None] - ey) * t; free = (L.at(x, z) < y + 1.5).all(1); out[on[free]] = d[on[free]]
    return out


def runs(on, gap, least):
    out = []
    for k in np.nonzero(on)[0]:
        if out and k - out[-1][1] <= gap: out[-1][1] = k
        else: out.append([k, k])
    return [(a, b) for a, b in out if b - a >= least]


def wall(F, L, c, name, seed, step):
    """c: x, z along the wall, evenly spaced: buttresses and gullies between them, in pieces of about 100 m"""
    n = len(c); g = lambda q, s: gaussian_filter1d(q, s / step, axis=0, mode='nearest'); t = np.gradient(g(c, 9), axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; o = np.c_[-t[:, 1], t[:, 0]]; up = L.at(*(c - o * 14).T) - L.at(*(c + o * 14).T)
    if np.median(up) < 0: o = -o
    X, Z = c.T; ox, oz = o.T; out_ = lambda q: L.at(X + ox * q, Z + oz * q); s = np.arange(n) * step; foot = np.minimum(out_(13), out_(9)); foot = g(minimum_filter1d(foot, 5), 5) - 2.6; top = g(np.maximum(out_(-12), out_(-17)), 6)
    run_ = min(46, s[-1] * .34); ends = S(0, run_, s) * S(s[-1], s[-1] - run_, s); rib = noise(s, 0 * s, 30, seed + 40); high = np.maximum(top - foot, 4) * (1 + .20 * noise(s, 0 * s, 38, seed) + .16 * rib) + 1.4; high = 2.4 + (high - 2.4) * (.05 + .95 * ends)      # (its top steps up and down: no wall of this rock is level)
    rows = max(8, int(np.percentile(high, 90) / (1.25 if step < 3 else 3.0))); v = np.linspace(0, 1, rows); A = np.repeat(s[:, None], rows, 1); V = np.repeat(v[None], n, 0); Y = foot[:, None] + high[:, None] * V
    # broken into blocks: each stands out or back as one piece, its joints upright and a little askew; between two beds a ledge that sets the rock above it back
    tilt = A + .22 * Y + 2.6 * noise(A * .5, Y, 30, seed + 7); b = (Y + 3.4 * noise(A, 0 * Y, 44, seed + 9) + .10 * A) / 6.2; k = np.floor(b); fb = b - k; w_ = 7.5 + 2.5 * noise(0 * A + 3, k * 91., 20, seed + 13); q = tilt / w_ + .5 * noise(0 * A + 9, k * 57., 20, seed + 14); j = np.floor(q); fr = q - j
    block = noise(j * 41.3 + k * 17.7, k * 29.1 - j * 7.9, 9, seed + 8); big = noise(np.floor(tilt / 23) * 61., 0 * A, 20, seed + 15); lie = 12.5 - 15.5 * V; e = 3.0 * block + 3.4 * big + 1.6 * noise(A, Y * .3, 26, seed + 3) + .6 * noise(A, Y, 5, seed + 5) + .35 * noise(A, Y, 2.6, seed + 6)
    e += block * 1.2 * (fr - .5) - .8 * S(.13, 0, np.minimum(fr, 1 - fr)); e += 1.5 * (.5 - fb) - 1.0 * S(.16, 0, fb)
    cr = np.zeros_like(A); R = np.random.default_rng(seed + 9); at_ = 12.      # gullies
    while at_ < s[-1]: w, dp, le = R.uniform(2.2, 5.), R.uniform(1.4, 4.2), R.uniform(-.25, .25); u = at_ + le * (Y - foot[:, None]) + .8 * noise(Y, 0 * Y + at_, 24, seed + 12); cr = np.maximum(cr, dp * np.exp(-np.abs((A - u) / w) ** 1.5)); at_ += R.uniform(22, 60)
    e = (e - cr) * (.35 + .65 * ends[:, None]) - 3.0 * S(.84, 1, V) ** 2; F_ = np.maximum(lie + e, -4.5); r = way.near(X, Z)[0]; F_ = np.minimum(F_, np.maximum(r - 9.5, 1)[:, None]); PX, PZ = X[:, None] + ox[:, None] * F_, Z[:, None] + oz[:, None] * F_
    n1, n2, n3 = noise(A, Y * .4, 34, seed + 20), noise(A, Y, 7, seed + 21), noise(A, Y, 15, seed + 23); C = BLUE + (ASH - BLUE) * np.clip(.40 + .7 * n1 + .5 * n2, 0, 1)[..., None]; C = C + (RUST - C) * (S(.25, .7, n3) * .45)[..., None]; st = S(.0, .40, noise(A + .1 * Y, Y * .05, 8, seed + 22)) * S(.06, .4, V) * .34; C = C + (NIGHT - C) * st[..., None]; C = C + (LICHEN - C) * (S(.30, .7, noise(A, Y, 5, seed + 24)) * .35)[..., None]
    C = C * (1 - .40 * np.clip(cr / 4, 0, 1) - .22 * S(.5, 1, fb) * .6)[..., None] * (1 + .16 * block)[..., None]; tuft = S(.26, .04, fb) * S(-.1, .3, noise(A, Y, 12, seed + 60)); C = C + ((TURF * (.5 + .5 * (n1 > 0))[..., None] + BRACKEN * (.5 - .5 * (n1 > 0))[..., None]) * .9 - C) * (tuft * .85)[..., None]; C = C + ((TURF + BRACKEN) / 2 * .85 - C) * (S(.10, .0, V) * .7)[..., None]
    pieces = max(1, round(s[-1] / (230 if step < 3 else 800))); behind = {q_: g(np.minimum(L.at(PX[:, -1] - ox * q_, PZ[:, -1] - oz * q_), Y[:, -1] + .5), 6) for q_ in (4, 10, 17)}
    for j_ in range(pieces):
        i0, i1 = round(j_ * (n - 1) / pieces), round((j_ + 1) * (n - 1) / pieces); m = (i0 + i1) // 2; x0, y0, z0 = float(X[m]), float(foot[m]), float(Z[m]); r_ = F.rock(f'{name}{j_}_vrachos', x0, -z0, y0); q_ = slice(i0, i1 + 1); ext = [np.stack([PX[q_] - x0, Y[q_] - y0, PZ[q_] - z0], -1)]; cc = [C[q_]]; tone = C[q_][:, -3:].mean(1)
        for back, dip in ((4, .15), (10, .6), (17, 1.0)):      # (its top goes grassy and down into the ledge)
            bx, bz = PX[q_, -1] - ox[q_] * back, PZ[q_, -1] - oz[q_] * back; h = Y[q_, -1] + (behind[back][q_] - (.3 + 3.0 * (dip == 1.0)) - Y[q_, -1]) * dip; ext.append(np.stack([bx - x0, h - y0, bz - z0], -1)[:, None]); cc.append((tone + ((TURF + BRACKEN) / 2 - tone) * (.35 + .65 * dip))[:, None])
        Q, c_ = np.concatenate(ext, 1), np.concatenate(cc, 1); face = np.cross(Q[1:, :rows - 1] - Q[:-1, :rows - 1], Q[:-1, 1:rows] - Q[:-1, :rows - 1]); face = (face[..., 0] * ox[i0:i1, None] + face[..., 2] * oz[i0:i1, None]).sum()
        if face < 0: Q, c_ = Q[::-1], c_[::-1]      # (its faces look out from the hill)
        F.level(r_, Q.reshape(-1, 3), c_.reshape(-1, 3), grid=Q.shape[:2]); r_['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]
    return n * rows


def main():
    L = G.Land(Grid(G.PATH)); F = D.File(); lines = json.load(open(G.LINES)); eyes = [(*(lambda p: (p[0], way.ele(m) + 3.0, p[1]))(way.plan(m)),) for m in range(9800, 21500, 70)]; total, verts, k = 0, 0, 0
    for c in lines:
        c = even(np.array(c, float), 3., 8.); y = L.at(*c.T); r = way.near(*c.T)[0]; far = minimum_filter1d(seen(L, np.c_[c, y + 10], eyes, 1300), 7); ok = (far < 1300) & (r > 30); close = gaussian_filter1d((far < 260).astype(float), 10, mode='nearest') > .5
        for on, step in ((ok & close, 2.0), (ok & ~close, 5.0)):      # (fine where the road passes close by)
            for a, b in runs(on, 10, 18):
                q = c[max(0, a - 3):b + 4]; q = q[way.near(*q.T)[0] > 30]; q = even(q, step, 5.); verts += wall(F, L, q, f'hk{k}w', 100 + 17 * k, step); total += len(q) * step; k += 1
    F.save(OUT); print(k, 'walls', round(total), 'm', verts, 'corners', os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main()
