#!/usr/bin/env python3
"""[bealach treatment, 26 Dec 2026] What only this ride has, as one street kit (scene "roadKit".kits): the boats, creels and stone pier of a Highland shore, a black house's peat stack, summit cairns, the warning at the foot of the pass, a drover and his dog,
an otter, a viewpoint's stone seat. The dry-stone walls, signs and sheep are Britain's (tools/britain/kit.py). No real brands, no real signs copied.
  python3 tools/bealach/kit.py [-v]      → models/bealach/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import lump, person, hue
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
from britain import kit as B
EXTRA, REACH, FOOT = {}, {}, {}
RED, REDD, REDL, WOOD, WOODD, WHITE, BLACK, KELP, ROPE = '#80604f', '#5e463b', '#9b7a66', '#8d7a62', '#5d4c3b', '#efece4', '#22262a', '#5a4a26', '#b9a67c'


def thing(name, reach=140, foot=.5):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def hull(m, L, W, H, col, rim, inside, far, sheer=.22, keel=.10, stern=.62, deck=None):
    """a clinker boat's hull along z, its bow at −z, the keel at y 0: planks, a rail, the boards inside"""
    n, k = (14, 5) if not far else (7, 3); half = lambda t: W / 2 * (math.sin(math.pi * min(1, (t * .5 + .0) ** .62 if t < .5 else .5 + (t - .5) * (1 - stern / 2) * .62)) ** .8 if t > 0 else 0)
    w = lambda t: W / 2 * (1 - (1 - min(1, t / .42)) ** 2.2) * (1 - (1 - stern) * max(0, (t - .55) / .45) ** 2); top = lambda t: H * (1 + sheer * (abs(t - .55) / .5) ** 2); z = lambda t: -L / 2 + L * t; prof = lambda t, s: (w(t) * math.sin(s * math.pi / 2) ** .72, keel * (1 - t) + (top(t) - keel * (1 - t)) * (1 - math.cos(s * math.pi / 2)) ** .95)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for j in range(k):
            s, u = j / k, (j + 1) / k; (x0, y0), (x1, y1), (x2, y2), (x3, y3) = prof(a, s), prof(b, s), prof(b, u), prof(a, u); c = tint(col, .90 + .10 * (j % 2) + .03 * (i % 2))
            for sx in (-1, 1): m.quad((sx * x0, y0, z(a)), (sx * x1, y1, z(b)), (sx * x2, y2, z(b)), (sx * x3, y3, z(a)), c, both=True)
        for sx in (-1, 1): (x0, y0), (x1, y1) = prof(a, 1), prof(b, 1); m.quad((sx * x0, y0 + .05, z(a)), (sx * x1, y1 + .05, z(b)), (sx * max(0, x1 - .09), y1 + .05, z(b)), (sx * max(0, x0 - .09), y0 + .05, z(a)), rim, both=True); m.quad((sx * x0, y0 - .07, z(a)), (sx * x1, y1 - .07, z(b)), (sx * x1 * 1.01, y1 + .05, z(b)), (sx * x0 * 1.01, y0 + .05, z(a)), rim, both=True)
        f = .30 if deck is None else deck; (x0, _), (x1, _) = prof(a, .62 if deck is None else .93), prof(b, .62 if deck is None else .93); m.quad((-x0, H * f, z(a)), (-x1, H * f, z(b)), (x1, H * f, z(b)), (x0, H * f, z(a)), inside, both=True)
    x, y = prof(1, 1); m.quad((-x, y, z(1)), (x, y, z(1)), (x * .5, keel * .2, z(1)), (-x * .5, keel * .2, z(1)), col, both=True); return prof, z


def rowing(col, rim, seed):
    def f(far):
        m = M(seed); hull(m, 4.6, 1.75, .72, col, rim, '#a98d66', far); [m.box(0, .42, z, 1.45 - .18 * abs(z), .05, .26, '#9a7f5a') for z in (-.75, .35, 1.35)]
        if not far: [m.rod((sx * .42, .50, 1.3), (sx * .30, .56, -1.35), .025, .025, 5, '#c9b48a') for sx in (-1, 1)]; m.ball(.3, .40, 1.75, .16, '#d9682a', 8)
        return m
    return f
thing('be_boata', 420, 0)(rowing('#3f6f8e', WHITE, 1)); thing('be_boatb', 420, 0)(rowing('#8f3a2c', '#e6d9b8', 2)); thing('be_boatc', 420, 0)(rowing('#3f6a4c', WHITE, 3))


@thing('be_creelboat', 1500, 0)
def creelboat(far):      # a small fishing boat afloat: a white wheelhouse, creels on her deck, an orange buoy; y 0 is .55 under her waterline
    m = M(4); prof, z = hull(m, 9.2, 3.1, 1.75, '#274b73', WHITE, '#7d8a86', far, .34, .15, .80, deck=.66); m.box(0, 1.15, -1.1, 1.75, 1.95, 1.9, WHITE); m.box(0, 3.10, -1.1, 2.0, .12, 2.2, '#274b73')
    for x, z_, w, d in ((0, -2.07, 1.5, .02), (-.885, -1.1, .02, 1.45), (.885, -1.1, .02, 1.45)): m.box(x, 2.25, z_, w, .55, d, '#26343c', gloss=.6)
    m.rod((0, 3.2, -.7), (0, 5.6, -.5), .05, .03, 6, WHITE); m.rod((0, 1.3, 2.6), (0, 3.4, 2.4), .05, .04, 6, '#c9682a'); not far and m.rod((0, 5.5, -.5), (0, 1.9, -4.3), .012, .012, 3, BLACK)
    for i, (x, z_) in enumerate(((-.7, .7), (.1, .8), (.75, .7), (-.5, 1.5), (.4, 1.6))): m.box(x, 1.2, z_, .62, .38, .46, ('#4a6a5a', '#5a4a3a')[i % 2]); i < 3 and m.box(x, 1.6, z_, .6, .36, .44, '#6a5a40')
    m.ball(1.25, 1.95, 1.9, .24, '#e0702a', 9); return m


@thing('be_yacht', 1700, 0)
def yacht(far):      # a small sloop at her mooring, sails furled
    m = M(5); hull(m, 8.0, 2.5, 1.25, '#f3f1ea', '#7a5636', '#c9b48a', far, .22, .1, .7, deck=.88); m.box(0, 1.12, -.2, 1.35, .42, 2.6, '#f3f1ea'); m.box(0, 1.30, -.2, 1.37, .13, 2.0, '#2c3a44', gloss=.5); m.rod((0, 1.4, -.9), (0, 11.4, -.7), .06, .045, 6, '#d8d8d4'); m.rod((0, 2.5, -.85), (0, 2.45, 2.7), .05, .05, 6, '#d8d8d4'); m.rod((0, 2.66, -.7), (0, 2.58, 2.5), .13, .10, 7, '#24507a')
    [m.rod((0, 11.3, -.7), (x, 1.3, z_), .012, .012, 3, '#8a8f92') for x, z_ in ((0, -3.9), (0, 3.9), (-1.15, -.6), (1.15, -.6))]; return m


@thing('be_creels', 150, .3)
def creels(far):      # creels stacked on the quay, a coil of rope, three floats
    m = M(6); R = m.R
    for i, (x, y, z_) in enumerate(((-1.0, 0, 0), (-.2, 0, .05), (.65, 0, -.05), (-.7, .46, 0), (.15, .46, .04), (-.3, .92, 0), (1.55, 0, .1))):
        c = ('#4f6f5f', '#6a5a42', '#3f5a6a')[i % 3]; m.box(x, y, z_, .74, .05, .52, WOODD); [m.ring(x + d, y + .06, z_, .235, .018, 9 if not far else 6, WOOD, axis=(1, 0, 0)) for d in (-.33, 0, .33)]; m.box(x, y + .05, z_, .68, .36, .44, tint(c, .8))
    m.lathe(2.3, 0, .1, [(.38, 0), (.38, .14), (.16, .20), (.14, .02)], 12 if not far else 7, ROPE); [m.ball(2.2 + .26 * k, .17 + .1 * (k % 2), -.5 + .1 * k, .17, c, 8) for k, c in enumerate(('#e0702a', '#e8d060', '#e0702a'))]; return m


@thing('be_pier', 1500, 0)
def pier(far):      # an old stone pier, 30 m out along −z: rough blocks, iron bollards, a ladder; its top at y 0
    m = M(7); R = m.R
    for i in range(10 if not far else 4):
        n = 10 if not far else 4; z0, z1 = -30. * i / n, -30. * (i + 1) / n
        for sx in (-1, 1):
            for j in range(4 if not far else 2): k = 4 if not far else 2; y0, y1 = -3.2 * j / k, -3.2 * (j + 1) / k; o = lambda y: 2.4 - y * .16; c = tint(hue(RED, '#77716a', R.random()), .80 + .25 * R.random() - .08 * j); m.quad((sx * o(y0), y0, z0), (sx * o(y0), y0, z1), (sx * o(y1), y1, z1), (sx * o(y1), y1, z0), hue(c, KELP, .55 if j >= k - 1 else 0), both=True)
        m.quad((-2.4, 0, z0), (2.4, 0, z0), (2.4, 0, z1), (-2.4, 0, z1), tint('#8a7a6c', .92 + .1 * (i % 2)), both=True); [m.box(sx * 2.22, 0, (z0 + z1) / 2, .42, .16, abs(z1 - z0) - .06, tint('#93857a', .95 + .08 * R.random())) for sx in (-1, 1)]
    for y0, y1, a in ((0, -1.6, 0), (-1.6, -3.2, .1)): m.quad((-2.5, y0, -30), (2.5, y0, -30), (2.6, y1, -30.2), (-2.6, y1, -30.2), tint(RED, .8 - a), both=True)
    for z_ in (-7, -17, -27): m.lathe(1.75, .1, z_, [(.13, 0), (.11, .42), (.19, .46), (.19, .56), (.001, .6)], 8, BLACK)
    return m


@thing('be_cairn', 700, .6)
def cairn(far):      # a man-high cairn on the summit: flat red stones, one above the other
    m = M(8); R = m.R; n = 13 if not far else 6
    for i in range(n):
        t = i / n; r = 1.25 * (1 - t) ** .8 + .20; k = max(3, int(9 * (1 - t))) if not far else 5; h = 2.5 / n
        for j in range(k): a = 2 * math.pi * (j + .5 * (i % 2)) / k; m.box(math.cos(a) * r * .62, t * 2.5, math.sin(a) * r * .62, r * .85, h * 1.06, r * .62, tint(hue(RED, '#8b8378', R.random() * .7), .8 + .3 * R.random()), yaw=a + R.uniform(-.3, .3))
    m.box(0, 2.45, 0, .34, .5, .2, tint(REDL, .95), yaw=.4); return m


@thing('be_smallcairn', 200, .3)
def smallcairn(far):
    m = M(9); R = m.R; [m.box(R.uniform(-.05, .05), .17 * i, R.uniform(-.05, .05), .62 - .095 * i, .165, .46 - .07 * i, tint(hue(RED, '#8b8378', R.random() * .7), .85 + .25 * R.random()), yaw=R.uniform(-.6, .6)) for i in range(5)]; return m


@thing('be_warning', 260, .15)
def warning(far):      # the board at the foot of the pass
    m = M(10); [m.rod((sx * 1.05, 0, 0), (sx * 1.05, 2.9, 0), .05, .05, 6 if not far else 4, B.STEEL) for sx in (-1, 1)]; B.board(m, 0, 1.02, 2.7, 1.72, ('BEALACH NA BA', 'Pass of the Cattle', 'Road to Applecross', 'rises to 626 metres', 'Gradients 1 in 5', 'and hairpin bends'), '#a3231c', WHITE, far, .165, edge=WHITE); return m
@thing('be_cattlesign', 200, .15)
def cattlesign(far):      # cattle on the road: a red triangle, a black cow with wide horns
    m = M(11); z = -.05; m.rod((0, 0, 0), (0, 2.2, 0), .04, .04, 6 if not far else 4, B.STEEL); m.add([(-.50, 1.5, z), (.50, 1.5, z), (0, 2.38, z)], [(0, 0, -1)] * 3, rgb(B.RED), [0, 1, 2, 0, 2, 1]); m.add([(-.34, 1.59, z - .01), (.34, 1.59, z - .01), (0, 2.19, z - .01)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2, 0, 2, 1])
    if not far: q = z - .02; [m.quad((a, b, q), (c, b, q), (c, d, q), (a, d, q), BLACK, both=True) for a, b, c, d in ((-.15, 1.71, .12, 1.84), (-.14, 1.62, -.10, 1.72), (.07, 1.62, .11, 1.72), (.10, 1.79, .20, 1.87))]; m.rod((.08, 1.92, q), (.15, 1.87, q), .008, .008, 3, BLACK); m.rod((.15, 1.87, q), (.24, 1.92, q), .008, .008, 3, BLACK)
    B.board(m, 0, 1.12, .84, .30, ('CATTLE',), WHITE, BLACK, far, .17); return m


def drover(coat, plaid, seed, dog):
    def f(far):      # a drover: bonnet, a plaid over one shoulder, a long stick, his dog
        m = M(seed); person(m, 0, 0, 0, far, coat, '#4a4238', plaid, arms=((-.40, 1.28, -.32), (.36, .98, -.10))); m.rod((-.40, 0, -.32), (-.38, 1.95, -.32), .022, .018, 5, '#7a5c3c'); m.rod((.22, 1.52, -.02), (-.24, .92, -.06), .13, .15, 7 if not far else 5, plaid); m.rod((.24, 1.52, .04), (.20, .80, .22), .11, .14, 6 if not far else 4, tint(plaid, .85))
        if dog: B.dogat(m, .95, .1, far, True, 1.1)
        return m
    return f
thing('be_drover', 260, .4)(drover('#5a4a38', '#7a3a34', 12, True)); thing('be_droverb', 260, .4)(drover('#3f4a3a', '#4a5f7a', 13, False))


@thing('be_otter', 170, .2)
def otter(far):      # an otter on its rock, a fish between its paws, kelp round the foot
    m = M(14); n = 9 if not far else 6; lump(m, (0, .16, 0), (1.5, .52, 1.05), 71, n + 4, tint(RED, .75), None, .22); [lump(m, (math.cos(a) * 1.25, .02, math.sin(a) * .9), (.42, .10, .30), 80 + k, 6, KELP, None, .25) for k, a in enumerate((.3, 1.5, 2.6, 3.7, 5.2))]; F, D = '#5f4330', '#c0a283'
    m.rod((-.62, .74, .10), (.10, .80, 0), .17, .175, n, F); m.rod((.10, .80, 0), (.44, 1.02, -.04), .165, .115, n, F); m.ball(.54, 1.09, -.05, .125, F, n); m.ball(.655, 1.055, -.06, .075, D, 7); m.ball(.725, 1.07, -.06, .026, BLACK, 5); [m.ball(.50, 1.19, -.05 + s * .09, .034, F, 5) for s in (-1, 1)]; m.rod((-.62, .74, .10), (-1.35, .60, .34), .12, .03, n, F); m.rod((.36, .92, -.04), (.40, .74, -.04), .10, .10, 6, D); m.rod((.50, .74, -.26), (.46, .72, .22), .055, .045, 6, '#9fb0b4'); return m


@thing('be_peats', 170, .4)
def peats(far):      # a stack of cut peat, herringbone, by a cottage wall
    m = M(15); R = m.R
    for j in range(5 if not far else 2):
        k = 12 if not far else 4; h = 1.5 / (5 if not far else 2)
        for i in range(k): w = 4.2 / k; m.box(-2.1 + w * (i + .5), j * h, 0, w * .92, h * .94, 1.3 - .16 * j, tint('#3c2c22', .8 + .5 * R.random()), yaw=.12 * (-1) ** j)
    return m


@thing('be_seat', 180, .4)
def seat(far): m = M(16); m.box(0, .42, 0, 2.3, .16, .62, REDL); [m.box(sx * .8, -.2, 0, .38, .62, .52, RED) for sx in (-1, 1)]; return m


def cottage(seed, L, storm, door, extra):
    def f(far):      # a white Highland cottage, its front along −z: thick walls, a slate roof between two chimneys, deep windows
        m = M(seed); D, H, R_ = 5.6, 2.7, 2.5; W_ = '#f3f1ea'; SL, SLD = '#565c61', '#474c51'; m.box(0, -1.2, 0, L, H + 1.2, D, W_); m.box(0, -1.2, 0, L + .12, 1.4, D + .12, '#c9c4b8')
        for sx in (-1, 1): x = sx * L / 2; m.quad((x, H, -D / 2), (x, H, D / 2), (x, H + R_, 0), (x, H + R_, 0), W_, both=True); m.box(sx * (L / 2 - .35), H + R_ - .5, 0, .62, 1.5, 1.05, W_); m.box(sx * (L / 2 - .35), H + R_ + 1.0, 0, .74, .12, 1.16, '#8f8a80'); not far and [m.lathe(sx * (L / 2 - .35), H + R_ + 1.1, z_, [(.13, 0), (.11, .42)], 7, '#b4694a') for z_ in (-.26, .26)]
        n = 6 if not far else 1
        for sz in (-1, 1):
            for j in range(n): a, b = j / n, (j + 1) / n; q = lambda t: (H - .12 + (R_ + .16) * t, sz * (D / 2 + .22) * (1 - t)); (y0, z0), (y1, z1) = q(a), q(b); m.quad((-L / 2 - .1, y0, z0), (L / 2 + .1, y0, z0), (L / 2 + .1, y1 + .02, z1), (-L / 2 - .1, y1 + .02, z1), hue(SL, SLD, (j * .37 + .2 * (sz > 0)) % 1), both=True)
        m.box(0, H + R_ + .02, 0, L - 1.2, .10, .22, '#6b7074')
        w = lambda x, y, z, ww=.86, hh=1.05: (m.box(x, y - .06, z - .02, ww + .22, hh + .16, .06, '#dcd8cd'), m.box(x, y, z - .06, ww, hh, .05, '#2b3a44', gloss=.6), not far and (m.box(x, y + hh * .48, z - .09, ww, .05, .03, WHITE), m.box(x, y, z - .09, .05, hh, .03, WHITE)))
        zf = -D / 2; m.box(0, 0, zf - .03, .98, 2.02, .08, door); not far and m.box(0, 2.05, zf - .04, 1.2, .10, .14, '#dcd8cd'); [w(sx * L * .29, .95, zf) for sx in (-1, 1)]
        if storm:
            for sx in (-1, 1): x = sx * L * .27; m.box(x, H - .15, zf + .75, 1.35, 1.45, 1.3, W_); w(x, H + .12, zf + .10, .74, .92); m.quad((x - .86, H + 1.25, zf - .02), (x, H + 1.98, zf - .02), (x, H + 1.98, zf + 1.9), (x - .86, H + 1.25, zf + 1.5), SL, both=True); m.quad((x + .86, H + 1.25, zf - .02), (x, H + 1.98, zf - .02), (x, H + 1.98, zf + 1.9), (x + .86, H + 1.25, zf + 1.5), SLD, both=True); m.quad((x - .68, H + 1.28, zf + .08), (x + .68, H + 1.28, zf + .08), (x, H + 1.9, zf + .08), (x, H + 1.9, zf + .08), W_, both=True)
        if extra: m.box(L / 2 + 1.9, -1.0, .3, 3.8, 3.2, 4.4, W_); [m.quad((L / 2 - .1, 2.1, .3 + s * 2.4), (L / 2 + 3.95, 2.1, .3 + s * 2.4), (L / 2 + 3.95, 3.7, .3), (L / 2 - .1, 3.7, .3), SLD, both=True) for s in (-1, 1)]; m.quad((L / 2 + 3.8, 2.2, -1.9), (L / 2 + 3.8, 2.2, 2.5), (L / 2 + 3.8, 3.7, .3), (L / 2 + 3.8, 3.7, .3), W_, both=True); m.box(L / 2 + 1.9, 0, -1.93, 1.1, 1.9, .06, door)
        return m
    return f
for _n, _q in {'be_cottagea': (41, 11.5, True, '#2f5a7a', False), 'be_cottageb': (42, 9.5, False, '#7a2a2a', True), 'be_cottagec': (43, 13.5, True, '#2f5a4a', True)}.items(): thing(_n, 1600, 0)(cottage(*_q))


# the stones of the burns and the bridges' sides, in the red of this hill: Britain's own models in other paint
_S, _D, _L = B.SLATE, B.SLATED, B.SLATEL
def red(f):
    def g(far): B.SLATE, B.SLATED, B.SLATEL = '#7d6153', '#57423a', '#94786a'; m = f(far); B.SLATE, B.SLATED, B.SLATEL = _S, _D, _L; return m
    return g
for _n, _q in {'be_stonea': (31, 1.2, .75, .9), 'be_stoneb': (32, .8, .55, .75), 'be_stonec': (33, 1.6, .6, 1.1)}.items(): thing(_n, 190, 0)(red(B._beck(*_q)))
thing('be_archside', 300, 0)(red(B.archside))
_dry = ('#786c62', '#544b44', '#938779')
for _k, _s in (('a', 1), ('b', 2)): thing('be_wall' + _k, 420, 0)(lambda far, s=_s: B.drystone(M(s), 4.05, 1.32, far, _dry, .42, seed=s))
thing('be_kerbwall', 420, 0)(lambda far: B.drystone(M(5), 4.05, .55, far, _dry, .34, W=.55, thru=False, seed=5))


def main():
    from pack_kit import pack
    P = lambda *a: os.path.join(ROOT, *a); A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); out = P('models/bealach/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'Bealach na Bà: tools/bealach/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
