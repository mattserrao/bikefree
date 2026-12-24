#!/usr/bin/env python3
"""[hunza treatment, 24 Dec 2026] What stands beside the Karakoram road, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): Gulmit's houses and shops of stone and
mud plaster with flat roofs, dry-stone walls, charpoys and tea tables, apricots on trays, firewood, sacks, a game of cricket, yaks, goats, the owl rock, blocks of moraine, boats on the lake. Lettering is invented; no real firm's.
  python3 tools/hunza/street_kit.py [-v]      → models/hunza/street.json      a model's front is −z; y up; metres; a house's front wall stands on its own origin and it runs back from there"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, face, tint
from hunza.small import person
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
MUD, MUD2, LIME, STONE, STONE2, BEAM, DARK, EARTH = '#bfa585', '#b09673', '#ddd2bc', '#a89a85', '#938672', '#5a4330', '#241f1b', '#b8a384'
APRICOT = ('#e08a2e', '#d9772a', '#eba046')


def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def plane(m, o, u, w, h, col, seed=0, laid=0., far=False, joint=None):
    """A wall standing on o, w long the way u (east, north on the plan: x, z), h high, looking to the left of u; laid > 0: in courses of rough stone, each its own tone."""
    o, u = np.array(o, float), np.array([u[0], 0, u[1]], float); n = (-u[2], 0, u[0]); n = tuple(-np.array(n)); c = rgb(col); R = np.random.default_rng(seed); q = lambda a, b, y0, y1, k: m.add([tuple(o + u * a + (0, y0, 0)), tuple(o + u * b + (0, y0, 0)), tuple(o + u * b + (0, y1, 0)), tuple(o + u * a + (0, y1, 0))], [n] * 4, k, [0, 2, 1, 0, 3, 2] if joint is None else [0, 1, 2, 0, 2, 3])
    if not laid or far: q(0, w, 0, h, c * (.96 if laid else 1)); return
    rows = max(1, round(h / .27))
    for r in range(rows):
        y0, y1 = r * h / rows, (r + 1) * h / rows; x = -R.uniform(0, .5); 
        while x < w: b = x + R.uniform(.30, .72); q(max(0, x), min(w, b), y0, y1, c * R.uniform(1 - laid * .62, 1 + laid * .5)); x = b


def body(m, w, d, y, h, col, laid, far, seed):
    """four walls, from the front corner at −w/2 round: front −z, right, back, left"""
    a, b = w / 2, d; plane(m, (-a, y, 0), (1, 0), w, h, col, seed, laid, far); plane(m, (a, y, 0), (0, 1), d, h, tint(col, .95), seed + 1, laid, far); plane(m, (a, y, b), (-1, 0), w, h, tint(col, .92), seed + 2, laid, True); plane(m, (-a, y, b), (0, -1), d, h, tint(col, .95), seed + 3, laid, far)


def window(m, x, y, w, h, col, far, z=-.02, deep=True):
    face(m, x - w / 2 - .09, x + w / 2 + .09, y - .09, y + h + .09, z - .03, col); face(m, x - w / 2, x + w / 2, y, y + h, z - .04, '#3d4a50', gloss=.5)
    if not far: m.box(x, y, z - .05, .05, h, .04, col); m.box(x, y + h * .55, z - .05, w, .045, .04, col); m.box(x, y - .16, z - .08, w + .34, .08, .2, STONE)


def door(m, x, y, w, h, col, far, z=-.02):
    face(m, x - w / 2 - .1, x + w / 2 + .1, y, y + h + .12, z - .03, BEAM); face(m, x - w / 2, x + w / 2, y, y + h, z - .05, col)
    if not far: m.box(x, y, z - .06, .035, h, .02, tint(col, .6)); [m.box(x + q * w / 4, y + v * h, z - .06, w * .34, h * .30, .02, tint(col, .82)) for q in (-1, 1) for v in (.12, .55)]


def roof(m, w, d, y, far, seed, over=.34):
    """a flat roof of earth on poplar beams, their ends showing"""
    m.box(0, y, d / 2, w + over, .30, d + over, '#a58f72'); m.box(0, y + .30, d / 2, w + over - .1, .06, d + over - .1, EARTH)
    if not far: [m.box(x, y - .20, -.24, .15, .15, .5, BEAM) for x in np.arange(-w / 2 + .35, w / 2 - .2, .72)]


def goods(m, x0, x1, y0, y1, far, seed):
    """a shop's inside, seen through its open front: dark, with shelves of bright things"""
    face(m, x0, x1, y0, y1, -.03, DARK); R = np.random.default_rng(seed); C = ('#9a4a38', '#b8923f', '#4a6a7c', '#c4b698', '#5a7253', '#a8683a', '#7a5a46')
    if far: face(m, x0 + .2, x1 - .2, y0 + .7, y1 - .5, -.04, '#7a5a42'); return
    for r in range(3):
        y = y0 + 1.02 + r * .42; m.box((x0 + x1) / 2, y - .05, -.05, x1 - x0 - .1, .035, .05, '#6a4e34'); x = x0 + .14
        while x < x1 - .3:      # a run of one kind of tin or jar, then the next
            q, h, k, c = R.uniform(.10, .17), R.uniform(.14, .27), int(R.integers(2, 6)), tint(C[R.integers(7)], R.uniform(.6, .9))
            for _ in range(k):
                if x + q < x1 - .1: face(m, x, x + q * .86, y, y + h, -.07, c); face(m, x, x + q * .86, y + h * .3, y + h * .62, -.075, tint(c, 1.35)); x += q
            x += R.uniform(.05, .22)
    x = x0 + .32      # baskets and sacks on the sill, heaped
    while x < x1 - .2: c = ('#d08a34', '#b98a4a', '#a4552f', '#8a9a54', '#d9c08a')[R.integers(5)]; m.lathe(x, y0 + .36, -.16, [(.15, 0), (.20, .20)], 8, '#9a7646'); m.ball(x, y0 + .55, -.16, .18, c, 7, sy=.55); x += .50


def awning(m, x0, x1, y, col, col2, far, out=1.7):
    n = 1 if far else max(2, round((x1 - x0) / .5))
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; m.quad((a, y, -.05), (a, y - .55, -out), (b, y - .55, -out), (b, y, -.05), col if i % 2 == 0 else col2, both=True)
    for x in (x0 + .05, x1 - .05): m.rod((x, 0, -out + .08), (x, y - .56, -out + .08), .04, .04, 4 if far else 6, BEAM)


def sign(m, t, x, y, w, col, ink, far, z=-.14, h=.62):
    m.box(x, y, z + .04, w, h, .1, col)
    if not far: write(m, t, x, y + h * .2, z - .03, h * .58, ink, most=w * .88)


def clutter(m, w, d, y, far, k):
    """what lies on a roof: apricots drying on cloths, hay, a tank, firewood"""
    R = np.random.default_rng(k + 50); y += .37
    if k % 3 == 0:
        for i in range(3): x = -w / 2 + 1.1 + i * (w - 2) / 3; m.box(x, y, 1.5, 1.35, .05, 1.9, '#d8cbb0'); m.box(x, y + .04, 1.5, 1.2, .05, 1.75, APRICOT[i % 3])
    if k % 3 == 1: m.lathe(w * .22, y, d * .6, [(.62, 0), (.64, .9), (.6, 1.15), (.2, 1.28), (.001, 1.3)], 8 if far else 14, '#3a6ea0')
    if k % 3 == 2:
        for i in range(2 if far else 5): m.ball(-w * .22 + R.uniform(-.7, .7), y + .4, d * .55 + R.uniform(-.7, .7), R.uniform(.6, .85), tint('#c9a95a', R.uniform(.88, 1.08)), 6 if far else 8, sy=.75)


def shop(k):
    #   w, d, storeys, wall below, laid, wall above, wood, what: s shop front, d house door, v veranda above
    A = [(7.4, 6.2, 1, STONE, .16, None, '#2f7a8c', 's', 'GENERAL STORE', '#1f5a6a', '#f2ead8', ('#c8452e', '#efe6d2')), (6.4, 6.4, 2, STONE, .16, MUD, '#3a7a52', 'sv', 'DRY FRUIT', '#d9a23a', '#3a2a1c', ('#d9a23a', '#efe6d2')),
         (8.6, 7.0, 2, STONE2, .14, LIME, '#2a5f9a', 'dv', 'GUESTHOUSE', '#2a5f9a', '#f4efe2', None), (5.8, 6.0, 1, MUD, 0, None, '#a8432f', 's', 'CHAI', '#a8432f', '#f4efe2', ('#2f7a5a', '#efe6d2')),
         (7.8, 6.6, 1, STONE, .18, None, '#2a5f9a', 'dd', None, None, None, None), (6.8, 6.2, 2, MUD2, 0, MUD, '#7a5a3a', 'sw', 'BAKERY', '#efe2c2', '#7a3a22', ('#7a3a22', '#e8d9ba')),
         (9.2, 6.8, 1, LIME, 0, None, '#3a7a52', 'sd', 'WOOL AND FELT', '#5a3a5a', '#f2e6d8', ('#5a3a5a', '#e8dcc8')), (7.0, 6.4, 2, STONE, .17, STONE, '#a8432f', 'dw', None, None, None, None),
         (6.2, 6.0, 1, MUD, 0, None, '#2f7a8c', 's', 'TYRES', '#e2b23c', '#22252a', None), (8.0, 6.8, 2, LIME, 0, LIME, '#a8432f', 'sv', 'KARAKORAM TEA HOUSE', '#1f6a4a', '#f4efe2', ('#1f6a4a', '#efe6d2'))][k]
    def f(far):
        w, d, st, c0, laid, c1, wood, what, text, board, ink, cloth = A; m = M(20 + k); H = 3.05; m.box(0, -1.3, d / 2, w + .24, 1.42, d + .24, STONE2); body(m, w, d, .1, H, c0, laid, far, k * 7); L, Rr = -w / 2, w / 2
        if 's' in what:
            x0, x1 = L + .55, Rr - (2.0 if what[0] == 's' else .6); goods(m, x0, x1, .35, 2.45, far, k); m.box((x0 + x1) / 2, .1, -.18, x1 - x0 + .1, .62, .5, tint(wood, .85)); door(m, Rr - 1.02, .1, .95, 2.05, wood, far)
            for x in (x0, x1): m.box(x, .1, -.06, .13, 2.45, .14, BEAM)
            if cloth: awning(m, x0 - .2, x1 + .2, 2.80, *cloth, far)
            if text: sign(m, text, (x0 + x1) / 2, 2.50 if not cloth else 2.96, min(w - .5, x1 - x0 + .9), board, ink, far, z=-.42 if cloth else -.16, h=.62)
        else:
            door(m, 0 if what[0] == 'd' and what != 'dd' else -1.0, .1, 1.05, 2.1, wood, far)
            for x in ((-w * .33, w * .33) if what != 'dd' else (-w * .36, w * .12, w * .34)): window(m, x, 1.05, .95, 1.05, wood, far)
            if text: sign(m, text, 0, 2.52, w * .62, board, ink, far)
        if what == 'sd': window(m, Rr - 2.4, 1.0, .8, 1.05, wood, far)
        for q in (-1, 1): face_side(m, q, w, d, 1.15, wood, far)
        y = H + .1
        if st == 2:
            m.box(0, y - .02, d / 2, w + .5, .22, d + .3, BEAM); body(m, w - .1, d, y + .2, 2.7, c1, laid if c1 == STONE else 0, far, k * 7 + 4)
            for x in np.linspace(-w / 2 + 1.1, w / 2 - 1.1, 3 if w > 6.6 else 2): window(m, x, y + 1.0, .92, 1.15, wood, far)
            for q in (-1, 1): face_side(m, q, w - .1, d, y + 1.1, wood, far)
            if 'v' in what:
                m.box(0, y, -.85, w, .16, 1.6, BEAM); m.box(0, y + 1.05, -1.6, w, .09, .09, wood)
                for x in np.linspace(-w / 2 + .1, w / 2 - .1, 4 if far else 5): m.box(x, y - (3.1 if x in (-w / 2 + .1, w / 2 - .1) else 0), -1.58, .13, 2.62 + (3.1 if x in (-w / 2 + .1, w / 2 - .1) else 0), .13, BEAM)
                if not far: [m.box(x, y + .16, -1.6, .045, .9, .045, wood) for x in np.arange(-w / 2 + .3, w / 2 - .2, .24)]
                m.box(0, y + 2.62, -.85, w + .3, .16, 1.9, '#a58f72')
            y += 2.8
        roof(m, w, d, y, far, k); clutter(m, w, d, y, far, k); return m
    return f


def face_side(m, q, w, d, y, col, far):      # a small window in a side wall, and one behind
    x = q * (w / 2 + .03); z0, z1 = d * .5 - .4, d * .5 + .4; p = [(x, y, z0), (x, y, z1), (x, y + .9, z1), (x, y + .9, z0)]; m.quad(*(p if q < 0 else p[::-1]), col, both=True); x += q * .02; z0 += .09; z1 -= .09; p = [(x, y + .09, z0), (x, y + .09, z1), (x, y + .81, z1), (x, y + .81, z0)]; m.quad(*p, '#3d4a50', gloss=.5, both=True)


for k in range(10): thing(f'ghar{k}', 620, .3)(shop(k))


@thing('deewar', 230, 0)
def deewar(far):      # 4 m of dry-stone wall
    m = M(3); R = np.random.default_rng(5)
    if far: m.box(0, -.8, 0, 4.06, 1.95, .55, STONE); return m
    m.box(0, -.8, 0, 4.04, 1.75, .42, STONE2)
    for r in range(4):
        x = -2.05
        while x < 2.0: b = R.uniform(.34, .72); m.box(x + b / 2, -.02 + r * .29, 0, b * .97, .28, .56 + R.uniform(-.05, .07), rgb(STONE) * R.uniform(.82, 1.13), yaw=R.uniform(-.03, .03)); x += b
    return m


@thing('charpai', 120, .7)
def charpai(far):      # a rope bed to sit on, and a low table with a kettle and glasses
    m = M(4); 
    for x in (-.95, .95):
        for z in (-.42, .42): m.rod((x, 0, z), (x, .52, z), .05, .055, 5 if far else 8, '#6e4a30')
    for z in (-.42, .42): m.rod((-1, .42, z), (1, .42, z), .04, .04, 5, '#6e4a30')
    for x in (-.95, .95): m.rod((x, .42, -.45), (x, .42, .45), .04, .04, 5, '#6e4a30')
    m.box(0, .40, 0, 1.86, .05, .8, '#d9cba6'); m.box(-.62, .45, 0, .42, .16, .7, '#e9e0cc')
    if not far: [m.box(x, .452, 0, .03, .01, .8, '#b8a478') for x in np.arange(-.85, .9, .15)]
    m.box(.2, .1, -1.15, .8, .34, .5, '#7a5a3a'); m.lathe(.1, .44, -1.15, [(.09, 0), (.12, .07), (.10, .16), (.03, .2), (.02, .24)], 6 if far else 10, '#3a5f8a'); [m.lathe(.32 + .1 * i, .44, -1.1, [(.03, 0), (.035, .09)], 5, '#d8a45a') for i in range(3)]; return m


@thing('khubani', 130, .6)
def khubani(far):      # apricots: three trays on trestles, baskets before them
    m = M(6)
    for i in range(3): x = -1.45 + i * 1.45; m.box(x, 0, .1, .07, .62, .9, BEAM); m.box(x + .9, 0, .1, .07, .62, .9, BEAM); m.box(x + .45, .62, 0, 1.3, .07, 1.0, '#a58a62'); m.box(x + .45, .68, 0, 1.18, .07, .88, APRICOT[i])
    for i in range(4):
        x = -1.5 + i * 1.0; m.lathe(x, 0, -.95, [(.22, 0), (.30, .28), (.31, .3)], 7 if far else 12, '#b08a52'); m.ball(x, .27, -.95, .27, APRICOT[i % 3], 6 if far else 9, sy=.5)
        if not far:
            for k in range(12): a = k * 2.4; m.ball(x + math.cos(a) * .15 * (k % 3) / 1.6, .40 - .02 * (k % 3), -.95 + math.sin(a) * .15 * (k % 3) / 1.6, .055, APRICOT[k % 3], 5)
    return m


@thing('lakri', 130, .6)
def lakri(far):      # firewood
    m = M(7); R = np.random.default_rng(8)
    for r in range(5 if not far else 2):
        for i in range(11 if not far else 4): q = (.10, .24)[far]; x = -1.2 + i * (.23, .62)[far] + (r % 2) * .1; m.rod((x, .12 + r * (.2, .45)[far], -.45), (x + R.uniform(-.05, .05), .12 + r * (.2, .45)[far], .5), q, q * .92, 6 if not far else 5, tint('#9a7a54', R.uniform(.75, 1.15)))
    return m


@thing('bori', 110, .6)
def bori(far):      # sacks and a crate
    m = M(9)
    for x, z, h, c in ((-.7, 0, .85, '#d8cbaa'), (-.1, .12, .8, '#cdbd98'), (-.4, -.42, .7, '#e2d6b8'), (.5, 0, .82, '#d4c6a2')): m.lathe(x, 0, z, [(.24, 0), (.33, .12), (.32, h * .6), (.22, h * .86), (.09, h * .94), (.13, h)], 7 if far else 11, c)
    m.box(1.2, 0, .05, .7, .45, .5, '#a07a4a'); m.box(1.2, .45, .05, .62, .06, .42, APRICOT[0]); return m


@thing('machine', 150, .7)
def machine(far):      # a small motorcycle on its stand
    m = M(10); s = 8 if far else 14; T = '#22211f'
    for x in (-.66, .66): m.ring(x, .31, 0, .27, .055, s, T, sides=4 if far else 6); m.rod((x, .31, -.06), (x, .31, .06), .06, .06, 5, '#9a9a98')
    m.box(.05, .36, 0, .46, .32, .24, '#8a8a88'); m.rod((-.66, .31, 0), (-.40, .92, 0), .035, .035, 5, '#9a9a98'); m.ball(-.12, .80, 0, .24, '#b3322a', 7 if far else 10, sy=.62); m.box(.36, .76, 0, .72, .11, .25, '#2a2622'); m.rod((-.42, .96, -.33), (-.42, .96, .33), .022, .022, 4, T); m.ball(-.50, .84, 0, .10, '#d8dcdc', 6); m.box(.70, .60, 0, .34, .05, .2, '#b3322a'); return m


def beast(m, L, h, coat, far, shag=0., head=0., horns=None, x=0., z=0., yaw=0., tail=True):
    """a four-legged animal, L long and h high at the shoulder; shag: how far its hair hangs"""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + a * c + d * s, b, z - a * s + d * c); n = 7 if far else 11; D = tint(coat, .72); W_ = h * .30
    k_ = 5 if far else 11
    for a in np.linspace(-.33, .35, k_): m.ball(*w(a * L, h * (.72 + .05 * math.cos((a + .3) * 4)), 0), W_ * (1.04 - .30 * abs(a / .42) ** 3), coat, n, sy=1.06)
    m.ball(*w(-.34 * L, h * .92, 0), W_ * .80, coat, n)      # the shoulder's hump (its head is at −x)
    for a in (-.30, .32):
        for q in (-1, 1): m.rod(w(a * L, h * .55, q * W_ * .55), w(a * L, .0, q * W_ * .55), h * .075, h * .055, 5 if far else 7, D)
    if shag:      # its long hair: a second, darker body hanging under the first
        for a in np.linspace(-.30, .33, 5 if far else 11): m.lathe(*w(a * L, h * .20, 0), [(W_ * .62, 0), (W_ * .88, h * .12), (W_ * 1.02, h * .34), (W_ * .99, h * .52)], n, tint(coat, .80 + .05 * ((int(a * 40)) % 3)))
    hx, hy = -.62 * L, h * (.74 - .42 * head); m.rod(w(-.40 * L, h * .80, 0), w(hx, hy, 0), W_ * .62, W_ * .42, n, coat); m.ball(*w(hx - .04 * L, hy, 0), W_ * .50, coat, n, sy=.95); m.rod(w(hx - .05 * L, hy, 0), w(hx - .17 * L, hy - h * .14, 0), W_ * .36, W_ * .25, n, tint(coat, 1.12))
    for q in (-1, 1): m.ball(*w(hx + .01 * L, hy + W_ * .30, q * W_ * .55), W_ * .16, D, 5)
    if horns == 'yak':
        for q in (-1, 1): m.rod(w(hx, hy + W_ * .35, q * W_ * .3), w(hx - .01 * L, hy + W_ * .55, q * W_ * 1.0), W_ * .13, W_ * .10, 6, '#cfc6b4'); m.rod(w(hx - .01 * L, hy + W_ * .55, q * W_ * 1.0), w(hx - .03 * L, hy + W_ * 1.35, q * W_ * .95), W_ * .10, W_ * .02, 6, '#e6dfd0')
    if horns == 'goat':
        for q in (-1, 1): m.rod(w(hx, hy + W_ * .4, q * W_ * .2), w(hx + .10 * L, hy + W_ * 1.5, q * W_ * .5), W_ * .12, W_ * .03, 5, '#8a7a62')
    if tail: m.rod(w(.46 * L, h * .82, 0), w(.52 * L, h * .30, 0), W_ * (.12 if not shag else .20), W_ * (.06 if not shag else .30), 6, D)


@thing('yak', 330, .8)
def yak(far): m = M(11); beast(m, 2.5, 1.62, '#3a2f28', far, .42, .1, 'yak'); return m
@thing('yak2', 330, .8)
def yak2(far): m = M(12); beast(m, 2.4, 1.55, '#54443a', far, .40, 1., 'yak'); return m
@thing('yak3', 330, .8)
def yak3(far): m = M(13); beast(m, 2.3, 1.5, '#8a7a6a', far, .40, .5, 'yak'); return m
@thing('bakri', 170, .7)
def bakri(far):      # three goats
    m = M(14); beast(m, 1.05, .74, '#d8cdb8', far, .16, .9, 'goat', 0, 0, .3); beast(m, 1.0, .70, '#5a4636', far, .16, .2, 'goat', 1.4, .5, -1.9); beast(m, .8, .56, '#a88a66', far, .1, 1., 'goat', .5, -1.1, 2.6); return m
@thing('gadha', 170, .7)
def gadha(far):      # a donkey under firewood
    m = M(15); beast(m, 1.35, 1.12, '#8a8078', far, 0, .1)
    for q in (-1, 1):
        for i in range(7 if not far else 3): m.rod((-.42, .80 + .07 * i, q * (.42 + .03 * (i % 3))), (.62, .84 + .07 * i, q * (.40 + .03 * (i % 2))), .045, .035, 5, tint('#9a7a54', .8 + .06 * i))
    for q in (-1, 1): m.rod((-.80, .98, q * .09), (-.78, 1.26, q * .15), .05, .015, 5, '#6a6058')
    return m


def figure(pose):
    def f(far):
        m = M(16); m.l = 1 if far else 0
        if pose == 'bat':      # at the wicket, bat raised; three stumps behind him
            person(m, 0, 0, 0, 0, '#e8e2d2', '#d8d0be', '#7a5a42', 1.12, 1.); m.rod((.42, 1.25, -.3), (.95, 2.05, -.35), .05, .05, 5, '#e6d2a4'); m.box(1.02, 2.0, -.36, .20, .95, .09, '#e6d2a4', yaw=.4); [m.rod((-.2 + .22 * i, 0, 1.3), (-.2 + .22 * i, .95, 1.3), .05, .05, 5, '#c9a468') for i in range(3)]
        if pose == 'bowl': person(m, 0, 0, 0, 0, '#3f7f6a', '#4c4540', '#e9e2d2', 1.12, 1.35); m.ball(.46, 2.2, -.2, .06, '#c8322c', 6)
        if pose == 'field': person(m, 0, 0, 0, 0, '#a8562f', '#3d3a38', '#c9b48a', 1.05, .55)
        if pose == 'field2': person(m, 0, 0, 0, 0, '#46607e', '#5a5046', '#e9e2d2', .92, .25)
        if pose == 'woman': person(m, 0, 0, 0, 0, '#a8325a', '#7a2a44', '#e2b84a', 1.02, .2, True)
        if pose == 'herder': person(m, 0, 0, 0, 0, '#8a7355', '#4c4540', '#d9cdb4', 1.12, .7); m.rod((.44, 0, -.2), (.44, 1.75, -.2), .025, .02, 5, '#6a4a2e')
        return m
    return f
for q in ('bat', 'bowl', 'field', 'field2', 'woman', 'herder'): thing(f'log_{q}', 210, .8)(figure(q))


@thing('pitch', 330, 0)
def pitch(far):      # a strip of rolled earth 24 m long with its creases, stumps at the far end
    m = M(17); m.box(0, -.25, 0, 3.4, .29, 24, '#d3bd94')
    for z in (-10, 10): m.box(0, .045, z, 3.2, .02, .16, '#f4efe2')
    for i in range(3): m.rod((-.22 + .22 * i, 0, 11), (-.22 + .22 * i, .95, 11), .05, .05, 5, '#e6d2a4'); m.rod((-.22 + .22 * i, 0, -11), (-.22 + .22 * i, .95, -11), .05, .05, 5, '#e6d2a4')
    return m


def rock(k):
    def f(far):      # a block the ice left: planes, a pale top, a dark foot
        m = M(30 + k); R = np.random.default_rng(90 + k); n, v = (9, 6) if far else (15, 10); a = np.array([1.5, 1.05, 1.2]) * (1, .85, .7)[k % 3]; F = [(d / np.linalg.norm(d), R.uniform(.68, .98)) for d in R.normal(size=(14, 3))]; Q = np.zeros((v + 1, n, 3))
        for i in range(v + 1):
            t = i / v * math.pi
            for j in range(n): u = j / n * math.tau + (i % 2) * math.pi / n; d = np.array([math.sin(t) * math.cos(u), -math.cos(t), math.sin(t) * math.sin(u)]); r = min([1.] + [h / max(1e-6, float(d @ e)) for e, h in F if d @ e > .05]); Q[i, j] = d * r * a + (0, a[1] * .52, 0)
        c = rgb(('#8f8272', '#7d7264', '#9a8c78')[k % 3])
        for i in range(v):
            for j in range(n):
                p = [Q[i, j], Q[i + 1, j], Q[i + 1, (j + 1) % n], Q[i, (j + 1) % n]]; N = np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[2] - p[0], p[3] - p[0]); N /= np.linalg.norm(N) + 1e-9
                if N @ (sum(p) / 4 - (0, a[1] * .52, 0)) < 0: N = -N; p = p[::-1]
                m.add(p, [N] * 4, c * R.uniform(.93, 1.05) * (.84 + .22 * max(0, N[1])), [0, 1, 2, 0, 2, 3])
        return m
    return f
for k in range(3): thing(f'pathar{k}', 420, .5)(rock(k))


def chattan(k):
    def f(far):      # a block as large as a house: beds of rock, broken edges, a skirt of rubble; 9 m long, 5 m high
        m = M(60 + k); R = np.random.default_rng(140 + k); n, v = (20, 13) if far else (34, 20); F = [(d / np.linalg.norm(d), R.uniform(.72, 1.0)) for d in R.normal(size=(16, 3))]; ph = R.uniform(0, 6.3, 6); Q = np.zeros((v + 1, n, 3)); c = rgb(('#8d7f6d', '#7f7466')[k % 2])
        for i in range(v + 1):
            t = i / v * math.pi
            for j in range(n):
                u = j / n * math.tau; d = np.array([math.sin(t) * math.cos(u), -math.cos(t), math.sin(t) * math.sin(u)]); r = min([1.08] + [h / max(1e-6, float(d @ e)) for e, h in F if d @ e > .05]); r *= 1 + .035 * math.sin(d[1] * 17 + ph[0] + d[0] * 2) + .03 * math.sin(d[0] * 11 + ph[1] + d[2] * 7) + .022 * math.sin(d[2] * 23 + ph[2] - d[1] * 9) + R.uniform(-.012, .012); Q[i, j] = d * r * (4.3, 4.3, 3.6) + (0, 1.9, 0)
        G = np.zeros((v + 1, n, 3)); O = np.array((0, 1.9, 0)); T = []
        for i in range(v):
            for j in range(n):
                i1, j1 = i + 1, (j + 1) % n
                for q in (((i, j), (i1, j), (i1, j1)), ((i, j), (i1, j1), (i, j1))) if (i * 7 + j * 3) % 2 else (((i, j), (i1, j), (i, j1)), ((i1, j), (i1, j1), (i, j1))):
                    P3 = [Q[w] for w in q]; N = np.cross(P3[1] - P3[0], P3[2] - P3[0])
                    if N @ (sum(P3) / 3 - O) < 0: N = -N; q = q[::-1]
                    for w in q: G[w] += N
                    T.append((q, N / (np.linalg.norm(N) + 1e-9)))
        G /= np.linalg.norm(G, axis=2, keepdims=True) + 1e-9; tone = lambda w: c * (1 + .045 * math.sin(Q[w][1] * 3.1 + Q[w][0] * .45 + ph[3]) + .02 * math.sin(Q[w][1] * 7.3 + ph[4]) + .05 * math.sin(Q[w][0] * 1.7 + Q[w][2] * 2.3 + ph[5])) * (.72 + .28 * min(1, max(0, Q[w][1] + .4) / 2.2)) * (.90 + .16 * max(0, G[w][1]))
        for q, N in T: k3 = [N * .85 + G[w] * .15 for w in q]; m.add([Q[w] for w in q], k3, np.array([tone(w) for w in q]), [0, 1, 2])
        return m
    return f
for k in range(3): thing(f'chattan{k}', 700, .4)(chattan(k))


@thing('ullu', 520, .3)
def ullu(far):      # the hidden owl: a crag 9 m high in which wind and ice have left two eyes, a beak and the shoulders of an owl
    m = M(40); R = np.random.default_rng(4); n, v = (14, 10) if far else (30, 22); c = rgb('#ab9472'); H = 9.
    def at(u, t):
        a = u * math.tau; y = t * H; w = np.interp(t, [0, .12, .34, .58, .70, .84, .93, 1], [3.5, 3.3, 3.25, 2.9, 2.35, 2.55, 2.0, .3]); d = np.interp(t, [0, .3, .6, .85, 1], [2.9, 2.6, 2.1, 1.8, .3]); x, z = math.cos(a) * w, math.sin(a) * d; k = 1 + .07 * math.sin(a * 5 + t * 9) + .04 * math.sin(a * 11 - t * 21) + .035 * math.sin(a * 17 + t * 33) + .03 * math.sin(t * 47 + a * 3)
        ear = max(0, 1 - abs(abs(x) - 1.55) / .8) * max(0, (t - .86) / .14) * 1.9; return np.array([x * k, y + ear, z * k])
    Q = np.array([[at(j / n, i / v) for j in range(n)] for i in range(v + 1)]); G = np.zeros(Q.shape); T = []
    for i in range(v):
        for j in range(n):
            j1 = (j + 1) % n
            for q in (((i, j), (i + 1, j), (i + 1, j1)), ((i, j), (i + 1, j1), (i, j1))):
                N = np.cross(Q[q[1]] - Q[q[0]], Q[q[2]] - Q[q[0]])
                if N @ ((Q[q[0]] + Q[q[1]] + Q[q[2]]) / 3 - (0, 4, 0)) < 0: N = -N; q = q[::-1]
                for w_ in q: G[w_] += N
                T.append((q, N / (np.linalg.norm(N) + 1e-9)))
    G /= np.linalg.norm(G, axis=2, keepdims=True) + 1e-9
    def tone(w_): x, y, z = Q[w_]; bed = 1 + .07 * math.sin(y * 2.3 + x * .3) + .04 * math.sin(y * 6.1 + z); breast = 1.14 if z < -.6 and y < 5.8 and abs(x) < 1.9 else 1.; return c * bed * breast * (.74 + .26 * min(1, max(0, y) / 1.8))
    for q, N in T: m.add([Q[w_] for w_ in q], [N * .4 + G[w_] * .6 for w_ in q], np.array([tone(w_) for w_ in q]), [0, 1, 2])
    for q in (-1, 1):      # two hollows the wind has made, a brow over each, a ledge for a beak
        m.ball(q * 1.0, 6.95, -1.30, .98, '#b8a07c', 9 if far else 16); m.ball(q * .98, 6.95, -1.98, .56, '#4b3e30', 8 if far else 14); m.rod((q * .15, 7.35, -2.15), (q * 1.95, 8.05, -1.55), .30, .22, 6 if far else 9, '#b8a07c')
    m.rod((0, 6.75, -1.7), (0, 5.85, -2.45), .40, .08, 6 if far else 9, '#8a765a'); return m


def boat(col, trim, cloth):
    def f(far):      # a wooden boat for a dozen, under a cloth roof
        m = M(45); n = 5 if far else 10; L = 4.6; hw = lambda t: 1.0 * (1 - abs(t) ** 2.6) ** .7 + .03; s = lambda t: .62 + .55 * abs(t) ** 2.4
        for i in range(n):
            a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
            for q in (-1, 1): m.quad((a * L, -.35 + .5 * abs(a) ** 3, q * hw(a) * .5), (b * L, -.35 + .5 * abs(b) ** 3, q * hw(b) * .5), (b * L, s(b), q * hw(b)), (a * L, s(a), q * hw(a)), col, both=True); m.quad((a * L, s(a) - .16, q * (hw(a) + .02)), (b * L, s(b) - .16, q * (hw(b) + .02)), (b * L, s(b) + .03, q * (hw(b) + .02)), (a * L, s(a) + .03, q * (hw(a) + .02)), trim, both=True)
            m.quad((a * L, .22, -hw(a) * .85), (a * L, .22, hw(a) * .85), (b * L, .22, hw(b) * .85), (b * L, .22, -hw(b) * .85), '#8a6a48', both=True)
        for x in (-2.2, 0, 2.2):
            for q in (-1, 1): m.rod((x, .5, q * .9), (x, 2.1, q * .86), .035, .035, 5, '#d8d0be')
        for i in range(4):
            x = -2.4 + i * 1.2; [m.quad((x, 2.1 + (.34 if q0 == 0 else 0), q0), (x + 1.2, 2.1 + (.34 if q0 == 0 else 0), q0), (x + 1.2, 2.1 + (.34 if q1 == 0 else 0), q1), (x, 2.1 + (.34 if q1 == 0 else 0), q1), cloth if i % 2 else '#f2ead8', both=True) for q0, q1 in ((-1, 0), (0, 1))]
        for x in (-1.6, -.5, .6, 1.7): m.box(x, .3, 0, .34, .2, 1.6, trim)
        return m
    return f
for k, q in enumerate((('#2f7a9a', '#f2ead8', '#c8452e'), ('#c8452e', '#f2d9a0', '#2f7a5a'), ('#e2b23c', '#7a3a22', '#2a5f9a'))): thing(f'kashti{k}', 900, 0)(boat(*q))


@thing('ghat', 420, 0)
def ghat(far):      # a landing stage: 14 m of planks on posts, out over the water (−z)
    m = M(48); n = 5 if far else 28
    for i in range(n): m.box(0, .5, -14 * (i + .5) / n, 2.3, .09, 14 / n * .9, tint('#a58a66', .86 + .07 * ((i * 5) % 4)))
    for z in np.arange(-13.5, 0, 3.3): [m.rod((q * 1.05, -3, z), (q * 1.05, 1.25, z), .09, .08, 5 if far else 7, BEAM) for q in (-1, 1)]
    return m


@thing('chinar_patte', 90, 0)
def patte(far):      # leaves of apricot and poplar swept against a wall
    m = M(49); R = np.random.default_rng(6)
    for i in range(70 if not far else 22): x, z = R.normal(0, .8), R.normal(0, .3); q = R.uniform(.07, .13) * (1 if not far else 1.7); a = R.uniform(0, 6.3); y = .03 + .12 * math.exp(-(x * x + z * z * 5)) * R.random(); m.quad((x + math.cos(a) * q, y, z + math.sin(a) * q), (x - math.sin(a) * q, y + .02, z + math.cos(a) * q), (x - math.cos(a) * q, y + .01, z - math.sin(a) * q), (x + math.sin(a) * q, y, z - math.cos(a) * q), ('#d99a2a', '#c8641e', '#e6b93e')[i % 3], both=True)
    return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {}
    for n, f in EXTRA.items(): A[n] = two(f)
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Hunza: tools/hunza/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/hunza'), exist_ok=True); f = P('models/hunza/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); b = open(f, 'rb').read()
    print(len(A), 'things,', len(b) // 1024, 'KB,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
