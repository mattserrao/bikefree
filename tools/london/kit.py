#!/usr/bin/env python3
"""[london treatment, 23 Dec 2026] London's landmarks, a street kit (format and helpers: tools/pittsburgh_kit.py, tools/paris/champs_kit.py; placed by tools/london/sights.py). All look out along −z; bridges run along +x.
  lk_clock the clock tower · lk_parliament the river front with its two towers · lk_bridge_* the river's bridges · lk_tower Tower Bridge without its leaves, lk_leaf one of them (its hinge at the origin) · lk_white the White Tower,
  lk_wall, lk_round its outer walls · lk_dome St Paul's · lk_palace, lk_memorial, lk_gates · lk_arch Admiralty Arch · lk_column Nelson's Column, lk_lion, lk_basin · lk_gallery · lk_wheel, lk_legs · lk_needle · lk_monument · lk_glass1–4 invented towers
Everything carries its own evening light ("glow"), which the sun drowns by day.
  python3 tools/london/kit.py      → models/london/sights.json"""
import base64, gzip, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M as _M, P, rgb
import paris.champs_kit as K
from paris.champs_kit import archface, archring, fig, light, lx, slim, turn
STONE, SAND, SHADE, PALE, SLATE, GILT, IRON, GLASSD = '#b3a994', '#ab9a7a', '#786c57', '#c6bda9', '#4a525a', '#d9a83e', '#23282c', '#39434c'
LITW, WARM, COOL = '#ffd694', '#ffe2ac', '#dfeaff'; BLUE, WHITE, RED, GREEN, LEAD = '#4f86a8', '#eef0ee', '#a5322c', '#5f7f63', '#7f8d94'
ASSETS, REACH, FOOT, GLOW = {}, {}, {}, {}
class M(_M):
    def lathe(s, x, y, z, prof, *a, **o): super().lathe(x, y, z, [(float(q[0]), float(q[1]), *q[2:]) for q in prof], *a, **o)


def keep(name, f, reach, glow=None, foot=0):
    ASSETS[name] = [slim(f(0)), slim(f(1))]; REACH[name] = reach; FOOT[name] = foot
    if glow: GLOW[name] = glow


def flood(m, base=.12, top=.42, n=0, tint=.25, warm='#ffc27a', high=None):      # lamps at its foot and on its ledges: a soft wash that leaves the carving
    h = high or max(v[1] for v in m.V[n:]); light(m, lambda x, y, z: base + (top - base) * min(1, max(0, y / h)), n, warm, tint, h)


def face(m, w, yaw, x, z, f):      # f builds on a wall in the plane z = 0 looking out along −z; then turned and moved
    n = len(m.V); f(); turn(m, n, yaw, x, 0, z)


def pane(m, x, y, w, h, z, col=LITW, glow=.6, arch=0):      # a window, its head pointed or round
    if not arch: m.quad((x + w / 2, y, z), (x - w / 2, y, z), (x - w / 2, y + h, z), (x + w / 2, y + h, z), col, glow, .3); return
    s = h - w * (.8 if arch == 2 else .5); m.quad((x + w / 2, y, z), (x - w / 2, y, z), (x - w / 2, y + s, z), (x + w / 2, y + s, z), col, glow, .3)
    if arch == 2: m.add([(x + w / 2, y + s, z), (x - w / 2, y + s, z), (x - w * .3, y + s + (h - s) * .6, z), (x, y + h, z), (x + w * .3, y + s + (h - s) * .6, z)], [(0, 0, -1)] * 5, rgb(col), [0, 1, 2, 0, 2, 3, 0, 3, 4], glow, .3)
    else:
        A = np.linspace(0, np.pi, 6); m.add([(x, y + s, z)] + [(x + np.cos(a) * w / 2, y + s + np.sin(a) * w / 2, z) for a in A], [(0, 0, -1)] * 7, rgb(col), [i for j in range(1, 6) for i in (0, j, j + 1)], glow, .3)


def mirror(m):      # left for right: the corners of each face the other way round
    m.V = [np.array(v) * (-1, 1, 1) for v in m.V]; m.N = [np.array(v) * (-1, 1, 1) for v in m.N]; m.I = [k for i in range(0, len(m.I), 3) for k in (m.I[i], m.I[i + 2], m.I[i + 1])]; return m
def lit(k, share=.7, a=.62, b=.05): return a if (math.sin(k * 12.9898) * 43758.5453) % 1 < share else b      # (some rooms are dark)
def pinnacle(m, x, y, z, w, h, col, seg=4): m.box(x, y, z, w, h * .45, w, col); m.lathe(x, y + h * .45, z, [(w * .74, 0), (w * .5, .02), (.03, h * .55)], seg, col)
def pyramid(m, x, y, z, w, d, h, tw, td, col, glow=0):      # a roof with four slopes, cut off at tw × td
    a = [(x + i * w / 2, y, z + k * d / 2) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b = [(x + i * tw / 2, y + h, z + k * td / 2) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): j = (i + 1) % 4; m.quad(a[j], a[i], b[i], b[j], col, glow)
    m.quad(b[0], b[3], b[2], b[1], col, glow)


# ---------------------------------------------------------------------------------------------------------------- Westminster
def clock(far):
    m = M(1); W, H = 12.2, 54.0; lx(m, -7.4, 7.4, -1.5, 3.2, -7.4, 7.4, SHADE); lx(m, -6.9, 6.9, 3.2, 4.4, -6.9, 6.9, SAND); lx(m, -W / 2, W / 2, 4.4, H, -W / 2, W / 2, SHADE)
    for i in (-1, 1):
        for k in (-1, 1): m.lathe(i * 6.1, 0, k * 6.1, [(1.55, 0), (1.55, H), (1.8, H + 1)], 8 if not far else 6, SAND)
    def shaft():
        n = 7 if not far else 4
        for i in range(n + 1): x = -4.6 + 9.2 * i / n; lx(m, x - .24, x + .24, 4.4, H, -.62, 0, SAND)      # the ribs
        for j, y in enumerate((11.5, 19.5, 27.5, 35.5, 43.5, 51.0)):
            lx(m, -5, 5, y, y + .7, -.78, 0, PALE)
            if far: continue
            for i in range(7): x = -4.6 + 9.2 * (i + .5) / 7; pane(m, x, y - 5.6, .5, 4.6, -.03, *((LITW, .5) if (i + j) % 3 == 0 else ('#3b352b', .02)), arch=2)
    def dial():
        lx(m, -6.6, 6.6, H + 1.2, H + 2.2, -.5, 0, PALE); Y = H + 7.4
        m.lathe(0, Y, -.18, [(4.1, 0), (4.1, .3)], 28 if not far else 14, GILT, .5, axis=(0, 0, -1)); m.lathe(0, Y, -.55, [(3.62, 0), (.02, .02)], 28 if not far else 14, '#fff3d2', 1, axis=(0, 0, -1))
        for t in range(12 if not far else 0): a = t / 12 * 6.28318; m.rod((math.sin(a) * 2.9, Y + math.cos(a) * 2.9, -.62), (math.sin(a) * 3.5, Y + math.cos(a) * 3.5, -.62), .09, .09, 3, '#1d2430')
        for a, r, w in ((4.42, 2.3, .22), (2.65, 3.25, .13)): m.rod((-math.sin(a) * -.4, Y - math.cos(a) * .4, -.68), (math.sin(a) * r, Y + math.cos(a) * r, -.68), w, w * .5, 4, '#1d2430')
        if not far:
            for i in (-1, 1):
                for k in (-1, 1): lx(m, i * 5.0 - 1.1, i * 5.0 + 1.1, Y + k * 4.4 - .5, Y + k * 4.4 + .5, -.32, 0, GILT, .35)
        lx(m, -6.9, 6.9, H + 12.6, H + 13.6, -.75, 0, PALE)
    def bells():
        for i in range(6): x = -5.5 + 2.2 * i; lx(m, x - .32, x + .32, H + 13.6, H + 19.4, -.3, 0, SAND)
        for i in range(5): pane(m, -4.4 + 2.2 * i, H + 14, 1.5, 4.9, .25, '#e9f3c8', .8, arch=2)
        lx(m, -6.8, 6.8, H + 19.4, H + 20.3, -.7, 0, PALE); [pinnacle(m, x, H + 20.3, -.2, .5, 2.2, GILT) for x in np.linspace(-5.2, 5.2, 7)] if not far else None
    lx(m, -6.7, 6.7, H + 1, H + 13.6, -6.7, 6.7, SAND); lx(m, -6.0, 6.0, H + 13.6, H + 20, -6.0, 6.0, SHADE)
    for q in range(4):
        a = q * 90; r = math.radians(a); f = lambda d: (-math.sin(r) * d, -math.cos(r) * d)
        face(m, W, a, *f(W / 2), shaft); face(m, W, a, *f(6.72), dial); face(m, W, a, *f(6.3), bells)
    for i in (-1, 1):
        for k in (-1, 1): m.lathe(i * 6.5, H + 1, k * 6.5, [(1.3, 0), (1.3, 19.5), (1.0, 20)], 8 if not far else 5, SAND); pinnacle(m, i * 6.5, H + 20.6, k * 6.5, 1.1, 6, PALE, 6 if not far else 4)
    flood(m, .16, .46); n = len(m.V)
    pyramid(m, 0, H + 20.3, 0, 12.6, 12.6, 9.0, 7.4, 7.4, SLATE); lx(m, -4.0, 4.0, H + 29.3, H + 30, -4.0, 4.0, GILT, .35)
    for q in range(4):
        r = math.radians(q * 90)
        def lantern():
            for i in range(4): pane(m, -2.5 + 1.67 * i, H + 30.2, 1.15, 3.4, 0, '#f4ffd8', .95, arch=2)
        face(m, 7, q * 90, -math.sin(r) * 3.45, -math.cos(r) * 3.45, lantern)
        if not far:
            for y, o in ((H + 22.6, 5.5), (H + 25.4, 4.6)): face(m, 2, q * 90, -math.sin(r) * (o + .5), -math.cos(r) * (o + .5), lambda: (lx(m, -.7, .7, y, y + 1.5, 0, 1.6, GILT, .3), pyramid(m, 0, y + 1.5, .5, 1.5, 1.3, 1.1, .1, .1, SLATE)))
    lx(m, -3.4, 3.4, H + 30, H + 33.8, -3.4, 3.4, '#6b5c3c', .2); lx(m, -4.0, 4.0, H + 33.8, H + 34.5, -4.0, 4.0, GILT, .35); pyramid(m, 0, H + 34.5, 0, 7.4, 7.4, 8.4, .5, .5, SLATE); m.lathe(0, H + 42.8, 0, [(.5, 0, GILT), (.75, .6, GILT), (.2, 1.3, GILT), (.14, 4, GILT), (.02, 5, GILT)], 6, GILT, .4)
    for i in range(n, len(m.V)): m.K[i] = (max(m.K[i][0], 26), *m.K[i][1:])
    return m


def bay(m, x, w, y0, floors, far, k, col=SAND):      # one bay of the gothic front: a buttress with its pinnacle, windows between
    top = y0 + sum(floors) + 1; lx(m, x - w / 2 - .5, x - w / 2 + .5, -1.5, top + 1, -1.0, 0, col); pinnacle(m, x - w / 2, top + 1, -.5, .8, 4.6, PALE)
    y = y0
    for j, h in enumerate(floors):
        lx(m, x - w / 2 + .5, x + w / 2 - .5, y - .5, y, -.4, 0, PALE)
        if far: pane(m, x, y + .4, w * .62, h - 1.3, -.05, LITW, .34)
        else: [pane(m, x + (i - 1) * (w - 1.4) / 3, y + .4, (w - 2.4) / 3, h - 1.2, -.05, LITW, lit(k * 7 + j * 3 + i, .62, .6, .08), arch=2) for i in range(3)]
        y += h
    lx(m, x - w / 2 + .5, x + w / 2 - .5, y, y + 1.0, -.5, .2, PALE)


def parliament(far):      # 252 m along the river, its front −z; the great square tower at −x end, the slim spire in the middle
    m = M(2); L, D = 252, 40; lx(m, -L / 2, L / 2, -4, 19.6, 0, D, '#978668'); n = 42; w = L / n
    for i in range(n):
        x = -L / 2 + w * (i + .5); tall = i in (0, 1, 2, 12, 13, 28, 29, 39, 40, 41); fl = (5.6, 6.4, 5.4) + ((5.2,) if tall else ())
        if tall: lx(m, x - w / 2, x + w / 2, 19, 25.6, 0, 11, '#978668'); 
        bay(m, x, w, 1.2, fl, far, i)
    m.quad((-L / 2, 20.2, .5), (-L / 2, 29, 20), (L / 2, 29, 20), (L / 2, 20.2, .5), SLATE); m.quad((L / 2, 20.2, D), (L / 2, 29, 20), (-L / 2, 29, 20), (-L / 2, 20.2, D), SLATE)
    for q in (-1, 1): m.add([(q * L / 2, 19.6, 0), (q * L / 2, 29, 20), (q * L / 2, 19.6, D)], [(q, 0, 0)] * 3, rgb(SAND), [0, 1, 2] if q < 0 else [0, 2, 1])
    def back():      # the side away from the river: courts and halls, seen from the square
        for i in range(21): bay(m, -L / 2 + 12 * (i + .5), 12, 1.2, (5.6, 6.4, 5.4), 1, i)
    face(m, L, 180, 0, D, back)
    for x, ww in ((-117, 18), (-48, 12), (48, 12), (117, 18)): pyramid(m, x, 26.2, 6, ww, 11, 10, ww * .55, .5, SLATE)
    for q in (-1, 1):      # the short ends: the north one looks over the bridge
        def end():
            for i in range(6): bay(m, -15 + 6 * i, 6, 1.2, (5.6, 6.4, 5.4), far, i + 60)
        face(m, 36, -90 * q, q * L / 2, D / 2, end)
    X, Z, H = 98, 40, 68; lx(m, X - 11, X + 11, -4, H, Z - 11, Z + 11, '#978668')      # the square tower
    for q in range(4):
        r = math.radians(q * 90)
        def t():
            for i in range(3): [pane(m, -5.6 + 5.6 * i, y, 3.4, h, -.05, LITW, .5 if j else .3, arch=2) for j, (y, h) in enumerate(((22, 9), (34, 16), (53, 11)))]; [lx(m, x - .5, x + .5, 0, H, -.8, 0, SAND) for x in (-8.4, -2.8, 2.8, 8.4)]
            for y in (19, 32, 51.4, 66): lx(m, -10, 10, y, y + .9, -1, 0, PALE)
        face(m, 22, q * 90, X - math.sin(r) * 11, Z - math.cos(r) * 11, t)
    for i in (-1, 1):
        for k in (-1, 1): m.lathe(X + i * 11, 0, Z + k * 11, [(2.3, 0), (2.3, H + 3), (2.7, H + 4), (2.3, H + 5), (2.1, H + 12), (.1, H + 20)], 8 if not far else 6, SAND)
    m.rod((X, H, Z), (X, H + 24, Z), .28, .12, 5, WHITE)
    m.lathe(6, 0, 34, [(8, 18), (8, 38), (6.4, 40), (6, 52), (4.6, 54), (.2, 78)], 8, SAND); [pinnacle(m, 6 + math.cos(a) * 7.6, 38, 34 + math.sin(a) * 7.6, 1.1, 8, PALE) for a in np.arange(8) * .7854] if not far else None
    flood(m, .16, .42, high=60); return m


def arcs(m, x0, x1, n, spr, rise, top, z0, z1, col, dk, far, pier=3.0, foot=-8, pcol=STONE, ribs=0):      # n flat arches from x0 to x1: both faces, the soffit, piers with cutwaters
    span = (x1 - x0) / n; k = 10 if not far else 6
    for j in range(n):
        a, b = x0 + span * j + pier / 2, x0 + span * (j + 1) - pier / 2; X = np.linspace(a, b, k + 1); Y = spr + rise * np.sqrt(np.maximum(0, 1 - ((X - (a + b) / 2) / ((b - a) / 2)) ** 2))
        for i in range(k):
            m.quad((X[i + 1], Y[i + 1], z0), (X[i], Y[i], z0), (X[i], top, z0), (X[i + 1], top, z0), col); m.quad((X[i], Y[i], z1), (X[i + 1], Y[i + 1], z1), (X[i + 1], top, z1), (X[i], top, z1), col)
            m.quad((X[i], Y[i], z0), (X[i + 1], Y[i + 1], z0), (X[i + 1], Y[i + 1], z1), (X[i], Y[i], z1), dk)
            if not far: [m.quad((X[i + 1], Y[i + 1] - .02, z), (X[i], Y[i] - .02, z), (X[i], Y[i] + .9, z), (X[i + 1], Y[i + 1] + .9, z), PALE if ribs == 0 else ribs) for z in (z0 - .12,)]; m.quad((X[i], Y[i] - .02, z1 + .12), (X[i + 1], Y[i + 1] - .02, z1 + .12), (X[i + 1], Y[i + 1] + .9, z1 + .12), (X[i], Y[i] + .9, z1 + .12), PALE if ribs == 0 else ribs)
        if ribs and not far:
            for x in np.arange(a + 2, b - 1, 2.2): y = spr + rise * math.sqrt(max(0, 1 - ((x - (a + b) / 2) / ((b - a) / 2)) ** 2)); [lx(m, x - .12, x + .12, y + .5, top, *z, ribs) for z in ((z0 - .14, z0), (z1, z1 + .14))]
    for j in range(n + 1): x = x0 + span * j; lx(m, x - pier / 2, x + pier / 2, foot, top, z0 - .5, z1 + .5, pcol); [m.lathe(x, foot, z, [(pier * .72, 0), (pier * .72, spr - foot - .4), (pier * .3, spr - foot + .6)], 8, pcol) for z in (z0 - .5, z1 + .5)]
    lx(m, x0, x1, top - .1, top + .5, z0, z1, '#77777a')


def rail(m, x0, x1, y, z, col, h=1.1, solid=False, glow=0):
    if solid: lx(m, x0, x1, y, y + h, z - .18, z + .18, col, glow); return
    lx(m, x0, x1, y + h - .14, y + h, z - .1, z + .1, col); lx(m, x0, x1, y + .1, y + .24, z - .08, z + .08, col); [lx(m, x - .06, x + .06, y, y + h, z - .06, z + .06, col) for x in np.arange(x0, x1, 2.4)]


def under(m, x0, x1, z0, z1, y, col, step=9):      # a deck seen from below (box() has no underside), with its cross-beams
    m.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), col, both=True); [m.quad((x - .3, y - .5, z0), (x - .3, y - .5, z1), (x - .3, y, z1), (x - .3, y, z0), '#6d6a63', both=True) for x in np.arange(x0 + step / 2, x1, step)]
def globe3(m, x, y, z, h=4.2, col=GREEN, k=1.0): m.lathe(x, y, z, [(.34, 0), (.2, .5), (.12, .9), (.1, h)], 6, col); [m.ball(x + d, y + h + (.25 if not d else -.25), z, .28 * k, '#fff1d0', 6, 1) for d in (-.6, 0, .6)]; m.rod((x - .6, y + h - .5, z), (x + .6, y + h - .5, z), .05, .05, 4, col)


def br_west(far):      # seven green iron arches, level with the street it leaves
    m = M(3); L = 252; Z = 13; arcs(m, 0, L, 7, -3.4, 2.4, -.7, -Z, Z, GREEN, '#3f5a46', far, 3.4, -9, ribs='#7fa283'); [rail(m, 0, L, 0, z, '#6f9474', 1.3) for z in (-Z + .2, Z - .2)]; lx(m, 0, L, -.5, .02, -Z, Z, '#77777a')
    for q in (-1, 1): lx(m, 0, L, .02, .2, q * (Z - 2) - 1.8, q * (Z - 2) + 1.8, '#aaa59a')
    for j in range(8 if not far else 0): [globe3(m, L * j / 7, .2, z) for z in (-Z + .3, Z - .3)]
    light(m, lambda x, y, z: .34 if y < -.5 else .06, 0, '#bfe8b8', .3); return m


def br_rail(far):      # the railway bridge with its white footbridges hung from leaning masts; its deck 6.6 m over the street
    m = M(4); L = 330; Y = 6.6; lx(m, -64, L, Y - .9, Y, -8, 8, '#5b6268'); [lx(m, -64, L, Y, Y + 3.2, z - .2, z + .2, '#6a7278') for z in (-8, 8)]; lx(m, -66, -24, -3, Y - .9, -9, 9, '#8a5e4e'); lx(m, -66.5, -23.6, Y - .9, Y - .2, -9.6, 9.6, '#b0a793')
    for j in range(6): x = 34 + (L - 40) * j / 5; [m.lathe(x, -12, z, [(2.6, 0), (2.6, 10), (2, 12), (2, 17.6)], 8, '#8a8378') for z in (-5, 5)]
    for q in (-1, 1):
        z = q * 13; lx(m, 8, L, Y - .3, Y, z - 2.3, z + 2.3, '#c9ced0'); [rail(m, 8, L, Y, w, '#e8ecee', 1.2) for w in (z - 2.2, z + 2.2)] if not far else lx(m, 8, L, Y, Y + 1.2, z + q * 2.2 - .1, z + q * 2.2 + .1, '#dfe4e6')
        for j in range(6):
            x = 34 + (L - 40) * j / 5; t = (x, Y + 15, z + q * 4.5); m.rod((x, Y - 7, z - q * .5), t, .55, .28, 6, WHITE)
            for d in (-1, 1): [m.rod(t, (x + d * e, Y, z + q * 2), .1 if not far else .16, .1 if not far else .16, 3, '#f4f8ff') for e in ((9, 18, 27) if not far else (14, 27))]
    for i, v in enumerate(m.V): m.K[i] = (round(255 * (.5 if abs(v[2]) > 9.5 and v[1] > Y - .5 else .05)), 0, 0, 0)
    if not far: [m.box(x, Y + .5, 0, 18, 2.9, 3, '#e8e4da') for x in (90, 109, 128, 147, 166)]; [m.box(x + d, Y + 1.7, z, 1.8, 1.0, .1, LITW, glow=.9) for x in (90, 109, 128, 147, 166) for d in np.arange(-7, 8, 2.8) for z in (-1.53, 1.53)]
    under(m, -64, L, -8, 8, Y - .88, '#4d5459'); [under(m, 8, L, q * 13 - 2.3, q * 13 + 2.3, Y - .29, '#b9bfc2', 40) for q in (-1, 1)]; return m


def br_stone(far):      # long low white arches, five of them, over the street and the river
    m = M(5); L = 372; Y = 7.0; arcs(m, -17, L - 6, 6, 1.0, 4.9, Y - .5, -12, 12, '#c4c0b5', '#a19d92', far, 4, -10, '#d2cdc0'); lx(m, -46, -16, -2, Y, -12, 12, '#d2cdc0'); [rail(m, -46, L, Y, z, '#e2dfd5', 1.15, True) for z in (-11.8, 11.8)]
    for x in np.arange(6, L, 31) if not far else (): [m.lathe(x, Y, z, [(.13, 0), (.09, 7)], 5, '#8b9092') or m.box(x, Y + 7, z, 1.1, .16, .5, '#fff1d0', glow=1) for z in (-10.6, 10.6)]
    light(m, lambda x, y, z: .34 if y < Y - .4 else .08, 0, '#cfe0ff', .22); return m


def br_red(far):      # five iron arches in red and white on granite piers with pulpits
    m = M(6); L = 320; Y = 6.6; arcs(m, 20, L, 5, -1.0, 6.0, Y - .6, -14, 14, '#a5423a', '#7a3a36', far, 4.4, -10, '#b9a99a', ribs='#efe6da'); lx(m, -26, 20, Y - 1.1, Y, -14, 14, '#a5423a'); [(m.lathe(x, -2, z, [(1.25, 0), (1.05, .9), (.95, Y - .4), (1.35, Y + .5), (1.35, Y + 1)], 10 if not far else 6, '#b9a99a'), lx(m, x - 1.4, x + 1.4, -2, -1.2, z - 1.4, z + 1.4, '#a5968a')) for x in (-24, 18) for z in (-12, -4, 4, 12)]
    [rail(m, -26, L, Y, z, '#efe6da', 1.3) for z in (-13.8, 13.8)]; lx(m, -26, L, Y - .1, Y + .05, -14, 14, '#77777a')
    for j in range(6): x = 20 + (L - 20) * j / 5; [(m.lathe(x, Y - 7, z, [(2.0, 0), (2.0, 6.4), (2.7, 7.2), (2.7, 9)], 8, '#cdbfb0'), m.lathe(x, -8, z, [(1.7, 0), (1.7, 9)], 8, '#8c4038')) for z in (-15, 15)]
    for x in np.arange(-10, L, 30) if not far else (): [globe3(m, x, Y, z, 4.4, '#a5423a') for z in (-13.6, 13.6)]
    light(m, lambda x, y, z: .36 if y < Y - .4 else .08, 0, '#ffb9a0', .25); under(m, -26, 20, -14, 14, Y - 1.08, '#8a4a42'); return m


def br_flat(far):      # a plain bridge of three concrete spans, high over the street
    m = M(7); L = 330; Y = 7.4; arcs(m, 60, L, 3, 0, 4.4, Y - .6, -14, 14, '#c9c5ba', '#a8a498', far, 5, -10, '#bdb8ab'); lx(m, -26, 60, Y - 1.6, Y, -14, 14, '#c9c5ba'); [(m.lathe(x, -2, z, [(.85, 0), (.8, Y - .9), (1.3, Y + .4)], 10 if not far else 6, '#bdb8ab')) for x in (-24, 13, 34) for z in (-11, 0, 11)]; [rail(m, -26, L, Y, z, '#b8b2a6', 1.1, True) for z in (-13.8, 13.8)]
    [lx(m, -26, L, Y - .5, Y - .3, z - .05, z + .05, '#ff5a48', 1) for z in (-14.1, 14.1)]; light(m, lambda x, y, z: .2, 0, '#ffd0c4', .2); under(m, -26, 60, -14, 14, Y - 1.58, '#a39f94'); return m


# ---------------------------------------------------------------------------------------------------------------- Tower Bridge and the Tower
TB = dict(span=30.5, deck=8.6, w=16, d=19)


def tower_bridge(far):
    m = M(8); S, Y, W, D = TB['span'], TB['deck'], TB['w'], TB['d']; G, GD = '#b1a68f', '#8c806a'; s8 = 8 if not far else 6
    for q in (-1, 1):
        X = q * (S + W / 2); lx(m, X - W / 2 - 2.5, X + W / 2 + 2.5, -10, Y - 2.6, -D / 2 - 5, D / 2 + 5, '#b7ab96'); [m.lathe(X, -10, z, [(W / 2 + 2.4, 0), (W / 2 + 2.4, Y + 7)], 12 if not far else 8, '#b7ab96') for z in (-D / 2 - 5, D / 2 + 5)]; lx(m, X - W / 2 - 2.5, X + W / 2 + 2.5, Y - 2.6, Y, -D / 2 - 1, D / 2 + 1, '#b7ab96')
        # its body, open to the road below: two legs and what they carry
        for k in (-1, 1): lx(m, X - W / 2, X + W / 2, Y, Y + 11, k * D / 2 - (D / 2 - 5 if k > 0 else 0), k * D / 2 + (D / 2 - 5 if k < 0 else 0), G)
        lx(m, X - W / 2, X + W / 2, Y + 11, 47, -D / 2, D / 2, G)
        for a in (90, -90):      # the faces the road goes through
            def gate():
                archring(m, 4.7, .9, Y + 5.4, -.5, 0, PALE, 10 if not far else 6); archface(m, 4.7, Y + 5.4, Y + 11.2, -.02, GD, 10 if not far else 6)
                for y, h in ((Y + 13, 6), (Y + 22, 5.5), (Y + 30.5, 5)): [pane(m, x, y, 1.7, h, -.05, LITW, .55, arch=2) for x in (-4.6, -1.55, 1.55, 4.6)]
                for y in (Y + 11.4, Y + 20.5, Y + 29, 46): lx(m, -D / 2, D / 2, y, y + .7, -.6, 0, PALE)
            face(m, D, a, X - math.sin(math.radians(a)) * W / 2, 0, gate)
        for a in (0, 180):
            def side():
                for y, h in ((Y + 3, 6), (Y + 13, 6), (Y + 22, 5.5), (Y + 30.5, 5)): [pane(m, x, y, 1.7, h, -.05, LITW, .55, arch=2) for x in (-3.6, 0, 3.6)]
                for y in (Y + 11.4, Y + 20.5, Y + 29, 46): lx(m, -W / 2, W / 2, y, y + .7, -.6, 0, PALE)
                m.add([(5, 46.7, -.3), (-5, 46.7, -.3), (0, 55, -.3)], [(0, 0, -1)] * 3, rgb(G), [0, 1, 2]); pane(m, 0, 47.6, 2, 4, -.36, LITW, .6, arch=2)
            face(m, W, a, X, -D / 2 if a == 0 else D / 2, side)
        for i in (-1, 1):
            for k in (-1, 1): x, z = X + i * W / 2, k * D / 2; m.lathe(x, Y - 3, z, [(2.1, 0), (2.1, 43), (2.6, 44), (2.5, 47)], s8, PALE); m.lathe(x, 52.4, z, [(2.3, 0, SLATE), (.12, 9, SLATE), (.05, 11.5, GILT)], s8, SLATE)
        pyramid(m, X, 47, 0, W - 1, D - 1, 14, 3, 5, SLATE); lx(m, X - 1.6, X + 1.6, 61, 62, -2.6, 2.6, GILT, .4); m.lathe(X, 62, 0, [(.6, 0), (.12, 2), (.05, 6)], 6, GILT, .4)
    for k in (-1, 1):      # the two high walks
        z = k * 6; lx(m, -S, S, 39.5, 43.4, z - 1.7, z + 1.7, '#dfe6e8'); [lx(m, -S, S, y, y + .5, z - 1.95, z + 1.95, BLUE) for y in (39.0, 43.4)]
        for x in np.arange(-S + 2, S, 3.8): [lx(m, x - .15, x + .15, 39.5, 43.4, z + e * 1.8 - .1, z + e * 1.8 + .1, BLUE) for e in (-1, 1)]; [pane(m, x + 1.9, 40.6, 2.4, 1.8, z - 1.74, WARM, .7)]
    for q in (-1, 1):      # the side spans: a deck hung from two great chains, a small gate tower on each bank
        x0, x1 = q * (S + W), q * (S + W + 80); a, b = sorted((x0, x1)); lx(m, a, b, Y - 1.4, Y, -9, 9, '#6f8896'); [rail(m, a, b, Y, z, BLUE, 1.4) for z in (-8.8, 8.8)] if not far else [lx(m, a, b, Y, Y + 1.3, z - .1, z + .1, BLUE) for z in (-8.8, 8.8)]
        n = 20 if not far else 10; c = lambda t: Y + 2.2 + 31 * (1 - t) ** 2 if t < .78 else Y + 2.2 + 31 * .22 ** 2 + (t - .78) / .22 * 9
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            for z in (-9, 9):
                for o, r in ((0, .55), (2.6 * math.sin(min(1, t0 / .78) * 3.14159) if t0 < .78 else 0, .3)): p0, p1 = (x0 + (x1 - x0) * t0, c(t0) + o, z), (x0 + (x1 - x0) * t1, c(t1) + (2.6 * math.sin(min(1, t1 / .78) * 3.14159) if t1 < .78 and o else 0), z); m.rod(p0, p1, r, r, 4 if not far else 3, BLUE)
                m.rod((x0 + (x1 - x0) * t1, Y, z), (x0 + (x1 - x0) * t1, c(t1), z), .13, .13, 3, WHITE)
        for k in (-1, 1): lx(m, x1 - 5, x1 + 5, -6, Y + 15, k * 9 - 2.6, k * 9 + 2.6, G); [m.lathe(x1 + i * 5, Y, k * 9 + e * 2.6, [(1.0, 0), (1.0, 17), (.1, 22)], 6, PALE) for i in (-1, 1) for e in (-1, 1)] if not far else None
        lx(m, x1 - 5, x1 + 5, Y + 9, Y + 15, -9, 9, G); pyramid(m, x1, Y + 15, 0, 10, 23, 6, 1, 14, SLATE)
        for a in (90, -90): face(m, 18, a, x1 - math.sin(math.radians(a)) * 5.02, 0, lambda: ([pane(m, x, Y + 10.4, 1.4, 3.4, -.03, LITW, .6, arch=2) for x in (-5, -2.5, 0, 2.5, 5)]))
    light(m, lambda x, y, z: .2 + .3 * min(1, max(0, y - 4) / 40), 0, '#ffd9a8', .12, 60); return m


def leaf(far):      # one half of the road between the towers; its hinge at the origin, it reaches 30.4 m along +x
    m = M(9); L = 30.4; m.quad((-4, 0, -8.6), (-4, 0, 8.6), (L, 0, 8.6), (L, 0, -8.6), '#6d7276'); lx(m, L - .5, L, -.8, .02, -8.6, 8.6, BLUE)
    for z in (-8.6, 8.6, 0, -4.3, 4.3):
        n = 6
        for i in range(n): x0, x1 = L * i / n, L * (i + 1) / n; h = lambda x: 1.0 + 3.6 * (1 - x / L) ** 1.5; [m.quad((x1, -h(x1), z + e), (x0, -h(x0), z + e), (x0, -.02, z + e), (x1, -.02, z + e), BLUE if abs(z) > 8 else '#4a6a7c', both=True) for e in ((-.1, .1) if abs(z) > 8 else (0,))]; m.quad((x0, -h(x0), z - .5), (x1, -h(x1), z - .5), (x1, -h(x1), z + .5), (x0, -h(x0), z + .5), '#dfe6e8', both=True)
    for z in (-8.5, 8.5): rail(m, 0, L, 0, z, BLUE, 1.4)
    for i, v in enumerate(m.V): m.K[i] = (round(255 * (.3 if v[1] < -.3 else .12)), 0, 0, 0)
    return m


def white_tower(far):
    m = M(10); W, D, H = 36, 33, 27; C = '#bdb39c'; lx(m, -W / 2 - .8, W / 2 + .8, -3, 3, -D / 2 - .8, D / 2 + .8, '#b8ae98'); lx(m, -W / 2, W / 2, 3, H, -D / 2, D / 2, C)
    for a, w, o in ((0, W, D / 2), (90, D, W / 2), (180, W, D / 2), (270, D, W / 2)):
        def f():
            n = 5
            for i in range(n + 1): x = -w / 2 + w * i / n; lx(m, x - .8, x + .8, 0, H - 2, -.7, 0, PALE)
            for i in range(n):
                x = -w / 2 + w * (i + .5) / n
                for y, h, ww in ((6, 1.8, .7), (12, 3, 1.7), (19, 3.2, 1.9)): (archring(m, ww / 2, .3, y + h - ww / 2, -.18, 0, PALE, 6), turn(m, len(m.V), 0)) if False else None; lx(m, x - ww / 2 - .35, x + ww / 2 + .35, y - .3, y + h + .5, -.14, 0, PALE); pane(m, x, y, ww, h, -.18, LITW if i % 2 else '#4a4438', .5 if i % 2 else .03, arch=1)
            [lx(m, x - .9, x + .9, H, H + 1.7, 0, .7, C) for x in np.arange(-w / 2 + 1.5, w / 2, 3.1)]
        r = math.radians(a); face(m, w, a, -math.sin(r) * o, -math.cos(r) * o, f)
    for i in (-1, 1):
        for k in (-1, 1): x, z = i * W / 2, k * D / 2; (lx(m, x - 3, x + 3, -2, H + 8, z - 3, z + 3, C) if (i, k) != (1, 1) else m.lathe(x, -2, z, [(4, 0), (4, H + 10)], 12, C)); [pane(m, x + (1.3 if e else -1.3), H + 3.4, 1.0, 2.6, z - 3.04, LITW, .6, arch=1) for e in (0, 1)]; m.lathe(x, H + 8, z, [(3.9, 0, PALE), (3.9, .5, PALE), (3.3, .5, LEAD), (3.5, 2, LEAD), (2.6, 4, LEAD), (.7, 5.6, LEAD), (.12, 6.4, GILT), (.06, 10, GILT)], 10 if not far else 6, LEAD)
    flood(m, .3, .34, tint=.12, warm='#ffdcae'); return m


def tw_wall(far):      # 16 m of the outer wall
    m = M(11); C = '#b9ab90'; lx(m, -8, 8, -4, 8.6, 0, 2.2, C); lx(m, -8, 8, 7.4, 7.9, -.25, 0, PALE); [lx(m, x - .8, x + .8, 8.6, 10, 0, .7, C) for x in np.arange(-7.2, 8, 2.9)]
    R = np.random.default_rng(4)
    if not far: [lx(m, x, x + R.uniform(.7, 1.5), y, y + .42, -.05, 0, C2) for x, y, C2 in ((R.uniform(-7.8, 6.4), R.uniform(0, 7), R.choice(['#a89a7e', '#c8bba0', '#9c8f76'])) for _ in range(26))]; [pane(m, x, 3.6, .22, 1.8, -.03, '#3b352b', .02) for x in (-5, 0, 5)]
    flood(m, .34, .1, tint=.2); return m


def tw_round(far):
    m = M(12); C = '#bfb195'; m.lathe(0, -4, 0, [(6.4, 0), (5.4, 4), (5.2, 15.4), (5.6, 16), (5.6, 17)], 14 if not far else 8, C)
    for i in range(10 if not far else 0): a = i / 10 * 6.28318; m.box(math.sin(a) * 5.2, 13, math.cos(a) * 5.2, 1.7, 1.5, .8, C, yaw=a)
    for a in (-60, 0, 60, 180): n = len(m.V); [pane(m, 0, y, .5, 1.9, -5.4, LITW, .6, arch=1) for y in (3.5, 8.5)]; turn(m, n, a)
    n = len(m.V); flood(m, .34, .14, tint=.2); return m


# ---------------------------------------------------------------------------------------------------------------- St Paul's
def dome(far):      # long axis x (west front at +x), the south side −z
    m = M(13); S, S2 = '#b9b2a1', '#9b9382'; sg = 32 if not far else 16
    def block(x0, x1, z0, z1, top=31, sides='nsew'):
        lx(m, x0, x1, -3, top, z0, z1, S2)
        for a, w, cx, cz in ((0, x1 - x0, (x0 + x1) / 2, z0), (180, x1 - x0, (x0 + x1) / 2, z1), (90, z1 - z0, x0, (z0 + z1) / 2), (270, z1 - z0, x1, (z0 + z1) / 2)):
            def f():
                n = max(2, round(w / 7.6)); u = w / n
                for y in (0, 14.6, 16, top - 2.2, top): lx(m, -w / 2 - .4, w / 2 + .4, y - .7, y, -.9, 0, S)
                for i in range(n + 1): x = -w / 2 + u * i; [lx(m, max(-w / 2, x - 1.1), min(w / 2, x + 1.1), y0, y1, -.45, 0, S) for y0, y1 in ((0, 14), (16, top - 2.8))]
                for i in range(n): x = -w / 2 + u * (i + .5); pane(m, x, 4, 2.7, 7.4, -.04, LITW, .42, arch=1); lx(m, x - 1.9, x + 1.9, 19, 25.6, -.3, 0, S); pane(m, x, 19.8, 2.0, 5, -.34, '#7d7565', .1, arch=1)
                if not far: [lx(m, x - .28, x + .28, top, top + 1.5, -.5, 0, S) for x in np.arange(-w / 2, w / 2 + .1, 1.6)]; lx(m, -w / 2, w / 2, top + 1.4, top + 1.8, -.6, .2, S)
            face(m, w, a, cx, cz, f)
    block(-70, -20, -18.5, 18.5); block(20, 74, -18.5, 18.5); block(-20, 20, -36, 36)
    m.lathe(0, 0, -36, [(9.5, -1), (9.5, 1)], 16, S); [m.lathe(math.sin(a) * 8.2, 1, -36 - math.cos(a) * 8.2, [(.9, 0), (.75, 12)], 8 if not far else 5, S) for a in np.linspace(-1.3, 1.3, 6)]; m.lathe(0, 13, -36, [(9.6, 0), (9.6, 2), (8, 2.6), (.1, 6)], 16 if not far else 8, S)
    for k in (-1, 1):      # the west front's towers
        x, z = -70, k * 15; lx(m, x - 6, x + 6, -3, 36, z - 6, z + 6, S); [m.lathe(x, y, z, p, 12 if not far else 8, S) for y, p in ((36, [(5.4, 0), (5.4, 1.2), (4.2, 1.3), (4.2, 11), (5.2, 11.6), (5.2, 12.6)]), (48.6, [(3.4, 0), (3.4, 6), (4, 6.6), (3.2, 8), (2.2, 11), (.8, 12.4), (.5, 15), (.1, 17.5)]))]
        for i in range(8 if not far else 0): a = i * .7854; m.lathe(x + math.sin(a) * 5, 37.3, z + math.cos(a) * 5, [(.55, 0), (.48, 10)], 6, PALE)
    lx(m, -80, -70, -3, 1, -16, 16, S); [m.lathe(-78, 1, z, [(1.1, 0), (.9, 13)], 8 if not far else 5, S) for z in np.linspace(-13, 13, 6)]; lx(m, -80, -70, 14, 16.6, -15.5, 15.5, S)
    m.add([(-80, 29, -14), (-80, 29, 14), (-80, 37, 0)], [(-1, 0, 0)] * 3, rgb(S), [0, 1, 2]); lx(m, -80, -70, 27, 29, -15.5, 15.5, S); [m.lathe(-78, 16.6, z, [(.95, 0), (.8, 10.4)], 8 if not far else 5, S) for z in np.linspace(-13, 13, 6)]
    m.lathe(0, 31, 0, [(21, 0), (21, 6), (19.4, 6.6), (17.2, 6.7)], sg, S2); m.lathe(0, 37.6, 0, [(16.4, 0), (16.4, 14)], sg, S2)      # drum, colonnade
    for i in range(32 if not far else 16):
        a = i / (32 if not far else 16) * 6.28318; m.lathe(math.sin(a) * 20, 37.6, math.cos(a) * 20, [(1.0, 0), (.8, 12.4)], 7 if not far else 4, PALE)
        n = len(m.V); pane(m, 0, 40, 1.7, 8, -16.5, LITW, .7, arch=1); turn(m, n, math.degrees(a) + 5.6)
    m.lathe(0, 50, 0, [(21.4, 0), (21.6, 1.6), (21.2, 2.6), (20.6, 2.7), (17.6, 2.8), (17.6, 9), (18.2, 9.6), (17.4, 10.4)], sg, S)
    n = len(m.V); D = [(17.2 * math.cos(t), 60.4 + 21.5 * math.sin(t)) for t in np.linspace(0, 1.40, 10 if not far else 6)]; m.lathe(0, 0, 0, D, sg, LEAD)
    for i in range(32 if not far else 0): a = i / 32 * 6.28318; [m.rod((math.sin(a) * p[0], p[1], math.cos(a) * p[0]), (math.sin(a) * q[0], q[1], math.cos(a) * q[0]), .3, .3, 3, '#93a1a8') for p, q in zip(D, D[1:])]
    m.lathe(0, 81.4, 0, [(4.4, 0), (4.4, 1), (2.8, 1.2), (2.8, 9), (3.4, 9.6), (2.3, 11), (2, 14), (1.4, 16), (.5, 17.5)], 12 if not far else 8, PALE); m.ball(0, 100.2, 0, 1.5, GILT, 10, .5); lx(m, -.22, .22, 101, 108, -.22, .22, GILT, .5); lx(m, -1.7, 1.7, 104.4, 105, -.22, .22, GILT, .5)
    flood(m, .16, .46, tint=.14, warm='#ffdcae', high=100); return mirror(m)


# ---------------------------------------------------------------------------------------------------------------- the Mall
def front(m, w, H, n, far, k0=0, cols=False, col=STONE):      # a classical front: rusticated foot, two rows of windows, cornice, balustrade
    lx(m, -w / 2, w / 2, 0, 6, -.7, 0, '#aaa28f'); lx(m, -w / 2 - .3, w / 2 + .3, 6, 6.8, -1.1, 0, PALE); u = w / n
    for i in range(n):
        x = -w / 2 + u * (i + .5); pane(m, x, 1.0, 1.7, 3.5, -.74, LITW, lit(k0 + i, .6)); pane(m, x, 8.2, 1.8, 4.6, -.05, WARM, lit(k0 + i + 9, .85, .75)); pane(m, x, 15, 1.7, 2.6, -.05, LITW, lit(k0 + i + 5, .55))
        if not far: lx(m, x - 1.4, x + 1.4, 13.0, 13.5, -.5, 0, PALE); lx(m, x - 1.25, x + 1.25, 7.7, 8.1, -.6, 0, PALE); [lx(m, x + e * 1.15 - .16, x + e * 1.15 + .16, 8.1, 13, -.2, 0, PALE) for e in (-1, 1)]
    for i in range(n + 1):
        x = -w / 2 + u * i
        if cols: m.lathe(x, 6.8, -.6, [(.85, 0), (.7, 1), (.62, 10), (.9, 11)], 8 if not far else 5, PALE)
        else: lx(m, x - .55, x + .55, 6.8, H - 2, -.35, 0, PALE)
    lx(m, -w / 2 - .5, w / 2 + .5, H - 2, H - .6, -1.2, 0, PALE); lx(m, -w / 2 - .7, w / 2 + .7, H - .6, H, -1.5, .4, PALE); [lx(m, x - .16, x + .16, H, H + 1.2, -.5, -.2, PALE) for x in np.arange(-w / 2, w / 2, .9)] if not far else None; lx(m, -w / 2, w / 2, H + 1.2, H + 1.6, -.7, .1, PALE)


def pediment(m, x, y, w, h, z0, z1): m.add([(x + w / 2, y, z0), (x - w / 2, y, z0), (x, y + h, z0)], [(0, 0, -1)] * 3, rgb(PALE), [0, 1, 2]); m.quad((x - w / 2 - .5, y, z0 - .4), (x - w / 2 - .5, y, z1), (x, y + h + .4, z1), (x, y + h + .4, z0 - .4), PALE); m.quad((x, y + h + .4, z0 - .4), (x, y + h + .4, z1), (x + w / 2 + .5, y, z1), (x + w / 2 + .5, y, z0 - .4), PALE)


def palace(far):
    m = M(14); H = 21; lx(m, -56, 56, -2, H, 0, 40, '#a69c88')
    for x, w, n, z, c in ((-35, 24, 6, 0, 0), (35, 24, 6, 0, 0), (0, 22, 5, -3, 1), (-51.5, 13, 3, -2.4, 1), (51.5, 13, 3, -2.4, 1), (-17, 12, 3, 0, 0), (17, 12, 3, 0, 0)):
        k = len(m.V)
        if z: lx(m, -w / 2, w / 2, -2, H, 0, 4, '#a69c88')
        front(m, w, H, n, far, int(x), bool(c)); (pediment(m, 0, H + 1.6, w, 3.6, -1, 5), lx(m, -w / 2, w / 2, H, H + 1.7, -.6, 5, STONE)) if c else None; turn(m, k, 0, x, 0, z)
    lx(m, -6, 6, 6.4, 7.0, -6.2, -3, PALE); [lx(m, x - .12, x + .12, 7, 8.2, -6.2, -6, PALE) for x in np.arange(-5.9, 6, .75)]; lx(m, -6, 6, 8.1, 8.4, -6.3, -5.9, PALE); m.rod((0, H + 5, 2), (0, H + 21, 2), .2, .1, 6, WHITE)
    # the flag
    for i in range(6): x0, x1 = .2 + i * 1.3, 1.5 + i * 1.3; z = lambda x: 2 + .5 * math.sin(x * 1.1); [m.quad((x1, y, z(x1)), (x0, y, z(x0)), (x0, y + h, z(x0)), (x1, y + h, z(x1)), c, .3, both=True) for y, h, c in ((H + 15.6, 1.6, '#23418f'), (H + 17.2, 1.4, '#c8283a'), (H + 18.6, 1.6, '#23418f'))]
    flood(m, .30, .36, tint=.16, warm='#ffd59a'); return m


def gates(far):      # the railings before the court: 56 m, with one pair of gilded gates in the middle
    m = M(15)
    for x in (-28, -14, -5, 5, 14, 28): lx(m, x - .8, x + .8, 0, 5, -.8, .8, STONE); m.lathe(x, 5, 0, [(1.1, 0), (.5, .4), (.12, .6), (.1, 1.4)], 6, IRON); m.ball(x, 6.8, 0, .5, '#fff1d0', 8, 1)
    for a, b in ((-28, -14), (-14, -5), (5, 14), (14, 28), (-5, 5)):
        g = b - a == 10; lx(m, a + .8, b - .8, 3.1, 3.3, -.07, .07, IRON); lx(m, a + .8, b - .8, .3, .5, -.07, .07, IRON)
        for x in np.arange(a + 1, b - .9, .45 if not far else 1.4): lx(m, x - .035, x + .035, 0, 3.9 if not g else 4.6, -.035, .035, IRON); lx(m, x - .07, x + .07, 3.9 if not g else 4.6, 4.2 if not g else 5.0, -.07, .07, GILT, .3)
        if g: m.ring(0, 2.6, 0, .9, .14, 12, GILT)
    return m


def memorial(far):
    m = M(16); s = 24 if not far else 14; W2 = '#cfc9bc'
    for r, h, y in ((17, .5, 0), (15.6, .5, .5), (14.2, .5, 1.0)): m.lathe(0, y - .3, 0, [(r, 0), (r, h + .3), (.1, h + .31)], s, '#cfc7b6')
    m.lathe(0, 1.5, 0, [(12.6, 0), (12.6, 1.6), (12.2, 1.7), (.1, 1.71)], s, W2)
    for a in range(4):
        n = len(m.V); lx(m, -2.2, 2.2, 3.2, 6, -8.4, -4.6, W2); fig(m, 0, 6, -6.6, 3.2, W2, arms=((-.3, .5, -.2), (.35, .7, 0))); lx(m, -1.6, 1.6, 3.2, 8.6, -4.6, -3, W2); turn(m, n, a * 90)
        n = len(m.V); lx(m, -1.2, 1.2, 1.5, 2.6, -15, -12.6, '#cfc7b6'); m.lathe(0, 2.6, -14, [(.9, 0), (.7, 1.2), (.4, 2)], 7, '#4a4038'); fig(m, .6, 2.6, -14.6, 2.8, '#4a4038'); turn(m, n, a * 90 + 45)
    pyramid(m, 0, 3.2, 0, 7, 7, 11, 3.8, 3.8, W2); lx(m, -2.4, 2.4, 14.2, 15.2, -2.4, 2.4, W2); m.ball(0, 15.9, 0, 1.0, '#b98c3a', 10, .2); fig(m, 0, 16.6, 0, 3.8, '#b98c3a', arms=((-.3, .9, 0), (.35, .55, -.2)))
    flood(m, .4, .5, tint=.12, warm='#ffdcae'); return m


def adm_arch(far):      # a palace over the road: one great arch the ride goes under, two low ones for those on foot; its wings lean forward
    m = M(17); H, D = 26, 17; T = 14.4; k = 12 if not far else 7
    def bays(half, spr, w, x):      # the pierced wall about an opening, front, back and inside
        for a, z in ((0, -D / 2), (180, D / 2)):
            n = len(m.V); archface(m, half, spr, T, -.0, '#9f9683', k); archring(m, half, 1.0, spr, -.5, 0, '#b0a793', k); [lx(m, e * (half + w / 2) - w / 2, e * (half + w / 2) + w / 2, 0, T, 0, .6, '#9f9683') for e in (-1, 1)]; turn(m, n, a, x, 0, z)
        A = np.linspace(0, np.pi, k + 1); p = lambda t, z: (x - math.cos(t) * half, spr + math.sin(t) * half, z); [m.quad(p(a, -D / 2), p(b, -D / 2), p(b, D / 2), p(a, D / 2), '#8f8674') for a, b in zip(A, A[1:])]
        for e in (-1, 1): xx = x + e * half; m.quad((xx, 0, -D / 2), (xx, spr, -D / 2), (xx, spr, D / 2), (xx, 0, D / 2), '#8f8674', both=True)
    bays(11, 2.6, 3.2, 0); [bays(2.6, 5.4, 2.2, q * 19) for q in (-1, 1)]; [lx(m, *sorted((q * 23.8, q * 30)), 0, T, -D / 2, D / 2, '#9f9683') for q in (-1, 1)]; lx(m, -30, 30, T, H, -D / 2, D / 2, '#968d7b')
    for a, z in ((0, -D / 2), (180, D / 2)):
        def f():
            lx(m, -30.3, 30.3, T, T + .9, -1, 0, '#b0a793'); lx(m, -30.6, 30.6, H - 1, H, -1.3, .3, '#b0a793'); lx(m, -30, 30, H, H + 1.3, -.4, 0, '#b0a793')
            for i in range(15): x = -28 + 4 * i; pane(m, x, T + 2, 1.6, 3.4, -.05, LITW, lit(i, .75)); pane(m, x, T + 7, 1.5, 2.6, -.05, LITW, lit(i + 20, .5)); lx(m, x - 2.3, x - 1.7, T + .9, H - 1, -.4, 0, '#b0a793')
            [m.lathe(x, 0, -1.2, [(.95, 0), (.75, 1), (.65, 12.6), (1, 13.6)], 8, '#b0a793') for x in (-15.2, -12.4, 12.4, 15.2)]
        face(m, 60, a, 0, z, f)
    for q in (-1, 1):
        n = len(m.V); lx(m, -14, 14, -2, H - 3, 0, D - 3, '#968d7b'); front(m, 28, H - 3, 7, far, q * 9); turn(m, n, q * 24, q * 42.4, 0, -D / 2 - 5.5 + (0))
        n = len(m.V); face(m, 28, 180, 0, D - 3, lambda: front(m, 28, H - 3, 7, 1, q * 4)); turn(m, n, q * 24, q * 42.4, 0, -D / 2 - 5.5)
    flood(m, .2, .28, tint=.1, warm='#ffd59a'); return m


def column(far):
    m = M(18); G = '#b9b0a0'; [lx(m, -r, r, y, y + .5, -r, r, G) for r, y in ((8, 0), (7.3, .5), (6.6, 1.0))]; lx(m, -3.6, 3.6, 1.5, 10, -3.6, 3.6, G); lx(m, -4, 4, 10, 10.8, -4, 4, PALE); [face(m, 5, a, -math.sin(math.radians(a)) * 3.62, -math.cos(math.radians(a)) * 3.62, lambda: lx(m, -2.6, 2.6, 3.4, 8.6, -.12, 0, '#4a4038')) for a in (0, 90, 180, 270)]
    m.lathe(0, 10.8, 0, [(2.6, 0), (2.4, 1), (1.85, 1.6), (1.65, 30), (1.75, 31), (2.7, 34), (2.9, 35)], 16 if not far else 8, PALE); lx(m, -2.6, 2.6, 45.8, 46.8, -2.6, 2.6, '#4a4038'); m.lathe(0, 46.8, 0, [(1.4, 0), (1.3, 1.6)], 8, PALE); fig(m, 0, 48.4, 0, 5.6, PALE, arms=((-.2, .4, -.15), (.24, .3, -.1)), hat='bicorne' if False else None); lx(m, -.75, .75, 53.9, 54.5, -.3, .3, PALE); flood(m, .3, .5, tint=.14, warm='#ffdcae'); return m


def lion(far):
    m = M(19); B = '#5d5a50'; lx(m, -1.7, 1.7, 0, 2.6, -4, 4, '#b9b0a0'); lx(m, -1.9, 1.9, 2.6, 3, -4.2, 4.2, PALE); s = 8 if not far else 6
    m.lathe(0, 4.1, 3.2, [(.2, 0), (1.1, .4), (1.15, 1.6), (.95, 3.2), (1.15, 4.6), (.7, 5.4)], s, B, axis=(0, .12, -1)); m.lathe(0, 5.1, -1.6, [(.3, 0), (1.45, .5), (1.35, 1.4), (.85, 2.2)], s, '#524f46', axis=(0, .5, -1)); m.ball(0, 6.1, -2.7, .85, B, s); m.box(0, 5.55, -3.5, .7, .6, .6, B)
    for x in (-.85, .85): m.rod((x, 3.3, -1.2), (x, 3.3, -3.9), .42, .36, 5, B); m.ball(x, 3.9, 2.6, .95, B, 6); m.ball(x * .75, 6.85, -2.4, .22, B, 5)
    m.rod((1.1, 3.3, 3.2), (1.4, 3.2, .8), .16, .2, 4, B); flood(m, .14, .1, tint=.1); return m


def basin(far):      # a great quatrefoil basin with its jets
    m = M(20); s = 28 if not far else 14; m.lathe(0, -.3, 0, [(10.4, 0), (10.4, 1), (10.1, 1.2), (9.6, 1.2), (9.6, .7)], s, '#aaa28f'); m.lathe(0, .4, 0, [(9.7, 0), (.1, .02)], s, '#4f9aa0', .35, .9); m.lathe(0, 0, 0, [(1.5, 0), (1.1, 1.4), (.7, 2.4), (2.9, 3.4), (3.1, 3.7), (.6, 3.6), (.45, 5), (1.6, 5.7), (1.7, 5.9), (.2, 5.8)], 14 if not far else 8, '#aaa28f')
    R = np.random.default_rng(2); jet = lambda a, r0, y0, r1, y1, top: [m.rod((math.sin(a) * (r0 + (r1 - r0) * t), y0 + (y1 - y0) * t + top * 4 * t * (1 - t), math.cos(a) * (r0 + (r1 - r0) * t)), (math.sin(a) * (r0 + (r1 - r0) * u), y0 + (y1 - y0) * u + top * 4 * u * (1 - u), math.cos(a) * (r0 + (r1 - r0) * u)), .07 + .1 * t, .07 + .1 * u, 3, '#e4f4f6') for t, u in zip(np.linspace(0, .84, 6), np.linspace(.16, 1, 6))]
    n = len(m.V); [jet(i * 6.28318 / 12, .3, 6, 7.6, .5, 1.6) for i in range(12 if not far else 6)]; m.lathe(0, 5.9, 0, [(.22, 0), (.16, 2.4), (.4, 3.6), (.05, 4.2)], 6, '#eefafb')
    for i in range(n, len(m.V)): m.K[i] = (120, 0, 0, 0)
    return m


def gallery(far):      # the long gallery at the head of the square, a portico and a small dome
    m = M(21); H = 15; lx(m, -72, 72, -2, H, 0, 26, '#a69c88')
    for x, w in ((-44, 56), (44, 56)): k = len(m.V); lx(m, -w / 2, w / 2, 0, 3, -.6, 0, STONE); [(lx(m, u - .6, u + .6, 3, H - 2, -.5, 0, PALE), pane(m, u + 3.5, 5, 2.2, 5.6, -.05, LITW, .4, arch=1)) for u in np.arange(-w / 2, w / 2 - 1, 7)]; lx(m, -w / 2, w / 2, H - 2, H, -1, 0, PALE); lx(m, -w / 2, w / 2, H, H + 1.4, -.4, 0, PALE); turn(m, k, 0, x, 0, 0)
    lx(m, -17, 17, -2, 3.4, -11, 0, STONE); [m.lathe(x, 3.4, z, [(1.05, 0), (.85, 1), (.75, 10), (1.1, 11)], 9 if not far else 5, PALE) for x in np.linspace(-14.6, 14.6, 8) for z in (-9.6,)]; lx(m, -16.4, 16.4, 14.4, 17, -10.8, 1, PALE); pediment(m, 0, 17, 32, 5, -10.6, 2); [lx(m, -17 + j, 17 - j, 0, 0, -11 - 1, -11, PALE) for j in range(0)]
    lx(m, -14, 14, 3.4, 14.4, -2, -1.6, '#6f6656', .28); [lx(m, -12, 12, -.5 + .5 * j, .5 * j, -16 + .8 * j, -11, '#cfc7b6') for j in range(7)]
    m.lathe(0, 17, 12, [(8, 0), (8, 5), (8.4, 5.6), (7.6, 6), (7, 9), (4.6, 12), (1.4, 13.4), (1.2, 16), (.1, 18)], 16 if not far else 8, LEAD); [m.lathe(q * 68, H, 6, [(2.4, 0), (2.4, 4), (2.7, 4.4), (2, 6.4), (.1, 8)], 10, STONE) for q in (-1, 1)]; flood(m, .3, .34, tint=.16, warm='#ffd59a'); return m


def square(far):      # the great square's own floor: pale stone in fields, a dark band, broad steps up to the gallery
    m = M(29); W, D = 128, 92; m.quad((-W / 2, 0, -D / 2), (-W / 2, 0, D / 2), (W / 2, 0, D / 2), (W / 2, 0, -D / 2), '#a29b8d'); lx(m, -W / 2, W / 2, -1.5, -.01, -D / 2, D / 2, '#8f887a')
    for x in np.arange(-W / 2, W / 2 + 1, 16): lx(m, x - .3, x + .3, 0, .02, -D / 2, D / 2, '#837c70')
    for z in np.arange(-D / 2, D / 2 + 1, 15.3): lx(m, -W / 2, W / 2, 0, .02, z - .3, z + .3, '#837c70')
    for j in range(6): lx(m, -W / 2 + 14, W / 2 - 14, .2 * j, .2 * j + .2, D / 2 - 7 + 1.2 * j, D / 2 + 3, '#b0a998' if j % 2 else '#a8a191')
    for x in np.arange(-W / 2 + 4, W / 2 - 2, 5.5) if not far else (): m.lathe(x, 0, -D / 2 + .8, [(.24, 0), (.2, .8), (.26, .9), (.05, 1.1)], 7, '#4a4a48')
    return m


# ---------------------------------------------------------------------------------------------------------------- the river
def wheel(far):      # it turns about its own middle (street.movers "spin"), in the plane it faces
    m = M(22); R0 = 60; n = 64 if not far else 32; t = .5 if not far else .9; p = lambda i, r, z: (math.sin(i / n * 6.28318) * r, math.cos(i / n * 6.28318) * r, z)
    for i in range(n):
        for z in (-3.4, 3.4): m.rod(p(i, R0, z), p(i + 1, R0, z), t, t, 4 if not far else 3, WHITE)
        m.rod(p(i, R0 - 5, 0), p(i + 1, R0 - 5, 0), t, t, 3, WHITE); [m.rod(p(i, R0 - 5, 0), p(i, R0, z), .22, .22, 3, '#e4ecff') for z in (-3.4, 3.4)] if not far else None
        if i % (2 if not far else 2) == 0: m.rod(p(i, 3, (-4, 4)[i // 2 % 2]), p(i, R0 - 5, 0), .13 if not far else .3, .13 if not far else .3, 3, '#dfe8ff')
    m.lathe(0, 0, -7, [(2.6, 0), (2.6, 14)], 12 if not far else 6, '#f4f6f8', .3, axis=(0, 0, 1)); g = [round(255 * .75)] * len(m.V)
    for i, v in enumerate(m.V): r = math.hypot(v[0], v[1]); m.K[i] = (round(255 * (.85 if r > 50 else .3)), 0, 0, 0)
    for i in range(32 if not far else 24): a = i / (32 if not far else 24) * 6.28318; m.lathe(math.sin(a) * (R0 + 3.2), math.cos(a) * (R0 + 3.2), -4, [(.3, 0), (1.9, .8), (2.1, 2.5), (2.1, 5.5), (1.9, 7.2), (.3, 8)], 8 if not far else 5, '#bcd4ea', .55, .6, axis=(0, 0, 1))
    return m


def legs(far):      # its two leaning legs and the stays behind, its hub at y = 0, 66 m up
    m = M(23); Y = -66; [m.rod((q * 24, Y, 26), (q * 1.4, 0, 6.6), 1.9, 1.1, 10 if not far else 6, WHITE) for q in (-1, 1)]; [m.rod((q * 15, Y, 62), (q * .8, 0, 7.4), .3, .3, 4, '#dfe8ff') for q in (-1, 1)]; m.rod((0, 0, 7), (0, 0, 10), 2.2, 1.4, 8, WHITE); lx(m, -70, 70, Y - 6, Y + 1.2, -6, 7, '#d6dade'); lx(m, -70, 70, Y + 1.2, Y + 1.6, -6.2, 7.2, '#8fb0ff', .9); lx(m, -30, 30, Y, Y + 5, 12, 22, '#dfe4e8', .1); [pane(m, x, Y + 1, 5, 3.2, 11.95, COOL, .7) for x in np.arange(-26, 28, 6.5)]
    n = len(m.V); light(m, lambda x, y, z: .35, 0, '#dfe8ff', .2); return m


def needle(far):
    m = M(24); G = '#b8967c'; [lx(m, -r, r, y, y + .7, -r, r, '#b9b0a0') for r, y in ((4.4, 0), (3.6, .7))]; lx(m, -1.9, 1.9, 1.4, 4.6, -1.9, 1.9, '#b9b0a0'); pyramid(m, 0, 4.6, 0, 2.5, 2.5, 17.4, 1.7, 1.7, G); pyramid(m, 0, 22, 0, 1.7, 1.7, 2, .02, .02, G)
    R = np.random.default_rng(3)
    if not far:
        for q in range(4):
            def f(): [lx(m, (c - .5) * .62 - .16, (c - .5) * .62 + R.uniform(.05, .2), 5.4 + .72 * i, 5.8 + .72 * i, -.03 - (17 - .72 * i) * .023 + .4, .5 - (17 - .72 * i) * .023, '#8d6f58') for c in range(3) for i in range(22)]
            face(m, 2, q * 90, -math.sin(q * 1.5708) * .87, -math.cos(q * 1.5708) * .87, f)
    for q in (-1, 1):      # the two bronze sphinxes
        x = q * 8.6; lx(m, x - 3.4, x + 3.4, 0, 1.7, -1.7, 1.7, '#b9b0a0'); m.lathe(x + 2.2, 2.6, 0, [(.2, 0), (.95, .5), (.85, 2.4), (.95, 3.6), (.5, 4.4)], 8, '#3f4a46', axis=(-1, .1, 0)); m.lathe(x - 2.0, 2.4, 0, [(.8, 0), (.7, 1.4), (.85, 1.9), (.7, 2.6), (.1, 3)], 8, '#3f4a46'); [m.rod((x - 1.2, 2.0, z), (x - 3.2, 2.0, z), .3, .26, 5, '#3f4a46') for z in (-.55, .55)]
    flood(m, .4, .42, tint=.2, warm='#ffc890'); return m


def monument(far):
    m = M(25); lx(m, -4.4, 4.4, -1, 1, -4.4, 4.4, STONE); lx(m, -3.5, 3.5, 1, 11, -3.5, 3.5, STONE); lx(m, -4, 4, 11, 12.4, -4, 4, PALE); m.lathe(0, 12.4, 0, [(3, 0), (2.6, 1.4), (2.3, 2), (2.05, 38), (2.5, 40), (3.6, 41), (3.6, 43.2), (1.7, 43.3), (1.7, 47), (1.2, 49)], 20 if not far else 10, PALE); m.lathe(0, 61.4, 0, [(.7, 0), (1.1, .8), (.6, 1.4), (1.5, 2.6), (1.7, 3.6), (1.1, 5), (.05, 6.6)], 10, GILT, .6)
    if not far: [m.rod((math.sin(a) * 2.42, 15, math.cos(a) * 2.42), (math.sin(a) * 2.14, 50, math.cos(a) * 2.14), .13, .11, 3, STONE) for a in np.arange(20) * .31416]
    flood(m, .24, .5, tint=.14, warm='#ffdcae'); return m


# ---------------------------------------------------------------------------------------------------------------- the City's glass: invented towers
def glass(kind):
    def f(far):
        m = M(30 + kind); H = (150, 196, 172, 118)[kind]; n = (4, 8, 4, 4)[kind]; fl = 34 if not far else 16
        def ring(t):      # its plan at a height t (0–1)
            if kind == 0: w, d = 34 * (1 - .55 * t), 26; return [(-17, -d / 2), (-17 + w, -d / 2), (-17 + w, d / 2), (-17, d / 2)]      # one side leans in
            if kind == 1: r = 21 * (1 - .30 * t ** 2); a0 = t * .7; return [(-math.cos(a0 + (i + .5) * .7854) * r, -math.sin(a0 + (i + .5) * .7854) * r) for i in range(8)]      # eight sides, turning as it rises
            if kind == 2: w = 15 if t < .55 else 11 if t < .8 else 7; return [(-w, -w), (w, -w), (w, w), (-w, w)]      # three steps
            b = 5 * math.sin(t * 3.14159); return [(-22, -9 - b), (22, -9 - b), (22, 9 + b), (-22, 9 + b)]      # its long sides swell
        G = ('#6d93a8', '#5f7f95', '#86949c', '#7a9aa6')[kind]; R = np.random.default_rng(kind)
        for j in range(fl):
            t0, t1 = j / fl, (j + 1) / fl; A, B = ring(t0), ring(t1 if kind != 2 else t0); y0, y1 = H * t0, H * t1; k = len(A)
            for i in range(k):
                p, q, r, s = np.array(A[i]), np.array(A[(i + 1) % k]), np.array(B[(i + 1) % k]), np.array(B[i]); L = math.dist(p, q); u = max(2, round(L / (4.2 if not far else 9)))
                for c in range(u):
                    e = lambda a, b, v, y: (*(lambda w: (w[0], y, w[1]))(a + (b - a) * v),); g = .55 if R.random() < .34 else .10; m.quad(e(p, q, (c + 1) / u, y0), e(p, q, c / u, y0), e(s, r, c / u, y1), e(s, r, (c + 1) / u, y1), ('#ffe0ac' if R.random() < .7 else '#e4ecff') if g > .3 else G, g, .9 if g < .3 else .3)
            if kind == 2 and j and ring(t0) != ring(t0 - 1 / fl): w = ring(t0 - 1 / fl)[1][0]; lx(m, -w, w, y0 - .3, y0, -w, w, '#8b9298')
        T = ring(1 if kind != 2 else .99); m.add([(x, H, z) for x, z in T], [(0, 1, 0)] * len(T), rgb('#8b9298'), [v for i in range(1, len(T) - 1) for v in (0, i + 1, i)]); c = np.mean(T, 0); m.rod((c[0], H, c[1]), (c[0], H + 14, c[1]), .5, .1, 4, '#c9ced0'); m.ball(c[0], H + 14.4, c[1], .8, '#ff3a2a', 5, 1); return m
    return f


def main():
    keep('lk_clock', clock, 5200, [40, '#ffcf8a', 1.0]); keep('lk_parliament', parliament, 4200, [70, '#ffcf8a', .8])
    for n, f in (('west', br_west), ('rail', br_rail), ('stone', br_stone), ('red', br_red), ('flat', br_flat)): keep(f'lk_bridge_{n}', f, 3000)
    keep('lk_tower', tower_bridge, 5200, [70, '#ffd9a8', .9]); keep('lk_leaf', leaf, 5200); keep('lk_white', white_tower, 3200, [44, '#ffdcae', 1.0]); keep('lk_wall', tw_wall, 900); keep('lk_round', tw_round, 1100, [18, '#ffcf8a', .8]); keep('lk_dome', dome, 6400, [80, '#ffdcae', .8])
    keep('lk_palace', palace, 2600, [60, '#ffd59a', 1.0]); keep('lk_gates', gates, 700); keep('lk_memorial', memorial, 2000, [26, '#ffdcae', 1.0]); keep('lk_arch', adm_arch, 2200, [44, '#ffd59a', 1.0]); keep('lk_column', column, 2600, [22, '#ffdcae', .9]); keep('lk_lion', lion, 500); keep('lk_basin', basin, 700, [18, '#bfeee6', .9]); keep('lk_gallery', gallery, 1400, [50, '#ffd59a', .8])
    keep('lk_square', square, 900); keep('lk_wheel', wheel, 5200); keep('lk_legs', legs, 5200); keep('lk_needle', needle, 900, [14, '#ffc890', 1.0]); keep('lk_monument', monument, 2200, [20, '#ffdcae', .9])
    for i in range(4): keep(f'lk_glass{i + 1}', glass(i), 6400)
    os.makedirs(P('models/london'), exist_ok=True); out = P('models/london/sights.json'); json.dump({'format': 'street-kit-2', 'note': 'London, the landmarks: tools/london/kit.py', 'assets': ASSETS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, q in ASSETS.items(): print(f'{n:15}', *[len(base64.b64decode(w['i'])) // 6 for w in q], 'triangles', len(gzip.compress(json.dumps(q).encode(), mtime=0)) // 1024, 'KB')
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')

    from pack_kit import pack; pack(out)


if __name__ == '__main__': main()
