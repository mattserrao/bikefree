#!/usr/bin/env python3
"""[pittsburgh, 21 Dec 2026] What stands in Pittsburgh's streets the week before Christmas, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw).
Modelled here in numpy, two levels each: lamp posts with wreaths, bare street trees and spruces under snow, the market's chalets, the great tree, gifts, nutcrackers, the snow the plough left.
Beside the models the kit says how each is strung with lights ("strings", in the model's own metres: js/world/toolbox/city/festive.js) and what light it throws on the snow ("glow").
A few things any city has come from Tokyo's and Central Park's kits, with snow laid on them.
  python3 tools/pittsburgh_kit.py      → models/pittsburgh/street.json"""
import base64, json, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
SNOW, IRON, GREEN, RED, GOLD, WOOD, DARK = '#eef3fb', '#23282b', '#2c5236', '#b3202a', '#e0b04a', '#8a5a36', '#3a2a20'
STRINGS, GLOW = {}, {}


class M:
    """A model: faces with a colour, a glow (0–1), a gloss. y up, its front −z."""
    def __init__(s, seed=1): s.V, s.N, s.C, s.K, s.I = [], [], [], [], []; s.R = np.random.default_rng(seed); s.seed = seed
    def add(s, v, n, c, i, glow=0, gloss=0):
        k = len(s.V); v = np.asarray(v, float); n = np.asarray(n, float); c = np.asarray(c, float); c = np.tile(c, (len(v), 1)) if c.ndim == 1 else c
        s.V += list(v); s.N += list(n); s.C += list(np.clip(c, 0, 255)); s.K += [(round(255 * glow), 0, round(255 * gloss), 0)] * len(v); s.I += [k + j for j in i]
    def quad(s, a, b, c, d, col, glow=0, gloss=0, both=False):
        a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); n = np.cross(b - a, d - a); n /= np.linalg.norm(n) + 1e-9; s.add([a, b, c, d], [n] * 4, rgb(col) if isinstance(col, str) else col, [0, 1, 2, 0, 2, 3], glow, gloss)
        if both: s.add([a, b, c, d], [-n] * 4, rgb(col) if isinstance(col, str) else col, [0, 2, 1, 0, 3, 2], glow, gloss)
    def box(s, x, y, z, w, h, d, col, yaw=0, glow=0, gloss=0, snow=0):      # x, z the middle, y the foot
        ca, sa = np.cos(yaw), np.sin(yaw); T = lambda a, b, c: (x + a * ca + c * sa, y + b, z - a * sa + c * ca); W, D = w / 2, d / 2; p = [T(i * W, j * h, k * D) for j in (0, 1) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)): s.quad(*[p[i] for i in q], col, glow, gloss)
        s.quad(p[4], p[7], p[6], p[5], SNOW if snow else col, 0 if snow else glow, gloss)
        if snow: s.box(x, y + h, z, w + .04, snow, d + .04, SNOW, yaw)
    def lathe(s, x, y, z, prof, seg, col, glow=0, gloss=0, axis=None):      # prof [(r, h[, colour])]
        cols = [rgb(q[2]) if len(q) > 2 else rgb(col) for q in prof]; pr = [(q[0], q[1]) for q in prof]; V, N, C, I = [], [], [], []
        for j, (r, h) in enumerate(pr):
            a, b = pr[max(0, j - 1)], pr[min(len(pr) - 1, j + 1)]; t = np.array([b[0] - a[0], b[1] - a[1]]); t /= np.linalg.norm(t) + 1e-9
            for i in range(seg): q = i / seg * 6.28318; V.append((np.cos(q) * r, h, np.sin(q) * r)); N.append((np.cos(q) * t[1], -t[0], np.sin(q) * t[1])); C.append(cols[j])
        for j in range(len(pr) - 1):
            for i in range(seg): a, b, c, d = j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg; I += [a, c, b, b, c, d]
        V, N = np.array(V), np.array(N)
        if axis is not None:
            u = np.array(axis, float); u /= np.linalg.norm(u); w = np.cross(u, [0, 0, 1] if abs(u[2]) < .9 else [1, 0, 0]); w /= np.linalg.norm(w); q = np.cross(w, u); B = np.array([w, u, q]); V, N = V @ B, N @ B
        s.add(V + [x, y, z], N, np.array(C), I, glow, gloss)
    def ball(s, x, y, z, r, col, seg=8, glow=0, gloss=0, sy=1): s.lathe(x, y, z, [(r * np.sin(t) + 1e-4, -r * np.cos(t) * sy) for t in np.linspace(0, np.pi, max(4, seg // 2 + 1))], seg, col, glow, gloss)
    def rod(s, a, b, r0, r1, seg, col): a, b = np.array(a, float), np.array(b, float); s.lathe(*a, [(r0, 0), (r1, float(np.linalg.norm(b - a)))], seg, col, axis=b - a)
    def ring(s, x, y, z, R_, r, seg, col, axis=(0, 0, 1), sides=5, lump=0):      # a torus: a wreath
        u = np.array(axis, float); u /= np.linalg.norm(u); w = np.cross(u, [0, 1, 0] if abs(u[1]) < .9 else [1, 0, 0]); w /= np.linalg.norm(w); q = np.cross(u, w); V, N, C, I = [], [], [], []
        for i in range(seg):
            t = i / seg * 6.28318; d = w * np.cos(t) + q * np.sin(t); rr = r * (1 + lump * s.R.uniform(-1, 1))
            for j in range(sides): f = j / sides * 6.28318; n = d * np.cos(f) + u * np.sin(f); V.append(d * R_ + n * rr); N.append(n); C.append(rgb(col) * (.75 + .4 * s.R.random()) + (rgb(SNOW) - rgb(col)) * max(0, n[1]) * .55)
        for i in range(seg):
            for j in range(sides): a, b, c, e = i * sides + j, i * sides + (j + 1) % sides, ((i + 1) % seg) * sides + j, ((i + 1) % seg) * sides + (j + 1) % sides; I += [a, b, c, b, e, c]
        V = np.array(V) + [x, y, z]; s.add(V, N, np.array(C), I + [k for t in range(0, len(I), 3) for k in (I[t], I[t + 2], I[t + 1])])
    def bow(s, x, y, z, k=1):
        for q in (-1, 1): s.quad((x, y, z), (x + q * .2 * k, y + .12 * k, z), (x + q * .22 * k, y - .08 * k, z), (x, y - .02 * k, z), RED, both=True); s.quad((x, y, z), (x + q * .05 * k, y - .02 * k, z), (x + q * .16 * k, y - .34 * k, z), (x + q * .06 * k, y - .32 * k, z), '#96151f', both=True)
    def snowtop(s, k=1.0, lo=.35):      # what faces up is white
        for i, n in enumerate(s.N):
            if n[1] > lo and s.K[i][0] == 0: t = min(1, (n[1] - lo) / (.75 - lo)) * k; s.C[i] = s.C[i] + (rgb(SNOW) - s.C[i]) * t; s.K[i] = (0, 0, 0, 0)
        return s
    def shade(s, h, low=.6):      # darker towards the foot: what the ground takes from the light
        for i, v in enumerate(s.V):
            if s.K[i][0] == 0: s.C[i] = s.C[i] * (low + (1 - low) * min(1, max(0, v[1] / h)))
        return s
    def pack(s):
        V, N, C, K, I = np.array(s.V), np.array(s.N, float), np.array(s.C), np.array(s.K, np.uint8), np.array(s.I); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; q = min(400, int(32000 / np.abs(V).max())); n = len(V); assert n < 65536, n
        pad = lambda a, v: np.concatenate([a, np.full((n, 1), v)], 1); return {'s': q, 'n': n, 'p': b64(pad(np.round(V * q), 0).astype(np.int16)), 'm': b64(pad(np.round(N * 127), 0).astype(np.int8)), 'c': b64(pad(C, 255).astype(np.uint8)), 'k': b64(K), 'u': '', 'i': b64(I.astype(np.uint16))}


# ---------------------------------------------------------------------------------------------------------------- trees
def grow(seed, H, spread, levels=4):
    """A street tree with its leaves down: limbs that divide, each thinner; rising, a little bent by the west wind. → [(a, b, r0, r1, level)]"""
    R = np.random.default_rng(seed); out = []; wind = np.array([.10, 0, .04])
    def limb(p, d, L, r, lv):
        n = 3 if lv < 2 else 2; q = p.copy()
        for i in range(n):
            d = d + R.normal(size=3) * (.09 if lv == 0 else .17) + wind * (.25 + .2 * lv) + [0, .10 if lv else .05, 0]; d /= np.linalg.norm(d); e = q + d * L / n; r1 = r * (1 - .24 / n * (1.6 if lv else 1)); out.append((q.copy(), e.copy(), r, r1, lv)); q, r = e, r1
            if lv < levels - 1 and (i > 0 or lv > 0):
                for k in range({0: 2, 1: 2, 2: 2}.get(lv, 1)):
                    a = R.uniform(0, 6.283); side = np.array([np.cos(a), 0, np.sin(a)]); nd = d * (.62 if lv else .55) + side * spread * R.uniform(.7, 1.15) + [0, .22, 0]; nd /= np.linalg.norm(nd); limb(q, nd, L * R.uniform(.52, .72), r * R.uniform(.5, .66), lv + 1)
        if lv < levels - 1:
            for k in range(3 if lv == 0 else 2): a = R.uniform(0, 6.283) + k * 2.1; nd = d + np.array([np.cos(a), .15, np.sin(a)]) * spread * .8; nd /= np.linalg.norm(nd); limb(q, nd, L * R.uniform(.5, .68), r * .7, lv + 1)
    limb(np.zeros(3), np.array([0, 1., 0]), H * .42, H * .022, 0); return out
def baretree(name, seed, H, spread, bark='#5b4d45'):
    T = grow(seed, H, spread); top = max(q[1][1] for q in T); k = H / top; T = [(a * k, b * k, r0, r1, lv) for a, b, r0, r1, lv in T]; lods = []
    for far in (0, 1):
        m = M(seed)
        if not far: m.lathe(0, 0, 0, [(H * .045, 0), (H * .029, H * .02), (H * .0225, H * .06)], 8, bark)      # (the flare at its foot)
        for a, b, r0, r1, lv in T:
            if far and lv > 2: continue
            m.rod(a, b, r0 * (1.5 if far and lv else 1), r1 * (1.5 if far and lv else 1), (7, 5, 4, 3)[lv] if not far else 3, bark)
        m.snowtop(.95, .28); lods.append(m.pack())
    S = []      # (lights: round and round the trunk and out along the limbs)
    for a, b, r0, r1, lv in T:
        if lv > 1: continue
        L = np.linalg.norm(b - a); d = (b - a) / L; w = np.cross(d, [.3, .1, 1]); w /= np.linalg.norm(w); u = np.cross(d, w); n = max(2, int(L / .13)); t0 = a[1] * 9
        S.append({'pts': [[round(float(x), 2) for x in a + d * L * i / n + (w * np.cos(t0 + i * .9) + u * np.sin(t0 + i * .9)) * (r0 + .03)] for i in range(n + 1)], 'every': .2 if lv == 0 else .24, 'size': .06})
    S += [{'pts': [[round(float(x), 2) for x in a], [round(float(x), 2) for x in b]], 'every': .3, 'size': .055} for a, b, r0, r1, lv in T if lv == 2]
    STRINGS[name] = S; return lods
def spruce(name, seed, H, W, layers=9, lights=True, ornaments=0):
    lods = []; R0 = np.random.default_rng(seed)
    for far in (0, 1):
        m = M(seed); m.lathe(0, 0, 0, [(H * .022, 0), (H * .014, H * .2)], 6, '#4a3a30'); n = layers if not far else max(4, layers // 2); arms = 13 if not far else 8
        for j in range(n):
            t = j / n; y0 = H * (.07 + .88 * t); r = W * (1 - t) ** .92 + .08; drop = H * .95 / n * (1.35 if not far else 1.7); off = m.R.uniform(0, 6.28)
            m.lathe(0, y0 - drop * .25, 0, [(r * .62, 0), (.03, drop * 1.1)], 9 if not far else 6, '#1d3a27')
            for i in range(arms):      # boughs: a leaf-shaped sheet each, drooping, snow along its back
                a = off + i / arms * 6.283; u = np.array([np.cos(a), 0, np.sin(a)]); v = np.array([-u[2], 0, u[0]]); rr = r * m.R.uniform(.88, 1.1); wd = rr * 6.283 / arms * .62; hh = y0 + drop * .5
                p = [u * .05 + [0, hh, 0], u * rr * .55 + v * wd * .75 + [0, hh - drop * .38, 0], u * rr + [0, hh - drop * .82, 0], u * rr * .55 - v * wd * .75 + [0, hh - drop * .38, 0], u * rr * .55 + [0, hh - drop * .24, 0]]
                g = rgb('#28502f') * m.R.uniform(.8, 1.15); s_ = rgb(SNOW) * m.R.uniform(.94, 1); nn = u * .5 + [0, .85, 0]; m.add(p, [nn, nn + v * .4, nn, nn - v * .4, nn], [g, g, g * .8, g, s_], [0, 4, 1, 1, 4, 2, 2, 4, 3, 3, 4, 0]); m.add(p, [-nn] * 5, [g * .45] * 5, [0, 1, 4, 1, 2, 4, 2, 3, 4, 3, 0, 4])
        for _ in range(ornaments if not far else ornaments // 4):
            t = m.R.random() ** 1.3 * .9; a = m.R.uniform(0, 6.28); r = W * (1 - t) ** .92 * 1.0; m.ball(np.cos(a) * r, H * (.09 + .86 * t), np.sin(a) * r, .17 if not far else .24, ['#d02a30', '#e8b84a', '#d9dfe8', '#2f6ad0'][m.R.integers(4)], 6 if not far else 4, .22, .8)
        lods.append(m.pack())
    S = []; turns = layers * 1.35; n = int(turns * 26); S.append({'pts': [[round(float(q), 2) for q in (np.cos(i / 26 * 6.283) * (W * (1 - i / n) ** .92 * .98 + .06), H * (.06 + .88 * i / n), np.sin(i / 26 * 6.283) * (W * (1 - i / n) ** .92 * .98 + .06))] for i in range(n)], 'every': .42 if H < 12 else .5, 'size': .055 if H < 12 else .085}) if lights else None
    STRINGS[name] = S; return lods


# ---------------------------------------------------------------------------------------------------------------- the street
def two(f): return [f(0).pack(), f(1).pack()]
def lamp(far):      # downtown's cast-iron post, two frosted globes, a wreath with a bow, greenery round the shaft
    m = M(3); s = 10 if not far else 5; m.lathe(0, 0, 0, [(.24, 0), (.24, .12), (.17, .2), (.15, .7), (.09, .8), (.065, 1), (.05, 3.9), (.09, 4), (.03, 4.1)], s, IRON)
    for q in (-1, 1): m.rod((0, 3.75, 0), (q * .55, 3.98, 0), .03, .03, 4, IRON); m.lathe(q * .55, 3.95, 0, [(.03, 0), (.10, .06)], s, IRON); m.ball(q * .55, 4.26, 0, .2, '#fff2d6', s, .95); m.lathe(q * .55, 4.42, 0, [(.13, 0), (.10, .06), (.01, .11)], s, SNOW)
    m.ring(0, 3.02, -.12, .36, .085, 18 if not far else 9, GREEN, lump=.3, sides=5 if not far else 3); m.bow(0, 2.72, -.24, 1.1)
    if not far:
        for i in range(30): a = i * .62; m.ball(np.cos(a) * .09, 1.05 + i * .055, np.sin(a) * .09, .055, GREEN if i % 7 else '#8a1a22', 4)
    return m
STRINGS['pghlamp'] = [{'pts': [[round(.36 * np.cos(a), 2), round(3.02 + .36 * np.sin(a), 2), -.2] for a in np.linspace(0, 6.283, 17)], 'every': .13, 'size': .05}, {'pts': [[round(np.cos(i * .62) * .13, 2), round(1.05 + i * .055, 2), round(np.sin(i * .62) * .13, 2)] for i in range(31)], 'every': .16, 'size': .045}]
GLOW['pghlamp'] = [19, '#ffdcb4', .85]

def chalet(kind):      # a market stall: boards, a steep roof under snow, a counter full of what it sells, warm light inside
    def f(far):
        m = M(20 + kind); W, D, H = 3.4, 2.3, 2.25; wood, dk = [('#9a6a3e', '#6b4526'), ('#7f4a30', '#57301f'), ('#a87c4c', '#7a5732')][kind]
        for q in (-1, 1): m.box(q * (W / 2 - .06), 0, 0, .12, H, D, wood)
        m.box(0, 0, D / 2 - .06, W, H, .12, wood); m.box(0, 0, -D / 2 + .12, W, 1.0, .14, wood); m.box(0, 1.0, -D / 2 - .06, W + .1, .07, .62, dk); m.box(0, .1, 0, W - .2, .06, D - .2, dk); m.quad((-W / 2 + .1, 1.05, D / 2 - .14), (-W / 2 + .1, H, D / 2 - .14), (W / 2 - .1, H, D / 2 - .14), (W / 2 - .1, 1.05, D / 2 - .14), '#e8a85a', .55, both=True)
        rh, o = 1.25, .42; E = D / 2 + o; w = W / 2 + .3
        for z in (-1, 1): a, b, c, d = (-w, H - .12, z * E), (w, H - .12, z * E), (w, H + rh, 0), (-w, H + rh, 0); m.quad(*((b, a, d, c) if z < 0 else (a, b, c, d)), dk, both=True); up = lambda q: (q[0], q[1] + .17, q[2]); m.quad(*[up(q) for q in ((b, a, d, c) if z < 0 else (a, b, c, d))], SNOW, both=True); m.quad(a, b, up(b), up(a), SNOW, both=True)
        for x in (-W / 2, W / 2): k = len(m.V); n = (np.sign(x), 0, 0); m.add([(x, H - .1, -D / 2), (x, H - .1, D / 2), (x, H + rh - .1, 0)], [n] * 3, rgb(wood), [0, 1, 2, 0, 2, 1])
        for x in (-w, w): m.quad((x, H - .12, -E), (x, H + .05, -E), (x, H + rh + .17, 0), (x, H + rh, 0), SNOW, both=True); m.quad((x, H - .12, E), (x, H + .05, E), (x, H + rh + .17, 0), (x, H + rh, 0), SNOW, both=True)
        m.box(0, H - .28, -E + .12, W * .72, .36, .05, ['#1f4a30', '#7a1a22', '#27395a'][kind]); m.box(0, H - .2, -E + .09, W * .5, .06, .03, '#f0dca8', glow=.35); m.box(0, H - .08, -E + .09, W * .36, .06, .03, '#f0dca8', glow=.35)
        m.ring(-W * .42, H - .1, -E + .05, .17, .05, 10 if not far else 6, GREEN, lump=.3, sides=4); m.ring(W * .42, H - .1, -E + .05, .17, .05, 10 if not far else 6, GREEN, lump=.3, sides=4); m.ball(0, 1.95, 0, .11, '#fff0d0', 6, 1)
        if not far:      # what is for sale
            for i in range(26): x = -W / 2 + .25 + m.R.random() * (W - .5); z = -D / 2 - .06 + m.R.uniform(-.2, .2); [lambda: m.ball(x, 1.14, z, .075, ['#d02a30', '#e8b84a', '#d9dfe8', '#2f7a4a', '#2f6ad0'][m.R.integers(5)], 6, .08, .7), lambda: m.box(x, 1.07, z, .15, m.R.uniform(.08, .22), .13, ['#c9985a', '#e2c08a', '#8f5a34', '#f0e6d0'][m.R.integers(4)], m.R.random()), lambda: m.lathe(x, 1.07, z, [(.06, 0), (.06, .13), (.045, .14)], 6, ['#b3202a', '#f0e6d0', '#2c5236'][m.R.integers(3)])][kind]()
            for i in range(9): m.ball(-W / 2 + .4 + i * .33, H - .42, -D / 2 + .05, .06, ['#d02a30', '#e8b84a', '#d9dfe8'][i % 3], 5, .15, .7)
            for x in (-W * .5 + .35, W * .5 - .35): m.box(x, 0, -D / 2 - .5, .42, .42, .42, dk); m.ball(x, .62, -D / 2 - .5, .24, '#24482e', 7, 0); m.lathe(x, .5, -D / 2 - .5, [(.26, 0), (.01, .75)], 7, '#28502f')
        return m.shade(1.4, .72)
    return f
for k in range(3):
    n = f'chalet{k + 1}'; E, H, w = 1.57, 2.13, 2.0
    STRINGS[n] = [{'pts': [[-w, H, -E], [w, H, -E]], 'every': .2, 'size': .065, 'sag': .07}, *[{'pts': [[x, H, -E], [x, H + 1.42, 0], [x, H, E]], 'every': .22, 'size': .06} for x in (-w, w)], *[{'pts': [[x, 0.2, -1.2], [x, H, -1.2]], 'every': .2, 'size': .05} for x in (-1.72, 1.72)]]
    GLOW[n] = [7.5, '#ffb868', 1.1]

def arch(far):      # the way into the market: a green arch over the road, a star on top
    m = M(31); R_, n = 5.9, 34 if not far else 18
    for q in (-1, 1): m.box(q * R_, 0, 0, .7, 1.1, .7, '#7a4a3a', snow=.12); m.box(q * R_, 1.1, 0, .34, 2.1, .34, '#2f3a34')
    for i in range(n):
        a = i / (n - 1) * np.pi; x, y = -np.cos(a) * R_, 3.1 + np.sin(a) * 2.9; m.ball(x, y, 0, .3 * m.R.uniform(.85, 1.15), GREEN if i % 2 else '#24482e', 6 if not far else 5)
        if i % 4 == 2: m.ball(x, y - .1, -.3, .14, ['#d02a30', '#e8b84a'][i // 4 % 2], 6, .25, .8)
    for i in range(5):
        a = np.pi / 2 + i * 1.2566; b = a + .6283; c = a - .6283; O = (0, 6.75, -.12); f = lambda t, r: (np.cos(t) * r, 6.75 + np.sin(t) * r, 0); m.quad(O, f(b, .36), f(a, .95), f(c, .36), '#ffd873', .9, both=True); m.quad((0, 6.75, .12), f(b, .36), f(a, .95), f(c, .36), '#ffd873', .9, both=True)
    m.bow(-R_, 3.0, -.3, 2.4); m.bow(R_, 3.0, -.3, 2.4); return m.snowtop(.8, .5)
STRINGS['xarch'] = [{'pts': [[round(-np.cos(a) * 5.9 + .3 * np.cos(i * 1.3), 2), round(3.1 + np.sin(a) * 2.9 + .3 * np.sin(i * 1.3), 2), round(-.33 + .12 * np.sin(i * 1.3), 2)] for i, a in enumerate(np.linspace(0, np.pi, 90))], 'every': .16, 'size': .08}]; GLOW['xarch'] = [12, '#ffcf8a', .8]

def snowman(far):
    m = M(41); s = 12 if not far else 7
    for r, y in ((.52, .44), (.38, 1.14), (.26, 1.66)): m.ball(0, y, 0, r, '#f2f5fb', s)
    m.lathe(0, 1.86, 0, [(.34, 0), (.34, .04), (.21, .05), (.2, .36), (.01, .37)], s, '#22252a'); m.lathe(0, 1.94, 0, [(.215, 0), (.215, .07)], s, RED); m.lathe(0, 1.4, 0, [(.27, -.05), (.33, 0), (.27, .07)], s, RED); m.box(.16, .98, -.3, .13, .42, .05, RED, .1); m.rod((0, 1.66, -.24), (0, 1.63, -.55), .045, .006, 6, '#e07a28')
    for x in (-.09, .09): m.ball(x, 1.74, -.235, .03, '#17181a', 5)
    for y in (1.0, 1.14, 1.28): m.ball(0, y, -.375, .032, '#17181a', 5)
    for q in (-1, 1): m.rod((q * .3, 1.22, 0), (q * .85, 1.55, -.1), .022, .012, 4, '#5b4332')
    return m
def nutcracker(far):
    m = M(42); s = 12 if not far else 7
    m.box(0, 0, 0, .95, .22, .7, '#7a1a22', snow=.03)
    for q in (-1, 1): m.lathe(q * .2, .22, 0, [(.17, 0), (.15, .1), (.13, .62), (.15, .66)], s, '#1b1d21', gloss=.5); m.lathe(q * .2, .88, 0, [(.14, 0), (.16, .4)], s, '#eceae2'); m.lathe(q * .46, 1.28, 0, [(.09, 0), (.1, .62), (.14, .72), (.02, .78)], s, RED); m.ball(q * .46, 1.24, 0, .09, '#f0c8a4', 6); m.lathe(q * .44, 1.96, 0, [(.17, 0), (.17, .05), (.02, .08)], s, GOLD, gloss=.6)
    m.lathe(0, 1.26, 0, [(.34, 0), (.31, .3), (.36, .72), (.2, .82)], s, RED); m.lathe(0, 1.3, 0, [(.355, 0), (.355, .09)], s, '#1b1d21'); m.box(0, 1.29, -.35, .15, .12, .04, GOLD, gloss=.6)
    for y in (1.5, 1.68, 1.86): m.box(0, y, -.345, .34, .035, .03, GOLD, gloss=.6)
    m.lathe(0, 2.06, 0, [(.2, 0), (.22, .1), (.22, .42), (.17, .48)], s, '#f0c8a4'); m.box(0, 2.1, -.2, .2, .16, .07, '#f4f2ea'); m.box(0, 2.29, -.23, .24, .045, .03, '#3a2a20')
    for q in (-1, 1): m.ball(q * .08, 2.42, -.205, .03, '#17181a', 5)
    m.lathe(0, 2.5, 0, [(.25, 0), (.25, .07), (.23, .08), (.27, .6), (.02, .64)], s, '#1b1d21'); m.lathe(0, 2.56, 0, [(.262, 0), (.262, .06)], s, GOLD, gloss=.6); m.lathe(0, 2.02, .06, [(.19, 0), (.24, .2), (.22, .46)], s, '#f4f2ea'); return m
def candycane(far):
    m = M(43); s, n = (8, 34) if not far else (5, 20); pts = [(0, i / 16 * 2.0, 0) for i in range(17)] + [(.42 - .42 * np.cos(a), 2.0 + .42 * np.sin(a), 0) for a in np.linspace(.2, 3.3, 11)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): m.rod(a, b, .095, .095, s, '#c8202a' if i % 2 else '#f7f5f0')
    m.bow(0, 1.55, -.12, 1.5); return m
def gifts(far):
    m = M(44)
    for x, z, w, h, c, r in ((-.55, 0, .7, .55, '#b3202a', '#f0dca8'), (.3, .12, .85, .4, '#1f5a38', '#e8e6e0'), (.95, -.25, .5, .62, '#e0b04a', '#b3202a'), (.18, .1, .5, .42, '#2f4f8a', '#eef3fb'), (-.5, .05, .42, .34, '#f0ece2', '#1f5a38')):
        y = .4 if (x, z) == (.18, .1) else .55 if (x, z) == (-.5, .05) else 0; m.box(x, y, z, w, h, w * .85, c, .2 * x, gloss=.25); m.box(x, y - .001, z, w * .14, h + .012, w * .87, r, .2 * x); m.box(x, y - .001, z, w * 1.02, h + .01, w * .12, r, .2 * x); m.bow(x, y + h + .08, z - .02, .8)
    return m
def bauble(col):
    def f(far): m = M(45); s = 18 if not far else 9; m.ball(0, 1.05, 0, 1.05, col, s, .06, .95); m.lathe(0, 2.05, 0, [(.17, 0), (.17, .16), (.02, .18)], 8, GOLD, gloss=.8); m.ring(0, 2.32, 0, .12, .025, 10, GOLD); m.lathe(0, 0, 0, [(1.2, 0), (.8, .1), (.01, .22)], 14, SNOW); return m
    return f
def deckrail(far):      # a road bridge's side: a concrete kerb with snow on it, steel posts and three rails; 4 m of it
    m = M(59); m.box(0, 0, 0, 4.02, .42, .34, '#a9a8a6'); m.box(0, .42, 0, 4.02, .07, .36, SNOW); g = '#5d666c'
    for x in (-1.5, .5): m.box(x, .45, 0, .09, .78, .11, g)
    for y in ((.68, .9, 1.16) if not far else (.8, 1.16)): m.box(0, y, 0, 4.02, .06, .08, g)
    m.box(0, 1.22, 0, 4.02, .025, .09, SNOW); return m
def snowheap(far):
    m = M(52); s = 14 if not far else 7
    for x, z, r, h in ((0, 0, 1.25, .95), (.8, .2, .8, .55), (-.75, -.1, .85, .6), (.1, -.6, .7, .4)): m.lathe(x, -.08, z, [(r, 0, '#c9cfda'), (r * .8, h * .45, '#e3e8f2'), (r * .42, h * .86, SNOW), (.01, h, SNOW)], s, SNOW)
    return m
def firepit(far):
    m = M(53); s = 12 if not far else 6; m.lathe(0, 0, 0, [(.36, 0), (.4, .1), (.4, .62), (.36, .66), (.33, .5)], s, '#3a3532')
    for i in range(7): a = i * .9; m.lathe(np.cos(a) * .12, .5, np.sin(a) * .12, [(.13, 0, '#ff7a1e'), (.09, .22, '#ffab3a'), (.005, .42 + .14 * (i % 3), '#ffe08a')], 5, '#ff8a2a', 1)
    return m
GLOW['firepit'] = [9, '#ff9a48', 1.2]
def nativity(far):      # the crèche by the steel tower: an open stable, the family, a shepherd and a king, a star over the roof
    m = M(54); s = 10 if not far else 6
    for x in (-2.6, 2.6): [m.box(x, 0, z, .2, 2.6, .2, '#5b4332') for z in (-1.3, 1.3)]
    m.box(0, 0, 1.4, 5.3, 2.5, .1, '#6b4e36')
    for q in (-1, 1): m.quad(*(((-3, 2.45, q * 1.9), (3, 2.45, q * 1.9), (3, 3.7, 0), (-3, 3.7, 0)) if q > 0 else ((3, 2.45, -1.9), (-3, 2.45, -1.9), (-3, 3.7, 0), (3, 3.7, 0))), SNOW, both=True)
    m.box(0, .02, 0, 5, .06, 2.6, '#b99a5a'); robe = lambda x, z, h, c, hood: (m.lathe(x, .06, z, [(h * .24, 0), (h * .2, h * .3), (h * .15, h * .66), (h * .16, h * .76), (h * .07, h * .84)], s, c), m.ball(x, .06 + h * .91, z, h * .085, '#e2b894', 8), m.lathe(x, .06 + h * .8, z + .02, [(h * .13, 0), (h * .115, h * .12), (.01, h * .23)], s, hood), [m.rod((x + q * h * .13, .06 + h * .7, z), (x + q * h * .06, .06 + h * .52, z - h * .17), h * .045, h * .035, 5, c) for q in (-1, 1)])
    robe(-.75, .1, 1.35, '#3f63a8', '#dfe6f2'); robe(.8, .15, 1.75, '#7a5a3a', '#5f4630'); robe(-1.9, -.3, 1.7, '#8f8a78', '#6b6656'); robe(1.95, -.35, 1.75, '#7a2f56', '#e0b04a')
    m.box(0, .06, -.1, .8, .34, .5, '#8a6238'); m.box(0, .4, -.1, .72, .1, .42, '#e0c070'); m.lathe(-.22, .56, -.1, [(.11, 0), (.12, .2), (.09, .44), (.01, .48)], 8, '#f4f1e8', axis=(1, 0, 0)); m.ball(0, 2.2, 0, .1, '#ffe8b8', 6, 1)
    for i in range(4): a = i * 1.5708; m.quad((0, 4.5, 0), (np.cos(a + .4) * .16, 4.5 + np.sin(a + .4) * .16, 0), (np.cos(a) * .75, 4.5 + np.sin(a) * .75, 0), (np.cos(a - .4) * .16, 4.5 + np.sin(a - .4) * .16, 0), '#fff0c0', 1, both=True)
    m.rod((0, 3.7, 0), (0, 4.5, .05), .03, .03, 4, IRON); return m
STRINGS['nativity'] = [{'pts': [[-3, 2.4, -1.95], [3, 2.4, -1.95]], 'every': .25, 'size': .06}]; GLOW['nativity'] = [10, '#ffcf90', 1]
def rink(far):      # PPG Place's round of ice, its boards, a green swag along them; the great tree stands in the middle
    m = M(55); s = 40 if not far else 20; m.lathe(0, .1, 0, [(11.4, 0, '#c9dcec'), (7, .001, '#d8e8f4'), (2.4, .002, '#e6f1f8')], s, '#d2e4f0', 0, .75); m.lathe(0, 0, 0, [(11.65, 0), (11.65, 1.02), (11.5, 1.06), (11.35, 1.02), (11.35, .1)], s, '#f0f2f4'); m.lathe(0, .86, 0, [(11.7, 0), (11.72, .1), (11.7, .2)], s, GREEN); m.lathe(0, 0, 0, [(2.5, 0), (2.5, .7), (2.3, .8), (.1, .85)], s, SNOW)
    return m
STRINGS['rink'] = [{'pts': [[round(np.cos(a) * 11.76, 2), round(.98 - .12 * abs(np.sin(a * 12)), 2), round(np.sin(a) * 11.76, 2)] for a in np.linspace(0, 6.283, 97)], 'every': .32, 'size': .08}]; GLOW['rink'] = [24, '#ffe2b0', 1]
def towboat(far):      # a towboat and its two barges on the river, lamps on
    m = M(56); m.box(0, 0, 9, 8, 1.6, 20, '#6b2a26'); m.box(0, 1.6, 9, 6.6, 2.4, 13, '#ece8dd', snow=.1); m.box(0, 4.1, 7, 5.4, 2.2, 7, '#ece8dd', snow=.1); m.box(0, 6.4, 5.4, 4, 2.3, 3.6, '#f2efe6', snow=.12)
    for y, z0, n in ((2.4, 4, 5), (4.8, 4.6, 3)):
        for i in range(n):
            for q in (-1, 1): x = q * ((3.31 if y < 4 else 2.71)); m.quad((x, y, z0 + i * 2), (x, y + .8, z0 + i * 2), (x, y + .8, z0 + i * 2 + 1.1), (x, y, z0 + i * 2 + 1.1), '#ffd890', .9, both=True)
    m.box(0, 7.2, 5.4, 4.05, .9, 3.65, '#ffdf9a', glow=.7)
    for q in (-1.7, 1.7): m.lathe(q, 4, 13, [(.5, 0), (.5, 4), (.42, 4.1)], 8, '#23282b')
    for k in range(2): z = -14 - k * 27; m.box(0, 0, z, 9, 2.1, 26, '#5a4038'); m.box(0, 2.1, z, 7.6, .5, 24, '#3f3a38', snow=.14)
    return m.shade(2, .8)
STRINGS['towboat'] = [{'pts': [[-3.4, 6.4, 1.5], [0, 10.6, 5.4], [0, 8, 18]], 'every': .7, 'size': .14}, {'pts': [[-4.2, 2.6, -53], [-4.2, 2.6, -2]], 'every': 6, 'size': .2}, {'pts': [[4.2, 2.6, -53], [4.2, 2.6, -2]], 'every': 6, 'size': .2}]
def reindeer(far):      # a deer of wire and lights, on a lawn
    m = M(57); w = '#cfd3d8'; r = .025
    for a, b in (((-.12, 0, -.4), (-.1, .75, -.35)), ((.12, 0, -.4), (.1, .75, -.35)), ((-.12, 0, .4), (-.1, .75, .35)), ((.12, 0, .4), (.1, .75, .35)), ((0, .85, -.45), (0, .82, .45)), ((0, .9, -.42), (0, 1.35, -.68)), ((0, 1.35, -.68), (0, 1.25, -.95)), ((0, 1.4, -.66), (-.28, 1.8, -.55)), ((0, 1.4, -.66), (.28, 1.8, -.55)), ((-.18, 1.64, -.6), (-.34, 1.66, -.72)), ((.18, 1.64, -.6), (.34, 1.66, -.72))): m.rod(a, b, r, r, 4, w)
    m.lathe(0, .8, 0, [(.02, -.46), (.15, -.3), (.17, .2), (.05, .48)], 6 if not far else 4, w, .12, axis=(0, 0, 1)); return m
STRINGS['reindeer'] = [{'pts': [list(a), list(b)], 'every': .1, 'size': .04} for a, b in (((-.12, 0, -.4), (-.1, .8, -.35)), ((.12, 0, -.4), (.1, .8, -.35)), ((-.12, 0, .4), (-.1, .8, .35)), ((.12, 0, .4), (.1, .8, .35)), ((0, .98, -.45), (0, .96, .45)), ((0, .68, -.35), (0, .68, .35)), ((0, .9, -.42), (0, 1.35, -.68)), ((0, 1.35, -.68), (0, 1.25, -.95)), ((0, 1.4, -.66), (-.28, 1.8, -.55)), ((0, 1.4, -.66), (.28, 1.8, -.55)))]
def frontsteps(far):      # three stone steps up to a door, an iron rail, a pot of green each side
    m = M(58)
    for i in range(3): m.box(0, 0, .5 - i * .28, 1.3, .17 * (3 - i), .3, '#a9a196', snow=.03)
    for q in (-1, 1): m.rod((q * .62, 0, -.3), (q * .62, .95, -.3), .02, .02, 4, IRON); m.rod((q * .62, .95, -.3), (q * .62, 1.4, .6), .02, .02, 4, IRON); m.box(q * .95, 0, .4, .3, .32, .3, '#6b3a2c'); m.lathe(q * .95, .3, .4, [(.2, 0), (.01, .75)], 7, '#28502f')
    return m.snowtop(.6, .5)


# ---------------------------------------------------------------------------------------------------------------- [second pass, 21 Dec 2026] the districts, the river, what moves
BANNER = {'south': ('#7a1f2b', '#f0dca8'), 'oak': ('#1f3f86', '#f0c64a'), 'bloom': ('#1f6b3a', '#f4f2ea', '#b3202a'), 'strip': ('#c9641f', '#f6ead2'), 'shore': ('#15171b', '#f5b800'), 'mount': ('#dfe8f4', '#2c5a8c'), 'down': ('#9a1c26', '#f4e6c4'), 'law': ('#1f5f66', '#f2e2c0')}
def bannerlamp(cols):      # the same post with its district's banner on an arm at the road side
    def f(far):
        m = lamp(far); m.rod((0, 3.5, 0), (.92, 3.5, 0), .02, .02, 4, IRON); m.rod((0, 2.05, 0), (.92, 2.05, 0), .02, .02, 4, IRON); n = len(cols); H = 1.4 / n
        for i, c in enumerate(cols): m.box(.52, 2.08 + (n - 1 - i) * H, 0, .7, H, .03, c)
        if n == 2: m.ball(.52, 3.12, 0, .17, cols[1], 6, .1); m.box(.52, 2.3, 0, .42, .07, .045, cols[0]); m.box(.52, 2.48, 0, .52, .07, .045, cols[0])
        return m
    return f
def sleigh(far):
    m = M(61); s = 8 if not far else 5
    for q in (-1, 1):
        P_ = [(-1.25, .34), (-1.12, .1), (-.8, .04), (.9, .04), (1.1, .12)]
        for (a, b), (c, d) in zip(P_, P_[1:]): m.rod((q * .5, b, a), (q * .5, d, c), .03, .03, 4, GOLD)
        for z in (-.5, .5): m.rod((q * .5, .05, z), (q * .42, .42, z), .025, .025, 4, GOLD)
    m.box(0, .4, .05, 1.05, .12, 1.7, RED); m.box(0, .5, .85, 1.1, .95, .14, RED, snow=.06); m.box(0, .5, -.75, 1.05, .5, .12, RED, snow=.05)
    for q in (-1, 1): m.box(q * .5, .5, .1, .08, .5, 1.6, '#96151f', snow=.05)
    for x, y, z, w, c in ((-.2, .55, .3, .5, '#1f5a38'), (.25, .55, .25, .42, '#e0b04a'), (0, .55, -.25, .55, '#2f4f8a'), (.02, 1.0, .3, .4, '#f0ece2')): m.box(x, y, z, w, w * .85, w, c, x); m.box(x, y, z, .07, w * .87, w * 1.02, '#f0dca8', x)
    return m
STRINGS['sleigh'] = [{'pts': [[-.56, 1.02, -.7], [-.56, 1.02, .85], [-.5, 1.5, .85], [.5, 1.5, .85], [.56, 1.02, .85], [.56, 1.02, -.7]], 'every': .16, 'size': .05}]
def santamail(far):      # a red letter box for letters north, a little snow roof
    m = M(62); s = 12 if not far else 6; m.box(0, 0, 0, .7, .12, .6, '#5b4332'); m.lathe(0, .12, 0, [(.28, 0), (.28, 1.05), (.24, 1.2), (.01, 1.28)], s, RED); m.lathe(0, 1.2, 0, [(.33, 0), (.3, .1), (.01, .2)], s, SNOW); m.box(0, .98, -.27, .34, .06, .05, '#17181a'); m.box(0, .5, -.275, .36, .26, .03, '#f4f1e6'); m.box(0, .66, -.29, .26, .03, .02, RED); m.box(0, .58, -.29, .2, .03, .02, RED); m.bow(0, 1.3, -.26, 1.2); return m
def penguins(far):
    m = M(63); s = 9 if not far else 6
    for x, z, k, c in ((-.42, 0, 1, RED), (.3, -.12, .8, '#1f6b3a'), (.85, .15, .62, '#2f5f9a')):
        m.ball(x, .42 * k, z, .3 * k, '#23272e', s, sy=1.35); m.ball(x, .4 * k, z - .09 * k, .24 * k, '#f2f4f8', s, sy=1.3); m.ball(x, .98 * k, z, .2 * k, '#23272e', s); m.rod((x, .96 * k, z - .16 * k), (x, .94 * k, z - .33 * k), .05 * k, .01, 5, '#f0a030'); m.lathe(x, .78 * k, z, [(.2 * k, 0), (.24 * k, .05 * k), (.18 * k, .11 * k)], s, c); m.lathe(x, 1.1 * k, z, [(.19 * k, 0), (.17 * k, .1 * k), (.01, .3 * k)], s, c); m.ball(x, 1.42 * k, z, .06 * k, SNOW, 5)
        for q in (-1, 1): m.ball(x + q * .1 * k, .03, z - .14 * k, .09 * k, '#f0a030', 5, sy=.4); m.ball(x + q * .08 * k, 1.02 * k, z - .17 * k, .028 * k, SNOW, 4)
    return m
def starpost(far):      # a great star on a post, bulbs round its edge
    m = M(64); m.box(0, 0, 0, .8, .25, .5, '#5b4332', snow=.06); m.rod((0, .2, 0), (0, 1.5, 0), .06, .05, 6, IRON); f = lambda t, r: (np.cos(t) * r, 2.5 + np.sin(t) * r, 0)
    for i in range(5):
        a = np.pi / 2 + i * 1.2566; b, c = a + .6283, a - .6283
        for z in (-.16, .16): O = (0, 2.5, z); m.quad(O, f(b, .42), f(a, 1.12), f(c, .42), '#ffd070', .6, both=True)
    return m
STRINGS['starpost'] = [{'pts': [[round(np.cos(np.pi / 2 + i * .6283) * (1.16 if i % 2 == 0 else .46), 2), round(2.5 + np.sin(np.pi / 2 + i * .6283) * (1.16 if i % 2 == 0 else .46), 2), -.05] for i in range(11)], 'every': .13, 'size': .065}]; GLOW['starpost'] = [9, '#ffd48a', .9]
def lightarch(far):      # hoops of light over the whole road, on slim posts
    m = M(65); R_, n = 7.6, 22 if not far else 12
    for q in (-1, 1): m.box(q * R_, 0, 0, .5, .6, .5, '#3a3f45', snow=.08)
    p = [(-np.cos(a) * R_, .5 + np.sin(a) * 6.6, 0) for a in np.linspace(0, np.pi, n)]
    for a, b in zip(p, p[1:]): m.rod(a, b, .06, .06, 4, '#d8dde4')
    return m
STRINGS['lightarch'] = [{'pts': [[round(-np.cos(a) * 7.6, 2), round(.5 + np.sin(a) * 6.6, 2), z] for a in np.linspace(0, np.pi, 40)], 'every': .2, 'size': .1} for z in (-.12, .12)]; GLOW['lightarch'] = [13, '#ffd9a0', .8]
def produce(far):      # the Strip's pavement: a striped awning over crates of fruit
    m = M(66); W = 3.6
    for x in (-W / 2, W / 2): m.rod((x, 0, -.8), (x, 2.2, -.8), .035, .035, 4, '#d8d4c8'); m.rod((x, 0, .8), (x, 2.7, .8), .035, .035, 4, '#d8d4c8')
    n = 8
    for i in range(n): x0, x1 = -W / 2 - .15 + (W + .3) * i / n, -W / 2 - .15 + (W + .3) * (i + 1) / n; c = '#b3202a' if i % 2 else '#f4efe2'; m.quad((x0, 2.15, -1.1), (x0, 2.75, .9), (x1, 2.75, .9), (x1, 2.15, -1.1), c, both=True); m.quad((x0, 1.92, -1.1), (x0, 2.15, -1.1), (x1, 2.15, -1.1), (x1, 1.92, -1.1), c, both=True)
    m.box(0, 0, .1, W - .2, .75, 1.2, '#7a5a3c')
    for i in range(5):
        x = -W / 2 + .5 + i * .66; m.box(x, .75, -.1, .6, .16, .9, '#a87c4c'); c = ['#c8202a', '#e88a1f', '#5f9a3a', '#f0c23a', '#7a2f5a'][i]
        if far: m.box(x, .88, -.1, .5, .12, .8, c)
        else:
            for j in range(12): m.ball(x + m.R.uniform(-.2, .2), .95, -.1 + m.R.uniform(-.34, .34), .085, c, 5, 0, .5)
    m.ball(-.9, 1.95, -.2, .09, '#fff0d0', 5, 1); m.ball(.9, 1.95, -.2, .09, '#fff0d0', 5, 1); return m.shade(1, .75)
STRINGS['produce'] = [{'pts': [[-1.9, 2.0, -1.14], [1.9, 2.0, -1.14]], 'every': .2, 'size': .06, 'sag': .08}]; GLOW['produce'] = [7, '#ffcf94', 1]
def smoker(far):      # a kerbside grill under a string of bulbs, its cook's table beside
    m = M(67); s = 10 if not far else 6; m.lathe(-.6, .75, 0, [(.36, -.7), (.36, .7)], s, '#24282c', axis=(1, 0, 0)); m.box(-.6, .1, 0, 1.3, .06, .5, '#3a3f45')
    for x in (-1.1, -.1): m.rod((x, 0, -.2), (x, .7, -.2), .03, .03, 4, IRON); m.rod((x, 0, .2), (x, .7, .2), .03, .03, 4, IRON)
    m.rod((-1.15, 1.0, .1), (-1.15, 1.9, .1), .07, .06, 6, IRON); m.quad((-1.1, 1.08, -.3), (-.1, 1.08, -.3), (-.1, .95, -.37), (-1.1, .95, -.37), '#ff8a3a', .9, both=True); m.box(.95, .8, 0, 1.3, .06, .7, '#a87c4c'); m.box(.95, 0, 0, 1.2, .8, .6, '#8a2a2a'); m.box(.75, .86, 0, .5, .14, .4, '#e2c08a'); m.box(1.3, .86, .05, .3, .22, .3, '#f0ece2'); return m
def overlook(far):      # Grandview's concrete platforms: a round deck out over the slope, a rail, two viewers
    m = M(68); s = 28 if not far else 14; R_ = 5.2; m.lathe(0, -.6, -2, [(.6, -7), (.9, -1.2), (R_ * .7, -.35), (R_, 0), (R_, .6), (.01, .62)], s, '#b9b5ae'); m.lathe(0, .02, -2, [(R_ - .5, 0), (.01, .02)], s, SNOW); A = np.linspace(-.35, np.pi + .35, 15); p = [(np.cos(a) * (R_ - .15), 0, -2 - np.sin(a) * (R_ - .15)) for a in A]
    for q in p: m.rod(q, (q[0], 1.1, q[2]), .03, .03, 4, '#3a4147')
    for a, b in zip(p, p[1:]):
        for y in (.4, .75, 1.1): m.rod((a[0], y, a[2]), (b[0], y, b[2]), .022, .022, 3, '#3a4147')
    for x in (-1.6, 1.6): m.rod((x, 0, -5.8), (x, 1.1, -5.8), .06, .05, 6, '#3a4147'); m.ball(x, 1.3, -5.8, .2, '#6b7680', 8, 0, .5); m.rod((x, 1.32, -5.9), (x, 1.36, -6.3), .07, .09, 6, '#6b7680')
    return m
STRINGS['overlook'] = [{'pts': [[round(np.cos(a) * 5.08, 2), 1.18, round(-2 - np.sin(a) * 5.08, 2)] for a in np.linspace(-.35, np.pi + .35, 24)], 'every': .3, 'size': .07}]; GLOW['overlook'] = [9, '#ffd9a0', .6]
def stack(far):      # a mill's two chimneys and its shed, windows lit, a furnace glow at the doors
    m = M(69); s = 14 if not far else 8; m.box(0, 0, 0, 34, 9, 15, '#6a4a42'); 
    for q in (-1, 1): m.quad(*((-17.4, 9, -7.8), (-17.4, 13, 0), (17.4, 13, 0), (17.4, 9, -7.8)) if q < 0 else ((17.4, 9, 7.8), (17.4, 13, 0), (-17.4, 13, 0), (-17.4, 9, 7.8)), '#dfe6ef', both=True)
    for x in (-17, 17): m.add([(x, 9, -7.5), (x, 9, 7.5), (x, 13, 0)], [(np.sign(x), 0, 0)] * 3, rgb('#5f423b'), [0, 1, 2, 0, 2, 1])
    for z in (-7.53, 7.53):
        for i in range(8): x = -14.4 + i * 4.1; m.quad((x - 1.3, 3.6, z), (x - 1.3, 7.6, z), (x + 1.3, 7.6, z), (x + 1.3, 3.6, z), ['#ffbe6a', '#ffb050', '#5a4a44', '#ffc882'][(i * 3 + (z > 0)) % 4], [.8, .75, 0, .8][(i * 3 + (z > 0)) % 4], both=True)
        m.quad((-3, 0, z), (-3, 3.1, z), (1.5, 3.1, z), (1.5, 0, z), '#ff8a34', .9, both=True)
    for x, h in ((-9, 34), (3, 29)): m.lathe(x, 0, 2, [(1.7, 0), (1.25, h), (1.45, h + .1), (1.45, h + 1), (1.0, h + 1)], s, '#8a5a4a'); m.lathe(x, h * .72, 2, [(1.52, 0), (1.46, 1.3)], s, '#e8e4da'); m.ball(x, h + 1.4, 2, .35, '#ff3a2a', 6, 1)
    return m.shade(5, .75)
STRINGS['stack'] = [{'pts': [[-17.4, 9.1, z], [17.4, 9.1, z]], 'every': .8, 'size': .16} for z in (-7.9, 7.9)]; GLOW['stack'] = [30, '#ffb060', .7]
def gantry(far):      # a coal dock's crane over the river
    m = M(70); c = '#d8a02a'
    for x in (-4, 4):
        for z in (-3.5, 3.5): m.rod((x, 0, z), (x * .8, 14, z * .8), .28, .24, 4, c)
        m.rod((x * .9, 7, -3.1), (x * .9, 7, 3.1), .14, .14, 4, c)
    m.box(0, 14, 0, 8, 1.2, 7, c, snow=.15); m.box(0, 15.2, 2, 3, 2.6, 3, '#e8e2d2', snow=.12); m.quad((-1.4, 15.7, .48), (-1.4, 17.2, .48), (1.4, 17.2, .48), (1.4, 15.7, .48), '#ffd890', .9, both=True); m.box(0, 15.2, -10, 1.2, 1.4, 24, c, snow=.12); m.rod((0, 21, 2), (0, 16.4, -21), .06, .06, 3, IRON); m.rod((0, 17.8, 2), (0, 21, 2), .12, .1, 4, c); m.rod((0, 15.3, -18), (0, 7.5, -18), .05, .05, 3, IRON); m.box(0, 6.2, -18, 1.8, 1.4, 1.4, '#3a3f45'); m.ball(0, 21.2, 2, .3, '#ff3a2a', 6, 1); return m
STRINGS['gantry'] = [{'pts': [[0, 21, 2], [0, 16.7, -21]], 'every': .8, 'size': .15}]
def wheels(m, z0, z1, far):
    for z in (z0, z1): m.box(0, .42, z, 1.9, .42, 2.6, '#2a2d31')
    for z in (z0, z1):
        for dz in (-.9, .9):
            for x in (-.72, .72): m.lathe(x, .48, z + dz, [(.01, -.07), (.45, -.07), (.45, .07), (.01, .07)], 8 if not far else 5, '#2a2d31', axis=(1, 0, 0))
def track(far):      # 12 m of railway on its bed of stone
    m = M(76); m.quad((-2.6, -1.8, -6.02), (-1.5, .02, -6.02), (-1.5, .02, 6.02), (-2.6, -1.8, 6.02), '#c9ced8', both=True); m.quad((2.6, -1.8, 6.02), (1.5, .02, 6.02), (1.5, .02, -6.02), (2.6, -1.8, -6.02), '#c9ced8', both=True); m.quad((-1.5, .02, -6.02), (-1.5, .02, 6.02), (1.5, .02, 6.02), (1.5, .02, -6.02), '#8d8f96', both=True)
    for i in range(16 if not far else 0): m.box(0, .02, -5.6 + i * .75, 2.3, .1, .24, '#4a3f38')
    for x in (-.72, .72): m.box(x, .1, 0, .07, .13, 12.04, '#a9b0b8', gloss=.4)
    m.V = [np.array((v[2], v[1], -v[0])) for v in m.V]; m.N = [np.array((v[2], v[1], -v[0])) for v in m.N]; return m      # (a fence's piece runs along its x)
def loco(far):      # a holiday engine: dark green and gold, a wreath on its nose
    m = M(71); m.box(0, .8, 0, 2.9, .35, 16, '#1c1f22'); m.box(0, 1.15, 1.6, 2.3, 2.2, 12, '#1f4a33', snow=.08); m.box(0, 1.15, -5.6, 2.8, 2.9, 2.6, '#1f4a33', snow=.1); m.box(0, 1.15, -7.4, 2.2, 1.7, 1.1, '#1f4a33', snow=.08); m.box(0, 2.0, 1.6, 2.34, .16, 12.02, GOLD)
    m.quad((-1.1, 2.9, -6.93), (-1.1, 3.75, -6.93), (1.1, 3.75, -6.93), (1.1, 2.9, -6.93), '#ffe2a8', .7, both=True)
    for x in (-1.42, 1.42): m.quad((x, 2.8, -6.4), (x, 3.7, -6.4), (x, 3.7, -5), (x, 2.8, -5), '#ffe2a8', .7, both=True)
    m.ball(0, 3.3, -7.0, .22, '#fff6da', 8, 1); m.ring(0, 2.0, -8.05, .5, .13, 14 if not far else 8, GREEN, lump=.3); m.bow(0, 1.6, -8.2, 1.5); wheels(m, -5.2, 5.2, far); return m
def hopper(far):      # a coal car, heaped, snow on the coal
    m = M(72); m.box(0, .8, 0, 2.8, .3, 13, '#1c1f22'); m.box(0, 1.1, 0, 2.9, 2.2, 12.6, '#6b3a2e'); m.box(0, 3.3, 0, 2.5, .35, 12.2, '#22252a', snow=.2)
    for i in range(7 if not far else 0):
        for x in (-1.48, 1.48): m.box(x, 1.1, -5.7 + i * 1.9, .08, 2.2, .16, '#54291f')
    wheels(m, -4.4, 4.4, far); return m
def boxcar(far):
    m = M(73); m.box(0, .8, 0, 2.8, .3, 13, '#1c1f22'); m.box(0, 1.1, 0, 2.9, 2.9, 12.8, '#8a2a2a', snow=.14); m.box(0, 2.6, 0, 2.94, .5, 12.82, '#f0e6d0')
    for x in (-1.48, 1.48): m.box(x, 1.15, 0, .07, 2.6, 2.6, '#6f1f20')
    wheels(m, -4.4, 4.4, far); return m
def inclinecar(col):      # an incline's red car, level on its slope, every window lit
    def f(far):
        m = M(74); m.box(0, 0, 0, 3.0, .3, 6.2, '#2a2d31'); m.box(0, .3, 0, 2.9, 1.0, 6, col); m.box(0, 2.3, 0, 2.9, .35, 6, col); m.box(0, 2.65, 0, 3.2, .16, 6.4, '#e8e2d2', snow=.12)
        for z in np.linspace(-2.9, 2.9, 6): m.box(0, 1.3, z, 2.9, 1.0, .12, col)
        for x in (-1.42, 1.42): m.quad((x, 1.3, -2.9), (x, 2.3, -2.9), (x, 2.3, 2.9), (x, 1.3, 2.9), '#ffdf9a', .95, both=True)
        for z in (-2.96, 2.96): m.quad((-1.4, 1.3, z), (-1.4, 2.3, z), (1.4, 2.3, z), (1.4, 1.3, z), '#ffdf9a', .95, both=True)
        for q in (-1, 1): m.rod((q * 1.55, 2.6, -3.2), (q * 1.55, 2.6, 3.2), .05, .05, 4, '#ffcf70')
        return m
    return f
def sled(coat, hat):      # a child on a sledge, leaning back
    def f(far):
        m = M(75); s = 8 if not far else 5
        for q in (-1, 1): m.box(q * .2, 0, 0, .05, .1, 1.15, '#8a2a2a')
        m.box(0, .1, 0, .5, .05, 1.1, '#b98a52'); m.rod((0, .15, -.5), (0, .5, -.62), .02, .02, 4, '#5b4332')
        for q in (-1, 1): m.rod((q * .1, .24, .2), (q * .12, .24, -.42), .085, .07, s, '#2c3446'); m.ball(q * .12, .28, -.46, .09, '#17181a', s); m.rod((q * .2, .62, .2), (q * .12, .45, -.28), .06, .05, s, coat)
        m.rod((0, .22, .2), (0, .72, .32), .17, .14, s, coat); m.ball(0, .9, .32, .14, '#f0c8a4', s); m.lathe(0, .94, .33, [(.15, 0), (.14, .08), (.02, .18)], s, hat); m.ball(0, 1.14, .33, .045, SNOW, 5); m.lathe(0, .74, .32, [(.13, 0), (.16, .04), (.12, .09)], s, hat); return m
    return f
EXTRA = {'track': track, 'sleigh': sleigh, 'santamail': santamail, 'penguins': penguins, 'starpost': starpost, 'lightarch': lightarch, 'produce': produce, 'smoker': smoker, 'overlook': overlook, 'stack': stack, 'gantry': gantry, 'loco': loco, 'hopper': hopper, 'boxcar': boxcar, 'incline1': inclinecar('#b3202a'), 'incline2': inclinecar('#c98a1f'), 'sled1': sled('#c8202a', '#1f6b3a'), 'sled2': sled('#2f5f9a', '#e0b04a')}
for k_, c_ in BANNER.items(): EXTRA[f'lamp-{k_}'] = bannerlamp(c_); STRINGS[f'lamp-{k_}'] = STRINGS['pghlamp']; GLOW[f'lamp-{k_}'] = GLOW['pghlamp']
SEEN = {'track': 260, **{f'lamp-{k_}': 260 for k_ in BANNER}, 'pghlamp': 260, 'rink': 260, 'greattree': 420, 'towboat': 420, 'stack': 420, 'gantry': 420, 'loco': 400, 'hopper': 400, 'boxcar': 400, 'incline1': 420, 'incline2': 420, 'lightarch': 260, 'overlook': 260, 'xarch': 260, 'starpost': 170, 'sleigh': 130, 'produce': 150, 'smoker': 130, 'penguins': 120, 'santamail': 100, 'sled1': 170, 'sled2': 170, 'chalet1': 200, 'chalet2': 200, 'chalet3': 200, 'spruce2': 220, 'spruce1': 180, 'baretree1': 230, 'baretree2': 220, 'baretree3': 250, 'nutcracker': 130, 'snowman': 120}
UNDER = {'track': 0, 'rink': 0, 'overlook': 0, 'lightarch': 0, 'towboat': 0, 'stack': 0, 'gantry': 0, 'xarch': 0, 'incline1': 0, 'incline2': 0, **{f'lamp-{k_}': .35 for k_ in BANNER}}


def borrowed(kit, name, snow=.9):
    """A thing from another city's kit with snow on what faces up."""
    out = []
    for L in kit[name]:
        L = dict(L); n = L['n']; N = np.frombuffer(base64.b64decode(L['m']), np.int8).reshape(-1, 4); C = np.frombuffer(base64.b64decode(L['c']), np.uint8).reshape(-1, 4).copy(); K = np.frombuffer(base64.b64decode(L['k']), np.uint8).reshape(-1, 4).copy(); up = N[:, 1] > 70
        C[up, :3] = (C[up, :3] * (1 - snow) + rgb(SNOW) * snow).astype(np.uint8); K[up, 1] = 0; K[up, 2] = 0; L['c'], L['k'] = b64(C), b64(K)
        if L.get('u'): U = np.frombuffer(base64.b64decode(L['u']), np.uint16).reshape(-1, 2).copy(); U[up] = 0; L['u'] = b64(U)
        out.append(L)
    return out


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); C = json.load(open(P('models/nyc/park-street.json')))['assets']; A = {}
    A['pghlamp'] = two(lamp)
    for i, (n, H, sp) in enumerate((('baretree1', 9.5, .62), ('baretree2', 8.2, .75), ('baretree3', 11.5, .56))): A[n] = baretree(n, 70 + i * 7, H, sp)
    A['spruce1'] = spruce('spruce1', 81, 5.2, 1.55, 8); A['spruce2'] = spruce('spruce2', 82, 8.5, 2.3, 10); A['spruce3'] = spruce('spruce3', 83, 3.0, .95, 6); A['greattree'] = spruce('greattree', 84, 20, 5.2, 17, ornaments=150)
    for k in range(3): A[f'chalet{k + 1}'] = two(chalet(k))
    for n, f in (('xarch', arch), ('snowman', snowman), ('nutcracker', nutcracker), ('candycane', candycane), ('gifts', gifts), ('bauble1', bauble('#b3202a')), ('bauble2', bauble('#d8a63a')), ('deckrail', deckrail), ('snowheap', snowheap), ('firepit', firepit), ('nativity', nativity), ('rink', rink), ('towboat', towboat), ('reindeer', reindeer), ('frontsteps', frontsteps)): A[n] = two(f)
    for n in ('sedan', 'suv', 'hatch', 'shokasen', 'motobike', 'bikes', 'cafe'): A[n] = borrowed(T['assets'], n, .92) if n != 'motobike' else T['assets'][n]
    for n in ('parkbench', 'pretzels', 'hotdogs', 'carriage', 'horse', 'watertank'): A[n] = borrowed(C, n, .9)
    for n, f in EXTRA.items(): A[n] = two(f)
    for n in ('greattree', 'spruce1', 'spruce2'): GLOW[n] = [{'greattree': 22}.get(n, 5), '#ffd9a0', {'greattree': 1.2}.get(n, .5)]
    os.makedirs(P('models/pittsburgh'), exist_ok=True); json.dump({'format': T['format'], 'note': 'Pittsburgh at Christmas: tools/pittsburgh_kit.py', 'sheet': T['sheet'], 'assets': A, 'strings': {k: v for k, v in STRINGS.items() if v}, 'glow': GLOW, 'reach': SEEN, 'foot': UNDER}, open(P('models/pittsburgh/street.json'), 'w'), separators=(',', ':'))
    for n, L in A.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles')
    print(len(A), 'things,', os.path.getsize(P('models/pittsburgh/street.json')) // 1024, 'KB')


if __name__ == '__main__': main()
