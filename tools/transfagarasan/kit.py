#!/usr/bin/env python3
"""[transfagarasan treatment, 26 Dec 2026] What stands along the Transfăgărășan as one street kit (scene "roadKit"): the long low houses of a Saxon village with their gables to the street, high gates between them, the walled church; haystacks, fences, a mill; the chalet and the cable car by the Bâlea fall, the lodge at the lake; the sheepfold, the cheese stall, a stork on its nest, a storm-felled spruce. Fronts look along −z. Two levels each.
  python3 tools/transfagarasan/kit.py [-v]      → models/transfagarasan/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from roubaix.forms import K
from linncove.kit import lump, person, hue
import stelvio.street_kit as SV
KIT, REACH, FOOT = {}, {}, {}
TILE, TILE2, TILE3, PLINTH, STONE, STONED, STONEL, WOOD, WOODD, WOODL, GREYW, WHITE, CREAM, IRON, STRAW, STRAWD, GREEN, GLASS, SHINGLE = '#96503a', '#85452f', '#a35c42', '#8f897d', '#9b968b', '#6f6b63', '#bcb7ab', '#7a5233', '#503522', '#a37a50', '#857a6c', '#f0ebdf', '#e9dfc8', '#2c2f31', '#a3874f', '#7d6636', '#4d6a30', '#2f3a40', '#5b5650'


def thing(name, reach=150, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def half_hip(m, w, d, y, rise, col, over=.55, cut=.56, z0=0., back=True):
    """a steep roof whose ridge runs away from the street, its gable's tip cut back to a small hip"""
    h = w / 2; e = over * rise / h; yc = y + rise * cut; xc = h * (1 - cut); zt = (rise * (1 - cut)) * .75; za, zb = z0 - over * .8, z0 + d + over * .8; top = y + rise
    for sx in (-1, 1):
        lo, hi = sx * (h + over), sx * xc
        m.face((lo, y - e, za), (lo, y - e, zb), (hi, yc, zb), (hi, yc, za), col, (sx, 1, 0)); m.face((hi, yc, za), (hi, yc, zb if not back else zb), (0, top, zb - (zt if back else 0)), (0, top, za + zt), hue(col, TILE3, .15), (sx, 1, 0))
        m.face((lo, y - e - .14, za), (lo, y - e - .14, zb), (lo, y - e, zb), (lo, y - e, za), WOODD, (sx, 0, 0)); m.face((lo, y - e - .13, za), (hi, yc - .13, za), (hi, yc, za), (lo, y - e, za), WOODD, (0, 0, -1)); m.face((lo, y - e - .1, za), (hi, yc - .1, za), (hi, yc - .1, z0 + .1), (lo, y - e - .1, z0 + .1), WOODD, (0, -1, 0))
    m.tri((-xc - .25, yc - .12, za), (xc + .25, yc - .12, za), (0, top, za + zt), col, (0, 1, -1)); m.tri((-xc - .25, yc - .12, zb), (xc + .25, yc - .12, zb), (0, top, zb - zt), col, (0, 1, 1)); m.box(0, top - .05, (za + zb) / 2, .34, .16, d - 2 * zt + 1.0, hue(col, STONED, .3))
    return yc, xc


def gable(m, w, y0, y, rise, z, col, cut, to=-1):      # the wall under it: a wide foot, a tip cut level
    h = w / 2; xc = h * (1 - cut); m.face((-h, y0, z), (h, y0, z), (h, y, z), (-h, y, z), col, (0, 0, to)); m.face((-h, y, z), (h, y, z), (xc, y + rise * cut, z), (-xc, y + rise * cut, z), col, (0, 0, to))


def shutter_win(m, x, y, w, h, z, far, sh, lit=0):
    m.F(x - w / 2 - .16, x + w / 2 + .16, y - .14, y + h + .16, z - .03, WHITE); m.win(x, y, w, h, z - .03, far, lit, sill=False, lintel=WHITE)
    if far: [m.F(x + s * (w / 2 + .42) - .24, x + s * (w / 2 + .42) + .24, y, y + h, z - .05, sh) for s in (-1, 1)]; return
    m.box(x, y + h + .16, z - .10, w + .62, .13, .24, WHITE); m.box(x, y - .24, z - .10, w + .5, .10, .24, STONEL)
    for s in (-1, 1): m.box(x + s * (w / 2 + .42), y - .02, z - .07, .48, h + .04, .06, sh); [m.box(x + s * (w / 2 + .42), y + .12 + i * h / 6, z - .105, .36, .05, .02, hue(sh, '#ffffff', .22)) for i in range(6)]


def casa(seed, wall, trim, sh, w=8.6, d=17., eave=4.5, rise=5.7, tile=TILE, orn=0):
    def f(far):
        m = K(seed); cut = .54; z = 0; h = w / 2; m.box(0, -.9, d / 2, w + .14, 1.95, d + .14, PLINTH); gable(m, w, 1.0, eave, rise, z, wall, cut); gable(m, w, 1.0, eave, rise, d, wall, cut, 1)
        for sx in (-1, 1): m.face((sx * h, 1.0, 0), (sx * h, 1.0, d), (sx * h, eave, d), (sx * h, eave, 0), hue(wall, STONED, .08), (sx, 0, 0))
        yc, xc = half_hip(m, w, d, eave, rise, tile, cut=cut)
        for x in (-w * .23, w * .23): shutter_win(m, x, 1.75, 1.06, 1.85, z, far, sh, lit=.35 if (seed + (x > 0)) % 5 == 0 else 0)
        m.F(-h, h, eave - .16, eave + .06, z - .05, trim); [m.F(sx * h - (.5 if sx > 0 else 0), sx * h + (.5 if sx < 0 else 0), 1.0, eave - .16, z - .035, trim) for sx in (-1, 1)]
        for x in (-.95, .95): m.F(x - .34, x + .34, eave + 1.05, eave + 1.95, z - .03, trim); m.F(x - .22, x + .22, eave + 1.15, eave + 1.85, z - .05, WOODD)
        if not far:
            m.box(0, eave - .16, -.10, w + .2, .12, .24, trim); [m.box(sx * .30, eave + 2.45, -.05, .18, .34, .06, WOODD) for sx in (-1, 1)]
            if orn == 1: m.lathe(0, eave + 1.5, -.02, [(.40, 0), (.40, .07), (.30, .09), (.02, .10)], 12, trim, axis=(0, 0, -1))
            if orn == 2: [m.box(sx * (h - 1.5 - i * .52), eave + .5 + i * .60, -.05, .16, .62, .06, trim) for sx in (-1, 1) for i in range(3)]
            [m.box(x, 1.44, -.24, 1.3, .20, .26, WOODD) for x in (-w * .23, w * .23)]; [m.ball(x - .5 + .125 * i, 1.72, -.27, .13, ('#c3322c', '#e0689a', GREEN)[i % 3], 5) for x in (-w * .23, w * .23) for i in range(9)]
            for i in range(3): m.box(h + .03, 1.7, 3.2 + i * 4.2, .08, 1.7, 1.3, trim); m.box(h + .05, 1.8, 3.2 + i * 4.2, .08, 1.5, 1.05, GLASS, gloss=.5)
            m.box(-1.2, eave + rise - 1.7, d * .4, .9, 2.4, .8, '#a07a64'); m.box(-1.2, eave + rise + .7, d * .4, 1.1, .16, 1.0, STONEL)
        return m
    return f
PAINT = [('#7f9db4', WHITE, '#4a3a2c'), ('#cfa75a', WHITE, '#55692f'), ('#93a884', WHITE, '#6a4128'), ('#c98f78', CREAM, '#3f5a4c'), ('#e8e0cf', '#b9ab92', '#4f6d86'), ('#b8a3a8', WHITE, '#54402f'), ('#d9c48e', '#fbf6ea', '#7a3a2a'), ('#a9bcc2', WHITE, '#7a5233')]
for i, (a, b, c) in enumerate(PAINT): thing(f'tf_casa{i}', 420)(casa(40 + i, a, b, c, w=(8.6, 8.0, 9.0, 8.3)[i % 4], eave=(4.5, 4.3, 4.7)[i % 3], rise=(5.7, 5.3, 6.0, 5.5, 5.8)[i % 5], tile=(TILE, TILE2, TILE3)[i % 3], orn=i % 3))


def poarta(seed, wall, door, W=5.4):
    def f(far):      # the high wall between two houses: a round-arched cart gate, a small door beside it, tiles on top; W wide
        m = K(seed); h = 3.7; n = 10 if not far else 5; cx, r = -.62, 1.42; y0 = 1.9; m.box(0, -.8, .28, W, h + .8, .56, wall); m.saddle(-W / 2 - .04, W / 2 + .04, -.12, .68, h, .42, TILE, over=.16, side=False)
        m.F(cx - r, cx + r, 0, y0, -.03, door)
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n; p = lambda t, q: (cx + math.cos(t) * q, y0 + math.sin(t) * q, -.03); m.tri((cx, y0, -.03), p(a, r), p(b, r), door, (0, 0, -1)); m.face((*p(a, r)[:2], -.07), (*p(b, r)[:2], -.07), (*p(b, r + .24)[:2], -.07), (*p(a, r + .24)[:2], -.07), WHITE, (0, 0, -1))
        [m.box(cx + s * (r + .12), 0, -.02, .24, y0, .12, WHITE) for s in (-1, 1)]; m.F(1.55, 2.4, 0, 2.05, -.03, door); m.F(1.45, 2.5, 2.05, 2.2, -.05, WHITE); [m.F(x, x + .1, 0, 2.1, -.05, WHITE) for x in (1.45, 2.4)]
        if not far: [m.box(cx - r + .24 + i * .475, .05, -.05, .035, y0 + math.sqrt(max(0, r * r - (-r + .24 + i * .475) ** 2)) - .1, .03, hue(door, '#000000', .35)) for i in range(6)]; m.box(cx, .1, -.06, .06, 3.1, .05, IRON); [m.box(cx + s * .7, y, -.06, 1.2, .09, .04, IRON) for s in (-1, 1) for y in (.5, 2.0)]; m.box(1.45, 0, -.75, .1, .0, .1, STONE)
        return m
    return f
for i, (a, b) in enumerate((('#e4dbc8', '#6a4a2e'), ('#cfa75a', '#4e5f3a'), ('#9fb0b6', '#5c3b26'), ('#d6bfa2', '#7a3f2a'))): thing(f'tf_poarta{i}', 330)(poarta(60 + i, a, b))


@thing('tf_sura', 420)
def barn(far):      # the great barn across the yard's end, its ridge along the street
    m = K(70); w, d, h = 17., 9., 4.6; m.box(0, -.8, d / 2, w, .8 + 1.3, d, STONE); m.box(0, 1.3, d / 2, w - .1, h - 1.3, d - .1, WOOD); m.saddle(-w / 2, w / 2, 0, d, h, 5.4, TILE2, over=.7, gable=WOODD); m.F(-1.9, 1.9, 0, 3.9, -.05, WOODD)
    if not far: [m.box(-w / 2 + .6 + i * 1.12, 1.3, -.02, .06, h - 1.3, .05, WOODD) for i in range(15) if not 5 < i < 9]; m.box(0, 0, -.1, .08, 3.8, .06, WOODL); [m.box(s * .95, .2, -.09, .10, 3.6, .05, WOODL, yaw=0) for s in (-1, 1)]
    return m


@thing('tf_biserica', 1500)
def church(far):      # a walled church: a white nave, a square tower with a wooden gallery and a steep tiled spire with four small ones
    m = K(72); W2 = '#e9e3d4'; m.box(0, -1, 0, 7.6, 21, 7.6, W2); [m.box(sx * 3.9, -1, sz * 3.9, 1.5, 12.5, 1.5, STONEL) for sx in (-1, 1) for sz in (-1, 1)]; m.box(0, 20, 0, 9.4, .35, 9.4, WOODD); m.box(0, 20.35, 0, 9.2, 2.5, 9.2, WOOD); s = 4
    for sx, sz in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        for i in range(-3, 4): m.box(sx * 4.62 + (i * 1.25 if sz else 0), 21.2, sz * 4.62 + (i * 1.25 if sx else 0), .72 if sz else .06, 1.2, .72 if sx else .06, '#2a211a')
        m.box(sx * 3.84, 9.5, sz * 3.84, 1.0 if sz else .1, 2.4, 1.0 if sx else .1, GLASS); m.box(sx * 3.84, 15.6, sz * 3.84, 1.9 if sz else .1, 1.9, 1.9 if sx else .1, '#f7f2e6'); m.lathe(sx * 3.86, 16.55, sz * 3.86, [(.82, 0), (.82, .06), (.02, .07)], 14 if not far else 8, '#39424c', axis=(sx, 0, sz))
    P = lambda r, y: [(-r, y, -r), (r, y, -r), (r, y, r), (-r, y, r)]
    for (r0, y0), (r1, y1) in (((5.1, 22.7), (2.9, 26.2)), ((2.9, 26.2), (.12, 36.5))): A, B = P(r0, y0), P(r1, y1); [m.face(A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i], TILE2, (A[i][0] + A[(i + 1) % 4][0], 3, A[i][2] + A[(i + 1) % 4][2])) for i in range(4)]
    for sx in (-1, 1):
        for sz in (-1, 1): m.lathe(sx * 4.3, 22.6, sz * 4.3, [(1.25, 0), (1.15, .2), (.05, 5.0)], 8 if not far else 5, TILE2)
    m.rod((0, 36.3, 0), (0, 38.6, 0), .06, .04, 5, IRON); m.ball(0, 37.4, 0, .28, '#d9a63c', 8)
    m.box(0, -1, 14.5, 11, 9.5, 21.5, W2); h = half_hip(m, 11, 21.5, 8.5, 8.0, TILE, z0=3.8, cut=.8)
    for sx in (-1, 1): [(m.box(sx * 5.52, 2.2, 7.5 + i * 4.6, .1, 4.2, 1.2, GLASS, gloss=.4), m.box(sx * 5.9, -1, 5.2 + i * 4.6, 1.1, 7.6, .9, STONEL)) for i in range(4)]
    return m


@thing('tf_zid', 420)
def ringwall(far):      # 9 m of the church's old ring wall
    m = K(73); m.box(0, -1, 0, 9.05, 5.2, .9, '#d8cfba'); m.saddle(-4.53, 4.53, -.75, .75, 4.2, .75, TILE2, over=.15, side=False); [m.box(x, 2.2, -.47, .22, .9, .06, '#3a3128') for x in (-3, -.0, 3)]; return m


@thing('tf_pod', 140, 0)
def ditchbridge(far): m = K(74); m.box(0, -.35, 0, 3.2, .40, 2.6, '#6d675b'); [m.box(-1.2 + .6 * i, -.33, 0, .56, .40, 2.5, hue('#7a7365', '#5f5a50', m.R.random())) for i in range(5)]; return m


@thing('tf_trotuar', 200, 0)
def walk(far): m = K(75); m.box(0, -.5, 0, 7.1, .56, 1.7, '#8f887a'); m.box(0, -.5, -.92, 7.1, .575, .16, '#9d968a'); return m


@thing('tf_banca', 120)
def bench(far): m = K(76); m.box(0, .42, 0, 1.9, .07, .42, WOODL); m.box(0, .62, .24, 1.9, .34, .06, WOODL); [m.box(s * .75, 0, .03, .10, .95 if False else .45, .42, WOODD) for s in (-1, 1)]; return m


@thing('tf_dovleci', 120)
def pumpkins(far):      # the harvest put out by a gate: pumpkins, a crate of apples, maize
    m = K(77); m.box(0, 0, .2, 1.8, .34, .8, WOODL)
    for i in range(9 if not far else 4): m.ball(-.8 + .2 * i + m.R.uniform(-.05, .05), .50 if i % 2 else .16, -.55 if i % 2 == 0 else .2, m.R.uniform(.18, .30), ('#d9792a', '#c9621f', '#dd9a3c')[i % 3], 8 if not far else 5, sy=.76)
    m.box(1.5, 0, 0, .8, .4, .55, WOOD); [m.ball(1.2 + .12 * (i % 6), .44, -.18 + .17 * (i // 6), .075, '#b8322a', 5) for i in range(18 if not far else 0)]; far and m.box(1.5, .4, 0, .7, .1, .45, '#b8322a'); return m


@thing('tf_barza', 520, 0)
def stork(far):      # a pole with a cartwheel on it, the great nest of sticks, a stork standing on one leg
    m = K(78); m.rod((0, -.5, 0), (0, 8.6, 0), .16, .13, 7, WOODD); m.lathe(0, 8.5, 0, [(.05, 0), (.95, .02), (.95, .12), (.05, .14)], 12, WOODD); m.lathe(0, 8.6, 0, [(.7, 0), (1.25, .35), (1.32, .8), (1.0, .95), (.02, .82)], 13 if not far else 7, '#6d5a42'); R = m.R
    if not far: [m.rod((math.cos(a) * 1.0, 8.75 + R.uniform(0, .6), math.sin(a) * 1.0), (math.cos(a + R.uniform(-.9, .9)) * 1.55, 8.8 + R.uniform(0, .6), math.sin(a + .4) * 1.5), .025, .02, 3, ('#7d6a50', '#54432f')[i % 2]) for i, a in enumerate(np.linspace(0, 6.28, 26))]
    y = 9.42; m.rod((0, y, 0), (.02, y + .95, .05), .035, .03, 5, '#c8412c'); m.rod((.10, y + .95, .05), (.12, y + .62, -.16), .03, .025, 5, '#c8412c'); m.lathe(0, y + .92, .42, [(.02, 0), (.20, .16), (.27, .44), (.22, .74), (.10, .95), (.02, 1.0)], 9, '#f4f2ec', axis=(0, .34, -.94)); m.lathe(0, y + .90, .78, [(.02, 0), (.15, .2), (.24, .55), (.20, .8), (.02, .9)], 8, '#26272b', axis=(0, .30, -.95))
    m.rod((0, y + 1.22, -.46), (0, y + 1.72, -.62), .095, .065, 7, '#f4f2ec'); m.ball(0, y + 1.80, -.66, .12, '#f4f2ec', 8); m.rod((0, y + 1.79, -.74), (0, y + 1.62, -1.30), .045, .008, 5, '#d0452e'); return m


@thing('tf_capita', 320)
def haystack(far):      # hay heaped round a pole, taller than a man, its foot drawn in
    m = K(79); s = 16 if not far else 8; m.lathe(0, 0, 0, [(1.35, 0), (1.72, .5), (1.88, 1.0), (1.84, 1.5), (1.66, 2.1), (1.36, 2.7), (.98, 3.3), (.50, 3.9), (.12, 4.25)], s, STRAW); i = 0
    for j, v in enumerate(m.V): k = 1 + .08 * math.sin(5 * math.atan2(v[2], v[0]) + v[1] * 2.6) + .06 * math.sin(11 * math.atan2(v[2], v[0]) - v[1] * 3.1); m.V[j] = np.array((v[0] * k, v[1], v[2] * k)); m.C[j] = m.C[j] * (.70 + .32 * min(1, v[1] / 3) + .16 * math.sin(9 * math.atan2(v[2], v[0]) + v[1] * 2.2))
    m.rod((0, 3.9, 0), (.05, 5.4, 0), .06, .04, 5, GREYW); [m.rod((math.cos(a) * 1.75, .0, math.sin(a) * 1.75), (math.cos(a) * .5, 3.9, math.sin(a) * .5), .03, .025, 4, GREYW) for a in (0.4, 2.5, 4.6)]; return m


@thing('tf_gard', 190, 0)
def plankfence(far):      # 4 m of upright boards, some shorter than others
    m = K(80); [m.box(x, -.4, .06, .13, 1.75, .13, WOODD) for x in (-1.95, 0, 1.95)]; [m.box(0, y, .02, 4.1, .10, .05, GREYW) for y in (.35, .95)]
    for i in range(21 if not far else 7): w = .16 if not far else .5; x = -1.93 + 3.86 * i / (20 if not far else 6); m.box(x, .06, -.02, w, 1.18 + .12 * math.sin(i * 2.3), .035, hue(GREYW, WOOD, .2 + .3 * m.R.random()))
    return m


@thing('tf_nuiele', 190, 0)
def wattle(far):      # 4 m of woven hazel
    m = K(81); n = 9 if not far else 4; [m.rod((x, -.4, 0), (x + .02, 1.35, 0), .045, .035, 5 if not far else 3, WOODD) for x in np.linspace(-1.95, 1.95, n)]
    for j in range(9 if not far else 4):
        y = .10 + j * (.125 if not far else .28)
        for i in range(n - 1): x0, x1 = np.linspace(-1.95, 1.95, n)[i:i + 2]; s = .055 * (1 if (i + j) % 2 else -1); m.rod((x0, y, -s), (x1, y + .02, s), .05 if not far else .12, .05 if not far else .12, 4, hue('#8a6f4c', '#5f4a33', m.R.random()))
    return m


@thing('tf_moara', 420)
def mill(far):      # the water mill: a stone ground floor, boards above, a shingled roof to low eaves; the wheel is a thing of its own (tf_roata)
    m = K(82); w, d = 10, 7.5; m.box(0, -2.5, d / 2, w, 4.9, d, STONE); m.box(0, 2.4, d / 2, w + .5, 2.4, d + .5, WOOD); m.saddle(-w / 2 - .25, w / 2 + .25, -.25, d + .25, 4.8, 4.6, SHINGLE, over=.9, gable=WOOD); m.F(-1, .2, 0, 2.1, -.04, WOODD); [shutter_win(m, x, .7, .8, 1.0, 0, far, '#4e6a4a') for x in (2.6, -3.2)]
    [m.win(x, 3.0, .8, 1.0, -.26, far, frame=WOODL, lintel=WOODD, sill=False) for x in (-3, 0, 3)]; not far and [m.box(-w / 2 + .1 + i * .9, 2.4, -.27, .05, 2.4, .04, WOODD) for i in range(12)]; m.box(w / 2 + 2.2, 2.2, 2.6, 5.6, .16, .9, WOODD); [m.box(w / 2 + 2.2, 2.3, 2.6 + s * .42, 5.6, .42, .08, WOOD) for s in (-1, 1)]; m.box(w / 2 + 2.2, 2.42, 2.6, 5.5, .06, .74, '#7fa6a8', gloss=.8); return m


@thing('tf_stana', 420)
def fold(far):      # the shepherds' summer hut: logs, a low shingled roof, smoke from it, churns by the door
    m = K(84); w, d = 8, 5.5; m.box(0, -.8, d / 2, w + .3, 1.3, d + .3, STONED); [m.rod((-w / 2 - .3, .62 + i * .33, z), (w / 2 + .3, .62 + i * .33, z), .175, .175, 6 if not far else 4, hue(WOOD, GREYW, .3 + .4 * m.R.random())) for i in range(6) for z in (0, d)]; [m.rod((x, .45 + i * .33, -.3), (x, .45 + i * .33, d + .3), .175, .175, 6 if not far else 4, hue(WOOD, GREYW, .5)) for i in range(6) for x in (-w / 2, w / 2)]
    m.saddle(-w / 2, w / 2, 0, d, 2.5, 2.9, SHINGLE, over=1.0, gable=GREYW); m.F(-.6, .6, .3, 2.2, -.2, WOODD); m.box(2.2, 1.3, -.19, .7, .6, .06, GLASS); [m.lathe(1.2 + .5 * i, .0, -.8, [(.2, 0), (.2, .5), (.12, .62), (.12, .74), (.02, .74)], 8, '#a9b0b3') for i in range(3)]; m.box(-2.6, .45, -.9, 2.2, .10, .5, WOODL); [m.box(-2.6 + s * .9, 0, -.9, .12, .45, .4, WOODD) for s in (-1, 1)]; return m


@thing('tf_tarc', 190, 0)
def hurdle(far):      # 4 m of the fold's hurdles: four poles between crossed stakes
    m = K(85); [m.rod((x - .12, -.3, -.2), (x + .1, 1.35, .14), .05, .04, 4, GREYW) for x in (-1.9, 0, 1.9)]; [m.rod((-2.1, y, .02), (2.1, y + .04, -.02), .055, .045, 5 if not far else 3, hue(GREYW, WOOD, .3)) for y in (.25, .56, .87, 1.16)]; return m


@thing('tf_taraba', 300)
def stall(far):      # cheese, honey and smoked sausages under a red and white roof
    m = K(86); W = 4.2; m.box(0, 0, 0, W, .95, .9, WOODL); [m.box(s * W / 2, 0, z, .10, 2.7, .10, WOODD) for s in (-1, 1) for z in (-.6, 1.9)]
    for i in range(10): x0, x1 = -W / 2 - .3 + i * .48, -W / 2 + .18 + i * .48; c = WHITE if i % 2 else '#b9322b'; m.quad((x1, 2.45, -1.3), (x0, 2.45, -1.3), (x0, 3.1, 2.1), (x1, 3.1, 2.1), c, both=True); m.quad((x0, 2.45, -1.3), (x1, 2.45, -1.3), (x1, 2.12, -1.32), (x0, 2.12, -1.32), c, both=True)
    [m.lathe(-1.8 + .42 * i, .95 + .17 * j, -.1, [(.19, 0), (.21, .03), (.21, .13), (.19, .16), (.01, .16)], 11 if not far else 6, ('#e3c169', '#d3a548', '#efe2b8')[(i + j) % 3]) for i in range(5) for j in range(2 if i % 2 else 3)]; [m.lathe(.55 + .19 * (i % 7), .95, -.25 + .22 * (i // 7), [(.07, 0), (.07, .17), (.05, .18), (.06, .22), (.01, .22)], 6, ('#c98a22', '#a8641a', '#e0ac3a')[i % 3], gloss=.6) for i in range(14 if not far else 7)]
    m.rod((-W / 2, 2.2, -.5), (W / 2, 2.2, -.5), .02, .02, 3, IRON); not far and [m.ring(-1.7 + .3 * i, 2.0, -.5, .13, .035, 9, '#7a3020', (0, 0, 1), 4) for i in range(12)]; person(m, .5, 1.1, .1, far, '#7d3b36', '#3a4048', '#d8cfae', arms=((-.4, 1.1, -.35), (.35, 1.2, -.3))); return m


@thing('tf_izvor', 260)
def spring(far):      # a roadside spring under a little shingled roof
    m = K(87); m.box(0, -.4, .6, 3.6, 2.5, .8, STONE); m.box(0, -.4, -.4, 2.6, .95, 1.3, STONED); m.box(0, .42, -.4, 2.2, .1, .95, '#6f9aa0', gloss=.9); m.rod((0, 1.25, .3), (0, 1.15, -.25), .06, .05, 6, IRON); m.rod((0, 1.12, -.25), (0, .5, -.34), .04, .06, 5, '#d9eaee'); [m.box(s * 1.65, 0, -.9, .16, 2.7, .16, WOODD) for s in (-1, 1)]; m.saddle(-2.1, 2.1, -1.5, 1.3, 2.6, 1.25, SHINGLE, over=.3, gable=WOOD); return m


@thing('tf_foisor', 420)
def pavilion(far):      # a wooden lookout, eight-sided
    m = K(88); n = 8; P = [(math.cos(i * math.pi / 4 + .39) * 2.6, math.sin(i * math.pi / 4 + .39) * 2.6) for i in range(8)]; m.lathe(0, -1.2, 0, [(3.0, 0), (3.0, 1.35), (.02, 1.36)], 8, STONE)
    for i, (x, z) in enumerate(P): m.box(x, .15, z, .2, 2.5, .2, WOOD); a = P[(i + 1) % 8]; i != 5 and [m.rod((x, y, z), (a[0], y, a[1]), .055, .055, 4, WOODL) for y in (.65, 1.15)]
    m.lathe(0, 2.6, 0, [(3.6, 0), (3.5, .12), (1.7, 1.45), (.10, 2.9), (.02, 3.3)], 8, SHINGLE); return m


@thing('tf_trunchi', 260, 0)
def windthrow(far):      # a spruce the storm has laid down: root plate up, bare broken limbs; along x, 15 m
    m = K(89); m.rod((-6.5, .75, 0), (8.5, .42, .8), .42, .14, 9 if not far else 5, '#6f5c4a'); m.lathe(-6.9, .9, 0, [(.02, 0), (1.5, .05), (1.75, .3), (1.1, .62), (.4, .8)], 11 if not far else 7, '#54402e', axis=(1, 0, 0)); R = m.R
    [m.rod((-6.8, .9, 0), (-7.2 + R.uniform(-.3, .3), .9 + math.sin(a) * R.uniform(1.7, 2.4), math.cos(a) * R.uniform(1.7, 2.4)), .13, .03, 4, '#5d4836') for a in np.linspace(-.3, 3.5, 11 if not far else 5)]; [m.rod((x, .68 - .02 * x, .05 * x), (x + .5, .7 + R.uniform(.5, 1.5), R.uniform(-1.4, 1.4)), .05, .015, 3, '#7d6b58') for x in np.linspace(-3.5, 7.4, 20 if not far else 8)]; return m


@thing('tf_busteni', 320)
def logs(far):      # beech logs in a neat stack between two posts, 6 m long, their cut ends to the road
    m = K(91); r = .27; n = 0; [m.box(s * 2.5, -.3, z, .16, 2.9, .16, WOODD) for s in (-1, 1) for z in (.4, 4.6)]
    for j in range(5):
        for i in range(8 - j % 2):
            x = -1.95 + (j % 2) * r + i * 2 * r; y = r + j * r * 1.75; z = m.R.uniform(-.18, .18); m.rod((x, y, z), (x, y, z + 5), r * .97, r * .93, 8 if not far else 5, hue('#8c877c', '#6f6a60', m.R.random())); m.lathe(x, y, z, [(r * .96, 0), (.01, .012)], 8 if not far else 5, hue('#cfa873', '#b98d58', m.R.random()), axis=(0, 0, -1))
    return m


@thing('tf_ciot', 130)
def stump(far): m = K(90); m.lathe(0, -.2, 0, [(.62, 0), (.46, .25), (.42, .72), (.40, .73), (.01, .74)], 10 if not far else 6, '#66523f'); m.lathe(0, .535, 0, [(.36, 0), (.01, .01)], 10 if not far else 6, '#b9925f'); return m


def balcony(m, x0, x1, y, z, far, out=1.3):
    m.box((x0 + x1) / 2, y, z - out / 2, x1 - x0, .14, out, WOODD); m.box((x0 + x1) / 2, y + .95, z - out + .05, x1 - x0, .10, .12, WOODL)
    [m.box(x0 + .2 + i * .42, y + .14, z - out + .05, .13 if not far else .3, .82, .05, WOOD) for i in range(0, int((x1 - x0 - .2) / .42) + 1, 1 if not far else 2)]


def hut(m, w, d, floors, roof, far, seed, stone=1, rise=7.2, base='#c9c2b2'):
    """a mountain lodge, its long side to the front: a stone floor, boards above it, balconies, a great roof with dormers"""
    h0, fh = 3.4, 2.9; top = h0 + fh * (floors - 1); m.box(0, -3, d / 2, w, 3 + h0, d, STONE); m.box(0, h0, d / 2, w + .3, top - h0, d + .3, base); m.box(0, top - .02, d / 2, w + .3, .02, d + .3, base)
    m.saddle(-w / 2 - .15, w / 2 + .15, -.15, d + .15, top, rise, roof, over=1.5, gable=WOOD); n = int(w / 2.7)
    for f in range(floors):
        y = .9 if f == 0 else h0 + fh * (f - 1) + .75
        for i in range(n): x = -w / 2 + (i + .5) * w / n; (f == 0 and abs(x) < 1.5) or m.win(x, y, 1.15, 1.45, 0 if f == 0 else -.15, far, lit=.5 if (i * 5 + f * 3 + seed) % 6 == 0 else 0, frame=WOODD, lintel=STONEL if f == 0 else WOODL, sill=False)
        if f: balcony(m, -w / 2 + .3, w / 2 - .3, h0 + fh * (f - 1) + .02, -.15, far)
        for sx in (-1, 1): [m.box(sx * (w / 2 + (.16 if f else .01)), y, d * (.2 + .3 * k), .08, 1.4, 1.1, GLASS, gloss=.5) for k in range(3)]
    m.F(-1.0, 1.0, 0, 2.4, -.06, WOODD); m.box(0, 2.55, -1.0, 3.4, .16, 2.0, WOODD); [m.box(s * 1.5, 0, -1.8, .18, 2.6, .18, WOOD) for s in (-1, 1)]
    for i in range(3): x = (i - 1) * w * .29; y = top + rise * .30; z = d * .13; m.box(x, y, z + 1.2, 2.2, 1.7, 2.6, base); m.win(x, y + .35, 1.1, 1.1, z - .1, far, lit=.5 if i == seed % 3 else 0, frame=WOODD, lintel=WOODL, sill=False); [m.face((x + s * 1.5, y + 1.55, z - .5), (x + s * 1.5, y + 1.55, z + 3.6), (x, y + 2.8, z + 3.6), (x, y + 2.8, z - .5), roof, (s, 1, 0)) for s in (-1, 1)]; m.tri((x - 1.15, y + 1.7, z - .12), (x + 1.15, y + 1.7, z - .12), (x, y + 2.7, z - .12), WOOD, (0, 0, -1))
    m.box(w * .3, top + rise - 2.4, d * .6, 1.5, 3.4, 1.2, STONE); return top


@thing('tf_cabana', 1800)
def chalet(far): m = K(92); hut(m, 27, 13, 3, TILE, far, 1); return m


@thing('tf_lac', 1600)
def lodge(far): m = K(93); hut(m, 24, 12, 3, '#a03f2c', far, 2, rise=8.4, base=WOOD); return m


@thing('tf_salvamont', 900)
def rescue(far):      # the mountain rescue's house by the lake: small, white and red
    m = K(94); hut(m, 12, 8, 2, '#8c3a2c', far, 3, rise=5.0, base='#e8e2d4'); return m


@thing('tf_statie', 1600)
def station(far):      # the cable car's house: concrete and boards, an open mouth towards the valley's head (+x), a red cabin in it, the great wheel
    m = K(95); w, d, h = 16, 11, 8.5; C = '#b8b2a6'; m.box(0, -3, d / 2, w, 3.4, d, C); m.box(-w / 2 + .3, .4, d / 2, .6, h, d, C); [m.box(0, .4, z, w, h if z < 2 else h, .5, C) for z in (.25, d - .25)]; m.box(-3, .4, d / 2, 9, 4, d - .6, C); m.box(0, h + .4, d / 2, w + 1.6, .5, d + 1.6, WOODD)
    m.face((-w / 2 - 1, h + .9, -1), (w / 2 + 1.4, h + 2.9, -1), (w / 2 + 1.4, h + 2.9, d + 1), (-w / 2 - 1, h + .9, d + 1), '#a8392b', (0, 1, 0)); [m.face((-w / 2 - 1, h + .5, z), (w / 2 + 1.4, h + .5, z), (w / 2 + 1.4, h + 2.9, z), (-w / 2 - 1, h + .9, z), '#a8392b', (0, 0, s)) for z, s in ((-1, -1), (d + 1, 1))]; m.face((w / 2 + 1.4, h + .5, -1), (w / 2 + 1.4, h + .5, d + 1), (w / 2 + 1.4, h + 2.9, d + 1), (w / 2 + 1.4, h + 2.9, -1), '#a8392b', (1, 0, 0))
    m.F(-6, 1, 1.4, 3.6, -.03, GLASS, 0, .5); [m.F(x, x + .16, 1.4, 3.6, -.06, WHITE) for x in np.linspace(-6, .84, 6)]; m.F(3, 5, 0, 2.6, -.05, WOODD);     m.ring(4.6, 7.0, d / 2, 2.0, .16, 20 if not far else 10, IRON, (0, 1, 0), 5); m.box(6.0, 1.2, d / 2, 3.2, 2.5, 2.3, '#c8281f'); m.box(6.0, 2.2, d / 2, 3.24, 1.0, 2.34, GLASS, gloss=.6); m.box(6.0, 3.7, d / 2, 3.3, .14, 2.4, WHITE); m.rod((6, 3.8, d / 2), (6, 7.0, d / 2), .09, .09, 5, IRON)
    m.V = [np.array((-v[0], v[1], v[2])) for v in m.V]; m.N = [np.array((-v[0], v[1], v[2])) for v in m.N]      # (on the right of the road its mouth looks on up the valley)
    m.I = [k for t in range(0, len(m.I), 3) for k in (m.I[t], m.I[t + 2], m.I[t + 1])]; m.word('TELECABINA', 2.2, 5.0, -.08, 1.05, WHITE) if not far else m.F(-2.0, 6.4, 5.1, 6.0, -.05, WHITE); return m


@thing('tf_scara', 420, 0)
def rail(far):      # 4 m of a wooden rail at a lookout
    m = K(96); [m.box(x, -.4, 0, .14, 1.5, .14, WOODD) for x in (-1.95, 0, 1.95)]; [m.box(0, y, 0, 4.1, .11, .09, WOODL) for y in (.5, 1.0)]; return m


@thing('tf_catun', 900)
def farm(far):      # a farmstead on the plain: a painted house, its barn behind
    return casa(97, '#e8e0cf', '#8fa7b6', '#3f5f7a', w=9.2, d=12, eave=3.6, rise=5.2)(far)


@thing('tf_podul', 420, 0)
def parapet(far):      # 4 m of a low stone parapet on a bridge
    m = K(98); m.box(0, -.7, 0, 4.06, 1.45, .46, STONE); m.box(0, .75, 0, 4.08, .16, .62, STONEL); return m


@thing('tf_stalp', 420, 0)
def pillar(far):      # the pillar a bridge's parapet ends in
    m = K(100); m.box(0, -1.2, 0, .86, 2.35, .86, STONE); m.box(0, 1.15, 0, 1.04, .16, 1.04, STONEL); m.lathe(0, 1.31, 0, [(.66, 0), (.02, .30)], 4, STONEL); return m


@thing('tf_arc', 420, 0)
def arch(far):      # the side of a bridge as one sees it from the bank: a round stone arch 12 m wide, 26 m long; its top at the road
    m = K(99); L, r, n = 13, 6.0, 14 if not far else 7; top, low = -.1, -7.
    for i in range(n): a, b = math.pi * i / n, math.pi * (i + 1) / n; p = lambda t, q=r: (math.cos(t) * q, -5.4 + math.sin(t) * 4.1 * q / r); A, B = p(a), p(b); m.face((A[0], A[1], 0), (B[0], B[1], 0), (B[0], top, 0), (A[0], top, 0), STONE, (0, 0, -1)); C, D = p(a, r + .7), p(b, r + .7); m.face((*A, -.10), (*B, -.10), (*D, -.10), (*C, -.10), STONEL, (0, 0, -1)); m.face((*A, 0), (*B, 0), (*B, 1.2), (*A, 1.2), STONED, (0, -1, 0))
    [m.face((s * r, low, 0), (s * L, low, 0), (s * L, top, 0), (s * r, top, 0), STONE, (0, 0, -1)) for s in (-1, 1)]; m.box(0, top - .3, -.08, 2 * L, .28, .3, STONEL); return m


def crag(m, size, seed, n, col='#8b8a84', at=(0, 0, 0)):      # a boulder split along planes: flat faces with hard edges, lichen on what faces up
    from scipy.spatial import ConvexHull
    R = np.random.default_rng(seed); p = R.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p = np.sign(p) * np.abs(p) ** .60; p = p * np.array(size) * R.uniform(.82, 1.05, (n, 1)); p[:, 1] = np.maximum(p[:, 1] + size[1] * .35, -.35 * size[1]); H = ConvexHull(p); base = np.array(SV.rgb(col))
    for f, e in zip(H.simplices, H.equations):
        a, b, c = p[f]; k = np.cross(b - a, c - a); q = (a, b, c) if k @ e[:3] > 0 else (a, c, b); up = e[1]; key = tuple(np.round(e[:3], 2)); t = .90 + .16 * ((hash(key) % 97) / 97); c_ = base * t * (.80 + .22 * max(0, up)); c_ = c_ + (np.array(SV.rgb('#8f9068')) - c_) * (.35 * max(0, up - .35)); m.add([v + np.array(at) for v in q], [e[:3]] * 3, c_, [0, 1, 2])
for i, sz in enumerate(((1.2, .9, 1.0), (1.8, 1.25, 1.4), (2.7, 1.9, 2.1))):
    def rock(far, i=i, sz=sz):
        m = K(20 + i); m.marks = False; crag(m, sz, 330 + i, 22 if far else 95); far or [crag(m, np.array(sz) * k, 350 + i * 5 + j, 40, at=(math.cos(a) * sz[0] * 1.15, 0, math.sin(a) * sz[2] * 1.15)) for j, (a, k) in enumerate(((.6, .34), (2.7, .26), (4.4, .4)))]; return m
    thing(f'tf_stanca{i}', 260)(rock)
for n in ('sv_tisch', 'sv_wasserrad', 'sv_steg', 'sv_fernrohr', 'sv_kuebel', 'sv_trog', 'sv_wimpel', 'sv_laterne', 'sv_bachfels0', 'sv_bachfels1', 'sv_bachfels2'): KIT[n], REACH[n], FOOT[n] = SV.KIT[n], SV.REACH[n], SV.FOOT[n]


def main():
    from pack_kit import pack
    from pittsburgh_kit import two
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/transfagarasan/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'The Transfăgărășan: tools/transfagarasan/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items()})


if __name__ == '__main__': main()
