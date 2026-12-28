"""Forms for Las Vegas's kits, on top of Venice's V: each model carries its own neon (tubes, bulbs, letters) as strokes, which lights.py sets down in the scene with it. A front looks along -z and stands at z 0; y 0 is the forecourt; whoever looks at it sees +x on the left. Metres. [lasvegas, 28 Dec 2026]"""
import json, math, os
from functools import lru_cache
import numpy as np
from shapely import constrained_delaunay_triangles as cdt
from venice.forms import V as _V, tint, rgb
from monaco import art
THINGS, GLOW, REACH, FOOT, SIZE, LIGHTS = {}, {}, {}, {}, {}, {}
WARM = ['#ffce8c', '#ffd9a4', '#ffc078', '#ffe6c0']
PINK, HOT, RED, AMBER, GOLD, LIME, AQUA, BLUE, VIOLET, WHITE = '#ff5ab4', '#ff2f8c', '#ff4630', '#ff9a3c', '#ffc850', '#8cff6e', '#46f0e0', '#4696ff', '#a064ff', '#fff0dc'
STILL, RUN, WAVE, BREATHE, GLIMMER, FILL = range(6)
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot; SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f


class M(_V):
    """a model and its neon. The strokes are kept once, by the near model"""
    def __init__(s, seed=1): super().__init__(seed); s.lamps = []; s.stage = 0      # (stage: the lap on which what is drawn next is lit for the first time, 0-2)
    def tube(s, P, col, w=.09, prog=STILL, ph=0, phm=.05, pw=1, close=False): s.lamps.append((0, col, prog, ph, phm, w, 0, pw, [tuple(map(float, p)) for p in (list(P) + [P[0]] if close else P)], s.stage))
    def bulbs(s, P, col, gap=.8, w=.13, prog=RUN, ph=0, phm=.11, pw=1, close=False): s.lamps.append((1, col, prog, ph, phm, w, gap, pw, [tuple(map(float, p)) for p in (list(P) + [P[0]] if close else P)], s.stage))
    def box(s, x, y, z, w, h, d, col, glow=0, gloss=0, yaw=0): super().box(x, y, z, w, h, d, col, **{k: v for k, v in (('glow', glow), ('gloss', gloss), ('yaw', yaw)) if v})      # (the older form reads the first number after the colour as a turn)
    def tris(s, T, col, prog=STILL, ph=0, pw=1): s.lamps.append((2, col, prog, ph, 0, 0, 0, pw, [tuple(map(float, p)) for t in T for p in t], s.stage))
    def word(s, text, x, y, z, high, col, font='black', edge=None, prog=STILL, ph=0, pw=.8, wide=None, face=-1, turn=0, down=False, track=.06):
        """lit letters on a face at z, their middle at x, their foot at y; edge: a tube round each. turn: the face turned about the vertical (degrees), as for a sign that looks up the road. down: one under the other"""
        a = math.radians(turn); c, n = math.cos(a), math.sin(a); R = lambda u, v: (x - u * c, y + v, z - u * n)
        def lay(g, du, dv):
            s.tris([[R(p[0] + du, p[1] + dv) for p in t.exterior.coords[:3]] for q in art.parts(g.simplify(high * .012)) for t in cdt(q).geoms], col, prog, ph, pw)
            if edge:
                for q in art.parts(g.simplify(high * .012)): s.tube([R(p[0] + du, p[1] + dv) for p in q.exterior.coords], edge, max(.05, high * .022), prog, ph, 0)
        if down:
            for i, ch in enumerate(text):
                if ch != ' ': g, w = art.words(ch, high, font); lay(g, -w / 2, (len(text) - 1 - i) * high * 1.22)
            return
        g, w = art.words(text, high, font, track)
        if wide and w > wide: from shapely import affinity; g = affinity.scale(g, wide / w, wide / w, origin=(0, 0)); w = wide
        lay(g, -w / 2, 0)
    def windows(s, x0, x1, y0, y1, z, bay, floor, lit=.6, w=.62, h=.56, cols=WARM, side=0, glow=.8):
        """a grid of hotel windows on a face at z (side 0), or on the side wall at x0 (side -1 or 1) from z x1 back... each pane a quad"""
        nx, ny = max(1, round(abs(x1 - x0) / bay)), max(1, int((y1 - y0) / floor)); bx = (x1 - x0) / nx
        for j in range(ny):
            for i in range(nx):
                on = s.R.random() < lit; c = cols[int(s.R.integers(len(cols)))] if on else '#26323c'; a = x0 + bx * (i + .5); b = abs(bx) * w / 2; y = y0 + floor * (j + .5 - h / 2); g = glow * (.62 + .38 * s.R.random()) if on else 0; gl = 0 if on else .6
                if side == 0: s.F(a - b, a + b, y, y + floor * h, z, c, g, gl)
                else: p, q = (a - b, a + b)[::side]; s.quad((z, y, q), (z, y, p), (z, y + floor * h, p), (z, y + floor * h, q), c, g, gl)
def arc(x, y, r, a0, a1, n, z, ry=None): return [(x + r * math.cos(t), y + (ry or r) * math.sin(t), z) for t in np.linspace(a0, a1, n + 1)]
def ring(x, y, r, n, z): return arc(x, y, r, 0, 2 * math.pi, n, z)[:-1]
