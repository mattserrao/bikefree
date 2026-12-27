#!/usr/bin/env python3
"""[buttevalley treatment, 26 Dec 2026] The red rock of Butte Valley, sculpted: buttes (a fan of rubble, a belt of thin ledges, one sheer face split by upright joints, a hard cap), mittens with their thumbs, spires, the long cliffs far off, and the ledges and canyon walls beside the road.
Each is a grid of columns (round it, or along it) and rows (upwards), so its triangles need not be stored; packed for the scene's "sculptedRock"; its skin: js/engine/weathered-rock.js ("…_vrachos": one sheer mass with dark runs of water, for what stands far off, where drawn courses read as brickwork; "…_vrachosbeds": level beds, for the ledges and walls at the road).
   python3 tools/buttevalley/rock_kit.py      → models/buttevalley/rock.bin.gz (after ground.py)"""
import json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora.rock_kit import noise
from dades.rock_kit import File as DadesFile
from buttevalley import plan as P, way as W
S = W.S; OUT = os.path.join(W.ROOT, 'models/buttevalley/rock.bin.gz')
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
RED, ROSE, SAND, DEEP, STAIN, RUBBLE = map(rgb, ('#c25c40', '#d97a56', '#e6a67e', '#8c4030', '#5e362c', '#b8674a'))
mix = lambda a, b, k: a + (b - a) * np.asarray(k)[..., None]
soft = lambda q, s, ring=False: ndimage.gaussian_filter1d(q, s, axis=0, mode='wrap' if ring else 'nearest')


class File(DadesFile):
    def rock(s, name, x, y, z): la, lo = W.ll7(x, y); s.rocks.append({'name': name, 'at': [la, lo], 'y': round(float(z), 2), 'levels': []}); return s.rocks[-1]


def joints(A, V, length, seed, every, deep, ring):
    """upright clefts along a face: A metres along it, V 0–1 up it → how deep each spot lies in one"""
    R = np.random.default_rng(seed); out, at_ = np.zeros_like(A), R.uniform(0, every[0])
    while at_ < length - every[0] * .5:
        w, dp, le, lo, hi = R.uniform(.9, 2.9) * every[0] / 16, R.uniform(*deep), R.uniform(-.9, .9), R.choice((-.1, -.1, .12, .3)), R.choice((.7, 1.2, 1.2)); d = A - at_ - le * V * 6 - .8 * noise(V * 40, 0 * V + at_, 9, seed + 1)
        if ring: d = (d + length / 2) % length - length / 2
        out = np.maximum(out, dp * np.exp(-np.abs(d / w) ** 1.4) * S(lo - .08, lo + .1, V) * S(hi + .08, hi - .12, V)); at_ += R.uniform(*every)
    return out


def paint(A, Z, face, talus, top, cleft, seed, high):
    """colours: beds in the face, dark runs of water down from the rim, dusty rubble at the foot, a pale worn head"""
    n1, n2, band = noise(A, Z * .4, 42, seed + 41), noise(A, Z, 10, seed + 42), noise(0 * A + 5, Z + 3 * noise(A, 0 * A, 90, seed), 9, 44)
    C = mix(np.broadcast_to(RED, A.shape + (3,)), ROSE, np.clip(.42 + .55 * n1 + .35 * band, 0, 1)); C = mix(C, SAND, np.clip(band * 1.3 - .35, 0, 1) * .5); C = mix(C, DEEP, np.clip(-band * 1.3 - .2, 0, 1) * .5)
    run = S(.06, .42, noise(A, Z * .05, 9, seed + 43)) * .6 + S(.2, .5, noise(A, Z * .03, 3.6, seed + 45)) * .35; C = mix(C, STAIN, np.clip(run, 0, .72) * face); C = C * (1 - .45 * np.clip(cleft / 5, 0, 1) * face)[..., None]
    wide_ = noise(0 * A + 3, Z + 5 * noise(A, 0 * A, 140, seed + 3), 21, seed + 47); C = C * (1 + .20 * np.clip(wide_ * 1.6, -1, 1) * face)[..., None]
    C = mix(C, mix(np.broadcast_to(RUBBLE, A.shape + (3,)), DEEP, np.clip(.35 + .7 * noise(A, Z * 2.2, 17, seed + 46), 0, 1) * .55), talus); C = mix(C, SAND, top * .35); return C * (1 + .07 * n2)[..., None]


def butte(F, name, x0, y0, half, high, long_, turn, kind, seed, cols, reach=None):
    """one rock that stands by itself"""
    base = W.ground(x0, y0); slim = kind in ('spire', 'thumb'); th = np.linspace(0, math.tau, cols + 1); a, b = half * math.sqrt(long_), half / math.sqrt(long_); p = 2.2 if slim else 3.0; r0 = (np.abs(np.cos(th) / a) ** p + np.abs(np.sin(th) / b) ** p) ** (-1 / p)
    ring = lambda cell, sd: noise(np.cos(th) * half + 700, np.sin(th) * half + 900, cell, seed + sd); r0 = r0 * (1 + (.13 if not slim else .10) * ring(half * .9, 1) + (.07 if not slim else .05) * ring(half * .36, 2)); arc = np.r_[0, np.cumsum(np.hypot(np.diff(r0 * np.cos(th)), np.diff(r0 * np.sin(th))))]; length = arc[-1]
    # (height as a share of the whole, how far out as a share of r0 plus metres)
    foot = reach or (high * .95 if not slim else high * .42); ft = .36 if not slim else .22; belt = .10 if not slim else .06; rows_t, rows_b, rows_c, rows_k, rows_h = (22, 9, 20, 8, 5) if not slim else (26, 5, 22, 5, 3)
    t = np.linspace(0, 1, rows_t, endpoint=False); u = np.linspace(0, 1, rows_b, endpoint=False); c = np.linspace(0, 1, rows_c, endpoint=False); k = np.linspace(0, 1, rows_k, endpoint=False); q = np.linspace(0, 1, rows_h)
    up = np.r_[ft * t ** 1.18, ft + belt * u, ft + belt + (.90 - ft - belt) * c, .90 + .10 * k, 1 + .012 * q]; out = np.r_[foot * (1 - t) ** (1.55 if not slim else 1.2) + 2, 2 - 2 * u, 0 * c, 0 * k, 0 * q]
    lean = .05 if not slim else .34; shrink = np.r_[1 + .16 * (1 - t) * 0, 1 + 0 * u, 1 - lean * c ** 1.5, 1 - lean - (.03 if not slim else .12) * k, (1 - lean - (.05 if not slim else .2)) * (1 - q) ** .8]; n = len(up); U = np.repeat(up[None], cols + 1, 0); A = np.repeat(arc[:, None], n, 1); Z = U * high; j = np.arange(n)
    face = (S(ft - .01, ft + .05, up) * S(1.004, .985, up))[None] * np.ones_like(A); tal = (S(ft + .02, ft - .03, up))[None] * np.ones_like(A); top = S(.985, 1.002, up)[None] * np.ones_like(A); V = np.clip((U - ft) / (1 - ft), 0, 1)
    X_, Y_ = np.cos(th)[:, None] * half + 700, np.sin(th)[:, None] * half + 900; N = lambda cell, hc, sd: noise(X_ + 0 * Z + 31 * np.floor(Z / hc), Y_ + 0 * Z, cell, seed + sd); smooth = lambda cell, hc, sd: noise(X_ + Z / hc, Y_ - Z / hc, cell, seed + sd)
    cl = joints(A, V, length, seed + 9, (13, 30) if not slim else (7, 15), (1.6, 6.5) if not slim else (.8, 2.4), True)
    d = face * ((3.8 if not slim else 1.0) * smooth(24 if not slim else 9, 7, 11) + (1.6 if not slim else .6) * smooth(9 if not slim else 5, 4, 12) - cl) - face * (.9 if not slim else .4) * (np.sin(Z / 3.1 + 2 * smooth(60, 9, 13)) > .72)
    step = np.floor(u * 4) / 4 - u; d[:, rows_t:rows_t + rows_b] += (7 if not slim else 2) * (step + .5)[None] - 1; kstep = np.r_[1.6, 1.6, -.6, -.6, 1.2, 1.2, -1, -2.4][:rows_k] if not slim else np.zeros(rows_k); d[:, rows_t + rows_b + rows_c:rows_t + rows_b + rows_c + rows_k] += kstep[None]
    gul = S(1, .55, np.abs(noise(X_ * 1.0, Y_ * 1.0, 19 if not slim else 8, seed + 15))) ; fan = tal * (1 - tal * S(.12, 0, U)); d = d + tal * S(0, .25, U / ft) * ((6.5 if not slim else 1.5) * smooth(28 if not slim else 10, 60, 16) + (2.2 if not slim else .9) * smooth(7 if not slim else 4, 5, 17) - (3.4 if not slim else 1.5) * S(.30, 0, np.abs(noise(X_, Y_, 11 if not slim else 5, seed + 23))) + (1.1 if not slim else .6) * noise(X_ + Z * 1.7, Y_ - Z * 1.3, 3.4 if not slim else 1.9, seed + 24)) * S(1.02, .7, U / ft)
    if slim: saw = (Z + 1.2 * smooth(40, 99, 31)) / 4.6; d = d + tal * S(0, .12, U / ft) * (2.6 * (saw - np.floor(saw) - .5) - 2.4 * S(.26, 0, np.abs(noise(X_, Y_, 6.5, seed + 33))) * S(1.05, .5, U / ft))      # (a spire's foot: thin shelves, washed through by gullies)
    r = np.maximum(r0[:, None] * shrink[None] + out[None] * (1 + .22 * ring(half * .5, 18))[:, None] + d, .05 * half * shrink[None]); r[-1] = r[0]; Z[-1] = Z[0]; r[:, -1] = 0
    Z = Z + top * (1.6 * smooth(30, 99, 19) - 1.0) * (U > 1.001) - face * 0; ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn)); ox, oy = r * np.cos(th)[:, None], r * np.sin(th)[:, None]; px, py = x0 + ox * ca + oy * sa, y0 - ox * sa + oy * ca
    if kind == 'hero':      # (one shoulder lower than the head)
        s = S(.35, .62, (ox / a)); Z = np.where(U > ft + belt, Z - s * (Z - high * (ft + belt)) * .40, Z)
    land = W.ground(px, py) - base; wk = S(ft * .9, 0, U); Z = Z + land * wk; Z[:, 0] = land[:, 0] - 5
    C = paint(A, Z + base, face, tal, top, cl, seed, high); hol = np.clip((ndimage.gaussian_filter(r, (3, 2), mode=('wrap', 'nearest')) - r) * .20, 0, 1) * face; C = C * (1 - .34 * hol)[..., None]; C[-1] = C[0]
    R = F.rock(f'{name}_vrachos', x0, y0, base); Q = np.stack([px - x0, Z, -(py - y0)], -1); put(F, R, Q, C, [(2, 2), (5, 4)]); return px, py


def put(F, R, Q, C, thin):
    """a grid of corners, turned so that its faces look outwards (up on the whole)"""
    e, g = Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1]; n = np.cross(e, g); 
    if n[..., 1].sum() < 0: Q, C = Q[::-1], C[::-1]
    F.level(R, Q.reshape(-1, 3), C.reshape(-1, 3), grid=Q.shape[:2]); R['levels'] += [{'thin': list(t)} for t in thin]


def cliff(F, name, c, seed, step, rows):
    """one of the long cliffs far off: rubble, belt, sheer face, a flat head that goes back and down; both its ends turn back into the land"""
    pts = np.array([W.xy(*p) for p in c['path']]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; m = np.arange(0, s[-1] + step, step); m = np.minimum(m, s[-1]); L = s[-1]; f = lambda q: np.interp(m, s, q); bk = np.array(c['back'], float); bx, by = f(bk[:, 0]), f(bk[:, 1]) * CLIFF_SIGN; high = c['H'] * 1.12; dep = c['depth']
    X, Y = f(pts[:, 0]), f(pts[:, 1]); g = 90 / step; X, Y, bx, by = (ndimage.gaussian_filter1d(q, g * .4, mode='nearest') for q in (X, Y, bx, by)); l = np.hypot(bx, by); bx, by = bx / l, by / l; e = np.minimum(m, L - m); R_ = min(dep * .55, L * .3); turn = R_ * (1 - np.sqrt(np.clip(1 - (1 - np.clip(e / R_, 0, 1)) ** 2, 0, 1)))
    ft, belt = .40, .09; t, u, k = np.linspace(0, 1, rows[0], endpoint=False), np.linspace(0, 1, rows[1], endpoint=False), np.linspace(0, 1, rows[2]); up = np.r_[ft * t ** 1.15, ft + belt * u, ft + belt + (1 - ft - belt) * k, 1.01, 1.0, .5, -.05]; back = np.r_[-high * .78 * (1 - t) ** 1.5 - 2, -2 + 2 * u, .05 * high * k, .05 * high + 9 * 1., dep * .55, dep * .85, dep * 1.15]
    n = len(up); nf = n - 4; A = np.repeat(m[:, None], n, 1); U = np.repeat(up[None], len(m), 0); Z = U * high * (1 + .07 * noise(m, 0 * m, 210, seed) + .03 * noise(m, 0 * m, 60, seed + 1))[:, None] * (.50 + .50 * S(0, .85, e / R_) * (1 - .0 * m) + .14 * np.minimum(0, noise(m, 0 * m, 130, seed + 21)) - .22 * S(.15, .45, noise(m, 0 * m, 260, seed + 22)) * (e > R_))[:, None]; j = np.arange(n); face = ((up > ft) & (j < nf))[None] * np.ones_like(A); tal = ((up <= ft) & (j < nf))[None] * np.ones_like(A); top = (j >= nf)[None] * np.ones_like(A); V = np.clip((U - ft) / (1 - ft), 0, 1)
    cl = joints(A, V, L, seed + 9, (22, 60), (3, 11), False); cl = cl * face; sway = 26 * noise(m, 0 * m, 170, seed + 3) + 13 * noise(m, 0 * m, 62, seed + 4); d = -sway[:, None] * np.where(j < nf, 1, 0)[None] + cl - face * (3.2 * noise(A, Z * .3, 27, seed + 5)) - tal * S(0, .2, U) * (7 * noise(A, Z, 38, seed + 6)); d[:, -4] += (-sway) * 1; B = back[None] + d + turn[:, None] * np.where(j < nf, 1., .4)[None]; B[:, nf:] = np.maximum(B[:, nf:], B[:, nf - 1:nf] + np.r_[5., 9, 14, 20][None])
    px, py = X[:, None] + bx[:, None] * B, Y[:, None] + by[:, None] * B; base = W.ground(X, Y); land = W.ground(px, py); low = np.minimum(land, base[:, None] + 12); y = base[:, None] + Z + (low - base[:, None]) * S(ft, 0, U); y[:, 0] = land[:, 0] - 6; y[:, -1] = land[:, -1] - 8; y[:, -2] = np.minimum(y[:, -2], np.maximum(land[:, -2], base + high * .5)); fade = S(-.02, .16, e / R_)[:, None]; y = np.where(j[None] < 1, y, land - 6 + (y - land + 6) * fade) if L > 300 else y
    C = paint(A, y, face, tal, top, cl, seed, high); c0 = len(m) // 2; ox, oy, oz = float(X[c0]), float(Y[c0]), float(base[c0]); per = max(1, round(L / 640))
    for i in range(per):
        a, z = round(i * (len(m) - 1) / per), round((i + 1) * (len(m) - 1) / per); z = min(z + 8, len(m) - 1); q = slice(a, z + 1); h = (a + z) // 2; ox, oy, oz = float(X[h]), float(Y[h]), float(base[h]); R = F.rock(f'{name}{i}_vrachos', ox, oy, oz); put(F, R, np.stack([px[q] - ox, y[q] - oz, -(py[q] - oy)], -1), C[q], [(2, 2), (4, 3)])


def wall(F, name, table, sd, seed, step=1.25, rows=44):
    """a face of rock beside the road, on the road's own line, never nearer than plan.WALLS says less its bulges (least 6.6 m from the middle)"""
    a, z = table[0][0], table[-1][0]; m = np.arange(a, z + .1, step); g = lambda q, s: ndimage.gaussian_filter1d(q, s, mode='nearest'); foot, high = g(P.side(m, table, 1), 6), g(P.side(m, table, 2), 7); i = np.arange(len(W.M)); k = np.clip(m / W.STEP, 0, len(i) - 1); f = lambda q: np.interp(k, i, q)
    rx, ry = g(f(W.RX), 14), g(f(W.RY), 14); q = np.hypot(rx, ry); rx, ry = sd * rx / q, sd * ry / q; X, Y, H = f(W.X), f(W.Y), f(W.H); s = np.r_[0, np.cumsum(np.hypot(np.diff(X + rx * foot), np.diff(Y + ry * foot)))]; v = np.linspace(0, 1, rows) ** 1.15; V = np.repeat(v[None], len(m), 0); A = np.repeat(s[:, None], rows, 1)
    low = g(ndimage.minimum_filter1d(np.minimum(H, W.ground(X + rx * (foot - 2), Y + ry * (foot - 2))), 9), 4) - 1.6; rim = H + high * (1 + .13 * noise(s, 0 * s, 44, seed) + .08 * noise(s, 0 * s, 15, seed + 1)) - .2; Z = low[:, None] + np.maximum(rim - low, .6)[:, None] * V; t = Z - H[:, None]; big = S(1, 16, high)[:, None]; hh = high[:, None]
    out = 2.1 * noise(A, Z * .3, 34, seed + 3) + 1.2 * noise(A, Z * .6, 14, seed + 4) + .55 * noise(A, Z, 6, seed + 5) + .22 * noise(A, Z * 1.4, 2.7, seed + 6); bz = Z + 1.8 * noise(A, 0 * A, 110, seed + 2)
    for thick, kk, dep, sh in ((5.2, 1.5, .7, 31), (1.7, .38, .32, 47)): b = bz / thick + .3 * noise(A, 0 * A, 70, seed + sh); jj = np.floor(b); fr = b - jj; out += kk * noise(A * .7, jj * 71., 17, seed + sh + 1) - dep * S(.15, 0, np.minimum(fr, 1 - fr))
    cl = joints(A, V, s[-1], seed + 9, (13, 34), (.8, 3.4), False) * S(2, 10, hh); out = (out - cl) * (.25 + .75 * big) - (.10 * np.maximum(0, t)) - 4.2 * S(.82, 1, V) ** 2 * big + .9 * S(.16, 0, V) * big; F_ = np.maximum(foot[:, None] - out, 6.6 + .4 * noise(A, Z, 5, seed + 13)); PX, PY = X[:, None] + rx[:, None] * F_, Y[:, None] + ry[:, None] * F_
    C = paint(A, Z, 0 * A + 1, S(.10, 0, V), S(.93, 1, V), cl, seed, 30); hol = np.clip((ndimage.gaussian_filter(F_, (3.5, 2.2)) - F_) * -.4, 0, 1); C = C * (1 - .34 * hol)[..., None]; ext = [np.stack([PX, Z, PY], -1)]; cc = [C]; tone = C[:, -3:].mean(1)
    for bk_, dip in ((3.5, .10), (9, .55), (16, 1.)): bx, by = PX[:, -1] + rx * bk_, PY[:, -1] + ry * bk_; gr = g(np.minimum(W.ground(bx, by), Z[:, -1] + .5), 5) - (.2 + 2.4 * (dip == 1.)); hz = Z[:, -1] + (gr - Z[:, -1]) * dip + (1 - dip) * .6 * noise(s, 0 * s + bk_, 8, seed + 30); ext.append(np.stack([bx, hz, by], -1)[:, None]); cc.append((tone * .97)[:, None])
    Q, C = np.concatenate(ext, 1), np.concatenate(cc, 1); n = max(1, round((z - a) / 150))
    for j in range(n):
        i0, i1 = round(j * (len(m) - 1) / n), round((j + 1) * (len(m) - 1) / n); c = (i0 + i1) // 2; o = np.array([X[c], H[c], Y[c]]); i1 = min(i1 + 11, len(m) - 1); q = Q[i0:i1 + 1] - o;      # (some columns over the next piece: no slit at the join, near or far)
        q = np.stack([q[..., 0], q[..., 1], -q[..., 2]], -1); c_ = C[i0:i1 + 1]; R = F.rock(f'{name}{j}_vrachosbeds', *(float(o[0]), float(o[2]), float(o[1])))
        if sd > 0: q, c_ = q[::-1], c_[::-1]      # (its faces look at the road)
        F.level(R, q.reshape(-1, 3), c_.reshape(-1, 3), grid=q.shape[:2]); R['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]
    any_ = W.near(PX, PY)[0]; assert any_.min() > 6.2, (name, 'stands in the road', float(any_.min())); print(name, n, 'pieces, nearest to any road:', round(float(any_.min()), 2))


def block(size, seed, lod):
    """one fallen block: a broken cube of beds, sunk a little, its corners split off → corners (its own foot at 0), colours, triangles"""
    R = np.random.default_rng(900 + seed); nu, nv = ((30, 17), (18, 11), (10, 7))[lod]; th = np.linspace(0, math.tau, nu + 1); ph = np.linspace(-math.pi / 2, math.pi / 2, nv); T_, F_ = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.cos(F_) * np.cos(T_), np.sin(F_), np.cos(F_) * np.sin(T_)], -1); half = np.array([R.uniform(.62, .95), R.uniform(.42, .68), R.uniform(.5, .8)]) * size
    planes = [np.array(q, float) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; N = [(q + R.normal(0, .10, 3), np.abs(q @ half)) for q in planes] + [(lambda v: (v, np.abs(v * half).sum() * R.uniform(.62, .84)))(np.array([R.choice((-1, 1)) * R.uniform(.4, 1), R.uniform(-.2, 1), R.choice((-1, 1)) * R.uniform(.4, 1)])) for _ in range(6)]
    r = np.full(T_.shape, 1e3)
    for n, d in N: d = d / np.linalg.norm(n); n = n / np.linalg.norm(n); c = D @ n; r = np.minimum(r, np.where(c > .02, d / np.maximum(c, .02), 1e3))
    V = D * r[..., None]; y = V[..., 1]; b = y / (.17 * size) + seed; f = b - np.floor(b); V = V * (1 - .045 * S(.2, 0, np.minimum(f, 1 - f)) + .03 * noise(T_ * 3, y * 2, 1.0, seed))[..., None]; a, e = R.uniform(-.16, .16), R.uniform(0, math.tau); c, s = math.cos(a), math.sin(a); V = np.stack([V[..., 0] * c - V[..., 1] * s, V[..., 0] * s + V[..., 1] * c, V[..., 2]], -1); c, s = math.cos(e), math.sin(e); V = np.stack([V[..., 0] * c + V[..., 2] * s, V[..., 1] + half[1] * .74, -V[..., 0] * s + V[..., 2] * c], -1); V[-1] = V[0]
    C = paint(T_ * size, V[..., 1] + seed * 3, S(.95, .2, D[..., 1]), S(.10, 0, V[..., 1] / size) * .7, S(.7, .95, D[..., 1]), 0 * T_, seed, size); I = []; w = nv
    for i in range(nu):
        for j in range(nv - 1): k = i * w + j; I += [k, k + 1, k + w + 1, k, k + w + 1, k + w]
    return V.reshape(-1, 3), C.reshape(-1, 3), np.array(I)


def arch(F):
    """a free-standing arch across the end of a straight: two legs that grow out of a low bench, the span thick on one side"""
    m, o, on, wide, high = P.ARCH; h = math.radians(W.head(m - 130)); x0, y0 = W.pos(m, o); x0, y0 = x0 + math.sin(h) * on, y0 + math.cos(h) * on; base = W.ground(x0, y0); ux, uy = math.cos(h), -math.sin(h); n, k = 84, 30; t = np.linspace(0, 1, n); a = math.pi * (1 - t); half = wide / 2 - 5
    cx = half * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72; cy = (high - 5) * np.abs(np.sin(a)) ** .62 - 3 * (np.sin(a) < .02); dx, dy = np.gradient(cx), np.gradient(cy); l = np.hypot(dx, dy); nx, ny = -dy / l, dx / l; th = np.linspace(0, math.tau, k); T_, U = np.meshgrid(t, th, indexing='ij'); low = np.clip(1 - np.sin(math.pi * T_) ** .8, 0, 1)
    A_ = T_ * 110; r1 = (3.3 + 4.6 * low ** 2.2 + 1.3 * (T_ < .5)) * (1 + .17 * noise(A_, U * 3, 13, 5) + .08 * noise(A_, U * 5, 5, 6)); r2 = (3.6 + 4.2 * low ** 2.0) * (1 + .14 * noise(A_, U * 3, 15, 7)); q = lambda f: np.sign(f) * np.abs(f) ** .8; p1, p2 = q(np.cos(U)) * r1, q(np.sin(U)) * r2; X = cx[:, None] + nx[:, None] * p1; Y = cy[:, None] + ny[:, None] * p1; bed = Y / 2.6; f = bed - np.floor(bed); s = 1 - .07 * S(.2, 0, np.minimum(f, 1 - f)); Z = p2 * s; X[:, -1], Y[:, -1], Z[:, -1] = X[:, 0], Y[:, 0], Z[:, 0]
    C = paint(A_, Y + 7, 0 * A_ + .8, S(4, 0, Y) * .6, 0 * A_, 0 * A_, 91, high); C[:, -1] = C[:, 0]; Q = np.stack([X * ux + Z * math.sin(h), Y, -(X * uy + Z * math.cos(h))], -1); c = Q.mean(1, keepdims=True); e, g = Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1]; N = np.cross(e, g)
    if (N * (Q - c)[:-1, :-1]).sum() < 0: Q, C = Q[::-1], C[::-1]
    R = F.rock('arch_vrachosbeds', x0, y0, base); F.level(R, Q.reshape(-1, 3), C.reshape(-1, 3), grid=Q.shape[:2]); R['levels'] += [{'thin': [2, 2]}, {'thin': [4, 3]}]
    butte(F, 'archbench', x0 + ux * 40, y0 + uy * 40, 13, 17, 1.6, 20, 'spire', 95, 80, reach=12); butte(F, 'archknob', x0 - ux * 46, y0 - uy * 46, 9, 11, 1.4, 70, 'spire', 96, 64, reach=9)


def blocks(F):
    """the fallen blocks, one mesh for each stretch of 400 m"""
    by = {}
    for q in P.BLOCKS: by.setdefault(int(q[0] // 400), []).append(q)
    for g, L in sorted(by.items()):
        m = sum(q[0] for q in L) / len(L); x0, y0 = W.pos(m, 0); z0 = W.ele(m); r = F.rock(f'block{g:02d}_vrachosbeds', x0, y0, z0)
        for lod in range(3):
            V, C, I, n = [], [], [], 0
            for m_, o, size, seed in L:
                for k, (du, dv, s) in enumerate(((0, 0, size), (size * 1.05, size * .5, size * .34), (-size * .8, size * .75, size * .24))):
                    if lod == 2 and k: continue
                    x, y = W.pos(m_ + du, o + (dv if o > 0 else -dv)); assert W.near(np.array([x]), np.array([y]))[0][0] > 5.2 + s * .95, ('a block in the road', m_, k); v, c, i = block(s, seed + 40 * k, min(2, lod + (k > 0))); gr = min(float(W.ground(x + a, y + b)) for a, b in ((0, 0), (s * .5, 0), (-s * .5, 0), (0, s * .5), (0, -s * .5))); V.append(v + [x - x0, gr - z0 - .06 * s, -(y - y0)]); C.append(c); I.append(i + n); n += len(v)
            F.level(r, np.concatenate(V), np.concatenate(C), I=np.concatenate(I))
    print(len(P.BLOCKS), 'blocks in', len(by), 'heaps')


CLIFF_SIGN = 1



def main():
    global CLIFF_SIGN; F = File(); cliffs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cliffs.json')))
    c = cliffs[8]; p = np.array(W.xy(*c['path'][30])); b = c['back'][30]; far = lambda s: float(W.near(p[0] + b[0] * 90, p[1] + s * b[1] * 90)[0]); CLIFF_SIGN = 1 if far(1) > far(-1) else -1
    for name, m, o, half, high, long_, turn, kind, seed in P.BUTTES:
        x, y = W.pos(m, o)
        if kind == 'sisters':
            hd = math.radians(W.head(m))
            for j, (u, v, r, h) in enumerate(((-34, 4, 12.5, 82), (0, -7, 14, 100), (31, 5, 10.5, 70))): butte(F, f'sister{"abc"[j]}', x + math.sin(hd) * u + math.cos(hd) * v, y + math.cos(hd) * u - math.sin(hd) * v, r, h, 1.25, 20 + 50 * j, 'spire', seed + j, 84)
            continue
        butte(F, name, x, y, half, high, long_, turn, kind, seed, {'mesa': 190, 'spire': 110}.get(kind, 250), reach=104 if name == 'merrick' else None)
        if kind == 'mitten': a = math.radians(turn); q = half * math.sqrt(long_) + 26; butte(F, name + 'thumb', x + math.cos(a) * q, y - math.sin(a) * q, 13, high * .84, 1.7, turn, 'thumb', seed + 5, 72)
    x, y = P.hero(); _, _, _, half, high, long_, turn, kind, seed = P.HERO; butte(F, 'sundown', x, y, half, high, long_, turn, kind, seed, 330)
    for i, c in enumerate(cliffs): near = i in (8, 9, 10, 11, 12); cliff(F, f'cliff{"abcdefghijklm"[i]}x', c, 200 + i * 7, 7. if near else 16., (7, 4, 11) if near else (4, 3, 6))
    for name, s, T, seed in P.WALLS: wall(F, name, T, -1 if s == 'left' else 1, seed)
    arch(F); blocks(F); F.save(OUT)


if __name__ == '__main__': main()
