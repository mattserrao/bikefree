#!/usr/bin/env python3
"""[timanfaya treatment, 25 Dec 2026] What stands beside the road on Lanzarote, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/athens/kit.py, tools/kigali/kit.py). Fronts look out along −z, a house's front wall at z = 0.
  casa0–7 low white houses with green shutters, casona0–1 with a wooden balcony, casa_l0–3 the fishermen's, windows lit · iglesia the church with its tower of dark stone, ermita a chapel, bodega the winery's arches, bar tables under a roof of canes ·
  tapia 6 m of white garden wall, tapia_b the same under bougainvillea, tapia_p with prickly pears, porton a gate, puente the bridge over the lava, acera 6 m of pavement, plaza 10 m of the square · farol lamp, banco bench, macetas pots, fuente fountain, aloe, cardon, agave, chumbera, buganvilla, drago a dragon tree ·
  barriles casks, tinaja jars, prensa an old press, carreta cart, cesto baskets of grapes, vendimia pickers, gato cats, burro donkey · barca0–1 boats pulled up, redes nets, pescado fish drying, mesas a table by the sea · cartel_camello the camels' stop, sillas their wooden seats, guia a driver ·
  lagarto a green lizard, cangrejo white crabs, geiser a pipe-less vent of stones, valla 6 m of rope and posts, mojon a kilometre stone, mirador a look-out's wall, faro a small light · hierro an iron bird with wings of flame at the park gates        python3 tools/timanfaya/kit.py → models/timanfaya/street.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import kigali.kit as G
import athens.kit as A
from athens.kit import blooms, leaves, tint, wheel
from pittsburgh_kit import M, two, rgb
P = lambda *a: os.path.join(ROOT, *a)
A.EXTRA.clear(); A.REACH.clear(); A.FOOT.clear(); A.GLOW.clear(); EXTRA, REACH, FOOT, GLOW, thing = A.EXTRA, A.REACH, A.FOOT, A.GLOW, A.thing
G.SKINS[:] = ['#d8a07c', '#c08a62', '#a8744e', '#e0b090']; person = G.person
WHITE, CREAM, SHADE, GREEN, DARKG, BASALT, STONE, WOOD, TILE, GLASS, LIT, PINK, LEAF, EARTH = '#f4f2ec', '#ece6d8', '#d9d6cf', '#2f6b45', '#1f4a30', '#35302f', '#4a4341', '#7a5236', '#b0603e', '#28343a', '#ffc877', '#c42a78', '#4d7a34', '#6d5a48'
def both(m, *a, **k): m.quad(*a, **k, both=True)


def window(m, x, y, z, w, h, far, lit=0, green=GREEN, shut=True, bars=False):
    """a deep window in a white wall (the wall's face at z, looking out along −z)"""
    m.box(x, y - .09, z - .03, w + .26, .09, .20, WHITE); m.quad((x + w / 2, y, z - .012), (x - w / 2, y, z - .012), (x - w / 2, y + h, z - .012), (x + w / 2, y + h, z - .012), LIT if lit else GLASS, .9 if lit else 0, .4)
    t = .07
    for a, b, c, d in ((x, y + h - t, w, t), (x, y, w, t)): m.box(a, b, z - .035, c, d, .05, green)
    for q in (-1, 1): m.box(x + q * (w / 2 - t / 2), y, z - .035, t, h, .05, green)
    if not far: m.box(x, y + h * .52, z - .032, w, .045, .045, green); m.box(x, y, z - .032, .05, h, .045, green)
    if shut:
        for q in (-1, 1):
            m.box(x + q * (w * .75 + .03), y, z - .05, w * .48, h, .06, green)
            if not far: [m.box(x + q * (w * .75 + .03), y + .10 + (h - .2) * i / 7, z - .092, w * .38, .035, .03, DARKG) for i in range(7)]
def door(m, x, z, w, h, far, green=GREEN, lit=0):
    m.box(x, 0, z - .02, w + .34, h + .17, .10, BASALT); m.box(x, 0, z - .075, w, h, .06, green)
    if not far: [m.box(x + q * w / 4, .18 + r * h * .47, z - .115, w * .34, h * .36, .03, DARKG) for q in (-1, 1) for r in (0, 1)]; m.ball(x + w * .36, h * .48, z - .15, .04, '#c8a04a', 5)
    m.box(x, 0, z - .35, w + .6, .12, .7, STONE)
def chimney(m, x, y, z, far):      # the island's onion-shaped chimney
    m.box(x, y, z, .62, .9, .62, WHITE); m.lathe(x, y + .9, z, [(.36, 0), (.42, .12), (.46, .38), (.30, .72), (.10, .98), (.12, 1.1), (.001, 1.2)], 10 if not far else 6, WHITE)
    if not far: [m.box(x + math.cos(a) * .32, y + .55, z + math.sin(a) * .32, .12, .18, .12, BASALT) for a in (0, 1.57, 3.14, 4.71)]
def boug(m, x, y, z, w, h, far, seed=0, col=PINK):      # bougainvillea that pours over a wall: thousands of thin bracts over dark leaves
    R = np.random.default_rng(500 + seed); n = int(w * h * (46 if not far else 9)); s0 = .115 if not far else .27; arms = [(R.uniform(-.5, .5) * w, R.uniform(.55, 1.0) * h) for _ in range(max(3, int(w * 1.6)))]
    for i in range(n):
        ax, L = arms[i % len(arms)]; t = R.random() ** .8; u = ax * (1 - .12 * t) + R.normal() * .30 * (1 - .45 * t); yy = y + .34 - t * L; zz = z - .16 - .30 * math.sin(min(1, t * 1.3) * 2.4) * R.uniform(.35, 1); c = LEAF if R.random() < .20 + .22 * (t < .12) else col; nn = np.array([R.uniform(-.7, .7), R.uniform(-.1, .9), -1.]); nn /= np.linalg.norm(nn); a = np.cross(nn, [0, 1, .1]); a /= np.linalg.norm(a); b = np.cross(a, nn); k = s0 * R.uniform(.7, 1.3); p = np.array([x + u, yy, zz]); q = [p - a * k, p - b * k, p + a * k, p + b * k]; cc = rgb(tint(c, R.uniform(.62, 1.25))); m.add(q, [nn] * 4, cc, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
def body(m, x, z, w, h, d, far, par=.42, tone=WHITE, plinth=True):      # a white cube: soft parapet, dark foot, darker sides
    m.box(x, 0, z + d / 2, w, h, d, tone); t = .24
    for a, b, c, e in ((x, z + t / 2, w, t), (x, z + d - t / 2, w, t)): m.box(a, h, b, c, par, e, tone)
    for q in (-1, 1): m.box(x + q * (w / 2 - t / 2), h, z + d / 2, t, par, d, tone)
    if plinth: m.box(x, -.6, z + d / 2, w + .06, 1.0, d + .06, tint(BASALT, 1.05))


def casa(k, far, lit=0, green=GREEN):
    m = M(20 + k); R = np.random.default_rng(300 + k); w, d, h = [(9.5, 8, 3.5), (12, 9, 3.7), (8, 9, 3.4), (14, 8, 3.6), (10, 10, 4.0), (11, 8, 3.5), (7.5, 8, 3.6), (13, 9, 3.8)][k % 8]; tone = (WHITE, '#f7f5f0', CREAM, WHITE)[k % 4]; body(m, 0, 0, w, h, d, far, tone=tone); L = lambda: lit and R.random() < .75
    dx = (0, -3.2, 1.6, 2.2, 0, -2.6, 0, 3.0)[k % 8]; door(m, dx, 0, 1.15, 2.25, far, green); xs = [x for x in np.arange(-w / 2 + 1.7, w / 2 - 1.2, 2.75) if abs(x - dx) > 1.9]
    for x in xs: window(m, float(x), 1.05, 0, .95, 1.35, far, L(), green)
    if k % 8 in (1, 3, 7): e = w * .42; sx = -w / 2 + e / 2 if k % 8 != 7 else w / 2 - e / 2; body(m, sx, 1.6, e, h + 2.6, d - 1.8, far, tone=tone, plinth=False); window(m, sx, h + .75, 1.6, .9, 1.15, far, L(), green)      # an upper room set back
    if k % 8 in (0, 4): chimney(m, w / 2 - 1.1, h, d - 1.6, far)
    if k % 8 in (2, 5):      # a side stair to the roof
        for i in range(8 if not far else 4): n = 8 if not far else 4; m.box(w / 2 + .55, 0, .9 + (d - 2) * (i + .5) / n, 1.1, h * (i + 1) / n, (d - 2) / n, tone)
    for q in (-1, 1):      # windows on the end walls and the back, so that no side is blank
        for z in (d * .32, d * .70):
            x = q * (w / 2 + .012); m.quad((x, 1.05, z - q * .42), (x, 1.05, z + q * .42), (x, 2.3, z + q * .42), (x, 2.3, z - q * .42), LIT if L() else GLASS, .8 if lit else 0); m.box(x, 1.0, z, .07, .08, 1.1, WHITE)
            for e in (-1, 1): m.box(x + q * .02, 1.05, z + e * .66, .06, 1.25, .42, green)
    for x in np.arange(-w / 2 + 2, w / 2 - 1, 3.4): both(m, (float(x) - .4, 1.1, d + .015), (float(x) + .4, 1.1, d + .015), (float(x) + .4, 2.2, d + .015), (float(x) - .4, 2.2, d + .015), GLASS)
    if k % 8 in (3, 6): boug(m, w / 2 - 1.4, h + .3, 0, 2.6, 2.0, far, k)
    if k % 8 == 5:      # a pergola of canes
        for q in (-1, 1): m.box(dx + q * 1.9, 0, -2.3, .16, 2.6, .16, WOOD)
        m.box(dx, 2.6, -1.15, 4.4, .10, 2.7, '#a88a56'); [m.box(dx - 2.1 + .42 * i, 2.7, -1.15, .10, .08, 2.9, WOOD) for i in range(11 if not far else 4)]
    if not far: [(m.lathe(dx + q * 1.05, 0, -.42, [(.16, 0), (.24, .38), (.27, .42)], 8, TILE), leaves(m, dx + q * 1.05, .42, -.42, .27, (LEAF, PINK)[(k + q) % 2], far, n=3)) for q in (-1, 1)]
    return m
for _k in range(8): thing(f'casa{_k}', 1500, 0)(lambda far, k=_k: casa(k, far))
for _k, _g in ((0, '#2b5f94'), (1, GREEN), (2, '#2b5f94'), (3, '#2b5f94'), (4, GREEN)): thing(f'casa_l{_k}', 1500, 0, [13, '#ffc27a', .55, 2])(lambda far, k=_k, g=_g: casa((0, 3, 4, 6, 7)[k], far, 1, g))
def casona(k, far):
    m = M(40 + k); w, d, h = (15, 10, 6.6) if k == 0 else (12, 9, 6.4); body(m, 0, 0, w, h, d, far); door(m, 0, 0, 1.7, 2.7, far)
    for x in ((-5.4, -2.9, 2.9, 5.4) if k == 0 else (-3.9, 3.9)): window(m, x, 1.0, 0, 1.05, 1.5, far); window(m, x, 4.2, 0, 1.05, 1.45, far, shut=abs(x) > 3)
    bw = 4.6 if k == 0 else 5.4; m.box(0, 3.45, -.72, bw, .16, 1.44, WOOD); m.box(0, 6.25, -.75, bw + .4, .14, 1.7, WOOD); m.quad((-(bw + .7) / 2, 6.38, -1.75), (-(bw + .7) / 2, 6.95, .1), ((bw + .7) / 2, 6.95, .1), ((bw + .7) / 2, 6.38, -1.75), TILE)
    for i in range(6): m.box(-bw / 2 + .1 + (bw - .2) * i / 5, 3.6, -1.36, .13, 2.7, .13, GREEN)
    m.box(0, 4.5, -1.36, bw, .10, .12, GREEN); n = 22 if not far else 7; [m.box(-bw / 2 + bw * (i + .5) / n, 3.6, -1.36, .07, .92, .05, GREEN) for i in range(n)]; door(m, 0, .01, 0.01, .01, True); window(m, 0, 3.65, 0, 1.3, 2.2, far, shut=False)
    for q in (-1, 1):
        for y in np.arange(.4, h, .62) if not far else (): m.box(q * (w / 2 - .22), float(y), -.03, .5 if int(y / .62) % 2 else .36, .34, .10, STONE)
        for z in (2.6, 6.4):
            for y in (1.1, 4.3): x = q * (w / 2 + .012); m.quad((x, y, z - q * .45), (x, y, z + q * .45), (x, y + 1.35, z + q * .45), (x, y + 1.35, z - q * .45), GLASS); [m.box(x + q * .02, y, z + e * .72, .06, 1.35, .46, GREEN) for e in (-1, 1)]
    if k: boug(m, -w / 2 + 2, 3.3, 0, 3, 2.2, far, 3)
    return m
thing('casona0', 1800, 0)(lambda far: casona(0, far)); thing('casona1', 1800, 0)(lambda far: casona(1, far))
@thing('iglesia', 4000, 0)
def iglesia(far):      # white nave, a gable edged in dark stone, a square tower with a belfry
    m = M(50); w, d, h = 12, 22, 7.2; m.box(0, 0, d / 2, w, h, d, WHITE); m.box(0, -.6, d / 2, w + .2, 1.1, d + .2, BASALT); r = 3.0
    m.add([(w / 2, h, 0), (-w / 2, h, 0), (0, h + r, 0)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2]); m.add([(w / 2, h, d), (-w / 2, h, d), (0, h + r, d)], [(0, 0, 1)] * 3, rgb(WHITE), [0, 2, 1])
    for q in (-1, 1): both(m, (q * (w / 2 + .35), h - .15, -.3), (q * (w / 2 + .35), h - .15, d + .3), (0, h + r + .12, d + .3), (0, h + r + .12, -.3), TILE); m.rod((q * (w / 2 + .1), h - .05, -.10), (0, h + r + .05, -.10), .20, .20, 5, STONE)
    m.box(0, 0, -.06, 2.9, 4.3, .2, STONE); m.box(0, 0, -.14, 2.1, 3.5, .14, GREEN); m.lathe(0, 3.5, -.14, [(1.05, 0), (1.05, .10)], 16 if not far else 8, GREEN, axis=(0, 0, 1)); [m.box(q * .52, .3 + 1.6 * j, -.22, .7, 1.2, .05, DARKG) for q in (-1, 1) for j in (0, 1)] if not far else None
    m.ring(0, 6.6, -.06, .85, .17, 18 if not far else 8, STONE); m.lathe(0, 6.6, -.02, [(.8, 0), (.8, .03)], 14 if not far else 8, GLASS, axis=(0, 0, -1))
    tx = w / 2 + 2.4; m.box(tx, -.6, 2.6, 4.8, 12.6, 4.8, WHITE); m.box(tx, 11.8, 2.6, 5.2, .35, 5.2, STONE); m.box(tx, 12.1, 2.6, 4.4, 4.4, 4.4, WHITE); m.box(tx, 16.5, 2.6, 4.9, .35, 4.9, STONE); m.lathe(tx, 16.85, 2.6, [(2.3, 0), (2.1, .8), (1.3, 1.9), (.35, 2.6), (.12, 2.9)], 14 if not far else 7, WHITE); m.box(tx, 19.7, 2.6, .12, 1.5, .12, BASALT); m.box(tx, 20.6, 2.6, .8, .12, .12, BASALT)
    for a, b in ((0, -1), (0, 1), (1, 0), (-1, 0)):
        x, z = tx + a * 2.22, 2.6 + b * 2.22; m.box(x, 12.8, z, 1.5 if b else .08, 2.6, 1.5 if a else .08, '#2b2a2c'); m.ball(tx + a * 1.9, 14.2, 2.6 + b * 1.9, .42, '#9a7a3a', 8 if not far else 5, sy=1.1)
        for q in (-1, 1): m.box(tx + a * 2.25 + (q * 1.0 if b else 0), 12.3, 2.6 + b * 2.25 + (q * 1.0 if a else 0), .35, 3.7, .35, STONE)
    for y in np.arange(0, 12, .8) if not far else (): [m.box(tx + p * 2.32, float(y), 2.6 + q * 2.32, .5 if int(y / .8) % 2 else .34, .42, .5, STONE) for p in (-1, 1) for q in (-1, 1)]
    m.box(tx, 7.2, .17, 1.3, 1.9, .06, STONE); m.box(tx, 7.4, .12, .9, 1.5, .06, GLASS)
    for q in (-1, 1): [m.box(q * (w / 2 + .02), 3.6, z, .10, 1.7, .9, GLASS) for z in (5, 10, 15)]
    return m
@thing('ermita', 2600, 0)
def ermita(far):      # a white chapel alone in the black
    m = M(51); w, d, h = 7, 11, 4.4; m.box(0, 0, d / 2, w, h, d, WHITE); m.box(0, -.8, d / 2, w + .3, 1.2, d + .3, BASALT); r = 1.9; m.add([(w / 2, h, 0), (-w / 2, h, 0), (0, h + r, 0)], [(0, 0, -1)] * 3, rgb(WHITE), [0, 1, 2]); m.add([(w / 2, h, d), (-w / 2, h, d), (0, h + r, d)], [(0, 0, 1)] * 3, rgb(WHITE), [0, 2, 1])
    for q in (-1, 1): both(m, (q * (w / 2 + .25), h - .1, -.2), (q * (w / 2 + .25), h - .1, d + .2), (0, h + r + .1, d + .2), (0, h + r + .1, -.2), WHITE)
    door(m, 0, 0, 1.6, 2.6, far); m.box(0, h + r - .2, .3, 1.7, 1.9, .6, WHITE); m.box(0, h + r + .15, .3, .75, 1.05, .64, '#2b2a2c'); m.ball(0, h + r + .75, .3, .24, '#9a7a3a', 7); m.box(0, h + r + 1.7, .3, 1.9, .16, .7, STONE); m.box(0, h + r + 1.8, .3, .10, .9, .10, BASALT); m.box(0, h + r + 2.35, .3, .5, .10, .10, BASALT); [m.box(q * (w / 2 + .02), 1.8, z, .08, 1.2, .7, GLASS) for q in (-1, 1) for z in (3, 7)]
    for a in range(-4, 5): m.box(a * 1.5, 0, -6.4, 1.5, .85, .4, WHITE) if abs(a) > 1 else None
    return m
@thing('bodega', 2600, 0)
def bodega(far):      # a long white wine house behind an arcade, a tower room, a chimney
    m = M(52); w, d, h = 30, 11, 4.6; body(m, 0, 3.4, w, h, d, far); n = 7
    for i in range(n + 1): m.box(-w / 2 + w * i / n, 0, .35, .8, 3.0, .7, WHITE); m.box(-w / 2 + w * i / n, 0, .35, .95, .5, .85, BASALT)
    m.box(0, 4.0, .35, w + .8, .75, .75, WHITE); s = 9 if not far else 4
    for i in range(n):
        c = -w / 2 + w * (i + .5) / n; R_ = (w / n - .8) / 2
        for j in range(s): a0, a1 = math.pi * j / s, math.pi * (j + 1) / s; [both(m, (c - R_ * math.cos(a0), 2.85 + R_ * .72 * math.sin(a0), z), (c - R_ * math.cos(a1), 2.85 + R_ * .72 * math.sin(a1), z), (c - R_ * math.cos(a1), 4.05, z), (c - R_ * math.cos(a0), 4.05, z), WHITE) for z in (-.01, .71)]; m.quad((c - R_ * math.cos(a0), 2.85 + R_ * .72 * math.sin(a0), .7), (c - R_ * math.cos(a1), 2.85 + R_ * .72 * math.sin(a1), .7), (c - R_ * math.cos(a1), 2.85 + R_ * .72 * math.sin(a1), 0), (c - R_ * math.cos(a0), 2.85 + R_ * .72 * math.sin(a0), 0), SHADE)
        (door(m, c, 3.4, 1.6, 2.5, far) if i in (1, 5) else window(m, c, 1.0, 3.4, 1.1, 1.4, far))
    m.quad((-w / 2 - .4, 4.78, -.1), (-w / 2 - .4, 5.4, 3.6), (w / 2 + .4, 5.4, 3.6), (w / 2 + .4, 4.78, -.1), TILE); body(m, -9, 6, 8, 7.6, 6.5, far, plinth=False); [window(m, x, 5.6, 6, 1, 1.2, far) for x in (-10.6, -7.4)]; chimney(m, 11, h, 9, far); chimney(m, 7, h, 12, far); boug(m, 12.5, 4.6, 0, 4, 2.6, far, 1); boug(m, -13.5, 4.6, 0, 3, 2.4, far, 2)
    for q in (-1, 1): [m.quad((q * (w / 2 + .02), 1.1, z - q * .5), (q * (w / 2 + .02), 1.1, z + q * .5), (q * (w / 2 + .02), 2.5, z + q * .5), (q * (w / 2 + .02), 2.5, z - q * .5), GLASS) for z in (6, 11)]
    return m
def tapia(kind, far):      # 6 m of garden wall, white with a dark stone cap
    m = M(60 + len(kind)); m.box(0, -.9, .15, 6.02, 2.25, .32, WHITE); m.box(0, 1.35, .15, 6.04, .12, .46, tint(BASALT, 1.3))
    if kind == 'b': boug(m, .4, 1.5, 0, 4.6, 1.5, far, 2)
    if kind == 'p':
        for i, x in enumerate((-2.0, -.4, 1.5)): chum(m, x, 1.05, .9, .9 + .2 * (i % 2), far, i)
    return m
def chum(m, x, y, z, k, far, seed=0):      # a prickly pear: pads upon pads
    R = np.random.default_rng(80 + seed)
    def pad(x, y, z, r, lean, yaw, lv):
        a = np.array([math.cos(yaw), 0, math.sin(yaw)]); up = np.array([math.sin(lean) * a[0], math.cos(lean), math.sin(lean) * a[2]]); s = np.cross(up, a); s /= np.linalg.norm(s) + 1e-9; c = np.array([x, y, z]) + up * r * .95; n = 9 if not far else 6; ring = [c + (up * math.sin(t) * 1.0 + np.cross(s, up) * math.cos(t) * .72) * r for t in np.linspace(0, 6.2832, n, endpoint=False)]; col = tint('#4d6a36', .8 + .4 * R.random())
        for q in (-1, 1): v = [c + s * q * r * .16] + ring; m.add(v, [s * q] * len(v), rgb(col), [k for i in range(n) for k in ((0, 1 + i, 1 + (i + 1) % n) if q < 0 else (0, 1 + (i + 1) % n, 1 + i))])
        if lv < 2:
            for q in range(2 if lv else 3): t = .5 + .9 * q + .3 * R.random(); e = c + (up * math.sin(t + .4) + np.cross(s, up) * math.cos(t + .4) * .7) * r * .9; pad(*e, r * (.74 + .12 * R.random()), lean + (q - 1) * .35, yaw + R.uniform(-.7, .7), lv + 1)
        elif not far and R.random() < .6: m.ball(*(c + up * r * 1.05), .05 * k, '#b8324a', 5)
    pad(x, y - .1, z, .30 * k, .05, R.random() * 3, 0)
for _k in ('', 'b', 'p'): thing('tapia' + ('_' + _k if _k else ''), 700, 0)(lambda far, k=_k: tapia(k, far))
@thing('acera', 700, 0)
def acera(far):      # 6 m of pavement: pale slabs, a kerb of dark stone (its street edge at z = 0, its back at z = 4.6)
    m = M(63); m.box(0, -.5, .12, 6.02, .64, .24, tint(BASALT, 1.7)); m.box(0, -.5, 2.45, 6.02, .625, 4.4, '#b9ad99')
    if not far:
        for i in range(5):
            for j in range(4): m.quad((-3 + 1.2 * i + .02, .128, .26 + 1.09 * j), (-3 + 1.2 * i + .02, .128, 1.33 + 1.09 * j), (-3 + 1.2 * (i + 1) - .02, .128, 1.33 + 1.09 * j), (-3 + 1.2 * (i + 1) - .02, .128, .26 + 1.09 * j), tint('#c4b8a4', .92 + .16 * m.R.random()))
    return m
@thing('plaza', 900, 0)
def plaza(far):      # 10 m of the square: pale stone in frames of basalt
    m = M(62); m.box(0, -.8, 0, 10.02, .92, 10.02, '#8f8272'); n = 6 if not far else 1
    for i in range(n):
        for j in range(n): s = 9.6 / n; m.quad((-4.8 + s * i + .03, .126, -4.8 + s * j + .03), (-4.8 + s * i + .03, .126, -4.8 + s * (j + 1) - .03), (-4.8 + s * (i + 1) - .03, .126, -4.8 + s * (j + 1) - .03), (-4.8 + s * (i + 1) - .03, .126, -4.8 + s * j + .03), tint('#cbbfab', .90 + .18 * m.R.random()))
    return m
@thing('porton', 700, 0)
def porton(far): m = M(64); [m.box(q * 1.9, -.5, .2, .7, 3.4, .6, WHITE) for q in (-1, 1)]; m.box(0, 2.9, .2, 5.0, .55, .7, WHITE); m.box(0, 3.45, .2, 5.3, .14, .9, BASALT); [m.box(q * .78, 0, .2, 1.5, 2.8, .10, GREEN) for q in (-1, 1)]; [m.box(q * .78, .3 + .85 * j, .12, 1.2, .6, .05, DARKG) for q in (-1, 1) for j in range(3)] if not far else None; boug(m, 1.6, 3.7, 0, 2.6, 1.4, far, 4); return m
@thing('puente', 1400, 0)
def puente(far):      # the bridge over the burning arm: parapets laid of rough basalt, round end pillars with a fire basket, wing walls that turn away into the ground, vaults lit from below (its road runs along x)
    m = M(61); R = np.random.default_rng(6161); L = 31; n = 16 if not far else 6
    def stones(x0, z0, x1, z1, h0, h1, foot):      # a rough wall from one point to another, falling from h0 to h1
        D = math.hypot(x1 - x0, z1 - z0); u = np.array([(x1 - x0) / D, 0, (z1 - z0) / D]); v = np.array([-u[2], 0, u[0]]); rows = 4 if not far else 1; m.add(*slab(x0, z0, x1, z1, h0 - .12, h1 - .12, foot, .20))
        for r in range(rows):
            t = -.2
            while t < D - .1:
                w = R.uniform(.55, 1.15) if not far else 3.5; f = min(1, max(0, t / D)); top = h0 + (h1 - h0) * f; j_ = .10 * math.sin(t * 1.3 + r * 2); y0 = -.35 + (top + .35) * (r + (j_ if r else 0)) / rows; y1 = -.35 + (top + .35) * (r + 1 + (j_ if r < rows - 1 else 0)) / rows; e = min(D + .1, t + w); c = tint(BASALT, R.uniform(.65, 1.15))
                for sd in (-1, 1): o = .24 + R.uniform(0, .045); P = [np.array([x0, 0, z0]) + u * q + v * sd * k + [0, y, 0] for q, y, k in ((t + .05, y0 + .03, o), (e - .05, y0 + .03, o), (e - .10, y1 - .03, o - .03), (t + .10, y1 - .03, o - .03), (t, y0, .2), (e, y0, .2), (e, y1, .2), (t, y1, .2))]; m.quad(P[0], P[1], P[2], P[3], c, both=True); [m.quad(P[a_], P[b_], P[b_ + 4], P[a_ + 4], tint(BASALT, .7), both=True) for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 0))] if not far else None
                t = e
        t = 0
        while t < D:      # the coping: single stones, no two alike
            w = R.uniform(.9, 1.7) if not far else 4; e = min(D, t + w); ya, yb = (h0 + (h1 - h0) * q / D for q in (t, e)); d = .33 + R.uniform(0, .07); k = R.uniform(.12, .22); P = [np.array([x0, 0, z0]) + u * q + v * z + [0, y, 0] for q, z, y in ((t + .02, -d, ya), (e - .02, -d, yb), (e - .02, d, yb), (t + .02, d, ya), (t + .06, -d + .06, ya + k), (e - .06, -d + .06, yb + k), (e - .06, d - .06, yb + k), (t + .06, d - .06, ya + k))]; c = tint(BASALT, R.uniform(.95, 1.35)); m.quad(P[4], P[5], P[6], P[7], c, both=True); [m.quad(P[a_], P[b_], P[b_ + 4], P[a_ + 4], c, both=True) for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 0))]; t = e
    def slab(x0, z0, x1, z1, h0, h1, foot, d):
        D = math.hypot(x1 - x0, z1 - z0); v = np.array([-(z1 - z0) / D, 0, (x1 - x0) / D]) * d; V, N, I = [], [], []
        for sd in (-1, 1): b = len(V); V += [np.array([x0, foot, z0]) + v * sd, np.array([x1, foot, z1]) + v * sd, np.array([x1, h1, z1]) + v * sd, np.array([x0, h0, z0]) + v * sd]; N += [v * sd / d] * 4; I += [b, b + 1, b + 2, b, b + 2, b + 3] + [b, b + 2, b + 1, b, b + 3, b + 2]
        return V, N, rgb(tint(BASALT, .9)), I
    for q in (-1, 1):
        z = q * 4.8; stones(-L / 2, z, L / 2, z, 1.02, 1.02, -1.0)
        for e in (-1, 1): stones(e * (L / 2 + .5), z, e * (L / 2 + 9.5), q * 8.6, .95, .30, -2.6); m.lathe(e * L / 2, -4.5, z, [(1.05, 0), (.92, 4.4), (.80, 5.7), (.95, 5.75), (.95, 6.0), (.55, 6.05), (.62, 6.4), (.50, 6.42)], 12 if not far else 6, tint(BASALT, 1.35)); [m.ball(e * L / 2 + .30 * math.cos(j * 1.9) * (j > 0), 1.90 + .13 * (j == 0) + .04 * (j % 2), z + .30 * math.sin(j * 1.9) * (j > 0), .19 + .03 * (j % 3), ('#1c1513', '#e0520c', '#ff8a22', '#2a1a14', '#d03c08')[j % 5], 7 if not far else 4, (0, .55, .85, 0, .5)[j % 5], sy=.75) for j in range(9)]
        for i in range(n):      # the wall over the arch
            a_, b_ = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; f = lambda t: -4.6 + 3.7 * math.sqrt(max(0, 1 - t * t)); w = L / 2 - 1.0
            for s_ in (-.24, .24): both(m, (a_ * w, f(a_), z + s_), (b_ * w, f(b_), z + s_), (b_ * w, -.2, z + s_), (a_ * w, -.2, z + s_), tint(BASALT, R.uniform(.95, 1.35)))
    for i in range(n):      # the vault itself, red with what runs under it
        a_, b_ = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; f = lambda t: -4.6 + 3.7 * math.sqrt(max(0, 1 - t * t)); w = L / 2 - 1.0; both(m, (a_ * w, f(a_), -4.8), (b_ * w, f(b_), -4.8), (b_ * w, f(b_), 4.8), (a_ * w, f(a_), 4.8), '#8a2c12', .25)
    m.box(0, -.95, 0, L, .30, 9.4, tint(BASALT, .9)); return m
@thing('arco', 900, 0)
def arco(far): m = M(103); [m.box(q * 2.5, -.6, .2, .8, 4.0, .7, WHITE) for q in (-1, 1)]; m.box(0, 3.4, .2, 6.2, .6, .8, WHITE); m.box(0, 4.0, .2, 6.5, .14, 1.0, BASALT); [m.box(q * 2.5, -.6, .2, .9, .9, .8, BASALT) for q in (-1, 1)]; [m.box(q * 2.06, .1, -1.15 + .05, .10, 2.7, 2.1, GREEN) for q in (-1, 1)]; boug(m, 2.0, 4.1, 0, 2.6, 1.5, far, 4); return m
@thing('pista', 420, 0)
def pista(far):      # 5 m of a farm track (along x): pressed pale earth, two worn wheel lines, edges that run out into the ash
    m = M(104); R = np.random.default_rng(1040); n = 6 if not far else 2; X = np.linspace(-3.0, 3.0, n + 1); P = []
    for i, x in enumerate(X): e = [-1.95 + (R.uniform(-.28, .28) if 0 < i < n else 0), -1.55, -1.05, -.45, .45, 1.05, 1.55, 1.95 + (R.uniform(-.28, .28) if 0 < i < n else 0)]; P.append([(x, y, z) for z, y in zip(e, (-.10, .035, .05, .065, .065, .05, .035, -.10))])
    T = ('#2c2522', '#43362e', '#57473a', '#40342c', '#57473a', '#43362e', '#2c2522')
    for i in range(n):
        for k in range(7): m.quad(P[i][k], P[i][k + 1], P[i + 1][k + 1], P[i + 1][k], tint(T[k], R.uniform(.985, 1.015)))
    return m
@thing('zanja', 420, 0)
def zanja(far):      # 6 m of a straight vineyard wall: loose black stones, vines on the lee side in a furrow of ash
    m = M(102); R = np.random.default_rng(1020); n = 13 if not far else 4
    for r in range(2 if not far else 1):
        for i in range(n): w = 6.1 / n; x = -3.05 + w * (i + .5 + .3 * (r % 2)); s_ = w * R.uniform(.50, .62); m.ball(x, (.20 + .34 * r) if not far else .32, R.uniform(-.06, .06), s_, tint(BASALT, R.uniform(.6, 1.3)), 7 if not far else 4, sy=(.85 if not far else 1.0) * R.uniform(.8, 1.15))
    for i, x in enumerate((-2.0, 0, 2.0)):
        m.ball(x, -.06, 1.35, .95, '#1d1a1a', 7 if not far else 5, sy=.24); k = 15 if not far else 5
        for j in range(k): a_ = j * 2.4; rr = .72 * math.sqrt((j + .5) / k); c = ('#22381a', '#40561f', '#30481c')[j % 3]; q = (.21 if not far else .40) * R.uniform(.8, 1.2); y = .28 + .16 * R.random() + .12 * (1 - rr); X, Z = x + math.cos(a_) * rr, 1.35 + math.sin(a_) * rr; tx, tz = R.uniform(-.09, .09), R.uniform(-.09, .09); m.quad((X - q, y - tx, Z - q), (X + q, y + tx, Z - q), (X + q, y + tz, Z + q), (X - q, y - tz, Z + q), c, both=True)
    return m
@thing('farol', 420, .4, [15, '#ffd090', .9, 3.7])
def farol(far): m = M(65); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.20, 0), (.18, .35), (.07, .5), (.055, 3.3), (.09, 3.35)], s, '#22302a'); m.lathe(0, 3.38, 0, [(.10, 0), (.21, .42), (.21, .44)], 6, '#ffe2ae', .9); m.lathe(0, 3.82, 0, [(.26, 0), (.06, .22), (.001, .34)], 6, '#22302a'); return m
@thing('banco', 160)
def banco(far): m = M(66); m.box(0, 0, 0, 2.2, .46, .55, WHITE); m.box(0, .46, 0, 2.3, .07, .62, STONE); m.box(0, .46, .28, 2.2, .5, .14, WHITE); return m
@thing('macetas', 200)
def macetas(far):
    m = M(67)
    for i, (x, r) in enumerate(((-.75, .26), (-.1, .32), (.6, .24))): m.lathe(x, 0, .1 * (i % 2), [(r * .7, 0), (r, r * 1.3), (r * 1.1, r * 1.5), (r * .8, r * 1.45)], 9 if not far else 5, TILE); leaves(m, x, r * 1.4, .1 * (i % 2), r * 1.15, (PINK, LEAF, '#d8452c')[i], far, n=4)
    return m
@thing('fuente', 400)
def fuente(far): m = M(68); s = 16 if not far else 8; m.lathe(0, 0, 0, [(2.6, -.3), (2.6, .62), (2.45, .74), (2.2, .74), (2.15, .5)], s, STONE); m.lathe(0, .5, 0, [(2.16, 0), (.01, .02)], s, '#6fa3ad', 0, 1); m.lathe(0, .4, 0, [(.35, 0), (.24, 1.3), (.95, 1.62), (1.0, 1.72), (.2, 1.6), (.12, 2.3), (.2, 2.42), (.001, 2.55)], s, WHITE); [m.rod((math.cos(a) * .9, 2.05, math.sin(a) * .9), (math.cos(a) * 1.15, .55, math.sin(a) * 1.15), .02, .035, 3, '#dfeef2') for a in np.arange(0, 6.28, .785)] if not far else None; return m
def rosette(m, x, y, z, r, h, n, col, far, w=.09, tip=None):
    for i in range(n if not far else n // 2):
        a = i * 2.39996; t = (i + .5) / n; e = .25 + 1.15 * t; d = np.array([math.cos(a) * math.sin(e), math.cos(e), math.sin(a) * math.sin(e)]); s = np.array([-math.sin(a), 0, math.cos(a)]); L = r * (.7 + .4 * t); b = np.array([x, y, z]); mid = b + d * L * .5 + [0, h * .12, 0]; end = b + d * L + [0, -h * .1 * t, 0]; c = tint(col, .8 + .4 * m.R.random())
        for q in (-1, 1): v = [b - s * w * .6, b + s * w * .6, mid + s * w, end, mid - s * w]; nn = np.cross(s, d) * q; m.add(v, [nn] * 5, rgb(c), [0, 1, 2, 0, 2, 4, 4, 2, 3] if q > 0 else [0, 2, 1, 0, 4, 2, 4, 3, 2])
@thing('aloe', 170)
def aloe(far): m = M(69); [rosette(m, x, .05, z, r, .5, 18, '#6f9a6a', far, .06) for x, z, r in ((0, 0, .62), (.75, .3, .5), (-.6, .45, .52))]; [m.rod((x, .3, z), (x + .05, 1.25, z), .018, .014, 3, '#8a5a34') or m.lathe(x + .05, 1.15, z, [(.05, 0), (.07, .15), (.02, .45)], 5, '#e06a2c') for x, z in ((0, 0), (.75, .3))]; return m
@thing('agave', 260)
def agave(far): m = M(70); rosette(m, 0, .05, 0, 1.55, 1., 30, '#7d9a90', far, .16); m.rod((0, .5, 0), (.1, 6.2, 0), .085, .04, 5, '#8a8a52'); [m.rod((.08, 3.6 + .42 * i, 0), (.08 + math.cos(i * 2.4) * (1.1 - i * .12), 3.95 + .42 * i, math.sin(i * 2.4) * (1.1 - i * .12)), .025, .02, 3, '#8a8a52') or m.ball(.08 + math.cos(i * 2.4) * (1.1 - i * .12), 4.02 + .42 * i, math.sin(i * 2.4) * (1.1 - i * .12), .22, '#b0a852', 5, sy=.6) for i in range(7)]; return m
@thing('cardon', 400)
def cardon(far):      # the candelabra spurge: a crown of square green pillars
    m = M(71)
    for i in range(26 if not far else 13):
        a = i * 2.4; r = 1.15 * math.sqrt((i + .5) / 26); h = 2.7 * (1 - .35 * (r / 1.15) ** 2) * m.R.uniform(.75, 1.1); x, z = math.cos(a) * r, math.sin(a) * r; m.rod((x * .55, 0, z * .55), (x, .45, z), .075, .085, 4, '#46583a'); m.rod((x, .42, z), (x * 1.06, h, z * 1.06), .085, .07, 4, tint('#4f6a42', m.R.uniform(.8, 1.15)))
    return m
@thing('chumbera', 260)
def chumbera(far): m = M(72); [chum(m, x, 0, z, k, far, i + 5) for i, (x, z, k) in enumerate(((0, 0, 1.5), (1.1, .5, 1.1), (-1, .4, 1.25)))]; return m
@thing('buganvilla', 300)
def buganvilla(far): m = M(73); [m.rod((math.cos(a) * .1, 0, math.sin(a) * .1), (math.cos(a) * .4, 1.2, math.sin(a) * .4), .06, .04, 4, WOOD) for a in (0, 2, 4)]; [leaves(m, math.cos(a) * r, y, math.sin(a) * r, .62, c, far, n=16, thin=.7) for a, r, y, c in ((0, .5, .8, PINK), (2.1, .55, .9, PINK), (4.2, .5, .7, PINK), (1, .1, 1.4, PINK), (3, .3, 1.3, LEAF))]; return m
@thing('drago', 900, .8)
def drago(far):      # a dragon tree: a grey trunk that forks and forks, a round crown of blades
    m = M(74); m.lathe(0, 0, 0, [(.75, -.2), (.55, .4), (.44, 2.0), (.52, 2.7)], 9 if not far else 6, '#8d8478')
    for i in range(6): a = i * 1.047 + .2; b = (math.cos(a) * 1.5, 4.2, math.sin(a) * 1.5); m.rod((0, 2.4, 0), b, .27, .20, 6 if not far else 4, '#958b7e'); [(m.rod(b, (b[0] + math.cos(a + q) * .9, 5.3, b[2] + math.sin(a + q) * .9), .17, .13, 5 if not far else 3, '#9a9082'), rosette(m, b[0] + math.cos(a + q) * .9, 5.25, b[2] + math.sin(a + q) * .9, .95, .5, 20, '#5b7f5c', far, .06)) for q in (-.55, .55)]
    [rosette(m, x, 5.6, z, .95, .5, 20, '#648a62', far, .06) for x, z in ((0, 0), (.7, .6), (-.6, .5), (.1, -.8))]; return m
@thing('barriles', 220)
def barriles(far):
    m = M(75); s = 10 if not far else 6
    for x, y, z in ((-.8, .42, 0), (0, .42, 0), (.8, .42, 0), (-.4, 1.12, 0), (.4, 1.12, 0)): m.lathe(x, y, z - .5, [(.001, 0), (.33, .01), (.40, .3), (.41, .5), (.40, .7), (.33, .99), (.001, 1.0)], s, WOOD, axis=(0, 0, 1)); [m.ring(x, y, z + q, .395, .02, s, '#2f2c2a', sides=3) for q in (-.2, .2)] if not far else None
    return m
@thing('tinaja', 220)
def tinaja(far): m = M(76); [m.lathe(x, 0, z, [(.16 * k, 0), (.36 * k, .5 * k), (.38 * k, .75 * k), (.20 * k, 1.1 * k), (.23 * k, 1.18 * k), (.17 * k, 1.16 * k)], 11 if not far else 6, c) for x, z, k, c in ((0, 0, 1.1, TILE), (.85, .15, .85, '#c07a50'), (-.75, .2, .7, '#a8583a'))]; return m
@thing('prensa', 300)
def prensa(far): m = M(77); m.box(0, 0, 0, 2.6, .5, 2.6, STONE); [m.box(q * 1.0, .5, 0, .34, 3.2, .34, WOOD) for q in (-1, 1)]; m.box(0, 3.4, 0, 2.7, .4, .45, WOOD); m.lathe(0, .5, 0, [(.75, 0), (.75, 1.1)], 14 if not far else 7, '#8a6238'); m.lathe(0, 1.5, 0, [(.13, 0), (.13, 2.1)], 6, '#4a4542'); m.rod((-2.2, 3.0, -.8), (1.6, 3.0, .6), .12, .10, 5, WOOD); return m
@thing('carreta', 260, .8)
def carreta(far): m = M(78); m.box(0, .75, 0, 1.4, .10, 2.4, WOOD); [m.box(q * .68, .85, 0, .06, .5, 2.4, WOOD) for q in (-1, 1)]; [wheel(m, q * .85, .62, 0, .62, far) if False else m.ring(q * .85, .62, .1, .58, .05, 14 if not far else 8, WOOD, axis=(1, 0, 0), sides=4) for q in (-1, 1)]; [m.rod((q * .85, .62 - math.cos(a) * .56, .1 - math.sin(a) * .56), (q * .85, .62 + math.cos(a) * .56, .1 + math.sin(a) * .56), .025, .025, 3, WOOD) for q in (-1, 1) for a in np.arange(0, 3.1, .63)] if not far else None; [m.rod((q * .5, .8, -1.2), (q * .4, .55, -3.0), .05, .04, 4, WOOD) for q in (-1, 1)]; [m.ball(m.R.uniform(-.5, .5), 1.0 + m.R.uniform(0, .25), m.R.uniform(-1, 1), .22, ('#4a2a5a', '#5d8a2c', '#3a2148')[i % 3], 6 if not far else 4) for i in range(24 if not far else 8)]; return m
@thing('cesto', 160)
def cesto(far):
    m = M(79)
    for x, z in ((0, 0), (.8, .25), (-.7, .3)): m.lathe(x, 0, z, [(.24, 0), (.36, .42), (.38, .46), (.32, .42)], 9 if not far else 6, '#b08a4e'); [m.ball(x + m.R.uniform(-.2, .2), .46 + m.R.uniform(0, .10), z + m.R.uniform(-.2, .2), .10, ('#4a2a5a', '#6a3a78', '#3a2148')[i % 3], 5) for i in range(12 if not far else 3)]
    return m
@thing('vendimia', 260)
def vendimia(far): m = M(80); person(m, -.9, 0, 30, '#e8e0d0', '#5a6a7a', far, arms='fwd', hat='#d8b878', skin=1); person(m, .7, .5, -40, '#b8443a', '#4a4038', far, arms='fwd', hat='#e0c890', skin=0, skirt=1); person(m, 0, 1.6, 160, '#4a7a9a', '#3a342e', far, hat='#d8b878', skin=2); m.lathe(0, 0, .3, [(.24, 0), (.36, .42), (.38, .46), (.32, .42)], 8, '#b08a4e'); return m
def cat(m, x, z, yaw, col, far, y=0):
    n = len(m.V); m.ball(0, .17, .02, .13, col, 7 if not far else 5, sy=1.25); m.ball(0, .40, -.07, .085, col, 7 if not far else 5); [m.lathe(q * .05, .46, -.07, [(.035, 0), (.001, .07)], 4, col) for q in (-1, 1)]; m.rod((0, .06, .12), (.22, .05, .22), .03, .02, 4, col); [m.rod((q * .05, 0, -.10), (q * .05, .2, -.08), .025, .03, 4, col) for q in (-1, 1)]; a = math.radians(yaw); c, d = math.cos(a), math.sin(a)
    for i in range(n, len(m.V)): u, v, w = m.V[i]; m.V[i] = np.array([u * c + w * d + x, v + y, w * c - u * d + z])
@thing('gato', 90, .3)
def gato(far): m = M(81); cat(m, 0, 0, 20, '#c8803a', far); cat(m, .6, .3, -50, '#e8e4dc', far); cat(m, -.55, .2, 80, '#3a3634', far); return m
def barca(k, far):      # a fishing boat pulled up on the sand
    m = M(82 + k); c, c2 = (('#2f6ea8', '#f2efe6'), ('#c23a2c', '#f2efe6'), ('#2f7a4c', '#f0c83a'))[k % 3]; n = 9 if not far else 5; L = 5.6; st = []
    for i in range(n): t = i / (n - 1) * 2 - 1; b = (1 - abs(t) ** 2.6) ** .6 if t < 0 else (1 - t ** 3 * .45); sh = .35 * t * t; st.append((t * L / 2, max(.03, b * .95), sh))
    for (z0, b0, s0), (z1, b1, s1) in zip(st, st[1:]):
        for q in (-1, 1): both(m, (0, .05 + s0 * .5, z0), (0, .05 + s1 * .5, z1), (q * b1 * .8, .45 + s1 * .7, z1), (q * b0 * .8, .45 + s0 * .7, z0), c); both(m, (q * b0 * .8, .45 + s0 * .7, z0), (q * b1 * .8, .45 + s1 * .7, z1), (q * b1, .95 + s1, z1), (q * b0, .95 + s0, z0), c2 if not far else c); m.rod((q * b0, .97 + s0, z0), (q * b1, .97 + s1, z1), .04, .04, 3, WOOD)
    both(m, (-.95 * .75, .05, L / 2), (.95 * .75, .05, L / 2), (.6, 1.3, L / 2), (-.6, 1.3, L / 2), c); [m.box(0, .72, z, 1.6, .07, .28, WOOD) for z in (-1, .4, 1.6)]; m.rod((-.9, .85, -1.6), (.7, 1.0, 1.9), .03, .03, 4, '#c8a878'); return m
thing('barca0', 420, 1.2)(lambda far: barca(0, far)); thing('barca1', 420, 1.2)(lambda far: barca(1, far)); thing('barca2', 420, 1.2)(lambda far: barca(2, far))
@thing('redes', 160)
def redes(far): m = M(86); [m.ball(x, .12, z, .5, c, 8 if not far else 5, sy=.45) for x, z, c in ((0, 0, '#3a7a6a'), (.7, .2, '#2f6a5c'), (-.6, .3, '#44887a'))]; [m.ball(m.R.uniform(-1, 1), .3, m.R.uniform(-.3, .5), .08, '#e8a03a', 5) for _ in range(9 if not far else 3)]; m.box(1.5, 0, 0, .7, .4, .5, WOOD); return m
@thing('pescado', 220)
def pescado(far): m = M(87); [m.rod((x, 0, 0), (x, 2.0, 0), .05, .05, 4, WOOD) for x in (-2.2, 0, 2.2)]; [m.rod((-2.2, y, 0), (2.2, y, 0), .012, .012, 3, '#d8d0c0') for y in (1.9, 1.35)]; [m.quad((x - .06, y, 0), (x + .06, y, 0), (x + .10, y - .38, .03), (x - .10, y - .38, .03), '#c8b89a', both=True) for x in np.arange(-2, 2.1, .32 if not far else .9) for y in (1.88, 1.33)]; return m
@thing('mesas', 300, .8, [9, '#ffc27a', .6, 2.6])
def mesas(far):      # tables by the sea, a cane roof, a string of bulbs
    m = M(88); [m.box(x, 0, z, .14, 2.7, .14, WOOD) for x in (-4, 0, 4) for z in (-1.8, 1.8)]; m.box(0, 2.7, 0, 8.6, .10, 4.4, '#a88a56'); [m.box(-4.1 + .55 * i, 2.8, 0, .09, .07, 4.6, WOOD) for i in range(16 if not far else 5)]
    for i, x in enumerate((-2.7, 0, 2.7)): m.box(x, .72, 0, 1.0, .05, 1.0, WHITE); m.rod((x, 0, 0), (x, .72, 0), .05, .05, 4, '#5a5a5a'); [m.box(x + q * .85, .42, 0, .42, .05, .42, '#2b5f94') or m.box(x + q * 1.05, .42, 0, .05, .5, .42, '#2b5f94') for q in (-1, 1)]; person(m, x + .85, .02, 90, ('#e8e0d0', '#c8443a', '#3a6a9a')[i], '#3a3f4a', far, sit=1, skin=i); i != 1 and person(m, x - .85, .02, -90, ('#d8a03a', '#fff', '#5a8a6a')[i], '#5a4a3a', far, sit=1, skin=i + 1); m.lathe(x, .77, 0, [(.05, 0), (.05, .14)], 6, LIT, 1)
    [m.ball(-4 + .8 * i, 2.52 - .10 * math.sin(i * 1.57), -2.0, .07, LIT, 5, 1) for i in range(11)]; return m
@thing('cartel_camello', 300)
def cartel_camello(far):      # the camels' stop: a board with a camel on it
    m = M(89); [m.box(q * 1.1, 0, 0, .14, 2.6, .14, WOOD) for q in (-1, 1)]; m.box(0, 1.3, 0, 2.7, 1.5, .10, '#e8d8b4'); c = '#6a3a22'; f = lambda x, y, w, h: m.box(x, y, -.065, w, h, .03, c); f(0, 1.95, 1.0, .30); f(-.05, 2.2, .40, .25); f(.62, 2.0, .12, .5); f(.74, 2.42, .30, .13); [f(x, 1.5, .09, .5) for x in (-.42, -.28, .30, .44)]; return m
@thing('sillas', 160)
def sillas(far): m = M(90); [(m.box(x, .45, 0, .8, .06, .6, WOOD), m.box(x, .45, .3, .8, .7, .06, WOOD), [m.box(x + q * .38, .5, 0, .05, .35, .6, '#a5382c') for q in (-1, 1)], [m.box(x + q * .34, 0, z, .06, .45, .06, WOOD) for q in (-1, 1) for z in (-.25, .25)]) for x in (-1.1, 0, 1.1)]; return m
@thing('guia', 240)
def guia(far): m = M(91); person(m, 0, 0, 0, '#e8e2d2', '#4a4038', far, hat='#d8c49a', skin=2, vest='#2f4a3a', arms='down'); m.rod((.3, 0, -.15), (.42, 1.7, -.2), .02, .02, 4, WOOD); return m
@thing('lagarto', 120, .3)
def lagarto(far):      # a green lizard, larger than life, on a warm stone
    m = M(92); c, c2 = '#4c5c30', '#66723a'; m.lathe(0, -.4, 0, [(1.15, 0), (1.05, .5), (.7, .78), (.1, .86)], 9 if not far else 6, '#4a4341'); pts = [(-1.0, .50, .5), (-.55, .60, .28), (-.1, .62, .05), (.32, .64, -.12), (.62, .72, -.22), (.85, .74, -.30)]; rr = [.03, .09, .15, .15, .10, .11]
    for (a, b), (r0, r1) in zip(zip(pts, pts[1:]), zip(rr, rr[1:])): m.rod(a, b, r0, r1, 8 if not far else 5, c)
    m.ball(.92, .76, -.33, .13, c2, 8 if not far else 5, sy=.75); m.lathe(.92, .76, -.33, [(.12, 0), (.02, .22)], 6, c2, axis=(.9, -.05, -.35)); [m.ball(.95 + q * .0, .84, -.33 + q * .09, .03, '#1a1a14', 5) for q in (-1, 1)]; [m.ball(p[0], p[1] + r * .9, p[2], .05, '#2f7ac0', 5) for p, r in list(zip(pts, rr))[1:5]]
    for x, z, q in ((.42, -.12, 1), (.42, -.12, -1), (-.2, .1, 1), (-.2, .1, -1)): m.rod((x, .60, z), (x + .12, .56, z + q * .30), .045, .035, 4, c); m.rod((x + .12, .56, z + q * .30), (x + .28, .44, z + q * .36), .035, .03, 4, c)
    return m
@thing('cangrejo', 110, 0)
def cangrejo(far):      # the blind white crabs of the lake, larger than life
    m = M(93); c = '#f4f0e8'
    for x, z, yaw, k in ((0, 0, .3, 1.), (.9, .5, 2.0, .8), (-.8, .4, 4.0, .85), (.3, 1.2, 1.2, .7), (-.4, -.6, 5.2, .75), (1.5, -.3, 3.1, .7)):
        ca, sa = math.cos(yaw), math.sin(yaw); T = lambda u, y, w: (x + (u * ca + w * sa) * k, y * k, z + (w * ca - u * sa) * k); m.ball(*T(0, .13, 0), .16 * k, c, 8 if not far else 5, .35, sy=.55)
        for q in (-1, 1):
            [(m.rod(T(q * .1, .12, w), T(q * .34, .2, w * 1.5), .02 * k, .016 * k, 3, c), m.rod(T(q * .34, .2, w * 1.5), T(q * .48, .0, w * 1.9), .016 * k, .01 * k, 3, c)) for w in (-.05, .04, .13)]; m.rod(T(q * .1, .12, -.12), T(q * .22, .16, -.36), .03 * k, .03 * k, 4, c); m.ball(*T(q * .20, .17, -.44), .065 * k, c, 5, .35)
    return m
@thing('valla', 260)
def valla(far): m = M(94); [m.box(x, -.3, 0, .12, 1.25, .12, WOOD) for x in (-3, 0)]; [[m.rod((x0 + 3 * i / 4, y - .22 * math.sin(math.pi * i / 4), 0), (x0 + 3 * (i + 1) / 4, y - .22 * math.sin(math.pi * (i + 1) / 4), 0), .022, .022, 3, '#c8b48a') for i in range(4)] for x0 in (-3, 0) for y in (.86, .5)]; return m
@thing('mojon', 160)
def mojon(far): m = M(95); m.box(0, 0, 0, .5, .75, .3, WHITE); m.lathe(0, .75, .15, [(.25, 0), (.25, .30)], 10 if not far else 6, '#c23a2c', axis=(0, 0, -1)); return m
@thing('mirador', 500, 0)
def mirador(far):      # a look-out: a curved wall of dark stone, a white top, a bench
    m = M(96); n = 11 if not far else 7
    for i in range(n): a = -.62 + 1.24 * i / (n - 1); x, z = math.sin(a) * 11, 11 - math.cos(a) * 11; m.box(x, -1.2, z, 13.9 / n, 2.05, .5, tint(BASALT, 1.0 + .3 * m.R.random()), yaw=-a); m.box(x, .85, z, 14.1 / n, .12, .62, WHITE, yaw=-a)
    return m
@thing('hierro', 500)
def hierro(far):      # a bird of iron with wings of flame
    m = M(97); m.lathe(0, 0, 0, [(.9, -.2), (.8, .7), (.35, .95)], 8 if not far else 5, BASALT); m.rod((0, .9, 0), (0, 2.5, 0), .07, .06, 5, '#1c1a1a'); m.ball(0, 2.75, 0, .32, '#1c1a1a', 8, sy=1.3); m.rod((0, 3.05, 0), (.05, 3.45, -.25), .08, .05, 5, '#1c1a1a'); m.lathe(.06, 3.5, -.3, [(.09, 0), (.01, .35)], 5, '#1c1a1a', axis=(0, -.1, -1))
    for q in (-1, 1): [m.rod((q * .2, 2.7, 0), (q * (1.2 + .12 * i), 2.5 + .42 * i, .1 * i), .05, .015, 4, ('#1c1a1a', '#6a2a1a')[i % 2]) for i in range(6 if not far else 3)]
    return m
@thing('burro', 260, .7)
def burro(far): m = M(98); c = '#8a7a6c'; m.lathe(0, .95, -.65, [(.05, 0), (.27, .12), (.30, .6), (.28, 1.2), (.05, 1.35)], 8 if not far else 5, c, axis=(0, 0, 1)); m.rod((0, 1.1, -.55), (0, 1.55, -1.0), .17, .13, 6, c); m.rod((0, 1.6, -.95), (0, 1.35, -1.45), .14, .08, 6, c); [m.lathe(q * .08, 1.65, -.98, [(.05, 0), (.06, .15), (.001, .36)], 4, c) for q in (-1, 1)]; [m.rod((q * .16, .9, z), (q * .16, 0, z), .07, .045, 5, c) for q in (-1, 1) for z in (-.45, .5)]; [m.lathe(q * .42, .72, 0, [(.2, 0), (.26, .4), (.27, .45)], 8, '#b08a4e') or [m.ball(q * .42 + m.R.uniform(-.1, .1), 1.2, m.R.uniform(-.12, .12), .09, '#4a2a5a', 5) for _ in range(5)] for q in (-1, 1)]; m.rod((0, 1.05, .68), (0, .5, .85), .03, .04, 4, '#4a4038'); return m


@thing('molino', 3000, 0)
def molino(far):      # a white windmill: a round tower, a cap of dark boards, six lattice sails hung with canvas
    m = M(99); s = 20 if not far else 9; m.lathe(0, -.8, 0, [(3.5, 0), (3.45, 1.2), (3.3, 1.25), (2.55, 9.2), (2.7, 9.25), (2.7, 9.6), (2.4, 9.65)], s, WHITE); m.lathe(0, -.8, 0, [(3.56, 0), (3.52, 1.2), (3.3, 1.24)], s, BASALT); m.lathe(0, 8.8, 0, [(2.95, 0), (2.75, .5), (1.5, 2.2), (.25, 3.3), (.001, 3.6)], s, '#5a4334')
    for y, a in ((0, 0), (3.6, .5), (3.6, -1.1), (6.3, 0)): r = 3.42 - .096 * (y + .8) if y else 3.42; w, h = (1.25, 2.3) if not y else (.8, 1.0); dx, dz = math.sin(a), -math.cos(a); px, pz = math.cos(a), math.sin(a); both(m, *[(dx * (r + .10) + px * q * w / 2, y + v, dz * (r + .10) + pz * q * w / 2) for q, v in ((-1, .1), (1, .1), (1, h), (-1, h))], GREEN if not y or a else GLASS)
    cz, cy = -3.35, 10.1; m.rod((0, cy, -1.5), (0, cy, cz - .4), .22, .20, 7 if not far else 5, WOOD); m.ball(0, cy, cz - .3, .36, WOOD, 8 if not far else 5)
    for i in range(6):
        a = i * math.pi / 3 + .26; u = np.array([math.cos(a), math.sin(a), 0]); v = np.array([-math.sin(a), math.cos(a), 0]); o = np.array([0, cy, cz]); f = lambda p, q: tuple(o + u * p + v * q); m.rod(f(.2, 0), f(5.9, 0), .085, .05, 5 if not far else 3, WOOD); both(m, f(1.2, .06), f(5.6, .06), f(5.6, 1.35), f(1.2, .95), '#e6dfcd' if i % 2 == 0 else '#d6ccb4')
        if not far: [m.rod(f(1.2 + .73 * k, -.12), f(1.2 + .73 * k, 1.0 + .065 * k), .028, .028, 3, WOOD) for k in range(7)]; m.rod(f(1.2, .98), f(5.6, 1.38), .03, .03, 3, WOOD)
    m.rod((0, 10.4, 2.0), (0, 1.2, 6.4), .12, .10, 5, WOOD); return m
@thing('faro', 5200, 0, [16, '#ffe2a8', 1.2, 41])
def faro(far):      # the lighthouse of the last cape: a tall slim tower, two balconies, a lamp that burns
    m = M(101); s = 24 if not far else 10; body(m, 0, 4, 16, 4.6, 9, far); [window(m, x, 1.1, 4, 1.0, 1.4, far, 1) for x in (-5.6, 5.6)]; m.lathe(0, -.8, 0, [(4.6, 0), (4.5, 5.6), (4.7, 5.7), (4.7, 6.1), (3.7, 6.2), (2.35, 35.5), (3.5, 36.3), (3.6, 36.9), (.01, 36.95)], s, WHITE); [m.lathe(0, y - .8, 0, [(a + .03, 0), (a - .07, 1.7)], s, STONE) for y, a in ((12.6, 3.42), (20.6, 3.05), (28.6, 2.68))]
    m.lathe(0, 36.1, 0, [(2.0, 0), (1.9, 2.4), (2.6, 2.7), (2.6, 3.0), (.01, 3.05)], s, WHITE); m.lathe(0, 39.1, 0, [(1.25, 0), (1.25, 2.2)], 12 if not far else 7, '#ffe6b0', 1); m.lathe(0, 41.3, 0, [(1.6, 0), (1.3, .7), (.3, 1.4), (.001, 1.6)], 12 if not far else 7, '#5a4334'); [m.rod((math.cos(a) * 1.3, 39.1, math.sin(a) * 1.3), (math.cos(a) * 1.3, 41.3, math.sin(a) * 1.3), .05, .05, 3, BASALT) for a in np.arange(0, 6.28, .785)]
    for y, r in ((36.15, 3.5), (39.15, 2.5)): m.ring(0, y + 1.0, 0, r, .05, s, BASALT, axis=(0, 1, 0), sides=3); [m.rod((math.cos(a) * r, y, math.sin(a) * r), (math.cos(a) * r, y + 1.0, math.sin(a) * r), .035, .035, 3, BASALT) for a in np.linspace(0, 6.28, s, endpoint=False)]
    for y in (8, 15, 22, 30): q = 3.72 - .046 * (y - 5); m.box(0, y, -q, .7, 1.2, .16, GLASS)
    door(m, 0, -4.55, 1.3, 2.4, far); return m
@thing('islote', 4200, 0, [26, '#ffb469', 1.1, 3.2])
def islote(far):      # the round house on the hot hill: walls of dark stone, a ring of lit glass, people at the rail and the oven over the volcano's own heat
    m = M(100); s = 40 if not far else 16; R0 = 9.5; tone = tint(BASALT, 1.25); m.lathe(0, -1.6, 0, [(R0 + 3.2, 0), (R0 + 3.0, 2.0), (R0 + 2.4, 2.1), (.01, 2.1)], s, tone); m.lathe(0, .5, 0, [(R0, 0), (R0, 1.0)], s, tone); [m.quad(*[(math.cos(a) * (R0 - .1), y, math.sin(a) * (R0 - .1)) for a, y in ((a0, 1.5), (a1, 1.5), (a1, 3.7), (a0, 3.7))], ('#ffb060', '#f09a48', '#ffc27a', '#d8803a', '#ffb868')[(i * 7) % 5], (.42, .30, .5, .2, .36)[(i * 7) % 5], both=True) for i in range(s) for a0, a1 in ((i / s * 6.2832, (i + 1) / s * 6.2832),)]; m.lathe(0, 3.7, 0, [(R0 - .6, .02), (R0 + 1.5, .10), (R0 + 1.6, .2), (R0 + 1.5, .55), (.01, 1.3)], s, CREAM); m.lathe(0, 3.68, 0, [(R0 + 1.45, .1), (R0 - .3, 0)], s, '#c8a070'); m.lathe(0, 4.8, 0, [(3.0, 0), (2.9, 1.3), (3.2, 1.4), (.01, 1.9)], s, WHITE)
    for i in range(s): a = i / s * 6.2832; m.box(math.cos(a) * R0, 1.4, math.sin(a) * R0, .16, 2.4, .16, tone)
    m.ring(0, 2.9, 0, R0, .05, s, tone, axis=(0, 1, 0), sides=4)
    for i in range(s): a = i / s * 6.2832; b = (i + 1) / s * 6.2832; m.rod((math.cos(a) * (R0 + 2.7), 1.35, math.sin(a) * (R0 + 2.7)), (math.cos(b) * (R0 + 2.7), 1.35, math.sin(b) * (R0 + 2.7)), .05, .05, 4, '#3a3433'); m.rod((math.cos(a) * (R0 + 2.7), .5, math.sin(a) * (R0 + 2.7)), (math.cos(a) * (R0 + 2.7), 1.35, math.sin(a) * (R0 + 2.7)), .035, .035, 3, '#3a3433')
    for k, (a, c) in enumerate(((-1.9, '#c8443a'), (-1.72, '#e8e0d0'), (-1.3, '#3a6a9a'), (-1.0, '#d8a03a'), (-2.4, '#5a8a5a'))): n = len(m.V); person(m, math.cos(a) * (R0 + 1.9), math.sin(a) * (R0 + 1.9), math.degrees(a) + 90, c, '#3a3f4a', far, skin=k % 4); m.V[n:] = [np.array([v[0], v[1] + .5, v[2]]) for v in m.V[n:]]
    ox = -R0 - 7; m.lathe(ox, -.6, -3, [(2.3, 0), (2.1, 1.5), (1.7, 1.55)], 16 if not far else 8, tone); m.lathe(ox, .9, -3, [(1.7, 0), (.01, .02)], 16 if not far else 8, '#ff7a2a', 1); [m.rod((ox - 1.7 + .34 * i, 1.02, -4.6), (ox - 1.7 + .34 * i, 1.02, -1.4), .03, .03, 3, '#1a1817') for i in range(11 if not far else 4)]; person(m, ox + 2.8, -3.4, 90, '#f2efe6', '#2a2a2e', far, arms='fwd', skin=1); return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); K = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': T['format'], 'note': 'Lanzarote: tools/timanfaya/kit.py', 'sheet': T['sheet'], 'assets': K, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/timanfaya/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(base64.b64decode(q['j' if 'j' in q else 'i'])) // 6 for q in L] for n, L in K.items()})


if __name__ == '__main__': main()
