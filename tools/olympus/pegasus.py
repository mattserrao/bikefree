#!/usr/bin/env python3
"""Pegasus, a horse of living marble with golden hooves and wing tips: one skin in rigid parts on fifteen bones (models/olympus/pegasus.json, js/world/toolbox/life/winged-horse.js moves them). Metres, a horse's own size, front −z, feet at y 0.      python3 tools/olympus/pegasus.py"""
import base64, gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
from cairo.sculpt import ball, limb, melt, cut, skin, ln
from olympus.figures import tone
WHITE, GREY, GOLD = '#f6f2ea', '#d9d4ca', '#dca63a'; A = lambda *v: np.array(v, float)
# bone: parent, where it turns (body space)
BONES = {'body': (None, (0, 1.35, 0)), 'neck': ('body', (0, 1.62, -.72)), 'head': ('neck', (0, 2.20, -1.12)), 'tail': ('body', (0, 1.56, .86)), 'wl1': ('body', (-.24, 1.66, -.36)), 'wl2': ('wl1', (-1.42, 1.72, -.44)), 'wr1': ('body', (.24, 1.66, -.36)), 'wr2': ('wr1', (1.42, 1.72, -.44)),
         'fl1': ('body', (-.18, 1.22, -.58)), 'fl2': ('fl1', (-.18, .72, -.56)), 'fr1': ('body', (.18, 1.22, -.58)), 'fr2': ('fr1', (.18, .72, -.56)), 'hl1': ('body', (-.19, 1.30, .62)), 'hl2': ('hl1', (-.19, .72, .72)), 'hr1': ('body', (.19, 1.30, .62)), 'hr2': ('hr1', (.19, .72, .72))}


def body(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); b = melt(ball(q, (0, 1.36, -.42), (.29, .36, .42)), ball(q, (0, 1.34, .08), (.30, .33, .52)), ball(q, (.09, 1.42, .56), (.23, .33, .38)), k=.12); b = melt(b, ball(q, (0, 1.40, -.74), (.21, .26, .22)), ball(q, (0, 1.64, -.40), (.10, .12, .30)), ball(q, (.17, 1.28, -.58), (.12, .24, .18)), ball(q, (.19, 1.28, .60), (.13, .28, .24)), k=.09); return melt(b, limb(q, (0, 1.52, -.62), (0, 1.78, -.82), .235, .200), k=.10)
def neck(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); n = melt(limb(q, (0, 1.58, -.66), (0, 1.98, -.96), .240, .160), limb(q, (0, 1.98, -.96), (0, 2.24, -1.10), .160, .130), k=.05); mane = np.maximum(np.abs(p[..., 0] + .012 * np.sin(p[..., 1] * 30)) - .035 - .012 * np.sin(p[..., 1] * 34 + p[..., 2] * 22), np.maximum(limb(p, (0, 1.72, -.50), (0, 2.34, -.94), .13, .10), -limb(p, (0, 1.60, -.70), (0, 2.22, -1.08), .10, .06))); return np.minimum(n, mane)
def head(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); h = melt(ball(q, (0, 2.27, -1.16), (.115, .135, .155)), limb(q, (0, 2.24, -1.22), (0, 2.02, -1.54), .112, .080), ball(q, (.050, 2.16, -1.18), (.074, .135, .115)), ball(q, (0, 2.0, -1.565), (.078, .080, .070)), k=.05); h = cut(h, ball(q, (.056, 2.02, -1.628), (.016, .020, .016)), k=.01); h = cut(h, ball(q, (.112, 2.23, -1.27), (.022, .020, .028)), k=.012); h = melt(h, ball(q, (.094, 2.23, -1.27), (.022, .022, .026)), k=.004); h = cut(h, limb(q, (0, 1.955, -1.63), (.06, 1.985, -1.52), .007, .005), k=.008)
    ear = limb(q, (.058, 2.38, -1.10), (.075, 2.52, -1.12), .034, .008); lock = limb(q, (0, 2.40, -1.16), (.01, 2.22, -1.33), .040, .012); return melt(h, ear, lock, k=.015)
def tail(p): return melt(*[limb(p, (0, 1.56, .84), (.03 * i, 1.46, 1.12), .055, .070) for i in (0,)], *[limb(p, (.02 * i, 1.46, 1.10), (.10 * i, .86 - .05 * abs(i), 1.62 + .05 * (i % 2)), .062, .014) for i in (-2, -1, 0, 1, 2)], k=.03) + .006 * np.sin(p[..., 1] * 40 + p[..., 0] * 60)
def fore(s): return (lambda p: melt(limb(p, (s * .18, 1.26, -.58), (s * .18, .74, -.56), .125, .062), ball(p, (s * .18, .72, -.57), (.060, .070, .062)), k=.05)), (lambda p: melt(limb(p, (s * .18, .73, -.565), (s * .18, .26, -.56), .056, .036), ball(p, (s * .18, .235, -.565), (.046, .050, .050)), limb(p, (s * .18, .22, -.57), (s * .18, .12, -.62), .038, .042), np.maximum(limb(p, (s * .18, .13, -.62), (s * .18, .02, -.655), .056, .080), -p[..., 1]), k=.022))
def hind(s): return (lambda p: melt(limb(p, (s * .19, 1.32, .60), (s * .19, .98, .56), .190, .115), limb(p, (s * .19, .98, .56), (s * .19, .74, .74), .110, .058), k=.05)), (lambda p: melt(ball(p, (s * .19, .73, .745), (.050, .075, .070)), limb(p, (s * .19, .72, .73), (s * .19, .28, .68), .050, .036), ball(p, (s * .19, .25, .68), (.046, .050, .050)), limb(p, (s * .19, .24, .67), (s * .19, .13, .62), .038, .042), np.maximum(limb(p, (s * .19, .13, .62), (s * .19, .02, .585), .056, .080), -p[..., 1]), k=.022))


def feather(m, root, d, back, L, w, col, tip, up=.0):
    """one feather: a long rounded blade from root along d, w wide towards back, a ridge down its middle, both faces"""
    d, back = A(*d) / np.linalg.norm(d), A(*back) / np.linalg.norm(back); n = np.cross(d, back); r = A(*root); T = [(0, .55), (.35, 1.), (.75, .95), (.93, .62), (1., .12)]
    for (a, wa), (b, wb) in zip(T, T[1:]):
        for s in (-1, 1): q = [r + d * L * a + n * .012, r + d * L * b + n * .012, r + d * L * b + back * s * w * wb / 2, r + d * L * a + back * s * w * wa / 2]; m.quad(*q, tip if b > .8 else col, both=True)
def wing(s):
    """inner and outer half, spread level: a rounded leading edge, coverts over long flight feathers; s −1 left, 1 right"""
    i, o = M(1), M(2); W0, E, H = A(s * .24, 1.66, -.36), A(s * 1.42, 1.72, -.44), A(s * 2.55, 1.72, -.30)
    for m, a, b, r0, r1 in ((i, W0, E, .105, .072), (o, E, H, .072, .030)): m.lathe(*a, [(r0 * (1 - t) + r1 * t, float(np.linalg.norm(b - a)) * t) for t in np.linspace(0, 1, 5)], 8, WHITE, axis=b - a)
    down = A(0, -.03, 1.)
    for k in range(11): t = (k + .3) / 11; feather(i, W0 + (E - W0) * t + A(0, -.02, .05), A(s * (.02 + .22 * t), -.05, 1.), A(1, 0, 0), .86 + .22 * t, .20, GREY, WHITE)
    for k in range(13): t = (k + .3) / 13; feather(i, W0 + (E - W0) * t + A(0, .035, .02), A(s * .10, -.03, 1.), A(1, 0, 0), .46, .16, WHITE, WHITE)
    for k in range(13): t = (k + .3) / 13; feather(i, W0 + (E - W0) * t + A(0, .065, -.01), A(s * .08, -.02, 1.), A(1, 0, 0), .25, .14, WHITE, GREY)
    for k in range(13): t = k / 12; a = math.radians(14 + 72 * t ** 1.15); d = A(s * math.sin(a), -.04, math.cos(a)); feather(o, E + (H - E) * min(1, t * 1.05) + A(0, -.015 + .004 * k, .04), d, A(math.cos(a), 0, -s * math.sin(a)), 1.08 + .42 * math.sin(math.pi * min(1, t * .95)), .185, GREY, GOLD)
    for k in range(10): t = k / 9; a = math.radians(12 + 62 * t); d = A(s * math.sin(a), -.03, math.cos(a)); feather(o, E + (H - E) * t + A(0, .035, .02), d, A(math.cos(a), 0, -s * math.sin(a)), .50, .17, WHITE, WHITE)
    for k in range(10): t = k / 9; a = math.radians(10 + 58 * t); d = A(s * math.sin(a), -.02, math.cos(a)); feather(o, E + (H - E) * t * .96 + A(0, .06, -.01), d, A(math.cos(a), 0, -s * math.sin(a)), .27, .14, WHITE, GREY)
    return i, o


def parts():
    P = {}; g = tone(WHITE, .05, foot=.01); hoof = tone(WHITE, .05, foot=.01, gold=lambda V: V[:, 1] < .105)
    def sk(n, f, lo, hi, tris, cell, col=g): m = M(3); skin(f, lo, hi, cell, tris, col, m, ao=(.05, 4), floor=False, dark=.5); P[n] = m
    sk('body', body, (-.50, .82, -1.12), (.50, 2.0, 1.05), 4200, .026); sk('neck', neck, (-.30, 1.30, -1.32), (.30, 2.52, -.30), 2600, .018); sk('head', head, (-.20, 1.88, -1.72), (.20, 2.58, -.98), 3000, .012); sk('tail', tail, (-.36, .72, .74), (.36, 1.68, 1.78), 1500, .022)
    for s, c in ((-1, 'l'), (1, 'r')):
        for n, (u, l), z in (('f', fore(s), -.58), ('h', hind(s), .64)): sk(f'{n}{c}1', u, (s * .19 - .26, .62, z - .30), (s * .19 + .26, 1.56, z + .30), 900, .022); sk(f'{n}{c}2', l, (s * .19 - .13, 0, z - .24), (s * .19 + .13, .86, z + .26), 1300, .013, hoof)
        P[f'w{c}1'], P[f'w{c}2'] = wing(s)
    return P


def main():
    from olympus.squeeze import order
    P = parts(); names = list(BONES); V, N, C, B, I = [], [], [], [], []; n = 0
    for k, b in enumerate(names): m = P[b]; V += list(m.V); N += list(m.N); C += list(m.C); B += [k] * len(m.V); I += [n + i for i in m.I]; n += len(m.V)
    V, N, C = np.array(V), np.array(N, float), np.clip(np.array(C), 0, 255); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; b64 = lambda a: base64.b64encode(a.tobytes()).decode(); assert n < 65536; J, K = order(np.array(I), n); V, N, C, B, I, n = np.round(V[K] * 2500) / 2500, np.round(N[K] * 21) / 21.17, np.round(C[K] / 5) * 5, np.array(B)[K], J, len(K)
    d = {'format': 'bikefree-rigid-1', 'note': 'tools/olympus/pegasus.py', 'scale': 8000, 'n': n, 'bones': [{'name': k, 'parent': names.index(p) if p else -1, 'at': list(a)} for k, (p, a) in BONES.items()], 'p': b64(np.round(V * 8000).astype('<i2')), 'm': b64(np.round(N * 127).astype(np.int8)), 'c': b64(np.round(C).astype(np.uint8)), 'b': b64(np.array(B, np.uint8)), 'i': b64(np.array(I, '<u2'))}
    o = os.path.join(ROOT, 'models/olympus/pegasus.json'); j = json.dumps(d, separators=(',', ':')); open(o, 'w').write(j); print(n, 'corners', len(I) // 3, 'triangles', len(gzip.compress(j.encode(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
