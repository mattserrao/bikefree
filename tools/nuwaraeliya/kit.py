#!/usr/bin/env python3
"""Tea Country's own models, three levels each, in the placed models' format: the blue train, its viaduct over the valley, tunnel mouths and halt; the tea factory; the garden hotel with hedges, roses and a pool; pickers' things, the weighing shed, a lorry with sacks, a teapot as big as a house, langurs.
  python3 tools/nuwaraeliya/kit.py      → models/nuwaraeliya/tea.json      (front −z, y up, metres; the viaduct stands on the map: x east, z south of its own middle)
Names matter to the engine (js/engine/adopt.js): _ashlar wears fitted stone, _cesped mown turf, _truck and _carn painted metal."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pittsburgh_kit import M as Base, rgb
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'falls'))
import importlib.util
_s = importlib.util.spec_from_file_location('falls_kit', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'falls/kit.py')); FK = importlib.util.module_from_spec(_s); _s.loader.exec_module(FK)
pack, SCALE = FK.pack, FK.SCALE
from nuwaraeliya import plan as P, way as W
OUT = os.path.join(W.ROOT, 'models/nuwaraeliya/tea.json')
WHITE, CREAM, GLASS, GREEN, TIN, STONE, STONE2, RED, BRICK, TIMBER, WOOD = '#f1eee4', '#efe6d0', '#3d4c56', '#2f6a55', '#a9b2ae', '#a79c8a', '#8f8576', '#a43a2c', '#9c4a36', '#3a2c24', '#7a5c40'
BLUE, BLUE2, PALE, IRON = '#1f56a8', '#17407f', '#dfe6ea', '#34383c'
mix = lambda a, b, k: '#%02x%02x%02x' % tuple(int(round(u * (1 - k) + v * k)) for u, v in zip(rgb(a), rgb(b)))


class M(Base):
    def box(s, x, y, z, w, h, d, col, yaw=0, under=False, **o):
        super().box(x, y, z, w, h, d, col, yaw, **o)
        if under: c, n = math.cos(yaw), math.sin(yaw); T = lambda a, b: (x + a * c + b * n, y, z - a * n + b * c); s.quad(T(-w / 2, -d / 2), T(w / 2, -d / 2), T(w / 2, d / 2), T(-w / 2, d / 2), col)
    def tri(s, a, b, c, col, both=False): s.quad(a, b, c, c, col, both=both)
    def surf(s, f, nu, nv, col, both=False):
        """f(u, v) over 0–1: a smooth skin; col a colour or a function of u, v"""
        Q = np.array([[f(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float); du = np.gradient(Q, axis=1); dv = np.gradient(Q, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
        c = np.array([[rgb(col(i / nu, j / nv)) if callable(col) else rgb(col) for i in range(nu + 1)] for j in range(nv + 1)], float).reshape(-1, 3); I = []; k = nu + 1
        for j in range(nv):
            for i in range(nu): a = j * k + i; I += [a, a + 1, a + k + 1, a, a + k + 1, a + k]
        s.add(Q.reshape(-1, 3), N.reshape(-1, 3), c, I)
        if both: s.add(Q.reshape(-1, 3), -N.reshape(-1, 3), c, [I[t + o] for t in range(0, len(I), 3) for o in (0, 2, 1)])
    def blob(s, x, y, z, a, b, c, col, n=10, yaw=0.):
        ca, sa = math.cos(yaw), math.sin(yaw)
        def f(u, v): t, q = max(.02, min(3.12, v * math.pi)), u * 6.28319; p, r = a * math.sin(t) * math.cos(q), c * math.sin(t) * math.sin(q); return x + p * ca + r * sa, y - b * math.cos(t), z - p * sa + r * ca
        i0 = len(s.V); s.surf(f, n, max(3, n * 2 // 3), col)
        for i in range(i0, len(s.V)): d = s.V[i] - np.array((x, y, z)); s.N[i] = d / (np.array((a, b, c)).min() + np.linalg.norm(d) + 1e-9) if s.N[i] @ d >= 0 else d / (np.linalg.norm(d) + 1e-9)
        V = np.array(s.V[i0:]); mid = np.array((x, y, z)); t = s.I[-(n * max(3, n * 2 // 3) * 6):]; a_, b_, c_ = (s.V[k] for k in t[n * 6 * 1:n * 6 * 1 + 3])
        if np.cross(b_ - a_, c_ - a_) @ (a_ - mid) < 0: q = len(s.I) - len(t); s.I[q:] = [t[k + o] for k in range(0, len(t), 3) for o in (0, 2, 1)]
    def limb(s, a, b, r0, r1, col, n=7): s.rod(a, b, r0, r1, n, col)


def roof(m, x0, x1, z0, z1, y, rise, col, hip=0., over=.6, thick=.16, gable=None, along='x', ribs=0):
    """A pitched roof over a rectangle, its ridge along x (or z), its eaves out by over; hip: how far its ends lean in; gable: the colour of the wall under it"""
    if along == 'z':
        i0 = len(m.V); roof(m, -z1, -z0, x0, x1, y, rise, col, hip, over, thick, gable, 'x', ribs)
        for i in range(i0, len(m.V)): a, b, c = m.V[i]; m.V[i] = np.array((c, b, -a)); a, b, c = m.N[i]; m.N[i] = np.array((c, b, -a))
        return
    zc = (z0 + z1) / 2; D = (z1 - z0) / 2; k = rise / D; dy = over * k; a, b = x0 - over, x1 + over; e = y - dy; t = y + rise; ha, hb = (a + hip, b - hip) if hip else (a, b)
    for s in (-1, 1):
        zo = zc + s * (D + over); q = [(a, e, zo), (b, e, zo), (hb, t, zc), (ha, t, zc)]; q = q if s > 0 else q[::-1]; m.quad(*q, col); m.quad(*[(p[0], p[1] - thick, p[2]) for p in q[::-1]], mix(col, '#000000', .45)); f = [(a, e - thick, zo), (b, e - thick, zo), (b, e, zo), (a, e, zo)]; m.quad(*(f if s > 0 else f[::-1]), mix(col, '#ffffff', .12))
        if ribs and m.l == 0:
            for i in range(int((b - a) / ribs) + 1):
                x = a + i * ribs; u = min(1, (x - a) / hip if hip else 1, (b - x) / hip if hip else 1); y2, z2 = e + (t - e) * u, zo + (zc - zo) * u; m.quad(*[(x - .05, e + .07, zo), (x + .05, e + .07, zo), (x + .05, y2 + .07, z2), (x - .05, y2 + .07, z2)][::1 if s > 0 else -1], mix(col, '#ffffff', .16))
    for s, xo, xr in ((-1, a, ha), (1, b, hb)):
        q = [(xo, e, zc + D + over), (xr, t, zc), (xo, e, zc - D - over)]
        if hip: m.tri(*(q if s < 0 else q[::-1])[::-1] if 0 else (q[2], q[0], q[1]) if s < 0 else (q[0], q[2], q[1]), mix(col, '#000000', .06), both=True)
        else:
            if gable: xg = xo - s * over; m.tri(*((xg, y, zc - D), (xg, y, zc + D), (xg, t, zc)), gable, both=True)
            for z in (-1, 1): m.quad((xo, e - thick - .1, zc + z * (D + over)), (xo, e + .04, zc + z * (D + over)), (xo, t + .04, zc), (xo, t - thick - .1, zc), WHITE if gable else col, both=True)


def win(m, x, y, z, w, h, frame=WHITE, bars=(2, 2), glass=GLASS, out=.05, axis='z', s=-1):
    """A window on a wall that faces −z (axis z, s −1), +z, or ±x: a dark pane, its frame and bars"""
    B = (lambda a, b, c, d, e, f, g, **o: m.box(a, b, c, d, e, f, g, **o)) if axis == 'z' else (lambda a, b, c, d, e, f, g, **o: m.box(z + s * abs(c - z) * 1, b, a, f, e, d, g, **o)); q = lambda o: z + s * o
    B(x, y, q(.02), w, h, .06, glass, gloss=.75)
    if m.l > 1: return
    if m.l == 0:
        for i in range(1, bars[0]): B(x - w / 2 + w * i / bars[0], y, q(out + .02), .05, h, .04, frame)
        for j in range(1, bars[1]): B(x, y + h * j / bars[1] - .025, q(out + .02), w, .05, .04, frame)
        for t in (-1, 1): B(x + t * (w / 2 + .03), y - .04, q(out), .08, h + .08, .07, frame)
        B(x, y + h, q(out), w + .14, .09, .08, frame)
    B(x, y - .13, q(out + .03), w + .2, .12, .16, frame)


def text(m, t, x, y, z, h, col, face=1):
    """Letters on a front at z: rows of each letter's picture as flat faces"""
    if m.l > 1: return
    from PIL import Image, ImageDraw, ImageFont
    n = 22 if m.l == 0 else 11; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n); w = int(f.getlength(t)) + 4; im = Image.new('L', (w, n + 8), 0); ImageDraw.Draw(im).text((2, 0), t, 255, font=f); a = np.array(im) > 110; k = h / (n * .73); ys = np.nonzero(a.any(1))[0]; y1 = ys.max() + 1
    for r in ys:
        q = np.flatnonzero(np.diff(np.r_[0, a[r].astype(int), 0]))
        for p, e in zip(q[::2], q[1::2]): x0, x1 = x + (w / 2 - p) * k, x + (w / 2 - e) * k; Y = y + (y1 - r - 1) * k; m.quad((x1, Y, z), (x1, Y + k * 1.02, z), (x0, Y + k * 1.02, z), (x0, Y, z), col)


# ------------------------------------------------------------------------------------------------------------ the railway
def carbody(m, L, nose=False, seed=0):
    """a coach of deep blue with a pale band, doors open, faces and arms in its windows; −z ahead"""
    h0, H, Wd = .95, 3.55, 2.72; r = np.random.default_rng(seed); z0, z1 = -L / 2 + .25, L / 2 - .25; prof = [(-Wd / 2, h0), (-Wd / 2, H - .35), (-Wd / 2 + .22, H - .08), (-Wd / 2 + .7, H + .10), (0, H + .18), (Wd / 2 - .7, H + .10), (Wd / 2 - .22, H - .08), (Wd / 2, H - .35), (Wd / 2, h0)]
    nz = 2.6 if nose else 0
    for (xa, ya), (xb, yb) in zip(prof, prof[1:]):
        c = BLUE if max(ya, yb) < H - .3 else '#c3c9cc'; m.quad((xa, ya, z0 + nz), (xa, ya, z1), (xb, yb, z1), (xb, yb, z0 + nz), c)
    for s in (-1, 1):
        X = s * (Wd / 2 + .012); m.box(X, h0 + .52, (z0 + nz + z1) / 2, .03, .16, z1 - z0 - nz, PALE); m.box(X, h0 - .02, (z0 + nz + z1) / 2, .04, .30, z1 - z0 - nz, BLUE2)
        if nose: win(m, z0 + nz + 1.0, 2.0, s * Wd / 2, 1.0, .85, PALE, (1, 1), axis='x', s=s); [m.box(X, 1.75, z, .04, 1.2, 1.5, '#1b3f78') for z in np.linspace(z0 + nz + 3.4, z1 - 1.4, 4)]; continue
        n = 8; Z = np.linspace(z0 + 2.3, z1 - 2.3, n)
        for z in Z:
            m.box(X, 1.92, z, .035, .92, 1.06, '#26323b', gloss=.5)
            if m.l == 0: m.box(X, 2.36, z, .05, .05, 1.06, PALE); m.box(X, 1.86, z, .07, .07, 1.16, PALE)
            if m.l < 2 and r.random() < .62: k = ['#7a5038', '#8a5c40', '#5f3e2c'][int(r.integers(0, 3))]; m.blob(s * (Wd / 2 - .02), 2.26, z + r.uniform(-.2, .2), .13, .15, .12, k, 7 if m.l == 0 else 5); m.blob(s * (Wd / 2 - .08), 1.98, z, .12, .18, .22, ['#d8a23a', '#c4452f', '#e8e2d4', '#3a8a7a', '#c9698a'][int(r.integers(0, 5))], 6)
        for z in (z0 + .95, z1 - .95):      # (the doors stand open, someone sits in one)
            m.box(X, 1.0, z, .035, 2.05, .95, '#1a2026')
            if m.l == 0: m.box(X, .95, z - .52, .06, 2.1, .07, '#e0b23c'); m.box(X, .95, z + .52, .06, 2.1, .07, '#e0b23c')
            if m.l < 2 and r.random() < .75: c = ['#d8a23a', '#c4452f', '#e8e2d4', '#3a8a7a'][int(r.integers(0, 4))]; m.blob(s * (Wd / 2 + .10), 1.36, z, .17, .30, .20, c, 8 if m.l == 0 else 5); m.blob(s * (Wd / 2 + .12), 1.80, z, .115, .14, .115, '#7a5038', 8 if m.l == 0 else 5); m.limb((s * (Wd / 2 + .14), 1.52, z - .16), (s * (Wd / 2 + .62), 1.86, z - .34), .05, .04, '#7a5038', 5); m.limb((s * (Wd / 2 + .12), 1.12, z), (s * (Wd / 2 + .36), .72, z), .08, .06, '#4a5a78', 5)
    for z, s in ((z1, 1),) + (() if nose else ((z0, -1),)): q = [(x, y, z) for x, y in prof]; [m.quad(q[0], q[i], q[i + 1], q[i + 1], BLUE2, both=True) for i in range(1, len(q) - 1)]; m.box(0, 1.0, z + s * .05, .8, 2.0, .12, '#20252a')
    for z in (z0 + 2.4, z1 - 2.4):
        m.box(0, .42, z, 2.1, .34, 2.6, IRON, under=True)
        for d in (-.85, .85):
            for s in (-1, 1): m.lathe(s * .66 - .06, .42, z + d, [(.02, 0), (.42, 0), (.42, .12), (.02, .12)], 14 if m.l == 0 else 7, '#55585a', axis=(1, 0, 0))
    m.box(0, .62, 0, 2.3, .34, L - 1.0, IRON, under=True)
    return z0, z1, h0, H, Wd, nz


def loco(far):
    """the engine: blue, a rounded nose with a raked windscreen, a yellow chin, two lamps lit"""
    m = M(2); m.l = far; z0, z1, h0, H, Wd, nz = carbody(m, 15.4, True); za = z0 + nz; n = (10, 6, 4)[far]
    def nose(u, v):      # u across, v up: it bulges ahead and rakes back above the chin
        x = (u * 2 - 1); y = h0 - .28 + (H + .18 - h0 + .28) * v; w = Wd / 2 * (1 - .10 * max(0, v - .72) / .28); f = (1 - abs(x) ** 3.2) ** .5 if abs(x) < 1 else 0; rake = 1.75 * max(0, (v - .40) / .60) ** 1.25; top = H + .18 - .28 * abs(x) ** 3; return x * w, min(y, top), za - (nz - rake) * f * (1 - .10 * (1 - v) ** 3) - (.0 if v < 1 else 0)
    col = lambda u, v: '#e6b52e' if v < .26 else PALE if .34 < v < .40 else '#1d2933' if .50 < v < .86 and .07 < u < .93 else BLUE
    m.surf(lambda u, v: nose(1 - u, v), n * 2, n * 2, col, both=True); m.quad((-Wd / 2, H - .35, za), (Wd / 2, H - .35, za), (Wd / 2 - .6, H + .15, za + .3), (-Wd / 2 + .6, H + .15, za + .3), '#c3c9cc', both=True)
    for s in (-1, 1): m.blob(s * .82, h0 + .28, z0 + .16, .19, .16, .12, '#fff4cf', 8); m.limb((s * .7, .75, z0 + .2), (s * .7, .75, z0 - .28), .12, .20, IRON, 8)
    m.box(0, .22, z0 + .75, 2.3, .5, .3, IRON); [m.box(0, H + .1, z, 1.5, .28, 1.6, '#8d9498') for z in (0, 3.4)]; return m


def coach(far, seed): m = M(seed); m.l = far; carbody(m, 14.6, False, seed); [m.box(0, 3.66, z, .7, .16, .7, '#9aa3a6') for z in (-4.5, 0, 4.5)] if far == 0 else 0; return m


def viaduct(far):
    """the arches over the valley, on the line's own bend: stone piers, brick rings, a parapet on brackets; a pier every 12.5 m"""
    from nuwaraeliya.height import at_xy
    m = M(4); m.l = far; R, S_ = P.RAIL, P.RAIL_S; a, b = P.BRIDGE; mid = P.BRIDGE_MID; n = round((b - a) / 12.5); step = (b - a) / n; half = 2.35; seg = (10, 6, 3)[far]
    def on(s, lat): x, y, z = (np.interp(s, S_, R[:, k]) for k in range(3)); d = np.array([np.interp(s + .8, S_, R[:, k]) - np.interp(s - .8, S_, R[:, k]) for k in (0, 1)]); d /= np.hypot(*d); return np.array((x + d[1] * lat - mid[0], z - mid[2], -(y - d[0] * lat - mid[1])))
    pt = lambda s, lat, y: (lambda q: (q[0], y, q[2]))(on(s, lat)); deck = lambda s: on(s, 0)[1] - .55
    def slab(s0, s1, y0a, y0b, y1a, y1b, l, col, sg):      # a face of the side at lat l between two stations
        A, B, C, D = pt(s0, l, y0a), pt(s1, l, y0b), pt(s1, l, y1b), pt(s0, l, y1a); m.quad(*((A, B, C, D) if sg > 0 else (B, A, D, C)), col)
    pier = 1.25; rise = (step - 2 * pier) / 2
    for k in range(n):
        s0, s1 = a + k * step, a + (k + 1) * step; c = (s0 + s1) / 2; spring = min(deck(s0), deck(s1)) - rise - 1.15; X = [c - rise * math.cos(math.pi * i / seg) for i in range(seg + 1)]; Y = [spring + rise * math.sin(math.pi * i / seg) for i in range(seg + 1)]
        for sg in (-1, 1):
            l = sg * half
            for i in range(seg):
                slab(X[i], X[i + 1], Y[i], Y[i + 1], deck(X[i]), deck(X[i + 1]), l, STONE, sg)
                if far < 2:      # (the ring of brick, a hand's breadth proud)
                    o = 1.10; Xo = [c - rise * o * math.cos(math.pi * (i + j) / seg) for j in (0, 1)]; Yo = [spring + rise * o * math.sin(math.pi * (i + j) / seg) for j in (0, 1)]; q = [pt(X[i], l + sg * .06, Y[i]), pt(X[i + 1], l + sg * .06, Y[i + 1]), pt(Xo[1], l + sg * .06, Yo[1]), pt(Xo[0], l + sg * .06, Yo[0])]; m.quad(*(q if sg > 0 else q[::-1]), '#a8654a')
        for i in range(seg): m.quad(pt(X[i], -half, Y[i]), pt(X[i + 1], -half, Y[i + 1]), pt(X[i + 1], half, Y[i + 1]), pt(X[i], half, Y[i]), STONE2)
    for k in range(n + 1):
        s = a + k * step; top = deck(s); sp = min(deck(max(a, s - step)), deck(min(b, s + step)), top) - rise - 1.1; g = min(at_xy(*(lambda q: (q[0] + mid[0], mid[1] - q[2]))(on(s + e, f))) for e in (-2, 0, 2) for f in (-3, 0, 3)) - mid[2] - 1.6; w0, w1 = pier, pier + .028 * (sp - g); h0, h1 = half, half + .045 * (sp - g); g = min(g, sp - .5)
        for (sa, la, sb, lb) in ((-1, 1, 1, 1), (1, -1, -1, -1), (1, 1, 1, -1), (-1, -1, -1, 1)):
            rows = (5, 2, 1)[far]
            for j in range(rows): t0, t1 = j / rows, (j + 1) / rows; wa, wb, ha, hb = w1 + (w0 - w1) * t0, w1 + (w0 - w1) * t1, h1 + (h0 - h1) * t0, h1 + (h0 - h1) * t1; y0, y1 = g + (sp - g) * t0, g + (sp - g) * t1; m.quad(pt(s + sa * wa, la * ha, y0), pt(s + sb * wa, lb * ha, y0), pt(s + sb * wb, lb * hb, y1), pt(s + sa * wb, la * hb, y1), mix(STONE, STONE2, (k * 7 + j * 3) % 5 / 5))
        for sg in (-1, 1): e = pier; slab(s - e, s + e, sp, sp, deck(s - e), deck(s + e), sg * half, STONE, sg)
        if far < 2: q = on(s, 0); [m.box(q[0], sp - .30 + dy, q[2], 2 * (half + .22), .22, 2 * (pier + .22), '#b9ae9b', yaw=-math.atan2(on(s + 1, 0)[2] - q[2], on(s + 1, 0)[0] - q[0]) + math.pi / 2, under=True) for dy in (0,)]
    N = n * (6, 3, 1)[far]
    for i in range(N):      # the deck and its parapets
        s0, s1 = a - 1 + (b - a + 2) * i / N, a - 1 + (b - a + 2) * (i + 1) / N; d0, d1 = deck(s0), deck(s1)
        m.quad(pt(s0, -half, d0), pt(s1, -half, d1), pt(s1, half, d1), pt(s0, half, d0), '#8d8272', both=True)
        for sg in (-1, 1):
            i0, o0 = sg * half, sg * (half + .38); h = 1.05
            for l0, y0, l1, y1, c in ((o0, -.30, o0, h, '#b3a896'), (o0, h, i0 + sg * .06, h, '#c7bcaa'), (i0 + sg * .06, h, i0 + sg * .06, 0, '#a2978a'), (i0, -.30, o0, -.30, STONE2)): m.quad(pt(s0, l0, d0 + y0), pt(s1, l0, d1 + y0), pt(s1, l1, d1 + y1), pt(s0, l1, d0 + y1), c, both=True)
    return m


def portal(far):
    """a tunnel's mouth: a horseshoe of dressed stone in a wall with a string course; the rails go in at z 0 towards +z"""
    m = M(3); m.l = far; n = (12, 8, 5)[far]; r, sp = 2.3, 2.3; Wd, H = 6.4, 7.2; A = [math.pi * i / n for i in range(n + 1)]; P_ = [(r, -.6)] + [(r * math.cos(t), sp + r * math.sin(t)) for t in A] + [(-r, -.6)]
    for (xa, ya), (xb, yb) in zip(P_, P_[1:]):
        if xa != xb: m.quad((xa, ya, 0), (xa, H, 0), (xb, H, 0), (xb, yb, 0), STONE, both=True)
        m.quad((xa, ya, 0), (xb, yb, 0), (xb, yb, 9), (xa, ya, 9), '#4a4038', both=True); k = 1.17; f = lambda x, y: (x * k, sp + (y - sp) * k if y > sp else y); a, b = f(xa, ya), f(xb, yb); m.quad((xa, ya, -.14), (*a, -.14), (*b, -.14), (xb, yb, -.14), '#b9654a' if 0 else '#c2b7a4', both=True); m.quad((*a, -.14), (*a, 0), (*b, 0), (*b, -.14), STONE2, both=True)
    for s in (-1, 1): m.quad((s * r, -.6, 0), (s * r, H, 0), (s * Wd, H, 0), (s * Wd, -.6, 0), STONE, both=True); m.box(s * (Wd + .4), -.8, .1, 1.3, H + 1.2, 1.5, STONE2); m.box(s * (Wd + 3.4), -.8, 1.9, 5.4, H * .62, .8, STONE, yaw=-s * .55)
    m.box(0, H - .1, 0, 2 * Wd + 2.6, .4, 1.1, '#c2b7a4'); m.box(0, H + .3, .1, 2 * Wd, .7, .7, STONE); m.quad((-r, -.6, 8.8), (-r, sp + r, 8.8), (r, sp + r, 8.8), (r, -.6, 8.8), '#0b0a09', both=True); m.box(0, H - 1.5, -.12, 2.0, .8, .16, '#d2c8b6'); text(m, '1911', 0, H - 1.35, -.24, .5, '#5a5046'); return m


def halt(far):
    """a country halt beside the line: a stone platform 34 m long, a small house with a fretted canopy, a white board, tubs of flowers, a bench; −z is the rails' side"""
    m = M(5); m.l = far; m.box(0, -1.5, 1.9, 34, 2.35, 3.8, '#a59a88'); m.box(0, .82, .22, 34, .10, .5, '#e8e2d2'); m.box(4, .85, 4.2, 9, 3.0, 3.4, CREAM); roof(m, -.5, 8.5, 2.5, 5.9, 3.85, 1.7, '#a8452f', gable=CREAM, over=.7)
    m.quad((-.9, 3.35, .3), (-.9, 3.9, 2.6), (8.9, 3.9, 2.6), (8.9, 3.35, .3), '#a8452f', both=True); m.box(4, 3.12, .3, 9.8, .26, .08, WHITE)
    for x in (-.6, 2.4, 5.6, 8.6): m.box(x, .85, .55, .14, 2.55, .14, GREEN)
    for x, w, h, y in ((1.3, 1.1, 1.3, 1.65), (6.9, 1.1, 1.3, 1.65)): win(m, x, y, 2.5, w, h)
    m.box(4.1, .9, 2.46, 1.1, 2.15, .1, GREEN); m.box(-8, .85, 2.4, .14, 2.3, .14, WHITE); m.box(-12.6, .85, 2.4, .14, 2.3, .14, WHITE); m.box(-10.3, 1.95, 2.4, 5.0, 1.15, .12, WHITE); text(m, 'LABOOKELLIE', -10.3, 2.35, 2.32, .50, '#1c2a3a')
    for x in (-15, -5.4, 11, 15.6): m.box(x, .85, 2.6, 1.2, .5, .7, '#8a4a38'); [m.blob(x + q, 1.5, 2.6, .34, .34, .34, c, 7) for q, c in ((-.35, '#c8386a'), (.05, '#3f6a30'), (.38, '#e07a96'))]
    m.box(12.9, 1.25, 2.9, 2.2, .1, .5, WOOD, under=True); m.box(12.9, 1.35, 3.15, 2.2, .5, .08, WOOD); [m.box(12.9 + s * .9, .85, 2.9, .1, .42, .45, IRON) for s in (-1, 1)]; return m


# ------------------------------------------------------------------------------------------------------------ tea
def factory(far):
    """the tea factory: long and white, four floors that are nearly all window under a pale green iron roof with a lantern along its ridge, a gabled stair tower at one end, a lower sorting hall at the other; its front −z, 78 m"""
    m = M(7); m.l = far; L, D, fh, n = 66, 15, 3.5, 4; H = n * fh + .5; x0 = -33; m.box(0, -3.4, 0, L + .8, 3.5, D + .8, '#8d8478'); m.box(0, 0, 0, L, H, D, WHITE); bays = (22, 22, 11)[far]
    for k in range(n):
        y = .5 + k * fh
        for z, s in ((-D / 2, -1), (D / 2, 1)):
            for i in range(bays): win(m, x0 + L * (i + .5) / bays, y + .55, z, L / bays * (.74 if far < 2 else .86), 2.2, '#5d9480', (3, 3), out=.05, s=s)
            m.box(0, y + fh - .28, z + s * .08, L + .2, .2, .22, '#dcd8cb')
        for s in (-1, 1): [win(m, z, y + .55, s * L / 2, 2.2, 2.2, '#5d9480', (3, 3), axis='x', s=s) for z in (-4.6, 0, 4.6)]
    if far < 2: [m.box(x0 + L * i / 11, 0, z + s * .10, .34, H, .24, '#e6e2d6') for i in range(12) for z, s in ((-D / 2, -1), (D / 2, 1))]
    G = '#7fae9a'; roof(m, -L / 2, L / 2, -D / 2, D / 2, H, 3.7, G, gable=WHITE, over=.9, ribs=1.1); m.box(0, H + 2.7, 0, L - 12, 1.7, 3.4, WHITE)
    for s in (-1, 1): [m.box(x, H + 3.3, s * 1.74, 2.2, .8, .06, GLASS, gloss=.6) for x in np.linspace(-L / 2 + 8, L / 2 - 8, 17 if far == 0 else 9)]
    roof(m, -L / 2 + 6, L / 2 - 6, -1.7, 1.7, H + 4.4, 1.1, G, over=.5, gable=WHITE)
    X = L / 2 + 4.2; T = H + 3.0; m.box(X, -3.4, -1, 8.6, T + 3.4, 11, WHITE); roof(m, X - 4.3, X + 4.3, -6.5, 4.5, T, 4.2, G, gable=WHITE, along='z', over=.7); [win(m, X, .9 + k * fh, -6.5, 3.0, 2.2, '#5d9480', (4, 3)) for k in range(1, n + 1)]; m.box(X, 0, -6.56, 2.6, 2.9, .14, GREEN)
    for s in (-1, 1): [win(m, z, 1 + k * fh, X + 4.3, 1.8, 2.2, '#5d9480', (3, 3), axis='x', s=1) for k in range(n) for z in (-4 if s < 0 else 1.5,)]
    Y = -L / 2 - 6.5; m.box(Y, -3.4, 1, 13, 9.6, 12, WHITE); roof(m, Y - 6.5, Y + 6.5, -5, 7, 6.2, 3.2, G, gable=WHITE, over=.8, ribs=1.1); [win(m, Y + q, 1.2 + 2.9 * j, -5, 2.0, 1.7, '#5d9480', (3, 2)) for q in (-4.4, -1.5, 1.4, 4.3) for j in (0, 1)]
    m.box(-4, H - .62, -D / 2 - .32, 25, 1.75, .14, '#2f6a55'); text(m, 'LABOOKELLIE  TEA', -4, H - .28, -D / 2 - .45, 1.05, '#f6f1df'); m.lathe(Y - 3.5, 0, 9.2, [(1.0, -3), (.85, 12), (.95, 17), (1.1, 17.4), (.7, 17.4)], 12 if far < 2 else 6, '#a8654a'); return m


def shed(far):
    """where the leaf is weighed: posts, an iron roof, a beam with a round scale, sacks and full baskets on a bench"""
    m = M(9); m.l = far
    for x in (-3, 0, 3):
        for z in (-2, 2): m.box(x, -.8, z, .16, 3.4, .16, WOOD)
    roof(m, -3.2, 3.2, -2.2, 2.2, 2.55, 1.15, '#8f9a94', over=.6, ribs=.7); m.box(0, 2.3, 0, 6.2, .16, .16, WOOD, under=True); m.limb((-1.3, 2.3, 0), (-1.3, 1.86, 0), .02, .02, IRON, 4); m.lathe(-1.3, 1.62, -.07, [(.02, 0), (.27, 0), (.27, .10), (.02, .10)], 14 if far == 0 else 8, '#f1eee4', axis=(0, 0, 1)); m.box(-1.3, 1.60, -.09, .03, .22, .02, RED); m.limb((-1.3, 1.36, 0), (-1.3, 1.12, 0), .02, .02, IRON, 4); basket(m, -1.3, .52, 0, .30)
    m.box(1.4, .0, 1.1, 2.6, .7, .8, WOOD); [basket(m, x, .7, 1.1, .28) for x in (.6, 1.4, 2.2)]; r = np.random.default_rng(3)
    for i in range(8): m.blob(-2.4 + (i % 4) * .72, .30 + (i // 4) * .46, 1.35 - (i % 2) * .1, .40, .32, .30, mix('#c9b283', '#a88f62', r.random()), 8 if far == 0 else 5, yaw=r.uniform(-.5, .5))
    return m


def basket(m, x, y, z, r, full=True):
    m.lathe(x, y, z, [(r * .66, 0), (r * .92, r * 1.0), (r * 1.0, r * 1.75), (r * .9, r * 1.72)], (12, 8, 5)[m.l], '#b98d55')
    if m.l == 0: m.ring(x, y + r * 1.72, z, r * .98, .025, 14, '#8a6438', axis=(0, 1, 0)); m.ring(x, y + r * .95, z, r * .93, .018, 14, '#8a6438', axis=(0, 1, 0))
    if full: m.blob(x, y + r * 1.72, z, r * .86, r * .42, r * .86, '#7fa83c', (10, 6, 5)[m.l])


def picker(far, col, scarf, seed):
    """a woman who plucks tea: bent a little over the bush before her (−z), a cloth over her hair, a basket hung from her brow down her back"""
    m = M(seed); m.l = far; n = (9, 6, 5)[far]; SK = '#7a4e36'; m.lathe(0, 0, 0, [(.27, 0), (.25, .35), (.21, .78), (.19, .92)], n, mix(col, '#2a2a30', .35)); m.surf(lambda u, v: (lambda c, s: ((.20 + .02 * math.sin(v * 3)) * c * (1 - .18 * v), .86 + .56 * v, .15 * s * (1 - .1 * v) - .17 * v))(math.cos(-u * 6.283), math.sin(-u * 6.283)), n, 3, col)
    m.blob(0, 1.44, -.17, .17, .09, .12, col, n); m.blob(0, 1.63, -.24, .105, .13, .115, SK, n); m.blob(0, 1.665, -.205, .128, .135, .135, scarf, n); m.surf(lambda u, v: (.15 * (u * 2 - 1) * (1 + .4 * v), 1.62 - .34 * v, -.08 + .02 * v), 2, 2, scarf, both=True)
    m.limb((-.13, 1.72, -.24), (-.16, 1.32, .16), .012, .012, '#c9a877', 4); m.limb((.13, 1.72, -.24), (.16, 1.32, .16), .012, .012, '#c9a877', 4); basket(m, 0, .82, .30, .27)
    for s in (-1, 1): m.limb((s * .19, 1.40, -.17), (s * .25, 1.13, -.36), .055, .045, col, n - 2); m.limb((s * .25, 1.13, -.36), (s * .13, .97, -.62), .042, .032, SK, n - 2); m.blob(s * .12, .965, -.65, .04, .035, .055, SK, 5)
    return m


def lorry(far):
    """the estate's lorry: a round-nosed cab in green and cream, a load of sacks tied down high; −z ahead"""
    m = M(11); m.l = far; C = '#2f7a5a'; m.box(0, .62, .2, 1.0, .28, 7.0, IRON, under=True); m.box(0, .95, -2.55, 2.1, .95, 1.5, C); m.surf(lambda u, v: (1.05 * math.cos(math.pi * (1 - u)) * (1 - .06 * v), .85 + .95 * v, -3.28 - .42 * math.sin(math.pi * u) * (1 - .35 * v)), 10, 2, C, both=True); m.box(0, 1.72, -3.3, 1.9, .10, .7, C)
    m.box(0, 1.9, -2.05, 2.05, .95, 1.35, CREAM); m.box(0, 1.98, -2.74, 1.8, .66, .05, GLASS, gloss=.8); [m.box(s * 1.04, 2.0, -2.1, .04, .6, .9, GLASS, gloss=.8) for s in (-1, 1)]; m.box(0, 2.85, -2.05, 2.2, .1, 1.6, C); [m.blob(s * .68, 1.28, -3.62, .15, .15, .08, '#fff4cf', 8) for s in (-1, 1)]; m.box(0, .9, -3.72, .9, .62, .06, '#c9cdca'); m.box(0, .62, -3.85, 2.2, .18, .14, '#c9cdca')
    m.box(0, 1.05, 1.35, 2.3, .14, 4.9, WOOD, under=True); [m.box(s * 1.12, 1.19, 1.35, .07, .75, 4.9, '#d9b04a' if 0 else C) for s in (-1, 1)]; m.box(0, 1.19, 3.78, 2.3, .75, .07, C); r = np.random.default_rng(6)
    for lv in range(3):
        for i in range(5 - lv):
            for j in range(3 if lv < 2 else 2): m.blob((j - (1 if lv < 2 else .5)) * .72, 1.5 + lv * .5, -.55 + lv * .45 + i * .92, .42, .33, .50, mix('#cbb485', '#a48b5e', r.random()), (8, 5, 4)[far], yaw=r.uniform(-.2, .2))
    for z in (-2.7, 2.3):
        for s in (-1, 1): m.lathe(s * 1.0 - .15, .5, z, [(.03, 0), (.3, .02), (.5, .04), (.5, .28), (.3, .3), (.03, .3)], 16 if far == 0 else 8, '#26282a', axis=(1, 0, 0)); m.blob(s * 1.16, .5, z, .05, .2, .2, '#c9cdca', 7)
    return m


def teapot(far):
    """a teapot as big as a house, white with a blue band, its cup beside it: the planters' joke at the viewpoint"""
    m = M(12); m.l = far; n = (30, 16, 9)[far]; m.lathe(0, -.6, 0, [(3.4, 0), (3.4, .9), (3.0, 1.0), (.02, 1.02)], n, '#a59a88'); W_ = '#f6f4ec'; B = '#2c5aa0'
    m.lathe(0, .4, 0, [(1.35, 0, B), (1.45, .22, W_), (2.25, .9, W_), (2.62, 1.7, W_), (2.66, 1.95, B), (2.60, 2.35, B), (2.52, 2.55, W_), (2.0, 3.3, W_), (1.35, 3.75, W_), (1.30, 3.86, B), (1.45, 3.92, B)], n, W_, gloss=.6); m.lathe(0, 4.30, 0, [(1.38, 0, W_), (1.1, .34, W_), (.55, .60, W_), (.16, .68, B), (.16, .80, B), (.34, 1.0, B), (.22, 1.22, B), (.02, 1.28, B)], n, W_, gloss=.6)
    for i in range((12, 7, 4)[far]):
        k = (12, 7, 4)[far]; f = lambda t: (-2.2 - 2.1 * t, 1.75 + 2.25 * t ** 1.5 + .35 * math.sin(t * 6), 0); a, b = f(i / k), f((i + 1) / k); q = i / k; m.limb(a, b, .62 - .34 * q, .62 - .34 * (q + 1 / k), W_ if i < k - 1 else B, max(6, n // 3))
        g = lambda t: (2.0 + 1.85 * math.sin(math.pi * t) * (1.1 - .25 * t), 1.55 + 1.85 * t, 0); a, b = g(i / k), g((i + 1) / k); m.limb(a, b, .24, .24, B, max(6, n // 3))
    if far < 2: [m.blob(2.63 * math.sin(a) * (1 if 1 else 0), 1.55, -2.63 * math.cos(a), .16, .22, .05, '#4f8a4a', 6, yaw=-a) for a in np.linspace(0, 6.28, 25)[:-1]]
    return m


def langurs(far):
    """three purple-faced monkeys on a wall: grey-brown, pale whiskers, long tails hanging"""
    m = M(13); m.l = far; n = (10, 6, 5)[far]
    for x, z, k, yaw, y in ((-.95, 0, 1., .3, 0), (.15, .05, .78, -.4, 0), (1.0, -.02, 1.1, .1, 0)):
        c, s = math.cos(yaw), math.sin(yaw); T = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); F, D = '#6e5f55', '#4a3f3a'; m.blob(*T(0, .30, .02), .17 * k, .27 * k, .16 * k, F, n, yaw); m.blob(*T(0, .47, -.03), .13 * k, .15 * k, .12 * k, '#8a7a6c', n, yaw); m.blob(*T(0, .66, -.07), .12 * k, .115 * k, .115 * k, F, n, yaw); m.blob(*T(0, .635, -.145), .075 * k, .075 * k, .06 * k, '#3a2d38', n, yaw)
        for q in (-1, 1): m.blob(*T(q * .10, .625, -.09), .055 * k, .085 * k, .05 * k, '#e6dfd0', n, yaw); m.limb(T(q * .12, .50, -.06), T(q * .10, .14, -.24), .045 * k, .032 * k, D, 6); m.limb(T(q * .11, .16, .0), T(q * .13, .24, -.24), .075 * k, .05 * k, F, 6); m.limb(T(q * .13, .24, -.24), T(q * .12, .02, -.27), .042 * k, .034 * k, D, 6); far == 0 and m.blob(*T(q * .035, .665, -.196), .013, .013, .01, '#e8b24a', 5)
        Q = [T(.02, .12, .16), T(.06, -.1, .27), T(.05, -.45, .30), T(.10, -.78, .26)]; [m.limb(a, b, .028 * k, .026 * k, F, 5) for a, b in zip(Q, Q[1:])]
    return m


# ------------------------------------------------------------------------------------------------------------ the garden
def hotel(far):
    """the hill club grown to a hotel: long, cream over red brick, black timber in its gables, tall chimneys, a glazed verandah, a clock over the door; its front −z, 58 m"""
    m = M(15); m.l = far; L, D = 46, 12; TI = '#a24a34'; m.box(0, -1.4, 0, L + .6, 1.6, D + .6, '#8a7f70'); m.box(0, .2, 0, L, 3.4, D, BRICK); m.box(0, 3.6, 0, L, 3.2, D, CREAM); m.box(0, 3.5, 0, L + .3, .22, D + .3, WHITE); roof(m, -L / 2, L / 2, -D / 2, D / 2, 6.8, 5.0, TI, over=.7, gable=CREAM)
    def beams(x, z, w, y0, y1, step, s=-1):
        if far > 1: return
        k = round(w / step); [m.box(x - w / 2 + w * i / k, y0, z + s * .05, .2, y1 - y0, .10, TIMBER) for i in range(k + 1)]; [m.box(x, y, z + s * .06, w + .2, .2, .10, TIMBER) for y in (y0, (y0 + y1) / 2 if y1 - y0 > 2.4 else y0, y1 - .2)]
    beams(0, -D / 2, L, 3.7, 6.75, 2.3); beams(0, D / 2, L, 3.7, 6.75, 2.3, 1)
    for i, x in enumerate(np.linspace(-L / 2 + 2.3, L / 2 - 2.3, 10)): win(m, x, 4.35, -D / 2 - .06, 1.5, 1.6, WHITE, (3, 3)); win(m, x, 1.2, D / 2, 1.5, 1.7, WHITE, (3, 3), s=1); win(m, x, 4.35, D / 2 + .06, 1.5, 1.6, WHITE, (3, 3), s=1)
    def gable(x, w, d, h, rise):      # a cross wing that comes forward
        z = -D / 2 - d; m.box(x, -1.4, -D / 2 - d / 2, w, 5.0, d, BRICK); m.box(x, 3.6, -D / 2 - d / 2, w, h - 3.6, d, CREAM); roof(m, x - w / 2, x + w / 2, z, 0, h, rise, TI, over=.65, gable=CREAM, along='z'); beams(x, z, w, 3.7, h, w / 5)
        if far < 2:      # (the timbers in the gable itself)
            for i in range(1, 6): q = -w / 2 + w * i / 6; t = rise * (1 - abs(q) / (w / 2)); m.box(x + q, h, z - .05, .18, max(.1, t - .15), .10, TIMBER)
            m.box(x, h + rise * .42, z - .06, w * .56, .18, .10, TIMBER)
        win(m, x, 1.0, z, 3.0, 2.1, WHITE, (5, 4)); win(m, x, 4.4, z - .06, 2.4, 1.8, WHITE, (4, 3)); win(m, x, h + .35, z - .06, 1.0, 1.0, WHITE, (2, 2))
    gable(-18.5, 8.6, 3.4, 7.6, 5.4); gable(18.5, 8.6, 3.4, 7.6, 5.4); gable(0, 7.4, 4.6, 8.2, 5.0)
    m.box(0, .2, -D / 2 - 4.72, 2.3, 3.0, .2, GREEN); m.box(0, 3.3, -D / 2 - 5.6, 4.4, .25, 2.2, WHITE, under=True); [m.box(s * 1.9, -.2, -D / 2 - 6.5, .24, 3.6, .24, WHITE) for s in (-1, 1)]
    for sg in (-1, 1):      # the glazed verandahs between the wings
        x = sg * 8.9; w = 9.6; m.box(x, -.9, -D / 2 - 1.5, w, 1.8, 3.0, BRICK); m.box(x, .9, -D / 2 - 1.5, w, 1.75, 2.9, GLASS, gloss=.7); m.quad(*[(x - w / 2 - .2, 2.6, -D / 2 - 3.25), (x - w / 2 - .2, 3.5, -D / 2), (x + w / 2 + .2, 3.5, -D / 2), (x + w / 2 + .2, 2.6, -D / 2 - 3.25)], '#dfe5e0', both=True); [m.box(x - w / 2 + w * i / 8, .85, -D / 2 - 3.0, .12, 1.85, .10, WHITE) for i in range(9)] if far < 2 else 0; m.box(x, 1.75, -D / 2 - 3.01, w, .08, .08, WHITE)
    for x in (-21, -11.5, 6.8, 14.2): m.box(x, 8, 1.2, 1.5, 6.4, 1.1, BRICK); m.box(x, 14.3, 1.2, 1.8, .3, 1.4, '#c98a6a'); far < 2 and [m.lathe(x + s * .4, 14.6, 1.2, [(.2, 0), (.16, .7), (.2, .75)], 8, '#b5694a') for s in (-1, 1)]
    m.box(0, 11.7, -4.4, 2.6, 3.4, 2.6, WHITE); m.lathe(0, 13.4, -5.74, [(.02, 0), (.92, 0), (.92, .08), (.02, .1)], 18, '#fbf8ee', axis=(0, 0, -1)); m.box(.0, 13.4, -5.88, .08, .68, .04, TIMBER); m.box(.24, 13.36, -5.88, .5, .08, .04, TIMBER); m.lathe(0, 15.1, -4.4, [(2.05, 0), (1.0, 1.4), (.35, 2.7), (.03, 4.3)], 4 if 0 else 8, '#6d7f78'); m.box(0, 19.2, -4.4, .06, 2.3, .06, '#c9cdca'); return m


def hedge(far, L=4.0, h=1.15, w=.95):
    """four metres of clipped box, laid end to end"""
    m = M(17); m.l = far; r = np.random.default_rng(17); n = (12, 4, 1)[far]; G = ['#4c6024', '#566a2a', '#435620']; f = lambda x, y, z: (x, y + .025 * math.sin(x * 5 + z * 9), z + .03 * math.sin(x * 7 + y * 6))
    for i in range(n):
        a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; c = G[i % 3]
        for s in (-1, 1): q = [f(a, -.5, s * w / 2), f(b, -.5, s * w / 2), f(b, h, s * w / 2 * .94), f(a, h, s * w / 2 * .94)]; m.quad(*(q if s > 0 else q[::-1]), mix(c, '#203a14', .25))
        q = [f(a, h, w / 2 * .94), f(b, h, w / 2 * .94), f(b, h, -w / 2 * .94), f(a, h, -w / 2 * .94)]; m.quad(*q, mix(c, '#8aa84a', .22))
    for s in (-1, 1): q = [(s * L / 2, -.5, -w / 2), (s * L / 2, -.5, w / 2), (s * L / 2, h, w / 2 * .94), (s * L / 2, h, -w / 2 * .94)]; m.quad(*(q if s < 0 else q[::-1]), G[0], both=True)
    return m


def topiary(far, kind):
    """clipped yew: a cone, three balls one on another, a bird"""
    m = M(19); m.l = far; n = (16, 9, 6)[far]; G, G2 = '#365a26', '#4a7030'
    if kind == 0: m.lathe(0, -.3, 0, [(1.05, 0), (1.12, .5, G), (.8, 1.7, G2), (.38, 3.1, G2), (.04, 3.9, G2)], n, G)
    elif kind == 1: m.limb((0, -.3, 0), (0, 3, 0), .09, .07, TIMBER, 6); [m.blob(0, y, 0, r, r * .92, r, mix(G, G2, i / 2), n) for i, (y, r) in enumerate(((.85, .95), (2.25, .70), (3.3, .46)))]
    else: m.lathe(0, -.3, 0, [(1.0, 0), (1.0, 1.2), (.75, 1.6), (.02, 1.75)], n, G); m.blob(0, 1.75, 0, .62, .52, 1.0, G2, n); m.blob(0, 2.55, -.85, .27, .32, .34, G2, n); m.limb((0, 1.95, -.7), (0, 2.5, -.85), .24, .18, G2, 8); m.limb((0, 1.9, .75), (0, 2.75, 1.5), .30, .12, G, 7); m.limb((0, 2.52, -1.1), (0, 2.45, -1.4), .08, .01, G, 5)
    return m


def roses(far, c1, c2):
    """a round-ended bed 5 × 1.8 m, edged in stone, thick with roses"""
    m = M(21); m.l = far; r = np.random.default_rng(21); m.box(0, -.25, 0, 5.0, .40, 1.8, '#c2b7a4'); m.box(0, .10, 0, 4.7, .10, 1.5, '#4a3626'); n = (26, 14, 6)[far]
    for i in range(n): x, z = r.uniform(-2.1, 2.1), r.uniform(-.55, .55); h = r.uniform(.42, .68); m.blob(x, h * .62, z, .34, .36, .32, '#3a5c26', (7, 5, 4)[far]); [m.blob(x + r.uniform(-.24, .24), h + r.uniform(-.12, .16), z + r.uniform(-.24, .24), .095, .08, .095, c1 if r.random() < .6 else c2, 5) for _ in range((5, 2, 1)[far])]
    return m


def fountain(far):
    m = M(23); m.l = far; n = (32, 18, 10)[far]; S1 = '#c8beac'; m.lathe(0, -.6, 0, [(5.0, 0), (5.0, 1.1), (4.55, 1.1), (4.5, .75)], n, S1); m.lathe(0, .12, 0, [(4.52, 0), (.01, .01)], n, '#7fa2a6', gloss=.9); m.lathe(0, -.2, 0, [(.8, 0), (.45, .5), (.36, 1.5), (.5, 1.7), (1.7, 2.05), (1.75, 2.2), (.4, 2.1), (.26, 2.9), (.36, 3.05), (.95, 3.3), (.95, 3.4), (.1, 3.4), (.05, 3.9)], n // 2, S1); return m


def pond(far):
    """a garden pond with a stone rim, lilies in flower"""
    m = M(29); m.l = far; n = (40, 22, 12)[far]; i0 = len(m.V); m.lathe(0, -.5, 0, [(6.2, 0), (6.2, .72), (5.7, .74), (5.65, .56)], n, '#b9ae9b'); m.lathe(0, .02, 0, [(5.7, 0), (.02, .01)], n, '#5d8488', gloss=.9); r = np.random.default_rng(4)
    for i in range((26, 16, 7)[far]):
        a, d = r.uniform(0, 6.283), 5.0 * math.sqrt(r.uniform(.05, 1)); x, z, s = math.cos(a) * d, math.sin(a) * d, r.uniform(.26, .46); m.lathe(x, .055, z, [(s, 0), (s * .5, .015), (.01, .02)], (9, 6, 5)[far], '#4f7f38')
        if r.random() < .45: m.blob(x + .1, .16, z, .13, .12, .13, ('#f3c6d6', '#f6f2ea')[i % 2], 6)
    for i in range(i0, len(m.V)): m.V[i] = m.V[i] * np.array((1.35, 1, .8))
    return m


def washing(far):
    """twelve metres of washing on a line: long plain cloths in clear colours"""
    m = M(31); m.l = far; C = ['#d9a23a', '#c4452f', '#f1eee4', '#2f7f86', '#b8336a', '#6f9a4a', '#e8c9a0', '#5b6fae']; [m.box(x, -.6, 0, .09, 2.7, .09, WOOD) for x in (-6, 0, 6)]; far < 2 and [m.limb((x, 2.02, 0), (x + 6, 2.02, 0), .012, .012, '#8a8478', 3) for x in (-6, 0)]; r = np.random.default_rng(5); x = -5.6
    i = 0
    while x < 5.2:
        w = r.uniform(.7, 1.5); L = r.uniform(.8, 1.55); c = C[i % 8]; i += 1
        if abs(x + w / 2) > .3 + w / 2 or 1: m.surf(lambda u, v: (x + w * u, 2.0 - L * v, .10 * math.sin(u * 5 + i) * v + .10 * v), (6, 3, 1)[far], 3 if far < 2 else 1, c, both=True)
        x += w + r.uniform(.08, .25)
    return m


def ropeway(far):
    """the wire the leaf goes down on: a trestle on each side of the road, two cables between, sacks and baskets riding on them; along x, the road under its middle"""
    m = M(35); m.l = far; X = 27; T = 13.5; n = (14, 8, 4)[far]; cab = lambda x, z: T - .1 - 2.2 * (1 - (x / X) ** 2) if abs(x) <= X else T - .1 + (abs(x) - X) * .22 * (1 if x > 0 else -1)
    for s in (-1, 1):
        for z in (-1.5, 1.5): m.limb((s * X - 1.5, -9, z * 1.7), (s * X, T, z * .8), .20, .14, TIMBER, 6); m.limb((s * X + 1.5, -9, z * 1.7), (s * X, T, z * .8), .20, .14, TIMBER, 6)
        m.box(s * X, T - .2, 0, .35, .4, 3.6, TIMBER, under=True); [m.box(s * X, y, 0, 1.0 + (T - y) * .13, .16, 2.6 + (T - y) * .12, WOOD, under=True) for y in (2, 6, 10)] if far < 2 else 0; [m.lathe(s * X, T + .30, z, [(.02, -.08), (.42, -.08), (.36, 0), (.42, .08), (.02, .08)], 12 if far == 0 else 7, IRON, axis=(0, 0, 1)) for z in (-1.15, 1.15)]
    for z in (-1.15, 1.15):
        P_ = [(x, cab(x, z), z) for x in np.linspace(-X, X, n + 1)] + [(X + 34, cab(X + 34, z), z)]; P_ = [(-X - 34, cab(-X - 34, z), z)] + P_; [m.limb(a, b, .035 if far < 2 else .06, .035 if far < 2 else .06, '#2e3033', 4) for a, b in zip(P_, P_[1:])]
    for i, (x, z) in enumerate(((-21, -1.15), (-12.5, 1.15), (-4, -1.15), (5.5, 1.15), (13, -1.15), (21.5, 1.15))):
        y = cab(x, z); m.limb((x, y, z), (x, y - 1.0, z), .03, .03, IRON, 4); m.blob(x, y + .05, z, .12, .10, .06, IRON, 6)
        if i % 2: basket(m, x, y - 2.0, z, .55)
        else: m.blob(x, y - 1.6, z, .50, .68, .46, ('#cbb485', '#d9c79a')[i // 2 % 2], (10, 6, 5)[far]); m.box(x, y - 1.95, z, .92, .10, .86, '#a43a2c')
    return m


def walk(far):
    """four metres of a raked gravel walk, 5 m wide, a stone edge at each side"""
    m = M(33); m.l = far; m.box(0, -.4, 0, 4.02, .46, 5.0, '#cdbd9c'); [m.box(0, -.4, s * 2.56, 4.02, .50, .16, '#b0a592') for s in (-1, 1)]; return m


def gate(far):
    """white gate posts with lamps, two leaves of iron standing open, for the garden's entrance; 9 m"""
    m = M(25); m.l = far
    for s in (-1, 1): m.box(s * 4.6, -.6, 0, 1.0, 3.6, 1.0, WHITE); m.box(s * 4.6, 3.0, 0, 1.3, .22, 1.3, '#d8d3c6'); m.lathe(s * 4.6, 3.2, 0, [(.14, 0), (.10, .3), (.30, .45), (.34, .8), (.12, 1.05), (.02, 1.2)], 8, '#2f4a40'); m.blob(s * 4.6, 3.83, 0, .20, .20, .20, '#fff0c4', 8); [m.box(s * 4.05, .1, .3 + .28 * i, .05, 1.8 + .25 * math.sin(i / 11 * 3.14), .05, '#2f4a40') for i in range(12 if far == 0 else 5)]; [m.box(s * 4.05, y, 1.9, .06, .07, 3.3, '#2f4a40') for y in (.35, 1.5)]
    return m


def stall(far):
    """a table of the hill country's vegetables under a striped awning: carrots, leeks, cabbages, beets in heaps"""
    m = M(27); m.l = far; [m.box(x, -.5, z, .1, 2.9 if z < 0 else 3.3, .1, WOOD) for x in (-1.9, 1.9) for z in (-.9, 1.0)]; n = 8
    for i in range(n): a, b = -2.2 + 4.4 * i / n, -2.2 + 4.4 * (i + 1) / n; m.quad((a, 2.3, -1.5), (a, 2.85, 1.2), (b, 2.85, 1.2), (b, 2.3, -1.5), ('#c4452f', '#f1eee4')[i % 2], both=True); m.quad((a, 2.05, -1.5), (a, 2.3, -1.5), (b, 2.3, -1.5), (b, 2.05, -1.5), ('#c4452f', '#f1eee4')[i % 2], both=True)
    r = np.random.default_rng(9)
    for k, (y, z) in enumerate(((.55, -.75), (.85, -.1), (1.15, .55))): m.box(0, y - .1 - .5, z, 3.8, .6, .64, WOOD)
    for k, (y, z) in enumerate(((.55, -.75), (.85, -.1), (1.15, .55))):
        for i in range(4):
            c, rr = [('#e07a22', .10), ('#8ab04a', .17), ('#a02c50', .11), ('#e8e4cf', .12), ('#d83a28', .09), ('#5d8a3a', .16)][(i + k * 2) % 6]
            for _ in range((9, 4, 2)[far]): m.blob(-1.4 + i * .94 + r.uniform(-.32, .32), y + rr * .7 + r.uniform(0, .14), z + r.uniform(-.2, .2), rr * (1, 1.4, 2)[far], rr * .9 * (1, 1.4, 2)[far], rr * (1, 1.4, 2)[far], c, (6, 5, 4)[far])
    return m


def teastrip(far, L=16.4):
    """Two rows of clipped tea along the road, for phones: there the engine's own bushes don't grow (gardens.py sets them out, the engine leaves them away: noPlace)"""
    m = M(97 + far); m.l = far; n = (22, 14, 8)[far]; k = (6, 5, 4)[far]
    for z0, sh in ((0, 0), (-1.95, 1.3)):
        def f(u, v):
            x = (u - .5) * L; a = math.pi * v; e = 1 - .30 * max(0, math.cos((x + sh) * 2 * math.pi / 2.75)) ** 6; s = max(0, math.sin(a)); return x, (-1.2 if v in (0, 1) else .95 * s ** .4 * e + .05 * math.sin(x * 1.7 + sh)), z0 - math.cos(a) * .74 * (.82 + .18 * e)
        def c(u, v): s = max(0, math.sin(math.pi * v)); x = (u - .5) * L; g = max(0, math.cos((x + sh) * 2 * math.pi / 2.75)) ** 6; return mix('#23401c', mix('#5f8f30', '#7fa83a', .5 + .5 * math.sin(x * 2.3 + sh)), min(1, s * 1.25) * (1 - .45 * g))
        m.surf(f, n, k, c)
    return m


LANTANA = ('#e8762c', '#f0b83a', '#d8487a', '#f3e6c4')


def shrub(far):
    """a mound of lantana in flower, its foot deep in the ground: at the inside of a bend, beside a brook, round a wall's end"""
    m = M(61); m.l = far; r = np.random.default_rng(61); n = (9, 6, 5)[far]
    for i in range((9, 6, 4)[far]):
        a = i * 2.4; d = .95 * math.sqrt(i / 9); w = r.uniform(.62, .9) * (1, 1.1, 1.3)[far]; m.blob(math.cos(a) * d * 1.7, r.uniform(.05, .3), math.sin(a) * d, w, r.uniform(.6, .85), w * .9, mix('#2f5320', '#567d2c', r.uniform(0, 1)), n, a)
    m.box(0, -2.2, 0, 2.6, 2.4, 1.7, '#2b4a1e')
    for i in range((90, 26, 0)[far]):
        a, e = r.uniform(0, 6.28), r.uniform(.15, 1.3); m.blob(math.cos(a) * math.cos(e) * 2.15, .15 + math.sin(e) * .85, math.sin(a) * math.cos(e) * 1.45, .055 * (1, 2, 1)[far], .045, .055 * (1, 2, 1)[far], LANTANA[i % 4], 5)
    return m


def creeper(far, bloom='#c8397a', seed=63):
    """bougainvillea that hangs over a parapet and down a leaning wall: its top at 0, the wall leans out half a metre for every metre down (towards −z)"""
    m = M(seed); m.l = far; r = np.random.default_rng(seed); q = r.uniform(0, 6.28, 5); deep = lambda x: (3.6 + 1.2 * math.sin(x * 4 + q[0]) + .7 * math.sin(x * 11 + q[1])) * (1 - .55 * x * x)
    def f(u, v):
        x = 2 * u - 1; y = .35 - (deep(x) + .35) * v; e = min(1, 5 * min(u, 1 - u), 6 * v + .15, 5 * (1 - v)); return x * 3.7 + .16 * math.sin(v * 9 + q[2]), y, .25 - .5 * max(0, -y - .7) - e * (.62 + .20 * math.sin(x * 13 + v * 7 + q[3]) + .16 * math.sin(x * 23 - v * 15 + q[4]))
    m.surf(f, (18, 10, 5)[far], (10, 6, 3)[far], lambda u, v: mix('#2f5420', '#6b9238' if math.sin(u * 31 + q[1]) * math.sin(v * 17 + q[2]) < .15 else bloom, .5 + .5 * math.sin(u * 47 + v * 29 + q[3])), both=True)
    for i in range((60, 24, 7)[far]):
        u, v = r.uniform(.04, .96), r.uniform(.03, .95); x, y, z = f(u, v); w = r.uniform(.15, .27) * (1, 1.5, 2.4)[far]; m.blob(x, y, z - .05, w * 1.3, w, w * .6, mix(bloom, '#ffd0e2' if seed == 63 else '#ffe0a0', r.uniform(0, .5)), (6, 5, 4)[far])
    return m


def kites(far):
    """seven paper kites on their strings over a slope, tails in the wind; the children who fly them stand below (gardens.py)"""
    m = M(67); m.l = far; r = np.random.default_rng(67); C = ['#e0452f', '#f0b23a', '#2f7fb8', '#f4f1e8', '#8a4a9a', '#3a9a6a', '#e87a2c']
    for i in range(7):
        x, y, z = -26 + 8.6 * i + r.uniform(-2, 2), (17, 27, 21, 34, 24, 30, 19)[i], r.uniform(-9, 9); s = 1.7 + .5 * (i % 3); c, d = C[i], C[(i + 3) % 7]; T, B, L, R, O = (x, y + s, z + .3 * s), (x, y - 1.35 * s, z - .3 * s), (x - s, y, z), (x + s, y, z), (x, y, z - .22 * s)
        for a, b, col in ((T, R, c), (R, B, d), (B, L, c), (L, T, d)): m.tri(a, b, O, col, both=True)
        p = B
        for j in range((9, 5, 3)[far]):
            q = (p[0] + .55 * math.sin(j * 1.3 + i) + .35, p[1] - (.62, 1.1, 1.8)[far], p[2] + .3); m.limb(p, q, .03, .03, '#f4f1e8', 4); m.tri((q[0] - .3, q[1] + .1, q[2]), (q[0] + .3, q[1] - .12, q[2]), (q[0], q[1] + .22, q[2]), C[(i + j) % 7], both=True); p = q
        g = (-7 + 2.3 * i, 1.1, 0); Q = [tuple(g[k] + (O[k] - g[k]) * t - (2.2 * math.sin(math.pi * t) if k == 1 else 0) for k in range(3)) for t in np.linspace(0, 1, (9, 5, 3)[far])]; [m.limb(a, b, .012, .012, '#e8e4d6', 3) for a, b in zip(Q, Q[1:])]
    return m


FONT = {'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'], 'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'], 'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'], 'C': ['01111', '10000', '10000', '10000', '10000', '10000', '01111'], 'O': ['01110', '10001', '10001', '10001', '10001', '10001', '01110'], 'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'], 'N': ['10001', '11001', '11001', '10101', '10011', '10011', '10001'], 'R': ['11110', '10001', '10001', '11110', '10100', '10010', '10001'], 'Y': ['10001', '10001', '01010', '00100', '00100', '00100', '00100']}


def letters(ch):
    """one white letter, eight metres high, on two posts: they stand on a hillside of tea, each on its own piece of ground"""
    def f(far):
        m = M(71); m.l = far; c = 1.15; G = FONT[ch]
        for j, row in enumerate(G):
            i = 0
            while i < 5:
                if row[i] == '0': i += 1; continue
                k = i
                while k < 5 and row[k] == '1': k += 1
                m.box(-((i + k) / 2 - 2.5) * c, 1.0 + (6 - j) * c, 0, (k - i) * c, c, .34, '#f6f4ec', under=True); i = k
        far < 2 and [m.box(x, -3, .3, .2, 5, .2, '#6a5a48') for x in (-1.8, 1.8)]; return m
    return f


KIT = {'nu_shrub': shrub, 'nu_creeper': creeper, 'nu_creeperb': lambda f: creeper(f, '#e8862c', 64), 'nu_kites': kites, **{f'nu_letter{c.lower()}': letters(c) for c in 'TEACOUNRY'}, 'nu_teastrip': teastrip, 'nu_loco': loco, 'nu_coach': lambda f: coach(f, 31), 'nu_coachb': lambda f: coach(f, 47), 'nu_viaduct_ashlar': viaduct, 'nu_portalstack_ashlar': portal, 'nu_halt': halt, 'nu_factory': factory, 'nu_shed': shed, 'nu_pickera': lambda f: picker(f, '#c4452f', '#e8b23a', 41), 'nu_pickerb': lambda f: picker(f, '#2f7f86', '#f1eee4', 42), 'nu_pickerc': lambda f: picker(f, '#d98a2a', '#b8336a', 43), 'nu_pickerd': lambda f: picker(f, '#7a4a9a', '#f0c4a0', 44),
       'nu_lorry_truck': lorry, 'nu_teapot': teapot, 'nu_langurs': langurs, 'nu_hotel': hotel, 'nu_hedge': hedge, 'nu_coneyew': lambda f: topiary(f, 0), 'nu_ballyew': lambda f: topiary(f, 1), 'nu_birdyew': lambda f: topiary(f, 2), 'nu_rosesred': lambda f: roses(f, '#c42a48', '#e8708a'), 'nu_rosesgold': lambda f: roses(f, '#f0b23a', '#f6ead0'), 'nu_fountain': fountain, 'nu_gate': gate, 'nu_pond': pond, 'nu_washing': washing, 'nu_walk': walk, 'nu_ropeway': ropeway, 'nu_vegstall': stall}

if __name__ == '__main__':
    os.makedirs(os.path.dirname(OUT), exist_ok=True); A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    json.dump({'format': json.load(open(os.path.join(W.ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Tea Country’s own models: tools/nuwaraeliya/kit.py', 'assets': A}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':')); import gzip; print(os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), mtime=0)) // 1024, 'zipped', {k: v['triangles'] for k, v in A.items() if 'lod2' not in k})
