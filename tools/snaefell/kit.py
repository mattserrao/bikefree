#!/usr/bin/env python3
"""[snaefell treatment, 26 Dec 2026] What only the Isle of Man's mountain road has, as one street kit (scene "roadKit"): old motorbikes, the tram's poles and station, whitewashed cottages under roped thatch, a Loaghtan ram, a cat without a tail,
turf stacks, a shooting hut, the hooded giant in the cloud, lamps on strings, the sea front of Douglas, its lighthouse; and the mountain tram and the ferry as placed models. No real brands, no badges.
  python3 tools/snaefell/kit.py [-v]      → models/snaefell/road.json, models/snaefell/tram.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import lump, person, hue
from pittsburgh_kit import M, two, rgb
from paris.street_kit import runs, tint
from britain.kit import board, drystone, face
P = lambda *a: os.path.join(ROOT, *a); EXTRA, REACH, FOOT = {}, {}, {}
WHITE, CREAM, SLATE, SLATED, BLACK, STEEL, CHROME = '#f3f0e6', '#efe4c6', '#59606a', '#3f454d', '#24262a', '#8d9396', '#c9ccce'
RED, GREEN, TEAK, TEAKL, STRAW, STRAWD, GOLD = '#a8231f', '#2f5a41', '#7a4322', '#9b6236', '#c8a860', '#8f7440', '#e2b23c'


def thing(name, reach=120, foot=.5):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


class Bare(M):      # (a figure without the walker's broad hat)
    def lathe(s, x, y, z, prof, *a, **k):
        if not (prof[0][0] == .25 and len(prof) == 5): M.lathe(s, x, y, z, prof, *a, **k)


# ---------------------------------------------------------------------------------------------------------------- old motorbikes, front −z, a fifth over life size
def bike(m, far, tank, x=0., z=0., lean=.10, lit=1., rider=None, k=1.2):
    n = 14 if not far else 7; dx = lambda y: x + lean * y; q = lambda a, y, b: (dx(y * k) + a * k, y * k, z + b * k)
    for b in (-.68, .66):
        m.ring(*q(0, .33, b), .285 * k, .048 * k, n, '#1f1f20', axis=(1, -lean, 0), sides=6 if not far else 4); m.ring(*q(0, .33, b), .235 * k, .014 * k, n, CHROME, axis=(1, -lean, 0), sides=4); m.ball(*q(0, .33, b), .06 * k, CHROME, 6)
        if not far:
            for i in range(9): a = i * .698; m.rod(q(0, .33, b), q(0, .33 + .24 * math.sin(a), b + .24 * math.cos(a)), .006 * k, .006 * k, 3, CHROME)
        for i in range(5 if not far else 3):      # (mudguards)
            a0, a1 = (math.radians(t) for t in (35 + 24 * i, 35 + 24 * (i + 1))) if not far else (math.radians(t) for t in (35 + 40 * i, 35 + 40 * (i + 1))); R = .345; A, B = [(R * math.sin(a), R * math.cos(a)) for a in (a0, a1)]; m.quad(q(-.06, .33 + A[0], b + A[1]), q(.06, .33 + A[0], b + A[1]), q(.06, .33 + B[0], b + B[1]), q(-.06, .33 + B[0], b + B[1]), tank, gloss=.5, both=True)
    for s in (-1, 1): m.rod(q(s * .085, .33, -.68), q(s * .085, .86, -.46), .022 * k, .022 * k, 5, BLACK); m.rod(q(s * .07, .33, .66), q(s * .05, .60, .30), .018 * k, .018 * k, 4, BLACK); m.rod(q(0, .86, -.46), q(s * .30, .93, -.34), .016 * k, .016 * k, 5, CHROME); m.rod(q(s * .30, .93, -.34), q(s * .34, .91, -.20), .022 * k, .022 * k, 5, BLACK)
    m.rod(q(0, .80, -.46), q(0, .36, -.22), .026 * k, .026 * k, 5, BLACK); m.rod(q(0, .36, -.22), q(0, .32, .30), .026 * k, .026 * k, 5, BLACK); m.rod(q(0, .32, .30), q(0, .62, .26), .022 * k, .022 * k, 5, BLACK)
    # tank with a gold line, engine with its fins, seat, pipe, lamp
    lump(m, q(0, .70, -.16), (.125 * k, .115 * k, .27 * k), 3, n, tank, None, .01); not far and [m.rod(q(s * .118, .72, -.36), q(s * .118, .70, .02), .008 * k, .008 * k, 3, GOLD) for s in (-1, 1)]
    m.box(*q(0, .20, .02), .20 * k, .20 * k, .34 * k, '#8b8e90', gloss=.4)
    for i in range(6 if not far else 2): m.box(*q(0, .40 + (.034 if not far else .10) * i, -.02), .19 * k, (.016 if not far else .07) * k, .19 * k, '#a5a8aa', gloss=.4)
    lump(m, q(0, .70, .28), (.12 * k, .055 * k, .19 * k), 5, 8, '#5a3420', None, .02); m.rod(q(.12, .30, -.06), q(.15, .24, .30), .028 * k, .030 * k, 6, CHROME); m.rod(q(.15, .24, .30), q(.15, .27, .86), .045 * k, .035 * k, 7, CHROME)
    c = q(0, .80, -.60); m.lathe(*c, [(.001, -.10 * k), (.08 * k, -.06 * k), (.105 * k, .03 * k), (.105 * k, .05 * k)], 10, BLACK, axis=(0, 0, -1)); m.lathe(c[0], c[1], c[2] - .05 * k, [(.10 * k, 0), (.07 * k, .018 * k), (.001, .026 * k)], 10, '#fff3cf', .95 * lit, .6, axis=(0, 0, -1))
    if rider:
        coat, scarf = rider; H = q(0, 0, .22); f_ = Bare(1); person(f_, H[0] + lean * .5, H[2], 0, far, coat, '#3a3d44', '#4b3423', sit=1, y=.62 * k - .30, arms=((-.33, .62, -.52), (.33, .62, -.52))); m.add(f_.V, f_.N, f_.C, f_.I); y = .62 * k - .30 + .52; m.box(H[0] + lean * .9, y + .50, H[2] - .01, .26, .11, .26, scarf); m.lathe(H[0], y + .76, H[2] - .01, [(.165, 0), (.16, .06), (.10, .14), (.001, .165)], 10 if not far else 6, '#4b3423'); m.box(H[0], y + .74, H[2] - .15, .22, .07, .05, '#1d1f22', gloss=.8)


for n_, t_ in (('sn_motoa', '#7d1f22'), ('sn_motob', '#1f3f33'), ('sn_motoc', '#22262c'), ('sn_motod', '#39506b')):
    thing(n_, 130, .1)(lambda far, t=t_: (lambda m: (bike(m, far, t), m)[1])(M(5)))


@thing('sn_motorow', 200, .2)
def _(far):      # seven of them side by side on their stands
    m = M(6)
    for i, t in enumerate(('#7d1f22', '#1f3f33', '#22262c', '#c8b58a', '#39506b', '#7d1f22', '#2b2f35')): bike(m, far or i % 2, t, x=(i - 3) * 1.25, z=.12 * math.sin(i * 2.1), lit=(1, .0, 1, 1, 0, 1, 1)[i])
    return m


for n_, t_, c_ in (('sn_motorida', '#7d1f22', ('#4d3a28', '#e6dfcc')), ('sn_moturidb', '#1f3f33', ('#2c3136', '#b3261e')), ('sn_moturidc', '#22262c', ('#6b5a3c', '#2f5f8a'))):
    thing(n_.replace('motu', 'moto'), 200, .1)(lambda far, t=t_, c=c_: (lambda m: (bike(m, far, t, lean=0, rider=c), m)[1])(M(7)))


@thing('sn_sidecar', 160, .2)
def _(far): m = M(8); bike(m, far, '#1f3f33', lean=0); lump(m, (1.25, .62, .05), (.40, .34, 1.0), 9, 12 if not far else 7, '#1f3f33', None, .01); m.box(1.25, .74, .22, .56, .16, .52, '#5a3420'); m.quad((.98, .92, -.30), (1.52, .92, -.30), (1.48, 1.24, -.18), (1.02, 1.24, -.18), '#b9cdd2', gloss=.9, both=True); m.ring(1.70, .40, .10, .34, .055, 12, '#1f1f20', axis=(1, 0, 0)); return m


# ---------------------------------------------------------------------------------------------------------------- the mountain tram
def tramcar(l):      # a single car of the 1890s: cream and red below, varnished windows, a clerestory, open ends; noses −z, 10.8 m
    m = M(11); far = l; L, W, y0 = 10.6, 2.35, .95; n = 9; h = L / 2
    m.box(0, .42, 0, 1.9, .34, L * .86, '#2b2c2e')
    for z in (-3.1, 3.1):
        for d in (-.62, .62):
            for s in (-1, 1): m.lathe(s * .55, .37, z + d, [(.001, -.05), (.36, -.05), (.36, .05), (.001, .05)], 12 if not far else 7, '#3a3a3c', axis=(1, 0, 0))
    m.box(0, y0 - .12, 0, W + .1, .14, L, '#3a2a20'); m.box(0, y0, 0, W, .52, L, RED, gloss=.35); m.box(0, y0 + .52, 0, W + .03, .30, L, CREAM, gloss=.35); m.box(0, y0 + .50, 0, W + .06, .05, L + .02, GOLD, gloss=.4)
    m.box(0, y0 + .82, 0, W - .02, .92, L - .04, '#26323a', glow=.42, gloss=.8)      # (the glass, lamps on behind it)
    for i in range(n + 1): z = -h + .05 + (L - .1) * i / n; [m.box(s * (W / 2 - .02), y0 + .82, z, .10, .94, .15 if i % 3 else .24, TEAKL, gloss=.3) for s in (-1, 1)]
    for s in (-1, 1): m.box(s * (W / 2 - .02), y0 + 1.42, 0, .09, .05, L, TEAKL); m.box(s * (W / 2 - .01), y0 + 1.74, 0, .10, .20, L, TEAK, gloss=.3)
    for e in (-1, 1):
        for x in (-W / 2 + .06, -.42, .42, W / 2 - .06): m.box(x, y0 + .82, e * (h - .02), .13, .94, .10, TEAKL, gloss=.3)
        m.box(0, y0 + 1.74, e * (h - .02), W, .20, .12, TEAK); m.lathe(0, y0 + .66, e * (h + .02), [(.17, 0), (.17, .10), (.13, .13), (.001, .14)], 12, '#fff0c4', .95, .6, axis=(0, 0, e)); m.box(0, .42, e * (h + .14), 1.7, .18, .12, '#2b2c2e'); m.box(0, y0 + 1.76, e * (h + .06), 1.05, .26, .05, CREAM)
        if not far: face(m, 'SUMMIT', 0, y0 + 1.80, e * (h + .10), .17, BLACK) if e < 0 else None
    m.box(0, y0 + 1.94, 0, W + .30, .09, L + .5, '#d9d4c6'); m.box(0, y0 + 2.03, 0, W * .62, .30, L * .90, CREAM); m.box(0, y0 + 2.33, 0, W * .74, .07, L * .93, '#d9d4c6')
    if not far:
        for i in range(8): [m.box(s * (W * .31 + .006), y0 + 2.08, -h * .82 + L * .82 * i / 7, .012, .19, .70, '#31566b', glow=.35, gloss=.6) for s in (-1, 1)]
    for z in (-1.7, 1.7):      # its two bows, rubbing the wire
        for s in (-1, 1): m.rod((s * .75, y0 + 2.38, z), (s * .55, y0 + 3.05, z + .5), .03, .025, 4, '#3a3a3c')
        m.rod((-.62, y0 + 3.05, z + .5), (.62, y0 + 3.05, z + .5), .035, .035, 5, '#3a3a3c')
    if not l:
        for i, (x, z, c) in enumerate(((-.7, -3.2, '#7a3b2e'), (.65, -2.1, '#33506b'), (-.6, -.6, '#d9c27a'), (.7, .7, '#3f6b4a'), (-.7, 1.9, '#8b2f3c'), (.6, 3.1, '#e7e0d0'))): m.ball(x, y0 + 1.36, z, .15, '#d9a07a', 7, glow=.25); m.box(x, y0 + .86, z, .42, .40, .30, c, glow=.2)
    return m


@thing('sn_pole', 260, .4)
def _(far): m = M(12); s = 6 if not far else 4; m.lathe(0, 0, 0, [(.12, -.3), (.12, .6), (.085, .65), (.075, 5.6), (.001, 5.75)], s, '#3c5b4a'); m.rod((0, 5.05, 0), (0, 5.2, -2.5), .035, .03, s, '#3c5b4a'); m.rod((0, 5.55, 0), (0, 5.24, -1.7), .012, .012, 3, '#3c5b4a'); return m      # (its arm over the rails, toward −z)


@thing('sn_wire', 260, 0)
def _(far): m = M(12); m.rod((-15, 5.12, 0), (15, 5.12, 0), .016, .016, 3, '#3a3d40'); return m


@thing('sn_station', 420, .4)
def _(far):      # the Bungalow: a green and cream station of boards and tin, a verandah over its platform, lamps on; the platform side looks along −z
    m = M(13); W, D = 12.5, 4.6; m.box(0, -2.4, -1.1, W + 5, 2.8, D + 4.2, '#8f8d86'); m.box(0, .4, -1.1, W + 5.1, .05, D + 4.3, '#b9b5aa'); m.box(0, .45, 0, W, 2.7, D, CREAM); m.box(0, .45, 0, W + .06, .95, D + .06, GREEN)
    if not far:
        for i in range(26): m.box(-W / 2 + .25 + i * .48, .45, -D / 2 - .045, .03, 2.7, .03, tint(CREAM, .9))
    for i, x in enumerate((-4.9, -2.9, -.9, 1.1, 3.1, 5.1)):
        if i == 2: m.box(x, .45, -D / 2 - .06, 1.15, 2.2, .10, '#7a2620'); continue
        m.box(x, 1.45, -D / 2 - .05, 1.25, 1.25, .10, WHITE); m.box(x, 1.53, -D / 2 - .08, 1.09, 1.09, .08, '#f2a94e', glow=.8, gloss=.5); m.box(x, 1.53, -D / 2 - .125, .05, 1.09, .02, WHITE); m.box(x, 2.05, -D / 2 - .125, 1.09, .05, .02, WHITE)
    for s in (-1, 1):
        m.quad((-W / 2 - .5, 3.05, s * (D / 2 + .5)), (W / 2 + .5, 3.05, s * (D / 2 + .5)), (W / 2 + .5, 4.75, 0), (-W / 2 - .5, 4.75, 0), '#7a2a24', both=True); x = s * W / 2; m.quad((x, 3.1, -D / 2), (x, 3.1, D / 2), (x, 4.7, .02), (x, 4.7, -.02), CREAM, both=True); m.box(x, 1.5, 0, .10, 1.2, 1.1, '#f2a94e', glow=.8)
    m.quad((-W / 2 - .3, 3.05, -D / 2 - .1), (-W / 2 - .3, 2.72, -D / 2 - 2.5), (W / 2 + .3, 2.72, -D / 2 - 2.5), (W / 2 + .3, 3.05, -D / 2 - .1), '#d9d4c6', both=True); [m.rod((x, .45, -D / 2 - 2.35), (x, 2.74, -D / 2 - 2.35), .06, .06, 6, GREEN) for x in np.linspace(-W / 2, W / 2, 6)]
    for x in (-3.6, 3.6): m.box(x, .45, -D / 2 - .75, 1.8, .45, .5, TEAK); m.ball(x, 2.62, -D / 2 - 1.3, .13, '#fff0c4', 8, glow=1)
    m.box(0, 2.78, -D / 2 - 2.52, 4.9, .86, .08, GREEN); board(m, 0, 2.86, 4.6, .72, ('BUNGALOW',), GREEN, CREAM, far, .42, z=-D / 2 - 2.62); m.box(3.9, 4.0, .6, .6, 1.5, .6, '#8a4a38'); return m


# ---------------------------------------------------------------------------------------------------------------- houses
def thatched(far, W=8.6, D=4.4, H=2.25, seed=1, lit=(1, 0, 1), door=GREEN):      # thick white walls, small windows, straw held down by ropes on stone pegs; its front −z
    m = M(20 + seed); w = hue(WHITE, '#d9d3c2', .15); m.box(0, -.6, 0, W, H + .6, D, w); m.box(0, -.6, 0, W + .06, .85, D + .06, '#4b4c4e'); r = D / 2 + .32; n = 8 if not far else 4
    pts = [(r * math.cos(t), H - .22 + 1.95 * math.sin(t) ** .82) for t in np.linspace(0, math.pi, n + 1)]; x0, x1 = -W / 2 - .12, W / 2 + .12; k = 7 if not far else 1
    for (za, ya), (zb, yb) in zip(pts, pts[1:]):
        for i in range(k): a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k; m.quad((a, ya, za), (b, ya, za), (b, yb, zb), (a, yb, zb), hue(STRAW, STRAWD, .25 + .5 * m.R.random()), both=False)
    for x, s in ((x0, -1), (x1, 1)):
        c = (x, H + .5, 0); [m.quad(*((c, (x, ya, za), (x, yb, zb), c) if s > 0 else (c, (x, yb, zb), (x, ya, za), c)), STRAWD, both=True) for (za, ya), (zb, yb) in zip(pts, pts[1:])]
    if not far:
        for i in range(9):
            x = x0 + .4 + (x1 - x0 - .8) * i / 8; [m.rod((x, ya + .03, za), (x, yb + .03, zb), .018, .018, 3, '#6b5a3a') for (za, ya), (zb, yb) in zip(pts, pts[1:])]
        for y_ in (2, 4, 6): z_, h_ = pts[y_]; m.rod((x0, h_ + .04, z_), (x1, h_ + .04, z_), .018, .018, 3, '#6b5a3a')
    for i, x in enumerate((-W * .32, W * .16, W * .36)): m.box(x, .95, -D / 2 - .01, .92, .86, .06, '#55585a'); m.box(x, 1.0, -D / 2 - .035, .78, .74, .06, '#f2a94e' if lit[i] else '#2a3238', glow=.75 * lit[i], gloss=.6); m.box(x, 1.0, -D / 2 - .07, .05, .74, .02, WHITE); m.box(x, 1.35, -D / 2 - .07, .78, .05, .02, WHITE)
    m.box(-W * .08, 0, -D / 2 - .03, 1.0, 1.95, .08, door); m.box(-W * .08, -.05, -D / 2 - .5, 1.4, .12, .9, '#77787a'); [m.box(s * (W / 2 - .55), H + 1.1, 0, .75, 1.25, .75, w) for s in (-1, 1)]; [m.box(s * (W / 2 - .55), H + 2.35, 0, .86, .10, .86, '#55585a') for s in (-1, 1)]
    return m
thing('sn_thatcha', 700, .4)(lambda far: thatched(far)); thing('sn_thatchb', 700, .4)(lambda far: thatched(far, 11.4, 4.6, 2.3, 2, (0, 1, 1), RED))


def farmhouse(far, seed=1, bays=3, lit=(1, 0, 0, 1, 1, 0)):      # two floors, slate roof, white walls, a porch; its front −z
    m = M(30 + seed); W, D, H = 2.9 * bays + 1.2, 6.2, 5.3; w = hue(WHITE, CREAM, (seed % 3) * .3); m.box(0, -.8, 0, W, H + .8, D, w); m.box(0, -.8, 0, W + .06, 1.15, D + .06, '#3f4245'); r = 2.7; o = .28
    for s in (-1, 1): m.quad(*((-s * (W / 2 + o), H - .15, s * (D / 2 + o)), (s * (W / 2 + o), H - .15, s * (D / 2 + o)), (s * (W / 2 + o), H + r, 0), (-s * (W / 2 + o), H + r, 0)), SLATE, both=True); x = s * W / 2; m.quad((x, H - .1, -D / 2), (x, H - .1, D / 2), (x, H + r - .12, .02), (x, H + r - .12, -.02), w, both=True); m.box(s * (W / 2 - .5), H + r - .7, 0, .8, 1.7, 1.1, w); not far and [m.lathe(s * (W / 2 - .5), H + r + 1.0, z, [(.13, 0), (.10, .5)], 7, '#a8613e') for z in (-.28, .28)]
    for i in range(bays):
        x = (i - (bays - 1) / 2) * 2.9
        for j, y in enumerate((.95, 3.25)):
            if j == 0 and i == bays // 2: m.box(x, 0, -D / 2 - .55, 1.7, 2.45, 1.1, w); m.quad((x - 1.0, 2.4, -D / 2), (x - 1.0, 2.4, -D / 2 - 1.3), (x, 3.0, -D / 2 - 1.3), (x, 3.0, -D / 2), SLATE, both=True); m.quad((x + 1.0, 2.4, -D / 2), (x + 1.0, 2.4, -D / 2 - 1.3), (x, 3.0, -D / 2 - 1.3), (x, 3.0, -D / 2), SLATE, both=True); m.box(x, 0, -D / 2 - 1.12, .98, 2.05, .06, (GREEN, RED, '#2f4a6b')[seed % 3]); continue
            q = lit[(i * 2 + j + seed) % 6]; m.box(x, y, -D / 2 - .02, 1.16, 1.42, .06, '#d6d0c0' if w == WHITE else WHITE); m.box(x, y + .06, -D / 2 - .05, .98, 1.28, .05, '#f2a94e' if q else '#2b343b', glow=.75 * q, gloss=.6); m.box(x, y + .06, -D / 2 - .085, .05, 1.28, .02, WHITE); m.box(x, y + .68, -D / 2 - .085, .98, .05, .02, WHITE)
            m.box(x, y, D / 2 + .02, 1.0, 1.3, .06, '#2b343b', gloss=.6)
    for s in (-1, 1): m.box(s * (W / 2 + .02), 3.3, 1.2, .06, 1.2, .9, '#2b343b', gloss=.6); m.box(s * (W / 2 + .02), 1.0, -1.1, .06, 1.2, .9, '#f2a94e', glow=.6, gloss=.6)
    return m
for n_, a_ in (('sn_farma', (1, 3)), ('sn_farmb', (2, 4)), ('sn_farmc', (3, 3))): thing(n_, 900, .4)(lambda far, a=a_: farmhouse(far, *a))


@thing('sn_byre', 700, .4)
def _(far):      # a long low byre, limewashed, slate on it, a cart door and two half doors
    m = M(44); W, D, H = 11.0, 5.0, 2.9; w = '#e9e4d6'; m.box(0, -.8, 0, W, H + .8, D, w); m.box(0, -.8, 0, W + .06, 1.1, D + .06, '#4b4c4e')
    for s in (-1, 1): m.quad((-s * (W / 2 + .25), H - .1, s * (D / 2 + .3)), (s * (W / 2 + .25), H - .1, s * (D / 2 + .3)), (s * (W / 2 + .25), H + 1.9, 0), (-s * (W / 2 + .25), H + 1.9, 0), SLATE, both=True); x = s * W / 2; m.quad((x, H - .05, -D / 2), (x, H - .05, D / 2), (x, H + 1.82, .02), (x, H + 1.82, -.02), w, both=True)
    m.box(-2.6, 0, -D / 2 - .03, 2.5, 2.5, .08, RED); [m.box(x, 0, -D / 2 - .03, 1.0, 1.9, .08, GREEN) for x in (.8, 3.2)]; not far and [m.box(x, .95, -D / 2 - .08, 1.04, .06, .03, '#1d2a24') for x in (.8, 3.2)]; return m


@thing('sn_hut', 500, .3)
def _(far):      # a shooting hut of black boards on the open moor, a stove pipe, one lit window
    m = M(41); W, D, H = 5.6, 3.6, 2.3; m.box(0, -.5, 0, W, H + .5, D, '#2e2f31')
    if not far: [m.box(-W / 2 + .2 + i * .31, 0, -D / 2 - .02, .03, H, .03, '#1f2021') for i in range(18)]
    for s in (-1, 1): m.quad((-s * (W / 2 + .3), H - .08, s * (D / 2 + .3)), (s * (W / 2 + .3), H - .08, s * (D / 2 + .3)), (s * (W / 2 + .3), H + 1.15, 0), (-s * (W / 2 + .3), H + 1.15, 0), '#7b3a30', both=True); x = s * W / 2; m.quad((x, H - .05, -D / 2), (x, H - .05, D / 2), (x, H + 1.1, .02), (x, H + 1.1, -.02), '#2e2f31', both=True)
    m.box(-1.1, 0, -D / 2 - .05, 1.0, 1.95, .08, WHITE); m.box(1.1, .95, -D / 2 - .04, 1.2, .9, .08, WHITE); m.box(1.1, 1.02, -D / 2 - .07, 1.04, .76, .06, '#f2a94e', glow=.85); m.box(1.1, 1.02, -D / 2 - .105, .05, .76, .02, WHITE); m.lathe(1.9, H + .5, .5, [(.09, 0), (.09, 1.3), (.15, 1.32), (.15, 1.5)], 8, '#4a4b4d'); m.box(2.35, 0, -D / 2 - .7, 1.5, .45, .5, TEAK); return m


@thing('sn_tholtan', 420, .4)
def _(far):      # an old crofter's house without its roof: two gables, a hearth open to the sky, stones and nettles in the door
    from britain.kit import SLATE as A, SLATED as B, SLATEL as C
    m = M(43); W, D = 9.0, 4.8
    def side(x0, z0, x1, z1, top, seed, H=3.0):
        L = math.hypot(x1 - x0, z1 - z0); q = M(seed); drystone(q, L, H, far, (A, B, C), .35, top=top, W=.62, thru=False, seed=seed); a = math.atan2(z1 - z0, x1 - x0); c, s = math.cos(a), math.sin(a); V = np.array(q.V); N = np.array(q.N); T = lambda P, o: np.c_[P[:, 0] * c - P[:, 2] * s + o * (x0 + x1) / 2, P[:, 1], P[:, 0] * s + P[:, 2] * c + o * (z0 + z1) / 2]; m.add(T(V, 1), T(N, 0), np.array(q.C), q.I)
    side(W / 2, -D / 2, 1.0, -D / 2, lambda x: .85 - .25 * abs(math.sin(x * 2.1)), 1); side(-.2, -D / 2, -W / 2, -D / 2, lambda x: .62 + .25 * math.sin(x * 1.7), 2); side(-W / 2, D / 2, W / 2, D / 2, lambda x: .80 - .3 * abs(math.sin(x * 1.1 + 1)), 3)
    G_, G2 = hue('#a9a79c', A, .35), hue('#8d8d86', A, .5); h = D / 2 + .32
    for s in (-1, 1):      # the gables: whole, some limewash left on them, a dark hearth inside
        for x, f in ((s * W / 2 - .34, -1), (s * W / 2 + .34, 1)):
            low = [(x, -.6, -h), (x, -.6, h), (x, 2.7, h), (x, 2.7, -h)]; up = [(x, 2.7, -h), (x, 2.7, h), (x, 4.95, .42), (x, 4.95, -.42)]
            for q, c in ((low, G2), (up, G_)): m.quad(*(q if f < 0 else q[::-1]), c)
            y = 0.
            while y < 4.7 and not far:      # its stones, course on course; the limewash hangs on in the middle
                t = m.R.uniform(.24, .36); w = h if y + t < 2.7 else .42 + (h - .42) * max(0., 4.95 - y - t) / 2.25; z = -w
                while z < w - .12:
                    l = min(m.R.uniform(.34, .85), w - z); k = min(1., max(0., .5 + .9 * math.sin(z * 1.3 + s * 2 + f) * math.sin(y * 1.1 + .6) + m.R.uniform(-.18, .18))); c = hue(hue('#6f716c', '#8b8a81', m.R.random()), '#b9b5a6', k * .75); a, b = z + .015, z + l - .015; o = x + f * m.R.uniform(.012, .05); q = [(o, y + .015, a), (o, y + .015, b), (o, y + t - .015, b), (o, y + t - .015, a)]; m.quad(*(q if f < 0 else q[::-1]), c); z += l
                y += t
            if s * f > 0: m.box(x + f * .03, 2.75, .55, .08, .75, .6, '#17181a')      # a loft window
        for z in (-1, 1): a, b = s * W / 2 - .34, s * W / 2 + .34; m.quad((a, -.6, z * h), (b, -.6, z * h), (b, 2.7, z * h), (a, 2.7, z * h), G2, both=True); m.quad((a, 2.7, z * h), (b, 2.7, z * h), (b, 4.95, z * .42), (a, 4.95, z * .42), C, both=True)
        m.box(s * W / 2, 4.9, 0, .8, .85, .9, G2)
    m.box(W / 2 - .42, .1, 0, .3, 1.1, 1.3, '#1d1e20'); [lump(m, (m.R.uniform(-1.5, 2.5), .05, -D / 2 - m.R.uniform(.5, 1.6)), (.34, .26, .3), 40 + i, 6, hue(A, C, m.R.random()), None, .2) for i in range(7 if not far else 0)]; return m


@thing('sn_peat', 160, .3)
def _(far):      # turf cut and stacked to dry, a low bank of black peat behind it
    m = M(42); R = m.R
    for (cx, cz) in ((-1.5, 0), (1.1, .5)):
        for j in range(6 if not far else 3):
            n = (11 - j * 2) if not far else (4 - j)
            for i in range(n): a = i / n * 6.283 + j; r = (.78 - j * .13); m.box(cx + math.cos(a) * r, j * (.17 if not far else .34), cz + math.sin(a) * r, .36 if not far else .8, .16 if not far else .33, .20 if not far else .6, hue('#33261d', '#54402f', R.random()), yaw=-a + 1.57)
    for i in range(14 if not far else 0): m.box(R.uniform(-3, 3), 0, R.uniform(-1.7, -1.0), .36, .12, .2, hue('#33261d', '#54402f', R.random()), yaw=R.uniform(0, 3))
    return m


# ---------------------------------------------------------------------------------------------------------------- small finds
def ram(m, far, k=1.):      # a Loaghtan ram, moorit brown, four horns; faces −z
    n = 11 if not far else 7; W_, D_, F_, Hn = '#6b472f', '#4c3221', '#3c281b', '#cdbb92'; y = .80 * k
    lump(m, (0, y, .05 * k), (.36 * k, .36 * k, .62 * k), 60, n + 3, W_, None, .08); lump(m, (0, y + .14 * k, -.40 * k), (.27 * k, .29 * k, .29 * k), 61, n, hue(W_, D_, .3), None, .09)
    if not far:
        for i in range(20): a, z = m.R.uniform(-2.4, 2.4), m.R.uniform(-.44, .54); lump(m, (math.sin(a) * .31 * k, y + .05 * k + math.cos(a) * .27 * k, z * k), (.12 * k, .10 * k, .13 * k), 70 + i, 6, hue(W_, D_, m.R.random()), None, .2)
    hy, hz = y + .44 * k, -.78 * k; m.rod((0, y + .16 * k, -.50 * k), (0, hy, hz + .10 * k), .18 * k, .12 * k, n, W_); m.ball(0, hy, hz, .125 * k, F_, n); m.rod((0, hy, hz), (0, hy - .13 * k, hz - .25 * k), .11 * k, .07 * k, n, F_); m.ball(0, hy - .13 * k, hz - .25 * k, .072 * k, tint(F_, .8), 7)
    for s in (-1, 1):
        for pts, r in ((((.05, .09, .02), (.12, .34, .02), (.22, .56, .14), (.30, .70, .30)), .045), (((.10, .05, .03), (.30, .10, .08), (.42, -.06, .04), (.38, -.24, -.08), (.27, -.30, -.18)), .042)):
            for i in range(len(pts) - 1): m.rod(*[(s * p[0] * k, hy + p[1] * k, hz + p[2] * k) for p in pts[i:i + 2]], r * (1 - .20 * i) * k, r * (1 - .20 * (i + 1)) * k, 6, Hn)
        m.rod((s * .10 * k, hy + .01 * k, hz + .04 * k), (s * .24 * k, hy - .03 * k, hz + .09 * k), .035 * k, .012 * k, 4, F_); m.ball(s * .085 * k, hy + .02 * k, hz - .08 * k, .02 * k, '#d9b45a', 5)
        for z, dz in ((-.34, -.03), (.40, .04)): m.rod((s * .17 * k, y - .15 * k, z * k), (s * .17 * k, 0, (z + dz) * k), .065 * k, .042 * k, 6, D_)


@thing('sn_ram', 260, .1)
def _(far): m = M(50); ram(m, far, 1.35); return m
@thing('sn_ramrock', 320, .6)
def _(far):      # he stands on a block of slate, over life size, against the sky
    m = M(51); lump(m, (0, .55, .1), (1.9, 1.15, 1.5), 5, 14 if not far else 8, '#5d646a', None, .16); lump(m, (1.5, .15, -.5), (.9, .6, .8), 6, 10, '#51585e', None, .16); lump(m, (-1.4, .1, .7), (.8, .5, .9), 7, 10, '#687077', None, .16); q = M(50); ram(q, far, 1.7); m.add(np.array(q.V) + [0, 1.58, 0], np.array(q.N), np.array(q.C), q.I); return m


@thing('sn_cat', 90, .05)
def _(far):      # a cat without a tail, sitting; faces −z
    m = M(52); n = 10 if not far else 6; k = 1.7; C, B = '#c98a4a', '#f0e6d4'; lump(m, (0, .15 * k, .05 * k), (.10 * k, .17 * k, .12 * k), 1, n, C, None, .03); lump(m, (0, .11 * k, .13 * k), (.12 * k, .11 * k, .12 * k), 2, n, C, None, .03); m.ball(0, .22 * k, -.045 * k, .070 * k, B, n); m.ball(0, .355 * k, -.05 * k, .082 * k, C, n); m.ball(0, .335 * k, -.118 * k, .036 * k, B, 6)
    for s in (-1, 1): m.lathe(s * .045 * k, .412 * k, -.045 * k, [(.034 * k, 0), (.001, .062 * k)], 4, C); m.rod((s * .045 * k, .16 * k, -.05 * k), (s * .042 * k, 0, -.085 * k), .034 * k, .026 * k, 6, B); m.ball(s * .034 * k, .365 * k, -.118 * k, .012 * k, '#5a8a3a', 5); m.ball(s * .05 * k, .02 * k, -.11 * k, .028 * k, B, 6)
    return m


@thing('sn_giant', 700, 1.5)
def _(far):      # a tower of slate that the wind has cut into a cloaked man, 17 m high; he looks along −z
    m = M(53); s = 26 if not far else 12; R = np.random.default_rng(9); prof = [(4.2, -2), (3.9, 1), (3.5, 4), (3.2, 7), (3.05, 9.6), (3.2, 11.2), (2.75, 12.2), (1.55, 12.9), (1.42, 13.6), (1.62, 14.8), (1.35, 16.0), (.75, 16.9), (.1, 17.3)]; V = []
    for j, (r, h) in enumerate(prof):
        for i in range(s):
            a = i / s * 6.283; fold = 1 + .10 * math.sin(a * 7 + h * .10) * (h < 12) + .05 * math.sin(a * 13 + 1); f = math.cos(a + 1.5708); q = r * fold * (1 + .05 * R.uniform(-1, 1)); x, z = math.cos(a) * q * (1.12 if h < 12 else .95), math.sin(a) * q * .82 - (.55 if h > 12.5 else 0) - h * .035
            if 13.2 < h < 16.4 and math.sin(a) < -.55: z += .95 * (-math.sin(a) - .55) / .45      # (the hood's hollow)
            V.append((x, h, z))
    for j in range(len(prof) - 1):
        for i in range(s): a, b, c, d = V[j * s + i], V[j * s + (i + 1) % s], V[(j + 1) * s + (i + 1) % s], V[(j + 1) * s + i]; hood = 13 < prof[j][1] < 16.2 and math.sin((i + .5) / s * 6.283) < -.6; m.quad(b, a, d, c, tint(hue('#5b6268', '#474d53', R.random()), .35 if hood else 1))
    m.rod((2.9, -1, -2.6), (3.2, 15.2, -2.9), .42, .30, 9, '#4d545a'); lump(m, (3.0, 9.4, -2.6), (.9, .8, .8), 3, 9, '#5b6268', None, .15)
    for i in range(9): a = i * .7; lump(m, (math.cos(a) * 5.0, 0, math.sin(a) * 4.4), (1.5, 1.1, 1.3), 30 + i, 9, '#596067', None, .18)
    return m


# ---------------------------------------------------------------------------------------------------------------- the inn's yard, the town
@thing('sn_bulbs', 260, 0)
def _(far):      # 9 m of lamps on a string between two posts, along x
    m = M(60); [m.rod((x, -.3, 0), (x, 3.7, 0), .05, .045, 6, WHITE) for x in (-4.5, 4.5)]; n = 13; p = [(x, 3.62 - 1.0 * (1 - (x / 4.5) ** 2), 0) for x in np.linspace(-4.5, 4.5, n)]; [m.rod(a, b, .012, .012, 3, BLACK) for a, b in zip(p, p[1:])]; [m.ball(x, y - .11, z, .095, ('#ffe2a0', '#ffd070', '#fff0c8')[i % 3], 7 if not far else 4, glow=1) for i, (x, y, z) in enumerate(p[1:-1])]; return m


@thing('sn_table', 90, .1)
def _(far): m = M(61); m.box(0, .74, 0, 2.0, .06, .8, TEAKL); [m.box(0, .44, z, 2.0, .05, .28, TEAKL) for z in (-.72, .72)]; [m.rod((x, 0, s * .8), (x, .76, s * .2), .04, .04, 4, TEAK) for x in (-.75, .75) for s in (-1, 1)]; [m.lathe(x, .80, z, [(.045, 0), (.05, .15)], 7, '#c98a2e', .15, .6) for x, z in ((-.6, .15), (.1, -.2), (.7, .1))]; m.lathe(0, .80, .1, [(.06, 0), (.06, .10), (.03, .12), (.001, .20)], 7, '#ffd070', 1); return m


@thing('sn_lamp', 420, .3)
def _(far): m = M(63); s = 7 if not far else 4; m.lathe(0, -.3, 0, [(.16, 0), (.16, .9), (.075, 1.0), (.06, 4.0), (.10, 4.05)], s, '#26332f'); m.rod((-.35, 3.75, 0), (.35, 3.75, 0), .025, .025, 4, '#26332f'); m.lathe(0, 3.78, 0, [(.10, 0), (.22, .52)], 6, '#ffe2a0', 1, .5); m.lathe(0, 4.30, 0, [(.27, 0), (.10, .20), (.03, .36)], 6, '#26332f'); return m


@thing('sn_innsign', 260, .3)
def _(far): m = M(62); m.rod((0, 0, 0), (0, 4.4, 0), .09, .08, 7, WHITE); m.box(0, 4.35, 0, .2, .1, .2, BLACK); board(m, 0, 2.75, 3.6, 1.45, ('Creg-ny-Baa',), '#213a30', GOLD, far, .44, z=-.16, edge=GOLD); [m.ball(x, 4.36, -.35, .09, '#fff0c8', 7, glow=1) for x in (-1.3, 1.3)]; return m


def seafront(far, seed=1):      # 58 m of the front at Douglas: tall boarding houses side by side, bay windows from cellar to roof, white, cream, rose and blue; its front −z
    m = M(70 + seed); cols = ['#f4f0e6', '#efe2c4', '#e9cfc4', '#cfdbe2', '#f1ead6', '#dfe3d2']; x = -29.
    for i in range(8):
        w, H, D, c = 7.25, 15.5 + (i * 7 + seed) % 3 * 1.4, 11, cols[(i * 5 + seed) % 6]; cx = x + w / 2; m.box(cx, -3, 0, w, H + 3, D, c); m.box(cx - 1.55, -1, -D / 2 - .7, 2.9, H, 1.4, hue(c, '#ffffff', .35)); m.quad((x, H, -D / 2 - .3), (x + w, H, -D / 2 - .3), (x + w, H + 2.6, 0), (x, H + 2.6, 0), SLATE, both=True); m.quad((x + w, H, D / 2), (x, H, D / 2), (x, H + 2.6, 0), (x + w, H + 2.6, 0), SLATE, both=True)
        for s in (0, w): m.quad((x + s, H, -D / 2), (x + s, H, D / 2), (x + s, H + 2.6, .02), (x + s, H + 2.6, -.02), c, both=True)
        m.box(cx - 1.55, H - 1, -D / 2 - .5, 2.6, 2.2, 1.2, hue(c, '#ffffff', .35)); m.quad((cx - 3.0, H + 1.2, -D / 2 - 1.2), (cx - .1, H + 1.2, -D / 2 - 1.2), (cx - .7, H + 2.6, -1.5), (cx - 2.4, H + 2.6, -1.5), SLATE, both=True); m.box(x + .3, H + 1.6, 1.2, .8, 2.4, 1.6, c)
        for j in range(5):
            y = .6 + j * 3.05
            for q, X in enumerate((cx - 1.8, cx + 1.8)): m.box(X, y + .1, D / 2 + .03, 1.1, 1.6, .06, '#f2a94e' if (i + j * 3 + q * 2 + seed) % 4 == 0 else '#38444c', glow=.9 if (i + j * 3 + q * 2 + seed) % 4 == 0 else 0, gloss=.5)      # (the back)
            for q, X in enumerate((cx - 1.55, cx + 1.75)): on = (i * 3 + j * 5 + q * 7 + seed) % 5 < 3; m.box(X, y, -D / 2 - (1.42 if q == 0 else .03), 1.9 if q == 0 else 1.15, 1.75, .06, '#f2a94e' if on else '#38444c', glow=.9 if on else 0, gloss=.5)
        x += w
    return m
for i_ in (1, 2, 3): thing(f'sn_front{i_}', 5200, 1.)(lambda far, s=i_: seafront(far, s))


def row(far, seed=1):      # a street of eight small houses, two floors, 44 m; seen from afar, both sides alike
    m = M(90 + seed); cols = ['#f4f0e6', '#efe2c4', '#e3e6e2', '#ecd9cb', '#dfe5ea']; w = 5.5; x = -22.; D, H = 8., 5.6
    for i in range(8):
        c = cols[(i * 3 + seed) % 5]; cx = x + w / 2; h = H + (i * 5 + seed) % 3 * .35; m.box(cx, -4, 0, w, h + 4, D, c); m.quad((x, h, -D / 2 - .2), (x + w, h, -D / 2 - .2), (x + w, h + 2.4, 0), (x, h + 2.4, 0), SLATE, both=True); m.quad((x + w, h, D / 2 + .2), (x, h, D / 2 + .2), (x, h + 2.4, 0), (x + w, h + 2.4, 0), SLATE, both=True); m.box(x + .5, h + 1.2, 0, .8, 2.2, 1.0, c)
        for s in (0, w): m.quad((x + s, h, -D / 2), (x + s, h, D / 2), (x + s, h + 2.35, .02), (x + s, h + 2.35, -.02), c, both=True)
        for sd in (-1, 1):
            for q, (X, y) in enumerate(((cx - 1.3, 3.3), (cx + 1.3, 3.3), (cx + 1.3, .8))): on = (i * 3 + q * 2 + sd + seed) % 5 < 2; m.box(X, y, sd * (D / 2 + .02), 1.1, 1.35, .06, '#f2a94e' if on else '#36424a', glow=.9 if on else 0, gloss=.5)
            m.box(cx - 1.3, 0, sd * (D / 2 + .02), 1.0, 2.1, .06, (GREEN, RED, '#2f4a6b')[(i + seed) % 3])
        x += w
    return m
for i_ in (1, 2): thing(f'sn_row{i_}', 4000, 1.)(lambda far, s=i_: row(far, s))


@thing('sn_street', 2600, 1.)
def _(far):      # 24 m of a street in Douglas as it lies on its slope: asphalt, kerbs, pavements, a garden wall on both sides, a lamp and its light
    m = M(83); L = 24.6; m.box(0, -1.6, 0, L, 1.66, 6.2, '#3c3e42')
    for s in (-1, 1): m.box(0, -1.6, s * 4.0, L, 1.78, 1.8, '#8d8a82'); m.box(0, -1.6, s * 5.05, L, 2.55, .3, '#b7b0a0')
    m.box(0, .06, 3.3, 6.5, .03, 3.0, '#d9a45a', glow=.35); m.box(4, .06, -3.3, 6.5, .03, 3.0, '#d9a45a', glow=.35)
    m.lathe(0, 0, 4.6, [(.09, 0), (.06, 4.6)], 5, '#26332f'); m.lathe(0, 4.5, 4.6, [(.18, 0), (.30, .55), (.02, .8)], 6, '#ffe2a0', 1); return m


@thing('sn_lighthouse', 6000, 1.)
def _(far): m = M(80); s = 18 if not far else 10; m.lathe(0, -2, 0, [(3.3, 0), (3.1, 3), (2.4, 18), (2.4, 18.2), (3.1, 18.6), (3.1, 19.1)], s, WHITE); m.lathe(0, 17.1, 0, [(1.7, 0), (1.7, 2.6)], s, '#fff2c0', 1, .7); m.lathe(0, 19.7, 0, [(2.1, 0), (1.5, 1.0), (.2, 1.7), (.2, 2.4)], s, '#2b2f33'); m.box(9, -2, 2, 9, 6, 6, WHITE); m.quad((4.3, 4, -1.2), (13.7, 4, -1.2), (13.7, 6.2, 2), (4.3, 6.2, 2), SLATE, both=True); m.quad((4.3, 4, 5.2), (13.7, 4, 5.2), (13.7, 6.2, 2), (4.3, 6.2, 2), SLATE, both=True); [m.box(x, .4, -1.04, 1, 1.4, .06, '#f2a94e', glow=.9) for x in (6.5, 9, 11.5)]; return m


def ferry(l):      # the evening boat, 92 m, white over dark blue, all its windows lit; bow −z
    m = M(90); L, W = 92., 15.; hull = '#1d3350'; Z = [(-46, 0.2), (-38, 4.4), (-26, 7.0), (0, 7.5), (30, 7.5), (44, 6.6), (46, 5.8)]
    for (za, wa), (zb, wb) in zip(Z, Z[1:]):
        for s in (-1, 1): p = [(s * wa * .86, -2, za), (s * wb * .86, -2, zb), (s * wb, 6.2, zb), (s * wa, 6.2 + (1.6 if za < -40 else 0), za)]; m.quad(*(p if s < 0 else p[::-1]), hull, gloss=.3); m.quad(*[(q[0] * 1.004, q[1], q[2]) for q in ([(s * wa, 5.4, za), (s * wb, 5.4, zb), (s * wb, 6.4, zb), (s * wa, 6.4, za)][::1 if s < 0 else -1])], WHITE)
        m.quad((-wa, 6.2, za), (-wb, 6.2, zb), (wb, 6.2, zb), (wa, 6.2, za), '#b9b4a6', both=True)
    m.quad((-5.8, -2, 46), (5.8, -2, 46), (5.8, 6.2, 46), (-5.8, 6.2, 46), hull, both=True)
    for y, z0, z1, w in ((6.2, -26, 42, 13.6), (9.1, -22, 38, 12.8), (12.0, -18, 24, 11.4)):
        m.box(0, y, (z0 + z1) / 2, w, 2.8, z1 - z0, WHITE); k = int((z1 - z0) / 3.1)
        for i in range(k): [m.box(s * (w / 2 + .02), y + .95, z0 + 1.6 + i * 3.1, .06, 1.05, 1.9, '#ffd690', glow=.95) for s in (-1, 1)]
    m.box(0, 14.8, -13, 12.6, 2.6, 6, WHITE); m.box(0, 15.7, -16.03, 11.8, 1.2, .08, '#ffe3ae', glow=.6); [m.lathe(0, 14.6, z, [(2.6, 0), (2.4, 4.6), (2.4, 5.0), (2.2, 6.6)], 14, c) for z, c in ((8, RED),)]; m.lathe(0, 19.4, 8, [(2.32, 0), (2.25, 1.8)], 14, BLACK); m.rod((0, 17, -13), (0, 24, -12), .18, .08, 5, WHITE); m.ball(0, 24, -12, .4, '#fff6dc', 6, glow=1); return m


def main():
    import gzip
    from pack_kit import pack
    A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); out = P('models/snaefell/road.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'the Isle of Man’s mountain road: tools/snaefell/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    from linncove.kit import SCALE, pack as placed
    B = {}
    for n, f in {'sn_tramcar': tramcar, 'sn_ferry': ferry}.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): B[n + tail] = placed(f(min(1, l)))
    o2 = P('models/snaefell/tram.json'); json.dump({'format': json.load(open(P('models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'the mountain tram and the evening boat: tools/snaefell/kit.py', 'assets': B}, open(o2, 'w'), ensure_ascii=False, separators=(',', ':'))
    for o in (out, o2): print(os.path.relpath(o, ROOT), os.path.getsize(o) // 1024, 'KB,', len(gzip.compress(open(o, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()}, {k: v['triangles'] for k, v in B.items()})


if __name__ == '__main__': main()
