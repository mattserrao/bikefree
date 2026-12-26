#!/usr/bin/env python3
"""[sacalobra treatment, 26 Dec 2026] What stands beside the road to the Coll dels Reis, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/athens/kit.py, tools/masca/kit.py). Fronts look out along −z.
  sc_casa1, 2, 4, 6, 7 houses of cream stone under old tiles, green shutters · sc_bar a bar with its terrace under canes · sc_caseta a hut of field stone · sc_marge 8 m of terrace wall with its strip of red earth · sc_barca0–2 boats pulled up · sc_ombra parasols and towels on the sand ·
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


@thing('sc_marge', 900, 0)
def marge(far):      # 8 m of an olive terrace: its wall, its red earth, dry grass at the edge
    m = M(3); K.stones(m, (4.03, 0), (-4.03, 0), -1.8, 1.5, far, 300, 1.05, STONES, '#94855f'); m.box(0, 1.42, .25, 8.06, .14, .55, COPE); m.box(0, -1.6, 2.7, 8.06, 3.06, 5.2, '#a5703f'); [K.stones(m, (q * 4.03, 5.2), (q * 4.03, 0), -1.8, 1.5, True, 310, 1., STONES) if q > 0 else K.stones(m, (q * 4.03, 0), (q * 4.03, 5.2), -1.8, 1.5, True, 311, 1., STONES) for q in (-1, 1)]; R = np.random.default_rng(8)
    for i in range(26 if not far else 8):
        x, z, h = R.uniform(-3.8, 3.8), R.uniform(.6, 5), R.uniform(.25, .55); a = R.uniform(0, 3.14); d = np.array([math.cos(a), 0, math.sin(a)]) * .16; m.quad(np.array([x, 1.46, z]) - d, np.array([x, 1.46, z]) + d, np.array([x, 1.46 + h, z]) + d * 1.6, np.array([x, 1.46 + h, z]) - d * 1.6, ('#b7a35c', '#9aa05a', '#c9b56e')[i % 3], both=True)
    return m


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
    m = M(9); R = np.random.default_rng(12); y0 = W.ele(U0); arch = lambda a: SPRING + math.sqrt(max(0, R_ ** 2 - a * a)); mean = {}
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
            t0, t1 = math.pi * i / n + .012, math.pi * (i + 1) / n - .012; r1 = R_ + (1.05 if i == n // 2 else .8); q = [(to_s(math.cos(t) * r), SPRING + math.sin(t) * r) for t, r in ((t0, R_ - .02), (t1, R_ - .02), (t1, r1), (t0, r1))]; v = [at(s, y, .20) for s, y in q]; nv = nn(X0); I = [0, 1, 2, 0, 2, 3]
            if np.dot(np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0])), nv) < 0: I = [0, 2, 1, 0, 3, 2]
            m.add(v, [nv] * 4, rgb(tint(COPE, .90 + .12 * (i % 2))), I); v2 = [at(q[k][0], q[k][1], o_) for k, o_ in ((3, .2), (2, .2), (2, 0), (3, 0))]; m.quad(*v2, tint(COPE, .8), both=True); v3 = [at(q[k][0], q[k][1], o_) for k, o_ in ((0, .2), (1, .2), (1, -.3), (0, -.3))]; m.quad(*v3, tint(COPE, .66), both=True)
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
    # the vault from face to face
    n = 34 if not far else 10; th = np.linspace(0, math.pi, n + 1); prof = [(R_, -2.2)] + [(R_ * math.cos(t), SPRING + R_ * math.sin(t)) for t in th] + [(-R_, -2.2)]; L = []
    for a, y in prof:
        e = []
        for sd in (-1, 1): S_, Q = mean[sd]; w_ = np.abs(S_ - X0) < 14; q = float(np.interp(a, Q[w_], S_[w_])); e.append((*face(sd, q), y))
        L.append([np.array([p[0], p[2], p[1]]) for p in e])
    k = 14 if not far else 2
    for j, ((a0, a1), (b0, b1)) in enumerate(zip(L, L[1:])):
        for q in range(k): u, v = q / k, (q + 1) / k; col = tint('#d2c5a6', .86 + .02 * ((j * 7 + q * 3) % 5)); m.quad(a0 + (a1 - a0) * u, a0 + (a1 - a0) * v, b0 + (b1 - b0) * v, b0 + (b1 - b0) * u, col, both=True)
    return m


def main():
    from pack_kit import pack
    F = json.load(open(P('models/nippon/tokyo-street.json'))); Z = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': F['format'], 'note': 'Sa Calobra: tools/sacalobra/kit.py', 'sheet': F['sheet'], 'assets': Z, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/sacalobra/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(base64.b64decode(q['j' if 'j' in q else 'i'])) // 6 for q in L] for n, L in Z.items()})


if __name__ == '__main__': main()
