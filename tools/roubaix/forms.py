"""What the models are made with: tools/pittsburgh_kit.py's M by way of Venice's V, faces that know which way they look, letters drawn in strokes, brick walls with windows, saddle roofs. A front looks along −z and stands at z 0; metres. [roubaix treatment, 25 Dec 2026]"""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from venice.forms import V
from pittsburgh_kit import rgb
from paris.street_kit import tint
BRICK, BRICK2, BRICK3, SOOT, STONE, CONC, CONC2, SLATE, TILE, STEEL, RUST, GLASS, LIT, WHITE, COAL, WOOD = '#8c4a38', '#7a4034', '#9a5a42', '#4a3632', '#cfc6b4', '#b4ab9b', '#9c9486', '#4d4f55', '#8e4a34', '#4b5559', '#7a4a34', '#2c363c', '#ffc27a', '#ece7dc', '#2a2829', '#6b4f36'
FLAGC = {'fr': ('#22408c', '#f4f5f0', '#c8283a'), 'gold': ('#f2cf1c', '#f2cf1c', '#2d4a9a'), 'nord': ('#c8283a', '#f4f5f0', '#f4f5f0'), 'blue': ('#2f6fc0', '#f4f5f0', '#2f6fc0'), 'green': ('#2f8a5a', '#f4f5f0', '#2f8a5a')}
FONT = {'A': [[(0, 0), (.5, 1), (1, 0)], [(.2, .38), (.8, .38)]], 'B': [[(0, 0), (0, 1), (.75, 1), (.9, .85), (.9, .65), (.75, .52), (0, .52)], [(.75, .52), (1, .36), (1, .14), (.8, 0), (0, 0)]], 'C': [[(1, .85), (.78, 1), (.22, 1), (0, .8), (0, .2), (.22, 0), (.78, 0), (1, .15)]], 'D': [[(0, 0), (0, 1), (.65, 1), (1, .72), (1, .28), (.65, 0), (0, 0)]], 'E': [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .52), (.8, .52)]], 'F': [[(1, 1), (0, 1), (0, 0)], [(0, .52), (.8, .52)]], 'G': [[(1, .85), (.78, 1), (.22, 1), (0, .8), (0, .2), (.22, 0), (.78, 0), (1, .2), (1, .46), (.6, .46)]], 'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], 'I': [[(.5, 0), (.5, 1)]], 'L': [[(0, 1), (0, 0), (.95, 0)]], 'M': [[(0, 0), (0, 1), (.5, .4), (1, 1), (1, 0)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]],
        'O': [[(.22, 0), (0, .2), (0, .8), (.22, 1), (.78, 1), (1, .8), (1, .2), (.78, 0), (.22, 0)]], 'P': [[(0, 0), (0, 1), (.8, 1), (1, .85), (1, .6), (.8, .46), (0, .46)]], 'R': [[(0, 0), (0, 1), (.8, 1), (1, .85), (1, .6), (.8, .46), (0, .46)], [(.55, .46), (1, 0)]], 'S': [[(1, .85), (.78, 1), (.2, 1), (0, .82), (0, .64), (.2, .52), (.8, .48), (1, .34), (1, .16), (.8, 0), (.2, 0), (0, .15)]], 'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], 'U': [[(0, 1), (0, .2), (.22, 0), (.78, 0), (1, .2), (1, 1)]], 'V': [[(0, 1), (.5, 0), (1, 1)]], 'X': [[(0, 0), (1, 1)], [(0, 1), (1, 0)]], 'Y': [[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]], 'Z': [[(0, 1), (1, 1), (0, 0), (1, 0)]], '1': [[(.2, .8), (.55, 1), (.55, 0)]], '8': [[(.2, .52), (0, .7), (0, .85), (.2, 1), (.8, 1), (1, .85), (1, .7), (.8, .52), (.2, .52), (0, .35), (0, .15), (.2, 0), (.8, 0), (1, .15), (1, .35), (.8, .52)]], 'K': [[(0, 0), (0, 1)], [(1, 1), (0, .45), (1, 0)]], '2': [[(0, .82), (.2, 1), (.8, 1), (1, .8), (1, .6), (0, 0), (1, 0)]], '9': [[(1, .55), (.8, .42), (.2, .42), (0, .6), (0, .84), (.2, 1), (.8, 1), (1, .82), (1, .2), (.7, 0), (.15, 0)]], '0': [[(.22, 0), (0, .2), (0, .8), (.22, 1), (.78, 1), (1, .8), (1, .2), (.78, 0), (.22, 0)]], ' ': [], '-': [[(.15, .5), (.85, .5)]]}
FONT['É'] = FONT['E'] + [[(.4, 1.14), (.75, 1.36)]]


def mark(C, N):      # what a face is made of, read off its colour and its lie: 254 brick, 253 tiles or slates, 252 plaster, stone, concrete (js/world/toolbox/materials/kit-walls.js)
    r, g, b = np.clip(np.array(C, float), 1, 255).T; up = np.array(N, float)[:, 1]; a = np.full(len(r), 255); red = (r > 48) & (r / g > 1.38) & (r / g < 2.5) & (g / b > .95) & (g / b < 1.48); slate = (np.abs(r - g) < 14) & (r < 118) & (b >= r - 2) & (b - r < 26) & (r > 50)
    a[(r > 100) & (r - g >= 0) & (r - g < 40) & (g - b >= -2) & (g - b < 52)] = 252; a[red & (np.abs(up) < .3)] = 254; a[(red | slate) & (up > .28)] = 253; return a.astype(np.uint8)
class K(V):
    fine = 100; marks = True
    def pack(s):
        d = super().pack()
        if s.marks: import base64; c = np.frombuffer(base64.b64decode(d['c']), np.uint8).reshape(-1, 4).copy(); c[:, 3] = np.where(np.array(s.K)[:, 0] > 0, 255, mark(s.C, s.N)); d['c'] = base64.b64encode(c.tobytes()).decode()
        return d
    def face(s, a, b, c, d, col, to, glow=0, gloss=0):      # a flat face that looks towards `to`
        A, B, D = (np.array(q, float) for q in (a, b, d)); n = np.cross(B - A, D - A); s.quad(a, b, c, d, col, glow, gloss) if n @ np.array(to, float) >= 0 else s.quad(a, d, c, b, col, glow, gloss)
    def tri(s, a, b, c, col, to, glow=0):
        A, B, C = (np.array(q, float) for q in (a, b, c)); n = np.cross(B - A, C - A); n /= np.linalg.norm(n) + 1e-9; f = n @ np.array(to, float) >= 0; s.add([A, B, C] if f else [A, C, B], [n if f else -n] * 3, rgb(col) if isinstance(col, str) else col, [0, 1, 2], glow)
    def word(s, text, x, y, z, h, col, w=.62, gap=.22, bold=.15, glow=0, mid=True, back=False):
        """letters h high on a front that looks along −z (read from there: x runs to the reader's right)"""
        W = sum((w if c != 'I' else .3) * h + gap * h for c in text) - gap * h; q = -W / 2 if mid else 0; t = bold * h / 2; sx = -1 if not back else 1
        for c in text:
            cw = (w if c != 'I' else .3) * h
            for L in FONT[c]:
                for (a, b), (d, e) in zip(L, L[1:]):
                    p0, p1 = np.array((q + a * cw, y + b * h)), np.array((q + d * cw, y + e * h)); u = (p1 - p0) / (np.hypot(*(p1 - p0)) + 1e-9); n = np.array((-u[1], u[0])) * t; p0, p1 = p0 - u * t * .8, p1 + u * t * .8; P = [p0 + n, p1 + n, p1 - n, p0 - n]; s.face(*[(x + sx * v[0], v[1], z) for v in P], col, (0, 0, -1 if not back else 1), glow)
            q += cw + gap * h
        return W
    def wall(s, x0, x1, y0, y1, z, col, lo=None, to=-1, n=1):      # a brick face, darker at its foot, a little uneven
        X = np.linspace(x0, x1, n + 1)
        for a, b in zip(X, X[1:]):
            k = .95 + .1 * s.R.random(); i = len(s.C); s.face((a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z), tint(col, k), (0, 0, to))
            for j in range(i, len(s.C)):
                if s.V[j][1] < y0 + .01: s.C[j] = s.C[j] * (.72 if lo is None else lo)
    def win(s, x, y, w, h, z, far=False, lit=0, frame=WHITE, lintel=STONE, arch=0, bars=True, sill=True):
        """a window in a wall that looks along −z: glass set back in a painted frame, a stone lintel or a brick arch over it"""
        g = tint(LIT, .8 + .25 * s.R.random()) if lit else GLASS
        s.F(x - w / 2, x + w / 2, y, y + h, z - .02, g, lit, 0 if lit else .5)
        if far: s.F(x - w / 2 - .12, x + w / 2 + .12, y + h, y + h + .2, z - .03, lintel); return
        f = .07
        for a, b, c, d in ((x - w / 2, x - w / 2 + f, y, y + h), (x + w / 2 - f, x + w / 2, y, y + h), (x - w / 2, x + w / 2, y, y + f), (x - w / 2, x + w / 2, y + h - f, y + h)): s.F(a, b, c, d, z - .045, frame)
        if bars: s.F(x - .03, x + .03, y, y + h, z - .045, frame); s.F(x - w / 2, x + w / 2, y + h * .62, y + h * .62 + .05, z - .045, frame)
        s.box(x, y + h, z - .05, w + .36, .24, .12, lintel); sill and s.box(x, y - .12, z - .08, w + .3, .12, .2, lintel)
    def saddle(s, x0, x1, z0, z1, y, rise, col, over=.35, gable=None, side=True):
        """a roof whose ridge runs along x"""
        zm = (z0 + z1) / 2; a, b = x0 - (over if side else 0), x1 + (over if side else 0); e = over * rise / ((z1 - z0) / 2)
        s.face((a, y - e, z0 - over), (b, y - e, z0 - over), (b, y + rise, zm), (a, y + rise, zm), col, (0, 1, -1)); s.face((a, y - e, z1 + over), (b, y - e, z1 + over), (b, y + rise, zm), (a, y + rise, zm), tint(col, .9), (0, 1, 1)); s.box((a + b) / 2, y + rise - .06, zm, b - a, .14, .26, tint(col, .8))
        s.face((a, y - e - .16, z0 - over), (b, y - e - .16, z0 - over), (b, y - e, z0 - over), (a, y - e, z0 - over), WHITE, (0, 0, -1)); s.face((a, y - e - .16, z1 + over), (b, y - e - .16, z1 + over), (b, y - e, z1 + over), (a, y - e, z1 + over), WHITE, (0, 0, 1))
        if gable:
            for x, t in ((x0, -1), (x1, 1)): s.tri((x, y, z0), (x, y, z1), (x, y + rise, zm), tint(gable, .93), (t, 0, 0))
    def lattice(s, a, b, w, n, col, r=.09):      # a four-legged tower or a truss between a and b, w wide at its foot, at its top
        a, b = np.array(a, float), np.array(b, float); w0, w1 = w; u = (b - a) / np.linalg.norm(b - a); p = np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0)); p /= np.linalg.norm(p); q = np.cross(u, p); at = lambda t, i: a + (b - a) * t + ((w0 + (w1 - w0) * t) / 2) * (p * (1, 1, -1, -1)[i] + q * (1, -1, -1, 1)[i])
        for i in range(4): s.rod(at(0, i), at(1, i), r, r * .8, 4, col)
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            for i in range(4): j = (i + 1) % 4; s.rod(at(t0, i), at(t1, j), r * .55, r * .55, 3, col); s.rod(at(t1, i), at(t1, j), r * .55, r * .55, 3, col)


THINGS, REACH, FOOT, GLOW = {}, {}, {}, {}
def thing(name, reach=300, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
