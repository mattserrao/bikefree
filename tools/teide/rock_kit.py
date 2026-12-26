#!/usr/bin/env python3
"""[teide treatment, 26 Dec 2026] The Roques de García, in the scenery kits' form; built of crags, their surface is the same worn rock (js/engine/weathered-rock.js, names that end in _vrachos):
  td_cinchado_vrachos Roque Cinchado, 42 m, a broad head on a narrow waist, leaning · td_catedral_vrachos the Cathedral, 96 m · td_torre…, td_muro…, td_dedo… the row that runs out into the plain, 30–60 m ·
  td_zapatilla_vrachos the Queen's Shoe, a natural arch like a lady's shoe · td_huevo…_malpais Teide's eggs, balls of black lava that rolled down over the pale pumice
  python3 tools/teide/rock_kit.py [--look out.jpg]      → models/teide/rock.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora.rock_kit import M, SCALE, S, flat, noise, rgb, right, shade
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAND, OCHRE, RUST, BROWN, DARK, PALE = (rgb(q) for q in ('#a8977e', '#957762', '#805a49', '#6b5148', '#4b3f3b', '#b9a98f'))
# each rock is a few crags grown into one another: (x, z, height, half its width, half its depth, which outline, lean x, lean z, seed)
OUT = {'spire': ((0, 1.62), (.07, 1.32), (.18, 1.08), (.34, .94), (.50, .80), (.64, .70), (.76, .52), (.87, .36), (.95, .20), (1, .07)), 'block': ((0, 1.45), (.08, 1.18), (.22, 1.02), (.42, .98), (.60, .90), (.76, .82), (.88, .62), (.96, .40), (1, .16)),
       'cinchado': ((0, 1.12), (.05, .92), (.12, .76), (.20, .62), (.28, .52), (.35, .48), (.41, .60), (.47, .86), (.55, 1.02), (.66, 1.12), (.76, 1.06), (.85, .90), (.92, .68), (.97, .44), (1, .20))}
SHAPES = {      # pale: up to which share of its height the softer sand-coloured bed goes
    'td_cinchado_vrachos': (.33, [(0, 0, 42, 12.5, 10.5, 'cinchado', 5, .5, 6), (3.5, -2, 40, 7.5, 6.5, 'cinchado', 4, 0, 9), (-14, 5, 6, 7, 5, 'block', 0, 0, 12), (15, 7, 4, 5, 5, 'block', 0, 0, 15)]),
    'td_catedral_vrachos': (.10, [(0, 0, 96, 19, 17, 'spire', -3, 2, 31), (-21, 3, 74, 16, 14, 'spire', -2, 0, 32), (19, 4, 80, 15, 14, 'spire', 3, 0, 33), (37, 1, 54, 14, 13, 'spire', 4, 1, 34), (-39, -2, 50, 14, 13, 'spire', -3, 0, 35), (8, -13, 58, 12, 9, 'spire', 0, -2, 36), (-11, -12, 47, 12, 9, 'block', 0, 0, 37), (54, 4, 28, 13, 11, 'block', 0, 0, 38), (-55, 3, 24, 13, 11, 'block', 0, 0, 39)]),
    'td_torre_vrachos': (.16, [(0, 0, 58, 12, 11, 'spire', 3, -2, 44), (10, 3, 38, 9, 9, 'spire', 2, 0, 45), (-9, 2, 30, 9, 8, 'block', -1, 0, 46), (3, -8, 20, 8, 6, 'block', 0, 0, 47)]),
    'td_muro_vrachos': (.18, [(-34, 0, 27, 12, 9, 'block', 0, 0, 57), (-17, 2, 41, 12, 10, 'spire', -2, 0, 58), (0, -1, 34, 12, 9, 'block', 0, 1, 59), (15, 1, 46, 11, 10, 'spire', 2, 0, 60), (30, 0, 31, 11, 9, 'spire', 2, 0, 61), (44, 2, 16, 11, 8, 'block', 0, 0, 62)]),
    'td_dedo_vrachos': (.2, [(0, 0, 34, 6.6, 6, 'spire', -2, 1, 72), (6, 2, 18, 6, 5, 'spire', 1, 0, 73), (-6, 1, 11, 6, 5, 'block', 0, 0, 74)]),
}


def crag(m, q, pale, whole):
    """one crag: broken planes that lean in, beds of uneven hardness that stand out or are eaten back, a torn head"""
    cx, cz, H, a, b, form, lx, lz, seed = q; l = m.l; big = whole > 60 and H > 40; nu, nv = ((50, 44) if form == 'cinchado' else (36, 30) if big else (28, 20), (24, 19) if form == 'cinchado' else (18, 14) if big else (14, 9), (12, 9) if big else (10, 7))[l]; R = np.random.default_rng(seed); foot = -9.
    y = np.r_[foot, np.linspace(0, H, nv)]; th = np.arange(nu) / nu * math.tau; T, Y = np.meshgrid(th, y); V = np.clip(Y / H, 0, 1); hs, ws = np.array(OUT[form], float).T; w = np.interp(V, hs, ws)
    # planes: the outline at each height is what they leave; each leans and turns a little with the height
    r = np.full(T.shape, 1.32); n = 8
    for i in range(n): g = (i + R.uniform(-.28, .28)) / n * math.tau + .5 * np.sin(V * R.uniform(2, 5) + i) * .35; d = R.uniform(.80, 1.02) + .10 * np.sin(V * R.uniform(4, 9) + 2 * i); c = np.cos(T - g); r = np.where(c > .12, np.minimum(r, d / np.maximum(c, .12)), r)
    # beds
    bz = np.cumsum(R.uniform(.7, 2.0, 200) * max(1.1, H / 24)); hard = R.uniform(-1, 1, 201); yb = Y + 1.4 * np.sin(T * 2 + seed) + .10 * (np.cos(T) * a); k = np.searchsorted(bz, np.clip(yb + 12, 0, None)); r = r * (1 + .055 * hard[np.minimum(k, 200)] * S(.02, .10, V))
    x, z = np.sin(T) * a * r * w, -np.cos(T) * b * r * w; s = min(a, b)
    f = noise(x + 200 + seed * 7, z + Y * .8 + 200, s * .62, seed) * s * .13 + noise(x + 200, z * 1.0 + Y * 1.3 + 300, s * .27, seed + 1) * s * .075 + noise(x * 1.7 + 100, z * 1.7 + Y * 1.9 + 100, s * .16, seed + 2) * s * .035; x = x + np.sin(T) * f; z = z - np.cos(T) * f
    # clefts that run down it
    for g in R.uniform(0, math.tau, 3): dd = (T - g - .25 * np.sin(V * 5 + g) + math.pi) % math.tau - math.pi; c = 1 - .30 * np.exp(-(dd / .13) ** 2) * S(.06, .3, V); x, z = x * c, z * c
    Yt = Y + S(.70, 1, V) * noise(x + 400, z + 400, s * .5, seed + 3) * H * .055; x = x + cx + lx * V ** 2; z = z + cz + lz * V ** 2; P = np.dstack([x, Yt, z])
    dv = np.gradient(P, axis=0); du = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; mid = P.mean(1, keepdims=True); N *= np.where(((P - mid) * N).sum(2, keepdims=True).mean() < 0, -1, 1)
    mix = lambda A, B, k_: A + (np.asarray(B) - A) * np.clip(k_, 0, 1)[..., None]; tone = np.interp(yb, np.r_[0, bz] - 12, hard); yy = (Yt + .10 * x) / whole; j_ = .05 * noise(x + 90, z + Yt * .4 + 90, 9, 3)
    C = mix(np.ones(P.shape) * OCHRE, RUST, S(-.2, .8, tone)); C = mix(C, BROWN, S(.1, .6, noise(x + 150, z + Yt + 150, 17, 5)) * .7); C = mix(C, mix(np.ones(P.shape) * SAND, PALE, S(0, .8, tone)), S(pale + .025, pale - .025, yy + j_)); C = mix(C, DARK, S(.04, .0, np.abs(yy + j_ - pale - .035)) * .6)
    hollow = np.clip(-f / (s * .16), 0, 1); C = C * (1.0 * (1 - .30 * hollow) * (.80 + .24 * S(0, .4, V)))[..., None]; C = np.clip(C, 0, 255); nr = P.shape[0] - 1
    m.add(P.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3), [t for j in range(nr) for i in range(nu) for t in (j * nu + i, (j + 1) * nu + i, j * nu + (i + 1) % nu, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu)])
    top = P[-1]; c = top.mean(0); c[1] = top[:, 1].max() + .2; m.add(np.vstack([top, c]), np.tile([0., 1, 0], (nu + 1, 1)), np.vstack([C[-1], C[-1].mean(0)]), [t for i in range(nu) for t in (i, nu, (i + 1) % nu)])


def shoe(m):
    """one tube of rock from the toe over the instep to the heel and down to the ground: the arch is what lies under it"""
    from scipy.interpolate import CubicSpline
    K = np.array([(-9.5, -1.5, 0, 2.6, 2.6), (-8.2, 1.1, .3, 2.7, 3.0), (-4.6, 2.1, .1, 2.1, 2.8), (-.8, 4.6, -.1, 1.9, 2.5), (2.9, 8.1, 0, 2.0, 2.5), (5.6, 10.0, .2, 1.9, 2.3), (7.3, 8.6, .3, 1.55, 1.9), (7.9, 5.2, .2, 1.05, 1.4), (8.1, 2.0, 0, 1.25, 1.6), (8.2, -2.0, 0, 2.2, 2.5)]); l = m.l; ns, nu = ((64, 30), (30, 15), (14, 8))[l]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(K[:, :2], axis=0).T))]; s = np.linspace(0, d[-1], ns); Q = CubicSpline(d, K)(s); T_ = CubicSpline(d, K)(s, 1)[:, :3]; T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
    B = np.array([0, 0, 1.]); U = np.cross(B, T_); U /= np.linalg.norm(U, axis=1, keepdims=True); a = np.arange(nu) / nu * math.tau; D = np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * B; R = Q[:, 3, None] * np.abs(np.cos(a)) + Q[:, 4, None] * np.abs(np.sin(a)); R = np.sqrt((Q[:, 3, None] * np.cos(a)) ** 2 + (Q[:, 4, None] * np.sin(a)) ** 2); P = Q[:, None, :3] + D * R[..., None]
    f = noise(P[..., 0] + 50, P[..., 2] + P[..., 1] * .9 + 50, 2.3, 5) * .42 + noise(P[..., 0] * 1.2 + 80, P[..., 2] + P[..., 1] * 1.4 + 80, .95, 6) * .20; hard = np.random.default_rng(4).uniform(-1, 1, 60)[np.clip(((P[..., 1] + .12 * P[..., 0] + 6) / .85).astype(int), 0, 59)]; P = P + D * (f + .13 * hard)[..., None]
    N = np.cross(np.gradient(P, axis=0), np.roll(P, -1, 1) - np.roll(P, 1, 1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N *= np.where((N * D).sum(2).mean() < 0, -1, 1); mix = lambda A, C_, k_: A + (np.asarray(C_) - A) * np.clip(k_, 0, 1)[..., None]
    C = mix(np.ones(P.shape) * rgb('#a88a66'), rgb('#8a6a50'), S(-.3, .8, hard)); C = mix(C, rgb('#c4a982'), S(.05, .5, noise(P[..., 0] + 20, P[..., 1] + 20, 3.1, 9)) * .7) * (.86 + .20 * S(-.5, .5, f))[..., None]
    m.add(P.reshape(-1, 3), N.reshape(-1, 3), np.clip(C, 0, 255).reshape(-1, 3), [t for j in range(ns - 1) for i in range(nu) for t in (j * nu + i, (j + 1) * nu + i, j * nu + (i + 1) % nu, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu)])
    for x, z, h, a_ in ((-12, 2.5, 1.6, 2.2), (11.5, -1.6, 1.4, 1.8), (3, 3.4, .9, 1.3)): crag(m, (x, z, h, a_, a_ * .8, 'block', 0, 0, int(x * 7) + 200), -1, 12)


def egg(m, seed):
    """a ball of lava some 4 m through, crusted and cracked, a little sunk"""
    l = m.l; nu, nv = ((40, 24), (20, 12), (11, 7))[l]; th = np.arange(nu) / nu * math.tau; ph = np.linspace(.02, math.pi * .93, nv + 1); T, F = np.meshgrid(th, ph); D = np.dstack([np.sin(F) * np.sin(T), np.cos(F), np.sin(F) * np.cos(T)]); q = D * 2.1 + 40 + seed * 5; f = noise(q[..., 0] + q[..., 1] * .7, q[..., 2] + q[..., 1] * .4, .9, seed) * .16 + noise(q[..., 0] * 1.3 + q[..., 1], q[..., 2] * 1.3 - q[..., 1] * .6, .37, seed + 1) * .10; crack = np.minimum(np.abs(noise(q[..., 0] + q[..., 1], q[..., 2] - q[..., 1] * .5, 1.15, seed + 2)), np.abs(noise(q[..., 0] - q[..., 1] * .6, q[..., 2] + q[..., 1], .8, seed + 3))); r = 2.0 * (1 + f - .10 * S(.10, 0, crack)); P = D * r[..., None] * [1.08, .92, 1.0] + [0, 1.35, 0]
    N = np.cross(np.gradient(P, axis=0), np.roll(P, -1, 1) - np.roll(P, 1, 1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N *= np.where((N * D).sum(2).mean() < 0, -1, 1); C = (np.ones(P.shape) * rgb('#3a3230')) * (.72 + .5 * S(0, .14, crack) + .5 * f)[..., None]
    m.add(P.reshape(-1, 3), N.reshape(-1, 3), np.clip(C, 0, 255).reshape(-1, 3), [t for j in range(nv) for i in range(nu) for t in (j * nu + i, (j + 1) * nu + i, j * nu + (i + 1) % nu, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu)]); c = P[0].mean(0); m.add(np.vstack([P[0], c]), np.tile([0., 1, 0], (nu + 1, 1)), np.tile(C[0].mean(0), (nu + 1, 1)), [t for i in range(nu) for t in (i, nu, (i + 1) % nu)])


def rock(m, q):
    if callable(q): return q(m)
    pale, L = q; [crag(m, c, pale, max(v[2] for v in L)) for c in (L if m.l < 2 else [v for v in L if v[2] > .3 * L[0][2]])]


SHAPES.update({'td_zapatilla_vrachos': shoe, 'td_huevoa_malpais': lambda m: egg(m, 3), 'td_huevob_malpais': lambda m: egg(m, 8)})


def main():
    A = {}
    if '--look' in sys.argv:
        pick = sys.argv[3:] or list(SHAPES)[:5]
        for n in pick: m = M(7); m.l = 0; rock(m, SHAPES[n]); A[n] = flat(m)
        shade(A, sys.argv[sys.argv.index('--look') + 1], pick, dist=250 if len(sys.argv) < 5 else 34, eye=30 if len(sys.argv) < 5 else 6, step=88 if len(sys.argv) < 5 else 17); return
    for n, q in SHAPES.items():
        for l in range(3): m = M(7); m.l = l; rock(m, q); o = right(m).out(); o['osTrim'] = base64.b64encode(bytes(o['triangles'] * 3)).decode(); A[n + ('' if not l else f'-lod{l}')] = o
    out = os.path.join(ROOT, 'models/teide/rock.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Teide — tools/teide/rock_kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':')); print({n: a['triangles'] for n, a in A.items()}, len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
