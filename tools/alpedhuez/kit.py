#!/usr/bin/env python3
"""[alpedhuez treatment, 26 Dec 2026] What stands along the road to the Alpe as one street kit (scene "roadKit"): the number stones of the 21 bends, one large thing for each bend, the church over bend 7, chalets and a lift station at the top, what marks the three cols and the farms between. A few things are taken ready packed from other routes' kits (BORROW).
  python3 tools/alpedhuez/kit.py [-v]      → models/alpedhuez/street.json      (needs matplotlib for the figures)"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from roubaix.forms import K
from linncove.kit import lump, person, hue
from pittsburgh_kit import rgb, two
from glockner.kit import glyphs
KIT, REACH, FOOT = {}, {}, {}
STONE, STONED, STONEL, PLASTER, SLATE, WOOD, WOODD, WOODL, WHITE, GLASS, IRON, ORANGE, ORANGE2, YELLOW, RED, BLUE, GREEN, STRAW, STRAWD = '#a9a498', '#837e74', '#cdc8bb', '#e8dfcc', '#6a6a6c', '#7e5636', '#5a3c26', '#a87d52', '#f3efe4', '#2f3a42', '#33373a', '#ff7a14', '#e85f06', '#f2c41c', '#c8282c', '#2358a8', '#3f6f45', '#d6b04e', '#b48e38'
BORROW = {'roubaix/land': ['rc_band0', 'rc_band1', 'rc_band2', 'rc_band3', 'rc_band4', 'rc_band5', 'rc_dais', 'rc_table', 'rc_tent', 'rc_stand0', 'rc_stand1', 'tw_bunting', 'tw_bunting2', 'tw_bench', 'tw_tub', 'tw_lamp', 'rc_flag0', 'rc_flag1', 'rc_flag2', 'rc_flag3', 'fd_tractor'], 'stelvio/street': ['sv_trog', 'sv_brunnen', 'sv_tisch', 'sv_fernrohr', 'sv_zaun', 'sv_wasserrad', 'sv_steg', 'sv_liege'], 'transfagarasan/street': ['tf_stana', 'tf_tarc', 'tf_stanca0', 'tf_stanca1', 'tf_stanca2', 'tf_taraba', 'tf_capita'], 'skaneateles/street': ['sunflowers', 'corn', 'hayrack']}


def thing(name, reach=200, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def text(m, s, x, y, z, high, col, wide=None, face=-1):      # letters on a front that looks along −z
    P = glyphs(s, high); w = P[..., 0].max() - P[..., 0].min(); k = min(1, wide / w) if wide else 1; mid = (P[..., 0].max() + P[..., 0].min()) / 2
    for t in P:
        q = [(x + face * (c[0] - mid) * k, y + c[1] * k, z) for c in t]; a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); q = q if a[2] * face > 0 else q[::-1]; m.add(q, [(0, 0, face)] * 3, rgb(col), [0, 1, 2])


def stone(n):
    def f(far):      # a great hewn slab, 3 m high, the bend's number painted white on blue: on orange at bend 7
        m = K(100 + n); o = n == 7; m.box(0, -.7, 0, 3.0, 1.05, 1.15, STONED); m.box(0, .32, 0, 2.55, 2.75, .62, STONEL); m.box(0, 3.05, 0, 2.8, .2, .82, STONE); m.box(0, .62, -.31, 2.2, 2.14, .06, ORANGE if o else BLUE); m.box(0, .72, -.33, 2.0, 1.94, .05, ORANGE2 if o else '#1b4687')
        text(m, str(n), 0, .98, -.37, 1.42, '#ffffff', 1.72); return m
    return f
for n in range(1, 22): thing(f'ah_nr{n:02d}', 620)(stone(n))


@thing('ah_arche', 900, .3)
def arch(far):      # over the road where the bends begin: two stone feet, a painted wooden bow with the words on it
    m = K(1); X = np.linspace(-6.4, 6.4, 13)
    for sx in (-1, 1): m.box(sx * 6.4, -.6, 0, 1.7, 3.2, 1.7, STONE); m.box(sx * 6.4, 2.6, 0, 1.95, .28, 1.95, STONEL); m.box(sx * 6.4, 2.88, 0, .9, 2.9, .5, WOOD)
    yy = lambda x: 5.6 + 1.3 * (1 - (x / 6.4) ** 2)
    for a, b in zip(X, X[1:]): m.face((a, yy(a), -.3), (b, yy(b), -.3), (b, yy(b) + 1.5, -.3), (a, yy(a) + 1.5, -.3), BLUE, (0, 0, -1)); m.face((a, yy(a), .3), (b, yy(b), .3), (b, yy(b) + 1.5, .3), (a, yy(a) + 1.5, .3), BLUE, (0, 0, 1)); m.face((a, yy(a) + 1.5, -.42), (b, yy(b) + 1.5, -.42), (b, yy(b) + 1.5, .42), (a, yy(a) + 1.5, .42), YELLOW, (0, 1, 0)); m.face((a, yy(a), -.42), (b, yy(b), -.42), (b, yy(b), .42), (a, yy(a), .42), YELLOW, (0, -1, 0)); [m.face((a, yy(a) + e, s * .43), (b, yy(b) + e, s * .43), (b, yy(b) + e + .16, s * .43), (a, yy(a) + e + .16, s * .43), YELLOW, (0, 0, s)) for e in (-.08, 1.42) for s in (-1, 1)]
    text(m, 'LES 21 VIRAGES', 0, 6.62, -.34, .74, '#ffffff', 8.6); return m


def wheel(m, x, y, r, col, far, t=.14, spokes=8):
    m.ring(x, y, 0, r, t, 14 if far else 26, col); [m.rod((x - r * math.cos(a), y - r * math.sin(a), 0), (x + r * math.cos(a), y + r * math.sin(a), 0), .03, .03, 4, '#d9d6cc') for a in np.linspace(0, math.pi, spokes + 1)[:-1]]; m.lathe(x, y, -.22, [(.2, 0), (.2, .44), (.01, .44)], 8, IRON, axis=(0, 0, 1))


@thing('ah_velo', 1500, .4)
def velo(far):      # a bicycle seven metres high, in red and white
    m = K(2); w = 3.0; wheel(m, -3.6, w, 2.75, '#22262a', far, .2, 9); wheel(m, 3.6, w, 2.75, '#22262a', far, .2, 9); c = RED; L = [((-3.6, w), (-.5, 2.6), .17), ((-.5, 2.6), (-1.7, 7.1), .2), ((-3.6, w), (-1.4, 6.0), .13), ((-1.45, 6.2), (2.75, 6.5), .2), ((-.5, 2.6), (2.95, 5.8), .22), ((3.6, w), (2.55, 7.0), .18), ((2.55, 7.0), (3.35, 7.25), .13)]
    [m.rod((*a, 0), (*b, 0), r, r, 6 if far else 9, c) for a, b, r in L]; m.box(-1.75, 7.05, 0, 1.5, .22, .5, '#22262a'); [m.rod((3.3, 7.25, s * .1), (3.35, 7.2, s * .85), .1, .1, 6, WHITE) for s in (-1, 1)]; [m.rod((3.35, 7.2, s * .85), (4.0, 6.7, s * .85), .1, .1, 6, WHITE) for s in (-1, 1)]; [m.rod((4.0, 6.7, s * .85), (3.3, 6.2, s * .85), .1, .1, 6, WHITE) for s in (-1, 1)]
    m.ring(-.5, 2.6, -.2, .75, .08, 16, YELLOW); [m.rod((-.5, 2.6, s * .25), (-.5 + s * .5, 2.6 - s * 1.0, s * .3), .09, .09, 6, IRON) for s in (-1, 1)]; [m.box(x, -.4, 0, .9, .7, 1.6, STONED) for x in (-3.6, 3.6)]; return m


@thing('ah_ruches', 240, .4)
def hives(far):
    m = K(3)
    for i, c in enumerate((YELLOW, '#6fa0c8', WHITE, '#d98a5a', '#8fb06a', YELLOW)): x = -3.6 + i * 1.45; [m.box(x + s * .3, 0, z, .1, .4, .1, WOODD) for s in (-1, 1) for z in (-.25, .25)]; m.box(x, .4, 0, .95, .55, .85, c); m.box(x, .95, 0, .98, .4, .88, hue(c, '#ffffff', .15)); m.box(x, 1.35, 0, 1.15, .1, 1.05, '#8d9296'); m.box(x, .46, -.45, .6, .06, .05, IRON)
    return m


def gable_roof(m, w, d, y, rise, col, over=.5, z0=0.):      # its ridge runs away from the road
    h = w / 2; e = over * rise / h
    for sx in (-1, 1): m.face((sx * (h + over), y - e, z0 - over), (sx * (h + over), y - e, z0 + d + over), (0, y + rise, z0 + d + over), (0, y + rise, z0 - over), col, (sx, 1.2, 0)); m.face((sx * (h + over), y - e - .22, z0 - over), (0, y + rise - .22, z0 - over), (0, y + rise, z0 - over), (sx * (h + over), y - e, z0 - over), WOODD, (0, 0, -1)); m.face((sx * (h + over), y - e - .02, z0 - over), (sx * (h + over), y - e - .02, z0 + d + over), (0, y + rise - .02, z0 + d + over), (0, y + rise - .02, z0 - over), WOODD, (-sx, -1.2, 0))


@thing('ah_chapelle', 420, .4)
def chapel(far):
    m = K(4); m.box(0, -.8, 3, 4.8, 4.2, 6.2, PLASTER); m.box(0, -.8, 3, 5.0, 1.2, 6.4, STONE); gable_roof(m, 4.8, 6.2, 3.4, 2.7, SLATE, .4, -.1); m.tri((-2.4, 3.4, -.1), (2.4, 3.4, -.1), (0, 6.1, -.1), PLASTER, (0, 0, -1)); m.box(0, -.2, -.14, 1.3, 2.5, .1, WOODD); m.box(0, 2.3, -.15, 1.6, .22, .12, STONEL); m.lathe(0, 4.1, -.1, [(.42, 0), (.42, .06), (.02, .07)], 12, GLASS, axis=(0, 0, -1))
    [m.box(s * .45, 5.8, .3, .22, 1.5, .5, STONE) for s in (-1, 1)]; m.box(0, 7.2, .3, 1.3, .2, .6, STONEL); m.lathe(0, 6.25, .3, [(.3, 0), (.26, .1), (.17, .45), (.02, .55)], 9, '#b98a3a', gloss=.5); m.rod((0, 7.4, .3), (0, 8.3, .3), .04, .04, 4, IRON); m.rod((-.25, 8.0, .3), (.25, 8.0, .3), .04, .04, 4, IRON); return m


@thing('ah_eglise', 1800, .4)
def church(far):      # the church over bend 7: a squat stone nave, a square tower, bells in its open top
    m = K(5); T = STONEL; m.box(0, -11, 0, 5.8, 24.5, 5.8, T); [m.box(sx * 2.75, -11, sz * 2.75, .9, 24.5, .9, STONE) for sx in (-1, 1) for sz in (-1, 1)]; m.box(0, 13.4, 0, 6.5, .35, 6.5, STONE)
    [m.box(sx * 2.5, 13.7, sz * 2.5, 1.1, 3.6, 1.1, T) for sx in (-1, 1) for sz in (-1, 1)]; m.box(0, 17.2, 0, 6.7, .5, 6.7, STONE); [m.lathe(x, 14.5, z, [(.95, 0), (.82, .25), (.55, 1.3), (.35, 1.75), (.03, 1.9)], 12 if not far else 7, '#b8893a', gloss=.6) for x, z in ((-.9, 0), (1.0, .2))]; m.rod((-2.4, 16.6, 0), (2.4, 16.6, 0), .12, .12, 5, WOODD)
    P = lambda r, y: [(-r, y, -r), (r, y, -r), (r, y, r), (-r, y, r)]; A = P(3.6, 17.7); [m.tri(A[i], A[(i + 1) % 4], (0, 25.5, 0), SLATE, (A[i][0] + A[(i + 1) % 4][0], 3, A[i][2] + A[(i + 1) % 4][2])) for i in range(4)]; m.rod((0, 25.3, 0), (0, 27.4, 0), .07, .05, 5, IRON); m.rod((-.5, 26.7, 0), (.5, 26.7, 0), .06, .06, 4, IRON)
    for a, b in ((0, -1), (-1, 0), (1, 0)): m.lathe(a * 2.93, 11.2, b * 2.93, [(1.05, 0), (1.05, .08), (.02, .09)], 16 if not far else 9, WHITE, axis=(a, 0, b)); m.box(a * 3.05, 11.2, b * 3.05, .09 if b else .06, .8, .09 if a else .06, IRON); m.box(a * 2.95, 6, b * 2.95, .6 if b else .12, 2.0, .6 if a else .12, GLASS)
    m.box(0, -2, 12.2, 9.6, 9.3, 18.8, PLASTER); m.box(0, -11, 12.2, 9.9, 12.0, 19.1, STONE); gable_roof(m, 9.6, 18.8, 7.3, 4.6, SLATE, .6, 2.8); m.tri((-4.8, 7.3, 2.8), (4.8, 7.3, 2.8), (0, 11.9, 2.8), PLASTER, (0, 0, -1)); m.tri((-4.8, 7.3, 21.6), (4.8, 7.3, 21.6), (0, 11.9, 21.6), PLASTER, (0, 0, 1))
    [m.box(sx * 4.86, 2.4, 6 + i * 4.3, .12, 2.9, 1.1, GLASS, gloss=.4) for sx in (-1, 1) for i in range(4)]; m.box(0, -1, -2.95, 1.9, 3.9, .15, WOODD); m.box(0, 2.9, -3.0, 2.4, .3, .25, STONE); return m


@thing('ah_tour', 700, .4)
def ruin(far):      # an old watchtower, its top broken away
    m = K(6); n = 10 if far else 16; R0 = 3.0; H = [8.5, 9.2, 9.0, 7.6, 6.2, 5.0, 4.2, 4.6, 5.8, 7.0, 7.4, 8.4, 9.6, 9.9, 9.3, 8.8]; h = lambda i: H[int(i * 16 / n) % 16]
    for i in range(n):
        a, b = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi; p = lambda t, r, y: (math.cos(t) * r, y, math.sin(t) * r); c = [STONE, STONEL, STONED][i % 3]
        for k in range(4): y0, y1 = -1 + (h(i) + 1) * k / 4, -1 + (h(i) + 1) * (k + 1) / 4; m.face(p(a, R0, y0), p(b, R0, y0), p(b, R0 - .02, y1), p(a, R0 - .02, y1), hue(STONE, [STONEL, STONED, STONE][(i * 2 + k) % 3], .28), (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
        m.face(p(a, 2.1, 0), p(b, 2.1, 0), p(b, 2.1, h(i)), p(a, 2.1, h(i)), STONED, (-math.cos((a + b) / 2), 0, -math.sin((a + b) / 2))); m.face(p(a, R0, h(i)), p(b, R0, h(i)), p(b, 2.1, h(i)), p(a, 2.1, h(i)), STONEL, (0, 1, 0)); j = h(i + 1)
        if abs(j - h(i)) > .1: m.face(p(b, R0, h(i)), p(b, 2.1, h(i)), p(b, 2.1, j), p(b, R0, j), STONED, (math.sin(b), 0, -math.cos(b)) if j > h(i) else (-math.sin(b), 0, math.cos(b)))
    m.box(0, 0, -2.95, 1.1, 2.2, .3, '#2a2622'); m.box(0, 2.2, -3.0, 1.6, .3, .4, STONEL); return m


@thing('ah_charrette', 260, .5)
def haycart(far):      # a farm cart heaped with hay, its shafts on the ground
    m = K(7); m.box(0, 1.0, 0, 3.6, .16, 1.9, WOOD); [m.box(0, 1.15 + .3 * k, s * .95, 3.6, .12, .06, WOODL) for s in (-1, 1) for k in (0, 1, 2)]; [m.rod((s1 * 1.8, 1.0, s * .95), (s1 * 2.1, 2.2, s * 1.1), .05, .05, 5, WOODD) for s in (-1, 1) for s1 in (-1, 1)]
    for s in (-1, 1): m.ring(.1, .8, s * 1.12, .78, .07, 18, WOODD); [m.rod((.1 - .75 * math.cos(a), .8 - .75 * math.sin(a), s * 1.12), (.1 + .75 * math.cos(a), .8 + .75 * math.sin(a), s * 1.12), .035, .035, 4, WOODL) for a in np.linspace(0, math.pi, 6)[:-1]]; m.rod((-1.8, 1.0, s * .5), (-3.9, .1, s * .45), .06, .05, 5, WOOD)
    for i in range(9 if not far else 4): lump(m, (-1.3 + .33 * i * (1 if not far else 2.2), 1.9 + .28 * math.sin(i * 1.9), .3 * math.sin(i * 2.7)), np.array((.95, .75, 1.05)), 70 + i, 8 if not far else 5, hue(STRAW, STRAWD, (i % 3) * .3), rough=.2)
    return m


@thing('ah_paella', 300, .5)
def paella(far):      # a pan two and a half metres across over a fire of vine wood, its cook, a table
    m = K(8); n = 12 if far else 24; [m.rod((1.1 * math.cos(a), 0, 1.1 * math.sin(a)), (1.0 * math.cos(a), .75, 1.0 * math.sin(a)), .05, .05, 5, IRON) for a in (.5, 1.6, 2.6, 3.7, 4.7, 5.8)]; m.lathe(0, .75, 0, [(1.0, 0), (1.3, .2), (1.36, .22), (1.27, .18), (1.2, .12)], n, '#3c4044', gloss=.5); m.lathe(0, .87, 0, [(1.24, 0), (.01, .05)], n, '#e2a52c')
    if not far:
        for i in range(34): a, r = i * 2.4, 1.1 * math.sqrt((i + .5) / 34); m.ball(math.cos(a) * r, .93, math.sin(a) * r, .07, ['#d2442c', '#5a8a3a', '#e8d6b0', '#33302e'][i % 4], 5)
    [m.rod((.5 * math.cos(a), .05, .5 * math.sin(a)), (.1, .3, .05), .06, .04, 5, '#3a2a22') for a in np.arange(0, 6.2, 1.0)]; [m.ball(.2 * math.cos(a), .2, .2 * math.sin(a), .14, '#ff8a2a', 5, .8) for a in (0, 2, 4)]
    person(m, -1.9, .1, math.pi / 2, far, WHITE, '#3a3f45', WHITE, arms=((-.2, 1.1, -.5), (.2, 1.15, -.75))); person(m, 1.9, .5, -math.pi / 2, far, ORANGE, '#5b4636', YELLOW, arms=((-.25, 1.0, -.2), (.25, 1.5, -.3))); m.rod((-1.15, 1.1, .3), (-.4, .9, 0), .03, .03, 4, WOODL)
    m.box(4.2, .72, 0, 2.4, .06, .9, WOODL); [m.box(4.2 + s * 1.0, 0, 0, .08, .72, .8, WOODD) for s in (-1, 1)]; [m.lathe(3.4 + i * .4, .78, .1 * (-1) ** i, [(.14, 0), (.16, .03)], 7, WHITE) for i in range(5)]; return m


def sheet(k, words, cols):
    def f(far):      # bed sheets painted by hand, hung on a line between poles
        m = K(20 + k); W = 3.3 * len(words); [m.rod((x, -.3, 0), (x, 3.5, 0), .07, .06, 6, WOODL) for x in np.linspace(-W / 2, W / 2, len(words) + 1)]
        for i, w in enumerate(words): x = W / 2 - 3.3 * (i + .5); m.quad((x + 1.45, 1.1, .02), (x - 1.45, 1.16, .02), (x - 1.5, 3.2, 0), (x + 1.5, 3.2, 0), WHITE if i % 2 == 0 else '#efe6c8', both=True); text(m, w, x, 1.78, -.05, .74, cols[i % len(cols)], 2.5)
        return m
    return f
thing('ah_drap0', 300, .2)(sheet(0, ('ALLEZ', 'ALLEZ', 'ALLEZ'), (RED, BLUE, GREEN))); thing('ah_drap1', 300, .2)(sheet(1, ('COURAGE', 'PLUS QUE', '8'), (BLUE, RED, RED))); thing('ah_drap2', 300, .2)(sheet(2, ('HOP', 'HOP', 'HOP'), (ORANGE2, ORANGE2, ORANGE2))); thing('ah_drap3', 300, .2)(sheet(3, ('SOURIS', 'C\'EST', 'BEAU'), (BLUE, GREEN, RED)))


@thing('ah_cloche', 700, .4)
def cowbell(far):      # a cowbell taller than a man, in a frame of beams
    m = K(9); [m.box(s * 2.0, -.4, 0, .4, 5.2, .4, WOOD) for s in (-1, 1)]; m.box(0, 4.6, 0, 5.0, .45, .5, WOODD); [m.rod((s * 2.0, 3.3, 0), (s * 1.0, 4.6, 0), .12, .12, 5, WOODD) for s in (-1, 1)]; [m.rod((s * 2.0, 2.4, 0), (s * 2.0, 0, -1.4), .12, .12, 5, WOODD) for s in (-1, 1)]
    m.box(0, 3.9, 0, .5, .8, .18, RED); n = 12 if far else 22; m.lathe(0, 1.0, 0, [(1.32, 0), (1.3, .12), (1.12, .8), (1.0, 2.0), (.8, 2.7), (.3, 3.0), (.02, 3.02)], n, '#c79a3c', gloss=.65); m.lathe(0, 1.45, 0, [(1.27, 0), (1.25, .22)], n, RED); m.ball(0, .95, 0, .3, IRON, 8); return m


def banner(k, a, b):
    def f(far):      # a flag as big as a house front, on a pole
        m = K(30 + k); m.rod((0, -.5, 0), (0, 12.5, 0), .13, .08, 7, '#d8d4c8'); m.box(0, -.5, 0, 1.2, .9, 1.2, STONED); n = 7 if far else 14; X = np.linspace(.1, 7.6, n + 1); z = lambda x: .5 * math.sin(x * 1.25 + k) * x / 5; q = lambda x, e: (x, 12.2 - e * 4.9 - .02 * x * x, z(x) + e * .12)
        for u, v in zip(X, X[1:]): [m.quad(q(u, (j + 1) / 3), q(v, (j + 1) / 3), q(v, j / 3), q(u, j / 3), (a, b, a)[j], both=True) for j in range(3)]
        return m
    return f
thing('ah_drapeau0', 1500, .2)(banner(0, RED, RED)); thing('ah_drapeau1', 1500, .2)(banner(1, ORANGE, ORANGE)); thing('ah_drapeau2', 1500, .2)(banner(2, ORANGE, WHITE)); thing('ah_drapeau3', 1200, .2)(banner(3, YELLOW, BLUE))


@thing('ah_dormeur', 160, .5)
def sleeper(far):      # a man asleep in a deckchair under a parasol, a paper over his face, his dog in a cycling jersey sitting up beside him to watch the race
    m = K(10); [m.quad((s * .02 - .42, .35 + a, -.7 + b), (.42, .35 + a, -.7 + b), (.42, .35 + c, -.7 + d), (-.42, .35 + c, -.7 + d), BLUE if s else WHITE, both=True) for s, a, b, c, d in ((1, 0, 0, .05, .9), (0, .05, .9, .85, 1.7))]; [m.rod((x, 0, -.6), (x, 1.25, 1.1), .04, .04, 5, WOODL) for x in (-.46, .46)]; [m.rod((x, 0, 1.0), (x, .5, -.7), .04, .04, 5, WOODL) for x in (-.46, .46)]
    m.rod((0, .55, .1), (0, 1.05, .85), .22, .24, 8, YELLOW); m.ball(0, 1.28, 1.02, .16, '#d9a07a', 9); m.quad((-.24, 1.22, .82), (.24, 1.22, .82), (.22, 1.5, 1.05), (-.22, 1.5, 1.05), WHITE, both=True); [m.rod((s * .13, .52, .1), (s * .17, .42, -.75), .1, .07, 7, '#d9a07a') for s in (-1, 1)]; [m.ball(s * .17, .48, -.84, .1, '#5b4636', 6) for s in (-1, 1)]; [m.rod((s * .24, .95, .75), (s * .5, .55, .35), .07, .05, 6, '#d9a07a') for s in (-1, 1)]
    m.rod((.95, 0, .9), (.95, 2.5, .9), .035, .035, 5, WHITE); m.lathe(.95, 2.2, .9, [(1.45, 0), (.7, .32), (.02, .45)], 10, RED); m.lathe(-1.35, .0, -.1, [(.24, 0), (.30, .15), (.24, .45), (.17, .72), (.02, .78)], 9, YELLOW); m.ball(-1.35, .93, -.22, .2, '#8a5a34', 9); m.lathe(-1.35, .9, -.34, [(.11, 0), (.07, .2), (.02, .24)], 7, '#a06c40', axis=(0, -.1, -1)); m.ball(-1.35, .9, -.6, .045, '#1e1a18', 5); [m.lathe(-1.35 + s * .13, 1.0, -.16, [(.07, 0), (.05, -.2), (.01, -.26)], 5, '#5f3b20') for s in (-1, 1)]; [m.rod((-1.35 + s * .1, .4, -.2), (-1.35 + s * .1, 0, -.3), .055, .05, 6, '#8a5a34') for s in (-1, 1)]; m.rod((-1.35, .1, .2), (-1.35, .15, .65), .05, .03, 5, '#8a5a34'); return m


@thing('ah_grimpeurs', 420, .3)
def climbers(far):      # a rock ten metres high, two climbers on a red rope on its face, a third holding them
    m = K(11); R = np.random.default_rng(5)
    for i, (x, y, z, a, b, c) in enumerate(((0, 2.2, 2.6, 4.6, 4.2, 2.6), (-2.6, 1.0, 2.2, 3.2, 3.4, 2.3), (2.9, 1.4, 2.4, 3.0, 4.0, 2.2), (.5, 6.4, 2.9, 3.0, 3.8, 2.0), (-1.2, 5.0, 2.7, 2.8, 3.2, 2.0))): lump(m, (x, y, z), np.array((a, b, c)), 90 + i, 9 if far else 13, hue(STONEL, STONED, .25 + .1 * i), rough=.1)
    P = [(-1.3, 5.6, .55), (1.1, 3.0, -.05)]
    for (x, y, z), c, h in zip(P, (YELLOW, ORANGE), (RED, BLUE)):
        m.rod((x, y, z), (x + .08, y + .6, z + .08), .19, .2, 8, c); m.ball(x + .08, y + .86, z, .15, '#d9a07a', 8); m.lathe(x + .08, y + .88, z + .02, [(.18, 0), (.16, .1), (.03, .18)], 9, h)
        for s in (-1, 1): m.rod((x + s * .15, y + .5, z), (x + s * .55, y + 1.0 + .25 * s, z + .15), .06, .05, 6, c); m.rod((x + s * .1, y, z), (x + s * .5, y - .45 + .2 * s, z - .15), .09, .08, 6, '#33414f'); m.rod((x + s * .5, y - .45 + .2 * s, z - .15), (x + s * .42, y - 1.0 + .2 * s, z + .1), .08, .06, 6, '#33414f')
    for a, b in (((-1.3, 5.6, .4), (1.1, 3.0, -.2)), ((1.1, 3.0, -.2), (2.3, 1.2, -1.2)), ((-1.3, 5.6, .4), (-.4, 9.0, 1.2))): m.rod(a, b, .035, .035, 4, RED)
    person(m, 2.5, -1.2, math.pi, far, GREEN, '#5b4636', WHITE, arms=((-.2, 1.2, -.4), (.2, 1.4, -.4))); return m


@thing('ah_table', 160, .4)
def view_table(far):      # a round stone table with the peaks' names, a low wall round it
    m = K(12); m.lathe(0, 0, 0, [(.5, 0), (.4, .8), (1.0, .95), (1.0, 1.05), (.01, 1.07)], 16, STONEL); n = 9
    for i in range(n): a = math.pi * (.05 + .9 * i / (n - 1)); m.box(math.cos(a) * 3.4, -.4, math.sin(a) * 3.4, 1.35, 1.0, .5, [STONE, STONEL, STONED][i % 3], yaw=-a + math.pi / 2)
    return m


def chalet(k, w, d, floors, wall, trim):
    def f(far):      # a ski village's house: a stone foot, floors of dark boards with long balconies full of flowers, a wide low roof
        m = K(40 + k); f0, f1 = 3.4, 2.9; H = f0 + f1 * floors; m.box(0, -3, d / 2, w + .3, 3 + f0, d + .3, STONE); m.box(0, f0, d / 2, w, f1 * floors, d, wall); h = w / 2; rise = w * .24; gable_roof(m, w, d, H, rise, SLATE, 1.5); [m.tri((-h, H, z), (h, H, z), (0, H + rise, z), hue(wall, WOODD, .25), (0, 0, s)) for z, s in ((0, -1), (d, 1))]
        N = max(2, int(w / 3.1)); M = max(2, int(d / 4))
        for j in range(floors):
            y = f0 + f1 * j
            if j % 2 == 0 or far: m.box(0, y + .02, -.75, w + .4, .18, 1.6, WOODD); m.box(0, y + .85, -1.5, w + .4, .14, .1, WOODL); m.box(0, y + .3, -1.5, w + .4, .5, .06, trim); not far and [lump(m, (-h + (i + .5) * w / (N * 2), y + 1.02, -1.55), np.array((.5, .22, .22)), 200 + i + j * 40, 6, [RED, '#e88ab0', RED, WHITE][i % 4], rough=.25) for i in range(N * 2)]
            for i in range(N): x = -h + (i + .5) * w / N; m.F(x - .62, x + .62, y + .35, y + 2.25, -.04, GLASS, gloss=.5); not far and [m.box(x + s * .93, y + .35, -.05, .5, 1.9, .08, trim) for s in (-1, 1)]
            for sx in (-1, 1):
                for i in range(M): z = (i + .5) * d / M; m.box(sx * (h + .02), y + .6, z, .08, 1.5, 1.1, GLASS, gloss=.4); m.box(sx * (h + .06), y + .42, z, .22, .14, 1.4, WOODL); m.box(sx * (h + .06), y + 2.1, z, .16, .16, 1.4, WOODL); not far and [m.box(sx * (h + .05), y + .6, z + e * .86, .1, 1.5, .5, trim) for e in (-1, 1)]
                m.box(sx * (h + .05), y + 2.75, d / 2, .12, .14, d, WOODL)
            [m.box(-h + (i + .5) * w / N, y + .8, d + .02, 1.1, 1.3, .08, GLASS, gloss=.4) for i in range(N)]
        for i in range(N): x = -h + (i + .5) * w / N; m.F(x - .9, x + .9, .3 if i % 2 else 0, 2.7, -.19, GLASS if i % 2 else WOODD, gloss=.3); m.box(x, 2.72, -.25, 2.2, .22, .2, WOODD)
        m.box(h * .45, H + rise * .35, d * .45, 1.3, 2.6, 1.3, STONE); m.box(h * .45, H + rise * .35 + 2.6, d * .45, 1.6, .2, 1.6, STONEL); return m
    return f
for k, q in enumerate(((13, 12, 3, '#8a5e3c', '#b03a2e'), (16, 13, 4, '#6f4a30', '#3f6f45'), (11, 11, 2, '#a07048', '#2f5a86'), (19, 14, 4, '#7a5236', '#d8cdb8'))): thing(f'ah_chalet{k}', 2600, .6)(chalet(k, *q))


@thing('ah_gare', 2200, .5)
def station(far):      # the bottom station of the cable cars: a timber hall open to the slope, the great wheel, red cabins coming in
    m = K(13); m.box(0, -2, 6, 16, 3.2, 12, STONE); [m.box(x, 1.2, z, .5, 6.3, .5, WOODD) for x in (-7.5, -2.5, 2.5, 7.5) for z in (.4, 11.6)]; m.box(0, 1.2, 11.7, 16, 5.8, .3, WOOD); gable_roof(m, 16, 12, 7.4, 3.4, SLATE, 1.4); [m.tri((-8, 7.4, z), (8, 7.4, z), (0, 10.8, z), WOODL, (0, 0, s)) for z, s in ((.1, -1), (11.9, 1))]
    m.ring(0, 6.2, 6, 2.6, .2, 22, RED, axis=(0, 1, 0)); [m.rod((-2.6 * math.cos(a), 6.2, 6 - 2.6 * math.sin(a)), (2.6 * math.cos(a), 6.2, 6 + 2.6 * math.sin(a)), .1, .1, 5, IRON) for a in (0, 1.05, 2.1)]; m.rod((0, 0, 6), (0, 6.2, 6), .35, .35, 8, IRON); text(m, 'TÉLÉCABINE', 0, 7.95, -.02, .95, WHITE, 7.5)
    for x, z in ((-2.6, 1.5), (2.6, 4.5), (-2.6, 8.0)): m.box(x, 2.3, z, 1.7, 2.1, 1.9, RED); m.box(x, 3.2, z, 1.75, .85, 1.95, GLASS, gloss=.6); m.rod((x, 4.4, z), (x, 6.2, z), .06, .06, 5, IRON)
    return m


@thing('ah_cadran', 700, .4)
def sundial(far):      # Col Bayard: a painted sundial as big as a house front, as the villages here have them on their walls
    m = K(14); m.box(0, -1, 0, 7.4, 8.6, 1.2, PLASTER); m.box(0, -1, 0, 7.8, 1.8, 1.5, STONE); [m.box(0, y, 0, 7.8, .35, 1.6, STONEL) for y in (7.5,)]; n = 12 if far else 24
    m.F(-3.2, 3.2, 1.2, 7.1, -.62, '#f1d9a0'); C = (0, 5.4); A = np.linspace(math.pi * 1.02, math.pi * 1.98, n + 1); [m.face((C[0] + 2.9 * math.cos(a), C[1] + 2.9 * math.sin(a), -.64), (C[0] + 2.9 * math.cos(b), C[1] + 2.9 * math.sin(b), -.64), (C[0] + 2.3 * math.cos(b), C[1] + 2.3 * math.sin(b), -.64), (C[0] + 2.3 * math.cos(a), C[1] + 2.3 * math.sin(a), -.64), BLUE, (0, 0, -1)) for a, b in zip(A, A[1:])]
    [m.face((C[0] + .5 * math.cos(a) - .03, C[1] + .5 * math.sin(a), -.65), (C[0] + 2.3 * math.cos(a) - .03, C[1] + 2.3 * math.sin(a), -.65), (C[0] + 2.3 * math.cos(a) + .04, C[1] + 2.3 * math.sin(a), -.65), (C[0] + .5 * math.cos(a) + .04, C[1] + .5 * math.sin(a), -.65), RED, (0, 0, -1)) for a in np.linspace(math.pi * 1.08, math.pi * 1.92, 9)]
    m.lathe(C[0], C[1] + .3, -.63, [(.75, 0), (.75, .05), (.02, .06)], n, YELLOW, axis=(0, 0, -1)); [m.tri((.72 * math.cos(a - .12), C[1] + .3 + .72 * math.sin(a - .12), -.66), (.72 * math.cos(a + .12), C[1] + .3 + .72 * math.sin(a + .12), -.66), (1.25 * math.cos(a), C[1] + .3 + 1.25 * math.sin(a), -.66), YELLOW, (0, 0, -1)) for a in np.arange(0, 6.28, .524)]; m.rod((0, C[1] + .3, -.66), (0, C[1] - 1.1, -2.1), .06, .04, 5, IRON)
    text(m, 'COL BAYARD', 0, 1.42, -.65, .5, BLUE, 5.4); gable_roof(m, 7.4, 1.2, 7.8, 1.3, SLATE, .5, -.6); m.tri((-3.7, 7.8, -.6), (3.7, 7.8, -.6), (0, 9.1, -.6), PLASTER, (0, 0, -1)); return m


@thing('ah_refuge', 800, .5)
def refuge(far):      # Col du Noyer: the old stone refuge, walls a metre thick, small red shutters, smoke-black chimneys
    m = K(15); m.box(0, -2, 5, 17, 9.4, 10, STONE); [m.box(sx * 8.4, -2, z, 1.0, 9.4, 1.0, STONEL) for sx in (-1, 1) for z in (.2, 9.8)]; m.saddle(-8.5, 8.5, 0, 10, 7.4, 3.6, SLATE, over=.6, gable=STONE); [m.box(x, 9.6, 5, 1.3, 2.8, 1.3, STONED) for x in (-5.5, 5.5)]
    for y in (1.0, 4.4):
        for i in range(5):
            x = -6.6 + i * 3.3
            if y == 1.0 and i == 2: m.box(0, -.2, -.06, 1.7, 3.1, .15, WOODD); m.box(0, 2.9, -.1, 2.3, .35, .3, STONEL); continue
            m.F(x - .55, x + .55, y, y + 1.6, -.03, GLASS, gloss=.4); m.box(x, y + 1.6, -.04, 1.6, .28, .16, STONEL); [m.box(x + s * .86, y, -.06, .52, 1.6, .09, RED) for s in (-1, 1)]
    text(m, 'REFUGE', 0, 3.35, -.12, .55, WHITE, 3.2) if False else None; m.box(0, 3.45, -.12, 3.6, .8, .12, WOODD); text(m, 'REFUGE', 0, 3.6, -.2, .5, WHITE, 3.0); return m


@thing('ah_marmotte', 700, .5)
def marmot(far):      # Col d'Ornon: a marmot five metres high, carved from larch, standing up to look out
    m = K(16); n = 12 if far else 22; W1, W2 = '#a8713f', '#7e4f2a'; m.box(0, -.6, 0, 4.4, .9, 3.8, STONE); m.lathe(0, .3, 0, [(1.35, 0), (1.62, .7), (1.5, 1.7), (1.18, 2.6), (.92, 3.1), (.6, 3.35)], n, W1); m.lathe(0, .55, -.52, [(.95, 0), (1.18, .6), (1.08, 1.5), (.75, 2.3), (.1, 2.7)], n, '#d3a46c'); lump(m, (0, 3.95, -.12), np.array((.95, .82, .98)), 3, n - 4 if far else 14, W1, rough=.03); lump(m, (0, 3.72, -.92), np.array((.52, .42, .45)), 4, 9, '#d3a46c', rough=.03)
    m.ball(0, 3.88, -1.36, .15, '#241c18', 8); [m.ball(s * .52, 4.2, -.86, .13, '#1c1715', 8, gloss=.6) for s in (-1, 1)]; [m.ball(s * .74, 4.62, .1, .26, W2, 8) for s in (-1, 1)]; [m.rod((s * 1.1, 2.5, -.4), (s * .42, 2.0, -1.45), .32, .22, 8, W2) for s in (-1, 1)]; [lump(m, (s * .8, .5, -1.15), np.array((.5, .3, .75)), 6 + s, 9, W2, rough=.04) for s in (-1, 1)]; m.rod((0, .6, 1.3), (0, .45, 2.9), .42, .2, 8, W2); m.box(0, 3.46, -1.27, .16, .2, .08, WHITE); return m


@thing('ah_balles', 360, .6)
def bales(far):
    m = K(17); [(m.lathe(x, .75, z - .6, [(.01, 0), (.75, 0), (.75, 1.25), (.01, 1.25)], 14 if not far else 8, [STRAW, STRAWD, '#c9a244'][i % 3], axis=(math.sin(a), 0, math.cos(a)))) for i, (x, z, a) in enumerate(((-2.2, 0, .1), (.2, .3, .5), (3.0, -.4, -.3)))]; return m


@thing('ah_strawman', 900, .5)
def rider_of_straw(far):      # a race rider built of round bales, arms up, in yellow
    m = K(18); m.lathe(0, 0, 0, [(1.3, 0), (1.3, 1.4), (.01, 1.4)], 14, STRAW); m.lathe(0, 1.4, 0, [(1.15, 0), (1.15, 1.5), (.01, 1.5)], 14, YELLOW); m.lathe(0, 2.9, 0, [(1.0, 0), (1.0, 1.3), (.01, 1.3)], 14, YELLOW); m.ball(0, 5.0, 0, .85, STRAW, 14); m.lathe(0, 5.1, 0, [(.92, 0), (.85, .4), (.5, .8), (.02, .95)], 14, WHITE); [m.ball(s * .3, 5.05, -.8, .12, '#201c1a', 6) for s in (-1, 1)]; [m.rod((s * .9, 3.9, 0), (s * 2.5, 6.0, 0), .3, .26, 8, YELLOW) for s in (-1, 1)]; [m.ball(s * 2.6, 6.2, 0, .36, STRAW, 8) for s in (-1, 1)]; return m


@thing('ah_sechoir', 620, .5)
def walnut_house(far):      # a walnut-drying house of the Dauphiné: a stone barn below, a tall airy loft of slats above it, one great roof
    m = K(19); m.box(0, -1.5, 4.5, 9, 4.9, 9, STONE); [m.box(s * 4.4, -1.5, z, .9, 4.9, .9, STONEL) for s in (-1, 1) for z in (.1, 8.9)]; m.box(0, 0, -.04, 3.0, 2.7, .14, WOODD); m.box(0, 2.7, -.08, 3.6, .34, .3, STONEL); m.box(0, 3.4, 4.5, 9.7, .3, 9.7, WOOD); m.box(0, 3.7, 4.5, 8.4, 4.3, 8.4, '#3b2a1e')
    for k in range(5 if far else 11): y = 3.8 + k * (.84 if far else .385); m.box(0, y, 4.5, 8.8, .4 if far else .2, 8.8, hue(WOOD, WOODL, (k % 3) * .3))
    [m.box(s * 4.35, 3.4, z, .3, 4.7, .3, WOODD) for s in (-1, 1) for z in (.1, 4.5, 8.9)]; [m.box(s * 1.5, 3.4, .1, .24, 4.7, .3, WOODD) for s in (-1, 1)]; gable_roof(m, 9.4, 9.4, 8.0, 3.6, '#8a5a40', .9, -.2); m.tri((-4.6, 8.0, 0), (4.6, 8.0, 0), (0, 11.5, 0), WOOD, (0, 0, -1)); m.tri((-4.6, 8.0, 9), (4.6, 8.0, 9), (0, 11.5, 9), WOOD, (0, 0, 1)); return m


@thing('ah_grange', 620, .5)
def hay_barn(far):      # a mountain hay barn: thick low walls, a steep roof nearly to the ground, hay bulging out of the door under its gable
    m = K(20); m.box(0, -1.5, 6, 9.6, 4.6, 12, STONE); [m.box(s * 4.75, -1.5, .1, .9, 4.6, .9, STONEL) for s in (-1, 1)]; gable_roof(m, 9.6, 12, 3.0, 6.4, SLATE, .8, -.2); m.tri((-4.8, 3.0, 0), (4.8, 3.0, 0), (0, 9.4, 0), WOOD, (0, 0, -1)); m.tri((-4.8, 3.0, 12), (4.8, 3.0, 12), (0, 9.4, 12), WOOD, (0, 0, 1)); m.box(0, 0, -.05, 2.6, 2.5, .15, WOODD); m.box(0, 2.5, -.1, 3.2, .3, .3, STONEL)
    m.box(0, 3.5, -.06, 2.6, 2.7, .12, '#2b211a'); lump(m, (0, 4.4, -.2), np.array((1.25, 1.1, .6)), 7, 7 if far else 11, STRAW, rough=.12); [m.box(x, 3.0, -.05, .12, 3.6 if abs(x) < 2 else 2.0, .1, WOODD) for x in (-3.0, -1.5, 1.5, 3.0)]; m.rod((2.2, 0, -1.4), (1.4, 4.0, -.2), .07, .07, 5, WOODL); m.rod((2.8, 0, -1.4), (2.0, 4.0, -.2), .07, .07, 5, WOODL); [m.rod((2.2 - .1 * k, .5 * k, -1.4 + .15 * k), (2.8 - .1 * k, .5 * k, -1.4 + .15 * k), .04, .04, 4, WOODL) for k in range(1, 8)]; return m


@thing('ah_fresque', 700, 0)
def mural(far):      # painted on a gable at the edge of Le Bourg-d'Oisans: the mountain, its white zigzag, a rider in yellow going up
    m = K(26); w, h = 4.3, 5.4; m.box(0, -.12, .02, 2 * w + .3, h + .24, .06, WOODD); m.F(-w, w, 0, h, -.03, '#8fc0de'); m.lathe(2.7, 4.35, -.04, [(.55, 0), (.55, .02), (.01, .03)], 10 if far else 20, '#f6d873', axis=(0, 0, -1))
    P = lambda *q, z, c: [m.tri((q[0][0], q[0][1], z), (a[0], a[1], z), (b[0], b[1], z), c, (0, 0, -1)) for a, b in zip(q[1:], q[2:])]
    P((-w, 0), (-w, 2.7), (-2.6, 4.6), (-1.1, 3.0), z=-.05, c='#7d8f8c'); P((-w, 0), (-1.1, 3.0), (.7, 5.0), (3.0, 2.6), (w, 3.2), (w, 0), z=-.055, c='#4f7a4c'); P((-3.05, 3.98), (-2.6, 4.6), (-2.1, 4.07), z=-.06, c=WHITE); P((.13, 4.35), (.7, 5.0), (1.32, 4.35), z=-.06, c=WHITE)
    Z = [(-3.4, 1.35), (1.9, 1.75), (-1.3, 2.25), (1.7, 2.75), (-.35, 3.2), (1.35, 3.6), (.3, 4.0)]
    for i, (a, b) in enumerate(zip(Z, Z[1:])): t = .15 - .012 * i; m.face((a[0], a[1] - t, -.07), (b[0], b[1] - t, -.07), (b[0], b[1] + t, -.07), (a[0], a[1] + t, -.07), '#f1ead9', (0, 0, -1))
    for x in (-3.0, -1.55): m.lathe(x, 1.75, -.085, [(.58, 0), (.58, .012), (.46, .013)], 12 if far else 22, '#22262a', axis=(0, 0, -1)); m.lathe(x, 1.75, -.09, [(.46, 0), (.01, .004)], 12 if far else 22, '#e9dfc6', axis=(0, 0, -1))
    L = lambda a, b, r, c: m.rod((*a, -.1), (*b, -.1), r, r, 5, c)
    L((-3.0, 1.75), (-2.55, 2.55), .05, RED); L((-2.55, 2.55), (-1.75, 2.6), .05, RED); L((-2.35, 1.85), (-1.75, 2.6), .05, RED); L((-1.55, 1.75), (-1.72, 2.75), .05, RED); L((-3.0, 1.75), (-2.35, 1.85), .05, RED); L((-2.6, 2.75), (-1.95, 3.35), .2, YELLOW); L((-1.95, 3.3), (-1.65, 2.78), .09, YELLOW); L((-2.6, 2.75), (-2.1, 2.45), .13, '#22262a'); L((-2.1, 2.45), (-2.3, 1.7), .09, '#d6a070'); m.ball(-1.75, 3.58, -.12, .2, WHITE, 8)
    m.F(-w, w, 0, .82, -.08, YELLOW); text(m, 'AU PIED DES 21 VIRAGES', 0, .2, -.1, .44, '#1d2024', 2 * w - .5); return m


def gable_end(k):
    def f(far):      # what a village paints or grows on a bare house end
        m = K(60 + k); w = 3.9; R = np.random.default_rng(60 + k)
        bg, ink, L = {0: ('#3f6a4a', '#f4e9c8', (('NOIX', 1.25), ('DU DAUPHINÉ', .72), ('SÉCHÉES AU VENT', .5))), 3: ('#6a4a86', '#f6ead0', (('MIEL', 1.3), ('DE MONTAGNE', .72), ('ET LAVANDE', .55))), 1: ('#2f5f8f', WHITE, (('CAFÉ', 1.25), ('DU COL', 1.0), ('SUR LA PLACE', .5))), 2: ('#d9a53a', '#5a2418', (('FROMAGES', .95), ('DES ALPAGES', .75), ('AU LAIT CRU', .55))), 4: ('#8f3a2c', '#f4e3bd', (('PAIN', 1.35), ('AU FEU DE BOIS', .62), ('CHAUD À MIDI', .5)))}[k]
        m.F(-w, w, 1.3, 6.1, -.03, bg); [m.F(-w + .15, w - .15, y, y + .12, -.05, ink) for y in (1.45, 5.83)]; y = 5.5
        for s, h in L: y -= h + .32; text(m, s, 0, y, -.07, h, ink, 2 * w - .9)
        for i in range(5): x = -3.4 + i * 1.7; m.box(x, 0, -.4, 1.2, .5, .6, WOODD); not far and [lump(m, (x + e, .62, -.4), np.array((.34, .28, .28)), 90 + i, 6, (RED, '#e88ab0', YELLOW)[(i + int(e > 0)) % 3], rough=.2) for e in (-.3, .3)]
        return m
    return f
for k in range(5): thing(f'ah_pignon{k}', 520, 0)(gable_end(k))


@thing('ah_depart', 160, 0)
def start_carpet(far):      # the start: a blue carpet from kerb to kerb over the line, its edges white, a row of chequers across the front
    m = K(70); m.box(0, -.5, -5.5, 8.4, .69, 11, BLUE); [m.box(s * 3.95, -.5, -5.5, .28, .70, 11, WHITE) for s in (-1, 1)]; G = lambda z: .19 + .055 * z      # (behind the line it lies level, before it on the hill)
    q = lambda x0, x1, z0, z1, c, u=0: m.face((x0, G(z0) + u, z0), (x1, G(z0) + u, z0), (x1, G(z1) + u, z1), (x0, G(z1) + u, z1), c, (0, 1, 0)); q(-4.2, 4.2, 0, 2.6, BLUE)
    for r in range(3):
        for i in range(16): q(-4.2 + i * .525, -4.2 + (i + 1) * .525, 1.0 + r * .5, 1.5 + r * .5, WHITE if (i + r) % 2 else '#1d2024', .012)
    return m


@thing('ah_calvaire', 480, .4)
def wayside_cross(far):      # a tall stone cross on three steps, flowers at its foot
    m = K(21); [m.box(0, -.6 + k * .42, 0, 3.2 - k * .75, 1.0 if k == 0 else .44, 3.2 - k * .75, STONE if k % 2 else STONED) for k in range(3)]; m.box(0, .66, 0, 1.05, 1.5, 1.05, STONEL); m.box(0, 2.16, 0, 1.3, .2, 1.3, STONE); m.box(0, 2.3, 0, .46, 3.7, .42, STONEL); m.box(0, 4.6, 0, 2.1, .44, .42, STONEL); m.ring(0, 4.82, 0, .72, .1, 12 if far else 20, STONE); [m.ball(-1.1 + i * .37, .42, -1.2, .2, (RED, YELLOW, WHITE)[i % 3], 6) for i in range(7)]; return m


@thing('ah_grumes', 420, .5)
def logs(far):      # a stack of felled larch, eight metres long, three high
    m = K(22); n = 7 if far else 12
    for k in range(4):
        for i in range(8 - k): x = (i - (7 - k) / 2) * .98; r = .46 + .04 * ((i * 7 + k * 3) % 3); y = .45 + k * .82; m.lathe(x, y, -4, [(.01, 0), (r, 0), (r, 8), (.01, 8)], n, hue('#6b4a34', '#8a6446', ((i + k) % 3) * .4), axis=(0, 0, 1)); m.lathe(x, y, -4.02, [(r * .94, 0), (.01, .01)], n, '#d8b27a', axis=(0, 0, -1))
    [m.box(s * 4.3, -.4, z, .22, 2.6, .22, WOODD) for s in (-1, 1) for z in (-2.6, 2.6)]; return m


@thing('ah_cabane', 480, .5)
def stone_hut(far):      # a shepherd's hut of dry stone, round, its roof one ring laid on the other
    m = K(23); n = 10 if far else 18; m.lathe(0, -.8, 0, [(3.0, 0), (2.9, 3.0)], n, STONE); [m.lathe(0, 2.2 + k * .42, 0, [(3.25 - k * .5, 0), (3.2 - k * .5, .42), (2.3 - k * .5 if k < 4 else .01, .43)], n, hue(STONE, (STONEL, STONED)[k % 2], .35)) for k in range(6)]; m.box(0, 0, -2.85, 1.1, 1.8, .5, '#26211d'); m.box(0, 1.8, -2.95, 1.7, .3, .6, STONEL); [m.box(s * .75, 0, -2.95, .36, 1.8, .5, STONEL) for s in (-1, 1)]; return m


@thing('ah_cairn', 520, .4)
def cairn(far):      # the traveller's cairn of a bare pass, a pole in its top
    m = K(24); R = np.random.default_rng(24); n = 14 if far else 34
    for k in range(n): u = k / n; y = .1 + 3.2 * u; r = 1.75 * (1 - u) ** .8; a = k * 2.4; s = .78 - .4 * u; lump(m, (r * .72 * math.cos(a), y, r * .72 * math.sin(a)), np.array((s * (.8 + .5 * R.random()), s * (.4 + .3 * R.random()), s * (.7 + .5 * R.random()))), 30 + k, 5 if far else 7, (STONE, STONEL, STONED, STONE)[k % 4], rough=.16)
    m.rod((0, 3.2, 0), (.15, 6.2, 0), .07, .05, 5, WOODD); [m.tri((.08 + .03 * i, 5.9 - .45 * i, 0), (1.3 - .1 * i, 5.75 - .5 * i, .25), (.08 + .03 * i, 5.5 - .45 * i, 0), (RED, YELLOW, BLUE)[i], (0, 0, -1)) for i in range(3)]; [m.tri((.08 + .03 * i, 5.5 - .45 * i, .02), (1.3 - .1 * i, 5.75 - .5 * i, .27), (.08 + .03 * i, 5.9 - .45 * i, .02), (RED, YELLOW, BLUE)[i], (0, 0, 1)) for i in range(3)]; return m


def milestone(k, lines):      # the kilometre stone of a French pass, grown to twice a man's height: white, its round head yellow
    def f(far):
        m = K(40 + k); m.box(0, -.6, 0, 2.6, .85, 1.4, STONED); m.box(0, .25, 0, 2.2, 2.3, .95, WHITE); n = 8 if far else 16; A = [math.pi * i / n for i in range(n + 1)]
        for a, b in zip(A, A[1:]): p = lambda t, z: (1.1 * math.cos(t), 2.55 + 1.1 * math.sin(t), z); m.tri(p(a, -.475), p(b, -.475), (0, 2.55, -.475), YELLOW, (0, 0, -1)); m.tri(p(a, .475), p(b, .475), (0, 2.55, .475), YELLOW, (0, 0, 1)); m.face(p(a, -.475), p(b, -.475), p(b, .475), p(a, .475), YELLOW, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0))
        for i, (s, h) in enumerate(lines): text(m, s, 0, (2.72, 1.72, .85)[i], -.5, h, '#1d2024', 1.9)
        return m
    return f
for k, q in enumerate(((('D 1085', .36), ('COL', .5), ('BAYARD', .5)), (('D 17', .36), ('COL DU', .5), ('NOYER', .5)), (('D 526', .36), ('COL', .5), ("D'ORNON", .5)))): thing(f'ah_borne{k}', 520, .4)(milestone(k, q))


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/alpedhuez/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': "Alpe d'Huez: tools/alpedhuez/kit.py", 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out); D = json.load(open(out))
    for f, names in BORROW.items():
        o = json.load(open(os.path.join(ROOT, f'models/{f}.json'))); assert o['format'] == D['format'] and o['sheet'] == D['sheet'], f
        for n in names: D['assets'][n] = o['assets'][n]; D['reach'][n] = o['reach'].get(n, 200); D['foot'][n] = o['foot'].get(n, 0); (n in o.get('glow', {})) and D['glow'].update({n: o['glow'][n]})
    json.dump(D, open(out, 'w'), separators=(',', ':'), ensure_ascii=False)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items() if not n.startswith('ah_nr') or n == 'ah_nr21'})


if __name__ == '__main__': main()
