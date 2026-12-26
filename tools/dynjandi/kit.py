#!/usr/bin/env python3
"""What stands on the Dynjandisheiði and nowhere else on this map: a hot pool by the shore, a sheepfold, a stone refuge, the stone man on the summit, a fox, swans, a hiker's tent, a rowing boat.
Three levels each, in the placed models' format.   python3 tools/dynjandi/kit.py      → models/dynjandi/heath.json      (front −z, y up, metres; helpers: tools/island/kit.py)"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.join(ROOT, 'tools', 'island'), os.path.join(ROOT, 'tools')]
import importlib.util
_s = importlib.util.spec_from_file_location('island_kit', os.path.join(ROOT, 'tools/island/kit.py')); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K)
M, lump, pack, SCALE, mix, turfroof = K.M, K.lump, K.pack, K.SCALE, K.mix, K.turfroof
GREY = ('#5c5a57', '#6c6a66', '#4c4a49', '#7a7771', '#625d57')


def stonewall(m, P, h, wide, far, seed=1, closed=False, calm=0.):
    """a dry-stone wall along points [(x, z)], built stone by stone in courses, a little rough on top"""
    r = np.random.default_rng(seed); P = [np.array(p, float) for p in P] + ([np.array(P[0], float)] if closed else []); n = max(1, round(h / (.24, .5, 1.2)[far])); size = (.50, 1.0, 2.4)[far]; grey = [mix(c, GREY[0], calm) for c in GREY]
    for a, b in zip(P, P[1:]):
        L = float(np.hypot(*(b - a))); d = (b - a) / L; yaw = math.atan2(-d[1], d[0])
        for k in range(n):
            q, y = -r.uniform(0, size * .5), h * k / n
            while q < L:
                s = size * r.uniform(.7, 1.4); c = min(q + s, L + .1); mid = a + d * (max(q, -.1) + c) / 2; w = wide * (1 - .28 * k / n) * r.uniform(.92, 1.1); m.box(float(mid[0]), y - .12 * (k == 0), float(mid[1]), max(.15, c - max(q, -.1) - .02), h / n * r.uniform(.94, 1.1) + .12 * (k == 0), w, mix(grey[int(r.integers(0, 5))], '#7c7c48', .35 * (1 - calm) * (r.random() < .22)), yaw=yaw); q += s


def rett(far):      # a sheepfold: a round of dry stone, a ring in the middle, walls like spokes between them, a gate in the outer wall
    m = M(9); R, r0 = 13., 4.; ring = lambda R_, a, b, n: [(R_ * math.cos(a + (b - a) * i / n), R_ * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]
    stonewall(m, ring(R, -1.47, 4.61, (26, 18, 12)[far]), 1.25, .8, far, 3); stonewall(m, ring(r0, .2, 6.1, (12, 9, 7)[far]), 1.1, .6, far, 4)
    for k in range(7): a = -.75 + 6.283 * (k + .5) / 8; stonewall(m, [(r0 * math.cos(a), r0 * math.sin(a)), (R * math.cos(a), R * math.sin(a))], 1.1, .6, far, 10 + k)
    for x in (-1.3, 1.3): m.box(x, -.1, -R, .22, 1.75, .22, '#6e6458')
    for y in (.35, .75, 1.15): m.box(0, y, -R, 2.6, .10, .06, '#8a7d6c')
    return m


def saeluhus(far):      # the refuge: thick stone walls, a low door, a turf roof, a bench in the lee
    m = M(12); r = np.random.default_rng(5); W, D, H = 5.4, 7.2, 2.15; m.box(0, -1.3, 0, W + .9, 1.38, D + .9, '#55524e')
    for z in (-D / 2, D / 2):
        stonewall(m, [(-W / 2, z), (-.55, z)] if z < 0 else [(-W / 2, z), (W / 2, z)], H, .8, far, 21 + int(z > 0), calm=.6)
        if z < 0: stonewall(m, [(.55, z), (W / 2, z)], H, .8, far, 23, calm=.6); m.box(0, H - .25, z, 1.5, .3, .8, '#5a5046')
        n = (5, 3, 1)[far]
        for k in range(n): t = k / n; w = W * (1 - t) * .96; m.box(0, H + 1.55 * t, z * .985, w, 1.55 / n * 1.05, .55, mix(GREY[k % 5], GREY[0], .6))
    for x in (-W / 2, W / 2): stonewall(m, [(x, -D / 2), (x, D / 2)], H, .8, far, 25 + int(x > 0), calm=.6)
    m.box(0, 0, -D / 2 + .1, 1.05, H - .28, .12, '#7a2a20'); m.box(.34, .95, -D / 2 + .02, .08, .08, .06, '#c9c4b4'); turfroof(m, 0, W + 1.2, -D / 2 - .15, D / 2 + .15, H - .1, H + 1.7, far, seed=8, thick=.34)
    m.box(-W / 2 - .85, .34, -1.2, .42, .09, 2.4, '#8a7a64'); [m.box(-W / 2 - .85, 0, -1.2 + q, .34, .34, .16, GREY[1]) for q in (-.9, .9)]
    return m


def slabs(m, P, far, r, thick=.17):
    """flat field stones laid in rings round a line of [x, y, z, radius]: a figure built like a dry-stone wall"""
    P = np.array(P, float); y, top = P[0, 1], P[-1, 1]; t = thick * (1, 1.7, 3)[far]
    while y < top - .02:
        x, z, R = (float(np.interp(y + t / 2, P[:, 1], P[:, k])) for k in (0, 2, 3)); n = max(3, int(round(6.283 * R / ((.62, .95, 1.6)[far])))); q = r.uniform(0, 6.28); m.lathe(x, y - .02, z, [(R * .80, 0), (R * .80, t + .04)], 8, '#3f3d3b')
        for k in range(n): a = q + 6.283 * k / n; w = 6.283 * R / n * r.uniform(.86, 1.08); d = R * .34 * r.uniform(.85, 1.2); rr = R * r.uniform(.84, .93); m.box(x + rr * math.cos(a), y, z + rr * math.sin(a), w, t * r.uniform(.86, 1.02), d, mix(GREY[int(r.integers(0, 5))], '#85825a', .3 * (r.random() < .2)), yaw=-a + math.pi / 2)
        y += t


def steinkarl(far):      # the stone man: the road builders' great cairn with shoulders, arms and a head, 6 m tall
    m = M(30); r = np.random.default_rng(31)
    slabs(m, [(0, -.3, 0, 1.75), (0, 1.0, 0, 1.38), (0, 2.4, 0, 1.12), (0, 3.4, 0, 1.22), (0, 3.95, 0, 1.18), (0, 4.35, 0, .62)], far, r)
    for sd in (-1, 1): slabs(m, [(sd * 1.62, 1.75, -.05, .30), (sd * 1.52, 2.6, -.05, .34), (sd * 1.32, 3.6, 0, .42), (sd * 1.15, 3.9, 0, .30)], far, r)
    slabs(m, [(0, 4.35, 0, .46), (0, 4.75, 0, .62), (0, 5.3, 0, .60), (0, 5.55, 0, .46)], far, r, .15); slabs(m, [(0, 5.55, 0, .82), (0, 5.72, 0, .80)], far, r, .16); slabs(m, [(0, 5.72, 0, .42), (0, 6.05, 0, .22)], far, r, .15)
    if far < 2:
        for sd in (-1, 1): m.box(sd * .23, 5.10, -.60, .17, .12, .12, '#171514'); m.box(sd * .24, 5.25, -.62, .30, .08, .16, GREY[2])
        m.box(0, 4.92, -.66, .15, .28, .20, '#8d8a82'); m.box(0, 4.74, -.60, .40, .06, .10, '#1c1a19')
    return m


def laug(far):      # a hot pool ringed with stones, steps of flat rock, a towel and boots left on one of them
    m = M(44); r = np.random.default_rng(45); n, s = (22, 16, 10)[far], (10, 7, 5)[far]; X, Z = 4.6, 3.3
    e = [(X * math.cos(6.283 * i / 28) * (1 + .06 * math.sin(3 * 6.283 * i / 28)), Z * math.sin(6.283 * i / 28)) for i in range(28)]
    for i in range(28): a, b = e[i], e[(i + 1) % 28]; m.quad((0, .20, 0), (b[0], .20, b[1]), (a[0], .20, a[1]), (0, .20, 0), '#4f8f94', gloss=.9); m.quad((a[0] * .55, .205, a[1] * .55), (0, .205, 0), (b[0] * .55, .205, b[1] * .55), (a[0] * .55, .205, a[1] * .55), '#3c7f88', gloss=.9)
    for i in range(n): a = 6.283 * i / n; k = r.uniform(.8, 1.25); lump(m, ((X + .45) * math.cos(a), .10, (Z + .45) * math.sin(a)), (.62 * k, .40 * k, .52 * k), 200 + i, s, GREY[int(r.integers(0, 5))], top='#8b8a64' if r.random() < .4 else '#8e8b84', rough=.24, topfrom=.6)
    for x, z, w in ((-1.0, -4.7, 1.5), (.7, -5.0, 1.2), (-.2, -5.9, 1.6)): lump(m, (x, .02, z), (w * .6, .13, w * .45), 240 + int(w * 10), s, '#7d7a74', rough=.12)
    m.box(1.0, .16, -5.0, .62, .10, .40, '#c8503a', yaw=.3); m.box(-1.3, .16, -4.7, .13, .26, .30, '#4a3a2a'); m.box(-1.06, .16, -4.72, .13, .26, .30, '#4a3a2a'); return m


def refur(far):      # an arctic fox in its brown summer coat, sitting, looking back over its shoulder, on a stone
    m = M(50); s = (12, 9, 6)[far]; B, L = '#5f4b3a', '#b9a788'
    lump(m, (.1, .22, .05), (.95, .50, .70), 300, s, '#5c5a57', top='#696650', rough=.42, topfrom=.6); lump(m, (.8, .10, .25), (.45, .26, .4), 299, s, '#55534f', rough=.35); y = .70
    lump(m, (0, y + .26, .10), (.19, .30, .24), 301, s, B, rough=.05); lump(m, (0, y + .22, -.08), (.13, .26, .11), 302, s, L, rough=.04); lump(m, (.02, y + .66, -.10), (.15, .135, .16), 303, s, B, rough=.03); m.lathe(.05, y + .63, -.21, [(.085, 0), (.06, .10), (.025, .17), (.002, .18)], s, B, axis=(.25, -.15, -1)); m.ball(.098, y + .605, -.385, .024, '#171412', 6)
    for sd in (-1, 1): m.lathe(sd * .095, y + .75, -.07, [(.062, 0), (.045, .07), (.002, .15)], 6, B, axis=(sd * .15, 1, .05)); m.rod((sd * .075, y + .24, -.13), (sd * .08, y, -.17), .038, .03, 6, '#4a3a2d'); m.ball(sd * .058 + .03, y + .69, -.225, .017, '#0e0c0b', 5)
    P = [(.10, y + .06, .28), (.30, y + .03, .30), (.44, y + .05, .10), (.40, y + .07, -.12)]
    for a, b, q0, q1 in zip(P, P[1:], (.07, .11, .10), (.11, .10, .04)): m.rod(a, b, q0, q1, 8, B)
    return m


def svanur(far, col='#eeece4'):      # a whooper swan afloat, y 0 the water, front −z
    m = M(52); s = (12, 9, 6)[far]; lump(m, (0, .13, .10), (.27, .25, .60), 310, s, col, rough=.02); lump(m, (0, .27, .42), (.17, .12, .34), 311, s, '#e4e1d6', rough=.03); m.lathe(0, .24, .62, [(.12, 0), (.07, .16), (.01, .28)], s, col, axis=(0, .35, 1))
    P = [(0, .24, -.36), (0, .40, -.50), (0, .60, -.54), (0, .80, -.50), (0, .93, -.50), (0, .97, -.56)]
    for a, b, q0, q1 in zip(P, P[1:], (.105, .062, .046, .040, .040), (.062, .046, .040, .040, .046)): m.rod(a, b, q0, q1, 7 if far < 2 else 5, col); m.ball(*b, q1, col, 6)
    m.ball(0, .965, -.58, .062, col, 8, sy=.85); m.lathe(0, .96, -.61, [(.040, 0), (.028, .08), (.008, .15)], 6, '#e0b02c', axis=(0, -.25, -1)); m.ball(0, .925, -.755, .016, '#1b1a19', 5); return m


def tjald(far, col='#d2702c'):      # a small tunnel tent, its fly guyed down, a rucksack before it
    m = M(56); n, k = (10, 6, 4)[far], 6
    ring = lambda z, w, h: [(w * math.cos(math.pi * i / n), h * math.sin(math.pi * i / n), z) for i in range(n + 1)]; Z = [(-1.5, .82, .72), (-1.35, .95, .98), (-.2, 1.0, 1.08), (1.1, .85, .88), (1.75, .30, .22)]; R = [ring(*q) for q in Z]
    for j, (A, B) in enumerate(zip(R, R[1:])):
        for i in range(n): m.quad(A[i], B[i], B[i + 1], A[i + 1], mix(col, '#ffffff' if (i + j) % 2 else '#3a1a08', .07), both=True)
    m.quad((-.5, 0, -1.47), (-.32, .72, -1.44), (.32, .72, -1.44), (.5, 0, -1.47), '#4a2a18', both=True); m.box(1.2, 0, -1.5, .36, .58, .26, '#2f5a7a', yaw=.4); m.box(1.2, .50, -1.5, .40, .12, .30, '#c9a63a', yaw=.4); return m


def batur(far):      # a rowing boat drawn up on the shore
    m = M(58); n = (12, 8, 5)[far]; st = [(-2.2, .06, .62), (-1.7, .52, .55), (-.6, .84, .48), (.6, .84, .48), (1.6, .62, .52), (2.0, .50, .55)]; sec = lambda z, w, h: [(-w, h, z), (-w * .78, h * .42, z), (0, 0, z), (w * .78, h * .42, z), (w, h, z)]
    S = [sec(*q) for q in st]
    for A, B in zip(S, S[1:]):
        for i, c in enumerate(('#2f6a86', '#e6e2d6', '#e6e2d6', '#2f6a86')): m.quad(A[i], A[i + 1], B[i + 1], B[i], c, both=True)
    for i in range(4): m.quad(S[-1][i], S[-1][i + 1], S[-1][2], S[-1][2], '#d9d4c6', both=True)
    for z in (-.8, .5): m.box(0, .34, z, 1.5, .06, .26, '#a08a68')
    for sd in (-1, 1): m.rod((sd * .55, .44, -1.6), (sd * .35, .46, 1.7), .025, .03, 5, '#b59a72')
    return m


def bjarg(seed, size, extra=()):      # a block the ice broke out of the wall and let go: flat faces, sharp edges, half in the ground, pieces of it round its foot
    def one(m, at, size, sd, n, col):
        from scipy.spatial import ConvexHull
        r = np.random.default_rng(sd); P = r.normal(size=(n, 3)); P /= np.linalg.norm(P, axis=1)[:, None]; P = np.sign(P) * np.abs(P) ** .62; P *= np.array(size) * r.uniform(.80, 1.0, (n, 1)); H = ConvexHull(P); c0 = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], float)
        for s, e in zip(H.simplices, H.equations):
            q = P[s]; N = np.cross(q[1] - q[0], q[2] - q[0]); q = q if N @ e[:3] > 0 else q[::-1]; k = .80 + .30 * max(0, e[1]) + .10 * r.random(); m.add(q + np.array(at, float), np.tile(e[:3], (3, 1)), np.tile(np.clip(c0 * k, 0, 255), (3, 1)), [0, 1, 2])
    def f(far):
        m = M(seed); one(m, (0, size[1] * .55, 0), size, seed, (20, 14, 9)[far], '#5d5852')
        for i, (x, z, k) in enumerate(extra): one(m, (x, size[1] * k * .4, z), tuple(v * k for v in size), seed + 7 + i, (12, 9, 6)[far], '#66605a')
        return m
    return f


def slip(far, seed, half, tall):      # a step of basalt in the hillside: thin columns broken off at many heights, grass over the edge that runs back into the slope, what has fallen at its foot
    r = np.random.default_rng(seed); a, b, c = r.uniform(0, 6.28, 3); return K.basalt(far, half, lambda x: .016 * x * x + 1.1 * math.sin(x * .31 + a), lambda x: tall * (1 - .58 * (abs(x) / half) ** 2.2) + .5 * math.sin(x * .55 + b), lambda x: 0., seed, step=.92, rows=3, turf=9)


def raesi(far):      # where a brook goes under the road: a steel pipe in a low head of dry stone, two short wings   (front −z, towards the water)
    m = M(61); n = (16, 10, 7)[far]; R = .62; Y = -.25; ring = lambda k, z: [(k * math.cos(6.283 * i / n), Y + k * math.sin(6.283 * i / n), z) for i in range(n + 1)]
    stonewall(m, [(-2.5, 0), (2.5, 0)], .62, .55, far, 62, calm=.4); A, B, C = ring(R, -.55), ring(R + .07, -.55), ring(R + .07, .1)
    for sd in (-1, 1): stonewall(m, [(sd * 2.5, 0), (sd * 3.3, -1.3)], .5, .5, far, 63 + sd, calm=.4); m.box(sd * 1.6, -1.1, 0, 1.8, 1.15, .5, GREY[0])
    for i in range(n): m.quad(A[i], A[i + 1], B[i + 1], B[i], '#aeb2b2'); m.quad(B[i], B[i + 1], C[i + 1], C[i], '#8d9292'); m.quad(A[i], A[i + 1], (0, Y, -.45), (0, Y, -.45), '#0c0d0e', both=True)
    return m


def hella(far):      # a flat stone laid in the ground, one of a path
    m = M(64); lump(m, (0, .0, 0), (.62, .10, .46), 700, (12, 8, 6)[far], '#77736b', top='#8d897f', rough=.10, topfrom=.5); return m


KIT = {'dy_studlara_rock': lambda f: slip(f, 71, 15., 7.2), 'dy_studlarb_rock': lambda f: slip(f, 83, 11., 5.4), 'dy_raesi': raesi, 'dy_hella': hella, 'dy_rockfallsa': bjarg(401, (3.0, 2.3, 2.4)), 'dy_rockfallsb': bjarg(417, (2.2, 3.1, 2.0)), 'dy_rockfallsc': bjarg(433, (3.8, 1.7, 2.7)), 'dy_rett_steingard': rett, 'dy_saeluhus': saeluhus, 'dy_steinkarl_rock': steinkarl, 'dy_laug': laug, 'dy_refur': refur, 'dy_svanur': svanur, 'dy_tjald': tjald, 'dy_tjaldb': lambda f: tjald(f, '#5b8a4a'), 'dy_batur': batur}
if __name__ == '__main__':
    A = {k + tail: pack(f(l)) for k, f in KIT.items() for l, tail in enumerate(('', '-lod1', '-lod2'))}
    p = os.path.join(ROOT, 'models', 'dynjandi', 'heath.json'); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/nextregions/denali.json')))['format'], 'positionScale': SCALE, 'note': 'Dynjandisheiði: hot pool, sheepfold, refuge, stone man, fox, swans, tent, boat — tools/dynjandi/kit.py', 'assets': A}, open(p, 'w'), separators=(',', ':'), ensure_ascii=False); print(os.path.getsize(p) // 1024, 'KB', {k: len(f(0).V) and sum(len(np.atleast_1d(i)) for i in [np.concatenate([np.ravel(q) for q in f(0).I])]) // 3 for k, f in KIT.items()})
