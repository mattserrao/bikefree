#!/usr/bin/env python3
"""[furka treatment, 26 Dec 2026] The small things of the Furka road as one street kit (scene "roadKit"): the stones that say how far the ice once came, blocks of fallen ice, the grotto's mouth, a yellow mail coach, a hikers' signpost, parasols, ice-worn boulders; the rest from the Stelvio's kit. Fronts face −z. Two levels each.
  python3 tools/furka/street_kit.py [-v]      → models/furka/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import lump, hue
from pittsburgh_kit import M, two, rgb
from stelvio import street_kit as SV
KIT, REACH, FOOT = {}, {}, {}
for n in ('sv_trog', 'sv_kuebel', 'sv_brunnen', 'sv_laterne', 'sv_zaun', 'sv_steg', 'sv_wasserrad', 'sv_tisch', 'sv_liege', 'sv_wimpel', 'sv_fernrohr', 'sv_fels0', 'sv_fels1', 'sv_fels2', 'sv_bachfels0', 'sv_bachfels1', 'sv_bachfels2'): KIT[n], REACH[n], FOOT[n] = SV.KIT[n], SV.REACH[n], SV.FOOT[n]
GRAN, GRAND, GRANL, ICE, ICEL, ICED, WOOD, WOODL, YEL, IRON = '#8f8b82', '#6a665f', '#b4afa4', '#8fc6dc', '#dff0f6', '#2f86ad', '#7a5636', '#a37a4e', '#f2c21e', '#24282b'


def thing(name, reach=150, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def words(m, text, x, y, z, high, col, wide=None, glow=0):
    from glockner.kit import glyphs
    P = glyphs(text, high); w = P[..., 0].max() - P[..., 0].min(); P = P * (min(1, wide / w) if wide else 1)
    for t in P: q = [(x - c[0], y + c[1], z) for c in t]; a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.add(q if a[2] < 0 else q[::-1], [(0, 0, -1)] * 3, rgb(col), [0, 1, 2], glow)


def eisstand(year):
    def f(far):      # a rough upright of granite, taller than a rider: a band of blue enamel with the year the ice stood here
        m = M(200 + year % 97); lump(m, (0, .1, .1), np.array((1.9, .7, 1.2)), 31, 9 if not far else 6, GRAND, rough=.1); R = m.R; P = []
        for k, (h, w, d) in enumerate(((0, 2.1, .95), (1.3, 2.0, .9), (2.7, 1.85, .8), (3.7, 1.5, .7), (4.35, .8, .5))): P.append([(sx * w / 2 + R.uniform(-.06, .06), h + (sx * .12 if k == 4 else 0), sz * d / 2 + .05) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for a, b in zip(P, P[1:]):
            for i in range(4): j = (i + 1) % 4; m.quad(a[j], a[i], b[i], b[j], hue(GRAN, GRANL, R.uniform(0, .6)))
        m.quad(P[-1][1], P[-1][0], P[-1][3], P[-1][2], GRANL); z = -.50
        m.quad((.88, 1.55, z), (-.88, 1.55, z), (-.88, 2.75, z), (.88, 2.75, z), '#1f5f94'); words(m, str(year), 0, 1.86, z - .05, .62, '#ffffff', 1.5)
        for k in range(3): m.quad((.7 - .47 * k, 3.05, z + .08), (.7 - .47 * k - .24, 3.05, z + .08), (.7 - .47 * k - .24, 3.13, z + .08), (.7 - .47 * k, 3.13, z + .08), ICEL)
        return m
    return f
for y in (1600, 1856): thing(f'fu_eis{y}', 520)(eisstand(y))


@thing('fu_grotte', 900, 0)
def grotto(far):      # the mouth of the ice grotto: a rough arch cut in blue ice, light deep inside, a plank walk with rails, white cloths laid over the ice above it
    m = M(31); n = 13 if not far else 7; R = m.R; ang = [math.pi * k / (n - 1) for k in range(n)]; ring = lambda r, h, z, j=0.: [(math.cos(a) * (r + R.uniform(-j, j)), max(0, math.sin(a)) * (h + R.uniform(-j, j)), z) for a in ang]
    A, B, C, D = ring(5.2, 6.6, -1.4, .35), ring(2.6, 3.9, -1.9, .12), ring(2.2, 3.4, 3.2, .1), ring(1.7, 2.9, 9.)
    for i in range(n - 1): m.quad(A[i], A[i + 1], B[i + 1], B[i], hue(ICE, ICEL, R.uniform(.1, .7)), both=True); m.quad(B[i], B[i + 1], C[i + 1], C[i], hue('#0f4f78', ICED, R.uniform(.1, .7)), .10, both=True); m.quad(C[i], C[i + 1], D[i + 1], D[i], hue('#0a3d63', '#14608f', R.uniform(0, 1)), .22, both=True)
    back = ring(6.6, 8.2, 9.5, .3)
    for i in range(n - 1): m.quad(A[i + 1], A[i], back[i], back[i + 1], ICEL, both=True)
    m.quad((1.8, .02, 9), (-1.8, .02, 9), (-1.8, 3.0, 9), (1.8, 3.0, 9), '#0b2f4c', .1, both=True); [m.ball(s * 1.7, 2.5 - .12 * k, 1.2 + 2.3 * k, .17, '#ffd68a', 6, glow=1.) for s in (-1, 1) for k in range(3)]
    for s in (-1, 1):      # the cloths that keep it through the summer
        for k in range(4): x0, x1 = s * (2.2 + 1.5 * k), s * (3.7 + 1.5 * k); m.quad((x0, 7.0 - .55 * k, -1.2), (x1, 6.3 - .55 * k, -1.2), (x1, 7.1 - .5 * k, 3.5), (x0, 7.8 - .5 * k, 3.5), '#eef0ee' if k % 2 else '#dfe3e2', both=True)
    for i in range(n - 1): m.quad(A[i], A[i + 1], (A[i + 1][0] * 1.16, A[i + 1][1] * 1.16, -1.75), (A[i][0] * 1.16, A[i][1] * 1.16, -1.75), '#f4f8fa', both=True)      # a white rim, the old snow round the mouth
    m.box(0, -.35, -10.6, 2.3, .5, 19.4, WOODL); [m.box(x, -3.2, z, .22, 3.0, .22, WOOD) for x in (-.95, .95) for z in (-19.6, -14.2, -8.8, -3.4)]
    if not far:
        for k in range(19): m.box(0, .15, -19.8 + k, 2.4, .05, .82, hue(WOODL, WOOD, R.random() * .7))
        for s in (-1, 1): [m.box(s * 1.15, .1, -20.1 + 2.7 * k, .1, 1.1, .1, WOOD) for k in range(8)]; m.box(s * 1.15, 1.16, -10.6, .1, .08, 19.2, WOOD); m.box(s * 1.15, .66, -10.6, .06, .06, 19.2, WOOD)
    m.box(3.9, 0, -7.2, .16, 3.0, .16, WOOD); m.box(6.7, 0, -7.2, .16, 3.0, .16, WOOD); m.box(5.3, 1.7, -7.3, 3.2, 1.25, .12, '#1f5f94'); words(m, 'EISGROTTE', 5.3, 2.12, -7.42, .42, '#ffffff', 2.8); return m


@thing('fu_kutsche', 420, 0)
def coach(far):      # the old mail coach of the pass: yellow below, black above, red wheels, trunks on its roof, the post horn on its door; nose −z
    m = M(33); s = 16 if not far else 8
    for x in (-.92, .92):
        for z, r in ((-1.75, .55), (1.35, .74)):
            m.ring(x, r, z, r - .05, .055, s, '#a8231d', axis=(1, 0, 0), sides=4); m.lathe(x - .08, r, z, [(.01, 0), (.12, 0), (.12, .16), (.01, .16)], 7, IRON, axis=(1, 0, 0)); [m.rod((x, r, z), (x, r + math.sin(a) * (r - .06), z + math.cos(a) * (r - .06)), .025, .02, 4, '#c23a2c') for a in np.arange(10 if not far else 5) * (math.tau / (10 if not far else 5))]
    m.box(0, .72, -.2, 1.0, .12, 4.4, IRON); m.box(0, .82, .45, 1.62, .95, 2.55, YEL); m.box(0, 1.77, .45, 1.68, .95, 2.65, '#1f2326'); m.box(0, 2.72, .45, 1.86, .10, 2.95, '#2c3134'); m.box(0, 1.72, .45, 1.72, .07, 2.68, '#a8231d')
    for x in (-.86, .86): [m.box(x, 1.95, z, .03, .58, .62, '#7f98a2') for z in (-.38, .45, 1.28)]; m.ring(x * 1.01, 1.32, .45, .19, .03, 12, '#2c2418', axis=(1, 0, 0), sides=4)
    m.box(0, 1.28, -1.55, 1.5, .5, 1.25, YEL); m.box(0, 1.78, -1.75, 1.4, .16, .7, '#4a2c1c'); m.box(0, 1.9, -1.35, 1.4, .55, .14, '#4a2c1c'); m.box(0, 1.0, -2.45, 1.4, .1, .7, '#2c3134')
    for x, z, w, h, d, c in ((-.35, .0, .8, .42, .55, '#6a4326'), (.42, .15, .6, .5, .7, '#83552f'), (-.1, 1.1, 1.1, .36, .6, '#4f3320'), (.1, 1.1, .7, .26, .45, '#8a6a44')): m.box(x, 2.82 if c != '#8a6a44' else 3.18, z, w, h, d, c)
    [m.rod((x, 2.82, z), (x, 3.12, z), .02, .02, 4, IRON) for x in (-.88, .88) for z in (-.95, .45, 1.85)]; [m.rod((x, 3.12, -.95), (x, 3.12, 1.85), .02, .02, 4, IRON) for x in (-.88, .88)]
    m.rod((0, .74, -2.3), (0, .82, -5.6), .06, .045, 6, WOOD); m.rod((-.75, .78, -2.7), (.75, .78, -2.7), .045, .045, 5, WOOD); [m.lathe(x, 1.62, -2.0, [(.05, 0), (.10, .06), (.10, .26), (.03, .34)], 6, '#ffdca0', glow=.7) for x in (-.86, .86)]; return m


@thing('fu_wegweiser', 170)
def signpost(far):      # the yellow arrows of the hikers' paths
    m = M(34); m.rod((0, -.4, 0), (0, 3.0, 0), .05, .05, 7, '#9aa0a2')
    for k, (t, s) in enumerate((('GALENSTOCK', 1), ('GLETSCH', -1), ('GRIMSEL', 1))):
        y = 2.55 - .36 * k; a, b = (.12, 1.18) if s > 0 else (-1.18, -.12); m.box((a + b) / 2, y, -.06, b - a, .28, .04, '#f5c400'); tip = b if s > 0 else a; m.quad((tip, y, -.08), (tip, y + .28, -.08), (tip + s * .22, y + .14, -.08), (tip + s * .22, y + .14, -.08), '#f5c400', both=True); not far and words(m, t, (a + b) / 2, y + .08, -.10, .12, '#1a1a1a', .92)
    return m


@thing('fu_schirm', 260)
def parasol(far):      # a table under a red and white parasol, four chairs
    m = M(35); s = 12 if not far else 8; m.rod((0, 0, 0), (0, 2.75, 0), .035, .035, 6, '#e8e4da'); m.lathe(0, 0, 0, [(.32, 0), (.30, .08), (.05, .1)], 8, GRAND); m.lathe(0, .72, 0, [(.55, 0), (.57, .03), (.01, .04)], s, '#f1ece0')
    for i in range(s): a, b = (i / s * math.tau for i in (i, i + 1)); r = 1.75; m.quad((math.cos(a) * r, 2.25, math.sin(a) * r), (math.cos(b) * r, 2.25, math.sin(b) * r), (0, 2.85, 0), (0, 2.85, 0), '#c3232f' if i % 2 else '#f6f1e6', both=True)
    for i in range(4): a = i * math.pi / 2 + .5; x, z = math.cos(a) * 1.05, math.sin(a) * 1.05; m.box(x, .42, z, .42, .05, .42, WOODL, -a); m.box(x * 1.19, .42, z * 1.19, .05, .5, .42, WOODL, -a); [m.box(x + u, 0, z + v, .04, .42, .04, IRON) for u in (-.15, .15) for v in (-.15, .15)] if not far else None
    return m


def schaf(graze):
    def f(far):      # the black-nosed sheep of this valley: long white wool to the ground, black face, ears and knees, horns wound outward; nose −z
        m = M(61 + graze); W, WD, B = '#efe9dc', '#cfc6b4', '#1d1b1b'; n = 11 if not far else 6
        lump(m, (0, .60, .06), np.array((.34, .33, .56)), 61, n, W, rough=.13); lump(m, (0, .74, -.36), np.array((.24, .27, .27)), 62, max(6, n - 2), W, rough=.12)
        for x in (-.17, .17):
            for z in (-.30, .38): m.rod((x, 0, z), (x, .22, z), .045, .055, 5, W); m.rod((x, .20, z), (x, .32, z), .075, .10, 5, B if z < 0 else W); m.rod((x, 0, z), (x, .05, z), .055, .05, 5, B)
        hy, hz, dy, dz = (.36, -.74, -.24, -.16) if graze else (.98, -.62, -.10, -.27)
        lump(m, (0, (hy + .74) / 2, (hz - .40) / 2 - .02), np.array((.17, abs(hy - .74) / 2 + .15, .18)), 63, max(6, n - 3), W, rough=.10); lump(m, (0, hy + .07, hz + .03), np.array((.15, .12, .14)), 64, max(6, n - 3), W, rough=.14)
        m.rod((0, hy, hz), (0, hy + dy, hz + dz), .105, .065, 7, B); m.ball(0, hy + dy, hz + dz, .068, B, 6)
        for x in (-1, 1):
            m.rod((x * .10, hy + .02, hz + .02), (x * .27, hy - .05, hz + .05), .045, .02, 5, B)
            if not far: q = [(x * (.09 + .055 * a), hy + .10 + .10 * math.sin(a * 1.9), hz + .06 + .10 * math.cos(a * 1.9)) for a in np.linspace(0, 3.4, 9)]; [m.rod(u, v, .034 - .003 * i, .031 - .003 * i, 5, '#c9b38a') for i, (u, v) in enumerate(zip(q, q[1:]))]
        for i, v in enumerate(m.V):
            if m.C[i][0] > 150: m.C[i] = m.C[i] * (.74 + .26 * min(1, max(0, (v[1] - .25) / .5)))
        return m
    return f
thing('fu_schaf0', 260, 0)(schaf(0)); thing('fu_schaf1', 260, 0)(schaf(1))


@thing('sv_zaun', 190, 0)
def fence(far):      # the valley's post and rail, its larch gone grey
    m = SV.KIT['sv_zaun'](far); g = rgb('#8d8477'); m.C = [g * (.45 + .75 * float(np.mean(c)) / 150) for c in m.C]; return m


@thing('sv_steg', SV.REACH['sv_steg'], SV.FOOT['sv_steg'])
def steg(far): m = SV.KIT['sv_steg'](far); g = rgb('#857b6d'); m.C = [g * (.45 + .75 * float(np.mean(c)) / 150) if c[0] > c[2] * 1.25 else c for c in m.C]; return m


@thing('fu_wegkreuz', 260)
def wegkreuz(far):      # a wayside cross: larch under a small shingled gable, on a block of granite, alpine roses in a tin at its foot
    m = M(71); lump(m, (0, .22, 0), np.array((.55, .42, .45)), 71, 9 if not far else 6, GRAN, rough=.08); W = '#5b4330'
    m.box(0, .4, 0, .20, 2.75, .16, W); m.box(0, 2.15, 0, 1.25, .18, .13, W)
    for s in (-1, 1): m.quad((0, 3.42, -.36), (s * .92, 2.72, -.36), (s * .92, 2.72, .30), (0, 3.42, .30), '#6f6357', both=True); m.rod((0, 3.38, -.34), (s * .90, 2.70, -.34), .035, .035, 5, W)
    m.box(0, 2.42, -.10, .46, .20, .03, '#e9e1cd')
    if not far:
        for i in range(9): a = i * .7; m.ball(math.cos(a) * .22, .78 + .07 * (i % 3), -.38 + math.sin(a) * .13, .075, ('#d8345a', '#e86a86', '#4d7a35')[i % 3], 5)
        m.box(0, .60, -.38, .46, .16, .22, '#8d8f8c')
    return m


def murmel(up):
    def f(far):      # a marmot: sitting up on its hind legs to whistle, or flat on a warm stone; nose −z
        m = M(91 + up); B, D, L = '#8a7256', '#5a4a3a', '#b39a78'; n = 10 if not far else 6
        if up: lump(m, (0, .24, .03), np.array((.15, .26, .14)), 91, n, B, rough=.05); lump(m, (0, .28, -.07), np.array((.10, .18, .09)), 92, n, L, rough=.04); hy, hz = .55, -.03
        else: lump(m, (0, .13, .08), np.array((.16, .14, .28)), 93, n, B, rough=.05); hy, hz = .20, -.24
        lump(m, (0, hy, hz), np.array((.10, .10, .12)), 94, n, B, rough=.03); lump(m, (0, hy - .02, hz - .10), np.array((.055, .05, .06)), 95, 6, L, rough=.02); m.ball(0, hy, hz - .155, .018, '#1d1a18', 5)
        for x in (-1, 1): m.ball(x * .06, hy + .035, hz - .075, .016, '#17120f', 5); m.ball(x * .08, hy + .075, hz + .03, .028, D, 5); m.rod((x * .09, .30 if up else .10, -.08 if up else -.12), (x * .06, .22 if up else .02, -.18 if up else -.24), .03, .022, 5, D); lump(m, (x * .10, .05, .02 if up else .2), np.array((.05, .05, .10)), 96, 6, D, rough=.03)
        m.rod((0, .06, .16 if up else .32), (0, .04, .38 if up else .56), .05, .03, 6, D); return m
    return f
thing('fu_murmel0', 160, 0)(murmel(1)); thing('fu_murmel1', 160, 0)(murmel(0))


def fels(seed, reach, high):      # a granite block with broken faces: planes cut off a lump, a paler top, lichen where it lies flat
    def f(far):
        from scipy.spatial import ConvexHull, HalfspaceIntersection
        m = M(seed); R = np.random.default_rng(seed); n = 24 if not far else 13; d = R.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = np.r_[d, [[0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]]; off = np.r_[R.uniform(.80, 1.0, n), .9, .5, .95, .95, .9, .9]
        P = HalfspaceIntersection(np.c_[d, -off], np.zeros(3)).intersections; P = P[np.unique(np.round(P, 5), axis=0, return_index=True)[1]]; P = P * [reach * .92, high * .62, reach * .74]; P[:, 1] += high * .36; H = ConvexHull(P); faces = {}
        for tri, eq in zip(H.simplices, H.equations): faces.setdefault(tuple(np.round(eq, 3)), []).append(tri)
        for eq, T in sorted(faces.items()):
            N = np.array(eq[:3]); N = N / np.linalg.norm(N); c = rgb('#98948a') * (.80 + .16 * R.random() + .14 * max(0, N[1])); c = c * (1 - .35 * max(0, N[1] - .7)) + rgb('#8a8a5c') * .35 * max(0, N[1] - .7)
            for a, b, e in T:
                A, B, C = P[a], P[b], P[e]
                if np.dot(np.cross(B - A, C - A), N) < 0: B, C = C, B
                k = [c * (.62 + .38 * min(1, max(0, q[1] / (.5 * high)))) for q in (A, B, C)]; m.add([A, B, C], [N] * 3, np.array(k), [0, 1, 2])
        return m
    return f
for n_, s_, r_, h_ in (('sv_fels0', 81, 1.16, 1.0), ('sv_fels1', 82, 1.72, 1.55), ('sv_fels2', 83, 2.5, 2.35), ('sv_bachfels0', 84, 1.2, 1.1), ('sv_bachfels1', 85, 1.95, 1.7), ('sv_bachfels2', 86, 2.7, 2.35)): KIT[n_] = fels(s_, r_, h_)


@thing('fu_rost', 200, 0)
def rost(far):      # a cattle grid across the road where the village ends: steel bars over a pit, a white post and a gate at each side
    m = M(101); m.box(0, 0, 0, 7.6, .012, 2.5, '#17181a')
    for k in range(9 if not far else 5): z = -1.1 + 2.2 * k / (8 if not far else 4); m.box(0, .012, z, 7.6, .022, .13, '#8b8e90')
    for s in (-1, 1): m.box(s * 3.86, 0, 0, .16, .05, 2.6, '#b7b2a6'); [m.rod((s * 4.25, 0, z), (s * 4.25, 1.25, z), .09, .08, 7, '#f1efe8') for z in (-1.2, 1.2)]; [m.rod((s * 4.25, h, -1.2), (s * 4.25, h, 1.2), .03, .03, 5, '#9a8f80') for h in (.5, .95)]; [m.box(s * (4.3 + .55 * i + .3), h, 1.2, .62, .10, .05, '#8d8477') for i in range(5) for h in (.35, .7, 1.05)]; [m.box(s * (4.3 + 1.4 * i), 0, 1.2, .12, 1.3, .12, '#7a7164') for i in range(1, 3)]
    return m


def worn(seed, a, b, c):
    def f(far):      # granite the ice has ground smooth: a long whale's back, scratched along its length
        m = M(seed); lump(m, (0, 0, 0), np.array((a, b, c)), seed, 14 if not far else 8, GRAN, rough=.05)
        for i, v in enumerate(m.V): k = .5 + .5 * math.sin(v[2] * 5.1 + math.sin(v[0] * .7) * 1.4 + seed); m.C[i] = m.C[i] * (.86 + .22 * k) + rgb('#c9b89a') * .10 * max(0, m.N[i][1])
        return m
    return f
thing('fu_buckel0', 520, 0)(worn(51, 5.6, 1.9, 2.6)); thing('fu_buckel1', 520, 0)(worn(52, 3.8, 1.5, 2.1)); thing('fu_buckel2', 520, 0)(worn(53, 7.6, 2.6, 3.4))


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/furka/street.json')
    json.dump({'format': T['format'], 'note': 'The Furka: tools/furka/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items()})


if __name__ == '__main__': main()
