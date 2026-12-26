#!/usr/bin/env python3
"""Vík's own things, in numpy: the red-roofed church on its hill, an aeroplane left on the sands, washing in the wind beside a turf farm, driftwood, a fence with a gate. Three levels each.
Front −z, y up, metres.      python3 tools/vik/kit.py      → models/vik/things.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from pittsburgh_kit import M
from kit import pack, SCALE      # Falls Creek's helpers (tools/falls/kit.py)
mix = lambda a, b, k: '#%02x%02x%02x' % tuple(int(round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k)) for i in (1, 3, 5))
WALL, SHADE, RED, RED2, DARK, GLASS = '#f1eee4', '#dedace', '#a32a20', '#8a2219', '#3a322c', '#2c3b44'


def roof(m, x0, x1, z0, z1, eave, ridge, col, over=.5, axis='z', trim=WALL):
    """a gabled roof with its ridge along z (or x), boards at its edges"""
    T = (lambda a, y, b: (a, y, b)) if axis == 'z' else (lambda a, y, b: (b, y, a)); xm = (x0 + x1) / 2; n = 5
    for s in (-1, 1):
        e = x0 - over if s < 0 else x1 + over; ye = eave - over * (ridge - eave) / ((x1 - x0) / 2)
        for i in range(n):
            a, b = i / n, (i + 1) / n; p = lambda t: (e + (xm - e) * t, ye + (ridge - ye) * t); (xa, ya), (xb, yb) = p(a), p(b); m.quad(T(xa, ya, z0 - over), T(xb, yb, z0 - over), T(xb, yb, z1 + over), T(xa, ya, z1 + over), mix(col, '#000000', .06 * (i % 2)), both=True)
        for z in (z0 - over, z1 + over): m.quad(T(e, ye - .35, z), T(e, ye + .05, z), T(xm, ridge + .05, z), T(xm, ridge - .40, z), trim, both=True)


def window(m, x, y, z, w, h, axis, far):      # a pointed window in a white wall: x, z on the wall, looking along ±z ("z") or ±x ("x")
    s = 1 if axis[0] == '+' else -1; T = (lambda a, b, c: (x + a, y + b, z + s * c)) if axis[1] == 'z' else (lambda a, b, c: (x + s * c, y + b, z + a)); m.quad(T(-w / 2, 0, .06), T(w / 2, 0, .06), T(w / 2, h * .72, .06), T(-w / 2, h * .72, .06), GLASS, gloss=.8, both=True); m.quad(T(-w / 2, h * .72, .06), T(w / 2, h * .72, .06), T(0, h, .06), T(0, h, .06), GLASS, gloss=.8, both=True)
    if far < 2: m.quad(T(-.05, 0, .10), T(.05, 0, .10), T(.05, h * .95, .10), T(-.05, h * .95, .10), WALL, both=True); m.quad(T(-w / 2, h * .42, .10), T(w / 2, h * .42, .10), T(w / 2, h * .47, .10), T(-w / 2, h * .47, .10), WALL, both=True); m.quad(T(-w / 2 - .2, -.18, .16), T(w / 2 + .2, -.18, .16), T(w / 2 + .2, 0, .16), T(-w / 2 - .2, 0, .16), SHADE, both=True)


def kirkja(far):      # white walls, a steep red roof, a square tower at its west end with a red spire; its front (the tower) looks to −z
    m = M(5); W, L = 11.0, 24.0; z0, z1 = -6.0, -6.0 + L; ev, rd = 7.0, 14.2
    m.box(0, -3.5, (z0 + z1) / 2, W + .5, 4.2, L + .5, '#8f8b82')
    for s in (-1, 1): m.quad(*[(s * W / 2, y, z) for y, z in ((.5, z0), (ev, z0), (ev, z1), (.5, z1))], WALL, both=True)
    for z in (z0, z1): m.quad((-W / 2, .5, z), (-W / 2, ev, z), (W / 2, ev, z), (W / 2, .5, z), WALL, both=True); m.quad((-W / 2, ev, z), (0, rd, z), (0, rd, z), (W / 2, ev, z), WALL, both=True)
    roof(m, -W / 2, W / 2, z0, z1, ev, rd, RED)
    for s in ('+x', '-x'): [window(m, (W / 2 if s[0] == '+' else -W / 2), 2.2, z0 + 6.2 + 4.4 * i, 1.5, 3.8, s, far) for i in range(4)]
    m.box(0, .3, z1 + 2.2, 7.4, 6.0, 4.4, WALL); roof(m, -3.7, 3.7, z1, z1 + 4.4, 6.3, 10.0, RED); window(m, 0, 2.2, z1 + 4.4, 1.6, 3.6, '+z', far)
    tz = z0 - 2.6; T = 6.6; m.box(0, -3.5, tz, T + .5, 4.2, T + .5, '#8f8b82'); m.box(0, .5, tz, T, 16.5, T, WALL); m.box(0, 10.8, tz, T + .35, .35, T + .35, SHADE); m.box(0, 16.7, tz, T + .7, .5, T + .7, SHADE)
    for s in range(4):      # four small gables, then the spire
        a = s * math.pi / 2; ca, sa = math.cos(a), math.sin(a); R = lambda x, y, z: (x * ca + z * sa, y, tz - x * sa + z * ca); h = T / 2 + .2; m.quad(R(-h, 17.1, -h), R(-h, 17.2, -h), R(0, 20.6, -h), R(h, 17.2, -h), WALL, both=True); m.quad(R(-h - .15, 17.0, -h - .2), R(0, 20.9, -h - .2), R(0, 20.6, -1.0), R(-h, 17.4, -1.0), RED2, both=True); m.quad(R(h + .15, 17.0, -h - .2), R(0, 20.9, -h - .2), R(0, 20.6, -1.0), R(h, 17.4, -1.0), RED2, both=True)
    m.lathe(0, 17.2, tz, [(T * .66, 0), (T * .40, 3.6), (T * .20, 9.4), (.06, 15.6)], 8 if far < 2 else 4, RED); m.rod((0, 32.4, tz), (0, 35.2, tz), .10, .07, 5, '#cfc8b8'); m.box(0, 34.1, tz, 1.3, .16, .12, '#cfc8b8')
    window(m, 0, 5.6, tz - T / 2, 1.5, 3.6, '-z', far); [window(m, s * T / 2, 12.0, tz, 1.5, 3.4, ('+x' if s > 0 else '-x'), far) for s in (-1, 1)]; window(m, 0, 12.0, tz - T / 2, 1.5, 3.4, '-z', far)
    m.quad((-1.1, .5, tz - T / 2 - .08), (-1.1, 3.4, tz - T / 2 - .08), (0, 4.5, tz - T / 2 - .08), (1.1, 3.4, tz - T / 2 - .08), RED2, both=True); m.quad((-1.1, .5, tz - T / 2 - .08), (1.1, 3.4, tz - T / 2 - .08), (1.1, .5, tz - T / 2 - .08), (1.1, .5, tz - T / 2 - .08), RED2, both=True); m.box(0, -.2, tz - T / 2 - 1.2, 3.6, .7, 2.2, '#8f8b82')
    if far < 2:      # a low white wall round the yard, a gate before the door
        for x0, z_, x1, z__ in ((-15, -21, -2, -21), (2, -21, 15, -21), (15, -21, 15, 27), (15, 27, -15, 27), (-15, 27, -15, -21)):
            n = max(1, int(math.hypot(x1 - x0, z__ - z_) / 6))
            for i in range(n): a, b = (i + .5) / n, 1 / n; m.box(x0 + (x1 - x0) * a, -1.4, z_ + (z__ - z_) * a, abs(x1 - x0) * b + .4, 2.3, abs(z__ - z_) * b + .4, WALL if i % 2 else SHADE)
        [m.box(s * 2, -1.4, -21, .8, 3.4, .8, WALL) for s in (-1, 1)]
    return m


def flugvel(far):      # an old silver aeroplane without wings or tail, on its belly in black sand, its nose open to the wind; 19 m along x
    m = M(7); r = np.random.default_rng(7); N, K = ((34, 22), (18, 12), (8, 8))[far]; A, B, C_ = '#b9bcbb', '#979c9d', '#6c6f70'
    def P(u, a): x = -9.5 + 19 * u; R = 1.55 * (1 - .55 * max(0, (.16 - u) / .16) ** 2.2) * (1 - .62 * max(0, (u - .52) / .48) ** 1.5); y = 1.35 + .55 * max(0, (u - .55) / .45) ** 1.3; dent = 1 - .10 * math.exp(-((u - .34) / .05) ** 2 - ((a - 2.0) / .5) ** 2); return np.array([x, y + R * 1.12 * math.sin(a) * dent, R * math.cos(a) * dent])
    for i in range(N):
        for j in range(K):
            u0, u1, a0, a1 = i / N, (i + 1) / N, math.tau * j / K, math.tau * (j + 1) / K; um, am = (u0 + u1) / 2, (a0 + a1) / 2; q = [P(u0, a0), P(u1, a0), P(u1, a1), P(u0, a1)]
            if (um < .05 and math.sin(am) > -.5) or (.60 < um < .70 and abs(am - 2.75) < .36) or (far < 2 and r.random() < .018): continue      # (the torn nose, the door)
            c = mix(A, B, .30 + .10 * (i // 5 % 2) + .10 * (j // 4 % 2) + r.uniform(0, .05)); c = mix(c, '#5b5046', .55 * max(0, -math.sin(am)) + .15 * (r.random() < .2)); m.quad(*q, c, gloss=.35); m.quad(*q[::-1], '#3b3c3c')
    if far < 2:
        for s in (0, math.pi):
            for i in range(7): u = .20 + .058 * i; a = .34 if s == 0 else math.pi - .34; p, q = P(u, a), P(u + .024, a); o = np.array([0, 0, .03 if s == 0 else -.03]); up = np.array([0, .19, 0]); m.quad(p - up + o, q - up + o, q + up + o, p + up + o, '#17191a', both=True)
        for u in np.arange(.08, .97, .085): V = [P(u, math.tau * k / 14) * [1, 1, 1] for k in range(15)]; [m.quad(V[k], V[k + 1], V[k + 1] + [.10, 0, 0], V[k] + [.10, 0, 0], C_, both=True) for k in range(14) if math.sin(math.tau * (k + .5) / 14) > -.2]
    for s in (-1, 1):      # the roots of its wings, an engine's bare ring
        Z = lambda z: s * z; m.quad((-3.4, .75, Z(1.3)), (.9, .75, Z(1.3)), (.6, .95, Z(4.2)), (-2.9, .95, Z(4.2)), B, both=True); m.quad((-3.4, .75, Z(1.3)), (-2.9, .95, Z(4.2)), (-2.7, 1.35, Z(4.2)), (-3.1, 1.35, Z(1.3)), A, both=True); m.quad((-3.1, 1.35, Z(1.3)), (-2.7, 1.35, Z(4.2)), (.6, 1.05, Z(4.2)), (.9, 1.0, Z(1.3)), A, both=True); m.lathe(-3.1, 1.05, Z(3.0), [(.95, 0), (1.02, .5), (.92, 1.3)], 14 if far < 2 else 7, '#4c4d4d', axis=(-1, 0, 0))
    m.lathe(-9.3, 1.2, 0, [(.95, 0), (1.05, .4)], 12, '#2c2d2d', axis=(-1, 0, 0))
    for x, z, w, d in ((-6, 2.2, 7, 2.2), (4, -1.7, 9, 1.8), (6, 1.5, 6, 1.6)): V = [(x + math.cos(t) * w / 2, .02, z + math.sin(t) * d / 2) for t in np.linspace(0, math.tau, 10)]; [m.quad((x, .55, z), V[k + 1], V[k], (x, .55, z), '#232325') for k in range(9)]      # (sand blown up against it)
    return m


def snura(far):      # washing on a line: a lopapeysa, sheets, long johns
    m = M(3); [m.rod((x, 0, 0), (x, 2.2, 0), .06, .05, 5, '#7b6a55') for x in (-4, 0, 4)]; [m.rod((x, 2.05, 0), (x + 4, 2.05, 0), .012, .012, 3, '#d9d4c8') for x in (-4, 0)]
    f = lambda y: .55 * (2.05 - y) ** 1.3
    for x, w, h, c in ((-3.3, .9, 1.15, '#f2efe6'), (-2.1, 1.0, 1.2, '#8fa9b8'), (-1.0, .62, .72, '#4b4038'), (.7, .55, .95, '#c7473a'), (1.5, .62, .72, '#8a8d90'), (2.7, 1.3, 1.3, '#f2efe6')):
        n = 4 if far < 2 else 1
        for i in range(n): a, b = 2.05 - h * i / n, 2.05 - h * (i + 1) / n; m.quad((x - w / 2, a, f(a)), (x + w / 2, a, f(a)), (x + w / 2, b, f(b)), (x - w / 2, b, f(b)), c, both=True)
        if h == .72:
            m.quad((x - w / 2, 1.88, f(1.88) + .02), (x + w / 2, 1.88, f(1.88) + .02), (x + w / 2, 1.70, f(1.70) + .02), (x - w / 2, 1.70, f(1.70) + .02), '#efe9dc', both=True)
            for s in (-1, 1): m.quad((x + s * w / 2, 2.03, f(2.03)), (x + s * (w / 2 + .16), 1.95, f(1.95)), (x + s * (w / 2 + .22), 1.45, f(1.45)), (x + s * (w / 2 + .04), 1.45, f(1.45)), c, both=True)
    return m


def reki(far):      # driftwood from Siberia, silver with age
    m = M(9); r = np.random.default_rng(9)
    for x, z, l, a, R in ((0, 0, 6.5, .2, .22), (1.2, 1.1, 4.6, -.3, .16), (-1.6, -.9, 3.8, .7, .13), (2.6, -.6, 2.6, 1.4, .10)): d = np.array([math.cos(a), .04, math.sin(a)]) * l / 2; m.rod(np.array([x, R * .7, z]) - d, np.array([x, R * .8, z]) + d, R, R * .62, 8 if far < 2 else 4, mix('#a39c90', '#7f776b', r.random()))
    m.rod((-2.9, .2, -.6), (-3.9, 1.3, -.9), .12, .05, 5, '#958d80'); m.rod((-3.0, .2, -.5), (-3.7, .9, .4), .10, .04, 5, '#a39c90'); return m


def grindverk(far):      # nine metres of fence along x: grey posts, three wires; and with it a red gate
    m = M(11); [m.rod((x, 0, 0), (x + .04, 1.25, .02), .06, .05, 5 if far < 2 else 4, '#8b8275') for x in np.arange(-4.5, 4.6, 3.0)]
    if far < 2: [m.rod((-4.5, y, 0), (4.5, y, 0), .012, .012, 3, '#6f7072') for y in (.35, .75, 1.15)]
    else: m.quad((-4.5, 1.12, 0), (4.5, 1.12, 0), (4.5, 1.16, 0), (-4.5, 1.16, 0), '#6f7072', both=True)
    return m


def hlid(far):
    m = M(12); [m.box(x, 0, 0, .22, 1.5, .22, '#ece8de') for x in (-1.9, 1.9)]; [m.box(0, y, 0, 3.6, .12, .06, '#a5322a') for y in (.25, .55, .85, 1.15)]; m.box(-.9, .25, 0, .12, 1.0, .07, '#a5322a'); m.box(.9, .25, 0, .12, 1.0, .07, '#a5322a'); return m


def rett(far):      # a sheepfold: a round yard of dry stone with pens like the spokes of a wheel, grass on its walls; 36 m across
    m = M(21); r = np.random.default_rng(21); STONE = ('#4f4b44', '#5d584e', '#3f3c37', '#6a6557', '#55573f'); step = (.62, 1.6, 4.0)[far]
    def wall(p, q, h=1.2, w=1.05):      # leaning in, rounded, its courses of flat stones uneven, sod and grass along the top
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round(L / step)); ux, uz = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, nz = -uz, ux; S_ = [(.5, -.4), (.47, .22), (.42, .5), (.38, .78), (.26, 1.0), (0, 1.1)] if far == 0 else [(.5, -.4), (.40, .75), (0, 1.1)]; top = len(S_) - (3 if far == 0 else 2); W_ = lambda t: .06 * math.sin((p[0] + ux * L * t) * 2.1 + (p[1] + uz * L * t) * 1.7)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; Q = lambda t, k, s: (p[0] + ux * L * t + nx * s * (S_[k][0] * w + W_(t) * (k > 0)), S_[k][1] * h * (1 + W_(t)), p[1] + uz * L * t + nz * s * (S_[k][0] * w + W_(t) * (k > 0)))
            for s in (-1, 1):
                for k in range(len(S_) - 1): c = mix('#66702f', '#83823f', r.random()) if k >= top else mix('#4e4a43', '#625d52', r.random()); a_, b_, c_, d_ = Q(t0, k, s), Q(t1, k, s), Q(t1, k + 1, s), Q(t0, k + 1, s); m.quad(*((a_, b_, c_, d_) if s < 0 else (b_, a_, d_, c_)), c, both=True)
    P = lambda R, a: (R * math.cos(a), R * math.sin(a)); N = 36
    for R, gaps in ((18., (27,)), (7.2, tuple(range(2, 36, 4)))):
        for i in range(N):
            if i in gaps: continue
            wall(P(R, math.tau * i / N), P(R, math.tau * (i + 1) / N))
    for i in range(9):
        a = math.tau * (i * 4) / N
        if i != 7: wall(P(7.2, a), P(18, a))
    return m


KIT = {'vk_rett': rett, 'vk_kirkja': kirkja, 'vk_flugvel': flugvel, 'vk_snura': snura, 'vk_reki': reki, 'vk_grindverk': grindverk, 'vk_hlid': hlid}
if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'vik', 'things.json'); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/nextregions/denali.json')))['format'], 'positionScale': SCALE, 'note': 'Vík: church, wreck, washing, driftwood, fence — tools/vik/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB', {k: A[k]['triangles'] for k in KIT})
