#!/usr/bin/env python3
"""The Flemish Ardennes' own models, made in numpy, three levels each: Oudenaarde's town hall and its great church, a post mill, a water mill, a river barge, bunting over the road, a giant bicycle, a draught horse with its cart, beer barrels, a hop of fans' things.
    python3 tools/flanders/kit.py      → models/flanders/kit.json ("bikefree-scenery-1", as js/world/toolbox/city/kit-loader.js reads it)
From general knowledge of the buildings, simplified; the famous ones stand larger than life (the owner's choice). Fronts face −z."""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apostles.kit import Mesh, ball, mix, rgb, SCALE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAND, SAND2, SAND3, PANE, SLATE, GOLD, BRICK, RED, WOOD, WOOD2, WHITE, IRON, TAR = map(rgb, ('#bfb39a', '#a89c84', '#cec4ae', '#2a3036', '#4d545b', '#d9a836', '#a35c45', '#a84e36', '#7a624a', '#5c4836', '#f2ede2', '#2b2d30', '#38332f'))
up = np.array((0, 1, 0.))


def quad(M, a, b, c, d, col):
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); n = np.cross(b - a, c - a); n = n if np.linalg.norm(n) > 1e-9 else np.cross(c - a, d - a); n = n / (np.linalg.norm(n) + 1e-9); M.tri([a, b, c, a, c, d], [n] * 6, [col] * 6)
def poly(M, P, n, col):
    P = [np.array(q, float) for q in P]; T = [q for i in range(1, len(P) - 1) for q in (P[0], P[i], P[i + 1])]; M.tri(T, [n] * len(T), [col] * len(T))
def put(M, B, yaw=0, at=(0, 0, 0), s=1.0):
    """what was built in B, turned, scaled and moved into M"""
    c, k = math.cos(yaw), math.sin(yaw); R = np.array([[c, 0, k], [0, 1, 0], [-k, 0, c]])
    for p, n, q in zip(B.P, B.N, B.C): M.P.append(p @ R.T * s + np.array(at, float)); M.N.append(n @ R.T); M.C.append(q)
def lathe(M, x, z, prof, n, col=None):
    """[(radius, height, colour?)] turned round an upright axis"""
    a = np.linspace(0, math.tau, n, endpoint=False) + math.pi / n; V = np.array([[(x + math.cos(t) * r, y, z + math.sin(t) * r) for t in a] for r, y, *_ in prof]); C = np.array([[(q[2] if len(q) > 2 else col)] * n for q in prof])
    for j in range(len(prof) - 1):      # (flat sides: stone has edges)
        for i in range(n):
            k = (i + 1) % n; p = (V[j, i], V[j, k], V[j + 1, k], V[j + 1, i]); o = np.array((math.cos((a[i] + a[k] + (math.tau if k == 0 else 0)) / 2), .25 * (1 if prof[j + 1][0] < prof[j][0] else -1 if prof[j + 1][0] > prof[j][0] else 0), math.sin((a[i] + a[k] + (math.tau if k == 0 else 0)) / 2))); o /= np.linalg.norm(o); M.tri([p[0], p[1], p[2], p[0], p[2], p[3]], [o] * 6, [C[j, i]] * 6)


def window(M, x, y, w, h, z, lod, point=.45, frame=SAND2, ribs=2, sill=True, d=.10):
    """a pointed window in the plane z, looking out along −z: panes, stone ribs, a frame"""
    k = (5, 3, 1)[lod]; r = w * point; arc = [(w / 2 * (1 - (i / k)), h - r + r * math.sin(math.pi / 2 * i / k) ** .9) for i in range(k + 1)]; R = [(w / 2, 0)] + arc; L = [(-a, b) for a, b in R[::-1]]; O = R + L[1:]
    poly(M, [(x + a, y + b, z - .02) for a, b in O], (0, 0, -1), PANE)
    if lod == 2: return
    for (a, b), (c, e) in zip(O, O[1:]):      # (the frame: a band round it, standing out)
        q = lambda a, b, s: (x + a * (1 + s * 2 / w), y + (b - h * .4) * (1 + s * 1.2 / h) + h * .4); A, B_, C_, D_ = q(a, b, 0), q(c, e, 0), q(c, e, .16), q(a, b, .16); quad(M, (*A, z - d), (*B_, z - d), (*C_, z - d), (*D_, z - d), frame); lod == 0 and quad(M, (*A, z), (*B_, z), (*B_, z - d), (*A, z - d), frame * .8)
    for i in range(1, ribs): M.box((x - w / 2 + w * i / ribs, y + (h - r * .5) / 2, z - .06), (.10, h - r * .5, .10), frame)
    M.box((x, y + (h - r) * .55, z - .06), (w, .10, .08), frame); sill and M.box((x, y - .12, z - .12), (w + .5, .2, .34), frame)
def pinnacle(M, x, y, z, w, h, col=SAND3, lod=0): M.box((x, y + h * .2, z), (w, h * .4, w), col); lathe(M, x, z, [(w * .78, y + h * .4), (.02, y + h)], 4, col); lod == 0 and ball(M, (x, y + h, z), (w * .22,) * 3, col, 5)
def parapet(M, x0, x1, y, z, lod, col=SAND3, h=1.3):
    M.box(((x0 + x1) / 2, y + .12, z), (x1 - x0, .24, .4), col); M.box(((x0 + x1) / 2, y + h, z), (x1 - x0, .2, .34), col)
    if lod == 2: M.box(((x0 + x1) / 2, y + h / 2, z), (x1 - x0, h, .12), col * .85); return
    n = max(2, round((x1 - x0) / (.8 if lod == 0 else 1.6))); [M.box((x0 + (x1 - x0) * (i + .5) / n, y + h / 2, z), (.22, h, .22), col) for i in range(n)]


def stadhuis(lod):
    """the town hall: an arcade, two rows of pointed windows, a balustrade, a steep roof with dormers, the tower before it with a crown and a gilded man on top"""
    M = Mesh(); W, D, H = 29, 19, 17.5; z0 = 0
    M.box((0, H / 2, D / 2 + .6), (W, H, D), SAND)
    front = Mesh(); X = [-12.3, -8.8, -5.3, 5.3, 8.8, 12.3]
    for x in X:      # the arcade: deep dark bays, round piers between
        k = (7, 4, 2)[lod]; A = [(x + 1.35, 0)] + [(x + 1.35 * math.cos(math.pi * i / k), 3.2 + 1.5 * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(x - 1.35, 0)]; poly(front, [(a, b, .5) for a, b in A], (0, 0, -1), rgb('#4a4238'))
        for (a, b), (c, e) in zip(A[1:], A[2:-1]): quad(front, (a, b, .5), (c, e, .5), (c, e, -.3), (a, b, -.3), SAND2)
    for x in [-14.1, -10.55, -7.05, -3.6, 3.6, 7.05, 10.55, 14.1]: front.box((x, 2.6, 0), (.75, 5.2, .95), SAND2); lod < 2 and front.box((x, .25, 0), (1.05, .5, 1.2), SAND3)
    front.box((0, 5.35, .05), (W + .3, .5, 1.2), SAND3)
    for x in X: window(front, x, 6.6, 2.1, 4.9, .55, lod, ribs=3); window(front, x, 12.6, 1.9, 3.6, .55, lod, ribs=2)
    front.box((0, 11.9, .3), (W + .1, .34, .7), SAND3); front.box((0, 16.9, .2), (W + .4, .7, 1.0), SAND3)
    if lod < 2:
        for x in [-14.1, -10.55, -7.05, 7.05, 10.55, 14.1]: front.box((x, 11, .2), (.42, 11, .7), SAND3); front.box((x, 9.0, -.1), (.6, .35, .5), SAND2); lod == 0 and front.rod((x, 9.15, -.15), (x, 10.6, -.15), .17, SAND3, 5, .1); lod == 0 and front.box((x, 11.0, -.12), (.62, .3, .55), SAND3)      # (niches with their little figures)
    parapet(front, -W / 2, W / 2, 17.2, .15, lod); [pinnacle(front, x, 17.2, .15, .62, 3.4, lod=lod) for x in [-14.2, -10.5, -7.05, 7.05, 10.5, 14.2]]; put(M, front)
    for sg in (-1, 1):      # its two flanks
        s = Mesh(); [window(s, x, y, 2.1, h, 0, lod, ribs=2) for x in (-6, -2, 2, 6) for y, h in ((1.4, 3.0), (6.6, 4.9), (12.6, 3.6))]; parapet(s, -D / 2, D / 2, 17.2, .1, lod); s.box((0, 5.35, -.05), (D, .4, .4), SAND3); s.box((0, 11.9, -.05), (D, .34, .4), SAND3); put(M, s, sg * -math.pi / 2, (sg * (W / 2 + .02), 0, D / 2 + .6))
    # corner turrets
    for x in (-W / 2, W / 2):
        for z in (.6, D + .4): lathe(M, x, z, [(1.15, 0), (1.15, 18.6), (1.4, 18.8), (1.4, 19.5), (1.0, 19.6), (1.0, 22.4), (1.35, 22.6), (.9, 24.6), (.05, 29)], 8, SAND3)
    # the roof: steep slate, a crest of lead, three rows of dormers
    ry, rz = 31.5, D / 2 + .6; x0, x1 = -W / 2 + .8, W / 2 - .8; za, zb = 1.2, D
    quad(M, (x0, 17.4, za), (x1, 17.4, za), (x1 - 6, ry, rz), (x0 + 6, ry, rz), SLATE); quad(M, (x1, 17.4, zb), (x0, 17.4, zb), (x0 + 6, ry, rz), (x1 - 6, ry, rz), SLATE); poly(M, [(x0, 17.4, zb), (x0, 17.4, za), (x0 + 6, ry, rz)], np.array((-.9, .4, 0)), SLATE * .92); poly(M, [(x1, 17.4, za), (x1, 17.4, zb), (x1 - 6, ry, rz)], np.array((.9, .4, 0)), SLATE * .92)
    M.box((0, ry + .15, rz), (x1 - x0 - 12, .35, .35), GOLD * .8); lod == 0 and [M.box((x, ry + .6, rz), (.12, .7, .12), GOLD) for x in np.linspace(x0 + 6.3, x1 - 6.3, 15)]
    for j, (n, w) in enumerate(((3, 1.25), (2, 1.05))):
        for sg in (-1, 1):
            for i in range(n): x = sg * (5.6 + i * 3.1 + j * 1.2); y = 19.4 + j * 4.6; z = za + (y - 17.4) / (ry - 17.4) * (rz - za); M.box((x, y + .5, z + .6), (w, 1.8, 1.9), SAND2); poly(M, [(x - w * .32, y - .1, z - .37), (x + w * .32, y - .1, z - .37), (x + w * .32, y + 1.1, z - .37), (x - w * .32, y + 1.1, z - .37)], (0, 0, -1), PANE); [quad(M, (x + s * (w / 2 + .15), y + 1.35, z - .5), (x + s * (w / 2 + .15), y + 1.35, z + 2.6), (x, y + 2.9, z + 2.6), (x, y + 2.9, z - .5), SLATE * 1.1) for s in (-1, 1)]; poly(M, [(x - w / 2, y + 1.4, z - .36), (x + w / 2, y + 1.4, z - .36), (x, y + 2.8, z - .36)], (0, 0, -1), SAND2)
    # the tower
    t = Mesh(); tw = 6.6; t.box((0, 14.6, -.4), (tw, 29.2, 5.4), SAND)
    f = Mesh(); k = (8, 5, 3)[lod]; A = [(1.7, 0)] + [(1.7 * math.cos(math.pi * i / k), 3.6 + 1.9 * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(-1.7, 0)]; poly(f, [(a, b, -.03) for a, b in A], (0, 0, -1), rgb('#4a3528')); [quad(f, (a, b, -.03), (c, e, -.03), (c * 1.18, (e - 2) * 1.12 + 2, -.35), (a * 1.18, (b - 2) * 1.12 + 2, -.35), SAND3) for (a, b), (c, e) in zip(A, A[1:])]
    for y, h, w in ((7.0, 4.6, 3.4), (13.0, 3.8, 3.2), (19.6, 5.6, 2.9)): window(f, 0, y, w, h, 0, lod, ribs=3)
    for y in (6.2, 12.2, 18.4, 26.4): f.box((0, y, -.1), (tw + .5, .4, .6), SAND3)
    lod < 2 and [f.box((x, 14, -.12), (.6, 28, .6), SAND3) for x in (-tw / 2 + .2, tw / 2 - .2)]; put(t, f, 0, (0, 0, -3.1))
    for sg in (-1, 1): s = Mesh(); window(s, 0, 19.6, 2.5, 5.6, 0, lod, ribs=2); [s.box((0, y, -.1), (5.6, .4, .5), SAND3) for y in (18.4, 26.4)]; put(t, s, sg * -math.pi / 2, (sg * tw / 2, 0, -.4))
    s = Mesh(); window(s, 0, 21, 2.5, 4.4, 0, lod, ribs=2); put(t, s, math.pi, (0, 0, 2.3)); face = lambda: [t.rod((0, 24.7, -3.16), (0, 24.7, -3.3), 1.05, rgb('#20242c'), 14, 1.05)]
    for x, z, yaw in ((-tw / 2, -3.1, 0), (tw / 2, -3.1, 0), (-tw / 2, 2.3, 0), (tw / 2, 2.3, 0)): lathe(t, x, z, [(.8, 24), (.8, 30.4), (1.0, 30.6), (.7, 31.8), (.04, 36)], 8, SAND3)
    for yaw, w, at in ((0, tw, (0, 0, -3.1)), (math.pi, tw, (0, 0, 2.3)), (math.pi / 2, 5.4, (-tw / 2, 0, -.4)), (-math.pi / 2, 5.4, (tw / 2, 0, -.4))): p = Mesh(); parapet(p, -w / 2, w / 2, 29.2, .1, lod); put(t, p, yaw, at)
    lathe(t, 0, -.4, [(2.6, 29.2), (2.6, 36.2), (2.9, 36.4), (2.9, 37.0), (1.95, 37.1), (1.95, 41.6), (2.2, 41.8), (2.2, 42.3), (1.5, 42.4)], 8, SAND)
    n8 = 8 if lod < 2 else 0
    for i in range(n8): a = math.pi / 4 * i; [t.box((math.cos(a) * r, y, -.4 + math.sin(a) * r), (.9 if r > 2 else .7, h, .12), PANE, -a + math.pi / 2) for r, y, h in ((2.42, 33.2, 4.6), (1.82, 39.2, 3.2))]; b = a + math.pi / 8; pinnacle(t, math.cos(b) * 2.75, 37, -.4 + math.sin(b) * 2.75, .4, 3.2, lod=1)
    for i in range((8, 6, 5)[lod]):      # (the crown: hoops of stone meeting under the figure)
        a = math.tau * i / (8, 6, 5)[lod]; P = [np.array((math.cos(a) * r, y, -.4 + math.sin(a) * r)) for r, y in ((1.9, 42.3), (2.25, 43.6), (1.7, 45.0), (.4, 45.9))]; [t.rod(p, q, .19, GOLD, 4) for p, q in zip(P, P[1:])]
    t.rod((0, 45.7, -.4), (0, 46.7, -.4), .3, SAND3, 6); t.rod((0, 46.7, -.4), (0, 48.3, -.4), .34, GOLD, 6, .22); ball(t, (0, 48.7, -.4), (.26,) * 3, GOLD, 7); t.rod((.3, 47.9, -.4), (.95, 48.4, -.4), .1, GOLD, 4); t.rod((.95, 46.8, -.4), (.95, 50.4, -.4), .06, GOLD, 4); quad(t, (.95, 49.2, -.4), (.95, 50.3, -.4), (2.3, 50.1, -.3), (2.3, 49.3, -.3), GOLD); quad(t, (.95, 49.2, -.38), (2.3, 49.3, -.28), (2.3, 50.1, -.28), (.95, 50.3, -.38), GOLD); put(M, t); return M


def walburga(lod):
    """the great church: a nave of grey stone, a tall square tower in diminishing stages, a bulb and lantern on top"""
    M = Mesh(); G1, G2 = rgb('#b9ad97'), rgb('#a1967f'); lathe
    M.box((0, 9, 26), (15, 18, 42), G1); [M.box((sg * 11.5, 5, 26), (8.4, 10, 42), G2) for sg in (-1, 1)]
    for sg in (-1, 1): quad(M, (sg * 7.7, 18, 5), (sg * 7.7, 18, 47.3), (0, 27.5, 47.3), (0, 27.5, 5), SLATE); quad(M, (sg * 16, 10, 5), (sg * 16, 10, 47.3), (sg * 7.4, 14.4, 47.3), (sg * 7.4, 14.4, 5), SLATE)
    poly(M, [(-7.5, 18, 47), (7.5, 18, 47), (0, 27.3, 47)], (0, 0, 1), G1)
    for sg in (-1, 1):
        s = Mesh(); [(window(s, x, 2.6, 2.6, 6.2, 0, lod, ribs=2, frame=G2), s.box((x + 3.4, 4.6, -.5), (.9, 9.4, 1.4), G2)) for x in np.arange(-18, 19, 6.8)]; put(M, s, sg * -math.pi / 2, (sg * 15.72, 0, 26)); s = Mesh(); [window(s, x, 14.6, 2.2, 2.8, 0, lod, ribs=2, frame=G2) for x in np.arange(-18, 19, 6.8)]; put(M, s, sg * -math.pi / 2, (sg * 7.52, 0, 26))
    S = [(13.0, 0, 24), (12.0, 24, 22), (10.8, 46, 20)]
    for w, y, h in S:
        M.box((0, y + h / 2, 0), (w, h, w), G1); M.box((0, y + h, 0), (w + .9, .8, w + .9), G2)
        for k in range(4): s = Mesh(); window(s, 0, y + h * .28, w * .30, h * .56, 0, lod, ribs=3, frame=G2); lod < 2 and [s.box((sg * (w / 2 - .7), y + h / 2, -.35), (1.5, h, .9), G2) for sg in (-1, 1)]; put(M, s, k * math.pi / 2, (-math.sin(k * math.pi / 2) * w / 2, 0, -math.cos(k * math.pi / 2) * w / 2))
    for sx in (-1, 1):
        for sz in (-1, 1): pinnacle(M, sx * 5.0, 66.4, sz * 5.0, 1.0, 6, G2, 1)
    lathe(M, 0, 0, [(4.6, 66.4), (4.6, 71), (5.0, 71.2, SLATE), (5.3, 73, SLATE), (4.7, 75.2, SLATE), (2.6, 77, SLATE), (2.0, 77.4), (2.0, 81), (2.4, 81.2, SLATE), (2.3, 82.6, SLATE), (.6, 84.6, SLATE), (.12, 90, SLATE)], 8, G1); M.rod((0, 90, 0), (0, 92.4, 0), .1, GOLD, 4); M.box((0, 91.4, 0), (1.1, .16, .16), GOLD)
    for yaw in range(4) if lod < 2 else []: a = yaw * math.pi / 2; M.rod((math.sin(a) * -5.6, 62.8, math.cos(a) * -5.6), (math.sin(a) * -5.75, 62.8, math.cos(a) * -5.75), 1.7, rgb('#1e2229'), 14); M.rod((math.sin(a) * -5.75, 62.8, math.cos(a) * -5.75), (math.sin(a) * -5.8, 62.8, math.cos(a) * -5.8), .3, GOLD, 8)
    return M


def sails(M, y, z, L, lod, turn=.45):
    for i in range(4):
        a = turn + i * math.pi / 2; u, v = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); c = np.array((0, y, z)); M.rod(c, c + u * L, .15, WOOD2, 4, .09); n = (12, 7, 3)[lod]
        [M.rod(c + u * (1.6 + (L - 1.8) * k / n) - v * .12, c + u * (1.6 + (L - 1.8) * k / n) + v * 1.75, .035, WOOD, 3) for k in range(n + 1)] if lod < 2 else None; M.rod(c + u * 1.6 + v * 1.75, c + u * L + v * 1.75, .04, WOOD, 3); p = [c + u * 1.7 + v * .1, c + u * (L - .1) + v * .1, c + u * (L - .1) + v * 1.7, c + u * 1.7 + v * 1.7]; quad(M, *(q + np.array((0, 0, -.05)) for q in p), WHITE * .93); quad(M, *(q + np.array((0, 0, .05)) for q in p[::-1]), WHITE * .85)
def molen(lod):
    """a wooden post mill on its trestle: boarded body with a curved roof, white sails, stairs and tail pole behind"""
    M = Mesh(); R = np.random.default_rng(4)
    for a in range(4): t = a * math.pi / 2 + math.pi / 4; b = np.array((math.cos(t) * 3.4, .9, math.sin(t) * 3.4)); M.box((b[0], -.05, b[2]), (1.5, 2.1, 1.5), BRICK, -t); M.rod(b, (0, 4.4, 0), .24, TAR, 5)
    M.rod((0, .9, 0), (0, 5.2, 0), .5, TAR, 8); [M.box((0, 1.05, 0), (7, .4, .4), TAR, a) for a in (math.pi / 4, -math.pi / 4)]
    w, d, y0, y1 = 4.4, 5.6, 4.6, 11.4; n = (14, 7, 1)[lod]
    for k in range(4):
        s = Mesh(); L = w if k % 2 == 0 else d; [s.box((-L / 2 + L * (i + .5) / n, (y0 + y1) / 2 - (.12 * (i % 2) if lod == 0 else 0), 0), (L / n - (.03 if lod == 0 else 0), y1 - y0, .16), mix(WOOD, WOOD2, R.uniform(0, .7))) for i in range(n)]
        if k == 0 and lod < 2: [s.box((x, y, -.1), (.7, .8, .1), WHITE) or s.box((x, y, -.14), (.5, .6, .1), PANE) for x in (-1.1, 1.1) for y in (6.6, 9.6)]
        put(M, s, k * math.pi / 2, (-math.sin(k * math.pi / 2) * d / 2 if k % 2 else 0, 0, 0 if k % 2 else -math.cos(k * math.pi / 2) * d / 2) if 0 else ((-math.sin(k * math.pi / 2) * w / 2) if k % 2 else 0, 0, 0 if k % 2 else -math.cos(k * math.pi / 2) * d / 2))
    M.box((0, 8, 0), (w - .2, y1 - y0 - .1, d - .2), WOOD2 * .8); m = (9, 5, 3)[lod]; P = [(-(w / 2 + .3) * math.cos(math.pi * i / m), y1 - .1 + 3.1 * math.sin(math.pi * i / m) ** .8) for i in range(m + 1)]
    for (a, b), (c, e) in zip(P, P[1:]): quad(M, (c, e, -d / 2 - .4), (a, b, -d / 2 - .4), (a, b, d / 2 + .4), (c, e, d / 2 + .4), WOOD2 * .75)
    for z, s in ((-d / 2 - .1, -1), (d / 2 + .1, 1)): poly(M, [(a * .92, b - .1, z) for a, b in P], (0, 0, s), WOOD)
    M.rod((0, 11.6, -d / 2), (0, 11.8, -d / 2 - 1.3), .32, IRON, 7); sails(M, 11.8, -d / 2 - 1.2, 11.2, lod); M.rod((0, 5, d / 2), (0, 1.1, d / 2 + 8), .17, WOOD2, 5); k = (13, 7, 2)[lod]; [M.box((0, .5 + 4.4 * i / k, d / 2 + 5.6 - 5.2 * i / k), (1.3, .1, .5), WOOD) for i in range(k + 1)]; [M.rod((x, .2, d / 2 + 5.8), (x, 5, d / 2 + .1), .09, WOOD2, 4) for x in (-.65, .65)]; return M


def watermolen(lod):
    """a brick water mill between two stepped gables, its great iron-shod wheel turning in the race on the side a rider comes from"""
    M = Mesh(); BR = rgb('#8a5a44'); G = rgb('#2f5a42'); M.box((0, 4.2, 0), (13, 8.4, 8.6), BR); M.box((0, .5, 0), (13.3, 1.6, 8.9), SAND2); y, r = 8.4, 14.0
    for z, s in ((-1, 1), (1, -1)): a, b, c, d = (-6.4, y - .35, z * 4.75), (6.4, y - .35, z * 4.75), (6.4, r, 0), (-6.4, r, 0); quad(M, *((b, a, d, c) if z < 0 else (a, b, c, d)), RED)
    for x in (-6.5, 6.5):      # the stepped gables, pale stone on every step
        n = 6; [(M.box((x, y + (i + .5) * 1.0, 0), (.5, 1.0, 9.4 * (1 - i / n) + .3), BR), [M.box((x, y + i + 1.06, e * (4.7 * (1 - i / n) - .2)), (.62, .14, .95), SAND3) for e in (-1, 1)] if lod < 2 else 0) for i in range(n)]
    if lod < 2: [M.box((0, q, e * 4.33), (13.05, .22, .1), SAND3) for q in (4.3, 7.9) for e in (-1, 1)]
    def pane(f, q, h, w=1.1): f.box((0, q, -.03), (w + .4, h + .4, .08), SAND3); f.box((0, q, -.06), (w, h, .08), PANE); lod == 0 and (f.box((0, q, -.1), (.07, h, .06), WHITE), f.box((0, q + h * .15, -.1), (w, .07, .06), WHITE)); lod < 2 and [f.box((e * (w * .5 + .45), q, -.07), (.55, h + .1, .07), G) for e in (-1, 1)]
    for z, yaw in ((-4.31, 0), (4.31, math.pi)):
        for x in (-4.6, -2.3, 2.3, 4.6):
            for q in (2.7, 6.1): f = Mesh(); pane(f, q, 1.5); put(M, f, yaw, (x, 0, z))
        f = Mesh(); f.box((0, 1.7, -.05), (1.9, 3.1, .1), SAND3); f.box((0, 1.6, -.1), (1.5, 2.8, .1), G); f.box((0, 6.0, -.08), (1.5, 2.2, .1), G); put(M, f, yaw, (0, 0, z))
    for x, yaw in ((-6.76, math.pi / 2), (6.76, -math.pi / 2)):
        for z in (-2.2, 2.2): f = Mesh(); pane(f, 6.1, 1.4); put(M, f, yaw, (x, 0, z))
        f = Mesh(); pane(f, 10.2, 1.3); put(M, f, yaw, (x, 0, 0))
    x, R = -8.5, 3.7; n = (20, 14, 9)[lod]; c = np.array((x, 2.6, 0)); ring = [np.array((0, math.sin(math.tau * i / n), math.cos(math.tau * i / n))) for i in range(n)]; W1, W2 = rgb('#8a6a48'), rgb('#6d5238')
    for i, p in enumerate(ring):
        q = ring[(i + 1) % n]
        for e in (-.8, .8): M.rod(c + p * R + (e, 0, 0), c + q * R + (e, 0, 0), .13, W1, 4); lod == 0 and M.rod(c + p * R * .74 + (e, 0, 0), c + q * R * .74 + (e, 0, 0), .09, W2, 4); i % 2 == 0 and M.rod(c + (e, 0, 0), c + p * R * .98 + (e, 0, 0), .09, W1, 4)
        a, b_ = c + p * R * 1.02, c + p * R * .76; quad(M, a + (-.8, 0, 0), a + (.8, 0, 0), b_ + (.8, 0, 0), b_ + (-.8, 0, 0), W2); quad(M, b_ + (-.8, 0, 0), b_ + (.8, 0, 0), a + (.8, 0, 0), a + (-.8, 0, 0), W2)
    M.rod((-6.4, 2.6, 0), (-10.0, 2.6, 0), .26, IRON, 8); M.box((-10.1, 1.0, 0), (.55, 4.2, 1.3), SAND2); [M.box((q, .1, 0), (.5, 1.3, 13), SAND2) for q in (-7.1, -9.9)]; M.box((-8.5, .2, 0), (2.4, .5, 13), rgb('#5b7f88'))
    M.box((-8.5, 5.9, 5.2), (1.9, .25, 6.4), W2); M.box((-8.5, 6.15, 5.2), (1.5, .12, 6.4), rgb('#a8c8cf')); [M.box((e - 8.5, 6.2, 5.2), (.14, .5, 6.4), W1) for e in (-.9, .9)]; [M.rod((-8.5 + e, 0, 7.6), (-8.5 + e, 5.9, 7.6), .13, W2, 5) for e in (-.8, .8)]
    lod < 2 and quad(M, (-9.2, 6.1, 1.95), (-7.8, 6.1, 1.95), (-7.8, 3.4, 3.4), (-9.2, 3.4, 3.4), rgb('#cfe2e6')) or None; lod < 2 and quad(M, (-7.8, 6.1, 1.95), (-9.2, 6.1, 1.95), (-9.2, 3.4, 3.4), (-7.8, 3.4, 3.4), rgb('#cfe2e6')); M.box((4.6, 14.2, 0), (1.1, 2.6, 1.1), BR); M.box((4.6, 15.5, 0), (1.35, .2, 1.35), SAND3); return M


def hop(lod):
    """twelve metres of a hop garden, three rows deep: tall poles, wires between their tops, the green bines climbing their strings"""
    M = Mesh(); R = np.random.default_rng(5); H = 6.2
    for z in (-3.4, 0, 3.4):
        M.rod((-5.9, 0, z), (-5.9, H + .25, z), .1, WOOD, (6, 5, 4)[lod], .07); lod < 2 and M.rod((-6, H, z), (6, H, z), .025, IRON, 3)
        for i in range(8):
            x = -5.25 + i * 1.5; n = (6, 5, 3)[lod]; m = (6, 4, 2)[lod]; q = R.uniform(0, 6); g = rgb('#5f8a35') * R.uniform(.82, 1.15); hh = H - R.uniform(0, .5); V = []
            for j in range(m + 1): t = j / m; rr = .05 if j == 0 else (.34 + .13 * math.sin(j * 2.3 + q)) * (.55 + .7 * math.sin(math.pi * min(1, t * .8 + .12))); V.append([(x + .1 * math.sin(j * 1.7 + q) + math.cos(math.tau * (k + .5 * (j % 2)) / n) * rr, .1 + t * hh, z + math.sin(math.tau * (k + .5 * (j % 2)) / n) * rr) for k in range(n)])
            for j in range(m):
                for k in range(n):
                    k2 = (k + 1) % n; a = math.tau * (k + .5) / n; nn = np.array((math.cos(a), .35, math.sin(a))); nn /= np.linalg.norm(nn); c = g * (.72 + .5 * (j + 1) / m) * (1.1 if (j + k) % 2 else .92); M.tri([V[j][k], V[j + 1][k], V[j + 1][k2], V[j][k], V[j + 1][k2], V[j][k2]], [nn] * 6, [c] * 6)
    M.rod((-5.9, H, -3.4), (-5.9, H, 3.4), .03, IRON, 3); return M


def aak(lod):
    """a river barge at 38 m: a low black hull, red hatches, the white house and a flag at its stern; bow at −z, y 0 the water"""
    M = Mesh(); n = (12, 8, 5)[lod]; z = np.linspace(-19, 19, n * 2); w = 2.6 * np.clip(np.sqrt(np.clip((z + 19.05) / 4.5, 0, 1)) * np.sqrt(np.clip((19.4 - z) / 2.2, 0, 1)), 0, 1)
    top = 1.35 + .9 * np.clip((-13 - z) / 6, 0, 1) ** 1.5
    for sg in (-1, 1): V = np.stack([np.stack([sg * w * k, np.where(y > 5, top, y), z], 1) for k, y in ((.9, -.6), (1, .2), (1, 9))]); M.grid(V, np.stack([np.tile(c, (len(z), 1)) for c in (rgb('#7a2f26'), rgb('#23262a'), rgb('#23262a'))]), flip=sg < 0)
    M.grid(np.stack([np.stack([sg * w, top - .06, z], 1) for sg in (-1, 0, 1)]), np.tile(rgb('#8a8478'), (3, len(z), 1))); M.box((0, 1.75, -2.5), (4.2, .9, 21), rgb('#a5422f')); lod < 2 and [M.box((0, 2.24, q), (4.3, .12, .14), rgb('#7a2f24')) for q in np.arange(-12, 8, 2.1)]
    M.box((0, 2.3, 12.6), (3.8, 2.1, 5.2), WHITE); M.box((0, 3.45, 12.6), (4.1, .16, 5.6), rgb('#2f5a42')); M.box((0, 4.2, 14.4), (2.9, 1.5, 1.9), WHITE); M.box((0, 4.35, 14.4), (3.0, .8, 1.7), PANE); M.box((0, 5.02, 14.4), (3.3, .13, 2.3), rgb('#2f5a42')); [M.box((sg * 1.92, 2.4, q), (.08, .7, .8), PANE) for sg in (-1, 1) for q in (11, 12.6, 14.2)]
    M.rod((0, 1.4, 18.4), (0, 4.6, 18.8), .05, WHITE, 4); [quad(M, (0, 3.6, 18.7 + i * .6), (0, 4.5, 18.75 + i * .6), (0, 4.5, 19.35 + i * .6), (0, 3.6, 19.3 + i * .6), rgb(c)) or quad(M, (.03, 3.6, 19.3 + i * .6), (.03, 4.5, 19.35 + i * .6), (.03, 4.5, 18.75 + i * .6), (.03, 3.6, 18.7 + i * .6), rgb(c)) for i, c in enumerate(('#1c1c1c', '#f2c62a', '#c8302c'))]
    lod == 0 and [M.rod((sg * 2.62, .9, q), (sg * 2.62, .3, q), .22, rgb('#1a1a1a'), 6) for sg in (-1, 1) for q in (-10, -2, 6)]; M.rod((-1.4, 1.4, -15), (-1.4, 5.0, -15), .06, WHITE, 4); return M


def vlaggen(lod, W=17.0, H=6.2, drop=1.0):
    """bunting over the road between two poles: small yellow and black pennants, now and then a red one"""
    M = Mesh(); C = [rgb(c) for c in ('#f4d01e', '#1e1e1e', '#f4d01e', '#f2eee2', '#1e1e1e', '#cf2f2a')]; y = lambda u: H - drop * (1 - (2 * u - 1) ** 2); n = (26, 18, 9)[lod]
    for sg in (-1, 1): M.rod((sg * W / 2, -2.5, 0), (sg * W / 2, H + .4, 0), .075, WHITE, 6, .05); ball(M, (sg * W / 2, H + .46, 0), (.1,) * 3, rgb('#f4d01e'), 6)
    for i in range(n):
        a, b = i / n, (i + 1) / n; xa, xb = -W / 2 + W * a, -W / 2 + W * b; M.rod((xa, y(a), 0), (xb, y(b), 0), .014, WHITE * .8, 3); m = (xa + xb) / 2; s = W / n * .42; q = y((a + b) / 2); c = C[i % 6]; h = s * 2.1; poly(M, [(m - s, q, 0), (m + s, q, 0), (m, q - h, -.10)], (0, 0, -1), c); poly(M, [(m + s, q, .015), (m - s, q, .015), (m, q - h, -.08)], (0, 0, 1), c)
    return M


def reuzenfiets(lod):
    """a racing bicycle six metres high in a field, painted yellow"""
    M = Mesh(); Y, K = rgb('#f2c81e'), rgb('#26282b'); n = (28, 18, 10)[lod]; r = 2.0; A, B = np.array((-3.0, r, 0)), np.array((3.1, r, 0))
    for c in (A, B):
        P = [c + np.array((math.cos(t), math.sin(t), 0)) * r for t in np.linspace(0, math.tau, n + 1)]; [M.rod(p, q, .13, K, 5) for p, q in zip(P, P[1:])]; [M.rod(c, c + (P[i] - c) * .97, .03, WHITE, 3) for i in range(0, n, max(1, n // 12))]; M.rod(c + (0, 0, -.3), c + (0, 0, .3), .16, K, 7)
    bb, st, hd, hb = np.array((-.35, 1.75, 0)), np.array((-1.25, 5.0, 0)), np.array((2.05, 4.9, 0)), np.array((2.35, 3.9, 0)); [M.rod(p, q, w, Y, 7) for p, q, w in ((bb, st, .16), (st + (.1, -.35, 0), hd, .15), (hb, bb, .19), (hd, hb, .19), (st + (.05, -.3, 0), A, .09), (bb, A, .11), (hb, B, .12))]
    M.rod(st, st + (-.25, .75, 0), .1, K, 6); M.box(st + (-.25, .85, 0), (1.35, .16, .5), K); M.rod(hd, hd + (-.1, .5, 0), .1, K, 6); c = hd + (.45, .5, 0); M.rod(hd + (-.1, .5, 0), c, .09, K, 6); M.rod(c + (0, 0, -.95), c + (0, 0, .95), .09, K, 6)
    for z in (-.95, .95): D = [c + (0, 0, z), c + (.55, -.1, z), c + (.75, -.6, z), c + (.35, -1.05, z), c + (-.15, -1.05, z)]; [M.rod(p, q, .09, K, 5) for p, q in zip(D, D[1:])]
    M.rod(bb + (0, 0, -.2), bb + (0, 0, .2), .62, IRON, (16, 10, 6)[lod]); M.rod(bb + (0, 0, -.25), bb + (.85, -.75, -.25), .08, IRON, 4); M.rod(bb + (0, 0, .25), bb + (-.85, .75, .25), .08, IRON, 4); [M.box(c_ + (0, -r, 0), (1.6, .5, 1.6), rgb('#8a8478')) for c_ in (A, B)]; return M


def trekpaard(lod):
    """a Brabant draught horse before a farm cart with milk churns; it looks towards −x"""
    M = Mesh(); B_, D_, L_ = rgb('#8f5230'), rgb('#4e2c1c'), rgb('#e2cfae'); n = (14, 9, 6)[lod]; f = lambda c, r, col, m=n: ball(M, c, r, col, m)
    f((0, 1.55, 0), (1.12, .56, .48), B_); f((-.85, 1.62, 0), (.55, .58, .46), B_); f((.85, 1.66, 0), (.58, .60, .50), B_)
    M.rod((-1.1, 1.8, 0), (-1.75, 2.5, 0), .36, B_, 8, .22); f((-1.98, 2.52, 0), (.42, .22, .18), B_, 9); f((-2.28, 2.38, 0), (.19, .16, .15), D_, 7); [M.rod((-1.72, 2.68, s * .1), (-1.68, 2.88, s * .13), .05, B_, 4, .01) for s in (-1, 1)]; [M.box((-1.15 - .11 * i, 2.05 + .115 * i, 0), (.2, .22, .1), D_, 0, .8) for i in range(6)]; f((-2.0, 2.6, 0), (.08, .16, .19), L_, 5)
    for x, s in ((-.85, 1), (-.75, -1), (.85, 1), (1.0, -1)): M.rod((x, 1.35, s * .25), (x + .04, .75, s * .26), .19, B_, 7, .12); M.rod((x + .04, .75, s * .26), (x, .3, s * .26), .11, D_, 6, .10); lathe(M, x, s * .26, [(.10, .34), (.20, .06), (.19, 0)], 7, L_)
    M.rod((1.4, 1.9, 0), (1.62, 1.1, 0), .13, D_, 6, .05); lathe(M, 0, 0, [(0.01, 0), (0.01, .01)], 4, D_); C = [np.array((-1.12, 1.62 + math.sin(t) * .6, math.cos(t) * .5)) for t in np.linspace(0, math.tau, 11)]; [M.rod(p, q, .10, rgb('#3a2a20'), 5) for p, q in zip(C, C[1:])]
    [M.rod((-.95, 1.35, s * .62), (3.1, 1.05, s * .62), .05, WOOD, 5) for s in (-1, 1)]; M.box((4.3, 1.15, 0), (3.0, .14, 1.7), WOOD); [M.box((4.3, 1.5, s * .85), (3.0, .5, .07), rgb('#3f6a50')) for s in (-1, 1)]; M.box((5.78, 1.5, 0), (.07, .5, 1.7), rgb('#3f6a50'))
    for s in (-1, 1):
        k = (16, 10, 7)[lod]; c = np.array((4.3, .72, s * 1.0)); P = [c + np.array((math.cos(t), math.sin(t), 0)) * .7 for t in np.linspace(0, math.tau, k + 1)]; [M.rod(p, q, .06, rgb('#a5422f'), 4) for p, q in zip(P, P[1:])]; [M.rod(c, P[i], .035, rgb('#a5422f'), 3) for i in range(0, k, 2)]
    M.rod((4.3, .72, -1.05), (4.3, .72, 1.05), .07, IRON, 5); [lathe(M, x, z, [(.2, 1.22), (.2, 1.7), (.12, 1.85), (.13, 1.95), (.02, 1.97)], 8, rgb('#b9bec2')) for x in (3.4, 3.95, 4.5, 5.1) for z in (-.4, .4)]; return M


def vaten(lod):
    """three barrels set up as tables, one more on its side with a tap, glasses of beer, a parasol"""
    M = Mesh(); n = (12, 8, 6)[lod]
    for x, z in ((-1.7, 0), (0, .7), (1.6, -.1)):
        lathe(M, x, z, [(.30, 0), (.38, .35), (.39, .6), (.31, 1.0), (.0, 1.01)], n, rgb('#8a5a34')); lod < 2 and [lathe(M, x, z, [(r, y), (r, y + .06)], n, IRON) for r, y in ((.345, .12), (.395, .42), (.35, .86))]
        if lod == 0: [lathe(M, x + a, z + b, [(.045, 1.01, rgb('#d9962a')), (.055, 1.16, rgb('#e6aa3a')), (.055, 1.17, WHITE), (.05, 1.21, WHITE), (.01, 1.215, WHITE)], 6) for a, b in ((-.14, .05), (.1, -.12), (.13, .13))]
    M.rod((0, 0, .7), (0, 2.9, .7), .04, WHITE, 5); k = 8; P = [(math.cos(math.tau * i / k) * 1.7, 2.35, .7 + math.sin(math.tau * i / k) * 1.7) for i in range(k)]; [M.tri([(0, 2.95, .7), P[i], P[(i + 1) % k]], [(0, 1, 0)] * 3, [rgb('#f4d01e') if i % 2 else rgb('#1e1e1e')] * 3) or M.tri([(0, 2.93, .7), P[(i + 1) % k], P[i]], [(0, -1, 0)] * 3, [(rgb('#f4d01e') if i % 2 else rgb('#1e1e1e')) * .7] * 3) for i in range(k)]; return M


def wortel(lod):
    """a stretch of a sunken lane's bank laid bare: the beech roots over it, stones, a rotten post. 4 m; the bank rises behind it (+z)"""
    M = Mesh(); R = np.random.default_rng(12); K = [rgb(c) for c in ('#6a5846', '#7a6650', '#5a4a3b')]
    for k in range((9, 5, 3)[lod]):
        x = R.uniform(-1.9, 1.9); p = np.array((x, 2.5 + R.uniform(-.2, .3), 1.75)); m = (6, 4, 2)[lod]; r = R.uniform(.09, .2)
        for i in range(m): q = p + np.array((R.uniform(-.45, .45), -2.6 / m, -1.8 / m + R.uniform(-.12, .06))); M.rod(p, q, r * (1 - i / m * .75), K[k % 3], (6, 5, 4)[lod], r * (1 - (i + 1) / m * .75)); p = q
    [M.box((R.uniform(-1.9, 1.9), R.uniform(.02, .2), R.uniform(-.5, 0)), (R.uniform(.2, .5), R.uniform(.12, .26), R.uniform(.2, .4)), rgb('#8a8072') * R.uniform(.8, 1.1), R.uniform(0, 3), R.uniform(-.3, .3)) for _ in range((6, 3, 0)[lod])]; return M


def podium(lod):
    """the winners' steps at the end of the road: a round of setts with a stone rim, three blocks in yellow and black, tubs of flowers"""
    M = Mesh(); n = (28, 18, 12)[lod]; R = np.random.default_rng(3); a = [math.tau * i / n for i in range(n + 1)]; T = rgb('#8e877b'); up_ = (0, 1, 0)
    for r0, r1 in ((0, 2.2), (2.2, 4.2), (4.2, 8.4)) if lod == 0 else ((0, 8.4),):
        for i in range(n): p = lambda r, t: (math.cos(t) * r, .05, max(-.9, math.sin(t) * r)); quad(M, p(r0, a[i + 1]), p(r1, a[i + 1]), p(r1, a[i]), p(r0, a[i]), T * R.uniform(.88, 1.08)) if r0 else M.tri([(0, .05, 0), p(r1, a[i + 1]), p(r1, a[i])], [up_] * 3, [T * R.uniform(.9, 1.06)] * 3)
    for i in range(n):
        t = (a[i] + a[i + 1]) / 2
        if math.sin(t) * 8.5 > -.7: M.box((math.cos(t) * 8.5, -.35, math.sin(t) * 8.5), (.28, .86, 8.5 * math.tau / n * 1.02), SAND2, -t)
    M.box((0, -.35, -.98), (16.8, .84, .24), SAND2)
    Y, K = rgb('#f2c81e'), rgb('#232427')
    for x, h in ((0, 1.05), (-1.7, .7), (1.7, .48)): M.box((x, h / 2 + .05, 3.2), (1.6, h, 1.5), K); M.box((x, h + .08, 3.2), (1.66, .08, 1.56), Y); M.box((x, h * .55 + .05, 2.43), (.5, h * .42, .04), Y)
    for x in (-3.6, 3.6): lathe(M, x, 3.0, [(.42, .05), (.5, .6), (.46, .62), (.0, .62)], (10, 8, 6)[lod], rgb('#a5614a')); [ball(M, (x + R.uniform(-.3, .3), .8 + R.uniform(0, .2), 3.0 + R.uniform(-.3, .3)), (.2, .18, .2), rgb(('#e8c02a', '#c23a30', '#f2ede2')[j % 3])) for j in range((7, 4, 2)[lod])]
    return M


KIT = {'vl_stadhuis': stadhuis, 'vl_walburga': walburga, 'vl_molen': molen, 'vl_watermolen': watermolen, 'vl_aakboat': aak, 'vl_vlaggenlijn': vlaggen, 'vl_reuzenfiets': reuzenfiets, 'vl_trekpaard': trekpaard, 'vl_vaten': vaten, 'vl_wortel': wortel, 'vl_hop': hop, 'vl_podium': podium}
if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l in (0, 1, 2): A[k + ('', '-lod1', '-lod2')[l]] = f(l).out()
        print(k, [A[k + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    d = os.path.join(ROOT, 'models/flanders'); os.makedirs(d, exist_ok=True); t = json.dumps({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'The Flemish Ardennes — tools/flanders/kit.py', 'assets': A}, separators=(',', ':')); open(os.path.join(d, 'kit.json'), 'w').write(t); print(len(t) // 1024, 'KB,', len(gzip.compress(t.encode(), 6, mtime=0)) // 1024, 'KB zipped')
