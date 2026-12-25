#!/usr/bin/env python3
"""[madrid treatment, 24 Dec 2026] What stands in Madrid's streets on the last evening of the race, a street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/athens/kit.py, tools/pittsburgh_kit.py; placed by tools/madrid/life.py). All look out along −z.
  md_farola the old iron lamp with its gilded rings, md_candelabro five globes for the Gran Vía · md_quiosco papers, md_libros a book stall of pale wood (md_librosb with a cat asleep on it), md_flores, md_churros, md_castanas · md_pabellon a café of iron and coloured glass ·
  md_terraza0–2 tables under sunshades, md_silla a row of chairs · md_seto 4 m of clipped hedge, md_parterre a bed of flowers in a hedge, md_parterreb the same in white and blue, md_olivo an olive in a stone ring, md_conos two clipped cones · md_banco, md_urna, md_bolardo ·
  md_verja 4 m of iron railing on a granite foot, md_pilar its post, md_puerta the garden's gate · md_metro stairs, md_taxi, md_bus · md_banderola a banner for lamps · md_fuente a small fountain, md_surtidores a strip of ground jets' basin ·
  finds: md_organillero a barrel organ, md_guitarra, md_gorriones an old man and his sparrows, md_carrusel a merry-go-round, md_pintor a painter at his easel, md_cuadros a row of canvases      python3 tools/madrid/kit.py      → models/madrid/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import athens.kit as A
from athens.kit import blooms, face, leaves, parasol, pot, table, tint, wheel, write
from pittsburgh_kit import M, two, rgb
P = lambda *a: os.path.join(ROOT, *a)
TAKE = ('bikes',)
A.EXTRA.clear(); A.REACH.clear(); A.FOOT.clear(); A.GLOW.clear(); EXTRA, REACH, FOOT, GLOW, thing = A.EXTRA, A.REACH, A.FOOT, A.GLOW, A.thing
IRON, STONE, PALE, WOOD, GILT, GREEN, RED, YEL, WHITE, WARM, SKIN = '#24302b', '#c9bda4', '#e0d6c0', '#8a6242', '#d2a13c', '#3f6a34', '#a3282c', '#e9b33a', '#f3f0e8', '#ffe2ae', '#d9a67c'


# ---------------------------------------------------------------------------------------------------------------- light
@thing('md_farola', 280, .5, [17, '#ffe0b8', .72, 4.6])
def farola(far):
    m = M(1); s = 10 if not far else 5; m.lathe(0, 0, 0, [(.34, 0), (.34, .3), (.24, .38), (.2, .95), (.26, 1.02), (.12, 1.2), (.085, 3.7), (.17, 3.8), (.06, 3.95)], s, IRON)
    for y in (.38, 1.02, 3.76): m.lathe(0, y, 0, [(.27 if y < 2 else .175, 0), (.28 if y < 2 else .185, .05), (.2 if y < 2 else .1, .09)], s, GILT, .06)
    m.lathe(0, 3.98, 0, [(.12, 0), (.2, .08), (.32, .74)], 6, '#ffecc4', 1); m.lathe(0, 4.7, 0, [(.38, 0), (.34, .08), (.14, .34), (.05, .4), (.05, .56)], 6, IRON); m.ball(0, 5.3, 0, .06, GILT, 5); far or [m.rod((math.cos(a) * .2, 4.06, math.sin(a) * .2), (math.cos(a) * .325, 4.72, math.sin(a) * .325), .016, .016, 3, IRON) for a in np.arange(0, 6.28, 1.047)]; return m
@thing('md_candelabro', 320, .5, [20, '#ffe2bc', .85, 6.4])
def candelabro(far):
    m = M(2); s = 10 if not far else 5; m.lathe(0, 0, 0, [(.5, 0), (.5, .4), (.36, .5), (.28, 1.3), (.36, 1.4), (.15, 1.65), (.1, 5.2), (.22, 5.35), (.07, 5.6), (.06, 6.5)], s, IRON); [m.lathe(0, y, 0, [(r, 0), (r + .02, .06), (r - .06, .1)], s, GILT, .06) for y, r in ((.5, .38), (1.4, .37), (5.3, .23))]
    for a in np.arange(0, 6.28, math.pi / 2): c, d = math.cos(a), math.sin(a); p = [(0, 5.3, 0), (c * .4, 5.2, d * .4), (c * .8, 5.4, d * .8), (c * .85, 5.75, d * .85)]; [m.rod(u, v, .045, .04, 4, IRON) for u, v in zip(p, p[1:])]; m.lathe(c * .85, 5.72, d * .85, [(.06, 0), (.13, .08)], 6, GILT); m.ball(c * .85, 6.02, d * .85, .23, '#fff0cc', s, 1)
    m.lathe(0, 6.5, 0, [(.06, 0), (.14, .08)], 6, GILT); m.ball(0, 6.84, 0, .27, '#fff0cc', s, 1); return m


# ---------------------------------------------------------------------------------------------------------------- houses in the garden
def hexa(m, r, y0, y1, col, glow=0, gloss=0): m.lathe(0, y0, 0, [(r, 0), (r, y1 - y0)], 8, col, glow, gloss)
@thing('md_quiosco', 220, .8, [10, '#ffe0ae', .9, 2.4])
def quiosco(far):      # papers and postcards under a green iron roof
    m = M(3); hexa(m, 1.55, 0, 2.6, '#2b5240'); k = 8 if not far else 4
    for i in range(8):
        a = (i + .5) / 8 * 6.2832; c, d = math.cos(a), math.sin(a); T = lambda u, y, o=1.46: (c * o - d * u, y, d * o + c * u)
        if i in (5, 6): m.quad(T(-.5, 1.0), T(.5, 1.0), T(.5, 2.2), T(-.5, 2.2), '#f0c98a', .55, both=True); m.quad(T(-.62, 1.0, 1.44), T(.62, 1.0, 1.44), T(.62, 1.02, 1.86), T(-.62, 1.02, 1.86), WOOD, both=True); continue
        for j in range(4 if not far else 2):
            for q in range(3 if not far else 2): u = -.42 + q * (.42 if not far else .84); y = .5 + j * (.44 if not far else .9); w, h = (.18, .19) if not far else (.36, .4); m.quad(T(u - w, y, 1.47), T(u + w, y, 1.47), T(u + w, y + h * 2, 1.47), T(u - w, y + h * 2, 1.47), ('#f2ead8', '#d8432f', '#3f78b0', '#e9b33a', '#f2ead8', '#5a8a5a', '#c95a8a')[(i * 3 + j * 2 + q) % 7], .10, both=True)
    m.lathe(0, 2.6, 0, [(2.15, -.18), (2.2, 0), (1.5, .45), (.9, .62), (.55, 1.05), (.2, 1.25), (.05, 1.7)], 8, '#1f4031'); m.lathe(0, 2.44, 0, [(2.16, 0), (2.21, .08)], 8, GILT, .15); m.lathe(0, 2.42, 0, [(2.1, 0), (.2, .01)], 8, '#f0cf98', .45); return m
def books(m, x0, x1, y, z, far, lean=0):
    x = x0; C = ('#7a2f2a', '#2f4f6a', '#c9a24a', '#3f5f44', '#e6dcc4', '#8a5a3a', '#5a3a5a', '#b8693a', '#d9d0b8')
    while x < x1: w = m.R.uniform(.035, .075) if not far else .22; h = m.R.uniform(.2, .3); m.box(x + w / 2, y, z, w * .92, h, .2, C[int(m.R.integers(9))]); x += w
def libros(far, cat):      # a hut of pale painted boards, its flap up, books in rows and heaps
    m = M(4); C = '#b9c4b4' if not cat else '#c9b48e'; m.box(0, 0, .55, 3.0, 2.35, 1.5, C); m.box(0, 2.35, .45, 3.3, .1, 2.0, '#6f7a70'); face(m, -1.35, 1.35, .95, 2.15, -.21, '#ffe9c0', .62); m.quad((1.5, 2.3, -.2), (-1.5, 2.3, -.2), (-1.5, 2.55, -1.5), (1.5, 2.55, -1.5), tint(C, .9), both=True); [m.rod((q * 1.4, 1.5, -.2), (q * 1.4, 2.52, -1.4), .02, .02, 3, IRON) for q in (-1, 1)]
    m.box(0, .72, -.75, 3.1, .06, 1.15, WOOD); [m.box(q * 1.4, 0, -1.2, .08, .72, .08, WOOD) for q in (-1, 1)]; [books(m, -1.45, 1.45, .78, z, far) for z in ((-.42, -.7, -.98, -1.22) if not far else (-.6, -1.1))]; [books(m, -1.3, 1.3, y, -.3, far) for y in (1.05, 1.42, 1.79)] if not far else None
    m.box(0, .3, -1.36, 2.6, .34, .04, '#5a6a5a'); write(m, 'LIBROS', 0, .38, -1.39, .2, '#f2e6c4', .2, 1.6)
    if cat: c = '#c98a4a'; m.lathe(.75, .98, -.95, [(.02, 0), (.13, .08), (.15, .25), (.1, .42), (.02, .46)], 7 if not far else 5, c, axis=(1, .05, .1)); m.ball(1.22, 1.13, -1.0, .1, c, 7 if not far else 4); [m.lathe(1.22 + q * .05, 1.2, -1.0, [(.035, 0), (.001, .07)], 4, c) for q in (-1, 1)]; m.rod((.76, 1.02, -.95), (.62, .86, -1.36), .03, .015, 4, c)
    return m
thing('md_libros', 200, .8, [7, WARM, .75, 1.9])(lambda far: libros(far, 0)); thing('md_librosb', 200, .8, [7, WARM, .75, 1.9])(lambda far: libros(far, 1))
@thing('md_pabellon', 420, .8, [20, '#ffdca0', 1.1, 3])
def pabellon(far):      # a café in the garden: iron ribs, tall panes, a band of coloured glass, a fish-scale roof with a lantern
    m = M(5); W, D, H = 13.0, 6.4, 3.9; m.box(0, 0, 0, W, .55, D, '#a9512f'); m.box(0, .55, 0, W + .16, .12, D + .16, PALE); n, k = (9, 4) if not far else (5, 2); F = '#24463a'
    for q in (-1, 1):
        for i in range(n): x0, x1 = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n; m.quad((x0, .67, q * D / 2), (x1, .67, q * D / 2), (x1, H - .8, q * D / 2), (x0, H - .8, q * D / 2), ('#eec07c', '#e8b46c', '#f0c98a')[i % 3], .36, .4, both=True); m.quad((x0, H - .8, q * D / 2), (x1, H - .8, q * D / 2), (x1, H, q * D / 2), (x0, H, q * D / 2), ('#d8623a', '#3f8a7a', '#e9b33a')[i % 3], .4, both=True); m.box(x0, .6, q * D / 2, .13, H - .5, .16, F); far or (m.box((x0 + x1) / 2, .67, q * (D / 2 + .02), .05, H - 1.45, .06, F), m.box((x0 + x1) / 2, 1.5, q * (D / 2 + .02), x1 - x0, .05, .06, F), m.box((x0 + x1) / 2, H - .82, q * (D / 2 + .02), x1 - x0, .08, .08, F), m.box((x0 + x1) / 2 + .3 * (i % 3 - 1), .67, q * (D / 2 + .03), .34, .75, .02, '#8a5a36', glow=.12))
        for i in range(k): z0, z1 = -D / 2 + D * i / k, -D / 2 + D * (i + 1) / k; m.quad((q * W / 2, .67, z0), (q * W / 2, .67, z1), (q * W / 2, H, z1), (q * W / 2, H, z0), '#eec07c', .42, .4, both=True); m.box(q * W / 2, .6, z0, .16, H - .5, .13, F)
    m.box(0, H, 0, W + .5, .22, D + .5, F); m.box(0, H + .02, 0, W + .62, .08, D + .62, GILT, glow=.1); T = [(W + .5, D + .5, H + .22), (W - 1.6, D - 1.8, H + 1.5), (W - 3.4, 1.9, H + 2.1), (W - 3.4, 1.9, H + 2.8), (W - 5.2, .3, H + 3.4)]
    for j, ((a, b, y), (c, d, z)) in enumerate(zip(T, T[1:])):
        p = [(-a / 2, y, -b / 2), (a / 2, y, -b / 2), (a / 2, y, b / 2), (-a / 2, y, b / 2)]; q = [(-c / 2, z, -d / 2), (c / 2, z, -d / 2), (c / 2, z, d / 2), (-c / 2, z, d / 2)]; [m.quad(p[(i + 1) % 4], p[i], q[i], q[(i + 1) % 4], ('#5d6f6a', '#6a7c76', '#ffe0a4', '#5d6f6a')[j], .7 if j == 2 else 0, both=True) for i in range(4)]
    m.box(0, 0, -D / 2 - .1, 2.2, 3.3, .3, F); face(m, -.9, .9, .1, 3.0, -D / 2 - .27, '#f6d090', .6); m.box(0, 3.15, -D / 2 - .3, 3.4, .62, .12, '#7a1f24', glow=.2); write(m, 'CAFÉ DEL PASEO', 0, 3.27, -D / 2 - .38, .36, '#ffe9b0', .95, 3.1)
    [pot(m, q * 1.6, -D / 2 - .7, .34, .5, far) or leaves(m, q * 1.6, .5, -D / 2 - .7, .5, GREEN, far, 6, 1.5) for q in (-1, 1)]; return m
@thing('md_flores', 200, .8, [9, '#ffe6b8', .8, 2.3])
def flores(far):      # a flower stall, buckets on steps
    m = M(6); m.box(0, 0, .8, 3.2, 2.4, 1.0, '#3f6a4e'); face(m, -1.4, 1.4, .8, 2.1, .28, '#fff0c8', .7); m.quad((1.8, 2.05, -1.0), (-1.8, 2.05, -1.0), (-1.8, 2.55, .3), (1.8, 2.55, .3), '#efe9da', both=True); m.box(0, 2.42, .27, 2.0, .36, .05, WHITE); write(m, 'FLORES', 0, 2.49, .23, .24, '#a3282c', .3, 1.7); F = [['#c8283c', '#e8506a'], ['#f4c430', '#ffe07a'], ['#f3efe6', '#e6dce6'], ['#8a5ac0', '#c0a0e0'], ['#e86a2a', '#ffb05a']]
    for j in range(3):
        m.box(0, 0, -.05 - j * .42, 3.1, .62 - j * .24, .42, WOOD)
        for i in range(8 if not far else 4): x = -1.38 + i * (.395 if not far else .92); y = .62 - j * .24; m.lathe(x, y, -.05 - j * .42, [(.10, 0), (.14, .28)], 7 if not far else 4, '#6f7a7c'); leaves(m, x, y + .2, -.05 - j * .42, .19, '#4f7a3a', far, 2); blooms(m, x, y + .44, -.05 - j * .42, .17, F[(i + j * 2) % 5], 9 if not far else 4, far=0)
    return m
@thing('md_churros', 200, .8, [10, '#ffd49a', .9, 2.2])
def churros(far):      # churros and chocolate from a striped van
    m = M(7); m.box(0, .35, 0, 3.6, 2.2, 1.9, '#f1e6cc'); m.box(0, .35, 0, 3.64, .7, 1.94, '#b8342a'); face(m, -1.5, 1.5, 1.2, 2.2, -.97, '#ffeec4', .9); m.box(0, 1.12, -1.15, 3.2, .07, .5, WOOD); [wheel(m, q * 1.0, .32, z, .32, far) for q in (-1, 1) for z in (-.8, .8)]
    for i in range(10 if not far else 5): n = 10 if not far else 5; a, b = -1.9 + 3.8 * i / n, -1.9 + 3.8 * (i + 1) / n; c = '#b8342a' if i % 2 else '#f6efdf'; m.quad((b, 2.55, -.95), (a, 2.55, -.95), (a, 2.2, -1.9), (b, 2.2, -1.9), c, .1, both=True)
    m.box(0, 2.55, -.6, 2.6, .55, .1, '#5a2a1c', glow=.1); write(m, 'CHURROS', 0, 2.67, -.67, .32, '#ffdf9a', .95, 2.3); far or [m.rod((-1.2 + i * .16, 1.24, -1.2), (-1.05 + i * .16, 1.28, -1.0), .03, .03, 4, '#d9a04a') for i in range(12)]; [m.lathe(.95 + i * .2, 1.2, -1.15, [(.05, 0), (.07, .13)], 6, WHITE) for i in range(3)]; person(m, .5, .1, 0, '#f3f0e8', '#3a3a40', far, 0, y=.45); return m
@thing('md_castanas', 200, .6, [9, '#ffa858', .8, 1.6])
def castanas(far):      # chestnuts over the coals, the first of the autumn
    m = M(8); m.lathe(0, 0, 0, [(.5, .3), (.55, .4), (.55, .95), (.5, 1.0)], 12 if not far else 6, '#3a3a3a'); m.lathe(0, .98, 0, [(.48, 0), (.1, .03)], 12 if not far else 6, '#ff8a3a', .9); [m.rod((math.cos(a) * .42, 0, math.sin(a) * .42), (math.cos(a) * .42, .35, math.sin(a) * .42), .04, .04, 4, IRON) for a in (.5, 2.6, 4.7)]; far or [m.ball(math.cos(i * 2.4) * .06 * i ** .5 * 2.0, 1.03, math.sin(i * 2.4) * .06 * i ** .5 * 2.0, .05, '#5a3420', 5) for i in range(14)]
    parasol(m, .2, .5, '#8f3a30', '#efe6d2', far, 1.4, 2.3); m.box(0, .5, -.58, .95, .3, .03, '#5f2420'); write(m, 'CASTAÑAS', 0, .57, -.61, .15, YEL, .4, .85); person(m, .1, .75, 0, '#4a4a55', '#2a2a30', far, 1, shawl='#8a3a3a'); return m


# ---------------------------------------------------------------------------------------------------------------- people who stay
def person(m, x, z, yaw, top_, low, far, skirt=0, sit=0, y=0, hair='#3a2a22', shawl=None, hat=None):
    n = len(m.V); s = 9 if not far else 5; h = .46 if sit else .84
    if skirt: m.lathe(0, 0 if not sit else .1, 0, [(.24, 0), (.2, .4), (.15, h)], s, low)
    else: [m.rod((q * .09, 0 if not sit else .44, -.42 if sit else 0), (q * .085, h, 0), .06, .085, 5, low) for q in (-1, 1)]; sit and [m.rod((q * .09, 0, -.42), (q * .09, .45, -.42), .05, .06, 5, low) for q in (-1, 1)]; [m.box(q * .09, 0, (-.47 if sit else -.05), .1, .08, .26, '#2a2420') for q in (-1, 1)]
    m.lathe(0, h - .04, 0, [(.14, 0), (.17, .22), (.19, .46), (.12, .58), (.05, .62)], s, top_); shawl and m.lathe(0, h + .2, 0, [(.25, 0), (.22, .2), (.08, .4)], s, shawl); m.lathe(0, h + .56, 0, [(.05, 0), (.05, .08)], 5, SKIN); m.ball(0, h + .75, 0, .115, SKIN, s, sy=1.15); m.lathe(0, h + .74, .015, [(.125, 0), (.12, .08), (.06, .15), (.001, .16)], s, hair)
    if hat: m.lathe(0, h + .83, 0, [(.2, 0), (.2, .02), (.12, .03), (.11, .13), (.001, .14)], s, hat)
    a = math.radians(yaw); c, d = math.cos(a), math.sin(a)
    for i in range(n, len(m.V)): u, v, w = m.V[i]; m.V[i] = np.array([u * c + w * d + x, v + y, w * c - u * d + z]); u, v, w = m.N[i]; m.N[i] = np.array([u * c + w * d, v, w * c - u * d])
def arm(m, *p, col): [m.rod(a, b, .045, .038, 5, col) for a, b in zip(p, p[1:])]; m.ball(*p[-1], .05, SKIN, 5)
@thing('md_organillero', 190, .6, [6, WARM, .5, 1.6])
def organillero(far):      # a barrel organ on its cart, the man in his flat cap and waistcoat turning the handle
    m = M(9); m.box(0, .5, 0, 1.3, .85, .7, '#8a3a2c'); m.box(0, 1.35, 0, 1.4, .07, .8, GILT); face(m, -.55, .55, .62, 1.24, -.36, '#f0d9a0', .25); far or [m.box(-.45 + i * .1, .68, -.38, .05, .2 + .3 * abs(math.sin(i * .7)), .03, GILT) for i in range(10)]; [wheel(m, q * .7, .34, 0, .34, far) for q in (-1, 1)]; m.rod((.65, .95, .1), (.9, .95, .1), .02, .02, 4, IRON); person(m, 1.15, .35, 30, '#5a5a62', '#33333a', far, hat='#4a4a50'); arm(m, (1.0, 1.32, .25), (.95, 1.1, .05), (.9, .98, .1), col='#f0ece0'); parasol(m, -.3, .3, '#f4c430', '#a3282c', far, 1.15, 2.3); return m
@thing('md_guitarra', 180, .6, [5, WARM, .5, 1.6])
def guitarra(far):      # a guitarist on a kitchen chair, his case open before him
    m = M(10); m.box(0, .42, .05, .42, .05, .42, WOOD); m.box(0, .47, .25, .42, .5, .05, WOOD); [m.box(p * .18, 0, .05 + q * .18, .04, .42, .04, WOOD) for p in (-1, 1) for q in (-1, 1)]; person(m, 0, .05, 0, '#1f2226', '#26282c', far, sit=1, hat='#1a1a1c')
    c = '#b8692f'; m.lathe(.12, .78, -.24, [(.17, 0), (.17, .09)], 12 if not far else 6, c, axis=(0, .1, -1)); m.lathe(-.1, .86, -.24, [(.125, 0), (.125, .09)], 12 if not far else 6, c, axis=(0, .1, -1)); m.lathe(.02, .81, -.335, [(.05, 0), (.001, .002)], 8, '#2a1a10', axis=(0, .1, -1)); m.rod((-.2, .9, -.29), (-.68, 1.12, -.27), .028, .024, 4, '#3a2418'); arm(m, (-.17, 1.0, 0), (-.4, .86, -.12), (-.52, 1.02, -.28), col='#1f2226'); arm(m, (.17, 1.0, 0), (.34, .84, -.1), (.08, .84, -.36), col='#1f2226')
    m.box(.1, 0, -1.0, 1.05, .1, .4, '#2a2420'); m.box(.1, .1, -1.0, .95, .01, .32, '#a3282c'); far or [m.lathe(-.2 + .13 * i, .112, -1.0 + .06 * (i % 3 - 1), [(.022, 0), (.001, .004)], 6, GILT) for i in range(6)]; return m
@thing('md_gorriones', 170, .6)
def gorriones(far):      # an old man on a bench, crumbs, a dozen sparrows, one on his hand
    m = M(11); bench(m, far); person(m, -.35, .02, 0, '#7a6a52', '#4a4a4a', far, sit=1, hair='#d9d6cf', hat='#6a5a44'); arm(m, (-.17, 1.0, 0), (.02, .82, -.25), (.14, .92, -.5), col='#7a6a52'); bird(m, .14, 1.02, -.5, 200, far); R = m.R
    for i in range(14 if not far else 7): bird(m, R.uniform(-1.6, 1.8), 0 if i % 5 else R.uniform(.35, .9), R.uniform(-2.2, -.8), R.uniform(0, 360), far, up=i % 5 == 0)
    return m
def bird(m, x, y, z, yaw, far, up=False):
    a = math.radians(yaw); c, d = math.cos(a), math.sin(a); k = 1.6; q = lambda u, v, w: (x + (u * c - w * d) * k, y + v * k, z + (u * d + w * c) * k); m.rod(q(-.05, .05, 0), q(.045, .075, 0), .03 * k, .034 * k, 5, '#8a6a4a'); m.ball(*q(.07, .1, 0), .028 * k, '#6a4a34', 5); m.rod(q(-.05, .055, 0), q(-.12, .06, 0), .016 * k, .008 * k, 3, '#5a4030')
    if up: [m.quad(q(-.03, .08, s * .02), q(.03, .08, s * .02), q(.02, .14, s * .13), q(-.04, .14, s * .12), '#7a5a40', both=True) for s in (-1, 1)]
@thing('md_pintor', 170, .6, [5, WARM, .5, 1.6])
def pintor(far):      # a painter, the fountain half done on her easel
    m = M(12); [m.rod((q * .35, 0, -.5 + (.5 if q == 0 else 0)), (0, 1.75, -.2), .022, .02, 4, WOOD) for q in (-1, 0, 1)]; m.quad((-.45, .8, -.42), (.45, .8, -.42), (.45, 1.5, -.3), (-.45, 1.5, -.3), '#e9c890', .1, both=True); m.quad((-.42, .82, -.40), (.42, .82, -.40), (.42, 1.1, -.35), (-.42, 1.1, -.35), '#4f7f8a', .1, both=True); m.quad((-.15, 1.0, -.39), (.15, 1.0, -.39), (.05, 1.4, -.31), (-.05, 1.4, -.31), WHITE, .2, both=True); person(m, .1, .45, 180 - 180, '#3f6a8a', '#d9cdb4', far, skirt=1, hat='#c9b48e'); arm(m, (.25, 1.4, .4), (.36, 1.2, .15), (.22, 1.2, -.22), col='#3f6a8a'); return m
@thing('md_cuadros', 170, .7, [6, WARM, .6, 2.0])
def cuadros(far):      # the Sunday painters' wall: canvases on a rail, 5 m of them
    m = M(13); [m.rod((x, 0, .3), (x, 2.1, 0), .03, .03, 4, WOOD) for x in (-2.4, 0, 2.4)]; [m.rod((-2.5, y, .12), (2.5, y, .12), .02, .02, 4, WOOD) for y in (.6, 1.95)]; P_ = [('#e9b86a', '#a3483a', '#5a6f8a'), ('#6fa0b8', '#e9dcc0', '#3f6a4a'), ('#d8623a', '#f2d9a0', '#4a3a5a'), ('#3f5f7a', '#c9d0c0', '#e0a04a'), ('#b8c890', '#5a7a3a', '#f0e6cc'), ('#7a3a4a', '#e6a890', '#f4e0b0')]; x = -2.35; i = 0
    while x < 2.2:
        w = (.75, 1.05, .6, .9)[i % 4]; h = (1.1, .8, .8, 1.15)[i % 4]; y = .7 + (1.2 - h) * .4; a, b, c = P_[(i * 5) % 6]; z = .06; m.box(x + w / 2, y, z, w, h, .05, '#5a4230'); face(m, x + .05, x + w - .05, y + .05, y + h - .05, z - .03, a, .16); face(m, x + .05, x + w - .05, y + .05, y + h * .42, z - .035, b, .16); far or m.lathe(x + w * .62, y + h * .62, z - .04, [(h * .16, 0), (.001, .002)], 10, c, .2, axis=(0, 0, -1)); x += w + .12; i += 1
    return m
@thing('md_carrusel', 420, .9, [18, '#ffd49a', 1.1, 3.4])
def carrusel(far):      # a merry-go-round: mirrors, bulbs, horses on brass poles, a striped top
    m = M(14); s = 24 if not far else 12; m.lathe(0, 0, 0, [(4.6, 0), (4.6, .35), (4.4, .38), (.5, .4)], s, '#b8342a'); m.lathe(0, .38, 0, [(4.4, 0), (1.2, .01)], s, '#c9a070'); m.lathe(0, .4, 0, [(1.2, 0), (1.2, 3.4)], 8, '#ffe6b4', .7)
    for i in range(s): a, b = i / s * 6.2832, (i + 1) / s * 6.2832; p = lambda t, r, y: (math.cos(t) * r, y, math.sin(t) * r); c = '#b8342a' if i % 2 else '#f6ecd4'; m.quad(p(b, 4.8, 3.8), p(a, 4.8, 3.8), p(a, .5, 5.6), p(b, .5, 5.6), c, .12, both=True); m.quad(p(b, 4.85, 3.25), p(a, 4.85, 3.25), p(a, 4.85, 3.85), p(b, 4.85, 3.85), '#f0d28a' if i % 2 else '#3f78a0', .45, both=True); m.ball(*p(a, 4.9, 3.22), .08, '#fff2cc', 4, 1); m.ball(*p(a, 4.9, 3.88), .08, '#fff2cc', 4, 1)
    m.lathe(0, 3.3, 0, [(4.7, 0), (1.2, .02)], s, '#ffe0a0', .55); m.lathe(0, 5.5, 0, [(.6, 0), (.5, .5), (.1, .9), (.03, 1.6)], 8, GILT, .3); C = ['#f3efe4', '#c98a4a', '#3a3a40', '#e6d2b0', '#a3483a', '#d9d4c8']
    for i in range(12 if not far else 8):
        a = i / (12 if not far else 8) * 6.2832; r = 3.6 if i % 2 else 2.5; y = .95 + .35 * math.sin(i * 2.1); x, z = math.cos(a) * r, math.sin(a) * r; u = (-math.sin(a), math.cos(a)); q = lambda f, h, o=0: (x + u[0] * f + math.cos(a) * o, y + h, z + u[1] * f + math.sin(a) * o); c = C[i % 6]; m.rod((x, .4, z), (x, 3.4, z), .03, .03, 4, GILT); m.rod(q(-.5, .3), q(.45, .32), .2, .19, 6 if not far else 4, c); m.rod(q(.4, .36), q(.72, .85), .14, .09, 5, c); m.rod(q(.68, .86), q(.95, .7), .1, .06, 5, c); [m.rod(q(f, .2, o), q(f + g, -.35, o), .055, .035, 4, c) for f, g in ((-.4, -.15), (.4, .22)) for o in (-.09, .09)]; m.rod(q(-.55, .35), q(-.8, -.05), .05, .02, 4, '#3a2a20'); m.rod(q(-.12, .5), q(.12, .5), .13, .13, 5, ('#a3282c', '#2f5f8a', '#3f7a4a')[i % 3])
    return m


# ---------------------------------------------------------------------------------------------------------------- the garden
def bench(m, far): [m.box(q * .85, 0, .05, .16, .42, .5, STONE) for q in (-1, 1)]; [m.box(0, .42, -.18 + i * .15, 2.2, .05, .12, '#7a5236') for i in range(4)]; [m.box(0, .62 + i * .18, .34 + i * .04, 2.2, .12, .04, '#7a5236') for i in range(2)]; [m.rod((q * .85, .42, .3), (q * .85, .98, .42), .03, .03, 4, IRON) for q in (-1, 1)]
@thing('md_banco', 120, .7)
def banco(far): m = M(15); bench(m, far); return m
@thing('md_urna', 130, .7)
def urna(far):      # a stone vase on its foot, geraniums over the rim
    m = M(16); m.box(0, 0, 0, .8, .5, .8, STONE); m.lathe(0, .5, 0, [(.26, 0), (.18, .12), (.34, .4), (.5, .66), (.56, .7), (.5, .74), (.1, .7)], 10 if not far else 6, PALE); leaves(m, 0, 1.12, 0, .5, '#4f7a3a', far, 5, .7); blooms(m, 0, 1.42, 0, .5, ['#d8323a', '#f06a5a', '#f3c0c0'], 24, far); return m
def hedge(m, x0, x1, z, far, h=.75, w=.55, col=GREEN):
    m.box((x0 + x1) / 2, 0, z, x1 - x0, h, w, tint(col, .72)); R = m.R; n = int((x1 - x0) * (26 if not far else 5))
    for i in range(n):
        x = R.uniform(x0, x1); f = i % 3; y = h if f == 0 else R.uniform(.08, h); zz = z + (R.uniform(-w / 2, w / 2) if f == 0 else (-w / 2 if f == 1 else w / 2)); d = (0, 1, 0) if f == 0 else (0, .25, -1 if f == 1 else 1); s = R.uniform(.06, .12) * (1 if not far else 2.2); c = rgb(tint(col, R.uniform(.75, 1.3)))
        if f == 0: m.add([(x - s, y + .02, zz - s), (x + s, y + .05, zz - s), (x + s, y + .02, zz + s), (x - s, y + .05, zz + s)], [d] * 4, c, [0, 2, 1, 0, 3, 2, 0, 1, 2, 0, 2, 3])
        else: o = .03 * d[2]; m.add([(x - s, y - s, zz + o), (x + s, y - s, zz + o), (x + s, y + s, zz + o * 2), (x - s, y + s, zz + o * 2)], [d] * 4, c, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
@thing('md_seto', 230, .6)
def seto(far): m = M(17); m.box(0, 0, 0, 4.04, .12, .8, STONE); hedge(m, -2.02, 2.02, 0, far); return m
def parterre(far, cols, seed):      # 8 m by 3: box hedge round, two colours in bands, a clipped cone at each end
    m = M(seed); m.box(0, 0, 0, 8.2, .16, 3.3, STONE); m.box(0, .16, 0, 7.4, .06, 2.5, '#5a4634'); [hedge(m, -4.0, 4.0, z, far, .5, .34) for z in (-1.4, 1.4)]; [m.box(x, .1, 0, .34, .42, 2.8, tint(GREEN, .75)) for x in (-3.9, 3.9)]; R = m.R; n = 190 if not far else 46
    for i in range(n): x, z = R.uniform(-3.5, 3.5), R.uniform(-1.15, 1.15); b = 0 if abs(z) < .42 + .25 * math.sin(x * 1.8) else 1; h = R.uniform(.26, .42) + (.12 if b == 0 else 0); s = R.uniform(.09, .15) * (1 if not far else 1.9); m.add([(x - s, h, z), (x, h + .03, z - s), (x + s, h, z), (x, h + .03, z + s)], [(0, 1, .1)] * 4, rgb(tint(cols[b][i % 2], R.uniform(.85, 1.15))), [0, 2, 1, 0, 3, 2, 0, 1, 2, 0, 2, 3]); i % 2 or m.add([(x - s, h - .06, z - s), (x + s, h - .09, z - s), (x + s, h - .06, z + s), (x - s, h - .09, z + s)], [(0, 1, 0)] * 4, rgb(tint('#4f7a34', R.uniform(.8, 1.2))), [0, 2, 1, 0, 3, 2, 0, 1, 2, 0, 2, 3])
    for x in (-3.2, 3.2): m.lathe(x, .2, 0, [(.5, 0), (.46, .3), (.3, 1.0), (.03, 1.75)], 9 if not far else 6, '#37602e')
    return m
thing('md_parterre', 260, .5)(lambda far: parterre(far, (['#d8323a', '#e8553a'], ['#f4c430', '#ffdf6a']), 18)); thing('md_parterreb', 260, .5)(lambda far: parterre(far, (['#7a5ac8', '#9a7ad8'], ['#f6f2ea', '#efe6f2']), 19))
@thing('md_olivo', 200, 0)
def olivo(far):      # a ring of granite with lavender in it (the tree itself: treeRows)
    m = M(20); s = 16 if not far else 8; m.lathe(0, 0, 0, [(2.0, 0), (2.0, .45), (1.6, .45), (1.6, .3)], s, STONE); m.lathe(0, .3, 0, [(1.6, 0), (.1, .06)], s, '#6a5642'); R = m.R
    for i in range(90 if not far else 26): a, r = R.uniform(0, 6.28), R.uniform(.5, 1.5); x, z = math.cos(a) * r, math.sin(a) * r; h = R.uniform(.3, .5); w = .05 if not far else .1; m.add([(x - w, .32, z), (x + w, .32, z), (x + w * .8, .32 + h, z + .05), (x - w * .8, .32 + h, z + .05)], [(0, .6, .6)] * 4, np.array([rgb('#7f8f6a')] * 2 + [rgb('#8a6ac0')] * 2), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
@thing('md_conos', 170, .6)
def conos(far): m = M(21); [(m.box(x, 0, 0, .8, .7, .8, '#4a5a50'), m.lathe(x, .7, 0, [(.36, 0), (.42, .25), (.28, 1.1), (.03, 2.1)], 10 if not far else 6, '#37602e')) for x in (-.9, .9)]; return m
@thing('md_verja', 260, 0)
def verja(far):      # iron spears on a granite foot, 4 m
    m = M(22); m.box(0, -.6, 0, 4.02, 1.35, .46, STONE); m.box(0, .75, 0, 4.02, .14, .58, PALE); [m.box(0, y, 0, 4.0, .05, .05, IRON) for y in (1.05, 2.65)]; n = 22 if not far else 7
    for i in range(n): x = -2 + 4 * (i + .5) / n; m.box(x, .89, 0, .035 if not far else .07, 2.0, .035, IRON); far or m.lathe(x, 2.89, 0, [(.045, 0), (.001, .2)], 4, GILT)
    return m
@thing('md_pilar', 300, 0)
def pilar(far): m = M(23); m.box(0, -.6, 0, .95, 4.0, .95, STONE); m.box(0, 3.4, 0, 1.2, .25, 1.2, PALE); m.lathe(0, 3.65, 0, [(.4, 0), (.2, .2), (.42, .6), (.3, .95), (.02, 1.2)], 9 if not far else 6, PALE); return m
@thing('md_puerta', 520, 0, [16, '#ffd9a0', .9, 4])
def puerta(far):      # the garden's gate: a stone arch between two lower ones, columns, a gable, palms of iron in the leaves
    m = M(24); [m.box(q * x, -.6, 0, w, h, 2.0, PALE) for q in (-1, 1) for x, w, h in ((2.9, 1.6, 8.0), (7.0, 1.4, 5.8))]; m.box(0, 6.6, 0, 7.4, 1.4, 2.0, PALE); [m.box(q * 5.0, 4.4, 0, 2.7, .9, 1.8, PALE) for q in (-1, 1)]; m.box(0, 8.0, 0, 8.4, .4, 2.5, STONE)
    for z, q in ((-1.25, -1), (1.25, 1)): m.add([(-4.2, 8.4, z), (4.2, 8.4, z), (0, 10.3, z)], [(0, 0, q)] * 3, rgb(PALE), [0, 1, 2, 0, 2, 1], .25)
    [m.quad((q * 4.3, 8.4, -1.35), (0, 10.4, -1.35), (0, 10.4, 1.35), (q * 4.3, 8.4, 1.35), STONE, both=True) for q in (-1, 1)]; [m.lathe(q * x, 0, -1.25, [(.42, 0), (.36, .3), (.3, 5.9), (.44, 6.3), (.44, 6.6)], 10 if not far else 6, WHITE, .2) for q in (-1, 1) for x in (2.4, 3.5)]
    for x0, x1, h in ((-2.1, 2.1, 5.4), (-6.3, -3.7, 3.7), (3.7, 6.3, 3.7)): n = int((x1 - x0) / (.28 if not far else .8)); [m.box(x0 + (x1 - x0) * (i + .5) / n, 0, 0, .05 if not far else .1, h, .05, IRON) for i in range(n)]; [m.box((x0 + x1) / 2, y, 0, x1 - x0, .08, .07, IRON) for y in (.4, h * .55, h - .1)]
    m.box(0, 7.0, -1.05, 5.4, .62, .05, '#c9b48e'); write(m, 'JARDÍN DE PLANTAS', 0, 7.13, -1.09, .36, '#4a3a26', .1, 5.0)
    for i in range(len(m.V)): m.K[i] = (max(m.K[i][0], 70), *m.K[i][1:]) if m.C[i][0] > 150 else m.K[i]
    return m


# ---------------------------------------------------------------------------------------------------------------- the street
for k, (a, b, c) in enumerate((('#a3282c', '#a3282c', '#c9a06a'), ('#f1ecdf', '#f1ecdf', '#3f6a4e'), ('#24503c', '#efe6d0', '#8a5a36'))):
    def terraza(far, a=a, b=b, c=c, k=k):
        m = M(30 + k); table(m, -1.3, 0, far, c); parasol(m, -1.3, 0, a, b, far, 1.5, 2.4); table(m, 1.3, .2, far, c, 3); parasol(m, 1.3, .2, a, b, far, 1.5, 2.4); m.ball(-1.3, .86, 0, .06, '#ffd08a', 5, 1); m.ball(1.3, .86, .2, .06, '#ffd08a', 5, 1)
        if k != 1: person(m, -1.75, -.55, 215, ('#e6dcc8', '', '#3f6a8a')[k], '#3a3f4a', far, sit=1); person(m, -.72, .42, 40, ('#7a2f3a', '', '#f0ece0')[k], '#2a2f3a', far, skirt=1, sit=1, hair='#5a3a22')
        else: person(m, 1.85, -.3, 150, '#d9a04a', '#2f3a4a', far, sit=1); person(m, .7, .6, -30, '#f3f0e8', '#5a5a62', far, sit=1, hair='#1f1a18')
        return m
    thing(f'md_terraza{k}', 170, .7, [6, WARM, .6, 1.2])(terraza)
@thing('md_metro', 240, 0, [12, '#ffe9d0', .85, 3])
def metro(far):      # the way down to the trains: a stair between iron rails, two lanterns
    m = M(35); m.quad((-1.6, .03, -2.8), (-1.6, .03, 2.6), (1.6, .03, 2.6), (1.6, .03, -2.8), '#15181a'); [m.box(0, -.1, -2.6 + i * .42, 3.0, .16 - i * .012, .40, tint('#8f8a80', 1 - i * .075)) for i in range(11 if not far else 4)]
    for x in (-1.75, 1.75): m.box(x, 0, 0, .3, .5, 5.8, STONE); m.box(x, 1.2, 0, .07, .07, 5.6, IRON); far or [m.box(x, .5, z, .03, .7, .03, IRON) for z in np.arange(-2.7, 2.8, .24)]
    m.box(0, 0, 2.8, 3.8, .5, .3, STONE); m.box(0, 1.2, 2.8, 3.5, .07, .07, IRON); far or [m.box(x, .5, 2.8, .03, .7, .03, IRON) for x in np.arange(-1.7, 1.8, .24)]
    for x in (-1.75, 1.75): m.lathe(x, .5, -2.8, [(.16, 0), (.08, .3), (.06, 2.2), (.12, 2.3)], 7 if not far else 4, IRON); m.ball(x, 3.02, -2.8, .24, '#fff0d0', 8, 1)
    m.rod((-1.75, 2.75, -2.8), (1.75, 2.75, -2.8), .04, .04, 4, IRON); m.box(0, 2.3, -2.8, 1.9, .5, .1, RED, glow=.55); write(m, 'TRENES', 0, 2.4, -2.88, .28, WHITE, 1, 1.6); return m
def car(m, body, far, L=4.5, W=1.8, H=1.48):
    m.box(0, .32, 0, W, .5, L, body, gloss=.6); p = lambda z, y, x: (x, y, z); a, b, c, d = -.95, -.35, 1.05, 1.75; x0, x1 = W / 2 - .05, W / 2 - .24
    for q in (-1, 1): m.quad((q * x0, .82, a), (q * x0, .82, d), (q * x1, H, c), (q * x1, H, b), '#1f2a32', .02, .85, both=True)
    m.quad((-x0, .82, a), (x0, .82, a), (x1, H, b), (-x1, H, b), '#1f2a32', .02, .85, both=True); m.quad((x0, .82, d), (-x0, .82, d), (-x1, H, c), (x1, H, c), '#1f2a32', .02, .85, both=True); m.quad((-x1, H, b), (x1, H, b), (x1, H, c), (-x1, H, c), body, gloss=.5, both=True); [wheel(m, q * (W / 2 - .02), .32, z, .32, far) for q in (-1, 1) for z in (-1.4, 1.4)]; [m.box(q * .66, .58, -L / 2 - .01, .34, .14, .04, '#fff6e0', glow=.8) for q in (-1, 1)]; [m.box(q * .7, .62, L / 2 + .01, .28, .14, .04, '#ff3a2a', glow=.6) for q in (-1, 1)]; far or [m.box(q * (W / 2 + .003), .5, 0, .01, .03, 2.2, '#9a9a96') for q in (-1, 1)]
@thing('md_taxi', 230, .8, [5, '#fff0d8', .4, .7])
def taxi(far): m = M(36); car(m, '#f4f4f0', far); m.box(0, 1.5, .2, .5, .16, .2, '#4fd07a', glow=.9); [m.quad((q * .905, .34, -.2), (q * .905, .34, .1), (q * .905, .82, .5), (q * .905, .82, .2), '#c8202a', both=True) for q in (-1, 1)]; return m
@thing('md_bus', 330, .9, [8, '#fff0d0', .6, 2])
def bus(far):
    m = M(37); W, H, L = 2.5, 2.95, 11.8; B = '#2a62a8'; m.box(0, .38, 0, W, .92, L, B, gloss=.35); m.box(0, 1.30, 0, W - .04, 1.15, L - .06, '#f0d8a4', glow=.35, gloss=.5); m.box(0, 2.45, 0, W, .62, L, B, gloss=.3); m.box(0, 3.07, -1.4, 1.7, .26, 3.2, '#d8dad6'); m.box(0, 1.1, 0, W + .02, .14, L + .02, '#f0ece2'); [wheel(m, x, .48, z, .48, far) for x in (-W / 2 + .12, W / 2 - .12) for z in (-L * .33, L * .27)]
    face(m, -1.12, 1.12, 1.18, 2.42, -L / 2 - .02, '#2b3a44', 0, .8); face(m, -.8, .8, 2.52, 2.90, -L / 2 - .03, '#14181a'); write(m, '27 COLÓN', 0, 2.60, -L / 2 - .05, .22, '#ffc24a', .9, 1.4); [m.ball(x, .82, -L / 2 - .02, .12, '#fff6dc', 6, .8) for x in (-.95, .95)]; [m.box(x, .8, L / 2 + .02, .22, .2, .04, '#ff4a3a', glow=.7) for x in (-1, 1)]; far or [m.box(sx * (W / 2 + .005), 1.3, z, .02, 1.15, .09, B) for sx in (-1, 1) for z in np.linspace(-L / 2 + 1.4, L / 2 - 1.0, 7)]; return m
@thing('md_banderola', 240, 0)
def banderola(far):      # the race's banner, hung from a lamp post at 3 m: a sun over four winds
    m = M(38); m.rod((0, 3.55, 0), (1.05, 3.55, 0), .025, .025, 4, IRON); m.rod((0, 1.75, 0), (1.05, 1.75, 0), .025, .025, 4, IRON); [m.quad((.12, 1.78, z), (1.0, 1.78, z), (1.0, 3.52, z), (.12, 3.52, z), '#a3282c', .1, both=True) for z in (0,)]
    for z in (-.012, .012): m.quad((.12, 1.78, z), (1.0, 1.78, z), (1.0, 2.05, z), (.12, 2.05, z), YEL, .16, both=True); m.lathe(.56, 3.0, z, [(.26, 0), (.001, .001)], 12, YEL, .25, axis=(0, 0, 1 if z > 0 else -1)); [m.quad((.24, 2.2 + i * .14, z), (.88, 2.26 + i * .14, z), (.88, 2.31 + i * .14, z), (.24, 2.25 + i * .14, z), WHITE, .16, both=True) for i in range(3)]
    return m
@thing('md_fuente', 260, .5, [10, '#ffe2b0', .8, 1.2])
def fuente(far):      # one of the avenue's four small fountains: a round pool, a stem, two dolphins, a dish
    m = M(39); s = 24 if not far else 12; m.lathe(0, 0, 0, [(3.4, 0), (3.4, .7), (3.5, .78), (3.0, .78), (3.0, .5)], s, STONE); m.lathe(0, .52, 0, [(3.0, 0, '#4f9aa0'), (.6, .01, '#cfe6cc')], s, WHITE, .45, .8); m.lathe(0, .5, 0, [(.75, 0), (.5, .4), (.34, 1.4), (.6, 1.9), (1.35, 2.25), (1.4, 2.38), (1.1, 2.3), (.2, 2.25)], 14 if not far else 8, PALE, .22); [m.rod((q * .55, 1.0, .1), (q * .95, .75, -.2), .17, .1, 5, PALE) for q in (-1, 1)]; m.lathe(0, 2.3, 0, [(.2, 0), (.14, .5), (.24, .7), (.02, .95)], 7, PALE, .25); return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); K = {n: T['assets'][n] for n in TAKE}
    for n, f in EXTRA.items(): K[n] = two(f)
    d = {'format': T['format'], 'note': 'Madrid: tools/madrid/kit.py', 'sheet': T['sheet'], 'assets': K, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/madrid/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
