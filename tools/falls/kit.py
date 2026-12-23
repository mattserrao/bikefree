#!/usr/bin/env python3
"""Falls Creek's own models, in numpy: a cattlemen's hut, mossy fallen giants, granite tors with lichen, a lyrebird, a wombat, a cockatoo in flight, a split-rail yard, a creek pool.
Three levels each, in the placed models' format (models/southern/falls.json).
  python3 tools/falls/kit.py      → models/falls/bush.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
b64 = lambda a: base64.b64encode(a.tobytes()).decode(); SCALE = 50
mix = lambda a, b, k: rgb(a) * (1 - k) + rgb(b) * k
hexed = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
GREY, GREYD, IRON, RUST, STONE, MOSS, MOSSL, BARK, PALE, GRAN, LICH = '#9b9488', '#6f695f', '#a7adac', '#8d6a55', '#8b867b', '#4d6a2c', '#7a9440', '#6b5a49', '#c9bfae', '#7b776e', '#979c78'


def noise(p, seed):      # smooth and cheap: a few sines in three directions
    r = np.random.default_rng(seed); o = 0
    for k in range(7): d = r.normal(size=3); d /= np.linalg.norm(d); o = o + np.sin(p @ d * (1.1 + k * .75) + r.uniform(0, 6)) / (1 + k * .55)
    return o / 2.6


def lump(m, at, size, seed, seg, base, top=None, rough=.16, flat=0, topfrom=.45):
    """A boulder or a clod: a ball pushed in and out, what faces up in another colour."""
    n, k = max(4, seg // 2), seg; V, I = [], []
    for j in range(n + 1):
        t = math.pi * j / n
        for i in range(k): a = 2 * math.pi * i / k; V.append((math.sin(t) * math.cos(a), -math.cos(t), math.sin(t) * math.sin(a)))
    V = np.array(V); q = 1 + rough * noise(V * 1.6, seed); P = np.sign(V) * np.abs(V) ** .86 * q[:, None]; P = P * size
    for j in range(n):
        for i in range(k): a, b, c, d = j * k + i, j * k + (i + 1) % k, (j + 1) * k + i, (j + 1) * k + (i + 1) % k; I += [(a, c, b), (b, c, d)]
    N = np.zeros_like(P)
    for a, b, c in I: f = np.cross(P[b] - P[a], P[c] - P[a]); N[[a, b, c]] += f
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    C = np.tile(rgb(base), (len(P), 1)) * (.86 + .16 * noise(V * 3.1, seed + 5))[:, None] * (.66 + .34 * np.clip((V[:, 1:2] + 1) / 1.1, 0, 1))
    if top is not None: w = np.clip((N[:, 1] - topfrom) * 3 + .8 * noise(V * 2.7, seed + 9), 0, 1)[:, None]; C = C * (1 - w) + rgb(top) * w
    m.add(P + np.array(at, float), N, C, [x for t in I for x in t])


def cards(m, pts, half, col, normal=(0, 1, 0)):      # a strip along pts, half wide
    pts = np.array(pts, float); n = np.array(normal, float); V, N, C, I = [], [], [], []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; s = np.cross(d, n); s /= np.linalg.norm(s) + 1e-9; h = half[i] if hasattr(half, '__len__') else half; c = col[i] if isinstance(col, list) else col
        V += [p - s * h, p + s * h]; N += [n, n]; C += [rgb(c)] * 2
        if i: k = 2 * i; I += [k - 2, k - 1, k, k - 1, k + 1, k]
    m.add(V, N, np.array(C), I); m.add(V, -np.array(N), np.array(C), I[::-1])


def hut(far):      # front −z: slabs gone silver, an iron roof rusting at the foot, a stone chimney, a verandah on poles
    m = M(3); W, D, H, R = 7.4, 5.0, 2.35, 1.75
    if far < 2:
        for sd in (-1, 1):
            n = 30 if not far else 12
            for k in range(n): w = W / n; m.box(-W / 2 + (k + .5) * w, -.5, sd * D / 2, w * .94, H + .5 + .02 * (k % 3), .10 + .03 * (k * 7 % 3), hexed(mix(GREY, GREYD, (k * 37 % 10) / 12)))
            n = 20 if not far else 8
            for k in range(n): w = D / n; z = -D / 2 + (k + .5) * w; m.box(sd * W / 2, -.5, z, .11, H + .5 + (1 - abs(z) / (D / 2)) * R * .96, w * .94, hexed(mix(GREY, GREYD, (k * 53 % 10) / 12)))
    else: m.box(0, -.5, 0, W, H + .5, D, GREY); [m.quad((x, H, -D / 2), (x, H, D / 2), (x, H + R, .02), (x, H + R, -.02), GREY, both=True) for x in (-W / 2, W / 2)]
    ex, ov = .45, .5; rows = 26 if not far else 10 if far == 1 else 1
    for sd in (-1, 1):
        for k in range(rows):
            w = (W + 2 * ex) / rows; x0 = -W / 2 - ex + k * w; e = (D / 2 + ov); y0 = H - ov * R / (D / 2)
            for x, dx, up in ((x0, w * .5, 0), (x0 + w * .5, w * .5, .035)):
                c0, c1 = hexed(mix(IRON, RUST, .35 + .45 * ((k * 29 % 7) / 7))), hexed(mix(IRON, RUST, .08)); a = (x, y0 + up, sd * e); b = (x + dx, y0 + .035 - up, sd * e); c = (x + dx, H + R + .06 + .035 - up, 0); d = (x, H + R + .06 + up, 0); n = np.array([0, D / 2, sd * R]); n = n / np.linalg.norm(n); q = [a, b, c, d]; i = [0, 1, 2, 0, 2, 3]; i = i if sd < 0 else i[::-1]
                m.add(q, [n] * 4, np.array([rgb(c0), rgb(c0), rgb(c1), rgb(c1)]), [0, 2, 1, 0, 3, 2] if sd < 0 else [0, 1, 2, 0, 2, 3]); m.add(q, [-n] * 4, np.tile(rgb(GREYD) * .6, (4, 1)), [0, 1, 2, 0, 2, 3] if sd < 0 else [0, 2, 1, 0, 3, 2])
                if rows == 1: break
    m.box(0, -2.4, 0, W + .16, 2.35, D + .16, STONE); m.box(0, -2.4, -D / 2 - 1.05, W + .3, 2.0, 2.0, STONE)      # stone footings, for a slope
    # the verandah: a lower roof on four poles, a bench, firewood
    y0, y1 = H - .28, 1.98; z0, z1 = -D / 2 - .1, -D / 2 - 2.0
    m.quad((-W / 2 - .3, y1, z1), (-W / 2 - .3, y0, z0), (W / 2 + .3, y0, z0), (W / 2 + .3, y1, z1), hexed(mix(IRON, RUST, .3)), both=True)
    for x in (-3.4, -1.2, 1.2, 3.4): m.rod((x, -.5, z1 + .15), (x, y1, z1 + .15), .08, .065, 7 if not far else 4, GREYD)
    m.box(-.9, 0, -D / 2 - .06, .95, 1.95, .06, '#5a4a3a'); m.box(2.0, .95, -D / 2 - .07, .95, .75, .05, '#22282a', gloss=.5); m.box(2.0, .88, -D / 2 - .10, 1.12, .08, .10, PALE); m.box(2.0, 1.70, -D / 2 - .10, 1.12, .08, .10, PALE)
    m.box(0, -.4, (z0 + z1) / 2, W + .3, .46, 2.0, '#8b7f6c')
    if far < 2:
        m.box(-2.6, .06, -D / 2 - .35, 1.5, .42, .34, GREYD)
        for k in range(14 if not far else 6): m.rod((3.0 + .0 * k, .16 + .16 * (k // 5), -D / 2 - .2 - .17 * (k % 5)), (3.55, .16 + .16 * (k // 5), -D / 2 - .2 - .17 * (k % 5)), .08, .08, 6, hexed(mix(PALE, BARK, (k % 4) / 5)))
    # the chimney: stones, wide at the foot
    for k in range(9 if not far else 4):
        n = 9 if not far else 4; y = -.5 + k * 5.0 / n; w = 1.9 - .95 * min(1, max(0, (y - 1.3) / 1.1)); m.box(W / 2 + .55, y, .2, .95 - .02 * (k % 2), 5.0 / n * .97, w - .05 * (k % 3), hexed(mix(STONE, GREYD, (k * 41 % 7) / 14)))
    return m


def log(far, L=15, r=.62, seed=4):      # an old giant down on the forest floor: moss along its back, a torn root plate at one end
    m = M(seed); seg = (16, 9, 6)[far]; n = (12, 7, 3)[far]; V, N, C, I = [], [], [], []
    for j in range(n + 1):
        x = -L / 2 + L * j / n; k = r * (1 - .32 * j / n)
        for i in range(seg):
            a = 2 * math.pi * i / seg; q = np.array([x, math.sin(a), math.cos(a)]); b = k * (1 + .07 * math.sin(a * 5 + 1) + .05 * math.sin(x * 1.7 + a * 2)); V.append((x, r * .72 + math.sin(a) * b, math.cos(a) * b)); N.append((0, math.sin(a), math.cos(a)))
            w = np.clip((math.sin(a) - .05) * 1.8 + .7 * math.sin(x * .9 + a) * .6, 0, 1); C.append(mix(BARK, PALE, .25 + .2 * math.sin(a * 7 + x)) * (.55 + .25 * (math.sin(a) + 1)) * (1 - w) + mix(MOSS, MOSSL, .5 + .5 * math.sin(x * 2.3 + a * 3)) * w)
    for j in range(n):
        for i in range(seg): a, b, c, d = j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg; I += [a, c, b, b, c, d]
    m.add(V, N, np.array(C), I)
    lump(m, (-L / 2 - .1, r * .9, 0), (.45, 1.55, 1.7), seed + 2, (14, 9, 6)[far], '#5a4534', MOSS, .30, topfrom=.6); m.ball(L / 2, r * .72, 0, r * .66, '#a8906c', seg, sy=1)
    if far < 2:
        for k in range(9): a = k * .698; m.rod((-L / 2 - .2, r * .9 + math.sin(a) * 1.1, math.cos(a) * 1.2), (-L / 2 - .7 - .3 * (k % 3), r * .9 + math.sin(a) * 2.0, math.cos(a) * 2.2), .11, .03, 5, '#5a4534')
    return m


def tor(far, seed=7):      # granite of the high plains: three or four rounded blocks, lichen on their backs
    m = M(seed); s = (18, 11, 7)[far]
    for k, (at, size) in enumerate((((0, .9, 0), (2.3, 1.5, 1.7)), ((-2.4, .5, .6), (1.5, 1.0, 1.2)), ((.5, 2.35, .1), (1.45, .8, 1.15)), ((2.3, .35, -.9), (1.1, .8, .9)))): lump(m, at, size, seed + k * 3, s, GRAN, LICH, .20, topfrom=.45)
    return m


def mossrock(far, seed=21):      # a wet boulder of the gully
    m = M(seed); s = (18, 11, 7)[far]; lump(m, (0, .55, 0), (1.7, 1.15, 1.3), seed, s, '#6b6a62', MOSS, .16, topfrom=.25); lump(m, (1.7, .2, .5), (.9, .65, .8), seed + 3, s, '#6b6a62', MOSSL, .16, topfrom=.3); return m


def lyrebird(far):      # front −z: a brown bird on strong legs, his tail thrown forward over his head like a silver veil
    m = M(9); s = (14, 9, 6)[far]; lump(m, (0, .46, .05), (.13, .15, .26), 3, s, '#6a5545', None, .04); m.rod((0, .52, -.14), (0, .74, -.26), .065, .045, s // 2 + 2, '#73604e'); m.ball(0, .78, -.28, .062, '#6a5545', s // 2 + 2); m.rod((0, .78, -.33), (0, .765, -.43), .018, .004, 5, '#2b2622')
    for x in (-.055, .055): m.rod((x, 0, .0), (x, .36, .04), .014, .02, 5, '#3a332c'); m.rod((x, .015, -.09), (x, .015, .03), .010, .012, 4, '#3a332c')
    n = (15, 9, 5)[far]
    for k in range(n):
        a = (k / (n - 1) - .5) * 2.3; L = 1.0 + .10 * math.cos(a); P = [(math.sin(a) * L * .72 * t ** 1.1, .50 + math.sin(min(2.6, t * 2.5)) * .62 * (1 - .22 * abs(a)), .24 - 1.02 * t ** 1.9 + .10 * t) for t in np.linspace(0, 1, 7 if not far else 4)]
        cards(m, P, [.012 + .038 * math.sin(math.pi * min(1, .1 + .9 * i / (len(P) - 1))) for i in range(len(P))], ['#8a7f74'] * (len(P) // 2) + ['#e2ddd2'] * (len(P) - len(P) // 2), (0, .8, -.6))
    for sd in (-1, 1):      # the two great curved feathers, barred
        P = [(sd * (.05 + .62 * math.sin(t * 1.9)), .50 + .80 * math.sin(min(2.4, t * 2.2)), .24 - .55 * t ** 1.8) for t in np.linspace(0, 1, 10 if not far else 5)]; cards(m, P, .042, [('#b5774a', '#ece6da')[i % 2] for i in range(len(P))], (0, .7, -.7))
    return m


def wombat(far):
    m = M(12); s = (18, 11, 7)[far]; F, D = '#7a6654', '#54463a'; lump(m, (0, .37, .06), (.25, .25, .46), 2, s, F, '#8d7864', .03, topfrom=.5); lump(m, (0, .39, -.46), (.175, .17, .21), 5, s, F, '#8d7864', .03, topfrom=.5); m.ball(0, .35, -.655, .07, D, 8, sy=.8)
    for x in (-.11, .11): m.ball(x, .565, -.42, .05, D, 7); m.ball(x * .82, .43, -.625, .02, '#17120e', 6, gloss=.6)
    for x in (-.15, .15):
        for z in (-.25, .33): m.rod((x, 0, z), (x, .24, z), .085, .10, s // 2 + 1, D)
    return m


def flying(far):      # a sulphur-crested cockatoo, wings up; front −z
    m = M(5); s = (10, 7, 5)[far]; W, Y = '#f7f6f0', '#f2c81e'; lump(m, (0, 0, .02), (.085, .08, .21), 3, s, W, None, .02); m.ball(0, .03, -.23, .075, W, s); m.rod((0, .02, -.30), (0, -.03, -.35), .03, .006, 5, '#2b2b2b'); cards(m, [(0, .08, -.24), (0, .20, -.20), (0, .25, -.12)], [.03, .025, .005], Y, (1, 0, 0)); cards(m, [(0, 0, .18), (0, -.01, .42)], [.05, .12], W)
    for sd in (-1, 1): cards(m, [(sd * .05, .04, -.02), (sd * .30, .22, -.05), (sd * .62, .27, .02)], [.13, .15, .05], [W, W, '#f1eccd'], (0, 1, 0))
    return m


def pool(far):      # where a creek comes down to the road: a dark pool, stones round it, ferns' green at the edge
    m = M(31); n = (22, 14, 8)[far]; V = [(0, .06, 0)] + [((2.6 + .5 * math.sin(3 * a)) * math.cos(a), .06, (1.5 + .3 * math.sin(2 * a + 1)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; m.add(V, [(0, 1, 0)] * len(V), np.array([rgb('#26342f')] + [rgb('#3b4b42')] * n), [x for i in range(n) for x in (0, 1 + (i + 1) % n, 1 + i)], gloss=.9)
    for k in range((15, 10, 6)[far]): a = k * 2 * math.pi / (15, 10, 6)[far]; lump(m, (2.9 * math.cos(a), .12, 1.75 * math.sin(a)), (.5 + .2 * (k % 3) / 2, .34 + .14 * (k % 2), .42), 40 + k, (10, 7, 5)[far], '#6b6a62', MOSS if k % 3 else None, .16, topfrom=.3)
    return m


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); return {'position': b64(np.round(V[I] * SCALE).astype('<i2')), 'normal': b64(np.round(N[I] * 127).astype('i1')), 'color': b64(np.clip(C[I], 0, 255).astype('u1')), 'triangles': len(I) // 3}


KIT = {'fc_hut': hut, 'fc_log': log, 'fc_tor': tor, 'fc_mossrock': mossrock, 'fc_lyrebird': lyrebird, 'fc_wombat': wombat, 'fc_pool': pool}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'falls', 'bush.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Falls Creek: the high country’s own things — tools/falls/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB', {k: v['triangles'] for k, v in A.items()})
