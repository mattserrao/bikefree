"""Main Street about 1900, houses of that time, the hillside cemetery and the footbridge over the mill pond, in numpy. y up, front −z (seen from the street a thing's right is −x). Our own designs after what stands in the river towns of the Hudson; every name is invented. Its things join street_kit.py's. [sleepy hollow, second round, 28 Dec 2026]"""
import math
import numpy as np
import __main__ as _K
import sys
K = sys.modules.get('sleepyhollow_street') or _K
thing, tint, mix, R01, LIT, SHAKE, SHAKED, WOODD, WHITE, TRIM, STONE, STONED = (getattr(K, n) for n in 'thing tint mix R01 LIT SHAKE SHAKED WOODD WHITE TRIM STONE STONED'.split())
M = K.M; IRON, COOL, DARK = '#23262a', '#ffb45c', '#2a2622'
# ---- letters: strokes on a grid 4 wide and 6 high
F = {'A': '00-05-16-36-45-40|03-43', 'B': '00-06-36-45-44-33-03|33-42-41-30-00', 'C': '45-36-16-05-01-10-30-41', 'D': '00-06-26-44-42-20-00', 'E': '46-06-00-40|03-33', 'F': '46-06-00|03-33', 'G': '45-36-16-05-01-10-30-41-43-23', 'H': '00-06|40-46|03-43', 'I': '20-26', 'J': '46-41-30-10-01', 'K': '00-06|46-03-40', 'L': '06-00-40', 'M': '00-06-23-46-40', 'N': '00-06-40-46', 'O': '10-01-05-16-36-45-41-30-10', 'P': '00-06-36-45-44-33-03', 'R': '00-06-36-45-44-33-03|23-40', 'S': '45-36-16-05-04-13-33-42-41-30-10-01', 'T': '06-46|26-20', 'U': '06-01-10-30-41-46', 'V': '06-20-46', 'W': '06-10-23-30-46', 'X': '00-46|06-40', 'Y': '06-23-46|23-20', '&': '40-04-05-16-25-24-01-10-20-42', ' ': ''}
def text(m, s, x, y, z, h, col, glow=0, w=None):
    """a painted word, its middle at x, h high, on a face that looks at −z"""
    u = h / 6; k = u * .92; t = u * (.95 if w is None else w); long = len(s) * 5.4 * k - 1.4 * k; x0 = x + long / 2
    for i, c in enumerate(s):
        for part in F[c].split('|') if F[c] else ():
            P = [(x0 - (i * 5.4 + int(q[0])) * k, y + int(q[1]) * u) for q in part.split('-')]
            for (a, b), (c_, d) in zip(P, P[1:]): L = math.hypot(c_ - a, d - b) or 1; n = ((d - b) / L * t / 2, -(c_ - a) / L * t / 2); e = ((c_ - a) / L * t * .4, (d - b) / L * t * .4); m.quad((a - e[0] + n[0], b - e[1] + n[1], z), (c_ + e[0] + n[0], d + e[1] + n[1], z), (c_ + e[0] - n[0], d + e[1] - n[1], z), (a - e[0] - n[0], b - e[1] - n[1], z), col, glow=glow, both=True)


def sash(m, x, y, z, w, h, far, lit, frame=TRIM, arch=0, face=0, hood=None):
    """a tall window on the front (face 0) or an end wall (face ±1: z is then the wall's x, x its place along it)"""
    B = (lambda a, b, c, W, H, D, col, **o: m.box(x + a, y + b, z - c, W, H, D, col, **o)) if not face else (lambda a, b, c, W, H, D, col, **o: m.box(z + face * c, y + b, x + a, D, H, W, col, **o))
    B(0, -.12, .06, w + .34, .14, .26, frame); B(0, 0, .02, w + .20, h + .10, .10, frame); B(0, .04, .06, w, h, .06, COOL if lit else '#2b323c', glow=lit * .9)
    if not far: B(0, h * .5, .10, w, .055, .03, frame); B(0, 0, .10, .045, h, .02, frame)
    if hood: B(0, h + .06, .10, w + .44, .22, .26, hood); B(0, h + .26, .10, w * .45, .14, .22, hood) if arch and not far else None


def cornice(m, W, y, z, col, far, deep=.62):
    """a pressed-metal cornice along the front, on brackets"""
    m.box(0, y, z - deep * .32, W + .10, .30, deep * .64, tint(col, .88)); m.box(0, y + .30, z - deep * .42, W + .22, .34, deep * .9, col); m.box(0, y + .64, z - deep * .5, W + .36, .16, deep * 1.12, tint(col, 1.08))
    if not far: n = max(3, int(W / .95)); [m.box(-W / 2 + .3 + (W - .6) * i / (n - 1), y - .30, z - .20, .17, .58, .38, tint(col, .95)) for i in range(n)]


def shop(m, W, z, far, paint, goods, sign, awning=None, H=3.7, door=1, seed=1):
    """a shopfront of 1900: panes from knee to transom, the lit shop behind with its goods, a door set back, a sign board, an awning"""
    R = np.random.default_rng(seed); dk = tint(paint, .7); m.box(0, 0, z - .10, W - .1, .72, .34, paint); m.box(0, H - .74, z - .12, W, .78, .36, paint); [m.box(q, 0, z - .16, .32, H, .42, dk) for q in (-W / 2 + .18, W / 2 - .18)]
    dx = 0 if W > 7.5 else door * W * .27; dw = 1.25; pane = [(-W / 2 + .34, dx - dw / 2 - .1), (dx + dw / 2 + .1, W / 2 - .34)]; m.box(0, .70, z + .02, W - .5, H - 1.4, .08, '#ffb055', glow=.72)
    for a, b in pane:
        w = b - a
        if w < .7: m.box((a + b) / 2, .7, z - .1, w, H - 1.4, .2, paint); continue
        m.box((a + b) / 2, H - 1.28, z - .16, w, .07, .10, dk); n = max(1, round(w / 1.5)); [m.box(a + w * i / n, .7, z - .16, .07, H - 1.42, .10, dk) for i in range(n + 1)]
        if far: continue
        x = a + .25      # what the window shows: jars, loaves, hats, books, wheels
        while x < b - .2:
            c = goods[int(R.integers(len(goods)))]; s = R.uniform(.16, .30); q = R.uniform(.30, 1.0); m.box(x, .74, z - .07, s, q * .55, .10, c) if R.random() < .55 else m.ball(x, .74 + s * .8, z - .07, s * .8, c, 6); (m.box(x, 1.62, z - .07, s * .9, .30 * q + .1, .08, goods[int(R.integers(len(goods)))]) if R.random() < .6 else None); x += R.uniform(.30, .52)
        m.box((a + b) / 2, 1.56, z - .06, w - .2, .05, .10, dk)
    m.box(dx, .10, z - .06, dw, 2.35, .08, dk); m.box(dx, .95, z - .11, dw * .66, 1.35, .04, '#ffb055', glow=.8); m.box(dx, 0, z - .35, dw + .5, .12, .8, '#8a8478')
    m.box(0, H - .70, z - .34, W - .5, .66, .06, tint(paint, .52)); text(m, sign, 0, H - .56, z - .39, .40, '#f0d79a', glow=.38) if not far or len(sign) < 9 else None
    if awning:
        n = 1 if far else max(4, int((W - .5) / .55)); c0, c1 = awning; o = 1.55
        for i in range(n): a, b = -W / 2 + .25 + (W - .5) * i / n, -W / 2 + .25 + (W - .5) * (i + 1) / n; c = mix(c0, c1, .5) if far else (c0 if i % 2 else c1); m.quad((a, H - .78, z - .3), (b, H - .78, z - .3), (b, H - 1.38, z - .3 - o), (a, H - 1.38, z - .3 - o), c, both=True); m.quad((a, H - 1.38, z - .3 - o), (b, H - 1.38, z - .3 - o), (b, H - 1.62, z - .3 - o), (a, H - 1.62, z - .3 - o), tint(c, .92), both=True)


def block(kind):
    """a brick or stone building between its neighbours: shop below, tall windows above, a cornice before a flat roof"""
    W, floors, wall, trim, corn, paint, sign, awn, goods, top = {
        'a': (8.4, 3, '#8a4334', '#cbbfa8', '#6f7d6a', '#2f4a3c', 'APOTHECARY', ('#2f4a3c', '#e8dfc8'), ['#7ab0a0', '#c86a3a', '#d8c27a', '#5a86a8'], 0),
        'b': (7.2, 2, '#a3543c', '#d8cdb6', '#7a3a2c', '#7a2f28', 'BAKERY', ('#b8483a', '#efe6d0'), ['#c98a4a', '#e2b878', '#a86a34', '#f0dcb0'], 1),
        'c': (9.6, 3, '#6f3a30', '#b9ab94', '#c9bfa6', '#24404f', 'BOOKS & PAPERS', None, ['#8a3a34', '#2f5a6a', '#c9a24a', '#e8dcc0', '#4a6a48'], 2),
        'd': (6.4, 3, '#cdbf9f', '#8a7a60', '#7a6a50', '#54382a', 'HATS', ('#5a4a7a', '#e6dcc8'), ['#2c2824', '#6a4a34', '#b8a888', '#8a3a44'], 0),
        'e': (8.8, 2, '#8f8a80', '#d8d0be', '#5f6a72', '#33485a', 'BICYCLES', None, ['#2a2c30', '#b04a34', '#8f9aa0', '#d8c890'], 3),
        'f': (7.6, 3, '#9c4e3a', '#e0d6c0', '#3f5a50', '#8a5a2a', 'CANDY', ('#c04a5a', '#f2e8d8'), ['#e07a8a', '#f0d080', '#9ad0b0', '#d8583a', '#f4ead0'], 1),
        'g': (10.4, 3, '#7c4a3c', '#c8b898', '#8a7a58', '#3a2a24', 'DRY GOODS', ('#33506a', '#e4dcc8'), ['#a84a4a', '#4a6a8a', '#d8c8a0', '#7a8a5a'], 2),
        'h': (6.8, 2, '#b58a5a', '#efe4cc', '#5a3a2a', '#2a3a44', 'OYSTERS', None, ['#c8c8c0', '#8aa0a8', '#d8a05a'], 0),
        'i': (7.8, 3, '#59453c', '#a8987e', '#a8987e', '#4a5a34', 'TOYS', ('#c8923a', '#efe6d0'), ['#d84a3a', '#3a7ab0', '#f0c040', '#5aa05a', '#f0e8d8'], 1),
        'j': (7.4, 3, '#a89a7c', '#6a5a44', '#6a5a44', '#5a2f2a', 'TEA & COFFEE', ('#7a3a30', '#ece0c6'), ['#6a4a2c', '#c8a05a', '#3f6a5a', '#d8ccb0'], 2),
        'k': (6.6, 2, '#7a3d30', '#d6cab0', '#4a5a62', '#2c3a34', 'BOOTS', None, ['#3a2a20', '#6a4228', '#8a6a48'], 3),
        'l': (6.2, 3, '#94908a', '#5f5a52', '#8a7a4a', '#1f2f3f', 'JEWELER', ('#24344a', '#e2d6b8'), ['#f0d070', '#e8e4da', '#8ab0c0'], 0),
        'm': (9.2, 2, '#8a4a36', '#c4b698', '#33483f', '#4a4234', 'HARDWARE', None, ['#7a7c80', '#a05a34', '#c8b070', '#4a5a62'], 1),
        'n': (6.8, 2, '#d0c4a6', '#7a4a3a', '#7a4a3a', '#3f5a3a', 'FLOWERS', ('#4a6a44', '#f0e6cc'), ['#d86a7a', '#e8b04a', '#f0e6d8', '#6a9a5a', '#a85a9a'], 0),
        'o': (7.0, 3, '#63352c', '#bfae90', '#5a4a3a', '#2a2a3a', 'TAILOR', None, ['#3a4250', '#6a3a3a', '#8a8070', '#4a5a4a'], 2),
        'p': (8.0, 3, '#b0674a', '#eadfc6', '#d8ccae', '#5a3a4a', 'MUSIC', ('#6a3a52', '#eadfc8'), ['#b07a3a', '#6a3a22', '#d8b060'], 1),
        'q': (9.0, 3, '#80503e', '#a89878', '#3d4a4a', '#36542f', 'GROCER', ('#3a6a44', '#f0e8d0'), ['#d8803a', '#c04a3a', '#8aa84a', '#e8d08a'], 0),
        'r': (8.2, 2, '#4f5a56', '#cfc4a8', '#8a5a34', '#6a2a22', 'TAVERN', None, ['#8a5a2a', '#c89a4a', '#4a5a3a'], 3)}[kind]
    def f(far):
        m = M(120 + ord(kind)); D = 12.5; z = -D / 2; G = 3.7; H = G + floors * 3.35 - 3.35 + .5; m.box(0, -2.2, 0, W, H + 2.2, D, wall); m.box(0, -2.2, z - .04, W + .02, 2.24, .2, '#6b665e')
        shop(m, W, z, far, paint, goods, sign, awn, door=1 if ord(kind) % 2 else -1, seed=ord(kind)); n = max(2, round(W / 2.35))
        for j in range(floors - 1):
            y = G + .75 + j * 3.35; h = 2.05 - .15 * j
            for i in range(n): sash(m, -W / 2 + W * (i + .5) / n, y, z, 1.02, h, far, 1 if R01(i * 3 + j * 5 + ord(kind)) > .42 else 0, trim, 1, 0, trim)
            m.box(0, G + 3.35 * j + .28, z - .05, W, .16, .14, trim) if j or not far else None
        if not far: [m.box(s * (W / 2 - .2), G, z - .06, .42, H - G, .16, tint(wall, .86)) for s in (-1, 1)]; [m.box(0, G + .4 + .42 * j, z - .012, W, .022, .03, tint(wall, .84)) for j in range(int((H - G - .5) / .42))]
        cornice(m, W, H - .1, z, corn, far); m.box(0, H, 0, W, .75, D, tint(wall, .8))
        if top == 1: m.box(0, H + .7, z - .1, W * .42, .9, .4, corn); m.quad((-W * .24, H + 1.6, z - .3), (0, H + 2.35, z - .3), (0, H + 2.35, z - .3), (W * .24, H + 1.6, z - .3), corn, both=True)
        if top == 2: [(m.box(q, H + .7, z - .1, .5, .8, .5, corn), m.ball(q, H + 1.75, z - .1, .26, corn, 6)) for q in (-W / 2 + .35, 0, W / 2 - .35)]
        if top == 3: m.box(0, H + .75, z + .1, W * .6, 1.2, .2, tint(wall, .95)); m.box(0, H + 1.95, z + .05, W * .66, .18, .4, corn)
        [m.box(q * W, H + .6, 2.6, .9, 1.5, .7, '#6a4236') for q in (-.38, .36)]
        for s in (-1, 1): [sash(m, q, G + .8, s * W / 2, .9, 1.7, 1, R01(q + s) > .5, trim, 0, s) for q in (-2.2, 2.4)]
        return m
    return f
for k in 'abcdefghijklmnopqr': thing('tn_' + k, 900, 1.0)(block(k))


@thing('tn_opera', 1400, 1.2)
def opera(far):
    """the opera house: a round brick tower with a pointed cap at its corner, gables, terracotta, a canopy with bulbs"""
    m = M(140); W, D, H = 17.5, 19.0, 11.4; z = -D / 2; wall, tr = '#8d3f30', '#d3a878'; m.box(0, -2.4, 0, W, H + 2.4, D, wall); m.box(0, -2.4, z - .06, W + .1, 3.3, .3, '#8a8276')
    for j in range(2 if far else 5): m.box(0, 4.6 + j * 1.5, z - .03, W, .12, .10, tr)
    P = [(-W / 2, H), (0, H + 5.6), (W / 2, H)]; 
    for (a, b), (c, e) in zip(P, P[1:]): m.quad((a * 1.03, b - .1, z - .4), (c * 1.03, e, z - .4), (c * 1.03, e, D / 2 + .2), (a * 1.03, b - .1, D / 2 + .2), '#4a4a50', both=True)
    for s in (-1, 1): m.quad((-W / 2, H, s * D / 2), (0, H + 5.4, s * D / 2), (0, H + 5.4, s * D / 2), (W / 2, H, s * D / 2), wall, both=True)
    for i in range(3): x = (-1 + i) * 2.5 - 1.4; sash(m, x, 5.4, z, 1.5, 3.4, far, 1, tr, 1, 0, tr); m.lathe(x, 8.95, z - .05, [(.75, -.04), (.75, .06), (.01, .06)], 12, COOL, glow=.9, axis=(0, 0, 1))
    m.lathe(-1.4, H + 1.6, z - .02, [(1.25, -.05), (1.25, .08), (.01, .08)], 16, '#ffb055', glow=.85, axis=(0, 0, 1)); [m.rod((-1.4 - math.cos(a) * 1.25, H + 1.6 - math.sin(a) * 1.25, z - .12), (-1.4 + math.cos(a) * 1.25, H + 1.6 + math.sin(a) * 1.25, z - .12), .05, .05, 4, tr) for a in (0, .785, 1.571, 2.356)] if not far else None
    x = W / 2 - 1.7; m.lathe(x, -2, z + .8, [(2.35, 0), (2.35, H + 5.0), (2.65, H + 5.1), (2.65, H + 5.5)], 9 if far else 18, wall); m.lathe(x, H + 3.5, z + .8, [(2.95, 0), (1.9, 1.7), (.75, 4.4), (.05, 6.9)], 9 if far else 18, '#4f5a58'); m.rod((x, H + 10.3, z + .8), (x, H + 11.8, z + .8), .05, .03, 4, '#c9a24a')
    for y in (5.2, 9.4, H + 1.2):
        for a in (-.75, 0, .75): c, q = math.sin(a), -math.cos(a); m.lathe(x + c * 2.36, y, z + .8 + q * 2.36, [(.42, 0), (.42, 1.9), (.01, 1.95)], 6, COOL, glow=.85); m.lathe(x + c * 2.35, y - .2, z + .8 + q * 2.35, [(.56, 0), (.56, .16)], 6, tr) if not far else None
    # the way in, under a canopy with bulbs round its edge
    m.box(-2.0, 0, z - .10, 9.6, 3.5, .2, '#5a2a22'); [m.box(-2.0 + q, .1, z - .24, 1.55, 2.9, .1, '#ffb055', glow=.85) for q in (-3.4, -1.15, 1.15, 3.4)]; [m.box(-2.0 + q, 0, z - .3, .22, 3.3, .2, '#3a1c18') for q in (-4.5, -2.28, 0, 2.28, 4.5)]
    m.box(-2.0, 3.6, z - 1.7, 11.0, .34, 3.3, '#7a2f28'); m.box(-2.0, 3.94, z - 3.2, 9.6, 1.05, .16, '#2a1a16'); text(m, 'OPERA HOUSE', -2.0, 4.10, z - 3.30, .72, '#ffdf9a', glow=1); [m.rod((-2.0 + q, 3.9, z - 3.2), (-2.0 + q, 6.2, z - .1), .035, .035, 4, IRON) for q in (-4.6, 4.6)]
    for i in range(9 if far else 27): m.ball(-7.4 + 10.8 * i / (8 if far else 26), 3.56, z - 3.36, .085, '#ffe2a0', 5, 1)
    for s in (-1, 1): [sash(m, q, 5.4, s * W / 2, 1.3, 3.0, 1, 0, tr, 0, s) for q in (-4, 0, 4)]
    return m
@thing('tn_bank', 1100, 1.0)
def bank(far):
    """the savings bank on its corner: pale stone, four columns, a clock in its gable"""
    m = M(141); W, D, H = 12.5, 14.0, 8.2; z = -D / 2; c, d = '#c9c0ac', '#a89f8a'; m.box(0, -2.2, 0, W, H + 2.2, D, c); m.box(0, 0, z - 1.0, W + .3, .75, 2.2, d); [m.box(0, .25 * i, z - 2.3 + .3 * i, 5.4, .25, .5, d) for i in range(3)]
    for q in (-4.6, -1.75, 1.75, 4.6): m.lathe(q, .75, z - 1.3, [(.62, 0), (.52, .25), (.46, 5.4), (.66, 5.75), (.66, 5.95)], 8 if far else 14, '#d6cdb8')
    m.box(0, 6.7, z - .85, W + .5, 1.0, 2.3, c); cornice(m, W + .4, 7.7, z - 1.9, c, 1, .7); text(m, 'SAVINGS BANK', 0, 6.95, z - 2.02, .5, '#4a4234')
    for s in (z - 2.0, D / 2): m.quad((-W / 2 - .3, 8.4, s), (0, 11.0, s), (0, 11.0, s), (W / 2 + .3, 8.4, s), c, both=True)
    for s in (-1, 1): m.quad((s * (W / 2 + .5), 8.35, z - 2.3), (0, 11.2, z - 2.3), (0, 11.2, D / 2 + .3), (s * (W / 2 + .5), 8.35, D / 2 + .3), '#5a625e', both=True)
    m.lathe(0, 9.35, z - 2.05, [(.85, -.05), (.85, .08), (.01, .08)], 18, '#fff0c8', glow=1, axis=(0, 0, 1)); m.rod((0, 9.35, z - 2.18), (0, 9.95, z - 2.18), .04, .03, 4, DARK); m.rod((0, 9.35, z - 2.18), (-.4, 9.15, z - 2.18), .05, .04, 4, DARK)
    m.box(0, .75, z - .06, 1.9, 3.6, .12, '#4a3a2c'); m.box(0, 1.6, z - .13, 1.3, 2.4, .05, '#ffb055', glow=.7); [sash(m, q, 1.6, z, 1.3, 3.4, far, 1, d) for q in (-3.2, 3.2)]; [sash(m, q, 1.6, s * W / 2, 1.3, 3.4, far, R01(q) > .4, d, 0, s) for s in (-1, 1) for q in (-4, 0, 4)]; return m
@thing('tn_hotel', 1200, 1.0)
def hotel(far):
    """the river hotel: white boards, two porches one above the other along its whole front, a mansard roof"""
    m = M(142); W, D, H = 17.0, 11.5, 10.0; z = -D / 2; c = '#d9d4c4'; m.box(0, -2.2, 0, W, H + 2.2, D, c); m.box(0, -2.2, 0, W + .2, 2.6, D + .2, STONED); m.box(0, .3, z - 1.4, W, .16, 2.8, '#7a6a54'); m.box(0, 3.75, z - 1.4, W, .20, 2.8, TRIM); m.box(0, 7.1, z - 1.4, W + .2, .28, 3.0, TRIM); n = 8
    for i in range(n): x = -W / 2 + .2 + (W - .4) * i / (n - 1); m.box(x, -1.2, z - 2.65, .20, 8.3, .20, TRIM)
    for y in (.46, 3.95): m.box(0, y + .85, z - 2.65, W - .3, .08, .10, TRIM); [m.box(-W / 2 + .3 + .34 * i, y, z - 2.65, .05, .9, .05, TRIM) for i in range(int((W - .5) / .34))] if not far else m.box(0, y, z - 2.65, W - .3, .5, .05, '#a8a294')
    for y in (.6, 4.1, 7.6): [sash(m, -W / 2 + W * (i + .5) / 7, y, z, .95, 1.95, far, 1 if R01(i * 5 + y) > .35 else 0, TRIM) for i in range(7) if not (y < 1 and i == 3)]
    m.box(0, .46, z - .08, 1.8, 2.6, .12, '#ffb055', glow=.8); m.box(0, 3.0, z - 2.85, 6.2, .78, .10, '#2f4a3c'); text(m, 'RIVER HOTEL', 0, 3.12, z - 2.92, .52, '#f4dc9c', glow=.7)
    a, b = 1.35, 3.1; [m.quad((s * W / 2, H, -D / 2), (s * W / 2, H, D / 2), (s * (W / 2 - a), H + b, D / 2 - a), (s * (W / 2 - a), H + b, -D / 2 + a), '#4a5058', both=True) for s in (-1, 1)]; [m.quad((-W / 2, H, s * D / 2), (W / 2, H, s * D / 2), (W / 2 - a, H + b, s * (D / 2 - a)), (-W / 2 + a, H + b, s * (D / 2 - a)), '#4a5058', both=True) for s in (-1, 1)]; m.box(0, H + b - .1, 0, W - 2 * a, .2, D - 2 * a, '#3a4046'); cornice(m, W, H - .5, z, TRIM, far, .5)
    for q in (-5.6, -1.9, 1.9, 5.6): m.box(q, H + .3, z + .55, 1.5, 2.1, 1.0, TRIM); m.box(q, H + .55, z + .02, .95, 1.4, .06, COOL, glow=.8 if q > -5 else 0); m.lathe(q, H + 2.4, z + .55, [(.78, -.5), (.78, .45)], 10, '#4a5058', axis=(0, 0, 1))
    [m.box(q, H + b, 1.5, .9, 1.5, .8, '#7a4a3c') for q in (-6, 6)]; return m
@thing('tn_fire', 1000, 1.0)
def firehouse(far):
    """the fire company: two arched doors, a bell tower"""
    m = M(143); W, D, H = 10.5, 13.0, 7.4; z = -D / 2; w, t = '#96483a', '#d8cdb6'; m.box(0, -2.2, 0, W, H + 2.2, D, w); cornice(m, W, H - .2, z, t, far); m.box(0, H, 0, W, .8, D, tint(w, .8))
    for q in (-2.5, 2.5): m.box(q, 0, z - .06, 3.3, 3.3, .14, '#8a2a22'); m.box(q, 1.7, z - .14, 2.7, 1.1, .05, '#ffb055', glow=.7); m.box(q, 3.3, z - .08, 3.8, .35, .2, t); [m.box(q + e, 0, z - .15, .10, 3.3, .05, '#5a1c18') for e in (-.8, 0, .8)] if not far else None
    [sash(m, q, 4.6, z, 1.05, 1.9, far, q > 0, t, 1, 0, t) for q in (-3.6, -1.2, 1.2, 3.6)]; m.box(0, 3.72, z - .12, 6.0, .56, .1, '#2a1a16'); text(m, 'HOOK & LADDER', 0, 3.82, z - .18, .36, '#f0d79a', glow=.3)
    m.box(-W / 2 + 1.7, H, z + 1.7, 3.0, 5.2, 3.0, w); [m.box(-W / 2 + 1.7 + a, H + 5.2, z + 1.7 + b, .3, 2.0, .3, t) for a in (-1.3, 1.3) for b in (-1.3, 1.3)]; m.lathe(-W / 2 + 1.7, H + 7.1, z + 1.7, [(2.4, 0), (1.2, 1.5), (.05, 3.6)], 4, '#4a5a56'); m.lathe(-W / 2 + 1.7, H + 5.6, z + 1.7, [(.6, 0), (.42, .4), (.3, .9), (.05, 1.0)], 10, '#b08a4a'); return m
@thing('tn_lamp', 500, .1)
def gaslamp(far):
    """a gas lamp on an iron post"""
    m = M(144); s = 5 if far else 8; m.lathe(0, -.3, 0, [(.20, 0), (.20, .55), (.12, .75), (.07, 1.0), (.055, 3.3), (.10, 3.4)], s, IRON); m.rod((-.38, 3.05, 0), (.38, 3.05, 0), .03, .03, 4, IRON); m.lathe(0, 3.4, 0, [(.13, 0), (.24, .50)], 4, '#ffb055', glow=1); m.lathe(0, 3.9, 0, [(.29, 0), (.10, .22), (.02, .36)], 4, IRON); return m
@thing('tn_clock', 600, .1)
def clock(far):
    """the street clock before the bank"""
    m = M(145); m.lathe(0, -.3, 0, [(.34, 0), (.30, .7), (.12, 1.0), (.10, 3.6), (.22, 3.8)], 6 if far else 10, '#2c4238'); m.lathe(0, 4.45, 0, [(.72, -.20), (.72, .20)], 18, '#2c4238', axis=(1, 0, 0)); [m.lathe(s * .21, 4.45, 0, [(.60, -.01), (.60, .02), (.01, .02)], 18, '#fff0c8', glow=1, axis=(s, 0, 0)) for s in (-1, 1)]; [m.rod((s * .25, 4.45, 0), (s * .25, 4.45 + a, b), .03, .02, 4, DARK) for s in (-1, 1) for a, b in ((.42, 0), (.12, .28))]; m.lathe(0, 5.2, 0, [(.2, 0), (.02, .4)], 6, '#c9a24a'); return m
@thing('tn_walk', 300)
def walk(far):
    """five metres of slate sidewalk with its granite kerb: the kerb towards the street (−z)"""
    m = M(146); m.box(0, -.8, 0, 5.02, .92, 3.6, '#7f7c78'); m.box(0, -.8, -1.86, 5.02, .95, .20, '#a39e94')
    if not far: R = np.random.default_rng(3); [m.box(-2.5 + 1.25 * (i + .5), .115, -1.12 + 1.15 * j, 1.22, .012, 1.12, tint('#7c7c80', R.uniform(.86, 1.12))) for i in range(4) for j in range(3)]
    return m
@thing('tn_rail', 420)
def rail(far):
    """five metres of iron railing along the bluff"""
    m = M(147); [m.box(0, y, 0, 5.0, .05, .05, IRON) for y in (.18, 1.0)]; [m.lathe(q, -.4, 0, [(.06, 0), (.06, 1.5), (.10, 1.55), (.02, 1.72)], 6, IRON) for q in (-2.5,)]
    [m.box(-2.5 + .25 * i, .18, 0, .022, .95, .022, IRON) for i in range(1, 20)] if not far else m.box(0, .55, 0, 5, .05, .03, IRON); return m
@thing('tn_gutter', 300)
def gutter(far):
    """five metres of the street's stone border: a course of long granite slabs, 1.5 m wide, level with the setts"""
    m = M(236); m.box(0, -.45, 0, 5.01, .43, 1.5, '#4e4a45')
    if not far:
        R = np.random.default_rng(16)
        for k in (-1, 1):
            x = -2.5
            while x < 2.45: w = min(2.5 - x, R.uniform(.9, 1.5)); w = 2.5 - x if 2.5 - x - w < .5 else w; m.box(x + w / 2, -.3, k * .375, w - .03, .30, .72, tint('#6a655d' if k > 0 else '#5e5a54', R.uniform(.88, 1.10))); x += w
    else: m.box(0, -.3, 0, 5.01, .30, 1.48, '#625d56')
    return m
@thing('tn_edge', 260)
def edging(far):
    """five metres of flat granite edging, laid level with the road"""
    m = M(235); m.box(0, -.35, 0, 5.02, .375, .34, '#57534c')
    if not far:
        R = np.random.default_rng(6); x = -2.5
        while x < 2.45: w = min(2.5 - x, R.uniform(.55, 1.05)); w = 2.5 - x if 2.5 - x - w < .3 else w; m.box(x + w / 2, -.3, R.uniform(-.012, .012), w - .035, .345 + R.uniform(0, .012), .36, tint('#6f6a61', R.uniform(.80, 1.14))); x += w
    return m
@thing('tn_bench', 300, .3)
def bench(far): m = M(148); [m.box(0, .42, -.28 + .15 * i, 1.7, .05, .12, '#6a4a34') for i in range(4)]; [m.box(0, .62 + .16 * i, .30, 1.7, .11, .05, '#6a4a34') for i in range(2)]; [(m.box(s * .72, 0, -.27, .05, .62, .05, IRON), m.box(s * .72, 0, .27, .05, .98, .05, IRON), m.box(s * .72, .60, 0, .05, .045, .58, IRON), m.box(s * .72, .36, 0, .04, .05, .56, IRON)) for s in (-1, 1)]; return m
@thing('tn_carriage', 700, .8)
def carriage(far):
    """a closed carriage waiting at the kerb, its lamps lit; the shafts along −z"""
    m = M(149); c = '#2a2024'; s = 8 if far else 16
    for x in (-.82, .82):
        for z, r in ((-1.25, .62), (.95, .48)): m.lathe(x, r, z, [(r, -.03), (r, .03), (r - .08, .03), (r - .08, -.03), (r, -.03)], s, '#5a2a24', axis=(1, 0, 0)); [m.rod((x, r, z), (x, r + math.cos(a) * r, z + math.sin(a) * r), .022, .022, 3, '#7a4a34') for a in np.linspace(0, 6.283, 9)[:-1]]
    m.box(0, .72, -.35, 1.45, .30, 2.5, '#5a2a24'); m.box(0, 1.0, -.55, 1.5, 1.25, 1.7, c); m.box(0, 2.25, -.55, 1.62, .10, 1.85, '#1a1618'); [m.box(q * .76, 1.45, -.55, .03, .62, .75, '#ffb055', glow=.55) for q in (-1, 1)]; m.box(0, 1.15, .75, 1.2, .12, .6, '#4a3428'); [m.box(q * .85, 1.55, .42, .16, .28, .16, LIT, glow=1) for q in (-1, 1)]; [m.rod((q * .45, .85, 1.0), (q * .45, 1.05, 3.1), .035, .03, 4, '#5a4432') for q in (-1, 1)]; m.V[:] = [(-x, y, -z) for x, y, z in m.V]; m.N[:] = [(-x, y, -z) for x, y, z in m.N]; return m      # (turned about: its horses go towards −z)


# ---- houses of about 1900
def gable_roof(m, W, D, H, up, col, far, ax=0, over=.45, z0=0):
    """ax 0: ridge along x; 1: ridge along z (the gable looks at the street)"""
    a, b = (D / 2 + over, W / 2 + over) if not ax else (W / 2 + over, D / 2 + over); n = 1 if far else 7; y0 = H - up * over / (a - over) * .9
    for s in (-1, 1):
        for j in range(n):
            t0, t1 = j / n, min(1, (j + 1.12) / n); p, q = s * a * (1 - t0), s * a * (1 - t1); y, e = y0 + (H + up - y0) * t0 + (0 if far else .03), y0 + (H + up - y0) * t1; c = tint(col, .9 + .16 * R01(j + 3 * (s > 0)))
            m.quad((-b, y, p + z0), (b, y, p + z0), (b, e, q + z0), (-b, e, q + z0), c, both=True) if not ax else m.quad((p, y, -b + z0), (p, y, b + z0), (q, e, b + z0), (q, e, -b + z0), c, both=True)
def gable_wall(m, w, H, up, at_, col, ax=0, z0=0): m.quad((at_, H, -w / 2 + z0), (at_, H + up * .97, z0), (at_, H + up * .97, z0), (at_, H, w / 2 + z0), col, both=True) if not ax else m.quad((-w / 2, H, at_), (0, H + up * .97, at_), (0, H + up * .97, at_), (w / 2, H, at_), col, both=True)
def porch(m, W, z, far, col, deep=2.2, H=2.9, roof='#5a5450', x=0, lit=1):
    m.box(x, .25, z - deep / 2, W, .18, deep, '#7a6a58'); m.box(x, -1.2, z - deep / 2, W - .3, 1.45, deep - .3, STONED); n = max(2, round(W / 2.4) + 1)
    for i in range(n): q = x - W / 2 + .15 + (W - .3) * i / (n - 1); m.lathe(q, .43, z - deep + .16, [(.12, 0), (.08, .3), (.10, 1.2), (.07, 2.0), (.12, H - .5)], 5 if far else 8, col); [m.quad((q + s * .1, H - .1, z - deep + .16), (q + s * .75, H - .1, z - deep + .16), (q + s * .1, H - .75, z - deep + .16), (q + s * .1, H - .75, z - deep + .16), col, both=True) for s in (-1, 1)] if not far else None
    m.box(x, H - .1, z - deep / 2, W + .1, .22, deep + .1, col); m.quad((x - W / 2 - .2, H + .1, z - deep - .2), (x + W / 2 + .2, H + .1, z - deep - .2), (x + W / 2 - .2, H + .85, z), (x - W / 2 + .2, H + .85, z), roof, both=True); m.box(x, 1.25, z - deep + .16, W - .2, .07, .07, col)
    if not far: [m.box(x - W / 2 + .3 + .28 * i, .43, z - deep + .16, .045, .82, .045, col) for i in range(int((W - .4) / .28)) if abs(-W / 2 + .3 + .28 * i) > .8]
    [m.box(x, -.02 - .22 * i, z - deep - .2 - .3 * i, 1.6, .24, .36, '#8a7e6c') for i in range(3)]; m.lathe(x + .9, H - .55, z - deep * .4, [(.08, 0), (.10, .22)], 6, LIT, glow=lit)
def walls(m, W, D, H, col, far, x=0, z=0, step=.26):
    m.box(x, -1.4, z, W, H + 1.4, D, col); m.box(x, -1.4, z, W + .14, 1.75, D + .14, '#77706a')
    if not far: [m.box(x, .42 + step * j, z, W + .035, .022, D + .035, tint(col, .82)) for j in range(int((H - .45) / step))]
def front(m, W, D, H, far, trim, seed, xs, floors=2, shut=None, z=None):
    z = -D / 2 if z is None else z
    for f in range(floors): [sash(m, x, .95 + f * 2.95, z, .95, 1.75, far, 1 if R01(seed + x * 3 + f * 5) > .38 else 0, trim, 0, 0, trim) for x in xs]; [[m.box(x + s * .78, .9 + f * 2.95, z - .05, .42, 1.85, .06, shut) for s in (-1, 1)] for x in xs] if shut and not far else None
    for s in (-1, 1): [sash(m, q, .95 + f * 2.95, s * W / 2, .95, 1.75, far, 1 if R01(seed + q + f * 3 + s) > .45 else 0, trim, 0, s) for f in range(floors) for q in (-D * .24, D * .24)]
def door(m, x, z, col, far): m.box(x, .3, z - .04, 1.3, 2.4, .10, TRIM); m.box(x, .35, z - .09, 1.0, 2.15, .06, col); m.box(x, 1.4, z - .13, .55, .9, .03, COOL, glow=.8)
def victorian(kind):
    def f(far):
        m = M(160 + ord(kind)); 
        if kind in 'ab':      # Queen Anne: a round corner tower, a front gable, a porch along the front
            col, tr, rf, sh = ('#7f8f7a', '#e6dcc2', '#6a4a40', '#a8664a') if kind == 'a' else ('#b0764e', '#efe2c4', '#4a5058', '#6f7a52'); W, D, H = 9.6, 9.0, 6.1; walls(m, W, D, H, col, far); gable_roof(m, W, D, H, 3.6, rf, far); [gable_wall(m, D, H, 3.6, s * W / 2, sh) for s in (-1, 1)]
            m.box(0, H - .4, -D / 2 + .2, 4.4, .9, 1.0, col); gable_roof(m, 4.4, 5.5, H + .5, 2.6, rf, far, 1, .35, -D / 2 + 2.4); gable_wall(m, 4.4, H + .5, 2.6, -D / 2 - .32, sh, 1); sash(m, 0, H + .75, -D / 2 - .30, .9, 1.1, far, 1, tr)
            x, z = W / 2 - .5, -D / 2 + .5; m.lathe(x, -1.4, z, [(1.85, 0), (1.85, H + 2.6), (2.15, H + 2.7)], 8 if far else 14, col); m.lathe(x, H + 1.15, z, [(2.35, 0), (1.3, 1.9), (.08, 4.6)], 8 if far else 14, rf); m.rod((x, H + 5.7, z), (x, H + 6.6, z), .05, .02, 4, '#c9a24a')
            for y in (1.0, 4.0): [m.lathe(x + math.sin(a) * 1.86, y, z - math.cos(a) * 1.86, [(.40, 0), (.40, 1.6), (.01, 1.62)], 6, COOL if a or y > 3 else '#2b323c', glow=.85 if a or y > 3 else 0) for a in (-.55, .25, 1.05)]
            front(m, W, D, H, far, tr, ord(kind), (-3.4, -1.0)); door(m, 1.4, -D / 2, '#5a2a22', far); porch(m, 7.4, -D / 2, far, tr, x=-1.0, roof=rf); m.box(-3.4, H + 1.6, 1.5, .8, 3.2, .8, '#7d4a3c')
        elif kind in 'cd':      # Italianate: a square house, deep eaves on brackets, a lantern on its roof
            col, tr = ('#cbb98f', '#6a5a44') if kind == 'c' else ('#8f9aa0', '#e8e2d2'); W, D, H = 10.0, 9.6, 6.6; walls(m, W, D, H, col, far, step=.9); m.box(0, H, 0, W + 1.5, .22, D + 1.5, tr); m.box(0, H - .5, 0, W + .12, .42, D + .12, tr); [m.box(-W / 2 + .4 + (W - .8) * i / 6, H - .55, -D / 2 - .32, .15, .6, .5, tr) for i in range(7)] if not far else None
            a = W / 2 + .7; b = D / 2 + .7; [m.quad((-a, H + .22, s * b), (a, H + .22, s * b), (1.6, H + 1.5, s * 1.6), (-1.6, H + 1.5, s * 1.6), '#54524e', both=True) for s in (-1, 1)]; [m.quad((s * a, H + .22, -b), (s * a, H + .22, b), (s * 1.6, H + 1.5, 1.6), (s * 1.6, H + 1.5, -1.6), '#54524e', both=True) for s in (-1, 1)]
            m.box(0, H + 1.3, 0, 2.7, 1.7, 2.7, col); [sash(m, q, H + 1.6, -1.35, .7, 1.05, far, 1, tr) for q in (-.65, .65)]; m.box(0, H + 3.0, 0, 3.5, .2, 3.5, tr); m.lathe(0, H + 3.2, 0, [(1.9, 0), (.05, .8)], 4, '#54524e'); front(m, W, D, H, far, tr, ord(kind), (-3.4, 3.4), shut='#3a4a40' if kind == 'c' else None); sash(m, 0, 3.9, -D / 2, 1.5, 1.8, far, 1, tr, 0, 0, tr); door(m, 0, -D / 2, '#3a2a24', far); porch(m, 4.2, -D / 2, far, tr); [m.box(q, H + .9, 2.4, .8, 1.9, .7, '#7d4a3c') for q in (-3.2, 3.2)]
        elif kind in 'ef':      # Second Empire: a mansard with round dormers, a tower over the door
            col, tr = ('#a4523e', '#ded2b8') if kind == 'e' else ('#d5cdb8', '#4f5f58'); W, D, H = 10.4, 9.0, 6.2; walls(m, W, D, H, col, far, step=.42); q = 1.0; h = 2.6; rf = '#4c4650'
            [m.quad((-W / 2 - .2, H, s * (D / 2 + .2)), (W / 2 + .2, H, s * (D / 2 + .2)), (W / 2 - q, H + h, s * (D / 2 - q)), (-W / 2 + q, H + h, s * (D / 2 - q)), rf, both=True) for s in (-1, 1)]; [m.quad((s * (W / 2 + .2), H, -D / 2 - .2), (s * (W / 2 + .2), H, D / 2 + .2), (s * (W / 2 - q), H + h, D / 2 - q), (s * (W / 2 - q), H + h, -D / 2 + q), rf, both=True) for s in (-1, 1)]; m.box(0, H + h - .08, 0, W - 2 * q + .3, .22, D - 2 * q + .3, tr); cornice(m, W, H - .45, -D / 2, tr, far, .5)
            for x in (-3.5, 3.5): m.box(x, H + .3, -D / 2 + .35, 1.4, 1.7, .9, tr); m.box(x, H + .5, -D / 2 - .12, .85, 1.2, .05, COOL, glow=.8); m.lathe(x, H + 2.0, -D / 2 + .35, [(.72, -.46), (.72, .42)], 10, rf, axis=(0, 0, 1))
            m.box(0, -1.4, -D / 2 - .3, 3.0, H + 5.0, 3.0, col); m.quad((-1.7, H + 3.6, -D / 2 - 2.0), (1.7, H + 3.6, -D / 2 - 2.0), (.9, H + 6.2, -D / 2 - 1.1), (-.9, H + 6.2, -D / 2 - 1.1), rf, both=True); m.quad((-1.7, H + 3.6, -D / 2 + 1.4), (1.7, H + 3.6, -D / 2 + 1.4), (.9, H + 6.2, -D / 2 + .5), (-.9, H + 6.2, -D / 2 + .5), rf, both=True); [m.quad((s * 1.7, H + 3.6, -D / 2 - 2.0), (s * 1.7, H + 3.6, -D / 2 + 1.4), (s * .9, H + 6.2, -D / 2 + .5), (s * .9, H + 6.2, -D / 2 - 1.1), rf, both=True) for s in (-1, 1)]; m.box(0, H + 6.1, -D / 2 - .3, 2.0, .16, 1.8, tr); m.box(0, H + 3.4, -D / 2 - .3, 3.4, .24, 3.4, tr)
            for y in (4.0, 7.2): sash(m, 0, y, -D / 2 - 1.8, 1.0, 1.8, far, 1, tr, 1, 0, tr)
            door(m, 0, -D / 2 - 1.8, '#33483c', far); front(m, W, D, H, far, tr, ord(kind), (-3.5, 3.5)); [m.box(0, .05 - .2 * i, -D / 2 - 2.1 - .3 * i, 1.8, .24, .4, '#8a8478') for i in range(3)]
        elif kind in 'gh':      # Gothic cottage: steep gables, cut bargeboards, a pointed window
            col, tr = ('#c9b8a0', '#6a3a34') if kind == 'g' else ('#5f7480', '#e9e2d0'); W, D, H = 9.4, 7.4, 3.9; walls(m, W, D, H, col, far, step=.5); gable_roof(m, W, D, H, 4.6, '#5a4a48', far); [gable_wall(m, D, H, 4.6, s * W / 2, col) for s in (-1, 1)]; gable_roof(m, 3.6, 4.6, H + .6, 4.0, '#5a4a48', far, 1, .3, -D / 2 + 1.9); m.box(0, H - .1, -D / 2 + .25, 3.6, .75, .7, col); gable_wall(m, 3.6, H + .6, 4.0, -D / 2 - .12, col, 1)
            for s in (-1, 1): [m.box(s * (1.95 - .24 * i), H + .55 + .5 * i, -D / 2 - .44, .20, .44, .06, tr) for i in range(8)] if not far else None
            sash(m, 0, H + .7, -D / 2 - .12, .9, 1.5, far, 1, tr); m.quad((-.5, H + 2.3, -D / 2 - .24), (0, H + 3.1, -D / 2 - .24), (0, H + 3.1, -D / 2 - .24), (.5, H + 2.3, -D / 2 - .24), COOL, glow=.8, both=True); front(m, W, D, H, far, tr, ord(kind), (-3.2, 3.2), 1); door(m, 0, -D / 2, tr, far); porch(m, 8.8, -D / 2, far, tr, 1.8, 2.6, '#5a4a48'); m.box(2.4, H + 2.4, .6, .7, 3.6, .7, '#7d4a3c')
        else:      # a shingled house, its great roof coming down over the porch; and a plain farm-front
            col, tr, rf = ('#7c6a56', '#d8ccb0', '#4f5650') if kind == 'i' else ('#d9d2bd', '#3f5548', '#6a5048'); W, D, H = 10.2, 8.4, 5.4 if kind == 'j' else 3.6; walls(m, W, D, H, col, far, step=.22); gable_roof(m, W, D, H, 4.2 if kind == 'i' else 3.0, rf, far, 0 if kind == 'i' else 1, .6); [gable_wall(m, D, H, 4.2, s * W / 2, tint(col, .9)) for s in (-1, 1)] if kind == 'i' else [gable_wall(m, W, H, 3.0, s * D / 2, tint(col, .92), 1) for s in (-1, 1)]
            if kind == 'i': m.box(0, H + 1.1, -D / 2 + 1.0, 5.6, 1.9, 1.8, col); [sash(m, q, H + 1.35, -D / 2 + .1, .9, 1.2, far, q > -1, tr) for q in (-1.8, 0, 1.8)]; m.quad((-3.1, H + 2.9, -D / 2 - .1), (3.1, H + 2.9, -D / 2 - .1), (3.1, H + 3.9, -D / 2 + 2.6), (-3.1, H + 3.9, -D / 2 + 2.6), rf, both=True)
            else: sash(m, 0, H + .6, -D / 2, .9, 1.3, far, 1, tr)
            front(m, W, D, H, far, tr, ord(kind), (-3.5, 3.5) if kind == 'i' else (-3.5, -1.2, 3.5), 1 if kind == 'i' else 2, z=-D / 2); door(m, 1.2 if kind == 'j' else 0, -D / 2, '#6a2a22', far); porch(m, W - .4, -D / 2, far, tr, 2.4, 2.7, rf); m.box(-2.6, H + 1.8, .8, .8, 3.0, .8, '#7d4a3c')
        return m
    return f
for k in 'abcdefghij': thing('tn_house' + k, 900, 1.0)(victorian(k))


# ---- the hillside cemetery: granite and marble, no name that can be read
GR, MA = ['#5c5b57', '#4c4b4a', '#6a665d', '#454748'], ['#827e72', '#767265', '#8c8778']      # (weathered: the moonlight is bright on them)
def plot(m, w, d, c): m.box(0, -.8, 0, w, .98, d, tint(c, .82))
def stone(kind):
    def f(far):
        m = M(200 + kind); s = 6 if far else 12; g, a = GR[kind % 4], MA[kind % 3]
        if kind == 0: plot(m, 1.9, 1.9, g); m.box(0, .18, 0, 1.45, .5, 1.45, g); m.box(0, .68, 0, 1.05, 1.0, 1.05, tint(g, 1.1)); m.box(0, 1.68, 0, 1.25, .16, 1.25, g); [m.quad(*[(x * r, y, z * r) for x, z, r, y in ((p[0], p[1], .46, 1.84), (q[0], q[1], .46, 1.84), (q[0], q[1], .30, 6.1), (p[0], p[1], .30, 6.1))], tint(g, 1.06), both=True) or m.quad((p[0] * .30, 6.1, p[1] * .30), (q[0] * .30, 6.1, q[1] * .30), (0, 6.7, 0), (0, 6.7, 0), tint(g, 1.12), both=True) for p, q in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]      # an obelisk
        elif kind == 1:      # an angel with folded wings, looking down
            plot(m, 1.8, 1.6, a); m.box(0, .18, 0, 1.2, 1.25, 1.0, a); m.box(0, 1.43, 0, 1.4, .14, 1.2, tint(a, .9)); m.lathe(0, 1.57, 0, [(.50, 0), (.42, .25), (.33, .8), (.24, 1.12), (.27, 1.36), (.25, 1.50), (.08, 1.62), (.075, 1.72)], s, a); m.ball(0, 3.40, -.06, .145, a, s, sy=1.2); m.ball(0, 3.46, .04, .15, tint(a, .9), s); [m.rod((q * .25, 2.98, -.02), (q * .30, 2.62, -.10), .075, .06, 6, a) or m.rod((q * .30, 2.62, -.10), (q * .03, 2.72, -.33), .06, .04, 6, a) for q in (-1, 1)]
            n = 3 if far else 7      # wings: long feathers that hang from the shoulder, the outer ones longest
            for q in (-1, 1):
                for i in range(n): t = i / (n - 1); x0, x1, y1, w = .10 + .30 * t, .16 + .52 * t, 2.35 - .75 * math.sin(math.pi * (.25 + .6 * t)), .085 if not far else .16; y0 = 3.12 + .42 * math.sin(math.pi * (.2 + .55 * t)); m.quad((q * (x0 - w), y0, .20 + .03 * i), (q * (x0 + w), y0 + .02, .20 + .03 * i), (q * (x1 + w * .5), y1 + .10, .30 + .03 * i), (q * (x1 - w * .6), y1, .30 + .03 * i), tint(a, .98 - .05 * (i % 2)), both=True)
        elif kind == 2: plot(m, 1.6, 1.6, a); m.box(0, .18, 0, 1.15, .8, 1.15, a); m.lathe(0, .98, 0, [(.42, 0), (.34, .15), (.30, 2.0), (.42, 2.2)], s, tint(a, 1.05)); m.lathe(0, 3.18, 0, [(.14, 0), (.10, .12), (.36, .5), (.38, .72), (.22, .82), (.16, 1.0), (.03, 1.12)], s, a)      # a column with an urn
        elif kind == 3:      # a mausoleum: a small temple, a bronze door, one lamp in it
            m.box(0, -1.4, 0, 5.4, 1.9, 6.4, '#5a574f'); m.box(0, .5, .35, 4.4, 3.4, 5.0, '#77725f'); m.box(0, 3.9, 0, 5.2, .5, 6.1, '#837d6e'); [m.quad((-2.7, 4.4, z), (0, 5.9, z), (0, 5.9, z), (2.7, 4.4, z), '#7b7566', both=True) for z in (-2.95, 2.95)]; [m.quad((q * 2.85, 4.35, -3.1), (0, 6.05, -3.1), (0, 6.05, 3.1), (q * 2.85, 4.35, 3.1), '#54524c', both=True) for q in (-1, 1)]
            [m.lathe(q, .5, -2.7, [(.30, 0), (.25, .2), (.22, 3.0), (.34, 3.4)], s, '#8b8575') for q in (-1.9, -.95, .95, 1.9)]; m.box(0, .5, -2.18, 1.35, 2.7, .10, '#4a5a4c'); [m.box(q * .33, 1.5, -2.25, .40, 1.3, .03, '#ffb060', glow=.55) for q in (-1, 1)]; [m.box(0, .33 - .17 * i, -3.3 - .3 * i, 2.6, .18, .4, '#8a867c') for i in range(3)]
        elif kind == 4: m.box(0, -.5, 0, 1.0, 1.35, .20, a); m.lathe(0, .85, 0, [(.01, -.10), (.5, -.10), (.5, .10), (.01, .10)], s, a, axis=(0, 0, 1)); m.lathe(0, .78, -.11, [(.2, -.01), (.2, .02), (.01, .02)], 8, tint(a, .8), axis=(0, 0, 1))      # round-headed
        elif kind == 5: m.box(0, -.5, 0, 1.75, .85, .5, tint(g, .85)); m.box(0, .35, 0, 1.45, .95, .30, g); m.box(0, 1.3, 0, 1.60, .14, .42, tint(g, 1.12)); [m.box(q * .36, .55, -.16, .50, .55, .02, tint(g, .78)) for q in (-1, 1)]      # a double stone
        elif kind == 6: m.box(0, -.5, 0, .85, 1.3, .18, g); m.quad((-.42, .8, -.09), (0, 1.55, -.09), (0, 1.55, -.09), (.42, .8, -.09), g, both=True); m.quad((-.42, .8, .09), (0, 1.55, .09), (0, 1.55, .09), (.42, .8, .09), g, both=True); [m.quad((q * .42, .8, -.09), (0, 1.55, -.09), (0, 1.55, .09), (q * .42, .8, .09), tint(g, .9), both=True) for q in (-1, 1)]      # pointed
        else: m.box(0, -.4, 0, 1.25, .55, 2.25, tint(a, .8)); m.box(0, .15, 0, .92, .62, 1.9, a); m.box(0, .77, 0, 1.16, .13, 2.16, tint(a, 1.08)); [m.box(q * .47, .28, e * .48, .03, .36, .78, tint(a, .78)) for q in (-1, 1) for e in (-1, 1)]      # a chest tomb
        return m
    return f
for i in range(8): thing(f'cm_{i}', 700 if i < 4 else 260, .8 if i < 4 else .3)(stone(i))
@thing('cm_gate', 900, .5)
def gate(far):
    """half of the cemetery's gate: a stone pier with a lamp, an iron wing standing open (it swings away from the lane, +x)"""
    m = M(220); m.box(0, -1, 0, 1.5, 5.0, 1.5, '#8f897c'); m.box(0, 4.0, 0, 1.9, .30, 1.9, '#a39d8f'); m.lathe(0, 4.3, 0, [(.5, 0), (.3, .3), (.12, .5)], 8, '#8f897c'); m.lathe(0, 4.8, 0, [(.20, 0), (.32, .62)], 6, '#ffb055', glow=1); m.lathe(0, 5.42, 0, [(.40, 0), (.05, .42)], 6, IRON)
    if not far: [m.box(0, -.1 + .62 * j, 0, 1.54, .03, 1.54, '#6f6a60') for j in range(7)]
    for y in (.35, 2.0): m.box(2.1, y, .35, 2.6, .07, .07, IRON)
    for i in range(6 if far else 12): x = .85 + 2.5 * i / (5 if far else 11); h = 2.2 + .7 * math.sin(math.pi / 2 * (1 - i / 12)); m.box(x, .1, .35, .04, h, .04, IRON); m.lathe(x, h + .1, .35, [(.06, 0), (.005, .2)], 4, IRON)
    return m
@thing('cm_fence', 420)
def fence(far): m = M(221); m.box(0, -.7, 0, 5.02, 1.05, .42, '#7d776b'); m.box(0, .35, 0, 5.02, .10, .52, '#968f80'); [m.box(0, y, 0, 5.0, .05, .05, IRON) for y in (.62, 1.45)]; [(m.box(-2.4 + .3 * i, .45, 0, .028, 1.25, .028, IRON), m.lathe(-2.4 + .3 * i, 1.7, 0, [(.04, 0), (.004, .16)], 3, IRON)) for i in range(17)] if not far else m.box(0, 1.0, 0, 5, .06, .03, IRON); return m
@thing('cm_terrace', 420)
def terrace(far):
    """five metres of low retaining wall, its face to the lane"""
    m = M(222); R = np.random.default_rng(8); m.box(0, -.6, .1, 5.02, 1.50, .6, '#4a463e'); m.box(0, .86, 0, 5.02, .14, .86, '#6a665c')
    if not far:
        for j in range(4): 
            x = -2.5
            while x < 2.45: w = min(2.5 - x, R.uniform(.4, .9)); K.chunk(m, x + w / 2, -.25 + .28 * j, -.16, w, .30, .34, tint('#625d53', R.uniform(.7, 1.15)), R); x += w
    return m
@thing('cm_candle', 260, .1)
def candle(far): m = M(223); [(m.lathe(x, 0, z, [(.09, 0), (.09, h)], 6, '#8a2a22'), m.lathe(x, h, z, [(.05, 0), (.03, .10), (.004, .18)], 5, '#ffd890', glow=1)) for x, z, h in ((-.2, 0, .24), (.05, -.12, .32), (.22, .08, .2))]; return m
# ---- the footbridge over the mill pond
@thing('sh_foot', 900)
def footbridge(far): m = M(230); [m.box(-2.5 + .25 * (i + .5), .9, 0, .235, .07, 1.9, tint('#8a7a64', .86 + .24 * R01(i))) for i in range(20)] if not far else m.box(0, .9, 0, 5.0, .07, 1.9, '#8a7a64'); [m.box(0, .74, s * .8, 5.02, .16, .14, '#5f5344') for s in (-1, 1)]; [m.box(q, -3.2, s * .95, .16, 5.15, .16, '#5f5344') for q in (-2.4,) for s in (-1, 1)]; [m.box(0, y, s * .95, 5.0, .08, .06, '#7a6a56') for s in (-1, 1) for y in (1.4, 1.85)]; return m
@thing('tn_loco', 1600)
def loco(far):
    """the evening train, down by the water: an engine with a tall chimney; it runs towards −z"""
    m = M(231); s = 8 if far else 14; b = '#1d2024'; m.lathe(0, 1.95, 1.2, [(.78, -4.9), (.80, 0), (.80, 2.0)], s, b, axis=(0, 0, 1)); m.lathe(0, 2.6, -3.2, [(.18, 0), (.18, .9), (.36, 1.35), (.30, 1.45)], s, b); m.lathe(0, 2.7, -1.5, [(.40, 0), (.40, .4), (.05, .75)], s, '#a8803a'); m.box(0, 1.2, 3.6, 2.6, 2.3, 2.0, '#4a2620'); m.box(0, 3.5, 3.6, 3.0, .14, 2.6, b); [m.box(q * 1.31, 2.3, 3.5, .03, .8, .9, '#ffbf70', glow=1) for q in (-1, 1)]; m.box(0, .75, .2, 2.0, .35, 8.4, b); m.box(0, 2.5, -3.75, .5, .55, .35, '#ffe4a0', glow=1)
    for q in (-.95, .95): [m.lathe(q, r, z, [(r, -.07), (r, .07), (.01, .07)], s, '#5a2a24', axis=(1, 0, 0)) for z, r in ((.4, .85), (2.3, .85), (-2.6, .45), (-1.6, .45))]
    m.quad((-1.1, .9, -4.0), (1.1, .9, -4.0), (0, .15, -5.1), (0, .15, -5.1), '#5a2a24', both=True); m.V[:] = [(x * 1.7, y * 1.7, z * 1.7) for x, y, z in m.V]; return m
@thing('tn_coach', 1600)
def coach(far):
    """a carriage with a clerestory roof, every window lit"""
    m = M(232); L_ = 15.0; m.box(0, .95, 0, 2.7, 1.1, L_, '#4a2c28'); n = 6; [m.box(0, 1.95, -L_ / 2 + L_ * (i + .5) / n, 2.78, 1.15, L_ / n * .74, '#ffb055', glow=1) for i in range(n)]; m.box(0, 1.95, 0, 2.70, 1.1, L_ - .1, '#4a2c28'); m.box(0, 3.0, 0, 2.75, .28, L_, '#4a2c28'); m.box(0, 3.28, 0, 2.3, .16, L_, '#2f2c2c'); m.box(0, 3.44, 0, 1.2, .30, L_ - 1, '#2f2c2c'); [m.lathe(q, .45, z, [(.45, -.06), (.45, .06), (.01, .06)], 8, IRON, axis=(1, 0, 0)) for q in (-.8, .8) for z in (-5.8, -4.6, 4.6, 5.8)]; m.box(0, .55, 0, 1.8, .4, L_ - 1, '#241f1e'); m.V[:] = [(x * 1.7, y * 1.7, z * 1.7) for x, y, z in m.V]; return m      # (a size larger than life: it is seen from two hundred metres)
@thing('tn_steamer', 3000)
def steamer(far):
    """the night boat to the city: a white side-wheeler, three decks of lit windows, two tall chimneys; its bow at −z"""
    m = M(233); w = '#d8d4c8'; L_ = 74.0
    for y, a, b in ((0, 8.0, L_), (2.9, 9.4, L_ - 8), (5.7, 8.8, L_ - 16), (8.4, 6.4, L_ - 40)):
        c = '#e6e2d6' if y else '#3a3634'; m.box(0, y - .8 * (y == 0), 0, a, 2.6 if y else 2.4, b, c); m.quad((-a / 2, y - .8 * (y == 0), -b / 2), (0, y, -b / 2 - 5), (0, y + 2.0, -b / 2 - 5), (-a / 2, y + 2.0, -b / 2), c, both=True); m.quad((a / 2, y - .8 * (y == 0), -b / 2), (0, y, -b / 2 - 5), (0, y + 2.0, -b / 2 - 5), (a / 2, y + 2.0, -b / 2), c, both=True)
        if y: m.box(0, y + .75, 0, a + .1, 1.0, b - 3, '#ffb055', glow=.95); n = 16 if far else 34; [m.box(0, y + .7, -b / 2 + 1.5 + (b - 3) * i / n, a + .2, 1.1, .5, w) for i in range(n + 1)]; m.box(0, y + 2.5, 0, a + 1.4, .22, b + 2, w)
    for s in (-1, 1): m.lathe(s * 5.6, 2.2, 3, [(5.4, -.9), (5.4, .9), (.1, .9)], 12 if far else 22, w, axis=(s, 0, 0)); m.lathe(s * 6.55, 2.2, 3, [(3.0, 0), (.1, .02)], 14, '#ffb055', glow=.5, axis=(s, 0, 0)); m.lathe(s * 2.6, 10, -6, [(.75, 0), (.75, 9), (1.05, 9.5)], 10, '#242224')
    m.box(0, 10.9, -15, 4, 2.6, 3.6, w); m.box(0, 11.6, -15, 4.1, 1.1, 3.0, '#ffb055', glow=.8); m.ball(0, 17.5, -20, .4, '#fff0c0', 6, 1); m.rod((0, 10, -20), (0, 17.4, -20), .1, .06, 4, w); return m
@thing('tn_bandstand', 900, .6)
def bandstand(far):
    """the bandstand at the lookout: eight posts, a bell roof, lanterns under its eaves"""
    m = M(234); n = 8; A = [i / n * 6.2832 + .3927 for i in range(n)]; m.lathe(0, -1.6, 0, [(3.7, 0), (3.7, 2.3), (.01, 2.3)], n, '#6f685c'); m.lathe(0, .7, 0, [(3.9, 0), (3.9, .12), (.01, .12)], n, '#8a7a62')
    for a, b in zip(A, A[1:] + A[:1]):
        p, q = ((math.cos(v) * 3.45, math.sin(v) * 3.45) for v in (a, b)); m.lathe(p[0], .82, p[1], [(.13, 0), (.08, .3), (.08, 2.6), (.16, 2.95)], 6, TRIM); m.rod((p[0], 1.65, p[1]), (q[0], 1.65, q[1]), .045, .045, 4, TRIM); m.rod((p[0], 3.5, p[1]), (q[0], 3.5, q[1]), .09, .09, 4, TRIM); m.ball((p[0] + q[0]) / 2, 3.2, (p[1] + q[1]) / 2, .17, LIT, 6, 1)
        if not far: [m.rod((p[0] + (q[0] - p[0]) * t, .85, p[1] + (q[1] - p[1]) * t), (p[0] + (q[0] - p[0]) * t, 1.65, p[1] + (q[1] - p[1]) * t), .022, .022, 3, TRIM) for t in np.linspace(.14, .86, 6)]
    m.lathe(0, 3.75, 0, [(4.2, 0), (4.25, .12), (3.0, .75), (1.5, 1.5), (.5, 2.6), (.1, 3.3)], n, '#4f6058'); m.ball(0, 7.2, 0, .18, '#c9a24a', 6); m.ball(0, 3.0, 0, .28, LIT, 8, 1); return m
