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
GLOW['pghlamp'] = [14, '#ffd9a0', .95]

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
def snowbank(far):      # what the plough left at the kerb: a low broken ridge, 3.2 m of it, grey at the road side
    m = M(51); n = 9 if not far else 4; X = np.linspace(-1.62, 1.62, n); V, C = [], []
    for i, x in enumerate(X):
        q = i / (n - 1) * 6.28318; h = .3 + .07 * np.sin(q) + .05 * np.sin(2 * q + 1); w = .44 + .05 * np.sin(q + 2); e = 0
        for z, y, c in ((-w, -.05, '#c3c8d3'), (-w * .55, h * .62, '#e2e7f0'), (-.02, h + e, '#f0f4fb'), (w * .6, h * .55, '#e9eef7'), (w * 1.1, -.05, '#dfe5ef')): V.append((x, y, z)); C.append(rgb(c))
    V = np.array(V); I = [k for i in range(n - 1) for j in range(4) for k in (i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j)]; N = np.zeros_like(V)
    for t in range(0, len(I), 3): a, b, c = V[I[t]], V[I[t + 1]], V[I[t + 2]]; q = np.cross(b - a, c - a); q = q if q[1] > 0 else -q; N[I[t]] += q; N[I[t + 1]] += q; N[I[t + 2]] += q
    N = N / np.linalg.norm(N, axis=1, keepdims=True); N[:5] = N[-5:] = (N[:5] + N[-5:]) / 2      # (each piece runs on into the next)
    a, b, c = V[I[0]], V[I[1]], V[I[2]]; I = I if np.cross(b - a, c - a)[1] > 0 else [k for t in range(0, len(I), 3) for k in (I[t], I[t + 2], I[t + 1])]; m.add(V, N, np.array(C), I); return m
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
    for n, f in (('xarch', arch), ('snowman', snowman), ('nutcracker', nutcracker), ('candycane', candycane), ('gifts', gifts), ('bauble1', bauble('#b3202a')), ('bauble2', bauble('#d8a63a')), ('snowbank', snowbank), ('snowheap', snowheap), ('firepit', firepit), ('nativity', nativity), ('rink', rink), ('towboat', towboat), ('reindeer', reindeer), ('frontsteps', frontsteps)): A[n] = two(f)
    for n in ('sedan', 'suv', 'hatch', 'shokasen', 'motobike', 'bikes', 'cafe'): A[n] = borrowed(T['assets'], n, .92) if n != 'motobike' else T['assets'][n]
    for n in ('parkbench', 'pretzels', 'hotdogs', 'carriage', 'horse', 'watertank'): A[n] = borrowed(C, n, .9)
    for n in ('greattree', 'spruce1', 'spruce2'): GLOW[n] = [{'greattree': 22}.get(n, 5), '#ffd9a0', {'greattree': 1.2}.get(n, .5)]
    os.makedirs(P('models/pittsburgh'), exist_ok=True); json.dump({'format': T['format'], 'note': 'Pittsburgh at Christmas: tools/pittsburgh_kit.py', 'sheet': T['sheet'], 'assets': A, 'strings': {k: v for k, v in STRINGS.items() if v}, 'glow': GLOW}, open(P('models/pittsburgh/street.json'), 'w'), separators=(',', ':'))
    for n, L in A.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles')
    print(len(A), 'things,', os.path.getsize(P('models/pittsburgh/street.json')) // 1024, 'KB')


if __name__ == '__main__': main()
