#!/usr/bin/env python3
"""[patios treatment, 23 Dec 2026] What stands beside the climb to Alto de Patios, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py): the look-outs' railing, letters and
telescopes, juice, arepa and fruit stalls, café tables, bicycles at rest, garden fences and walls, stairs between the houses, poles and their wires, lamps, a bus shelter, a small bus, painted walls, washing, hens and a dog,
the bear at the wood's edge, balloons over the city. Lettering is invented; no real firm's.
  python3 tools/patios/kit.py [-v]      → models/patios/street.json      a model's front is −z; y up; metres"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, tbox, face, tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
IRON, GREEN, STEEL, WOOD, BRICK, CONC, LIME = '#2b3032', '#2f5f46', '#9aa0a2', '#8a5f3c', '#a65a3e', '#b3ada2', '#ece4d2'
YEL, BLU, RED, WHT = '#f2c230', '#2458a6', '#c8322c', '#f3efe6'


def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def disc(m, x, y, z, r, s, col, n=(0, 0, -1)):      # a flat round, facing −z
    c = rgb(col); a = [(x + math.cos(i / s * 6.2832) * r, y + math.sin(i / s * 6.2832) * r, z) for i in range(s)]; m.add([(x, y, z), *a], [n] * (s + 1), c, [k for i in range(s) for k in (0, 1 + (i + 1) % s, 1 + i)])
def poly(m, pts, z, col):      # a convex flat shape, facing −z
    n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); q = pts if area < 0 else pts[::-1]
    m.add([(x, y, z) for x, y in q], [(0, 0, -1)] * n, rgb(col) if isinstance(col, str) else col, [k for j in range(1, n - 1) for k in (0, j, j + 1)])
def leaves(m, x, y, z, r, col, far, n=9, sy=.8):      # a bush: a dark heart and leaves turned every way over it
    m.ball(x, y + r * .42 * sy, z, r * .72, tint(col, .55), 7 if not far else 5, sy=sy); k = int(n * 7) if not far else n * 2
    for i in range(k):
        a, t = i * 2.39996, (i + .5) / k; e = math.acos(1 - 1.25 * t); d = np.array([math.sin(e) * math.cos(a), max(-.1, math.cos(e)), math.sin(e) * math.sin(a)]); q = r * m.R.uniform(.72, 1.04); c = np.array([x + d[0] * q, y + r * .42 * sy + d[1] * q * sy, z + d[2] * q]); u = np.cross(d, [m.R.uniform(-1, 1), m.R.uniform(-.4, 1), m.R.uniform(-1, 1)]); u /= np.linalg.norm(u) + 1e-9; v = np.cross(d, u) * .6 + d * m.R.uniform(-.5, .5); w = r * (.24 if not far else .42) * m.R.uniform(.7, 1.25); nn = d * .7 + np.array([0, .6, 0]); g = rgb(tint(col, m.R.uniform(.72, 1.28) * (.72 + .4 * max(0, d[1])))); P_ = [c - u * w, c - v * w * .55, c + u * w, c + v * w * .55]; m.add(P_, [nn] * 4, g, [0, 1, 2, 0, 2, 3]); m.add(P_, [nn] * 4, g * .85, [0, 2, 1, 0, 3, 2])
def blooms(m, x, y, z, r, cols, n, far):
    for i in range(n if not far else n // 3): a, q = m.R.uniform(0, 6.28), r * math.sqrt(m.R.random()); m.ball(x + q * math.cos(a), y + m.R.uniform(-.1, .12) + (r - q) * .5, z + q * math.sin(a), .04 if not far else .08, cols[i % len(cols)], 5 if not far else 4)


# ------------------------------------------------------------------------------------------------ the look-outs
@thing('baranda', 260, 0)
def baranda(far):      # 3 m of steel railing on a stone kerb
    m = M(1); m.box(0, -.7, 0, 3.02, .92, .36, CONC); m.box(0, .22, 0, 3.02, .07, .46, '#cfc8ba')
    for x in (-1.5, 1.5): m.box(x, .29, 0, .09, .86, .09, IRON)
    m.rod((-1.5, 1.14, 0), (1.5, 1.14, 0), .042, .042, 6 if not far else 4, STEEL)
    for y in (.5, .71, .92): m.rod((-1.5, y, 0), (1.5, y, 0), .015, .015, 4 if not far else 3, STEEL)
    return m
@thing('letras', 520, 0)
def letras(far):      # the city's name in letters taller than a man
    m = M(2); m.box(0, 0, 0, 9.4, .42, 1.5, CONC); m.box(0, .42, 0, 9.5, .06, 1.6, '#cfc8ba'); s = 18 if not far else 9; H = 2.05; W = .34; D = .62; y0 = .48
    def ring(x, col, gap=None):      # O, G and the bowls: a ring with a front, two rims, a back
        n = s; ro, ri = H / 2, H / 2 - .40; cy = y0 + H / 2; A = [i / n * 6.2832 for i in range(n + 1)]
        for a, b in zip(A, A[1:]):
            mid = math.degrees((a + b) / 2) % 360
            if gap and gap[0] < mid < gap[1]: continue
            p = lambda r, t, z: (x + math.cos(t) * r * .82, cy + math.sin(t) * r, z)
            for z, rev in ((-D / 2, 0), (D / 2, 1)):
                q = [p(ro, a, z), p(ri, a, z), p(ri, b, z), p(ro, b, z)]; m.quad(*(q if rev else q[::-1]), col)
            m.quad(p(ro, a, -D / 2), p(ro, a, D / 2), p(ro, b, D / 2), p(ro, b, -D / 2), tint(col, .82)); m.quad(p(ri, b, -D / 2), p(ri, b, D / 2), p(ri, a, D / 2), p(ri, a, -D / 2), tint(col, .7))
    bar = lambda x, y, w, h, col: m.box(x, y, 0, w, h, D, col)
    X = [3.85, 2.32, .78, -.78, -2.32, -3.85]; C = [YEL, '#e2703a', RED, '#b0407a', BLU, '#2f8f6a']      # (seen from the front, left is +x)
    x = X[0]; bar(x + .42, y0, .40, H, C[0]); [bar(x, y0 + h, .74, .36, C[0]) for h in (0, H / 2 - .18, H - .36)]; bar(x - .42, y0 + .26, .38, .62, C[0]); bar(x - .36, y0 + H / 2 + .16, .38, .58, C[0])
    ring(X[1], C[1])
    ring(X[2], C[2], (100, 180) if False else (145, 180)); bar(X[2] - .44, y0 + .36, .42, .58, C[2]); bar(X[2] - .20, y0 + .74, .62, .30, C[2])
    ring(X[3], C[3])
    x = X[4]; bar(x, y0, .42, H, C[4]); bar(x, y0 + H - .40, 1.36, .40, C[4])
    x = X[5]
    for q in (-1, 1):
        a = [(x + q * .74, y0), (x + q * .32, y0), (x - q * .02, y0 + H), (x + q * .26, y0 + H)]
        for z, rev in ((-D / 2, 0), (D / 2, 1)): v = [(u, w, z) for u, w in a]; (m.quad(*v, C[5]) if (q > 0) == (not rev) else m.quad(*v[::-1], C[5]))
        for i in range(4): u, w = a[i], a[(i + 1) % 4]; m.quad((u[0], u[1], -D / 2), (w[0], w[1], -D / 2), (w[0], w[1], D / 2), (u[0], u[1], D / 2), tint(C[5], .8), both=True)
    bar(x, y0 + .56, .8, .34, C[5]); bar(x + .12, y0 + H + .10, .5, .20, C[5])      # (its accent)
    return m
@thing('catalejo', 130, .4)
def catalejo(far):      # a coin telescope on its post
    m = M(3); s = 9 if not far else 5; m.lathe(0, 0, 0, [(.26, 0), (.26, .06), (.09, .12), (.075, 1.05), (.14, 1.1), (.14, 1.18)], s, '#3f6f8f'); m.box(0, 1.18, 0, .34, .28, .30, '#3f6f8f'); m.lathe(0, 1.52, -.42, [(.05, 0), (.15, .02), (.15, .30), (.11, .34), (.10, .78), (.06, .80)], s, '#4f83a6', gloss=.4, axis=(0, .12, 1)); return m
@thing('placa', 120, .3)
def placa(far):      # a picture of the skyline with the hills named
    m = M(4); [m.box(q * .75, 0, 0, .09, .95, .09, IRON) for q in (-1, 1)]; m.quad((1.0, .86, -.34), (-1.0, .86, -.34), (-1.0, 1.24, .30), (1.0, 1.24, .30), '#8fb4c9'); m.quad((1.0, .80, -.34), (-1.0, .80, -.34), (-1.0, 1.18, .30), (1.0, 1.18, .30), IRON, both=True)
    if not far: [m.box(-.85 + i * .155, .885 + (i * 7 % 5) * .02, -.26 + .10 * (i % 2), .10, .01 + .0 * i, .16 + .07 * (i * 5 % 4), tint('#c8785a', .8 + .1 * (i % 3))) for i in range(12)]
    return m
@thing('piedra', 170, .8)
def piedra(far):      # boulders set as seats
    m = M(5); [m.ball(x, .16, z, r, tint('#9b948a', k), 8 if not far else 5, sy=.62) for x, z, r, k in ((-1.1, 0, .55, .95), (.1, .2, .7, 1.05), (1.25, -.1, .48, .9))]; return m


# ------------------------------------------------------------------------------------------------ stalls and cafés
def parasol(m, x, z, col, col2, far, r=1.35, h=2.35):
    s = 12 if not far else 6; m.rod((x, 0, z), (x, h + .3, z), .025, .02, 4, STEEL)
    for i in range(s): a, b = i / s * 6.2832, (i + 1) / s * 6.2832; p = lambda t, q, y: (x + math.cos(t) * q, y, z + math.sin(t) * q); c = col if i % 2 else col2; m.add([(x, h + .42, z), p(a, r, h), p(b, r, h)], [(math.cos((a + b) / 2) * .4, 1, math.sin((a + b) / 2) * .4)] * 3, rgb(c), [0, 2, 1]); m.add([(x, h + .38, z), p(a, r, h - .03), p(b, r, h - .03)], [(0, -1, 0)] * 3, rgb(tint(c, .6)), [0, 1, 2]); m.quad(p(a, r, h - .16), p(b, r, h - .16), p(b, r, h), p(a, r, h), tint(c, .92), both=True)
def crate(m, x, y, z, w, d, col, far, k=1):
    m.box(x, y, z, w, .17, d, WOOD)
    if far: m.box(x, y + .17, z, w * .9, .08, d * .85, col); return
    for i in range(max(2, int(w / .15))):
        for j in range(max(2, int(d / .15))): m.ball(x - w / 2 + .09 + i * .145, y + .20 + .03 * ((i + j) % 2), z - d / 2 + .09 + j * .145, .078 * k, tint(col, .88 + .06 * ((i * 3 + j) % 4)), 6)
FRUIT = ['#e8871e', '#f2c230', '#5f9a3a', '#c8322c', '#d9a02a', '#7a3a5a', '#e8b84a', '#9ab83a']
def sign(m, text, w, y, z, bg, fg, h=.42): m.box(0, y, z, w, h, .05, bg); write(m, text, 0, y + h * .23, z - .03, h * .55, fg, 0, w * .92, 11)
@thing('jugos', 200, .8)
def jugos(far):      # the juice stall: oranges by the net, a press, two parasols
    m = M(6); m.box(0, 0, .1, 2.6, .92, .8, '#e2703a'); m.box(0, .92, .08, 2.8, .05, .95, WHT); face(m, -1.3, 1.3, .1, .8, -.31, '#f0a02a'); sign(m, 'JUGOS', 2.1, .24, -.33, '#f0a02a', WHT, .46)
    for i, x in enumerate((-.95, -.35, .25)): crate(m, x, .97, .05, .55, .55, FRUIT[i * 3 % 8], far)
    m.lathe(.95, .97, .05, [(.16, 0), (.12, .2), (.05, .3), (.05, .62), (.12, .66), (.02, .7)], 8 if not far else 5, STEEL, gloss=.5); m.rod((.95, 1.55, .05), (.62, 1.78, .05), .02, .02, 4, STEEL)
    for q in (-1, 1): m.box(q * 1.32, 0, .45, .06, 2.4, .06, WOOD); m.box(q * 1.32, 0, -.4, .06, 2.3, .06, WOOD)
    for i in range(7): a = -1.5 + i * .4286; m.quad((a + .4286, 2.25, -.85), (a, 2.25, -.85), (a, 2.62, .62), (a + .4286, 2.62, .62), YEL if i % 2 else WHT, both=True); m.quad((a + .4286, 2.05, -.86), (a, 2.05, -.86), (a, 2.26, -.85), (a + .4286, 2.26, -.85), YEL if i % 2 else WHT, both=True)
    if not far: [m.ball(q, 2.0 - .22 * k, .3, .11, '#e8871e', 6) for q in (-1.05, -.8, 1.08) for k in range(4)]
    return m
@thing('arepas', 200, .8)
def arepas(far):      # a cart with a griddle and its smoke hood
    m = M(7); m.box(0, .38, 0, 1.9, .58, .8, '#c8322c'); m.box(0, .96, 0, 2.0, .05, .9, STEEL, gloss=.4); sign(m, 'AREPAS', 1.6, .46, -.42, '#8f1f1c', YEL, .4)
    for q in (-1, 1): m.lathe(q * .98, .30, .1, [(.02, -.04), (.30, -.03), (.30, .03), (.02, .04)], 12 if not far else 6, '#26282a', axis=(1, 0, 0)); m.box(q * .92, .96, .36, .05, 1.25, .05, STEEL)
    m.box(-.35, 1.01, 0, .95, .05, .62, '#33302e')
    if not far: [m.lathe(-.7 + .23 * i, 1.06, -.18 + .2 * j, [(.09, 0), (.09, .03), (.01, .035)], 7, '#e6c27a') for i in range(4) for j in range(3)]
    parasol(m, .1, .2, RED, WHT, far, 1.5, 2.3); return m
@thing('frutas', 200, .8)
def frutas(far):      # a stepped fruit stand under a tin roof
    m = M(8)
    for j in range(3): m.box(0, 0, .55 - j * .5, 3.0, .92 - j * .28, .5, tint(WOOD, .85)); [crate(m, -1.1 + i * .73, .92 - j * .28, .55 - j * .5, .66, .46, FRUIT[(i + j * 3) % 8], far, 1.15 if (i + j) % 3 == 0 else 1) for i in range(4)]
    for x in (-1.6, 1.6): m.box(x, 0, .8, .09, 2.75, .09, WOOD); m.box(x, 0, -.95, .09, 2.35, .09, WOOD)
    m.quad((1.95, 2.35, -1.35), (-1.95, 2.35, -1.35), (-1.95, 2.85, 1.15), (1.95, 2.85, 1.15), '#8fa3a0', both=True); sign(m, 'FRUTAS', 2.4, 2.38, -1.32, GREEN, WHT, .44)
    if not far: [m.ball(-1.3 + .33 * k, 2.1 - .1 * (k % 2), -.9, .1, '#e8c33a', 6, sy=1.5) for k in range(8)]
    return m
def table(m, x, z, col, far, n=4):
    s = 10 if not far else 5; m.lathe(x, .70, z, [(.02, 0), (.42, 0), (.42, .035), (.01, .036)], s, WHT); m.rod((x, 0, z), (x, .7, z), .035, .035, 4, STEEL); m.lathe(x, 0, z, [(.24, 0), (.2, .03), (.03, .05)], s, STEEL)
    for i in range(n): a = i / n * 6.2832 + .6; cx, cz = x + math.cos(a) * .78, z + math.sin(a) * .78; m.box(cx, .42, cz, .40, .04, .40, col, yaw=-a); m.box(cx + math.cos(a) * .19, .44, cz + math.sin(a) * .19, .04, .42, .40, col, yaw=-a); [m.box(cx + p * .15, 0, cz + q * .15, .035, .42, .035, tint(col, .8)) for p in (-1, 1) for q in (-1, 1)] if not far else None
    if not far: m.lathe(x + .12, .735, z - .08, [(.03, 0), (.042, .09)], 6, '#e6dccb'); m.lathe(x - .14, .735, z + .1, [(.035, 0), (.045, .12)], 6, '#e8871e')
for k, (a, b, c) in enumerate(((RED, WHT, RED), (GREEN, WHT, '#e9e2d0'), (BLU, YEL, YEL))):
    def cafe(far, a=a, b=b, c=c, k=k): m = M(20 + k); table(m, -1.15, 0, c, far); parasol(m, -1.15, 0, a, b, far); table(m, 1.25, .25, c, far, 3); return m
    thing(f'mesas{k}', 150)(cafe)
@thing('pizarra', 90, .3)
def pizarra(far): m = M(9); m.quad((.36, 0, -.26), (-.36, 0, -.26), (-.33, 1.05, 0), (.33, 1.05, 0), '#26302c', both=True); m.quad((.36, 0, .26), (-.36, 0, .26), (-.33, 1.05, 0), (.33, 1.05, 0), WOOD, both=True); [m.quad((.24, y, -.262 * (1 - y / 1.05) - .012), (-.2 + .05 * i, y, -.262 * (1 - y / 1.05) - .012), (-.2 + .05 * i, y + .05, -.262 * (1 - (y + .05) / 1.05) - .012), (.24, y + .05, -.262 * (1 - (y + .05) / 1.05) - .012), (WHT, YEL)[i % 2]) for i, y in enumerate((.72, .58, .44, .3))]; return m
@thing('chaza', 180, .7)
def chaza(far):      # the street kiosk: a green box with its shutter up, sweets and papers
    m = M(10); m.box(0, 0, 0, 2.2, 2.35, 1.5, '#2f6a55'); m.box(0, 2.35, 0, 2.4, .1, 1.7, '#24503f'); face(m, -.95, .95, .95, 2.0, -.76, '#3a2f28'); m.box(0, .86, -.92, 2.0, .07, .42, STEEL); m.quad((1.0, 2.0, -.77), (-1.0, 2.0, -.77), (-1.0, 2.3, -1.6), (1.0, 2.3, -1.6), '#3f7f66', both=True)
    cols = [RED, YEL, BLU, '#e2703a', WHT, '#6fae5a']
    for j in range(3): [m.box(-.8 + i * .2, 1.0 + j * .31, -.72 - .02, .16, .24, .1, cols[(i + j * 2) % 6]) for i in range(9)] if not far else m.box(0, 1.0 + j * .31, -.74, 1.8, .24, .06, cols[j])
    if not far: [m.box(-.85 + i * .24, .93, -.95, .2, .16, .22, cols[(i * 5) % 6]) for i in range(8)]
    return m


# ------------------------------------------------------------------------------------------------ bicycles, a bus, motorbikes
def bike(m, x, z, col, yaw, far, lean=0):
    t = M(1); s = 16 if not far else 8
    for q in (-.5, .5): t.ring(0, .34, q, .325, .017, s, '#17181a', axis=(1, 0, 0), sides=4 if not far else 3); [t.rod((0, .34, q), (0, .34 + math.cos(k * 1.047) * .32, q + math.sin(k * 1.047) * .32), .004, .004, 3, '#8d9193') for k in range(6)] if not far else None
    A, B, S_, H, F = (0, .30, .06), (0, .34, .5), (0, .82, .17), (0, .80, -.34), (0, .34, -.5)
    for u, v, r in ((A, S_, .019), (A, H, .023), (S_, H, .018), (A, B, .012), (S_, B, .011), ((0, .90, -.33), F, .015), (S_, (0, .96, .20), .013)): t.rod(u, v, r, r, 5 if not far else 3, col)
    t.box(0, .955, .20, .09, .04, .25, '#1b1c1e'); t.rod((0, .92, -.34), (0, .94, -.44), .015, .015, 4, '#1b1c1e'); t.rod((-.2, .94, -.44), (.2, .94, -.44), .013, .013, 4, '#1b1c1e')
    for q in (-1, 1): t.rod((q * .2, .94, -.44), (q * .2, .92, -.56), .014, .014, 4, '#1b1c1e'); t.rod((q * .2, .92, -.56), (q * .2, .80, -.50), .013, .013, 4, '#1b1c1e')
    if not far: t.ring(.03, .30, .06, .09, .008, 12, STEEL, axis=(1, 0, 0), sides=3)
    V = np.array(t.V); N = np.array(t.N); cl, sl = math.cos(lean), math.sin(lean); L = np.array([[cl, sl, 0], [-sl, cl, 0], [0, 0, 1]]); ca, sa = math.cos(yaw), math.sin(yaw); Y = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); T = Y @ L; k = len(m.V); m.V += list(V @ T.T + [x, 0, z]); m.N += list(N @ T.T); m.C += t.C; m.K += t.K; m.I += [k + i for i in t.I]
BIKE = [RED, '#e8e6df', BLU, YEL, '#23262a', '#2f8f6a', '#e2703a', '#6fa8c9']
@thing('bicis', 150, .7)
def bicis(far):      # six on a rail
    m = M(11); m.rod((-2.1, .92, .12), (2.1, .92, .12), .03, .03, 5, STEEL); [m.rod((q * 2.1, 0, .12), (q * 2.1, .92, .12), .03, .03, 5, STEEL) for q in (-1, 0, 1)]; [bike(m, -1.75 + i * .7, -.12, BIKE[(i * 3 + 1) % 8], .10 * math.sin(i * 5), far) for i in range(6)]; return m
@thing('bicisuelo', 130, .6)
def bicisuelo(far): m = M(12); bike(m, -.5, 0, BIKE[2], 1.35, far, .1); bike(m, .9, .1, BIKE[6], 1.75, far, -.1); return m      # two leaning
@thing('motos', 130, .7)
def motos(far):
    from hanoi.kit import moto
    m = M(13); [moto(m, -1.1 + i * .95, .05 * math.sin(i * 5), ['#b3222a', '#1f2224', '#20304a'][i], .2 + .1 * math.sin(i * 7), far) for i in range(3)]; return m
@thing('buseta', 260, .9)
def buseta(far):      # the small bus of the hills, blue and white; its nose along −z
    m = M(14); W, L = 2.05, 6.4; m.box(0, .42, 0, W, 1.0, L, BLU, gloss=.4); m.box(0, 1.42, .05, W * .97, .95, L * .97, '#22303a', gloss=.8); m.box(0, 2.37, .05, W, .22, L * .98, WHT, gloss=.3); m.box(0, .95, 0, W + .03, .16, L + .03, YEL)
    [m.box(q * W * .487, 1.42, -2.75 + i * 1.09, .06, .95, .14, WHT) for q in (-1, 1) for i in range(6)]; m.box(0, 2.2, -L / 2 - .02, 1.5, .30, .1, '#20252a'); write(m, 'SAN LUIS', 0, 2.27, -L / 2 - .08, .17, YEL, .3, 1.4, 11)
    [m.box(q * .75, .62, -L / 2 - .02, .32, .2, .06, '#fff3da', glow=.25) for q in (-1, 1)]; [m.box(q * .8, .7, L / 2 + .01, .2, .24, .06, RED, glow=.15) for q in (-1, 1)]; [m.lathe(q * (W / 2 - .24), .42, z, [(.02, -.14), (.42, -.13), (.42, .13), (.02, .14)], 14 if not far else 7, '#1b1c1e', axis=(1, 0, 0)) for q in (-1, 1) for z in (-2.0, 1.9)]; return m
@thing('paradero', 220, .8)
def paradero(far):      # a bus shelter
    m = M(15); [m.box(q * 1.7, 0, .55, .1, 2.45, .1, IRON) for q in (-1, 1)]; m.box(0, 2.45, .05, 3.9, .1, 1.5, '#3a6f8f'); m.quad((1.65, .4, .6), (-1.65, .4, .6), (-1.65, 2.2, .6), (1.65, 2.2, .6), '#b9d0d6', both=True, gloss=.7); m.box(0, .45, .3, 2.6, .07, .4, WOOD); [m.box(q * 1.1, 0, .3, .07, .45, .3, IRON) for q in (-1, 1)]; m.box(2.15, 0, -.3, .09, 2.7, .09, IRON); m.box(2.15, 2.1, -.3, .5, .6, .06, BLU); return m


# ------------------------------------------------------------------------------------------------ poles, lamps, seats
def rope(m, a, b, sag, n, r):
    a, b = np.array(a, float), np.array(b, float); p = [a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, n + 1)]; [m.rod(u, v, r, r, 3, '#26282a') for u, v in zip(p, p[1:])]
@thing('poste', 260, .4)
def poste(far):      # a barrio pole: its wires run 15 m to each side (z), a lamp over the road, a transformer
    m = M(16); m.lathe(0, 0, 0, [(.17, 0), (.10, 8.4)], 8 if not far else 5, CONC); [m.box(0, y, 0, 1.3, .09, .09, '#7a756b') for y in (7.7, 7.0)]; m.lathe(.34, 5.4, 0, [(.19, 0), (.23, .1), (.23, .75), (.12, .85)], 8 if not far else 5, '#8f9493')
    m.rod((0, 6.3, 0), (0, 6.75, -1.5), .035, .03, 4, STEEL); m.box(0, 6.70, -1.75, .2, .1, .6, STEEL)
    for i, (x, y, g) in enumerate(((-.6, 7.8, .5), (0, 7.8, .65), (.6, 7.8, .5), (-.35, 7.1, .8), (.3, 7.1, .7), (.08, 5.9, .75), (-.06, 5.7, .95))):
        if far and i % 2: continue
        [rope(m, (x, y, 0), (x, y, 15 * q), g, 6 if not far else 3, .016 if i < 5 else .035) for q in (-1, 1)]
    return m
@thing('farol', 260, .5)
def farol(far): m = M(17); s = 8 if not far else 4; m.lathe(0, 0, 0, [(.16, 0), (.16, .5), (.08, .6), (.06, 6.4)], s, '#3c4a4c'); m.rod((0, 6.2, 0), (0, 6.9, -1.4), .045, .035, 5 if not far else 3, '#3c4a4c'); m.box(0, 6.86, -1.7, .24, .1, .7, '#3c4a4c'); return m      # the avenue's lamp
@thing('banca', 100, .7)
def banca(far): m = M(18); [m.box(q * .72, 0, 0, .1, .42, .42, CONC) for q in (-1, 1)]; [m.box(0, .42, -.16 + i * .16, 1.8, .05, .13, WOOD) for i in range(3)]; [m.box(0, .62 + i * .17, .25, 1.8, .13, .05, WOOD) for i in range(2)]; [m.box(q * .72, .42, .25, .07, .5, .06, IRON) for q in (-1, 1)]; return m
for k, cols in enumerate(((RED, '#f2a6b8'), (YEL, '#fff2e6'), ('#b0407a', '#e88ad0'))):
    def maceta(far, cols=cols, k=k):      # three pots with geraniums
        m = M(30 + k)
        for i, (x, r) in enumerate(((-.62, .26), (0, .32), (.64, .24))): m.lathe(x, 0, 0, [(r * .62, 0), (r, r * 1.5), (r * 1.08, r * 1.5), (r * 1.08, r * 1.7), (.01, r * 1.62)], 9 if not far else 5, '#b0603f'); leaves(m, x, r * 1.5, 0, r * 1.25, '#4c7a3a', far, 6); blooms(m, x, r * 2.35, 0, r * 1.1, cols, 12, far)
        return m
    thing(f'maceta{k}', 90, .6)(maceta)
@thing('sietecueros', 260, .5)
def sietecueros(far):      # the hills' own purple-flowered small tree
    m = M(33); m.rod((0, 0, 0), (.1, 1.5, 0), .10, .07, 6, '#6a5140'); m.rod((.1, 1.4, 0), (-.5, 2.3, .2), .05, .03, 4, '#6a5140'); m.rod((.1, 1.4, 0), (.6, 2.4, -.2), .05, .03, 4, '#6a5140')
    for x, y, z, r in ((0, 2.7, 0, 1.05), (-.75, 2.35, .3, .8), (.8, 2.4, -.25, .85), (.1, 2.3, .7, .7), (-.1, 2.3, -.7, .75)): leaves(m, x, y - r * .5, z, r, '#3f6a38', far, 7, .85); blooms(m, x, y + r * .30, z, r * 1.0, ('#7a4aa0', '#a06ac0', '#c08ad0'), 12, far)
    return m


# ------------------------------------------------------------------------------------------------ what closes a plot
@thing('reja', 170, 0)
def reja(far):      # 3 m of low wall with iron bars
    m = M(40); m.box(0, -.8, 0, 3.02, 1.4, .24, '#c9805f'); m.box(0, .6, 0, 3.04, .08, .32, '#d9cfbc'); [m.box(q * 1.42, .6, 0, .24, 1.25, .26, '#c9805f') for q in (-1, 1)]; [m.box(q * 1.42, 1.85, 0, .32, .07, .34, '#d9cfbc') for q in (-1, 1)]
    [m.box(0, y, 0, 2.7, .04, .04, GREEN) for y in (.8, 1.62)]; [m.box(-1.2 + i * .2, .7, 0, .025, 1.05, .025, GREEN) for i in range(13)] if not far else [m.box(-1.0 + i * .5, .7, 0, .04, 1.05, .03, GREEN) for i in range(5)]; return m
@thing('portada', 190, 0)
def portada(far):      # a gate for cars, two posts and a small tiled roof
    m = M(41); [m.box(q * 1.62, -.6, 0, .42, 3.1, .42, '#d9cfbc') for q in (-1, 1)]; m.quad((2.15, 2.45, -.55), (-2.15, 2.45, -.55), (-2.0, 2.95, 0), (2.0, 2.95, 0), '#a2553c', both=True); m.quad((2.15, 2.45, .55), (-2.15, 2.45, .55), (-2.0, 2.95, 0), (2.0, 2.95, 0), '#94503a', both=True); m.box(0, 2.36, 0, 3.3, .14, .2, WOOD); [m.box(-1.2 + i * .3, .12, 0, .26, 2.0, .06, tint('#2f6a55', .9 + .08 * (i % 3))) for i in range(9)]; return m
@thing('murobajo', 170, 0)
def murobajo(far): m = M(42); m.box(0, -.8, 0, 3.02, 1.85, .22, LIME); m.box(0, 1.05, 0, 3.04, .09, .34, '#a2553c'); m.box(0, -.8, -.012, 3.0, 1.12, .22, '#4f86a0'); return m      # white over a blue foot, tiles along the top
@thing('seto', 170, 0)
def seto(far):      # a clipped hedge, flowers in it
    m = M(43); m.box(0, -.4, 0, 2.9, 1.16, .44, '#27401f'); n = 150 if not far else 30
    for i in range(n):
        t = (i * .61803) % 1; x = -1.5 + 3.0 * ((i * .75488) % 1); y, z, nn = ((t / .42) * .92 - .05, -.27, (0, .5, -1)) if t < .42 else ((t - .42) / .42 * .92 - .05, .27, (0, .5, 1)) if t < .84 else (.88, -.26 + (t - .84) / .16 * .52, (0, 1, 0)); w = m.R.uniform(.12, .20) * (1 if not far else 2.0); a = m.R.uniform(0, 6.28); g = rgb(tint('#4c7238', m.R.uniform(.68, 1.3) * (.72 + .3 * max(0, y)))); u = np.array([math.cos(a), math.sin(a) * .7, math.sin(a * 1.7) * .5]) * w; v = np.array([-math.sin(a) * .7, math.cos(a), math.cos(a * 1.3) * .5]) * w * .6; c = np.array([x, y, z]); m.add([c - u, c - v, c + u, c + v], [nn] * 4, g, [0, 1, 2, 0, 2, 3]); m.add([c - u, c - v, c + u, c + v], [nn] * 4, g * .9, [0, 2, 1, 0, 3, 2])
    [m.ball(-1.35 + 2.7 * ((i * .618) % 1), .86 + .06 * (i % 3), -.22 + .2 * ((i * .37) % 1), .05 if not far else .08, (RED, '#f2a6b8')[i % 2], 5 if not far else 4) for i in range(11 if not far else 5)]; return m
@thing('cerca', 170, 0)
def cerca(far):      # pasture fence: posts and wire
    m = M(44); [m.lathe(x, -.3, 0, [(.07, 0), (.06, 1.55), (.01, 1.6)], 6 if not far else 4, '#7d6850') for x in (-1.5, 0)]; [m.rod((-1.5, y, 0), (1.5, y, 0), .008, .008, 3, '#8d9193') for y in (.45, .8, 1.12)]; return m
for k, (a, b, c) in enumerate((('#e2703a', '#f2c230', '#2f8f8a'), ('#2458a6', '#e88a9a', '#f2c230'))):
    def escalera(far, a=a, b=b, c=c, k=k):      # stairs up between two houses, each riser painted
        m = M(45 + k); n = 16; C = (a, b, c, WHT)
        for i in range(n): y = i * .2; m.box(0, -.4, 1.0 + i * .34, 2.4, .4 + y + .2, .35, C[i % 4])
        for q in (-1, 1): m.quad((q * 1.3, -.4, .7), (q * 1.3, -.4, 6.6), (q * 1.3, 4.1, 6.6), (q * 1.3, .95, .7), '#d8c4a8', both=True); m.rod((q * 1.2, 1.1, .8), (q * 1.2, 4.2, 6.3), .03, .03, 4, STEEL); m.box(q * 1.3, -.4, .72, .22, 1.5, .22, LIME)
        return m
    thing(f'escalera{k}', 230, 0)(escalera)
@thing('capilla', 420, 0)
def capilla(far):      # San Luis's chapel: white walls over a blue foot, a tiled roof, two bells in the gable
    m = M(46); W_, H_, L_ = 4.0, 5.2, 13.0; T_ = '#a2553c'
    m.box(0, -2.5, L_ / 2, 2 * W_, H_ + 2.5, L_, LIME); m.box(0, -2.5, L_ / 2, 2 * W_ + .1, 3.4, L_ + .1, '#3f78a8')
    for q in (-1, 1): m.quad((q * (W_ + .5), H_ - .1, -.2), (q * (W_ + .5), H_ - .1, L_ + .3), (0, H_ + 2.7, L_ + .3), (0, H_ + 2.7, -.2), T_ if q > 0 else tint(T_, .88), both=True)
    front = [(-W_ - .25, H_ - .4), (W_ + .25, H_ - .4), (W_ + .25, H_ + .5), (1.75, H_ + 2.5), (1.55, H_ + 5.0), (0, H_ + 6.2), (-1.55, H_ + 5.0), (-1.75, H_ + 2.5), (-W_ - .25, H_ + .5)]
    poly(m, front, -.35, '#f4eee0'); n = len(front); [m.quad((front[i][0], front[i][1], -.35), (front[(i + 1) % n][0], front[(i + 1) % n][1], -.35), (front[(i + 1) % n][0], front[(i + 1) % n][1], .15), (front[i][0], front[i][1], .15), '#dccfb4', both=True) for i in range(n)]
    m.quad((-W_ - .25, H_ - .4, .15), (W_ + .25, H_ - .4, .15), (0, H_ + 6.1, .15), (0, H_ + 6.1, .15), '#e4dac4', both=True); m.box(0, -2.5, -.1, 2 * W_ + .5, H_ + 2.1, .5, '#f4eee0'); m.box(0, -2.5, -.14, 2 * W_ + .54, 3.4, .5, '#3f78a8'); m.box(0, H_ - .5, -.2, 2 * W_ + .7, .18, .6, '#dccfb4'); m.box(0, H_ + 2.45, -.22, 3.7, .16, .5, '#dccfb4')
    face(m, -1.05, 1.05, 0, 2.5, -.42, '#5a3a24'); disc(m, 0, 2.5, -.42, 1.05, 18 if not far else 8, '#5a3a24'); [face(m, x - .04, x + .04, 0, 3.2, -.44, '#3a2417') for x in (-.5, 0, .5)]; m.box(0, 0, -.62, 2.8, .16, .7, CONC)
    disc(m, 0, 4.35, -.37, .62, 16 if not far else 8, '#2f5f8a'); [face(m, -.6, .6, 4.32, 4.38, -.38, '#f4eee0'), face(m, -.03, .03, 3.76, 4.94, -.38, '#f4eee0')]
    for x in (-.72, .72): face(m, x - .42, x + .42, H_ + 2.8, H_ + 4.1, -.37, '#4a5a66'); disc(m, x, H_ + 4.1, -.37, .42, 12 if not far else 6, '#4a5a66'); m.lathe(x, H_ + 3.2, -.42, [(.30, 0), (.24, .12), (.17, .5), (.03, .62)], 9 if not far else 5, '#b08a3a', gloss=.4)
    m.box(0, H_ + 6.15, -.1, .09, 1.0, .09, IRON); m.box(0, H_ + 6.75, -.1, .55, .09, .09, IRON)
    for q in (-1, 1): [m.box(q * (W_ + .02), 1.9, 2.4 + i * 3.4, .08, 1.7, .9, '#2f5f8a') for i in range(3)]
    return m
@thing('ropa', 110, 0)
def ropa(far):      # washing on a line
    m = M(47); [m.rod((q * 1.9, 0, 0), (q * 1.9, 2.1, 0), .04, .035, 5, WOOD) for q in (-1, 1)]; m.rod((-1.9, 2.0, 0), (1.9, 2.0, 0), .008, .008, 3, WHT); [m.quad((x + w, 2.0 - h, .03 * (i % 2)), (x, 2.0 - h, 0), (x, 2.0, 0), (x + w, 2.0, 0), c, both=True) for i, (x, w, h, c) in enumerate(((-1.7, .55, .75, WHT), (-1.05, .4, .9, BLU), (-.55, .6, .7, '#e88a9a'), (.15, .45, .85, YEL), (.7, .7, .95, '#dfe6ea'), (1.48, .3, .6, RED)))]; return m
@thing('gallinas', 80, .3)
def gallinas(far):
    m = M(48)
    for x, z, y_, c in ((0, 0, .4, '#b0603a'), (.7, .3, 2.6, WHT), (-.6, .5, 4.4, '#3a302a'), (.2, .95, 1.5, '#c98a4a')): ca, sa = math.cos(y_), math.sin(y_); m.ball(x, .24, z, .17, c, 7 if not far else 4, sy=.9); m.ball(x + ca * .17, .42, z + sa * .17, .075, c, 6 if not far else 4); m.ball(x + ca * .18, .50, z + sa * .18, .035, RED, 4); m.ball(x - ca * .2, .36, z - sa * .2, .09, tint(c, .8), 4, sy=1.5); m.rod((x, 0, z), (x, .14, z), .015, .015, 3, YEL)
    return m
@thing('perro', 90, .5)
def perro(far):      # asleep on the step
    m = M(49); s = 8 if not far else 5; m.ball(0, .16, 0, .30, '#c9985a', s, sy=.6); m.ball(.28, .15, -.12, .2, '#c9985a', s, sy=.75); m.ball(-.30, .15, -.12, .14, '#d9ae72', s, sy=.85); m.ball(-.42, .11, -.16, .07, '#3a2a20', 5); [m.ball(-.26, .25, -.12 + q * .10, .05, '#8a5f36', 5) for q in (-1, 1)]; m.rod((.42, .1, -.05), (.18, .08, -.34), .035, .02, 4, '#c9985a'); return m
for k, (g, fl) in enumerate((('#466a34', ('#a06ac0', '#c08ad0')), ('#587a3a', (YEL, '#f7dd8a')), ('#3c5c30', ('#e88a9a', WHT)))):
    def mata(far, g=g, fl=fl, k=k): m = M(80 + k); leaves(m, 0, 0, 0, .95, g, far, 9, .8); leaves(m, .7, 0, .35, .6, tint(g, 1.12), far, 5, .8); blooms(m, 0, .72, 0, .8, fl, 26, far); return m      # a bush of the roadside banks
    thing(f'mata{k}', 150, .5)(mata)
@thing('oso', 240, .7)
def oso(far):      # the Andean bear with its pale spectacles, sitting among the leaves
    m = M(50); s = 12 if not far else 7; K = '#211d1b'; m.ball(0, .62, .1, .62, K, s, sy=1.05); m.ball(0, 1.42, -.08, .36, K, s); [m.ball(q * .28, 1.72, 0, .12, K, 7) for q in (-1, 1)]; m.ball(0, 1.33, -.38, .19, '#d9c39a', 8, sy=.8); m.ball(0, 1.38, -.55, .06, '#0f0e0e', 6)
    [m.ring(q * .15, 1.50, -.36, .095, .032, 10 if not far else 6, '#e2cfa4', sides=4) for q in (-1, 1)]; [m.ball(q * .15, 1.50, -.38, .035, '#0b0a0a', 5) for q in (-1, 1)]; m.ball(0, 1.08, -.34, .17, '#d9c39a', 7, sy=.6)
    [m.rod((q * .5, .95, -.1), (q * .42, .42, -.52), .17, .12, 7, K) for q in (-1, 1)]; [m.ball(q * .4, .16, -.55, .20, K, 7, sy=.8) for q in (-1, 1)]; return m
@thing('hoja', 170, 0)
def hoja(far):      # big leaves of the wet gullies
    m = M(51)
    for i in range(11 if not far else 6):
        a = i * 2.4; r = .5 + .5 * m.R.random(); h = .9 + .9 * m.R.random(); d = np.array([math.cos(a), 0, math.sin(a)]); q = np.array([-d[2], 0, d[0]]); b = d * .15; t = d * (r + .8) + [0, h * .72, 0]; c = d * r + [0, h, 0]; w = .30 + .16 * m.R.random(); g = tint('#4f8a3c', m.R.uniform(.75, 1.2)); m.rod((0, 0, 0), c - d * .3 - [0, .1, 0], .02, .015, 3, '#5f7a3a'); m.quad(c - d * .45, c + q * w, t, c - q * w, g, both=True)
    return m


# ------------------------------------------------------------------------------------------------ painted walls (a board 5.6 × 3.4 m, set against a house's bare end or a bank)
def mural(k):
    def f(far):
        m = M(60 + k); W, H = 2.8, 3.4; bg = ('#2f7f8f', '#e2a03a', '#3a5fa0', '#d9705a')[k]; m.box(0, 0, .06, 2 * W, H, .1, tint(bg, .8)); face(m, -W, W, 0, H, 0, bg); s = 16 if not far else 8; z = -.012
        for i, (x, y, r) in enumerate(((-2.0, 2.6, .5), (2.1, .7, .62), (1.7, 2.8, .32))): disc(m, x, y, z - .001 * i, r, s, ('#f2c230', '#f2efe0', '#e88a5a', '#f2d9a0')[(k + i) % 4])
        for i in range(5): x0 = -W + i * 1.15; h = .7 + .55 * ((i * 7 + k * 3) % 4) / 3; poly(m, [(x0, 0), (min(W, x0 + 1.7), 0), (min(W, x0 + .8), h)], z - .01 - .001 * i, ('#1f4f4a', '#7a3a2a', '#24406a', '#5a2f4a')[k] if i % 2 else ('#3f8f6a', '#c8642f', '#5f8fc9', '#a0486a')[k])
        if k % 2 == 0:      # a hummingbird before a flower
            y = 1.9; poly(m, [(.75, y - .15), (.2, y + .28), (-.55, y + .12), (-.2, y - .22)], z - .02, '#2f9a5a'); disc(m, -.62, y + .22, z - .021, .22, s, '#2f9a5a'); poly(m, [(-.8, y + .28), (-1.75, y + .42), (-.8, y + .20)], z - .022, '#20201f'); poly(m, [(.1, y + .15), (1.0, y + 1.15), (.55, y + .1)], z - .023, '#8fd0a0'); poly(m, [(0, y + .1), (.2, y + 1.25), (.35, y + .15)], z - .024, '#5fb88a'); poly(m, [(.7, y - .1), (1.5, y - .5), (1.15, y - .02)], z - .02, '#24705a'); disc(m, -.68, y + .27, z - .026, .045, 7, '#101010')
            for i in range(6): a = i * 1.047; disc(m, -2.0 + math.cos(a) * .30, 2.2 + math.sin(a) * .30, z - .03, .22, 9, '#d8407a'); disc(m, -2.0, 2.2, z - .032, .17, 9, YEL)
        else:      # a rider on the hill
            for x in (-.62, .62): [disc(m, x, .98, z - .02, .46, s, '#20201f'), disc(m, x, .98, z - .021, .37, s, bg)]
            L = lambda a, b, w, c, q: (lambda d: poly(m, [(a[0] - d[1] * w, a[1] + d[0] * w), (b[0] - d[1] * w, b[1] + d[0] * w), (b[0] + d[1] * w, b[1] - d[0] * w), (a[0] + d[1] * w, a[1] - d[0] * w)], q, c))((np.array(b) - a) / np.linalg.norm(np.array(b) - a))
            for a, b in (((-.62, .98), (-.34, 1.62)), ((.62, .98), (.06, 1.0)), ((.06, 1.0), (.28, 1.62)), ((.28, 1.62), (-.34, 1.62)), ((.06, 1.0), (-.34, 1.62))): L(a, b, .035, WHT, z - .024)
            L((.30, 1.78), (.02, 1.32), .10, '#26262a', z - .026); L((.02, 1.32), (.10, .92), .08, '#e6b98c', z - .027); L((.34, 1.8), (-.18, 2.28), .20, '#f2c230' if k == 3 else '#c8322c', z - .028); L((-.16, 2.2), (-.42, 1.7), .06, '#e6b98c', z - .03); disc(m, -.34, 2.46, z - .03, .19, s, '#e6b98c'); poly(m, [(-.60, 2.50), (-.02, 2.44), (-.12, 2.72), (-.42, 2.74)], z - .032, WHT)
        return m
    return f
for k in range(4): thing(f'mural{k}', 260, 0)(mural(k))


# ------------------------------------------------------------------------------------------------ over the city, and its heads (larger than life, seen from two kilometres)
@thing('torrealta', 6000, 0)
def torrealta(far):      # a dark tower with white ribs from foot to crown
    m = M(90); H = 236; m.box(0, 0, 0, 34, H, 34, '#39434c', gloss=.5)
    for q in (-1, 1):
        for i in range(6): x = -15.4 + i * 6.16; m.box(x, 0, q * 17.4, 1.5, H + 5, 1.4, '#eceae2'); m.box(q * 17.4, 0, x, 1.4, H + 5, 1.5, '#eceae2')
    m.box(0, H, 0, 27, 9, 27, '#4a545c'); m.box(0, H + 9, 0, 1.6, 26, 1.6, '#d8d4ca'); m.box(0, 0, 0, 52, 14, 46, '#8f4732'); return m
@thing('gemelas', 6000, 0)
def gemelas(far):      # twin towers of pale glass, one taller, their tops stepped
    m = M(91)
    for x, h, c in ((-19, 262, '#a9c2cd'), (19, 205, '#93b0bd')):
        for k, (w, a) in enumerate(((27, 0), (22, .72), (16, .87))): m.box(x, h * a, 0, w, h * ((.72, .15, .13)[k]), w, tint(c, 1 + .05 * k), gloss=.8); m.box(x, h * (a + (.72, .15, .13)[k]), 0, w + .8, 2.2, w + .8, '#f2f0ea')
        [m.box(x + q * 13.6, 0, 0, .8, h * .72, 5, '#f2f0ea') for q in (-1, 1)]; [m.box(x, h * .06 * i, 0, 27.5, 1.1, 27.5, '#dfe8ea') for i in range(1, 12)]
    m.box(0, 0, 0, 78, 16, 48, '#d9d2c2'); return m
@thing('coso', 6000, 0)
def coso(far):      # the round brick bullring turned theatre, arches all about
    m = M(92); s = 28; m.lathe(0, 0, 0, [(52.0, 0.0), (52.0, 17.0), (49.0, 17.0), (30, 5.0), (.1, 5)], s, '#b0583a')
    for i in range(s): a = (i + .5) / s * 6.2832; [m.box(math.cos(a) * 52.1, y, math.sin(a) * 52.1, 5.2, 5.4, .8, '#5a2c20', yaw=math.pi / 2 - a) for y in (2, 9.4)]
    m.lathe(0, 17, 0, [(52.6, 0), (52.6, 1.4), (48.6, 1.4)], s, '#ead9b8'); return m
def globo(k):
    A = ((YEL, BLU, RED), (RED, WHT, RED), ('#2f8f8a', YEL, '#e2703a'), ('#b0407a', '#f2a6b8', WHT), (BLU, WHT, YEL))[k]
    def f(far):      # a hot-air balloon 26 m tall, gores in three colours
        m = M(70 + k); s = 18 if not far else 12; pr = [(1.5, 4.2), (4.2, 8), (7.4, 12.5), (8.9, 17), (8.6, 20.5), (6.6, 23.6), (3.4, 25.4), (.05, 26)]
        for i in range(s):
            a, b = i / s * 6.2832, (i + 1) / s * 6.2832
            for j in range(len(pr) - 1): (r0, y0), (r1, y1) = pr[j], pr[j + 1]; c = A[(i // 2) % 2] if j not in (3,) else A[2]; n = np.array([math.cos((a + b) / 2), (r0 - r1) / (y1 - y0 + .01), math.sin((a + b) / 2)]); m.add([(math.cos(a) * r0, y0, math.sin(a) * r0), (math.cos(b) * r0, y0, math.sin(b) * r0), (math.cos(b) * r1, y1, math.sin(b) * r1), (math.cos(a) * r1, y1, math.sin(a) * r1)], [n] * 4, rgb(c), [0, 2, 1, 0, 3, 2])
        m.box(0, 0, 0, 1.7, 1.3, 1.7, '#8a5f36'); [m.rod((p * .75, 1.3, q * .75), (p * 1.05, 4.2, q * 1.05), .04, .04, 3, '#4a3a2a') for p in (-1, 1) for q in (-1, 1)]; return m
    return f
for k in range(5): thing(f'globo{k}', 5200, 0)(globo(k))


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: T['assets'][n] for n in ('sedan', 'hatch', 'taxi')}
    for n, f in EXTRA.items(): A[n] = two(f)
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Alto de Patios: tools/patios/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/patios'), exist_ok=True); f = P('models/patios/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); b = open(f, 'rb').read()
    print(len(A), 'things,', len(b) // 1024, 'KB,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
