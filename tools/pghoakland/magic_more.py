"""[pittsburgh showcase, second polish, 22 Dec 2026] More of magic_kit.py: what hangs over the streets, a kind to each district (ov_*), what stands by the road once (ln_*), and what is there for whoever looks."""
import numpy as np
from pittsburgh_kit import M, rgb, SNOW, IRON, GREEN, RED, GOLD
from pghoakland.magic_kit import Blob, put, lump, r2, CIRC, eyes, scarf, FIR, FIR2, FROST

UP = 7.4      # how high the lines are made fast
cat = lambda a, b, sag, n: [r2((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t), a[2] + (b[2] - a[2]) * t)) for t in np.linspace(0, 1, n)]
def pole(m, x, far, style='iron', top=UP + .35):      # what it hangs from: a slim post each side, a collar, a ball
    s = 8 if not far else 5; c = {'iron': IRON, 'wood': '#5b4332', 'blue': '#1f355f', 'steel': '#6d7780'}[style]
    if style == 'wood': m.rod((x, 0, 0), (x * 1.004, top, 0), .11, .08, s, c); m.box(x, top - .55, 0, 1.0, .09, .09, c); m.lathe(x, top, 0, [(.10, 0), (.02, .07)], s, SNOW); return
    m.lathe(x, 0, 0, [(.2, 0), (.2, .14), (.13, .24), (.11, .8), (.07, .95), (.055, top - .2), (.09, top - .15), (.05, top - .05), (.02, top)], s, c); m.ball(x, top + .09, 0, .12, GOLD if style != 'steel' else '#c9d2dc', s, .15, .8)
def fir(m, pts, r, far, bows=(), snow=.8):      # a rope of evergreen, lumpy, snow along its back
    P = np.array(pts, float); n, s = len(P), 7 if not far else 4; V, N, C, I = [], [], [], []; R = np.random.default_rng(4)
    for i, p in enumerate(P):
        d = P[min(n - 1, i + 1)] - P[max(0, i - 1)]; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, [0, 0, 1.0]); u = u / (np.linalg.norm(u) + 1e-9) * (1 if u[1] >= 0 else -1); w = np.cross(d, u); q = r * (.82 + .36 * (i % 2)) * R.uniform(.9, 1.1)
        for j in range(s): a = j / s * 6.283; nn = u * np.cos(a) + w * np.sin(a); V.append(p + nn * q); N.append(nn); g = rgb('#2c5a34') * R.uniform(.75, 1.2); C.append(g + (rgb(SNOW) - g) * np.clip((nn[1] - .35) / .4, 0, 1) * snow)
    for i in range(n - 1):
        for j in range(s): a, b, c, e = i * s + j, i * s + (j + 1) % s, (i + 1) * s + j, (i + 1) * s + (j + 1) % s; I += [a, b, c, b, e, c]
    m.add(V, N, np.array(C), I); [m.bow(*q, 2.2) for q in bows]
def span(name, keep, W, body, strings, style='iron', glow=None, reach=330):
    def f(far): m = M(7); [pole(m, q * W, far, style) for q in (-1, 1) if body is not canopy]; body(m, W, far); return m
    keep(name, f, reach, 0, glow, strings(W))
wire = lambda m, pts, c='#3a4046', r=.014: [m.rod(a, b, r, r, 3, c) for a, b in zip(pts, pts[1:])]


# ---------------------------------------------------------------------------------------------------------------- downtown: gilt bells, a star with rays
def bells(m, W, far):
    L = cat((-W, UP, 0), (W, UP, 0), 1.0, 41 if not far else 17); fir(m, L, .19, far, [(0, UP - 1.0, -.22)]); s = 14 if not far else 8
    for q in (-1, 1):
        ax = np.array([q * .34, -1, 0]); m.lathe(q * .30, UP - 1.12, 0, [(.02, 0), (.20, .05), (.27, .22), (.30, .5), (.40, .78), (.50, .92), (.47, .93), (.36, .8)], s, GOLD, .42, .9, axis=ax); m.ball(q * .30 + q * .33, UP - 1.12 - .98, 0, .1, '#ffe2a0', 8, .9)
bells_s = lambda W: [{'pts': cat((-W, UP + .02, -.2), (W, UP + .02, -.2), 1.0, 25), 'every': .3, 'size': .085, 'scheme': 'warm'}, *[{'pts': [r2((q * .30 + q * .28 + np.cos(a) * .47, UP - 1.12 - .86 + np.cos(a) * .15 * q, np.sin(a) * .47)) for a in np.linspace(0, 6.283, 17)], 'every': .16, 'size': .07, 'scheme': 'gold'} for q in (-1, 1)]]
def starring(m, W, far):
    R, y = .95, UP - .95; wire(m, cat((-W, UP, 0), (W, UP, 0), .12, 5)); m.ring(0, y, 0, 1.28, .035, 28 if not far else 12, GOLD, sides=4)
    for i in range(10): a, b = np.pi / 2 + i * np.pi / 5, np.pi / 2 + (i + 1) * np.pi / 5; ra, rb = (R, R * .42) if i % 2 == 0 else (R * .42, R); p, q = (np.cos(a) * ra, y + np.sin(a) * ra, 0), (np.cos(b) * rb, y + np.sin(b) * rb, 0); [m.quad(p, q, (0, y, z), (0, y, z), '#ffcf5a' if i % 2 else '#ffb93a', .85, both=True) for z in (-.22, .22)]
starring_s = lambda W: [{'pts': CIRC2(1.28, UP - .95), 'every': .15, 'size': .075, 'scheme': 'warm'}] + [{'pts': cat((q * W, UP, 0), (q * 1.3, UP - .75, 0), .55, 13), 'every': .3, 'size': .085, 'scheme': 'warm'} for q in (-1, 1)] + [{'pts': cat((q * W, UP, 0), (q * 1.0, UP - .15, 0), .12, 9), 'every': .3, 'size': .085, 'scheme': 'warm'} for q in (-1, 1)]
CIRC2 = lambda r, y, n=24, x=0, z=0: [r2((x + np.cos(a) * r, y + np.sin(a) * r, z)) for a in np.linspace(0, 6.283, n + 1)]
# ---- the North Shore: plain bulbs, a wide low roof of them between four posts
def canopy(m, W, far):
    for z in (-7, 7): k = len(m.V); pole(m, -W, far); pole(m, W, far); m.V[k:] = [np.array(v) + [0, 0, z] for v in m.V[k:]]
    for q in (-1, 1): wire(m, [(q * W, UP, -7), (q * W, UP, 7)])
canopy_s = lambda W: [{'pts': cat((-W, UP, -7 + i * 3.5), (W, UP, -7 + i * 3.5), .9, 17), 'every': .55, 'size': .125, 'scheme': 'gold' if i % 2 else 'warm'} for i in range(5)] + [{'pts': [[q * W, UP, -7], [q * W, UP, 7]], 'every': .55, 'size': .1, 'scheme': 'warm'} for q in (-1, 1)]
# ---- Uptown: big coloured bulbs in loose swags; paper lanterns
def bulbs(m, W, far): wire(m, [(-W, UP, 0), (W, UP, 0)])
def bulbs_s(W): x = np.linspace(-W, W, 4); return [{'pts': cat((a, UP, 0), (b, UP, 0), .95, 13), 'every': .5, 'size': .15, 'scheme': 'multi'} for a, b in zip(x, x[1:])]
LAN = [(-.74, .26, '#d8342a'), (-.5, .36, '#f0b040'), (-.24, .30, '#2f8fb8'), (0, .42, '#e8622a'), (.26, .3, '#3f9a58'), (.5, .37, '#f4e6c4'), (.75, .27, '#b8407a')]
def lanterns(m, W, far):
    wire(m, cat((-W, UP, 0), (W, UP, 0), .8, 13)); s = 12 if not far else 7
    for x, r, c in LAN:
        y = UP - .8 * (1 - x * x) - r - .16; m.rod((x * W, y + r, 0), (x * W, y + r + .18, 0), .012, .012, 3, '#3a4046'); n = 7 if not far else 4; m.lathe(x * W, y, 0, [(max(.09, r * np.cos(t)) * (1 + (.05 if k % 2 else 0)), r * .92 * np.sin(t)) for k, t in enumerate(np.linspace(-1.4, 1.4, n * 2 - 1))], s, c, .72); m.lathe(x * W, y + r * .9, 0, [(.1, 0), (.1, .05)], 7, '#2a2420'); m.lathe(x * W, y - r * .98, 0, [(.1, 0), (.1, .05)], 7, '#2a2420'); m.rod((x * W, y - r - .02, 0), (x * W, y - r - .3, 0), .025, .01, 4, GOLD)
lanterns_s = lambda W: [{'pts': cat((-W, UP + .03, 0), (W, UP + .03, 0), .8, 13), 'every': .42, 'size': .065, 'scheme': 'warm'}]
# ---- Oakland: snowflakes, blue with gold hearts
def flake(R, x, y, k=6):
    S = []
    for i in range(k):
        a = i / k * 6.283 + np.pi / 2; d = np.array([np.cos(a), np.sin(a)]); at = lambda t, o=0: r2((x + d[0] * R * t - d[1] * o, y + d[1] * R * t + d[0] * o, 0)); S.append({'pts': [at(.12), at(1)], 'every': .115, 'size': .07, 'scheme': 'blue'}); S += [{'pts': [at(t), at(t + L * .72, q * R * L * .72)], 'every': .115, 'size': .06, 'scheme': 'ice'} for t, L in ((.38, .3), (.66, .26)) for q in (-1, 1)]
    return S + [{'pts': CIRC2(R * .2, y, 12, x), 'every': .11, 'size': .075, 'scheme': 'gold'}]
FL = ((0, 1.02, 1.12), (-.56, .62, .95), (.56, .62, .95))
def flakes(m, W, far):
    wire(m, cat((-W, UP, 0), (W, UP, 0), .15, 7))
    for x, R, dy in FL:
        y = UP - dy - .15; m.rod((x * W, UP - .1, 0), (x * W, y + R, 0), .012, .012, 3, '#c9d2dc')
        for i in range(6): a = i / 6 * 6.283 + np.pi / 2; m.rod((x * W, y, 0), (x * W + np.cos(a) * R, y + np.sin(a) * R, 0), .025, .012, 4 if not far else 3, '#dfe8f4')
flakes_s = lambda W: [q for x, R, dy in FL for q in flake(R, x * W, UP - dy - .15)] + [{'pts': cat((-W, UP, 0), (W, UP, 0), .15, 7), 'every': .5, 'size': .075, 'scheme': 'bluegold'}]
# ---- Bates Street: ropes of fir with red bows
def firs(m, W, far):
    for a, b in ((-W, 0), (0, W)): fir(m, cat((a, UP, 0), (b, UP - .1, 0), .85, 23 if not far else 11), .2, far)
    [m.bow(x, UP - .1, -.24, 2.6) for x in (-W, 0, W)]; m.ring(0, UP - .85, 0, .5, .13, 18 if not far else 9, GREEN, lump=.3, sides=6 if not far else 4)
firs_s = lambda W: [{'pts': cat((a, UP + .03, -.2), (b, UP - .07, -.2), .85, 15), 'every': .26, 'size': .075, 'scheme': 'warm'} for a, b in ((-W, 0), (0, W))] + [{'pts': CIRC2(.5, UP - .85, 16, 0, -.13), 'every': .16, 'size': .065, 'scheme': 'warm'}]
# ---- East Carson: neon; then ice; then sweets
def tube(m, pts, c, r=.045): [m.rod(a, b, r, r, 5, c) for a, b in zip(pts, pts[1:])]
def lit(m, k0, g=1): m.K[k0:] = [(round(255 * g), 0, 0, 0)] * (len(m.K) - k0)
WAVE = lambda W, y, amp, n, ph, N=57: [r2((x, y + amp * np.sin(x / W * n * np.pi + ph), 0)) for x in np.linspace(-W + .3, W - .3, N)]
NOTE = [[(0, 0), (0, 1.15), (.62, 1.3), (.62, .15)], [(0, .9), (.62, 1.05)]]
def neon1(m, W, far):
    wire(m, [(-W, UP, 0), (W, UP, 0)]); wire(m, [(-W, UP - 1.3, 0), (W, UP - 1.3, 0)]); k = len(m.V); tube(m, WAVE(W, UP - .65, .42, 4, 0, 57 if not far else 25), '#ff3aa0'); tube(m, WAVE(W, UP - .65, .42, 4, np.pi * .7, 57 if not far else 25), '#2fd8ff'); lit(m, k)
neon1_s = lambda W: [{'pts': WAVE(W, UP - .65, .42, 4, 0), 'every': .09, 'size': .055, 'colors': ['#ff2f98']}, {'pts': WAVE(W, UP - .65, .42, 4, np.pi * .7), 'every': .09, 'size': .055, 'colors': ['#28ccff']}]
def neon2_l(W):
    L = []
    for i, x in enumerate(np.linspace(-W * .62, W * .62, 4)): L += [([r2((x - .3 + a, UP - 1.5 + b, 0)) for a, b in q], ('#ffd23a', '#ff4fb0', '#3fe08a', '#49b8ff')[i]) for q in NOTE] + [([r2((x - .3 + e + np.cos(t) * .16 - .12, UP - 1.5 + h + np.sin(t) * .11, 0)) for t in np.linspace(0, 6.283, 9)], ('#ffd23a', '#ff4fb0', '#3fe08a', '#49b8ff')[i]) for e, h in ((0, 0), (.62, .15))]
    return L + [([r2((x, UP - .05 - .16 * abs((x * 1.6) % 2 - 1), 0)) for x in np.linspace(-W, W, 41)], '#8a6cff')]
def neon2(m, W, far): wire(m, [(-W, UP, 0), (W, UP, 0)]); k = len(m.V); [tube(m, p, c, .04) for p, c in neon2_l(W)]; lit(m, k)
neon2_s = lambda W: [{'pts': p, 'every': .09, 'size': .05, 'colors': [c]} for p, c in neon2_l(W)]
def ice(m, W, far): wire(m, cat((-W, UP, 0), (W, UP, 0), .35, 9))
def ice_s(W): L = cat((-W, UP, 0), (W, UP, 0), .35, 45); return [{'pts': L, 'every': .28, 'size': .075, 'scheme': 'ice'}] + [{'pts': [p, [p[0], round(p[1] - .35 - 1.25 * abs(np.sin(i * 2.3)) * (.55 + .45 * np.cos(p[0] / W * 1.4)), 2), 0]], 'every': .17, 'size': .065, 'scheme': 'blue' if i % 5 == 2 else 'ice'} for i, p in enumerate(L) if i % 2 == 0]
def cane(m, x, y, q, k, far): P_ = [(0, i / 9 * 1.15) for i in range(10)] + [(q * (.24 - .24 * np.cos(a)), 1.15 + .24 * np.sin(a)) for a in np.linspace(.35, 3.3, 8)]; [m.rod((x + a[0] * k, y + a[1] * k, 0), (x + b[0] * k, y + b[1] * k, 0), .065 * k, .065 * k, 7 if not far else 4, '#d0202c' if i % 2 else '#fbf6ee') for i, (a, b) in enumerate(zip(P_, P_[1:]))]
def candy(m, W, far):
    wire(m, cat((-W, UP, 0), (W, UP, 0), .5, 11)); cane(m, -.12, UP - 2.05, -1, 1.15, far); cane(m, .12, UP - 2.05, 1, 1.15, far); m.bow(0, UP - 1.45, -.12, 1.8); k0 = len(m.K)
    for x, c in ((-.62, '#1f9a4a'), (-.33, '#d0202c'), (.33, '#1f9a4a'), (.62, '#d0202c')):      # round sweets, a swirl on each
        y = UP - .5 * (1 - x * x) - .62; R = .42
        for i in range(12): a, b = i / 12 * 6.283, (i + 1) / 12 * 6.283; [m.quad((x * W + np.cos(a) * R, y + np.sin(a) * R, z * .5), (x * W + np.cos(b) * R, y + np.sin(b) * R, z * .5), (x * W, y, z), (x * W, y, z), c if i % 2 else '#fff6ea', .45, both=True) for z in (-.12, .12)]
        for q in (-1, 1): m.quad((x * W + q * (R + .3), y + .2, 0), (x * W + q * (R + .3), y - .2, 0), (x * W + q * R, y, 0), (x * W + q * R, y, 0), c, .3, both=True)
candy_s = lambda W: [{'pts': cat((-W, UP, 0), (W, UP, 0), .5, 13), 'every': .3, 'size': .085, 'scheme': 'redgreen'}] + [{'pts': CIRC2(.45, UP - .5 * (1 - x * x) - .62, 16, x * W), 'every': .15, 'size': .06, 'scheme': 'candy'} for x in (-.62, -.33, .33, .62)]


# ---------------------------------------------------------------------------------------------------------------- by the road, once each
def flame(m, x, z, y, r, h, s, R):
    for i in range(14): a = i * 2.4; d = r * .75 * np.sqrt(i / 14); k = (1 - d / r) * .9 + .3; m.lathe(x + np.cos(a) * d, y, z + np.sin(a) * d, [(r * .34 * k, 0, '#ff5a14'), (r * .38 * k, h * .18 * k, '#ff8a1e'), (r * .24 * k, h * .5 * k, '#ffb83a'), (.01, h * k * R.uniform(.85, 1.15), '#ffe68a')], s, '#ff8a2a', 1)
def bonfire(far):      # logs stacked like a tent, a fire a man high, a ring of stones, stumps to sit on
    m = M(60); s = 6 if not far else 4; m.lathe(0, -.06, 0, [(2.6, 0, '#8a8f9a'), (2.2, .08, '#5b4a40'), (.01, .1, '#2a201a')], 20 if not far else 10, '#5b4a40'); [m.rod((np.cos(a) * 1.35, 0, np.sin(a) * 1.35), (np.cos(a) * .18, 1.9, np.sin(a) * .18), .13, .09, s + 1, '#4a3324') for a in np.linspace(0, 6.283, 9)[:-1]]; flame(m, 0, 0, .1, 1.05, 3.1, s, m.R)
    for i in range(16 if not far else 8): a = i / (16 if not far else 8) * 6.283; m.ball(np.cos(a) * 1.95, .08, np.sin(a) * 1.95, .24, '#8d8f98', 7 if not far else 5, sy=.7)
    for a in (.4, 1.7, 2.9, 4.4, 5.5): m.lathe(np.cos(a) * 4.0, 0, np.sin(a) * 4.0, [(.34, 0), (.3, .48), (.01, .5)], 9 if not far else 6, '#7a5a3e')
    return m
def glassstall(far):      # a flower seller's glasshouse: white bars, warm inside, shelves of poinsettias and small firs, snow on its ridge
    m = M(61); W, D, H = 4.6, 3.2, 2.3; b = '#f1eee4'; m.box(0, 0, 0, W, .5, D, '#7d8f86'); m.box(0, .5, 0, W + .1, .06, D + .1, b); q = lambda a, b_, c, d, g=.42: m.quad(a, b_, c, d, '#ffdf9a', g, .5, both=True)
    for z in (-1, 1): [m.box(x, .5, z * D / 2, .07, H - .5, .07, b) for x in np.linspace(-W / 2, W / 2, 8)]; m.box(0, H, z * D / 2, W + .1, .09, .1, b); m.box(0, 1.35, z * D / 2, W, .05, .05, b)
    for x in (-1, 1): [m.box(x * W / 2, .5, z, .07, H - .5 + (1.1 * (1 - abs(z) / (D / 2))), .07, b) for z in np.linspace(-D / 2, D / 2, 6)]
    for z in (-1, 1):
        for x in np.linspace(-W / 2, W / 2, 8): m.rod((x, H, z * D / 2), (x, H + 1.15, 0), .035, .035, 4, b)
        m.quad((-W / 2, H + .75, z * .62), (W / 2, H + .75, z * .62), (W / 2, H + 1.2, 0), (-W / 2, H + 1.2, 0), SNOW, both=True)
    m.box(0, H + 1.12, 0, W + .2, .12, .2, SNOW); m.box(0, .58, .2, W - .3, .03, D - .5, '#ffc97a', glow=.8); q((-W / 2 + .1, .56, D / 2 - .1), (-W / 2 + .1, H, D / 2 - .1), (W / 2 - .1, H, D / 2 - .1), (W / 2 - .1, .56, D / 2 - .1), .6)
    if not far or 1:
        for k in range(3):
            for i in range(9 if not far else 5): x = -W / 2 + .35 + i * (W - .7) / (8 if not far else 4); z = -D / 2 + .32 + k * .5; y = .62 + k * .36; m.lathe(x, y, z, [(.10, 0), (.13, .2)], 6, '#b5673e'); m.lathe(x, y + .2, z, [(.24, 0), (.2, .1), (.02, .22)], 7 if not far else 4, [RED, '#f7efe2', '#e2557a', RED][(i + k) % 4], .25)
        for x in (-W / 2 - .55, W / 2 + .55): m.box(x, 0, -D / 2 + .3, .5, .4, .5, '#5b3a22'); m.lathe(x, .4, -D / 2 + .3, [(.42, 0), (.02, 1.3)], 9, '#28502f')
    m.box(0, H + .1, -D / 2 - .1, 2.2, .42, .05, '#1f4a3c'); [m.box(x, H + .25, -D / 2 - .14, .32, .11, .02, '#f0dca8', glow=.5) for x in (-.7, -.24, .24, .7)]; return m.shade(1.0, .85)
def lanternwall(L=16, H=4.6):      # a frame of timber hung with rows of paper lanterns, all alight, a bench before it
    COLS = ['#ff7a3a', '#ffb23a', '#ff4a4a', '#ffd98a', '#ff8fa8', '#ffc46a']
    def f(far):
        m = M(62); [m.box(x, 0, 0, .2, H + .3, .2, '#4a3426', snow=.05) for x in np.linspace(-L / 2, L / 2, 5)]; [m.box(0, y, 0, L + .4, .12, .14, '#4a3426', snow=.04 if y > 4 else 0) for y in (H, H * .68, H * .36)]; s = 9 if not far else 5; n = int(L / .82)
        for r, y in enumerate((H, H * .68, H * .36)):
            for i in range(n):
                x = -L / 2 + (i + .5 + .25 * (r % 2)) * L / n; k = .27 + .05 * ((i * 7 + r * 3) % 3); yy = y - .12 - k - .12 * ((i * 5 + r) % 3) / 2; c = COLS[(i * 5 + r * 7 + i // 3) % 6]
                if (i * 3 + r) % 4: m.lathe(x, yy, 0, [(k * .42, -k * .95), (k * .95, -k * .38), (k * .95, k * .38), (k * .42, k * .95)], s, c, .85)
                else: m.lathe(x, yy, 0, [(k * .72, -k * 1.15), (k * .76, 0), (k * .72, k * 1.15)], s, c, .85)
                m.lathe(x, yy + k * .95, 0, [(k * .4, 0), (k * .4, .05)], 5, '#2a201a')
        m.box(0, .42, -1.5, 3.2, .08, .5, '#7a5a3e', snow=.03); [m.box(x, 0, -1.5, .12, .42, .42, '#4a3426') for x in (-1.3, 1.3)]; return m
    return f
def millhall(far):      # a mill at work across the yard: a long dark shed, its doors and roof lights the colour of the melt
    m = M(63); L, D, H = 62, 20, 13; dk, rust = '#2f3338', '#4a3a34'; m.box(0, 0, 0, L, H, D, dk)
    for i in range(9): x = -L / 2 + 3.4 + i * 6.9; m.box(x - 3.3, 0, -D / 2 - .15, .5, H, .5, rust); m.quad((x - 2.6, .1, -D / 2 - .06), (x - 2.6, 5.4 if i % 3 else 8.6, -D / 2 - .06), (x + 2.6, 5.4 if i % 3 else 8.6, -D / 2 - .06), (x + 2.6, .1, -D / 2 - .06), '#ff7a24' if i % 3 else '#ffae4a', 1 if i % 3 != 1 else .55, both=True) if i % 4 != 2 else None; m.quad((x - 2.8, 10, -D / 2 - .06), (x - 2.8, 11.9, -D / 2 - .06), (x + 2.8, 11.9, -D / 2 - .06), (x + 2.8, 10, -D / 2 - .06), '#ffb464', .7, both=True); [m.box(x + d, 9.9, -D / 2 - .1, .12, 2.1, .12, dk) for d in (-1.4, 0, 1.4)]
    for q in (-1, 1): m.quad((-L / 2 - .5, H, q * (D / 2 + .5)), (L / 2 + .5, H, q * (D / 2 + .5)), (L / 2 + .5, H + 3.4, q * 2.2), (-L / 2 - .5, H + 3.4, q * 2.2), '#d9e0ea', both=True); m.quad((-L / 2, H + 3.4, q * 2.2), (L / 2, H + 3.4, q * 2.2), (L / 2, H + 5, q * 2.2), (-L / 2, H + 5, q * 2.2), '#ff9438', .9, both=True); m.quad((-L / 2 - .3, H + 5, q * 2.6), (L / 2 + .3, H + 5, q * 2.6), (L / 2 + .3, H + 6, 0), (-L / 2 - .3, H + 6, 0), '#d9e0ea', both=True)
    for x in (-L / 2, L / 2): m.add([(x, H, -D / 2), (x, H, D / 2), (x, H + 4.4, 0)], [(np.sign(x), 0, 0)] * 3, rgb(dk), [0, 1, 2, 0, 2, 1])
    for x in (-22, -4, 15): m.lathe(x, H + 1, 5, [(1.4, 0), (1.15, 24), (1.3, 24.2), (1.2, 25)], 14 if not far else 8, '#5a4038'); m.lathe(x, H + 20, 5, [(1.32, 0), (1.3, .5)], 14 if not far else 8, '#ff5a2a', .8)
    return m
def baubles(far):      # five glass balls by a small fir, the largest no higher than a knee and a half; smooth
    m = M(64); s = 18 if not far else 9; m.lathe(0, -.03, 0, [(1.5, 0), (1.1, .09), (.01, .15)], 16, SNOW)
    for x, z, r, c in ((-.5, -.2, .46, '#b8141f'), (.42, -.28, .38, '#d8a63a'), (.05, .3, .42, '#1f5a9a'), (-.05, -.62, .26, '#dfe6f0'), (.72, .22, .28, '#1f7a4a')): m.ball(x, r + .08, z, r, c, s, .05, 1); m.lathe(x, r * 2 + .06, z, [(.07, 0), (.07, .07), (.01, .08)], 8, GOLD, .1, .8); m.ring(x, r * 2 + .18, z, .05, .012, 8, GOLD, sides=3)
    return m
def chair(far):      # a kitchen chair keeps the place somebody dug out: the oldest law in the city
    m = M(65); c = '#c9c2a8'; [m.rod((x * .2, 0, z * .2), (x * .185, .45, z * .185), .018, .018, 5, '#b9c0c8') for x in (-1, 1) for z in (-1, 1)]; m.box(0, .45, 0, .44, .05, .43, '#c8382e', gloss=.5); m.box(0, .5, 0, .4, .05, .38, SNOW)
    for x in (-1, 1): m.rod((x * .19, .46, .2), (x * .19, .98, .27), .018, .018, 5, '#b9c0c8')
    m.box(0, .72, .245, .4, .26, .035, '#c8382e', gloss=.5); m.box(0, .98, .26, .42, .035, .06, SNOW); return m
def dugout(far):      # the space itself: a car's length of bare road between two banks of shovelled snow, the shovel in one
    m = M(66); m.quad((-1.05, .02, -2.7), (1.05, .02, -2.7), (1.05, .02, 2.7), (-1.05, .02, 2.7), '#3f4246', 0, .4, both=True)
    for z in (-3.2, 3.2): [m.lathe(x, -.05, z + .2 * np.sin(x * 5), [(.75, 0, '#d9e0ea'), (.55, .3, SNOW), (.25, .52, SNOW), (.01, .58, SNOW)], 11 if not far else 6, SNOW) for x in (-.7, 0, .7)]
    m.rod((.35, .3, 3.1), (.55, 1.5, 3.35), .02, .02, 5, '#b98a52'); m.box(.33, .28, 3.05, .3, .32, .04, '#2f6ad0'); return m
def cookies(far):      # a cookie table, as at every wedding here: tiers, plates, more than anyone can eat
    m = M(67); s = 12 if not far else 6; m.box(0, .72, 0, 2.6, .05, .9, '#f7f2e8'); m.box(0, .12, 0, 2.56, .6, .86, '#f4efe4'); m.box(0, .3, -.44, 2.58, .1, .02, RED); K_ = ['#c98a4a', '#8a5230', '#f0dcae', '#d8a05a', '#e8b8b8', '#7a4a2a', '#f7f0e4']
    for x, z, n in ((-.95, 0, 3), (-.32, .12, 2), (.3, -.05, 3), (.95, .08, 2)):
        for t in range(n): r = .28 - .07 * t; y = .78 + t * .2; m.lathe(x, y, z, [(r, 0), (r, .015), (.02, .02)], s, '#f4f6fa', 0, .5); m.lathe(x, y, z, [(.02, 0), (.02, .2)], 5, GOLD); [m.ball(x + np.cos(a) * r * .72, y + .045, z + np.sin(a) * r * .72, .055, K_[int(i * 3 + t + n * x) % 7], 5 if not far else 4, sy=.55) for i, a in enumerate(np.linspace(0, 6.283, int(9 - 2 * t) + 1)[:-1])]
    for q in (-1, 1): m.rod((q * 1.35, 0, .5), (q * 1.35, 2.3, .5), .035, .035, 6, '#8a5a36')
    m.quad((-1.5, 2.2, -.5), (1.5, 2.2, -.5), (1.5, 2.55, .6), (-1.5, 2.55, .6), RED, both=True); m.quad((-1.5, 2.24, -.5), (1.5, 2.24, -.5), (1.5, 2.6, .6), (-1.5, 2.6, .6), SNOW, both=True); return m
def pickle(far):      # the glass pickle everyone looks for in the tree
    B = Blob(.1).limb([(0, -.55, 0, .16), (.05, -.2, 0, .25), (.02, .25, 0, .24), (-.05, .55, 0, .14)]); m = put(M(68), B.mesh(.07 if not far else .13, .02, 6), ['#3f9a2a'], 0, 0, .55, .9); m.lathe(-.06, .66, 0, [(.07, 0), (.07, .08), (.01, .1)], 8, GOLD, .2, .8); return m
def busstop(far):      # three snowmen wait for a bus: tallest first
    m = M(69); m.rod((1.9, 0, .3), (1.9, 2.7, .3), .04, .04, 6, '#5d666c'); m.lathe(1.9, 2.75, .26, [(.3, 0), (.3, .05), (.005, .055)], 16 if not far else 8, '#1f4f8a', .15, axis=(0, 0, -1)); m.box(1.9, 2.7, .2, .3, .14, .02, '#f7f5f0', glow=.5); s = 14 if not far else 7
    for i, (x, k, hat, sc) in enumerate(((1.1, 1.12, '#22252a', '#2f6ad0'), (.05, .92, '#7a1a22', '#e0b04a'), (-.85, .66, '#1f6b3a', '#c8202a'))):
        for r, y in ((.42, .36), (.31, .92), (.22, 1.36)): m.ball(x, y * k, 0, r * k, '#f2f5fb', s)
        m.lathe(x, 1.52 * k, 0, [(.23 * k, 0), (.22 * k, .1 * k), (.12 * k, .26 * k), (.02, .3 * k)], s, hat); m.ball(x, 1.86 * k, 0, .07 * k, SNOW, 7); m.lathe(x, 1.15 * k, 0, [(.22 * k, -.04), (.28 * k, 0), (.22 * k, .07 * k)], s, sc); m.box(x + .12 * k, .82 * k, -.26 * k, .1 * k, .34 * k, .04, sc); m.rod((x, 1.36 * k, -.2 * k), (x + .16 * k, 1.34 * k, -.44 * k), .035 * k, .005, 5, '#e07a28'); [m.ball(x + q * .08 * k, 1.43 * k, -.2 * k, .026 * k, '#17181a', 5) for q in (-1, 1)]; [m.rod((x + q * .26 * k, .98 * k, 0), (x + q * .5 * k, .72 * k, -.18 * k), .02, .012, 4, '#5b4332') for q in (-1, 1)]
    m.box(.05, 0, -.42, .3, .38, .16, '#7a4a30'); m.rod((-.08, .38, -.42), (.18, .38, -.42), .015, .015, 4, '#3a2a20'); return m
def bus_dino():
    B = Blob(.9); B.ball((0, 4.0, .6), (1.75, 1.7, 2.9)).ball((0, 3.9, 2.4), (1.5, 1.45, 1.9)).limb([(0, 4.6, -1.4, 1.25), (0, 5.9, -2.9, .86), (0, 7.7, -3.7, .66), (0, 9.4, -3.9, .56), (0, 10.3, -4.0, .56)]).limb([(0, 3.7, 3.6, 1.1), (0, 3.0, 5.6, .7), (.4, 2.0, 7.6, .42), (1.0, 1.4, 9.2, .22), (1.7, 1.5, 10.2, .08)]); B.both(lambda q: B.limb([(q * 1.05, 3.4, -.9, .85), (q * 1.15, 1.7, -1.0, .6), (q * 1.15, .35, -1.05, .58)]).limb([(q * 1.05, 3.3, 2.6, .95), (q * 1.15, 1.7, 2.7, .64), (q * 1.15, .35, 2.6, .6)])); return B
def dino(far):      # a gentle, long-necked giant of bronze-green, a smile, a scarf as long as a bus
    m = put(M(70), bus_dino().mesh(.44 if not far else .75), ['#4f8a78'], .0, .8); H = Blob(.35).ball((0, 10.75, -4.35), (.66, .6, .85)).limb([(0, 10.55, -4.9, .5), (0, 10.42, -5.6, .42)]).ball((0, 10.3, -5.75), (.5, .34, .4)); put(m, H.mesh(.19 if not far else .34), ['#4f8a78'], .0, .8); s = 12 if not far else 7
    for q in (-1, 1): m.ball(q * .52, 11.0, -4.75, .19, '#fbf8ee', s); m.ball(q * .6, 11.02, -4.86, .115, '#101216', s, 0, .95); m.ball(q * .2, 10.58, -6.12, .05, '#23302c', 6); [m.ball(q * (1.15 + a), .22, z - .58, .17, '#e9e2cc', 7) for z in (-1.05, 2.6) for a in (-.32, 0, .32)]
    A = [(np.sin(t) * .56, 10.32 - .10 * np.cos(t * 1.0) + .16 * (abs(t) / 1.5) ** 2, -5.68 - .5 * np.cos(t)) for t in np.linspace(-1.35, 1.35, 13)]; [m.rod(a, b, .028, .028, 4, '#23302c') for a, b in zip(A, A[1:])]
    for i in range(9 if not far else 5): t = i / (8 if not far else 4); m.ball(.95 * np.sin(i * 2.4), 5.5 - t * .3 - .25 * abs(np.sin(i * 2.4)), -.6 + t * 3.8, .16 + .08 * (i % 3), '#7fb89a', 7, sy=.5)
    for k in range(3): m.ring(0, 6.35 + k * .52, -3.05 - k * .22, .98 - .05 * k, .33, 30 if not far else 14, ['#c8202a', '#f4efe2', '#c8202a'][k], axis=(0, .9, -.42), sides=9 if not far else 5)
    for i in range(9): c = ['#c8202a', '#f4efe2'][i % 2]; m.box(.78 + .05 * np.sin(i * .9), 6.0 - (i + 1) * .5, -3.98 + .03 * i, .95, .51, .16, c, .25)
    if not far: [m.rod((.4 + i * .19, 1.5, -3.75 + .05 * i), (.4 + i * .19, 1.12, -3.75 + .05 * i), .03, .02, 4, '#f4efe2') for i in range(5)]
    return m
def dino_s():      # its back and neck drawn in small lights
    return [{'pts': [r2((0, y, z)) for y, z in ((1.75, 10.1), (1.75, 9.1), (2.5, 7.5), (3.75, 5.6), (4.85, 3.9), (5.45, 2.4), (5.78, .6), (5.85, -.9), (6.25, -2.1), (7.9, -3.0), (9.5, -3.3), (10.9, -3.55))], 'every': .24, 'size': .1}]


def more(keep):
    for n, body, st, style, Ws in (('ov_bells', bells, bells_s, 'iron', (6.4, 7.8)), ('ov_star', starring, starring_s, 'iron', (6.4, 7.8)), ('ov_canopy', canopy, canopy_s, 'steel', (6.4,)), ('ov_bulbs', bulbs, bulbs_s, 'wood', (6.4,)), ('ov_lanterns', lanterns, lanterns_s, 'wood', (6.4,)), ('ov_flakes', flakes, flakes_s, 'blue', (6.4, 7.4)), ('ov_firs', firs, firs_s, 'wood', (5.6, 6.6)), ('ov_neon1', neon1, neon1_s, 'steel', (7.4,)), ('ov_neon2', neon2, neon2_s, 'steel', (7.4,)), ('ov_ice', ice, ice_s, 'blue', (7.4,)), ('ov_candy', candy, candy_s, 'iron', (7.4,))):
        for W in Ws: span(f'{n}{round(W * 10)}', keep, W, body, st, style, [13, {'ov_ice': '#bcd8ff', 'ov_flakes': '#a8c4ff', 'ov_neon1': '#ff90d0', 'ov_neon2': '#c0b0ff', 'ov_candy': '#ffc0a0'}.get(n, '#ffd49a'), .75])
    keep('ln_bonfire', bonfire, 400, 0, [24, '#ff9a48', 2.2]); keep('ln_glass', glassstall, 260, .5, [11, '#ffd08a', 1.3], [{'pts': [[-2.4, 2.4, -1.75], [2.4, 2.4, -1.75]], 'every': .2, 'size': .07, 'sag': .1}, {'pts': [[-2.3, 3.55, 0], [2.3, 3.55, 0]], 'every': .25, 'size': .07}]); keep('ln_wall', lanternwall(), 300, 0, [14, '#ffa85a', 1.5]); keep('ln_mill', millhall, 900, 0, [46, '#ff8a3a', 1.0])
    keep('ln_baubles', baubles, 160, .6, [4, '#ffd9a0', .4]); keep('chair', chair, 110, .8); keep('dugout', dugout, 130, 0); keep('cookies', cookies, 130, .7, [6, '#ffd49a', .9], [{'pts': [[-1.5, 2.2, -.52], [1.5, 2.2, -.52]], 'every': .18, 'size': .06, 'sag': .1}]); keep('pickle', pickle, 90, 0); keep('snowbus', busstop, 150, .6); keep('dino', dino, 420, .5, [12, '#ffd9a0', .9], dino_s())
