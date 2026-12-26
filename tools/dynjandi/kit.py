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


def stonewall(m, P, h, wide, far, seed=1, closed=False):
    """a dry-stone wall along points [(x, z)], built stone by stone in courses, a little rough on top"""
    r = np.random.default_rng(seed); P = [np.array(p, float) for p in P] + ([np.array(P[0], float)] if closed else []); n = (4, 2, 1)[far]; size = (.62, 1.1, 2.4)[far]
    for a, b in zip(P, P[1:]):
        L = float(np.hypot(*(b - a))); d = (b - a) / L; yaw = math.atan2(-d[1], d[0])
        for k in range(n):
            q, y = -r.uniform(0, size * .5), h * k / n
            while q < L:
                s = size * r.uniform(.7, 1.4); c = min(q + s, L + .1); mid = a + d * (max(q, -.1) + c) / 2; w = wide * (1 - .28 * k / n) * r.uniform(.92, 1.1); m.box(float(mid[0]), y - .12 * (k == 0), float(mid[1]), max(.15, c - max(q, -.1) - .02), h / n * r.uniform(.94, 1.1) + .12 * (k == 0), w, mix(GREY[int(r.integers(0, 5))], '#7c7c48', .35 * (r.random() < .22)), yaw=yaw); q += s


def rett(far):      # a sheepfold: a round of dry stone, a ring in the middle, walls like spokes between them, a gate in the outer wall
    m = M(9); R, r0 = 13., 4.; ring = lambda R_, a, b, n: [(R_ * math.cos(a + (b - a) * i / n), R_ * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]
    stonewall(m, ring(R, -1.47, 4.61, (26, 18, 12)[far]), 1.25, .8, far, 3); stonewall(m, ring(r0, .2, 6.1, (12, 9, 7)[far]), 1.1, .6, far, 4)
    for k in range(7): a = -.75 + 6.283 * (k + .5) / 8; stonewall(m, [(r0 * math.cos(a), r0 * math.sin(a)), (R * math.cos(a), R * math.sin(a))], 1.1, .6, far, 10 + k)
    for x in (-1.3, 1.3): m.box(x, -.1, -R, .22, 1.75, .22, '#6e6458')
    for y in (.35, .75, 1.15): m.box(0, y, -R, 2.6, .10, .06, '#8a7d6c')
    return m


def saeluhus(far):      # the refuge: thick stone walls, a low door, a turf roof, a bench in the lee
    m = M(12); r = np.random.default_rng(5); W, D, H = 5.4, 7.2, 2.15
    for z in (-D / 2, D / 2):
        stonewall(m, [(-W / 2, z), (-.55, z)] if z < 0 else [(-W / 2, z), (W / 2, z)], H, .8, far, 21 + int(z > 0))
        if z < 0: stonewall(m, [(.55, z), (W / 2, z)], H, .8, far, 23); m.box(0, H - .25, z, 1.5, .3, .8, '#5a5046')
        n = (5, 3, 1)[far]
        for k in range(n): t = k / n; w = W * (1 - t) * .96; m.box(0, H + 1.55 * t, z * .985, w, 1.55 / n * 1.05, .55, GREY[k % 5])
    for x in (-W / 2, W / 2): stonewall(m, [(x, -D / 2), (x, D / 2)], H, .8, far, 25 + int(x > 0))
    m.box(0, 0, -D / 2 + .1, 1.05, H - .28, .12, '#7a2a20'); m.box(.34, .95, -D / 2 + .02, .08, .08, .06, '#c9c4b4'); turfroof(m, 0, W + 1.2, -D / 2 - .15, D / 2 + .15, H - .1, H + 1.7, far, seed=8, thick=.34)
    m.box(-W / 2 - .85, .34, -1.2, .42, .09, 2.4, '#8a7a64'); [m.box(-W / 2 - .85, 0, -1.2 + q, .34, .34, .16, GREY[1]) for q in (-.9, .9)]
    return m


def steinkarl(far):      # the stone man: the road builders' great cairn with arms and a head, 6 m tall
    m = M(30); r = np.random.default_rng(31); s = (11, 8, 5)[far]; y = -.3
    for k, (w, h) in enumerate(((2.0, .8), (1.8, .75), (1.62, .72), (1.45, .7), (1.32, .66), (1.25, .62))):
        for q in range((7, 6, 4)[far]): a = 6.283 * q / (7, 6, 4)[far] + k * .5; lump(m, (w * .62 * math.cos(a), y + h * .5, w * .55 * math.sin(a)), (w * .46, h * .60, w * .42), 60 + k * 9 + q, s, GREY[int(r.integers(0, 5))], top='#8b8874', rough=.22, topfrom=.7)
        lump(m, (0, y + h * .5, 0), (w * .7, h * .56, w * .62), 40 + k, s, GREY[2], rough=.15); y += h * .95
    for sd in (-1, 1):
        for q in range(3): lump(m, (sd * (1.15 + .52 * q), y - .55 - .42 * q, -.05), (.44, .33, .40), 120 + q + 5 * (sd > 0), s, GREY[(q + 1) % 5], rough=.2)
    lump(m, (0, y + .02, 0), (.52, .2, .48), 140, s, GREY[1], rough=.15); lump(m, (0, y + .62, 0), (.66, .62, .60), 141, s + 3, '#76736d', top='#8b8874', rough=.12); lump(m, (0, y + 1.22, .02), (.74, .16, .70), 142, s, GREY[2], rough=.12)
    if far < 2:
        for sd in (-1, 1): lump(m, (sd * .24, y + .74, -.55), (.11, .09, .08), 150 + sd, 6, '#1d1b1a'); lump(m, (sd * .25, y + .90, -.55), (.17, .05, .08), 153 + sd, 6, GREY[2])
        lump(m, (0, y + .57, -.62), (.10, .16, .12), 156, 7, '#8d8a82'); m.box(0, y + .30, -.585, .42, .06, .06, '#24211f')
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
    lump(m, (0, .28, .05), (1.0, .55, .8), 300, s, '#5c5a57', top='#7c7a50', rough=.25, topfrom=.6); y = .78
    lump(m, (0, y + .26, .10), (.19, .30, .24), 301, s, B, rough=.05); lump(m, (0, y + .22, -.08), (.13, .26, .11), 302, s, L, rough=.04); lump(m, (.02, y + .66, -.10), (.15, .135, .16), 303, s, B, rough=.03); m.lathe(.05, y + .63, -.21, [(.085, 0), (.06, .10), (.025, .17), (.002, .18)], s, B, axis=(.25, -.15, -1)); m.ball(.098, y + .605, -.385, .024, '#171412', 6)
    for sd in (-1, 1): m.lathe(sd * .095, y + .75, -.07, [(.062, 0), (.045, .07), (.002, .15)], 6, B, axis=(sd * .15, 1, .05)); m.rod((sd * .075, y + .24, -.13), (sd * .08, y, -.17), .038, .03, 6, '#4a3a2d'); m.ball(sd * .058 + .03, y + .69, -.225, .017, '#0e0c0b', 5)
    P = [(.10, y + .06, .28), (.30, y + .03, .30), (.44, y + .05, .10), (.40, y + .07, -.12)]
    for a, b, q0, q1 in zip(P, P[1:], (.07, .11, .10), (.11, .10, .04)): m.rod(a, b, q0, q1, 8, B)
    return m


def svanur(far, col='#eeece4'):      # a whooper swan afloat, y 0 the water, front −z, half as large again as life
    m = M(52); s = (12, 9, 6)[far]; lump(m, (0, .16, .12), (.34, .30, .72), 310, s, col, rough=.03); lump(m, (0, .30, .55), (.20, .16, .42), 311, s, '#e2dfd4', rough=.04)
    P = [(0, .28, -.42), (0, .55, -.60), (0, .88, -.62), (0, 1.16, -.60), (0, 1.27, -.68)]
    for a, b, q0, q1 in zip(P, P[1:], (.13, .085, .072, .07), (.085, .072, .07, .08)): m.rod(a, b, q0, q1, 7 if far < 2 else 5, col)
    m.lathe(0, 1.27, -.66, [(.085, 0), (.095, .07), (.05, .18), (.045, .20)], 7, col, axis=(0, -.12, -1)); m.lathe(0, 1.245, -.85, [(.05, 0), (.035, .12), (.008, .17)], 6, '#e0b02c', axis=(0, -.2, -1)); m.ball(0, 1.215, -1.01, .026, '#1b1a19', 5); return m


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


KIT = {'dy_rett_steingard': rett, 'dy_saeluhus': saeluhus, 'dy_steinkarl_rock': steinkarl, 'dy_laug': laug, 'dy_refur': refur, 'dy_svanur': svanur, 'dy_tjald': tjald, 'dy_tjaldb': lambda f: tjald(f, '#5b8a4a'), 'dy_batur': batur}
if __name__ == '__main__':
    A = {k + tail: pack(f(l)) for k, f in KIT.items() for l, tail in enumerate(('', '-lod1', '-lod2'))}
    p = os.path.join(ROOT, 'models', 'dynjandi', 'heath.json'); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/nextregions/denali.json')))['format'], 'positionScale': SCALE, 'note': 'Dynjandisheiði: hot pool, sheepfold, refuge, stone man, fox, swans, tent, boat — tools/dynjandi/kit.py', 'assets': A}, open(p, 'w'), separators=(',', ':'), ensure_ascii=False); print(os.path.getsize(p) // 1024, 'KB', {k: len(f(0).V) and sum(len(np.atleast_1d(i)) for i in [np.concatenate([np.ravel(q) for q in f(0).I])]) // 3 for k, f in KIT.items()})
