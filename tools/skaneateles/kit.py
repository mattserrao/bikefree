#!/usr/bin/env python3
"""[skaneateles treatment, 24 Dec 2026] What stands in the village and round the lake, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/linncove/kit.py): the blue inn, the gazebo with its band,
the long white pier, brick shops with finished sides, a stone church, the columned houses on the shore, fences, hedges and walls, docks and boathouses, the vineyard's tasting barn, a dairy farm, apple trees, sunflowers, the sugarhouse.
  python3 tools/skaneateles/kit.py [-v]      → models/skaneateles/street.json (one draw) and models/skaneateles/boats.json (placed or moving)      a model's front is −z; y up; metres"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools')]
from linncove import kit as L
from linncove.kit import window, column, balustrade, slope, person, hull, hue, R01
from pittsburgh_kit import M, two, rgb
from paris.street_kit import face, tint, write
P = lambda *a: os.path.join(ROOT, *a)
hexed_ = lambda c, k: tint(c, k)
EXTRA, GLOW, REACH, FOOT, BOATS = {}, {}, {}, {}, {}
WHITE, CREAM, SHADE, STONE, STONED = '#f3f1ea', '#e6e2d6', '#cfcabc', '#9a958a', '#75716a'
BLUE, BLUED, NAVY, SLATE, SLATED = '#86a9c4', '#6c8fab', '#24405e', '#5b6266', '#454b4f'
BRICK, BRICKD, RED, REDD, GRASS, LEAF, WOOD, DECK = '#a4543e', '#7f3e2e', '#a5382b', '#7d291f', '#5a7a34', '#4a6d30', '#8a6a4a', '#b5aa98'
FLOW = ['#d8344a', '#f2a3b8', '#f6f1e6', '#f0b93a', '#8a62b8', '#5f86d0']


def thing(name, reach=110, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
def boat(name):
    def f(fn): BOATS[name] = fn; return fn
    return f


# ------------------------------------------------------------------------------------------------ walls, roofs, leaves
def clap(m, x, y, z, w, h, d, col, far, step=.34):      # a block in painted boards
    m.box(x, y, z, w, h, d, col)
    if far: return
    dk = tint(col, .86)
    for k in range(1, int(h / step)):
        yy = y + k * step; a, b, c, e = x - w / 2, x + w / 2, z - d / 2 - .006, z + d / 2 + .006
        m.quad((b, yy, c), (a, yy, c), (a, yy + .035, c), (b, yy + .035, c), dk); m.quad((a, yy, e), (b, yy, e), (b, yy + .035, e), (a, yy + .035, e), dk); m.quad((a - .006, yy, c), (a - .006, yy, e), (a - .006, yy + .035, e), (a - .006, yy + .035, c), dk); m.quad((b + .006, yy, e), (b + .006, yy, c), (b + .006, yy + .035, c), (b + .006, yy + .035, e), dk)
def corners(m, x, y, z, w, h, d, col=WHITE, t=.24): [m.box(x + a * w / 2, y, z + b * d / 2, t, h, t, col) for a in (-1, 1) for b in (-1, 1)]
def gable(m, x, y, z, w, d, r, wall, roof, far, over=.45, rows=9, front=True):      # ridge along z when front (the gable looks at the road), else along x
    dk = tint(roof, .78)
    if front:
        for sd in (-1, 1): m.add([(x - w / 2, y, z + sd * d / 2), (x + w / 2, y, z + sd * d / 2), (x, y + r, z + sd * d / 2)], [(0, 0, sd)] * 3, rgb(wall), [0, 1, 2, 0, 2, 1])
        k = over * r / (w / 2)
        for sx in (-1, 1): a, b = (z - d / 2 - over, z + d / 2 + over) if sx > 0 else (z + d / 2 + over, z - d / 2 - over); slope(m, (x + sx * (w / 2 + over), y - k, a), (x + sx * (w / 2 + over), y - k, b), (x, y + r, b), (x, y + r, a), roof, dk, far, rows)
        for sd in (-1, 1):
            for sx in (-1, 1): e = z + sd * (d / 2 + over); m.quad((x + sx * (w / 2 + over), y - k - .22, e), (x, y + r - .2, e), (x, y + r + .06, e), (x + sx * (w / 2 + over), y - k + .06, e), WHITE, both=True)
    else:
        for sd in (-1, 1): m.add([(x + sd * w / 2, y, z - d / 2), (x + sd * w / 2, y, z + d / 2), (x + sd * w / 2, y + r, z)], [(sd, 0, 0)] * 3, rgb(wall), [0, 1, 2, 0, 2, 1])
        k = over * r / (d / 2)
        for sz in (-1, 1): a, b = (x + w / 2 + over, x - w / 2 - over) if sz > 0 else (x - w / 2 - over, x + w / 2 + over); slope(m, (a, y - k, z + sz * (d / 2 + over)), (b, y - k, z + sz * (d / 2 + over)), (b, y + r, z), (a, y + r, z), roof, dk, far, rows)
        for sd in (-1, 1):
            for sz in (-1, 1): e = x + sd * (w / 2 + over); m.quad((e, y - k - .22, z + sz * (d / 2 + over)), (e, y + r - .2, z), (e, y + r + .06, z), (e, y - k + .06, z + sz * (d / 2 + over)), WHITE, both=True)
def hip(m, x, y, z, w, d, r, roof, far, over=.6, tx=None, tz=0., rows=12):      # four slopes to a ridge or a small flat top
    dk = tint(roof, .78); ex, ez = w / 2 + over, d / 2 + over; tx = max(.02, w / 2 - d / 2) if tx is None else tx; tz = max(tz, .02); m.box(x, y - .3, z, w + 2 * over - .1, .3, d + 2 * over - .1, WHITE)
    c = lambda sx, sz: (x + sx * ex, y, z + sz * ez); t = lambda sx, sz: (x + sx * tx, y + r, z + sz * tz)
    slope(m, c(-1, -1), c(1, -1), t(1, -1), t(-1, -1), roof, dk, far, rows); slope(m, c(1, 1), c(-1, 1), t(-1, 1), t(1, 1), roof, dk, far, rows); slope(m, c(1, -1), c(1, 1), t(1, 1), t(1, -1), roof, dk, far, rows); slope(m, c(-1, 1), c(-1, -1), t(-1, -1), t(-1, 1), roof, dk, far, rows)
def leafs(m, x, y, z, rx, ry, rz, n, far, col, s=.12, heads=(), core=.8):      # a leafy mass: a dark core, small leaves all round it, flowers among them
    k = 1 if not far else 2.2; seg = 8 if not far else 5; q = len(m.V); m.lathe(x, y, z, [(.02, -ry * core), (rx * .72 * core, -ry * .6 * core), (rx * core, 0), (rx * .74 * core, ry * .62 * core), (.02, ry * core)], seg, tint(col, .78))
    for i in range(q, len(m.V)): m.V[i] = np.array([m.V[i][0], m.V[i][1], z + (m.V[i][2] - z) * rz / rx])
    for i in range((n * 3 // 2 if heads else n) if not far else max(6, n // 6)):
        v = m.R.normal(size=3); v /= np.linalg.norm(v); f = heads and i % 5 < 3; c = np.array([x, y, z]) + v * [rx, ry, rz] * ((.96 + .10 * m.R.random()) if f else (.84 + .2 * m.R.random())); u = np.cross(v, m.R.normal(size=3)); u /= np.linalg.norm(u); w = np.cross(v, u); t = s * k * (.75 + .5 * m.R.random()); cc = rgb(heads[(i // 5) % len(heads)]) * (.86 + .2 * m.R.random()) if f else rgb(col) * (.72 + .5 * m.R.random() + .15 * v[1])
        if f and not far: q = [c + (u * math.cos(g) + w * math.sin(g)) * t * .62 for g in np.linspace(0, 6.283, 6, endpoint=False)]; m.add([c + v * t * .35] + q, [v] * 7, np.array([cc * 1.08] + [cc] * 6), [j for g in range(6) for j in (0, 1 + g, 1 + (g + 1) % 6, 0, 1 + (g + 1) % 6, 1 + g)])
        else: t = t * (.8 if f else 1); m.add([c - u * t, c - w * t, c + u * t, c + w * t], [v] * 4, cc, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
def chimney(m, x, y, z, h, w=.9, d=.7): m.box(x, y, z, w, h, d, BRICK); m.box(x, y + h, z, w + .2, .18, d + .2, tint(BRICK, .8))
def rowwin(m, xs, y, z, w, h, far, sd=-1, **o): [window(m, x, y, z, w, h, far, sd, 0, **o) for x in xs]
def sidewin(m, x, y, zs, w, h, far, sd, **o): [window(m, x, y, z, w, h, far, sd, 1, **o) for z in zs]
def flowerbox(m, x, y, z, w, far):
    m.box(x, y, z, w, .2, .26, WHITE)
    for i in range(int(w * (9 if not far else 2))): m.ball(x - w / 2 + w * m.R.random(), y + .26 + .1 * m.R.random(), z - .08 + .1 * m.R.random(), .085 if not far else .17, FLOW[i % 3] if i % 4 else LEAF, 5 if not far else 4)


# ------------------------------------------------------------------------------------------------ the village
@thing('inn', 900, 0)
def inn(far):      # the blue inn: three tall storeys of blue boards, white trim, a porch of two floors along the whole front, a hipped roof with dormers and a glazed cupola
    m = M(4); W, D, G, H = 29., 14., .9, 10.4; yb = G + 3.7; yt = yb + 3.5; z = -D / 2; V = 3.8
    m.box(0, -2.6, 0, W + .3, 2.6 + G, D + .3, STONE); clap(m, 0, G, 0, W, H, D, BLUE, far); corners(m, 0, G, 0, W, H, D, WHITE, .42)
    for y in (yb, yt): m.box(0, y - .05, 0, W + .12, .30, D + .12, WHITE)
    xs = [-12.6, -9.6, -6.6, -3.6, 3.6, 6.6, 9.6, 12.6]; o = dict(shut=NAVY)
    for sd in (-1, 1):
        rowwin(m, xs, G + .75, sd * D / 2, 1.2, 2.1, far, sd, **o); rowwin(m, xs + [0], yb + .7, sd * D / 2, 1.2, 2.0, far, sd, **o); rowwin(m, xs + [0], yt + .65, sd * D / 2, 1.2, 1.7, far, sd, **o); sidewin(m, sd * W / 2, G + .75, (-4.6, 0, 4.6), 1.2, 2.1, far, sd, **o); sidewin(m, sd * W / 2, yb + .7, (-4.6, 0, 4.6), 1.2, 2.0, far, sd, **o); sidewin(m, sd * W / 2, yt + .65, (-4.6, 0, 4.6), 1.2, 1.7, far, sd, **o)
    m.box(0, G, z - .08, 2.6, 3.1, .12, WHITE); [m.box(q, G, z - .16, .95, 2.6, .06, '#8a2a24') for q in (-.55, .55)]
    # the porch, both floors
    m.box(0, G - .3, z - V / 2, W + 1.2, .3, V, DECK); m.box(0, -2.4, z - V / 2 + .2, W + .8, 2.4 + G - .3, V - .4, STONED); m.box(0, yb - .1, z - V / 2, W + 1.2, .34, V + .1, WHITE); m.box(0, yt - .1, z - V / 2, W + 1.7, .42, V + .6, WHITE); m.quad((W / 2 + .9, yt + .32, z - V - .3), (-W / 2 - .9, yt + .32, z - V - .3), (-W / 2 - .9, yt + .75, z), (W / 2 + .9, yt + .75, z), SLATE, both=True)
    px = [-14.4, -11.2, -8.0, -4.9, -2.0, 2.0, 4.9, 8.0, 11.2, 14.4]
    for x in px: column(m, x, G, z - V + .3, yb - G - .1, .17, far); column(m, x, yb + .22, z - V + .3, yt - yb - .32, .14, far)
    for a, b in ((-14.4, -2.0), (2.0, 14.4)): balustrade(m, (a, z - V + .3), (b, z - V + .3), G, far, .85)
    balustrade(m, (-14.4, z - V + .3), (14.4, z - V + .3), yb + .22, far, .85)
    for k in range(5): m.box(0, G - .18 * (k + 1), z - V - .2 - .34 * k, 4.2, .18, .38, CREAM)
    for a, b in zip(px, px[1:]):
        if b - a > 2 and a != -2.0: flowerbox(m, (a + b) / 2, G + .86, z - V + .18, 1.9, far); m.ball((a + b) / 2, yt - .75, z - V + .35, .34 if not far else .3, FLOW[int(abs(a)) % 3], 8 if not far else 5)
    if not far:
        for x in (-12.8, -9.6, -6.4, 6.4, 9.6, 12.8): m.box(x, G + .45, z - 1.5, .62, .06, .6, WHITE); m.box(x, G + .5, z - 1.2, .62, .8, .06, WHITE); [m.box(x + q, G + .05, z - 1.5, .05, .75, .7, WHITE) for q in (-.31, .31)]
    m.box(0, yb + .42, z - V - .02, 6.6, .66, .10, NAVY); write(m, 'THE LAKE INN', 0, yb + .54, z - V - .085, .42, '#f4e6b8', most=6)
    hip(m, 0, G + H + .3, 0, W, D, 4.4, SLATE, far, .8, 7.2, 1.7); ry = G + H + 4.7
    for sd in (-1, 1):
        for x in (-8.5, 0, 8.5): m.box(x, G + H + .9, sd * (D / 2 - 1.9), 2.3, 1.9, 2.6, BLUE); window(m, x, G + H + 1.15, sd * (D / 2 - .6), 1.1, 1.35, far, sd); gable(m, x, G + H + 2.8, sd * (D / 2 - 2.0), 2.5, 2.9, .95, BLUE, SLATE, max(1, far), .22, 4)
    m.box(0, ry - .1, 0, 14.6, .25, 3.6, WHITE); m.box(0, ry + .1, 0, 2.9, 2.2, 2.9, WHITE)
    for sd in (-1, 1): rowwin(m, (-.7, .7), ry + .5, sd * 1.45, .9, 1.4, far, sd); sidewin(m, sd * 1.45, ry + .5, (-.7, .7), .9, 1.4, far, sd)
    hip(m, 0, ry + 2.5, 0, 2.9, 2.9, 1.5, SLATE, max(1, far), .35, .02, .02, 4); m.rod((0, ry + 4, 0), (0, ry + 7.2, 0), .06, .04, 5, WHITE); flag(m, 0, ry + 6.0, 0, 1.9, far)
    for x in (-10.5, 10.5): chimney(m, x, G + H + 1.6, 2.2, 5.0, 1.3, .9)
    return m
def flag(m, x, y, z, w, far):      # the country's flag, blown toward +x
    h = w * .56; n = 7 if not far else 3; y0 = y
    for i in range(n): a = y0 + h * i / n; b = y0 + h * (i + 1) / n; m.quad((x, a, z), (x + w * .5, a + .02, z + .10), (x + w * .5, b + .02, z + .10), (x, b, z), '#b22234' if i % 2 == 0 else '#f4f2ec', both=True); m.quad((x + w * .5, a + .02, z + .10), (x + w, a - .05, z - .06), (x + w, b - .05, z - .06), (x + w * .5, b + .02, z + .10), '#b22234' if i % 2 == 0 else '#f4f2ec', both=True)
    m.quad((x, y0 + h * .44, z - .015), (x + w * .42, y0 + h * .44 + .02, z + .07), (x + w * .42, y0 + h + .02, z + .07), (x, y0 + h, z - .015), '#3c3b6e', both=True); m.quad((x, y0 + h * .44, z + .015), (x + w * .42, y0 + h * .44 + .02, z + .10), (x + w * .42, y0 + h + .02, z + .10), (x, y0 + h, z + .015), '#3c3b6e', both=True)
@thing('flagpole', 420, .5)
def flagpole(far): m = M(2); m.lathe(0, 0, 0, [(.5, 0), (.5, .35), (.12, .4)], 10, STONE); m.rod((0, .3, 0), (0, 12.5, 0), .09, .05, 8 if not far else 4, WHITE); m.ball(0, 12.6, 0, .16, '#d8b04a', 8, gloss=.6); flag(m, 0, 10.4, 0, 3.4, far); return m


@thing('gazebo', 700, .8)
def gazebo(far):      # eight white posts under a shingled bell of a roof, a band inside: tuba, trumpet, clarinet, drum
    m = M(7); R_, n = 4.3, 8; A = [(math.cos(math.pi / 8 + k * math.pi / 4) * R_, math.sin(math.pi / 8 + k * math.pi / 4) * R_) for k in range(9)]; G = 1.05
    m.lathe(0, -1.2, 0, [(R_ + .35, 0), (R_ + .35, 1.2 + G - .12), (R_ + .5, 1.2 + G - .1), (R_ + .5, 1.2 + G), (.02, 1.2 + G + .01)], 8, STONE)
    for k, ((ax, az), (bx, bz)) in enumerate(zip(A, A[1:])):
        column(m, ax, G, az, 3.3, .13, far); m.quad((ax * 1.02, G + 2.75, az * 1.02), (bx * 1.02, G + 2.75, bz * 1.02), (bx * 1.02, G + 3.5, bz * 1.02), (ax * 1.02, G + 3.5, az * 1.02), WHITE, both=True)
        if k != 5:
            for y in (.18, .82): m.rod((ax, G + y, az), (bx, G + y, bz), .05, .05, 4, WHITE)
            N = 14 if not far else 0
            for j in range(1, N): t = j / N; m.box(ax + (bx - ax) * t, G + .18, az + (bz - az) * t, .05, .64, .05, WHITE)
            if not far:
                for j in range(1, 6): t = j / 6; m.ball(ax + (bx - ax) * t, G + 2.72 - .22 * math.sin(math.pi * t), az + (bz - az) * t, .055, '#fff0c0', 5, glow=.9)
        a, b = np.array((ax * 1.16, G + 3.35, az * 1.16)), np.array((bx * 1.16, G + 3.35, bz * 1.16)); mid = lambda q, f, y: np.array((q[0] * f, G + y, q[2] * f)); slope(m, a, b, mid(b, .52, 4.7), mid(a, .52, 4.7), '#5d7e96', '#48657a', far, 6); slope(m, mid(a, .52, 4.7), mid(b, .52, 4.7), mid(b, .16, 6.1), mid(a, .16, 6.1), '#5d7e96', '#48657a', far, 5)
    m.lathe(0, G + 6.05, 0, [(.75, 0), (.75, .75), (.95, .8), (.02, 1.6)], 8, WHITE); m.rod((0, G + 7.6, 0), (0, G + 8.6, 0), .05, .03, 5, '#d8b04a')
    for k in range(5): m.box(0, G - .2 * (k + 1), -R_ - .3 - .32 * k, 2.6, .2, .36, CREAM)
    C = ('#b8322c', '#f3f1ea', '#1f3f6a', '#b8322c'); br = '#d9a93a'
    for k, (x, z, yaw) in enumerate(((-1.9, -1.2, .35), (-.7, .6, .1), (.8, .5, -.1), (2.0, -1.0, -.4))):
        T = person(m, x, z, yaw, far, C[k], '#2a3040' if k % 2 else '#ece6d6', '#ece2c0', y=G, arms=((-.10, 1.30, -.34), (.10, 1.26, -.36)))
        if k == 0: m.lathe(*T((.12, 1.0, -.32)), [(.10, 0), (.20, .5), (.42, 1.0)], 10 if not far else 6, br, gloss=.7)
        elif k == 1: m.lathe(*T((0, .95, -.45)), [(.38, 0), (.38, .34), (.02, .35)], 12 if not far else 6, '#b8322c')
        else: m.rod(T((0, 1.55, -.2)), T((0, 1.32, -.85)), .03, .10, 6, br)
    for sx in (-1, 1): leafs(m, sx * 3.2, .45, -R_ - 1.0, 1.0, .7, .8, 90, far, LEAF, .11, FLOW[:3])
    return m


@thing('pier', 1100, 0)
def pier(far):      # 72 m of white pier, its water at y 0, running away from the road (+z); a roofed platform at the end, flags, lamps, benches
    m = M(3); Y = 1.55; Lz = 72; n = Lz // 2 if not far else 6
    for k in range(n): m.box(0, Y - .16, (k + .5) * Lz / n, 4.4, .16, Lz / n * (.97 if not far else 1), hue('#d8d0bf', '#b9ae99', R01(k)))
    m.box(0, Y - .45, Lz / 2, 4.0, .3, Lz, '#a59b87')
    for z in range(2, Lz, 5 if not far else 10):
        for sx in (-1, 1): m.rod((sx * 2.05, -3.2, z), (sx * 2.05, Y + 1.12, z), .15, .13, 7 if not far else 4, WHITE); not far and m.ball(sx * 2.05, Y + 1.18, z, .17, WHITE, 6)
    for sx in (-1, 1):
        for y in (.42, .98): m.box(sx * 2.05, Y + y, Lz / 2, .09, .10, Lz, WHITE)
        if not far:
            for z in range(2, Lz - 4, 5): m.quad((sx * 2.05, Y + .10, z + .2), (sx * 2.05, Y + .1, z + .32), (sx * 2.05, Y + .98, z + 4.9), (sx * 2.05, Y + .98, z + 4.78), WHITE, both=True); m.quad((sx * 2.05, Y + .98, z + .2), (sx * 2.05, Y + .98, z + .32), (sx * 2.05, Y + .1, z + 4.9), (sx * 2.05, Y + .1, z + 4.78), WHITE, both=True)
    for z in (9, 24, 39, 54): sx = -1 if z in (9, 39) else 1; m.rod((sx * 1.9, Y, z), (sx * 1.9, Y + 3.4, z), .07, .05, 6, NAVY); m.ball(sx * 1.9, Y + 3.65, z, .27, '#fff2d0', 8 if not far else 5, glow=.8); m.box(-sx * 1.6, Y + .42, z + 4, .5, .08, 2.0, NAVY); m.box(-sx * 1.84, Y + .5, z + 4, .06, .5, 2.0, NAVY); m.box(-sx * 1.6, Y, z + 4, .4, .42, .1, NAVY)
    z0 = Lz + 4; m.box(0, Y - .3, z0, 11, .3, 9, '#cfc6b3')
    for x in (-5, 5):
        for z in (z0 - 4, z0 + 4): m.rod((x, -3.2, z), (x, Y, z), .2, .18, 6, WHITE); column(m, x * .72, Y, z0 + (z - z0) * .72, 3.0, .13, far)
    hip(m, 0, Y + 3.3, z0, 7.2, 5.8, 2.3, '#5d7e96', far, .7, 1.0, .02, 8); m.rod((0, Y + 5.5, z0), (0, Y + 8.4, z0), .06, .04, 5, WHITE); flag(m, 0, Y + 7.1, z0, 2.2, far)
    for a, b in (((-5.3, z0 + 4.3), (5.3, z0 + 4.3)), ((-5.3, z0 - 4.3), (-5.3, z0 + 4.3)), ((5.3, z0 - 4.3), (5.3, z0 + 4.3))): balustrade(m, a, b, Y, far, 1.0)
    for x, z, c, h, y in ((-1.2, 20, '#d8a83a', '#f2ead0', -.4), (1.0, 47, '#c8443a', '#e8e0cc', 2.6), (.4, 48, '#3f78b0', '#d8c89a', 2.9), (-2.4, z0 - 1, '#5f9a6a', '#f2ead0', .4), (1.8, z0 + 2.6, '#f0e8d8', '#b8322c', 3.1)): person(m, x, z, y, far, c, '#4a5a70', h, y=Y, arms=((-.24, .85, -.05), (.24, .85, -.05)))
    return m


def sidewrite(m, t, x, y, z, h, col, sd, most):      # letters on an end wall: it looks along ±x
    q = M(1); write(q, t, 0, 0, 0, h, col, most=most); V = np.array(q.V); k = len(m.V); m.V += [np.array([x + sd * .03, y + v[1], z + sd * v[0]]) for v in V]; m.N += [np.array([sd, 0, 0])] * len(V); m.C += q.C; m.K += q.K; m.I += [k + i for i in q.I]
def mural(m, w, H, d, seed, far):      # both ends painted long ago: a racing sloop on the lake under the name of the place, a border
    navy, pale = '#24405e', '#efe6cf'
    for sd in (-1, 1):
        x = sd * (w / 2 + .02); f = lambda z0, z1, y0, y1, c, o=0: m.quad((x + sd * o, y0, z0), (x + sd * o, y0, z1), (x + sd * o, y1, z1), (x + sd * o, y1, z0), c, both=True); y0, y1 = 3.0, min(H - .5, 9.4); z0, z1 = -5.6, 3.2
        f(z0 - .25, z1 + .25, y0 - .25, y1 + .25, pale); f(z0, z1, y0, y1, '#7fb0cc', .01); f(z0, z1, y0, y0 + (y1 - y0) * .34, '#2f6f94', .015); f(z0, z1, y0 + (y1 - y0) * .34, y0 + (y1 - y0) * .40, '#5a8a4a', .018); zc = -1.2; yb = y0 + (y1 - y0) * .36; T = lambda P, c: m.add([(x + sd * .03, b, a) for a, b in P], [(sd, 0, 0)] * 3, rgb(c), [0, 1, 2, 0, 2, 1])
        T([(zc - .1, yb + .3), (zc - .1, y1 - .5), (zc + 1.9, yb + .3)], '#fbf8ee'); T([(zc - .3, yb + .3), (zc - .25, y1 - 1.0), (zc - 1.7, yb + .3)], '#d8443a'); m.quad(*[(x + sd * .03, b, a) for a, b in ((zc - 1.7, yb + .2), (zc + 1.9, yb + .2), (zc + 1.4, yb - .3), (zc - 1.2, yb - .3))], '#f4efe0', both=True)
        far or sidewrite(m, 'SKANEATELES', x, y0 + .30, (z0 + z1) / 2, 1.0, pale, sd, 8.0)
def shop(w, floors, col, trim, awn, name, seed, d=13., roof='cornice', boards=False, end=False):
    def f(far):      # a shop of the brick row, finished on all four sides: a glazed front under an awning, tall windows above, a bracketed cornice
        m = M(seed); H1, H2 = 3.9, 3.35; H = H1 + H2 * (floors - 1); z = -d / 2; dk = tint(col, .80)
        (clap if boards else lambda m, x, y, z_, ww, h, dd, c, fr: m.box(x, y, z_, ww, h, dd, c))(m, 0, -1.6, 0, w, H + 1.6, d, col, far)
        if not boards and not far:      # brick bands
            for k in range(1, int(H / .5)):
                for sd in (-1, 1): y = k * .5; m.quad(*([(w / 2, y, -d / 2 - .006), (-w / 2, y, -d / 2 - .006), (-w / 2, y + .05, -d / 2 - .006), (w / 2, y + .05, -d / 2 - .006)] if sd < 0 else [(-w / 2, y, d / 2 + .006), (w / 2, y, d / 2 + .006), (w / 2, y + .05, d / 2 + .006), (-w / 2, y + .05, d / 2 + .006)]), dk); x = sd * (w / 2 + .006); m.quad((x, y, -d / 2), (x, y, d / 2), (x, y + .05, d / 2), (x, y + .05, -d / 2), dk, both=True)
        # the shop front
        m.box(0, 0, z - .16, w - .3, H1 - .55, .3, trim); n = 3 if w > 7.5 else 2; gw = (w - 1.0) / n
        for k in range(n):
            x = -(w - 1.0) / 2 + gw * (k + .5); door = k == n // 2
            if door: face(m, x - .62, x + .62, .05, 2.75, z - .36, tint(trim, .7)); face(m, x - .45, x + .45, .85, 2.55, z - .38, '#33424c', gloss=.6)
            for s in ((-1, 1) if door else (0,)):
                a, b = (x - gw / 2 + .15, x + gw / 2 - .15) if not s else (x + s * (gw / 2 + .52) / 2 - (gw / 2 - .8) / 2, x + s * (gw / 2 + .52) / 2 + (gw / 2 - .8) / 2)
                if b - a > .2: face(m, a, b, .65, 2.85, z - .33, '#7a5f3e', glow=.16, gloss=.35); face(m, a, b, 1.95, 2.85, z - .332, '#53626a', glow=.05, gloss=.6); not far and [face(m, u - .03, u + .03, .65, 2.85, z - .36, trim) for u in np.linspace(a, b, max(2, round((b - a) / .9)) + 1)]; not far and [m.box(a + (b - a) * (i + .5) / 6, y, z - .335, (b - a) / 9, .16 + .30 * R01(seed + i + k * 4 + y), .02, ('#c9a26a', '#e6d8b8', '#a8523e', '#7a8f6a', '#5f7f96', '#d9b45a', '#efe6d0', '#8a5f3a')[(seed + i * 3 + k + int(y * 3)) % 8], glow=.12) for y in (.68, 1.32) for i in range(6 if b - a > 1 else 0)]
        m.box(0, H1 - .62, z - .2, w - .1, .72, .42, tint(trim, .92)); write(m, name, 0, H1 - .45, z - .42, .40, '#f4ead0', most=w - 1.2)
        if awn:
            N = 10 if not far else 4; y0, y1 = 2.62, 3.25
            for k in range(N): a, b = -w / 2 + .35 + (w - .7) * k / N, -w / 2 + .35 + (w - .7) * (k + 1) / N; c = awn if k % 2 else '#f4f0e4'; m.quad((b, y0, z - 1.75), (a, y0, z - 1.75), (a, y1, z - .3), (b, y1, z - .3), c, both=True); m.quad((b, y0 - .22, z - 1.76), (a, y0 - .22, z - 1.76), (a, y0, z - 1.76), (b, y0, z - 1.76), c, both=True)
        # the floors above, all round
        q = max(2, round(w / 2.6)); xs = [-w / 2 + w * (k + .5) / q for k in range(q)]
        for fl in range(1, floors):
            y = H1 + H2 * (fl - 1) + .7
            for sd in (-1, 1):
                for x in xs: window(m, x, y, sd * d / 2, 1.05, 2.0, far, sd); m.box(x, y + 2.18, sd * (d / 2 + .06), 1.5, .24, .22, trim); m.box(x, y - .3, sd * (d / 2 + .06), 1.4, .13, .2, trim)
                end or sidewin(m, sd * w / 2, y, (-d / 4, d / 4), 1.0, 1.9, far, sd)
                end and sidewin(m, sd * w / 2, y, (d / 2.7,), 1.0, 1.9, far, sd)
            if fl == 1 and not far: [flowerbox(m, x, y - .16, z - .22, 1.2, far) for x in xs[::2]]
        for sd in (-1, 1): sidewin(m, sd * w / 2, .9, (d / 2.6,) if end else (d / 6, d / 2.6), 1.0, 1.7, far, sd)
        if end: mural(m, w, H, d, seed, far)
        # behind: a deck toward the lake
        m.box(0, -1.6, d / 2 + 1.5, w - .4, 1.7, 3.0, '#8f8674'); rowwin(m, xs, .6, d / 2, 1.1, 2.1, far, 1); balustrade(m, (-w / 2 + .3, d / 2 + 2.9), (w / 2 - .3, d / 2 + 2.9), .1, max(1, far), .95)
        if roof == 'cornice':
            m.box(0, H, 0, w + .1, .5, d + .1, trim); m.box(0, H + .5, 0, w + .7, .28, d + .7, tint(trim, 1.05)); m.box(0, H + .78, 0, w + .2, .5, d + .2, dk)
            for k in range(int(w / .8) if not far else 0): [m.box(-w / 2 + .4 + k * .8, H + .05, sd * (d / 2 + .16), .2, .45, .32, trim) for sd in (-1, 1)]
        elif roof == 'gable': gable(m, 0, H, 0, w, d, w * .40, col, SLATE, far, .45, 9)
        elif roof == 'mansard':
            m.box(0, H, 0, w + .5, .35, d + .5, trim); t = .9
            for (a, b, nx, nz) in (((w / 2 + .1, -d / 2 - .1), (-w / 2 - .1, -d / 2 - .1), 0, -1), ((-w / 2 - .1, d / 2 + .1), (w / 2 + .1, d / 2 + .1), 0, 1), ((w / 2 + .1, d / 2 + .1), (w / 2 + .1, -d / 2 - .1), 1, 0), ((-w / 2 - .1, -d / 2 - .1), (-w / 2 - .1, d / 2 + .1), -1, 0)): u = lambda p: (p[0] - math.copysign(t, p[0]), H + 3.0, p[1] - math.copysign(t, p[1])); slope(m, (a[0], H + .35, a[1]), (b[0], H + .35, b[1]), u(b), u(a), '#5a6a78', '#465562', far, 7)
            m.box(0, H + 2.95, 0, w - 2 * t + .3, .25, d - 2 * t + .3, trim)
            for sd in (-1, 1):
                for x in xs: m.box(x, H + .6, sd * (d / 2 - .25), 1.35, 2.0, .9, trim); window(m, x, H + .85, sd * (d / 2 + .21), .9, 1.35, far, sd)
        chimney(m, w / 2 - .9, H + (.6 if roof != 'gable' else -.5), d / 4, 2.6 if roof != 'mansard' else 4.6); return m
    return f
SHOPS = [('shopa', 9.0, 3, '#a4543e', '#e6dcc4', '#2f6a4a', 'BAKERY', 'cornice', 0), ('shopb', 7.2, 2, '#8fa9b8', '#f3f1ea', '#24405e', 'BOOKS', 'gable', 1), ('shopc', 10.4, 3, '#8e4a38', '#d8cbb0', '#b8322c', 'GENERAL STORE', 'mansard', 0), ('shopd', 7.8, 3, '#d9c08a', '#5a3a2a', '#5a3a2a', 'TEA ROOM', 'cornice', 0),
         ('shope', 8.4, 2, '#f0ece0', '#2f5a4a', '#2f6a4a', 'BICYCLES', 'gable', 1), ('shopf', 9.6, 3, '#b0644a', '#f0e6d0', '#24405e', 'LAKE HOTEL', 'mansard', 0), ('shopg', 8.0, 2, '#9c4a36', '#e6dcc4', '#d8a02c', 'CANDY', 'cornice', 0), ('shoph', 7.4, 3, '#7f98a0', '#f3f1ea', '#b8322c', 'GALLERY', 'gable', 1)]
for i, (n, w, fl, c, t, a, nm, rf, bd) in enumerate(SHOPS): thing(n, 620, 0)(shop(w, fl, c, t, a, nm, 20 + i, roof=rf, boards=bool(bd)))
for n in ('shopa', 'shopf', 'shoph', 'shopg'): q = next((i, *e) for i, e in enumerate(SHOPS) if e[0] == n); thing(n + 'end', 620, 0)(shop(q[2], q[3], q[4], q[5], q[6], q[7], 20 + q[0], roof=q[8], boards=bool(q[9]), end=True))


@thing('stjames', 1000, 0)
def stjames(far):      # the stone church on the shore: steep slate roof, a square tower with a broached spire, pointed windows
    m = M(31); W, D, H, R_ = 11., 23., 6.2, 6.6; st, sd_ = '#a69c88', '#857c6a'; g = lambda w, h: None
    m.box(0, -2.5, 0, W, H + 2.5, D, st); gable(m, 0, H, 0, W, D, R_, st, SLATE, far, .35, 14)
    if not far:
        for k in range(150): sd = 1 if k % 2 else -1; z = -D / 2 + .6 + (D - 1.2) * m.R.random(); y = .1 + (H - .6) * m.R.random(); w = .5 + .5 * m.R.random(); x = sd * (W / 2 + .008); m.quad((x, y, z), (x, y, z + w), (x, y + .32, z + w), (x, y + .32, z), tint(st, .84 + .28 * m.R.random()), both=True)
    for sd in (-1, 1):
        for z in (-7.5, -3.0, 1.5, 6.0): window(m, sd * W / 2, 1.5, z, 1.3, 2.6, far, sd, 1, '#d8cfba'); x = sd * (W / 2 + .04); m.add([(x, 4.25, z - .78), (x, 4.25, z + .78), (x, 5.5, z)], [(sd, 0, 0)] * 3, rgb('#d8cfba'), [0, 1, 2, 0, 2, 1]); m.box(sd * (W / 2 + .3), -1, z + 2.25, .8, 5.6, .7, sd_)
        for k in range(120): x = -W / 2 + .3 + (W - 1.2) * m.R.random(); y = .1 + (H + R_ - 1.2) * m.R.random(); w = .5 + .5 * m.R.random(); (abs(x + w / 2) + .6 < (W / 2) * min(1, (H + R_ - y) / R_)) and (abs(x + w / 2) > 2.2 or y > 9.6 or y < 1.9) and face(m, x, x + w, y, y + .32, -D / 2 - .008, tint(st, .84 + .28 * m.R.random()))
        for k in range(90): sd = (-1, 1)[k % 2]; y = .3 + 13 * m.R.random(); u = -2.3 + 3.9 * m.R.random(); w = .5 + .4 * m.R.random(); X, Z, t_ = W / 2 + 1.9, -D / 2 + 3.4, 2.508; face(m, X + u, X + u + w, y, y + .32, Z - t_, tint(st, .84 + .28 * m.R.random())) if k % 4 < 2 else m.quad((X + sd * t_, y, Z + u), (X + sd * t_, y, Z + u + w), (X + sd * t_, y + .32, Z + u + w), (X + sd * t_, y + .32, Z + u), tint(st, .84 + .28 * m.R.random()), both=True)
    m.box(0, 1.75, -D / 2 - .1, W + .3, .22, .3, '#c9bfa8')
    window(m, 0, 2.4, -D / 2, 3.0, 4.2, far, -1, 0, '#d8cfba'); not far and [face(m, -1.42 + i * .48, -1.0 + i * .48, 2.5 + j * .52, 2.94 + j * .52, -D / 2 - .10, ('#28486f', '#7f2a28', '#9a7a34', '#2f5f4c', '#4a3a6a')[(i * 2 + j * 3) % 5], glow=.03, gloss=.4) for i in range(6) for j in range(8)]; m.add([(-1.7, 6.8, -D / 2 - .04), (1.7, 6.8, -D / 2 - .04), (0, 9.4, -D / 2 - .04)], [(0, 0, -1)] * 3, rgb('#d8cfba'), [0, 1, 2, 0, 2, 1])
    x, z, t, h = W / 2 + 1.9, -D / 2 + 3.4, 5.0, 14.5; m.box(x, -2.5, z, t, h + 2.5, t, st)
    for a in (-1, 1):
        for b in (-1, 1): m.box(x + a * t / 2, -1, z + b * t / 2, .9, h - 2, .9, sd_)
    m.box(x, h - .2, z, t + .6, .4, t + .6, sd_)
    for sd in (-1, 1): window(m, x, h - 4.4, z + sd * t / 2, 1.5, 2.8, far, sd, 0, '#d8cfba'); window(m, x + sd * t / 2, h - 4.4, z, 1.5, 2.8, far, sd, 1, '#d8cfba')
    m.box(x, 0, z - t / 2 - .04, 1.9, 3.1, .14, '#d8cfba'); m.box(x, 0, z - t / 2 - .10, 1.4, 2.7, .1, '#8a2a24'); q = [(-t / 2 - .2, -t / 2 - .2), (t / 2 + .2, -t / 2 - .2), (t / 2 + .2, t / 2 + .2), (-t / 2 - .2, t / 2 + .2)]
    for k in range(4): a, b = q[k], q[(k + 1) % 4]; slope(m, (x + a[0], h + .2, z + a[1]), (x + b[0], h + .2, z + b[1]), (x + b[0] * .02, h + 13, z + b[1] * .02), (x + a[0] * .02, h + 13, z + a[1] * .02), SLATE, SLATED, far, 14)
    m.rod((x, h + 12.8, z), (x, h + 14.6, z), .07, .05, 5, '#d8b04a'); m.box(x, h + 13.9, z, .9, .1, .1, '#d8b04a'); return m


# ------------------------------------------------------------------------------------------------ the houses on the shore
@thing('templehouse', 900, 0)
def templehouse(far):      # white, a temple's front: six tall columns under a pediment, wings to both sides
    m = M(11); W, D, G, H = 15., 13., 1.0, 7.6; z = -D / 2; V = 3.4
    m.box(0, -2.4, 0, W + .3, 2.4 + G, D + .3, STONE); clap(m, 0, G, 0, W, H, D, '#f1eee5', far); m.box(0, G - .3, z - V / 2, W + .8, .3, V + .3, CREAM); m.box(0, -2.2, z - V / 2, W + .4, 2.2 + G - .3, V, STONED)
    for k in range(6): column(m, -W / 2 + .5 + (W - 1) * k / 5, G, z - V + .35, H - .1, .42, far)
    m.box(0, G + H, -V / 2, W + .8, 1.05, D + V + .5, WHITE); m.box(0, G + H + 1.05, -V / 2, W + 1.3, .22, D + V + 1.0, CREAM); gable(m, 0, G + H + 1.27, -V / 2, W + .8, D + V + .4, 3.5, '#ebe7dc', SLATE, far, .4, 12); m.ring(0, G + H + 2.5, z - V - .28, .62, .10, 14, WHITE)
    for sx in (-1, 1):
        w = 6.6; x = sx * (W / 2 + w / 2); m.box(x, -2.4, 1.2, w, 2.4 + G, D - 3, STONE); clap(m, x, G, 1.2, w, 4.1, D - 3, '#f1eee5', far); m.box(x, G + 4.1, 1.2, w + .6, .4, D - 2.4, WHITE); balustrade(m, (x - w / 2, -D / 2 + 2.6), (x + w / 2, -D / 2 + 2.6), G + 4.5, far, .8)
        rowwin(m, (x - 1.5, x + 1.5), G + .7, -D / 2 + 2.7, 1.3, 2.4, far, -1, shut='#24443a'); rowwin(m, (x - 1.5, x + 1.5), G + .7, D / 2 - .3, 1.3, 2.4, far, 1); sidewin(m, sx * (W / 2 + w), G + .7, (-1.6, 3.6), 1.3, 2.4, far, sx, shut='#24443a')
    for sd in (-1, 1):
        for y, h in ((G + .7, 2.5), (G + 4.4, 2.0)): rowwin(m, (-5.2, -2.7, 2.7, 5.2) if y < 4 else (-5.2, -2.7, 0, 2.7, 5.2), y, sd * D / 2, 1.25, h, far, sd, **({'shut': '#24443a'} if sd < 0 else {}))
    m.box(0, G, z - .08, 1.9, 3.1, .12, WHITE); m.box(0, G, z - .15, 1.15, 2.6, .06, '#24443a')
    for k in range(5): m.box(0, G - .19 * (k + 1), z - V - .35 - .34 * k, 6.0, .19, .38, CREAM)
    for x in (-5.5, 5.5): chimney(m, x, G + H + 1.6, 3.5, 4.0, 1.1)
    for sx in (-1, 1): leafs(m, sx * 5.4, .5, z - V - 1.0, 2.2, .8, .9, 120, far, LEAF, .13, ['#8fa8e0', '#a8b8ea', '#7a90d4'])
    return m


@thing('towerhouse', 900, 0)
def towerhouse(far):      # grey-brown shingles, white trim: a round tower with a witch's hat, a porch that sweeps round it
    m = M(12); W, D, G, H = 14., 11., .9, 6.4; c, r = '#8d8172', '#5a5450'; z = -D / 2
    m.box(0, -2.4, 0, W + .3, 2.4 + G, D + .3, STONE); clap(m, 0, G, 0, W, H, D, c, far, .28); corners(m, 0, G, 0, W, H, D, WHITE, .3); m.box(0, G + 3.15, 0, W + .1, .24, D + .1, WHITE); gable(m, 0, G + H, 0, W, D, 4.6, c, r, far, .6, 12, front=False)
    gable(m, 3.2, G + H, z + 1.0, 5.2, 3.0, 3.6, c, r, far, .45, 8); window(m, 3.2, G + H + .5, z - .52, 1.7, 1.7, far)
    s = 16 if not far else 8; x0, z0 = -W / 2 + .8, z + .6; m.lathe(x0, -2.4, z0, [(2.75, 0), (2.75, 2.4 + G)], s, STONE); m.lathe(x0, G, z0, [(2.6, 0), (2.6, H + 1.6), (3.0, H + 1.65), (3.0, H + 1.95), (.05, H + 6.4)], s, c); m.lathe(x0, G + H + 1.95, z0, [(3.05, 0), (1.9, 1.5), (.9, 3.2), (.04, 4.7)], s, r); m.rod((x0, G + H + 6.4, z0), (x0, G + H + 7.8, z0), .06, .03, 5, '#d8b04a')
    for y in (G + .7, G + 3.9):
        for a in (-2.5, -1.75, -1.0): X, Z = x0 + math.cos(a) * 2.64, z0 + math.sin(a) * 2.64; t = a + math.pi / 2; q = lambda u, v: (X + math.cos(t) * u, y + v, Z + math.sin(t) * u); m.quad(q(-.62, -.1), q(.62, -.1), q(.62, 1.95), q(-.62, 1.95), WHITE, both=True); X, Z = x0 + math.cos(a) * 2.68, z0 + math.sin(a) * 2.68; m.quad(q(-.48, 0), q(.48, 0), q(.48, 1.8), q(-.48, 1.8), '#3b4b58', gloss=.6, both=True)
    m.lathe(x0, G + 3.3, z0, [(2.7, 0), (2.7, .24)], s, WHITE)
    for sd in (-1, 1):
        for y in (G + .8, G + 3.95): rowwin(m, (-1.2, 1.4, 4.0, 5.8) if sd < 0 else (-5.2, -2.4, .4, 3.2, 5.6), y, sd * D / 2, 1.1, 1.8, far, sd, frame=WHITE); sidewin(m, sd * W / 2, y, ((2.6,) if sd < 0 else (-3.2, 0, 3.2)), 1.1, 1.8, far, sd)
    V = 2.7; m.box(1.6, G - .25, z - V / 2, W - 3.0, .25, V, DECK); m.box(1.6, -2, z - V / 2 + .1, W - 3.4, 2 + G - .25, V - .3, STONED); m.box(1.6, G + 2.75, z - V / 2, W - 2.6, .3, V + .3, WHITE); slope(m, (-W / 2 + 2.9, G + 3.0, z - V - .2), (W / 2 + .3, G + 3.0, z - V - .2), (W / 2 + .3, G + 3.6, z), (-W / 2 + 2.9, G + 3.6, z), r, tint(r, .8), far, 4)
    for x in (-3.6, -.8, 1.8, 4.6, 6.7): column(m, x, G, z - V + .25, 2.8, .15, far)
    for a, b in ((-3.6, -.8), (1.8, 6.7)): balustrade(m, (a, z - V + .25), (b, z - V + .25), G, far, .8)
    m.box(.5, G, z - .06, 1.3, 2.4, .1, WHITE); m.box(.5, G, z - .12, .95, 2.2, .06, '#8a2a24'); [m.box(.5, G - .2 * (k + 1), z - V - .2 - .32 * k, 2.4, .2, .36, CREAM) for k in range(4)]; chimney(m, 4.0, G + H + 1.6, 2.4, 4.2, 1.2)
    for x in (3.4, 5.8): leafs(m, x, .5, z - V - .9, 1.2, .8, .9, 80, far, LEAF, .12, ['#f2a3b8', '#e87a9a', '#f6f1e6'])
    return m


@thing('cupolahouse', 900, 0)
def cupolahouse(far):      # an Italian villa in butter yellow: deep bracketed eaves, tall paired windows, a square lookout on the roof
    m = M(13); W, D, G, H = 13., 12., 1.0, 7.4; c = '#ecd9a0'; z = -D / 2
    m.box(0, -2.4, 0, W + .3, 2.4 + G, D + .3, STONE); clap(m, 0, G, 0, W, H, D, c, far); corners(m, 0, G, 0, W, H, D, WHITE, .4); m.box(0, G + H - .5, 0, W + .2, .5, D + .2, WHITE); hip(m, 0, G + H + .3, 0, W, D, 2.0, '#6a5f58', far, 1.1, 2.2, 1.9, 6)
    if not far:
        for sd in (-1, 1): [m.box(-W / 2 + .5 + k * (W - 1) / 11, G + H - .5, sd * (D / 2 + .45), .18, .5, .7, WHITE) for k in range(12)]; [m.box(sd * (W / 2 + .45), G + H - .5, -D / 2 + .5 + k * (D - 1) / 10, .7, .5, .18, WHITE) for k in range(11)]
    y = G + H + 2.2; m.box(0, y, 0, 3.8, 2.6, 3.4, c); corners(m, 0, y, 0, 3.8, 2.6, 3.4, WHITE, .22); hip(m, 0, y + 2.9, 0, 3.8, 3.4, 1.1, '#6a5f58', max(1, far), .55, .3, .02, 4)
    for sd in (-1, 1): rowwin(m, (-1.05, 0, 1.05), y + .5, sd * 1.7, .75, 1.6, far, sd); sidewin(m, sd * 1.9, y + .5, (-.85, .85), .75, 1.6, far, sd)
    for sd in (-1, 1):
        for yy, h in ((G + .7, 2.4), (G + 4.2, 2.1)): rowwin(m, (-4.9, -3.6, 3.6, 4.9) + (() if yy < 4 and sd < 0 else (0,)), yy, sd * D / 2, .95, h, far, sd, frame=WHITE); sidewin(m, sd * W / 2, yy, (-3.6, -2.3, 2.3, 3.6), .95, h, far, sd)
    V = 2.6; m.box(0, G - .25, z - V / 2, W + .2, .25, V, DECK); m.box(0, -2, z - V / 2 + .1, W - .2, 2 + G - .25, V - .3, STONED); m.box(0, G + 3.0, z - V / 2, W + .8, .34, V + .5, WHITE); [column(m, x, G, z - V + .25, 3.05, .16, far) for x in (-6.2, -3.4, -1.4, 1.4, 3.4, 6.2)]; [balustrade(m, (a, z - V + .25), (b, z - V + .25), G, far, .8) for a, b in ((-6.2, -1.4), (1.4, 6.2))]; balustrade(m, (-6.2, z - V + .25), (6.2, z - V + .25), G + 3.34, far, .7)
    m.box(0, G, z - .06, 1.7, 2.8, .1, WHITE); m.box(0, G, z - .12, 1.2, 2.5, .06, '#2f5a4a'); [m.box(0, G - .2 * (k + 1), z - V - .2 - .32 * k, 2.8, .2, .36, CREAM) for k in range(4)]
    for x in (-4.6, 4.6): chimney(m, x, G + H + .8, 1, 3.2); leafs(m, x, .5, z - V - .9, 1.7, .8, .9, 100, far, LEAF, .12, ['#8fa8e0', '#a8b8ea'])
    return m


@thing('cottage', 420, 0)
def cottage(far):      # a small white lake cottage, red roof, a screened porch with chairs
    m = M(14); W, D, G, H = 8.6, 7.4, .7, 3.0; z = -D / 2; clap(m, 0, G, 0, W, H, D, '#f1eee5', far); m.box(0, -2.4, 0, W + .2, 2.4 + G, D + .2, STONE); gable(m, 0, G + H, 0, W, D, 3.3, '#f1eee5', '#94402f', far, .5, 9); window(m, 0, G + H + .5, z, 1.5, 1.3, far, shut='#2f5a7a'); window(m, 0, G + H + .5, D / 2, 1.5, 1.3, far, 1)
    V = 2.4; m.box(0, G - .2, z - V / 2, W, .2, V, DECK); m.box(0, -2, z - V / 2, W - .3, 2 + G - .2, V - .2, STONED); slope(m, (-W / 2 - .3, G + 2.45, z - V - .25), (W / 2 + .3, G + 2.45, z - V - .25), (W / 2 + .3, G + 3.15, z), (-W / 2 - .3, G + 3.15, z), '#94402f', '#73301f', far, 4); [column(m, x, G, z - V + .2, 2.45, .11, far) for x in (-4.1, -1.3, 1.3, 4.1)]; [balustrade(m, (a, z - V + .2), (b, z - V + .2), G, far, .75) for a, b in ((-4.1, -1.3), (1.3, 4.1))]
    rowwin(m, (-2.7, 2.7), G + .8, z, 1.3, 1.5, far, shut='#2f5a7a'); m.box(0, G, z - .06, 1.1, 2.2, .1, '#2f5a7a'); rowwin(m, (-2.6, 0, 2.6), G + .8, D / 2, 1.3, 1.5, far, 1); [sidewin(m, sd * W / 2, G + .8, (-1.9, 1.9), 1.2, 1.5, far, sd, shut='#2f5a7a') for sd in (-1, 1)]; [m.box(0, G - .22 * (k + 1), z - V - .16 - .3 * k, 1.9, .22, .34, CREAM) for k in range(3)]; chimney(m, 2.6, G + H + 1.0, 1.6, 3.2)
    for x in (-3, 3): leafs(m, x, .4, z - V - .7, 1.1, .7, .7, 70, far, LEAF, .11, ['#8fa8e0', '#f6f1e6'])
    return m


# ------------------------------------------------------------------------------------------------ edges, 5 m each along x
@thing('picket', 170, 0)
def picket(far):
    m = M(1); n = 26 if not far else 0
    for y in (.32, .82): m.box(0, y, .03, 5.0, .08, .05, WHITE)
    for k in range(n): x = -2.5 + 5 * (k + .5) / n; m.box(x, .06, 0, .10, .98, .03, WHITE); m.add([(x - .05, 1.04, 0), (x + .05, 1.04, 0), (x, 1.13, 0)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2, 0, 2, 1])
    if far: m.quad((2.5, .1, 0), (-2.5, .1, 0), (-2.5, 1.05, 0), (2.5, 1.05, 0), '#dcd9d0', both=True)
    for x in (-2.44, 0): m.box(x, -.3, .05, .16, 1.5, .16, WHITE); not far and m.ball(x, 1.28, .05, .10, WHITE, 6)
    return m
@thing('hedge', 190, 0)
def hedge(far):      # clipped privet
    m = M(16); m.box(0, -.4, 0, 5.02, 1.75, .86, '#4a6d30')
    if not far:
        for i in range(70): sx = -1 if i % 2 else 1; m.quad(*[(sx * (2.5 + .05 * m.R.random()), a, b) for a, b in (lambda y, z, s: ((y - s, z), (y, z + s), (y + s, z), (y, z - s)))(.08 + 1.2 * m.R.random(), -.38 + .76 * m.R.random(), .11)], tint('#587a38', .7 + .5 * m.R.random()), both=True)
    for i in range(300 if not far else 26):
        k = 1 if not far else 3.0; x = -2.5 + 5 * m.R.random(); q = m.R.random(); s0 = -1 if m.R.random() < .7 else 1; y, z, n = (1.37, -.4 + .8 * m.R.random(), (0, 1.2, 0)) if q < .4 else (.1 + 1.25 * m.R.random(), s0 * .45, (0, .35, s0 * 1.2)); n = np.array(n) + m.R.normal(size=3) * .3; n /= np.linalg.norm(n); u = np.cross(n, m.R.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(n, u); s = .10 * k * (.7 + .6 * m.R.random()); c = np.array([x, y, z]); m.add([c - u * s, c - v * s * .7, c + u * s, c + v * s * .7], [n] * 4, rgb('#587a38' if not far else '#4a6d30') * ((.72 + .55 * m.R.random()) if not far else (.88 + .24 * m.R.random())), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
@thing('stonewall', 190, 0)
def stonewall(far):      # fieldstones laid dry
    m = M(17); R = m.R; m.box(0, -.5, .02, 5.02, 1.25, .42, '#6f6a60'); rows, nb = (3, 8) if not far else (2, 4)
    for j in range(rows):
        for i in range(nb): w = 5.05 / nb; L.lump(m, (-2.52 + (i + .5 + (.5 if j % 2 else 0) * (i < nb - 1)) * w, .12 + j * .78 / rows, -.02), (w * .54, .46 / rows * 1.15, .32), 40 + i * 7 + j, 5 if not far else 4, hue('#9a958a', '#75706a', R.random()), None, .10)
    for i in range(6 if not far else 3): n = 6 if not far else 3; L.lump(m, (-2.5 + (i + .5) * 5 / n, .84, 0), (2.62 / n, .11, .36), 90 + i, 7 if not far else 5, hue('#aaa59a', '#8a857a', R.random()), None, .08)
    return m
@thing('boardfence', 190, 0)
def boardfence(far):      # a farm's white boards
    m = M(1)
    for x in (-2.44, 0): m.box(x, -.4, .05, .15, 1.8, .15, WHITE)
    for y in (.32, .76, 1.18): m.box(0, y, 0, 5.0, .15, .04, WHITE)
    return m
@thing('postfence', 150, 0)
def postfence(far):      # weathered posts, three wires
    m = M(1); [m.rod((x, -.4, 0), (x + .03, 1.3, .02), .075, .065, 6 if not far else 4, '#8f8573') for x in (-2.4, .1)]; [m.box(0, y, 0, 5.0, .018 if not far else .03, .018, '#9a9a96') for y in (.4, .8, 1.18)]; return m
@thing('gate', 260, .3)
def gate(far):      # a drive's two stone piers with lanterns, hydrangeas at their feet
    m = M(18)
    for sx in (-1, 1): m.box(sx * 2.5, -.4, 0, .85, 2.2, .85, '#7a756b'); m.box(sx * 2.5, 1.8, 0, 1.05, .16, 1.05, '#a49e92'); m.box(sx * 2.5, 1.96, 0, .24, .42, .24, '#d8b878', glow=.2); [m.box(sx * 2.5 + a, 1.96, b, .05, .46, .05, '#2a2e30') for a in (-.15, .15) for b in (-.15, .15)]; m.box(sx * 2.5, 2.42, 0, .42, .08, .42, '#2a2e30'); leafs(m, sx * 3.7, .5, -.1, 1.0, .75, .8, 90, far, LEAF, .12, ['#8fa8e0', '#a8b8ea', '#7a90d4'])
    return m
@thing('hydrangeas', 150, .4)
def hydrangeas(far): m = M(19); [leafs(m, x, .55, 0, .95, .75, .85, 90, far, LEAF, .12, (['#8fa8e0', '#a8b8ea', '#7a90d4'], ['#f2c3d0', '#e89ab2', '#f6f1e6'])[k % 2]) for k, x in enumerate((-1.7, 0, 1.7))]; return m
@thing('lamp', 260, .4, [3.9, '#ffe0a8', .5, 4])
def lamp(far):      # the village lamp: a dark post, one globe, two baskets of petunias
    m = M(20); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.24, 0), (.24, .15), (.14, .5), (.075, .7), (.06, 3.5), (.12, 3.55)], s, '#22302c'); m.ball(0, 3.86, 0, .30, '#fff0cf', s, glow=.55); m.lathe(0, 4.1, 0, [(.14, 0), (.02, .26)], s, '#22302c')
    for sx in (-1, 1): m.rod((0, 3.1, 0), (sx * .62, 3.15, 0), .025, .025, 4, '#22302c'); leafs(m, sx * .62, 2.62, 0, .36, .36, .36, 60, far, LEAF, .085, FLOW[:5])
    return m
@thing('bench', 110, .5)
def bench(far): m = M(1); [m.box(0, .44, -.14 + k * .13, 1.8, .04, .11, WHITE) for k in range(4)]; [m.box(0, .62 + k * .15, .33, 1.8, .11, .04, WHITE) for k in range(3)]; [m.box(x, 0, .08, .07, .95, .5, '#22302c') for x in (-.85, .85)]; return m
@thing('adirondack', 140, .5)
def adirondack(far):      # two low chairs, one white one blue, looking away from the road
    m = M(1)
    for x, c in ((-.8, WHITE), (.8, '#3f78b0')): m.quad((x - .35, .42, .55), (x + .35, .42, .55), (x + .35, .28, -.25), (x - .35, .28, -.25), c, both=True); m.quad((x - .38, .26, -.25), (x + .38, .26, -.25), (x + .30, 1.12, -.62), (x - .30, 1.12, -.62), c, both=True); [m.box(x + q, .58, .1, .14, .05, .9, c) for q in (-.42, .42)]; [m.box(x + q, 0, .5, .08, .58, .08, c) for q in (-.4, .4)]; [m.box(x + q, 0, -.3, .08, .58, .08, c) for q in (-.4, .4)]
    return m
@thing('dinghies', 460, 0)
def dinghies(far):      # the sailing club's boats drawn up on the grass, masts up, pennants on a line
    m = M(62)
    for k in range(5):
        x = -8 + 4 * k; q = M(1); hull(q, 4.6, 1.55, .62, ('#f4f1e8', '#b8322c', '#f4f1e8', '#2f5f9a', '#e8b83a')[k], '#c7a067', 9 if not far else 5, 7 if not far else 5); j = len(m.V); m.V += [v + np.array([x, .22, 0]) for v in q.V]; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [j + i for i in q.I]
        m.rod((x, .3, -.5), (x, 7.0, -.5), .05, .03, 5 if not far else 3, '#c9a878'); m.rod((x, 1.25, -.45), (x, 1.2, 1.9), .09, .07, 5, ('#2f5a8c', '#f0ebdc')[k % 2]); m.quad((x, 6.4, -.5), (x, 6.9, -.5), (x + .9, 6.65, -.35), (x + .9, 6.62, -.35), ('#d8342c', '#e8a81e', '#2f5f9a')[k % 3], both=True); [m.box(x, 0, z, 1.3, .24, .16, WOOD) for z in (-1, 1)]
    return m
@thing('marquee', 520, 0)
def marquee(far):      # a wedding on the lawn: a white tent of three peaks, strings of bulbs, round tables
    m = M(63); W, D, H = 21., 9., 2.9
    for k in range(3):
        x0, x1, xm = -W / 2 + k * 7, -W / 2 + (k + 1) * 7, -W / 2 + (k + .5) * 7; t = (xm, 6.6, 0); c = [(x0, H, -D / 2), (x1, H, -D / 2), (x1, H, D / 2), (x0, H, D / 2)]
        for i in range(4): a, b = np.array(c[i]), np.array(c[(i + 1) % 4]); ma, mb = a * .45 + np.array(t) * .55 - [0, .55, 0], b * .45 + np.array(t) * .55 - [0, .55, 0]; m.quad(a, b, mb, ma, '#f6f3ea', both=True); n = np.cross(ma - mb, np.array(t) - mb); n = n / np.linalg.norm(n); m.add([ma, mb, t], [n if n[1] > 0 else -n] * 3, rgb('#f6f3ea'), [0, 1, 2, 0, 2, 1])
        m.rod((xm, 0, 0), (xm, 7.2, 0), .07, .05, 5, WHITE); m.quad((xm, 7.0, 0), (xm, 7.4, 0), (xm + .9, 7.2, .1), (xm + .9, 7.18, .1), '#24405e', both=True); m.lathe(xm, 0, -1.5, [(.95, 0), (.9, .75), (.02, .76)], 10, WHITE); m.ball(xm, .95, -1.5, .22, FLOW[k], 6); [person(m, xm + a, -1.5 + b, y, far, cc, '#3a4a60', '#e8dcc0', y=0, arms=((-.2, 1.0, -.25), (.2, 1.1, -.3))) for a, b, y, cc in ((-1.6, -.2, -1.6, '#f4f0e4'), (1.6, .3, 1.6, FLOW[k + 1]))]
    for sz in (-1, 1): m.box(0, H - .42, sz * D / 2, W, .45, .04, '#f6f3ea'); [m.rod((-W / 2 + k * 7, 0, sz * D / 2), (-W / 2 + k * 7, H, sz * D / 2), .05, .05, 5, WHITE) for k in range(4)]; [m.ball(-W / 2 + W * (k + .5) / 28, H - .55 - .15 * abs(math.sin(k * .8)), sz * D / 2, .07, '#ffe9b0', 5, glow=.9) for k in range(28 if not far else 0)]
    return m
@thing('icecream', 420, .4)
def icecream(far):      # the roadside stand, a cone as tall as a man on its roof
    m = M(21); W, D, H = 5.0, 3.6, 2.7; clap(m, 0, 0, 0, W, H, D, '#f6e3e2', far); corners(m, 0, 0, 0, W, H, D, WHITE, .2); z = -D / 2; face(m, -1.7, 1.7, 1.05, 2.2, z - .02, '#4a3a34', glow=.15); m.box(0, .95, z - .25, 3.8, .10, .55, WHITE); person(m, .6, z + .5, 0, far, '#f4f0e4', '#f4f0e4', '#e87a9a', arms=((-.2, 1.15, -.35), (.2, 1.15, -.35)))
    for k in range(10): a, b = -W / 2 + W * k / 10, -W / 2 + W * (k + 1) / 10; m.quad((b, 2.3, z - 1.3), (a, 2.3, z - 1.3), (a, 2.75, z - .05), (b, 2.75, z - .05), '#e87a9a' if k % 2 else '#fbf6ea', both=True)
    m.box(0, H, 0, W + .5, .22, D + .5, WHITE); m.box(0, H + .22, z + .2, 4.4, .75, .12, '#e87a9a'); write(m, 'ICE CREAM', 0, H + .37, z + .12, .46, '#fffaf0', most=4)
    for sd in (-1, 1): m.box(sd * (W / 2 + .03), .95, 0, .06, 1.25, 1.9, '#4a3a34'); m.box(sd * (W / 2 + .06), .15, 0, .05, .62, D - .5, '#e87a9a'); m.box(sd * (W / 2 + .06), H + .22, 0, .12, .75, 3.0, '#e87a9a'); far or sidewrite(m, 'CONES', sd * (W / 2 + .12), H + .37, 0, .46, '#fffaf0', sd, 2.7); [m.quad((sd * (W / 2 + .05), 2.75, -1.6 + k * .4), (sd * (W / 2 + .05), 2.75, -1.2 + k * .4), (sd * (W / 2 + 1.0), 2.3, -1.2 + k * .4), (sd * (W / 2 + 1.0), 2.3, -1.6 + k * .4), '#e87a9a' if k % 2 else '#fbf6ea', both=True) for k in range(8)]
    s = 14 if not far else 7; m.lathe(0, H + .9, .4, [(.06, 0), (.72, 1.75), (.78, 1.8)], s, '#d9a45a'); m.lathe(0, H + 2.65, .4, [(.86, 0), (.95, .3), (.72, .75), (.66, .85), (.5, 1.2), (.4, 1.35), (.04, 1.8)], s, '#fbf0dc'); m.ball(.05, H + 4.5, .4, .17, '#c8322a', 7)
    for x in (-3.6, 3.7): m.rod((x, 0, -2.4), (x, 2.3, -2.4), .04, .04, 5, WHITE); m.lathe(x, 1.95, -2.4, [(1.35, 0), (.02, .55)], 8, '#e87a9a' if x < 0 else '#6fb0a0'); m.lathe(x, .7, -2.4, [(.6, 0), (.6, .05), (.02, .06)], 8, WHITE)
    return m
@thing('mailboxes', 120, .4)
def mailboxes(far):
    m = M(1); m.box(0, .95, 0, 1.9, .08, .2, WOOD); [m.box(x, 0, 0, .12, 1.0, .12, WOOD) for x in (-.7, .7)]
    for x, c in ((-.6, '#2f5a8c'), (0, '#c9c6bc'), (.6, '#8a2a24')): m.box(x, 1.03, -.02, .28, .20, .5, c); m.lathe(x, 1.23, -.27, [(.14, 0), (.14, .5)], 8, c, axis=(0, 0, 1)); m.box(x + .17, 1.2, .05, .02, .22, .06, '#c8322a')
    return m


# ------------------------------------------------------------------------------------------------ at the water (y 0: the lake)
@thing('boathouse', 700, 0)
def boathouse(far):      # over the water at the end of a lawn; its wide doors on the lake side (+z), a deck with a rail on top
    def f(m, c, rf): W, D = 7.6, 10.5; [m.rod((x, -3, z), (x, .8, z), .18, .18, 6, '#8f8573') for x in (-3.6, 0, 3.6) for z in (-5, 0, 5)]; m.box(0, .7, 0, W + 2.4, .25, D + 2.4, DECK); clap(m, 0, .9, 0, W, 3.2, D, c, far); corners(m, 0, .9, 0, W, 3.2, D, WHITE, .26); gable(m, 0, 4.1, 0, W, D, 3.4, c, rf, far, .55, 10); m.box(0, .95, D / 2 + .02, 4.6, 2.7, .1, '#2c3a40'); m.box(0, 3.65, D / 2 + .06, 5.0, .25, .16, WHITE); [sidewin(m, sd * W / 2, 1.8, (-3, 0, 3), 1.2, 1.4, far, sd) for sd in (-1, 1)]; window(m, 0, 5.0, D / 2, 1.4, 1.4, far, 1); window(m, 0, 5.0, -D / 2, 1.4, 1.4, far); m.box(0, .95, -D / 2 - .04, 1.1, 2.2, .1, WHITE); rowwin(m, (-2.4, 2.4), 1.8, -D / 2, 1.2, 1.4, far)
    m = M(22); f(m, '#8f3a2c', SLATE); return m
@thing('boathouseb', 700, 0)
def boathouseb(far):      # another: grey-green, a sun deck on its flat roof
    m = M(23); W, D = 8.4, 9.6; [m.rod((x, -3, z), (x, .8, z), .18, .18, 6, '#8f8573') for x in (-4, 0, 4) for z in (-4.6, 4.6)]; m.box(0, .7, 0, W + 2.0, .25, D + 2.0, DECK); clap(m, 0, .9, 0, W, 3.0, D, '#9fb0a2', far); corners(m, 0, .9, 0, W, 3.0, D, WHITE, .28); m.box(0, 3.9, 0, W + 1.0, .32, D + 1.0, WHITE)
    for a, b in (((-4.5, -5.1), (4.5, -5.1)), ((-4.5, 5.1), (4.5, 5.1)), ((-4.5, -5.1), (-4.5, 5.1)), ((4.5, -5.1), (4.5, 5.1))): balustrade(m, a, b, 4.22, far, .95)
    m.box(0, .95, D / 2 + .02, 5.0, 2.5, .1, '#2c3a40'); [sidewin(m, sd * W / 2, 1.7, (-2.8, 0, 2.8), 1.2, 1.4, far, sd) for sd in (-1, 1)]; rowwin(m, (-2.8, 0, 2.8), 1.7, -D / 2, 1.2, 1.4, far); m.rod((1.6, 4.2, 0), (1.6, 6.8, 0), .05, .05, 5, WHITE); m.lathe(1.6, 6.3, 0, [(1.7, 0), (.02, .7)], 8, '#e8b83a'); person(m, -1.5, 0, 2.9, far, '#3f78b0', '#e8e0cc', '#f0e8d0', y=4.22, arms=((-.24, .85, -.05), (.3, 1.6, -.1))); return m
def runabout(m, x, z, yaw, far, k=1.):      # a mahogany launch: bright deck, white line, two red cockpits
    q = M(1); n = 9 if not far else 5; S = []
    for i in range(n): t = i / (n - 1); w = 1.02 * (1 - max(0, t - .45) ** 2 * 3.0); w = max(w, .04); zz = 3.3 - 6.6 * t; h = .62 + .22 * t * t; S.append(((-w, h, zz), (-w * .75, -.15, zz), (w * .75, -.15, zz), (w, h, zz)))
    for a, b in zip(S, S[1:]): q.quad(a[0], a[1], b[1], b[0], '#7a3a20', gloss=.7, both=True); q.quad(a[3], b[3], b[2], a[2], '#7a3a20', gloss=.7, both=True); q.quad(a[0], b[0], b[3], a[3], '#9a5428', gloss=.7, both=True)
    q.quad(S[0][0], S[0][3], S[0][2], S[0][1], '#7a3a20', gloss=.6, both=True)
    for z1 in (.3, 1.7): q.box(0, .66, z1, 1.4, .06, 1.0, '#b8322c'); q.box(0, .7, z1 + .4, 1.4, .34, .16, '#c8443a')
    q.quad((-.8, .72, -.45), (.8, .72, -.45), (.7, 1.12, -.2), (-.7, 1.12, -.2), '#bcd0d8', gloss=.8, both=True); c, s = math.cos(yaw), math.sin(yaw); V = np.array(q.V) * k; o = np.c_[x + V[:, 0] * c + V[:, 2] * s, V[:, 1], z - V[:, 0] * s + V[:, 2] * c]; N = np.array(q.N); N = np.c_[N[:, 0] * c + N[:, 2] * s, N[:, 1], -N[:, 0] * s + N[:, 2] * c]; k0 = len(m.V); m.V += list(o); m.N += list(N); m.C += q.C; m.K += q.K; m.I += [k0 + i for i in q.I]
@thing('dock', 520, 0)
def dock(far):      # 24 m of a family's dock, away from the road (+z): a launch moored at it, two chairs at the end, towels, a ladder
    m = M(24); n = 24 if not far else 5; Y = .85
    for k in range(n): m.box(0, Y - .1, (k + .5) * 24 / n, 2.2, .1, 24 / n * (.94 if not far else 1), hue('#c9bfab', '#a89d88', R01(k)))
    [m.rod((sx * 1.05, -3, z), (sx * 1.05, Y + (.5 if z > 3 else 0), z), .11, .10, 6 if not far else 4, '#8f8573') for sx in (-1, 1) for z in (1, 6.5, 12, 17.5, 23)]; m.box(0, Y - .1, 25.5, 6.4, .1, 4.4, '#c4b9a4'); [m.rod((x, -3, z), (x, Y + .4, z), .11, .1, 5, '#8f8573') for x in (-3.1, 3.1) for z in (23.6, 27.4)]
    for x, c in ((-1.4, WHITE), (.6, '#d8443a')): m.quad((x - .4, Y + .42, 26.6), (x + .4, Y + .42, 26.6), (x + .4, Y + .28, 25.6), (x - .4, Y + .28, 25.6), c, both=True); m.quad((x - .4, Y + .26, 25.6), (x + .4, Y + .26, 25.6), (x + .32, Y + 1.15, 25.2), (x - .32, Y + 1.15, 25.2), c, both=True)
    runabout(m, 2.6, 15.5, 0, far, 1.15); return m
@thing('dockb', 520, 0)
def dockb(far):      # an L-shaped dock with a canopy lift and two children jumping off its end
    m = M(25); n = 18 if not far else 4; Y = .85; [m.box(0, Y - .1, (k + .5) * 18 / n, 1.9, .1, 18 / n * (.94 if not far else 1), hue('#c9bfab', '#a89d88', R01(k))) for k in range(n)]; m.box(-3.4, Y - .1, 17, 5.0, .1, 1.9, '#c4b9a4'); [m.rod((x, -3, z), (x, Y + .45, z), .1, .1, 5, '#8f8573') for x, z in ((-.9, 1), (.9, 1), (-.9, 9), (.9, 9), (.9, 18), (-5.7, 16.2), (-5.7, 17.8))]
    [m.rod((x, -3, z), (x, 3.4, z), .07, .07, 5, '#c9c6bc') for x in (2.0, 5.2) for z in (8, 14.4)]; m.quad((1.7, 3.3, 7.4), (3.6, 3.9, 7.4), (3.6, 3.9, 15), (1.7, 3.3, 15), '#2f5f9a', both=True); m.quad((3.6, 3.9, 7.4), (5.5, 3.3, 7.4), (5.5, 3.3, 15), (3.6, 3.9, 15), '#2a558a', both=True); runabout(m, 3.6, 11.2, 0, far, 1.05)
    for x, y, z, c in ((.2, 2.0, 20.4, '#e8a03a'), (-.8, 1.3, 21.8, '#3fa0b0')): person(m, x, z, 3.1, far, '#d9a07a', c, '#5a3a24', y=y - .3, arms=((-.4, 1.8, 0), (.4, 1.8, 0)))
    return m
@thing('mooring', 620, 0)
def mooring(far):      # a small sloop at her buoy, sail furled
    m = M(26); hull(m, 7.4, 2.2, .95, '#f2f0ea', '#c7a067', (11, 6)[far], (9, 5)[far]); m.box(0, .75, .3, 1.5, .42, 2.0, WHITE); m.rod((0, .7, -.7), (0, 9.2, -.7), .07, .045, 5, '#c9a878'); m.rod((0, 1.65, -.6), (0, 1.7, 2.9), .13, .10, 6, '#2f5a8c'); [m.rod((0, 9.0, -.7), (x, .9, z), .012, .012, 3, '#d8d8d4') for x, z in ((0, -3.6), (0, 3.5), (1.0, -.5), (-1.0, -.5))]; m.ball(.5, .1, -5.2, .34, '#e8742a', 7); return m
@thing('canoedog', 330, 0)
def canoedog(far): return L.canoe(True)(far)
@thing('heron', 260, 0)
def heron(far):      # a great blue heron on a mooring post, well over life
    m = M(27); g, d = '#8296a8', '#4a5a6c'; L.lump(m, (0, 1.2, 0), (.9, .5, .7), 30, 8, '#77736a', None, .15); s = 9 if not far else 6; [m.rod((x, 1.6, .02), (x * .6, 2.75, .05), .035, .045, 5, '#6a6050') for x in (-.09, .09)]; L.lump(m, (0, 3.1, .15), (.32, .36, .72), 31, s, g, None, .04); L.lump(m, (0, 3.0, .75), (.2, .18, .42), 33, s, d, None, .04); p = [(0, 3.3, -.42), (0, 3.75, -.66), (0, 4.2, -.42), (0, 4.65, -.55)]; [m.rod(a, b, .11 - .02 * i, .09 - .02 * i, s, g) for i, (a, b) in enumerate(zip(p, p[1:]))]; L.lump(m, (0, 4.72, -.68), (.10, .10, .20), 35, s, WHITE, None, .02); m.rod((0, 4.72, -.82), (0, 4.62, -1.5), .055, .012, 6, '#d8a83a'); m.rod((0, 4.80, -.7), (0, 4.72, -.05), .035, .01, 4, '#26303a'); return m
@thing('raft', 420, 0)
def raft(far):      # a swimming raft, four swimmers sunning
    m = M(28); m.box(0, .18, 0, 4.6, .22, 4.6, DECK); [m.lathe(x, -.2, z, [(.4, 0), (.4, .4)], 8, '#2f5f9a') for x in (-1.8, 1.8) for z in (-1.8, 1.8)]; m.rod((2.3, -.4, 0), (2.3, 1.2, 0), .04, .04, 4, WHITE)
    for x, z, c, y in ((-1.2, -.8, '#d8443a', .3), (.4, .7, '#2f9a8a', 2.0), (1.4, -1.0, '#e8b83a', -.7)): person(m, x, z, y, far, '#d9a07a', c, '#5a3a24', sit=1, y=.4 - .42, arms=((-.24, .45, -.25), (.24, .45, -.25)))
    person(m, -.4, 1.6, 2.6, far, '#d9a07a', '#3f78b0', '#3a2a20', y=.4, arms=((-.3, 1.9, -.1), (.3, .85, -.05))); return m


# ------------------------------------------------------------------------------------------------ vines, farms, orchard, sunflowers, maples
@thing('vines', 330, 0)
def vines(far):      # 6 m of a trellised row, along x: posts, wires, leaves in clumps, bunches under them, a rose at the end post
    m = M(35); R = m.R; Lx = 6.05; [m.rod((x, -.3, 0), (x, 1.85, 0), .045, .038, 5 if not far else 3, '#8a7a62') for x in (-2.95, 0)]; m.box(0, .06, 0, Lx, .02, .5, '#8a7550')
    for i in range(210 if not far else 46):
        k = 1 if not far else 2.1; x = -Lx / 2 + Lx * R.random(); top = 1.72 + .16 * math.sin(x * 3.1) + .1 * math.sin(x * 7.3); y = .62 + (top - .62) * R.random() ** .85; sd = -1 if R.random() < .6 else 1; z = sd * (.06 + .24 * R.random()); q = np.array([R.random() - .5, .75, sd * .8]); q /= np.linalg.norm(q); u = np.cross(q, [R.random() - .5, .4, R.random() - .5]); u /= np.linalg.norm(u); v = np.cross(q, u); c = np.array([x, y, z]); s = .19 * k * (.65 + .6 * R.random()); m.add([c - u * s, c - v * s * .8, c + u * s, c + v * s * .8], [q] * 4, rgb(('#5f8a30', '#4d7528', '#7a9a3a', '#668f34', '#456a26')[i % 5]) * (.72 + .45 * R.random() + .1 * y), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    if not far: [m.ball(-2.8 + 5.6 * (k + .5) / 9, .60 + .06 * (k % 3), -.12, .085, '#4a2f5a' if k % 2 else '#7a9a3a', 6, sy=1.5) for k in range(9)]; [m.rod((x, .05, 0), (x + .05, .8, 0), .035, .03, 4, '#5f4a38') for x in (-2.2, -.8, .7, 2.1)]
    return m
@thing('rosepost', 140, 0)
def rosepost(far): m = M(36); m.rod((0, 0, 0), (0, 1.9, 0), .07, .06, 5, '#8a7a62'); leafs(m, 0, .75, 0, .45, .6, .45, 60, far, LEAF, .09, ['#c8323a', '#e05a6a']); return m
@thing('tasting', 760, 0)
def tasting(far):      # the vineyard's tasting barn: dark boards, a glazed gable to the road, a terrace of parasols, barrels
    m = M(37); W, D, H, R_ = 12., 20., 4.4, 5.4; c = '#6b4a34'; m.box(0, -2.4, 0, W + .3, 2.8, D + .3, STONE); clap(m, 0, .4, 0, W, H, D, c, far, .3); gable(m, 0, .4 + H, 0, W, D, R_, c, '#59605f', far, .7, 12); z = -D / 2
    face(m, -4.2, 4.2, .5, 4.4, z - .03, '#c9a45e', glow=.12, gloss=.6); m.add([(-3.9, 4.75, z - .03), (3.9, 4.75, z - .03), (0, 8.3, z - .03)], [(0, 0, -1)] * 3, rgb('#c9a45e'), [0, 2, 1], .12, .6)
    for x in (-4.2, -2.1, 0, 2.1, 4.2): m.box(x, .4, z - .08, .2, 4.3 + max(0, (1 - abs(x) / 4.6) * 3.7), .14, '#e6dcc4')
    m.box(0, 4.45, z - .08, 8.8, .28, .16, '#e6dcc4'); m.box(0, 9.0, z - .75, .2, .5, .2, WHITE); m.box(0, .05, z - 4.2, 17, .3, 8.2, '#b9ad98')
    for sd in (-1, 1): sidewin(m, sd * W / 2, 1.4, (-6, -2, 2, 6), 1.5, 1.8, far, sd, frame='#e6dcc4')
    rowwin(m, (-3, 3), 1.4, D / 2, 1.5, 1.8, far, 1); m.box(0, 9.7, 2, 1.9, 1.6, 1.9, WHITE); hip(m, 0, 11.5, 2, 1.9, 1.9, 1.2, '#59605f', 1, .3, .02, .02, 3)
    for x, zz, q in ((-6, z - 3, '#7a2f4a'), (-2.6, z - 5.6, '#ece2c8'), (2.8, z - 5.2, '#7a2f4a'), (6.2, z - 3, '#ece2c8')): m.rod((x, .3, zz), (x, 2.9, zz), .045, .04, 5, '#e6dcc4'); m.lathe(x, 2.45, zz, [(1.7, 0), (.02, .7)], 8, q); m.lathe(x, 1.05, zz, [(.62, 0), (.62, .05), (.02, .06)], 9, '#d8c8a4'); m.rod((x, .3, zz), (x, 1.05, zz), .05, .05, 5, '#5f4a38'); [person(m, x + a, zz + b, y, far, cc, '#4a5a70', '#efe6cc', sit=1, y=.35, arms=((-.2, .8, -.3), (.2, .9, -.35))) for a, b, y, cc in ((-1.0, 0, -1.5, '#e8e0cc'), (1.0, .1, 1.5, '#5f86b0'))]
    for x in (-7.4, -8.3, 7.6): m.lathe(x, .1, z - .4, [(.32, 0), (.44, .45), (.32, .95), (.02, .96)], 10, '#8a5f3a'); not far and m.ring(x, .35, z - .4, .42, .025, 10, '#4a4a48', (0, 1, 0), 4)
    m.box(0, 5.5, z - .10, 0.01, .01, .01, c); return m
@thing('dairybarn', 900, 0)
def dairybarn(far):      # the great red barn: fieldstone below, white-trimmed boards, a gambrel roof, two cupolas
    m = M(38); W, D, G, H = 13., 27., 2.6, 4.6; rf, rd = '#7a8184', '#5f6669'; m.box(0, -2.4, 0, W + .2, 2.4 + G, D + .2, STONE); m.box(0, G, 0, W, H, D, RED); Q = [(W / 2, G + H), (W / 2 - 2.4, G + H + 4.1), (0, G + H + 6.0)]
    for sd in (-1, 1):
        z = sd * D / 2; V = [(-Q[0][0], Q[0][1], z), (-Q[1][0], Q[1][1], z), (0, Q[2][1], z), (Q[1][0], Q[1][1], z), (Q[0][0], Q[0][1], z)]; [m.add([V[a], V[b], V[c]], [(0, 0, sd)] * 3, rgb(RED), [0, 1, 2, 0, 2, 1]) for a, b, c in ((0, 1, 3), (0, 3, 4), (1, 2, 3))]
    if not far:
        for k in range(1, 32): x = -W / 2 + W * k / 32; [m.box(x, G, sd * (D / 2 + .01), .045, H + (min(Q[2][1], Q[1][1] + (Q[1][0] - abs(x)) * .46 if abs(x) < Q[1][0] else Q[0][1] + (W / 2 - abs(x)) * 1.7) - Q[0][1]), .03, REDD) for sd in (-1, 1)]
        for k in range(1, 64): z = -D / 2 + D * k / 64; [m.box(sx * (W / 2 + .01), G, z, .03, H, .045, REDD) for sx in (-1, 1)]
        for k in range(120): sd = 1 if k % 2 else -1; z = -D / 2 + (D - .8) * m.R.random(); y = (G - .5) * m.R.random(); x = sd * (W / 2 + .108); w = .4 + .5 * m.R.random(); m.quad((x, y, z), (x, y, z + w), (x, y + .36, z + w), (x, y + .36, z), tint(STONE, .8 + .35 * m.R.random()), both=True)
    for sx in (-1, 1): a, b = (-D / 2 - .6, D / 2 + .6) if sx > 0 else (D / 2 + .6, -D / 2 - .6); slope(m, (sx * (Q[0][0] + .5), Q[0][1] - .75, a), (sx * (Q[0][0] + .5), Q[0][1] - .75, b), (sx * Q[1][0], Q[1][1] + .1, b), (sx * Q[1][0], Q[1][1] + .1, a), rf, rd, far, 8); slope(m, (sx * Q[1][0], Q[1][1] + .1, a), (sx * Q[1][0], Q[1][1] + .1, b), (0, Q[2][1] + .1, b), (0, Q[2][1] + .1, a), rf, rd, far, 5)
    corners(m, 0, G, 0, W, H, D, WHITE, .36)
    for sd in (-1, 1):
        z = sd * (D / 2 + .05); m.box(0, G, z, 4.8, 4.4, .12, WHITE); [m.box(q, G + .15, z + sd * .05, 2.15, 4.05, .08, REDD) for q in (-1.16, 1.16)]
        for q in (-1.16, 1.16): zz = z + sd * .11; [m.quad((q - 1.0, G + .2 + .16 * (1 - u) * 0, zz), (q - .78, G + .2, zz), (q + 1.0, G + 4.1, zz), (q + .78, G + 4.1, zz), WHITE, both=True) if u else m.quad((q + 1.0, G + .2, zz), (q + .78, G + .2, zz), (q - 1.0, G + 4.1, zz), (q - .78, G + 4.1, zz), WHITE, both=True) for u in (0, 1)]
        m.box(0, G + H + 1.6, z, 1.9, 1.9, .12, WHITE); m.box(0, G + H + 1.75, z + sd * .05, 1.6, 1.6, .08, REDD); rowwin(m, (-4.6, 4.6), G + 1.4, sd * D / 2, 1.1, 1.3, far, sd); sidewin(m, sd * W / 2, G + 1.6, [-11, -7.3, -3.7, 0, 3.7, 7.3, 11], 1.0, 1.2, far, sd); sidewin(m, sd * (W / 2 + .1), .7, [-10, -5, 0, 5, 10], 1.2, 1.0, far, sd)
    for z in (-7, 7): m.box(0, Q[2][1] - .4, z, 1.9, 2.3, 1.9, WHITE); [m.box(0, Q[2][1] + .4, z + s * .98, 1.2, 1.1, .05, '#8a9296') for s in (-1, 1)]; hip(m, 0, Q[2][1] + 2.2, z, 1.9, 1.9, 1.4, rf, 1, .35, .02, .02, 3); m.rod((0, Q[2][1] + 3.5, z), (0, Q[2][1] + 4.7, z), .04, .03, 4, '#22302c')
    return m
@thing('silos', 900, 0)
def silos(far):      # one of pale staves, one deep blue
    m = M(39); s = 18 if not far else 9
    for x, z, r, h, c, t in ((0, 0, 2.6, 15.5, '#cfcabc', '#a9aeb0'), (6.0, 1.4, 2.3, 19.5, '#2a4f80', '#dfe4e6')):
        m.lathe(x, -1.5, z, [(r, 0), (r, h + 1.5)], s, c); m.lathe(x, h, z, [(r + .06, 0), (r * .92, r * .4), (r * .55, r * .78), (.04, r * .95)], s, t); [m.ring(x, y, z, r + .03, .05, s, tint(c, .72 if c[1] == 'c' else 1.3), (0, 1, 0), 3) for y in np.arange(1.2, h, 1.3 if not far else 4)]; m.box(x, 0, z - r - .15, .7, h, .3, tint(c, .8))
    return m
@thing('hayrack', 200, .5)
def hayrack(far):      # a wagon of square bales, two farm children on top
    m = M(40); m.box(0, .95, 0, 5.6, .14, 2.3, WOOD); [(m.ring(x, .5, z, .42, .10, 12 if not far else 7, '#3a3a38', (0, 0, 1), 5), m.lathe(x, .5, z - .05, [(.3, 0), (.3, .1)], 8, '#c8322a', axis=(0, 0, 1))) for x in (-1.9, 1.9) for z in (-1.1, 1.1)]
    for k in range(3):
        for i in range(5 - k):
            for j in range(3 if k < 2 else 1): m.box(-2.2 + (i + k * .5) * 1.08, 1.1 + k * .5, -.75 + j * .75 if k < 2 else 0, 1.02, .47, .70, hue('#d0b45c', '#b89a48', m.R.random()))
    [person(m, x, 0, y, far, c, '#3f5878', '#d8b04a', sit=1, y=2.1, arms=((-.24, .5, -.25), (.3, 1.3, -.2))) for x, y, c in ((-.5, .2, '#c8322a'), (.6, -.3, '#f0e8d8'))]; return m
@thing('farmstand', 260, .4)
def farmstand(far):      # corn, tomatoes, peaches under a striped roof, a painted board
    m = M(41); [m.box(x, 0, z, .14, 2.5 + (.5 if z < 0 else 0), .14, WHITE) for x in (-2.7, 2.7) for z in (-1.2, 1.2)]; n = 10
    for k in range(n): a, b = -3.1 + 6.2 * k / n, -3.1 + 6.2 * (k + 1) / n; m.quad((b, 3.0, -1.8), (a, 3.0, -1.8), (a, 2.45, 1.5), (b, 2.45, 1.5), '#2f6a4a' if k % 2 else '#f4f0e4', both=True)
    for j, (y, z) in enumerate(((.75, -1.0), (1.1, -.2))):
        m.box(0, y - .1, z, 5.2, .1, .9, WOOD); [m.box(x, 0, z, .1, y, .1, WOOD) for x in (-2.4, 0, 2.4)]
        for i in range(6): x = -2.2 + i * .88; m.box(x, y, z, .8, .16, .7, '#b08a5a'); c = ('#d8322a', '#f0c84a', '#f09a5a', '#6f9a3a', '#7a3f8a', '#e8d8a0')[(i + j * 2) % 6]; [m.ball(x - .28 + .19 * (q % 4), y + .2, z - .2 + .2 * (q // 4), .11, c, 5) for q in range(12 if not far else 3)]
    m.box(0, 3.0, -1.75, 3.8, .75, .08, '#24443a'); write(m, 'SWEET CORN', 0, 3.17, -1.80, .42, '#f4e6b8', most=3.4); person(m, 1.4, .9, 0, far, '#3f78b0', '#4a5a70', '#e8d8a0', arms=((-.22, 1.1, -.35), (.22, 1.1, -.35))); return m
@thing('appletree', 330, .9)
def appletree(far):      # a trained old apple, round crown to 4.6 m, hung with red
    m = M(42); m.rod((0, -.2, 0), (.08, 1.3, 0), .20, .15, 7 if not far else 4, '#6f6152'); [m.rod((.08, 1.2, 0), (math.cos(a) * 1.3, 2.5, math.sin(a) * 1.3), .10, .05, 5 if not far else 3, '#6f6152') for a in (0.3, 1.9, 3.4, 4.9)]
    for x, y, z, r in ((0, 3.3, 0, 1.55), (1.0, 2.75, .5, 1.1), (-.95, 2.8, .4, 1.15), (.1, 2.7, -1.0, 1.15), (-.1, 2.75, 1.05, 1.1)): leafs(m, x, y, z, r, r * .86, r, 100 if not far else 54, far, '#567a34', .20 if not far else .24)
    for k in range(46 if not far else 16):
        v = m.R.normal(size=3); v /= np.linalg.norm(v); c = np.array([v[0] * 1.95, 2.95 + v[1] * 1.35, v[2] * 1.95]); col = '#c8261f' if k % 5 else '#e0a03a'
        if not far: m.ball(*c, .12, col, 5)
        else: u = np.cross(v, [0, 1, .1]); u /= np.linalg.norm(u); w = np.cross(v, u); c = c * 1.03; m.add([c - u * .17, c - w * .17, c + u * .17, c + w * .17], [v] * 4, rgb(col), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
@thing('applecrates', 160, .5)
def applecrates(far): 
    m = M(43); [m.rod((x, 0, .6), (x * .35, 3.3, -.2), .035, .03, 4, '#b08a5a') for x in (-.4, .4)]; [m.rod((-.37 + k * .035, .4 + k * .42, .5 - k * .1), (.37 - k * .035, .4 + k * .42, .5 - k * .1), .025, .025, 4, '#b08a5a') for k in range(7)]
    for x, y, z in ((1.4, 0, 0), (2.3, 0, .2), (1.8, .48, .1), (-1.6, 0, -.2)): m.box(x, y, z, .84, .46, .6, '#b8925e'); [m.ball(x - .3 + .2 * (q % 4), y + .5, z - .18 + .18 * (q // 4), .11, '#c8261f' if q % 4 else '#d8a83a', 5) for q in range(12 if not far else 4)]
    person(m, -.9, -.6, .5, far, '#3f6a8a', '#4a5a70', '#e8d8a0', arms=((-.2, 1.2, -.35), (.25, 1.7, -.2))); return m
@thing('sunflowers', 520, 0)
def sunflowers(far):      # 6 × 3 m of sunflowers, their faces to −z
    m = M(44); R = m.R
    nx, nz = (8, 3) if not far else (7, 2); m.box(0, .02, 0, 6.0, .03, 3.0, '#6a5a3a')
    for i in range(nx):
        for j in range(nz):
            x, z = -3 + 6 * (i + .5 + .5 * (R.random() - .5)) / nx, -1.5 + 3 * (j + .5 + .5 * (R.random() - .5)) / nz; h = 1.75 + .4 * R.random(); k = 1 if not far else 1.55
            if not far: m.rod((x, 0, z), (x, h, z), .03, .025, 3, '#5f7f34')
            for q in range(3 if not far else 1): a = R.random() * 6.28; y = h * (.3 + .16 * q) if not far else h * (.35 + .35 * q); w = .30 * k; m.add([(x, y, z), (x + math.cos(a) * w - math.sin(a) * w * .45, y + .08, z + math.sin(a) * w + math.cos(a) * w * .45), (x + math.cos(a) * w * 1.9, y - .10, z + math.sin(a) * w * 1.9), (x + math.cos(a) * w + math.sin(a) * w * .45, y + .08, z + math.sin(a) * w - math.cos(a) * w * .45)], [(0, 1, -.3)] * 4, rgb('#557f34') * (.75 + .5 * R.random()), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
            tip = .35; r = .27 * k * (.85 + .3 * R.random()); s = 6; yaw = (R.random() - .5) * .8; ax = np.array([math.sin(yaw), tip, -math.cos(yaw)]); ax /= np.linalg.norm(ax); c = np.array([x, h + .04, z]) + ax * .05; u = np.cross(ax, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(u, ax)
            col = hue('#eda712', '#df8a0c', R.random()); m.add([c] + [c + (u * math.cos(t) + v * math.sin(t)) * r * (1 if q % 2 else .78) for q, t in enumerate(np.linspace(0, 6.283, s * 2 if not far else s, endpoint=False))], [ax] * (1 + (s * 2 if not far else s)), rgb(col), [w for q in range(s * 2 if not far else s) for w in (0, 1 + q, 1 + (q + 1) % (s * 2 if not far else s), 0, 1 + (q + 1) % (s * 2 if not far else s), 1 + q)])
            if far and i % 2: continue
            c2 = c + ax * .025; m.add([c2] + [c2 + (u * math.cos(t) + v * math.sin(t)) * r * .38 for t in np.linspace(0, 6.283, 6, endpoint=False)], [ax] * 7, rgb('#4a2f1c'), [w for q in range(6) for w in (0, 1 + q, 1 + (q + 1) % 6, 0, 1 + (q + 1) % 6, 1 + q)])
    return m
@thing('corn', 420, 0)
def corn(far):      # 6 × 3 m of standing corn, taller than a rider, its tassels gold
    m = M(48); R = m.R; nx, nz = (11, 3) if not far else (8, 2); m.box(0, .02, 0, 6.0, .03, 3.0, '#5f5030')
    for i in range(nx):
        for j in range(nz):
            x, z = -3 + 6 * (i + .5 + .4 * (R.random() - .5)) / nx, -1.5 + 3 * (j + .5 + .3 * (R.random() - .5)) / nz; h = 2.25 + .35 * R.random()
            if not far: m.rod((x, 0, z), (x, h, z), .028, .018, 3, '#6d8a3a')
            for q in range(4 if not far else 2):
                a = (q * 3.1416 + R.random() * 1.1); y = h * (.24 + .15 * q) if not far else h * (.3 + .34 * q); w = (.62, 1.0)[far] * (.8 + .4 * R.random()); b = (.055, .17)[far]; c, s_ = math.cos(a), math.sin(a); P_ = [(x, y, z), (x + c * w * .5, y + .24, z + s_ * w * .5), (x + c * w, y - .06, z + s_ * w)]; col = rgb('#4f7a2c') * (.75 + .5 * R.random())
                for (ax, ay, az), (bx, by, bz), k0, k1 in ((P_[0], P_[1], .7, 1), (P_[1], P_[2], 1, .1)): m.add([(ax - s_ * b * k0, ay, az + c * b * k0), (ax + s_ * b * k0, ay, az - c * b * k0), (bx + s_ * b * k1, by, bz - c * b * k1), (bx - s_ * b * k1, by, bz + c * b * k1)], [(0, 1, 0)] * 4, col, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
            for a in (.4, 2.4, 4.6) if not far else (.4,): m.add([(x - .03, h, z), (x + .03, h, z), (x + math.cos(a) * .16, h + .36, z + math.sin(a) * .16)], [(0, .6, -.8)] * 3, rgb('#d8b45c'), [0, 1, 2, 0, 2, 1])
    return m
@thing('windpump', 520, .5)
def windpump(far):      # a farm's old wind pump over its trough
    m = M(49); H = 10.5
    for sx in (-1, 1):
        for sz in (-1, 1): m.rod((sx * 1.4, -1.5, sz * 1.4), (sx * .22, H, sz * .22), .06, .05, 4, '#8a8f8e')
    for k in range(5 if not far else 3): y = 1.6 + k * (1.9 if not far else 3.4); w = 1.3 - (1.3 - .22) * y / H; [(m.box(0, y, sd * w, 2 * w, .06, .05, '#8a8f8e'), m.box(sd * w, y, 0, .05, .06, 2 * w, '#8a8f8e')) for sd in (-1, 1)]
    n = 16 if not far else 8
    for k in range(n): a, b = 6.283 * k / n, 6.283 * (k + .72) / n; m.quad((math.cos(a) * .5, H + .5 + math.sin(a) * .5, -.55), (math.cos(b) * .5, H + .5 + math.sin(b) * .5, -.45), (math.cos(b) * 1.9, H + .5 + math.sin(b) * 1.9, -.40), (math.cos(a) * 1.9, H + .5 + math.sin(a) * 1.9, -.6), '#c9cdc8' if k % 4 else '#b8322c', both=True)
    m.quad((0, H + .1, .5), (0, H + .5, .5), (.0, H + 1.3, 2.4), (.0, H - .2, 2.4), '#b8322c', both=True); m.rod((0, H + .5, -.5), (0, H + .5, .6), .06, .05, 5, '#5a5e60'); m.box(2.0, -1.2, 0, 1.2, 1.7, 2.0, '#8f8b84'); m.box(2.0, .42, 0, 1.0, .06, 1.8, '#5f8aa0', gloss=.7); return m
@thing('startroad', 60, 0)
def startroad(far):      # the street behind the start line, 16 m of it (the road itself begins at the line): asphalt, the double line, kerbs and pavements
    m = M(1); m.box(0, -.32, 0, 7.0, .34, 20, '#4a4643'); [m.box(x, .025, 0, .11, .004, 20, '#c8871c') for x in (-.13, .13)]; [(m.box(sx * 3.17, -.3, 0, .22, .55, 20, '#c9c5ba'), m.box(sx * 5.1, -.3, 0, 3.65, .54, 20, '#bdb8ac')) for sx in (-1, 1)]; return m


@thing('sugarhouse', 420, 0)
def sugarhouse(far, sign='MAPLE SYRUP'):      # the sugarhouse in the maples: grey boards, a vented ridge, cordwood under the eaves, a tin sign
    m = M(45); W, D, H = 7.4, 10., 3.0; c = '#93816c'; m.box(0, -2, 0, W + .2, 2.4, D + .2, STONE); clap(m, 0, .3, 0, W, H, D, c, far, .26); gable(m, 0, .3 + H, 0, W, D, 2.9, c, '#8a4a34', far, .7, 9); gable(m, 0, H + 3.0, 0, 1.8, 4.4, .9, c, '#8a4a34', max(1, far), .3, 3); m.box(0, H + 2.3, 0, 1.7, .8, 4.3, '#4a4038'); z = -D / 2; m.box(0, .3, z - .05, 2.3, 2.5, .1, '#8a2a24'); rowwin(m, (-2.5, 2.5), 1.2, z, 1.0, 1.1, far); window(m, 0, 4.0, z, 1.1, 1.0, far)
    m.box(0, 3.05, z - .12, 3.8, .62, .08, '#24443a'); write(m, sign, 0, 3.18, z - .17, .36, '#f4e6b8', most=3.5); [sidewin(m, sd * W / 2, 1.2, (-2.6, 2.6), 1.0, 1.1, far, sd) for sd in (-1, 1)]
    for sx in (-1, 1):
        for j in range(6 if not far else 2):
            for i in range(26 if not far else 6): q = (.17, .5)[far]; m.lathe(sx * (W / 2 + .1), .15 + j * q * 1.8, -4.4 + i * (8.8 / (26 if not far else 6)) + .1, [(q, 0), (q, .55), (.01, .56)], 5, hue('#c8a878', '#8f7050', m.R.random()), axis=(sx, 0, 0))
    m.rod((2.2, H + 1.2, 1.5), (2.2, H + 4.4, 1.5), .17, .17, 7, '#5a5e60'); return m
@thing('honeyhouse', 420, 0)
def honeyhouse(far): return sugarhouse(far, 'HONEY')
@thing('buckets', 130, 0)
def buckets(far):      # a maple trunk as thick as a barrel with three sap buckets on it (the crown is the wood's own)
    m = M(46); [m.lathe(math.cos(a) * .5, 1.0 + .14 * k, math.sin(a) * .5, [(.13, 0), (.17, .36), (.18, .38), (.01, .42)], 9 if not far else 5, '#b9bfc0', gloss=.5) for k, a in enumerate((-2.2, -1.5, -.8))]; return m
@thing('culvert', 190, 0)
def culvert(far):      # where the brook goes under the road: a low stone arch in a wall of fieldstones, boulders at its foot
    m = M(62); R = m.R; n = 9; m.box(0, -2.2, .75, 5.6, 2.15, .5, '#6b675e')
    for i in range(n): a = math.pi * (i + .5) / n; L.lump(m, (math.cos(a) * 1.25, -1.35 + math.sin(a) * 1.15, .42), (.27, .27, .3), 20 + i, 6 if not far else 4, '#8f8a7f', None, .1)
    seg = [(math.cos(math.pi * k / 10) * 1.1, -1.35 + math.sin(math.pi * k / 10) * 1.0, .46) for k in range(11)]
    for p, q in zip(seg, seg[1:]): m.quad((p[0], -2.2, .46), (q[0], -2.2, .46), q, p, '#14181a', both=True)
    for j in range(3 if not far else 2):
        for i in range(8): x = -2.6 + (i + .5) * .65 + .2 * (j % 2); y = -1.75 + j * .6; (math.hypot(x / 1.5, (y + 1.35) / 1.35) > 1) and L.lump(m, (x, y, .5), (.36, .30, .22), 60 + i + 9 * j, 6 if not far else 4, hue('#969186', '#6d695f', R.random()), None, .1)
    for i in range(7): L.lump(m, (-2.7 + i * .9, .02, .74), (.5, .13, .42), 90 + i, 7 if not far else 5, hue('#a09b90', '#807b70', R.random()), '#5a7434', .08, topfrom=.7)
    for i, (x, z, r) in enumerate(((-2.4, -.8, .7), (2.3, -1.0, .8), (-3.3, .2, .6), (3.2, .3, .65))): L.lump(m, (x, -1.0, z), (r, r * .75, r * .9), 110 + i, 9 if not far else 5, '#66635a', '#4f6a30', .2, topfrom=.5)
    return m
@thing('glen', 420, 0)
def glen(far):      # the rock the brook falls over: two walls of dark shale in long unbroken beds, hollowed in the middle, moss on their brows; its water is the scene's "stepFalls"
    m = M(71); R = m.R; cols = ('#4a4a43', '#3d3e39', '#57554c', '#44443d', '#504f47'); moss = ('#4c6b2c', '#3f5c27', '#5a7a34')
    def wall(y0, y1, z0, half, n):
        N = 26 if not far else 12; xs = [half * (2 * i / N - 1) for i in range(N + 1)]; ph = R.random(8) * 6.283; J = max(2, round((y1 - y0) / (.55 if not far else 1.1))); lip = lambda x: y1 + .9 * (1 - math.exp(-(x / 3.4) ** 2)) + .28 * math.sin(x * 1.3 + ph[0]) * (abs(x) > 2.6)
        def z(x, j): e = max(0, abs(x) / half - .72) / .28; return z0 - .5 * math.exp(-((abs(x) - 5) / 2.2) ** 2) + .014 * x * x + .16 * math.sin(x * .8 + ph[1] + j * .5) + .10 * math.sin(x * 2.3 + ph[2] + j * 1.7) + 6.5 * e * e
        out = [.26 * R.random() + .05 * (J - j) for j in range(J + 1)]; Y = lambda x, t: y0 + (lip(x) - y0) * t
        for j in range(J):
            c = rgb(cols[int(R.integers(5))]) * (.86 + .3 * R.random())
            for a, b in zip(xs, xs[1:]):
                t0, t1 = j / J, (j + 1) / J; k = 1.; wet = .72 if abs(a + b) < 7 else 1; za, zb = z(a, j) - out[j], z(b, j) - out[j]
                m.quad((b, Y(b, t0), zb), (a, Y(a, t0), za), (a, Y(a, t1) - .06, za + .03), (b, Y(b, t1) - .06, zb + .03), c * k * wet, both=True)      # the bed's face
                za1, zb1 = z(a, j + 1) - out[j + 1] + .06, z(b, j + 1) - out[j + 1] + .06; m.quad((a, Y(a, t1) - .06, za + .03), (b, Y(b, t1) - .06, zb + .03), (b, Y(b, t1), max(zb, zb1) + .25), (a, Y(a, t1), max(za, za1) + .25), c * .62 * wet if R.random() < .7 or wet < 1 else rgb(moss[1]) * .9, both=True)
        for a, b in zip(xs, xs[1:]): m.quad((a, lip(a) - .05, z(a, J) - out[J] - .1), (b, lip(b) - .05, z(b, J) - out[J] - .1), (b, lip(b) + .1, z(b, J) + n), (a, lip(a) + .1, z(a, J) + n), rgb(moss[int(R.integers(3))]) * (.85 if abs(a + b) > 6 else .5), both=True)
        for i in range(16 if not far else 7):
            x = (3.0 + (half * .86 - 3.0) * R.random()) * (-1 if i % 2 else 1); r = .5 + .7 * R.random(); L.lump(m, (x, lip(x) + .05, z(x, J) + .5), (r * 1.3, r * .55, r), 300 + i + int(y0), 9 if not far else 5, '#45453f', moss[i % 3], .2, topfrom=-.2)
    wall(5.2, 11.5, 15.9, 12, 5); wall(-2.6, 6.1, 7.9, 14, 7.6)
    for i, (x, z, r) in enumerate(((-3.6, 5.6, 1.0), (3.9, 5.2, 1.15), (-4.8, 2.8, .8), (4.6, 1.6, .85), (-3.4, -.4, .6), (3.0, -1.6, .55), (1.5, 6.6, .55), (-2.0, 14.2, .7))): L.lump(m, (x, (6.1 if z > 12 else -.5), z), (r * 1.15, r * .8, r), 340 + i, 11 if not far else 6, '#44443e', '#46642a', .22, topfrom=.25)
    for i in range(40 if not far else 12):      # ferns on the ledges
        x = (3 + 6 * R.random()) * (-1 if i % 2 else 1); up = i % 3 == 0; y = (11.9 if up else 6.6); zz = (15.4 if up else 7.4) + .014 * x * x - .4
        for q in range(6): a = 3.3 + 2.8 * q / 5; r = .6 + .4 * R.random(); m.quad((x - .06, y, zz), (x + .06, y, zz), (x + math.cos(a) * r + .03, y + .15 - .35 * R.random(), zz + math.sin(a) * r), (x + math.cos(a) * r - .03, y + .15, zz + math.sin(a) * r), hue('#5d8a35', '#42682a', R.random()), both=True)
    return m
@thing('mossrock', 190, .3)
def mossrock(far):      # three mossy boulders with ferns between them
    m = M(63); [L.lump(m, (x, .1, z), (r, r * .8, r * .95), 210 + i, 11 if not far else 6, '#45453f', '#3f5a28', .22, topfrom=.15) for i, (x, z, r) in enumerate(((0, 0, 1.25), (1.7, -.5, .75), (-1.4, .7, .9)))]
    for x, z in ((1.0, -1.1), (-.7, -1.2), (-2.3, 0)):
        for k in range(9 if not far else 4): a = k * 2.4; r = .8 + .3 * m.R.random(); m.quad((x - .1 * math.sin(a), .1, z + .1 * math.cos(a)), (x + .1 * math.sin(a), .1, z - .1 * math.cos(a)), (x + math.cos(a) * r + .03, .42 + .25 * m.R.random(), z + math.sin(a) * r), (x + math.cos(a) * r - .03, .45, z + math.sin(a) * r), hue('#5d8a35', '#42682a', m.R.random()), both=True)
    return m
FAIR = ['#c8433a', '#f0b93a', '#2f7fb0', '#f3f1ea', '#3f9a72', '#e2719a']
@thing('ferrislegs', 900, 0)
def ferrislegs(far):      # the Field Days' Ferris wheel, what stands still: four legs, the platform, a ticket box, strings of bulbs
    m = M(64); H = 15.5
    for sz in (-1, 1):
        for sx in (-1, 1): m.rod((sx * 6.2, -2, sz * 2.9), (0, H, sz * 2.0), .26, .2, 7 if not far else 4, WHITE)
        m.box(0, 5.2, sz * 2.55, 8.2, .22, .22, WHITE)
        for k in range(16 if not far else 0):
            for sx in (-1, 1): t = (k + .5) / 16; m.ball(sx * 6.2 * (1 - t), -2 + (H + 2) * t, sz * (2.9 - .9 * t) + sz * .28, .13, '#ffe9b0', 5, glow=.9)
    m.box(0, -2, -2.6, 9, 2.5, 3.6, '#8a3a34'); m.box(0, .5, -2.6, 9.2, .1, 3.8, '#c9b48a'); m.rod((0, H, -2.4), (0, H, 2.4), .4, .4, 8, '#c8433a')
    m.box(6.6, -1, -4.2, 1.9, 3.3, 1.9, '#f0b93a'); hip(m, 6.6, 2.4, -4.2, 1.9, 1.9, .9, '#c8433a', far, .3, rows=3); write(m, 'TICKETS', 6.6, 1.75, -5.17, .3, '#8a2a24', most=1.6); return m
@thing('ferriswheel', 900, 0)
def ferriswheel(far):      # and what turns: two rims, spokes, twelve round cars, a star of bulbs; it turns about its own middle
    m = M(65); R0 = 12.8; n = 24 if not far else 12; p = lambda i, r, z, q=n: (math.sin(i / q * 6.28318) * r, math.cos(i / q * 6.28318) * r, z)
    for z in (-1.55, 1.55):
        for i in range(n): m.rod(p(i, R0, z), p(i + 1, R0, z), .13, .13, 5 if not far else 3, '#f3f1ea'); m.rod(p(i, R0 * .62, z), p(i + 1, R0 * .62, z), .08, .08, 3, '#2f7fb0')
        for i in range(12): m.rod(p(i, .4, z * .8, 12), p(i, R0, z, 12), .10, .10, 4 if not far else 3, FAIR[i % 3])
        for i in range(12 if not far else 0): [m.ball(*p(i, r, z * 1.09, 12), .15, '#ffe9b0', 5, glow=.9) for r in (3.4, 5.2, 7.0, 8.8, 10.6)]
        for i in range(48 if not far else 0): m.ball(*p(i, R0 + .1, z * 1.09, 48), .14, '#ffe9b0', 5, glow=.9)
    for i in range(12): x, y, _ = p(i + .5, R0, 0, 12); m.lathe(x, y, -1.15, [(.2, 0), (.95, .25), (1.1, .7), (1.1, 1.6), (.95, 2.05), (.2, 2.3)], 12 if not far else 6, FAIR[i % 6], axis=(0, 0, 1)); m.rod((x, y, -1.6), (x, y, 1.6), .09, .09, 4, '#5a5e60')
    m.lathe(0, 0, -2.05, [(.05, 0), (1.5, .05), (1.5, .3), (.05, .35)], 16 if not far else 8, '#f0b93a', axis=(0, 0, 1)); return m
@thing('carouseltop', 620, 0)
def carouseltop(far):      # a carousel, what stands still: the step, the middle, the striped roof
    m = M(66); s = 24 if not far else 12; m.lathe(0, -1.6, 0, [(6.1, 0), (6.1, 1.95), (.1, 1.96)], s, '#b8a88a'); m.lathe(0, .3, 0, [(1.5, 0), (1.5, 4.4)], 12, '#f3f1ea')
    for k in range(12): a = k / 12 * 6.283; m.quad((math.cos(a) * 1.52, .9, math.sin(a) * 1.52), (math.cos(a + .42) * 1.52, .9, math.sin(a + .42) * 1.52), (math.cos(a + .42) * 1.52, 3.8, math.sin(a + .42) * 1.52), (math.cos(a) * 1.52, 3.8, math.sin(a) * 1.52), FAIR[k % 6], both=True)
    for k in range(s):
        a, b = k / s * 6.283, (k + 1) / s * 6.283; c = '#c8433a' if k % 2 else '#f3f1ea'; A, B = (math.cos(a) * 6.3, 4.6, math.sin(a) * 6.3), (math.cos(b) * 6.3, 4.6, math.sin(b) * 6.3); m.quad(A, B, (math.cos(b) * .3, 7.4, math.sin(b) * .3), (math.cos(a) * .3, 7.4, math.sin(a) * .3), c, both=True); m.quad((A[0], 3.9, A[2]), (B[0], 3.9, B[2]), B, A, '#f0b93a' if k % 2 else '#2f7fb0', both=True); (not far) and m.ball(A[0] * 1.01, 4.25, A[2] * 1.01, .12, '#ffe9b0', 5, glow=.9)
    m.rod((0, 7.3, 0), (0, 9.2, 0), .06, .04, 5, '#c9b48a'); m.quad((0, 8.5, 0), (1.3, 8.7, .1), (1.3, 9.0, .1), (0, 9.2, 0), '#c8433a', both=True); return m
@thing('carouselhorses', 420, 0)
def carouselhorses(far):      # and what turns: the boards and twelve horses
    m = M(67); m.lathe(0, .36, 0, [(5.8, 0), (5.8, .1), (1.6, .11)], 20 if not far else 10, '#9a6a3e'); s = 8 if not far else 5
    for k in range(12):
        r = 4.9 if k % 2 else 3.2; a = k / 12 * 6.283; x, z = math.cos(a) * r, math.sin(a) * r; t = (-math.sin(a), math.cos(a)); y = 1.45 + .35 * math.sin(k * 2.1); c = ('#f3f1ea', '#5a4030', '#b98a5a', '#d8d4cc')[k % 4]; f = lambda u, h, w=0: (x + t[0] * u + math.cos(a) * w, y + h, z + t[1] * u + math.sin(a) * w)
        m.rod((x, .4, z), (x, 4.4, z), .05, .05, 5, '#d8b24a'); m.rod(f(-.6, 0), f(.55, .06), .32, .30, s, c); m.rod(f(.5, .1), f(.9, .72), .2, .13, s, c); m.rod(f(.86, .74), f(1.25, .55), .13, .08, s, c); m.rod(f(-.62, .1), f(-.95, -.35), .1, .04, 4, '#3a2c22'); m.box(*f(0, .28), .5, .1, .5, FAIR[k % 6])
        for u, w, e in ((.45, .14, .4), (.45, -.14, .1), (-.5, .14, -.3), (-.5, -.14, -.05)): m.rod(f(u, -.1, w), f(u + e, -.85, w), .08, .05, 4, c)
    return m
@thing('booth', 260, .3)
def booth(far, c='#c8433a', sign='CORN DOGS'):      # a striped stall of the fair, its counter to the road, bulbs along the eave
    m = M(68); m.box(0, -.6, 0, 4.2, 1.6, 2.6, c); m.box(0, 1.0, -1.35, 4.4, .08, .5, '#c9b48a'); [m.rod((x, 0, z), (x, 2.7, z), .05, .05, 5, WHITE) for x in (-2, 2) for z in (-1.3, 1.3)]; m.box(0, 1.0, 1.2, 4.0, 1.7, .08, '#e8dcc0')
    for k in range(8): a, b = -2.4 + k * .6, -1.8 + k * .6; q = c if k % 2 else '#f3f1ea'; m.quad((a, 2.6, -1.9), (b, 2.6, -1.9), (b, 3.7, 0), (a, 3.7, 0), q, both=True); m.quad((a, 2.6, 1.7), (b, 2.6, 1.7), (b, 3.7, 0), (a, 3.7, 0), q, both=True); m.quad((a, 2.28, -1.9), (b, 2.28, -1.9), (b, 2.6, -1.9), (a, 2.6, -1.9), q, both=True); (not far) and m.ball((a + b) / 2, 2.25, -1.93, .07, '#ffe9b0', 5, glow=.9)
    [m.quad((x, 2.6, -1.9), (x, 2.6, 1.7), (x, 3.7, 0), (x, 3.7, .01), '#f3f1ea', both=True) for x in (-2.4, 2.4)]; m.box(0, 3.05, -1.95, 3.4, .62, .06, '#24405e'); write(m, sign, 0, 3.2, -2.03, .36, '#f4e6b8', most=3.1)
    for i in range(9 if not far else 3): m.ball(-1.7 + i * .42, 1.2, -1.3, .12, FAIR[i % 6], 6)
    return m
@thing('boothb', 260, .3)
def boothb(far): return booth(far, '#2f7fb0', 'LEMONADE')
@thing('boothc', 260, .3)
def boothc(far): return booth(far, '#3f9a72', 'RING TOSS')
@thing('giantchair', 520, .3)
def giantchair(far):      # an Adirondack chair as tall as a house's first floor, for a picture with the lake behind
    m = M(69); c, d = '#c8382e', '#a52c24'; K = 5.2
    def plank(a, b, w, t, col, ax=(1, 0, 0)):      # a board from a to b, w wide along ax
        a, b, ax = np.array(a, float) * K, np.array(b, float) * K, np.array(ax, float); u = (b - a) / np.linalg.norm(b - a); n = np.cross(u, ax); s, h = ax * w * K / 2, n * t * K / 2
        P_ = [e + i * s + j * h for e in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): m.quad(*[tuple(P_[i]) for i in q], col, both=True)
    for sx in (-1, 1): plank((sx * .33, -.15, -.42), (sx * .33, .55, -.42), .11, .035, d, (0, 0, 1)); plank((sx * .36, .56, -.52), (sx * .36, .56, .34), .13, .03, c); plank((sx * .27, .36, -.46), (sx * .27, -.12, .62), .1, .035, d, (0, 1, 0)); plank((sx * .33, .55, .28), (sx * .33, .08, .30), .08, .03, d, (0, 0, 1))
    for k in range(6): t = k / 5; plank((-.28, .40 - .19 * t, -.45 + .55 * t), (.28, .40 - .19 * t, -.45 + .55 * t), .095, .025, c if k % 2 else hexed_(c, 1.06), (0, -.33, .94))
    for k in range(7): x = (k - 3) * .092; plank((x, .14, .18), (x * 1.18, 1.10 - .012 * (k - 3) ** 2 * 1.6, .52), .084, .022, c if k % 2 else hexed_(c, 1.06))
    plank((-.32, .62, .38), (.32, .62, .38), .09, .03, d, (0, 1, 0)); return m
@thing('scope', 150, .4)
def scope(far): m = M(70); m.rod((0, -.2, 0), (0, 1.25, 0), .09, .07, 8, '#3f5a70'); m.box(0, 1.2, 0, .3, .3, .42, '#4f6f88'); m.rod((0, 1.42, -.45), (0, 1.5, .5), .10, .14, 9, '#4f6f88'); return m
@thing('hamletchurch', 700, 0)
def hamletchurch(far): return L.chapel(far)
@thing('goldbale', 200, .7)
def goldbale(far): m = M(47); s = 16 if not far else 8; m.lathe(-.7, .82, 0, [(.02, 0), (.86, .01), (.88, .1), (.88, 1.3), (.86, 1.39), (.02, 1.4)], s, '#c9ab58', axis=(1, 0, 0)); [m.ring(x, .82, 0, .5, .03, s, '#a88a40', (1, 0, 0), 3) for x in (-.72, .72)]; return m


# ------------------------------------------------------------------------------------------------ boats that move, bow at −z, the water at y 0
@boat('sk_mailboat')
def mailboat(far):      # 21 m of white and navy: two decks, an awning, a tall funnel, sacks and a flag, people at the rail
    m = M(51); Lz, B = 21., 5.0; n = (17, 9, 5)[far]; S = []
    for i in range(n): t = i / (n - 1); w = B / 2 * min(1, (1.35 * (1 - t)) ** .55 if t > .5 else 1) * (1 - .12 * (1 - min(1, t * 6))); w = max(w, .05); z = Lz / 2 - Lz * t; h = 1.5 + .75 * max(0, t - .45) ** 1.5 * 2; S.append((w, h, z))
    for (w0, h0, z0), (w1, h1, z1) in zip(S, S[1:]):
        for sx in (-1, 1): q = lambda w, h, z, k: (sx * w * k, h, z); m.quad(q(w0, -.6, z0, .8), q(w1, -.6, z1, .8), q(w1, .35, z1, .96), q(w0, .35, z0, .96), NAVY, gloss=.4, both=True); m.quad(q(w0, .35, z0, .96), q(w1, .35, z1, .96), q(w1, h1, z1, 1), q(w0, h0, z0, 1), WHITE, gloss=.4, both=True); m.quad(q(w0, h0 - .2, z0, 1.015), q(w1, h1 - .2, z1, 1.015), q(w1, h1 + .02, z1, 1.03), q(w0, h0 + .02, z0, 1.03), '#b8322c', both=True)
        m.quad((-w0, h0 - .05, z0), (w0, h0 - .05, z0), (w1, h1 - .05, z1), (-w1, h1 - .05, z1), '#b98a56', both=True)
    w0, h0, z0 = S[0]; m.quad((-w0, -.6, z0), (w0, -.6, z0), (w0, h0, z0), (-w0, h0, z0), WHITE, both=True)
    m.box(0, 1.4, 1.6, 3.7, 2.3, 12.4, WHITE); [m.box(sx * 1.87, 2.05, 1.6 - 5.2 + k * 1.75, .06, 1.15, 1.35, '#33454f', gloss=.7) for sx in (-1, 1) for k in range(7)]; m.box(0, 3.7, 1.4, 4.9, .18, 14.0, WHITE); m.box(0, 3.62, 1.4, 5.0, .10, 14.1, NAVY)
    for sx in (-1, 1):
        for k in range(9): m.rod((sx * 2.25, 3.85, -5.3 + k * 1.68), (sx * 2.25, 6.1 if k < 8 else 4.9, -5.3 + k * 1.68), .045, .04, 5 if far < 2 else 3, WHITE)
        for y in (4.3, 4.85): m.box(sx * 2.25, y, 1.4, .05, .06, 13.4, WHITE)
    m.box(0, 6.1, .7, 5.1, .16, 12.6, '#f6f1e4'); [m.quad((sx * 2.56, 5.85, -5.6 + k * 1.05), (sx * 2.56, 5.85, -4.55 + k * 1.05), (sx * 2.56, 6.12, -4.55 + k * 1.05), (sx * 2.56, 6.12, -5.6 + k * 1.05), '#2f5f9a' if k % 2 else '#f6f1e4', both=True) for sx in (-1, 1) for k in range(12)]
    m.box(0, 3.85, -5.0, 2.5, 2.2, 2.0, WHITE); m.box(0, 4.75, -6.02, 2.1, .85, .06, '#33454f', gloss=.7); [m.box(sx * 1.27, 4.75, -5.0, .05, .85, 1.5, '#33454f', gloss=.7) for sx in (-1, 1)]
    m.lathe(0, 6.2, 2.4, [(.55, 0), (.5, 2.0), (.5, 2.02), (.52, 2.5), (.4, 2.5)], (14, 8, 5)[far], NAVY); m.lathe(0, 7.4, 2.4, [(.56, 0), (.55, .5)], (14, 8, 5)[far], '#e8b83a'); m.rod((0, 1.5, Lz / 2 - .3), (0, 5.4, Lz / 2 + .5), .06, .04, 5, '#c9a878'); flag(m, 0, 4.0, Lz / 2 + .4, 2.3, min(1, far)); m.rod((0, 2.2, -9.6), (0, 6.4, -9.2), .06, .03, 5, '#c9a878'); m.quad((0, 5.4, -9.3), (0, 6.1, -9.25), (1.2, 5.75, -9.1), (1.2, 5.7, -9.1), '#b8322c', both=True)
    f = min(far, 2); [person(m, x, z, y, f, c, '#4a5a70', '#efe6cc', y=3.88, arms=((-.2, 1.0, -.3), (.35, 1.75, -.1) if k % 2 else (.2, 1.0, -.3))) for k, (x, z, y, c) in enumerate(((-1.8, -3, 1.57, '#c8443a'), (-1.8, -1.6, 1.57, '#e8b83a'), (-1.8, .4, 1.6, '#3f78b0'), (-1.8, 2.8, 1.5, '#f0e8d8'), (-1.8, 4.4, 1.6, '#5f9a6a'), (1.8, -2, -1.57, '#e87a9a'), (1.8, 1, -1.57, '#3f78b0'), (1.8, 3.8, -1.5, '#e8b83a')))]
    if far < 2: [L.lump(m, (x, 1.95, z), (.42, .42, .42), 60 + k, 7, '#cdbb94', None, .12) for k, (x, z) in enumerate(((-.7, -6.6), (.2, -6.9), (.9, -6.4), (.1, -7.8)))]; write(m, 'U.S. MAIL', 0, 6.35, -5.62, .5, NAVY, most=4)
    return m
def sloop(spin, stripe):
    def f(far):      # a wooden racing sloop, sails full, two aboard
        m = M(52); hull(m, 6.2, 2.0, .85, '#f4f1e8' if spin else '#8a4a26', '#c7a067', (11, 7, 5)[far], (9, 7, 5)[far]); H = 9.0; m.rod((0, .5, -.7), (0, H, -.7), .06, .035, 5, '#c9a878'); m.rod((0, 1.25, -.6), (0, 1.3, 2.7), .045, .04, 4, '#c9a878'); k = (6, 4, 2)[far]
        def sail(P0, P1, Q0, Q1, belly, c0, c1=None, band=None):      # luff P0→P1 (foot to head), leech Q0→Q1
            for i in range(k):
                for j in range(3):
                    p = lambda a, b: np.array(P0) * (1 - a) * (1 - b) + np.array(P1) * a * (1 - b) + np.array(Q0) * (1 - a) * b + np.array(Q1) * a * b + np.array([belly * math.sin(math.pi * b) * (1 - a * .6), 0, 0]); a0, a1, b0, b1 = i / k, (i + 1) / k, j / 3, (j + 1) / 3; m.quad(p(a0, b0), p(a0, b1), p(a1, b1), p(a1, b0), c1 if c1 and (i % 2 if band is None else i == band) else c0, both=True)
        sail((0, 1.45, -.62), (0, H - .1, -.7), (.35, 1.5, 2.6), (.05, H - .2, -.45), .55, '#fbf8ee', stripe, k - 2); sail((0, .95, -3.0), (0, H * .78, -.75), (.5, 1.1, -.2), (.05, H * .77, -.65), .42, '#fbf8ee')
        if spin: sail((-.9, 1.6, -4.3), (0, H * .86, -.9), (2.6, 1.5, -2.6), (.1, H * .86, -.8), 1.3, stripe, '#fbf8ee')
        [person(m, x, z, 1.57, far, c, '#e8e0cc', '#f4f0e4', sit=1, y=.35, arms=((-.2, .7, -.3), (.2, .7, -.3))) for x, z, c in ((-.75, .7, '#c8322a'), (-.75, 1.5, '#2f5f9a'))]; return m
    return f
boat('sk_sloopa')(sloop(0, '#2f5f9a')); boat('sk_sloopb')(sloop(1, '#d8342c')); boat('sk_sloopc')(sloop(1, '#e8a81e')); boat('sk_sloopd')(sloop(0, '#c8322a'))


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); out = P('models/skaneateles/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'Skaneateles Lake: tools/skaneateles/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    L.write(P('models/skaneateles/boats.json'), {n: f for n, f in BOATS.items()}, 'Skaneateles Lake’s boats: tools/skaneateles/kit.py')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()}); print({n: [len(f(q).I) // 3 for q in (0, 1, 2)] for n, f in BOATS.items()})


if __name__ == '__main__': main()
