"""The two grand hotels, Gletsch's little station and the chapel in its meadow. Fronts look along −z; three levels each (far 0, 1, 2)."""
import math
import numpy as np
from linncove.kit import M, window, hue, rgb
SLATE, SLATED, SLATEL, STONE, STONED, WHITE, GLASS = '#5d656b', '#474e54', '#737c82', '#a39d91', '#7c776d', '#f4f1e8', '#2e3c46'
LITW = '#ffd48a'


def mansard(m, W, D, y, high, far, nx, nz, wall):
    """a slate mansard round a block W by D whose walls end at y: a steep skirt with dormers, a flat hipped cap, chimneys"""
    o, i = .55, 1.75; P = lambda w, d, h: [(-w, h, -d), (w, h, -d), (w, h, d), (-w, h, d)]; a, b, c = P(W / 2 + o, D / 2 + o, y + .25), P(W / 2 + o - i, D / 2 + o - i, y + high), P(W / 2 - i - 2.2, max(.35, D / 2 - i - 2.2), y + high + 1.25)
    m.box(0, y - .15, 0, W + 2 * o, .42, D + 2 * o, WHITE); rows = 5 if far == 0 else 1
    for k in range(4):
        q, r = (k + 1) % 4, k; A, B, C, E = (np.array(v, float) for v in (a[q], a[r], b[r], b[q]))
        for j in range(rows): t0, t1 = j / rows, (j + 1) / rows; m.quad(A + (E - A) * t0, B + (C - B) * t0, B + (C - B) * t1, A + (E - A) * t1, hue(SLATE, SLATED if j % 2 else SLATEL, .35))
        m.quad(b[q], b[r], c[r], c[q], SLATEL)
    m.quad(c[1], c[0], c[3], c[2], SLATE)
    m.box(0, y + high - .06, 0, W + 2 * (o - i) + .3, .16, D + 2 * (o - i) + .3, WHITE)
    for n, L, off, turn in ((nx, W, D / 2, 0), (nz, D, W / 2, 1)):
        for k in range(n):
            u = (k + .5) / n * L - L / 2
            for f in (-1, 1):
                put = (lambda x, h, z, w, hh, d, col: m.box(x, h, f * z, w, hh, d, col)) if not turn else (lambda x, h, z, w, hh, d, col: m.box(f * z, h, x, d, hh, w, col))
                put(u, y + .55, off - .10, 1.45, 1.95, 1.7, wall); put(u, y + 2.5, off - .10, 1.75, .16, 2.0, SLATED); far < 2 and put(u, y + 2.66, off - .10, 1.0, .22, 1.9, SLATE)
                window(m, *((u, y + .85, f * (off + .75)) if not turn else (f * (off + .75), y + .85, u)), .82, 1.35, far, f, turn)
    for x in (-W * .3, W * .02, W * .33): m.box(x, y + high - .3, 0, 1.3, 2.6, .8, '#b9a48c'); m.box(x, y + high + 2.3, 0, 1.5, .2, 1.0, STONED); far < 2 and [m.lathe(x + s * .35, y + high + 2.5, 0, [(.16, 0), (.13, .5)], 6, '#a8583c') for s in (-1, 1)]


def block(m, W, D, floors, H, wall, shut, far, nx, nz, foot=3.4, quoin=WHITE):
    """walls with windows and shutters on all four sides over a stone ground floor → where the roof begins"""
    G = 3.7; top = G + floors * H; m.box(0, -foot, 0, W + .3, foot + .25, D + .3, hue(STONE, '#c9c2b4', .4)); m.box(0, .2, 0, W + .06, G - .2, D + .06, hue(wall, STONE, .45)); m.box(0, G, 0, W, top - G, D, wall)
    m.box(0, G - .12, 0, W + .36, .26, D + .36, quoin); m.box(0, top - .34, 0, W + .4, .34, D + .4, quoin)
    if far < 2:
        [m.box(sx * W / 2, .2, sz * D / 2, .75, top - .4, .75, quoin) for sx in (-1, 1) for sz in (-1, 1)]; far == 0 and [m.box(0, G + H * k - .06, 0, W + .16, .1, D + .16, quoin) for k in range(1, floors)]
    for n, L, off, turn in ((nx, W, D / 2, 0), (nz, D, W / 2, 1)):
        for f in (-1, 1):
            for k in range(n):
                u = (k + .5) / n * L - L / 2; at = lambda h: ((u, h, f * off) if not turn else (f * off, h, u))
                for j in range(floors): window(m, *at(G + H * j + .72), .98, 1.62, far, f, turn, WHITE, shut)
                window(m, *at(.75), 1.2, 2.2, far, f, turn, WHITE)
    return top


def letters(m, text, x, y, z, high, col, wide=None, turn=0):
    """a name in upright letters; turn 0: on a wall facing −z, 1: on the wall facing −x, −1: facing +x"""
    from glockner.kit import glyphs
    P = glyphs(text, high); w = P[..., 0].max() - P[..., 0].min(); P = P * (min(1, wide / w) if wide else 1)
    for t in P:
        q = [((x - c[0], y + c[1], z) if not turn else (z, y + c[1], x + c[0] * turn)) for c in t]; n = (0, 0, -1) if not turn else (-turn, 0, 0); a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); q = q if np.dot(a, n) > 0 else q[::-1]; m.add(q, [n] * 3, rgb(col), [0, 1, 2])


def belvedere(far):
    """The Belvédère: five floors, cream, red shutters, a slate mansard; its name under the eaves on the long side over the valley (−z) and on the end that meets the rider (−x)"""
    m = M(11); W, D = 21.5, 10.6; top = block(m, W, D, 4, 3.05, '#f1e7d2', '#b8261f', far, 8, 3, foot=7.); mansard(m, W, D, top, 3.9, far, 6, 2, '#f1e7d2')
    m.box(0, top - 1.62, -D / 2 - .10, 13.4, 1.28, .16, '#a8231d'); letters(m, 'HÔTEL BELVÉDÈRE', 0, top - 1.40, -D / 2 - .20, .86, '#fbf6e6', 12.4)
    m.box(-W / 2 - .10, top - 1.62, 0, .16, 1.28, 8.0, '#a8231d'); letters(m, 'BELVÉDÈRE', 0, top - 1.40, -W / 2 - .20, .86, '#fbf6e6', 7.3, 1)
    for j in range(9):      # its foot against the slope: courses of grey granite, cellar arches
        m.box(0, -.15 - .72 * (j + 1), 0, W + .5 + .03 * j, .70, D + .5 + .03 * j, hue('#f1e7d2', STONE, .45))
    for x in (-8.2, -4.1, 0, 4.1, 8.2): m.box(x, -2.6, -D / 2 - .30, 2.3, 1.75, .10, '#e6dfcf'); m.box(x, -2.45, -D / 2 - .37, 1.9, 1.45, .06, '#ffcf86', glow=.55); [m.box(x + u, -2.45, -D / 2 - .42, .07, 1.45, .05, '#4a2a1c') for u in (-.93, -.32, .32, .93)]; m.box(x, -1.75, -D / 2 - .42, 1.9, .07, .05, '#4a2a1c')
    for z in (-2.6, 2.6):
        m.box(-W / 2 - .30, -3.4, z, .10, 2.85, 2.2, '#e6dfcf'); m.box(-W / 2 - .37, -3.4, z, .06, 2.6, 1.8, '#7a4a2e'); [m.box(-W / 2 - .42, -3.4, z + u, .05, 2.6, .05, '#4a2a1c') for u in (-.88, -.44, 0, .44, .88)]; [m.box(-W / 2 - .43, h, z + u, .05, .55, .5, '#ffcf86', glow=.55) for u in (-.45, .45) for h in (-1.6,)]
    for k in range(3):      # balconies on the end wall and in the middle of the front
        y = 3.7 + 3.05 * k; m.box(-W / 2 - .62, y - .02, 0, 1.2, .16, 3.4, STONE); m.box(0, y - .02, -D / 2 - .62, 5.0, .16, 1.2, STONE)
        if far < 2: m.box(-W / 2 - 1.18, y + .95, 0, .07, .07, 3.4, '#22262a'); m.box(0, y + .95, -D / 2 - 1.18, 5.0, .07, .07, '#22262a'); [m.box(-W / 2 - 1.18, y + .1, z, .05, .9, .05, '#22262a') for z in np.linspace(-1.65, 1.65, 9 if far == 0 else 4)]; [m.box(x, y + .1, -D / 2 - 1.18, .05, .9, .05, '#22262a') for x in np.linspace(-2.45, 2.45, 12 if far == 0 else 5)]
    if far < 2:      # its door, awnings over the ground floor
        m.box(0, .2, -D / 2 - .06, 1.7, 2.7, .1, '#5b2a1c')
        for x in (-8.1, -5.4, 5.4, 8.1): a = [(x - 1.1, 3.2, -D / 2 - .06), (x + 1.1, 3.2, -D / 2 - .06), (x + 1.1, 2.62, -D / 2 - 1.35), (x - 1.1, 2.62, -D / 2 - 1.35)]; m.quad(*a, '#b8261f', both=True)
    m.rod((W / 2 - 2.2, top + 4.6, 0), (W / 2 - 2.2, top + 9.2, 0), .07, .04, 5, '#d8d4c8'); m.quad((W / 2 - 2.2, top + 8.9, 0), (W / 2 - 4.6, top + 8.8, .1), (W / 2 - 4.6, top + 6.9, .1), (W / 2 - 2.2, top + 7.0, 0), '#d2222a', both=True)
    for w, h in ((1.35, .42), (.42, 1.35)): m.box(W / 2 - 3.4, top + 7.93 - h / 2, .06, w, h, .16, '#f8f6f0')
    m.V = [np.array((v[0], v[1] + 7., v[2])) for v in m.V]      # (its foot at 0: what lies under a model's own zero the game stains with damp)
    return m


def glacierhotel(far):
    """The Hôtel Glacier du Rhône at Gletsch: a long pale block, a raised middle, two wings under slate, a glazed veranda along its front"""
    m = M(12); W, D, wall, shut = 46., 13., '#e7dcc6', '#53705f'; top = block(m, W, D, 3, 3.15, wall, shut, far, 15, 4); mansard(m, W, D, top, 3.7, far, 11, 3, wall)
    q = M(13); T2 = block(q, 14.5, D + 1.8, 4, 3.15, hue(wall, WHITE, .25), shut, far, 5, 4); mansard(q, 14.5, D + 1.8, T2, 3.7, far, 4, 3, wall); k = len(m.V); m.V += q.V; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [k + i for i in q.I]
    m.box(0, T2 - 1.72, -D / 2 - .99, 12.6, 1.34, .16, '#3f5a4c'); letters(m, 'HÔTEL GLACIER DU RHÔNE', 0, T2 - 1.46, -D / 2 - 1.09, .82, '#fbf6e6', 11.8)
    m.box(0, -.4, -D / 2 - 3.6, W * .8, .7, 5.0, STONE); m.box(0, 3.5, -D / 2 - 2.7, W * .74, .22, 4.0, WHITE)      # the veranda
    n = 26 if far == 0 else 13 if far == 1 else 0
    m.quad((W * .365, .3, -D / 2 - 4.5), (-W * .365, .3, -D / 2 - 4.5), (-W * .365, 3.5, -D / 2 - 4.5), (W * .365, 3.5, -D / 2 - 4.5), '#6f8a92', 0, .7, both=True); [m.box(W * .73 * (i / n - .5), .3, -D / 2 - 4.52, .12, 3.2, .1, WHITE) for i in range(n + 1) if n]; n and m.box(0, 2.6, -D / 2 - 4.53, W * .73, .1, .08, WHITE)
    for s in (-1, 1): m.quad((s * W * .365, .3, -D / 2 - 4.5), (s * W * .365, .3, -D / 2), (s * W * .365, 3.5, -D / 2), (s * W * .365, 3.5, -D / 2 - 4.5), '#6f8a92', both=True)
    for s in (-1, 1): [m.box(s * 1.6, 0, -D / 2 - 5.9 - .3 * j, .5, .6 - .15 * j, .4, STONE) for j in range(3)]
    m.box(0, -.4, -D / 2 - 6.6, 4.2, .5, 1.2, STONE); return m


def station(far):
    """Gletsch's station: rough grey stone, a deep roof over the platform side (−z), a clock, its name"""
    m = M(14); W, D = 15., 7.; m.box(0, -2, 0, W + .3, 2.2, D + .3, STONED); m.box(0, .2, 0, W, 3.4, D, STONE); m.box(0, 3.6, 0, W, 2.5, D, '#8a5a38')
    for f in (-1, 1): [window(m, x, .8, f * D / 2, 1.1, 1.8, far, f, 0, WHITE, '#a8231d') for x in (-5.6, -2.9, 2.9, 5.6)]; [window(m, x, 4.1, f * D / 2, .9, 1.3, far, f, 0, WHITE, '#a8231d') for x in (-5.4, -1.8, 1.8, 5.4)]
    for f in (-1, 1): [window(m, f * W / 2, y, z, 1., 1.5, far, f, 1, WHITE, '#a8231d') for y in (.9, 4.1) for z in (-1.9, 1.9)]
    m.box(0, .2, -D / 2 - .05, 1.5, 2.6, .1, '#4d2f1e')
    for s in (-1, 1): m.quad((s * (W / 2 + 1), 5.75, -D / 2 - 2.9), (-s * (W / 2 + 1), 5.75, -D / 2 - 2.9), (-s * (W / 2 + 1), 8.7, 0), (s * (W / 2 + 1), 8.7, 0), SLATE, both=False) if s > 0 else m.quad((-(W / 2 + 1), 5.95, D / 2 + 1.1), (W / 2 + 1, 5.95, D / 2 + 1.1), (W / 2 + 1, 8.7, 0), (-(W / 2 + 1), 8.7, 0), SLATEL)
    m.quad((-(W / 2 + 1), 5.70, -D / 2 - 2.9), (W / 2 + 1, 5.70, -D / 2 - 2.9), (W / 2 + 1, 5.70, D / 2 + 1.1), (-(W / 2 + 1), 5.70, D / 2 + 1.1), '#6d4a30', both=True)
    for f in (-1, 1): m.quad((f * W / 2, 5.9, -D / 2), (f * W / 2, 5.9, D / 2), (f * W / 2, 8.4, 0), (f * W / 2, 8.4, 0), '#8a5a38', both=True)
    [m.rod((x, .2, -D / 2 - 2.5), (x, 5.7, -D / 2 - 2.5), .1, .1, 6, '#6d4a30') for x in (-7, -3.5, 3.5, 7)]; m.box(0, 3.75, -D / 2 - .12, 5.4, .95, .12, '#20407a'); letters(m, 'GLETSCH', 0, 3.95, -D / 2 - .2, .56, '#ffffff', 4.8); m.box(3.4, 7.9, 1.2, .9, 2.2, .9, STONED)
    m.box(0, -.6, -D / 2 - 3.2, W + 14, .75, 4.4, '#b0aa9e'); return m


def chapel(far):
    """The chapel in Gletsch's meadow: grey granite, a steep slate roof, a bell in an open gable; door on −z"""
    m = M(15); W, D, h = 6.6, 11.5, 4.6; m.box(0, -2, 0, W + .4, 2.3, D + .4, STONED); m.box(0, .3, 0, W, h, D, STONE); y = h + .3; t = y + 5.0
    for f in (-1, 1): m.quad((f * W / 2, y, f * D / 2), (-f * W / 2, y, f * D / 2), (0, t, f * D / 2), (0, t, f * D / 2), STONE, both=True)
    for s in (-1, 1): m.quad((s * (W / 2 + .5), y - .5, s * (D / 2 + .5)), (s * (W / 2 + .5), y - .5, -s * (D / 2 + .5)), (0, t + .15, -s * (D / 2 + .5)), (0, t + .15, s * (D / 2 + .5)), SLATE, both=True)
    m.box(0, t - .4, -D / 2 - .1, 1.6, 2.9, .9, STONE); m.box(0, t + .7, -D / 2 - .1, .8, 1.2, .95, '#2c2a28'); m.lathe(0, t + .75, -D / 2 - .1, [(.32, 0), (.22, .35), (.05, .6)], 8, '#b08a3a'); m.box(0, t + 2.5, -D / 2 - .1, 1.9, .16, 1.2, SLATED); m.box(0, t + 2.6, -D / 2 - .1, .1, 1.1, .1, '#2c2a28'); m.box(0, t + 3.2, -D / 2 - .1, .6, .1, .1, '#2c2a28')
    m.box(0, .3, -D / 2 - .06, 1.5, 2.5, .1, '#5b2a1c'); m.lathe(0, y + 1.4, -D / 2 - .05, [(.01, 0), (.62, 0), (.62, .06)], 12, GLASS, axis=(0, 0, -1))
    for s in (-1, 1): [window(m, s * W / 2, 1.5, z, .7, 2.1, far, s, 1) for z in (-3.6, 0, 3.6)]
    return m


def halt(far):
    """Muttbach: a plank platform beside the rails, a small shelter of larch boards, lamps, its name"""
    m = M(16); L, LD = '#8f6440', '#5f4029'; m.box(0, -1.2, 0, 30, 1.85, 3.6, '#a9a398'); m.box(0, .65, 0, 30.2, .1, 3.8, '#8d8779')
    m.box(-4, .7, 1.0, 7.2, 2.6, .14, L); [m.box(-4 + s * 3.55, .7, .1, .14, 2.6, 1.8, L) for s in (-1, 1)]; m.quad((0.2, 3.1, -1.7), (-8.2, 3.1, -1.7), (-8.2, 3.9, 1.5), (0.2, 3.9, 1.5), SLATE, both=True); m.box(-4, 1.15, .7, 5.6, .09, .5, LD); [m.box(-4 + x, .7, .7, .1, .45, .4, LD) for x in (-2.4, 0, 2.4)]
    m.box(-4, 2.3, .86, 4.6, .72, .08, '#20407a'); letters(m, 'MUTTBACH', -4, 2.46, .80, .42, '#ffffff', 3.9)
    for x in (4, 12, -13): m.rod((x, .7, 1.2), (x, 4.0, 1.2), .06, .05, 6, '#2a2e31'); m.lathe(x, 3.9, 1.2, [(.10, 0), (.20, .1), (.16, .42), (.02, .5)], 7, '#ffdca0', glow=.6)
    [m.box(x, .7, .5, .9, .75, .6, '#6a4326') for x in (6.6, 7.7)]; return m


def portal(far):
    """the mouth of a short tunnel on the steam line: a ring of cut granite, dark behind it; the line runs out along −z"""
    m = M(17); n = 12 if far == 0 else 7; a = [math.pi * k / n for k in range(n + 1)]; P = lambda r, z, h=2.7: [(math.cos(t) * r, h + math.sin(t) * r, z) for t in a]; q0, q1 = P(2.35, 0), P(3.15, 0)
    for k in range(n): m.quad(q0[k], q0[k + 1], q1[k + 1], q1[k], hue(STONE, STONED, .2 + .5 * (k % 2)), both=True); b0, b1 = P(2.35, 5), P(2.35, 5); m.quad(q0[k], q0[k + 1], b0[k + 1], b0[k], '#3a3835', both=True)
    m.quad((2.4, -.5, 4.9), (-2.4, -.5, 4.9), (-2.4, 5.2, 4.9), (2.4, 5.2, 4.9), '#0f0f10', both=True)
    for s in (-1, 1): m.box(s * 2.78, -2, .1, .86, 4.72, .7, STONE); m.box(s * 5.0, -3, .5, 4.0, 8.6, 1.0, hue(STONE, STONED, .35)); m.quad((s * 2.35, -.5, 0), (s * 2.35, 2.7, 0), (s * 2.35, 2.7, 5), (s * 2.35, -.5, 5), '#3a3835', both=True)
    m.box(0, 5.55, .5, 14.2, .9, 1.1, STONE); m.box(0, 6.45, .5, 14.6, .28, 1.4, '#b9b3a6'); m.box(0, 5.2, .02, .8, 1.1, .3, '#b9b3a6'); return m
