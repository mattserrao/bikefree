#!/usr/bin/env python3
"""[pittsburgh showcase, 22 Dec 2026] What only Uptown and the South Side have: the hills' small lit houses, churches, gable ends with murals (drawn here, nobody's), stone walls, neon, the Hot Metal Bridge's furnace light.
Same format as tools/pittsburgh_kit.py (its helpers, two levels each); every window here is a face of its own, whole, with a frame.
  python3 tools/pghoakland/southside_kit.py      → models/pittsburgh/southside.json"""
import base64, gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pittsburgh_kit import M, P, SNOW, IRON, GOLD, rgb, two
STRINGS, GLOW, SEEN, FOOT, A = {}, {}, {}, {}, {}
WARM = ['#ffc67a', '#ffb765', '#ffd596', '#ffcf8a']
one = lambda x, y, z, size: {'pts': [[x, y, z], [x, y + .05, z]], 'every': 1, 'size': size}      # (a single lamp)


def poly(m, pts, col, glow=0, n=None):      # a flat convex shape, its corners in order, seen from n's side
    p = np.array(pts, float); q = np.cross(p[1] - p[0], p[2] - p[0]); q /= np.linalg.norm(q) + 1e-9; n = q if n is None else np.array(n, float); idx = [k for i in range(1, len(p) - 1) for k in ((0, i, i + 1) if q @ n > 0 else (0, i + 1, i))]; m.add(p, [n] * len(p), rgb(col), idx, glow)
FACE = {'f': (lambda a, b, o: (a, b, -o), (0, 0, -1)), 'b': (lambda a, b, o: (a, b, o), (0, 0, 1)), 'l': (lambda a, b, o: (-o, b, a), (-1, 0, 0)), 'r': (lambda a, b, o: (o, b, a), (1, 0, 0))}
def pane(m, face, u, y, w, h, off, col, glow=.8, arch=0, frame=None, sill=True):      # a window on a block's face (f −z, b +z, l −x, r +x): u along it, off how far out
    T, n = FACE[face]; box = lambda a, b, c, d: ((u + a, b), (u + c, b), (u + c, d), (u + a, d))
    def shape(g): W = w / 2 + g; return [(u - W, y - g), (u + W, y - g), (u + W, y + h + g)] + ([(u + np.cos(t) * W, y + h + g + np.sin(t) * W * arch) for t in np.linspace(.5, 2.64, 4)] if arch else []) + [(u - W, y + h + g)]
    if frame: poly(m, [T(*q, off + .02) for q in shape(.13)], frame, 0, n)
    poly(m, [T(*q, off + .045) for q in shape(0)], col, glow, n)
    if frame: poly(m, [T(*q, off + .06) for q in box(-w / 2, y + h * .5 - .035, w / 2, y + h * .5 + .035)], frame, 0, n)
    if frame and sill: poly(m, [T(*q, off + .16) for q in box(-w / 2 - .18, y - .2, w / 2 + .18, y - .06)], SNOW, 0, n)
def gable(m, w, d, y, h, wall, over=.35, z0=0):      # a pitched roof under snow, its gable ends front and back
    W, D = w / 2 + over, d / 2 + over
    for q in (-1, 1): r = [(q * W, y - over * h / (w / 2), z0 - D), (q * W, y - over * h / (w / 2), z0 + D), (0, y + h, z0 + D), (0, y + h, z0 - D)]; n = np.array([q * h, w / 2, 0]) / np.hypot(h, w / 2); poly(m, r, SNOW, 0, n); poly(m, r, '#4a4a52', 0, -n); poly(m, [(-w / 2, y, z0 + q * d / 2), (w / 2, y, z0 + q * d / 2), (0, y + h, z0 + q * d / 2)], wall, 0, (0, 0, q))


# ---------------------------------------------------------------------------------------------------------------- the hills
HILL = [(W, D, H, rise) for W, D, H, rise in ((6.6, 9.6, 6.8, 3), (6.6, 9.6, 5.6, 3), (6.6, 9.6, 6.8, 3), (6.6, 9.6, 5.6, 3), (6.6, 9.6, 6.8, 3), (11.5, 9, 7.4, 3.4))]
def hill(wall, k):      # a house on the Slopes, seen from far: a foot that goes down the hill, a snowy roof, its windows lit
    def f(far):
        m = M(200 + k); R = np.random.default_rng(300 + k); W, D, H, rise = HILL[k]; m.box(0, -6, 0, W, 6.1, D, '#6a6672'); m.box(0, 0, 0, W, H, D, wall); gable(m, W, D, H, rise, wall)
        for face, half, n in (('f', D / 2, 3 if k == 5 else 2), ('b', D / 2, 3 if k == 5 else 2), ('l', W / 2, 2), ('r', W / 2, 2)):
            for i in range(n):
                for j in range(2):
                    g = .95 if R.random() < .8 else .55; c = WARM[R.integers(4)]
                    if R.random() > .16: pane(m, face, (i - (n - 1) / 2) * (W if face in 'fb' else D) / (n + .3), 1 + j * 2.7, 1.25, 1.6, half, c, g, frame=None if far else '#e6e2d8', sill=False)
        if not far: m.box(W * .22, H, D * .2, .8, rise + .8, .7, '#7c4a3c', snow=.12); m.box(0, .3, -D / 2 - .8, W * .8, .2, 1.6, '#e6e2d8', snow=.08); m.box(0, 2.7, -D / 2 - .8, W * .84, .16, 1.7, '#e6e2d8', snow=.14)
        return m
    return f
for k, c in enumerate(('#8f4a3c', '#c9c4b8', '#5f7488', '#b08a5a', '#a35a48', '#7c4236')):
    n = f'hill{k}'; W, D, H, rise = HILL[k]; A[n] = two(hill(c, k)); SEEN[n] = 1700; FOOT[n] = 0
    STRINGS[n] = [one(0, 2.3, -D / 2 - .7, .26)] + ([{'pts': [[-W / 2 - .3, H - .2, q * (D / 2 + .4)], [0, H + rise, q * (D / 2 + .4)], [W / 2 + .3, H - .2, q * (D / 2 + .4)]], 'every': 1.3, 'size': .16} for q in (-1, 1)] if k in (1, 4) else [])
def hilllamp(far): m = M(210); m.rod((0, 0, 0), (0, 6, 0), .08, .06, 4, IRON); m.ball(0, 6.1, 0, .3, '#fff0d0', 5, 1); return m
A['hilllamp'] = two(hilllamp); SEEN['hilllamp'] = 600; FOOT['hilllamp'] = 0; STRINGS['hilllamp'] = [one(0, 6.1, 0, .42)]
def tracklamp(far): m = M(212); m.rod((0, -5, 0), (0, 4.4, 0), .07, .05, 4, IRON); m.ball(0, 4.5, 0, .24, '#ffe2a8', 5, 1); return m
A['tracklamp'] = two(tracklamp); SEEN['tracklamp'] = 1200; FOOT['tracklamp'] = 0; STRINGS['tracklamp'] = [one(0, 4.5, 0, .5)]      # (an incline's track, seen from across the river)
def sidelamp(far):      # a side street's plain lamp: an arm, a warm head
    m = M(211); m.lathe(0, 0, 0, [(.16, 0), (.1, .3), (.07, 6), (.05, 6.4)], 6 if not far else 4, IRON); m.rod((0, 6.2, 0), (0, 6.75, -1.3), .045, .04, 4, IRON); m.box(0, 6.62, -1.5, .3, .12, .7, IRON, snow=.05); m.box(0, 6.56, -1.5, .24, .06, .6, '#fff0cf', glow=1); return m
A['sidelamp'] = two(sidelamp); SEEN['sidelamp'] = 380; FOOT['sidelamp'] = .3; GLOW['sidelamp'] = [15, '#ffcf94', .95]; STRINGS['sidelamp'] = [one(0, 6.45, -1.5, .3)]


# ---------------------------------------------------------------------------------------------------------------- the streets
GLASS = ['#ffb04a', '#ff7a3c', '#7fb2ff', '#ffd27a', '#e0566a', '#6fd0a8']
def lancet(m, face, u, y, w, h, off, k, stone):      # a church window: stone round it, glass in bands of colour
    pane(m, face, u, y, w, h, off, '#ffb860', .62, 1.5, stone, False); T, n = FACE[face]
    for i in range(4): a, b = y + h * (.06 + .24 * i), y + h * (.24 + .24 * i); [poly(m, [T(*c, off + .07) for c in ((u + q * w * .06, a), (u + q * w * .42, a), (u + q * w * .42, b), (u + q * w * .06, b))], GLASS[(i * 2 + k + (q > 0)) % 6], .8, n) for q in (-1, 1)]
def church(kind):      # 0 brick, a tower and a spire at its corner; 1 cream stone, twin towers; 2 pale brick, three gilded onion domes
    wall, stone = [('#8a4836', '#d8ccb4'), ('#c9bca2', '#e8e0cc'), ('#c2a67e', '#efe6d0')][kind]
    def f(far):
        m = M(230 + kind); W, D, H = 13, 25, 9.5; s = 12 if not far else 7; m.box(0, -4, D / 2, W, H + 4, D, wall); gable(m, W, D, H, 7.2, wall, .5, D / 2); m.box(0, -4, D / 2, W + .4, 4.9, D + .4, stone)
        for i in range(5): z = 4 + i * 4.3; [lancet(m, fc, z, 2.6, 1.5, 3.9, W / 2, i, stone) for fc in 'lr']; [m.box(q * (W / 2 + .3), -4, z + 2.15, .7, 11.4, .7, stone, snow=.1) for q in (-1, 1)]
        def tower(x, z, w, h):
            m.box(x, -4, z, w, h + 4, w, wall); [m.box(x, y, z, w + .35, .35, w + .35, stone, snow=.06) for y in (H - .6, h - .2)]
            for face, u, off in (('f', x, w / 2 - z), ('l', z, w / 2 - x), ('r', z, w / 2 + x)): lancet(m, face, u, h - 5.2, w * .34, 2.6, off, 1, stone)
        def cross(x, y, z, k=1): m.box(x, y, z, .14 * k, 1.7 * k, .14 * k, GOLD, glow=.25); m.box(x, y + 1.0 * k, z, .95 * k, .14 * k, .14 * k, GOLD, glow=.25)
        def onion(x, z, h, r): m.lathe(x, h, z, [(r * .72, 0), (r * .72, r * 1.3)], s, stone); [m.ball(x + np.cos(a) * r * .72, h + r * .7, z + np.sin(a) * r * .72, r * .17, '#ffcf80', 5, .95) for a in np.linspace(.4, 6.68, 7)[:6]]; m.lathe(x, h + r * 1.3, z, [(r * .8, 0), (r * 1.1, r * .45), (r * 1.02, r * .95), (r * .6, r * 1.55), (r * .2, r * 2.1), (.03, r * 2.6)], s, '#e0a83a', .16, .75); cross(x, h + r * 3.8, z, r / 1.7)
        if kind == 0: x = -W / 2 - .4; tower(x, 1.6, 5, 17.5); m.lathe(x, 17.5, 1.6, [(3.6, 0, '#7f9a90'), (.5, 11.2, '#a9bcb6'), (.02, 13)], 8, '#7f9a90'); cross(x, 30.3, 1.6)
        elif kind == 1:
            for q in (-1, 1): x = q * (W / 2 + .2); tower(x, 1.8, 4.6, 19); m.lathe(x, 19, 1.8, [(2.9, 0), (2.5, 1.2), (.9, 2.6, SNOW), (.7, 3.8, stone), (.04, 5.6)], 8, '#7f9a90'); cross(x, 24.4, 1.8)
        else: [(tower(q * (W / 2 - .2), 1.8, 4.4, 14), onion(q * (W / 2 - .2), 1.8, 14, 1.75)) for q in (-1, 1)]; m.lathe(0, H + 3, 13, [(3.6, 0), (3.6, 5)], s, stone); onion(0, 13, H + 7.6, 2.7)
        for q in (-1, 0, 1): pane(m, 'f', q * 2.9, .5, 1.5 if q else 1.9, 2.5, .02, '#6a3f26' if q else '#ffcf8a', 0 if q else .85, 1.1, stone, False)      # (three doors, the middle one open on the lit nave)
        m.ring(0, 8.6, -.12, 1.75, .2, 20 if not far else 10, stone, sides=4)
        for i in range(12): a, b = i * .5236, (i + 1) * .5236; poly(m, [(0, 8.6, -.09), (np.cos(a) * 1.65, 8.6 + np.sin(a) * 1.65, -.09), (np.cos(b) * 1.65, 8.6 + np.sin(b) * 1.65, -.09)], GLASS[i % 6], .85, (0, 0, -1))
        for i in range(4): m.box(0, -.6, -.5 - i * .5, 9.5, .95 - i * .2, .52, '#b3ada2', snow=.05)
        return m
    return f
TOPS = [[(-6.9, 32.2, 1.6)], [(-6.7, 26.3, 1.8), (6.7, 26.3, 1.8)], [(0, 30.4, 13), (-6.3, 22.4, 1.8), (6.3, 22.4, 1.8)]]
for k in range(3): n = f'church{k}'; A[n] = two(church(k)); SEEN[n] = 1500; FOOT[n] = 0; GLOW[n] = [26, '#ffc98a', .9]; STRINGS[n] = [{'pts': [[-7, 9.2, -.6], [0, 16.7, -.6], [7, 9.2, -.6]], 'every': .42, 'size': .1}, *[one(*q, .5) for q in TOPS[k]]]

BRICKS = ['#8a4a3a', '#7a4034', '#9c6048']
def mural(kind):      # the last house of a row, three floors, its blank gable end painted from the pavement to the cornice and lit from above
    def f(far):
        m = M(250 + kind); W, D, H = 7.6, 13, 10.8; m.box(0, -4, D / 2, W, H + 4, D, BRICKS[kind], snow=.16); m.box(0, H - .7, D / 2 - .2, W + .7, .8, D + .5, '#d2c4a6', snow=.16); m.box(0, H - 1.2, D / 2, W + .3, .3, D + .2, '#b9a888')
        for j in range(3):
            for i in range(3):
                if j or i: pane(m, 'f', (i - 1) * 2.35, 1.1 + j * 3.15, 1.15, 1.85, 0, WARM[(i + j * 2 + kind) % 4], .8 if (i * 5 + j * 3 + kind) % 7 else .3, .5, '#e8e2d2')
        pane(m, 'f', -2.35, .55, 1.2, 2.3, 0, '#7a1f2b', 0, 0, '#e8e2d2', False); pane(m, 'f', -2.35, 3.0, 1.2, .4, 0, '#ffcf8a', .8); [m.box(-2.35, -.5, -.3 - i * .32, 1.7, .95 - i * .2, .34, '#b3ada2', snow=.04) for i in range(3)]
        for side in (-1, 1):
            n = (side, 0, 0); L = [0]; T = lambda u, y: (side * (W / 2 + .03 + L[0] * .012), y, D / 2 - side * u)      # (u −6…6 across the wall, left to right as one looks at it)
            def S(pts, c, g=.17): L[0] += 1; poly(m, [T(*q) for q in pts], c, g, n)
            disc = lambda u, y, r, c, g=.17, k=18: S([(u + np.cos(a) * r, y + np.sin(a) * r) for a in np.linspace(0, 6.283, k + 1)[:-1]], c, g); band = lambda y, c: S([(-6, .5), (6, .5), (6, y), (-6, y)], c)
            if kind == 0:      # a sun going down behind the hills, three rivers meeting
                band(9.3, '#1d3f66'); band(6.6, '#c2503a'); [disc(0, 5.2, r, c) for r, c in ((3.6, '#e0763c'), (2.9, '#f0a040'), (2.1, '#f8cf6a'))]
                S([(-6, .5), (-1.4, .5), (-1.4, 4.6), (-3.6, 6.2), (-6, 4.4)], '#27506a'); S([(1.2, .5), (6, .5), (6, 4.6), (3.8, 6.7), (1.2, 4.4)], '#1f4560'); band(3.7, '#173450')
                S([(-6, 2.5), (0, 1.5), (.6, 2.1), (-6, 3.4)], '#5fa8c4'); S([(6, 2.6), (0, 1.5), (-.6, 2.1), (6, 3.5)], '#86c6d4'); S([(-1.1, .5), (1.3, .5), (.6, 2.1), (-.6, 2.1)], '#d8ecec')
            elif kind == 1:      # hot metal: a ladle tipped, the pour, sparks
                band(9.3, '#1c1f2c'); band(2.2, '#7a2a1c'); band(1.4, '#e0622a'); S([(-4.6, 8.4), (-3.6, 5.2), (-.6, 4.6), (.2, 7.2)], '#59657a'); S([(-4.6, 8.4), (-4.4, 7.8), (.05, 6.7), (.2, 7.2)], '#aab6c6')
                S([(0, 7.1), (1.0, 5.3), (1.5, 5.4), (.9, 6.9)], '#ffb03a', .5); S([(1.0, 5.4), (1.1, 1.4), (1.8, 1.4), (1.55, 5.4)], '#ff8a2a', .5); S([(1.2, 5.3), (1.3, 1.4), (1.55, 1.4), (1.4, 5.3)], '#fff0a0', .7)
                for i in range(22 if not far else 9): a = .25 + (i * 2.39996) % 2.7; r = 1.1 + (i * .37) % 3.3; u, y = 1.45 + np.cos(a) * r, 1.6 + np.sin(a) * r; S([(u - .12, y), (u, y - .12), (u + .12, y), (u, y + .2)], ['#ffd86a', '#ff9a3a', '#fff2c0'][i % 3], .6)
            else:      # a red bird on a snowy branch, great flowers under it
                band(9.3, '#2a5a5c'); disc(2.9, 7.1, 1.5, '#f2e2b8')
                for u, y, r, c in ((-3.9, 2.4, 1.6, '#e0a83a'), (-.6, 1.9, 1.3, '#d85a6a'), (3.3, 2.3, 1.7, '#f0e6d0')): [disc(u + np.cos(a) * r * .62, y + np.sin(a) * r * .62, r * .46, c, k=10) for a in np.linspace(0, 6.283, 8)[:-1]]; disc(u, y, r * .42, '#5a2f2a', k=10)
                S([(-6, 4.7), (6, 5.6), (6, 5.95), (-6, 5.1)], '#4a3428'); S([(-6, 5.1), (6, 5.95), (6, 6.12), (-6, 5.28)], '#eef3fb')
                S([(-3.7, 5.4), (-1.3, 5.6), (-.1, 7.2), (-1.3, 8.0), (-2.6, 7.2)], '#c22a30'); disc(-.6, 7.7, .85, '#d83a38', k=14); S([(-1.1, 8.2), (-.1, 8.3), (-1.0, 9.1)], '#d83a38'); S([(-3.3, 5.9), (-1.6, 6.0), (-1.2, 7.3), (-2.4, 7.0)], '#8f1c26'); S([(-3.6, 5.7), (-2.9, 5.6), (-4.9, 3.6), (-5.3, 3.8)], '#a3222a'); S([(.15, 7.9), (.15, 7.4), (.85, 7.55)], '#f0a83a'); disc(-.35, 7.85, .13, '#14161c', k=8)
            for u in (-3.8, 0, 3.8): x, y, z = T(u, 9.75); m.rod((x, y, z), (x + side * .8, y + .15, z), .03, .03, 4, IRON); m.box(x + side * .85, y - .05, z, .3, .16, .4, IRON); m.box(x + side * .85, y - .1, z, .24, .05, .34, '#fff0cf', glow=1)
        return m
    return f
for k in range(3): n = f'mural{k}'; A[n] = two(mural(k)); SEEN[n] = 520; FOOT[n] = 0; GLOW[n] = [11, '#ffdcae', .8]; STRINGS[n] = [{'pts': [[-4.1, 10.2, -.5], [4.1, 10.2, -.5]], 'every': .36, 'size': .085}]

def stonewall(far):      # a retaining wall of cut stone, snow along its top; 4 m of it
    m = M(260); m.box(0, -2, 0, 4.04, 3.6, .55, '#77747a')
    for j in range(4 if not far else 0):
        for i in range(5): m.box(-1.6 + .8 * i + (.12 if j % 2 else -.12) * (0 < i < 4), j * .4 + .02, -.26, .73, .35, .12, ['#8b8790', '#7d7982', '#99949a', '#85807f'][m.R.integers(4)])
    m.box(0, 1.6, 0, 4.06, .14, .75, '#9a969c'); m.box(0, 1.74, 0, 4.06, .16, .7, SNOW); return m.shade(1.6, .7)
A['stonewall'] = two(stonewall); SEEN['stonewall'] = 240; FOOT['stonewall'] = 0
def ironrail(far):      # where the ground falls away: a low stone kerb, iron pickets, a swag of green with lights; 4 m of it
    m = M(261); c = 7 if not far else 4; m.box(0, -1.5, 0, 4.04, 1.85, .4, '#8f8b90'); m.box(0, .35, 0, 4.04, .08, .42, SNOW)
    for x in (-1.98, 0): m.box(x, .4, 0, .12, .95, .12, IRON); m.ball(x, 1.42, 0, .1, IRON, 6)
    for y in (.55, 1.22): m.box(0, y, 0, 4.04, .05, .05, IRON)
    for i in range(14 if not far else 0): m.box(-1.8 + i * .28, .55, 0, .03, .7, .03, IRON)
    for q in (0, 1):
        for i in range(c): t = (i + .5) / c; m.ball(-1.98 + q * 1.98 + t * 1.98, 1.22 - 1.2 * t * (1 - t), -.06, .1, '#2c5236', 5 if not far else 4)
    return m
A['ironrail'] = two(ironrail); SEEN['ironrail'] = 260; FOOT['ironrail'] = 0; STRINGS['ironrail'] = [{'pts': [[-1.98 + q * 1.98, 1.24, -.14], [q * 1.98, 1.24, -.14]], 'every': .24, 'size': .07, 'sag': .3} for q in (0, 1)]

# neon: letters of one line's thickness, on a grid 2 wide and 4 high
O_ = [(.6, 0), (0, .7), (0, 3.3), (.6, 4), (1.4, 4), (2, 3.3), (2, .7), (1.4, 0), (.6, 0)]
FONT = {'A': [[(0, 0), (0, 3), (1, 4), (2, 3), (2, 0)], [(0, 1.7), (2, 1.7)]], 'B': [[(0, 0), (0, 4), (1.5, 4), (2, 3.4), (1.5, 2.1), (0, 2.1)], [(1.5, 2.1), (2, 1.3), (1.5, 0), (0, 0)]], 'D': [[(0, 0), (0, 4), (1.2, 4), (2, 3), (2, 1), (1.2, 0), (0, 0)]], 'E': [[(2, 4), (0, 4), (0, 0), (2, 0)], [(0, 2.1), (1.5, 2.1)]], 'G': [[(2, 3.4), (1.4, 4), (.6, 4), (0, 3.3), (0, .7), (.6, 0), (1.4, 0), (2, .7), (2, 1.8), (1.1, 1.8)]], 'H': [[(0, 0), (0, 4)], [(2, 0), (2, 4)], [(0, 2.1), (2, 2.1)]], 'I': [[(1, 0), (1, 4)]], 'K': [[(0, 0), (0, 4)], [(2, 4), (0, 2), (2, 0)]], 'L': [[(0, 4), (0, 0), (2, 0)]], 'N': [[(0, 0), (0, 4), (2, 0), (2, 4)]], 'O': [O_], 'P': [[(0, 0), (0, 4), (1.4, 4), (2, 3.3), (2, 2.5), (1.4, 1.8), (0, 1.8)]],
        'Q': [O_, [(1.2, 1), (2.1, -.2)]], 'R': [[(0, 0), (0, 4), (1.4, 4), (2, 3.3), (2, 2.6), (1.4, 2), (0, 2)], [(1.1, 2), (2, 0)]], 'S': [[(2, 3.4), (1.4, 4), (.6, 4), (0, 3.4), (0, 2.7), (2, 1.4), (2, .6), (1.4, 0), (.6, 0), (0, .6)]], 'T': [[(0, 4), (2, 4)], [(1, 4), (1, 0)]], 'U': [[(0, 4), (0, .7), (.6, 0), (1.4, 0), (2, .7), (2, 4)]], 'V': [[(0, 4), (1, 0), (2, 4)]], 'W': [[(0, 4), (.5, 0), (1, 2.4), (1.5, 0), (2, 4)]], 'Y': [[(0, 4), (1, 2.1), (2, 4)], [(1, 2.1), (1, 0)]], 'Z': [[(0, 4), (2, 4), (0, 0), (2, 0)]], ' ': []}
def neon(m, text, x, y, z, k, col, far, down=False, ax=(1, 0), r=.034):      # down: one letter under another; ax: the way the words run (x, z)
    n, s = len(text), 3 if far else 4
    for i, ch in enumerate(text):
        u0, v0 = (-k, (n - 1 - i) * 5.4 * k) if down else ((i - (n - 1) / 2) * 3 * k - k, 0)
        for line in FONT[ch]:
            for a, b in zip(line, line[1:]): p, q = [(x + (u0 + c[0] * k) * ax[0], y + v0 + c[1] * k, z + (u0 + c[0] * k) * ax[1]) for c in (a, b)]; m.rod(p, q, r, r, s, col); m.K[-2 * s:] = [(255, 0, 0, 0)] * (2 * s)
SIGNS = [('PIEROGI', '#ff5a4a', '#ffd23a'), ('VINYL', '#4ad0ff', '#ff6ad0'), ('TAVERN', '#ffb03a', '#ff4a3a'), ('BOWL', '#ff6ad0', '#5affc0'), ('BAKERY', '#ffd86a', '#ff8a4a'), ('BLUES', '#5a8aff', '#ffe08a'), ('PIZZA', '#ff4a3a', '#6aff8a'), ('BOOKS', '#7affc0', '#ffb84a')]
def blade(text, col, edge):      # a sign standing out over the pavement on its post, both faces lettered in neon
    def f(far):
        m = M(270); H = len(text) * .72 + .5; y0 = 3.5; m.box(0, y0, 0, .22, H, 1.15, '#16181f'); m.box(0, y0 + H, 0, .3, .1, 1.25, SNOW); m.lathe(0, 0, .86, [(.13, 0), (.08, .25), (.06, y0 + H - .3)], 6 if not far else 4, IRON); [m.rod((0, y, .86), (0, y, .5), .035, .035, 4, IRON) for y in (y0 + .3, y0 + H - .4)]
        for q in (-1, 1): neon(m, text, q * .15, y0 + .35, 0, .133, col, far, True, (0, -q)); [m.box(q * .13, y0 + a, 0, .03, .045, 1.05, edge, glow=1) for a in (.08, H - .12)]; [m.box(q * .13, y0 + .08, z, .03, H - .16, .045, edge, glow=1) for z in (-.52, .52)]
        return m
    return f
for k, (t, c, e) in enumerate(SIGNS): n = f'blade{k}'; A[n] = two(blade(t, c, e)); SEEN[n] = 230; FOOT[n] = .2; GLOW[n] = [7, c, .9]
def gateway(text, col, W):      # a district's name in lights over the road, between two steel posts; read by who rides towards it
    def f(far):
        m = M(280); k = .27
        for q in (-1, 1): m.box(q * W, 0, 0, .9, 1.1, .9, '#7a4a3c', snow=.12); [m.box(q * W + a, 1.1, b, .12, 6.6, .12, IRON) for a in (-.25, .25) for b in (-.25, .25)]; [m.rod((q * W - .25, 1.3 + i * 1.05, .25), (q * W + .25, 2.3 + i * 1.05, .25), .035, .035, 3, IRON) for i in range(6 if not far else 0)]; m.ball(q * W, 8.0, 0, .3, '#fff0d0', 8, 1)
        for y in (6.2, 7.6): m.box(0, y, 0, W * 2, .14, .16, IRON, snow=.04)
        for i in range(int(W * 2 / 1.4) if not far else 0): x = -W + i * 1.4; m.rod((x, 6.2, 0), (min(W, x + 1.4), 7.6, 0), .035, .035, 3, IRON)
        m.box(0, 6.05, .12, len(text) * 3 * k + .8, 1.75, .08, '#14161d'); neon(m, text, 0, 6.4, .24, k, col, far, r=.055); return m
    return f
for n, t, c, W in (('gate-south', 'SOUTH SIDE', '#ffc45a', 9.6), ('gate-station', 'STATION SQUARE', '#ff6a4a', 9.2), ('gate-uptown', 'UPTOWN', '#5ad0ff', 8.4), ('gate-shore', 'NORTH SHORE', '#ffc02a', 8.8)): A[n] = two(gateway(t, c, W)); SEEN[n] = 420; FOOT[n] = 0; GLOW[n] = [13, c, .7]; STRINGS[n] = [{'pts': [[-W, y, .1], [W, y, .1]], 'every': .3, 'size': .1} for y in (7.9, 6.0)]

# ---------------------------------------------------------------------------------------------------------------- hot metal
def furnacelamp(far):      # at the foot of a truss: a steel hood, the light of a ladle in it, and a mast that glows as poured steel does, white-hot at its foot and cooling upwards
    m = M(290); m.box(0, 0, 0, .9, .3, .6, '#23262c'); m.box(0, .3, .22, .9, .35, .12, '#23262c'); m.box(0, .3, 0, .78, .1, .42, '#ffa04a', glow=1); C = ['#ffd68a', '#ffb858', '#ff9a3c', '#f57a2a', '#d95c1e', '#b04416', '#7c2f12']
    m.box(0, 0, .42, .2, 6.6, .2, '#23262c')
    for i, c in enumerate(C): m.box(0, .5 + i * .85, .3, .13, .85, .1, c, glow=1 - i * .07)
    return m
A['furnacelamp'] = two(furnacelamp); SEEN['furnacelamp'] = 420; FOOT['furnacelamp'] = 0; GLOW['furnacelamp'] = [6.4, '#ffa045', 1.0]
def ladle(far):      # a ladle car kept from the mill, on its bit of track, still glowing
    m = M(291); s = 18 if not far else 9; m.box(0, -.4, 0, 9, .7, 3.4, '#8b8790', snow=.1); [m.box(0, .4, z, 8.4, .16, .12, '#6a6f78') for z in (-.72, .72)]; m.box(0, 1.0, 0, 6.6, .4, 1.7, '#2a2d33')
    for x in (-2.5, -1.5, 1.5, 2.5): [m.lathe(x, .95, z, [(.01, -.07), (.42, -.07), (.42, .07), (.01, .07)], 9 if not far else 6, '#33363c', axis=(0, 0, 1)) for z in (-.72, .72)]
    m.lathe(0, 1.5, 0, [(.5, 0), (1.35, .35), (1.75, 1.5), (1.85, 2.9), (1.95, 3.0), (1.95, 3.25), (1.6, 3.25), (1.55, 2.95)], s, '#4a4348'); m.lathe(0, 4.42, 0, [(1.58, 0), (1.0, .06), (.01, .08)], s, '#ffb04a', 1); m.lathe(0, 2.6, 0, [(1.72, 0), (1.8, .1), (1.79, .2)], s, '#ff7a2a', .6)
    for x in (-2.3, 2.3): m.box(x, 1.4, 0, .5, 2.4, 1.2, '#33363c', snow=.08); m.rod((x, 3.5, 0), (np.sign(x) * 1.7, 3.5, 0), .22, .22, 6, '#6a6f78')
    return m
A['ladle'] = two(ladle); SEEN['ladle'] = 320; FOOT['ladle'] = .6; GLOW['ladle'] = [13, '#ff9540', 1.1]; STRINGS['ladle'] = [one(0, 4.7, 0, .9)]


def main():
    fmt = json.load(open(P('models/pittsburgh/street.json')))['format']; out = P('models/pittsburgh/southside.json'); json.dump({'format': fmt, 'note': 'Uptown and the South Side: tools/pghoakland/southside_kit.py', 'assets': A, 'strings': STRINGS, 'glow': GLOW, 'reach': SEEN, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, L in A.items(): print(f'{n:14}', *[len(base64.b64decode(q['i'])) // 6 for q in L])
    b = open(out, 'rb').read(); print(len(b) // 1024, 'KB,', len(gzip.compress(b, mtime=0)) // 1024, 'KB gzipped')


if __name__ == '__main__': main()
