"""The old streets of Kyoto, with the depth of the Italian one: town.py's walls, openings and shade, a joiner's carpentry. [kyoto finish, 20 Dec 2026]
(owner: "add two more tasks at the end of your task list: Kyoto …, same rules apply")

    python3.11 tools/blender/town/town_asia.py [ky]
        ky  the old capital: townhouses behind fine lattices, plaster windows like insect cages, bamboo guards at the foot, shop curtains, reed blinds, white storehouses, garden walls   → models/town/town-ky.json

Paint: 1 the clay walls, 2 the shop curtains, 3 lanterns and cloths (scene "oldTown.trims": the pairs). Axes and everything else: town.py.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import BL, DARK, GLASS, GR, IR, IRON, O, PL, SL, STONE, TI, WD, Z, body, cables, glazing, house, pot, wall
SETS = {}
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_ = '#ffffff'; SUMI, SUGI, HAI, KAWARA, SHIRO = '#3a2a20', '#5e4230', '#6b6158', '#5d6266', '#d9d4c6'      # (charred and stained wood, cedar, greyed boards, roof tile, white plaster)


def roof(m, W, z, y0, y1, pitch=.42, col=KAWARA, rows=True, over=.12):
    """tiles falling to the street from y0 (the wall) to y1 (the eave): round ribs, a pale end to each, rafters under them"""
    P = lambda y: z + (y1 - y) * pitch; x0, x1 = -W / 2 - over * 0, W / 2 + over * 0; m.face([(x0, y1, P(y1)), (x1, y1, P(y1)), (x1, y0, P(y0)), (x0, y0, P(y0))], (0, pitch, 1), col, SL); m.face([(x0, y1, P(y1) - .07), (x1, y1, P(y1) - .07), (x1, y0, P(y0) - .07), (x0, y0, P(y0) - .07)], (0, -pitch, -1), SUGI, WD); m.box(x0, x1, y1 - .03, y1 + .01, P(y1) - .1, P(y1) + .02, SUMI, WD, skip='b')
    if m.l == 2 or not rows: return
    n = round(W / (.27 if m.l == 0 else .55))
    for i in range(n): x = x0 + (i + .5) * W / n; m.bar((x, y1 + .02, P(y1) + .02), (x, y0, P(y0) + .02), .045 if m.l == 0 else .06, '#6a7074', 5 if m.l == 0 else 3, mat=GR); m.l == 0 and m.ball((x, y1 + .03, P(y1) + .02), .055, '#7a8084', .9, 6, 3, mat=GR)
    if m.l == 0: k = round(W / .45); [m.box(x - .03, x + .03, y0, y1 - .04, P(y1) - .17, P(y1) - .09, SUGI, WD, skip='bt') for x in [x0 + (i + .5) * W / k for i in range(k)]]


def top(m, W, H, D, out=.95, pitch=.42):
    """the house's own roof: falling to the street and to the back, a heavy ridge between"""
    mid = -D * .42; roof(m, W, H, mid, out, pitch); zr = H + (out - mid) * pitch; m.face([(-W / 2, mid, zr), (W / 2, mid, zr), (W / 2, -D, zr - (D * .58) * pitch), (-W / 2, -D, zr - (D * .58) * pitch)], (0, -pitch, 1), KAWARA, SL); m.box(-W / 2 - .05, W / 2 + .05, mid - .17, mid + .17, zr - .1, zr + .3, '#54595d', GR, skip='u'); m.box(-W / 2 - .05, W / 2 + .05, mid - .22, mid + .22, zr + .3, zr + .4, '#6a7074', GR, skip='u')
    for x, s in ((-W / 2, -1), (W / 2, 1)): m.face([(x, 0, H - .02), (x, -D, H - .02), (x, -D, zr - (D * .58) * pitch), (x, mid, zr), (x, 0, H + out * pitch)], (s, 0, 0), W_, PL, 1); m.l < 2 and (m.ball((x + s * .04, mid, zr + .34), .2, '#54595d', 1.2, 7, 4, mat=GR), m.face([(x + s * .03, out, H - .06), (x + s * .03, out, H + .12), (x + s * .03, mid, zr + .06), (x + s * .03, mid, zr - .18)], (s, 0, 0), SUMI, WD))


def koshi(m, x0, x1, z0, z1, y=.12, step=.085, col=SUMI, lit=.4, base=.35):
    """a lattice of thin slats standing out of the wall, lamplight between them"""
    m.box(x0, x1, 0, y, z0, z0 + base, col, WD, skip='b'); m.face([(x0, .02, z0 + base), (x1, .02, z0 + base), (x1, .02, z1), (x0, .02, z1)], (0, 1, 0), GLASS, IR, 0, .5, lit); m.box(x0, x1, 0, y + .03, z1 - .09, z1, col, WD, skip='b')
    if m.l == 2: m.face([(x0, y, z0 + base), (x1, y, z0 + base), (x1, y, z1 - .09), (x0, y, z1 - .09)], (0, 1, 0), tuple(v * .8 for v in T.rgb(col)), WD); return
    n = max(3, round((x1 - x0) / (step if m.l == 0 else step * 2.4))); w = .017 if m.l == 0 else .04
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; m.box(x - w, x + w, y - .05, y, z0 + base, z1 - .09, col, WD, skip='btu')
    if m.l == 0: [m.box(x0, x1, y - .065, y - .045, z, z + .035, col, WD, skip='b') for z in (z0 + base + (z1 - z0 - base) * .36, z0 + base + (z1 - z0 - base) * .72)]


def mushiko(m, x0, x1, z0, z1):
    """a plaster window with thick rounded bars"""
    m.box(x0 - .09, x1 + .09, -.01, .05, z0 - .09, z1 + .09, W_, PL, skip='b', paint=1); m.face([(x0, .055, z0), (x1, .055, z0), (x1, .055, z1), (x0, .055, z1)], (0, 1, 0), DARK, IR)
    if m.l < 2: n = round((x1 - x0) / (.17 if m.l == 0 else .34)); [m.box(x - .045, x + .045, .05, .1, z0, z1, W_, PL, skip='btu', paint=1) for x in [x0 + (x1 - x0) * i / n for i in range(n + 1)]]


def noren(m, x0, x1, z, h=.75, y=.35, n=4, paint=2):
    """a shop's curtain in strips, its sign in white"""
    m.l < 2 and m.bar((x0 - .1, y, z), (x1 + .1, y, z), .02, SUGI, 5, mat=WD); w = (x1 - x0) / n
    for i in range(n if m.l < 2 else 1):
        a, b = (x0 + w * i + .015, x0 + w * (i + 1) - .015) if m.l < 2 else (x0, x1); q = .03 * ((i % 2) * 2 - 1); [m.face([(a, y + s * .004, z), (b, y + s * .004, z), (b, y + q + s * .004, z - h), (a, y + q + s * .004, z - h)], (0, s, 0), W_, IR, paint) for s in (1, -1)]
        if m.l == 0: c = (a + b) / 2; m.box(c - w * .2, c + w * .2, y + .012 + q * .4, y + .016 + q * .4, z - h * .62, z - h * .56, '#ece6d6', skip='b'); m.box(c - .03, c + .03, y + .012 + q * .4, y + .016 + q * .4, z - h * .74, z - h * .34, '#ece6d6', skip='b')


def inuyarai(m, x0, x1, h=.95, out=.5):
    """split bamboo bent over the wall's foot"""
    n = 1 if m.l == 2 else round((x1 - x0) / (.07 if m.l == 0 else .22)); w = (x1 - x0) / n; Q = [(out, 0), (out * .92, h * .42), (out * .6, h * .78), (.06, h)]
    for i in range(n):
        a, b = x0 + w * i, x0 + w * (i + 1); g = m.r.uniform(.82, 1.12); c = tuple(min(1, v * g) for v in T.rgb('#a8935e'))
        for (y, z), (y2, z2) in zip(Q, Q[1:]): m.face([(a, y, z), (b - .008, y, z), (b - .008, y2, z2), (a, y2, z2)], (0, 1, .5), c, WD)
    m.l < 2 and [m.box(x0, x1, y, y + .03, z, z + .035, '#6b5636', WD, skip='b') for y, z in ((out * .95, h * .3), (out * .62, h * .76))]


def chochin(m, x, y, z, r=.2, red=False):
    """a paper lantern"""
    m.ball((x, y, z), r, W_ if red else '#efe4c8', 1.45, 10 if m.l == 0 else 6, 6 if m.l == 0 else 4, glow=.35, paint=3 if red else 0); m.l < 2 and [m.bar((x, y, z + s * r * 1.38), (x, y, z + s * r * 1.52), r * .52, SUMI, 7, caps=True) for s in (-1, 1)]; m.l == 0 and m.bar((x, y, z + r * 1.5), (x, y, z + r * 2.6), .008, IRON, 3); m.lamps.append([round(x, 2), round(y, 2), round(z, 2)])


def sudare(m, x0, x1, z0, z1, y=.16):
    """a reed blind"""
    [m.face([(x0, y + s * .006, z0), (x1, y + s * .006, z0), (x1, y + s * .006, z1), (x0, y + s * .006, z1)], (0, s, 0), '#a89058', WD) for s in (1, -1)]; m.l == 0 and [m.box(x0, x1, y + .006, y + .014, z0 + (z1 - z0) * i / 9, z0 + (z1 - z0) * i / 9 + .02, '#8a7444', WD, skip='b') for i in range(10)]


def amado(m, o, lit=0):
    """an upper window: sliding screens behind a low rail"""
    m.face([(o.x0, -.1, o.z), (o.x1, -.1, o.z), (o.x1, -.1, o.z1), (o.x0, -.1, o.z1)], (0, 1, 0), '#ded4bc', IR, glow=.25 if lit else .0)
    if m.l == 2: return
    n = max(2, round(o.w / .85)); [m.box(x - .03, x + .03, -.1, -.05, o.z, o.z1, SUGI, WD, skip='btu') for x in [o.x0 + o.w * i / n for i in range(n + 1)]]; m.l == 0 and [m.box(o.x0, o.x1, -.1, -.075, z, z + .018, SUGI, WD, skip='b') for z in [o.z + o.h * i / 5 for i in range(1, 5)]]; m.box(o.x0 - .06, o.x1 + .06, -.02, .06, o.z - .08, o.z, SUMI, WD, skip='b'); m.box(o.x0 - .06, o.x1 + .06, -.02, .06, o.z1, o.z1 + .08, SUMI, WD, skip='b')
    k = round(o.w / .14) if m.l == 0 else 4; m.bar((o.x0, .12, o.z + .55), (o.x1, .12, o.z + .55), .022, SUMI, 4, mat=WD); [m.bar((o.x0 + o.w * i / k, .12, o.z), (o.x0 + o.w * i / k, .12, o.z + .55), .012, SUMI, 3, mat=WD) for i in range(k + 1)]


def frame(m, W, H, D, ops, zmid):
    """clay walls in a frame of posts and beams"""
    body(m, W, H, D, ops, W_, PL, 1); [m.box(x - .07, x + .07, 0, .06, 0, H, SUMI, WD, skip='bu') for x in ((-W / 2 + .07, W / 2 - .07) if m.l == 2 else (-W / 2 + .07, 0, W / 2 - .07) if W > 6 else (-W / 2 + .07, W / 2 - .07))]; m.box(-W / 2, W / 2, 0, .09, zmid - .1, zmid + .1, SUMI, WD, skip='b'); m.box(-W / 2, W / 2, 0, .07, H - .2, H, SUMI, WD, skip='b'); m.box(-W / 2, W / 2, 0, .1, -1.6, .14, STONE, GR, skip='bu')


# ============================================================================================== ky
@kit('ky', 5.6, 5.2, 2)
def machiya(m):
    """the townhouse: lattice, a low door, the bamboo guard, the plaster window above"""
    W, H, D = 5.6, 5.0, 11; d = O(1.75, .14, 1.3, 2.05, d=.35); frame(m, W, H, D, [d], 2.95); koshi(m, -2.6, .75, .5, 2.6); inuyarai(m, -2.6, .7); m.face([(d.x0, -.3, d.z), (d.x1, -.3, d.z), (d.x1, -.3, d.z1), (d.x0, -.3, d.z1)], (0, 1, 0), '#c9b890', IR, glow=.12); m.l < 2 and [m.box(x - .02, x + .02, -.3, -.26, d.z, d.z1, SUMI, WD, skip='btu') for x in [d.x0 + d.w * i / 8 for i in range(9)]]
    roof(m, W, 2.85, 0, 1.0, .34); noren(m, 1.15, 2.35, 2.2, .5); mushiko(m, -2.2, -.2, 3.75, 4.5); mushiko(m, .5, 2.2, 3.75, 4.5); top(m, W, H, D); chochin(m, 2.5, .55, 2.35, .15); pot(m, .95, .35, .16, .26, .5)


@kit('ky', 7.4, 6.0, 2, things=[['bici', -.4, .5]])
def omise(m):
    """a shop open to the street under its long curtain"""
    W, H, D = 7.4, 5.8, 11; g = O(-.6, .14, 4.8, 2.35, d=1.3); u = O(0, 3.9, 5.2, 1.35, d=.14); frame(m, W, H, D, [g, u], 3.15); y = -g.d; m.face([(g.x0, y, g.z), (g.x1, y, g.z), (g.x1, y, g.z1), (g.x0, y, g.z1)], (0, 1, 0), GLASS, IR, 0, 1, .95); m.face([(g.x0, y, g.z), (g.x1, y, g.z), (g.x1, 0, g.z), (g.x0, 0, g.z)], (0, 0, 1), '#8a6a48', WD)
    if m.l < 2: [m.box(x, x + 1.05, -.75, .35, .14, .62, SUGI, WD) for x in (-2.85, -1.6, .55)]; R = m.r; [m.box(x, x + .2, yy, yy + .24, .62, .62 + R.uniform(.08, .24), R.choice(('#b5482e', '#d9b04a', '#e6dcc8', '#4a6a4a', '#7a3a5a')), IR) for x0 in (-2.8, -1.55, .6) for x in [x0 + .25 * i for i in range(4)] for yy in (-.6, -.2, .06)]
    koshi(m, 2.1, 3.5, .5, 2.6); roof(m, W, 3.05, 0, 1.15, .34); noren(m, -2.95, 1.75, 2.62, .7, .25, 7); amado(m, u, 1); sudare(m, -2.5, -.9, 4.2, 5.2); top(m, W, H, D); [chochin(m, x, .85, 2.45, .2, True) for x in (-3.3, 2.0)]; m.box(-2.2, 1.0, .12, .2, 3.45, 3.85, SUGI, WD, skip='b') if m.l < 2 else None


@kit('ky', 6.6, 6.4, 2)
def ochaya(m):
    """a tea house: red clay, blinds along the upper gallery, round lanterns under the eave"""
    W, H, D = 6.6, 6.2, 11; d = O(-2.1, .14, 1.5, 2.15, d=.4); u = O(0, 3.6, 5.8, 1.75, d=.14); frame(m, W, H, D, [d, u], 3.05); m.face([(d.x0, -.34, d.z), (d.x1, -.34, d.z), (d.x1, -.34, d.z1), (d.x0, -.34, d.z1)], (0, 1, 0), '#d8c79a', IR, glow=.25); koshi(m, -1.15, 3.1, .5, 2.7, step=.07, col='#4a2c20', lit=.55); inuyarai(m, -1.1, 3.05); roof(m, W, 2.95, 0, 1.05, .34); noren(m, -2.8, -1.4, 2.28, .55, .3, 3)
    amado(m, u, 1); m.box(-3.2, 3.2, 0, .95, 3.42, 3.52, SUGI, WD, skip='b') if 0 else None; [sudare(m, x, x + 1.35, 4.05, 5.5, .2) for x in (-2.85, -1.4, .05, 1.5)]; top(m, W, H, D, 1.05); [chochin(m, x, .8, 2.45, .17) for x in (-2.95, -1.2, 1.0)]


@kit('ky', 5.0, 6.2, 2, rare=.4)
def kura(m):
    """a storehouse: white plaster, black boards at the foot, a thick shuttered window under a little roof"""
    W, H, D = 5.0, 6.0, 8; o = O(0, 3.9, .85, 1.0, d=.3); body(m, W, H, D, [o], SHIRO, PL, 0); m.box(-W / 2, W / 2, 0, .05, -1.6, 2.1, '#2f2b28', WD, skip='bu'); m.l == 0 and [m.box(x - .02, x + .02, .05, .075, 0, 2.1, '#453e38', WD, skip='bu') for x in [-W / 2 + .4 * i + .1 for i in range(13)]]; m.box(-W / 2, W / 2, 0, .12, 2.1, 2.24, SHIRO, PL, skip='b'); m.box(-.62, .62, 0, .1, 3.72, 5.08, SHIRO, PL, skip='b') if m.l < 2 else None
    m.face([(o.x0, .11, o.z), (o.x1, .11, o.z), (o.x1, .11, o.z1), (o.x0, .11, o.z1)], (0, 1, 0), DARK, IR); m.l < 2 and ([m.box(s * .46, s * .98, .1, .22, 3.88, 4.94, SHIRO, PL, skip='b') for s in (-1, 1)], m.face([(-.95, .5, 5.15), (.95, .5, 5.15), (.95, 0, 5.4), (-.95, 0, 5.4)], (0, .5, 1), KAWARA, SL)); top(m, W, H, D, .6, .5); m.l < 2 and [m.box(-W / 2, W / 2, 0, .1 + .07 * i, H - .42 + .14 * i, H - .28 + .14 * i, SHIRO, PL, skip='b') for i in range(3)]


@kit('ky', 7.6, 3.2, 1, rare=.35)
def hei(m):
    """a garden wall of clay under its own tiles, a roofed gate, a pine trained over it and a maple behind"""
    W, H, D = 7.6, 2.3, 7; g = O(-2.2, .1, 1.5, 2.1, d=.4); wall(m, -W / 2, W / 2, -1.6, H, 0, [g], W_, PL, 1); m.box(-W / 2, -3.0, 0, .04, -1.6, .75, SUGI, WD, skip='bu'); m.box(-1.4, W / 2, 0, .04, -1.6, .75, SUGI, WD, skip='bu'); m.face([(-W / 2, -.35, -1.6), (W / 2, -.35, -1.6), (W / 2, -.35, H), (-W / 2, -.35, H)], (0, -1, 0), W_, PL, 1)
    for s in (1, -1): m.face([(-1.3, -.17 + s * .5, H), (W / 2, -.17 + s * .5, H), (W / 2, -.17, H + .32), (-1.3, -.17, H + .32)], (0, s, 1.2), KAWARA, SL)
    m.box(-1.3, W / 2, -.27, -.07, H + .3, H + .42, '#54595d', GR); m.l == 0 and [m.bar((x, .36, H + .02), (x, -.17, H + .34), .045, '#6a7074', 5, mat=GR) for x in [-1.2 + .27 * i for i in range(19)]]
    [m.box(x - .1, x + .1, -.3, .1, 0, 2.55, SUMI, WD, skip='u') for x in (-3.05, -1.35)]; [m.face([(-3.6, -.1 + s * .95, 2.55), (-.8, -.1 + s * .95, 2.55), (-.8, -.1, 3.1), (-3.6, -.1, 3.1)], (0, s, 1.6), KAWARA, SL) or m.face([(-3.6, -.1 + s * .95, 2.49), (-.8, -.1 + s * .95, 2.49), (-.8, -.1, 3.04), (-3.6, -.1, 3.04)], (0, -s, -1.6), SUGI, WD) for s in (1, -1)]; m.box(-3.6, -.8, -.2, 0, 3.06, 3.24, '#54595d', GR); m.face([(g.x0, -.3, g.z), (g.x1, -.3, g.z), (g.x1, -.3, g.z1), (g.x0, -.3, g.z1)], (0, 1, 0), SUGI, WD)
    m.line([(1.4, -1.6, -.4), (1.2, -1.2, 2.0), (.6, -.6, 3.0), (-.2, .0, 3.4)], .13, '#5a4636', 6, mat=WD); P = [(-.3, .1, 3.5), (.5, -.5, 3.9), (1.3, -1.1, 4.4), (.9, -1.9, 4.9), (2.0, -1.4, 3.6)]
    for x, y, z in P: m.leaves(150, lambda R: (x + R.gauss(0, .5), y + R.gauss(0, .4), z + R.gauss(0, .09)), ('#3f5a34', '#35502e', '#4a683a', '#557242'), .15, (0, .2, 1), .8)
    R = random.Random(8); S = [(2.6 + R.gauss(0, .8), -3 + R.gauss(0, .8), 5.0 + R.gauss(0, .6)) for _ in range(9)]; m.line([(2.6, -3, -.4), (2.6, -3, 3.8)], .12, '#6b5646', 5, mat=WD); m.leaves(700, lambda R: (lambda c: (c[0] + R.gauss(0, .5), c[1] + R.gauss(0, .5), c[2] + R.gauss(0, .35)))(R.choice(S)), ('#8aa850', '#9ab85a', '#7a9a46', '#b0c468'), .17, (0, .4, 1))


@kit('ky', 8.2, 9.6, 3, rare=.2)
def kissa(m):
    """a building of the fifties: tiled front, metal windows, a coffee house below"""
    W, H, D = 8.2, 9.4, 11; G = [O(-1.6, .14, 4.2, 2.5, d=.35), O(2.6, .14, 1.3, 2.4, d=.4)]; F = [O(x, z, 2.1, 1.5, d=.18) for z in (4.1, 7.0) for x in (-2.6, 0, 2.6)]; body(m, W, H, D, G + F, '#a8998a', GR, 0); [glazing(m, o, 0, '#4a3a2c', 1, 3 if o.w > 2 else 1, .9, False) for o in G]
    for o in F: glazing(m, o, 0, '#8a8f90', 1, 2, .7 if m.r.random() < .3 else 0); m.l < 2 and m.box(o.x0 - .1, o.x1 + .1, 0, .1, o.z - .1, o.z, '#8f8578', GR, skip='b')
    [m.box(-W / 2, W / 2, 0, .14, z - .14, z + .06, '#c4b8a6', GR, skip='b') for z in (3.3, 6.4, 9.3)]; m.box(-W / 2, W / 2, -.1, .14, H, H + .7, '#a8998a', GR); m.face([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, -D, H), (-W / 2, -D, H)], (0, 0, 1), '#8f8f8a', GR); m.box(-3.6, .4, .06, .9, 2.85, 3.0, W_, IR, paint=2); m.l < 2 and (m.box(3.7, 3.85, .1, .75, 3.6, 5.6, '#e9e2d0', IR, glow=.18), m.box(3.695, 3.855, .2, .65, 3.75, 5.45, W_, IR, paint=2)); noren(m, 2.0, 3.2, 2.4, .5, .12, 2); cables(m, W, 3.45, -3.7, 3.5); pot(m, 1.2, .4); pot(m, 1.7, .35, .2)


NOTE = {'ky': 'The old streets of Kyoto'}
if __name__ == '__main__':
    for k in sys.argv[1:] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_asia.py')
