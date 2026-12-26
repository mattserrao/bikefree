#!/usr/bin/env python3
"""[haivan treatment, 25 Dec 2026] What stands beside the road over Hải Vân, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): the old fort on the saddle, whose two gates the
road goes through (larger than life; in life it stands beside the road), its walls, the low bridge over the lagoon's mouth, the fishermen's houses of Lăng Cô and Nam Ô, huts on stilts, basket boats, blue fishing boats, nets, hammocks under a tin
roof, monkeys, the railway by the sea. Narrow town houses, stalls, people, posts and flags are Mã Pí Lèng's, scooters, cafés and the barber Hanoi's (their own functions, called here). Lettering is a plain word; no real firm's.
    python3 tools/haivan/street_kit.py [-v]      → models/haivan/street.json, models/haivan/sea.json (what sails and the train: scene "rideBoats")
A model's front is −z; y up; metres; a house's front wall stands on its own origin and runs back from there, its foot 3 m into the ground so that it can stand on a slope."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, face, tint
from mapileng import street_kit as MP
from hanoi import kit as HN
from mapileng.street_kit import roof, slab, gable, shutter, side_window, board, ball_lamp, nguoi, hat, beast, limb, WOOD, WOOD2, WOOD3, DARK, STONE, STONE2, FOLK
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT, SEA = {}, {}, {}, {}
N = lambda far, a, b: b if far else a
BRICK = '#a8644a'; GRAN, GRAN2 = '#8f8c84', '#7a7770'; CLAY = '#b5573a'; TEAL, BLUE = '#2f8f9a', '#2f6fb0'


def thing(name, reach=160, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


for n in ('ong0', 'ong1', 'ong2', 'ong3', 'ong4', 'ong5', 'sap0', 'sap1', 'sap2', 'sap3', 'sap5', 'sap6', 'le0', 'le1', 'le2', 'leo', 'khoi', 'coc', 'ngoi', 'ga', 'dai', 'trau1', *[f'nguoi{k}' for k in range(10)]): thing(n, MP.REACH[n], MP.FOOT[n])(MP.EXTRA[n])
for n in ('xemay5', 'xemay3', 'hotoc', 'caphe', 'quanpho', 'trada', 'ganh', 'hoagiay', 'denlong0', 'denlong1', 'denlong2'): thing(n, HN.REACH[n], HN.FOOT[n])(HN.EXTRA[n])


# ---------------------------------------------------------------------------------------------------------------- the fort on the saddle
def masonry(m, half, y0, y1, z, far, seed, hole=None, out=-1, foot=2.9):
    """a wall's face in courses of old brick over granite, seen along −z (out −1) or +z; hole (r, spring): an arch cut in its middle"""
    R = np.random.default_rng(seed); h = N(far, .46, 1.7); y = y0
    while y < y1 - .01:
        t = min(h, y1 - y); stone = y + t / 2 < foot; e = 0.
        if hole:
            r, sp = hole; yy = y + (0 if y + t > sp else 0); e = r if y + t <= sp else math.sqrt(max(0, r * r - (max(sp, y) - sp) ** 2)); e1 = r if y + t <= sp else math.sqrt(max(0, r * r - max(0, y + t - sp) ** 2))
        for s in (-1, 1):
            a = e if hole else (0 if s > 0 else 0); x = a; first = True
            while x < half - .01:
                L = min(half - x, R.uniform(1.0, 2.3) if not far else 6.); L = half - x if half - x - L < .5 else L
                c = rgb(GRAN) * R.uniform(.80, 1.14) if stone else rgb(BRICK) * R.uniform(.80, 1.16)
                if not stone and R.random() < .10: c = rgb('#cdb393') * R.uniform(.86, 1.05)      # (what is left of its plaster)
                if y > y1 - 1.7 and R.random() < .42: c = c * .45 + rgb('#59683a') * .55      # (moss under the crown)
                xb = x; xt = (e1 if hole and first else x); q = [(s * xb, y, z), (s * (x + L), y, z), (s * (x + L), y + t, z), (s * max(xt, 0 if not hole else xt), y + t, z)]
                m.quad(*(q if (s > 0) == (out > 0) else q[::-1]), c); x += L; first = False
        y += t


def ring(m, r, sp, z, out, far, w=.75, col=GRAN):
    n = N(far, 21, 9); T = np.linspace(0, math.pi, n + 1); R = np.random.default_rng(5)
    for a, b in zip(T, T[1:]):
        p = lambda q, k: (math.cos(q) * k, sp + math.sin(q) * k, z); q = [p(a, r), p(a, r + w), p(b, r + w), p(b, r)]; m.quad(*(q if out > 0 else q[::-1]), rgb(col) * R.uniform(.88, 1.16))


def merlons(m, x0, x1, y, z, far, col=BRICK, d=.75):
    n = max(1, round((x1 - x0) / 2.0)); s = (x1 - x0) / n; R = np.random.default_rng(int(abs(x0) * 10) + 3)
    for i in range(n): m.box(x0 + s * (i + .5), y, z, s * .62, 1.15, d, rgb(col) * R.uniform(.86, 1.1)); (not far) and m.box(x0 + s * (i + .5), y + 1.15, z, s * .70, .16, d + .16, GRAN)


R_, SP = 5.15, 4.5      # the arch over the road: 10.3 m wide, 9.65 m high
def gate(m, half, top, D, far, seed):
    masonry(m, half, 0, top, -D / 2, far, seed, (R_, SP), -1); masonry(m, half, 0, top, D / 2, far, seed + 1, (R_, SP), 1); m.box(0, -14, 0, 2 * half + .5, 14.0, D + .5, GRAN2) if False else [m.box(s * (half + R_) / 2, -14, 0, half - R_ + .3, 14.4, D + .5, GRAN2) for s in (-1, 1)]
    for s in (-1, 1):
        R = np.random.default_rng(seed + 7 + s); h = N(far, .92, 3.3); y = 0.
        while y < top - .01:
            t = min(h, top - y)
            for z in (np.arange(-D / 2, D / 2, 2.) if not far else [-D / 2]): L = min(2. if not far else D, D / 2 - z); q = [(s * half, y, z), (s * half, y, z + L), (s * half, y + t, z + L), (s * half, y + t, z)]; m.quad(*(q if s < 0 else q[::-1]), (rgb(GRAN) if y < 2.7 else rgb(BRICK)) * R.uniform(.72, .98))
            y += t
    # the vault
    n = N(far, 16, 8); T = np.linspace(0, math.pi, n + 1); Q = [(R_, 0.), *[(math.cos(a) * R_, SP + math.sin(a) * R_) for a in T], (-R_, 0.)]; R = np.random.default_rng(seed + 20); zs = np.linspace(-D / 2, D / 2, N(far, 5, 2))
    for (xa, ya), (xb, yb) in zip(Q, Q[1:]):
        for z0, z1 in zip(zs, zs[1:]): m.quad((xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1), rgb(BRICK if ya > 2.5 or yb > 2.5 else GRAN) * R.uniform(.62, .84), both=True)
    for z, o in ((-D / 2 - .06, -1), (D / 2 + .06, 1)):
        ring(m, R_, SP, z, o, far)
        for s in (-1, 1): m.box(s * (R_ + .38), 0, z - o * .1, .78, SP, .34, GRAN)
    m.box(0, top, 0, 2 * half + .7, .42, D + .7, GRAN); m.box(0, top - .9, 0, 2 * half + .24, .26, D + .24, tint(GRAN, .92))
    for z in (-D / 2 + .1, D / 2 - .1): merlons(m, -half, half, top + .42, z, far)
    if not far:      # ferns and grass in its joints and on its crown
        for _ in range(64):
            x = R.uniform(-half, half); y = R.choice((top + .42, top - .1, R.uniform(3, top))); z = -D / 2 - .1 if R.random() < .6 else D / 2 + .1
            if abs(x) < R_ + 1 and y < SP + R_ + 1: continue
            for _ in range(5): a = R.uniform(0, 6.28); l = R.uniform(.35, .9); m.quad((x, y, z), (x + math.cos(a) * l * .35, y + l * .7, z + math.sin(a) * l * .3 - .1), (x + math.cos(a) * l, y + l * .35, z + math.sin(a) * l * .5 - .15), (x + math.cos(a) * l * .4, y + l * .1, z + math.sin(a) * l * .3), rgb('#55722f') * R.uniform(.7, 1.3), both=True)


@thing('quan_bac', 2600, 0)
def quan_bac(far):      # the gate towards Huế: the watch house with its two tiled roofs stands on it
    m = M(701); half, top, D = 13.6, 11.6, 8.2; gate(m, half, top, D, far, 11); m.box(0, 9.98, -D / 2 - .16, 7.6, 1.24, .24, '#d8ccb2'); m.box(0, 9.9, -D / 2 - .10, 8.1, 1.42, .2, GRAN2); write(m, 'HẢI VÂN QUAN', 0, 10.24, -D / 2 - .30, .74, '#7a2a1e', 0, 7.0)
    y = top + .42
    for w, d, y0, h, r in ((12.6, 5.4, y, 3.5, 1.9), (7.6, 3.6, y + 5.0, 2.2, 1.9)):
        m.box(0, y0, 0, w, h, d, '#8f3f2c'); [m.box(x, y0, s * (d / 2 + .06), .34, h, .2, '#6a2a1e') for x in np.linspace(-w / 2 + .2, w / 2 - .2, 6) for s in (-1, 1)]
        for i in range(5): a = -w / 2 + .2 + (i + .5) * (w - .4) / 5; m.box(a, y0 + .35, -d / 2 - .02, (w - .4) / 5 * .62, h - 1.0, .1, '#3a2018'); m.box(a, y0 + .35, d / 2 + .02, (w - .4) / 5 * .62, h - 1.0, .1, '#3a2018')
        HN.hiproof(m, 0, y0 + h, 0, w, d, r, '#8a5a40', 1.35, .95)
    return m


@thing('quan_nam', 2600, 0)
def quan_nam(far):      # the gate towards Đà Nẵng: lower, a stepped crest with a plain stone tablet
    m = M(702); half, top, D = 12.2, 10.7, 7.0; gate(m, half, top, D, far, 41)
    for w, y0, h in ((9.4, top + .42, 1.9), (5.6, top + 2.32, 1.5)): m.box(0, y0, 0, w, h, 2.2, BRICK); m.box(0, y0 + h, 0, w + .5, .26, 2.7, GRAN)
    for s in (-1, 1): m.box(0, top + .8, s * 1.15, 6.4, 1.2, .14, '#d8ccb2'); [m.lathe(x, top + .42, s * 0 + 0, [(.42, 0), (.5, .5), (.34, 1.0), (.42, 1.2), (.05, 2.1)], N(far, 10, 6), GRAN) for x in (-6.4, 6.4)]
    write(m, 'NAM', 0, top + 1.05, -1.24, .72, '#7a2a1e', 0, 5.6); return m


def rampart(L, h, col=BRICK):
    def f(far):
        m = M(703 + int(h)); masonry(m, L / 2, 0, h, -1.1, far, int(h * 7), None, -1, 2.2); masonry(m, L / 2, 0, h, 1.1, far, int(h * 7) + 1, None, 1, 2.2); [masonry(m, L / 2, -13, .02, s * 1.25, True, int(h * 7) + 5 + s, None, s, 9) for s in (-1, 1)]; m.box(0, h, 0, L, .3, 2.6, GRAN); merlons(m, -L / 2, L / 2, h + .3, -.8, far)
        [m.quad((s * L / 2, 0, -1.1), (s * L / 2, 0, 1.1), (s * L / 2, h, 1.1), (s * L / 2, h, -1.1), tint(BRICK, .8), both=True) for s in (-1, 1)]; return m
    return f
thing('thanh', 1500, 0)(rampart(8, 6.4)); thing('thanh2', 1500, 0)(rampart(8, 4.4))


@thing('lociot', 700, 1.2)
def pillbox(far):      # a bunker of grey concrete from the wars, rust below its slits, grass on its lid
    m = M(705); s = N(far, 16, 9); m.lathe(0, -2.5, 0, [(3.5, 0), (3.4, 2.5), (3.25, 5.2), (3.7, 5.3), (3.7, 5.9), (3.2, 6.2), (.001, 6.3)], s, '#8d8b83')
    for a in np.linspace(0, 6.283, 7)[:-1]: c, q = math.cos(a), math.sin(a); m.box(c * 3.32, 1.35, q * 3.32, .5, .42, 1.5, '#1f1e1b', -a); (not far) and m.box(c * 3.40, .35, q * 3.40, .1, 1.0, .5, '#7d6a55', -a)
    if not far: R = np.random.default_rng(3); [m.lathe(R.uniform(-2.4, 2.4), 3.62, R.uniform(-2.4, 2.4), [(.4, 0), (.3, .22), (.001, .34)], 6, tint('#5d7334', R.uniform(.75, 1.25))) for _ in range(16)]
    return m


# ---------------------------------------------------------------------------------------------------------------- the bridge over the lagoon's mouth, the water's edge
@thing('cau', 900, 0)
def bridge(far):      # 8 m of it: a slab on two rows of round piles, a kerb and a light railing, white and sea-blue; y 0 is the road
    m = M(710); m.box(0, -.62, 0, 8.06, .56, 10.4, '#b9b5a8'); m.box(0, -1.15, 0, 1.3, .6, 10.2, '#a29e92')
    for z in (-4.2, 0, 4.2): m.lathe(0, -8.5, z, [(.42, 0), (.42, 7.5)], N(far, 10, 6), '#98948a')
    for s in (-1, 1):
        z = s * 4.95; m.box(0, -.10, z, 8.06, .34, .5, '#d8d4c8')
        for y, r in ((.62, .05), (.95, .05), (1.22, .07)): m.box(0, y, z, 8.06, r * 1.6, r * 1.6, '#e8ebea' if r > .06 else TEAL)
        for x in np.arange(-3, 4, N(far, 2, 4)): m.box(x, .2, z, .14, 1.12, .16, '#e8ebea')
    return m


@thing('denc', 500, 0)
def bridgelamp(far): m = M(711); m.rod((0, 0, 0), (0, 6.4, 0), .09, .06, 6, '#e6e9e8'); m.rod((0, 6.3, 0), (0, 6.8, -1.7), .05, .04, 5, '#e6e9e8'); m.box(0, 6.70, -1.9, .24, .10, .7, '#cfd6d6'); return m


def tin(m, x0, x1, z0, z1, y, rise, far, col, over=.5):      # a saddle roof of corrugated sheet, ridge along x
    roof(m, x0, x1, z0, z1, y, rise, far, over, over, col, 3, ribs=not far)


def pile_hut(k):
    """a fisherman's hut on stilts over the lagoon: 6 by 4.6 m of boards, a tin or palm roof, a landing with a ladder; y 0 is the water"""
    col, rf = (('#7d9aa0', '#8a5a48'), ('#a98a5a', '#8f7d52'), ('#5f8f8a', '#7f8a90'))[k]
    def f(far):
        m = M(715 + k); y = 1.9; [m.rod((x, -4.5, z), (x * .97, y, z), .11, .09, N(far, 6, 4), '#5f5446') for x in (-4.4, -2.9, 0, 2.9) for z in (-2.2, 2.2)]; m.box(-.8, y, 0, 7.8, .16, 5.0, '#80694c'); X0, X1 = -2.9, 2.9
        m.box(0, y + .16, .15, 5.8, 2.5, 4.4, col); (not far) and [m.box(x, y + .16, -2.07, .05, 2.5, .04, tint(col, .72)) for x in np.arange(-2.6, 2.8, .52)]
        m.box(-1.2, y + .16, -2.08, .95, 2.0, .08, DARK); m.box(1.2, y + 1.1, -2.08, 1.3, .95, .08, DARK); m.box(1.2, y + 1.98, -2.35, 1.5, .06, .6, tint(rf, .9)); m.box(2.92, y + 1.1, .2, .08, .9, 1.2, DARK); m.box(-2.92, y + 1.1, .4, .08, .9, 1.0, DARK)
        tin(m, X0, X1, -2.05, 2.35, y + 2.6, 1.15, far, rf, .75); [gable(m, x, -2.05, 2.35, y + 2.6, 1.15, tint(col, .9), o) for x, o in ((X0, -1), (X1, 1))]
        [m.rod((-4.3, -1.0, z), (-4.3, y + .3, z), .05, .05, 4, '#8a7450') for z in (-.4, .4)]; [m.box(-4.3, h, 0, .07, .07, .85, '#8a7450') for h in (.3, .8, 1.3)]; m.rod((-4.4, y + .16, 2.2), (-4.4, y + 2.4, 2.2), .05, .04, 4, '#8a7450')
        m.quad((-4.4, y + 2.2, 2.2), (-3.0, y + 1.9, 2.3), (-3.0, y + .7, 2.3), (-4.4, y + 1.0, 2.2), '#4f8a8a', both=True); return m
    return f
for k in range(3): thing(f'nhasan{k}', 1500, 0)(pile_hut(k))


def basket(m, x, y, z, far, col='#6a4a2c', r=1.05, tilt=None, inside='#8a6640'):
    """a round basket boat of woven bamboo, tarred outside, a rim of split cane"""
    s = N(far, 18, 9); pr = [(.001, 0), (r * .55, .02), (r * .88, .20), (r, .52), (r * .97, .74)]; ax = tilt or (0, 1, 0); m.lathe(x, y, z, pr, s, col, axis=ax); m.lathe(x, y, z, [(r * .95, .74), (r * .94, .50), (r * .82, .23), (r * .5, .08), (.001, .06)], s, inside, axis=ax); u = np.array(ax, float); u /= np.linalg.norm(u); c = np.array((x, y, z)) + u * .75
    n = s; w = np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0)); w /= np.linalg.norm(w); q = np.cross(w, u); T = np.linspace(0, 6.28318, n + 1); pt = lambda a, k: c + (w * math.cos(a) + q * math.sin(a)) * k
    for a, b in zip(T, T[1:]): m.quad(pt(a, r * .92), pt(b, r * .92), pt(b, r * 1.05), pt(a, r * 1.05), '#c9a566', both=True); m.quad(pt(a, r * 1.05), pt(b, r * 1.05), pt(b, r * 1.05) - u * .13, pt(a, r * 1.05) - u * .13, '#a98550', both=True)


@thing('thung0', 700, 0)
def thung0(far): m = M(720); basket(m, 0, -.22, 0, far, r=1.15); nguoi(m, 0, .1, .3, far, '#d8652c', None, y=-.05, k=1.0, arm=.55); m.rod((.45, .95, -.25), (1.25, -.35, -1.0), .035, .03, 5, '#c9a566'); m.box(1.3, -.5, -1.05, .28, .45, .05, '#c9a566', .5); return m
thing('thung1', 420, .4)(lambda far: (lambda m: (basket(m, 0, 0, 0, far), basket(m, 2.5, 0, .5, far, '#3f6f8a'), basket(m, -1.7, .92, 1.0, far, '#5a4028', tilt=(-.25, .28, -1.)), m)[-1])(M(721)))
@thing('thung2', 500, .5)
def tarring(far):      # the find: a basket boat bottom up on two trestles, a man who tars it, his pot on a small fire
    m = M(722); basket(m, 0, 2.0, 0, far, '#2f2721', 1.5, tilt=(.05, -1, .05)); [m.rod((x, 0, z), (x * .8, 1.1, z), .05, .05, 4, WOOD2) for x in (-.9, .9) for z in (-.5, .5)]; [m.box(0, 1.05, z, 2.0, .08, .08, WOOD2) for z in (-.5, .5)]
    nguoi(m, -1.75, -.55, -1.25, far, '#2f6fa8', None, k=1.12, arm=.75); m.rod((-1.2, 1.25, -.5), (-.55, 1.75, -.35), .025, .025, 4, '#c9a566'); m.box(-.5, 1.72, -.35, .24, .10, .12, '#1d1a17'); [m.lathe(x, 0, .9 + z, [(.16, 0), (.14, .22), (.001, .24)], 6, '#6f6a62') for x, z in ((1.7, 0), (2.1, .1), (1.9, -.3))]; m.lathe(1.9, .24, .85, [(.20, 0), (.30, .16), (.26, .36), (.28, .40)], N(far, 10, 6), '#26221f'); m.ball(1.9, .12, .85, .13, '#ff8a3a', 6, .8); basket(m, 3.6, 0, 1.6, far); return m


def hull(m, L, B, H, far, col, rim='#e8e4d8', eye=True, inside='#8a7050', keel=.55):
    """a wooden boat with a high bow at −z: its middle on its origin, y 0 the water"""
    n = N(far, 12, 6); T = np.linspace(-.5, .5, n + 1); S = []
    for t in T: b = B / 2 * max(.02, (1 - abs(2 * t) ** 2.6 * (1.0 if t < 0 else .55))); top = H * (.62 + 1.5 * max(0, -t - .05) ** 1.7 * 2.2 + .5 * max(0, t) ** 2); S.append((t * L * (1.0 + (.06 if t < -.45 else 0)), b, top, -keel * (1 - abs(2 * t) ** 4)))
    for (z0, b0, t0, k0), (z1, b1, t1, k1) in zip(S, S[1:]):
        for s in (-1, 1):
            q = lambda z, b, y: (s * b, y, z); f = lambda a, b, c, d, cl: m.quad(*((a, b, c, d) if s < 0 else (d, c, b, a)), cl)
            f(q(z0, b0 * .30, k0), q(z1, b1 * .30, k1), q(z1, b1 * .86, .12), q(z0, b0 * .86, .12), '#8a2f26'); f(q(z0, b0 * .86, .12), q(z1, b1 * .86, .12), q(z1, b1, t1 * .82), q(z0, b0, t0 * .82), col); f(q(z0, b0, t0 * .82), q(z1, b1, t1 * .82), q(z1, b1 * 1.03, t1), q(z0, b0 * 1.03, t0), rim)
            m.quad(q(z0, b0 * .96, t0), q(z1, b1 * .96, t1), q(z1, b1 * .9, .35), q(z0, b0 * .9, .35), inside, both=True)
        m.quad((-b0 * .9, .35, z0), (-b1 * .9, .35, z1), (b1 * .9, .35, z1), (b0 * .9, .35, z0), tint(inside, .85), both=True)
    if eye and not far:
        i = 2; z, b, t, _ = S[i]
        for s in (-1, 1): m.lathe(s * (b + .02), t * .52, z, [(.17, 0), (.16, .04), (.001, .05)], 10, '#f4f1e6', axis=(s, 0, -.35)); m.lathe(s * (b + .05), t * .52, z - .01, [(.08, 0), (.07, .04), (.001, .05)], 8, '#1a1a1c', axis=(s, 0, -.35))


def boat(k, L=10.5):
    col, rim, cab = ((BLUE, '#e6503a', '#dfe8ea'), ('#2f8f7a', '#f0d24a', '#e8e0c8'), ('#c8452e', '#f0ead8', '#3f7fa8'), ('#2a5f9a', '#f4f0e4', '#e2b84a'))[k]
    def f(far):
        m = M(730 + k); hull(m, L, 3.1, 1.75, far, col, rim); m.box(0, .5, L * .20, 1.9, 1.75, 2.5, cab); m.box(0, 2.25, L * .19, 2.3, .12, 3.0, tint(col, .8)); m.box(0, 1.35, L * .20 - 1.27, 1.5, .62, .06, '#35525c'); [m.box(s * .97, 1.35, L * .2, .06, .6, 1.6, '#35525c') for s in (-1, 1)]
        m.rod((0, .4, -L * .10), (0, 5.4, -L * .08), .08, .05, 6, '#c9a566'); m.rod((0, 1.6, -L * .10), (0, 3.6, L * .36), .05, .04, 5, '#c9a566'); (not far) and [m.ball(0, 1.75 + .35 * j, -L * .10 + (.5 + j) * L * .09, .14, '#f2efe2', 7) for j in range(1, 5)]
        m.quad((0, 5.3, -L * .08), (0, 4.5, -L * .08), (.05, 4.65, L * .03), (.05, 5.15, L * .03), '#d8372a', both=True); basket(m, 0, .72, -L * .27, far, r=.92); m.lathe(.5, .5, L * .42, [(.3, 0), (.3, .55), (.001, .6)], 8, '#3f7fa8'); return m
    return f
for k in range(4): thing(f'ghe{k}', 2600, 0)(boat(k)); SEA[f'hv_ghe{k}'] = boat(k)


@thing('luoi', 420, .3)
def nets(far):      # nets hung to dry between poles, 9 m of them, floats along their foot
    m = M(735); X = (-4.5, -1.5, 1.5, 4.5); [m.rod((x, -.5, 0), (x, 2.7, 0), .05, .04, 5, '#a98a5a') for x in X]; n = N(far, 5, 2)
    for a, b, c in zip(X, X[1:], ('#3f8a8f', '#6a9a5a', '#3f7f9f')):
        for i in range(n): t, u = i / n, (i + 1) / n; y = lambda q: 2.6 - .55 * math.sin(q * math.pi); d = lambda q: .25 * math.sin(q * 9); m.quad((a + (b - a) * t, y(t), 0), (a + (b - a) * u, y(u), 0), (a + (b - a) * u, .35 + .2 * math.sin(u * 6), d(u)), (a + (b - a) * t, .35 + .2 * math.sin(t * 6), d(t)), rgb(c) * (1 + .12 * (i % 2)), both=True)
        (not far) and [m.ball(a + (b - a) * q, .38, .1, .09, '#e8653a', 6) for q in (.2, .4, .6, .8)]
    return m


@thing('giay', 420, .3)
def shed(far):      # a shade by the water: a palm roof on canes, two hammocks, someone in one of them, a table with coconuts
    m = M(736); [m.rod((x, -.8, z), (x, 2.5, z), .08, .07, 5, '#a08458') for x in (-3.6, 0, 3.6) for z in (0, 3.2)]; roof(m, -3.6, 3.6, 0, 3.2, 2.45, 1.25, far, 1.0, .7, '#a58e5c', 4, ribs=not far)
    for x, c in ((-1.8, '#c8452e'), (1.8, '#2f7fa8')):
        T = np.linspace(-1.55, 1.55, N(far, 9, 5)); y = lambda q: .72 + .42 * (q / 1.55) ** 2
        for a, b in zip(T, T[1:]): w = lambda q: .42 * (1 - .75 * abs(q / 1.6) ** 2); m.quad((x + a, y(a) + .16, 1.6 - w(a)), (x + b, y(b) + .16, 1.6 - w(b)), (x + b, y(b), 1.6), (x + a, y(a), 1.6), c, both=True); m.quad((x + a, y(a), 1.6), (x + b, y(b), 1.6), (x + b, y(b) + .16, 1.6 + w(b)), (x + a, y(a) + .16, 1.6 + w(a)), tint(c, .85), both=True)
        [m.rod((x + s * 1.5, 1.2, 1.6), (x + s * 1.8, 1.75, 1.6), .02, .02, 4, '#e8e2d2') for s in (-1, 1)]
    m.rod((-2.5, .95, 1.6), (-1.6, .90, 1.6), .18, .19, 7, '#f0ece0'); m.ball(-2.75, 1.06, 1.6, .13, '#c99a72', 7); m.lathe(-2.75, 1.10, 1.6, [(.29, 0), (.001, .19)], 10, '#e6d3a2'); m.rod((-1.6, .90, 1.6), (-.85, 1.0, 1.6), .10, .07, 6, '#3a4048')
    m.box(0, .44, -.9, .8, .05, .8, '#d8452e'); m.box(0, 0, -.9, .1, .44, .1, '#a33a28'); [m.lathe(x, 0, -.9 + z, [(.17, 0), (.15, .3), (.001, .31)], 7, '#2f7fa8') for x, z in ((.8, 0), (-.8, .1), (0, -.75))]; [m.ball(x, .56, -.9 + z, .12, '#5f8a3a', 7) for x, z in ((-.2, .1), (.1, -.15), (.22, .15))]; return m


def lorry(k):
    """a tank lorry, its nose at −z: a blunt cab, a long round tank on three axles, a ladder; plain colours"""
    col, tank = (('#c8412e', '#e2e4e0'), ('#2f6aa8', '#c9cfd0'), ('#3c7a58', '#e6dcc0'))[k]
    def f(far):
        m = M(738 + k); m.box(0, .75, .6, 2.3, .28, 9.6, '#2b2d30'); m.box(0, .8, -4.2, 2.5, 2.3, 2.0, col); m.box(0, 1.95, -5.22, 2.2, .95, .06, '#25353d'); m.box(0, .95, -5.24, 2.1, .4, .08, '#d8d8d2'); m.box(0, .55, -5.2, 2.5, .34, .3, '#3a3c40'); m.box(0, 3.1, -4.2, 2.3, .14, 1.8, tint(col, .85)); [m.box(s * 1.26, 1.95, -4.3, .05, .85, 1.0, '#25353d') for s in (-1, 1)]; [m.box(s * .85, .98, -5.29, .34, .24, .05, '#fff1cf', glow=.2) for s in (-1, 1)]
        s = N(far, 16, 9); m.lathe(0, 2.05, -2.9, [(.001, 0), (.95, .02), (1.12, .22), (1.12, 7.7), (.95, 7.9), (.001, 7.92)], s, tank, gloss=.35, axis=(0, 0, 1)); m.lathe(0, 2.05, -.3, [(1.135, 0), (1.135, 2.2)], s, col, axis=(0, 0, 1)); [m.lathe(0, 2.05, z, [(1.15, 0), (1.15, .1)], s, tint(tank, .8), axis=(0, 0, 1)) for z in (-1.6, 3.4)]; m.box(0, 3.1, 1, .5, .16, 1.6, '#8f9698')
        for z in (-4.1, 1.9, 3.2, 4.5):
            for q in (-1, 1): m.lathe(q * .86, .52, z, [(.001, 0), (.3, .02), (.32, .06), (.50, .06), (.52, .1), (.52, .34), (.001, .35)], N(far, 14, 8), '#1c1d20', axis=(q, 0, 0)); m.lathe(q * 1.19, .52, z, [(.28, 0), (.24, .05), (.001, .06)], 8, '#b9bcb8', axis=(q, 0, 0))
        [m.box(s * .28, 1.0, 5.1, .05, 2.2, .05, '#8f9698') for s in (-1, 1)]; [m.box(0, 1.1 + .35 * j, 5.1, .56, .05, .05, '#8f9698') for j in range(6)]; m.box(0, .62, 5.3, 2.3, .16, .12, '#d8412e'); return m
    return f
for k in range(3): thing(f'xebon{k}', 520, 0)(lorry(k))


# ---------------------------------------------------------------------------------------------------------------- the fishermen's houses
PAINT = ('#e8c877', '#9fc6c2', '#eae2cf', '#e3a98c', '#b9cf9f', '#a9bfd8')
def nha(k):
    """a low painted house: 9 m of plastered wall under a clay-tiled roof, a deep porch on posts, green shutters, two steps"""
    W = (9.4, 8.2, 10.4, 8.8, 9.0, 7.8)[k]; col = PAINT[k]; sh = ('#3c7a68', '#8a4a34', '#2f6a92', '#3c7a68', '#7a5236', '#8a3a2c')[k]; tile = (CLAY, '#a34e36', '#b8603f', '#9c4a34', '#b5573a', '#a8583c')[k]
    def f(far):
        m = M(740 + k); w2 = W / 2; D = 7.4; h = 3.25; m.box(0, -3, D / 2 - .6, W + .3, 3.35, D + 1.6, '#aaa598'); m.box(0, .35, D / 2 + 1.1, W, h - .35, D - 2.2, col); m.box(0, .35, D / 2 + 1.1, W + .06, .5, D - 2.14, tint(col, .66))
        for x in np.linspace(-w2 + .25, w2 - .25, 4 + (k % 2)): m.box(x, .35, -.95, .26, h - .75, .26, '#f2eee2'); (not far) and m.box(x, h - .62, -.95, .42, .16, .42, '#f2eee2')
        m.box(0, h - .42, -.95, W, .24, .3, '#f2eee2'); m.box(0, .35, 2.16, 1.25, 2.25, .12, sh); m.box(0, .35, 2.12, .05, 2.25, .1, tint(sh, .6)); [shutter(m, x, 1.15, 2.2, 1.15, 1.3, far, True, sh) for x in (-W * .30, W * .30)]
        for s in (-1, 1): side_window(m, s * w2, 1.2, D * .62, 1.1, 1.2, sh)
        [m.box(x, 1.2, D + .02, 1.1, 1.2, .1, sh) for x in (-W * .25, W * .25)]
        z0, z1 = -1.2, D; roof(m, -w2, w2, z0, z1, h - .1, 2.35, far, .55, .5, tile, k + 3); [gable(m, x, z0, z1, h - .1, 2.35, tint(col, .95), o) for x, o in ((-w2, -1), (w2, 1))]
        for i in range(2): m.box(0, 0, -1.55 - .35 * i, 2.0, .30 - .15 * i, .4, '#b8b3a6')
        if not far: R = np.random.default_rng(k); [(m.lathe(x, .35, -.6, [(.16, 0), (.22, .32)], 8, '#a8573c'), m.ball(x, .95, -.6, .30, tint('#5a8a3c', R.uniform(.8, 1.2)), 7), [m.ball(x + R.uniform(-.25, .25), 1.0 + R.uniform(-.1, .28), -.72 + R.uniform(-.15, .1), .07, '#e0508a' if k % 2 else '#e8a03a', 5) for _ in range(7)]) for x in (-w2 + .9, w2 - .9)]
        return m
    return f
for k in range(6): thing(f'nha{k}', 620, 0)(nha(k))


@thing('rao', 240, .2)
def fence(far):      # 4 m of a garden wall: low, whitewashed, with a course of open blocks
    m = M(750); m.box(0, -.8, 0, 4.03, 1.35, .16, '#e6e0d0'); m.box(0, .55, 0, 4.03, .34, .10, '#c9c2b0'); (not far) and [m.box(x, .58, 0, .20, .28, .12, '#7f8a7a') for x in np.arange(-1.8, 1.9, .36)]; m.box(0, .89, 0, 4.03, .09, .22, '#e6e0d0'); m.box(-1.95, -.8, 0, .28, 1.95, .28, '#dcd5c3'); return m


# ---------------------------------------------------------------------------------------------------------------- on the mountain
def douc(m, x, y, z, yaw, k, far, baby=False):
    """a red-shanked douc sitting on a wall: grey coat, a pale face in a white ruff, russet legs, white forearms, a long white tail that hangs behind"""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); n = N(far, 9, 5); r = lambda a, b, r0, r1, col: m.rod(w(*a), w(*b), r0 * k, r1 * k, n, col)
    r((0, .02, .05), (0, .46, -.02), .20, .17, '#8b8d90'); m.ball(*w(0, .04, .06), .20 * k, '#8b8d90', n); m.ball(*w(0, .47, -.02), .17 * k, '#7f8184', n); m.ball(*w(0, .66, -.07), .145 * k, '#54575c', n); m.ball(*w(0, .62, -.13), .135 * k, '#f0eee6', n); m.ball(*w(0, .655, -.195), .085 * k, '#d9a066', n); m.ball(*w(0, .74, -.09), .11 * k, '#3f4247', n, sy=.7)
    if not far: [m.ball(*w(q * .035, .675, -.272), .015 * k, '#1a1512', 5) for q in (-1, 1)]
    for q in (-1, 1): r((q * .13, .06, -.05), (q * .19, .20, -.34), .085, .07, '#3a3c40'); r((q * .19, .20, -.34), (q * .17, -.18, -.30), .068, .05, '#a5402a'); m.ball(*w(q * .17, -.20, -.34), .06 * k, '#1d1b1b', 6); r((q * .17, .44, -.05), (q * .24, .22, -.20), .06, .05, '#6f7276'); r((q * .24, .22, -.20), (q * .15, .17, -.36), .05, .04, '#efece2')
    r((0, .0, .2), (.05, -.55, .30), .045, .03, '#efece2'); r((.05, -.55, .30), (.07, -.85, .24), .03, .045, '#efece2')
@thing('khi', 420, 0)
def monkeys(far): m = M(760); [douc(m, x, .0, 0, y, k, far) for x, y, k in ((-1.15, .35, 1.9), (0, -.15, 2.1), (1.3, -.6, 1.7))]; douc(m, .55, .0, -.12, -.2, 1.0, far); return m


@thing('tuongvoi', 420, 0)
def lowwall(far):      # 4 m of the viewpoints' wall: rough granite with a flat coping one can sit on
    m = M(761); m.box(0, -2.2, 0, 4.06, 2.9, .55, '#857f70'); R = np.random.default_rng(8)
    if not far:
        for j in range(2):
            x = -2.03
            while x < 1.95: L = min(2.03 - x, R.uniform(.45, .95)); [m.box(x + L / 2, .02 + .34 * j, s * .28, L - .015, .325, .10, rgb('#97907f') * R.uniform(.86, 1.10)) for s in (-1, 1)]; x += L
    m.box(0, .70, 0, 4.06, .13, .78, '#b3afa3'); return m


def retain(k):
    """4 m of a retaining wall of squared granite, k metres high, leaning into the bank; a coping, weep holes, ferns in its joints"""
    def f(far):
        m = M(762 + k); R = np.random.default_rng(k); n = max(2, round(k / (.46 if not far else 2.))); h = k / n; b = lambda y: .10 * y
        m.box(0, -2, .9, 4.04, 2.0, 1.6, '#6f6b62'); m.quad((2.03, 0, .12), (-2.03, 0, .12), (-2.03, k, b(k) + .12), (2.03, k, b(k) + .12), '#6a665c')
        for j in range(n):
            x = -2.03
            while x < 1.97: L = R.uniform(.55, 1.15) if not far else 2.1; L = 2.03 - x if 2.03 - x - L < .35 else L; y = j * h; m.quad((x + L - .012, y + .012, b(y)), (x + .012, y + .012, b(y)), (x + .012, y + h - .012, b(y + h)), (x + L - .012, y + h - .012, b(y + h)), rgb('#928c7e') * R.uniform(.80, 1.12)); x += L
        m.box(0, k, b(k) + .42, 4.06, .22, 1.0, '#b3afa3'); [m.quad((s * 2.03, 0, 0), (s * 2.03, 0, 1.4), (s * 2.03, k, 1.4), (s * 2.03, k, b(k)), '#7d786c', both=True) for s in (-1, 1)]
        m.quad((-2.03, -1, 1.4), (2.03, -1, 1.4), (2.03, k, 1.4), (-2.03, k, 1.4), '#8b8577')
        if not far:
            for _ in range(5 + k): x, y = R.uniform(-1.9, 1.9), R.uniform(.4, k); [m.quad((x, y, b(y) - .02), (x + math.cos(a) * .14, y + .18, b(y) - .16), (x + math.cos(a) * .42, y - .05, b(y) - .26), (x + math.cos(a) * .2, y - .06, b(y) - .06), rgb('#55722f') * R.uniform(.7, 1.3), both=True) for a in (0, 1.1, 2.1, 3.1)]
        return m
    return f
KE = (2, 3, 4, 5, 6, 7, 8, 10)
for k in KE: thing(f'ke{k}', 700, 0)(retain(k))


def boulder(m, x, y, z, r, seed, far, col='#8d8a83', flat=.72):
    """one rounded block of granite, its flanks stained, moss on what faces up"""
    R = np.random.default_rng(seed); nu, nv = N(far, (13, 7), (8, 4)); ph = R.uniform(0, 6.28, 6); V, C = [], []
    for j in range(nv + 1):
        t = math.pi * j / nv
        for i in range(nu):
            a = 6.28318 * i / nu; d = np.array((math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a))); q = 1 + .13 * math.sin(2 * a + ph[0]) * math.sin(t) + .09 * math.sin(3 * a + ph[1] + 2 * d[1]) + .08 * math.sin(4 * d[1] + ph[2]); d2 = np.sign(d) * np.abs(d) ** .82; V.append((x + d2[0] * r * q * 1.12, y + d2[1] * r * q * flat, z + d2[2] * r * q))
            mo = max(0, d[1] - .25) * (.8 + .5 * math.sin(5 * a + ph[3])); c = rgb(col) * (.72 + .34 * (d[1] * .5 + .5) + .07 * math.sin(7 * a + ph[4])); C.append(c + (rgb('#66753c') - c) * min(.75, max(0, mo)))
    I = []
    for j in range(nv):
        for i in range(nu): a, b, c, d = j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu; I += [a, b, c, b, d, c]
    V = np.array(V); Nn = np.zeros_like(V)
    for a, b, c in np.array(I).reshape(-1, 3): n = np.cross(V[b] - V[a], V[c] - V[a]); Nn[a] += n; Nn[b] += n; Nn[c] += n
    if ((V - [x, y, z]) * Nn).sum() < 0: Nn = -Nn; I = [k for t in range(0, len(I), 3) for k in (I[t], I[t + 2], I[t + 1])]
    Nn[np.linalg.norm(Nn, axis=1) < 1e-6] = (0, 1, 0); m.add(V, Nn / np.linalg.norm(Nn, axis=1)[:, None], np.array(C), I)
for k, L in enumerate(([(0, .9, 0, 2.6), (2.9, .4, .6, 1.5), (-2.4, .3, .9, 1.3)], [(0, 1.2, .4, 3.2), (-3.6, .5, .3, 1.8), (3.3, .3, -.4, 1.3)], [(0, .5, 0, 1.6), (1.9, .3, .5, 1.1), (-1.6, .2, .4, .9), (.4, .1, -1.2, .7)], [(0, 2.0, 1.0, 4.6), (4.2, .8, .2, 2.4), (-4.4, .9, .4, 2.6), (2.0, .3, -2.2, 1.2)])): thing(f'da{k}', (520, 900, 320, 1300)[k], 1.0)(lambda far, L=L, k=k: (lambda m: ([boulder(m, *q, 31 * k + i, far) for i, q in enumerate(L)], m)[1])(M(770 + k)))


@thing('lau', 700, 0)
def tussock(far):      # tall silver grass in flower, a clump 2.4 m across: what grows on the granite in the wind
    m = M(780); R = np.random.default_rng(12); n = N(far, 46, 14); k = N(far, 1, 2.2)
    for i in range(n): a, q = R.uniform(0, 6.28), R.uniform(.1, 1.1); x, z = math.cos(a) * q, math.sin(a) * q; h = R.uniform(1.0, 1.7); b = a + R.uniform(-.6, .6); l = R.uniform(.4, .9); u = np.array((math.sin(b), 0, -math.cos(b))) * .035 * k; p = np.array((x, -.1, z)); e = np.array((x + math.cos(b) * l, h, z + math.sin(b) * l)); mid = (p + e) / 2 + (0, .25, 0); c = rgb('#77894a') * R.uniform(.7, 1.15); m.quad(p - u, p + u, mid + u, mid - u, c, both=True); m.quad(mid - u, mid + u, e + u * .3, e - u * .3, c * 1.1, both=True)
    for i in range(N(far, 13, 6)): a, q = R.uniform(0, 6.28), R.uniform(0, .8); x, z = math.cos(a) * q, math.sin(a) * q; h = R.uniform(1.8, 2.6); t = (x + .45, h, z + .15); m.rod((x, 0, z), t, .015 * k, .012 * k, 3, '#b8a870'); m.lathe(*t, [(.012, -.05), (.055, .14), (.045, .36), (.004, .58)], 5, rgb_hex(R.uniform(.72, .95)), axis=(.7, 1, .2))
    return m
def rgb_hex(k): return tint('#efe6d2', k)


# ---------------------------------------------------------------------------------------------------------------- the railway by the sea (y 0 is the water, so that one switch, rideBoats, can run it)
RAIL_Y = 30.
@thing('ray', 5200, 0)
def rail(far):      # 24 m of line on a stone bank or a viaduct of plain arches; y 0 is the rail's top
    m = M(790); m.box(0, -1.2, 0, 24.1, 1.0, 7.4, '#a39b8a'); m.box(0, -16, 0, 24.1, 15.0, 4.6, '#8b867a'); [m.box(x, -14, s * 2.36, 7.6, 10.6, .1, '#4a4a42') for x in (-6, 6) for s in (-1, 1)]; [m.lathe(x, -3.4, s * 2.36, [(3.8, 0), (3.8, .1), (.001, .11)], N(far, 14, 8), '#4a4a42', axis=(0, 0, s)) for x in (-6, 6) for s in (-1, 1)]; [m.box(0, -.2, z, 24.1, .3, .22, '#6a4a3a') for z in (-.6, .6)]; return m


def car(k):
    def f(far):
        m = M(795 + k); y = RAIL_Y / 1.5; L = 19.; m.box(0, y + .5, 0, 2.9, .7, L - 1, '#2a2c30')
        if k == 0: m.box(0, y + 1.1, .4, 2.9, 2.8, L - 2.4, '#c8372a'); m.box(0, y + 1.9, .4, 2.96, .7, L - 2.4, '#f0ead8'); m.box(0, y + 3.9, .8, 2.5, .35, L - 4, '#8f8f8a'); m.box(0, y + 2.4, -L / 2 + 1.7, 2.6, 1.1, .1, '#24343c'); m.box(0, y + 1.0, -L / 2 + 1.55, 2.7, 1.2, .4, '#c8372a'); [m.box(s * 1.48, y + 2.5, -L / 2 + 3.1, .06, .9, 1.4, '#24343c') for s in (-1, 1)]
        else: m.box(0, y + 1.1, 0, 2.9, 2.7, L, '#2f6aa8'); m.box(0, y + 1.75, 0, 2.95, .35, L, '#f0ead8'); m.lathe(0, y + 3.7, -L / 2, [(1.45, 0), (1.45, L)], 10, '#9aa0a0', axis=(0, 0, 1)); [m.box(s * 1.47, y + 2.35, z, .06, .85, 1.25, '#1f2c34') for s in (-1, 1) for z in np.arange(-L / 2 + 1.6, L / 2 - 1, 2.0)]
        return m
    return f
for k in range(2): SEA[f'hv_tau{k}'] = car(k)


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Hải Vân Pass: tools/haivan/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/haivan'), exist_ok=True); f = P('models/haivan/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things', os.path.getsize(f) // 1024, 'KB')
    from haivan.sea_kit import save; save(SEA)
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in {**EXTRA, **SEA}.items()})


if __name__ == '__main__': main()
