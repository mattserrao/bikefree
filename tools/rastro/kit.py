#!/usr/bin/env python3
"""[rastro treatment, 26 Dec 2026] What stands along the Serra do Rio do Rastro as one street kit (scene "roadKit"): the concrete lamp posts of the wall, a pithead and brick workshops, fences, vegetable beds, banana clumps, vines and maize for the farm yards, a lorry that steams in a bend,
the mule drivers' monument, coatis, the café, the round lookout and its balustrade. A front looks along −z; y up; metres. Bamboo, heliconias, ferns, the toucan and the pool come from Rio's kit (tools/rio/kit.py).
  python3 tools/rastro/kit.py [-v]      → models/rastro/street.json, models/rastro/train.json (Silverton's engine and wagons, blackened for coal)"""
import base64, gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools')]
from roubaix.forms import K, FLAGC  # noqa: F401
from paris.street_kit import tint
from pittsburgh_kit import two, rgb
import rio.kit as RJ
from linncove.kit import person
KIT, REACH, FOOT, GLOW = {}, {}, {}, {}
CONC, CONCL, CONCD, BRICK, TILE, TIN, STEEL, RUST, WOOD, WOODD, WOODL, WHITE, STONE, STONED, MOSS, LEAF, LEAFL, LEAFD, EARTH, COAL, WARM, GLASS = '#b9b5aa', '#d2cec2', '#8f8b80', '#8c4f3c', '#a0523a', '#8d9396', '#59625f', '#7a4d36', '#7b5535', '#4d3522', '#a88058', '#ece7da', '#77746a', '#55534b', '#5d6b34', '#3d6f2f', '#6d9a3c', '#274d24', '#5a4030', '#232224', '#ffd08a', '#2f3a40'


def thing(name, reach=260, foot=.5, glow=None):
    def f(fn):
        KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f


@thing('poste', 900, .35, [15, '#ffcf8c', 1, 8.2])
def poste(far):      # a lamp of the wall: a tapering concrete post, one arm out over the road (−z), its light a warm tongue
    m = K(1); s = 7 if not far else 4; m.lathe(0, -.6, 0, [(.15, 0), (.125, 2), (.075, 8.9), (.03, 8.95)], s, CONC); m.rod((0, 8.3, 0), (0, 8.75, -1.9), .05, .04, 4, STEEL); m.box(0, 8.62, -2.1, .34, .16, .8, STEEL); m.box(0, 8.55, -2.1, .28, .08, .7, WARM, glow=1)
    if not far: m.box(0, 1.5, -.13, .22, .30, .02, '#d9ae2c'); m.rod((0, 7.4, 0), (0, 8.5, -1.1), .025, .025, 3, STEEL)
    return m


# ------------------------------------------------------------------------------------------------------------ yards
@thing('cerca', 200, 0)
def cerca(far):      # 4 m of white pickets
    m = K(2); [m.box(0, y, .04, 4.0, .09, .05, WHITE) for y in (.32, .80)]; n = 14 if not far else 7
    for i in range(n): x = -2 + (i + .5) * 4 / n; w = .13 if not far else .24; m.box(x, -.15, 0, w, 1.12, .035, tint(WHITE, .93 + .07 * (i % 3) / 2)); not far and m.tri((x - w / 2, .97, 0), (x + w / 2, .97, 0), (x, 1.08, 0), WHITE, (0, 0, -1))
    return m
@thing('taipa', 230, 0)
def taipa(far):      # 4 m of the highland's dry basalt wall, moss on its top
    m = K(3); m.marks = False; R = m.R; rows = 4 if not far else 2; h = .27 if not far else .54
    for j in range(rows):
        x = -2.05
        while x < 1.98: w = min(2.05 - x, R.uniform(.34, .72) * (1 if not far else 2)); m.box(x + w / 2, -.12 + j * h, R.uniform(-.03, .03), w - .025, h - .02, .62 - .05 * j, tint(['#6e6b61', '#66645b', '#6a685c', '#737065'][int(R.integers(4))], R.uniform(.94, 1.06))); x += w
    for i in range(5 if not far else 2): m.box(-1.7 + i * (.85 if not far else 1.9), -.12 + rows * h - .02, 0, .8 if not far else 1.7, .07, .46, tint(MOSS, .85 + .1 * (i % 3)))
    return m
@thing('ripas', 200, 0)
def ripas(far):      # 4 m of split rails between rough posts
    m = K(4); [m.rod((x, -.4, 0), (x, 1.2, 0), .075, .065, 5 if not far else 3, WOODD) for x in (-1.95, .0)]; [m.rod((-2.0, y, -.03), (2.0, y + .04, .03), .045, .045, 4 if not far else 3, WOOD) for y in (.4, .75, 1.08)]; return m
def bananal(k):      # three or four banana plants on one root: torn leaves in arcs, a bunch under its purple flower
    def f(far):
        m = K(10 + k); m.marks = False; R = m.R; stems = [(0, 0, 3.5), (.95, .35, 2.7), (-.75, .6, 3.0), (.1, -.85, 2.1)][:4 if not far else 3]
        for q, (x, z, h) in enumerate(stems):
            m.lathe(x, -.2, z, [(.17, 0), (.13, h * .6), (.07, h)], 6 if not far else 4, '#8a8a4c'); n = 8 if not far else 5
            for i in range(n):
                a = i * 2.39 + k + q; L, w = R.uniform(1.9, 2.6), R.uniform(.30, .40); up = R.uniform(.45, 1.05); d = np.array((math.cos(a), 0, math.sin(a))); s = np.array((-d[2], 0, d[0])); st = 5 if not far else 2; c = tint([LEAF, LEAFL, '#548a35'][i % 3], R.uniform(.85, 1.12)); P = lambda t: np.array((x, h - .1, z)) + d * L * t * (1 - .22 * t) + np.array((0, 1, 0)) * L * (up * t - 1.15 * t * t); W = lambda t: w * math.sin(min(1, t * .9 + .14) * math.pi) ** .7
                for j in range(st):
                    t, u = j / st, (j + 1) / st; A, B = P(t), P(u)
                    for e in (-1, 1): m.quad(A, B, B + s * e * W(u) - (0, .10 * W(u) / w, 0), A + s * e * W(t) - (0, .10 * W(t) / w, 0), tint(c, .90 if e < 0 else 1.06), both=True)
            if q == 0 and not far:
                for i in range(4): m.lathe(x + .32, h - .55 - i * .17, z - .22, [(.10, 0), (.16, .07), (.10, .15)], 7, '#8aa03c' if i else '#b8b04a')
                m.ball(x + .32, h - 1.32, z - .22, .11, '#6a2748', 6, sy=1.5)
        return m
    return f
for k in range(3): thing(f'banana{k}', 330, 1.4)(bananal(k))
@thing('horta', 170, 0)
def horta(far):      # raised rows of lettuce, cabbage and beans on poles, 6 by 4.4 m
    m = K(20); m.marks = False
    for j in range(5):
        z = -1.8 + j * .9; m.box(0, -.15, z, 6, .28, .52, EARTH); n = 13 if not far else 5
        for i in range(n):
            x = -2.75 + i * 5.5 / (n - 1)
            if j == 4: m.rod((x, .1, z), (x + .1, 1.7, z + .15), .02, .02, 3, WOODL); m.lathe(x, .2, z, [(.12, 0), (.20, .6), (.05, 1.4)], 5, tint(LEAF, .9 + .2 * (i % 2)))
            else: m.ball(x, .22, z, .19 if not far else .3, tint([LEAFL, '#7aa06a', LEAF, '#8a4a5a'][j], .9 + .12 * (i % 3)), 6 if not far else 4, sy=.75)
    return m
@thing('parreira', 210, 0)
def parreira(far):      # a pergola of vines, 9 by 6 m, grapes hanging under it
    m = K(21); m.marks = False; R = m.R
    for x in (-4.3, -1.45, 1.45, 4.3):
        for z in (-2.8, 0, 2.8): m.rod((x, -.4, z), (x, 2.25, z), .075, .06, 4, STONED if abs(x) > 4 else WOODD)
    [m.box(x, 2.2, 0, .09, .09, 6.2, WOODD) for x in (-4.3, -1.45, 1.45, 4.3)]; n = 150 if not far else 34
    for i in range(n):
        x, z = R.uniform(-4.6, 4.6), R.uniform(-3.1, 3.1); r = R.uniform(.36, .6) * (1 if not far else 2); y = 2.33 + R.uniform(-.1, .16); a = R.uniform(0, 6.28); u, v = np.array((math.cos(a), R.uniform(-.25, .25), math.sin(a))) * r, np.array((-math.sin(a), R.uniform(-.25, .25), math.cos(a))) * r; c = np.array((x, y, z)); m.quad(c - u - v, c + u - v, c + u + v, c - u + v, tint([LEAF, LEAFL, '#8a9a3c'][i % 3], R.uniform(.8, 1.1)), both=True)
    if not far: [m.lathe(R.uniform(-4, 4), 1.86, R.uniform(-2.7, 2.7), [(.02, 0), (.09, .13), (.10, .26), (.03, .33)], 5, '#4a2a52') for _ in range(22)]
    return m
@thing('milho', 230, 0)
def milho(far):      # a block of maize, 8 by 5 m, stalk by stalk
    m = K(22); m.marks = False; R = m.R; nx, nz = (13, 6) if not far else (6, 3)
    for i in range(nx):
        for j in range(nz):
            x, z = -3.8 + i * 7.6 / (nx - 1) + R.uniform(-.1, .1), -2.2 + j * 4.4 / (nz - 1); h = R.uniform(1.9, 2.4); m.rod((x, -.2, z), (x + R.uniform(-.1, .1), h, z), .03 if not far else .06, .015, 3, '#8a9a4a'); m.rod((x, h - .1, z), (x + .06, h + .32, z), .05, .01, 3, '#c9b06a')
            for q in range(4 if not far else 3): a = q * 2.6 + i; y = .5 + q * .38; d = np.array((math.cos(a), 0, math.sin(a))); s = np.array((-d[2], 0, d[0])) * (.06 if not far else .14); A = np.array((x, y, z)); B = A + d * .42 + (0, .32, 0); C = A + d * .85 + (0, -.02, 0); c = tint([LEAFL, LEAF, '#93a54a'][(i + q) % 3], R.uniform(.85, 1.1)); m.quad(A - s, A + s, B + s, B - s, c, both=True); m.quad(B - s, B + s, C + s * .2, C - s * .2, c, both=True)
    return m
@thing('lenha', 160, 0)
def lenha(far):      # firewood under a little roof
    m = K(23); R = m.R; [m.box(x, -.2, z, .1, 1.9 + (.3 if z > 0 else 0), .1, WOODD) for x in (-1.6, 1.6) for z in (-.5, .5)]; m.face((-1.9, 1.62, -.85), (1.9, 1.62, -.85), (1.9, 2.1, .85), (-1.9, 2.1, .85), TILE, (0, 1, -.3)); m.face((-1.9, 1.56, -.85), (1.9, 1.56, -.85), (1.9, 2.04, .85), (-1.9, 2.04, .85), WOODD, (0, -1, 0))
    if far: m.box(0, 0, 0, 3.1, 1.3, .8, WOOD)
    else:
        for j in range(7):
            for i in range(15): m.lathe(-1.42 + i * .2 + (j % 2) * .1, .1 + j * .175, -.42, [(.095, 0), (.095, .84), (.001, .845)], 5, tint([WOOD, WOODL, '#8f6a48'][(i + j) % 3], R.uniform(.8, 1.1)), axis=(0, 0, 1)); m.lathe(-1.42 + i * .2 + (j % 2) * .1, .1 + j * .175, -.42, [(.001, 0), (.085, .004)], 5, '#c9a878', axis=(0, 0, -1))
    return m
@thing('varal', 160, 0)
def varal(far):      # washing on a line
    m = K(24); [m.rod((q * 3, -.3, 0), (q * 3, 2.1, 0), .05, .04, 5, WOODD) for q in (-1, 1)]; m.rod((-3, 2.0, 0), (3, 2.0, 0), .012, .012, 3, WHITE); x = -2.7
    for w, h, c in ((.9, 1.2, WHITE), (.5, .7, '#3f6fa8'), (.55, .75, '#c8443a'), (1.2, 1.3, '#e8dcb8'), (.5, .9, '#4a5a3c'), (.6, .7, '#e0a83a')): m.quad((x, 2.0, 0), (x + w, 2.0, 0), (x + w - .04, 2.0 - h, .12), (x + .03, 2.0 - h, .08), c, both=True); x += w + .16
    return m
@thing('poco', 160, .9)
def poco(far):      # a round well with its little roof and bucket
    m = K(25); s = 10 if not far else 6; m.lathe(0, -.2, 0, [(.85, 0), (.85, 1.05), (.62, 1.06), (.60, .4)], s, STONE); [m.box(q * .8, .8, 0, .11, 1.5, .11, WOODD) for q in (-1, 1)]; m.saddle(-1.05, 1.05, -.6, .6, 2.25, .5, TILE, over=.2); m.rod((-.8, 1.9, 0), (.8, 1.9, 0), .07, .07, 5, WOOD); m.lathe(.1, 1.15, 0, [(.13, 0), (.17, .3)], 7, TIN); return m
@thing('calcada', 300, 0)
def calcada(far):      # 4 m of pavement: a kerb to the road (−z), worn slabs behind it
    m = K(29); m.box(0, -.4, -1.33, 4.03, .52, .18, CONCL); m.box(0, -.4, .09, 4.03, .50, 2.66, '#a9a497')
    if not far: [m.box(0, .10, -1.24 + 1.33 * i, 4.03, .006, .025, CONCD) for i in (1,)]; [m.box(x, .10, .09, .025, .006, 2.66, CONCD) for x in (-1.0, 1.0)]
    return m
def hortensia(k):      # hydrangeas as they grow beside the highland's roads, blue or lilac
    def f(far):
        m = K(70 + k); m.marks = False; R = m.R; C = (['#5f7fd0', '#7d93dc', '#4d68b8'], ['#a77fd0', '#c495d8', '#8f6fc4'])[k]
        for x, z, r in ((-.9, 0, .75), (.1, .15, .95), (1.0, -.05, .8)):
            m.ball(x, r * .5, z, r * .92, LEAFD, 8 if not far else 5, sy=.9)
            for e, n in ((.12, 9), (.55, 8), (.98, 5), (1.45, 1)) if not far else ((.3, 5), (1.0, 3)):      # heads of flowers all over the dome, leaves between them
                for i in range(n): a, t = 6.283 * (i + .5 * (e > .5)) / n + R.uniform(-.2, .2), e + R.uniform(-.13, .13); m.ball(x + r * math.cos(a) * math.cos(t), r * .5 + r * .9 * math.sin(t), z + r * math.sin(a) * math.cos(t), r * R.uniform(.19, .27) * (1 if not far else 1.5), tint(C[int(R.integers(3))], R.uniform(.86, 1.12)), 6 if not far else 4, sy=.72)
        return m
    return f
for k in range(2): thing(f'hortensia{k}', 260, .9)(hortensia(k))
@thing('mastro', 500, .3)
def mastro(far):      # a flagpole, the flag of Brazil's colours streaming
    m = K(72); m.rod((0, -.3, 0), (0, 11, 0), .07, .04, 6, WHITE); m.ball(0, 11.05, 0, .09, '#d9b04a', 6); n = 6 if not far else 3; P = lambda i, y: (2.9 * i / n + .02, y - .12 * (i / n) ** 2, .28 * math.sin(i / n * 5.2))
    for i in range(n): m.quad(P(i, 8.9), P(i + 1, 8.9), P(i + 1, 10.8), P(i, 10.8), '#1f8a3f', both=True)
    for s in (-1, 1): c = [(1.45, 9.05), (2.6, 9.82), (1.45, 10.6), (.3, 9.82)]; m.quad(*[(x, y, .28 * math.sin(x / 2.9 * 5.2) + s * .03) for x, y in c], '#f2c81e', both=True); m.lathe(1.45, 9.82, .28 * math.sin(1.45 / 2.9 * 5.2) + s * .05, [(.40, 0), (.001, .01)], 12, '#22408c', axis=(0, 0, s))
    return m
@thing('lampiao', 420, .3, [9, '#ffc27a', .8, 2.6])
def lampiao(far):      # a yard lamp on a wooden post
    m = K(26); m.box(0, -.3, 0, .12, 2.9, .12, WOODD); m.box(0, 2.5, -.25, .06, .06, .5, WOODD); m.box(0, 2.1, -.45, .22, .32, .22, WARM, glow=1); m.lathe(0, 2.42, -.45, [(.2, 0), (.02, .16)], 6, STEEL); return m
@thing('carroca', 180, .8)
def carroca(far):      # an ox cart with a load of bananas, its shafts down
    m = K(27); m.box(0, .75, 0, 1.6, .12, 2.6, WOODL); [m.box(q * .8, .87, 0, .06, .45, 2.6, WOOD) for q in (-1, 1)]; n = 12 if not far else 7
    for q in (-1, 1):
        m.ring(q * .98, .68, .2, .64, .06, n, WOODD, axis=(1, 0, 0), sides=4); not far and [m.rod((q * .98, .68, .2), (q * .98, .68 + .62 * math.sin(a), .2 + .62 * math.cos(a)), .035, .03, 3, WOOD) for a in np.arange(0, 6.2, .785)]; m.rod((q * .4, .8, -1.2), (q * .35, .12, -3.4), .05, .045, 4, WOOD)
    [m.ball(m.R.uniform(-.55, .55), 1.02 + m.R.uniform(0, .25), m.R.uniform(-1.0, 1.0), .24, ['#8aa03c', '#c9b83e', '#a8ac40'][i % 3], 6, sy=.8) for i in range(16 if not far else 6)]; return m
@thing('galinhas', 90, 0)
def galinhas(far):      # hens and a cock
    m = K(28); m.marks = False
    for i, (x, z, c) in enumerate(((0, 0, '#a5552e'), (.9, .4, WHITE), (-.8, .7, '#5a3a28'), (.3, 1.3, '#c98a4a'), (-1.3, -.3, WHITE))):
        k = 1.25 if i == 0 else 1; m.ball(x, .27 * k, z, .16 * k, c, 7, sy=.95); m.rod((x, .32 * k, z - .1 * k), (x, .52 * k, z - .2 * k), .075 * k, .05 * k, 5, c); m.ball(x, .56 * k, z - .21 * k, .06 * k, c, 5); m.lathe(x, .56 * k, z - .26 * k, [(.02, 0), (.001, .06)], 4, '#e0a030', axis=(0, 0, -1)); m.box(x, .60 * k, z - .2 * k, .015, .07 * k, .09 * k, '#c8302a'); m.quad((x, .30 * k, z + .1 * k), (x, .62 * k, z + .24 * k), (x, .50 * k, z + .36 * k), (x, .24 * k, z + .18 * k), tint(c, .7), both=True); [m.rod((x + q, 0, z), (x + q, .16 * k, z), .012, .012, 3, '#d9a030') for q in (-.05, .05)]
    return m


# ------------------------------------------------------------------------------------------------------------ the coal town
@thing('torre', 1400, 0)
def torre(far):      # the pithead: a lattice tower on four legs with its raking strut, two winding wheels stand apart (roda)
    m = K(30); m.marks = False; m.lattice((0, 0, 0), (0, 19, 0), (6.4, 3.2), 5 if not far else 3, STEEL, r=.17); m.box(0, 19, 0, 4.6, .35, 4.6, RUST)
    for q in (-1.5, 1.5): m.rod((q, 18.6, 1.6), (q * 1.6, -.4, 13), .20, .24, 5, STEEL)
    for i in range(1, 6): t = i / 6; m.rod((-1.5 * (1 + .6 * t), 18.6 * (1 - t), 1.6 + 11.4 * t), (1.5 * (1 + .6 * t), 18.6 * (1 - t), 1.6 + 11.4 * t), .09, .09, 4, STEEL)
    m.box(0, 0, 0, 7.6, 4.2, 7.0, BRICK); m.box(0, 4.2, 0, 8.2, .3, 7.6, CONCD); m.box(0, 0, -3.52, 3.0, 3.1, .08, COAL)
    for q in (-1, 1): m.box(q * 1.0, 19.35, 0, .22, 2.0, 2.8, STEEL)
    m.saddle(-2.6, 2.6, -2.8, 2.8, 22.3, 1.3, TIN, over=.3); [m.rod((x, 19.3, z), (x, 22.3, z), .1, .1, 4, STEEL) for x in (-2.4, 2.4) for z in (-2.4, 2.4)]; [m.box(x, 18.4, -2.35, .3, .3, .12, WARM, glow=1) for x in (-1.8, 1.8)]; return m
@thing('roda', 1400, 0)
def roda(far):      # a winding wheel, its hub at 0
    m = K(31); m.marks = False; n = 22 if not far else 12; m.ring(0, 0, 0, 1.55, .11, n, RUST, axis=(1, 0, 0), sides=4); [m.rod((0, 0, 0), (0, 1.5 * math.sin(a), 1.5 * math.cos(a)), .05, .05, 3, STEEL) for a in np.arange(0, 6.2, 1.047 if not far else 2.09)]; m.lathe(-.2, 0, 0, [(.2, 0), (.2, .4)], 8, STEEL, axis=(1, 0, 0)); return m
def oficina(k):      # a brick workshop, its saw-tooth roof to the street, tall windows lit
    def f(far):
        m = K(32 + k); w, d, h = (21, 12, 5.2) if k == 0 else (16, 11, 4.6); n = 3 if k == 0 else 2; bay = w / n; col = [BRICK, '#9a5f46'][k]
        m.wall(-w / 2, w / 2, -.9, h, 0, col, n=n * 2); m.box(0, -.9, d / 2 + .01, w, h + .9, d, col)
        for i in range(n):
            a = -w / 2 + i * bay; b = a + bay; m.face((a, h, -.02), (b, h, -.02), (b, h + 2.3, -.02), (b, h + 2.3, -.02), tint(col, .95), (0, 0, -1)); m.tri((a, h, -.03), (b, h, -.03), (b, h + 2.3, -.03), tint(col, .97), (0, 0, -1)); m.tri((a, h, d), (b, h, d), (b, h + 2.3, d), tint(col, .9), (0, 0, 1)); m.face((a - .1, h + .05, -.4), (b, h + 2.42, -.4), (b, h + 2.42, d + .3), (a - .1, h + .05, d + .3), TIN, (-.4, 1, 0)); m.face((b, h, 0), (b, h, d), (b, h + 2.3, d), (b, h + 2.3, 0), '#e9c98a' , (1, 0, 0), .35); m.box((a + b) / 2, h - .25, -.08, bay, .22, .2, CONC)
            if i == (1 if k == 0 else 0): m.box((a + b) / 2, 0, -.06, 3.4, 3.4, .1, '#3f5a4a'); m.box((a + b) / 2, 3.4, -.1, 3.9, .3, .22, CONC); not far and [m.box((a + b) / 2 + q, .1, -.12, .08, 3.2, .04, '#2c4035') for q in (-1.6, -.8, 0, .8, 1.6)]
            else: [m.win((a + b) / 2 + q, 1.3, 1.3, 2.4, 0, far, lit=.55 if (i + k) % 2 == 0 else .3, lintel=CONC) for q in (-1.7, 1.7)]
        if k == 0: m.word('CARVÃO'.replace('Ã', 'A'), 0, h + .1, -.09, .62, WHITE)
        m.lathe(w / 2 - 2.2, h, d - 2, [(.75, 0), (.55, 11), (.68, 11.3), (.62, 11.9)], 10 if not far else 6, BRICK); return m
    return f
for k in range(2): thing(f'oficina{k}', 520, 0)(oficina(k))
@thing('carvao', 300, 0)
def carvao(far):      # a heap of coal
    m = K(36); m.marks = False; R = m.R; m.lathe(0, -.3, 0, [(3.4, 0), (2.3, .95), (1.1, 1.85), (.05, 2.35)], 12 if not far else 7, '#2c2b2d')
    for i in range(80 if not far else 14): a, r = R.uniform(0, 6.28), R.uniform(.2, 3.5); y = max(0, 2.1 * (1 - r / 3.4)); m.lathe(r * math.cos(a), y - .16, r * math.sin(a), [(R.uniform(.12, .3), 0), (R.uniform(.1, .2), .2), (.01, .3)], 5, ['#1d1c1e', '#39383b', '#2a292c'][i % 3], gloss=.3)
    return m
@thing('vagoneta', 220, .7)
def vagoneta(far):      # a pit tub on its bit of rail, now full of flowers? no: of coal
    m = K(37); m.box(0, .42, 0, 1.05, .75, 1.7, RUST); m.box(0, 1.17, 0, 1.15, .07, 1.8, STEEL); [m.ball(m.R.uniform(-.35, .35), 1.2, m.R.uniform(-.65, .65), .22, COAL, 5, sy=.7) for _ in range(9 if not far else 4)]; [m.lathe(q * .42, .22, z, [(.22, 0), (.22, .1), (.02, .11)], 9 if not far else 5, STEEL, axis=(q, 0, 0)) for q in (-1, 1) for z in (-.5, .5)]; [m.box(q * .46, .0, 0, .07, .08, 3.4, RUST) for q in (-1, 1)]; [m.box(0, -.06, z, 1.4, .08, .2, WOODD) for z in (-1.4, -.7, 0, .7, 1.4)]; return m
@thing('silo', 900, 0)
def silo(far):      # the loading bin over the railway: concrete legs, a timber bin, a chute
    m = K(38); [m.box(x, -.6, z, .7, 6.4, .7, CONC) for x in (-3.4, 3.4) for z in (-3.2, 3.2)]; m.box(0, 5.6, 0, 8.2, 5.2, 7.6, WOOD); [m.box(-4.12 + i * 1.03 + .1, 5.6, -3.84, .14, 5.2, .1, WOODD) for i in range(8 if not far else 0)]; m.saddle(-4.1, 4.1, -3.8, 3.8, 10.8, 1.9, TIN, over=.4, gable=WOOD); m.lathe(0, 3.9, 0, [(.5, 0), (1.5, 1.7)], 4, RUST); m.box(-2.2, 9.0, -3.9, 1.0, .9, .06, WARM, glow=.8); m.box(1.6, 9.0, -3.9, 1.0, .9, .06, WARM, glow=.5); return m


# ------------------------------------------------------------------------------------------------------------ the wall and the rim
@thing('caminhao', 420, 1.8, [10, '#ffdca4', .7, 1.2])
def caminhao(far):      # an old lorry, bonnet up, loaded with timber: it has boiled over (its steam: groundSteam). Nose −z
    m = K(40); B, B2 = '#2f6f8a', '#e9dfc8'; m.box(0, .75, .8, 2.3, .22, 7.6, STEEL); m.box(0, .95, -1.75, 2.35, 1.75, 1.7, B); m.box(0, 2.7, -1.75, 2.2, .14, 1.75, B2); m.face((-1.02, 1.85, -2.62), (1.02, 1.85, -2.62), (1.0, 2.62, -2.61), (-1.0, 2.62, -2.61), GLASS, (0, 0, -1), 0, .7); m.box(0, .85, -3.35, 1.75, .95, 1.6, B); m.box(0, .95, -4.17, 1.5, .75, .06, '#c9ccca'); m.face((-.85, 1.82, -2.7), (.85, 1.82, -2.7), (.85, 3.0, -3.45), (-.85, 3.0, -3.45), B, (0, 1, -.5)); m.face((-.85, 1.80, -2.68), (.85, 1.80, -2.68), (.85, 2.98, -3.43), (-.85, 2.98, -3.43), tint(B, .6), (0, -1, .5)); m.box(0, .62, -4.3, 2.3, .22, .16, B2)
    [m.lathe(q * .86, 1.12, -4.2, [(.17, 0), (.17, .1), (.01, .12)], 9 if not far else 5, '#fff0cc', 1, axis=(0, 0, -1)) for q in (-1, 1)]; [m.box(q * .95, .95, 4.62, .2, .16, .05, '#e0402c', glow=.8) for q in (-1, 1)]
    for z in (-3.2, 2.0, 3.3): [m.lathe(q * .82, .5, z, [(.02, -.01), (.5, 0), (.5, .3), (.28, .31), (.02, .30)], 14 if not far else 7, '#1f2022', axis=(q, 0, 0)) for q in (-1, 1)]
    [m.box(q * 1.12, .97, z, .1, 1.7, .1, STEEL) for q in (-1, 1) for z in (-.4, 1.8, 4.2)]
    for j in range(4): [m.rod((-.9 + i * .45 + (j % 2) * .2, 1.2 + j * .36, -.6), (-.9 + i * .45 + (j % 2) * .2, 1.2 + j * .36, 4.7), .20, .19, 7 if not far else 4, tint(WOODL, .8 + .08 * ((i + j) % 4))) for i in range(5 - j % 2)]
    not far and person(m, 1.7, -3.7, 1.2, 0, '#c8443a', '#3f4f66', '#d9b04a', arms=((-.2, 1.1, -.35), (.25, 1.0, -.2))); return m
@thing('tropeiros', 420, 1.6)
def tropeiros(far):      # the mule drivers' monument: a dark bronze man leading two laden mules, on a plinth of basalt
    m = K(41); m.marks = False; BR, BL = '#5a4a34', '#6e5c40'; m.box(0, -.8, 0, 6.6, 1.9, 2.3, STONED); m.box(0, 1.1, 0, 6.9, .18, 2.6, STONE); m.box(0, .3, -1.18, 2.6, .55, .05, '#b08a48'); s = 8 if not far else 5; Y = 1.28
    person(m, -2.5, 0, 1.57, 0 if not far else 1, BR, BR, BL, y=Y, arms=((-.35, 1.2, .1), (.2, 1.0, -.45)))
    for q in range(-1, 0): pass
    for x in (-.3, 2.0):
        m.lathe(x + .75, Y + 1.0, 0, [(.10, 0), (.30, .12), (.33, .7), (.32, 1.25), (.12, 1.48)], s, BR, axis=(-1, 0, 0)); [m.rod((x + a, Y + .95, b), (x + a + .03, Y, b), .10, .06, s - 2, BR) for a in (-.55, .6) for b in (-.17, .17)]; m.rod((x - .62, Y + 1.12, 0), (x - .98, Y + 1.66, 0), .17, .12, s - 1, BR); m.rod((x - .92, Y + 1.68, 0), (x - 1.32, Y + 1.46, 0), .125, .075, s - 1, BR); [m.rod((x - .93, Y + 1.74, b), (x - .90, Y + 2.02, b * 1.5), .04, .015, 4, BR) for b in (-.07, .07)]
        for b in (-.42, .42): m.box(x + .02, Y + .82, b, .95, .62, .34, BL)
        m.box(x + .02, Y + 1.38, 0, .7, .22, .6, BL); m.rod((x + .78, Y + 1.15, 0), (x + .92, Y + .5, 0), .04, .02, 4, BR)
    return m
def quati(k):      # a coati: ringed tail up, long nose down; on the parapet or beside it
    def f(far):
        m = K(42 + k); m.marks = False; s = 8 if not far else 5; C, D, L = '#6b4a30', '#3a2a20', '#c9a87a'; m.lathe(0, .34, .34, [(.06, 0), (.15, .10), (.16, .38), (.12, .62), (.05, .70)], s, C, axis=(0, .05, -1)); [m.rod((q * .09, .3, z), (q * .1, .02, z - .03), .05, .035, 5, D) for q in (-1, 1) for z in (-.18, .24)]
        h = .40 + .1 * k; m.ball(0, h, -.42, .115, C, s, sy=.95); m.rod((0, h - .01, -.48), (0, h - .09, -.72), .06, .025, s - 2, L); m.ball(0, h - .095, -.73, .028, '#1c1614', 5); [m.ball(q * .085, h + .09, -.38, .036, D, 5) for q in (-1, 1)]; [m.ball(q * .06, h + .03, -.51, .02, '#141010', 4) for q in (-1, 1)]; [m.box(q * .07, h - .02, -.52, .03, .03, .02, WHITE) for q in (-1, 1)]
        P = lambda t: np.array((.06 * math.sin(t * 3 + k), .40 + .95 * t, .34 + .22 * math.sin(t * 2.2))); n = 9
        for i in range(n): m.rod(P(i / n), P((i + 1) / n), .06 * (1 - .5 * i / n), .06 * (1 - .5 * (i + 1) / n), s - 2, [C, L][i % 2] if i < n - 1 else D)
        return m
    return f
for k in range(2): thing(f'quati{k}', 130, .4)(quati(k))
@thing('moita', 700, 0)
def moita(far):      # a clump of the jungle at a wall's foot: long arching leaves over a dark heart
    m = K(63); R = m.R; m.marks = False; m.ball(0, -.25, 0, .5, '#2f4a20', 7 if not far else 5, sy=.7)
    for i in range(34 if not far else 9):
        a, l, u = i * 2.4 + R.uniform(-.2, .2), R.uniform(1.1, 1.9), R.uniform(.5, 1.35); w = R.uniform(.07, .12) * (1 if not far else 2.4); c, s = math.cos(a), math.sin(a); A, B, C_ = (.25 * c, .3, .25 * s), (l * .55 * c, .35 + u, l * .55 * s), (l * c, .25 + u * .55, l * s); t = tint(['#3f6628', '#4f7a30', '#35582a', '#628a3a'][i % 4], R.uniform(.85, 1.1))
        for p, q, w0, w1 in ((A, B, w * .6, w), (B, C_, w, .015)): m.quad((p[0] - s * w0, p[1], p[2] + c * w0), (p[0] + s * w0, p[1], p[2] - c * w0), (q[0] + s * w1, q[1], q[2] - c * w1), (q[0] - s * w1, q[1], q[2] + c * w1), t, both=True)
    return m
@thing('azenha', 420, 0)
def azenha(far):      # an overshot water wheel, its hub at 0, its flat side to the road
    m = K(64); m.marks = False; n = 20 if not far else 10
    for z in (-.55, .55): m.ring(0, 0, z, 2.5, .10, n, WOODD, axis=(0, 0, 1), sides=4); [m.rod((0, 0, z), (2.45 * math.cos(a), 2.45 * math.sin(a), z), .07, .06, 4, WOOD) for a in np.arange(0, 6.2, .785 if not far else 1.57)]
    for i in range(n):
        a = 6.283 * i / n; c, s = math.cos(a), math.sin(a); d = .34; p, q = (2.15 * c, 2.15 * s), (2.72 * c - d * s, 2.72 * s + d * c); m.quad((*p, -.55), (*p, .55), (*q, .55), (*q, -.55), WOODL, both=True)
    m.lathe(0, 0, -1.5, [(.16, 0), (.16, 3.0)], 7, WOODD, axis=(0, 0, 1)); return m
@thing('calha', 420, 0)
def calha(far):      # the wheel's pier of stone and the wooden flume that brings its water from the right (+x)
    m = K(65); m.box(0, -1.2, 1.35, 1.7, 4.5, .7, STONE); [m.box(5.2, 5.75, q, 9.4, .42, .07, WOODL) for q in (-.42, .42)]; m.box(5.2, 5.70, 0, 9.4, .06, .84, WOOD); m.box(5.2, 5.95, 0, 9.4, .05, .76, '#9fc4c4'); [m.rod((x, -.6, z), (x, 5.7, z), .10, .08, 5, WOODD) for z in (-.5, .5) for x in (3.4, 6.4, 9.2)]
    m.quad((.5, 5.95, -.36), (.5, 5.95, .36), (-2.35, 3.0, .36), (-2.35, 3.0, -.36), '#d9ecee', both=True); m.quad((-2.35, 3.0, -.36), (-2.35, 3.0, .36), (-2.8, -.5, .36), (-2.8, -.5, -.36), '#c4dfe2', both=True); return m
@thing('capela', 700, 0, [16, '#ffcf8c', 1, 2])
def capela(far):      # the settlers' own chapel, all of wood: white boards, blue door, a small open belfry
    m = K(66); Wd, L, h, r = 5.6, 9.2, 3.9, 3.3; WH, WS, BL = '#ece6d6', '#d6cfbd', '#3d6a8c'; m.box(0, -1.0, L / 2, Wd + .3, 1.25, L + .3, STONED); m.box(0, .25, L / 2, Wd, h - .25, L, WH)
    for z, o in ((0, -1), (L, 1)): m.tri((-Wd / 2, h, z), (Wd / 2, h, z), (0, h + r, z), WH, (0, 0, o))
    for q in (-1, 1): m.face((q * (Wd / 2 + .35), h - .38, -.4), (q * (Wd / 2 + .35), h - .38, L + .4), (0, h + r + .06, L + .4), (0, h + r + .06, -.4), TILE, (q * .76, .65, 0)); m.face((q * (Wd / 2 + .35), h - .46, -.4), (q * (Wd / 2 + .35), h - .46, L + .4), (0, h + r - .04, L + .4), (0, h + r - .04, -.4), WOODD, (-q * .76, -.65, 0))
    if not far:
        for k in range(1, 9): m.box(0, .25 + k * .43, -.012, Wd, .03, .02, WS); [m.box(q * (Wd / 2 + .008), .25 + k * .43, L / 2, .02, .03, L, WS) for q in (-1, 1)]
    m.box(0, .25, -.05, 1.5, 2.5, .10, WHITE); m.box(0, .25, -.09, 1.2, 2.3, .08, BL); m.box(0, 4.35, -.05, .8, .8, .1, WARM, glow=.8); [m.box(0, .02 - .0 * i, -.55 - .4 * i, 2.2, .22 - .11 * i, .5, STONE) for i in range(2)]
    for q in (-1, 1):
        for z in (2.0, 4.6, 7.2): m.box(q * (Wd / 2 + .03), 1.3, z, .08, 1.7, 1.0, BL); m.box(q * (Wd / 2 + .05), 1.42, z, .08, 1.46, .78, WARM, glow=.6)
    y = h + r - .35
    for x in (-.55, .55):
        for z in (.45, 1.55): m.box(x, y, z, .14, 1.7, .14, WHITE)
    m.box(0, y, 1.0, 1.5, .5, 1.5, WH); m.box(0, y + 1.68, 1.0, 1.5, .12, 1.5, WHITE); m.lathe(0, y + 1.78, 1.0, [(1.12, 0), (.5, .8), (.02, 1.9)], 4, TILE); m.lathe(0, y + .95, 1.0, [(.30, 0), (.20, .22), (.10, .48), (.02, .54)], 9, '#8a6a34'); m.box(0, y + 3.6, 1.0, .07, .95, .07, STEEL); m.box(0, y + 4.15, 1.0, .5, .07, .07, STEEL); return m
@thing('toco', 160, .3)
def toco(far):      # a broken trunk with one bare branch over the road: the toucan's place
    m = K(61); s = 8 if not far else 5; m.lathe(0, -.4, 0, [(.24, 0), (.17, .7), (.15, 1.5), (.12, 2.15)], s, WOODD); m.rod((0, 1.45, 0), (-.95, 1.86, 0), .07, .04, s - 3, WOODD); m.ball(0, 1.72, 0, .13, MOSS, s, sy=.5)
    if not far: [m.ball(.13 * math.cos(a), h, .13 * math.sin(a), .1, MOSS, 5, sy=.8) for a, h in ((.4, .3), (2.6, .75), (4.4, 1.2))]
    return m
@thing('mirante', 900, 0)
def mirante(far):      # the round lookout at the end of the road: a floor of pale flags in a half circle past the origin, a coped wall and a balustrade round it (−z: out over the drop), its foot in the rock
    m = K(50); R, n = 13., 30 if not far else 14; A = [math.radians(-12 + 204 * i / n) for i in range(n + 1)]; P = lambda a, r: (r * math.cos(a), -1.2 - r * math.sin(a)); rings = [2.6, 5.2, 7.8, 10.4, R]
    m.face((-3.5, .0, .1), (-3.5, .0, -1.3), (3.5, .0, -1.3), (3.5, .0, .1), '#cbc5b6', (0, 1, 0))      # (the threshold: laid over the last of the road)
    for i in range(n): p, q = P(A[i], rings[0]), P(A[i + 1], rings[0]); m.tri((0, 0, -1.2), (p[0], 0, p[1]), (q[0], 0, q[1]), CONCL, (0, 1, 0))
    for k, (r0, r1) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            a, b = A[i], A[i + 1]; p, q, u, v = P(a, r0), P(a, r1), P(b, r1), P(b, r0); t = .96 + .06 * (((i * 7 + k * 5) * 37 % 11) / 11); m.face((p[0], .0, p[1]), (q[0], .0, q[1]), (u[0], .0, u[1]), (v[0], .0, v[1]), tint([CONCL, '#cbc5b6', '#d0cabc'][(i + k) % 3], t), (0, 1, 0))
    for i in range(n):
        a, b = A[i], A[i + 1]; p, q, u, v = P(a, R - .05), P(b, R - .05), P(a, R + .4), P(b, R + .4); out = (math.cos((a + b) / 2), 0, -math.sin((a + b) / 2)); m.face((u[0], -7, u[1]), (v[0], -7, v[1]), (v[0], .12, v[1]), (u[0], .12, u[1]), tint(STONE, .9 + .1 * (i % 2)), out); m.face((p[0], .12, p[1]), (q[0], .12, q[1]), (v[0], .12, v[1]), (u[0], .12, u[1]), CONCL, (0, 1, 0)); m.face((p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], .12, q[1]), (p[0], .12, p[1]), CONC, tuple(-c for c in out))
        for y0, y1, g in ((.92, 1.06, .16),):
            p2, q2, u2, v2 = P(a, R + .175 - g), P(b, R + .175 - g), P(a, R + .175 + g), P(b, R + .175 + g); m.face((p2[0], y1, p2[1]), (q2[0], y1, q2[1]), (v2[0], y1, v2[1]), (u2[0], y1, u2[1]), CONCL, (0, 1, 0)); m.face((p2[0], y0, p2[1]), (q2[0], y0, q2[1]), (q2[0], y1, q2[1]), (p2[0], y1, p2[1]), CONCL, tuple(-c for c in out)); m.face((u2[0], y0, u2[1]), (v2[0], y0, v2[1]), (v2[0], y1, v2[1]), (u2[0], y1, u2[1]), CONCL, out); m.face((p2[0], y0, p2[1]), (q2[0], y0, q2[1]), (v2[0], y0, v2[1]), (u2[0], y0, u2[1]), CONCD, (0, -1, 0))
        for j in range(3 if not far else 1): t = a + (b - a) * (j + .5) / (3 if not far else 1); x, z = P(t, R + .175); m.lathe(x, .12, z, [(.09, 0), (.055, .12), (.105, .36), (.055, .66), (.09, .80)], 6 if not far else 4, WHITE)
    for a in (A[0], A[-1]): x, z = P(a, R + .15); m.box(x, -3, z, .7, 4.35, .7, CONC); m.box(x, 1.35, z, .85, .12, .85, CONCL); m.ball(x, 1.68, z, .24, '#ffe2b0', 9 if not far else 6, 1)
    return m
@thing('balaustre', 420, 0)
def balaustre(far):      # 3 m of the same balustrade, for straight edges
    m = K(51); m.box(0, -1.4, 0, 3.02, 1.52, .45, CONC); m.box(0, .92, 0, 3.04, .14, .34, CONCL); [m.lathe(-1.29 + i * (.43 if not far else .86), .12, 0, [(.09, 0), (.055, .12), (.105, .36), (.055, .66), (.09, .80)], 6 if not far else 4, WHITE) for i in range(7 if not far else 4)]; return m
@thing('cafe', 700, 0, [18, '#ffcf8c', 1, 3])
def cafe(far):      # the café at the top: basalt and araucaria boards, a broad low roof, one long lit window to the view, tables under it
    m = K(52); W, D, H = 17, 9, 3.5; m.box(0, -1, D / 2, W, 1.7, D, STONED); m.box(0, .7, D / 2 + .02, W - .2, H - .7, D - .2, WOOD); [m.box(-W / 2 + .3 + i * .55, .7, .08, .06, H - .7, .06, WOODD) for i in range(31 if not far else 0)]
    for i in range(5): x = -W / 2 + 2.4 + i * 3.05; m.box(x, .95, .02, 2.7, 1.95, .06, WARM, glow=.8); [m.box(x + q, .95, -.03, .08, 1.95, .06, WOODD) for q in (-1.35, 0, 1.35)]; m.box(x, 2.9, -.04, 2.85, .12, .1, WOODD)
    m.box(W / 2 - 1.3, 0, -.02, 1.3, 2.5, .08, '#3f5a4a'); m.saddle(-W / 2, W / 2, 0, D, H, 2.6, TILE, over=1.4, gable=WOOD); m.box(-W / 2 + 2.2, 2.5, D * .5, 1.5, 5.4, 1.3, STONE); m.box(0, H - .15, -.7, 6.6, .8, .1, '#3a2a20'); m.word('MIRANTE', 0, H - .02, -.77, .5, '#f4e6c4', glow=.6)
    return m
@thing('mesas', 220, 0)
def mesas(far):      # two wooden tables with people over their coffee
    m = K(53)
    for x in (-1.9, 1.9):
        m.box(x, .72, 0, 1.7, .07, .8, WOODL); [m.box(x + q * .7, 0, 0, .08, .72, .6, WOODD) for q in (-1, 1)]; [m.box(x, .42, z, 1.7, .06, .3, WOOD) for z in (-.85, .85)]; [m.box(x + q * .7, 0, z, .07, .42, .24, WOODD) for q in (-1, 1) for z in (-.85, .85)]
        for q, z, yaw, c, h in ((-.4, .95, 0, '#c8443a', '#d9b04a'), (.45, .95, 0, '#e8dcc0', '#6b4a30'), (.1, -.95, math.pi, '#3f6fa8', '#8a6a40')): person(m, x + q, z, yaw, 1 if far else 0, c, '#3c4654', h, sit=1, arms=((-.15, .85, -.4), (.15, .85, -.4)))
        not far and [m.lathe(x + q, .79, z, [(.05, 0), (.06, .1)], 6, WHITE) for q, z in ((-.4, .25), (.45, .25), (.1, -.25))]
    return m
def pedra(k):      # a river boulder, moss on its back
    def f(far):
        from transfagarasan.kit import crag
        m = K(60 + k); m.marks = False; sz = np.array(((1.0, .75, .85), (1.7, 1.15, 1.3), (2.6, 1.9, 2.0))[k]); crag(m, sz, 510 + k, 22 if far else 80, col='#5c5d54'); far or [crag(m, sz * q, 530 + k * 5 + j, 36, col='#66665a', at=(math.cos(a) * sz[0] * 1.15, 0, math.sin(a) * sz[2] * 1.15)) for j, (a, q) in enumerate(((.7, .36), (3.0, .28)))]; return m
    return f
for k in range(3): thing(f'pedra{k}', 260)(pedra(k))
for a, b in (('rj_bambu0', 'bambu0'), ('rj_bambu1', 'bambu1'), ('rj_bambu2', 'bambu2'), ('rj_heliconia0', 'heliconia0'), ('rj_heliconia1', 'heliconia1'), ('rj_heliconia2', 'heliconia2'), ('rj_samambaia0', 'samambaia0'), ('rj_samambaia1', 'samambaia1'), ('rj_tucano', 'tucano'), ('rj_poco', 'laguinho'), ('rj_banco', 'banco')): KIT[b], REACH[b], FOOT[b] = RJ.EXTRA[a], RJ.REACH[a], RJ.FOOT[a]


def train():
    B = json.load(open(os.path.join(ROOT, 'models/silverton/outback.json')))['assets']; O = {}
    for n in ('sv_loco', 'sv_tender', 'sv_orewagon', 'sv_rods'):
        for q, a in B.items():
            if q == n or q.startswith(n + '-'):
                c = np.frombuffer(base64.b64decode(a['color']), np.uint8).reshape(-1, 3).astype(float).copy()
                if 'orewagon' in n: v = np.frombuffer(base64.b64decode(a['position']), '<i2').reshape(-1, 3) / 50.; c[v[:, 1] > np.percentile(v[:, 1], 78)] = (38, 37, 40)      # (coal on top)
                O[q.replace('sv_', 'rr_')] = {**a, 'color': base64.b64encode(np.clip(c, 0, 255).astype(np.uint8).tobytes()).decode()}
    f = os.path.join(ROOT, 'models/rastro/train.json'); src = json.load(open(os.path.join(ROOT, 'models/silverton/outback.json'))); json.dump({'format': src['format'], 'positionScale': src.get('positionScale', 50), 'note': 'The coal train of Lauro Müller: tools/rastro/kit.py', 'assets': O}, open(f, 'w'), separators=(',', ':'), ensure_ascii=False); return f


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/rastro/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'Serra do Rio do Rastro: tools/rastro/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    for f in (out, train()): print(os.path.basename(f), os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items()})


if __name__ == '__main__': main()
