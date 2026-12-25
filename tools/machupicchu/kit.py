#!/usr/bin/env python3
"""[machupicchu treatment, 25 Dec 2026] What stands beside the road to Machu Picchu.
1. A street kit (js/world/toolbox/roadside/road-kit.js, every thing in one draw): the railway town's narrow hostels with lit windows and timber balconies, its station, food stalls under steam, lamps, luggage; round granite boulders, numbered bend stones,
   an orchid wall, bananas on a cart, a fallen giant full of bromeliads, a lookout of poles, resting hikers' packs, the llama that will not move.      → models/machupicchu/street.json
2. The train and the steel bridge, placed models.      → models/machupicchu/line.json
  python3 tools/machupicchu/kit.py [-v]      A model's front is −z; y up; metres; a house's front wall stands on its own origin and it runs back from there. Lettering is plain words; no real firm's."""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, face, tint
from kit import lump, cards, mix, hexed, pack
P = lambda *a: os.path.join(ROOT, *a); N = lambda far, a, b: b if far else a
EXTRA, REACH, FOOT = {}, {}, {}
WOOD, WOODD, IRON, TIN, STONE, STONED, STONEL, WARM, GLASS = '#7a5534', '#553a24', '#2f3436', '#9aa3a3', '#a29c8e', '#7d786c', '#c4bdac', '#ffc877', '#2a3338'
MOSS, MOSSL, FERN = '#456028', '#6d8a3a', '#4e7430'


def whole(m):      # a face folded to a line has no normal, and the engine draws it as a white glare: it goes
    V, Q = np.array(m.V, float), np.array(m.I).reshape(-1, 3); n = np.cross(V[Q[:, 1]] - V[Q[:, 0]], V[Q[:, 2]] - V[Q[:, 0]]); l = np.linalg.norm(n, axis=1); N_ = np.array(m.N, float); bad = np.linalg.norm(N_, axis=1) < .5
    for t, k in zip(Q, n / (l[:, None] + 1e-12)):
        for i in t:
            if bad[i]: N_[i] = k
    m.N = [q for q in N_]; m.I = Q[l > 1e-9].ravel().tolist(); return m


def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = lambda far: whole(fn(far)); REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def window(m, x, y, z, w, h, frame, lit, far, shutter=None):
    m.box(x, y - .06, z - .02, w + .22, h + .16, .10, frame); face(m, x - w / 2, x + w / 2, y, y + h, z - .08, WARM if lit else GLASS, .8 if lit else 0, .4)
    if not far: m.box(x, y, z - .10, .05, h, .03, frame); m.box(x, y + h * .5, z - .10, w, .05, .03, frame); m.box(x, y - .14, z - .10, w + .36, .09, .22, tint(frame, .9))
    if shutter and not far: [m.box(x + e * (w / 2 + .24), y - .02, z - .06, .34, h + .06, .05, shutter) for e in (-1, 1)]


# ------------------------------------------------------------------------------------------------ the town
CASAS = (      # width, depth, storeys, wall, trim, balcony on storeys, ground floor: r restaurant s shop h hostel door, its word
    (6.8, 9, 3, '#e4d3b2', '#6b3f2a', (1, 2), 'r', 'CAFÉ'), (5.6, 8, 4, '#c8744a', '#efe2c8', (2,), 'h', 'HOSTAL'), (7.6, 9, 3, '#7fa3a0', '#f0e6d2', (1,), 's', 'TEJIDOS'), (6.2, 8, 4, '#ece2cf', '#3f6b5c', (1, 2, 3), 'r', 'PIZZA Y SOPA'),
    (5.2, 8, 3, '#d9a441', '#5a3a26', (1,), 's', 'PAN'), (8.4, 10, 4, '#b9593f', '#f0e2c6', (1, 3), 'h', 'HOSPEDAJE'), (6.0, 9, 3, '#dfe0d2', '#2f5a7a', (2,), 'r', 'TRUCHA'), (7.0, 9, 4, '#e0b58a', '#6a2f28', (1, 2), 's', 'BOTAS Y PONCHOS'))
def casa(k):
    w, d, st, wall, trim, bal, kind, word = CASAS[k]
    def f(far):
        m = M(50 + k); g = np.random.default_rng(k + 3); H, H0 = 2.75, 3.1; top = H0 + (st - 1) * H; m.box(0, -3, d / 2, w, 3.02, d, STONED); m.box(0, 0, d / 2, w, top, d, wall); m.box(0, 0, -.03, w, .62, .10, tint(wall, .62))
        for e in (-1, 1): m.box(e * (w / 2 - .14), .62, -.03, .28, top - .62, .10, tint(wall, .90))
        for s in range(1, st): m.box(0, H0 + (s - 1) * H - .10, -.05, w, .18, .16, tint(trim, .95))
        # ground floor: wide and lit
        if kind == 'r': face(m, -w * .40, w * .20, .62, 2.45, -.07, WARM, .75); [m.box(x, .1, -.10, .10, 2.5, .10, trim) for x in np.linspace(-w * .42, w * .22, 4)]; m.box(w * .34, 0, -.08, .95, 2.25, .10, trim); face(m, w * .34 - .33, w * .34 + .33, .9, 2.0, -.14, WARM, .7)
        elif kind == 's': face(m, -w * .42, w * .42, .5, 2.5, -.07, WARM, .62); [m.box(x, .0, -.10, .14, 2.7, .12, trim) for x in (-w * .44, 0, w * .44)]
        else: m.box(0, 0, -.08, 1.7, 2.5, .10, trim); face(m, -.62, .62, .1, 2.2, -.14, WARM, .7); [window(m, e * w * .34, 1.0, 0, .9, 1.2, trim, k % 2 == 0, far) for e in (-1, 1)]
        if kind == 's' and not far:
            for i in range(7): x = -w * .38 + i * w * .125; c = ('#c8285a', '#e8a21f', '#2f8f6a', '#3a4fa0', '#e2552a', '#f0e6d2', '#7a3a8f')[(i + k) % 7]; m.box(x, 1.05, -.18, .42, 1.25, .06, c); m.box(x, 1.4, -.22, .42, .12, .03, '#f0e6d2')
        # an awning of corrugated sheet or cloth
        c = ('#8f3a2c', '#3f6b5c', TIN, '#c8902f')[k % 4]; n = N(far, 9, 1)
        for i in range(n): a, b = -w * .46 + w * .92 * i / n, -w * .46 + w * .92 * (i + 1) / n; m.quad((a, 2.95, -.05), (b, 2.95, -.05), (b, 2.58, -1.35), (a, 2.58, -1.35), tint(c, 1.06 if i % 2 else .92), both=True)
        if not far: [m.rod((e * w * .42, 2.60, -1.30), (e * w * .42, 2.05, -.06), .025, .025, 4, IRON) for e in (-1, 1)]
        if far: face(m, -w * .3, w * .3, 2.98, 3.12, -.16, trim)
        else: m.box(0, 2.98, -.12, min(w * .86, .34 * len(word) + .5), .46, .08, tint(trim, .8)); write(m, word, 0, 3.05, -.17, .30, '#f4ead2', .35, most=w * .78)
        for s in range(1, st):
            y = H0 + (s - 1) * H + .72; nn = 3 if w > 6.4 else 2
            for i in range(nn): x = (i - (nn - 1) / 2) * w / nn * .96; lit = (i * 3 + s * 5 + k * 7) % 5 < 2; tall = s in bal; window(m, x, y - (.55 if tall else 0), 0, .92, 1.75 if tall else 1.25, trim, lit, far, None if tall else tint(trim, 1.1) if k % 3 else None)
            if s in bal:
                b = y - .72; m.box(0, b, -.62, w * .94, .12, 1.2, WOODD); m.box(0, b + 1.02, -1.18, w * .94, .09, .09, WOOD)
                for x in np.linspace(-w * .46, w * .46, N(far, int(w * 2.6), 4)): m.box(x, b + .12, -1.18, .06, .92, .05, WOOD)
                for e in (-1, 1): m.box(e * w * .46, b + .12, -.6, .05, .9, 1.1, WOOD); m.box(e * w * .46, b + .1, -1.16, .11, H - .1, .11, WOODD)
                if not far:
                    for i in range(3): x = (i - 1) * w * .29; m.box(x, b + .62, -1.32, .85, .22, .22, '#8a4a30'); [m.ball(x + (j - 1.5) * .2, b + .92, -1.32, .14, (FERN, '#d8325a', '#e8b72c', FERN)[(j + i + k) % 4], 5) for j in range(4)]
        # above: a tin roof, or the next floor begun and left, its rods in the air
        if k % 3 == 1:
            m.box(0, top, d / 2, w + .1, .18, d + .1, STONE)
            for x, z in ((-w / 2 + .3, .3), (w / 2 - .3, .3), (0, .3), (-w / 2 + .3, d - .3), (w / 2 - .3, d - .3)): m.box(x, top, z, .32, 1.1, .32, STONE); not far and [m.rod((x + a, top + 1.0, z + b), (x + a * 1.4, top + 1.9, z + b * 1.3), .015, .015, 3, '#7a4a30') for a, b in ((-.1, -.1), (.1, .1), (.1, -.1))]
            m.box(w * .2, top + .18, d * .62, 1.5, 1.7, 1.5, '#2f4f6a'); not far and [m.box(-w * .2 + i * .5, top + .9, 1.6, .36, .7, .03, ('#f0e6d2', '#c8285a', '#3a4fa0')[i]) for i in range(3)]
        else:
            o, r = .55, 1.25; n = N(far, 12, 1); c = ('#8e4d38', '#8c9694', '#7a5040')[k % 3 if k % 3 != 1 else 0]
            for sd, (za, zb) in ((0, (-o, d / 2)), (1, (d + o, d / 2))):
                for i in range(n): a, b = -w / 2 - .25 + (w + .5) * i / n, -w / 2 - .25 + (w + .5) * (i + 1) / n; q = ((a, top - .12, za), (b, top - .12, za), (b, top + r, zb), (a, top + r, zb)); q = q if sd == 0 else (q[1], q[0], q[3], q[2]); q = q[::-1]; m.quad(*q, tint(c, 1.05 if i % 2 else .9), both=True)
            for e in (-1, 1): m.quad((e * w / 2, top, 0), (e * w / 2, top, d), (e * w / 2, top + r - .1, d / 2 + .05), (e * w / 2, top + r - .1, d / 2 - .05), wall, both=True)
        for e in (-1, 1):      # the sides are seen too: small windows
            for s in range(1, st): y = H0 + (s - 1) * H + .8; z = d * (.3 + .4 * ((s + k) % 2)); m.box(e * (w / 2 + .02), y, z, .06, 1.1, .8, trim); m.box(e * (w / 2 + .05), y + .08, z, .04, .94, .64, WARM if (s + k) % 3 == 0 else GLASS, glow=.7 if (s + k) % 3 == 0 else 0)
        return m
    return f
for k in range(8): thing(f'casa{k}', 1400, .3)(casa(k))


@thing('estacion', 1600, .3)
def estacion(far):      # the station: a long low hall in cream and green, a canopy over the platform on iron brackets, a clock, its name
    m = M(71); W, D, H = 22., 7., 4.2; m.box(0, -3, D / 2 - 1.7, W + 2, 3.55, D + 4.6, STONE); y = .55; m.box(0, y, D / 2, W, H, D, '#e9ddbf'); m.box(0, y, -.04, W, .9, .12, '#3f6b5c'); r = 2.3
    for sd in (0, 1):
        za, zb = (-.7, D / 2) if sd == 0 else (D + .7, D / 2); n = N(far, 30, 1)
        for i in range(n): a, b = -W / 2 - .5 + (W + 1) * i / n, -W / 2 - .5 + (W + 1) * (i + 1) / n; q = ((a, y + H - .1, za), (b, y + H - .1, za), (b, y + H + r, zb), (a, y + H + r, zb)); q = q if sd == 0 else (q[1], q[0], q[3], q[2]); m.quad(*q[::-1], tint('#8e4030', 1.05 if i % 2 else .9), both=True)
    for e in (-1, 1): m.quad((e * W / 2, y + H, 0), (e * W / 2, y + H, D), (e * W / 2, y + H + r - .1, D / 2 + .05), (e * W / 2, y + H + r - .1, D / 2 - .05), '#e9ddbf', both=True)
    for i, x in enumerate(np.linspace(-W * .43, W * .43, 8)): (m.box(x, y, -.08, 1.35, 2.7, .10, '#3f6b5c'), face(m, x - .5, x + .5, y + .9, y + 2.4, -.15, WARM, .75)) if i % 2 else window(m, x, y + 1.05, 0, 1.3, 1.6, '#3f6b5c', True, far)
    m.quad((-W / 2 - .4, y + 3.55, -.05), (W / 2 + .4, y + 3.55, -.05), (W / 2 + .4, y + 3.05, -3.5), (-W / 2 - .4, y + 3.05, -3.5), '#3f6b5c', both=True); m.box(0, y + 2.95, -3.5, W + .8, .22, .10, '#e9ddbf')
    for x in np.linspace(-W * .46, W * .46, N(far, 7, 4)): m.lathe(x, y, -3.2, [(.16, 0), (.16, .3), (.07, .4), (.06, 2.7), (.14, 2.95)], N(far, 8, 5), '#2f4f45'); not far and m.rod((x, y + 2.3, -3.2), (x, y + 3.2, -2.2), .035, .035, 4, '#2f4f45')
    m.box(0, y + H - .55, -.55, 8.4, .95, .12, '#2f4f45'); m.box(0, y + H + .3, -.75, 1.5, 1.5, .5, '#e9ddbf'); m.lathe(0, y + H + 1.05, -1.02, [(.001, 0), (.55, 0), (.6, .06)], N(far, 18, 8), '#fff1cf', .8, axis=(0, 0, -1))
    write(m, 'AGUAS CALIENTES', 0, y + H - .38, -.63, .62, '#f4ead2', .5, most=8)
    if not far: m.box(-.02, y + H + 1.05, -1.1, .05, .42, .03, IRON); m.box(.16, y + H + 1.03, -1.1, .34, .05, .03, IRON); [(m.box(x, y, -2.3, 1.7, .45, .5, WOOD), m.box(x, y + .45, -2.08, 1.7, .5, .06, WOOD)) for x in (-6, 2.5, 8)]; [m.box(-2 + i * .55, y, -2.2 - .1 * (i % 2), .45, .55 + .2 * (i % 3), .3, ('#8a4a30', '#2f5a7a', '#c8902f', '#5a3a26')[i % 4]) for i in range(5)]
    for x in (-7.5, 0, 7.5): m.ball(x, y + 2.85, -1.8, .17, WARM, N(far, 8, 5), 1)
    return m


def puesto(m, far, c0, c1, w=3.2):      # a stall: posts, a striped cloth, a lit bulb
    for x in (-w / 2, w / 2): [m.box(x, 0, z, .08, 2.45 + (.35 if z > 0 else 0), .08, WOODD) for z in (-.9, .9)]
    n = N(far, 8, 2)
    for i in range(n): a, b = -w / 2 - .2 + (w + .4) * i / n, -w / 2 - .2 + (w + .4) * (i + 1) / n; m.quad((a, 2.85, 1.05), (b, 2.85, 1.05), (b, 2.40, -1.35), (a, 2.40, -1.35), c0 if i % 2 else c1, both=True); m.quad((a, 2.40, -1.35), (b, 2.40, -1.35), (b, 2.15, -1.37), (a, 2.15, -1.37), c0 if i % 2 else c1, both=True)
    m.box(0, 0, -.35, w - .3, .92, .85, tint(WOOD, .9)); m.box(0, .92, -.35, w - .1, .06, 1.0, WOOD); m.ball(0, 2.2, -.5, .11, WARM, N(far, 8, 5), 1)
def seller(m, x, z, far, coat, hat='#5a3a26', yaw=0.):      # someone behind the counter: a wide skirt, a shawl, a tall felt hat
    n = N(far, 10, 5); m.lathe(x, 0, z, [(.34, 0), (.36, .1), (.22, .85), (.24, 1.0)], n, tint(coat, .7)); m.lathe(x, .95, z, [(.24, 0), (.27, .25), (.12, .52)], n, coat); m.ball(x, 1.60, z, .12, '#a06a48', n); m.lathe(x, 1.66, z, [(.24, 0), (.235, .03), (.125, .04), (.115, .22), (.001, .24)], n, hat)
@thing('caldo', 160)
def caldo(far):      # soup from great pots
    m = M(81); puesto(m, far, '#c8452f', '#f0e2c6'); seller(m, .5, .45, far, '#c8285a')
    for x, r in ((-.95, .30), (-.2, .24)): m.lathe(x, .98, -.35, [(r * .9, 0), (r, .1), (r, .42), (r * 1.06, .44), (r * .9, .44), (.001, .40)], N(far, 14, 7), '#8f979a', gloss=.5)
    for i in range(N(far, 4, 0)): m.lathe(.55 + (i % 2) * .3, .98, -.55 + (i // 2) * .3, [(.06, 0), (.11, .08), (.10, .08), (.001, .05)], 8, '#e9dcc0')
    [m.lathe(x, 0, -1.5, [(.16, 0), (.17, .42), (.001, .43)], N(far, 8, 5), '#2f5a7a') for x in (-1, 0, 1)]; return m
@thing('frutas', 160)
def frutas(far):      # bananas, papayas, maize
    m = M(82); puesto(m, far, '#3f7a4a', '#f0e2c6'); seller(m, -.6, .45, far, '#2f8f6a', '#e8dcc0'); g = np.random.default_rng(1)
    for i in range(5): x = -1.2 + i * .6; m.box(x, .98, -.45, .52, .16, .6, WOODD); c = ('#e2b72c', '#e2702a', '#b8c43a', '#d8a83a', '#8a3a4a')[i]; [m.ball(x + g.uniform(-.18, .18), 1.2, -.45 + g.uniform(-.22, .22), .09, c, 6) for _ in range(N(far, 7, 2))]
    for x in (-1.2, -.6, 0, .6, 1.2): [m.ball(x + .06 * math.cos(j * 1.6), 2.0 - .1 * j, -.9 + .06 * math.sin(j * 1.6), .085, '#d8c23a', 5, sy=1.7) for j in range(N(far, 5, 2))]
    return m
@thing('mantas', 160)
def mantas(far):      # blankets and ponchos hung in rows
    m = M(83); puesto(m, far, '#3a4fa0', '#e8a21f', 3.8); seller(m, .9, .5, far, '#7a3a8f'); C = ('#c8285a', '#e8a21f', '#2f8f6a', '#3a4fa0', '#e2552a', '#7a3a8f')
    for i in range(5): x = -1.55 + i * .62; y = 2.1; [face(m, x - .28, x + .28, y - .2 * (j + 1), y - .2 * j, .62 - .001 * j, C[(i + j * 2) % 6]) for j in range(N(far, 6, 2))]
    for i in range(6): m.box(-1.5 + i * .55, .98, -.4, .5, .10 + .06 * (i % 3), .55, C[i]); m.box(-1.5 + i * .55, 1.02, -.4, .51, .03, .56, '#f0e6d2')
    return m
@thing('mesas', 130)
def mesas(far):      # two small tables, stools, cups that steam
    m = M(84)
    for x in (-.95, .95):
        m.lathe(x, 0, 0, [(.28, 0), (.05, .05), (.05, .70), (.42, .72), (.42, .76), (.001, .76)], N(far, 12, 6), '#c8452f' if x > 0 else '#2f5a7a'); [m.lathe(x + .62 * math.cos(a), 0, .62 * math.sin(a), [(.15, 0), (.16, .44), (.001, .45)], N(far, 8, 5), WOOD) for a in (.4, 2.5, 4.4)]; m.lathe(x, .76, 0, [(.05, 0), (.06, .1), (.001, .09)], 6, '#f0e6d2')
    return m
@thing('farol', 420, .3)
def farol(far): m = M(85); s = N(far, 9, 5); m.lathe(0, 0, 0, [(.20, 0), (.20, .25), (.10, .35), (.07, .5), (.055, 3.6)], s, '#2f4f45'); m.rod((0, 3.55, 0), (0, 3.75, -.75), .035, .03, 5, '#2f4f45'); m.lathe(0, 3.25, -.78, [(.001, .5), (.24, .36), (.24, .30)], s, '#2f4f45'); m.ball(0, 3.42, -.78, .16, WARM, s, 1); return m
@thing('banderin', 420, 0)
def banderin(far):      # a line of small flags across the street, 17 m; plain colours
    m = M(86); L = 8.5; y = lambda x: 6.6 - 1.1 * (1 - (x / L) ** 2); C = ('#c8285a', '#e8a21f', '#f0e6d2', '#2f8f6a', '#3a4fa0', '#e2552a'); X = np.linspace(-L, L, 13); [m.rod((a, y(a), 0), (b, y(b), 0), .012, .012, 3, '#3a3a38') for a, b in zip(X, X[1:])]
    for i in range(N(far, 30, 15)): x = -L + .3 + i * (2 * L - .6) / N(far, 29, 14); m.quad((x - .20, y(x), 0), (x + .20, y(x), 0), (x + .02, y(x) - .52, .05), (x - .02, y(x) - .52, .05), C[i % 6], both=True)
    [m.box(e * L, -.5, 0, .12, 7.2, .12, WOODD) for e in (-1, 1)]; return m
@thing('poza', 500, .3)
def poza(far):      # a hot pool: a round basin of fitted stone, milky green water, a bench of stone, a changing hut's screen
    m = M(87); s = N(far, 28, 12); m.lathe(0, -2.5, 0, [(3.9, 0), (3.9, 3.05), (3.35, 3.1), (3.35, 2.85)], s, STONE); m.lathe(0, .32, 0, [(3.4, 0), (.001, .01)], s, '#8fc0a8', gloss=.8)
    for k in range(N(far, 18, 8)): a = k * 2 * math.pi / N(far, 18, 8); m.box(math.cos(a) * 3.62, .44, math.sin(a) * 3.62, 1.15, .24, .62, STONEL if k % 2 else STONE, math.pi / 2 - a)
    for k, (x, z) in enumerate(((-1.4, .8), (1.0, 1.6), (.4, -1.3), (-1.8, -1.2))[:N(far, 4, 2)]): m.ball(x, .52, z, .13, '#b07a55', 8); m.ball(x, .60, z + .02, .135, ('#2a1c14', '#5a3a26', '#1c1814')[k % 3], 8); m.lathe(x, .30, z, [(.24, 0), (.14, .14)], 8, '#b07a55')
    return m
@thing('grua', 420, .3)
def grua(far): m = M(88); s = N(far, 10, 6); m.lathe(0, -.3, 0, [(.34, 0), (.34, .5), (.18, .6), (.15, 3.4), (.22, 3.5)], s, '#2f4f45'); m.rod((0, 3.4, 0), (0, 3.5, -2.3), .12, .11, s, '#2f4f45'); m.rod((0, 3.45, -2.25), (0, 2.3, -2.35), .13, .10, s, '#5a4638'); m.ball(0, 3.6, 0, .2, '#c9983e', s); return m      # (a water crane for the engine)
@thing('traviesas', 200, .3)
def traviesas(far): m = M(89); [m.box((i % 4 - 1.5) * .34 if r % 2 == 0 else 0, r * .2, 0 if r % 2 == 0 else (i % 4 - 1.5) * .45, .28 if r % 2 == 0 else 1.9, .18, 2.0 if r % 2 == 0 else .30, tint(WOODD, .8 + .1 * (i % 3))) for r in range(4) for i in range(N(far, 4, 2))]; return m
@thing('boca', 900, 0)
def boca(far):      # the railway's tunnel: a mouth of dark stone in the hillside
    m = M(90); w, h, W, H = 2.5, 3.1, 8.5, 9.0; n = N(far, 12, 6); g = np.random.default_rng(3); C = lambda: tint(STONED, g.uniform(.8, 1.08)); A = [(math.cos(math.pi - math.pi * i / n) * w, h + math.sin(math.pi * i / n) * w) for i in range(n + 1)]
    for e in (-1, 1): m.quad((e * w, -1, 0), (e * W, -1, 0), (e * W, H - 2.4, 0), (e * w, h, 0), C(), both=True)
    for (a, b), (c, d) in zip(A, A[1:]): m.quad((a, b, 0), (c, d, 0), (c * 1.35, H, 0), (a * 1.35, H, 0), C(), both=True); m.quad((a, b, 0), (c, d, 0), (c, d, 9), (a, b, 9), '#1d1e1c', both=True); m.quad((a, b, -.22), (c, d, -.22), (c * 1.2, h + (d - h) * 1.2, -.22), (a * 1.2, h + (b - h) * 1.2, -.22), tint(STONEL, g.uniform(.85, 1.02)), both=True)
    for e in (-1, 1): m.quad((e * w, -1, 0), (e * w, -1, 9), (e * w, h, 9), (e * w, h, 0), '#1d1e1c', both=True); m.box(e * (W + .2), -1, 1, 1.4, H - .6, 2.6, STONED); m.quad((e * w * 1.35, H, 0), (e * W, H - 2.4, 0), (e * w, h, 0), (e * w * 1.2, h, 0), C(), both=True)
    m.quad((-w, -1, 9), (w, -1, 9), (w, h + w, 9), (-w, h + w, 9), '#050505', both=True); m.box(0, H - .1, .3, w * 3.0, .5, 1.1, STONEL)
    for k in range(N(far, 14, 4)): x = -6 + k * .92; y = H - .3 - .25 * abs(x); cards(m, [(x, y, -.1), (x + .1, y - .8, -.35), (x + .15, y - 1.8 - (k % 3) * .5, -.2)], [.22, .3, .05], FERN if k % 2 else MOSSL, (0, 0, -1))
    return m


# ------------------------------------------------------------------------------------------------ rock, plants and small finds
def canto(k, far):      # a round boulder of granite the river once carried, moss on its back (placed: the engine's stone)
    m = M(100 + k); n = N(far, 26, 14) if far < 2 else 8; r = (2.6, 1.7, 3.4, 2.1)[k]; lump(m, (0, r * .42, 0), (r * 1.15, r * .85, r), 41 + k, n, '#77746b', '#4a6230', .20, topfrom=.55)
    if k == 2: lump(m, (3.2, .7, .6), (1.6, 1.2, 1.4), 47, n, '#7d7a70', '#4a6230', .2, topfrom=.6); lump(m, (-3.0, .5, -.5), (1.2, .9, 1.1), 48, n, '#6d6b61', '#5c7a36', .2, topfrom=.5)
    if k == 3: lump(m, (1.4, 2.6, -.2), (1.7, 1.1, 1.4), 51, n, '#807c72', '#4a6230', .2, topfrom=.5)
    return m
def pena(far):      # the rock the orchids hang on: 10 m wide, under a brow of moss
    m = M(139); n = (30, 16, 9)[far]; lump(m, (0, 1.5, 1.4), (4.9, 3.3, 1.6), 71, n, '#4b4e43', '#40572a', .16, topfrom=.25); lump(m, (-3.6, .8, .9), (2.3, 1.7, 1.3), 72, n, '#55584b', '#4d6a30', .18, topfrom=.3); lump(m, (3.7, .7, .9), (2.2, 1.6, 1.2), 73, n, '#4f5344', '#40572a', .18, topfrom=.3); return m


@thing('hito', 200, .3)
def hito(far):
    m = M(149); m.lathe(0, -.4, 0, [(.23, 0), (.21, .9), (.15, 1.12), (.02, 1.2)], N(far, 9, 6), tint(STONED, .82)); m.ball(.03, .74, .02, .17, tint(MOSS, .85), N(far, 7, 5), sy=.55); return m      # (a post where the walkers' stair meets the road)


def curva(k):      # the bend's own stone: hewn granite with a sloping head, its number in a dark red disc; ferns at its foot
    def f(far):
        m = M(120 + k); W, D, H = .92, .46, 1.75; c = tint(STONE, .86 + .02 * (k % 4)); m.box(0, -.5, 0, W + .3, .72, D + .3, STONED); m.box(0, .2, 0, W, H - .5, D, c); e = .10
        q = [(-W / 2, H - .3), (-W / 2 + e, H - .08), (0, H + .02), (W / 2 - e, H - .08), (W / 2, H - .3)]
        for a, b in zip(q, q[1:]): m.quad((a[0], a[1], -D / 2), (a[0], a[1], D / 2), (b[0], b[1], D / 2), (b[0], b[1], -D / 2), MOSS if a[1] > H - .2 or b[1] > H - .2 else c, both=True)
        for z in (-D / 2, D / 2): [m.quad((a[0], H - .31, z), (a[0], a[1], z), (b[0], b[1], z), (b[0], H - .31, z), c, both=True) for a, b in zip(q, q[1:])]
        m.lathe(0, 1.08, -D / 2 - .01, [(.001, .05), (.34, .05), (.36, 0)], N(far, 20, 10), '#7a2f26', axis=(0, 0, -1)); write(m, str(k), 0, .86, -D / 2 - .07, .44, '#f6ecd6', most=.5)
        for j in range(N(far, 9, 3)): a = j * .7; cards(m, [(math.cos(a) * .6, 0, math.sin(a) * .4), (math.cos(a) * .95, .5, math.sin(a) * .7), (math.cos(a) * 1.4, .28, math.sin(a) * 1.1)], [.06, .12, .02], FERN if j % 2 else MOSSL)
        return m
    return f
for k in range(1, 15): thing(f'curva{k}', 200, .5)(curva(k))


def orchid(m, x, y, z, r, c0, c1, far, face_=(0, 0, -1)):
    for j in range(5 if not far else 3): a = 1.57 + j * 6.283 / (5 if not far else 3); m.quad((x, y, z), (x + math.cos(a - .35) * r * .7, y + math.sin(a - .35) * r * .7, z - r * .12), (x + math.cos(a) * r, y + math.sin(a) * r, z - r * .22), (x + math.cos(a + .35) * r * .7, y + math.sin(a + .35) * r * .7, z - r * .12), c0, both=True)
    m.ball(x, y - r * .12, z - r * .24, r * .26, c1, N(far, 6, 4))
@thing('orquideas', 300, 0)
def orquideas(far):      # a mossy face of rock hung with orchids, a hummingbird before the largest: 9 m wide, 4.5 m high, larger than life
    m = M(140); g = np.random.default_rng(8)
    q = pena(1); V, I_ = np.array(q.V), np.array(q.I).reshape(-1, 3); T_ = V[I_]; mid = T_.mean(1); nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; ok = mid[(np.abs(nn[:, 2]) > .25) & (mid[:, 2] < 1.1) & (mid[:, 1] > .5) & (mid[:, 1] < 4.6)]; picks = [ok[0]]
    while len(picks) < N(far, 30, 12): d = np.min([np.hypot(ok[:, 0] - p_[0], ok[:, 1] - p_[1]) for p_ in picks], 0); picks.append(ok[int(d.argmax())])
    for k, (x, y, z) in enumerate(picks):
        z -= .05
        for j in range(N(far, 6, 3)): a = j * 1.05 + k; cards(m, [(x, y, z), (x + math.cos(a) * .32, y + .22 * math.sin(a), z - .3), (x + math.cos(a) * .62, y - .22 + .3 * math.sin(a), z - .42)], [.05, .10, .02], (FERN, MOSSL, '#3a5a26')[k % 3], (0, .5, -1))
        C = (('#d8327a', '#f6d8a0'), ('#f3ead8', '#e8a21f'), ('#e2702a', '#8a2a1c'), ('#a04ab0', '#f6e6b0'))[k % 4]; q = 1 if k % 3 else 1.6
        if k % 5 != 4:
            for j in range(3 if q > 1 else 2): orchid(m, x + (j - 1) * .34 * q, y + .32 - .16 * j, z - .52 - .05 * j, .21 * q, *C, far)
    # the hummingbird: a green back, a throat of violet, wings a blur
    X, Y, Z = 1.35, 2.35, -1.75; m.rod((X, Y, Z), (X - .30, Y - .20, Z + .06), .10, .05, 7, '#1f8a5a'); m.ball(X + .06, Y + .08, Z, .105, '#1f8a5a', 8); m.ball(X + .09, Y + .01, Z - .02, .07, '#7a3ac0', 7); m.rod((X + .14, Y + .09, Z), (X + .46, Y + .13, Z), .013, .006, 4, '#1c1c1c'); m.quad((X - .30, Y - .16, Z + .03), (X - .30, Y - .22, Z + .09), (X - .60, Y - .46, Z + .14), (X - .58, Y - .38, Z + .02), '#156a48', both=True)
    for e in (-1, 1): m.quad((X - .02, Y + .05, Z + e * .05), (X + .08, Y + .24, Z + e * .20), (X - .06, Y + .42, Z + e * .46), (X - .18, Y + .20, Z + e * .30), '#8fc8b0', both=True)
    return m


@thing('gallito', 260, 0)
def gallito(far):      # the cock-of-the-rock on a mossy branch over the road's edge: a scarlet head and breast, black wings, grey shoulders; twice as large as life
    m = M(141); s = N(far, 14, 7); m.rod((-2.4, 0, .2), (-1.9, 2.4, .1), .20, .15, s, '#5b4a36'); m.rod((-1.9, 2.4, .1), (1.7, 3.1, -.3), .14, .06, s, '#5b4a36'); m.rod((-1.95, 2.3, .1), (-2.6, 4.1, .4), .13, .05, s, '#5b4a36')
    for k in range(N(far, 13, 5)): x = -1.8 + k * 3.3 / N(far, 13, 5); y = 2.42 + .19 * (x + 1.9); m.ball(x, y + .10, -.02 - .09 * (x + 1.9), .14, MOSS, 5, sy=.6); cards(m, [(x, y, -.1), (x + .05, y - .45, -.14), (x, y - 1.0 - .3 * (k % 3), -.12)], [.07, .10, .02], MOSSL, (0, 0, -1))
    # the bird, side on: a round scarlet body that leans forward, the half-moon crest that hides its bill, black wings and tail
    R, B, G_ = '#e2341c', '#19191d', '#aeb2b6'; x, y, z = .35, 2.98, -.18; T = lambda a, b, c=0: (x + a, y + b, z + c); m.rod(T(-.16, .30), T(.14, .62), .30, .24, s, R); m.ball(*T(-.16, .30), .30, R, s); m.ball(*T(.16, .64), .245, R, s)
    n = N(far, 9, 5); A = [2.75 - 2.9 * q / n for q in range(n + 1)]
    for a, b in zip(A, A[1:]):      # (the crest: a disc set on edge)
        P0, P1 = (.22 + .34 * math.cos(a), .86 + .34 * math.sin(a)), (.22 + .34 * math.cos(b), .86 + .34 * math.sin(b)); [m.quad(T(*P0, e * .035), T(*P1, e * .035), T(.20, .74, e * .10), T(.20, .74, e * .10), '#f0502c', both=True) for e in (-1, 1)]; m.quad(T(*P0, -.035), T(*P1, -.035), T(*P1, .035), T(*P0, .035), '#8c1f12', both=True)
    [m.ball(*T(.27, .72, e * .19), .042, '#f4d27a', 6) for e in (-1, 1)]; [m.ball(*T(.28, .72, e * .215), .022, '#120c0a', 5) for e in (-1, 1)]
    for e in (-1, 1): m.quad(T(.08, .62, e * .25), T(-.30, .46, e * .31), T(-.62, .02, e * .16), T(-.12, .20, e * .30), B, both=True); m.quad(T(-.02, .60, e * .27), T(-.28, .50, e * .32), T(-.34, .32, e * .31), T(-.08, .38, e * .31), G_, both=True)
    m.quad(T(-.38, .16, -.10), T(-.38, .16, .10), T(-.86, -.18, .13), T(-.86, -.18, -.13), B, both=True); [m.rod(T(-.02, .06, e * .09), T(.02, -.10, e * .09), .028, .028, 4, '#e8a21f') for e in (-1, 1)]
    return m


@thing('gigante', 420, .4)
def gigante(far):      # a forest giant that came down along the road, half sunk and gone back to moss: its torn plate of roots, bromeliads in flower all along it. x along, the roots at +x
    m = M(142); g = np.random.default_rng(5); n, X = N(far, 18, 9), np.linspace(-7.6, 6.9, N(far, 22, 8)); r = lambda x: (.50 + .032 * (x + 7.4)) * (.25 + .75 * min(1, (x + 7.62) / 1.2)); y = lambda x: .38 + .10 * math.sin(x * .7); z = lambda x: .25 * math.sin(x * .5); V, Ns, C, I = [], [], [], []; bark, moss, light = rgb('#4b3f31'), rgb(MOSS), rgb(MOSSL)
    for x in X:
        for k in range(n + 1):
            a = k * 2 * math.pi / n; up = math.cos(a); lump_ = 1 + .05 * math.sin(k * 2.3 + x * 1.7) + .04 * math.sin(x * 3.1 + k); d = (0, up, math.sin(a)); w = min(1, max(0, (up + .15 + .35 * math.sin(x * 1.3 + k * .9)) / .7)); c = bark * (.8 + .3 * abs(math.sin(k * 1.9))) * (1 - w) + (moss * .82 * (1 - .5 * (1 + math.sin(x * 2.1 + k * .6)) * .6) + light * .62 * .5 * (1 + math.sin(x * 2.1 + k * .6)) * .6) * w
            V.append((x, y(x) + d[1] * r(x) * lump_, z(x) + d[2] * r(x) * lump_)); Ns.append(d); C.append(c)
    for i in range(len(X) - 1):
        for k in range(n): a = i * (n + 1) + k; b = a + n + 1; I += [a, a + 1, b, b, a + 1, b + 1]
    P0, P1, P2 = (np.array(V[q]) for q in I[:3])
    if np.cross(P1 - P0, P2 - P0) @ np.array(Ns[I[0]]) < 0: I = [q for t in range(0, len(I), 3) for q in (I[t], I[t + 2], I[t + 1])]
    m.add(V, Ns, np.array(C), I)
    R_ = N(far, 15, 8)      # the roots: a ragged fan with the earth still in it
    for k in range(7): a = k * .9; m.ball(6.95 + .12 * (k % 2), .72 + math.sin(a) * .62, math.cos(a) * .62, .62 + .1 * (k % 3), ('#46382a', '#3d3125', '#514130')[k % 3], N(far, 8, 5))
    for k in range(R_):
        a = k * 2 * math.pi / R_ + .3 * g.random(); l = 1.35 + .75 * g.random(); c, q = math.cos(a), math.sin(a); A, B, D = (6.9, .75 + q * .7, c * .7), (7.25 + .3 * g.random(), .75 + q * l, c * l), (7.1 + .7 * g.random(), .75 + q * l * 1.25 - .22, c * l * 1.45); m.rod(A, B, .19, .10, N(far, 6, 4), '#5b4a38'); m.rod(B, D, .10, .02, N(far, 5, 3), '#66543f')
    for k in range(N(far, 12, 6)):      # what grows on it
        x = -6.4 + k * 12.2 / N(far, 12, 6); Y, Z_ = y(x) + r(x) * .92, z(x) + .3 * (k % 3 - 1); R2 = .42 + .3 * g.random(); fl = k % 3 != 1
        for i in range(N(far, 13, 7)):
            a = i * 2.4; q = i / 13; _leaf(m, x, Y, Z_, a, R2 * (1.5 if not fl else 1) * (1 - .4 * q), R2 * (.35 + .5 * q), .055 * N(far, 1, 1.6), ('#5c8a34', '#4c7a2e')[i % 2] if q < .6 or not fl else '#d23a2a', '#86ad4c' if q < .6 or not fl else '#f0a02c', .4)
    m.rod((-1.5, .6, 0), (-2.6, 2.6, -.5), .20, .06, 7, '#53473a'); return m


@thing('escobar', 300, .4)
def mirador(far):      # a lookout of poles over the edge with a thatched cap: its floor at the road's height, out to −z (put it facing away)
    m = M(143); W, D = 5.4, 3.6
    for k in range(N(far, 16, 5)): m.box(-W / 2 + (k + .5) * W / N(far, 16, 5), -.12, -D / 2, W / N(far, 16, 5) * .92, .12, D, tint(WOOD, .9 + .06 * (k % 3)))
    for x in (-W / 2 + .2, W / 2 - .2): [m.rod((x, -4 if z < -1 else -2, z), (x, 2.9, z), .11, .09, 7, WOODD) for z in (-D + .2, -.2)]
    for y in (.55, 1.05): m.rod((-W / 2, y, -D + .2), (W / 2, y, -D + .2), .055, .055, 6, WOOD); [m.rod((x, y, -D + .2), (x, y, -.2), .055, .055, 6, WOOD) for x in (-W / 2 + .2, W / 2 - .2)]
    r = N(far, 4, 1)
    for sd in (-1, 1):
        for i in range(r): a, b = i / r, (i + 1) / r; za, zb = -D / 2 + sd * (D / 2 + .6) * (1 - a), -D / 2 + sd * (D / 2 + .6) * (1 - b); ya, yb = 2.75 + 1.7 * a, 2.75 + 1.7 * b; m.quad((-W / 2 - .5, ya, za), (W / 2 + .5, ya, za), (W / 2 + .5, yb + .1, zb), (-W / 2 - .5, yb + .1, zb), tint('#a08650', .85 + .12 * (i % 2)), both=True)
    return m


@thing('mochilas', 130)
def mochilas(far):      # packs and poles leant together
    m = M(144); [(m.lathe(x, 0, z, [(.17, 0), (.21, .2), (.19, .55), (.10, .72), (.001, .74)], N(far, 9, 5), c), m.box(x, .2, z - .2, .22, .24, .12, tint(c, .8))) for x, z, c in ((-.4, 0, '#d8452f'), (.1, .15, '#2f6fa8'), (.5, -.05, '#5a8a3a'))]; [m.rod((-.7 + .06 * i, 0, .1), (-.5, 1.25, .25), .012, .012, 3, IRON) for i in range(2)]; return m


@thing('llama', 420, .8)
def llama(far, col='#efe4cd', col2='#a9764a'):      # she stands in the way, a tassel in each ear, and looks at you: front −z
    m = M(145); s = N(far, 14, 7)
    for k, (x, z, r) in enumerate(((0, .62, .37), (0, .30, .40), (0, -.05, .40), (0, -.38, .36))): m.ball(x, 1.12, z, r, col if k % 2 else tint(col, .96), s, sy=.92)
    for x in (-.18, .18): [m.rod((x, .95, z), (x, .0, z + .03), .10, .055, N(far, 7, 4), col) for z in (-.42, .62)]; [m.box(x, 0, z + .02, .12, .07, .16, '#3a3028') for z in (-.42, .62)]
    m.rod((0, 1.25, -.48), (0, 2.02, -.70), .20, .13, s, col); m.ball(0, 2.10, -.76, .155, col, s); m.rod((0, 2.08, -.80), (0, 2.02, -1.06), .105, .075, s, tint(col, .92)); m.ball(0, 2.02, -1.07, .076, '#6a5040', s)
    for e in (-1, 1): m.rod((e * .08, 2.20, -.70), (e * .13, 2.50, -.66), .05, .018, 5, col2); m.ball(e * .14, 2.44, -.70, .05, '#d8285a', 5); m.ball(e * .13, 2.12, -.86, .024, '#17120e', 5)
    m.rod((0, 1.2, .92), (0, .92, 1.08), .11, .05, 6, col2); [m.ball(x, 1.28, z, .24, col2, s, sy=.6) for x, z in ((.17, .30), (-.15, -.1))]; m.lathe(0, 1.62, -.59, [(.19, 0), (.195, .06), (.185, .12)], s, '#d8285a', axis=(0, .95, -.28)); return m
@thing('llamab', 420, .8)
def llamab(far): return llama(far, '#8a5a3a', '#e9dcc4')
@thing('llamac', 420, .8)
def llamac(far): return llama(far, '#d9cdb6', '#4a3a2e')


@thing('carreta', 260, .5)
def carreta(far):      # a handcart heaped with bananas, a rain cape over half of it
    m = M(146); m.box(0, .72, 0, 2.6, .12, 1.2, WOOD); [m.box(0, .84, z, 2.6, .3, .06, WOODD) for z in (-.6, .6)]
    for z in (-.68, .68): m.ring(-.3, .52, z, .46, .05, N(far, 16, 8), WOODD, (0, 0, 1), 4); not far and [m.rod((-.3, .52, z), (-.3 + .46 * math.cos(a), .52 + .46 * math.sin(a), z), .02, .02, 3, WOOD) for a in np.arange(0, 6.2, .785)]
    [m.rod((1.3, .78, z), (2.4, .95, z), .035, .03, 5, WOOD) for z in (-.45, .45)]; g = np.random.default_rng(4)
    for k in range(N(far, 16, 6)): x, z = g.uniform(-1.1, 1.1), g.uniform(-.4, .4); y = .95 + .35 * g.random(); [m.rod((x, y, z), (x + .22 * math.cos(a), y + .16, z + .22 * math.sin(a)), .045, .02, 4, ('#dcc02e', '#a8b83a')[k % 2]) for a in np.arange(0, 6.2, 1.05)]
    return m


@thing('pretil', 260, 0)
def pretil(far, L=4.2):      # a low parapet of river stones where the water goes under the road
    m = M(147); g = np.random.default_rng(6); m.box(0, -1.2, 0, L, 1.55, .55, STONED); n = N(far, 5, 2)
    for r in range(2): [lump(m, (-L / 2 + (k + .5 + .25 * (r % 2)) * L / n, .20 + r * .38, 0), (L / n * .56, .25, .40), 110 + r * 9 + k, N(far, 9, 6), hexed(mix('#77736a', '#a29d90', g.random())), MOSS if (k + r) % 2 else None, .12) for k in range(n)]
    return m


@thing('nicho', 200, .3)
def nicho(far):      # a spring in a niche of Inca stone, water falling into a trough; three cups hang there
    m = M(148); from inca import blocks; g = np.random.default_rng(5); CO = ('#8a8476', '#7d776a', '#969081'); blocks(m, -2.4, -.8, -.6, 2.5, 0, g, far * 2, size=.72, cols=CO); blocks(m, .8, 2.4, -.6, 2.5, 0, g, far * 2, size=.72, cols=CO); blocks(m, -.8, .8, 1.9, 2.5, 0, g, far * 2, size=.72, cols=CO); m.box(0, -.6, .75, 1.7, 2.6, .3, STONED); [m.box(e * .85, -.6, .4, .12, 2.6, .7, STONED) for e in (-1, 1)]
    m.box(0, 1.25, .35, .34, .16, .6, STONEL); m.quad((-.12, 1.28, .06), (.12, 1.28, .06), (.16, .42, -.10), (-.16, .42, -.10), '#dfeef0', .25, both=True); m.box(0, -.3, -.35, 2.2, .68, .95, STONE); m.box(0, .36, -.35, 1.9, .04, .7, '#7fa8a0', gloss=.8); m.box(0, 2.5, .3, 5.0, .16, .9, MOSS); return m


# ------------------------------------------------------------------------------------------------ what flowers beside the road: larger than life, in clumps, a kind to each height
def _leaf(m, x, y, z, a, l, up, w, col, tip, droop=.5): ca, sa = math.cos(a), math.sin(a); cards(m, [(x, y, z), (x + ca * l * .35, y + up, z + sa * l * .35), (x + ca * l * .72, y + up * (1.1 - droop * .3), z + sa * l * .72), (x + ca * l, y + up * (1 - droop), z + sa * l)], [w * .35, w, w * .8, .02], [tint(col, .7), col, col, tip], (0, 1, 0))


@thing('heliconia', 260, 0)
def heliconia(far):      # broad leaves on tall stems, red and yellow claws hanging between them
    m = M(161); g = np.random.default_rng(3)
    for i in range(N(far, 11, 5)):
        a = i * 2.4; r = .75 * math.sqrt((i + .3) / 11); x, z = math.cos(a) * r, math.sin(a) * r; h = 1.5 + 1.1 * g.random(); m.rod((x, -.1, z), (x * 1.3, h, z * 1.3), .045, .03, N(far, 5, 3), '#5f7d34')
        for j in range(2): _leaf(m, x * 1.3, h - .25 * j, z * 1.3, a + j * 2.6 + g.random(), 1.3, .62, .24, ('#4f8230', '#5d9438', '#447328')[(i + j) % 3], '#7faa48', .8)
    for i in range(N(far, 6, 3)):
        a = i * 1.05 + .4; x, z = math.cos(a) * .85, math.sin(a) * .85; y = 1.75 + .35 * (i % 3); c = ('#d8342a', '#e25a22')[i % 2]; m.rod((x * .6, .4, z * .6), (x, y, z), .03, .025, 4, '#6d7d34')
        for j in range(N(far, 6, 3)): e = 1 if j % 2 else -1; yy = y - .02 - j * N(far, .17, .3); q = .26 - .02 * j; t = (-math.sin(a), math.cos(a)); m.quad((x, yy, z), (x + t[0] * e * q, yy + .13, z + t[1] * e * q), (x + t[0] * e * q * 1.35, yy + .10, z + t[1] * e * q * 1.35), (x + t[0] * e * .03, yy - .11, z + t[1] * e * .03), c, both=True); m.ball(x + t[0] * e * q * 1.2, yy + .10, z + t[1] * e * q * 1.2, .045, '#f0c22e', 4)
    return m


def _orq(name, C, seed, tall):
    @thing(name, 240, 0)
    def f(far):      # a cushion of moss and stone with arching sprays of orchids
        m = M(seed); g = np.random.default_rng(seed); m.ball(0, .02, 0, .62, '#4b6829', N(far, 10, 6), sy=.55); m.ball(.45, -.02, .2, .40, '#5b7a31', N(far, 8, 5), sy=.6)
        for i in range(N(far, 14, 7)): a = i * 2.4; _leaf(m, .3 * math.cos(a), .22, .3 * math.sin(a), a, .75, .34, .07, ('#4f7d30', '#6a9440')[i % 2], '#7c9f48', .9)
        for i in range(N(far, 9, 5)):
            a = i * 2.4 + .5; l = .55 + .35 * g.random(); h = tall * (.75 + .5 * g.random()); P_ = [(.2 * math.cos(a), .25, .2 * math.sin(a)), (.2 * math.cos(a) + l * .4 * math.cos(a), h, .2 * math.sin(a) + l * .4 * math.sin(a)), (.2 * math.cos(a) + l * math.cos(a), h * .86, .2 * math.sin(a) + l * math.sin(a))]; cards(m, P_, .015, '#6b7d3a')
            for j in range(N(far, 5, 3)):
                k = .35 + .65 * j / N(far, 4, 2); k = min(k, 1); q = np.array(P_[1]) + (np.array(P_[2]) - P_[1]) * k if k > .35 else np.array(P_[1]); c = C[(i + j) % len(C)]; r = N(far, .115, .17); b = a + (j % 2 - .5) * 1.6; o = np.array((math.cos(b), .25, math.sin(b))); u = np.array((-math.sin(b), 0, math.cos(b))); q = q + o * .05
                for e in range(5 if not far else 3): t = e * 6.283 / (5 if not far else 3) + 1.57; d = u * math.cos(t) + np.array((0, 1., 0)) * math.sin(t); v = u * -math.sin(t) + np.array((0, 1., 0)) * math.cos(t); m.quad(tuple(q), tuple(q + d * r * .6 + v * r * .42), tuple(q + d * r * 1.15), tuple(q + d * r * .6 - v * r * .42), c, both=True)
                if not far: m.ball(*(q + o * .03), .035, C[-1], 4)
        return m


_orq('orqrosa', ('#d8327a', '#e85a9a', '#c42a86', '#f6d8a0'), 162, 1.05); _orq('orqfuego', ('#e2602a', '#f08a2c', '#d8402a', '#f6d24a'), 163, .95); _orq('zapatito', ('#f0c02a', '#f4d24a', '#e8a21f', '#a8381c'), 164, .70); _orq('orqlila', ('#8a4ab8', '#b06ad0', '#f1ecf6', '#f0c22e'), 165, 1.0)


@thing('bromelia', 260, 0)
def bromelia(far):      # stiff red-hearted rosettes on a mossy stump
    m = M(166); m.lathe(0, -.3, 0, [(.42, 0), (.34, .5), (.30, .95), (.05, 1.02)], N(far, 9, 6), '#4a3c2a'); m.ball(0, .30, -.1, .42, '#4b6829', N(far, 8, 5), sy=.8)
    for x, y, z, r in ((0, .70, 0, .85), (.55, .02, -.25, .62), (-.5, .12, .2, .70), (-.2, .42, -.42, .5)):
        for i in range(N(far, 24, 9)): a = i * 2.4; k = i / N(far, 24, 9); _leaf(m, x, y, z, a, r * (1 - .45 * k), r * (.35 + .55 * k), .036 * N(far, 1, 1.7), ('#5c8a34', '#4c7a2e')[i % 2] if k < .55 else ('#c8322a', '#e0522c')[i % 2], '#a83a2a' if k < .55 else '#f0a02c', .35)
        if not far: m.rod((x, y + r * .3, z), (x, y + r * 1.25, z), .05, .015, 5, '#e8432e')
    return m


@thing('bromelita', 160, 0)
def bromelita(far):      # one rosette, as it sits in a crack of the rock
    m = M(168)
    for i in range(N(far, 20, 9)): a = i * 2.4; q = i / N(far, 20, 9); _leaf(m, 0, 0, 0, a, .72 * (1 - .4 * q), .72 * (.3 + .5 * q), .036 * N(far, 1, 1.8), ('#5c8a34', '#4c7a2e')[i % 2] if q < .6 else ('#c8322a', '#e0522c')[i % 2], '#a83a2a' if q < .6 else '#f0a02c', .35)
    if not far: m.rod((0, .2, 0), (.05, .85, 0), .04, .012, 5, '#e8432e')
    return m


@thing('mata', 200, 0)
def mata(far):      # ferns that arch over the wall and out of the bank
    m = M(167)
    for i in range(N(far, 16, 8)): a = i * 2.4; k = i / 16; _leaf(m, 0, .02, 0, a, 1.25 - .4 * k, .45 + .5 * k, .13 * N(far, 1, 1.5), ('#4c7a2c', '#5e9036', '#3f6a26')[i % 3], '#86ad4c', .9)
    return m


# ------------------------------------------------------------------------------------------------ placed models: the train, the bridge
def train():
    sys.path.insert(0, P('tools', 'silverton')); import importlib.util as u; q = u.spec_from_file_location('sv_kit', P('tools/silverton/kit.py')); K = u.module_from_spec(q); q.loader.exec_module(K); return K


def truss(far):      # the bridge at Puente Ruinas: two trusses of riveted steel in deep green, braced over the road, a plank-edged deck, one plain handrail; along z, 46 m
    m = M(160); C, D = '#3d5a4c', '#2f473c'; L, w, h, n = 23.0, 4.55, 6.0, 8; Z = [-L + k * 2 * L / n for k in range(n + 1)]
    for s in (-1, 1):
        x = s * w; m.box(x, -.75, 0, .34, .62, 2 * L, C); m.box(x, h, 0, .36, .36, Z[-2] - Z[1], C); [m.rod((x, -.4, Z[a]), (x, h + .15, Z[b]), .19, .19, 4, C) for a, b in ((0, 1), (n, n - 1))]
        for k in range(1, n): m.box(x, -.2, Z[k], .24, h + .2, .24, D)
        for k in range(1, n - 1): a, b = (0, h) if k % 2 else (h, 0); m.rod((x, a, Z[k]), (x, b, Z[k + 1]), .12, .12, 4, C)
        for y in (.55, 1.05): m.box(x - s * .22, y, 0, .06, .10, 2 * L, '#c9cec8')
        if far < 2:
            for k in range(1, n): m.box(x - s * .02, h - .35, Z[k], .10, .9, .95, D); m.box(x - s * .02, -.45, Z[k], .10, .75, .95, D); far == 0 and [m.ball(x - s * .09, y + dy, Z[k] + dz, .045, '#7f948a', 5) for y in (h - .1, -.1) for dy in (-.18, .12) for dz in (-.32, 0, .32)]
        m.box(s * 5.6, -9, 0, .1, .1, .1, D)
    for k in range(1, n): m.box(0, h + .06, Z[k], 2 * w, .26, .22, C)
    if far < 2:
        for k in range(1, n - 1): m.rod((-w, h + .16, Z[k]), (w, h + .16, Z[k + 1]), .055, .055, 4, D); m.rod((w, h + .16, Z[k]), (-w, h + .16, Z[k + 1]), .055, .055, 4, D)
    for e in (-1, 1): m.quad((-w, h - .1, e * Z[-2]), (w, h - .1, e * Z[-2]), (w * .72, h - 1.0, e * Z[-2]), (-w * .72, h - 1.0, e * Z[-2]), C, both=True); m.box(0, -9, e * (L + 1.0), 2 * w + 2.2, 8.4, 2.6, '#8b867a'); [m.box(s * (w + .3), -.7, e * (L + .7), 1.0, 1.75, 1.7, '#a9a397') for s in (-1, 1)]
    return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}; from pack_kit import pack as squeeze
    d = {'format': T['format'], 'note': 'Machu Picchu: tools/machupicchu/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; f = P('models/machupicchu/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); squeeze(f); print(len(A), 'things')
    BEAR = json.load(open(P('models/letras/road.json')))['assets']; B = json.load(open(P('models/silverton/outback.json')))['assets']; O = {}; paint = {'#7a2620': '#1f3f6a', '#7c3a2a': '#24508f', '#1f2324': '#1c2a3c', '#9c2a22': '#c9983e'}
    import base64; conv = {tuple(int(k[i:i + 2], 16) for i in (1, 3, 5)): np.array([int(v[i:i + 2], 16) for i in (1, 3, 5)], float) for k, v in paint.items()}
    for n in ('sv_loco', 'sv_tender', 'sv_coach', 'sv_rods'):      # Silverton's engine and carriages in this valley's blue and cream
        for q, a in B.items():
            if q == n or q.startswith(n + '-'):
                c = np.frombuffer(base64.b64decode(a['color']), np.uint8).reshape(-1, 3).astype(float).copy()
                for old, new in conv.items(): old = np.array(old, float); k = (c @ old) / (old @ old); hit = (np.abs(c - k[:, None] * old).max(1) < 7) & (k > .3); c[hit] = k[hit, None] * new
                O[q.replace('sv_', 'mp_')] = {**a, 'color': base64.b64encode(np.clip(c, 0, 255).astype(np.uint8).tobytes()).decode()}
    for l, tail in enumerate(('', '-lod1', '-lod2')): O['mp_truss' + tail] = pack(truss(l)); O.update({f'mp_canto{k}_wornrock{tail}': pack(canto(k, l)) for k in range(4)}); O.update({'mp_oso' + tail: BEAR['lt_oso' + tail]}); O['mp_pena_wornrock' + tail] = pack(pena(l)); from machupicchu import stairs; O.update({f'mp_escalera{k}_cutstack{tail}': pack(stairs.model(k, l)) for k in range(stairs.GROUPS)} if os.path.exists(stairs.FILE) else {})
    from inca import slim; f = P('models/machupicchu/line.json'); json.dump({'format': json.load(open(P('models/southern/falls.json')))['format'], 'positionScale': 50, 'note': 'Machu Picchu: the train and the bridge — tools/machupicchu/kit.py', 'assets': {k: slim(v) for k, v in O.items()}}, open(f, 'w'), separators=(',', ':'))
    print({os.path.basename(q): len(gzip.compress(open(q, 'rb').read(), mtime=0)) // 1024 for q in (P('models/machupicchu/street.json'), f)}, 'kB zipped', sorted(O))
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
