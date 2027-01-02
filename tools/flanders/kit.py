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

def venster(M, x, y, w, h, z, lod, frame=WHITE):
    """a plain upright window in the plane z, looking out along −z: a frame, the glass, a cross"""
    M.box((x, y + h / 2, z - .03), (w + .3, h + .3, .1), frame); M.box((x, y + h / 2, z - .06), (w, h, .1), PANE)
    if lod == 0: M.box((x, y + h / 2, z - .09), (.07, h, .08), frame); M.box((x, y + h * .62, z - .09), (w, .07, .08), frame)
def gildehuizen(lod):
    """[flanders, second round] one side of the Markt: four guild houses in a row, stepped, bell and pointed gables over brick, stone and render, shops and awnings below. Fronts face −z; 33 m long, 10.5 m deep"""
    M = Mesh(); D = 10.5; g = 3.7; H = [(8.6, 12.4, 3, '#9c4f3c', 'trap', '#d8ccb0', '#c23a30'), (7.4, 11.0, 3, '#d9cfb8', 'klok', '#a89c84', None), (9.2, 13.2, 3, '#b2623f', 'trap', '#e6dcc4', '#e8b52e'), (7.8, 10.4, 2, '#ece4d2', 'tuit', '#8f8470', '#3a6fa8')]; x = -sum(h[0] for h in H) / 2
    for i, (w, h, fl, wall, kind, trim, awn) in enumerate(H):
        xc = x + w / 2; wall, trim = rgb(wall), rgb(trim); fh = (h - g) / fl; rise = w * (.66 if kind != 'tuit' else .58); yr = h + rise * .9
        M.box((xc, h / 2, D / 2), (w - .04, h, D), wall); M.box((xc, .35, -.06), (w, .7, .14), SAND2 * .8); M.box((xc, g, -.08), (w, .24, .22), trim)
        dx = xc - w * .30; M.box((dx, 1.3, -.04), (1.3, 2.6, .1), trim); M.box((dx, 1.22, -.08), (1.02, 2.44, .1), rgb(('#2f4a38', '#5a2f24', '#27384f', '#3a2a20')[i])); sx, sw = xc + w * .14, w * .48
        M.box((sx, 1.75, -.04), (sw, 2.3, .1), WHITE); M.box((sx, 1.8, -.08), (sw - .3, 1.9, .1), PANE); lod == 0 and [M.box((sx + q * sw / 3, 1.8, -.11), (.08, 1.9, .08), WHITE) for q in (-.5, .5)]
        if awn:
            n = 7 if lod == 0 else 1; a0, a1 = sx - sw / 2 - .3, sx + sw / 2 + .3
            for k in range(n): u, v = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; c = rgb(awn) if k % 2 == 0 else WHITE; quad(M, (u, 3.25, -.1), (u, 2.6, -2.0), (v, 2.6, -2.0), (v, 3.25, -.1), c); quad(M, (u, 3.22, -.1), (v, 3.22, -.1), (v, 2.57, -2.0), (u, 2.57, -2.0), c * .7)
            M.box((sx, 2.45, -2.0), (a1 - a0, .3, .04), rgb(awn))
        for f in range(fl):
            y0 = g + fh * f; [venster(M, xc + (j - 1) * w * .29, y0 + fh * .24, w * .16, fh * .56, 0, lod, WHITE if kind != 'klok' else trim * 1.15) for j in range(3)]; M.box((xc, y0 + fh, -.06), (w, .16, .18), trim)
            if lod == 0 and kind == 'trap': [M.box((xc + (j - 1) * w * .29, y0 + fh * .24 + fh * .56 + .28, -.05), (w * .16 + .5, .22, .14), trim) for j in range(3)]
        if kind == 'trap':
            n = 6
            for k in range(n): wk = w * (1 - k / n); M.box((xc, h + rise * (k + .5) / n, .2), (wk, rise / n + .02, .5), wall); lod < 2 and [M.box((xc + sg * (wk / 2 - w / n / 4), h + rise * (k + 1) / n + .06, .2), (w / n / 2 + .14, .14, .62), trim) for sg in (-1, 1)]
            M.box((xc, h + rise + .45, .2), (.46, .9, .46), trim)
        elif kind == 'klok':
            n = (9, 6, 4)[lod]
            for k in range(n): t0, t1 = k / n, (k + 1) / n; hw = lambda t: w / 2 * (.30 + .70 * (1 - t) ** 1.7) * (1 if t < .86 else .8); wk = hw((t0 + t1) / 2) * 2; M.box((xc, h + rise * (t0 + t1) / 2, .2), (wk, rise / n + .02, .5), wall); lod < 2 and [M.box((xc + sg * wk / 2, h + rise * (t0 + t1) / 2, .2), (.18, rise / n + .02, .6), trim) for sg in (-1, 1)]
            M.box((xc, h + rise + .12, .2), (w * .34, .24, .66), trim); lathe(M, xc, .2, [(w * .13, h + rise + .24), (w * .10, h + rise + .7), (.02, h + rise + 1.0)], 6, trim)
        else:
            poly(M, [(x + .02, h, -.02), (xc, h + rise, -.02), (x + w - .02, h, -.02)], (0, 0, -1), wall); [M.rod((x + (w if sg > 0 else 0), h, -.06), (xc, h + rise + .1, -.06), .13, trim, 4) for sg in (-1, 1)]; M.box((xc, h + rise + .5, .2), (.5, 1.1, .5), trim); [M.box((x + (w - .3 if sg > 0 else .3), h + .3, .1), (.6, .6, .5), trim) for sg in (-1, 1)]
        venster(M, xc, h + rise * .12, w * .13, rise * .30, -.05 if kind != 'tuit' else -.02, lod, WHITE)
        quad(M, (x + .03, h, .45), (x + .03, h, D), (xc, yr, D), (xc, yr, .45), SLATE if i % 2 else RED * .92); quad(M, (x + w - .03, h, D), (x + w - .03, h, .45), (xc, yr, .45), (xc, yr, D), (SLATE if i % 2 else RED * .92) * .9); poly(M, [(x, h, D), (xc, yr, D), (x + w, h, D)], (0, 0, 1), wall * .9); poly(M, [(x, h, .45), (x + w, h, .45), (xc, yr, .45)], (0, 0, -1), wall * .9)
        lod < 2 and M.box((xc + w * .3, yr - .4, D * .62), (.8, 2.6, .8), BRICK)
        x += w
    W = sum(h[0] for h in H) / 2
    for sg, h in ((-1, H[0][1]), (1, H[-1][1])):
        if lod < 2: [(M.box((sg * (W + .0), y, zc), (.12, 1.9, 1.3), WHITE), M.box((sg * (W + .04), y, zc), (.12, 1.6, 1.0), PANE)) for y in (5.4, 8.6) for zc in (3.2, 7.4)]
    return M
def terras(lod):
    """a café's terrace: three parasols in the town's colours, round tables, wicker chairs, tubs of flowers at its ends. 13 m long, its back (+z) to the café"""
    M = Mesh(); R = np.random.default_rng(8); n = (10, 8, 6)[lod]; K = ('#f4d01e', '#1e1e1e'), ('#f2ede2', '#c23a30'), ('#f4d01e', '#1e1e1e'); CH = rgb('#b98a4a')
    for (c1, c2), x in zip(K, (-4.3, 0, 4.3)):
        M.rod((x, 0, 0), (x, 2.75, 0), .04, WHITE, 5); k = 8; P = [(x + math.cos(math.tau * i / k) * 2.0, 2.25, math.sin(math.tau * i / k) * 2.0) for i in range(k)]
        for i in range(k): c = rgb(c1) if i % 2 else rgb(c2); M.tri([(x, 2.85, 0), P[i], P[(i + 1) % k]], [(0, 1, 0)] * 3, [c] * 3); M.tri([(x, 2.83, 0), P[(i + 1) % k], P[i]], [(0, -1, 0)] * 3, [c * .7] * 3)
        for tx, tz in ((x - 1.0, -.7), (x + 1.0, .6)):
            lathe(M, tx, tz, [(.05, 0), (.05, .72), (.45, .72), (.45, .77), (0, .77)], n, WHITE * .92)
            if lod == 0: [lathe(M, tx + a, tz + b, [(.04, .77, rgb('#d9962a')), (.05, .9, rgb('#e6aa3a')), (.05, .93, WHITE), (.01, .94, WHITE)], 6) for a, b in ((-.15, .05), (.12, -.1))]
            for a in (.6, 2.7, 4.6) if lod < 2 else ():
                cx, cz = tx + math.cos(a) * .85, tz + math.sin(a) * .85; M.box((cx, .24, cz), (.4, .46, .4), CH * .85, -a); M.box((cx + math.cos(a) * .2, .72, cz + math.sin(a) * .2), (.06, .52, .4), CH, -a)
    for x in (-6.4, 6.4): M.box((x, .3, 0), (.6, .6, 1.8), rgb('#6a5846')); [ball(M, (x + R.uniform(-.15, .15), .72 + R.uniform(0, .12), R.uniform(-.75, .75)), (.24, .2, .24), rgb(('#c23a30', '#e8c02a', '#f2ede2', '#4f8a3a')[j % 4]), 6) for j in range((8, 5, 3)[lod])]
    return M
def steenbakkerij(lod):
    """a brick works by the river: the long kiln under its tiled roof, a chimney of forty metres, an open drying shed, stacks of bricks and a heap of clay in the yard, the office. Its front (−z) to the road; 64 m long, 40 m deep"""
    M = Mesh(); R = np.random.default_rng(31); TILE, B2, DARK = rgb('#8f4a38'), rgb('#b86a4c'), rgb('#3a2c26')
    M.box((-6, 3, 18), (44, 6, 13), BRICK); quad(M, (-28.6, 5.9, 11.1), (-28.6, 10.2, 18), (16.6, 10.2, 18), (16.6, 5.9, 11.1), TILE); quad(M, (16.6, 5.9, 24.9), (16.6, 10.2, 18), (-28.6, 10.2, 18), (-28.6, 5.9, 24.9), TILE * .9)
    for sg in (-1, 1): xe = -6 + sg * 22; poly(M, [(xe, 6, 11.5), (xe, 10.1, 18), (xe, 6, 24.5)][::sg], (sg, 0, 0), BRICK * .95)
    for k in range(9):
        x = -25 + k * 4.75; M.box((x, 1.7, 11.46), (2.3, 3.4, .12), DARK); lod < 2 and M.box((x, 3.55, 11.42), (2.9, .4, .16), SAND2); lod == 0 and [M.box((x + sg * 1.3, 1.7, 11.42), (.3, 3.4, .16), BRICK * .85) for sg in (-1, 1)]
    lod < 2 and M.box((-6, 7.4, 11.0), (12, 1.3, .14), WHITE) and None; lod < 2 and M.box((-6, 7.4, 10.95), (11.5, .9, .14), rgb('#27384f'))
    cx, cz, n = 23, 19, (14, 10, 7)[lod]; lathe(M, cx, cz, [(2.7, 0), (2.6, 3.2, BRICK * .9), (2.15, 3.5), (1.25, 40), (1.5, 40.3, DARK), (1.5, 41.6, DARK), (1.2, 42, DARK), (.02, 42, DARK)], n, BRICK)
    if lod < 2: [lathe(M, cx, cz, [(r + .08, y), (r + .08, y + .5)], n, SAND2) for y, r in ((12, 1.95), (24, 1.66), (35, 1.38))]
    # the drying shed: a long roof on posts, racks of raw bricks under it
    for sg in (-1, 1): quad(M, *[(x, y, z) for x, y, z in ((-30, 3.3, 33 + sg * 4.2), (-30, 4.8, 33), (8, 4.8, 33), (8, 3.3, 33 + sg * 4.2))][::sg], TILE * (1 if sg < 0 else .88)); [M.box((x, 1.65, 33 + sg * 3.6), (.26, 3.3, .26), WOOD2) for x in np.arange(-29.5, 8.1, (4.7, 9.4, 18.8)[lod])]
    [M.box((x, .9, 33), (7.2, 1.8, 4.6), B2 * R.uniform(.9, 1.05)) for x in (-25.5, -16, -6.5, 3)]
    # the yard
    for x, z, w, h in ((-22, 4, 3.2, 1.5), (-17.5, 5.5, 3.2, 1.9), (-9, 3.5, 4.4, 1.3), (2, 5, 3.2, 1.7), (6.4, 4, 3.2, 1.1), (12, 6.5, 2.2, 1.5)):
        M.box((x, h / 2, z), (w, h, 2.1), B2 * R.uniform(.86, 1.06), R.uniform(-.12, .12)); lod == 0 and [M.box((x, h * q, z - 1.07), (w, .04, .04), DARK) for q in (.33, .66)]
    ball(M, (-29, .3, 5), (4.4, 1.9, 3.2), rgb('#8a7358'), (10, 7, 5)[lod]); lod < 2 and [M.rod((-24.5 + d, 0, 7.5), (-24.5 + d, 1.0, 7.5), .5, DARK, 8) or M.box((-24.5, .85, 8.6), (1.3, .5, 1.9), WOOD) for d in (0,)]
    M.box((27, 2.3, 6), (7, 4.6, 6), B2); quad(M, (23.3, 4.5, 2.8), (23.3, 7.2, 6), (30.7, 7.2, 6), (30.7, 4.5, 2.8), TILE); quad(M, (30.7, 4.5, 9.2), (30.7, 7.2, 6), (23.3, 7.2, 6), (23.3, 4.5, 9.2), TILE * .9); [poly(M, [(27 + sg * 3.5, 4.6, 3), (27 + sg * 3.5, 7.1, 6), (27 + sg * 3.5, 4.6, 9)][::sg], (sg, 0, 0), B2 * .95) for sg in (-1, 1)]
    M.box((25.3, 1.15, 2.96), (1.1, 2.3, .1), rgb('#2f4a38')); [venster(M, x, 1.2, 1.1, 1.5, 3.0, lod) for x in (27.4, 29.4)]
    return M
def roeiboot(lod):
    """a rowing boat of four and a half metres, green with a white strake, its oars shipped; y 0 the water, its length along z"""
    M = Mesh(); m = (10, 7, 5)[lod]; t = np.linspace(-2.25, 2.25, m); w = .82 * np.sqrt(np.clip(1 - (t / 2.4) ** 4, 0, 1)); G, W1 = rgb('#2f5a42'), rgb('#b39d78')
    for sg in (-1, 1): V = np.stack([np.stack([sg * w * k, np.full(m, y), t], 1) for k, y in ((.5, -.25), (.9, .0), (1., .34), (1.02, .44))]); C = np.stack([np.tile(e, (m, 1)) for e in (G * .7, G, G, WHITE)]); M.grid(V, C, flip=sg < 0); M.grid(V, C * .55, flip=sg > 0)
    M.grid(np.stack([np.stack([sg * w * .6, np.full(m, -.12), t], 1) for sg in (-1, 0, 1)]), np.tile(W1 * .7, (3, m, 1))); [M.box((0, .28, d), (1.5, .06, .3), W1) for d in (-.9, .5, 1.7)]
    if lod < 2: [(M.rod((sg * .8, .46, .3), (sg * .55, .42, -2.3), .03, W1, 4), M.box((sg * .5, .43, -2.6), (.16, .03, .7), W1)) for sg in (-1, 1)]
    return M
def reiger(lod):
    """a grey heron standing at the water's edge, looking towards −x"""
    M = Mesh(); G, L, D, Y = rgb('#98a2ad'), rgb('#dfe3e6'), rgb('#3a4048'), rgb('#d9a836'); n = (9, 7, 5)[lod]
    [M.rod((.02, 0, sg * .05), (0, .58, sg * .05), .016, rgb('#8a7a4a'), 4) for sg in (-1, 1)]; ball(M, (.04, .8, 0), (.30, .17, .14), G, n); ball(M, (.14, .82, 0), (.24, .11, .15), rgb('#6f7a86'), n); M.rod((.3, .76, 0), (.48, .62, 0), .06, D, 4, .02)
    M.rod((-.2, .86, 0), (-.30, 1.12, 0), .05, L, 5, .04); M.rod((-.30, 1.12, 0), (-.22, 1.3, 0), .04, L, 5, .035); ball(M, (-.27, 1.34, 0), (.085, .055, .05), L, 6); M.rod((-.24, 1.37, 0), (-.08, 1.40, 0), .016, D, 3, .004); M.rod((-.33, 1.33, 0), (-.58, 1.29, 0), .024, Y, 4, .004)
    return M
def steiger(lod):
    """a landing stage of boards on piles, eight metres out over the water from the bank (z 0 the bank, +z the water; y 0 the bank's top)"""
    M = Mesh(); R = np.random.default_rng(5); n = (16, 8, 2)[lod]
    for i in range(n): M.box((0, .1, 8.6 * (i + .5) / n - .6), (1.8, .08, 8.6 / n - (.04 if lod < 2 else 0)), mix(WOOD, WOOD2, R.uniform(0, .7)))
    [M.rod((sg * .85, -3, z), (sg * .85, .75 if z > 7 else .1, z), .09, WOOD2, 5) for sg in (-1, 1) for z in (.2, 2.8, 5.4, 7.8)]; return M
def scherm(lod):
    """the fans' big screen on its truss, the race on it, a low stage before it and speakers at its sides. Its front (−z) to the road; 14 m wide, 9 m high"""
    M = Mesh(); K, Y = rgb('#232427'), rgb('#f2c81e')
    [M.box((sg * 5.0, 4.6, .3), (.5, 9.2, .5), K) for sg in (-1, 1)]; M.box((0, 9.0, .3), (10.5, .5, .5), K); M.box((0, 5.9, .3), (9.6, 5.4, .3), K); M.box((0, 2.75, .2), (9.6, .8, .12), Y); lod < 2 and [M.box((x, 2.75, .12), (.5, .8, .06), K) for x in np.arange(-4.2, 4.3, 1.4)]
    z = .12; poly(M, [(-4.6, 5.3, z), (-4.6, 8.4, z), (4.6, 8.4, z), (4.6, 5.3, z)], (0, 0, -1), rgb('#86b8de')); poly(M, [(-4.6, 3.4, z), (-4.6, 5.3, z), (4.6, 5.3, z), (4.6, 3.4, z)], (0, 0, -1), rgb('#5f8f3c')); poly(M, [(-2.6, 3.4, z - .02), (-.5, 5.3, z - .02), (.7, 5.3, z - .02), (3.4, 3.4, z - .02)], (0, 0, -1), rgb('#8a8378'))
    if lod < 2:      # (a rider in yellow on the stones, the crowd a band of colour)
        [M.box((-4.3 + .46 * i, 5.42, z - .04), (.36, .34, .04), rgb(('#f2c81e', '#c23a30', '#f2ede2', '#2f5a9a', '#1e1e1e')[i % 5])) for i in range(20) if abs(-4.3 + .46 * i - .1) > .9]
        for x, s in ((.5, 1.0), (-1.1, .7)): [M.box((x + a * s, 3.75 + b * s, z - .06), (c * s, d * s, .04), e) for a, b, c, d, e in ((0, .75, .42, .5, Y), (.05, 1.18, .24, .24, rgb('#e2b893')), (0, .28, .3, .5, K), (-.28, 0, .3, .3, K * 1.6), (.3, 0, .3, .3, K * 1.6))]
    M.box((0, .5, -2.6), (11, 1.0, 4.2), K * 1.5); M.box((0, 1.03, -2.6), (11.1, .06, 4.3), rgb('#7a624a')); [M.box((sg * 6.5, 1.6, -.6), (1.2, 3.2, 1.1), K) for sg in (-1, 1)]; lod == 0 and [ball(M, (sg * 6.5, y, -1.16), (.36, .36, .05), K * 2.2, 8) for sg in (-1, 1) for y in (.9, 2.3)]
    return M
def tulpen(lod):
    """a strip of a bulb field in April, 12 m along the road and 18 m deep: rows of tulips in bands of one colour"""
    M = Mesh(); C = [rgb(c) for c in ('#d12f2a', '#f2c81e', '#e8709a', '#f2ede2', '#ef7d1e', '#7a3a9a')]; G = rgb('#3f7a34'); n = 24
    if lod == 2: [M.box((0, .3, -9 + 3 * (b + .5)), (12, .5, 2.7), C[b]) for b in range(6)]; return M
    for i in range(n): z = -9 + 18 * (i + .5) / n; M.box((0, .44, z), (12, .18, .36), C[i // 4]); lod == 0 and M.box((0, .17, z), (12, .36, .26), G)
    lod == 1 and [M.box((0, .16, -9 + 3 * (b + .5)), (12, .3, 2.9), G * .9) for b in range(6)]
    return M
def duivenwagen(lod):
    """the pigeon fanciers' lorry: an old flatbed stacked with wicker baskets, some lids thrown open; it looks towards −x"""
    M = Mesh(); R = np.random.default_rng(9); G, K, W_ = rgb('#3f6a50'), rgb('#232427'), rgb('#c9a35e')
    M.box((-2.5, 1.45, 0), (1.5, 1.7, 2.0), G); M.box((-2.5, 1.85, 0), (1.54, .6, 1.8), PANE); M.box((-3.65, 1.05, 0), (1.0, .9, 1.7), G); M.box((-2.5, 2.34, 0), (1.6, .1, 2.1), G * .8); M.box((.9, .78, 0), (5.2, .16, 2.3), WOOD); M.box((-.2, .55, 0), (7.4, .2, 1.1), K)
    [M.rod((x, .42, sg * 1.0), (x, .42, sg * 1.25), .42, K, (12, 8, 6)[lod]) for x in (-3.3, 2.1) for sg in (-1, 1)]
    for i in range(4):
        for j in range(2):
            for k in range(3 - (i + j) % 2):
                c = (-.9 + i * 1.22, 1.06 + k * .42, -.55 + j * 1.1); M.box(c, (1.14, .38, 1.0), W_ * R.uniform(.82, 1.05)); lod == 0 and M.box((c[0], c[1], c[2]), (1.16, .05, 1.02), rgb('#8a6a3a'))
    lod < 2 and [M.box((x, 2.25, z), (1.1, .04, .9), W_ * .9, 0, .9) for x, z in ((.3, .55), (2.8, -.55))]; return M
def herbergbord(lod):
    """an inn's sign on its post by the road: a board with a golden sun, hung from an iron arm"""
    M = Mesh(); M.rod((0, -.4, 0), (0, 3.5, 0), .09, WOOD2, 6); ball(M, (0, 3.56, 0), (.12,) * 3, GOLD, 6); M.rod((0, 3.2, 0), (1.25, 3.2, 0), .03, IRON, 4); M.rod((0, 2.6, 0), (.8, 3.2, 0), .02, IRON, 3)
    M.box((.72, 2.62, 0), (.95, .8, .06), rgb('#2f4a38')); M.box((.72, 2.62, 0), (1.03, .88, .03), GOLD * .9); [ball(M, (.72, 2.62, sg * .04), (.24, .24, .02), GOLD, 8) for sg in (-1, 1)]; [M.rod((x, 3.2, 0), (x, 3.02, 0), .012, IRON, 3) for x in (.38, 1.06)]; return M

def spoor(lod):
    """twelve metres of the vicinal tramway's metre-gauge track beside the road: sleepers in a bed of cinders, two rails; its length along x"""
    M = Mesh(); M.box((0, .03, 0), (12, .14, 2.3), rgb('#6a6158'))
    if lod < 2: [M.box((0, .16, sg * .5), (12, .12, .07), rgb('#4a4744')) for sg in (-1, 1)]
    if lod == 0: [M.box((-6 + 12 * (i + .5) / 16, .105, 0), (.22, .05, 1.8), WOOD2) for i in range(16)]
    return M
def stoomtram(lod):
    """the steam tram at its halt: a boxed-in engine in dark green and two cream carriages with open platforms; it looks towards −x, 22 m long, y 0 the rails' bed"""
    M = Mesh(); G, C, K, RD = rgb('#2f4a38'), rgb('#e6dcc0'), rgb('#232427'), rgb('#7a2f26'); y0 = .34
    M.box((-8, y0 + 1.25, 0), (4.6, 2.1, 2.15), G); M.box((-8, y0 + .18, 0), (4.8, .5, 2.25), RD); M.box((-8, y0 + 2.42, 0), (5.1, .12, 2.5), K * 1.4); M.rod((-9.3, y0 + 2.4, 0), (-9.3, y0 + 3.5, 0), .2, K, 8, .26); M.rod((-7.6, y0 + 2.4, 0), (-7.6, y0 + 2.8, 0), .24, rgb('#b08a3a'), 8)
    [M.box((-8 + q, y0 + 1.7, sg * 1.08), (.8, .7, .06), PANE) for q in (-1.4, 0, 1.4) for sg in (-1, 1)]; M.box((-10.32, y0 + 1.7, 0), (.06, .7, 1.5), PANE); lod < 2 and ball(M, (-10.4, y0 + .95, 0), (.12, .16, .16), rgb('#f2e6a8'), 6)
    for x in (-1.6, 6.2):
        M.box((x, y0 + 1.3, 0), (6.0, 1.9, 2.1), C); M.box((x, y0 + .62, 0), (6.04, .56, 2.14), G); M.box((x, y0 + 2.36, 0), (7.4, .12, 2.4), K * 1.4); M.box((x, y0 + .22, 0), (7.2, .2, 2.0), K); M.box((x, y0 + 2.5, 0), (5.2, .2, 1.2), C * .9)
        n = 5 if lod < 2 else 1; [M.box((x - 2.4 + 4.8 * (i + .5) / n, y0 + 1.62, sg * 1.06), (4.8 / n - .16, .74, .06), PANE) for i in range(n) for sg in (-1, 1)]
        if lod < 2: [M.box((x + e * 3.45, y0 + .8, sg * .95), (.06, 1.0, .06), K) for e in (-1, 1) for sg in (-1, 1)]; [M.box((x + e * 3.5, y0 + 1.28, 0), (.05, .05, 1.9), K) for e in (-1, 1)]
    [M.rod((x, .36, sg * .52), (x, .36, sg * .6), .36, K, (10, 8, 6)[lod]) for x in (-9.2, -6.8, -3.6, .4, 4.2, 8.2) for sg in (-1, 1)] if lod < 2 else None
    # the halt: a shelter of boards and a sign, behind the tram (+z)
    M.box((-1, 1.2, 3.4), (4.2, 2.4, .1), WOOD); [M.box((-1 + sg * 2.05, 1.2, 2.8), (.1, 2.4, 1.3), WOOD) for sg in (-1, 1)]; M.box((-1, 2.5, 2.7), (4.6, .1, 1.9), RD, 0, 0); M.box((-1, .45, 3.1), (3.6, .08, .4), WOOD2); M.rod((2.6, 0, 2.4), (2.6, 2.6, 2.4), .05, K, 5); M.box((2.6, 2.75, 2.4), (.9, .36, .05), rgb('#27384f')); M.box((2.6, 2.75, 2.4), (.98, .44, .03), WHITE)
    return M

def botenhuis(lod):
    """a tarred boathouse on piles at the river's bank, a red tiled roof, a deck of boards before its doors (−z, the water's side), a rowing boat turned over beside it"""
    M = Mesh(); T_, TILE = rgb('#3d3530'), rgb('#8f4a38'); R = np.random.default_rng(6)
    M.box((0, 1.5, 0), (7.4, 3.4, 5.4), T_); [M.box((x, -1.6, z), (.3, 3.6, .3), WOOD2) for x in (-3.4, 0, 3.4) for z in (-4.6, -2.4, 2.4)]; M.box((0, -.25, 0), (7.6, .3, 5.6), WOOD2)
    quad(M, (-3.95, 3.1, -3.0), (-3.95, 5.3, 0), (3.95, 5.3, 0), (3.95, 3.1, -3.0), TILE); quad(M, (3.95, 3.1, 3.0), (3.95, 5.3, 0), (-3.95, 5.3, 0), (-3.95, 3.1, 3.0), TILE * .9); [poly(M, [(sg * 3.7, 3.2, -2.7), (sg * 3.7, 5.2, 0), (sg * 3.7, 3.2, 2.7)][::sg], (sg, 0, 0), T_ * 1.1) for sg in (-1, 1)]
    M.box((-.9, 1.25, -2.72), (2.6, 2.5, .08), WHITE); M.box((-.9, 1.2, -2.76), (2.3, 2.3, .08), rgb('#2f5a42')); lod < 2 and M.box((-.9, 1.2, -2.8), (.08, 2.3, .06), WHITE); lod < 2 and venster(M, 2.3, 1.2, .9, 1.1, -2.7, lod)
    n = (10, 5, 1)[lod]; [M.box((-3.7 + 7.4 * (i + .5) / n, .0, -4.0), (7.4 / n - (.04 if lod < 2 else 0), .1, 2.6), mix(WOOD, WOOD2, R.uniform(0, .7))) for i in range(n)]
    B = roeiboot(max(lod, 1)); U = Mesh(); [U.P.append(p * np.array((1, -1, 1)) + np.array((0, .5, 0))) or U.N.append(q * np.array((1, -1, 1))) or U.C.append(c) for p, q, c in zip(B.P, B.N, B.C)]; put(M, U, .5, (5.6, 0, -1.2)); return M


KIT = {'vl_stadhuis': stadhuis, 'vl_walburga': walburga, 'vl_molen': molen, 'vl_watermolen': watermolen, 'vl_aakboat': aak, 'vl_vlaggenlijn': vlaggen, 'vl_reuzenfiets': reuzenfiets, 'vl_trekpaard': trekpaard, 'vl_vaten': vaten, 'vl_wortel': wortel, 'vl_hop': hop, 'vl_podium': podium, 'vl_gildehuizen': gildehuizen, 'vl_terras': terras, 'vl_steenbakkerij': steenbakkerij, 'vl_roeiboot': roeiboot, 'vl_reiger': reiger, 'vl_steiger': steiger, 'vl_scherm': scherm, 'vl_tulpen': tulpen, 'vl_duivenwagen': duivenwagen, 'vl_herbergbord': herbergbord, 'vl_spoor': spoor, 'vl_stoomtram': stoomtram, 'vl_botenhuis': botenhuis}
if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l in (0, 1, 2): A[k + ('', '-lod1', '-lod2')[l]] = f(l).out()
        print(k, [A[k + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    d = os.path.join(ROOT, 'models/flanders'); os.makedirs(d, exist_ok=True); t = json.dumps({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'The Flemish Ardennes — tools/flanders/kit.py', 'assets': A}, separators=(',', ':')); open(os.path.join(d, 'kit.json'), 'w').write(t); print(len(t) // 1024, 'KB,', len(gzip.compress(t.encode(), 6, mtime=0)) // 1024, 'KB zipped')
