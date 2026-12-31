"""Animals, vehicles and single things of the winter of 1976, all invented, no maker's marks. [philadelphia, 30 Dec 2026]"""
from .forms import *
from .market import WARM, FIRE, ORANGE, crate, carton, CARD
from .bake import bake


def blob(m, x, y, z, rx, ry, rz, col, far, yaw=0):
    """a round thing of any proportions"""
    n, k = (6, 4) if far else (12, 8); P, N, I = [], [], []; c, s = math.cos(yaw), math.sin(yaw)
    for j in range(k + 1):
        t = j / k * math.pi
        for i in range(n): a = i / n * 2 * math.pi; q = np.array((math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a))); v = q * (rx, ry, rz); u = q / (rx, ry, rz); P.append((x + v[0] * c + v[2] * s, y + v[1], z - v[0] * s + v[2] * c)); N.append(N8((u[0] * c + u[2] * s, u[1], -u[0] * s + u[2] * c)))
    for j in range(k):
        for i in range(n): a, b, d, e = j * n + i, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n; I += [a, b, d, b, e, d]
    m.add(P, N, np.array([rgb(col)] * len(P)), I)
def beast(m, far, col, belly, L, h, leg, head, ear, tail, r, sit=False):
    """a dog or a cat, looking along -z"""
    if sit: blob(m, 0, h * .42, .06, r * 1.1, h * .42, r * 1.35, col, far); blob(m, 0, h * .62, -.05, r * .8, h * .34, r * .9, belly, far); hx, hy, hz = 0, h * 1.02, -.12; [m.rod((s * r * .55, 0, -.13), (s * r * .5, h * .55, -.08), .022, .032, 5, col) for s in (-1, 1)]
    else: blob(m, 0, h, 0, r, r * 1.05, L / 2, col, far); blob(m, 0, h - .02, -L * .3, r * 1.02, r * 1.15, L * .22, col, far); hx, hy, hz = 0, h + head * 1.5, -L / 2 - head * .7; m.rod((0, h + .03, -L * .4), (0, hy, hz + head * .4), r * .75, head * .7, 7, col); [m.rod((sx * r * .6, h - .02, sz), (sx * r * .6, 0, sz - .02), leg * 1.5, leg, 5, col) for sx in (-1, 1) for sz in (-L * .36, L * .36)]
    blob(m, hx, hy, hz, head, head * .95, head * 1.05, col, far); blob(m, hx, hy - head * .25, hz - head * 1.05, head * .48, head * .42, head * (.8 if not sit else .35), belly, far); m.ball(hx, hy - head * .1, hz - head * (1.8 if not sit else 1.32), head * .16, '#1a1414', 4)
    for s in (-1, 1): q = np.array((hx + s * head * .55, hy + head * .7, hz)); m.quad(q + (-ear * .4, 0, 0), q + (ear * .4, 0, 0), q + (s * ear * .15, ear, .01), q + (s * ear * .1, ear, .01), tint(col, .8), both=True); far or m.ball(hx + s * head * .42, hy + head * .15, hz - head * .86, head * .13, '#0e0c0a' if not sit else '#c8b23a', 4)
    a = [(0, h * (.12 if sit else 1.02), L * .45 if not sit else .16), *tail]; [m.rod(p, q, r * .22, r * .16, 5, col) for p, q in zip(a, a[1:])]
@thing('mk_dog', reach=260, foot=1)
def dog(far): m = V(1080); beast(m, far, '#8a6a44', '#c8b08a', .62, .46, .026, .095, .10, [(0, .62, .42), (0, .74, .46)], .13); return bake(m, [(.6, 2.1, -.5, 1.1, .4, WARM)], size=.3, reach=4, grit=.2)
@thing('mk_cat', reach=220, foot=1)
def cat(far): m = V(1081); beast(m, far, '#3a3632', '#d8d2c6', .3, .36, .02, .072, .075, [(.10, .02, .20), (.16, .02, .02)], .10, sit=True); return bake(m, [(.6, 1.8, -.7, 1.1, .4, WARM)], size=.3, reach=4, grit=.1)
@thing('mk_truck', 2.3, 6.4, 700, foot=1, glow=[6.0, WARM, .5, 1.6])
def truck(far):
    """a delivery truck backed up to the market, its doors open, a bulb inside, crates half unloaded (its open end looks along -z)"""
    m = V(1082); c, W = '#3f5f56', 2.2; B = '#c9c2ae'
    for x0, x1, y0, y1, z0, z1, k in ((-1.1, 1.1, .82, .92, 0, 4.2, .8),): m.box(0, y0, (z0 + z1) / 2, W, .1, z1 - z0, tint(B, k))
    m.quad((1.1, .9, 4.2), (1.1, .9, 0), (1.1, 3.0, 0), (1.1, 3.0, 4.2), B); m.quad((-1.1, .9, 0), (-1.1, .9, 4.2), (-1.1, 3.0, 4.2), (-1.1, 3.0, 0), B); m.quad((-1.1, 3.0, 4.2), (1.1, 3.0, 4.2), (1.1, 3.0, 0), (-1.1, 3.0, 0), SNOW, both=True); m.quad((1.06, .92, 0), (1.06, .92, 4.1), (1.06, 2.96, 4.1), (1.06, 2.96, 0), '#a89878', both=True); m.quad((-1.06, .92, 4.1), (-1.06, .92, 0), (-1.06, 2.96, 0), (-1.06, 2.96, 4.1), '#a89878', both=True); m.F(-1.06, 1.06, .92, 2.96, 4.05, '#a89878'); m.quad((1.06, 2.95, 0), (-1.06, 2.95, 0), (-1.06, 2.95, 4.1), (1.06, 2.95, 4.1), '#8a7a60', both=True)
    for s in (-1, 1): m.quad((s * 1.1, .9, 0), (s * 1.95, .9, -.55), (s * 1.95, 3.0, -.55), (s * 1.1, 3.0, 0), tint(B, .9), both=True); m.F(s * 1.0 - .08, s * 1.0 + .08, .62, .74, -.03, '#c8201c', .7)
    far or write(m, 'PRODUCE', 0, 3.06, -.01, .3, '#7a221c', most=1.7); m.box(0, 3.02, .0, W, .42, .06, B)
    for z, r in ((1.0, .42), (5.5, .42)): [m.lathe(s * .98, .42, z, [(r, -.13), (r, .13), (r * .55, .14), (0, .15)], 8 if far else 16, '#19191a', axis=(s, 0, 0)) for s in (-1, 1)]
    m.box(0, .55, 5.2, 2.0, .95, 2.2, c); m.box(0, 1.5, 4.75, 1.9, .95, 1.1, c); [m.quad((s * .96, 1.62, 4.35), (s * .96, 1.62, 5.15), (s * .96, 2.3, 5.05), (s * .96, 2.3, 4.35), '#20282c', gloss=.5, both=True) for s in (-1, 1)]; m.box(0, 2.45, 4.75, 1.95, .06, 1.2, SNOW)
    for i, (x, y, z, f) in enumerate(((-.7, .92, .5, ORANGE), (-.1, .92, .6, '#5f9a3a'), (.55, .92, .5, '#d4301e'), (-.7, 1.2, .55, ORANGE), (-.1, 1.2, .65, None), (.6, 1.2, .6, ORANGE), (-.4, 1.48, .7, None), (-.6, .92, 1.5, None), (.4, .92, 1.6, None), (.4, 1.2, 1.6, None))): crate(m, x, y, z, yaw=(i * 37) % 11 - 5, far=far, fill=f)
    bulb(m, 0, 2.62, .9, far, wire=.15); return bake(m, [(0, 2.5, .9, 1.5, .3, WARM), (0, 2.6, -1.4, .9, .5, WARM)], size=.6, reach=5)
