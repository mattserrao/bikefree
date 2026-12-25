"""Venetian forms for the kits: windows and arches of three centuries, balconies, tiled roofs, funnel chimneys, domes. A front looks along −z and stands at z 0; y 0 is the pavement (2 m of wall go on below it into the water). Metres. Built on tools/pittsburgh_kit.py's M.
A thing's painted parts (V.paint) take the scene's colour."""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
from paris.street_kit import tint
ISTRIA, ISTRIA2, MARBLE, BRICK, BRICK2, TILE, TILE2, LEAD, GLASS, LIT, IRON, WOOD, GOLD, ALGA = '#ece5d6', '#d6ccb8', '#f3ede1', '#b5694a', '#a35a40', '#c0714a', '#a85c3c', '#a9b3b8', '#2f3f49', '#ffb562', '#2c2f31', '#6b4a30', '#d9a93c', '#4d5a40'
DEEP = -2.4


class V(M):
    def lathe(s, x, y, z, prof, seg, col, glow=0, gloss=0, axis=None): super().lathe(x, y, z, [(float(q[0]), float(q[1]), *q[2:]) for q in prof], seg, col, glow, gloss, axis)
    fine = 200      # steps to the metre
    def pack(s):      # (a scale that divides 1/50 m: what repeats, repeats to the number, and zips to nearly nothing)
        import pittsburgh_kit as pk; big = np.abs(np.array(s.V)).max(); q = min(s.fine, max(50, int(32000 / big) // 50 * 50)); k = s.V; s.V = [*k]; d = super().pack(); f = d['s']
        if f != q: V = np.array(k); d['s'] = q; d['p'] = pk.b64(np.concatenate([np.round(V * q), np.zeros((len(V), 1))], 1).astype(np.int16))
        return d
    flat = False      # (a far model: a thin box is its front alone)
    def box(s, x, y, z, w, h, d, col, *a, **k):
        if s.flat and d <= .42 and h > .1 and not a and not k: s.F(x - w / 2, x + w / 2, y, y + h, z - d / 2, col)
        elif s.flat and h <= .1 and d <= .42: return
        else: super().box(x, y, z, w, h, d, col, *a, **k)
    def paint(s, fn): k = len(s.K); fn(); s.K[k:] = [(a, 255, c, d) for a, b, c, d in s.K[k:]]
    def F(s, x0, x1, y0, y1, z, col, glow=0, gloss=0): s.quad((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), col, glow, gloss)
    def grad(s, a, b, c, d, lo, hi, glow=0, up=0):      # a wall darker at its foot; up: how much light it takes from the lamps below it
        i = len(s.C); s.quad(a, b, c, d, hi, glow); s.C[i] = rgb(lo); s.C[i + 1] = rgb(lo)
        if up: s.K[i] = s.K[i + 1] = (round(255 * up), 0, 0, 0); s.K[i + 2] = s.K[i + 3] = (round(255 * up * .22), 0, 0, 0)
    def flood(s, k, h):      # lit from lamps at its foot: k at the ground, less by e every h metres up
        s.C = [np.asarray(c, float) * (1, 1 - .06 * e, 1 - .20 * e) if q[0] == 0 else c for c, q, e in zip(s.C, s.K, (math.exp(-max(0, v[1]) / h) for v in s.V))]
        s.K = [(round(255 * k * math.exp(-max(0, v[1]) / h)), *q[1:]) if q[0] == 0 else q for v, q in zip(s.V, s.K)]; return s
    def poly(s, P, z, col, glow=0, gloss=0):      # a flat shape that looks along −z
        n = len(P); c = np.mean(P, 0); P = list(P) if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, [*P[1:], P[0]])) > 0 else list(P)[::-1]; s.add([(c[0], c[1], z)] + [(x, y, z) for x, y in P], [(0, 0, -1)] * (n + 1), np.array([rgb(tint(col, 1.06))] + [rgb(tint(col, .70 + .22 * (y - min(q[1] for q in P)) / (max(q[1] for q in P) - min(q[1] for q in P) + 1e-6))) for _, y in P]) if glow > .25 else rgb(col), [k for i in range(n) for k in (0, 1 + (i + 1) % n, 1 + i)], glow, gloss)
    def band(s, P, Q, z, col, z2=None, glow=0):      # between two outlines of as many points
        z2 = z if z2 is None else z2
        for (a, b), (c, d) in zip(zip(P, P[1:]), zip(Q, Q[1:])): s.add([(*a, z2), (*b, z2), (*d, z), (*c, z)], [(0, 0, -1)] * 4, rgb(col), [0, 2, 1, 0, 3, 2], glow)
    def turned(s, fn, x=0, z=0, deg=0, y=0, k=1):      # what fn draws, turned about y and set down at x, y, z
        i = len(s.V); fn(); a = math.radians(deg); c, n = math.cos(a), math.sin(a)
        for j in range(i, len(s.V)): p, q = np.array(s.V[j]) * k, np.array(s.N[j]); s.V[j] = np.array((p[0] * c + p[2] * n + x, p[1] + y, -p[0] * n + p[2] * c + z)); s.N[j] = np.array((q[0] * c + q[2] * n, q[1], -q[0] * n + q[2] * c))


def head(kind, w, n=8):
    """the head of an arch over its springing, left to right: [(x, y)] for half width w / 2"""
    r = w / 2
    if kind == 'r': return [(-r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
    if kind == 'g':      # the ogee of Venice's Gothic: round shoulders drawn up into a point
        k = max(2, n // 2); L = [(-r * math.cos(t), r * .82 * math.sin(t)) for t in np.linspace(0, 1.02, k)]; x, y = L[-1]; L += [(x * (1 - u) ** 1.0, y + (r * 1.42 - y) * u ** 1.7) for u in np.linspace(0, 1, k + 1)[1:]]; return L + [(-a, b) for a, b in L[-2::-1]]
    if kind == 's': return [(-r, 0), (r, 0)]
def outline(kind, x, y0, y1, w, n=8, o=0):      # foot to foot, o m wider all round; y1: the springing
    H = head(kind, w + 2 * o, n); return [(x - w / 2 - o, y0)] + [(x + a, y1 + b) for a, b in H] + [(x + w / 2 + o, y0)]
def window(m, x, y0, y1, w, far, kind='g', lit=0, z=0, frame=ISTRIA, o=.17, glass=GLASS, sill=True, shut=None, bars=True):
    """glass set back behind a white stone frame"""
    n = 4 if far else 8; P = outline(kind, x, y0, y1, w, n); g = lit; col = tint(LIT, .85 + .15 * m.R.random()) if g else glass
    if far and kind == 's': m.F(x - w / 2 - o, x + w / 2 + o, y0 - .1, y1 + o, z - .03, frame, .02); m.F(x - w / 2, x + w / 2, y0, y1, z - .07, col, g, 0 if g else .5); return
    if far: Q = outline(kind, x, y0 - .1, y1, w, 2 if kind != 's' else 1, o); m.poly(Q, z - .03, frame, .02); m.poly(outline(kind, x, y0, y1, w, 2 if kind != 's' else 1), z - .07, col, g, 0 if g else .5); return
    m.poly(P, z - .012, col, g, 0 if g else .55); Q = outline(kind, x, y0, y1, w, n, o); m.band(P, Q, z - .15, frame)
    for a, b in zip(P, P[1:]): m.quad((*a, z - .012), (*a, z - .15), (*b, z - .15), (*b, z - .012), tint(frame, .72), both=True)
    for a, b in zip(Q[:2] + Q[-2:-1], Q[1:2] + Q[2:3] + Q[-1:]): m.quad((*a, z - .15), (*a, z), (*b, z), (*b, z - .15), tint(frame, .86), both=True)
    if bars: m.box(x, y0, z - .05, .05, y1 - y0 + (w * .3 if kind != 's' else 0), .04, '#4a3a2c'); m.box(x, y0 + (y1 - y0) * .62, z - .05, w, .05, .04, '#4a3a2c')
    if sill: m.box(x, y0 - .16, z - .13, w + 2 * o + .16, .16, .32, frame)
    if shut:
        for s in (-1, 1): m.box(x + s * (w * .75 + o * .4 + .04), y0, z - .06, w * .5, y1 - y0 + (w * .1 if kind != 's' else 0), .06, shut); [m.box(x + s * (w * .75 + o * .4 + .04), y0 + (y1 - y0) * q, z - .1, w * .44, .05, .03, tint(shut, .8)) for q in (.25, .5, .75)]
def rail(m, x0, x1, y, z, far, h=.95, col=ISTRIA, step=.22, d=.16):      # a stone balustrade
    w = x1 - x0; m.box((x0 + x1) / 2, y + h - .13, z, w, .13, d + .08, col); m.box((x0 + x1) / 2, y, z, w, .12, d + .06, col)
    if far: m.F(x0, x1, y, y + h, z, tint(col, .84)); m.quad((x0, y, z + .02), (x1, y, z + .02), (x1, y + h, z + .02), (x0, y + h, z + .02), tint(col, .8)); return
    n = max(1, round(w / step))
    for i in range(n): m.lathe(x0 + (i + .5) * w / n, y + .1, z, [(.045, 0), (.075, .2), (.035, .42), (.05, h - .22)], 5, col)
    for x in np.linspace(x0, x1, max(2, round(w / 2.6) + 1)): m.box(x, y, z, .2, h + .05, d + .1, col)
def balcony(m, x0, x1, y, far, deep=.95, col=ISTRIA):
    m.box((x0 + x1) / 2, y - .2, -deep / 2, x1 - x0, .2, deep, col)
    if far: m.F(x0, x1, y, y + .9, -deep, tint(col, .86)); [m.quad((x, y, -deep), (x, y, 0), (x, y + .9, 0), (x, y + .9, -deep), tint(col, .8), both=True) for x in (x0, x1)]; return
    rail(m, x0, x1, y, -deep + .1, far)
    for x in (x0 + .1, x1 - .1): m.box(x, y, -deep / 2, .16, .95, deep, col)
    for x in np.linspace(x0 + .4, x1 - .4, max(2, round((x1 - x0) / 1.5))): m.box(x, y - .55, -.28, .22, .36, .56, tint(col, .9)); m.box(x, y - .38, -.5, .2, .2, .5, tint(col, .9))
def loggia(m, x, y0, y1, w, n, far, kind='g', lit=0, bal=True, quatre=True, col=ISTRIA):
    """a row of n lights on slender columns, a balcony before it"""
    p = w / n
    for i in range(n): window(m, x - w / 2 + (i + .5) * p, y0, y1, p * .74, far, kind, lit * (.8 + .3 * m.R.random()), frame=col, o=p * .13, sill=False)
    if not far:
        for i in range(n + 1): cx = x - w / 2 + i * p; m.lathe(cx, y0, -.2, [(.17, 0), (.17, .14), (.105, .22), (.095, y1 - y0 - .3), (.19, y1 - y0 - .04), (.19, y1 - y0 + .06)], 7, MARBLE)
        if quatre and kind == 'g':
            for i in range(n - 1):      # the pierced roundels over the columns
                cx, cy, r = x - w / 2 + (i + 1) * p, y1 + p * .78, p * .24; m.poly([(cx - r * 1.35 * math.cos(t), cy + r * 1.35 * math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]], -.17, col); [m.poly([(cx + dx * r * .55 - r * .42 * math.cos(t), cy + dy * r * .55 + r * .42 * math.sin(t)) for t in np.linspace(0, 6.283, 7)[:-1]], -.19, GLASS, lit * .7) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if bal: balcony(m, x - w / 2 - .35, x + w / 2 + .35, y0 - .02, far, col=col)
def door(m, x, w, h, far, y=0, kind='r', col='#3c4a3a', frame=ISTRIA, lit=0, water=False):
    n = 4 if far else 9; s = h - w / 2; P = outline(kind, x, y, y + s, w, n); m.poly(P, -.02, '#141b20' if water else col, lit); Q = outline(kind, x, y, y + s, w, n, .26); m.band(P, Q, -.2, frame)
    if far: return
    for a, b in zip(P, P[1:]): m.quad((*a, -.02), (*a, -.2), (*b, -.2), (*b, -.02), tint(frame, .7), both=True)
    m.box(x, y + h + .05, -.22, .34, .42, .2, frame)
    if water: [m.box(x + e, y, -.06, .05, s, .05, IRON) for e in np.linspace(-w / 2 + .2, w / 2 - .2, 7)]; m.box(x, y + s * .5, -.06, w, .06, .05, IRON)
    else: m.box(x, y, -.05, .06, s, .05, tint(col, .6)); [m.box(x + e * w * .25, y + .35 + q * (s * .46), -.05, w * .36, s * .36, .04, tint(col, 1.25)) for e in (-1, 1) for q in (0, 1)]


def walls(m, W, D, H, hi, lo=None, back=True, foot=DEEP):
    """four walls that take the scene's colour, their foot stained by the water; white stone at the base and the corners"""
    lo = lo or tint(hi, .80)
    def f():
        m.grad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), lo, hi, up=.17)
        for s in (-1, 1): x = s * W / 2; a, b = (0, D) if s > 0 else (D, 0); m.grad((x, 0, b), (x, 0, a), (x, H, a), (x, H, b), tint(lo, .97), tint(hi, .96), up=.05)
        if back: m.grad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H, D), (-W / 2, H, D), lo, hi)
    m.paint(f)
    m.box(0, foot, D / 2, W + .16, .0 - foot + .35, D + .16, ISTRIA2); m.box(0, foot, D / 2, W + .2, -foot - 1.25, D + .2, ALGA)
def corners(m, W, H, far, col=ISTRIA, w=.42):
    if far: [m.F(s * W / 2 - w / 2, s * W / 2 + w / 2, 0, H, -.05, col) for s in (-1, 1)]; return
    for s in (-1, 1):
        y, k = .35, 0
        while y < H - .3: m.box(s * (W / 2 - (.12 if k % 2 else .2)), y, .12, .55 if k % 2 else .72, .52, .4, tint(col, .96 + .06 * (k % 3))); y += .56; k += 1
def roof(m, W, D, H, far, rise=None, over=.55, col=TILE, hip=True):
    """a low hipped roof of curved tiles"""
    rise = rise or min(W, D) * .2; a, b = W / 2 + over, over; r = (min(W, D) / 2 if hip else .01); E = [(-a, -b), (a, -b), (a, D + b), (-a, D + b)]; R = [(-W / 2 + r, D / 2), (W / 2 - r, D / 2)] if W >= D else [(0, r), (0, D - r)]
    if W >= D: F = [(E[1], E[0], R[0], R[1]), (E[3], E[2], R[1], R[0]), (E[2], E[1], R[1], R[1]), (E[0], E[3], R[0], R[0])]
    else: F = [(E[1], E[0], R[0], R[0]), (E[3], E[2], R[1], R[1]), (E[2], E[1], R[0], R[1]), (E[0], E[3], R[1], R[0])]
    for i, (p, q, s, t) in enumerate(F):
        c = tint(col, (1, .93, .96, .97)[i]); P = [(*p,), (*q,), (*s,), (*t,)]; A = [(p[0], H, p[1]), (q[0], H, q[1]), (s[0], H + rise, s[1]), (t[0], H + rise, t[1])]; n = np.cross(np.array(A[1]) - A[0], np.array(A[2]) - A[0]); m.add(A, [n / np.linalg.norm(n)] * 4, rgb(c), [0, 1, 2] + ([0, 2, 3] if s != t else []))
        if far: continue
        L = math.hypot(q[0] - p[0], q[1] - p[1]); k = max(4, round(L / .95)); A = [np.array(v, float) for v in A]; nn = n / np.linalg.norm(n)      # the tiles' rounded ribs, eave to ridge
        for j in range(k):
            u = (j + .5) / k; e0 = A[0] + (A[1] - A[0]) * u; top = A[3] + (A[2] - A[3]) * u
            along = (A[1] - A[0]) / L; m.add([e0 - along * .16, e0 + along * .16, top + along * .10, top - along * .10, e0 + nn * .11, top + nn * .09], [nn - along * .7, nn + along * .7, nn + along * .7, nn - along * .7, nn, nn], rgb(tint(col, 1.10 + .12 * m.R.random())), [0, 4, 5, 0, 5, 3, 4, 1, 2, 4, 2, 5])
    m.box(0, H - .32, D / 2, W + .5, .32, D + .5, ISTRIA2)
    far or m.box(0, H - .06, D / 2, W + 2 * over + .06, .07, D + 2 * over + .06, tint(col, .62))      # the eaves' underside
    if not far:
        for x in np.arange(-W / 2 + .3, W / 2, .62): m.box(x, H - .5, -.2, .16, .2, .4, tint(ISTRIA2, .92))
def chimney(m, x, z, y, h, far, col='#d8c4a8'):
    """Venice's own: a plain shaft, a funnel on its head"""
    if far: m.box(x, y - 1.2, z, .75, h + .3, .75, col); m.lathe(x, y + h - .95, z, [(.42, 0), (.84, 1.0)], 4, tint(col, 1.05)); return
    n = 10; m.box(x, y - 1.2, z, .75, h + 1.2 - 1.0, .75, col); m.lathe(x, y + h - 1.05, z, [(.42, 0), (.40, .12), (.82, 1.0), (.84, 1.12), (.55, 1.16), (.02, 1.18)], n, tint(col, 1.05))
def altana(m, x, z, y, far):      # a wooden deck over the roof
    [m.box(x + a, y - 1.6, z + b, .14, 2.2, .14, WOOD) for a in (-1.7, 1.7) for b in (-1.2, 1.2)]; m.box(x, y + .5, z, 3.9, .12, 2.9, '#8a6a48')
    for b in (-1.35, 1.35): m.box(x, y + 1.4, z + b, 3.8, .07, .07, WOOD); [m.box(x + a, y + .6, z + b, .06, .85, .06, WOOD) for a in (np.linspace(-1.85, 1.85, 9) if not far else (-1.85, 1.85))]
    if not far: m.lathe(x - 1.2, y + .62, z, [(.2, 0), (.26, .4)], 7, BRICK); m.ball(x - 1.2, y + 1.4, z, .5, '#4c6b38', 7)
def cornice(m, W, D, y, col=ISTRIA, h=.35, o=.25): m.box(0, y, D / 2, W + 2 * o, h, D + 2 * o, col)
def dome(m, x, y, z, r, far, h=None, col=LEAD, ribs=16, lantern=True, onion=False, cross_=True):
    h = h or r; n = 14 if far else 36; k = 5 if far else 12
    if onion: P = [(r * f, h * g) for f, g in ((.98, 0), (1.10, .18), (1.13, .34), (1.04, .52), (.80, .70), (.50, .85), (.22, .95), (.06, 1.0))]
    else: P = [(r * math.cos(t), h * math.sin(t)) for t in np.linspace(0, 1.50, k)]
    m.lathe(x, y, z, P, n, col, 0, .25)
    if not far:
        for i in range(ribs):
            a = i / ribs * 6.28318; c, s = math.cos(a), math.sin(a)
            for (r0, y0), (r1, y1) in zip(P, P[1:]): w = .02 * r; m.quad((x + c * r0 * 1.012 - s * w, y + y0, z + s * r0 * 1.012 + c * w), (x + c * r0 * 1.012 + s * w, y + y0, z + s * r0 * 1.012 - c * w), (x + c * r1 * 1.012 + s * w, y + y1 + .02, z + s * r1 * 1.012 - c * w), (x + c * r1 * 1.012 - s * w, y + y1 + .02, z + s * r1 * 1.012 + c * w), tint(col, .86), 0, .2, both=True)
    t = y + h
    if lantern: q = r * .17; m.lathe(x, t - .1 * r, z, [(q * 1.3, 0), (q * 1.3, q * .5), (q, q * .55), (q, q * 2.6), (q * 1.35, q * 2.7), (q * 1.1, q * 3.3), (q * .4, q * 4.0), (.04, q * 4.8)], 6 if far else 12, ISTRIA if not onion else GOLD); t += q * 4.4
    if cross_: m.box(x, t, z, .16, r * .32, .16, GOLD, glow=.1); m.box(x, t + r * .18, z, r * .16, .16, .16, GOLD, glow=.1)
