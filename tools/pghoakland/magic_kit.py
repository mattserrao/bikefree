#!/usr/bin/env python3
"""[pittsburgh showcase, second polish, 22 Dec 2026] What is there for the wonder of it, a street kit of its own (tools/pittsburgh_kit.py: the same format, two levels each).
  tp_*  Phipps' topiary: bears, foxes, an owl, deer, clipped from fir and hung with lights · gr_* the garden railway: an engine, its tender and coaches, a village
  ln_*  things that stand by the road once each: a bonfire, a glass flower stall, a wall of lanterns, a skating pond, a mill at work · dino, chair, cookies: for whoever looks
Round shapes are fields (Blob): balls and limbs that melt into one another, cut into triangles where the field is nought, so an animal is one smooth thing.
A thing looks out along −z. python3 tools/pghoakland/magic_kit.py      → models/pittsburgh/magic.json"""
import base64, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from skimage.measure import marching_cubes, find_contours
from pittsburgh_kit import M, P, rgb, SNOW, IRON, GREEN, RED, GOLD
STRINGS, GLOW, REACH, FOOT, ASSETS = {}, {}, {}, {}, {}
WARM = '#ffd596'
r2 = lambda p: [round(float(q), 2) for q in p]
CIRC = lambda r, y, n=24, x=0, z=0: [r2((x + np.cos(a) * r, y, z + np.sin(a) * r)) for a in np.linspace(0, 2 * np.pi, n + 1)]
def lean(m):      # a centimetre and seven degrees are fine enough: the file is a third smaller for it
    m.V = list(np.round(np.array(m.V) * 100) / 100); N = np.array(m.N, float); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; m.N = list(np.round(N * 9) / 9 + 1e-6); m.C = list(np.round(np.array(m.C) / 5) * 5); return m
def keep(name, f, reach=200, foot=.5, glow=None, strings=None):
    ASSETS[name] = [lean(f(0)).pack(), lean(f(1)).pack()]; REACH[name] = reach; FOOT[name] = foot
    if glow: GLOW[name] = glow
    if strings: STRINGS[name] = strings


# ---------------------------------------------------------------------------------------------------------------- shapes that melt together
def lump(p, s=1.0): return (np.sin(p[0] * 3.1 * s + 1.3 * np.sin(p[1] * 2.3 * s)) * np.sin(p[1] * 3.7 * s + 1.1 * np.sin(p[2] * 2.9 * s)) + np.sin(p[2] * 3.3 * s + 1.7 * np.sin(p[0] * 2.1 * s))) * .5
class Blob:
    """parts: ball(at, radii[, turn about x]) · limb(points [(x, y, z, r)…]); k: how far they melt."""
    def __init__(s, k=.12): s.parts, s.k = [], k
    def ball(s, c, r, tilt=0, col=0): s.parts.append(('b', np.array(c, float), np.array([r] * 3 if np.isscalar(r) else r, float), tilt, col)); return s
    def limb(s, pts, col=0): [s.parts.append(('l', np.array(a, float), np.array(b, float), 0, col)) for a, b in zip(pts, pts[1:])]; return s
    def both(s, f): [f(q) for q in (-1, 1)]; return s
    def field(s, X):
        D = None; best = np.full(X[0].shape, 1e9); who = np.zeros(X[0].shape, int)
        for t, a, b, tilt, col in s.parts:
            if t == 'b':
                y, z = X[1] - a[1], X[2] - a[2]; c, n = np.cos(tilt), np.sin(tilt); y, z = y * c - z * n, y * n + z * c; q = np.sqrt(((X[0] - a[0]) / b[0]) ** 2 + (y / b[1]) ** 2 + (z / b[2]) ** 2); g = np.sqrt(((X[0] - a[0]) / b[0] ** 2) ** 2 + (y / b[1] ** 2) ** 2 + (z / b[2] ** 2) ** 2) + 1e-6; d = q * (q - 1) / g
            else:
                v = b[:3] - a[:3]; w = [X[i] - a[i] for i in range(3)]; t_ = np.clip(sum(w[i] * v[i] for i in range(3)) / (v @ v + 1e-9), 0, 1); d = np.sqrt(sum((w[i] - v[i] * t_) ** 2 for i in range(3))) - (a[3] + (b[3] - a[3]) * t_)
            m = d < best; best = np.where(m, d, best); who = np.where(m, col, who)
            if D is None: D = d
            else: h = np.clip(s.k - np.abs(D - d), 0, None) / s.k; D = np.minimum(D, d) - h * h * s.k * .25
        return D, who
    def box(s, pad):
        L = np.array([np.concatenate([a[:3] - np.max(b), a[:3] + np.max(b)]) if t == 'b' else np.concatenate([np.minimum(a[:3] - a[3], b[:3] - b[3]), np.maximum(a[:3] + a[3], b[:3] + b[3])]) for t, a, b, _, _ in s.parts]); return L[:, :3].min(0) - pad, L[:, 3:].max(0) + pad
    def mesh(s, cell, rough=0, freq=1.0):
        lo, hi = s.box(cell * 2 + rough); ax = [np.arange(lo[i], hi[i] + cell, cell) for i in range(3)]; X = np.meshgrid(*ax, indexing='ij'); D, _ = s.field(X)
        if rough: D = D + rough * lump(X, freq)
        V, F, _, _ = marching_cubes(D, 0, spacing=(cell,) * 3); V = V + lo; e = cell * .6; g = lambda d: s.field([V[:, i] + d[i] for i in range(3)])[0] + (rough * lump([V[:, i] + d[i] for i in range(3)], freq) if rough else 0)
        N = np.stack([g(e * np.eye(3)[i]) - g(-e * np.eye(3)[i]) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; C = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); flip = (C * N[F[:, 0]]).sum(1) < 0; F[flip] = F[flip][:, ::-1]; return V, N, F, s.field([V[:, i] for i in range(3)])[1]
    def rings(s, step, tilt=.3, every=.15, size=.05, cell=.06, out=.03, y0=.15):
        """lights laid round it, line by line, each line a little on the slant."""
        lo, hi = s.box(.15); S = []; ax, az = np.arange(lo[0], hi[0], cell), np.arange(lo[2], hi[2], cell); X, Z = np.meshgrid(ax, az, indexing='ij'); y = lo[1] + y0; mz = (lo[2] + hi[2]) / 2
        while y < hi[1] + 1:
            Y = y + (Z - mz) * tilt; D, _ = s.field([X, Y, Z])
            for c in find_contours(np.where(Y > y0 * .6, D, 1.0), out):
                if len(c) * cell < every * 2.5: continue
                q = c[::max(1, int(.12 / cell))]; q = np.vstack([q, c[-1:]]); S.append({'pts': [r2((lo[0] + a * cell, y + (lo[2] + b * cell - mz) * tilt, lo[2] + b * cell)) for a, b in q], 'every': every, 'size': size})
            y += step
        return S
def put(m, geo, cols, leaf=0, snow=0, glow=0, gloss=0):
    """a Blob's mesh into a model: cols its parts' colours; leaf: how strongly it is mottled as clipped fir."""
    V, N, F, W = geo; C = np.array([rgb(c) for c in cols])[np.minimum(W, len(cols) - 1)]; R = np.random.default_rng(5)
    if leaf: h = np.clip((lump(V.T, 4.2) + .5 * lump(V.T, 9)) * .5 + .5, 0, 1)[:, None]; C = C * (1 - leaf * .55 + leaf * .95 * h) * R.choice([1 - .2 * leaf, 1, 1 + .2 * leaf], (len(V), 1))
    C = C * (.62 + .38 * np.clip(.5 + .5 * N[:, 1:2] + .35, 0, 1))
    if snow: t = np.clip((N[:, 1:2] - .5) / .3, 0, 1) * snow; C = C + (rgb(SNOW) - C) * t
    m.add(V, N, np.round(C / 6) * 6, F.reshape(-1).tolist(), glow, gloss); return m


# ---------------------------------------------------------------------------------------------------------------- Phipps' topiary
FIR, FIR2, FROST = '#2f6a35', '#23512a', '#cfdde2'
def eyes(m, pts, r=.05): [m.ball(*p, r, '#0d0f12', 7, 0, .95) for p in pts]
def scarf(m, x, y, z, r, th, col, col2, hang, tilt=0, seg=20, far=0, stripes=5):      # wound once about a neck, one end hanging in front
    n = seg if not far else seg // 2; u = np.array([0, np.cos(tilt), np.sin(tilt)]); m.ring(x, y, z, r, th, n, col, axis=u, sides=7 if not far else 4)
    for i in range(stripes): c = col2 if i % 2 else col; h = hang / stripes; m.box(x + r * .55, y - th - (i + 1) * h, z - r - th * .35, th * 2.3, h * 1.01, th * .7, c, .08)
def bear(pose):
    B = Blob(.22)
    if pose == 'walk':
        B.ball((0, 1.22, .15), (.62, .58, 1.05)).ball((0, 1.3, -.72), (.5, .5, .55)).limb([(0, 1.4, -.9, .4), (0, 1.52, -1.45, .33)]).ball((0, 1.55, -1.55), (.33, .32, .36)).limb([(0, 1.48, -1.75, .2), (0, 1.42, -2.02, .13)]); B.both(lambda q: B.limb([(q * .36, 1.05, -.75, .27), (q * .37, .5, -.72 - q * .22, .2), (q * .37, .14, -.8 - q * .3, .2)]).limb([(q * .36, 1.05, .8, .32), (q * .37, .5, .82 + q * .2, .22), (q * .37, .14, .74 + q * .26, .21)]).ball((q * .24, 1.86, -1.42), .1)); return B, [(-.15, 1.63, -1.82), (.15, 1.63, -1.82)], (0, 1.45, -2.13), (0, 1.38, -1.2, .45, 1.15)
    # skating upright: one leg pushing off behind, arms out for balance
    B.ball((0, 1.45, 0), (.56, .72, .5)).ball((0, 1.05, .04), (.6, .5, .52)).limb([(0, 2.0, -.05, .36), (0, 2.35, -.12, .32)]).ball((0, 2.45, -.12), (.36, .34, .35)).limb([(0, 2.38, -.36, .19), (0, 2.34, -.58, .13)]).limb([(.24, .85, 0, .28), (.26, .3, -.12, .2), (.26, .22, -.2, .19)]).limb([(-.26, .9, .1, .28), (-.42, .62, .6, .2), (-.46, .6, .86, .19)]); B.both(lambda q: B.limb([(q * .42, 1.85, 0, .22), (q * .92, 1.72 - .2 * q, -.22, .16), (q * 1.2, 1.78 - .26 * q, -.42, .16)]).ball((q * .25, 2.75, -.06), .11)); return B, [(-.15, 2.54, -.44), (.15, 2.54, -.44)], (0, 2.38, -.71), (0, 2.12, -.06, .42, .1)
def tp_bear(pose, k=1, col=FROST):
    B, E, nose, S = bear(pose)
    def f(far):
        m = put(M(1), B.mesh(.125 if not far else .23, .02 if not far else 0, 3), [col], .5 if not far else .2, .7); eyes(m, E, .055); m.ball(*nose, .085, '#101216', 8, 0, .8); scarf(m, *S[:4], .12, RED, '#f4efe2', .7, S[4] if pose == 'walk' else 0, far=far)
        if pose != 'walk':
            for x, y, z, a in ((.26, .06, -.22, 0), (-.46, .44, .9, .5)): m.box(x, y - .06, z, .035, .1, .62, '#c9d2dc', 0, 0, .9)
        m.V = [v * k for v in m.V]; return m
    return f, [{**q, 'pts': [r2(np.array(p) * k) for p in q['pts']]} for q in B.rings(.24, .22, .16, .05)]
def fox(pose):
    B = Blob(.12)
    if pose == 'sit': B.ball((0, .5, .2), (.3, .42, .36)).limb([(0, .75, .02, .22), (0, 1.05, -.1, .17)]).ball((0, 1.22, -.14), (.23, .2, .23)).limb([(0, 1.17, -.3, .11), (0, 1.13, -.5, .045)]).limb([(.2, .2, .5, .13), (.5, .18, .42, .19), (.62, .22, .05, .15), (.52, .24, -.2, .05)]); B.both(lambda q: B.limb([(q * .13, .7, -.08, .11), (q * .14, .1, -.2, .085)]).limb([(q * .15, 1.36, -.1, .09), (q * .19, 1.6, -.08, .025)]).ball((q * .26, .2, .12), (.12, .2, .24))); return B, [(-.11, 1.26, -.34), (.11, 1.26, -.34)], (0, 1.14, -.56)
    B.limb([(0, .75, .45, .22), (0, .82, 0, .23), (0, .85, -.4, .22)]).limb([(0, .95, -.5, .16), (0, 1.08, -.66, .15)]).ball((0, 1.14, -.76), (.19, .17, .2)).limb([(0, 1.08, -.9, .1), (0, 1.03, -1.1, .04)]).limb([(0, .82, .6, .1), (0, .92, .95, .2), (0, 1.0, 1.35, .15), (0, 1.05, 1.6, .03)]); B.both(lambda q: B.limb([(q * .13, .7, -.4, .1), (q * .14, .38, -.62 + q * .12, .07), (q * .14, .08, -.6 + q * .24, .06)]).limb([(q * .13, .7, .45, .13), (q * .14, .4, .62 - q * .14, .075), (q * .14, .08, .5 - q * .26, .06)]).limb([(q * .12, 1.26, -.73, .07), (q * .16, 1.46, -.71, .02)])); return B, [(-.1, 1.18, -.93), (.1, 1.18, -.93)], (0, 1.04, -1.16)
def tp_fox(pose):
    B, E, nose = fox(pose)
    def f(far): m = put(M(2), B.mesh(.075 if not far else .14, .012 if not far else 0, 5), ['#8a5a26'], .5 if not far else .2, .45); eyes(m, E, .035); m.ball(*nose, .045, '#101216', 7, 0, .8); return m
    return f, B.rings(.15, .2, .11, .042, .04, .02, .1)
def owl():
    B = Blob(.14); B.ball((0, 1.75, 0), (.62, .85, .56)).ball((0, 2.6, -.04), (.58, .46, .5)); B.both(lambda q: B.limb([(q * .36, 2.92, -.1, .13), (q * .5, 3.24, -.12, .03)]).ball((q * .56, 1.7, .06), (.16, .72, .4))); return B
def tp_owl():
    B = owl()
    def f(far):
        m = M(3); s = 14 if not far else 8; m.lathe(0, 0, 0, [(.75, 0), (.52, .2), (.48, .85), (.5, .95), (.02, 1.0)], s, '#5b4332'); put(m, B.mesh(.115 if not far else .22, .025 if not far else 0, 4), [FIR], .8 if not far else .35, .75)
        for q in (-1, 1): m.lathe(q * .24, 2.66, -.46, [(.25, 0), (.25, .05), (.2, .07), (.01, .08)], s, '#ffcf6a', .75, axis=(q * .16, .05, -1)); m.ball(q * .255, 2.665, -.56, .1, '#101216', 10, 0, .95); m.ball(q * .24, .98, -.35, .13, '#e0a03a', 7)
        m.lathe(0, 2.56, -.5, [(.09, 0), (.05, .12), (.005, .2)], 6, '#e0a03a', axis=(0, -.5, -1)); return m
    return f, B.rings(.22, .1, .15, .05)
def deer(pose):
    B = Blob(.13); B.ball((0, 1.5, .1), (.36, .38, .78)).ball((0, 1.52, -.5), (.32, .4, .36)); B.both(lambda q: B.limb([(q * .19, 1.35, -.55, .17), (q * .19, .75, -.58, .075), (q * .19, .06, -.6 - (q > 0) * .02, .06)]).limb([(q * .19, 1.4, .62, .22), (q * .2, .85, .76, .09), (q * .2, .06, .68, .06)])); B.limb([(0, 1.6, .85, .1), (0, 1.5, 1.0, .05)])
    if pose == 'up': B.limb([(0, 1.7, -.65, .24), (0, 2.3, -.95, .15)]).ball((0, 2.45, -1.05), (.16, .17, .24)).limb([(0, 2.4, -1.2, .11), (0, 2.33, -1.46, .07)]); B.both(lambda q: B.ball((q * .28, 2.55, -.95), (.15, .06, .07))); return B, [(-.13, 2.5, -1.18), (.13, 2.5, -1.18)], (0, 2.35, -1.52)
    B.limb([(0, 1.6, -.7, .24), (0, 1.1, -1.3, .14)]).ball((0, .9, -1.45), (.16, .24, .17)).limb([(0, .78, -1.5, .11), (0, .5, -1.6, .07)]); B.both(lambda q: B.ball((q * .28, 1.06, -1.38), (.15, .06, .07))); return B, [(-.14, .9, -1.56), (.14, .9, -1.56)], (0, .45, -1.64)
ANT = [[(.08, 2.58, -.98), (.2, 2.95, -.86), (.48, 3.3, -.82), (.52, 3.75, -.98)], [(.2, 2.95, -.86), (.2, 3.3, -1.12)], [(.4, 3.2, -.82), (.75, 3.5, -.88)], [(.5, 3.5, -.9), (.34, 3.75, -.78)]]
def tp_deer(pose):
    B, E, nose = deer(pose)
    def f(far):
        m = put(M(4), B.mesh(.10 if not far else .19, .016 if not far else 0, 4), [FIR], .8 if not far else .35, .7); eyes(m, E, .04); m.ball(*nose, .06, RED if pose == 'up' else '#101216', 8, .8 if pose == 'up' else 0, .8)
        if pose == 'up': [m.rod((q * a[0], a[1], a[2]), (q * b[0], b[1], b[2]), .035, .025, 5 if not far else 3, '#8a6a46') for q in (-1, 1) for A in ANT for a, b in zip(A, A[1:])]; m.ring(0, 1.95, -.78, .3, .09, 16 if not far else 8, GREEN, axis=(0, .8, -.5), lump=.3); m.bow(0, 1.7, -1.0, 1.1)
        return m
    return f, B.rings(.19, .15, .13, .045, .05, .025) + ([{'pts': [r2((q * a, b, c)) for a, b, c in A], 'every': .12, 'size': .045} for q in (-1, 1) for A in ANT] if pose == 'up' else [])
def pond(r):      # ice for the skaters, a bank of snow round it, the marks of their blades
    def f(far):
        m = M(6); s = 40 if not far else 20; m.lathe(0, 0, 0, [(r, .05, '#9fc0dc'), (r * .6, .051, '#bcd6ea'), (.01, .052, '#d6e8f4')], s, '#bcd6ea', .06, .95); m.lathe(0, 0, 0, [(r + 1.1, -.12), (r + .75, .16), (r + .3, .24), (r - .05, .05)], s, SNOW)
        if not far:
            for k in range(6): a0 = k * 1.1; [m.quad(*[(np.cos(a) * q + (k % 3 - 1) * r * .25, .062, np.sin(a) * q) for a, q in ((a1, rr), (a1 + .12, rr), (a1 + .12, rr + .03), (a1, rr + .03))], '#eef6fc', both=True) for a1 in np.arange(a0, a0 + 2.4, .12) for rr in (r * (.3 + .08 * k),)]
        return m
    return f


# ---------------------------------------------------------------------------------------------------------------- the garden railway (an engine as long as a sofa)
def wheel(m, x, y, z, r, s, spokes=8):
    m.lathe(x, y, z, [(r, 0), (r, .05), (r * .86, .06), (r * .84, .03)], s, '#1b1d21', gloss=.4, axis=(np.sign(x), 0, 0)); m.lathe(x, y, z, [(r * .2, .02), (r * .16, .08), (.005, .085)], 8, GOLD, axis=(np.sign(x), 0, 0))
    for i in range(spokes): a = i / spokes * 6.283; m.rod((x + np.sign(x) * .03, y, z), (x + np.sign(x) * .03, y + np.sin(a) * r * .88, z + np.cos(a) * r * .88), .014, .012, 3, RED)
def gr_loco(far):      # green and gold, a tall chimney, a bright lamp, a wreath
    m = M(20); s = 16 if not far else 8; g = '#17553a'; m.box(0, .2, .05, .62, .1, 2.1, '#1c1f22'); m.lathe(0, .62, -.95, [(.26, 0), (.27, .04), (.27, 1.28)], s, g, gloss=.6, axis=(0, 0, 1)); m.lathe(0, .62, -1.0, [(.005, 0), (.2, .01), (.275, .05), (.275, .3)], s, '#1c1f22', gloss=.5, axis=(0, 0, 1))
    for z in (-.55, -.2, .15): m.lathe(0, .62, z, [(.278, 0), (.283, .01), (.283, .05), (.278, .06)], s, GOLD, gloss=.8, axis=(0, 0, 1))
    m.lathe(0, .86, -.82, [(.08, 0), (.07, .1), (.075, .26), (.14, .42), (.14, .46), (.09, .47)], s, '#1c1f22', gloss=.4); m.lathe(0, .86, -.38, [(.12, 0), (.12, .1), (.07, .2), (.01, .22)], s, GOLD, gloss=.8); m.lathe(0, .86, .02, [(.1, 0), (.1, .08), (.05, .16), (.01, .17)], s, GOLD, gloss=.8); m.lathe(0, .98, -.98, [(.09, 0), (.1, .04), (.1, .1)], 10, '#1c1f22', axis=(0, 0, -1)); m.lathe(0, .98, -1.085, [(.085, 0), (.005, .02)], 10, '#fff6da', 1, axis=(0, 0, -1))
    m.box(0, .3, .68, .66, .5, .62, g, gloss=.5); [m.box(q * .3, .8, .68 + k * .28, .05, .36, .05, g) for q in (-1, 1) for k in (-1, 1)]; m.box(0, 1.15, .68, .78, .05, .8, '#7a1a22', gloss=.4); m.box(0, .82, .7, .5, .3, .4, '#ffcf8a', glow=.9); m.box(0, .78, .68, .68, .03, .64, GOLD, gloss=.8)
    m.ring(0, .6, -1.08, .17, .045, 14 if not far else 8, GREEN, lump=.3); m.bow(0, .47, -1.15, .5); m.quad((-.32, .06, -1.02), (.32, .06, -1.02), (.2, .3, -1.02), (-.2, .3, -1.02), RED, both=True); m.quad((-.32, .04, -1.05), (0, .04, -1.3), (0, .28, -1.08), (-.24, .28, -1.05), RED, both=True); m.quad((0, .04, -1.3), (.32, .04, -1.05), (.24, .28, -1.05), (0, .28, -1.08), RED, both=True)
    for q in (-1, 1):
        for z, r in ((-.72, .13), (-.25, .21), (.24, .21), (.76, .15)): wheel(m, q * .27, r, z, r, s, 8 if not far else 0)
        m.box(q * .35, .2, 0, .03, .045, .56, '#c9d2dc', gloss=.8); m.box(q * .34, .16, -.82, .1, .17, .3, g, gloss=.5); m.rod((q * .345, .25, -.7), (q * .35, .22, -.22), .016, .016, 4, '#c9d2dc')
    return m
def gr_tender(far):
    m = M(21); s = 12 if not far else 7; m.box(0, .2, 0, .6, .08, 1.15, '#1c1f22'); m.box(0, .28, 0, .62, .42, 1.1, '#17553a', gloss=.5); m.box(0, .66, 0, .64, .04, 1.12, GOLD, gloss=.8); [m.box(x, .68, z, w, w * .8, w, c, x * 3) for x, z, w, c in ((-.14, -.3, .24, RED), (.13, -.25, .2, '#2f6ad0'), (0, .02, .28, GOLD), (-.13, .3, .2, '#f0ece2'), (.14, .3, .24, '#1f7a48'))]
    [wheel(m, q * .27, .13, z, .13, s, 0) for q in (-1, 1) for z in (-.36, .36)]; return m
def gr_coach(col, trim='#f0dca8'):
    def f(far):
        m = M(22); s = 12 if not far else 7; m.box(0, .2, 0, .6, .08, 1.95, '#1c1f22'); m.box(0, .28, 0, .64, .34, 1.9, col, gloss=.5); m.box(0, .95, 0, .64, .1, 1.9, col, gloss=.5); m.box(0, .62, 0, .56, .33, 1.84, '#ffd894', glow=.95); m.box(0, .58, 0, .66, .035, 1.92, trim)
        for z in np.linspace(-.92, .92, 7): m.box(0, .62, z, .64, .33, .07, col, gloss=.4)
        A = [(-np.cos(t) * .37, 1.03 + np.sin(t) * .17) for t in np.linspace(0, np.pi, 9 if not far else 5)]
        for (a, b), (c, d) in zip(A, A[1:]): n = np.array([(a + c) / 2 / .37, (b + d) / 2 / .17 - 1.03 / .17 + .3, 0]); k = len(m.V); m.add([(a, b, -1.0), (c, d, -1.0), (c, d, 1.0), (a, b, 1.0)], [n] * 4, rgb('#e9eef6'), [0, 3, 1, 1, 3, 2]); [m.quad((a, b, z), (c, d, z), (0, 1.03, z), (0, 1.03, z), col, both=True) for z in (-.99, .99)]
        [wheel(m, q * .27, .13, z, .13, s, 0) for q in (-1, 1) for z in (-.68, -.4, .4, .68)]; return m
    return f
def window(m, x, y, z, w, h, side=0):      # side 0: looks along −z, 1: +x, 2: +z, 3: −x
    a = (0, -np.pi / 2, np.pi, np.pi / 2)[side]; c, s = np.cos(a), np.sin(a); T = lambda u, v, o: (x + u * c - o * s, y + v, z - u * s - o * c); q = lambda W, H, o, col, g: m.quad(T(-W / 2, -(H - h) / 2, o), T(-W / 2, h + (H - h) / 2, o), T(W / 2, h + (H - h) / 2, o), T(W / 2, -(H - h) / 2, o), col, g, both=True); q(w + .06, h + .06, .006, '#f4efe2', 0); q(w, h, .012, '#ffd48a', 1)
def gable(m, w, d, y, h, o, col, wall):      # a roof with its ridge along z
    W, D = w / 2 + o, d / 2 + o
    for q in (-1, 1): m.quad(*([(q * W, y - o * h / w * 2, -D), (q * W, y - o * h / w * 2, D), (0, y + h, D), (0, y + h, -D)][::q]), col, both=True); m.quad(*[(a, b + .06, c) for a, b, c in ((q * W, y - o * h / w * 2, -D), (q * W, y - o * h / w * 2, D), (0, y + h, D), (0, y + h, -D))], SNOW, both=True); m.quad(*[(q * W, y - o * h / w * 2 + e, z) for e, z in ((0, -D), (0, D), (.06, D), (.06, -D))], SNOW, both=True)
    for z in (-1, 1): m.add([(-w / 2, y, z * d / 2), (w / 2, y, z * d / 2), (0, y + h, z * d / 2)], [(0, 0, z)] * 3, rgb(wall), [0, 1, 2, 0, 2, 1]); [m.quad((q * W, y - o * h / w * 2, z * D), (q * W, y - o * h / w * 2 + .06, z * D), (0, y + h + .06, z * D), (0, y + h, z * D), SNOW, both=True) for q in (-1, 1)]
def gr_house(kind):
    def f(far):
        m = M(30 + kind); m.lathe(0, -1.7, 0, [(1.75, 0, '#6b6256'), (1.55, 1.45, '#8a8072'), (1.6, 1.56, SNOW), (1.5, 1.68, SNOW), (.01, 1.7, SNOW)], 16 if not far else 8, SNOW)
        w, d, h, r, wall, roof = ((1.3, 1.1, .95, .7, '#c9583f', '#4a3a38'), (1.1, 1.4, 1.35, .75, '#e9d9a8', '#5b4038'), (1.6, 1.2, .8, .85, '#5f86a8', '#3a4048'), (1.15, 1.9, 1.15, .95, '#f1ece0', '#6b2f2a'), (2.1, .95, .85, .6, '#a8402f', '#3f4a44'))[kind]
        m.box(0, 0, 0, w, h, d, wall); m.box(0, 0, 0, w + .06, .1, d + .06, '#8d8578')
        if kind == 4:      # the station: long, a deep eave on posts, a clock
            m.V, k0 = m.V, 0; gable2 = M(1); gable(gable2, d + .5, w, h, r, .1, roof, wall); m.add([(v[2], v[1], v[0]) for v in gable2.V], [(n[2], n[1], n[0]) for n in gable2.N], np.array(gable2.C), [j for i in range(0, len(gable2.I), 3) for j in (gable2.I[i], gable2.I[i + 2], gable2.I[i + 1])]); [m.box(x, 0, -.68, .05, h, .05, '#f4efe2') for x in np.linspace(-1, 1, 5)]
            [window(m, x, .28, -d / 2, .26, .38) for x in (-.75, -.38, .38, .75)]; m.box(0, 0, -d / 2 - .01, .3, .62, .03, '#1f4a3c'); m.lathe(0, h + .3, -d / 2 - .3, [(.17, 0), (.17, .03), (.005, .035)], 12, '#fff0cc', .9, axis=(0, 0, -1)); m.ball(-1.0, h - .1, -.7, .05, '#ffe2b0', 6, 1); m.ball(1.0, h - .1, -.7, .05, '#ffe2b0', 6, 1); return m
        gable(m, w, d, h, r, .14, roof, wall); m.box(0, 0, -d / 2 - .012, .26, .55, .03, ['#1f4a3c', '#7a1a22', '#f0dca8', '#7a3a22'][kind])
        for x in (-w * .32, w * .32): window(m, x, .3, -d / 2, .2, .3); window(m, x, .3, d / 2, .2, .3, 2)
        for z in np.linspace(-d * .28, d * .28, 2 if d < 1.6 else 3): window(m, w / 2, .3, z, .2, .3 if kind != 3 else .5, 1); window(m, -w / 2, .3, z, .2, .3 if kind != 3 else .5, 3)
        if h > 1.2: [window(m, x, .85, -d / 2, .18, .28) for x in (-w * .28, 0, w * .28)]; [window(m, q * w / 2, .85, z, .18, .28, 1 if q > 0 else 3) for q in (-1, 1) for z in (-.35, .1, .5)]
        window(m, 0, h + r * .22, -d / 2, .17, .22)
        if kind == 3: m.box(0, 0, -d / 2 - .3, .62, 1.9, .62, wall); [window(m, *q) for q in ((0, 1.25, -d / 2 - .61, .2, .36), (.31, 1.25, -d / 2 - .3, .2, .36, 1), (-.31, 1.25, -d / 2 - .3, .2, .36, 3))]; m.lathe(0, 1.9, -d / 2 - .3, [(.5, 0), (.03, 1.25)], 4, '#e9eef6'); m.ball(0, 3.2, -d / 2 - .3, .06, GOLD, 6, .4, .8); m.box(0, 0, -d / 2 - .62, .26, .55, .03, '#7a3a22')
        else: m.box(w * .28, h + r * .3, d * .2, .2, .62, .2, '#8d5a48', snow=.05); m.ring(0, .44, -d / 2 - .05, .07, .025, 10, GREEN, sides=4)
        return m
    return f
def gr_tunnel(far):      # a hill of rock and moss the line goes through, 3.4 m of it along z
    B = Blob(.5); [B.ball((np.sin(k * 2.1) * .25, .5 + .1 * np.sin(k), -1.3 + k * .52), (1.35 + .18 * np.sin(k * 3), 1.6 + .25 * np.sin(k * 1.7), .75)) for k in range(6)]; B.ball((-1.1, .1, -.6), (.8, .9, .9)).ball((1.1, 0, .5), (.8, .85, 1)); V, N, F, W = B.mesh(.24 if not far else .42, .09, 1.6); q = (np.abs(V[F].mean(1)[:, 0]) < .55) & (V[F].mean(1)[:, 1] < 1.32) & (np.abs(N[F].mean(1)[:, 2]) > .35); F = F[~q]; m = M(40); up = np.clip((N[:, 1:2] - .25) / .4, 0, 1); C = rgb('#7f776c') * (.7 + .5 * (.5 + .5 * lump(V.T, 3))[:, None]); C = C + (rgb('#4f7a34') - C) * up * .85; m.add(V, N, C, F.reshape(-1).tolist())
    for z in (-1.5, 1.5):      # its portals: a ring of dressed stones about the dark
        for i in range(11): a = i / 10 * np.pi; m.box(-np.cos(a) * .66, .62 + np.sin(a) * .66 - .1, z * 1.17, .24, .24, .5, '#c4b7a2', 0)
        [m.box(x * .66, -1.0, z * 1.17, .26, 1.6, .5, '#b5a890') for x in (-1, 1)]
    for x in (-1, 1): m.quad((x * .56, -.6, -1.9), (x * .56, -.6, 1.9), (x * .56, .75, 1.9), (x * .56, .75, -1.9), '#17150f', both=True)
    m.quad((-.56, .75, -1.9), (.56, .75, -1.9), (.56, .75, 1.9), (-.56, .75, 1.9), '#120f0a', both=True); return m
def gr_water(far):
    m = M(41); s = 14 if not far else 8; [m.rod((q * .32, -1.2, r * .32), (q * .26, 1.1, r * .26), .04, .035, 5, '#5b4332') for q in (-1, 1) for r in (-1, 1)]; m.lathe(0, 1.1, 0, [(.42, 0), (.44, .7), (.02, .72)], s, '#7a4a30'); [m.lathe(0, y, 0, [(.45, 0), (.45, .04)], s, IRON) for y in (1.2, 1.65)]; m.lathe(0, 1.82, 0, [(.52, 0), (.02, .4)], s, SNOW); m.rod((0, 1.25, -.4), (0, 1.05, -.8), .035, .03, 5, IRON); return m


def main():
    for n, (f, st) in {'tp_bear': tp_bear('walk'), 'tp_skater': tp_bear('skate'), 'tp_fox': tp_fox('sit'), 'tp_fox2': tp_fox('trot'), 'tp_owl': tp_owl(), 'tp_deer': tp_deer('up'), 'tp_doe': tp_deer('down')}.items(): keep(n, f, 210, .7, None, st)
    keep('tp_pond', pond(5.2), 220, 0)
    keep('gr_loco', gr_loco, 130, 0); keep('gr_tender', gr_tender, 130, 0); [keep(f'gr_coach{k + 1}', gr_coach(c), 130, 0) for k, c in enumerate((RED, '#1f4f8a', '#b8862a'))]; [keep(f'gr_house{k + 1}', gr_house(k), 130, 0) for k in range(5)]; keep('gr_tunnel', gr_tunnel, 150, 0); keep('gr_water', gr_water, 120, 0)
    try: from pghoakland import magic_more; magic_more.more(keep)
    except ImportError: pass
    out = P('models/pittsburgh/magic.json'); json.dump({'format': 'street-kit-2', 'note': 'For the wonder of it: tools/pghoakland/magic_kit.py', 'assets': ASSETS, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, L in ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles', sum(len(q['pts']) for q in STRINGS.get(n, [])), 'points of string')
    print(len(ASSETS), 'things,', os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
