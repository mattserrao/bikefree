#!/usr/bin/env python3
"""Lofoten's own small models, in numpy: a white arctic fox, a photographer's tripod with its red lamp. Three levels each, in the placed models' format.
  python3 tools/lofoten/kit.py      → models/lofoten/finds.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'falls'))
from pittsburgh_kit import M
from kit import lump, pack, SCALE      # Falls Creek's helpers (tools/falls/kit.py)
FUR, FURL, FURD, NOSE = '#d5dbe4', '#eef2f7', '#9aa3b0', '#101216'


def tube(m, pts, rad, cols, seg, squash=1.0):      # one smooth skin along a line: rings of radius rad, each its own colour
    P = np.array(pts, float); V, N, C, I = [], [], [], []; cols = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in cols]
    for j, p in enumerate(P):
        d = P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .95 else np.array((1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(u, d)
        for i in range(seg): a = 2 * math.pi * i / seg; n = u * math.cos(a) + w * math.sin(a); V.append(p + (u * math.cos(a) * squash + w * math.sin(a)) * rad[j]); N.append(n); C.append(cols[j] * (.72 + .34 * max(0, n[1] * .5 + .5)))
    for j in range(len(P) - 1):
        for i in range(seg): a, b = j * seg + i, j * seg + (i + 1) % seg; I += [a, b, a + seg, b, b + seg, a + seg]
    A = np.array(V); t = I[:3]; f = np.cross(A[t[1]] - A[t[0]], A[t[2]] - A[t[0]])
    if f @ N[t[0]] < 0: I = [k for q in range(0, len(I), 3) for k in (I[q], I[q + 2], I[q + 1])]
    m.add(V, N, np.array(C), I)


def fox(far):      # front −z, standing, its head turned to the road: thick winter fur, small round ears, a tail as long as its body
    m = M(5); s = (18, 11, 7)[far]
    tube(m, [(0, .44, .40), (0, .44, .34), (0, .45, .20), (0, .43, .02), (0, .45, -.16), (0, .50, -.27), (.01, .56, -.34), (.02, .60, -.40), (.03, .585, -.47), (.04, .565, -.53), (.05, .555, -.585)], [.02, .12, .165, .160, .165, .140, .112, .098, .060, .034, .012], [FUR, FUR, FUR, FUR, FUR, FURL, FURL, FURL, FURL, FURL, NOSE], s, .92)
    tube(m, [(0, .45, .34), (-.02, .44, .46), (-.07, .38, .60), (-.13, .31, .74), (-.18, .27, .88), (-.21, .26, .99)], [.05, .085, .115, .120, .090, .01], [FUR, FUR, FUR, FUR, FURL, FURL], max(6, s - 4))
    for x in (-.058, .092): tube(m, [(x, .655, -.375), (x + .004, .715, -.37), (x + .008, .765, -.365)], [.040, .032, .004], [FUR, FUR, FURD], max(5, s // 2), 1.0)
    if far < 2:
        for x in (-.030, .088): m.ball(x, .618, -.462, .012, NOSE, 6, gloss=.8)
    for x, z in ((-.075, -.19), (.075, -.15), (-.08, .24), (.08, .19)): k = .03 if z > 0 else 0; tube(m, [(x, .42, z), (x, .26, z + k), (x, .13, z + k * 1.4), (x, .03, z - .005), (x, .0, z - .03)], [.075, .050, .032, .034, .026], [FUR, FUR, FURD, FURD, FURD], max(5, s // 2))
    return m


def berg(far, seed=31, size=(4.6, 2.1, 2.9)):      # a back of dark gneiss, worn round, half under the snow
    m = M(12); s = (22, 13, 8)[far]; lump(m, (0, .25, 0), size, seed, s, '#59616c', SNOWC, .24, topfrom=.38); lump(m, (size[0] * .72, -.1, .5), (size[0] * .42, size[1] * .55, size[2] * .55), seed + 4, max(7, s - 6), '#4e5660', SNOWC, .13, topfrom=.40); return m


def bergb(far): return berg(far, 47, (2.1, 1.15, 1.6))


def tripod(far, glow=False):      # front −z: three legs, a camera with a long hood tilted at the sky, a bag in the snow
    m = M(9); D, G = '#23262b', '#4a5058'
    if glow: m.box(0, 1.385, 0, .15, .10, .125, '#9fd8ff'); m.ball(-.02, 1.52, .02, .035, '#ff5a3c', 6); return m      # its screen, and the red lamp on top
    for a in (.3, 2.4, 4.5): m.rod((0, 1.28, 0), (math.cos(a) * .48, -.05, math.sin(a) * .48), .020, .013, (6, 5, 3)[far], D)
    m.box(0, 1.27, 0, .10, .09, .10, G); m.box(0, 1.37, 0, .17, .12, .10, D); m.rod((0, 1.44, -.04), (0, 1.52, -.26), .050, .062, (12, 8, 5)[far], D); m.box(.45, -.02, .55, .42, .28, .24, '#a5342a', .5, snow=.03)
    return m


STEEL, STEELD, RED, REDD, SNOWC, WOODG, TRIM = '#8f979c', '#6a7075', '#96302a', '#74241f', '#e9eff7', '#6d6a63', '#e6e2d8'


def drift(m, x0, x1, z0, z1, h, n, seed=3):      # a drift of snow: level at its edges, h high along its middle
    r = np.random.default_rng(seed); X, Z = np.linspace(x0, x1, n), np.linspace(z0, z1, 6); w = r.uniform(.7, 1.15, n)
    Y = np.array([[-2.6 if j in (0, 5) or i in (0, n - 1) else h * w[i] * math.sin(math.pi * j / 5) ** .8 * (.35 + .65 * math.sin(math.pi * (i + .4) / (n - .2)) ** .4) for j in range(6)] for i in range(n)])
    V = [(X[i], Y[i][j] - .06, Z[j]) for i in range(n) for j in range(6)]; I, N = [], np.zeros((n * 6, 3)); A = np.array(V)
    for i in range(n - 1):
        for j in range(5):
            a, b, c, d = i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j, (i + 1) * 6 + j + 1
            for q in ((a, b, c), (b, d, c)): f = np.cross(A[q[1]] - A[q[0]], A[q[2]] - A[q[0]]); I += list(q); N[list(q)] += f
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; m.add(V, N, np.array([[int(SNOWC[k:k + 2], 16) for k in (1, 3, 5)]] * len(V), float), I)


def fence(far, bays=5, H=4.3):      # steel snow bridges that hold the slope above a road: leaning frames, seven rails between them, the winter's snow behind; long side along x, front -z
    m = M(4); B, L = 4.4, bays * 4.4; s = (6, 4, 3)[far]
    for i in range(bays + 1):
        x = -L / 2 + i * B; m.rod((x, -3.2, -.9), (x, H, 1.0), .11, .09, s, STEELD); m.rod((x, H * .72, .55), (x, -2.4, -2.9), .07, .07, s, STEELD)
    for k in range((7, 7, 4)[far]): u = .06 + .92 * k / ((7, 7, 4)[far] - 1); y, z = -.4 + (H + .3) * u, -.45 + 1.4 * u; m.box(0, y, z - .12, L + .5, (.20, .20, .34)[far], .09, STEEL, snow=.05)
    drift(m, -L / 2 - 1.2, L / 2 + 1.2, .1, 5.2, 2.7, (14, 9, 5)[far], 6); return m


def boat(far):      # a Nordland boat laid up for the winter, keel up on two trestles, snow along its back; lying along x
    m = M(6); n, s = (15, 9, 6)[far], (12, 8, 6)[far]; V, N, C, I = [], [], [], []; L = 7.4
    for i in range(n):
        u = 2 * i / (n - 1) - 1; w = 1.05 * (1 - abs(u) ** 2.6) + .02; h = .92 * (1 - .30 * abs(u) ** 2) ; lift = .55 * abs(u) ** 3.2
        for j in range(s + 1): a = math.pi * j / s; c, q = math.cos(a), math.sin(a); V.append((u * L / 2, .95 - lift * .55 + h * q ** .8, c * w)); nn = np.array([.0, q / h, c / w]); N.append(nn / np.linalg.norm(nn)); st = j % 2; C.append([int((SNOWC if q > .80 else ('#7b5a3c' if st else '#8a6747'))[k:k + 2], 16) for k in (1, 3, 5)])
    for i in range(n - 1):
        for j in range(s): a, b = i * (s + 1) + j, i * (s + 1) + j + 1; I += [a, a + s + 1, b, b, a + s + 1, b + s + 1]
    A = np.array(V); f = np.cross(A[I[1]] - A[I[0]], A[I[2]] - A[I[0]])
    if f @ N[I[0]] < 0: I = [k for q in range(0, len(I), 3) for k in (I[q], I[q + 2], I[q + 1])]
    m.add(V, N, np.array(C, float), I); m.box(0, 1.86, 0, L * .82, .10, .12, '#5d4630', snow=.07)
    for x in (-1.9, 1.9):
        m.box(x, .84, 0, .14, .14, 2.3, WOODG)
        for z in (-.85, .85): m.rod((x - .32, -.3, z), (x, .9, z), .05, .05, 4, WOODG); m.rod((x + .32, -.3, z), (x, .9, z), .05, .05, 4, WOODG)
    drift(m, -4.4, 4.4, -1.9, 1.9, .42, (9, 6, 4)[far], 8); return m


def shelter(far, glow=False):      # a red bus shelter with its lamp on, open to the road (front -z)
    m = M(7); W, D, H = 3.6, 1.9, 2.35
    if glow:
        m.box(0, H - .16, .05, 1.1, .07, .16, '#ffe9bd'); m.quad((-W / 2 + .08, .12, D / 2 - .09), (W / 2 - .08, .12, D / 2 - .09), (W / 2 - .08, H - .12, D / 2 - .09), (-W / 2 + .08, H - .12, D / 2 - .09), '#7a4a22'); m.quad((W / 2 - .09, .12, -D / 2 + .1), (W / 2 - .09, .12, D / 2 - .1), (W / 2 - .09, H - .12, D / 2 - .1), (W / 2 - .09, H - .12, -D / 2 + .1), '#6a3f1d', both=True); m.quad((-W / 2 + .09, .12, D / 2 - .1), (-W / 2 + .09, .12, -D / 2 + .1), (-W / 2 + .09, H - .12, -D / 2 + .1), (-W / 2 + .09, H - .12, D / 2 - .1), '#6a3f1d', both=True)
        m.box(0, .46, D / 2 - .38, W - .5, .06, .40, '#a8733c'); return m
    m.box(0, -.7, 0, W + .2, .8, D + .2, '#7d8186'); m.box(0, .1, D / 2 - .05, W, H - .1, .10, RED)
    for x in (-1, 1): m.box(x * (W / 2 - .05), .1, .0, .10, H - .1, D, RED); m.box(x * (W / 2), .1, -D / 2, .14, H - .1, .14, TRIM); m.box(x * (W / 2 - .42), .1, -D / 2 + .03, .74, .86, .06, RED)
    m.box(0, H - .24, -D / 2, W, .24, .10, TRIM); m.box(0, H, 0, W + .7, .13, D + .8, '#4a4f54', snow=.30); m.box(-W / 2 - .9, 0, -D / 2 + .1, .08, 2.5, .08, STEELD); m.box(-W / 2 - .9, 2.1, -D / 2 + .1, .06, .52, .52, '#2f5fa8'); return m


def snowlamp(far, glow=False):      # a snølykt: snowballs stacked in a ring, a candle inside, its light coming out between them
    m = M(8); s = (8, 6, 4)[far]
    if glow: m.lathe(0, .03, 0, [(.17, 0, '#ffb04a'), (.16, .22, '#ff9d38'), (.09, .42, '#ffcf7a'), (.01, .56, '#fff0c0')], s, '#ffb04a'); return m
    for r, y, n, a0 in ((.30, .09, 9, 0), (.23, .25, 7, .3), (.155, .40, 5, .1), (.07, .54, 3, .5)):
        for k in range(n): a = a0 + 2 * math.pi * k / n; m.ball(math.cos(a) * r, y, math.sin(a) * r, .098, '#f6f9fd' if k % 2 else '#e9f0f8', s)
    return m


def warning(far, glow=False):      # the slide warning before the galleries: two amber lamps on a post over a striped board
    m = M(9); s = (12, 8, 5)[far]
    if glow:
        for x in (-.32, .32): m.lathe(x, 2.95, -.13, [(.001, 0), (.15, .005), (.15, .05)], s, '#ff9a2e', axis=(0, 0, -1))
        return m
    m.rod((0, -.6, 0), (0, 3.2, 0), .055, .055, s, STEEL); m.box(0, 2.72, 0, 1.1, .46, .16, '#22262a', snow=.08); m.box(0, 1.75, -.06, .95, .72, .04, '#e8b41c'); m.box(0, 1.80, -.085, .84, .62, .01, '#f4c932')
    m.quad((-.30, 1.92, -.10), (.30, 1.92, -.10), (.30, 1.97, -.10), (-.30, 1.97, -.10), '#1c1f22', both=True); m.quad((-.30, 1.97, -.10), (.02, 1.97, -.10), (.28, 2.32, -.10), (.20, 2.34, -.10), '#1c1f22', both=True)
    for x, y in ((-.12, 2.24), (.02, 2.30), (-.22, 2.12)): m.ball(x, y, -.10, .035, '#1c1f22', 6)
    return m



def crag(far, W=15., H=6.4, seed=5):      # a step of rock in the slope: a dark broken face that runs out into the snow at both ends, snow on its ledges and behind its brow, frozen water down three clefts; long side along x, front -z
    m = M(4); r = np.random.default_rng(seed); n, k = ((72, 22), (40, 13), (22, 8))[far]; U, T = np.linspace(-1, 1, n), np.linspace(0, 1, k); V, C, G = [], [], []
    ph = r.uniform(0, 6.3, 8); wob = lambda a, b: .5 * math.sin(a * 1.3 + b * .9 + ph[0]) + .3 * math.sin(a * 2.9 - b * 1.7 + ph[1]) + .2 * math.sin(a * 6.1 + b * 3.3 + ph[2])
    fold = lambda x: 1.1 * abs(math.sin(x * .55 + ph[3])) + .5 * abs(math.sin(x * 1.45 + ph[4]))      # upright ribs and clefts
    ICE = ((-5.2, 1.7, .95), (1.1, 2.5, 1.0), (7.0, 1.4, .8))
    rock, dark, snow, i0, i1 = (np.array([int(c[q:q + 2], 16) for q in (1, 3, 5)], float) for c in ('#6f7884', '#3d444e', SNOWC, '#7fa9c4', '#dcebf4'))
    for u in U:
        x = u * W; hh = H * max(0, 1 - abs(u) ** 2.6) * (.86 + .16 * wob(x * .28, 1)) - .9 * abs(u) ** 6; ice = max((w * max(0, 1 - ((x - c) / b) ** 2) for c, b, w in ICE), default=0)
        for t in T:
            if t < .62:      # the face
                f = t / .62; y = -1.6 + (hh + 1.6) * f; led = .55 * (round(f * 4) / 4 - f) * 2 * (1 - ice); z = 1.7 * f - 1.05 * fold(x) * (1 - abs(u) ** 3) * math.sin(math.pi * min(1, .25 + f * .8)) - led - ice * (.55 + .25 * math.sin(x * 6.5 + ph[5]) + .18 * math.sin(f * 7 + x)) + .30 * wob(x * .9, y * 1.1) * (1 - ice)
                c = rock * (.92 + .14 * wob(x * 1.7, y * 1.9)) * (1 - .30 * math.exp(-(math.sin(x * .55 + ph[3]) / .22) ** 2))
                if f < .16: c = c * (f / .16) + snow * (1 - f / .16)
                if f > .93: c = snow
                q = min(1, ice * 2.2); w = np.clip(.45 + .4 * math.sin(x * 6.5 + ph[5]) + .2 * math.sin(f * 9 + x * 2), 0, 1); c = c * (1 - q) + (i0 * (1 - w) + i1 * w) * q if .05 < f < .95 else c
            else:      # the snow behind its brow, back into the slope
                f = (t - .62) / .38; y = hh + .22 * math.sin(math.pi * min(1, f * 2.2)) * max(0, 1 - abs(u) ** 2) - 4.6 * f ** 1.4; z = 1.7 + 9 * f; c = snow
            V.append((x, y, z)); C.append(c)
    A = np.array(V); I = []; N = np.zeros_like(A)
    for i in range(n - 1):
        for j in range(k - 1):
            a, b, c, d = i * k + j, i * k + j + 1, (i + 1) * k + j, (i + 1) * k + j + 1
            for q in ((a, b, c), (b, d, c)):
                f = np.cross(A[q[1]] - A[q[0]], A[q[2]] - A[q[0]]); out = f @ np.array((0, .6, -1.)); q = q if out > 0 else (q[0], q[2], q[1]); f = f if out > 0 else -f; I += list(q); N[list(q)] += f
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; m.add(A, N, np.array(C), I, gloss=.12); return m


KIT = {'lo_berg': berg, 'lo_bergb': bergb, 'lo_fox': fox, 'lo_tripod': tripod, 'lo_fence': fence, 'lo_baat': boat, 'lo_skur': shelter, 'lo_lykt': snowlamp, 'lo_varsel': warning, 'lo_hammer': crag}
LIT = {'lo_tripod': tripod, 'lo_skur': shelter, 'lo_lykt': snowlamp, 'lo_varsel': warning}      # (their lit parts: js/world/toolbox/city/kit-place.js)
if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    for k, f in LIT.items(): A[k + '-glow'] = pack(f(1, glow=True))
    p = os.path.join(ROOT, 'models', 'lofoten', 'finds.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Lofoten: an arctic fox, a photographer’s tripod — tools/lofoten/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p))
