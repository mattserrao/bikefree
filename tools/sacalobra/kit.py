#!/usr/bin/env python3
"""[sacalobra treatment, 26 Dec 2026] What stands beside the road to the Coll dels Reis, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/athens/kit.py, tools/masca/kit.py). Fronts look out along −z.
  sc_casa1, 2, 4, 6, 7 houses of cream stone under old tiles, green shutters · sc_bar a bar with its terrace under canes · sc_caseta a hut of field stone · sc_tanca0–9 the walls of each run of olive terraces, on the hill's own line · sc_olivar two at work under the olives · sc_barca0–2 boats pulled up · sc_ombra parasols and towels on the sand ·
  sc_pont the bridge of the knot, built on the road's own line (pinned at the crossing) · sc_mirador a look-out's low wall with a bench · sc_punxada a rider mending a puncture, his friend looking on · sc_bicis two bicycles against a wall · sc_moll a short quay of stone        python3 tools/sacalobra/kit.py → models/sacalobra/street.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import hellsgate.kit as H
import timanfaya.kit as T
import masca.kit as K
import athens.kit as A
from athens.kit import tint
from pittsburgh_kit import M, two, rgb
from sacalobra import way as W
P = lambda *a: os.path.join(ROOT, *a)
for d in (A.EXTRA, A.REACH, A.FOOT, A.GLOW): d.clear()
EXTRA, REACH, FOOT, GLOW, thing = A.EXTRA, A.REACH, A.FOOT, A.GLOW, A.thing
STONES = ['#dacdb0', '#d0c2a2', '#e2d7bb', '#c8b998', '#d6c8a8', '#ddd1b5', '#c4b593', '#e8dec6']; K.STONES[:] = STONES; K.MORTAR = '#9a8b6e'; K.GREEN = '#3c6b4a'; K.TILE = '#c0754a'; COPE = '#efe7d2'

for _k in (1, 2, 4, 6, 7): thing(f'sc_casa{_k}', 2600, 0)(lambda far, k=_k: K.house(k, far))
thing('sc_bar', 2200, 0)(lambda far: K.bar(far)); thing('sc_caseta', 1600, 0)(lambda far: K.pajar(far))
for _k in range(3): thing(f'sc_barca{_k}', 420, 1.2)(lambda far, k=_k: T.barca(k, far))


@thing('sc_ombra', 420, 0)
def ombra(far):
    m = M(4)
    for i, (x, z, c, c2) in enumerate(((-3.2, 0, '#f4efe2', '#2f78b0'), (.2, 1.4, '#f4efe2', '#e0a63a'), (3.5, -.3, '#f4efe2', '#c8463a'))): A.parasol(m, x, z, c, c2, far, 1.5, 2.1); [m.box(x + q * .9, .02, z + .4, .75, .05, 1.8, ('#2f9aa8', '#e8c34a', '#d8604a')[(i + q) % 3], yaw=.15 * q) for q in (-1, 1)]
    return m


@thing('sc_mirador', 700, 0)
def mirador(far):      # a look-out: 12 m of low coped wall bent outward, a bench of stone behind it
    m = M(5); n = 9 if not far else 5
    for i in range(n): a = -.55 + 1.1 * (i + .5) / n; x, z = math.sin(a) * 10.5, 10.5 - math.cos(a) * 10.5; w = 11.7 / n; m.box(x, -2.4, z, w, 3.1, .5, tint(STONES[i % 8], 1.0), yaw=-a); m.box(x, .70, z, w + .05, .13, .66, COPE, yaw=-a)
    m.box(-2, 0, 1.6, .4, .42, .45, STONES[1]); m.box(2, 0, 1.6, .4, .42, .45, STONES[1]); m.box(0, .42, 1.6, 4.8, .11, .52, COPE); return m


@thing('sc_moll', 700, 0)
def moll(far):      # 14 m of quay out into the water, its stones wet at the foot, two iron rings, a ladder
    m = M(6); R = np.random.default_rng(2); n = 7 if not far else 3
    for i in range(n): m.box(0, -3, 14 * (i + .5) / n, 3.6, 3.85 + R.uniform(-.03, .03), 14 / n - .03, tint(STONES[i % 8], .95)); m.box(0, -3, 14 * (i + .5) / n, 3.7, 3.25, 14 / n - .02, '#7c735c')
    [m.box(q * 1.35, .85, z, .28, .42, .28, '#3a3f44') for q in (-1, 1) for z in (4, 10)]; return m


@thing('sc_punxada', 260)
def punxada(far):      # the bicycle upside down, a wheel in his hands
    m = M(7); H.bike(m, 0, 0, 0, .15, '#c8322c', far, .12); H.bike(m, 2.1, 0, .5, -.4, '#2f6ea8', far, .1); T.person(m, -.2, .75, 180, '#f0b81e', '#26282c', far, sit=1, hat='#f4f2ec', arms='fwd', k=1.05); T.person(m, 1.5, 1.2, 150, '#3a9ab0', '#26282c', far, hat='#d8342c', arms='down', k=1.08, skin=1); return m
@thing('sc_bicis', 260)
def bicis(far): m = M(8); [H.bike(m, x, 0, 0, .06 * i, c, far, .16) for i, (x, c) in enumerate(((-1.3, '#e8e4da'), (.9, '#2f6b45')))]; return m


X0, U0 = 9502, 9364      # where the road crosses over itself: the metre above, the metre below
HALF, R_, SPRING, FACE = 4.9, 4.9, 1.15, 4.55


def face(sd, s):      # (between two metres of the road's line too, or stones meet in steps)
    i = int(math.floor(s)); u = s - i; a, b, o = W.plan(i, sd * FACE), W.plan(i + 1, sd * FACE), W.plan(U0); return a[0] + (b[0] - a[0]) * u - o[0], a[1] + (b[1] - a[1]) * u - o[1]
def aside(p): return p[0] * -W.FZ[U0] + p[1] * W.FX[U0]      # metres to the right of the road below


@thing('sc_pont', 2600, 0)
def pont(far):
    """a round arch of cut stone under the upper road, askew as the two roads cross, long walls that run into the rock, a coped parapet each side"""
    m = M(9); R = np.random.default_rng(12); y0 = y0u = W.ele(U0); arch = lambda a: SPRING + math.sqrt(max(0, R_ ** 2 - a * a)); mean = {}
    for sd in (-1, 1):
        S_ = np.arange(X0 - 30, X0 + 30.1, .5); F = [face(sd, s) for s in S_]; Q = np.array([aside(p) for p in F]); mean[sd] = (S_, Q); top = lambda s: W.ele(s) - y0; o = np.array([1., 1.]); at = lambda s, y, out=0.: (lambda p, i: (p[0] - W.FZ[i] * sd * out, y, p[1] + W.FX[i] * sd * out))(face(sd, s), W.idx(s)); nn = lambda s: (-W.FZ[W.idx(s)] * sd, 0, W.FX[W.idx(s)] * sd)
        def quad(s0, s1, a0, a1, b0, b1, out, col):      # heights at s0: a0 → b0, at s1: a1 → b1
            v = [at(s0, a0, out), at(s1, a1, out), at(s1, b1, out), at(s0, b0, out)]; n = nn((s0 + s1) / 2); I = [0, 1, 2, 0, 2, 3]
            if np.dot(np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0])), n) < 0: I = [0, 2, 1, 0, 3, 2]
            m.add(v, [n] * 4, rgb(col) if isinstance(col, str) else col, I)
        low = lambda s: (lambda a: arch(a) if abs(a) < R_ else -2.2)(float(np.interp(s, S_, Q)))
        for s in np.arange(X0 - 24, X0 + 24, .5 if not far else 1.): d = .5 if not far else 1.; quad(s, s + d, low(s), low(s + d), top(s), top(s + d), 0, '#b3a485')
        h, w0 = (.62, 1.5) if not far else (1.5, 3.4); row = 0; y = -2.2
        while y < 9.4:
            s = X0 - 24 - (row % 2) * w0 * .5
            while s < X0 + 24:
                w = w0 * R.uniform(.7, 1.25); a, b = max(s, X0 - 24) + .02, min(s + w, X0 + 24) - .02; s += w; t = min(top(a), top(b))
                if b - a < .2 or y >= t - .1: continue
                e = max(low(a), low((a + b) / 2), low(b)); lo = max(y, e + .05 if e > -2 else y); hi = min(y + h - .03, t)
                if hi - lo > .1: quad(a, b, lo, lo, hi, hi, .06, rgb(tint(STONES[R.integers(8)], R.uniform(.92, 1.06))))
            y += h; row += 1
        # the ring of the arch, a proud course under the parapet, the parapet and its coping
        i0 = int(np.argmin(np.abs(Q))); w_ = np.abs(S_ - X0) < 14; to_s = lambda a: float(np.interp(a, Q[w_], S_[w_])); n = 17 if not far else 9
        for i in range(n):
            t0, t1 = math.pi * i / n + .002, math.pi * (i + 1) / n - .002; r1 = R_ + (1.05 if i == n // 2 else .8); q = [(to_s(math.cos(t) * r), SPRING + math.sin(t) * r) for t, r in ((t0, R_ - .02), (t1, R_ - .02), (t1, r1), (t0, r1))]; v = [at(s, y, .09) for s, y in q]; nv = nn(X0); I = [0, 1, 2, 0, 2, 3]
            if np.dot(np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0])), nv) < 0: I = [0, 2, 1, 0, 3, 2]
            m.add(v, [nv] * 4, rgb(tint(COPE, .88 + .09 * (i % 2))), I); v2 = [at(q[k][0], q[k][1], o_) for k, o_ in ((3, .09), (2, .09), (2, 0), (3, 0))]; m.quad(*v2, tint(COPE, .8), both=True); v3 = [at(q[k][0], q[k][1], o_) for k, o_ in ((0, .09), (1, .09), (1, -.3), (0, -.3))]; m.quad(*v3, tint(COPE, .66), both=True)
        for s in np.arange(X0 - 24, X0 + 24, 1. if not far else 3.):
            d = 1. if not far else 3.; T0, T1 = top(s), top(s + d); A_ = lambda ss, yy, out: at(ss, yy, out)
            for lo, hi, o0, o1, col in ((-.30, -.05, .16, 0, tint(COPE, .86)), (-.05, .86, .0, -.42, '#9c9076'), (.86, 1.02, .08, -.50, tint(COPE, .97 + .02 * (int(s) % 3)))):
                p = [A_(ss, tt + yy, oo) for ss, tt in ((s, T0), (s + d, T1)) for yy, oo in ((lo, o0), (hi, o0), (hi, o1), (lo, o1))]; m.quad(p[0], p[4], p[5], p[1], col, both=True); m.quad(p[1], p[5], p[6], p[2], col, both=True); m.quad(p[3], p[2], p[6], p[7], tint(col, .92), both=True)
        # its laid stones, both sides
        for r_, (lo, hi) in enumerate(((-.02, .40), (.43, .85))) if not far else ():
            s = X0 - 24 + (.5 if r_ else 0)
            while s < X0 + 23.6:
                e = min(s + R.uniform(.75, 1.25), X0 + 24); col = tint('#cfc3a4', R.uniform(.94, 1.05))
                for o in (.025, -.445): m.quad(at(s + .015, top(s) + lo, o), at(e - .015, top(e) + lo, o), at(e - .015, top(e) + hi, o), at(s + .015, top(s) + hi, o), col, both=True)
                s = e
    # the vault from face to face: a dark bed, and on it courses of stones that break joint; a low kerb where wall and road meet
    n = 34 if not far else 10; th = np.linspace(0, math.pi, n + 1); prof = [(R_, -2.2)] + [(R_ * math.cos(t), SPRING + R_ * math.sin(t)) for t in th] + [(-R_, -2.2)]; L = []
    for a, y in prof:
        e = []
        for sd in (-1, 1): S_, Q = mean[sd]; w_ = np.abs(S_ - X0) < 14; q = float(np.interp(a, Q[w_], S_[w_])); e.append((*face(sd, q), y))
        L.append([np.array([p[0], p[2], p[1]]) for p in e])
    c0 = np.array([0., SPRING, 0.]); axis = (L[1][0] + L[1][1] + L[-2][0] + L[-2][1]) / 4; k = 9 if not far else 2; back = lambda p: p + (p - axis) * np.array([.012, .012, .012]) * (0 if far else 1)
    for j, ((a0, a1), (b0, b1)) in enumerate(zip(L, L[1:])):
        if far: m.quad(a0, a1, b1, b0, tint('#d2c5a6', .9), both=True); continue
        m.quad(back(a0), back(a1), back(b1), back(b0), '#85795f', both=True)
        for q in range(k + 1):
            u, v = max(0., (q - .5 * (j % 2)) / k), min(1., (q + 1 - .5 * (j % 2)) / k)
            if v - u < .02: continue
            u, v = u + .0022, v - .0022; d0, d1 = b0 - a0, b1 - a1; A0, A1, B0, B1 = a0 + d0 * .035, a1 + d1 * .035, a0 + d0 * .965, a1 + d1 * .965; m.quad(A0 + (A1 - A0) * u, A0 + (A1 - A0) * v, B0 + (B1 - B0) * v, B0 + (B1 - B0) * u, tint('#d2c5a6', R.uniform(.88, 1.03)), both=True)
    for (p0, p1), sg in ((L[0], 1), (L[-1], -1)):
        o_ = np.array([-W.FZ[U0], 0, W.FX[U0]]) * sg; f_ = np.array([W.FX[U0], 0, W.FZ[U0]]); t_ = (p1 - p0) * np.array([1, 0, 1]); t_ = t_ / np.linalg.norm(t_); e0, e1 = p0 - t_ * .5, p1 + t_ * .5; cut_ = 9 if not far else 1
        for q in range(cut_):
            u, v = e0 + (e1 - e0) * q / cut_, e0 + (e1 - e0) * (q + 1) / cut_; hh = [W.ele(U0 + float(w @ f_)) - y0u for w in (u, v)]
            I_ = lambda w, y, i: np.array([w[0], y, w[2]]) - o_ * i; c = tint(COPE, .84 + .05 * (q % 3))
            m.quad(I_(u, hh[0] + .30, .85), I_(v, hh[1] + .30, .85), I_(v, hh[1] + .30, -.1), I_(u, hh[0] + .30, -.1), c, both=True); m.quad(I_(u, hh[0] - .5, .85), I_(v, hh[1] - .5, .85), I_(v, hh[1] + .30, .85), I_(u, hh[0] + .30, .85), tint(c, .86), both=True)
        for w, i in ((e0, 0), (e1, 1)): y = W.ele(U0 + float(w @ f_)) - y0u; m.quad(I_(w, y - .5, .85), I_(w, y - .5, -.1), I_(w, y + .3, -.1), I_(w, y + .3, .85), tint(COPE, .8), both=True)
    return m


def tanca(i):
    """one run of olive terraces: three long walls of field stone that follow the hill and run out into it at both ends"""
    a, b, sd = TERR.RUNS[i]
    def make(far):
        m = M(20 + i); quad_ = m.quad; flip = sd > 0
        def quad(p, q, r, u, c, both=False): quad_(*((q, p, u, r) if flip else (p, q, r, u)), c, both=both)
        m.quad = quad; R = np.random.default_rng(40 + i); ox, oz = W.plan((a + b) / 2); oy = W.ele((a + b) / 2)
        for l, ms in TERR.walls(i):
            Q = [W.plan(q, sd * l) for q in ms]; g = B.ground([q[0] for q in Q], [q[1] for q in Q]); pad = np.pad(g, 4, mode='edge'); g_ = np.convolve(pad, np.ones(9) / 9, 'valid'); t = np.arange(len(Q)); run = np.minimum(1, np.minimum(t, len(Q) - 1 - t) / 4.); top = g_ + .15 + .95 * run; out = [np.array(W.plan(q, sd * (l - 1))) - np.array(p) for q, p in zip(ms, Q)]
            V = lambda k, y, o=0.: np.array([Q[k][0] - ox + out[k][0] * o, y - oy, Q[k][1] - oz + out[k][1] * o]); s_ = 2 if not far else 6
            for k in range(0, len(Q) - 1, s_):
                k2 = min(k + s_, len(Q) - 1); lo = (g[k] - .7, g[k2] - .7); m.quad(V(k, lo[0]), V(k2, lo[1]), V(k2, top[k2]), V(k, top[k]), '#a89b7d')
                m.quad(V(k, top[k] + .02, .10), V(k2, top[k2] + .02, .10), V(k2, top[k2] + .02, -.5), V(k, top[k] + .02, -.5), tint(COPE, .93 + .03 * (k % 3)))
                for r in range(3):      # (three courses under the coping, each stone a little different, joints broken)
                    y1, y1b = top[k] - .02 - .46 * r, top[k2] - .02 - .46 * r; cut = .5 + (.22 if r % 2 else -.18) + R.uniform(-.08, .08)
                    for u, v in ((.02, cut - .02), (cut + .02, .98)): p = lambda w, dy: V(k, 0, .05) * (1 - w) + V(k2, 0, .05) * w + np.array([0, (y1 * (1 - w) + y1b * w) - dy, 0]); m.quad(p(u, .435), p(v, .435), p(v, 0), p(u, 0), tint(STONES[R.integers(8)], R.uniform(.9, 1.04)))
        return m
    return make


from sacalobra import build as B, terraces as TERR
for _i in range(len(TERR.RUNS)):
    if TERR.walls(_i): thing(f'sc_tanca{_i}', 1100, 0)(tanca(_i))


@thing('sc_olivar', 300)
def olivar(far):      # the olives are being pruned: a ladder, a net on the ground, crates, two at work
    m = M(9); m.box(0, .02, 0, 4.6, .03, 3.2, '#66683f'); [m.box(x, .05, z, .6, .34, .42, c) for x, z, c in ((1.5, .4, '#b98a4a'), (1.55, .95, '#a97a3e'), (.8, .7, '#c2954f'))]; [m.box(x, .39, z, .5, .06, .34, '#4a4f2a') for x, z in ((1.5, .4), (1.55, .95))]
    T.person(m, -.9, .2, 160, '#c8d4dc', '#4a5568', far, hat='#e8d9a8', arms='fwd', k=1.06); T.person(m, .3, -.9, 210, '#b8503a', '#3a3f4a', far, hat='#e8d9a8', arms='down', k=1., skin=1); m.box(2.9, 0, .5, .08, 2.6, .08, '#8a6a42'); m.box(3.35, 0, .5, .08, 2.6, .08, '#8a6a42'); [m.box(3.12, .4 + .42 * i, .5, .42, .05, .05, '#9a7a50') for i in range(5)]; return m


LANE = [(2050, -2.2), (2057, -5), (2066, -9.5), (2078, -15), (2092, -21), (2106, -27), (2122, -33), (2140, -39), (2160, -46)]


@thing('sc_tuent', 700, 0)
def tuent(far):
    """the turning down to Cala Tuent: a narrow lane of the same worn asphalt laid on the land as it lies, a coping along its outer edge"""
    from scipy.interpolate import CubicSpline
    m = M(60); ox, oz = W.plan(2060); oy = W.ele(2060); P_ = np.array([W.plan(a, b) for a, b in LANE]); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; C = CubicSpline(t, P_); u = np.arange(0, t[-1], 1.5 if not far else 5); Q = C(u); D = C(u, 1); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.c_[-D[:, 1], D[:, 0]]
    wide = 1.9 + 2.3 * np.maximum(0, 1 - u / 9) ** 1.6; row_ = lambda o: Q + N * (o * wide)[:, None] if np.ndim(o) == 0 and abs(o) <= 1.35 else Q + N * o; E = [row_(o) for o in (-1.35, -1, -.33, .33, 1, 1.35)]; G = [B.ground(e[:, 0], e[:, 1]) for e in E]; lev = np.convolve(np.pad(np.maximum.reduce(G[1:5]), 3, mode='edge'), np.ones(7) / 7, 'valid'); ref = np.array([float(W.near(q[0], q[1])[3]) for q in Q]); w0 = np.clip(1 - u / 6, 0, 1); lev = (lev + .07) * (1 - w0) + (ref + .035) * w0
    H = [G[0] - .8, lev, lev, lev, lev, G[5] - .8]; V = lambda i, k: np.array([E[i][k][0] - ox, H[i][k] - oy, E[i][k][1] - oz])
    for k in range(len(u) - 1):
        for i, c in ((0, '#a5946f'), (1, '#645d55'), (2, '#6b645b'), (3, '#645d55'), (4, '#a5946f')): m.quad(V(i, k), V(i, k + 1), V(i + 1, k + 1), V(i + 1, k), tint(c, .97 + .03 * (k % 3)), both=True)
        if u[k] > 12:      # (its low wall on the side that falls)
            side = 0 if G[0][len(u) // 2] < G[5][len(u) // 2] else 5; o = 1 if side == 5 else -1; a_, b_ = [np.array([(Q[j] + N[j] * o * (wide[j] + .25))[0] - ox, lev[j] - oy, (Q[j] + N[j] * o * (wide[j] + .25))[1] - oz]) for j in (k, k + 1)]; n_ = np.array([N[k][0] * o, 0, N[k][1] * o]) * .42; up = np.array([0, .55, 0]); dn = np.array([0, 1.2, 0]); c = tint(STONES[k % 8], .97)
            m.quad(a_ - dn, b_ - dn, b_ + up, a_ + up, c, both=True); m.quad(a_ + up, b_ + up, b_ + up + n_, a_ + up + n_, tint(COPE, .95), both=True); m.quad(a_ - dn + n_, b_ - dn + n_, b_ + up + n_, a_ + up + n_, c, both=True)
    return m


def main():
    from pack_kit import pack
    F = json.load(open(P('models/nippon/tokyo-street.json'))); Z = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': F['format'], 'note': 'Sa Calobra: tools/sacalobra/kit.py', 'sheet': F['sheet'], 'assets': Z, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/sacalobra/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(base64.b64decode(q['j' if 'j' in q else 'i'])) // 6 for q in L] for n, L in Z.items()})


if __name__ == '__main__': main()
