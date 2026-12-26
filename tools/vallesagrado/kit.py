#!/usr/bin/env python3
"""[vallesagrado treatment, 26 Dec 2026] What stands beside the road in the Sacred Valley, one street kit (js/world/toolbox/roadside/road-kit.js, every thing in one draw): adobe farms with maize drying under their eaves, mud walls with a tiled cap, a market's awnings,
women behind blankets of potatoes, corn cobs spread to dry, sheaves, men at the foot plough, a weaver at her loom, salt workers with their sacks, a bridge of ropes, tasselled llamas.
  python3 tools/vallesagrado/kit.py [-v]      → models/vallesagrado/street.json      A model's front is −z; y up; metres; a house's front wall stands on its own origin and it runs back from there."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from pittsburgh_kit import M, two, rgb
from paris.street_kit import face, tint
from kit import mix, hexed
from machupicchu.kit import whole, seller, llama as _llama
P = lambda *a: os.path.join(ROOT, *a); N = lambda far, a, b: b if far else a
EXTRA, REACH, FOOT = {}, {}, {}
ADOBE, ADOBED, ADOBEL, LIME, TILE, TILED, TILEL, WOOD, WOODD, STONE, STONED = '#a58466', '#8c6d53', '#b9997a', '#e9e0cf', '#a9583a', '#8c4630', '#bd6d4a', '#6f4e33', '#4d3524', '#948a7b', '#776e61'
RED, GOLD, PINK, TEAL, BLUE, GREEN, CREAM = '#b8242c', '#e2a52a', '#c02a66', '#1f8a86', '#2b4f96', '#3a7a44', '#f0e6d2'; WEAVE = (RED, GOLD, PINK, TEAL, BLUE, GREEN)


def thing(name, reach=160, foot=.6):
    def f(fn): EXTRA[name] = lambda far: whole(fn(far)); REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def wall(m, x0, x1, z0, z1, h, far, seed, col=ADOBE, base=.7):      # four walls of mud brick over a foot of field stones: patches where the plaster has gone, courses showing in them
    g = np.random.default_rng(seed); sides = (((x0, z0), (x1, z0), (0, 0, -1)), ((x1, z0), (x1, z1), (1, 0, 0)), ((x1, z1), (x0, z1), (0, 0, 1)), ((x0, z1), (x0, z0), (-1, 0, 0)))
    for (ax, az), (bx, bz), n in sides:
        L = math.hypot(bx - ax, bz - az); k = max(1, int(L / (1.6 if not far else 6))); T = lambda u, y, o=0.: (ax + (bx - ax) * u + n[0] * o, y, az + (bz - az) * u + n[2] * o)
        for i in range(k):
            u0, u1 = i / k, (i + 1) / k; m.quad(T(u0, -.6, .06), T(u0, base, .06), T(u1, base, .06), T(u1, -.6, .06), tint(STONE, .78 + .34 * g.random()))
            for j in range(N(far, 3, 1)): y0, y1 = base + (h - base) * j / N(far, 3, 1), base + (h - base) * (j + 1) / N(far, 3, 1); m.quad(T(u0, y0), T(u0, y1), T(u1, y1), T(u1, y0), tint(col, .90 + .16 * g.random() - (.10 if j == 0 else 0)))
        if not far:
            for _ in range(int(L * .8)):      # bricks laid bare
                u, y = g.uniform(.04, .96), base + .15 + g.random() * (h - base - .5)
                for q in range(int(g.integers(3, 8))): uu = u + g.uniform(-.55, .55) / L; yy = y + int(g.integers(-1, 2)) * .17; w = .19 / L; m.quad(T(uu - w, yy, .012), T(uu - w, yy + .14, .012), T(uu + w, yy + .14, .012), T(uu + w, yy, .012), tint(ADOBED if g.random() < .6 else ADOBEL, .9 + .2 * g.random()))
            for u in np.arange(.3 / L, 1, .62 / L): c = (ax + (bx - ax) * u + n[0] * .10, base * g.uniform(.15, .75), az + (bz - az) * u + n[2] * .10); m.ball(*c, .20 + .10 * g.random(), tint(STONE, .72 + .5 * g.random()), 6, sy=.75)


def roof(m, x0, x1, z0, z1, y, rise, far, col=TILE, out=.55, seed=1, thatch=False):      # two slopes, the ridge along x; tiles in rows, a dark underside, a ridge course
    g = np.random.default_rng(seed); zc = (z0 + z1) / 2; h = (z1 - z0) / 2; slope = rise / h; e = y - out * slope; X0, X1 = x0 - out, x1 + out; n = N(far, max(6, int((X1 - X0) / (.42 if not thatch else 1.3))), 3); R = N(far, 5 if not thatch else 4, 1)
    for s in (-1, 1):
        for i in range(n):
            a, b = X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n
            for j in range(R):
                t0, t1 = j / R, (j + 1) / R; za, zb = zc + s * (h + out) * (1 - t0), zc + s * (h + out) * (1 - t1); ya, yb = e + (y + rise - e) * t0, e + (y + rise - e) * t1; lip = .07 if not far else 0; c = tint(col, .80 + .36 * g.random()) if not thatch else mix('#a48a55', '#7a6540', .2 + .6 * g.random()); up = 0 if far or thatch else .07 * (i % 2)
                Q = ((a, ya + lip + up, za), (b, ya + lip + up, za), (b, yb + up, zb), (a, yb + up, zb)); m.quad(*(Q[::-1] if s < 0 else Q), c); j == 0 and m.quad((a, ya - .10, za), (b, ya - .10, za), (b, ya + lip + up, za), (a, ya + lip + up, za), tint(TILED, .8), both=True)
        Q = ((X0, e - .1, zc + s * (h + out)), (X1, e - .1, zc + s * (h + out)), (X1, y + rise - .12, zc), (X0, y + rise - .12, zc)); m.quad(*(Q if s < 0 else Q[::-1]), tint(WOODD, .8))
    m.rod((X0, y + rise + .06, zc), (X1, y + rise + .06, zc), .15, .15, N(far, 7, 4), TILEL if not thatch else '#7a6540')
    for x, s in ((x0, -1), (x1, 1)): m.add([(x, y, z0), (x, y + rise - .1, zc), (x, y, z1)], [(s, 0, 0)] * 3, rgb(ADOBE) * .94, [0, 1, 2] if s < 0 else [0, 2, 1]); m.add([(x + s * .01, y, z0), (x + s * .01, y + rise - .1, zc), (x + s * .01, y, z1)], [(s, 0, 0)] * 3, rgb(ADOBE) * .94, [0, 2, 1] if s < 0 else [0, 1, 2])      # (closed from both sides, whichever way it winds)


def door(m, x, z, w, h, col, far): m.box(x, 0, z - .03, w + .24, h + .16, .10, WOODD); m.box(x, 0, z - .07, w, h, .08, col); far or [m.box(x + i * w / 4 - w * .375, .1, z - .12, .02, h - .2, .03, tint(col, .7)) for i in range(4)]
def window(m, x, y, z, w, h, col, far): m.box(x, y - .06, z - .02, w + .20, h + .14, .08, WOODD); m.box(x, y, z - .05, w, h, .06, '#2a2622'); far or [m.box(x + d, y, z - .09, .05, h, .04, col) for d in (-w / 2, 0, w / 2)]; far or m.box(x, y + h * .5, z - .09, w, .05, .04, col)


def cobs(m, x0, x1, y, z, far, seed=2):      # maize hung to dry under the eaves, husks up
    g = np.random.default_rng(seed); n = int((x1 - x0) / N(far, .15, .5))
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; c = ('#e6b43a', '#d99a2a', '#f0cf6a', '#7a2f3a', '#e6b43a')[int(g.integers(5))]; m.rod((x, y, z), (x, y - .34 - .10 * g.random(), z - .02), N(far, .05, .14), .035, N(far, 5, 3), c); far or m.rod((x, y + .10, z), (x, y, z), .02, .045, 4, '#d9cc9a')


@thing('casa1', 420, .3)
def casa1(far):      # one storey, whitewash to the height of a man, blue door
    m = M(1); W, D = 9.4, 6.2; wall(m, -W / 2, W / 2, 0, D, 3.0, far, 3); roof(m, -W / 2, W / 2, 0, D, 3.0, 1.75, far); m.quad((-W / 2 + .05, .72, -.02), (-W / 2 + .05, 1.9, -.02), (W / 2 - .05, 1.9, -.02), (W / 2 - .05, .72, -.02), tint(LIME, .97)); door(m, -.6, 0, 1.0, 2.0, '#2f5f8a', far); [window(m, x, 1.2, 0, .8, .8, WOOD, far) for x in (-3, 2.6)]; cobs(m, .4, 4.2, 2.62, -.30, far)
    m.box(3.6, 0, -.9, 1.9, .42, .45, STONE); m.box(3.6, .42, -.9, 2.0, .06, .5, WOOD); [m.lathe(x, 0, -.55, [(.16, 0), (.20, .3), (.18, .34), (.001, .33)], N(far, 9, 5), TILE) for x in (-1.7, .45)]; [m.ball(x, .5, -.55, .22, c, N(far, 7, 4)) for x, c in ((-1.7, '#b8243a'), (.45, '#d8682a'))]; return m
@thing('casa2', 460, .3)
def casa2(far):      # two storeys, a timber balcony with blankets airing, an outside stair
    m = M(2); W, D = 10.4, 6.8; wall(m, -W / 2, W / 2, 0, D, 5.5, far, 5, ADOBEL, 1.1); roof(m, -W / 2, W / 2, 0, D, 5.5, 1.9, far, seed=4); door(m, 1.6, 0, 1.2, 2.1, '#6a3524', far); [window(m, x, 1.35, 0, .75, .75, WOOD, far) for x in (-3.4, -1.2, 4.2)]; [door(m, x, 0, .9, 0, WOOD, 1) for x in ()]
    y = 3.0; m.box(0, y, -.55, 7.6, .14, 1.1, WOOD); [m.rod((x, y, -.95), (x, 1.9, -.05), .06, .06, 4, WOODD) for x in (-3.6, -1.2, 1.2, 3.6)]; [m.box(x, y, -1.05, .10, 2.4, .10, WOODD) for x in (-3.75, -1.25, 1.25, 3.75)]; m.box(0, y + 1.0, -1.05, 7.6, .08, .10, WOODD)
    far or [m.box(x, y + .14, -1.05, .05, .88, .05, WOOD) for x in np.arange(-3.6, 3.7, .22)]; m.box(-1.6, y + .1, -.04, .95, 2.0, .08, '#2f5f8a'); m.box(1.7, y + .1, -.04, .95, 2.0, .08, '#2f5f8a'); [window(m, x, y + .9, 0, .7, .8, WOOD, far) for x in (-3.2, 3.3)]
    for x, C in ((-2.6, (RED, GOLD, PINK)), (2.5, (TEAL, GOLD, RED))): [face(m, x - .55 + .22 * j, x - .33 + .22 * j, y + .12, y + 1.09, -1.13, C[j % 3]) for j in range(5)]
    cobs(m, -3.4, 3.4, y + 2.25, -.92, far, 5); [m.box(-W / 2 - .55, i * .30, .6 + i * .32, 1.0, .30, .40, STONE) for i in range(10)]; return m
@thing('casa3', 380, .3)
def casa3(far):      # a low thatched store beside a pen
    m = M(3); W, D = 6.2, 4.6; wall(m, -W / 2, W / 2, 0, D, 2.3, far, 7, ADOBED, .9); roof(m, -W / 2, W / 2, 0, D, 2.3, 2.4, far, seed=6, thatch=True, out=.5); door(m, .8, 0, .95, 1.8, WOOD, far); far or [m.rod((-2.7 + i * .16, 0, -.35), (-2.7 + i * .16, 1.6 + .2 * math.sin(i), -.05), .03, .02, 4, '#a58a50') for i in range(9)]; return m


@thing('tapia', 300, .4)
def tapia(far):      # six metres of mud wall under a cap of tiles
    m = M(4); wall(m, -3.0, 3.0, -.22, .22, 1.75, far, 9, ADOBE, .45); n = N(far, 15, 3)
    for i in range(n):
        a, b = -3.02 + 6.04 * i / n, -3.02 + 6.04 * (i + 1) / n; c = tint(TILE, .82 + .3 * ((i * 7) % 5) / 5); up = .04 * (i % 2)
        for s in (-1, 1): Q = ((a, 1.70 + up, s * .46), (b, 1.70 + up, s * .46), (b, 1.98 + up, 0), (a, 1.98 + up, 0)); m.quad(*(Q if s < 0 else Q[::-1]), c, both=True)
    return m


def courses(m, g, far, C):      # Inca coursed stone: level beds, great blocks below and small ones above, joints as thin as a knife, each block a little proud
    Y = (-.7, .18, .80, 1.28, 1.62, 1.90); back = lambda y: -.45 + (y + .7) * .09; m.quad((-3.02, -.7, back(-.7) + .02), (-3.02, 1.9, back(1.9) + .02), (3.02, 1.9, back(1.9) + .02), (3.02, -.7, back(-.7) + .02), tint(C[2], .62))
    for j, (y0, y1) in enumerate(zip(Y, Y[1:])):
        w0 = (1.25, 1.0, .82, .66, .55)[j] * N(far, 1, 2.4); n = max(3, round(6.04 / w0)); X = [-3.02] + [-3.02 + 6.04 * (i + g.uniform(-.22, .22)) / n for i in range(1, n)] + [3.02]
        for a, b in zip(X, X[1:]):
            c = tint(C[int(g.integers(len(C)))], g.uniform(.90, 1.10)); e = .012; P = [(a + e, y0 + e), (a + e, y1 - e), (b - e, y1 - e), (b - e, y0 + e)]; q = .035; I_ = [(a + q, y0 + q), (a + q, y1 - q), (b - q, y1 - q), (b - q, y0 + q)]; F = [(x, y, back(y)) for x, y in P]; G = [(x, y, back(y) - .035) for x, y in I_]; m.quad(*G, c)
            far or [m.quad(F[i], F[(i + 1) % 4], G[(i + 1) % 4], G[i], tint(c, (.92, 1.06, .92, .78)[i])) for i in range(4)]


@thing('muro', 320, .3)
def muro(far):      # six metres of fitted Inca stone, taller than a man, leaning back a little
    import inca as I
    m = M(5); g = np.random.default_rng(12); C = ('#b7a084', '#c4ae92', '#a58e74'); courses(m, g, far, C); m.box(0, 1.84, .06, 6.04, .16, .72, C[1]); m.quad((3.02, -.7, .5), (3.02, 1.9, .5), (-3.02, 1.9, .5), (-3.02, -.7, .5), C[2]); return m


def _orchard(far, seed, blossom):      # eight metres of a walled garden on a slope: mud wall under tiles, fruit trees and a creeper over it, blankets airing
    m = M(seed); g = np.random.default_rng(seed); wall(m, -4.05, 4.05, 0, .4, 2.3, far, seed, ADOBEL); [m.quad((-4.1, 2.62, .2), (4.1, 2.62, .2), (4.1, 2.28, z), (-4.1, 2.28, z), tint(TILE, .9 + .1 * (z > 0)), both=True) for z in (-.25, .65)]; m.box(0, -3.2, .2, 8.1, 3.4, .5, tint(STONE, .9))
    for x, h, r in ((-2.9, 4.6, 1.7), (-.2, 5.6, 2.0), (2.7, 4.9, 1.8)):
        x += g.uniform(-.4, .4); m.rod((x, -1, 1.5), (x + .1, h, 1.6), .16, .10, N(far, 6, 4), '#6a5442')
        for k in range(N(far, 9, 4)): a = k * 2.4; q = r * (.25 + .55 * ((k % 5) / 4)); m.ball(x + math.cos(a) * q, h + g.uniform(-.7, 1.1), 1.7 + math.sin(a) * q * .8, r * g.uniform(.42, .60), tint(('#5f7a3a', '#6f8a44', '#4f6b34')[k % 3], g.uniform(.88, 1.12)), N(far, 7, 5))
    for k in range(N(far, 16, 6)): m.ball(g.uniform(-3.8, 3.8), 2.5 + g.uniform(-.9, .35), -.28, g.uniform(.20, .42), blossom if k % 3 else '#5f7a3a', N(far, 6, 4))
    return m


thing('huerta', 520, 3.)(lambda far: _orchard(far, 31, '#c23a78')); thing('huertab', 520, 3.)(lambda far: _orchard(far, 37, '#d8842a'))


@thing('umbral', 200, .1)
def umbral(far):      # a sill of long pale stones across the way in, where the asphalt ends and the cobbles begin
    m = M(28); g = np.random.default_rng(2); [m.box(-4.4 + (i + .5) * .8, -.2, z, .78, .225, .52, tint('#b7a084', g.uniform(.84, 1.12))) for i in range(11) for z in (-.27, .27)]; return m


@thing('portada', 700, .3)
def portada(far):      # Punku Punku: the old gate of the town, wide enough for a race, a thatched watch-house on either side
    import inca as I
    m = M(6); g = np.random.default_rng(4); h = I.gateway(m, m, g, far, foot=9.8, h=6.4, wing=6.)
    for s in (-1, 1): I.house(m, m, s * 8.4, .2, h + .4, 5.2, 3.4, 0, g, max(far, 1), True, h=2.3, pitch=.9)
    m.C[:] = [np.clip(np.asarray(c) * (1.20, 1.07, .90), 0, 255) for c in m.C]; return m      # (the warm stone of this valley)


def toldo(m, far, w, d, c0, c1, h=2.35, sag=.22):      # a cloth on four poles, drawn tight, a little sunk in the middle
    [m.rod((x, 0, z), (x * 1.02, h + (.45 if z > 0 else 0), z), .045, .035, N(far, 5, 3), WOODD) for x in (-w / 2, w / 2) for z in (-d / 2, d / 2)]; n = N(far, 8, 3); k = N(far, 4, 1)
    Y = lambda u, v: h + .45 * v - sag * math.sin(math.pi * u) * (.4 + .6 * math.sin(math.pi * v)); X = lambda u: -w / 2 - .25 + (w + .5) * u; Z = lambda v: -d / 2 - .45 + (d + .7) * v
    for i in range(n):
        for j in range(k): u0, u1, v0, v1 = i / n, (i + 1) / n, j / k, (j + 1) / k; m.quad((X(u0), Y(u0, v0), Z(v0)), (X(u1), Y(u1, v0), Z(v0)), (X(u1), Y(u1, v1), Z(v1)), (X(u0), Y(u0, v1), Z(v1)), c0 if i % 2 else c1, both=True)
        m.quad((X(i / n), Y(i / n, 0) - .24, Z(0) - .02), (X((i + 1) / n), Y((i + 1) / n, 0) - .24, Z(0) - .02), (X((i + 1) / n), Y((i + 1) / n, 0), Z(0)), (X(i / n), Y(i / n, 0), Z(0)), c1 if i % 2 else c0, both=True)
def heap(m, x, z, r, h, cols, far, seed, size=.085, y=0.):      # a pile of round things on a base of their own colour
    g = np.random.default_rng(seed); m.lathe(x, y, z, [(r, 0), (r * .72, h * .55), (r * .3, h * .9), (.001, h)], N(far, 12, 6), tint(cols[0], .72))
    for _ in range(N(far, int(46 * r / .45), 0)): a, q = g.random() * 6.28, math.sqrt(g.random()); m.ball(x + math.cos(a) * q * r, y + h * (1 - q ** 1.3) + size * .35, z + math.sin(a) * q * r, size * g.uniform(.8, 1.2), cols[int(g.integers(len(cols)))], 5, sy=.8)
def cloth(m, x0, x1, z0, z1, cols, y=.03): n = len(cols); [m.quad((x0 + (x1 - x0) * i / n, y, z0), (x0 + (x1 - x0) * (i + 1) / n, y, z0), (x0 + (x1 - x0) * (i + 1) / n, y + .10, z1), (x0 + (x1 - x0) * i / n, y + .10, z1), c, both=True) for i, c in enumerate(cols)]
def sitter(m, x, z, far, coat, skirt, hat='#efe3cc'):      # on the ground behind her wares: a great pleated skirt, a shawl pinned in front, two plaits, a tall white or brown hat
    n = N(far, 11, 6); m.lathe(x, 0, z, [(.62, 0, skirt), (.60, .10, GOLD), (.55, .16, skirt), (.34, .46, tint(skirt, .9) if False else skirt), (.22, .52, skirt)], n, skirt); m.lathe(x, .46, z, [(.25, 0), (.29, .28), (.12, .56)], n, coat); m.ball(x, 1.12, z - .02, .125, '#9c6a48', n); m.lathe(x, 1.17, z, [(.27, 0), (.265, .035), (.135, .05), (.12, .26), (.001, .28)], n, hat); m.lathe(x, 1.225, z, [(.139, 0), (.137, .06)], n, '#2a2420')
    far or [m.rod((x + s * .10, 1.05, z - .10), (x + s * .13, .62, z - .22), .028, .018, 5, '#17120f') for s in (-1, 1)]; [m.rod((x + s * .24, .86, z - .05), (x + s * .14, .62, z - .34), .06, .045, N(far, 6, 3), coat) for s in (-1, 1)]


@thing('papas', 200)
def papas(far):      # potatoes of every colour on a blanket under a blue cloth
    m = M(11); toldo(m, far, 3.4, 2.4, '#2f62a8', '#e9eef2'); cloth(m, -1.6, 1.6, -1.35, .25, (RED, GOLD, RED, BLUE, RED, GOLD, RED)); sitter(m, -.75, .75, far, PINK, '#2b3f78'); sitter(m, .85, .80, far, GREEN, '#7a1f38', '#6a4630')
    for i, C in enumerate((('#8a5a3a', '#a06a44'), ('#4a2a4a', '#6a3a62'), ('#d0a860', '#e0bc78'), ('#8a2f3a', '#a8404a'))): heap(m, -1.2 + i * .8, -.62, .36, .36, C, far, 20 + i, y=.06)
    [m.lathe(x, 0, 1.0, [(.26, 0), (.30, .35), (.24, .62), (.27, .70), (.001, .66)], N(far, 10, 5), '#cbb68e') for x in (-1.5, 0, 1.5)]; return m
@thing('choclos', 200)
def choclos(far):      # giant white maize, purple maize, baskets of beans
    m = M(12); toldo(m, far, 3.2, 2.2, '#d8452f', '#f2d9a0'); cloth(m, -1.5, 1.5, -1.3, .1, (PINK, GOLD, PINK, TEAL, PINK)); sitter(m, .2, .7, far, RED, '#1f5f5a'); g = np.random.default_rng(3)
    for k in range(N(far, 34, 8)): x, z = g.uniform(-1.35, 1.35), g.uniform(-1.15, -.15); a = g.random() * 3.1; c = ('#f3e6b8', '#e9cf7a', '#5a2440')[int(abs(x + .3) * 2) % 3]; y = .12 + .16 * g.random(); m.rod((x - .12 * math.cos(a), y, z - .12 * math.sin(a)), (x + .14 * math.cos(a), y + .03, z + .14 * math.sin(a)), N(far, .055, .11), .03, N(far, 6, 3), c)
    return m
@thing('mantas', 220)
def mantas(far):      # blankets and ponchos hung in rows, more of them folded in piles
    m = M(13); w = 4.0; [m.rod((x, 0, .6), (x, 2.7, .6), .05, .04, N(far, 5, 3), WOODD) for x in (-w / 2, 0, w / 2)]; m.rod((-w / 2 - .2, 2.62, .6), (w / 2 + .2, 2.62, .6), .035, .035, 4, WOODD); m.rod((-w / 2 - .2, 1.5, .35), (w / 2 + .2, 1.5, .35), .035, .035, 4, WOODD)
    for i in range(5): x = -1.62 + i * .81; b = WEAVE[i % 6]; [face(m, x - .37 + .74 * j / 7, x - .37 + .74 * (j + 1) / 7, 1.42, 2.62, .55, (b, b, GOLD, WEAVE[(i + 2) % 6], CREAM, b, b)[j]) for j in range(7)] if not far else face(m, x - .37, x + .37, 1.42, 2.62, .55, b)
    for i in range(5): x = -1.62 + i * .81; b = WEAVE[(i + 3) % 6]; [face(m, x - .36 + .72 * j / 5, x - .36 + .72 * (j + 1) / 5, .35, 1.52, .30, (b, WEAVE[(i + 1) % 6], b, CREAM, b)[j]) for j in range(N(far, 5, 0))] or face(m, x - .36, x + .36, .35, 1.52, .30, b)
    for i in range(6): [m.box(-1.6 + i * .62, .03 + .11 * k, -.45, .52, .10, .42, WEAVE[(i + k) % 6]) for k in range(N(far, 2 + i % 3, 1))]
    sitter(m, 2.35, -.1, far, BLUE, '#8a2440'); return m
@thing('flores', 200)
def flores(far):      # buckets of gladioli and marigolds
    m = M(14); toldo(m, far, 2.8, 2.0, '#e2a52a', '#f6ecd6'); seller(m, -.7, .55, far, TEAL, '#efe3cc'); g = np.random.default_rng(4)
    for i in range(8):
        x, z, c = -1.15 + (i % 4) * .76, -.55 - .42 * (i // 4), (RED, '#f2f0e6', GOLD, PINK, '#e8742a', '#f2d23a', '#7a3a8a', RED)[i]; m.lathe(x, 0, z, [(.13, 0), (.17, .34), (.001, .33)], N(far, 9, 5), '#6f8a96'); [(m.rod((x, .3, z), (x + math.cos(a) * r, y, z + math.sin(a) * r), .012, .010, 3, '#4f7a38'), m.ball(x + math.cos(a) * r, y, z + math.sin(a) * r, .075, c, 5)) for a, r, y in ((g.random() * 6.28, .05 + .17 * g.random(), .72 + .26 * g.random()) for _ in range(N(far, 12, 0)))]; far and m.ball(x, .82, z, .26, c, 5)
    return m
@thing('ollas', 180)
def ollas(far):      # pots, jars and bowls on straw
    m = M(15); g = np.random.default_rng(5); m.quad((-1.5, .03, -.9), (1.5, .03, -.9), (1.5, .03, .6), (-1.5, .03, .6), '#b89c5c', both=True)
    for i in range(N(far, 14, 7)): x, z, s = g.uniform(-1.35, 1.35), g.uniform(-.75, .45), g.uniform(.6, 1.35); m.lathe(x, .03, z, [(.12 * s, 0), (.23 * s, .16 * s), (.21 * s, .30 * s), (.09 * s, .42 * s), (.12 * s, .50 * s), (.001, .46 * s)], N(far, 11, 6), (TILE, '#8c4a30', '#c07a4e', '#6a3a2a')[i % 4])
    sitter(m, 0, 1.0, far, '#7a3a8a', '#2f5a4a'); return m
@thing('comadres', 180)
def comadres(far):      # three women with bundles on their backs, talking
    m = M(16)
    for x, z, a, coat, sk, hat, b in ((-.7, 0, .5, RED, '#2b3f78', '#efe3cc', (GOLD, RED, PINK)), (.55, -.35, -.6, TEAL, '#6a1f38', '#5a3a26', (PINK, GOLD, BLUE)), (.35, .75, 2.6, GOLD, '#1f4a48', '#efe3cc', (RED, TEAL, GOLD))):
        n = N(far, 11, 6); m.lathe(x, 0, z, [(.10, 0, '#5a3a28'), (.10, .28, '#5a3a28'), (.46, .30, sk), (.45, .38, GOLD), (.43, .42, sk), (.20, .98, sk)], n, sk); m.lathe(x, .92, z, [(.21, 0), (.26, .28), (.11, .54)], n, coat); m.ball(x, 1.58, z, .12, '#9c6a48', n); m.lathe(x, 1.63, z, [(.26, 0), (.255, .035), (.13, .05), (.115, .25), (.001, .27)], n, hat); bx, bz = x + math.sin(a) * .26, z + math.cos(a) * .26; m.ball(bx, 1.22, bz, .25, b[0], n, sy=.8); far or [m.lathe(bx, 1.10 + .12 * i, bz, [(.235 - .03 * i, 0), (.235 - .03 * i, .05)], n, b[1 + i % 2]) for i in range(2)]
    return m
@thing('manteles', 160, .1)
def manteles(far):      # a mat of maize drying in the sun, golden and purple, tipped towards the road so that it is seen from a saddle
    m = M(17); T = lambda x, z: (x, .10 + .16 * (z + 1.6), z)
    for i, c in enumerate(('#e6b43a', '#f0d27a', '#7a2f46', '#dc9a2c')): a, b = -3.4 + i * 1.7, -3.4 + (i + 1) * 1.7 - .12; m.quad(T(a, -1.6), T(b, -1.6), T(b, 1.6), T(a, 1.6), tint(c, .80), both=True); g = np.random.default_rng(i); [m.ball(*(lambda p: (p[0], p[1] + .04, p[2]))(T(g.uniform(a + .08, b - .08), g.uniform(-1.5, 1.5))), .085, tint(c, g.uniform(.85, 1.2)), 4, sy=.6) for _ in range(N(far, 70, 0))]
    m.box(0, -.3, 1.66, 7, .88, .16, STONED); return m
@thing('gavilla', 220, .5)
def gavilla(far):      # a sheaf of quinoa stood up to dry
    m = M(18); g = np.random.default_rng(8); n = N(far, 30, 9)
    for i in range(n): a = i * 2.4; r = .55 * math.sqrt((i + .5) / n); c = (RED, '#c8402c', GOLD, '#d8742c')[i % 4]; x, z = math.cos(a) * r, math.sin(a) * r; m.rod((x, 0, z), (x * .35, 1.05, z * .35), .03, .02, 3, '#a88a4a'); m.rod((x * .35, .98, z * .35), (x * .9, 1.62 + .1 * g.random(), z * .9), .06, .11, N(far, 5, 3), c); far or m.rod((x * .9, 1.62, z * .9), (x * 1.05, 1.88, z * 1.05), .10, .02, 5, c)
    m.lathe(0, .92, 0, [(.24, 0), (.25, .10)], N(far, 9, 5), '#d8c27a'); return m


def man(m, x, z, far, poncho, hat, lean=0., yaw=0., arms=None):      # a farmer in poncho and chullo, bent forward by lean
    c, s = math.cos(yaw), math.sin(yaw); T = lambda a, y, b: (x + a * c + b * s, y, z - a * s + b * c); n = N(far, 9, 5); [m.rod(T(q * .11, 0, .10 * q), T(q * .10, .86, 0), .075, .10, N(far, 6, 4), '#3a332c') for q in (-1, 1)]; h = lambda y: -lean * (y - .85)
    m.rod(T(0, .78, 0), T(0, 1.42, h(1.42)), .34, .15, n, poncho); m.rod(T(0, .96, h(.96) * .8), T(0, 1.04, h(1.04) * .8), .315, .29, n, GOLD); m.ball(*T(0, 1.60, h(1.6)), .125, '#8f5f40', n); m.rod(T(0, 1.63, h(1.63)), T(0, 1.86, h(1.86)), .135, .03, n, hat)
    for q in (-1, 1): e = arms or (0, .95, -.45); m.rod(T(q * .20, 1.34, h(1.34)), T(q * .12 + e[0], e[1], e[2]), .07, .05, N(far, 6, 3), poncho)
@thing('yunta', 260, .5)
def yunta(far):      # four men in a row drive their foot ploughs into the turned earth, a woman kneels with the seed
    m = M(19); g = np.random.default_rng(9)
    for i in range(4): x = -3.0 + i * 1.9; man(m, x, .2 * (i % 2), far, WEAVE[(i * 2) % 6], WEAVE[(i + 1) % 6], .55, arms=(0, 1.02, -.52)); z = .2 * (i % 2); m.rod((x + .10, -.1, z - .75), (x + .14, 1.75, z - .28), .045, .035, 5, WOOD); m.box(x + .10, .28, z - .60, .34, .07, .10, WOODD); m.quad((x, .02, z - .86), (x + .2, .02, z - .86), (x + .17, .34, z - .70), (x + .03, .34, z - .70), '#7d8288', both=True)
    sitter(m, .4, -1.9, far, GOLD, RED); [m.ball(-4.4 + i * N(far, .32, .8), .02 + .06 * g.random(), -1.05 + .22 * g.normal(), .20 + .10 * g.random(), tint('#6a4a34', g.uniform(.8, 1.15)), N(far, 6, 4), sy=.6) for i in range(N(far, 28, 11))]; return m
@thing('tejedora', 220, .6)
def tejedora(far):      # a weaver on the ground, her loom's threads run to a post; skeins in every dye hang behind her
    m = M(20); m.box(0, 0, -1.5, .12, 1.5, .12, WOODD); n = N(far, 18, 6); C = (RED, GOLD, RED, TEAL, CREAM, PINK)
    for i in range(n): x = -.42 + .84 * i / (n - 1); m.quad((x - .02, .62, .15), (x + .02, .62, .15), (x + .02, 1.22, -1.42), (x - .02, 1.22, -1.42), C[(i // 3) % 6] if not far else C[i % 6], both=True)
    [m.rod((-.55, y, z), (.55, y, z), .03, .03, 5, WOOD) for y, z in ((.62, .15), (.80, -.32), (1.22, -1.42))]; sitter(m, 0, .62, far, RED, '#2b3f78'); m.rod((-2.6, 2.0, 1.5), (2.6, 2.0, 1.5), .04, .04, 5, WOOD); [m.rod((x, 0, 1.5), (x, 2.1, 1.5), .05, .05, 5, WOODD) for x in (-2.6, 2.6)]
    D = ('#b8242c', '#e2762a', '#e2a52a', '#d8c84a', '#5a8a3a', '#1f8a86', '#2b4f96', '#5a3a7a', '#c02a66', '#efe3cc')
    for i in range(10): x = -2.3 + i * .51; m.rod((x, 2.0, 1.45), (x, 1.12, 1.45), .09, .15, N(far, 8, 4), D[i])
    [m.ball(-1.5 + i * .42, .15, -.2 + .2 * (i % 2), .15, D[(i * 3) % 10], N(far, 9, 5)) for i in range(4)]; [m.ball(1.0 + i * .36, .15, .1 - .2 * (i % 2), .15, D[(i * 3 + 1) % 10], N(far, 9, 5)) for i in range(4)]; return m
@thing('salineros', 300, .4)
def salineros(far):      # white heaps, sacks in a row, two workers with rakes, one with a sack on his back
    m = M(21)
    for x, z, r in ((-2.8, .3, .9), (-1.0, .9, 1.15), (1.3, .5, .8)): m.lathe(x, 0, z, [(r, 0), (r * .62, r * .45), (r * .22, r * .82), (.001, r * .9)], N(far, 13, 7), '#fbf8f0')
    for i in range(6): m.lathe(2.4 + (i % 3) * .55, .0, -.3 + .55 * (i // 3), [(.22, 0), (.25, .35), (.19, .62), (.10, .68), (.14, .80), (.001, .78)], N(far, 9, 5), '#f1ead9')
    man(m, -1.9, -.7, far, PINK, GOLD, .45, .3, (0, 1.0, -.5)); m.rod((-1.95, 1.0, -1.15), (-2.5, .05, -2.0), .025, .025, 4, WOOD); m.box(-2.52, .02, -2.03, .7, .14, .06, WOOD, .5); man(m, .3, -.5, far, TEAL, RED, .4, -.4, (0, 1.0, -.5)); m.rod((.35, 1.0, -.95), (.9, .05, -1.75), .025, .025, 4, WOOD); m.box(.92, .02, -1.78, .7, .14, .06, WOOD, -.4); man(m, 4.4, .2, far, BLUE, PINK, .6, 1.2); m.ball(4.55, 1.38, .22, .34, '#f1ead9', N(far, 9, 5), sy=.8); return m
@thing('choclero', 220)
def choclero(far):      # corn on the cob with cheese: a pot on the fire, a bench, two who eat
    m = M(22); toldo(m, far, 3.6, 2.6, '#1f8a86', '#f2e2b8'); m.box(0, 0, -.5, 2.6, .85, .7, ADOBE); m.box(0, .85, -.5, 2.8, .07, .85, WOOD); m.lathe(-.7, .92, -.5, [(.30, 0), (.36, .12), (.34, .42), (.38, .45), (.001, .40)], N(far, 13, 7), '#3a3a3c'); [m.rod((.1 + i * .13, .96, -.75), (.1 + i * .13, 1.0, -.38), .05, .035, 5, '#f3e6b8') for i in range(N(far, 8, 3))]; [m.box(.35 + i * .3, .92, -.18, .24, .13, .20, '#fbf6ea') for i in range(3)]
    seller(m, -.5, .45, far, GOLD, '#efe3cc'); m.box(2.9, 0, -.2, .4, .45, 1.9, WOOD); m.lathe(2.9, .45, .3, [(.26, 0), (.22, .6), (.10, .72)], N(far, 8, 5), RED); m.ball(2.9, 1.28, .3, .12, '#8f5f40', N(far, 9, 5)); return m
@thing('puente', 700, .1)
def puente(far):      # a bridge of plaited grass over the river, 34 m along x, hung with coloured cloths so that it shows
    m = M(23); L = 17.; n = N(far, 34, 10); Y = lambda x: 3.0 * (x / L) ** 2; R = lambda x: Y(x) + 1.25 + .15 * (x / L) ** 2
    for i in range(n):
        a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n
        for z in (-.62, .62): m.rod((a, Y(a), z), (b, Y(b), z), .11, .11, N(far, 6, 3), '#a88c52'); m.rod((a, R(a), z * 1.3), (b, R(b), z * 1.3), .10, .10, N(far, 6, 3), '#b89a5c'); far or m.rod((a, Y(a), z), (b, R(b), z * 1.3), .025, .025, 3, '#9a8048'); far or m.rod((b, Y(b), z), (a, R(a), z * 1.3), .025, .025, 3, '#9a8048')
        m.quad((a, Y(a) + .06, -.6), (b, Y(b) + .06, -.6), (b, Y(b) + .06, .6), (a, Y(a) + .06, .6), tint('#8a7040', .85 + .25 * (i % 2)), both=True)
        for z in (-.84, .84): c = WEAVE[i % 6]; m.quad((a + .08, R(a) - .85, z), (b - .08, R(b) - .85, z), (b - .08, R(b), z), (a + .08, R(a), z), c, both=True) if i % 2 == 0 else None
    g = np.random.default_rng(6)
    for s in (-1, 1):      # piers of fitted stone that narrow upward, steps down their back, a thatched watch-hut on each
        for k in range(7):
            y = -4 + k * 1.08; w = 5.0 - .22 * k; [m.box(s * (L + 2.2) + (i - 1) * w / 3, y, 0, w / 3 - .03, 1.06, 4.8 - .2 * k, tint(STONE, g.uniform(.80, 1.18))) for i in range(3)]
        [m.box(s * (L + 5.1 + .55 * i), -4, 0, .6, 6.6 - .62 * i, 2.6, tint(STONE, g.uniform(.85, 1.1))) for i in range(9)]
        for z in (-1.7, 1.7): m.box(s * (L + 2.4), 3.5, z, 2.6, 1.9, .45, tint(STONE, 1.08))
        X = s * (L + 2.4); [m.quad(*(lambda Q: Q)([(X - 2, 5.1, z * 2.6), (X + 2, 5.1, z * 2.6), (X + 2, 7.2, 0), (X - 2, 7.2, 0)]), tint('#a48a55', 1 if z < 0 else .85), both=True) for z in (-1, 1)]
    for i, (x, c, h) in enumerate(((-11, '#c8242e', 1.7), (-5.5, '#1f8a86', 1.6), (-4.4, '#e8a21f', 1.65), (2.5, '#b3205e', 1.6), (8, '#2b5fa8', 1.7), (9.2, '#c8242e', 1.3))):      # people going over to the festival in a row, a bright cloth on each back
        y = Y(x) + .06; m.rod((x, y, 0), (x, y + h * .52, 0), .30, .20, N(far, 9, 5), '#2a2622'); m.rod((x, y + h * .46, 0), (x, y + h * .84, 0), .27, .19, N(far, 9, 5), c); m.ball(x, y + h * .93, 0, .15, '#8f5f40', N(far, 8, 5)); m.rod((x, y + h, 0), (x, y + h * 1.06, 0), .30, .30, N(far, 10, 6), '#7a4a2c'); m.ball(x + .24, y + h * .68, 0, .24, WEAVE[i % 6], N(far, 8, 5))
    return m


@thing('adobera', 340, .6)
def adobera(far):      # a yard where mud bricks are made: rows laid flat to dry, stacks, the wet heap, a man with his mould
    m = M(27); g = np.random.default_rng(9)
    for r in range(5):
        for i in range(N(far, 13, 4)): k = N(far, 1, 3.25); m.box(-5.4 + (i + .5) * .62 * k, .02, .3 + r * .8, .52 * k, .13, .34, tint(ADOBE, g.uniform(.82, 1.12)))
    for x, n in ((4.2, 7), (5.6, 5)):
        for j in range(n): m.box(x, .13 * j + .02 * j, 1.2, 1.15 + .04 * (j % 2), .13, 2.6 - .05 * j, tint(ADOBEL, g.uniform(.84, 1.08)))
    m.lathe(4.6, -.05, 4.4, [(1.5, 0), (1.2, .4), (.6, .75), (.01, .85)], N(far, 12, 7), tint(ADOBED, .8)); x, z = 1.9, 2.6; m.rod((x, 0, z), (x, .85, z), .17, .20, N(far, 8, 5), '#3a4a6a'); m.rod((x, .8, z), (x - .1, 1.45, z - .15), .23, .19, N(far, 8, 5), '#b3303a'); m.ball(x - .14, 1.64, z - .2, .15, '#8f5f40', N(far, 8, 5)); m.rod((x - .14, 1.72, z - .2), (x - .14, 1.78, z - .2), .30, .30, N(far, 10, 6), '#d8c08a'); m.box(x - .5, .3, z - .7, .6, .16, .4, WOOD)
    return m
@thing('acequia', 200, .1)
def acequia(far):      # six metres of a narrow stone channel full of quick water
    m = M(24); g = np.random.default_rng(3)
    for s in (-1, 1): [m.box(-3 + .5 + i * 1.0, -.25, s * .34, .97, .25 + .16 + .03 * g.random(), .26, tint(STONE, g.uniform(.85, 1.15))) for i in range(6)]
    m.quad((-3, .08, -.24), (3, .08, -.24), (3, .08, .24), (-3, .08, .24), '#5f8f9a', gloss=1); far or [m.box(g.uniform(-2.8, 2.8), .085, g.uniform(-.2, .2), .3, .012, .03, '#dcebee') for _ in range(9)]; return m
for _n, _a in (('llama', ('#efe4cd', '#a9764a')), ('llamab', ('#8a5a3a', '#e9dcc4')), ('llamac', ('#d9cdb6', '#4a3a2e'))): thing(_n, 420, .8)(lambda far, a=_a: _llama(far, *a))


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}; from pack_kit import pack as squeeze; os.makedirs(P('models/vallesagrado'), exist_ok=True)
    d = {'format': T['format'], 'note': 'Valle Sagrado: tools/vallesagrado/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; f = P('models/vallesagrado/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); squeeze(f); import gzip; print(len(A), 'things', len(gzip.compress(open(f, 'rb').read(), mtime=0)) // 1024, 'kB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
