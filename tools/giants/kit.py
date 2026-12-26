#!/usr/bin/env python3
"""[giants treatment, 25 Dec 2026] What stands beside the Avenue, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): an old steel truss and a covered bridge of redwood that the road runs through, a general store,
carved bears, routed park signs, lanterns, rail fences, a steam donkey and its logs, canoes on the river bar, a boardwalk; and the small finds: an owl, a banana slug, a bear cub up a tree, a lamp in a hollow. Lettering is plain place names; no real firm's.
A model's front is −z; y up; metres.      python3 tools/giants/kit.py [-v]      → models/giants/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, tint
from hellsgate.kit import person, hull
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
RED, RED2, RED3, BROWN, DARK, CREAM, STEEL, STEEL2, RUST, SHAKE, SHAKE2, MOSS, BLACK, WARM = '#8a4a30', '#a05c3c', '#6e3a26', '#4e3222', '#2a1c14', '#efe2c0', '#5f7468', '#4d6056', '#7d4a30', '#6b5846', '#584839', '#5d7033', '#1c1a18', '#ffcf86'
N = lambda far, a, b: b if far else a


def thing(name, reach=160, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def beam(m, a, b, w, h, col):
    """a bar from a to b, w wide, h deep"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; x = np.cross(d, (0, 1, 0)); x = np.array((1., 0, 0)) if np.linalg.norm(x) < .05 else x / np.linalg.norm(x); y = np.cross(x, d); q = [a + x * i * w / 2 + y * j * h / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; r = [p + d * L for p in q]
    for i in range(4): j = (i + 1) % 4; m.quad(q[j], q[i], r[i], r[j], col)
    m.quad(q[0], q[1], q[2], q[3], col); m.quad(r[3], r[2], r[1], r[0], col)


def limb(m, a, b, r0, r1, seg, col): m.rod(a, b, r0, r1, seg, col); m.ball(*a, r0 * .99, col, seg); m.ball(*b, r1 * .99, col, seg)      # a rod with round ends


def both(m, t, x, y, z, h, col, most):
    """the same words on the back of a board"""
    write(m, t, x, y, z, h, col, most=most); b = M(2); write(b, t, x, y, z, h, col, most=most); m.add([(-v[0], v[1], -v[2]) for v in b.V], [(-v[0], v[1], -v[2]) for v in b.N], np.array(b.C), b.I)


# ---------------------------------------------------------------------------------------------------------------- bridges (z along the road, y 0 the road's own height)
@thing('truss', 1400, 0)
def truss(far):      # one span of an old riveted through truss, 48 m: curved top chords, crossed bars, a latticed portal at each end, planks for a walk; painted green once, rust in its joints
    m = M(1); L, X, n = 48., 5.0, 8; dz = L / n; top = lambda i: 5.9 + 2.5 * math.sin(math.pi * i / n); R = np.random.default_rng(4)
    for q in (-1, 1):
        for i in range(n):
            z0, z1 = -L / 2 + i * dz, -L / 2 + (i + 1) * dz; m.box(q * X, -.75, (z0 + z1) / 2, .44, .5, dz, STEEL2)
            a, b = (0 if i == 0 else top(i)), (0 if i == n - 1 else top(i + 1)); beam(m, (q * X, a if a else -.4, z0), (q * X, b if b else -.4, z1), .42, .40, STEEL)
            if 0 < i < n: beam(m, (q * X, -.4, z0), (q * X, top(i), z0), .26, .30, STEEL)
            if 0 < i < n - 1:
                up = i < n / 2; beam(m, (q * X, top(i) if up else -.4, z0), (q * X, -.4 if up else top(i + 1), z1), .16, .14, STEEL2)
                if i in (3, 4) and not far: beam(m, (q * X, -.4 if up else top(i), z0), (q * X, top(i + 1) if up else -.4, z1), .12, .10, STEEL2)
            if not far:
                for y in ((-.4, top(i)) if i else (-.4,)): m.box(q * X, y - .42, z0, .50, .84, .78, tint(STEEL, .9)); m.box(q * (X - .27), y - .28, z0, .03, .5, .5, RUST)
        for y in (.55, 1.05): m.box(q * (X - .42), y, 0, .07, .10, L, STEEL)
        [m.box(q * (X - .42), -.3, -L / 2 + 1.5 + k * 3, .08, 1.4, .08, STEEL) for k in range(N(far, 16, 0))]
    for i in range(1, n):      # bars overhead, the first and last with a lattice
        z = -L / 2 + i * dz; m.box(0, top(i) - .1, z, 2 * X, .30, .30, STEEL)
        if i < n - 1 and not far: beam(m, (-X, top(i), z), (X, top(i + 1), z + dz), .10, .08, STEEL2); beam(m, (X, top(i), z), (-X, top(i + 1), z + dz), .10, .08, STEEL2)
        if i in (1, n - 1): m.box(0, top(i) - 1.25, z, 2 * X, .2, .2, STEEL); [beam(m, (-X + k * 1.25, top(i) - 1.15, z), (-X + (k + 1) * 1.25, top(i), z), .08, .08, STEEL2) for k in range(N(far, 8, 4))]; [beam(m, (-X + k * 1.25, top(i), z), (-X + (k + 1) * 1.25, top(i) - 1.15, z), .08, .08, STEEL2) for k in range(N(far, 8, 4))]
    for k in range(N(far, 17, 5)): m.box(0, -.95, -L / 2 + (k + .5) * L / N(far, 17, 5), 2 * X, .5, .26, STEEL2)
    m.box(0, top(1) - .98, -L / 2 + dz - .22, 3.4, .74, .06, CREAM); (not far) and write(m, 'EEL RIVER 1911', 0, top(1) - .84, -L / 2 + dz - .27, .40, BLACK, most=3.2); return m


@thing('covered', 1200, 0)
def covered(far):      # a covered bridge of redwood, 50 m: boarded sides with a long window under the eaves, a shake roof, the timbers of its trusses inside, light through the gaps between the boards
    m = M(2); L, X, H = 50., 4.7, 5.5; R = np.random.default_rng(7); n = N(far, 100, 14); bw = L / n
    for q in (-1, 1):
        for k in range(n):
            z = -L / 2 + (k + .5) * bw; c = tint((RED, RED2, RED3, '#7d5240')[int(R.integers(0, 4))], R.uniform(.88, 1.08)); g = .035 if not far else 0
            for y0, h in ((-1.0, 3.7), (4.0, 1.5)): m.quad((q * X, y0, z - bw / 2 + g), (q * X, y0, z + bw / 2 - g), (q * X, y0 + h, z + bw / 2 - g), (q * X, y0 + h, z - bw / 2 + g), c, both=True)
        m.box(q * X, 2.62, 0, .22, .16, L, BROWN); m.box(q * X, 3.92, 0, .22, .16, L, BROWN)
        for k in range(N(far, 13, 5)): z = -L / 2 + .3 + k * (L - .6) / N(far, 12, 4); m.box(q * (X - .2), -.5, z, .26, H + .5, .26, BROWN)
        for k in range(N(far, 12, 0)): z = -L / 2 + .3 + k * (L - .6) / 12; beam(m, (q * (X - .2), .1, z), (q * (X - .2), H - .4, z + 4.1), .14, .20, BROWN); beam(m, (q * (X - .22), H - .4, z), (q * (X - .22), .1, z + 4.1), .14, .20, tint(BROWN, 1.15))
        # the roof's two sides in courses of split shakes
        c = N(far, 9, 2)
        for i in range(c):
            a, b = i / c, (i + 1) / c; x0, x1 = q * (X + .75) * (1 - a), q * (X + .75) * (1 - b) ; y0, y1 = H - .35 + 2.9 * a + .06, H - .35 + 2.9 * b
            for k in range(N(far, 26, 3)): w = L / N(far, 26, 3) + (1.2 / N(far, 26, 3)); z = -L / 2 - .6 + (k + .5) * w; t = tint((SHAKE, SHAKE2)[(i + k) % 2], R.uniform(.88, 1.12)); t = MOSS if R.random() < .10 and i < 5 else t; m.quad((x0, y0, z - w / 2), (x0, y0, z + w / 2), (x1, y1, z + w / 2), (x1, y1, z - w / 2), t, both=True)
    for k in range(N(far, 13, 3)): z = -L / 2 + .3 + k * (L - .6) / N(far, 12, 2); m.box(0, H - .45, z, 2 * X, .28, .26, BROWN)
    for e in (-1, 1):      # its gables, an arch cut in the boards
        z = e * (L / 2 + .02); m.quad((-X, H - .4, z), (X, H - .4, z), (.02, H + 2.45, z), (-.02, H + 2.45, z), RED, both=True); [m.quad((q * X, -.3, z), (q * (X - .72), -.3, z), (q * (X - .72), H - .4, z), (q * X, H - .4, z), RED2, both=True) for q in (-1, 1)]
        [m.quad((q * (X - .72), 3.7, z), (q * (X - 2.3), H - .4, z), (q * (X - .72), H - .4, z), (q * (X - .72), H - .4, z), RED2, both=True) for q in (-1, 1)]; [beam(m, (q * (X + .8), H - .38, z + e * .5), (0, H + 2.62, z + e * .5), .12, .26, CREAM) for q in (-1, 1)]; m.box(0, H + .05, z + e * .06, 4.2, .9, .08, BROWN)
    if not far: both(m, 'SOUTH FORK', 0, H + .26, -(L / 2 + .15), .48, CREAM, 3.9)
    m.box(0, -1.35, 0, 2 * X - .2, .55, L, BROWN); return m


@thing('pier', 700, 0)
def pier(far): m = M(3); m.box(0, -13, 0, 11.2, 12, 2.0, '#8f8b80'); m.box(0, -1.1, 0, 12, .5, 2.6, '#9b968a'); m.box(0, -13, 0, 12.4, 4.2, 3.2, '#7d7a70'); [m.lathe(q * 5.6, -13, 0, [(1.0, 0), (1.0, 11.9)], N(far, 14, 6), '#8f8b80') for q in (-1, 1)]; return m


# ---------------------------------------------------------------------------------------------------------------- the town
def bearat(m, x, z, k, far, y=0., col='#6b4028', arm=1, yaw=0.):
    """a bear carved with a chain saw, k times 1.7 m: rough facets, a pale snout, one paw up"""
    n = N(far, 12, 6); c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); d2 = tint(col, .78); li = tint(col, 1.35)
    m.ball(*w(0, .62, 0), .43 * k, col, n, sy=1.22); m.ball(*w(0, 1.02, -.02), .34 * k, col, n, sy=1.1); m.ball(*w(0, .66, -.17), .31 * k, li, n, sy=1.15); m.ball(*w(0, 1.46, -.04), .25 * k, col, n); m.ball(*w(0, 1.40, -.24), .115 * k, li, n); m.ball(*w(0, 1.44, -.345), .042 * k, BLACK, 6)
    for q in (-1, 1): m.ball(*w(q * .19, 1.67, .0), .085 * k, d2, 8); m.ball(*w(q * .095, 1.53, -.235), .026 * k, BLACK, 6, gloss=.6); m.ball(*w(q * .24, .18, -.14), .19 * k, d2, n, sy=.85); m.ball(*w(q * .25, .13, -.31), .10 * k, li, 8)
    limb(m, w(-.33, 1.12, -.02), w(-.44, .66, -.18), .125 * k, .10 * k, n, d2); (limb(m, w(.33, 1.14, -.02), w(.60, 1.62, -.10), .12 * k, .10 * k, n, d2), m.ball(*w(.62, 1.68, -.11), .125 * k, d2, 8)) if arm else limb(m, w(.33, 1.12, -.02), w(.44, .66, -.18), .125 * k, .10 * k, n, d2)


@thing('bear', 170)
def bear(far): m = M(4); m.lathe(0, 0, 0, [(.56, 0), (.52, .42), (.50, .45), (.01, .46)], N(far, 16, 7), RED2); bearat(m, 0, 0, 1.05, far, .42); return m
@thing('bears', 190)
def bears(far): m = M(5); m.lathe(0, 0, 0, [(1.0, 0), (.94, .34), (.01, .36)], N(far, 18, 7), RED2); bearat(m, -.42, .1, .95, far, .33, '#7a4a2e', 0, .25); bearat(m, .48, .05, .72, far, .33, '#8f5a38', 1, -.3); bearat(m, .1, -.55, .42, far, .33, '#a06a44', 0); return m


@thing('townbear', 420)
def townbear(far):      # the town's welcome: a bear five metres tall, carved from one log, holding the name board
    m = M(6); m.lathe(0, -.3, 0, [(1.9, 0), (1.75, 1.0), (.01, 1.02)], N(far, 26, 9), RED3); bearat(m, 0, 0, 2.65, far, .65, '#74452b', 0); m.box(0, 1.55, -1.42, 5.6, 1.45, .16, BROWN); [m.box(0, y, -1.45, 5.75, .12, .24, RED2) for y in (1.50, 2.95)]; [m.ball(q * 2.3, 2.95, -1.42, .30, '#5a3521', 9) for q in (-1, 1)]
    if not far: write(m, 'WEOTT', 0, 2.17, -1.52, .66, CREAM, most=4.6); write(m, 'POPULATION 288', 0, 1.74, -1.52, .24, CREAM, most=4.4)
    return m


@thing('store', 620, .3)
def store(far):      # the general store: a tall false front, its name across it, a deep porch with barrels, a bench and a bear, warm light behind the glass
    m = M(7); W, D, H = 15., 13., 4.6; R = np.random.default_rng(9)
    m.box(0, -.6, D / 2, W, H + .6, D, RED2); [m.quad((q * (W / 2 + .3), H, D + .2), (q * (W / 2 + .3), H, .1), (0, H + 3.0, .1), (0, H + 3.0, D + .2), SHAKE, both=True) for q in (-1, 1)]; m.quad((-W / 2, H, D), (W / 2, H, D), (0, H + 2.9, D), (0, H + 2.9, D), RED2, both=True)
    n = N(far, 50, 1)
    for k in range(n): x = -W / 2 + (k + .5) * W / n; m.box(x, 0, -.04, W / n - (.03 if n > 1 else 0), 7.0 + (1.0 if abs(x) < 4.4 else 0), .1, tint(RED, R.uniform(.9, 1.1)))
    m.box(0, 6.95, -.14, W + .3, .18, .34, CREAM); m.box(0, 7.98, -.14, 9.2, .20, .36, CREAM); m.box(0, 4.75, -.16, 12.4, 1.65, .08, '#3f5a44'); [m.box(0, y, -.18, 12.7, .10, .12, CREAM) for y in (4.68, 6.38)]
    if not far: write(m, 'GENERAL STORE', 0, 5.22, -.24, .92, CREAM, most=11.6); write(m, 'FEED · TACKLE · PIE', 0, 7.30, -.13, .36, CREAM, most=8)
    m.box(0, -.2, -1.6, W + .4, .5, 3.2, BROWN); [m.box(x, .3, -3.05, .2, 3.1, .2, CREAM) for x in np.linspace(-W / 2 + .2, W / 2 - .2, N(far, 7, 3))]; m.quad((-W / 2 - .4, 3.25, -3.45), (W / 2 + .4, 3.25, -3.45), (W / 2 + .4, 4.25, 0), (-W / 2 - .4, 4.25, 0), SHAKE, both=True); m.box(0, 3.18, -3.35, W + .8, .2, .12, CREAM)
    for x0, x1 in ((-6.9, -1.5), (1.5, 6.9)):
        m.box((x0 + x1) / 2, 1.0, -.12, x1 - x0 + .24, 2.0, .08, CREAM); m.quad((x0, 1.1, -.18), (x1, 1.1, -.18), (x1, 2.9, -.18), (x0, 2.9, -.18), WARM, .55); [m.box(x0 + (x1 - x0) * i / 4, 1.1, -.2, .07, 1.8, .05, CREAM) for i in range(1, 4)]
        if not far:
            for i in range(9): m.box(x0 + .35 + i * .58, 1.1, -.19, .34, .35 + .5 * R.random(), .03, ('#7a3b2a', '#3f5a44', '#b0843a', '#4a5f78')[i % 4])
    m.box(0, .3, -.12, 1.7, 2.55, .08, CREAM); m.box(0, .3, -.17, 1.4, 2.4, .06, '#3f5a44'); m.quad((-.5, 1.3, -.21), (.5, 1.3, -.21), (.5, 2.45, -.21), (-.5, 2.45, -.21), WARM, .55)
    if not far:
        for x, c in ((-6.4, 0), (-5.6, 1), (5.9, 0)): m.lathe(x, .3, -2.4, [(.30, 0), (.37, .45), (.30, .9), (.01, .9)], 14, (RED3, SHAKE)[c]); [m.lathe(x, .3 + y, -2.4, [(.375, 0), (.375, .05)], 14, BLACK) for y in (.18, .66)]
        m.box(3.4, .7, -2.2, 2.4, .08, .5, RED2); m.box(3.4, 1.0, -1.95, 2.4, .5, .06, RED2); [m.box(3.4 + q, .3, -2.2, .1, .4, .45, BROWN) for q in (-1, 1)]; bearat(m, -3.3, -2.3, .92, far, .3, '#7a4a2e'); person(m, far, 3.0, .3, -1.2, .2, '#b04a3a', '#3b4a63', '#8d7a54', 1); person(m, far, 1.4, .3, -2.4, -.5, '#d8b04a', '#4a4a4a', '#5a4632', 0)
        [m.ball(x, 2.95, -2.6, .13, WARM, 8, glow=1) for x in (-5, 0, 5)]
    return m


@thing('logdeck', 420, .4)
def logdeck(far):      # a deck of great logs waiting for the saw, 14 m long
    m = M(8); r = [(-3.4, .0, 1.0), (-1.2, 0, 1.15), (1.15, 0, 1.0), (3.2, 0, .95), (-2.3, 1.75, .95), (0, 1.85, 1.05), (2.2, 1.7, .9), (-1.1, 3.4, .85), (1.1, 3.4, .9)]
    for i, (x, y, k) in enumerate(r):
        n = N(far, 20, 9); c = ('#5d4031', '#6b4a38', '#523729')[i % 3]; o = (i * 37 % 11 - 5) * .12; m.lathe(x, y + k, -7 + o, [(k, 0), (k * .93, 14)], n, c, axis=(0, 0, 1))
        for z, s in ((-7 + o - .01, 1), (7 + o + .01, .93)):
            for j, (a, col) in enumerate(((1, '#a5694a'), (.72, '#b87a56'), (.42, '#a5694a'), (.18, '#8a5238'))[:N(far, 4, 1)]): d = -1 if z < 0 else 1; p = [(x + math.cos(t) * k * s * a * .97, y + k + math.sin(t) * k * s * a * .97, z + d * .012 * j) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; m.add(p + [(x, y + k, z + d * .012 * j)], [(0, 0, d)] * (n + 1), rgb(col), [v for t in range(n) for v in ((n, (t + 1) % n, t) if d < 0 else (n, t, (t + 1) % n))])
    return m


@thing('donkey', 360, .5)
def donkey(far):      # a steam donkey on its sledge of logs, left where the last great tree was hauled out; rust and moss
    m = M(9); n = N(far, 18, 8); [limb(m, (q * 1.15, .35, -4.2), (q * 1.15, .35, 4.2), .40, .40, n, '#5a4334') for q in (-1, 1)]; [m.box(0, .62, z, 2.9, .22, .4, '#4e3a2c') for z in (-3, -1, 1, 3)]
    m.lathe(0, .8, 1.9, [(.95, 0), (.98, .1), (.98, 2.6), (.80, 2.9), (.30, 3.1), (.26, 5.0), (.40, 5.1), (.40, 5.3), (.28, 5.3)], n, '#4c3226'); [m.lathe(0, .8 + y, 1.9, [(1.02, 0), (1.02, .09)], n, '#33211a') for y in (.4, 1.2, 2.0)]; m.box(0, 1.1, .96, .7, .6, .12, BLACK)
    for z, r in ((-1.0, .52), (-2.5, .42)): m.lathe(-1.0, 1.45, z, [(r * 1.55, 0), (r * 1.55, .1), (r, .12), (r, 1.88), (r * 1.55, 1.9), (r * 1.55, 2.0)], n, '#43301f', axis=(1, 0, 0)); m.lathe(-.86, 1.45, z, [(r * 1.18, 0), (r * 1.18, 1.7)], n, '#4a463c', axis=(1, 0, 0))
    m.lathe(1.25, 1.55, -1.0, [(.95, 0), (.95, .14)], n, '#33211a', axis=(1, 0, 0)); m.box(.5, 1.0, .1, .4, .4, 1.5, '#43301f'); m.rod((.5, 1.4, .6), (1.3, 1.9, -1.0), .06, .06, 6, '#8d8a80'); [m.ball(x, y, z, r, MOSS, 7, sy=.4) for x, y, z, r in ((.4, 3.62, 2.2, .5), (-1.1, .72, -3.6, .4), (1.1, .72, 3.2, .5), (-.6, .84, 0, .4))]; return m


@thing('loco', 420, .4)
def loco(far):      # the mill's little engine, asleep on forty yards of its old line with one car of logs: black once, rust and moss now, its bell and rods still bright; 21 m, its nose to +x
    m = M(31); n = N(far, 18, 9); X = (1, 0, 0); R = np.random.default_rng(4); BODY, RST, BR = '#33302e', '#4c3226', '#b08a3e'
    [m.box(x, -.12, 0, .24, .20, 2.5, tint('#4e3a2c', R.uniform(.8, 1.15))) for x in np.arange(-10.6, 10.7, N(far, .72, 2.9))]; [m.box(0, .08, q * .72, 21.4, .14, .08, RST) for q in (-1, 1)]
    wheel = lambda x, r, c: [m.lathe(x, .22 + r, q * .72 - .06, [(r, 0), (r, .12), (r * .82, .13), (.01, .13)] if q > 0 else [(.01, -.01), (r * .82, -.01), (r, 0), (r, .12)], n, c, axis=(0, 0, 1)) for q in (-1, 1)]
    [wheel(x, .58, RST) for x in (2.1, 3.5, 4.9)]; wheel(7.0, .36, RST); [m.lathe(1.4, 2.30, 0, [(1.0, 0), (1.02, .02), (1.02, .1), (.92, .12), (.92, 3.9), (.97, 3.92), (.97, 4.7), (.94, 4.78), (.50, 4.80), (.46, 4.88), (.01, 4.9)], n, BODY, axis=X)]
    [m.lathe(1.4 + x, 2.30, 0, [(.945, 0), (.945, .08)], n, BR, axis=X) for x in (1.2, 2.5, 3.7)]; m.box(4.0, 1.12, 0, 7.0, .30, 1.9, '#33211a'); m.box(7.55, 1.0, 0, .24, .42, 2.3, '#8a2f22')
    m.lathe(5.7, 3.1, 0, [(.26, 0), (.24, .7), (.62, 1.5), (.66, 1.62), (.50, 1.75), (.34, 1.8)], n, BODY); m.lathe(3.9, 3.05, 0, [(.36, 0), (.36, .5), (.22, .68), (.01, .72)], n, BR); m.lathe(2.7, 3.05, 0, [(.40, 0), (.40, .4), (.26, .62), (.01, .66)], n, BODY); m.lathe(4.8, 3.2, 0, [(.20, 0), (.17, .16), (.09, .30), (.01, .32)], n, BR); m.box(6.35, 2.95, 0, .34, .40, .34, BODY); m.lathe(6.52, 3.15, 0, [(.15, 0), (.15, .06)], n, '#e8dcb0', axis=X)
    for q in (-1, 1): m.lathe(6.0, 1.05, q * 1.12, [(.01, 0), (.26, .01), (.26, .95), (.01, .96)], n, '#4a423c', axis=X); m.rod((2.1, .80, q * .92), (6.0, 1.02, q * 1.12), .055, .055, 6, '#a7a297'); m.box(3.5, .78, q * .88, 2.9, .11, .05, '#a7a297')
    for z in (-1.12, 1.12): m.box(.2, 1.25, z, 2.3, 1.25, .08, '#4d2a1f'); [m.box(x, 2.5, z, .16, 1.35, .08, '#4d2a1f') for x in (-.87, .2, 1.27)]
    m.box(1.35, 1.25, 0, .08, 1.0, 2.2, '#4d2a1f'); m.box(.15, 3.85, 0, 3.0, .10, 2.8, '#33211a'); m.box(.15, 3.95, 0, 2.0, .08, 1.7, MOSS); m.box(-1.7, 1.1, 0, 1.6, .9, 2.0, BODY); m.box(-1.7, 2.0, 0, 1.4, .25, 1.8, '#4e3222')
    m.box(-6.4, .95, 0, 7.4, .24, 1.9, '#5a3b28'); [wheel(x, .36, RST) for x in (-9.3, -8.3, -4.5, -3.5)]
    for y, z, r in ((1.95, -.72, .74), (1.95, .76, .72), (3.15, .02, .72)): m.lathe(-10.0, y, z, [(.01, -.01), (r * .55, -.01), (r * .56, 0), (r * .86, .01), (r, .02), (r * .97, 7.1), (r * .84, 7.11), (r * .5, 7.12), (.01, 7.12)], n, '#6b4430', axis=X); m.lathe(-2.89, y, z, [(r * .84, 0), (.01, .02)], n, '#c08a58', axis=X)
    [m.ball(x, y, z, r, MOSS, 7, sy=.35) for x, y, z, r in ((2.4, 3.24, .2, .6), (-6, 3.85, 0, .9), (-8.6, 3.8, .1, .6), (1.8, 1.45, -1.0, .4))]; return m


@thing('loghouse', 380, .4)
def loghouse(far):      # a house in one log: a length of a fallen giant, hollowed, with a door, warm windows, a stove pipe and a shingled porch; 11 m
    m = M(32); n = N(far, 26, 11); X = (1, 0, 0); r = 2.35; R = np.random.default_rng(6); m.lathe(-5.5, r - .15, 0, [(r * .80, .04), (r * .86, 0), (r * 1.04, .02), (r * 1.02, 2.5), (r, 5.5), (r * .97, 8.5), (r * .95, 10.98), (r * .80, 11), (r * .78, 10.96)], n, '#6b4632', axis=X)
    [m.lathe(q, r - .15, 0, [(r * .80, 0), (.01, .01)] if q > 0 else [(.01, -.01), (r * .82, 0)], n, '#b07a4c', axis=X) for q in (-5.46, 5.44)]
    if not far:
        for k in range(34): a = R.uniform(-2.9, 1.2); x0, L = R.uniform(-5.4, 2), R.uniform(2.5, 5); y, z = r - .15 + math.sin(a + math.pi / 2) * r * 1.01, -math.cos(a + math.pi / 2) * r * 1.01; m.rod((x0, y, z), (min(5.4, x0 + L), y, z * .99), .055, .03, 4, tint('#573627', R.uniform(.8, 1.25)))
        [m.ball(R.uniform(-5, 5), 2 * r - .22, R.uniform(-.7, .7), R.uniform(.4, .8), MOSS, 7, sy=.25) for _ in range(9)]
    m.box(0, .02, -r - .55, 4.6, .16, 1.7, RED2); m.box(0, .18, -r * 1.03, 1.05, 2.05, .14, '#3f6a5a'); m.box(0, .18, -r * 1.03 + .03, 1.25, 2.2, .10, CREAM); m.ball(.36, 1.15, -r * 1.03 - .1, .05, '#d8b04a', 6)
    for x in (-3.6, -1.75, 1.75, 3.6): m.box(x, 1.15, -r * 1.03, 1.1, 1.0, .16, CREAM); m.box(x, 1.23, -r * 1.03 - .04, .92, .84, .14, WARM, glow=.55); m.box(x, 1.61, -r * 1.03 - .09, .92, .05, .08, CREAM); m.box(x, 1.23, -r * 1.03 - .09, .05, .84, .08, CREAM)
    for x in (-2.15, 2.15): m.lathe(x, .1, -r - 1.25, [(.10, 0), (.09, 2.55)], 7, RED3)
    m.quad((-2.5, 2.62, -r - 1.55), (2.5, 2.62, -r - 1.55), (2.5, 3.55, -r + .75), (-2.5, 3.55, -r + .75), SHAKE, both=True); m.box(0, 2.5, -r - 1.5, 5.0, .16, .10, RED3); m.lathe(3.2, 4.2, .6, [(.14, 0), (.14, 1.5), (.24, 1.52), (.05, 1.72)], 8, '#3a3634')
    m.box(0, 2.72, -r - 1.62, 3.5, .52, .08, '#5d3a27')
    if not far: write(m, 'ONE-LOG HOUSE', 0, 2.84, -r - 1.67, .27, CREAM, most=3.2)
    return m


# ---------------------------------------------------------------------------------------------------------------- the road's own things
def sign(name, rows, W=3.4, H=1.5):      # a park sign: planks on two redwood posts, cream letters cut in them
    @thing(name, 230, .4)
    def f(far):
        m = M(11); [m.lathe(q * (W / 2 - .1), -.4, .12, [(.17, 0), (.16, H + 1.25), (.01, H + 1.33)], N(far, 10, 5), RED3) for q in (-1, 1)]; k = N(far, 4, 1); [m.box(0, .62 + i * H / k, 0, W, H / k - .015, .13, tint('#5d3a27', (1, 1.08, .95, 1.04)[i])) for i in range(k)]; m.box(0, .62 + H, 0, W + .16, .09, .24, RED2)
        if not far:
            y = .62 + H - .20
            for t, h in rows: y -= h; write(m, t, 0, y, -.075, h, CREAM, most=W - .5); y -= .13
        return m
sign('sg_avenue', (('AVENUE OF THE', .30), ('GIANTS', .46)), 3.8, 1.35); sign('sg_tree', (('DRIVE-THRU TREE', .30), ('CLEARANCE 20 FT', .22)), 3.7, 1.05); sign('sg_river', (('EEL RIVER', .36), ('SOUTH FORK', .22)), 3.2, 1.1); sign('sg_fallen', (('THE FALLEN GIANT', .28), ('340 FT · FELL 1991', .20)), 3.7, 1.05)
sign('sg_burn', (('BURNED GROVE', .30), ('REDWOODS COME BACK', .19)), 3.5, 1.05); sign('sg_elk', (('ELK MEADOW', .34),), 3.0, .8); sign('sg_founders', (('FOUNDERS', .42), ('GROVE', .42)), 3.6, 1.45); sign('sg_last', (('THE LAST GROVE', .32),), 3.6, .8); sign('sg_dyer', (('DYERVILLE', .34), ('EEL RIVER BRIDGE', .21)), 3.5, 1.1); sign('sg_mill', (('OLD LOGGING SHOW', .28),), 3.4, .78)


def shopname(name, text, col):      # a shop's name across its false front (the house set leaves the board empty)
    @thing(name, 200, 0)
    def f(far):
        m = M(5); W = 6.8 if name == "nm_burl" else 5.6; m.box(0, 4.05, 0, W, .92, .07, col); [m.box(0, y, -.02, W + .1, .07, .1, CREAM) for y in (4.02, 4.95)]
        if not far: write(m, text, 0, 4.24, -.05, .54, CREAM, most=W - .4)
        return m
for a, t, c in (('nm_diner', 'DINER', '#7c2f24'), ('nm_burl', 'BURL SHOP', '#38523a'), ('nm_tackle', 'TACKLE', '#2f5262'), ('nm_bakery', 'BAKERY', '#8a5a2a'), ('nm_gifts', 'CARVINGS', '#5a3426')): shopname(a, t, c)


@thing('lantern', 330, .3)
def lantern(far):      # a post of split redwood with an arm, a lantern of iron and warm glass on it
    m = M(12); m.lathe(0, -.4, 0, [(.13, 0), (.11, 3.5), (.01, 3.56)], N(far, 9, 5), RED3); m.box(0, 3.05, -.36, .10, .12, .95, RED3); beam(m, (0, 2.6, -.05), (0, 3.05, -.55), .07, .07, RED3); m.lathe(0, 2.30, -.72, [(.17, 0), (.17, .04)], 8, BLACK); m.lathe(0, 2.34, -.72, [(.13, 0), (.15, .40)], N(far, 8, 6), '#e08a35', glow=.42); m.lathe(0, 2.74, -.72, [(.21, 0), (.06, .17), (.03, .28)], 8, BLACK); [m.rod((math.cos(t) * .155, 2.34, -.72 + math.sin(t) * .155), (math.cos(t) * .165, 2.74, -.72 + math.sin(t) * .165), .013, .013, 4, BLACK) for t in np.linspace(0, 6.283, N(far, 5, 1))[:-1]]; return m


@thing('candle', 200, 0)
def candle(far):      # a lantern on the ground
    m = M(13); m.lathe(0, 0, 0, [(.15, 0), (.15, .05)], 8, BLACK); m.lathe(0, .05, 0, [(.12, 0), (.13, .30)], N(far, 8, 5), '#e08a35', glow=.42); m.lathe(0, .35, 0, [(.17, 0), (.05, .13)], 8, BLACK); return m


@thing('rails', 190, 0)
def rails(far): m = M(14); R = np.random.default_rng(3); [m.rod((-2, y, -.05), (2, y + R.uniform(-.05, .05), .05), .075, .065, N(far, 6, 3), tint('#7d6350', R.uniform(.9, 1.1))) for y in (.42, .92)]; m.lathe(-2, -.4, 0, [(.13, 0), (.12, 1.65), (.01, 1.68)], N(far, 7, 4), '#6b5443'); return m


@thing('boardwalk', 200, 0)
def boardwalk(far): m = M(15); R = np.random.default_rng(5); n = N(far, 16, 1); [m.box(-2 + (k + .5) * 4 / n, .30, 0, 4 / n - (.02 if n > 1 else 0), .07, 1.7, tint(RED2, R.uniform(.85, 1.1))) for k in range(n)]; [m.box(0, .95, q * .82, 4, .07, .10, RED3) for q in (-1, 1)]; [m.box(x, -.2, q * .82, .10, 1.2, .10, RED3) for x in (-1.95, 0) for q in (-1, 1)]; return m


@thing('bench', 120)
def bench(far): m = M(16); m.lathe(-1.1, .45, 0, [(.26, 0), (.26, 2.2)], N(far, 10, 6), RED2, axis=(1, 0, 0)); m.box(0, .60, 0, 2.2, .12, .46, tint(RED2, 1.15)); [m.box(q * .8, -.1, 0, .3, .5, .4, RED3) for q in (-1, 1)]; return m


@thing('slab', 220)
def slab(far):      # a slice of a two-thousand-year-old tree on edge, 3 m across, little flags at the years
    m = M(17); n = N(far, 36, 12); cy = 1.95; m.lathe(0, cy, .18, [(1.55, 0), (1.5, .32)], n, BROWN, axis=(0, 0, -1))
    for j, (a, c) in enumerate(((1.5, '#8a5238'), (1.36, '#b0704c'), (1.1, '#a5643f'), (.86, '#b87a56'), (.6, '#a5643f'), (.34, '#b87a56'), (.12, '#7a4630'))): p = [(math.cos(t) * a, cy + math.sin(t) * a, -.15 - .006 * j) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; m.add(p + [(0, cy, -.15 - .006 * j)], [(0, 0, -1)] * (n + 1), rgb(c), [v for t in range(n) for v in (n, (t + 1) % n, t)])
    if not far: [m.box(math.cos(1.2) * r, cy + math.sin(1.2) * r, -.22, .30, .10, .02, CREAM) for r in (.3, .62, .94, 1.26)]
    [m.box(q * 1.05, -.2, 0, .34, 1.35, .8, RED3) for q in (-1, 1)]; return m


# ---------------------------------------------------------------------------------------------------------------- the river bar
def canoe(name, col):
    @thing(name, 220, .5)
    def f(far):
        m = M(18); k = N(far, 14, 6); s = [(z, .44 * max(0, 1 - abs(z / 2.5) ** 2.4), .03 + .30 * abs(z / 2.5) ** 3) for z in np.linspace(-2.5, 2.5, k)]
        for (z0, w0, u0), (z1, w1, u1) in zip(s, s[1:]):
            for q in (-1, 1): a = [(0, u0, z0), (q * w0 * .8, u0 + .10, z0), (q * w0, u0 + .42, z0)]; b = [(0, u1, z1), (q * w1 * .8, u1 + .10, z1), (q * w1, u1 + .42, z1)]; [m.quad(a[i], b[i], b[i + 1], a[i + 1], col, both=True) for i in range(2)]; beam(m, (q * w0, u0 + .42, z0), (q * w1, u1 + .42, z1), .06, .05, '#c9a26a')
        [m.box(0, .34, z, .74, .04, .2, '#c9a26a') for z in (-1.2, .9)]; return m
canoe('canoe0', '#a8392c'); canoe('canoe1', '#2f6a5a'); canoe('canoe2', '#c8923a')


@thing('tent', 260, .4)
def tent(far): m = M(19); [m.quad((q * 1.6, 0, -1.7), (q * 1.6, 0, 1.7), (0, 1.9, 1.5), (0, 1.9, -1.5), '#d9b878', both=True) for q in (-1, 1)]; m.quad((-1.6, 0, 1.7), (1.6, 0, 1.7), (0, 1.9, 1.5), (0, 1.9, 1.5), '#c9a562', both=True); [m.quad((q * 1.6, 0, -1.7), (q * .35, 0, -1.6), (0, 1.9, -1.5), (0, 1.9, -1.5), '#c9a562', both=True) for q in (-1, 1)]; m.box(0, 0, 0, .06, 2.0, .06, BROWN); return m


@thing('driftwood', 200, .4)
def driftwood(far): m = M(20); R = np.random.default_rng(8); n = N(far, 9, 5); m.rod((-3.4, .25, 0), (2.8, .45, .5), .34, .20, n, '#a89c8a'); m.rod((2.6, .45, .5), (4.0, 1.1, .9), .18, .05, n, '#b5a996'); [m.rod((-3.3, .3, 0), (-3.9 - R.random(), .3 + R.uniform(-.2, 1.2), R.uniform(-1, 1)), .13, .03, 5, '#9a8e7c') for _ in range(7)]; m.rod((.2, .4, .2), (1.4, .9, -1.3), .12, .03, 5, '#b5a996'); return m


def river_rock(name, seed):
    @thing(name, 230, .5)
    def f(far): m = M(21); R = np.random.default_rng(seed); [hull(m, R.uniform(-1.6, 1.6), R.uniform(.05, .3), R.uniform(-1.2, 1.2), *(R.uniform(.35, 1.1) * np.array((1.2, .75, 1))), ('#8f8c84', '#7b7a74', '#a19c90')[i % 3], seed * 10 + i, N(far, 26, 12), .04) for i in range(N(far, 6, 3))]; return m
river_rock('rocks0', 1); river_rock('rocks1', 2)


# ---------------------------------------------------------------------------------------------------------------- the fern canyon
def fernwall(name, seed, dent=0.):
    @thing(name, 260, 0)
    def f(far):      # 8.4 m of a wet wall hung with ferns from its foot to its rim, 9.5 m high; dent: hollowed in the middle, for the fall
        m = M(seed); R = np.random.default_rng(seed); nx, ny = N(far, 15, 6), N(far, 13, 6); W, H = 8.6, 9.6; ph = R.uniform(0, 6, 6); r = np.random.default_rng(3)
        def at(u, v): x = (u - .5) * W; e = min(1, 5 * u, 5 * (1 - u)); y = -1.2 + (H + 1.2) * v; z = 1.9 * v ** 1.5 + e * (.42 * math.sin(x * 1.1 + ph[0] + y * .5) + .30 * math.sin(y * 1.7 + ph[1]) + .22 * math.sin(x * 2.9 + ph[2])) + dent * math.exp(-(x / 2.1) ** 2) * (.5 + .5 * v) + (.9 * max(0, v - .9) * 10); return np.array((x, y + .35 * math.sin(x * .8 + ph[3]) * v * e, z))
        P = [[at(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
        Q = np.array(P).reshape(-1, 3); G = np.array(P); du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); nn = np.cross(dv, du).reshape(-1, 3); nn *= np.sign(-nn[:, 2:3] + 1e-9); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; w = nx + 1
        moss = np.clip(.5 + .5 * np.sin(Q[:, 0] * 1.7 + ph[4] + Q[:, 1] * .8) * np.sin(Q[:, 1] * 1.3 + ph[5]) + R.uniform(-.2, .2, len(Q)), 0, 1)[:, None]; damp = np.clip(.62 + Q[:, 1:2] / 14, 0, 1.15)
        idx = [q for j in range(ny) for i in range(nx) for a in [j * w + i] for q in (a, a + w, a + 1, a + 1, a + w, a + w + 1)]; f0 = np.cross(Q[idx[1]] - Q[idx[0]], Q[idx[2]] - Q[idx[0]]); idx = idx if f0[2] < 0 else [idx[t + k] for t in range(0, len(idx), 3) for k in (0, 2, 1)]; m.add(Q, nn, (np.array(rgb('#3a4a22')) * (1 - moss) + np.array(rgb('#557a28')) * moss) * damp, idx)
        for k in range(N(far, 175, 44)):
            u, v = R.uniform(.02, .98), R.uniform(.06, .99) ** .85; p = at(u, v) - (0, 0, .05)
            if dent and abs(p[0]) < 1.25 and R.random() < .9: continue
            g = np.array(rgb(('#6f9c36', '#588630', '#88b244', '#4a7629')[int(R.integers(0, 4))])) * R.uniform(.85, 1.12); L = R.uniform(.75, 1.45); n = N(far, 6, 4)
            for q in range(n): a = -1.25 + 2.5 * q / (n - 1) + R.uniform(-.15, .15); d = np.array((math.sin(a), .35 * math.cos(a) + .1, -.75)); d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s) + 1e-6; w = L * N(far, .10, .18); A, B, C = p, p + d * L * .5 - (0, .06 * L, 0), p + d * L - (0, .48 * L, 0); m.quad(A - s * w * .4, A + s * w * .4, B + s * w, B - s * w, g * .82, both=True); m.quad(B - s * w, B + s * w, C + s * w * .12, C - s * w * .12, g * 1.1, both=True)
        return m
fernwall('fernwall0', 41); fernwall('fernwall1', 42); fernwall('fernwall2', 43); fernwall('ferngrotto', 44, 2.6)


# ---------------------------------------------------------------------------------------------------------------- the small finds
@thing('owl', 210, .3)
def owl(far):      # a great owl on a broken post, twice life size, its eyes open
    m = M(22); n = N(far, 14, 7); m.lathe(0, -.4, 0, [(.52, 0), (.40, 1.0), (.33, 2.6), (.36, 3.1), (.18, 3.35)], n, '#5a4334'); m.rod((.2, 2.4, 0), (1.1, 2.9, -.1), .12, .05, 6, '#5a4334'); y = 2.72
    m.ball(0, y + .52, 0, .42, '#7d6248', n, sy=1.3); m.ball(0, y + .52, -.13, .33, '#d8c7a4', n, sy=1.3); m.ball(0, y + 1.16, -.02, .34, '#7d6248', n, sy=.9)
    for q in (-1, 1): m.lathe(q * .145, y + 1.18, -.27, [(.165, 0), (.13, .05), (.001, .06)], N(far, 14, 7), '#e6d6b4', axis=(q * .22, 0, -1)); m.ball(q * .15, y + 1.18, -.345, .078, '#f0a62a', 10, gloss=.7); m.ball(q * .152, y + 1.18, -.405, .040, BLACK, 8, gloss=.8); m.lathe(q * .20, y + 1.40, -.02, [(.085, 0), (.001, .26)], 6, '#5f4936'); m.ball(q * .38, y + .52, .06, .22, '#5f4936', n, sy=1.9); [m.ball(q * .12 + .05 * i, y + .02, -.30, .035, '#d8a63a', 6) for i in (-1, 0, 1)]
    m.lathe(0, y + 1.10, -.36, [(.045, 0), (.001, .13)], 6, '#2a221c', axis=(0, -.8, -.6)); [m.box((i % 3 - 1) * .13, y + .30 + .16 * (i // 3), -.455 + .03 * abs(i % 3 - 1), .06, .04, .02, '#7d6248') for i in range(9)] if not far else None; return m


@thing('slug', 150, .5)
def slug(far):      # a banana slug as long as an arm, going over its log
    m = M(23); n = N(far, 14, 7); limb(m, (-1.6, .42, .1), (1.7, .46, -.1), .44, .40, n, '#5d4031'); [m.ball(x, .82, .02, .30, MOSS, 8, sy=.22) for x in (-1.2, .1, 1.3)]; pts = [(-.95, .88, .02, .05), (-.7, .93, 0, .105), (-.3, .97, -.02, .15), (.1, .98, 0, .165), (.45, 1.0, .02, .15), (.72, 1.06, .02, .11), (.86, 1.10, .02, .06)]
    for (x0, y0, z0, r0), (x1, y1, z1, r1) in zip(pts, pts[1:]): m.rod((x0, y0, z0), (x1, y1, z1), r0, r1, n, '#e3bb2e')
    m.ball(.40, 1.05, .02, .15, '#d3a622', 10, sy=.7); [(m.rod((.80, 1.14, q * .05), (.98, 1.36, q * .10), .018, .013, 5, '#c79a20'), m.ball(.98, 1.37, q * .10, .026, BLACK, 6)) for q in (-1, 1)]; return m


@thing('cub', 210, 0)
def cub(far):      # a black bear's cub going up a bole, hugging it, its head turned to the road (its back to −z; the bark at +z .30)
    m = M(24); n = N(far, 14, 7); c, d = '#4b3527', '#3a281d'; m.ball(0, .60, 0, .36, c, n, sy=1.35); m.ball(0, 1.02, .02, .27, c, n); m.ball(.03, 1.40, -.06, .255, c, n); m.ball(.15, 1.37, -.27, .115, '#b08a60', n); m.ball(.19, 1.39, -.375, .042, BLACK, 6, gloss=.6); [m.ball(q * .19 + .03, 1.61, -.02, .085, d, 8) for q in (-1, 1)]; [m.ball(x, 1.48, -.275, .028, '#0c0a09', 6, gloss=.8) for x in (.0, .19)]
    for q in (-1, 1): limb(m, (q * .22, 1.02, .02), (q * .40, 1.34, .20), .115, .10, n, d); limb(m, (q * .40, 1.34, .20), (q * .30, 1.50, .36), .10, .085, n, d); limb(m, (q * .20, .40, .02), (q * .42, .34, .20), .15, .125, n, d); limb(m, (q * .42, .34, .20), (q * .32, .10, .36), .115, .10, n, d)
    m.ball(0, .30, -.30, .075, d, 8); return m


for _k, (_s, _l, _h, _q) in enumerate((('#b8462e', '#3b4a63', '#d8c39a', 0), ('#2f6a7a', '#5a4a3a', '', 1), ('#d9a43a', '#46505a', '#6b4a32', 2), ('#5d7a4a', '#2f3a4a', '', 0), ('#a85a7a', '#4a4640', '#e6dcc4', 1))):
    def _f(far, s=_s, l=_l, h=_h, q=_q, a=_k == 2): m = M(30); person(m, far, 0, 0, 0, 0, s, l, h, q, arm=1. if a else 0.); return m
    thing(f'walker{_k}', 130)(_f)
@thing('fallrocks', 260, .3)
def fallrocks(far):      # what the fern canyon's fall comes down over: a wet ledge halfway, a dark pool among stones (its back to +z)
    m = M(33); n = N(far, 28, 13); W = ('#8b8d7c', '#777b69', '#9a9c88')
    for i, (x, y, z, s) in enumerate(((-1.7, 4.3, 2.4, 1.0), (-.6, 4.5, 2.2, .95), (.6, 4.45, 2.25, 1.0), (1.8, 4.2, 2.5, 1.05), (-2.6, 3.7, 2.6, .8), (2.7, 3.8, 2.6, .8), (0, 3.6, 2.6, 1.3))): hull(m, x, y, z, s * 1.1, s * .5, s * .9, W[i % 3], 60 + i, n, .05); m.ball(x, y + s * .36, z + .1, s * .62, MOSS, 8, sy=.28)
    V = [(math.cos(t) * 2.9, .05, .1 + math.sin(t) * 1.35) for t in np.linspace(0, 2 * math.pi, 19)]; [m.add([(0, .05, .1), a, b], [(0, 1, 0)] * 3, rgb('#1d3230'), [0, 2, 1], 0, .9) for a, b in zip(V, V[1:])]
    for i in range(N(far, 17, 9)): t = i / N(far, 17, 9) * 6.283 + .2; s = .34 + .30 * ((i * 7) % 5) / 5; hull(m, math.cos(t) * 3.0, .06, .1 + math.sin(t) * 1.45, s * 1.2, s * .8, s, W[i % 3], 80 + i, N(far, 20, 10), .05)
    return m


@thing('wing', 420, .3)
def wing(far):      # where a bridge meets its bank: a wing of laid river stone 9 m long beside the road, its top a kerb of timber, falling away at both ends
    m = M(34); R = np.random.default_rng(12); L = N(far, 9, 4); H = N(far, 9, 4)
    m.box(0, -7.5, 0, 8.6, 7.3, 1.1, '#6b665a')
    for j in range(H):
        y = -7.4 + 7.35 * j / H; h = 7.35 / H
        for i in range(L + j % 2): x = -4.5 + 9 * (i + .5 * (1 - j % 2)) / L; hull(m, x, y + h / 2, -.32, 4.7 / L * R.uniform(.95, 1.1), h * .56, .42, ('#8a8474', '#79745f', '#9a9382', '#6d6a5e')[int(R.integers(0, 4))], int(R.integers(1, 9999)), N(far, 18, 10), .05)
    m.box(0, -.4, -1.30, 9.0, .45, 2.3, '#6c6353'); m.box(0, -.06, 0, 9.4, .30, .55, '#6a4a34'); [m.box(x, -.3, -.02, .34, .95, .5, '#5a3d2a') for x in (-4.5, 4.5)]; return m


@thing('overlog', 900, .3)
def overlog(far):      # a fallen trunk that lies across the road from bank to bank, seven metres up, ferns and moss on its back, lanterns hanging under it
    m = M(35); n = N(far, 26, 12); X = (1, 0, 0); R = np.random.default_rng(8); r = 1.45; m.lathe(-15, 8.6, 0, [(.02, -.02), (r * .95, 0), (r * 1.12, .8), (r * 1.02, 8), (r * .95, 18), (r * .84, 29.6), (r * .8, 30), (.02, 30.02)], n, '#6d4a36', axis=X)
    for k in range(N(far, 46, 14)): a = R.uniform(0, 6.283); x0 = R.uniform(-15, 9); q = r * (1.04 - .10 * (x0 + 15) / 30); m.rod((x0, 8.6 + math.sin(a) * q, math.cos(a) * q), (x0 + R.uniform(3, 6), 8.6 + math.sin(a) * q * .985, math.cos(a) * q * .985), .10, .05, 5, tint('#553627', R.uniform(.8, 1.3)))
    [m.ball(R.uniform(-13, 13), 8.6 + r * .86, R.uniform(-.7, .7), R.uniform(.6, 1.1), MOSS, 8, sy=.3) for _ in range(16)]
    for q in (-1, 1): m.lathe(q * 12.4, -1.5, .2, [(3.1, 0), (2.7, 1.8), (2.35, 5), (2.15, 8.7), (1.7, 9.1), (.1, 9.3)], n, '#5f4030'); [m.rod((q * 12.4 + math.cos(t) * 3.0, -1.4, .2 + math.sin(t) * 3.0), (q * 12.4 + math.cos(t) * 2.2, 7, .2 + math.sin(t) * 2.2), .34, .18, 6, tint('#54372a', .9 + .2 * (i % 2))) for i, t in enumerate(np.linspace(0, 6.283, N(far, 15, 8))[:-1])]
    for x in (-7.6, -4.6, -1.5, 1.5, 4.6, 7.6): h = 5.5 + .35 * math.cos(x); m.rod((x, h + .5, 0), (x, 7.4, 0), .02, .02, 4, BLACK); m.lathe(x, h, 0, [(.17, 0), (.20, .5)], N(far, 9, 6), '#e08a35', glow=.42); m.lathe(x, h + .5, 0, [(.28, 0), (.05, .22)], 8, BLACK); m.lathe(x, h - .05, 0, [(.22, 0), (.22, .05)], 8, BLACK)
    return m


@thing('glowtent', 260, .4)
def glowtent(far):      # a tent with a lamp in it
    m = M(36); A, B, C, D, E, F = (-1.7, 0, -1.9), (1.7, 0, -1.9), (0, 2.1, -1.7), (-1.7, 0, 1.9), (1.7, 0, 1.9), (0, 2.1, 1.7); col = '#c4803c'
    m.quad(A, D, F, C, col, glow=.15, both=True); m.quad(B, E, F, C, col, glow=.15, both=True); m.quad(D, E, F, F, '#b06c30', glow=.13, both=True); m.quad(A, (-.3, 0, -1.9), C, C, '#cf8c44', glow=.19, both=True); m.quad((.3, 0, -1.9), B, C, C, '#cf8c44', glow=.19, both=True); m.rod(C, F, .03, .03, 5, BROWN); return m


@thing('campfire', 260, .5)
def campfire(far):      # a ring of stones, logs, small flames
    m = M(37); [hull(m, math.cos(t) * .75, .12, math.sin(t) * .75, .22, .17, .2, '#6b675e', 5 + i, 14, .05) for i, t in enumerate(np.linspace(0, 6.283, 10)[:-1])]
    for t in (.3, 1.4, 2.5): m.rod((math.cos(t) * .5, .1, math.sin(t) * .5), (-math.cos(t) * .3, .42, -math.sin(t) * .3), .08, .07, 6, '#3a281d')
    for t, h, r in ((0, 1.05, .20), (2.1, .8, .16), (4.2, .72, .17), (5.4, .55, .12)): m.lathe(math.cos(t) * .16, .22, math.sin(t) * .16, [(r * .6, 0), (r, h * .25), (r * .55, h * .62), (.01, h)], N(far, 8, 5), '#ff9a2e', glow=.8)
    [limb(m, (math.cos(t) * 2.3 - math.sin(t) * .8, .28, math.sin(t) * 2.3 + math.cos(t) * .8), (math.cos(t) * 2.3 + math.sin(t) * .8, .28, math.sin(t) * 2.3 - math.cos(t) * .8), .24, .24, 8, '#6a4a34') for t in (.4, 1.9, 3.6)]; return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Avenue of the Giants: tools/giants/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/giants'), exist_ok=True); f = P('models/giants/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})
    if '-p' in sys.argv:      # quick pictures
        from polish.models import picture; from PIL import Image
        ns = sys.argv[sys.argv.index('-p') + 2].split(',') if len(sys.argv) > sys.argv.index('-p') + 2 else list(EXTRA); C = 4; W, H = 480, 330; im = Image.new('RGB', (W * C, H * -(-len(ns) // C)))
        for k, n in enumerate(ns): m = EXTRA[n](0); I = np.array(m.I); im.paste(Image.fromarray(picture(np.array(m.V)[I], np.array(m.C)[I] / 255, 205, 12, W, H)), (k % C * W, k // C * H))
        im.save(sys.argv[sys.argv.index('-p') + 1], quality=85)


if __name__ == '__main__': main()
