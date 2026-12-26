#!/usr/bin/env python3
"""[swartberg treatment, 26 Dec 2026] What stands beside the Swartberg road, as one street kit (every thing in one draw; helpers: tools/pittsburgh_kit.py): whitewashed Karoo cottages, a stone furrow with water in it, prickly pears, agaves with their poles, bitter aloes in flower, sugarbushes, low walls and ruins of stone
laid dry, a man who builds a wall, a leopard on a ledge, baboons, reeds, boulders. No lettering but plain words.      python3 tools/swartberg/street_kit.py [-v]      → models/swartberg/street.json
A model's front is −z; y up; metres; a house's front wall stands on its own origin and it runs back from there, its foot going into the ground."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
P = lambda *a: os.path.join(ROOT, *a); EXTRA, REACH, FOOT = {}, {}, {}; N = lambda far, a, b: b if far else a
WHITE, PLINTH, GLASS, GREEN, OXIDE, ZINC, TEAL = '#f3eee2', '#b9ab96', '#3a474e', '#2f5a44', '#8a3f30', '#9ba09e', '#3c6a74'
STONES = ('#b39c88', '#a48f7c', '#bfa990', '#a98a74', '#aa9b8a')


def thing(name, reach=120, foot=.6):
    def f(fn):
        def whole(far): m = fn(far); m.N = [q if np.dot(q, q) > .2 else (0., 1., 0.) for q in m.N]; V, I = np.array(m.V), np.array(m.I).reshape(-1, 3); A = np.linalg.norm(np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), axis=1); m.I = [int(i) for i in I[A > 3e-5].ravel()]; return m      # (a face folded to a line has no normal and glares white; one without area sparkles far off)
        EXTRA[name] = whole; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def oval(m, c, u, v, w, col, seg=8, rings=5):
    """a rounded body: middle c, its three half axes as vectors"""
    c, u, v, w = (np.array(q, float) for q in (c, u, v, w)); V, F = [], []; A = np.linalg.inv(np.stack([u, v, w], 1)).T
    for i in range(rings + 1):
        t = math.pi * i / rings
        for j in range(seg): a = 2 * math.pi * j / seg; p = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)]); V.append((c + u * p[0] + v * p[1] + w * p[2], A @ p))
    for i in range(rings):
        for j in range(seg):
            a, b, d, e = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg; F += [a, b, d, b, e, d]
    n = np.array([q[1] for q in V]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; v0 = np.array([q[0] for q in V]); o = np.cross(v0[F[seg * 6 + 1]] - v0[F[seg * 6]], v0[F[seg * 6 + 2]] - v0[F[seg * 6]]) @ n[F[seg * 6]]
    if o < 0: F = [k for t in range(0, len(F), 3) for k in (F[t], F[t + 2], F[t + 1])]
    m.add(v0, n, rgb(col) if isinstance(col, str) else col, F)
def blade(m, a, d, L, w, col, bend=.35, up=(0, 1, 0)):
    """a thick leaf that narrows to a point: from a, along d, drooping by `bend`"""
    a, d = np.array(a, float), np.array(d, float); d /= np.linalg.norm(d); s = np.cross(d, up); s /= np.linalg.norm(s) + 1e-9; b = a + d * L * .55 + np.array([0, .04 * L, 0]); e = a + d * L - np.array([0, bend * L, 0]); n = np.cross(s, d); n = n if n[1] > 0 else -n
    C = rgb(col); m.add([a - s * w * .5, a + s * w * .5, b + s * w * .42, b - s * w * .42, e], [n] * 5, np.array([C * .72, C * .72, C, C, C * 1.16]), [0, 1, 2, 0, 2, 3, 3, 2, 4, 0, 2, 1, 0, 3, 2, 3, 4, 2])


# ---------------------------------------------------------------------------------------------------------------- houses of the village and the plain
def window(m, x, y, z, w, h, far, shutter=GREEN):
    m.box(x, y, z, w + .22, h + .22, .10, WHITE); m.box(x, y + .10, z - .03, w, h, .08, GLASS)
    if not far:
        m.box(x, y + .10 + h / 2, z - .07, w, .05, .05, WHITE); m.box(x, y + .10, z - .07, .05, h, .05, WHITE); m.box(x, y - .06, z - .08, w + .4, .08, .22, PLINTH)
        if shutter: [m.box(x + q * (w * .75 + .12), y + .08, z - .05, w * .5, h + .04, .06, shutter) for q in (-1, 1)]


def roof(m, x, z, w, d, y, h, col, hip=0., over=.35):
    """a pitched roof of iron sheets, its ridge along x; hip: how far its ends lean in"""
    W, D = w / 2 + over, d / 2 + over; a = [(x - W, y, z - D), (x + W, y, z - D), (x + W, y, z + D), (x - W, y, z + D)]; r0, r1 = (x - W + hip, y + h, z), (x + W - hip, y + h, z)
    m.quad(a[1], a[0], r0, r1, col, both=True); m.quad(a[3], a[2], r1, r0, tint(col, .86), both=True)
    for p, q, r in ((a[0], a[3], r0), (a[2], a[1], r1)): v = [np.array(k, float) for k in (p, q, r)]; n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n); m.add(v, [n] * 3, rgb(tint(col, .93) if hip else WHITE), [0, 1, 2]); m.add(v, [-n] * 3, rgb(tint(col, .93) if hip else WHITE), [0, 2, 1])


def stoep(m, x, w, y, col, far, deep=2.3, high=2.5):
    """the raised porch along the front: steps, slim posts, a bent iron roof striped in two colours"""
    m.box(x, -1.2, -deep / 2, w, 1.2 + y, deep, PLINTH); m.box(x, -.6, -deep - .3, 1.8, .6 + y * .5, .6, tint(PLINTH, .94)); k = max(2, round(w / 2.6))
    for i in range(k + 1): u = x - w / 2 + .15 + (w - .3) * i / k; m.box(u, y, -deep + .15, .11, high, .11, WHITE); (not far) and [m.box(u + q * .16, y + high - .34, -deep + .15, .24, .06, .06, WHITE) for q in (-1, 1)]
    n = 1 if far else max(4, round(w / .8)); T = [(-deep - .25, high - .10), (-deep * .62, high + .42), (0, high + .72)]
    for i in range(n):
        a, b = x - w / 2 - .2 + (w + .4) * i / n, x - w / 2 - .2 + (w + .4) * (i + 1) / n; c = col if i % 2 == 0 else WHITE
        for (z0, y0), (z1, y1) in zip(T, T[1:]): m.quad((b, y + y0, z0), (a, y + y0, z0), (a, y + y1, z1), (b, y + y1, z1), c, both=True)


def huis(name, w, d, h, rf, col, porch, gable=False, flat=False, shutter=GREEN):
    @thing(name, 900, .3)
    def f(far):
        m = M(11); z = d / 2; m.box(0, -2.2, z, w, 2.2 + h, d, WHITE); m.box(0, -2.2, z, w + .12, 2.55, d + .12, PLINTH)
        if flat: m.box(0, h, z, w + .3, .18, d + .3, tint(WHITE, .92)); m.box(0, h + .18, z, w + .06, .62, d + .06, WHITE); m.box(0, h + .8, z, w + .26, .12, d + .26, tint(WHITE, .96)); m.box(0, h + .60, z, w - .5, .22, d - .5, tint(ZINC, .8))
        else: roof(m, 0, z, w, d, h, rf, col, 0 if gable else d * .42)
        if gable:      # the Cape's own: a curved white gable over the door and at both ends
            G = [(-1.9, 0), (-1.9, .5), (-1.45, .75), (-1.35, 1.3), (-.8, 1.75), (-.55, 2.35), (0, 2.65), (.55, 2.35), (.8, 1.75), (1.35, 1.3), (1.45, .75), (1.9, .5), (1.9, 0)]
            for i in range(1, len(G) - 1): a, b = G[i], G[i + 1]; m.quad(*[(q, h - .1 + r, -.12) for q, r in ((b[0], b[1]), (a[0], a[1]), (a[0], 0), (b[0], 0))], WHITE, both=True); m.quad((a[0], h - .1 + a[1], -.12), (b[0], h - .1 + b[1], -.12), (b[0], h - .1 + b[1], .5), (a[0], h - .1 + a[1], .5), tint(WHITE, .95), both=True)
            m.box(0, h + .65, -.16, .7, .8, .06, GLASS)
        y = .35 if porch else .1; m.box(0, y, -.02, 1.3, 2.35, .14, WHITE); m.box(0, y, -.06, 1.0, 2.15, .12, shutter or TEAL)
        for u in [q * w * k for k in ((.30,) if w < 9 else (.22, .39)) for q in (-1, 1)]: window(m, u, y + .85, -.02, .95, 1.35, far, shutter if w > 9 and not porch else None)
        for s in (-1, 1): m.box(s * (w / 2 + .01), 1.2, z, .08, 1.3, .95, GLASS)
        m.box(w * .32, h * .6, d * .82, .8, h * .4 + rf + .9, .8, WHITE); m.box(w * .32, h + rf + .9, d * .82, .95, .16, .95, PLINTH)
        if porch: stoep(m, 0, w * .92, .35, porch, far)
        return m
huis('huis0', 11, 7.4, 3.3, 2.2, OXIDE, GREEN); huis('huis1', 9.4, 6.6, 3.5, .9, ZINC, OXIDE, flat=True); huis('huis2', 13.4, 7.2, 3.2, 3.0, '#6f6250', None, gable=True); huis('huis3', 8.2, 6.2, 3.1, 1.9, ZINC, None, shutter=TEAL); huis('huis4', 12, 7.2, 3.4, 2.1, GREEN, TEAL)


@thing('leivoor', 170, 0)
def furrow(far):      # 4 m of the village's water: two rows of river stones set on edge, clear water running between them
    m = M(21); R = np.random.default_rng(22); m.box(0, -.4, 0, 4.06, .435, .74, '#53665c', gloss=.35); m.quad((2.03, .05, -.28), (-2.03, .05, -.28), (-2.03, .05, .28), (2.03, .05, .28), '#64796c', gloss=.4)
    for s in (-1, 1):
        if far: m.box(0, -.3, s * .44, 4.06, .48, .26, STONES[2]); continue
        x = -2.03
        while x < 1.95: w = R.uniform(.26, .50); w = min(w, 2.03 - x); m.box(x + w / 2, -.3, s * (.44 + R.uniform(-.02, .02)), w - .02, .45 + R.uniform(0, .08), .24, tint(STONES[R.integers(5)], 1.08), yaw=R.uniform(-.05, .05)); x += w
    return m
@thing('plank', 150, 0)
def slab(far): m = M(22); m.box(0, -.1, 0, 1.7, .30, 1.36, '#b7a48c'); return m      # a flat stone over the furrow, before a door


@thing('dam', 700, .2)
def dam(far):      # a farm's round reservoir of white plaster, a ladder, water to the brim
    m = M(23); n = N(far, 28, 12); m.lathe(0, -.8, 0, [(3.3, 0), (3.3, 2.5), (3.42, 2.5), (3.42, 2.66), (3.08, 2.66), (3.08, 2.3)], n, WHITE); m.lathe(0, 1.58, 0, [(3.1, 0), (.01, .01)], n, '#4f8480', gloss=.9); [m.box(q, 0, -3.5, .06, 2.1, .06, '#6a5236') for q in (-.25, .25)]; [m.box(0, y, -3.5, .5, .05, .05, '#6a5236') for y in (.4, .8, 1.2, 1.6)]; return m


@thing('hek', 700, .2)
def farmgate(far):      # a farm's white gateposts, wing walls that curve down from them, a gate of poles that stands open
    m = M(24)
    for s in (-1, 1):
        m.box(s * 2.3, -.8, 0, .8, 3.2, .8, WHITE); m.box(s * 2.3, 2.4, 0, 1.0, .18, 1.0, tint(WHITE, .95)); m.ball(s * 2.3, 2.86, 0, .30, WHITE, N(far, 10, 6)); n = N(far, 6, 3)
        for i in range(n): x0, x1 = 2.7 + 3.2 * i / n, 2.7 + 3.2 * (i + 1) / n; h = .75 + 1.15 * (1 - (i + .5) / n) ** 2; m.box(s * (x0 + x1) / 2, -.8, .1 * (i + .5) ** 1.3, x1 - x0 + .02, .8 + h, .36, WHITE)
    [m.rod((1.9, y, .1), (2.3, y, 3.6), .05, .05, 5, '#7a5a38') for y in (.35, .75, 1.15, 1.55)]; m.rod((2.3, .2, 3.6), (2.3, 1.75, 3.6), .06, .06, 5, '#7a5a38'); return m


# ---------------------------------------------------------------------------------------------------------------- stone laid dry
def laid(m, a, b, H, far, seed, thick=.55, top=None, y0=-.8, holes=()):
    """a wall of loose stones from a to b (x, z), H high; top(t): what share of it still stands there; holes: (from, to, from height, to height) in metres along"""
    R = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); d = (b - a) / L; yaw = -math.atan2(d[1], d[0]); top = top or (lambda t: 1.); y = y0
    while y < H:
        k = .56 if far else R.uniform(.15, .30)
        x = -R.uniform(0, .3)
        while x < L:
            w = R.uniform(.26, .70) * (2.2 if far else 1); x0, x1 = max(0, x), min(L, x + w); x += w; c = (x0 + x1) / 2
            if x1 - x0 < .08 or y + k * .5 > H * top(c / L) or any(p < c < q and r <= y + k * .5 < s for p, q, r, s in holes): continue
            p = a + d * c; m.box(p[0] + R.uniform(-.02, .02), y, p[1] + R.uniform(-.02, .02), x1 - x0 - .025, k - .02, thick + R.uniform(-.06, .08), tint(STONES[R.integers(5)], R.uniform(.92, 1.2)), yaw=yaw + R.uniform(-.04, .04))
        y += k
    return m


for _k in range(2): thing(f'klip{_k}', 260, 0)(lambda far, k=_k: laid(M(30 + k), (-2.03, 0), (2.03, 0), 1.05, far, 30 + k, .6, lambda t: 1 - .16 * abs(math.sin(5 * t + k)), y0=-.5))      # 4 m of a field wall
@thing('kraal', 620, 0)
def kraal(far):      # a sheepfold: a ring of dry stone 12 m across, a gap for a gate, thorn branches over it
    m = M(33); n = N(far, 11, 8)
    for i in range(1, n): a, b = 2 * math.pi * i / n - math.pi / 2 + math.pi / n, 2 * math.pi * (i + 1) / n - math.pi / 2 + math.pi / n; laid(m, (6 * math.cos(a), 6.4 + 6 * math.sin(a)), (6 * math.cos(b), 6.4 + 6 * math.sin(b)), 1.35, far, 40 + i, .6) if i < n else None
    return m


@thing('tolhuis', 900, .2)
def tollhouse(far):      # the old toll house on the pass, roofless: gables, a hearth, empty windows; 11 by 6 m, larger than life by a fifth
    m = M(34); G = lambda t: .62 + .38 * (1 - abs(2 * t - 1)); H = 3.1; laid(m, (-5.5, 0), (5.5, 0), H, far, 51, .6, lambda t: 1 - .22 * abs(math.sin(7 * t)) - .35 * (t > .86), holes=((4.6, 5.9, -9, 2.2), (1.7, 2.7, .9, 2.1), (8., 9., .9, 2.1))); laid(m, (-5.5, 6), (5.5, 6), H, far, 52, .6, lambda t: .92 - .5 * (t < .22) - .1 * math.sin(9 * t), holes=((2.6, 3.6, .9, 2.1),))
    laid(m, (-5.5, 0), (-5.5, 6), 5.2, far, 53, .6, G, holes=((2.5, 3.5, .9, 2.1),)); laid(m, (5.5, 0), (5.5, 6), 5.2, far, 54, .6, lambda t: G(t) * (1 if t > .3 else .62)); laid(m, (-6.35, 2.3), (-6.35, 3.7), 6.1, far, 55, 1.2); m.box(0, -.7, 3, 10.6, .75, 5.6, '#a68a70')
    [m.box(x, 0, z, s, s * .7, s, tint(STONES[i % 5], .95), yaw=i) for i, (x, z, s) in enumerate(((6.6, 1.2, .7), (7.1, 2.4, .5), (6.3, -.6, .45), (3.4, -1., .5), (2.2, 3.6, .8), (-2, -1.1, .4)))]; return m
@thing('barak', 900, .2)
def barracks(far):      # where the builders of the road slept: a long low ruin, three rooms in a row, one gable whole
    m = M(35); laid(m, (-8, 0), (8, 0), 2.5, far, 61, .6, lambda t: .95 - .55 * abs(math.sin(4.2 * t + .4)) ** 3, holes=((2, 3.1, -9, 2.1), (7.3, 8.4, -9, 2.1), (12.7, 13.8, -9, 2.1))); laid(m, (-8, 4.6), (8, 4.6), 2.5, far, 62, .6, lambda t: .9 - .6 * abs(math.sin(3.1 * t + 1.1)) ** 4)
    for i, x in enumerate((-8, -2.7, 2.7, 8)): laid(m, (x, 0), (x, 4.6), 4.1 if i == 0 else 2.3, far, 63 + i, .6, (lambda t: .58 + .42 * (1 - abs(2 * t - 1))) if i == 0 else lambda t: .9 - .3 * t)
    m.box(0, -.7, 2.3, 15.6, .74, 4.3, '#a68a70'); return m
@thing('baken', 1500, .3)
def beacon(far):      # a tall beacon of stones on the high ground, 5 m
    m = M(36); R = np.random.default_rng(70); y = -.5
    while y < 5: r = 1.35 - .19 * y; h = .62 if far else .235; n = max(4, round(2 * math.pi * r / (.44 if not far else 1.1))); [m.box(math.cos(a) * r * .72, y, math.sin(a) * r * .72, max(.4, r * (.78 if far else .52)), h - .02, r * .74, tint(STONES[R.integers(5)], R.uniform(.84, 1.08)), yaw=-a + R.uniform(-.1, .1)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) + y]; y += h
    m.box(0, y - .05, 0, .5, .5, .4, STONES[1]); return m
@thing('messelaar', 260, .3)
def mason(far):      # a man who mends the wall as it was built: half a wall, his string, a heap of stones, a barrow
    m = M(37); laid(m, (-2.6, .5), (2.4, .5), 1.25, far, 80, .6, lambda t: 1 - .72 * max(0, t - .35) / .65); R = np.random.default_rng(81)
    for i in range(N(far, 26, 9)): a, r = R.uniform(0, 6.28), R.uniform(0, 1); m.box(3.3 + r * math.cos(a), .02 + (1 - r) * .42 * R.random(), -.2 + .7 * r * math.sin(a), R.uniform(.25, .5), R.uniform(.16, .28), R.uniform(.22, .4), tint(STONES[R.integers(5)], R.uniform(.85, 1.15)), yaw=a)
    X, n, r_ = 1.25, N(far, 9, 6), lambda a, b, r0, r1, c: m.rod(a, b, r0, r1, N(far, 9, 6), c)      # bent over the low end, both hands on the stone he sets
    SHIRT, SKIN, TR, HAT = '#efe6d0', '#8a5a3c', '#4a6a8c', '#d8b468'
    for q in (-1, 1): r_((X + q * .13, .10, -.62 + .10 * q), (X + q * .12, .52, -.50 + .06 * q), .072, .085, TR); r_((X + q * .12, .52, -.50 + .06 * q), (X + q * .10, .94, -.62), .085, .115, TR); m.box(X + q * .13, 0, -.56 + .10 * q, .12, .11, .30, '#5a3d28'); r_((X + q * .21, 1.27, -.14), (X + q * .27, 1.04, .10), .066, .055, SHIRT); r_((X + q * .27, 1.04, .10), (X + q * .19, .97, .36), .050, .040, SKIN); m.ball(X + q * .17, .97, .40, .055, SKIN, 6)
    oval(m, (X, .97, -.58), (.165, 0, 0), (0, .15, 0), (0, 0, .15), TR, n, 6); oval(m, (X, 1.13, -.34), (.19, 0, 0), (0, .19, .22), (0, -.12, .13), SHIRT, n, 7); oval(m, (X, 1.27, -.15), (.235, 0, 0), (0, .10, .06), (0, -.07, .13), SHIRT, n, 6); r_((X, 1.30, -.10), (X, 1.38, .02), .055, .05, SKIN); oval(m, (X, 1.44, .08), (.095, 0, 0), (0, .12, .02), (0, -.02, .105), SKIN, n, 6)
    m.lathe(X, 1.49, .07, [(.25, 0), (.24, .022), (.125, .03), (.115, .13), (.06, .16), (.001, .162)], N(far, 14, 8), HAT, axis=(0, 1, .22)); m.box(X, .90, .46, .46, .22, .34, '#c0a48a', yaw=.1)
    m.box(4.9, .42, -.9, 1.0, .10, .62, OXIDE); [m.box(4.9, .5, -.9 + s * .3, 1.0, .22, .05, OXIDE) for s in (-1, 1)]; m.lathe(5.6, .22, -.94, [(.2, 0), (.2, .08)], 10, '#2c2a28', axis=(0, 0, 1)); [m.rod((4.4, .45, -.9 + s * .26), (3.5, .62, -.9 + s * .30), .03, .03, 5, '#7a5a38') for s in (-1, 1)]; [m.box(4.45, 0, -.9 + s * .26, .05, .45, .05, '#7a5a38') for s in (-1, 1)]; return m


# ---------------------------------------------------------------------------------------------------------------- what grows in the dry: larger than life where it must be seen
def pear(k):
    def f(far):      # a thicket of prickly pear: flat pads one on another, red fruit along their edges
        m = M(90 + k); R = np.random.default_rng(90 + k); C = ('#7d9468', '#8aa074', '#6f885e')
        def pad(p, up, yaw, s, lv):
            up = np.array(up, float); up /= np.linalg.norm(up); w = np.array([math.cos(yaw), 0, math.sin(yaw)]); w -= up * (w @ up); w /= np.linalg.norm(w); t = np.cross(up, w); c = np.array(p) + up * s; oval(m, c, w * s * .72, up * s, t * s * .16, tint(C[R.integers(3)], R.uniform(.9, 1.1)), N(far, 9, 6), N(far, 6, 4))
            if lv > 2 and not far: [oval(m, c + (w * math.cos(a) * .72 + up * math.sin(a)) * s * 1.02, w * .05, up * .08, t * .05, '#b8433a', 5, 3) for a in np.linspace(.5, 2.6, 4)]
            if lv < 4:
                for i in range(2 if lv else 3): a = R.uniform(.55, 2.6); q = c + (w * math.cos(a) * .72 + up * math.sin(a)) * s * .92; pad(q, up * .8 + w * math.cos(a) * .7 + [R.uniform(-.25, .25), .35, R.uniform(-.25, .25)], yaw + R.uniform(-.9, .9), s * R.uniform(.74, .92), lv + (1 if R.random() < .72 else 2))
        for x, z, y in ((0, 0, .3), (1.1, .5, 1.6), (-1.0, .4, 2.5)): pad((x, -.15, z), (R.uniform(-.2, .2), 1, R.uniform(-.2, .2)), y, .52, 1)
        return m
    return f
for _k in range(2): thing(f'turksvy{_k}', 420, .8)(pear(_k))


def agave(k):
    def f(far):      # an agave that flowers once: a rosette of blue swords, its pole 6 m high with plates of yellow bloom
        m = M(94 + k); R = np.random.default_rng(94 + k); n = N(far, 26, 11); H = (6.4, 5.2, 0)[k]
        for i in range(n): a, t = i * 2.4, i / n; e = .25 + 1.05 * t; blade(m, (math.cos(a) * .12, .05, math.sin(a) * .12), (math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)), R.uniform(1.1, 1.45), .26 if not far else .36, ('#8a9e94', '#9aada0', '#7b9088')[i % 3], .20 * (1 - t))
        if H:
            m.rod((0, 0, 0), (.12, H, .05), .10, .05, N(far, 7, 4), '#8d8a5a')
            for i in range(N(far, 11, 6)): t = .52 + .46 * i / N(far, 11, 6); a = i * 2.4; r = 1.15 * (1.12 - t) + .22; p = (.12 * t + math.cos(a) * r, H * t + r * .32, math.sin(a) * r); m.rod((.12 * t, H * t, 0), p, .035, .025, 4, '#8d8a5a'); oval(m, p, (.30, 0, 0), (0, .13, 0), (0, 0, .30), ('#d8b04a', '#c79a3e')[i % 2], N(far, 7, 5), 4)
        return m
    return f
for _k in range(3): thing(f'garing{_k}', (900, 900, 200)[_k], .7)(agave(_k))


def aloe(k):
    H, heads = ((2.5, 1), (1.7, 1), (3.0, 3))[k]
    def f(far):      # the bitter aloe: a stem in its skirt of dead leaves, a crown of thick grey-green blades, candles of red
        m = M(100 + k); R = np.random.default_rng(100 + k)
        def crown(x, y, z, s):
            n = N(far, 22, 9)
            for i in range(n): a, t = i * 2.4, i / n; e = -.25 + 1.25 * t; blade(m, (x + math.cos(a) * .10, y, z + math.sin(a) * .10), (math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)), R.uniform(.72, .95) * s, (.20 if not far else .30) * s, ('#76886a', '#86967a', '#6b7d66')[i % 3], .22 * (1 - t))
            for i in range(N(far, 6, 4)):
                a = i * 2.4 + .5; r = .10 + .16 * (i % 3); p = np.array([x + math.cos(a) * r, y + .5 * s, z + math.sin(a) * r]); q = p + [math.cos(a) * .10, (.62 - .08 * (i % 3)) * s, math.sin(a) * .10]; m.rod((x, y, z), p, .03, .025, 4, '#7a6a4a')
                L = q - p; c = p + L * .5; u = np.cross(L, [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(L, u); v /= np.linalg.norm(v); oval(m, c, u * .075 * s, L * .56, v * .075 * s, ('#d2452c', '#c23a28', '#dd5f34')[i % 3], N(far, 7, 5), N(far, 6, 4)); (not far) and oval(m, p + L * .12, u * .078 * s, L * .14, v * .078 * s, '#e9973e', 7, 3)
        n = N(far, 9, 6); m.lathe(0, -.4, 0, [(.17, 0), (.20, .5), (.27, H * .55), (.34, H * .86), (.20, H + .38)], n, '#7b6448')
        if not far:
            for i in range(46): a, y = R.uniform(0, 6.28), R.uniform(.25, H - .1); r = .20 + .10 * y / H; blade(m, (math.cos(a) * r, y, math.sin(a) * r), (math.cos(a) * .4, -.9, math.sin(a) * .4), .42, .13, tint('#94785a', R.uniform(.75, 1.15)), 0)
        crown(0, H, 0, 1.25)
        for i in range(1, heads): a = 2.6 * i; x, z = math.cos(a) * .7, math.sin(a) * .7; m.rod((0, H * .5, 0), (x, H * .74, z), .13, .12, n, '#7b6448'); crown(x, H * .74, z, .95)
        return m
    return f
for _k in range(3): thing(f'aalwyn{_k}', 420, .7)(aloe(_k))


def sugarbush(k):
    def f(far):      # a sugarbush in flower: grey-green, each bloom a goblet of pink bracts about a pale heart, a third over life
        m = M(110 + k); R = np.random.default_rng(110 + k); s = (1., .78, 1.25)[k]; pink = (('#d8708a', '#c9506e'), ('#e8b98a', '#d98f7a'), ('#cf5f7c', '#e08aa0'))[k]
        C = ('#8a9a76', '#97a684', '#7e8f70')
        for q, (x, z, r) in enumerate(((0, 0, .80), (.62, .2, .58), (-.55, .28, .60))):      # stiff grey-green leaves that all stand up and out, stems between them
            oval(m, (x * s, .66 * s * r, z * s), (r * s * .50, 0, 0), (0, r * s * .60, 0), (0, 0, r * s * .50), tint(C[k], .62 if not far else .95), N(far, 8, 6), N(far, 5, 4)); n = N(far, 62, 12) if q == 0 else N(far, 36, 8)
            for i in range(n): a, u = i * 2.39996 + q, (i + .5) / n; e = math.acos(1 - 1.42 * u); d = np.array([math.sin(e) * math.cos(a), max(-.42, math.cos(e)), math.sin(e) * math.sin(a)]); b = np.array([x * s, .66 * s * r, z * s]) + d * [r * s * .46, r * s * .58, r * s * .46]; blade(m, b, d + [0, .75, 0], R.uniform(.38, .52) * s * (1 if not far else 1.5), (.085 if not far else .24) * s, tint(C[(i + k) % 3], R.uniform(.82, 1.14)), .10)
        for i in range(N(far, 17, 8)):
            a, t = i * 2.39996, (i + .5) / N(far, 17, 8); e = math.acos(1 - .95 * t); d = np.array([math.sin(e) * math.cos(a), math.cos(e), math.sin(e) * math.sin(a)]); c = np.array([0, .72 * s, .1]) + d * [1.0 * s, .72 * s, .84 * s]; u = d * .6 + [0, .55, 0]; u /= np.linalg.norm(u); g = .135 if not far else .20
            m.lathe(*(c - u * g * .4), [(g * .26, 0, '#8d9a70'), (g * .72, g * .55, pink[1]), (g * .86, g * 1.25, pink[0]), (g * .62, g * 1.65, '#f6dfe0')], N(far, 8, 5), pink[0], axis=u); (not far) and oval(m, c + u * g * .95, (g * .55, 0, 0), u * g * .5, np.cross((1, 0, 0), u) * g * .55, '#f2e4d2', 7, 4)
        return m
    return f
for _k in range(3): thing(f'suikerbos{_k}', 420, .8)(sugarbush(_k))


@thing('riet', 200, .7)
def reeds(far):      # reeds at the water, 2.6 m, with pale plumes
    m = M(120); R = np.random.default_rng(120)
    for i in range(N(far, 58, 18)): a, r = R.uniform(0, 6.28), 1.15 * math.sqrt(R.random()); x, z = r * math.cos(a) * 1.4, r * math.sin(a); h = R.uniform(1.5, 2.7); q = R.uniform(-.25, .25, 2); w = .05 if not far else .12; c = tint(('#8a9458', '#a09a5e', '#76854c')[i % 3], R.uniform(.85, 1.12)); m.quad((x - w, -.2, z), (x + w, -.2, z), (x + q[0] + w * .3, h, z + q[1]), (x + q[0] - w * .3, h, z + q[1]), c, both=True); (i % 4 == 0) and oval(m, (x + q[0], h + .12, z + q[1]), (.06, 0, 0), (q[0] * .3, .24, 0), (0, 0, .06), '#d3c39c', 5, 3)
    return m


def boulder(k):
    def f(far):
        from scipy.spatial import ConvexHull
        m = M(130 + k); R = np.random.default_rng(130 + k); n = N(far, 24, 12); v = R.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v = v * R.uniform(.84, 1.08, n)[:, None] * ((1.25, .80, .95), (1.0, .95, .85), (1.5, .64, 1.0))[k] + (0, .25, 0); h = ConvexHull(v); C = ('#7f6250', '#8a6c59', '#776556')[k]
        for q, e in zip(h.simplices, h.equations): p = v[q]; o = e[:3]; p = p if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), o) > 0 else p[::-1]; m.add(list(p), [tuple(o)] * 3, rgb(C) * (.84 + .24 * max(0, o[1])) * R.uniform(.92, 1.08), [0, 1, 2])
        return m
    return f
for _k in range(3): thing(f'rots{_k}', 380, .7)(boulder(_k))


# ---------------------------------------------------------------------------------------------------------------- the living
@thing('rooster', 260, 0)
def rooster(far):      # a cattle grid where the tar ends: steel bars over a pit from edge to edge, white posts and a short wing of rails at each side
    m = M(141); m.box(0, 0, 0, 7.6, .012, 2.5, '#17181a')
    for k in range(N(far, 9, 5)): m.box(0, .012, -1.1 + 2.2 * k / (N(far, 9, 5) - 1), 7.6, .022, .13, '#8b8e90')
    for s in (-1, 1): m.box(s * 3.9, -.1, 0, .24, .16, 2.9, '#b7b2a6'); [m.rod((s * 4.3, -.3, z), (s * 4.3, 1.35, z), .10, .09, 8, '#f4f1e8') for z in (-1.3, 1.3)]; [m.rod((s * 4.3, h, -1.3), (s * 4.3, h, 1.3), .035, .035, 6, '#b9b2a4') for h in (.5, 1.0)]; [m.box(s * (4.4 + .8 * i), -.3, 1.3, .11, 1.5, .11, '#8a6f50') for i in range(1, 6)]; [m.box(s * 6.4, h, 1.3, 4.1, .11, .05, '#9a8060') for h in (.35, .68, 1.0)]
    return m


@thing('luiperd', 420, .5)
def ledge(far):      # a leopard that lies on a ledge of red rock (outcrop_kit's klipl, set at the same spot by climb.py) and watches the road; larger than life
    from swartberg.outcrop_kit import SHAPES, mesh
    m = M(140); V = mesh(SHAPES['klipl'], .34)[0]; top = min(float(V[(np.abs(V[:, 0] - .2 * q) < .9) & (np.abs(V[:, 2]) < .4), 1].max()) for q in (-1, 1)); cat(m, .1 + .55 * math.sin(math.radians(48)), top - .10, .55 * math.cos(math.radians(48)), math.radians(48), 3.0, far); return m


def cat(m, x, y, z, yaw, k, far):
    """a leopard at rest: forelegs stretched out before it, haunches folded, head up, the tail laid round; flat rosettes on back, flanks, haunches and neck"""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: np.array((x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k)); D = lambda a, b, d: np.array((a * c + d * s, b, -a * s + d * c)) * k; n = N(far, 12, 7); C, B, L, K, F = '#c9924e', '#b9803f', '#ecdcba', '#2a1c12', '#6b4322'
    o = lambda p, u, v, q, col, sg_=n, rg=N(far, 8, 5): oval(m, w(*p), D(*u), D(*v), D(*q), col, sg_, rg); rod = lambda a, b, r0, r1, col=C: m.rod(w(*a), w(*b), r0 * k, r1 * k, N(far, 9, 6), col)
    o((0, .19, 0), (.165, 0, 0), (0, .165, 0), (0, 0, .56), C); o((0, .11, -.02), (.155, 0, 0), (0, .11, 0), (0, 0, .50), L); o((0, .23, -.36), (.165, 0, 0), (0, .165, 0), (0, .05, .19), C); o((0, .18, -.49), (.11, 0, 0), (0, .14, 0), (0, 0, .09), L)
    o((0, .36, -.52), (.105, 0, 0), (0, .15, -.09), (0, .06, .10), C); o((0, .50, -.63), (.108, 0, 0), (0, .10, 0), (0, 0, .125), C); o((0, .465, -.735), (.062, 0, 0), (0, .046, 0), (0, 0, .070), L); o((0, .492, -.79), (.024, 0, 0), (0, .017, 0), (0, 0, .018), K, 6, 4)
    for q in (-1, 1):
        o((q * .072, .585, -.60), (.034, 0, 0), (q * .012, .042, 0), (0, 0, .018), B, 7, 5); o((q * .050, .527, -.735), (.017, 0, 0), (0, .014, 0), (0, 0, .012), K, 6, 4); o((q * .036, .435, -.72), (.03, 0, 0), (0, .02, 0), (0, 0, .045), L, 6, 4)
        o((q * .145, .15, .34), (.085, 0, 0), (0, .155, 0), (0, 0, .20), C); o((q * .19, .045, .16), (.05, 0, 0), (0, .042, 0), (0, 0, .15), C); o((q * .195, .035, .02), (.045, 0, 0), (0, .032, 0), (0, 0, .06), L, 7, 5)
        rod((q * .115, .15, -.40), (q * .12, .055, -.66), .062, .048); rod((q * .12, .055, -.66), (q * .12, .04, -.90), .048, .040); o((q * .12, .037, -.93), (.047, 0, 0), (0, .034, 0), (0, 0, .062), L, 7, 5)
    T = [(0, .12, .54), (.14, .05, .72), (.33, .035, .72), (.46, .05, .56), (.50, .10, .42)]; [rod(a, b, .040 - .004 * i, .036 - .004 * i, (C, C, B, K)[i]) for i, (a, b) in enumerate(zip(T, T[1:]))]
    if far: return
    R = np.random.default_rng(9)
    def spots(p, ax, cnt, size, lo=-.2):      # flat marks on an ellipsoid (middle, three half axes), its upper part
        p, ax = np.array(p, float), np.array(ax, float)
        for i in range(cnt):
            u = (i + .5) / cnt; h = 1 - u * (1 - lo); a = i * 2.39996 + R.uniform(-.2, .2); d = np.array((math.sqrt(max(0, 1 - h * h)) * math.cos(a), h, math.sqrt(max(0, 1 - h * h)) * math.sin(a))); g = d / ax; g /= np.linalg.norm(g); e = np.cross(g, (0, 0, 1)); e = e / np.linalg.norm(e) if np.linalg.norm(e) > .1 else np.array((1., 0, 0)); f = np.cross(g, e); r = size * R.uniform(.8, 1.2); q = p + d * ax + g * .002
            oval(m, w(*q), D(*(e * r)), D(*(g * .006)), D(*(f * r * 1.15)), K, 7, 4); r > size * .85 and oval(m, w(*(q + g * .0035)), D(*(e * r * .5)), D(*(g * .006)), D(*(f * r * .55)), F, 6, 4)
    spots((0, .19, 0), (.165, .165, .56), 78, .023); spots((0, .23, -.36), (.165, .165, .19), 26, .020); spots((0, .50, -.63), (.108, .10, .125), 26, .009, .1); spots((0, .37, -.52), (.108, .15, .11), 20, .014)
    for q in (-1, 1): spots((q * .145, .15, .34), (.085, .155, .20), 30, .021, -.5)


def baboon(m, x, y, z, yaw, k, far, sit=True, baby=False):
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: np.array((x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k)); D = lambda a, b, d: np.array((a * c + d * s, b, -a * s + d * c)) * k; n = N(far, 9, 6); C, C2, F = '#84704f', '#6b5940', '#46382f'; o = lambda p, u, v, q, col: oval(m, w(*p), D(*u), D(*v), D(*q), col, n, N(far, 6, 4)); rod = lambda a, b, r, col=C: m.rod(w(*a), w(*b), r * k, r * .8 * k, n, col)
    if sit:
        o((0, .34, .06), (.20, 0, 0), (0, .34, -.05), (0, .05, .20), C); o((0, .60, -.02), (.22, 0, 0), (0, .20, 0), (0, 0, .18), C2); o((0, .84, -.12), (.105, 0, 0), (0, .115, 0), (0, 0, .12), C2); o((0, .79, -.27), (.050, 0, 0), (0, .046, .01), (0, -.03, .15), F); [(rod((q * .17, .62, -.08), (q * .19, .34, -.24), .055), rod((q * .19, .34, -.24), (q * .13, .06, -.30), .045, F), o((q * .17, .12, -.12), (.075, 0, 0), (0, .10, 0), (0, 0, .19), C)) for q in (-1, 1)]; rod((0, .12, .24), (.10, .02, .62), .03)
        o((0, .70, -.05), (.17, 0, 0), (0, .21, -.05), (0, .05, .15), C); o((0, .44, -.09), (.13, 0, 0), (0, .25, -.02), (0, .02, .13), '#a08c68'); [(blade(m, w(math.sin(i * 2.4) * .17, .80 - .011 * i, -.04 + math.cos(i * 2.4) * .15), D(math.sin(i * 2.4) * .5, -1, math.cos(i * 2.4) * .5), .17 * k, .035 * k, tint(C if i % 3 else C2, .85 + .012 * (i % 20)), .1)) for i in range(0 if far else 40)]; [(o((q * .15, .15, .12), (.12, 0, 0), (0, .15, 0), (0, 0, .17), C2), o((q * .10, .885, -.10), (.022, 0, 0), (0, .034, 0), (0, 0, .026), F)) for q in (-1, 1)]; o((0, .885, -.215), (.075, 0, 0), (0, .022, 0), (0, 0, .03), F); o((0, .13, .27), (.075, 0, 0), (0, .05, 0), (0, 0, .03), '#8a5a4e')      # (the mane, the haunches, ears, brow)
    else:
        o((0, .56, .05), (.16, 0, 0), (0, .17, 0), (0, 0, .36), C); o((0, .66, -.26), (.19, 0, 0), (0, .20, 0), (0, 0, .19), C2); o((0, .74, -.48), (.10, 0, 0), (0, .11, 0), (0, 0, .12), C2); o((0, .68, -.63), (.052, 0, 0), (0, .05, 0), (0, 0, .12), F); [(rod((q * .10, .52, -.24), (q * .11, 0, -.28), .05), rod((q * .10, .52, .28), (q * .11, 0, .30), .055)) for q in (-1, 1)]; o((0, .70, -.34), (.15, 0, 0), (0, .16, 0), (0, 0, .17), C); [o((q * .095, .79, -.45), (.02, 0, 0), (0, .032, 0), (0, 0, .024), F) for q in (-1, 1)]; o((0, .785, -.57), (.07, 0, 0), (0, .02, 0), (0, 0, .03), F); rod((0, .64, .38), (0, .84, .54), .028); rod((0, .84, .54), (0, .42, .74), .024)
    if baby: o((0, .82 if not sit else .42, .02 if not sit else -.26), (.08, 0, 0), (0, .09, 0), (0, 0, .13), F)
for _k, (sit, baby) in enumerate(((True, False), (False, True), (True, True))): thing(f'bobbejaan{_k}', 260, .6)(lambda far, q=(sit, baby), k=_k: (lambda m: (baboon(m, 0, 0, 0, .25, 1.35, far, *q), m)[1])(M(150 + k)))


@thing('piekniek', 220, .6)
def picnic(far): m = M(170); m.box(0, .72, 0, 2.2, .14, 1.0, STONES[2]); [m.box(q * .7, -.2, 0, .5, .95, .7, STONES[1]) for q in (-1, 1)]; [m.box(0, .38, s * .95, 2.2, .12, .4, STONES[2]) for s in (-1, 1)]; [m.box(q * .8, -.2, s * .95, .4, .6, .34, STONES[1]) for q in (-1, 1) for s in (-1, 1)]; m.box(-.4, .86, .1, .5, .22, .34, '#9a7444'); return m      # a stone table and benches, a basket on it


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    f = P('models/swartberg/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps({'format': T['format'], 'note': 'The Swartberg Pass: tools/swartberg/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}, separators=(',', ':'))); pack(f); import gzip; print(len(A), 'things', os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
