#!/usr/bin/env python3
"""[hardknott treatment, 25 Dec 2026] The things of a British fell road as one street kit (scene "roadKit", js/world/toolbox/roadside/road-kit.js): drystone walls in three stones, mossy ones, tumbled ends, gates and stiles, sheep pens, a cattle grid,
passing-place posts, warning boards, finger posts, a phone box, a boundary stone, crags and boulders, Herdwick sheep, a shepherd, his dog and his quad, a packhorse bridge, a stone barn. Two levels each. No real brands, no real badges.
  python3 tools/britain/kit.py [-v]      → models/britain/fellroad.json
Lengths of wall are 4 m along x (5 cm longer, so that they close): name them in roadKit.lie, { "br_wall": 4, … }; tools/britain/walls.py lays them."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import lump
from linncove.kit import person, hue, R01
from pittsburgh_kit import M, two, rgb
from paris.street_kit import runs, tint


def face(m, t, x, y, z, h, col):      # a word on a plate that looks along −z: its middle, its foot, its height
    R, w = runs(t); k = h; x0 = x + w * k / 2
    for a, b, c, d in R: m.quad((x0 - a * k, y + c * k, z), (x0 - b * k, y + c * k, z), (x0 - b * k, y + d * k, z), (x0 - a * k, y + d * k, z), col, both=True)


P = lambda *a: os.path.join(ROOT, *a); EXTRA, REACH, FOOT = {}, {}, {}
SLATE, SLATED, SLATEL, MOSS, MOSSL, LICH = '#575d5e', '#3b4143', '#6d7370', '#465623', '#5d6b2e', '#777b68'
LIME, LIMED, GRIT, GRITD = '#8f8d83', '#6c6a60', '#6d6252', '#4f463a'
WOOD, WOODD, WHITE, BLACK, RED, STEEL = '#8d857a', '#665f56', '#eeece4', '#22262a', '#b3261e', '#8d9396'


def thing(name, reach=120, foot=.5):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


# ---------------------------------------------------------------------------------------------------------------- walls, 4 m along x
def drystone(m, L, H, far, stones, moss=0., top=None, W=.62, thru=True, seed=1):
    """a double wall that leans in: long and short stones on both faces, a row of throughs, copestones set on edge. top(x) → the share of its height that still stands there"""
    a, b, c = stones; R = np.random.default_rng(seed); top = top or (lambda x: 1.); n = 1 if far else 6; hw = lambda y: W / 2 * (1 - .30 * max(0, y) / H)
    if far:
        for sd in (-1, 1):
            Q = [(-L / 2, -.7), (L / 2, -.7), (L / 2, H * .82), (-L / 2, H * .82)]; q = [(x, y, sd * hw(y)) for x, y in Q]; m.quad(*(q if sd > 0 else q[::-1]), hue(a, b, .45))
        m.quad((-L / 2, H * .8, hw(H) + .05), (L / 2, H * .8, hw(H) + .05), (L / 2, H, 0), (-L / 2, H, 0), hue(c, MOSS, moss * .7)); m.quad((L / 2, H * .8, -hw(H) - .05), (-L / 2, H * .8, -hw(H) - .05), (-L / 2, H, 0), (L / 2, H, 0), hue(c, MOSS, moss * .7)); return m
    for sd in (-1, 1):
        for j in range(n + 1):
            y0, y1 = (-.7, 0) if j == 0 else (H * .84 * (j - 1) / n, H * .84 * j / n); x = -L / 2 - (R.random() * .3 if j else 0)
            while x < L / 2:
                w = (.30 + .55 * R.random()) * (1.25 if j < 3 else 1); x0, x1 = max(-L / 2, x), min(L / 2, x + w); x += w
                if x1 - x0 < .04 or top((x0 + x1) / 2) * H * .84 < y1 - .05: continue
                d = R.uniform(-.025, .045); q = hue(hue(a, b, R.random()), c, max(0, R.random() - .7) * 1.6); q = hue(q, MOSS, moss * (.25 + .75 * y1 / H) * R.random()); g = .014; zz = lambda y: sd * (hw(y) + d); p = [(x0 + g, y0 + g, zz(y0)), (x1 - g, y0 + g, zz(y0)), (x1 - g, y1 - g, zz(y1)), (x0 + g, y1 - g, zz(y1))]; m.quad(*(p if sd > 0 else p[::-1]), q)
                if j and d > .015: m.quad(*([(x0 + g, y1 - g, zz(y1)), (x1 - g, y1 - g, zz(y1)), (x1 - g, y1 - g, sd * (hw(y1) - .05)), (x0 + g, y1 - g, sd * (hw(y1) - .05))][::sd]), hue(q, MOSSL, moss * .6))
        p = [(-L / 2, -.7, sd * (hw(0) - .03)), (L / 2, -.7, sd * (hw(0) - .03)), (L / 2, H * .82 * top(L / 2), sd * (hw(H * .8) - .03)), (-L / 2, H * .82 * top(-L / 2), sd * (hw(H * .8) - .03))]; m.quad(*(p if sd > 0 else p[::-1]), tint(b, .55))      # (the dark between the stones)
        if thru:
            for k in range(3): x = -L / 2 + L * (k + .3 + .4 * R.random()) / 3; top(x) > .7 and m.box(x, H * .47, sd * (hw(H * .47) + .06), .34, .10, .22, hue(c, MOSS, moss * .7 * R.random()))
    x = -L / 2
    while x < L / 2:
        w = .12 + .12 * R.random(); hh = H * .84 * top(x + w / 2)
        if top(x + w / 2) > .82: h = H * (.17 + .10 * R.random()); m.box(x + w / 2, hh - .02, R.uniform(-.02, .02), w - .012, h, hw(H * .84) * 2 + .10 + .08 * R.random(), hue(hue(a, c, R.random()), MOSS, moss * .55 * R.random()), yaw=R.uniform(-.06, .06))
        x += w
    return m


def wall(name, stones, moss=0., H=1.32, seeds=(1, 2), **o):
    for i, s in enumerate(seeds): thing(name + 'ab'[i] if len(seeds) > 1 else name, 210, 0)(lambda far, s=s: drystone(M(s), 4.05, H, far, stones, moss, seed=s, **o))
S_ = (SLATE, SLATED, SLATEL); wall('br_wall', S_); wall('br_mosswall', S_, .85, 1.25, (3, 4)); wall('br_limewall', (LIME, LIMED, '#a5a398'), .1, 1.4, (5, 6)); wall('br_gritwall', (GRIT, GRITD, '#857a68'), .2, 1.35, (7, 8))
thing('br_wallend', 200, 0)(lambda far: _tumbled(far, S_, .3)); thing('br_kerbwall', 200, 0)(lambda far: drystone(M(9), 4.05, .62, far, S_, .25, W=.55, thru=False, seed=9))
def _tumbled(far, st, moss):      # the last length of a wall that has come down: its stones lie about in the grass (it falls away toward +x)
    m = drystone(M(11), 4.05, 1.3, far, st, moss, top=lambda x: float(np.clip(1.02 - max(0, x + .9) * .36, .06, 1)), seed=11); R = np.random.default_rng(5)
    for i in range(3 if far else 13): x = R.uniform(.2, 3.0); lump(m, (x, .08 + max(0, .5 - x * .25), R.uniform(-.9, .9)), (R.uniform(.16, .34), R.uniform(.10, .20), R.uniform(.14, .28)), 50 + i, 6 if not far else 4, hue(SLATE, SLATED, R.random()), MOSS if i % 3 == 0 else None, .14)
    return m
@thing('br_retain', 260, 0)
def retain(far):      # 4 m of a retaining wall under the road on a hairpin: 2.6 m high, one face (−z looks down the hill), its foot sunk, big stones low down
    m = M(13); H, L = 2.6, 4.05; R = m.R; rows = 7 if not far else 2; m.quad((L / 2, -2.2, .02), (-L / 2, -2.2, .02), (-L / 2, H, .30), (L / 2, H, .30), tint(SLATED, .55)); m.quad((-L / 2, H, .3), (-L / 2, H, .9), (L / 2, H, .9), (L / 2, H, .3), hue(SLATEL, MOSS, .3))
    for j in range(rows + (3 if not far else 1)):
        y0 = H * (j / rows) - (2.2 if far else 1.1); y1 = y0 + H / rows; x = -L / 2 - R.random() * .3
        while x < L / 2 and y1 <= H + .01:
            w = (.45 + .75 * R.random()) * (1.3 if j < 4 else 1) * (4 if far else 1); x0, x1 = max(-L / 2, x), min(L / 2, x + w); x += w
            if x1 - x0 < .05: continue
            f = lambda y: .02 + .28 * (y + 2.2) / (H + 2.2) - d; d = R.uniform(.02, .09); g = .016; m.quad((x1 - g, y0 + g, f(y0)), (x0 + g, y0 + g, f(y0)), (x0 + g, y1 - g, f(y1)), (x1 - g, y1 - g, f(y1)), hue(hue(hue(SLATE, SLATED, R.random()), SLATEL, max(0, R.random() - .7) * 1.4), MOSS, .5 * R.random() ** 2))
    x = -L / 2
    while x < L / 2 and not far: w = .5 + .4 * R.random(); m.box(min(x + w / 2, L / 2 - w / 2), H - .02, .42, w - .02, .34 + .1 * R.random(), .52, hue(SLATEL, SLATE, R.random())); x += w
    if far: m.box(0, H, .42, L, .36, .5, SLATEL)
    return m


# ---------------------------------------------------------------------------------------------------------------- wood, iron, signs
@thing('br_gate', 170, 0)
def gate(far):      # a five-barred field gate between two slate stoops, 4 m along x
    m = M(2); [m.box(sx * 1.85, -.5, 0, .30, 2.05, .42, hue(SLATE, SLATEL, .4)) for sx in (-1, 1)]; ys = (.22, .46, .70, .94, 1.18) if not far else (.3, .7, 1.15)
    for y in ys: m.box(0, y, 0, 3.4, .10, .05, WOOD)
    [m.box(sx * 1.64, .15, 0, .10, 1.2, .08, WOODD) for sx in (-1, 1)]; m.rod((-1.6, .25, -.04), (.2, 1.2, -.04), .04, .04, 4, WOODD); m.rod((1.6, .25, -.04), (-.2, 1.2, -.04), .04, .04, 4, WOODD); return m
@thing('br_stile', 130, .3)
def stile(far): m = M(3); [m.rod((sx * .28, 0, sd * 1.0), (sx * .28, 1.75, 0), .045, .045, 5, WOOD) for sx in (-1, 1) for sd in (-1, 1)]; [m.box(0, 1.75 * k / 5, sd * (1 - k / 5), .66, .05, .16, WOODD) for k in range(1, 5) for sd in (-1, 1)]; return m      # a ladder over the wall
@thing('br_hurdle', 150, 0)
def hurdle(far): m = M(4); [m.box(0, y, 0, 2.4, .05, .04, STEEL) for y in ((.15, .35, .55, .78, 1.02) if not far else (.2, .6, 1.0))]; [m.box(x, .05, 0, .05, 1.02, .05, STEEL) for x in (-1.2, 0, 1.2)]; return m
@thing('br_grid', 150, 0)
def grid(far):      # a cattle grid across a one-lane road: steel bars over a pit, white railed wings; the road runs along z
    m = M(5); m.box(0, .012, 0, 4.7, .012, 2.5, '#23272a'); n = 11 if not far else 6
    for k in range(n): m.box(0, .02, -1.12 + 2.24 * k / (n - 1), 4.6, .055, .09, STEEL)
    for sx in (-1, 1):
        [m.box(sx * 2.62, 0, z, .12, 1.15, .12, WHITE) for z in (-1.35, 0, 1.35)]; [m.box(sx * 2.62, y, 0, .06, .10, 2.8, WHITE) for y in (.5, .98)]; m.box(sx * 2.62, 1.0, -1.35, .15, .16, .15, RED)
        m.box(sx * 3.4, .5, 0, 1.4, .09, .07, WOOD); m.box(sx * 3.4, .95, 0, 1.4, .09, .07, WOOD); m.box(sx * 4.05, 0, 0, .14, 1.25, .14, WOODD)
    return m
def board(m, x, y, w, h, rows, bg=WHITE, ink=BLACK, far=0, size=.16, z=-.05, edge=None):      # a flat plate that looks along −z, with letters
    if edge: m.box(x, y - .03, .0, w + .06, h + .06, .03, edge)
    m.box(x, y, -.02, w, h, .03, bg)
    if not far: [face(m, t, x, y + h - (i + 1) * (h / (len(rows) + .25)), z, size, ink) for i, t in enumerate(rows)]
@thing('br_passing', 150, .15)
def passing(far): m = M(6); m.rod((0, 0, 0), (0, 2.1, 0), .035, .035, 6 if not far else 4, STEEL); board(m, 0, 1.55, .62, .62, ('Passing', 'place'), WHITE, BLACK, far, .115); return m
@thing('br_steep', 220, .15)
def steep(far):      # the warning at the foot of it: a red-edged triangle, a plate that means it
    m = M(7); [m.rod((sx * .55, 0, 0), (sx * .55, 2.6, 0), .04, .04, 6 if not far else 4, STEEL) for sx in (-1, 1)]; z = -.05
    m.add([(-.52, 1.92, z), (.52, 1.92, z), (0, 2.84, z)], [(0, 0, -1)] * 3, rgb(RED), [0, 1, 2, 0, 2, 1]); m.add([(-.35, 2.02, z - .01), (.35, 2.02, z - .01), (0, 2.64, z - .01)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2, 0, 2, 1])
    if not far: m.add([(-.22, 2.06, z - .02), (.20, 2.06, z - .02), (.20, 2.30, z - .02)], [(0, 0, -1)] * 3, rgb(BLACK), [0, 1, 2, 0, 2, 1])
    board(m, 0, .92, 1.9, .86, ('NARROW ROAD', 'Severe bends 30%', 'Low gear now'), RED, WHITE, far, .17, edge=WHITE); return m
def finger(name, arms):
    @thing(name, 170, .2)
    def f(far):      # a black and white post with a ring on top, arms with a place on each
        m = M(8); m.lathe(0, 0, 0, [(.07, 0), (.07, 2.7)], 8 if not far else 5, WHITE); [m.lathe(0, y, 0, [(.074, 0), (.074, .34)], 8 if not far else 5, BLACK) for y in (.0, .68, 1.36)]; m.ball(0, 2.86, 0, .13, BLACK, 8 if not far else 5)
        for t, sd, y in arms:
            m.box(sd * .72, y, 0, 1.3, .24, .05, WHITE); m.box(sd * 1.42, y + .05, 0, .10, .14, .05, WHITE); m.box(sd * .72, y - .015, 0, 1.3, .015, .055, BLACK)
            if not far: face(m, t, sd * .72, y + .055, -.04, .13, BLACK)
        return m
finger('br_fingera', (('Little Langdale', 1, 2.36), ('Ambleside', -1, 2.08))); finger('br_fingerb', (('Eskdale', 1, 2.36), ('Duddon', -1, 2.08))); finger('br_fingerc', (('Wrynose', 1, 2.36), ('Elterwater', -1, 2.08))); finger('br_fingerd', (('Boot', 1, 2.36), ('Hardknott', -1, 2.08)))
@thing('br_phone', 260, .7)
def phone(far):      # the red box, bigger than life by a sixth, a slate slab before it
    m = M(9); m.box(0, 0, 0, 1.18, .10, 1.18, SLATED); m.box(0, .1, 0, 1.04, 2.45, 1.04, RED); m.box(0, 2.55, 0, 1.14, .20, 1.14, RED); m.box(0, 2.72, 0, .96, .14, .96, tint(RED, .9)); m.box(0, 2.86, 0, .6, .08, .6, RED)
    for yaw in (0, math.pi / 2, math.pi):
        c, s = math.cos(yaw), math.sin(yaw); T = lambda x, y, z: (x * c - z * s, y, x * s + z * c); m.quad(T(.38, .55, -.53), T(-.38, .55, -.53), T(-.38, 2.35, -.53), T(.38, 2.35, -.53), '#4a5c62', gloss=.6, both=True)
        if not far:
            for k in range(9): y = .55 + 1.8 * k / 8; m.quad(T(.40, y - .02, -.54), T(-.40, y - .02, -.54), T(-.40, y + .02, -.54), T(.40, y + .02, -.54), RED, both=True)
            for x in (-.38, -.20, .20, .38): m.quad(T(x + .022, .55, -.54), T(x - .022, .55, -.54), T(x - .022, 2.35, -.54), T(x + .022, 2.35, -.54), RED, both=True)
    if not far: face(m, 'TELEPHONE', 0, 2.585, -.575, .11, WHITE)
    return m
@thing('br_postbox', 120, .3)
def postbox(far): m = M(10); s = 14 if not far else 7; m.lathe(0, 0, 0, [(.27, 0), (.27, .16), (.235, .18), (.235, 1.28), (.29, 1.30), (.29, 1.40), (.20, 1.50), (.001, 1.55)], s, RED); m.lathe(0, 0, 0, [(.28, 0), (.28, .15)], s, BLACK); not far and m.box(0, 1.12, -.235, .24, .035, .03, BLACK); return m
@thing('br_threestone', 260, .5)
def threestone(far):      # where three counties met: one tall limestone, its face cut smooth, a low ring of slate
    m = M(12); m.box(0, -.4, 0, .74, 2.75, .52, LIME); m.box(0, 2.35, 0, .62, .10, .42, '#cbc8bc'); m.box(0, 2.45, 0, .40, .06, .28, '#cbc8bc')
    if not far:
        [face(m, t, 0, 1.75 - i * .24, -.27, .13, '#4a4a44') for i, t in enumerate(('WRYNOSE', 'PASS', '1816'))]
        for i in range(12): a = i * .5236; lump(m, (math.cos(a) * 1.35, .05, math.sin(a) * 1.0), (.30, .20, .24), 60 + i, 6, hue(SLATE, SLATED, R01(i)), MOSS if i % 3 == 0 else None, .12)
    return m
def snowpole(far): m = M(1); m.rod((0, 0, 0), (0, 2.4, 0), .045, .04, 5, WHITE); [m.rod((0, y, 0), (0, y + .3, 0), .05, .05, 5, RED) for y in (.6, 1.3, 2.05)]; return m
thing('br_snowpole', 170, .1)(snowpole)


# ---------------------------------------------------------------------------------------------------------------- rock
def crag(seed, L, H, D, blocks):
    """a rib of volcanic rock that breaks out of the grass: angular blocks set back in steps, turf on their ledges; its back runs into the hill (+z), its foot far down"""
    def f(far):
        m = M(seed); R = np.random.default_rng(seed); n = blocks if not far else max(4, blocks // 3)
        for i in range(n):
            t = (i + .5) / n; tier = i % 3; w = L / n * R.uniform(2.0, 3.2) * (1 if not far else .8); h = H * (.95, .72, .46)[tier] * R.uniform(.72, 1.1) * (1 - .55 * abs(2 * t - 1) ** 2); x = (t - .5) * L * .86; z = (.30, -.02, -.32)[tier] * D + R.uniform(-.1, .1) * D; d = D * R.uniform(.55, .85)
            k = 7 if not far else 5; a = np.sort(R.uniform(0, 6.283, k)) if False else np.arange(k) * 6.283 / k + R.uniform(-.28, .28, k); lean = np.array([R.uniform(-.12, .12), 0, R.uniform(.02, .20)]) * h; foot = np.stack([x + np.cos(a) * w / 2 * R.uniform(.86, 1.1, k), np.full(k, -2.2), z + np.sin(a) * d / 2 * R.uniform(.86, 1.1, k)], 1)
            topy = h * (1 + .22 * np.cos(a - R.uniform(0, 6.283))); q = R.uniform(.70, .90, k); top = np.stack([x + (foot[:, 0] - x) * q + lean[0], topy, z + (foot[:, 2] - z) * q + lean[2]], 1); mid = foot + (top - foot) * .62; mid[:, 1] = h * .48; mid[:, [0, 2]] += (mid[:, [0, 2]] - [x, z]) * R.uniform(-.04, .10, (k, 1)); base = hue(SLATE, SLATED, R.random() * .8)
            for j in range(k):
                j1 = (j + 1) % k; c = hue(base, SLATEL, max(0, R.random() - .55)); m.quad(foot[j], mid[j], mid[j1], foot[j1], tint(c, .86)); m.quad(mid[j], top[j], top[j1], mid[j1], c)
            c0 = top.mean(0) + [0, .10 * h * R.random(), 0]; green = R.random() < .62; [m.add([top[j], c0, top[(j + 1) % k]], [(0, 1, 0)] * 3, rgb(hue(MOSS, MOSSL, R.random()) if green else hue(SLATEL, LICH, R.random())), [0, 1, 2]) for j in range(k)]
        return m
    return f
for i, (s, L, H, D, b) in enumerate(((21, 11., 3.6, 5.5, 13), (22, 7.5, 2.7, 4.2, 10), (23, 15., 5.2, 7., 16), (24, 5., 1.9, 3.4, 7))): thing(f'br_crag{i}', 420, .4)(crag(s, L, H, D, b))
for i in range(3): thing(f'br_boulder{i}', 200, .6)(lambda far, i=i: (lambda m: (lump(m, (0, .5 + .1 * i, 0), (1.2 + .3 * i, .95 + .2 * i, 1.0 + .25 * i), 70 + i, 11 if not far else 6, hue(SLATE, SLATED, .3 * i), MOSSL if i != 1 else LICH, .20), m)[1])(M(30 + i)))


# ---------------------------------------------------------------------------------------------------------------- sheep, people
def herdwick(pose='stand', lamb=False, seed=1):
    """a Herdwick: a barrel of grey wool, a white face and white legs; a lamb is nearly black. Faces −z"""
    def f(far):
        m = M(seed); k = .62 if lamb else 1.; wool, dark = ('#4a433f', '#332e2b') if lamb else ('#8b8984', '#6a6762'); face_ = '#8d8884' if lamb else '#e6e3dc'; n = 9 if not far else 6; lie = pose == 'lie'; y = (.40 if lie else .72) * k
        lump(m, (0, y, .05 * k), (.33 * k, .32 * k, .56 * k), 80 + seed, n + 2, wool, None, .09); lump(m, (0, y + .13 * k, -.34 * k), (.25 * k, .25 * k, .27 * k), 90 + seed, n, hue(wool, dark, .25), None, .10)
        if not far:
            for i in range(16): a, z = m.R.uniform(-2.4, 2.4), m.R.uniform(-.40, .48); lump(m, (math.sin(a) * .28 * k, y + .05 * k + math.cos(a) * .24 * k, z * k), (.11 * k, .09 * k, .12 * k), 100 + i, 5, hue(wool, dark, m.R.random() * .6), None, .2)
        hy, hz = {'stand': (y + .36 * k, -.70 * k), 'graze': (.17 * k, -.86 * k), 'lie': (y + .34 * k, -.62 * k), 'turn': (y + .36 * k, -.62 * k)}[pose]; tx = .16 * k if pose == 'turn' else 0; m.rod((0, y + .14 * k, -.44 * k), (tx * .6, hy, hz + .10 * k), .15 * k, .10 * k, n, wool); nose = (tx * 2.2, hy - .09 * k, hz - .20 * k) if pose != 'graze' else (0, hy - .08 * k, hz - .13 * k)
        m.ball(tx, hy, hz, .105 * k, face_, n); m.rod((tx, hy, hz), nose, .095 * k, .062 * k, n, face_); m.ball(*nose, .062 * k, tint(face_, .86), 6)
        for sx in (-1, 1): m.rod((tx + sx * .08 * k, hy + .05 * k, hz + .02 * k), (tx + sx * .21 * k, hy + .06 * k, hz + .05 * k), .035 * k, .012 * k, 4, face_); not far and m.ball(tx + sx * .075 * k + (nose[0] - tx) * .35, hy + .03 * k, hz - .06 * k, .016 * k, '#1c1a18', 4)
        if lie: [m.rod((sx * .16 * k, .10 * k, z * k), (sx * .22 * k, .06 * k, (z - .24) * k), .045 * k, .035 * k, 5, face_) for sx in (-1, 1) for z in (-.26, .40)]
        else: [m.rod((sx * .16 * k, y - .12 * k, z * k), (sx * .16 * k, 0, (z + dz) * k), .058 * k, .04 * k, 6 if not far else 4, face_ if not lamb else dark) for sx, z, dz in ((-1, -.30, -.03), (1, -.30, .04), (-1, .36, .04), (1, .36, -.03))]
        if not lamb and seed % 2: m.ball(.0, y + .27 * k, .34 * k, .09, '#b3423a', 6, sy=.5)      # (its owner's smit mark)
        return m
    return f
for n, a in (('br_ewea', ('stand', False, 1)), ('br_eweb', ('graze', False, 2)), ('br_ewec', ('lie', False, 3)), ('br_ewed', ('turn', False, 4)), ('br_lamba', ('stand', True, 5)), ('br_lambb', ('lie', True, 6))): thing(n, 150, .5)(herdwick(*a))
def dogat(m, x, z, far, sit=False, k=1.):
    n = 7 if not far else 5; B, W_ = '#1f1e20', '#efece4'; y = .46 * k; m.rod((x, y, z + .26 * k), (x, y + (.16 if sit else .02) * k, z - .24 * k), .13 * k, .13 * k, n, B); m.ball(x, y + .02 * k, z - .30 * k, .125 * k, W_, n); m.rod((x, y + .06 * k, z - .28 * k), (x, y + .26 * k, z - .44 * k), .09 * k, .075 * k, n, B); m.ball(x, y + .30 * k, z - .48 * k, .095 * k, B, n); m.rod((x, y + .28 * k, z - .52 * k), (x, y + .24 * k, z - .68 * k), .05 * k, .03 * k, 5, W_)
    [m.rod((x + sx * .06 * k, y + .36 * k, z - .46 * k), (x + sx * .10 * k, y + .46 * k, z - .44 * k), .03 * k, .008 * k, 4, B) for sx in (-1, 1)]; [m.rod((x + sx * .08 * k, y - .04 * k, z + zz * k), (x + sx * .08 * k, 0, z + (zz - .04) * k), .04 * k, .03 * k, 5, W_ if zz < 0 else B) for sx in (-1, 1) for zz in (-.24, .24)]; m.rod((x, y + .02 * k, z + .30 * k), (x, y - .12 * k, z + .62 * k), .05 * k, .02 * k, 5, B)
@thing('br_collie', 150, .4)
def collie(far): m = M(14); dogat(m, 0, 0, far, k=1.15); return m
@thing('br_shepherd', 230, .4)
def shepherd(far):      # flat cap, green coat, a long crook, his dog beside him
    m = M(15); person(m, 0, 0, 0, far, '#4d5a3c', '#4a4238', '#6b6250', arms=((-.42, 1.25, -.34), (.40, 1.0, -.10))); m.rod((-.42, 0, -.34), (-.42, 1.62, -.34), .02, .02, 5, '#7a5c3c'); m.ring(-.42, 1.74, -.34, .10, .02, 9 if not far else 6, '#c9b48a', axis=(1, 0, 0)); dogat(m, .85, .1, far, True, 1.1); return m
@thing('br_shepherdess', 230, .4)
def shepherdess(far): m = M(16); person(m, 0, 0, 0, far, '#8a3a34', '#3b4250', '#8d8674', arms=((-.62, 1.45, -.12), (.62, 1.45, -.12))); return m      # arms out wide: she turns the flock
@thing('br_walkers', 170, .4)
def walkers(far):      # two on the fell with packs and a map
    m = M(17); person(m, -.45, 0, .15, far, '#c25a28', '#4a4f56', '#d8cfb4', arms=((-.2, 1.2, -.34), (.2, 1.2, -.34))); person(m, .5, .1, -.2, far, '#2f6a80', '#5b5348', '#a8583c', arms=((-.35, .95, -.2), (.42, 1.05, -.25))); m.box(-.45, .98, .26, .36, .52, .24, '#3f5d3a'); m.box(.52, .98, .36, .36, .52, .24, '#7a3a4a'); m.box(-.45, 1.22, -.42, .44, .02, .30, '#efe9d8'); m.rod((.92, 0, -.25), (.90, 1.1, -.25), .015, .015, 4, '#4a4a4a'); return m
@thing('br_quad', 170, .7)
def quad(far):      # the farmer's quad bike, a hurdle and a bag on its rack
    m = M(18); s = 12 if not far else 7
    for sx in (-1, 1):
        for z in (-.62, .62): m.lathe(sx * .46 - .13, .30, z, [(.12, 0), (.29, .0), (.31, .06), (.31, .20), (.29, .26), (.12, .26)], s, '#1f2123', axis=(1, 0, 0)); m.box(sx * .46, .58, z, .36, .05, .72, '#7a2a22')
    m.box(0, .42, 0, .46, .30, 1.3, '#2b2e30'); m.box(0, .72, .18, .34, .14, .80, '#1c1d1f'); m.box(0, .66, -.55, .44, .22, .46, '#8a2f26'); m.rod((-.40, 1.02, -.36), (.40, 1.02, -.36), .02, .02, 5, '#1c1d1f'); m.rod((0, .7, -.46), (0, 1.02, -.36), .03, .03, 5, '#1c1d1f'); m.box(0, .70, .86, .8, .04, .46, STEEL); lump(m, (.05, .86, .86), (.30, .17, .20), 7, 7 if not far else 5, '#d8cfb4', None, .1); return m


# ---------------------------------------------------------------------------------------------------------------- building stone
@thing('br_packhorse', 420, .2)
def packhorse(far):      # a packhorse bridge, one steep arch over a beck, no rails; it spans x, 11 m, the water runs along z
    m = M(19); R = m.R; n = 16 if not far else 8; W_ = 1.9; deck = lambda t: 3.0 * math.sin(math.pi * t) ** .8 + .25; arch = lambda t: max(-1.5, 2.45 * math.sqrt(max(0, 1 - ((t - .5) / .36) ** 2)) - .15) if abs(t - .5) < .36 else -1.5; X = lambda t: (t - .5) * 12.5
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for sd in (-1, 1): z = sd * W_ / 2; q = [(X(a), arch(a), z), (X(b), arch(b), z), (X(b), deck(b), z), (X(a), deck(a), z)]; m.quad(*(q if sd > 0 else q[::-1]), hue(hue(SLATE, SLATED, R.random()), MOSS, .5 * R.random()))
        m.quad((X(a), deck(a), W_ / 2), (X(b), deck(b), W_ / 2), (X(b), deck(b), -W_ / 2), (X(a), deck(a), -W_ / 2), hue(MOSSL, SLATEL, .35 + .4 * R.random()))
        if abs((a + b) / 2 - .5) < .36: m.quad((X(a), arch(a), -W_ / 2), (X(b), arch(b), -W_ / 2), (X(b), arch(b), W_ / 2), (X(a), arch(a), W_ / 2), tint(SLATED, .7), both=True)
    if not far:
        for i in range(17):      # its ring of thin stones, stood on edge
            t = math.pi * (i + .5) / 17
            for sd in (-1, 1): x, y = math.cos(t) * 4.62, math.sin(t) * 2.58 - .12; m.box(x, y - .05, sd * (W_ / 2 + .02), .30, .52 * (.6 + .4 * math.sin(t)), .10, hue(SLATEL, SLATE, R.random()))
    return m
@thing('br_archside', 420, 0)
def archside(far):      # one side of a stone road bridge, 14 m along x, seen from the beck (−z): a round arch with the dark under it, a parapet with a rounded top; y 0 is the road
    m = M(23); R = m.R; n = 20 if not far else 10; X = lambda i: -7. + 14. * i / n; A = 2.9; low = -3.6; hump = lambda x: .92 + .30 * math.cos(x / 7 * math.pi / 2); arch = lambda x: -2.5 + 1.95 * math.sqrt(max(0, 1 - (x / A) ** 2)) if abs(x) < A else low
    for i in range(n):
        a, b = X(i), X(i + 1); rows = 9 if not far else 1
        for j in range(rows):
            f = lambda x, t: max(arch(x), low) + (hump(x) - max(arch(x), low)) * t; t0, t1 = j / rows, (j + 1) / rows; c = hue(hue(SLATE, SLATED, R.random()), SLATEL, max(0, R.random() - .7) * 1.5); c = hue(c, MOSS, .6 * R.random() ** 2); s = 0 if far else R.uniform(-.03, .03); m.quad((b, f(b, t0), s), (a, f(a, t0), s), (a, f(a, t1), s), (b, f(b, t1), s), c)
        m.quad((a, 0, .5), (b, 0, .5), (b, hump(b), .5), (a, hump(a), .5), hue(SLATE, SLATED, R.random())); m.quad((b, hump(b), -.08), (a, hump(a), -.08), (a, hump(a), .56), (b, hump(b), .56), hue(SLATEL, MOSSL, .5 * R.random()))
    m.quad((A, low, .7), (-A, low, .7), (-A, -.4, .7), (A, -.4, .7), '#14181a')
    for i in range(0 if far else 15): t = math.pi * (i + .5) / 15; m.box(math.cos(t) * (A + .1), -2.5 + math.sin(t) * 2.05, -.05, .36, .46, .16, hue(SLATEL, SLATE, R.random()))
    for sx in (-1, 1): m.box(sx * 7.1, low, .24, .8, 3.6 + 1.25, .8, SLATE); m.box(sx * 7.1, 1.25, .24, .95, .16, .95, SLATEL)
    return m
@thing('br_barn', 420, .3)
def barn(far):      # a field barn of slate, a roof of big slates, a cart door
    m = M(20); W_, D, H, R_ = 9.5, 6.2, 3.7, 2.7; R = m.R; m.box(0, -1.6, 0, W_, 1.6 + H, D, SLATE)
    if not far:
        for sd in (-1, 1):
            for j in range(9):
                x = -W_ / 2
                while x < W_ / 2: w = .5 + .7 * R.random(); x1 = min(W_ / 2, x + w); y = H * j / 9; z = sd * (D / 2 + .012); q = [(x + .02, y + .02, z), (x1 - .02, y + .02, z), (x1 - .02, y + H / 9 - .02, z), (x + .02, y + H / 9 - .02, z)]; m.quad(*(q if sd > 0 else q[::-1]), hue(hue(SLATE, SLATED, R.random()), SLATEL, max(0, R.random() - .7) * 1.5)); x = x1
        for sx in (-1, 1):
            for j in range(9):
                z0 = -D / 2
                while z0 < D / 2: w = .5 + .7 * R.random(); z1 = min(D / 2, z0 + w); y = H * j / 9; x = sx * (W_ / 2 + .012); q = [(x, y + .02, z0 + .02), (x, y + .02, z1 - .02), (x, y + H / 9 - .02, z1 - .02), (x, y + H / 9 - .02, z0 + .02)]; m.quad(*(q if sx < 0 else q[::-1]), hue(hue(SLATE, SLATED, R.random()), SLATEL, max(0, R.random() - .7) * 1.5)); z0 = z1
    for sx in (-1, 1): m.add([(sx * W_ / 2, H, -D / 2), (sx * W_ / 2, H, D / 2), (sx * W_ / 2, H + R_, 0)], [(sx, 0, 0)] * 3, rgb(hue(SLATE, SLATED, .4)), [0, 1, 2, 0, 2, 1]); not far and m.box(sx * (W_ / 2 + .01), H + .5, 0, .04, .8, .5, BLACK)
    rows = 9 if not far else 2
    for sd in (-1, 1):
        for j in range(rows): t0, t1 = j / rows, (j + 1) / rows; p = lambda t: ((D / 2 + .4) * (1 - t) * sd, H - .30 + (R_ + .42) * t); (z0, y0), (z1, y1) = p(t0), p(t1); q = [(-W_ / 2 - .3, y0 + .05, z0), (W_ / 2 + .3, y0 + .05, z0), (W_ / 2 + .3, y1, z1), (-W_ / 2 - .3, y1, z1)]; m.quad(*(q if sd > 0 else q[::-1]), hue('#5a6468', '#6f787a', R.random()), both=True)
    m.box(0, H + R_ + .05, 0, W_ + .6, .14, .34, SLATEL); m.box(-1.4, 0, -D / 2 - .03, 2.5, 2.9, .06, '#4a3f34'); m.box(-1.4, 2.9, -D / 2 - .04, 3.0, .28, .10, SLATEL); m.box(2.9, 0, -D / 2 - .03, 1.0, 1.95, .06, '#3d4a40'); return m


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); out = P('models/britain/fellroad.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'Britain’s fell roads: tools/britain/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
