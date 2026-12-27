#!/usr/bin/env python3
"""[tremola treatment, 26 Dec 2026] What stands beside the Tremola as one street kit (scene "roadKit"): Airolo's houses of grey granite under stone roofs, the church tower, guard stones, kilometre stones, the fort and barracks of Motto Bartola, hay barns on stone legs, a mender of setts, the hospice, the mail coach; small things from the Stelvio's kit. Fronts face −z, a house's front wall at z = 0. Two levels each.
  python3 tools/tremola/street_kit.py [-v]      → models/tremola/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import lump, hue
from pittsburgh_kit import M, two, rgb
from stelvio import street_kit as SV
from furka import street_kit as FU
KIT, REACH, FOOT = {}, {}, {}
for n in ('sv_trog', 'sv_kuebel', 'sv_laterne', 'sv_tisch', 'sv_liege', 'sv_wimpel', 'sv_fernrohr', 'sv_bachfels0', 'sv_bachfels1', 'sv_bachfels2'): KIT[n], REACH[n], FOOT[n] = SV.KIT[n], SV.REACH[n], SV.FOOT[n]
for n in ('fu_murmel0', 'fu_murmel1', 'fu_buckel0', 'fu_buckel1', 'fu_buckel2', 'fu_schirm'): KIT[n], REACH[n], FOOT[n] = FU.KIT[n], FU.REACH[n], FU.FOOT[n]
GR = ['#8d8b85', '#9b9891', '#a8a59c', '#7d7b76', '#948f86', '#b3afa5']; GRAN, GRAND, GRANL = '#94918a', '#6c6a65', '#bdb9af'
PIO = ['#6f7072', '#7c7d7e', '#66676a', '#878786']; WOOD, WOODL, WOODD, GLASS, IRON = '#6f4a30', '#93694a', '#4a3222', '#33424a', '#24282b'


def thing(name, reach=150, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def words(m, text, x, y, z, high, col, wide=None, glow=0, back=False):
    from glockner.kit import glyphs
    P = glyphs(text, high); w = P[..., 0].max() - P[..., 0].min(); P = P * (min(1, wide / w) if wide else 1); s = -1 if not back else 1
    for t in P: q = [(x + s * c[0], y + c[1], z) for c in t]; a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.add(q if a[2] * (1 if back else -1) > 0 else q[::-1], [(0, 0, 1 if back else -1)] * 3, rgb(col), [0, 1, 2], glow)


# ---------------------------------------------------------------- walls of laid granite
def stones(m, x0, x1, y0, y1, z, far, face=-1, turn=0, holes=(), high=.36, deep=.035, tone=GR):
    """a wall's face: courses of blocks, each with a tone of its own; face −1: looks to −z (turn 0) or −x (turn 1). holes: (x0, x1, y0, y1) left out"""
    if far: high *= 1.7
    n = max(1, round((y1 - y0) / high)); h = (y1 - y0) / n; R = m.R
    for j in range(n):
        x = x0 - (0 if j % 2 else R.uniform(.1, .5)); a, b = y0 + j * h, y0 + (j + 1) * h
        while x < x1 - .02:
            w = R.uniform(.45, 1.15) * (2.3 if far else 1); p, q = max(x, x0), min(x + w, x1); x += w
            if q - p < .04: continue
            parts = [(p, q)]
            for hx0, hx1, hy0, hy1 in holes:
                if b > hy0 + .02 and a < hy1 - .02: parts = [r for u, v in parts for r in ((u, min(v, hx0)), (max(u, hx1), v)) if r[1] - r[0] > .03]
            c = rgb(tone[int(R.integers(len(tone)))]) * R.uniform(.92, 1.06); c = c if not far else c * .45 + rgb(tone[1]) * .55; g = .012 if not far else 0
            for u, v in parts:
                zz = z + face * R.uniform(0, deep); P = [(v - g, a + g), (u + g, a + g), (u + g, b - g), (v - g, b - g)]; P = P if face < 0 else [P[1], P[0], P[3], P[2]]
                m.quad(*[((s, t, zz) if not turn else (zz, t, -s if face < 0 else s)) for s, t in P], c) if not turn else m.quad(*[(zz, t, s) for s, t in (P if face > 0 else [P[1], P[0], P[3], P[2]])][::1], c, both=True)


def win(m, x, y, w, h, z, far, shut=None, box=None, turn=0, face=-1, lit=0, rim=GRANL):
    """a window in a granite frame on a wall facing −z (or, turn 1, to one side), with shutters laid back against the wall, flowers on its sill"""
    B = (lambda u, v, d, ww, hh, dd, col, **k: m.box(x + u, y + v, z + face * d, ww, hh, dd, col, **k)) if not turn else (lambda u, v, d, ww, hh, dd, col, **k: m.box(z + face * d, y + v, x + u, dd, hh, ww, col, **k))
    B(0, 0, .02, w, h, .05, GLASS if not lit else '#ffd38c', glow=.6 * lit, gloss=.5)
    if far: return
    B(0, -.13, .06, w + .34, .13, .16, rim); B(0, h, .05, w + .30, .17, .13, rim); [B(s * (w / 2 + .07), 0, .05, .14, h, .13, rim) for s in (-1, 1)]; B(0, 0, .055, .06, h, .03, '#ece6d8'); B(0, h * .58, .055, w, .05, .03, '#ece6d8')
    if shut: [B(s * (w + .20), 0, .055, w * .52, h, .06, shut) for s in (-1, 1)]; [B(s * (w + .20), .1 + k * h / 4, .09, w * .42, h / 4 - .12, .02, '#1f2a24' if shut[1] in '1234' else shut) for s in (-1, 1) for k in range(4)]
    if box: B(0, .0, .22, w + .16, .20, .24, WOOD); [B((k - 2.5) * w / 5.6, .16, .23, .17, .16 + .05 * (k % 2), .18, box if k % 2 else '#4f7a34') for k in range(6)]


def piode(m, W, D, y, rise, far, over=.55, z0=0., cols=PIO):
    """a gabled roof of granite slabs, ridge along x: rows of flat stones, thick at the edge"""
    rows = 9 if not far else 4; R = m.R; half = D / 2 + over; zc = z0 + D / 2; base = y - rise * over / (D / 2)
    for s in (-1, 1):
        for j in range(rows):
            t0, t1 = j / rows, (j + 1.14) / rows; a = (base + (rise + y - base) * t0, zc + s * half * (1 - t0)); t1 = min(t1, 1); b = (base + (rise + y - base) * t1, zc + s * half * (1 - t1)); x = -W / 2 - over
            while x < W / 2 + over - .02:
                w = R.uniform(.5, 1.1) * (2.4 if far else 1.25); u, v = x, min(x + w, W / 2 + over); x += w; c = rgb(cols[int(R.integers(len(cols)))]) * R.uniform(.9, 1.08); l = R.uniform(0, .05) if not far else 0; up = .10
                P = [(v, a[0] + up + l, a[1]), (u, a[0] + up + l, a[1]), (u, b[0] + .02, b[1]), (v, b[0] + .02, b[1])]; P = P if s < 0 else [P[1], P[0], P[3], P[2]]; m.quad(*P, c)
                e = [(v, a[0] - .02, a[1]), (u, a[0] - .02, a[1]), (u, a[0] + up + l, a[1]), (v, a[0] + up + l, a[1])]; e = e if s < 0 else [e[1], e[0], e[3], e[2]]; m.quad(*e, c * .72)
        for x in (-W / 2 - over, W / 2 + over): m.quad((x, base - .02, zc + s * half), (x, base + .12, zc + s * half), (x, y + rise + .12, zc), (x, y + rise - .06, zc), PIO[2], both=True)
        m.quad((-W / 2 - over, base - .03, zc + s * half), (W / 2 + over, base - .03, zc + s * half), (W / 2 + over, y + rise - .07, zc), (-W / 2 - over, y + rise - .07, zc), WOODD, both=True)
    m.box(0, y + rise, zc, W + 2 * over, .16, .42, PIO[3])


def gables(m, W, D, y, rise, col, z0=0., tone=None, far=0):
    for s in (-1, 1):
        x = s * W / 2; P = [(x, y, z0), (x, y, z0 + D), (x, y + rise, z0 + D / 2)]; P = P if s < 0 else P[::-1]; a = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); P = P if a[0] * s > 0 else P[::-1]; m.add(P, [(s, 0, 0)] * 3, rgb(col), [0, 1, 2])


def balcony(m, x, y, w, z, far, col=WOOD, deep=1.05, flowers=None, hay=False):
    m.box(x, y - .14, z - deep / 2, w, .14, deep, col); [m.box(x + u, y - .5, z - deep * .45, .14, .38, deep * .9, WOODD) for u in np.linspace(-w / 2 + .25, w / 2 - .25, max(2, int(w / 1.8)))]
    m.box(x, y + .95, z - deep, w, .09, .10, col); n = int(w / .16) if not far else int(w / .6)
    for k in range(n + 1): m.box(x - w / 2 + k * w / n, y, z - deep, .055 if not far else .12, .95, .05, col)
    for s in (-1, 1): m.box(x + s * w / 2, y, z - deep / 2, .08, 1.0, deep, col)
    if flowers and not far: [m.box(x - w / 2 + .3 + k * .42, y + .93, z - deep - .12, .36, .24 + .06 * (k % 2), .24, flowers if k % 3 else '#4f7a34') for k in range(int((w - .4) / .42))]


def house(seed, W, D, floors, wall, shut, bays, flowers='#c8283c', door='arch', wood=0, sign=None, plaster=True, rise=2.5, lit=(), foot=7.):
    """a house of the upper Leventina: a granite ground floor, above it plaster between granite corners or bare stone, a gallery of larch, a roof of slabs"""
    def f(far):
        m = M(seed); G = 3.0; H = 2.75; top = G + (floors - 1) * H; gap = W / bays; holes = []; dx = -W / 2 + gap * (bays // 2 + .5) if door != 'left' else -W / 2 + gap * .5
        m.box(0, -foot, D / 2, W, foot + top, D, wall if plaster else GRAN); xs = [-W / 2 + gap * (k + .5) for k in range(bays)]
        for x in xs: holes.append((x - .75, x + .75, .5, 2.4) if x != dx else (x - .95, x + .95, -.1, 2.75))
        stones(m, -W / 2 - .03, W / 2 + .03, -.4 if not far else -.4, G, -.03, far, holes=holes if not far else ()); stones(m, -W / 2 - .02, W / 2 + .02, -foot, -.4, -.02, 1)
        for s in (-1, 1): stones(m, -.02, D, -foot, G if plaster else top, s * (W / 2 + .02), 1, face=s, turn=1)
        stones(m, -W / 2, W / 2, -foot, G if plaster else top, D + .02, 1, face=1)
        if not plaster: stones(m, -W / 2 - .03, W / 2 + .03, G, top, -.03, far, holes=[(x - .52, x + .52, G + H * j + .75, G + H * j + 2.1) for x in xs for j in range(floors - 1)] if not far else ())
        m.box(0, G - .12, -.05, W + .16, .2, .2, GRANL)
        if plaster and not far:
            for s in (-1, 1):      # quoins, long and short
                y = G + .1; k = 0
                while y < top - .1: q = .62 if k % 2 else .38; m.box(s * (W / 2 - q / 2 + .02), y, -.03, q, min(.34, top - y), .07, GR[(k + seed) % 6]); y += .36; k += 1
        # the door
        if door in ('arch', 'left'):
            m.box(dx, 0, -.04, 1.5, 2.1, .08, WOODD); s = 9 if not far else 5; A = [(math.cos(math.pi * k / s), math.sin(math.pi * k / s)) for k in range(s + 1)]
            for (c0, s0), (c1, s1) in zip(A, A[1:]): m.quad((dx + c0 * .75, 2.1 + s0 * .6, -.085), (dx + c1 * .75, 2.1 + s1 * .6, -.085), (dx, 2.1, -.085), (dx, 2.1, -.085), WOODD, both=True); m.quad((dx + c0 * .98, 2.1 + s0 * .83, -.12), (dx + c1 * .98, 2.1 + s1 * .83, -.12), (dx + c1 * .74, 2.1 + s1 * .59, -.12), (dx + c0 * .74, 2.1 + s0 * .59, -.12), GRANL, both=True)
            [m.box(dx + q * .86, 0, -.07, .24, 2.1, .12, GRANL) for q in (-1, 1)]; not far and [m.box(dx + u, .05, -.10, .03, 2.0, .02, '#2f2016') for u in (-.45, -.15, .15, .45)]; m.box(dx, -.02, -.42, 2.0, .16, .75, GRAN)
        else:      # a shop or an inn: a wide opening, a glazed front, an awning
            m.box(dx, .1, -.03, 1.9, 2.5, .06, '#5a3a26'); m.box(dx, .75, -.07, 1.6, 1.7, .04, GLASS, gloss=.5)
        for i, x in enumerate(xs):
            if x != dx: win(m, x, .85, .98, 1.35, -.03, far, None, None, lit=int(i in lit))
            for j in range(floors - 1):
                if wood and j >= floors - 1 - wood: continue
                win(m, x, G + H * j + .78, .92, 1.32, 0 if plaster else -.03, far, shut, flowers if flowers and (i + j) % 2 == 0 else None)
        if wood:
            for j in range(floors - 1 - wood, floors - 1): y = G + H * j; m.box(0, y, -.06, W - .5, H, .12, WOODL if j % 2 else WOOD); [win(m, x, y + .7, .85, 1.35, -.12, far, None, None, rim=WOODL) for x in xs]; balcony(m, 0, y + .05, W - .4, -.12, far, WOOD, flowers=flowers)
        for s in (-1, 1):
            for z in (D * .30, D * .70):
                for j in range(floors - 1): win(m, z, G + H * j + .78, .8, 1.2, s * W / 2, far, None if far else shut, None, turn=1, face=s)
        for x in xs[::2]: [win(m, x, G + H * j + .78, .8, 1.2, D, 1, face=1) for j in range(floors - 1)]
        gables(m, W, D, top, rise, wall if plaster else GRAN); piode(m, W, D, top, rise, far)
        cx = W * .28 * (1 if seed % 2 else -1); m.box(cx, top + rise * .35, D * .62, .85, rise * .9 + .6, .75, GRAN); m.box(cx, top + rise * 1.25 + .62, D * .62, 1.15, .12, 1.05, PIO[1]); not far and [m.box(cx + u, top + rise * 1.25 + .74, D * .62 + v, .14, .26, .14, GRAN) for u in (-.38, .38) for v in (-.34, .34)]; m.box(cx, top + rise * 1.25 + 1.0, D * .62, 1.2, .1, 1.1, PIO[0])
        if sign: m.box(0, G + .16, -.09, W * .62, .62, .08, sign[1]); words(m, sign[0], 0, G + .28, -.18, .38, sign[2], W * .56)
        return m
    return f


CREAM, OCHRE, ROSE, STRAW, PALE, SAGE = '#ece2ca', '#d9b878', '#d8a48c', '#e6d08e', '#e9e4d8', '#c9cfb4'; GREEN, BROWN, BLUE, REDS = '#2f5a3c', '#5b3a26', '#3f5f78', '#8a2f24'
for n_, a_, k_ in (('tr_casa0', (301, 9.4, 9.5, 3, CREAM, GREEN, 3), {}), ('tr_casa1', (302, 8.2, 9.0, 3, GRAN, BROWN, 3), dict(plaster=False, wood=1, flowers='#d23a4c')), ('tr_casa2', (303, 11.2, 10, 4, OCHRE, GREEN, 4), dict(flowers=None, rise=2.8)), ('tr_casa3', (304, 7.6, 8.6, 3, ROSE, BLUE, 2), dict(flowers='#e6e0f0')),
                  ('tr_casa4', (305, 8.8, 9.2, 3, PALE, REDS, 3), dict(wood=1, flowers='#e05a78')), ('tr_osteria', (306, 12.4, 10.5, 3, STRAW, GREEN, 5), dict(sign=('OSTERIA DEL GOTTARDO', '#4a2a1c', '#f3dfa6'), door='shop', lit=(0, 1, 3, 4), rise=2.8)), ('tr_forno', (307, 8.6, 9, 3, SAGE, BROWN, 3), dict(sign=('PANETTERIA', '#f0e6d0', '#7a2f1c'), door='shop', lit=(0, 2))),
                  ('tr_posta', (308, 11.0, 10, 3, CREAM, BROWN, 4), dict(sign=('POSTA', '#f2c21e', '#1d1d1f'), rise=2.8, flowers=None)), ('tr_casa5', (309, 7.4, 8.4, 2, GRAN, GREEN, 2), dict(plaster=False, rise=2.6)), ('tr_casa6', (310, 9.0, 9, 4, GRANL, BLUE, 3), dict(plaster=False, flowers='#e8b32a', rise=2.4))): thing(n_, 520, 0)(house(*a_, **k_))


@thing('tr_chiesa', 1600, 0)
def church(far):      # Airolo's church: a white nave under slabs, beside it the tall Romanesque tower of bare granite, its windows doubling floor by floor
    m = M(330); W, D = 11.5, 21.; m.box(0, -6, D / 2, W, 14.4, D, '#efeae0'); stones(m, -W / 2 - .02, W / 2 + .02, -6, 1.1, -.03, 1); [stones(m, 0, D, -6, 1.1, s * (W / 2 + .02), 1, face=s, turn=1) for s in (-1, 1)]
    # gable to the road: the roof's ridge along z
    for s in (-1, 1):
        rows = 8 if not far else 4
        for j in range(rows):
            t0, t1 = j / rows, min(1, (j + 1.12) / rows); a, b = (s * (W / 2 + .7) * (1 - t0), 7.9 + 4.6 * t0), (s * (W / 2 + .7) * (1 - t1), 7.9 + 4.6 * t1); z = -.6
            while z < D + .5: w = m.R.uniform(1., 2.2) * (2.4 if far else 1); z1 = min(z + w, D + .6); P = [(a[0], a[1] + .12, z), (a[0], a[1] + .12, z1), (b[0], b[1], z1), (b[0], b[1], z)]; m.quad(*(P if s < 0 else P[::-1]), PIO[int(m.R.integers(4))]); m.quad(*[(a[0], a[1] + q, zz) for q, zz in ((-.05, z), (-.05, z1), (.12, z1), (.12, z))][::(1 if s < 0 else -1)], PIO[2], both=True); z = z1
    for z, f in ((0, -1), (D, 1)): P = [(-W / 2, 8.4, z), (W / 2, 8.4, z), (0, 12.4, z)]; m.add(P if f > 0 else P[::-1], [(0, 0, f)] * 3, rgb('#efeae0'), [0, 1, 2])
    m.box(0, 0, -.06, 2.2, 3.3, .12, WOODD); [m.box(s * 1.28, 0, -.12, .36, 3.4, .24, GRANL) for s in (-1, 1)]; m.box(0, 3.4, -.14, 3.2, .4, .3, GRANL); m.ring(0, 6.9, -.05, 1.0, .16, 18, GRANL, sides=5); m.lathe(0, 6.9, -.03, [(.92, 0), (.01, .02)], 18, '#4a6478', axis=(0, 0, -1)); [m.box(s * (W / 2 - .35), 0, -.08, .7, 8.3, .16, '#dcd4c4') for s in (-1, 1)]
    if not far: [m.box(s * (W / 2 + .02), 3.6, z, .08, 2.6, 1.3, '#4a6478') for s in (-1, 1) for z in (4, 9, 14)]
    # the tower
    X, Z, w = W / 2 + 3.4, 5.4, 5.4; m.box(X, -6, Z, w, 30.5, w, GRAN); [stones(m, X - w / 2, X + w / 2, -2, 24.5, Z - w / 2 - .02, far, high=.55), stones(m, X - w / 2, X + w / 2, -2, 24.5, Z + w / 2 + .02, 1, face=1)]; [stones(m, Z - w / 2, Z + w / 2, -2, 24.5, X + s * (w / 2 + .02), far, face=s, turn=1, high=.55) for s in (-1, 1)]
    for k, n in enumerate((0, 1, 1, 2, 3)):
        y = 3.4 + 4.3 * k; m.box(X, y + 3.4, Z, w + .34, .3, w + .34, GRANL)
        for i in range(n):
            u = (i - (n - 1) / 2) * 1.25
            for f in (-1, 1):
                for turn in (0, 1):
                    B = (lambda a, h, d, ww, hh, dd, c: m.box(X + a, h, Z + f * d, ww, hh, dd, c)) if not turn else (lambda a, h, d, ww, hh, dd, c: m.box(X + f * d, h, Z + a, dd, hh, ww, c)); B(u, y + .9, w / 2 + .03, .85, 1.9, .06, '#1d2226'); not far and [B(u + q * .52, y + .9, w / 2 + .06, .17, 1.9, .14, GRANL) for q in (-1, 1)]; not far and B(u, y + 2.75, w / 2 + .06, 1.2, .2, .14, GRANL)
    P = [(X + a * (w / 2 + .45), 24.5, Z + b * (w / 2 + .45)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): a, b = P[i], P[(i + 1) % 4]; m.quad(b, a, (X, 29.3, Z), (X, 29.3, Z), PIO[i % 2], both=True)
    m.rod((X, 29.2, Z), (X, 31.4, Z), .06, .04, 5, IRON); m.box(X, 30.5, Z, .9, .09, .09, IRON); m.lathe(X, 18.7, Z - w / 2 - .06, [(1.05, 0), (.01, .02)], 20, '#f3efe4', axis=(0, 0, -1)); [m.box(X + a, 18.7 + b, Z - w / 2 - .14, c, d, .03, '#1d1d1f') for a, b, c, d in ((0, 0, .09, .75), (.24, -.04, .5, .09))]; return m


@thing('tr_fontana', 260, 0)
def fountain(far):      # the village fountain: a long trough cut from one block, a pillar with two spouts
    m = M(340); m.box(0, 0, 0, 3.6, .78, 1.35, GRAN); m.box(0, .78, 0, 3.3, .02, 1.05, '#5f8c96', gloss=.8); [m.box(0, .74, s * .6, 3.6, .14, .15, GRANL) for s in (-1, 1)]; [m.box(s * 1.72, .74, 0, .15, .14, 1.3, GRANL) for s in (-1, 1)]; m.box(0, 0, .95, .62, 2.5, .62, GRANL); m.box(0, 2.5, .95, .84, .16, .84, GRAN); m.ball(0, 2.95, .95, .32, GRANL, 9)
    for s in (-1, 1): m.rod((s * .14, 1.7, .66), (s * .14, 1.62, .18), .035, .03, 5, IRON); m.rod((s * .14, 1.6, .18), (s * .15, .8, .02), .025, .05, 5, '#d8ecf2')
    m.box(0, 1.75, .6, .4, .4, .05, '#c62828'); return m


@thing('tr_paracarro', 620, 0)
def guard(far):      # a guard stone: a tapered post of pale granite with a rounded head
    m = M(350); W = lambda y, a: [(-a, y, -a), (a, y, -a), (a, y, a), (-a, y, a)]
    P = [W(-.45, .225), W(.62, .19), W(.80, .13), W(.86, .05)] if not far else [W(-.4, .22), W(.80, .16)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        for k in range(4): j = (k + 1) % 4; m.quad(a[j], a[k], b[k], b[j], rgb('#c9c6bc') * (1, .94, .97, .9)[k])
    m.quad(P[-1][3], P[-1][2], P[-1][1], P[-1][0], '#d6d3ca', both=True); return m


for km_ in range(122, 128):
    def kmstone(far, k=km_):      # the road's old kilometre stones: a round-headed slab, the distance cut in and painted black
        m = M(360 + k); m.box(0, -.4, 0, .66, 1.45, .30, '#d9d6cc'); s = 10 if not far else 5; A = [(math.cos(math.pi * i / s) * .33, 1.05 + math.sin(math.pi * i / s) * .33) for i in range(s + 1)]
        for a, b in zip(A, A[1:]): m.quad((a[0], a[1], -.15), (b[0], b[1], -.15), (0, 1.05, -.15), (0, 1.05, -.15), '#d9d6cc', both=True); m.quad((a[0], a[1], -.15), (b[0], b[1], -.15), (b[0], b[1], .15), (a[0], a[1], .15), '#c6c2b8', both=True); m.quad((a[0], a[1], .15), (b[0], b[1], .15), (0, 1.05, .15), (0, 1.05, .15), '#c6c2b8', both=True)
        words(m, str(k), 0, .72, -.20, .30, '#1d1d1f', .54); words(m, 'KM', 0, 1.10, -.20, .13, '#1d1d1f', .3); return m
    thing(f'tr_km{km_}', 220)(kmstone)


@thing('tr_fienile', 420, 0)
def barn(far):      # a hay barn of the upper valley: dark larch beams on a foot of dry stone, a roof of slabs, a gallery to dry the hay
    m = M(370); W, D = 7.2, 6.4; m.box(0, -4, D / 2, W, 6.2, D, GRAND); stones(m, -W / 2 - .03, W / 2 + .03, -1, 2.2, -.03, far, high=.3, holes=[(-.8, .8, 0, 1.9)] if not far else ()); [stones(m, 0, D, -1, 2.2, s * (W / 2 + .03), 1, face=s, turn=1) for s in (-1, 1)]; stones(m, -W / 2, W / 2, -1, 2.2, D + .03, 1, face=1); m.box(0, 0, -.04, 1.5, 1.9, .08, WOODD)
    n = 11 if not far else 5
    for j in range(n): y = 2.2 + 3.1 * j / n; h = 3.1 / n - .03; c = hue(WOODD, WOOD, m.R.uniform(.1, .7)); m.box(0, y, D / 2, W + .1, h, D + .1, c); not far and [m.box(sx * (W / 2 - .2), y, D / 2, .2, h, D + .55, c) for sx in (-1, 1)]
    m.box(0, 2.9, -.10, 1.7, 1.9, .10, '#2a1d14'); m.box(0, 2.75, -.7, W - .4, .10, 1.2, WOOD); [m.box(-W / 2 + .4 + k * (W - .8) / 5, 2.8, -1.2, .10, 2.2, .10, WOOD) for k in range(6)]; [m.box(0, 3.3 + .55 * k, -1.2, W - .6, .07, .07, WOOD) for k in range(4)]; m.box(-1.5, 2.85, -.75, 2.0, 1.4, .8, '#b39a52'); gables(m, W, D, 5.3, 2.0, WOODD); piode(m, W, D, 5.3, 2.0, far, .8); return m


@thing('tr_secco', 260, 0)
def drywall(far):      # 5 m of dry wall, waist high, along x
    m = M(380); stones(m, -2.5, 2.5, -.5, 1.02, -.24, far, high=.21, deep=.06); stones(m, -2.5, 2.5, -.5, 1.02, .24, far, high=.21, deep=.06, face=1); m.box(0, -.5, 0, 5.0, 1.5, .42, GRAND); x = -2.5
    while x < 2.48: w = min(m.R.uniform(.35, .8) * (2 if far else 1), 2.5 - x); m.box(x + w / 2, 1.0, 0, w - .02, m.R.uniform(.10, .17), .56, GR[int(m.R.integers(6))]); x += w
    return m


@thing('tr_forte', 900, 0)
def fort(far):      # the fort at Motto Bartola: a long low front of rough granite dug into the hill, embrasures under a brow of concrete, steel doors, grass on its roof
    m = M(390); W, D, H = 34., 11., 5.6; m.box(0, -4, D / 2, W, H + 4, D, GRAND); holes = [(x - 1.5, x + 1.5, 2.2, 3.7) for x in (-13, -7.6, 7.6, 13)] + [(-2.1, 2.1, -.1, 3.9)]; stones(m, -W / 2, W / 2, -1.5, H, -.04, far, high=.62, deep=.12, holes=holes); [stones(m, 0, D, -1.5, H, s * (W / 2 + .04), far, face=s, turn=1, high=.62, deep=.12) for s in (-1, 1)]
    m.box(0, H, D / 2 - .3, W + 1.2, .75, D + 1.6, '#a7a49a'); m.box(0, H + .75, D / 2, W, .5, D, '#5e6b36')
    for k in range(60 if not far else 14): m.box(m.R.uniform(-W / 2, W / 2), H + 1.1, m.R.uniform(.4, D - .4), m.R.uniform(.7, 2.), m.R.uniform(.2, .7), m.R.uniform(.7, 1.6), hue('#5e6b36', '#7f8644', m.R.random()), yaw=m.R.uniform(0, 3))
    for x in (-13, -7.6, 7.6, 13): m.box(x, 2.2, .5, 3.0, 1.5, .5, '#15181a'); m.box(x, 3.7, -.30, 4.0, .55, 1.3, '#a7a49a'); m.box(x, 1.75, -.22, 4.0, .45, 1.0, '#a7a49a'); m.quad((x + 1.5, 2.2, -.05), (x - 1.5, 2.2, -.05), (x - .7, 2.45, .3), (x + .7, 2.45, .3), '#8d8a80', both=True)
    m.box(0, 0, .15, 4.1, 3.9, .2, '#4d5a46'); [m.box(s * 1.02, .1, .0, 1.9, 3.6, .1, '#5b6a50') for s in (-1, 1)]; [m.box(s * 1.02, .8 + 1.1 * k, -.07, 1.8, .12, .06, '#3c4738') for s in (-1, 1) for k in range(3)]; m.box(0, 3.9, -.25, 5.6, .7, 1.1, '#b5b2a8'); words(m, 'MOTTO BARTOLA', 0, 4.08, -.86, .36, '#2a2a28', 4.8); return m


@thing('tr_caserma', 900, 0)
def barracks(far):      # the barracks beside the fort: three floors of dressed granite, rows of small windows, a hipped roof of slabs
    m = M(395); W, D, top = 26., 11., 9.6; m.box(0, -5, D / 2, W, 5 + top, D, GRAN); xs = [-W / 2 + W / 9 * (k + .5) for k in range(9)]; holes = [(x - .55, x + .55, 1.0 + 3.1 * j, 2.6 + 3.1 * j) for x in xs for j in range(3) if not (j == 0 and abs(x) < .1)] + [(-1.0, 1.0, -.1, 2.8)]
    stones(m, -W / 2 - .03, W / 2 + .03, -1.5, top, -.04, far, high=.42, holes=holes if not far else ()); [stones(m, 0, D, -1.5, top, s * (W / 2 + .03), 1, face=s, turn=1) for s in (-1, 1)]; stones(m, -W / 2, W / 2, -1.5, top, D + .03, 1, face=1)
    for x in xs:
        for j in range(3): (j or abs(x) > .1) and win(m, x, 1.05 + 3.1 * j, .95, 1.5, -.04, far, '#7a2620', None)
    [win(m, z, 1.05 + 3.1 * j, .95, 1.5, s * (W / 2 + .03), far, None, None, turn=1, face=s) for s in (-1, 1) for z in (2.5, 5.5, 8.5) for j in range(3)]; m.box(0, 0, -.08, 1.8, 2.6, .1, '#7a2620'); m.box(0, 2.7, -.2, 2.8, .4, .5, GRANL); m.box(0, top - .2, D / 2, W + .5, .3, D + .5, GRANL)
    a = [(-W / 2 - .7, top + .1, -.7), (W / 2 + .7, top + .1, -.7), (W / 2 + .7, top + .1, D + .7), (-W / 2 - .7, top + .1, D + .7)]; b = [(-W / 2 + 4.8, top + 4.1, D / 2), (W / 2 - 4.8, top + 4.1, D / 2)]; rows = 7 if not far else 3
    for p, q, r, s in ((a[1], a[0], b[0], b[1]), (a[3], a[2], b[1], b[0]), (a[0], a[3], b[0], b[0]), (a[2], a[1], b[1], b[1])):
        p, q, r, s = (np.array(v, float) for v in (p, q, r, s))
        for j in range(rows): t0, t1 = j / rows, (j + 1) / rows; m.quad(p + (s - p) * t0, q + (r - q) * t0, q + (r - q) * t1, p + (s - p) * t1, PIO[(j * 3) % 4], both=True)
    m.rod((-W / 2 + 1.5, top, 1.2), (-W / 2 + 1.5, top + 6.6, 1.2), .06, .04, 5, '#e0ddd2'); m.box(-W / 2 + 2.6, top + 4.9, 1.2, 2.0, 1.5, .05, '#d2222a'); [m.box(-W / 2 + 2.6, top + 5.65 - h / 2, 1.2, w, h, .09, '#f8f6f0') for w, h in ((.95, .3), (.3, .95))]; return m


@thing('tr_ospizio', 2600, 0)
def hospice(far):      # the old hospice of the Gotthard: a great plain block of four floors under a high hipped roof, a bell turret, its name over the door; the chapel at its side
    m = M(400); W, D, top = 27., 13.5, 12.8; WALL = '#e8dfc9'; m.box(0, -3, D / 2, W, 3 + top, D, WALL); xs = [-W / 2 + W / 9 * (k + .5) for k in range(9)]; stones(m, -W / 2 - .06, W / 2 + .06, -1.5, 1.25, -.06, far, high=.42); [stones(m, 0, D, -1.5, 1.25, s * (W / 2 + .06), far, face=s, turn=1, high=.42) for s in (-1, 1)]; stones(m, -W / 2, W / 2, -1.5, 1.25, D + .05, 1, face=1)
    for s in (-1, 1):
        for f, z in ((-1, 0), (1, D)):
            y = 1.25; k = 0
            while y < top - .3: q = 1.15 if k % 2 else .75; m.box(s * (W / 2 - q / 2 + .05), y, z + f * .03, q, .5, .12, GR[(k * 2) % 6]); m.box(s * (W / 2 + .03), y, z - f * q / 2, .12, .5, q, GR[(k * 2 + 1) % 6]); y += .54 if not far else .54; k += 1
    SH = '#7a2f26'
    for x in xs:
        for j in range(4): (j or abs(x) > .1) and win(m, x, 1.65 + 2.85 * j, 1.0, 1.55 if j else 1.35, 0, far, SH if j else None, '#d23a4c' if j == 1 else None)
        [win(m, x, 1.65 + 2.85 * j, 1.0, 1.5, D, far, SH if j else None, None, face=1) for j in range(4)]
    [win(m, z, 1.65 + 2.85 * j, 1.0, 1.5, s * W / 2, far, SH if j else None, None, turn=1, face=s) for s in (-1, 1) for z in (2.4, 6.75, 11.1) for j in range(4)]
    m.box(0, 0, -.1, 2.0, 3.0, .12, WOODD); [m.box(s * 1.25, 0, -.18, .4, 3.1, .3, GRANL) for s in (-1, 1)]; m.box(0, 3.1, -.22, 3.4, .42, .42, GRANL); m.box(0, .0, -.9, 3.4, .16, 1.6, GRANL); m.box(0, 11.45, -.05, 15., 1.05, .10, '#f4eedd'); words(m, 'OSPIZIO SAN GOTTARDO', 0, 11.62, -.16, .72, '#5b2a1c', 14.2); m.box(0, top - .25, D / 2, W + .8, .4, D + .8, GRANL)
    o = 1.0; a = [(-W / 2 - o, top + .1, -o), (W / 2 + o, top + .1, -o), (W / 2 + o, top + .1, D + o), (-W / 2 - o, top + .1, D + o)]; b = [(-W / 2 + 6, top + 6.2, D / 2), (W / 2 - 6, top + 6.2, D / 2)]; rows = 11 if not far else 5
    for p, q, r, s in ((a[1], a[0], b[0], b[1]), (a[3], a[2], b[1], b[0]), (a[0], a[3], b[0], b[0]), (a[2], a[1], b[1], b[1])):
        p, q, r, s = (np.array(v, float) for v in (p, q, r, s))
        for j in range(rows):
            t0, t1 = j / rows, (j + 1) / rows; A, B, C, E = p + (s - p) * t0, q + (r - q) * t0, q + (r - q) * t1, p + (s - p) * t1; n = 10 if not far else 3
            for i in range(n): u, v = i / n, (i + 1) / n; m.quad(A + (B - A) * u, A + (B - A) * v, E + (C - E) * v, E + (C - E) * u, rgb(PIO[int(m.R.integers(4))]) * m.R.uniform(.92, 1.08), both=True)
    m.quad(a[0], a[1], a[2], a[3], WOODD, both=True)
    for x in (-7.4, -2.5, 2.5, 7.4):      # dormers
        m.box(x, top + 1.1, 1.35, 1.7, 1.75, 2.4, WALL); win(m, x, top + 1.35, .9, 1.15, .15, far, None, None); m.quad((x - 1.2, top + 2.75, -.05), (x, top + 3.7, -.05), (x, top + 3.7, 3.4), (x - 1.2, top + 2.75, 3.4), PIO[1], both=True); m.quad((x + 1.2, top + 2.75, -.05), (x, top + 3.7, -.05), (x, top + 3.7, 3.4), (x + 1.2, top + 2.75, 3.4), PIO[0], both=True); m.add([(x + .85, top + 2.85, .14), (x - .85, top + 2.85, .14), (x, top + 3.6, .14)], [(0, 0, -1)] * 3, rgb(WALL), [0, 1, 2]); m.add([(x + .85, top + 2.85, .14), (x, top + 3.6, .14), (x - .85, top + 2.85, .14)], [(0, 0, -1)] * 3, rgb(WALL), [0, 1, 2])
    for x in (-10, 10): m.box(x, top + 1.8, D * .6, 1.1, 4.4, .9, GRAN); m.box(x, top + 6.2, D * .6, 1.4, .16, 1.2, PIO[0])
    m.box(0, top + 5.6, D / 2, 2.0, 2.2, 2.0, '#efeae0'); [m.box(0, top + 7.8, D / 2, 2.3, .16, 2.3, GRANL), *[m.box(u, top + 7.9, D / 2 + v, .24, 1.7, .24, '#efeae0') for u in (-.85, .85) for v in (-.85, .85)]]; m.lathe(0, top + 8.4, D / 2, [(.55, 0), (.42, .3), (.3, .7), (.02, .85)], 9, '#a8803a'); [m.quad((u0 * 1.25, top + 9.6, D / 2 + v0 * 1.25), (u1 * 1.25, top + 9.6, D / 2 + v1 * 1.25), (0, top + 12.2, D / 2), (0, top + 12.2, D / 2), PIO[k % 2], both=True) for k, (u0, v0, u1, v1) in enumerate(((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)))]; m.rod((0, top + 12.1, D / 2), (0, top + 13.9, D / 2), .05, .03, 5, IRON); m.box(0, top + 13.1, D / 2, .8, .08, .08, IRON)
    return m


@thing('tr_dogana', 900, 0)
def customs(far):      # the old customs house: granite below, a wide arcade of five arches, cream above
    m = M(410); W, D, top = 19., 10.5, 8.4; m.box(0, -3, D / 2, W, 3 + top, D, '#e3d3ac'); m.box(0, -.2, -1.5, W, .2, 3.0, GRAN); n = 5; g = W / n
    stones(m, -W / 2, W / 2, -1, 4.0, -.03, 1); s = 10 if not far else 5
    for k in range(n + 1): m.box(-W / 2 + g * k * (1 - .7 / W) + .35, 0, -2.8, .7, 2.4, .7, GRANL)
    for k in range(n):      # arches
        x = -W / 2 + g * (k + .5); A = [(math.cos(math.pi * i / s) * (g / 2 - .35), 2.4 + math.sin(math.pi * i / s) * 1.25) for i in range(s + 1)]
        for a, b in zip(A, A[1:]): [m.quad((x + a[0], a[1], z), (x + b[0], b[1], z), (x + b[0], 4.1, z), (x + a[0], 4.1, z), GRAN, both=True) for z in (-3.12, -2.48)]; m.quad((x + a[0], a[1], -3.12), (x + b[0], b[1], -3.12), (x + b[0], b[1], -2.48), (x + a[0], a[1], -2.48), GRANL, both=True)
    [m.quad((sx * W / 2, 2.4 * 0, -3.12), (sx * W / 2, 0, -2.48), (sx * W / 2, 4.1, -2.48), (sx * W / 2, 4.1, -3.12), GRAN, both=True) for sx in (-1, 1)]; m.box(0, 4.1, -1.5, W + .3, .22, 3.3, GRANL); m.box(0, 4.3, -3.0, W, .75, .12, GRAN)
    for k in range(6): x = -W / 2 + W / 6 * (k + .5); win(m, x, 5.0, 1.0, 1.65, 0, far, '#2f5a3c', '#d23a4c' if k % 2 else None); win(m, x, .7, 1.0, 1.9, -.04, far, None, None); win(m, x, 5.0, 1.0, 1.65, D, 1, face=1)
    [win(m, z, 5.0, 1.0, 1.6, s_ * W / 2, far, None if far else '#2f5a3c', None, turn=1, face=s_) for s_ in (-1, 1) for z in (3, 7.5)]; gables(m, W, D, top, 3.0, '#e3d3ac'); piode(m, W, D, top, 3.0, far, .7); return m


@thing('tr_cappella', 700, 0)
def chapel(far):      # the chapel of the dead on its knoll: a small white cube under a pyramid of slabs, an open porch
    m = M(420); m.box(0, -1.5, 3.2, 5.4, 5.9, 5.4, '#eeeae0'); m.box(0, -1.5, 3.2, 5.7, 2.1, 5.7, GRAN); P = [(a * 3.3, 4.4, 3.2 + b * 3.3) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        a, b = np.array(P[i], float), np.array(P[(i + 1) % 4], float); t = np.array((0, 8.0, 3.2)); [m.quad(a + (t - a) * k / 5, b + (t - b) * k / 5, b + (t - b) * (k + 1) / 5, a + (t - a) * (k + 1) / 5, PIO[(k + i) % 4], both=True) for k in range(5)]
    m.box(0, 0, .46, 1.5, 2.5, .1, WOODD); [m.box(s * .92, 0, .42, .3, 2.6, .2, GRANL) for s in (-1, 1)]; m.box(0, 2.6, .4, 2.3, .3, .26, GRANL); [m.box(s * 1.9, 1.6, .48, .55, 1.3, .06, '#33505f') for s in (-1, 1)]; m.box(0, 3.35, .46, .16, .7, .06, IRON); m.box(0, 3.75, .46, .5, .14, .06, IRON); m.rod((0, 7.9, 3.2), (0, 9.4, 3.2), .05, .03, 5, IRON); m.box(0, 8.85, 3.2, .7, .08, .08, IRON); return m


def figure(m, x, z, yaw, coat, legs, hat, bend=0., arm=None):
    c, s = math.cos(yaw), math.sin(yaw); T = lambda a, y, b: (x + a * c + b * s, y, z - a * s + b * c); hip = T(0, .86, 0); neck = T(0, 1.42 - .28 * bend, -.52 * bend)
    for q in (-1, 1): m.rod(T(q * .11, .02, -.05 * q), T(q * .10, .86, 0), .075, .095, 6, legs); m.box(*T(q * .11, 0, -.09), .11, .09, .27, '#2a2018', yaw=yaw)
    m.rod(hip, neck, .17, .20, 8, coat); h = T(0, 1.62 - .34 * bend, -.60 * bend); m.ball(*h, .115, '#d8a888', 8); m.lathe(h[0], h[1] + .05, h[2], [(.20, 0), (.19, .02), (.12, .03), (.11, .12), (.02, .15)], 9, hat); arm = arm or (T(-.30, .95, -.2), T(.30, .95, -.2))
    for q, a in zip((-1, 1), arm): sh = (neck[0] + q * .20 * c, neck[1] - .04, neck[2] - q * .20 * s); m.rod(sh, a, .06, .045, 6, coat); m.ball(*a, .05, '#d8a888', 6)


@thing('tr_selciatore', 260, 0)
def mender(far):      # the men who mend the setts: one on his knees with a hammer, one with a barrow; a heap of granite cubes, a lantern, a striped trestle
    m = M(430); R = m.R; n = 46 if not far else 16
    for k in range(n): a, r = R.uniform(0, 6.28), abs(R.normal(0, .62)); y = max(0, .62 - r * .6); m.box(1.7 + r * math.cos(a), y * R.random(), .4 + r * math.sin(a) * .8, .19, .17, .19, GR[k % 6], yaw=R.uniform(0, 1.5))
    for i in range(4):
        for j in range(5): (i + j) % 5 and m.box(-.9 + j * .23, 0, -.9 + i * .23, .20, .10 + .03 * ((i * j) % 3), .20, GR[(i * 3 + j) % 6])
    # kneeling
    m.rod((-.55, .10, .25), (-.35, .12, -.10), .09, .09, 6, '#3f4a5c'); m.rod((-.35, .12, -.10), (-.45, .55, .22), .10, .11, 6, '#3f4a5c'); m.rod((-.72, .10, .30), (-.66, .12, -.08), .09, .09, 6, '#3f4a5c'); m.rod((-.66, .12, -.08), (-.52, .55, .22), .10, .11, 6, '#3f4a5c'); m.rod((-.48, .52, .24), (-.45, 1.02, -.10), .18, .20, 8, '#c9b48a'); m.ball(-.44, 1.22, -.22, .12, '#d8a888', 8); m.lathe(-.44, 1.27, -.22, [(.26, 0), (.25, .02), (.13, .03), (.12, .13), (.02, .16)], 10, '#d9c48c')
    m.rod((-.26, .98, -.12), (-.10, .62, -.50), .06, .05, 6, '#c9b48a'); m.rod((-.10, .62, -.52), (-.22, .28, -.62), .022, .022, 5, WOODL); m.box(-.24, .20, -.64, .09, .10, .26, IRON); m.rod((-.64, .98, -.12), (-.62, .22, -.55), .06, .05, 6, '#c9b48a')
    figure(m, 2.5, 1.7, 2.3, '#7a8f5a', '#4a4034', '#5b4330', .35)
    m.quad((1.7, .72, 2.2), (2.5, .72, 2.6), (2.35, .40, 2.85), (1.6, .40, 2.45), '#7c7f80', both=True); m.box(1.95, .42, 2.6, .8, .3, .9, '#8a5636', yaw=.5); m.ring(1.55, .22, 3.05, .20, .045, 12, IRON, axis=(1, 0, .4), sides=5); [m.box(1.95 + .15 * k, .70, 2.55 + .1 * k, .19, .17, .19, GR[k]) for k in range(3)]
    for s in (-1, 1): m.rod((-2.2 + s * .75, 0, -.9), (-2.2 + s * .75, 1.0, -.9), .03, .03, 5, WOOD)
    for k in range(6): m.box(-2.2 - .75 + .125 + .25 * k, .82, -.92, .25, .2, .05, '#c6282c' if k % 2 else '#f4f1e8')
    m.box(-2.95, 1.0, -.9, .2, .3, .2, '#ffcf7a', glow=.8); m.box(-2.95, 1.3, -.9, .26, .06, .26, IRON); return m


@thing('tr_camino', 1500, 0)
def shaft(far):      # the ventilation shaft of the road tunnel deep below: a tall tapering tower of pale concrete, slats round its head
    m = M(440); s = 22 if not far else 11; m.lathe(0, -3, 0, [(4.6, 0, '#a9a69d'), (4.2, 5, '#b8b5ab'), (3.4, 15, '#c2bfb5'), (3.2, 21, '#c6c3b9'), (4.4, 23.4, '#cbc8be'), (4.4, 23.9, '#cbc8be')], s, '#bdbab0'); m.lathe(0, 20.9, 0, [(3.7, 0), (3.7, 3.2)], s, '#23272a'); [m.box(math.cos(a) * 4.0, 20.9, math.sin(a) * 4.0, .28, 3.2, .5, '#d2cfc6', yaw=-a) for a in np.linspace(0, math.tau, s, endpoint=False)]; m.lathe(0, 24.1, 0, [(4.8, 0), (4.8, .5), (.05, 1.3)], s, '#d2cfc6'); m.box(0, -.5, -4.4, 1.6, 2.8, .6, '#4d5a46'); [m.box(0, 5 + 5 * k, 0, .1, .1, .1, IRON) for k in range(1)]; return m


@thing('tr_ponte', 900, 0)
def oldbridge(far):      # a mule bridge of the old track: one high arch of laid granite, no rail but a low coping; along x
    m = M(450); L, R0, w = 15., 5.4, 1.25; n = 22 if not far else 10; A = np.linspace(0, math.pi, n + 1); top = lambda x: 5.6 - .035 * x * x
    P = [(math.cos(a) * R0, math.sin(a) * 4.7) for a in A]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for s in (-1, 1): z = s * w; m.quad((x0, y0, z), (x1, y1, z), (x1 * 1.13, y1 * 1.12, z), (x0 * 1.13, y0 * 1.12, z), GR[int(m.R.integers(6))], both=True); m.quad((x0 * 1.13, y0 * 1.12, z), (x1 * 1.13, y1 * 1.12, z), (x1 * 1.13, max(top(x1), y1 * 1.12), z), (x0 * 1.13, max(top(x0), y0 * 1.12), z), GR[int(m.R.integers(6))], both=True)
        m.quad((x0, y0, -w), (x1, y1, -w), (x1, y1, w), (x0, y0, w), GRAND, both=True)
    for s in (-1, 1):
        for k in range(2): x0, x1 = s * R0 * 1.12, s * L / 2; [stones(m, min(x0, x1), max(x0, x1), -1.2, 3.6, f * w, far, face=f) for f in (-1, 1)] if k == 0 else None
        m.box(s * L / 2, -1.2, 0, .3, 4.6, 2 * w, GRAN)
    xs = np.linspace(-L / 2, L / 2, 25 if not far else 9)
    for a, b in zip(xs, xs[1:]): m.quad((b, top(b), -w), (a, top(a), -w), (a, top(a), w), (b, top(b), w), GR[int(m.R.integers(6))], both=True); [m.box((a + b) / 2, (top(a) + top(b)) / 2, s * w, (b - a) * .98, .34, .3, GR[int(m.R.integers(6))]) for s in (-1, 1)]
    return m


@thing('tr_catasta', 240, 0)
def logs(far):      # larch trunks stacked beside the road, their ends bright
    m = M(460); s = 9 if not far else 6
    for j, n in enumerate((7, 6, 5, 4)):
        for k in range(n): x = (k - (n - 1) / 2) * .52; y = .26 + j * .45; r = m.R.uniform(.20, .27); m.rod((x, y, -2.6), (x, y, 2.6), r, r, s, hue('#5a3d2a', '#7a5a42', m.R.random())); [m.lathe(x, y, z, [(r, 0), (.01, .01)], s, '#d9ab74', axis=(0, 0, f)) for z, f in ((-2.6, -1), (2.6, 1))]
    return m


@thing('tr_vessilli', 420, 0)
def banner(far):      # a tall banner of the canton, red over blue, on a white pole; people hang them out on race day
    m = M(470); m.rod((0, 0, 0), (0, 6.6, 0), .06, .045, 6, '#ece8de'); m.ball(0, 6.68, 0, .1, '#d8b04a', 6)
    for k in range(4): x0, x1 = .08 + .30 * k, .38 + .30 * k; z0, z1 = .10 * math.sin(k * 1.6), .10 * math.sin((k + 1) * 1.6); m.quad((x1, 4.4, z1), (x0, 4.4, z0), (x0, 6.4, z0), (x1, 6.4, z1), '#cc2027', both=True); m.quad((x1, 2.4, z1), (x0, 2.4, z0), (x0, 4.4, z0), (x1, 4.4, z1), '#1f4f9c', both=True)
    return m


def coach(far):      # the Gotthard mail coach: yellow body, black hood, red wheels, trunks under a tarpaulin, the driver and his mate up in front, the guard behind; nose −z. Its wheels turn on their own (tr_ruota)
    m = M(480); YEL, BL, RED = '#f3b916', '#1e2326', '#a4221c'; m.box(0, 1.02, .1, 1.2, .16, 4.9, IRON); [m.rod((-.95, r, z), (.95, r, z), .06, .06, 6, IRON) for z, r in ((-1.75, .62), (1.55, .86))]; [m.rod((x, .75 + .12 * k, -1.7), (x, 1.15, 1.7), .05, .05, 5, RED) for k, x in enumerate((-.55, .55))]
    m.box(0, 1.18, .65, 1.86, 1.02, 2.7, YEL); m.box(0, 2.2, .65, 1.94, 1.05, 2.8, BL); m.box(0, 3.25, .65, 2.1, .12, 3.1, '#2c3236'); m.box(0, 2.14, .65, 1.98, .08, 2.84, RED); m.box(0, 1.18, .65, 1.90, .08, 2.74, RED)
    for x in (-.97, .97): [m.box(x, 2.38, z, .04, .64, .66, '#8fb0ba', gloss=.6) for z in (-.28, .65, 1.58)]; m.box(x * .975, 1.28, .65, .03, .84, .8, '#ffd24a'); m.ring(x * .99, 1.70, .65, .20, .035, 14, '#2c2418', axis=(1, 0, 0), sides=4)
    m.box(0, 1.5, -1.35, 1.75, .62, 1.3, YEL); m.box(0, 2.12, -1.55, 1.6, .2, .75, '#4a2c1c'); m.box(0, 2.3, -1.15, 1.6, .6, .16, '#4a2c1c'); m.box(0, 1.28, -2.3, 1.6, .12, .75, BL); m.quad((-.9, 1.34, -2.6), (.9, 1.34, -2.6), (.9, 1.95, -2.8), (-.9, 1.95, -2.8), BL, both=True)
    for x, z, w, h, d, c in ((-.42, -.1, .85, .46, .7, '#6a4326'), (.45, .05, .7, .56, .8, '#83552f'), (-.1, 1.3, 1.5, .5, 1.0, '#8d8570'), (.1, 1.2, .9, .3, .6, '#5c5644')): m.box(x, 3.37 + (.5 if c == '#5c5644' else 0), z, w, h, d, c)
    [m.rod((x, 3.37, z), (x, 3.72, z), .025, .025, 4, IRON) for x in (-.98, .98) for z in (-.8, .65, 2.1)]; [m.rod((x, 3.72, -.8), (x, 3.72, 2.1), .025, .025, 4, IRON) for x in (-.98, .98)]; [m.lathe(x, 2.0, -1.95, [(.06, 0), (.13, .08), (.13, .34), (.03, .44)], 7, '#ffdca0', glow=.8) for x in (-1.0, 1.0)]
    for x, coat, hat, whip in ((-.4, '#2c4a7a', '#1d1d1f', 1), (.42, '#5a4030', '#6a5a3a', 0)):      # up on the box
        [m.rod((x + q * .12, 1.42, -2.2), (x + q * .12, 2.25, -1.85), .08, .09, 6, '#3a3a40') for q in (-1, 1)]; [m.rod((x + q * .12, 2.25, -1.85), (x + q * .11, 2.32, -1.5), .10, .11, 6, '#3a3a40') for q in (-1, 1)]; m.rod((x, 2.32, -1.5), (x, 2.95, -1.58), .20, .22, 8, coat); m.ball(x, 3.16, -1.62, .125, '#d8a888', 8); m.lathe(x, 3.22, -1.62, [(.21, 0), (.20, .02), (.14, .03), (.15, .24), (.02, .26)], 10, hat); [m.rod((x + q * .22, 2.86, -1.58), (x + q * .14, 2.52, -2.05), .065, .05, 6, coat) for q in (-1, 1)]
        if whip: m.rod((x + .14, 2.52, -2.05), (x + .35, 4.2, -3.1), .02, .01, 4, WOODD); m.rod((x + .35, 4.2, -3.1), (x + .2, 3.5, -4.6), .008, .006, 3, WOODD)
    m.box(0, 1.55, 2.35, 1.5, .5, .7, YEL); [m.rod((q * .1, 1.6, 2.7), (q * .1, 2.1, 2.4), .08, .09, 6, '#3a3a40') for q in (-1, 1)]; m.rod((0, 2.1, 2.35), (0, 2.72, 2.35), .19, .21, 8, '#8a2f24'); m.ball(0, 2.92, 2.35, .12, '#d8a888', 8); m.lathe(0, 2.97, 2.35, [(.2, 0), (.19, .02), (.13, .03), (.13, .15), (.02, .17)], 9, '#1d1d1f'); m.rod((.2, 2.62, 2.35), (.35, 2.95, 2.1), .06, .045, 6, '#8a2f24'); m.lathe(.34, 2.95, 2.1, [(.02, 0), (.03, .3), (.12, .55)], 8, '#e0b04a', axis=(.6, .5, -.4))
    m.rod((0, 1.0, -2.3), (0, 1.05, -5.2), .07, .05, 6, WOODL); m.rod((-.95, 1.05, -2.9), (.95, 1.05, -2.9), .05, .05, 5, WOODL); return m


for k_, r_ in (('a', .62), ('p', .86)):
    def wheel(far, r=r_):      # one wheel of the coach, its hub at 0, turning about x
        m = M(490); s = 20 if not far else 10; m.ring(0, 0, 0, r - .06, .06, s, '#a4221c', axis=(1, 0, 0), sides=4); m.ring(0, 0, 0, r - .015, .03, s, IRON, axis=(1, 0, 0), sides=4); m.lathe(-.12, 0, 0, [(.01, 0), (.14, 0), (.14, .24), (.01, .24)], 8, IRON, axis=(1, 0, 0)); [m.rod((0, 0, 0), (0, math.sin(a) * (r - .06), math.cos(a) * (r - .06)), .032, .024, 4, '#c23a2c') for a in np.arange(12 if not far else 6) * (math.tau / (12 if not far else 6))]; return m
    WHEEL = {**globals().get('WHEEL', {}), f'tr_ruota{k_}': wheel}      # (coach and wheels are drawn by mailCoach: kit.py packs them)


@thing('tr_croce', 260)
def cross(far):      # a wayside cross of larch on a granite block, roofed
    m = FU.KIT['fu_wegkreuz'](far); return m


@thing('tr_madonna', 260, 0)
def shrine(far):      # a wayside shrine: a white niche under slabs, a painted figure in blue, candles
    m = M(500); m.box(0, -.6, .5, 1.7, 1.6, 1.2, GRAN); m.box(0, 1.0, .5, 1.5, 1.7, 1.05, '#efeae0'); m.box(0, 1.15, -.04, .95, 1.25, .08, '#8fb4cc'); m.lathe(0, 1.17, -.10, [(.24, 0), (.20, .5), (.13, .72), (.02, .78)], 8, '#2f5f9c'); m.ball(0, 1.98, -.10, .10, '#e2b898', 7); m.ring(0, 2.0, -.06, .19, .02, 12, '#e8c04a', sides=4); [m.lathe(x, 1.17, -.12, [(.05, 0), (.05, .13), (.01, .2)], 6, '#ffd890', glow=.8) for x in (-.34, .34)]
    for s in (-1, 1): m.quad((s * 1.05, 2.62, -.25), (0, 3.35, -.25), (0, 3.35, 1.25), (s * 1.05, 2.62, 1.25), PIO[1], both=True)
    P = [(.75, 2.7, -.03), (-.75, 2.7, -.03), (0, 3.25, -.03)]; m.add(P, [(0, 0, -1)] * 3, rgb('#efeae0'), [0, 1, 2]); m.add(P[::-1], [(0, 0, -1)] * 3, rgb('#efeae0'), [0, 1, 2]); return m


@thing('tr_schermo', 420, 0)
def parasols(far): return KIT['fu_schirm'](far)


def main():
    from pack_kit import pack
    from tremola import pave
    for n, a, b, sd, deep in pave.sections(): KIT[n], REACH[n], FOOT[n] = pave.model(M, rgb, a, b, sd, deep), 420, 0
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/tremola/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'The Tremola: tools/tremola/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items()})


if __name__ == '__main__': main()
