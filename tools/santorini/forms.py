"""Cycladic forms for the kits: whitewashed cubes with their edges worn round, barrel vaults, blue domes, bell gables, arched doors, bougainvillea. A front looks along −z and stands at z 0; y 0 is the street, the walls go on 7 m below it. Metres. On tools/venice/forms.py's V."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from venice.forms import V, outline, rgb, tint
WHITE, WHITE2, SHADE, BLUE, BLUE2, TURQ, GLASS, LIT, OCHRE, ROSE, STONE, WOOD, GREEN, MAG = '#f6f2e9', '#e9e3d7', '#cfc8bb', '#2a5fae', '#3f7cc4', '#3f9aa4', '#2a3a46', '#ffbf6a', '#e3b469', '#d99a80', '#8d8176', '#6f5138', '#5c7a3c', '#d43a86'
DEEP = -7.
DOORS = [BLUE, '#2f6f9e', TURQ, '#7a4a36', '#4c7f8c', BLUE2]


def lit(m, p): return .85 if m.R.random() < p else 0


def cube(m, x, z, w, d, y0, y1, col=WHITE, bev=.13, foot=True, top=True, bottom=False):
    """a plastered block, x the middle, z its front; edges chamfered so that they catch the light, darker at its foot"""
    a, b = w / 2, bev; P = [(-a + b, 0), (a - b, 0), (a, b), (a, d - b), (a - b, d), (-a + b, d), (-a, d - b), (-a, b)]; P = [(x + p, z + q) for p, q in P]; cx, cz = x, z + d / 2; Q = [(p + (cx - p) * min(1, b * 1.3 / max(a, .01)), q + (cz - q) * min(1, b * 1.3 / max(d / 2, .01))) for p, q in P]; lo = tint(col, .80); ym = min(y1 - b, max(y0, 0) + 1.5)
    for i in range(8):
        (p0, q0), (p1, q1) = P[i], P[(i + 1) % 8]
        if foot and y0 < ym - .3 and ym < y1 - b - .2: k = len(m.C); m.quad((p1, y0, q1), (p0, y0, q0), (p0, ym, q0), (p1, ym, q1), col); m.C[k] = m.C[k + 1] = rgb(tint(col, .70) if y0 < -.5 else lo); m.quad((p1, ym, q1), (p0, ym, q0), (p0, y1 - b, q0), (p1, y1 - b, q1), col)
        else: m.quad((p1, y0, q1), (p0, y0, q0), (p0, y1 - b, q0), (p1, y1 - b, q1), col)
        if top: (r0, s0), (r1, s1) = Q[i], Q[(i + 1) % 8]; m.quad((p1, y1 - b, q1), (p0, y1 - b, q0), (r0, y1, s0), (r1, y1, s1), tint(col, 1.03))
    if top: m.add([(p, y1, q) for p, q in Q], [(0, 1, 0)] * 8, rgb(tint(col, 1.0)), [k for i in range(1, 7) for k in (0, i + 1, i)])
def block(m, x, z, w, d, y0, y1, col=WHITE, par=.55, far=False, bev=.13, floor='#d9d2c6', foot=True):
    """a block with a flat roof behind a low parapet"""
    if far: cube(m, x, z, w, d, y0, y1 + par * .6, col, bev, foot); return
    cube(m, x, z, w, d, y0, y1 + par, col, bev, foot, top=False); t = .24; y2 = y1 + par
    m.quad((x + w / 2 - t, y1, z + t), (x - w / 2 + t, y1, z + t), (x - w / 2 + t, y1, z + d - t), (x + w / 2 - t, y1, z + d - t), floor); m.N[-4:] = [(0, 1, 0)] * 4; m.I[-6:] = [m.I[-6], m.I[-4], m.I[-5], m.I[-3], m.I[-1], m.I[-2]] if False else m.I[-6:]
    O = [(-w / 2 + .05, .05), (w / 2 - .05, .05), (w / 2 - .05, d - .05), (-w / 2 + .05, d - .05)]; N = [(-w / 2 + t, t), (w / 2 - t, t), (w / 2 - t, d - t), (-w / 2 + t, d - t)]
    for i in range(4):
        a, b, c, e = O[i], O[(i + 1) % 4], N[(i + 1) % 4], N[i]; m.quad((x + b[0], y2, z + b[1]), (x + a[0], y2, z + a[1]), (x + e[0], y2, z + e[1]), (x + c[0], y2, z + c[1]), tint(col, 1.04)); m.quad((x + e[0], y1, z + e[1]), (x + c[0], y1, z + c[1]), (x + c[0], y2, z + c[1]), (x + e[0], y2, z + e[1]), tint(col, .9), both=True)
def up(m, P, col, glow=0):      # a level sheet, seen from above; P against the clock or with it
    a = sum(p[0] * q[2] - q[0] * p[2] for p, q in zip(P, [*P[1:], P[0]])); P = P if a < 0 else P[::-1]; m.add(P, [(0, 1, 0)] * len(P), rgb(col), [k for i in range(1, len(P) - 1) for k in (0, i, i + 1)], glow)


def vault(m, x, z, w, d, y, h=None, col=WHITE, n=9, front=True, back=True, over=.0):
    """a barrel vault running back from z over a block w wide; h its rise"""
    h = h or w / 2; T = np.linspace(0, math.pi, n + 1); P = [(x - w / 2 * math.cos(t), y + h * math.sin(t)) for t in T]; Nn = [(-math.cos(t) * h, math.sin(t) * w / 2) for t in T]; V_, N_, C = [], [], []
    for zz in (z - over, z + d + over):
        for (a, b), (p, q) in zip(P, Nn): l = math.hypot(p, q) or 1; V_.append((a, b, zz)); N_.append((p / l, q / l, 0)); C.append(rgb(tint(col, .93 + .1 * q / l)))
    k = n + 1; m.add(V_, N_, np.array(C), [j for i in range(n) for j in (i, k + i, k + i + 1, i, k + i + 1, i + 1)])
    if front: m.poly(P, z - over, col)
    if back: m.turned(lambda: m.poly([(-(a - x), b) for a, b in P], 0, col), x, z + d + over, 180)
def dome(m, x, y, z, r, far, col=BLUE, drum=1.0, h=None, cross=True, win=True, glow=0):
    """a drum with small arched lights, a blue dome, a white cross"""
    n = 12 if far else 28; h = h or r * .86; m.lathe(x, y - .4, z, [(r * 1.04, 0), (r * 1.04, drum + .4)], n, WHITE)
    if not far and win:
        for i in range(8): a = i / 8 * 2 * math.pi + .39; m.turned(lambda: m.poly(outline('r', 0, .22, drum * .62, r * .20, 5), 0, LIT if glow else GLASS, glow), x + math.sin(a) * r * 1.05, z - math.cos(a) * r * 1.05, -math.degrees(a), y)
    m.lathe(x, y + drum, z, [(r * 1.12, -.12), (r * 1.14, .02), (r * 1.02, .10)], n, WHITE); m.lathe(x, y + drum + .06, z, [(r * math.cos(t), h * math.sin(t)) for t in np.linspace(0, 1.53, 5 if far else 11)], n, col, 0, .28)
    t = y + drum + h; m.lathe(x, t - .02, z, [(r * .10, 0), (r * .10, r * .10), (.02, r * .16)], 6, WHITE)
    if cross: m.box(x, t + r * .12, z, .10, r * .42 + .25, .10, WHITE); m.box(x, t + r * .12 + r * .24 + .14, z, r * .26 + .2, .10, .10, WHITE)
def arch_wall(m, x, z, w, h, d, holes, col=WHITE, y0=0., far=False, capd=True):
    """an upright wall w wide with round-headed holes [(x, foot, width, height to the springing)] cut right through it"""
    X0, X1 = x - w / 2, x + w / 2; hs = sorted(holes)
    def face(zz, s):
        x_ = X0
        for hx, hy, hw, hh in hs:
            a, b = x + hx - hw / 2, x + hx + hw / 2; Q = lambda p, q, r_, t: m.quad((q, r_, zz), (p, r_, zz), (p, t, zz), (q, t, zz), col) if s < 0 else m.quad((p, r_, zz), (q, r_, zz), (q, t, zz), (p, t, zz), col)
            if a > x_ + .01: Q(x_, a, y0, h)
            if hy > y0 + .01: Q(a, b, y0, hy)
            n = 3 if far else 8; T = np.linspace(0, math.pi, n + 1); A = [(x + hx - hw / 2 * math.cos(t), hy + hh + hw / 2 * math.sin(t)) for t in T]
            for (p0, q0), (p1, q1) in zip(A, A[1:]): V4 = [(p1, q1, zz), (p0, q0, zz), (p0, h, zz), (p1, h, zz)]; m.quad(*(V4 if s < 0 else [V4[1], V4[0], V4[3], V4[2]]), col)
            x_ = b
        a, b = x_, X1; (b > a + .01) and (m.quad((b, y0, zz), (a, y0, zz), (a, h, zz), (b, h, zz), col) if s < 0 else m.quad((a, y0, zz), (b, y0, zz), (b, h, zz), (a, h, zz), col))
    face(z, -1); face(z + d, 1)
    for hx, hy, hw, hh in hs:
        n = 3 if far else 8; T = np.linspace(0, math.pi, n + 1); A = [(x + hx - hw / 2, hy)] + [(x + hx - hw / 2 * math.cos(t), hy + hh + hw / 2 * math.sin(t)) for t in T] + [(x + hx + hw / 2, hy)]
        for (p0, q0), (p1, q1) in zip(A, A[1:]): m.quad((p1, q1, z), (p0, q0, z), (p0, q0, z + d), (p1, q1, z + d), tint(col, .9), both=True)
        if hy > y0 + .01: up(m, [(x + hx - hw / 2, hy, z), (x + hx + hw / 2, hy, z), (x + hx + hw / 2, hy, z + d), (x + hx - hw / 2, hy, z + d)], tint(col, .95))
    for xx, s in ((X0, -1), (X1, 1)): (m.quad((xx, y0, z), (xx, y0, z + d), (xx, h, z + d), (xx, h, z), tint(col, .95)) if s < 0 else m.quad((xx, y0, z + d), (xx, y0, z), (xx, h, z), (xx, h, z + d), tint(col, .95)))
    if capd: up(m, [(X0, h, z), (X1, h, z), (X1, h, z + d), (X0, h, z + d)], tint(col, 1.04))
def bells(m, x, y, z, far, n=1, w=1.5, k=1.):
    """a bell gable: one arch, or two with a third over them"""
    d = .55 * k
    if n == 1: arch_wall(m, x, z, w * k, 2.3 * k + y, d, [(0, y + .5 * k, .85 * k, .75 * k)], y0=y, far=far); m.box(x, y + 2.3 * k, z + d / 2, .1, .7 * k, .1, WHITE); m.box(x, y + 2.6 * k, z + d / 2, .42 * k, .1, .1, WHITE); L = [(0, .55)]
    else:
        W = 3.6 * k; arch_wall(m, x, z, W, 2.5 * k + y, d, [(-.85 * k, y + .5 * k, .95 * k, .85 * k), (.85 * k, y + .5 * k, .95 * k, .85 * k)], y0=y, far=far); arch_wall(m, x, z, W * .55, 4.7 * k + y, d, [(0, y + 2.8 * k, .9 * k, .8 * k)], y0=y + 2.5 * k, far=far)
        m.box(x, y + 4.7 * k, z + d / 2, .12, .9 * k, .12, WHITE); m.box(x, y + 5.15 * k, z + d / 2, .55 * k, .11, .12, WHITE); L = [(-.85, .55), (.85, .55), (0, 2.85)]
    for a, b in L: m.lathe(x + a * k, y + b * k + .12 * k, z + d / 2, [(.30 * k, 0), (.24 * k, .12 * k), (.17 * k, .42 * k), (.03, .52 * k)], 6 if far else 12, '#a8803c', 0, .5)


def pane(m, x, y0, y1, w, far, z=0., g=0, kind='r', frame=WHITE2, col=None, shut=None, o=.11, bars=True):
    """a small deep window: a raised plaster surround, glass, a cross of bars, blue shutters"""
    n = 3 if far else 8; s = y1 - (w / 2 if kind == 'r' else 0); P = outline(kind, x, y0, s, w, n); c = col or (tint(LIT, .85 + .15 * m.R.random()) if g else GLASS)
    if far: m.poly(P, z - .05, c, g, 0 if g else .4); shut and [m.F(x + q * w * .78 - w * .26, x + q * w * .78 + w * .26, y0, s, z - .05, shut) for q in (-1, 1)]; return
    Q = outline(kind, x, y0, s, w, n, o); m.band(P, Q, z - .13, frame); m.poly(P, z - .012, c, g, 0 if g else .5)
    for a, b in zip(P, P[1:]): m.quad((*a, z - .012), (*a, z - .13), (*b, z - .13), (*b, z - .012), tint(frame, .74), both=True)
    for a, b in zip(Q, Q[1:]): m.quad((*b, z - .13), (*b, z), (*a, z), (*a, z - .13), tint(frame, .93), both=True)
    if bars: fr = shut or BLUE; m.box(x, y0, z - .05, .05, y1 - y0 - .02, .04, fr); m.box(x, y0 + (s - y0) * .62, z - .05, w, .05, .04, fr)
    m.box(x, y0 - .12, z - .12, w + .34, .12, .26, WHITE)
    if shut:
        for q in (-1, 1): xx = x + q * (w * .76 + .12); m.box(xx, y0, z - .05, w * .5, s - y0 + .02, .07, shut); [m.F(xx - w * .2, xx + w * .2, y0 + (s - y0) * (.12 + .19 * k), y0 + (s - y0) * (.21 + .19 * k), z - .092, tint(shut, 1.32)) for k in range(5)]
def door(m, x, w, h, far, z=0., y=0., col=BLUE, frame=WHITE2, light=0, step=True):
    n = 3 if far else 9; s = y + h - w / 2; P = outline('r', x, y, s, w, n)
    if far: m.poly(P, z - .05, col); return
    Q = outline('r', x, y, s, w, n, .15); m.band(P, Q, z - .16, frame); m.poly(P, z - .02, col)
    for a, b in zip(P, P[1:]): m.quad((*a, z - .02), (*a, z - .16), (*b, z - .16), (*b, z - .02), tint(frame, .72), both=True)
    for a, b in zip(Q, Q[1:]): m.quad((*b, z - .16), (*b, z), (*a, z), (*a, z - .16), tint(frame, .92), both=True)
    m.box(x, y, z - .05, .05, s - y, .05, tint(col, .62)); [m.box(x + q * w * .24, y + .22 + k * (s - y) * .5, z - .055, w * .34, (s - y) * .38, .05, tint(col, 1.22)) for q in (-1, 1) for k in (0, 1)]; m.poly(outline('r', x, s + .04, s + .05, w * .8, 6), z - .045, LIT if light else tint(GLASS, 1.2), light)
    m.box(x + w * .1, y + 1.05, z - .1, .05, .16, .06, '#d9b45c'); step and m.box(x, y - .02, z - .34, w + .7, .16, .6, WHITE2)
def lantern(m, x, y, z, far, k=1.):
    """an iron wall lamp"""
    m.box(x, y + .42 * k, z - .2 * k, .05, .05, .42 * k, '#2c3036'); m.lathe(x, y, z - .38 * k, [(.07 * k, 0), (.13 * k, .30 * k)], 6, '#ffd9a0', .95); far or m.lathe(x, y + .30 * k, z - .38 * k, [(.18 * k, 0), (.03, .15 * k)], 6, '#2c3036')


def leaves(m, blobs, n, cols, size=.17, core='#4d6a34', inner=True):
    """a bush of small leaves over balls [(x, y, z, r, flat)]"""
    A = np.array([b[3] ** 2 for b in blobs]); A = A / A.sum()
    for b in blobs if inner else (): m.ball(b[0], b[1], b[2], b[3] * .84, core, 6, sy=b[4] if len(b) > 4 else 1)
    for b, a in zip(blobs, A):
        for _ in range(max(3, round(n * a))):
            t, p = m.R.uniform(0, 2 * math.pi), math.acos(m.R.uniform(-.75, 1)); d = np.array((math.sin(p) * math.cos(t), math.cos(p), math.sin(p) * math.sin(t))); sy = b[4] if len(b) > 4 else 1; c = np.array(b[:3]) + d * (1, sy, 1) * b[3] * m.R.uniform(.88, 1.12); q = d + m.R.uniform(-.5, .5, 3); q /= np.linalg.norm(q); u = np.cross(q, (0, 1, .3)); u /= np.linalg.norm(u) + 1e-9; v = np.cross(q, u); s = size * m.R.uniform(.7, 1.3); col = cols[m.R.integers(len(cols))]
            m.add([c - u * s - v * s * .7, c + u * s - v * s * .7, c + v * s], [q] * 3, rgb(tint(col, .82 + .3 * m.R.random())), [0, 1, 2]); m.I[-3:] = m.I[-3:] if np.dot(np.cross(2 * u * s, v * s * 1.7), q) > 0 else m.I[-3:][::-1]
BOUG = [MAG, '#e8559c', '#c22a78', '#b32a8a', '#e06aa8', '#5f7f3a', '#4f6d30']
def boug(m, B, far, n=170): leaves(m, B, 26 if far else n, BOUG, .34 if far else .17, '#a02e68' if far else '#4d6a34')
def pot(m, x, z, far, k=1., y=0., plant=None, col='#c0714a'):
    m.lathe(x, y, z, [(.17 * k, 0), (.27 * k, .3 * k), (.25 * k, .46 * k), (.29 * k, .5 * k)], 6 if far else 10, col); leaves(m, [(x, y + .72 * k, z, .3 * k)], 7 if far else 34, plant or ['#5c7a3c', '#6f8f48', '#d8455a', '#e88aa0'], .16 if far else .09, '#4d6a34')
def rail(m, x0, x1, y, z, far, col=BLUE, h=.95):      # thin painted iron
    if far: m.F(x0, x1, y + h - .1, y + h, z, col); return
    m.box((x0 + x1) / 2, y + h - .05, z, x1 - x0, .05, .05, col); m.box((x0 + x1) / 2, y + .1, z, x1 - x0, .04, .04, col); [m.box(x, y, z, .035, h, .035, col) for x in np.arange(x0 + .02, x1 + .01, .19)]
def chimney(m, x, z, y, far): cube(m, x, z - .32, .64, .64, y, y + 1.05, bev=.08, foot=False); far or (m.lathe(x, y + 1.05, z, [(.2, 0), (.14, .16), (.22, .34), (.10, .5)], 8, '#c98a62'))
def pergola(m, x0, x1, z0, z1, y, far, h=2.4, vine=True):
    [m.box(x, y, z, .12, h, .12, '#f0ebe0') for x in (x0, x1) for z in (z0, z1)]
    for z in (z0, z1): m.box((x0 + x1) / 2, y + h, z, x1 - x0 + .5, .13, .1, WOOD)
    far or [m.box(x, y + h + .12, (z0 + z1) / 2, .07, .08, z1 - z0 + .6, WOOD) for x in np.arange(x0, x1 + .05, .55)]
    if vine: leaves(m, [(x0 + (x1 - x0) * t, y + h + .2, (z0 + z1) / 2 + .3 * math.sin(9 * t), .8, .35) for t in np.linspace(.08, .92, max(2, round((x1 - x0) / 1.1)))], 30 if far else 190, BOUG, .3 if far else .17, '#5a6a34', inner=not far)
def parasol(m, x, z, y, far, col='#f2ead8', r=1.35): m.lathe(x, y, z, [(.04, 0), (.04, 2.25)], 4, WOOD); m.lathe(x, y + 2.05, z, [(r, 0), (r * .5, .32), (.03, .52)], 8, col); far or m.lathe(x, y + 2.0, z, [(.05, .5), (r * .98, .03)], 8, tint(col, .72))
def table(m, x, z, y, far, cloth=BLUE, chairs=True, food=True):
    m.box(x, y + .70, z, .8, .05, .8, cloth if cloth else '#d9cbb0'); m.box(x, y, z, .07, .7, .07, '#cfc6b2')
    if far: return
    if food: m.lathe(x + .1, y + .75, z + .1, [(.12, 0), (.14, .03)], 7, '#fbf8f0'); m.lathe(x - .15, y + .75, z - .1, [(.04, 0), (.03, .22)], 5, '#4f7a5a', 0, .5); m.lathe(x + .22, y + .75, z - .2, [(.05, 0), (.05, .09)], 6, '#ffd08a', .8)
    if chairs:
        for a in (0, 90, 180, 270)[:: 1 if chairs is True else 2]:
            def ch(): m.box(0, .44, -.72, .42, .05, .42, '#d8c08a'); [m.box(q, 0, -.72 + w, .04, .44, .04, BLUE2) for q in (-.18, .18) for w in (-.18, .18)]; m.box(0, .48, -.92, .42, .48, .04, BLUE2)
            m.turned(ch, x, z, a, y)
def steps(m, x, z, w, n, rise, run, y=0., col=WHITE, down=False, base=None):
    """n steps going back along +z, up or down"""
    for i in range(n):
        h = y + (i + 1) * rise * (-1 if down else 1); z0 = z + i * run
        if down: up(m, [(x - w / 2, h, z0), (x + w / 2, h, z0), (x + w / 2, h, z0 + run), (x - w / 2, h, z0 + run)], tint(col, .97)); m.turned(lambda: m.F(-w / 2, w / 2, h, h + rise, 0, tint(col, .86)), x, z0, 180)
        else: m.F(x - w / 2, x + w / 2, h - rise, h, z0, tint(col, .84)); up(m, [(x - w / 2, h, z0), (x + w / 2, h, z0), (x + w / 2, h, z0 + run), (x - w / 2, h, z0 + run)], '#d8cfc0'); m.F(x - w / 2, x + w / 2, h - .05, h, z0 - .006, '#ffffff')
