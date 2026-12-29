"""Forms for Guanajuato's kits, on top of Monaco's and Venice's: windows framed in the town's pink-brown stone, small iron balconies, flat roofs with a parapet, a water tank and washing. A front looks along -z and stands at z 0; y 0 is the pavement. Metres. [guanajuato, 28 Dec 2026]"""
import math
import numpy as np
from venice.forms import V, tint, rgb, head, outline, window, door, rail, dome, GOLD, LEAD
CANT, CANT2, PALE, ROUGH, DARK_, IRON_, WOOD_, GLASS_, GLOW_ = '#c4a184', '#a98468', '#dcc7a8', '#94806a', '#3a3230', '#33302f', '#6a4228', '#3c4a52', '#e8a552'
MARI, MARI2, MAGENTA, LEAF = '#f0901c', '#f7b52c', '#b0205c', '#5a7038'
PAPER = ['#d8327a', '#f0901c', '#6a3f9a', '#2f8f8a', '#e8c22e', '#c8302c', '#f3ead8']
CUT, RUB = .05, .10      # a face's gloss that marks it as cut stone in courses, as rubble (js/world/toolbox/materials/kit-stone.js)
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f
def lit(m, p=.55): return .82 if m.R.random() < p else 0
N8 = lambda v: np.array(v, float) / (np.linalg.norm(v) + 1e-9)


def shell(m, W, D, H, x=0, y=0, z=0, foot=-5, base=.9, basec=None, paint=True):
    """four walls that take the scene's colour, a painted or stone foot that goes down into the slope"""
    a, b, c, e = x - W / 2, x + W / 2, z, z + D
    def f():
        m.quad((b, y, c), (a, y, c), (a, y + H, c), (b, y + H, c), '#ffffff'); m.quad((a, y, e), (b, y, e), (b, y + H, e), (a, y + H, e), '#eee8e0')
        m.quad((b, y, e), (b, y, c), (b, y + H, c), (b, y + H, e), '#f3eee6'); m.quad((a, y, c), (a, y, e), (a, y + H, e), (a, y + H, c), '#e9e2d8')
    m.paint(f) if paint else f()
    if foot < 0: m.box(x, y + foot, z + D / 2, W + .06, -foot + .02, D + .06, ROUGH, 0, 0, RUB)
    if base: m.box(x, y, z + D / 2, W + .1, base, D + .1, basec or CANT2, 0, 0, CUT)
def pane(m, x, y, w, h, far, g=0, z=0, frame=CANT, o=.15, bars=True):
    """a tall window in a stone frame, set a little back"""
    c = tint(GLOW_, .85 + .3 * m.R.random()) if g else GLASS_
    if far: m.F(x - w / 2, x + w / 2, y, y + h, z - .08, c, g, 0 if g else .3); return
    m.F(x - w / 2 - o, x + w / 2 + o, y - .02, y + h + o, z - .05, frame); m.F(x - w / 2, x + w / 2, y, y + h, z - .08, c, g, 0 if g else .45)
    m.box(x, y + h + o * .4, z - .10, w + 2 * o + .16, .14, .2, frame)
    if bars: m.box(x, y, z - .09, .05, h, .03, '#5a4636'); m.box(x, y + h * .66, z - .09, w, .05, .03, '#5a4636')
def side(m, s, W, D, x, y, z, w, h, zs, far, p=.45):
    """windows in a side wall: s -1 left, 1 right"""
    q = x + s * (W / 2 + .05)
    for k in zs:
        g = lit(m, p); c = tint(GLOW_, .85 + .3 * m.R.random()) if g else GLASS_; a, b = (z + k - w / 2, z + k + w / 2)[::s]; P = lambda e, y0, y1, q_: [(q_, y0, b + s * e), (q_, y0, a - s * e), (q_, y1, a - s * e), (q_, y1, b + s * e)]
        far or m.quad(*P(.14, y - .1, y + h + .14, q), CANT); m.quad(*P(0, y, y + h, q + s * .03), c, g, 0 if g else .4)
def back(m, W, D, x, y, z, w, h, xs, p=.45):
    for k in xs: g = lit(m, p); c = GLOW_ if g else GLASS_; e = z + D + .05; m.quad((x + k - w / 2, y, e + .03), (x + k + w / 2, y, e + .03), (x + k + w / 2, y + h, e + .03), (x + k - w / 2, y + h, e + .03), c, g, 0 if g else .4)
def balc(m, x, y, w, far, deep=.62, h=.95):
    """a small iron balcony on a stone slab, flowers on some"""
    m.box(x, y - .14, -deep / 2, w, .14, deep, CANT)
    if far: m.F(x - w / 2, x + w / 2, y, y + h, -deep, '#5c5652'); return
    m.box(x, y + h, -deep + .03, w, .05, .06, IRON_); n = max(4, round(w / .17))
    for i in range(n + 1): u = x - w / 2 + .03 + (w - .06) * i / n; m.quad((u - .014, y, -deep + .02), (u + .014, y, -deep + .02), (u + .014, y + h, -deep + .02), (u - .014, y + h, -deep + .02), IRON_, both=True)
    for s in (-1, 1): m.box(x + s * (w / 2 - .03), y + h, -deep / 2, .05, .05, deep, IRON_); [m.quad((x + s * (w / 2 - .03), y, -deep * k), (x + s * (w / 2 - .03), y, -deep * k - .03), (x + s * (w / 2 - .03), y + h, -deep * k - .03), (x + s * (w / 2 - .03), y + h, -deep * k), IRON_, both=True) for k in (.3, .65)]
    if m.R.random() < .45: pots(m, x, y, -deep * .55, w * .8, 3)
def pots(m, x, y, z, w, n, cols=None):
    for i in range(n): u = x - w / 2 + w * (i + .5) / n; m.lathe(u, y, z, [(.09, 0), (.13, .22)], 6, '#a85a36'); m.ball(u, y + .34, z, .17, LEAF, 5); [m.ball(u + e, y + .44, z + f, .07, (cols or [MARI, MAGENTA, MARI2])[(i + k) % 3], 4) for k, (e, f) in enumerate(((-.09, -.06), (.08, .05), (0, -.1)))]
def tank(m, x, y, z, far, col='#2c2c2e'):
    if far: m.box(x, y, z, 1.1, 1.5, 1.1, col); return
    m.box(x, y, z, 1.3, .5, 1.3, '#b0a08c'); m.lathe(x, y + .5, z, [(.55, 0), (.58, .1), (.58, .95), (.42, 1.15), (.16, 1.2), (.16, 1.3), (0, 1.31)], 7 if far else 12, col, 0, .16)
def wash(m, x0, x1, y, z, far):
    """washing on a line between two poles"""
    if far: m.quad((x0 + .3, y + 1.0, z), (x1 - .3, y + 1.0, z), (x1 - .3, y + 1.75, z), (x0 + .3, y + 1.75, z), '#e8e0d4', both=True); return
    for x in (x0, x1): m.box(x, y, z, .06, 1.9, .06, '#6a5a4a')
    m.box((x0 + x1) / 2, y + 1.82, z, x1 - x0, .015, .015, '#d8d0c0'); n = max(3, round((x1 - x0) / .62))
    for i in range(n): u = x0 + (x1 - x0) * (i + .5) / n; h = .55 + .35 * m.R.random(); c = ['#f7f5f0', '#d8327a', '#f7f5f0', '#2f6fa8', '#e8c22e', '#f3ead8', '#c8302c'][m.R.integers(7)]; m.quad((u - .22, y + 1.8 - h, z + .04), (u + .22, y + 1.8 - h, z + .02), (u + .22, y + 1.8, z), (u - .22, y + 1.8, z), c, both=True)
def flatroof(m, W, D, H, far, x=0, z=0, par=.75, extras=True, seed=0):
    """a flat roof behind a painted parapet; a tank, a stair house, washing, a dog, plants"""
    m.quad((x + W / 2, H + .05, z), (x - W / 2, H + .05, z), (x - W / 2, H + .05, z + D), (x + W / 2, H + .05, z + D), '#b89478')
    def f():
        m.box(x, H, z + .1, W, par, .2, '#ffffff'); m.box(x, H, z + D - .1, W, par, .2, '#eee8e0'); [m.box(x + s * (W / 2 - .1), H, z + D / 2, .2, par, D, '#f1ebe2') for s in (-1, 1)]
    m.paint(f); m.box(x, H + par, z + .1, W + .12, .1, .32, CANT)
    if not extras: return
    r = m.R.random
    tank(m, x + W * (.28 if r() < .5 else -.28), H, z + D * .72, far, '#2c2c2e' if r() < .6 else '#d8cbb4')
    if W > 6.5 and r() < .75: s = -1 if r() < .5 else 1; q = x + s * W * .2; m.paint(lambda: m.box(q, H, z + D * .66, 2.4, 2.4, 2.6, '#f3ede4')); m.F(q - .4, q + .4, H + .05, H + 2.0, z + D * .66 - 1.33, WOOD_)
    if r() < .55: wash(m, x - W * .36, x + W * .2, H, z + D * .36, far)
    if not far and r() < .5: pots(m, x + W * .1, H + par + .1, z + .1, W * .6, 4)
    if not far and r() < .35: dog(m, x - W * .3, H + par + .02, z + .25)
def dog(m, x, y, z, col=None):
    """a dog on a wall, looking down at the street"""
    c = col or ['#8a5f3a', '#d8c4a4', '#3a302a', '#b08050'][m.R.integers(4)]; m.lathe(x, y + .34, z - .24, [(.11, 0), (.15, .25), (.15, .5), (.10, .66)], 7, c, axis=(0, .12, 1)); m.ball(x, y + .62, z - .34, .13, c, 7); m.lathe(x, y + .58, z - .42, [(.075, 0), (.045, .16)], 6, tint(c, .9), axis=(0, -.1, -1)); [m.lathe(x + s * .08, y + .7, z - .32, [(.045, 0), (.003, .11)], 4, tint(c, .7)) for s in (-1, 1)]; [m.lathe(x + s * .08, y, z + q, [(.03, 0), (.045, .36)], 5, c) for s in (-1, 1) for q in (-.2, .3)]; m.rod((x, y + .5, z + .4), (x + .06, y + .78, z + .56), .03, .015, 4, c)


def candle(m, x, y, z, h=.22, r=.035, far=False, flame=1.0):
    m.lathe(x, y, z, [(r, 0), (r, h)], 4 if far else 6, '#eccf9c', .17); m.lathe(x, y + h, z, [(r * .3, 0), (r * .85, r * 1.2), (0, r * 4.4)], 3 if far else 5, '#ff9a2e', flame)
def marigolds(m, x, y, z, w, d, n, h=.12):
    """a bed of marigold heads"""
    for _ in range(n): r = .055 + .05 * m.R.random(); m.ball(x + (m.R.random() - .5) * w, y + h * m.R.random(), z + (m.R.random() - .5) * d, r, [MARI, MARI2, '#e8761a'][m.R.integers(3)], 5, .06)
def bunting(m, x0, x1, y, z, n, sag=.6, k=1, both=True):
    """cut paper on a string from x0 to x1: seven colours, each sheet with a pierced pattern"""
    for i in range(n):
        u = (i + .5) / n; x = x0 + (x1 - x0) * u; q = y - sag * 4 * u * (1 - u); c = PAPER[i % 7]; w = abs(x1 - x0) / n * .43; h = .62 * k
        m.quad((x - w, q - h * .8, z), (x + w, q - h * .8, z), (x + w, q, z), (x - w, q, z), c, .05, both=both); [m.quad((x - w + 2 * w * j / 4, q - h, z), (x - w + 2 * w * (j + .8) / 4, q - h, z), (x - w + 2 * w * (j + .8) / 4, q - h * .8, z), (x - w + 2 * w * j / 4, q - h * .8, z), c, .05, both=both) for j in range(4)]
        for e, f, s in ((0, .42, .17), (-.5, .2, .09), (.5, .2, .09), (-.5, .62, .09), (.5, .62, .09)): a, b = x + e * w, q - f * h; r = s * w * 1.6; [m.quad((a - r, b, z + o), (a, b - r, z + o), (a + r, b, z + o), (a, b + r, z + o), tint(c, .45), both=True) for o in ((-.006, .006) if both else (-.006,))]
    P = [(x0 + (x1 - x0) * u, y - sag * 4 * u * (1 - u), z) for u in np.linspace(0, 1, 9)]; [m.rod(a, b, .012, .012, 3, '#d8cfc0') for a, b in zip(P, P[1:])]


SKIN = ['#c98f68', '#a86c48', '#8a5638', '#d8a078']
def figure(m, x=0, y=0, z=0, k=1, top='#f3ead8', skirt=None, shawl=None, hat=None, hair='#1e1816', face=None, arms='down', turn=0, hold=None, far=False, long=True):
    """someone who stands and looks along -z: a long skirt or trousers, a shawl, a hat, a face that may be painted for the day; holds a candle, a guitar, flowers"""
    n = 5 if far else 9; s = SKIN[m.R.integers(4)]
    def f():
        if skirt: m.lathe(0, 0, 0, [(.36, 0), (.33, .12), (.20, .72), (.155, .98)], n + 2, skirt)
        else: [m.lathe(e * .09, 0, 0, [(.075, 0), (.085, .45), (.10, .88)], n - 2, tint('#2a2624', 1)) for e in (-1, 1)]; far or [m.box(e * .09, 0, -.05, .11, .08, .27, '#181412') for e in (-1, 1)]
        m.lathe(0, .88, 0, [(.155, 0), (.17, .18), (.20, .40), (.17, .53), (.065, .60), (.055, .68)], n, top)
        if shawl: m.lathe(0, 1.02, 0, [(.27, 0), (.25, .22), (.17, .42), (.09, .49)], n, shawl)
        m.ball(0, 1.62, 0, .115, '#f4efe6' if face else s, n - 1, sy=1.16); m.ball(0, 1.665, .03, .122, hair, n - 1, sy=1.0)
        if not far:
            if face: [m.ball(e * .043, 1.635, -.098, .026, '#1a1412', 5) for e in (-1, 1)]; m.ball(0, 1.60, -.114, .010, '#1a1412', 4); m.box(0, 1.555, -.108, .07, .012, .01, '#1a1412'); [m.ball(e, 1.745, -.04 + abs(e) * .4, .038, [MARI, MAGENTA, '#c8302c'][j % 3], 5) for j, e in enumerate((-.09, -.045, 0, .045, .09))] if skirt else None
            else: [m.ball(e * .04, 1.635, -.108, .012, '#1a1412', 4) for e in (-1, 1)]
            m.ball(0, 1.62, -.118, .016, s if not face else '#e8e2d6', 4) if not face else None
        if hat: m.lathe(0, 1.70, 0, [(.27, 0), (.275, .02), (.12, .03), (.105, .15), (.05, .17), (0, .172)], n, hat)
        sh = lambda e: (e * .19, 1.38, 0); A = shawl or top
        def arm(e, el, ha): m.rod(sh(e), el, .052, .044, 5, A); m.rod(el, ha, .04, .032, 5, s); far or m.ball(*ha, .042, s, 5)
        if arms == 'hold': [arm(e, (e * .22, 1.12, -.08), (e * .05, 1.16, -.28)) for e in (-1, 1)]
        elif arms == 'play': arm(-1, (-.26, 1.12, -.06), (-.10, 1.02, -.24)); arm(1, (.30, 1.16, -.10), (.36, 1.30, -.26))
        elif arms == 'up': [arm(e, (e * .30, 1.55, -.05), (e * .26, 1.85, -.08)) for e in (-1, 1)]
        else: [arm(e, (e * .25, 1.12, .02), (e * .22, .88, -.05)) for e in (-1, 1)]
        if hold == 'candle': candle(m, 0, 1.16, -.30, .20, .030, far)
        elif hold == 'flowers': marigolds(m, 0, 1.18, -.30, .26, .16, 4 if far else 11, .16)
        elif hold == 'guitar': guitar(m, far)
    m.turned(f, x, z, turn, y, k)
def guitar(m, far, col='#c07a3a'):
    m.lathe(-.10, 1.02, -.235, [(.17, 0), (.18, .03), (.18, .09), (.0, .091)], 7 if far else 12, col, 0, .3, axis=(0, 0, -1)); m.lathe(.08, 1.09, -.235, [(.125, 0), (.13, .03), (.13, .09), (0, .091)], 7 if far else 11, col, 0, .3, axis=(0, 0, -1)); m.rod((.14, 1.11, -.30), (.52, 1.38, -.30), .026, .022, 4, '#3a2418'); far or m.lathe(-.0, 1.055, -.33, [(.05, 0), (0, .002)], 8, '#1a100c', axis=(0, 0, -1))


# ---- [second round] letters painted on a shop's board, five dots wide and seven high; runs of dots drawn as one
_F = {'A': '01110 10001 10001 11111 10001 10001 10001', 'B': '11110 10001 11110 10001 10001 10001 11110', 'C': '01111 10000 10000 10000 10000 10000 01111', 'D': '11110 10001 10001 10001 10001 10001 11110', 'E': '11111 10000 11110 10000 10000 10000 11111', 'F': '11111 10000 11110 10000 10000 10000 10000', 'G': '01111 10000 10000 10011 10001 10001 01111', 'H': '10001 10001 11111 10001 10001 10001 10001',
      'I': '11111 00100 00100 00100 00100 00100 11111', 'J': '00111 00010 00010 00010 00010 10010 01100', 'L': '10000 10000 10000 10000 10000 10000 11111', 'M': '10001 11011 10101 10101 10001 10001 10001', 'N': '10001 11001 10101 10011 10001 10001 10001', 'O': '01110 10001 10001 10001 10001 10001 01110', 'P': '11110 10001 10001 11110 10000 10000 10000', 'Q': '01110 10001 10001 10001 10101 10010 01101',
      'R': '11110 10001 10001 11110 10100 10010 10001', 'S': '01111 10000 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100 00100', 'U': '10001 10001 10001 10001 10001 10001 01110', 'V': '10001 10001 10001 10001 01010 01010 00100', 'Y': '10001 10001 01010 00100 00100 00100 00100', 'Z': '11111 00001 00010 00100 01000 10000 11111', ' ': '0 0 0 0 0 0 0'}
_ACC = {'\u00c1': 'A', '\u00c9': 'E', '\u00cd': 'I', '\u00d3': 'O', '\u00da': 'U', '\u00d1': 'N'}
def letters(m, text, x, y, z, h, wide, col, glow=0):
    """text on a wall that looks along -z, its middle at x, its foot at y, h high, at most `wide` across"""
    u = min(h / 7, wide / (6 * len(text) - 1)); W = (6 * len(text) - 1) * u; q = x + W / 2
    for ch in text:      # (seen from -z, +x lies to the left)
        g = _F[_ACC.get(ch, ch)].split()
        for r, line in enumerate(g):
            c = 0
            while c < len(line):
                if line[c] == '1':
                    e = c
                    while e < len(line) and line[e] == '1': e += 1
                    m.F(q - e * u, q - c * u, y + (6 - r) * u, y + (7 - r) * u, z, col, glow); c = e
                else: c += 1
        if ch in _ACC: m.F(q - 3.6 * u, q - 1.8 * u, y + 7.5 * u, y + 8.3 * u, z, col, glow)
        q -= 6 * u
SHOPS = [('DULCES', 0), ('PANADER\u00cdA', 1), ('VELAS', 2), ('TALAVERA', 3), ('SOMBREROS', 4), ('LIBROS', 5), ('JUGOS', 6), ('FLORES', 7), ('M\u00daSICA', 8), ('CAF\u00c9', 9), ('CALAVERAS', 0), ('BARRO Y PLATA', 3), ('PAPEL', 5), ('CHOCOLATE', 9)]
def goods(m, kind, x, a, z=-.14):
    """what stands on a shop's three shelves, a half their width, x their middle"""
    X = lambda n: [x - a + .2 + (2 * a - .4) * i / (n - 1) for i in range(n)]; R = m.R; P = PAPER
    for k, y in enumerate((1.0, 1.6, 2.2)):
        if kind == 0:
            for i, u in enumerate(X(6)): m.ball(u, y + .11, z, .10, '#f6f0e4', 7, .26, sy=1.08); [m.ball(u + e * .038, y + .125, z - .088, .025, ['#d8327a', '#2f8f8a', '#6a3f9a'][(i + k) % 3], 4, .1) for e in (-1, 1)]
        elif kind == 1: [m.lathe(u, y, z, [(.13, 0), (.14, .05), (.10, .12), (0, .15)], 8, ['#c98a48', '#d89a52', '#b87838'][(i + k) % 3], .20) for i, u in enumerate(X(5))]
        elif kind == 2: [m.lathe(u, y, z, [(.045, 0), (.045, .22 + .16 * R.random())], 6, ['#f3e4c0', '#c8302c', '#f3e4c0', '#6a3f9a', '#e8a12e'][(i + k) % 5], .26) for i, u in enumerate(X(9))]
        elif kind == 3: [m.lathe(u, y, z, [(.05, 0), (.11, .10), (.10, .22), (.05, .30), (.07, .34)], 8, ['#2f5fa8', '#f3ead8', '#b8603c', '#e8c22e', '#2f8f8a'][(i * 2 + k) % 5], .18, .3) for i, u in enumerate(X(5))]
        elif kind == 4: [m.lathe(u, y, z, [(.19, .02), (.20, .05), (.09, .05), (.08, .19), (0, .21)], 10, ['#d8b878', '#1e1a1c', '#e2cf9a', '#7a4a2a'][(i + k) % 4], .16) for i, u in enumerate(X(4))]
        elif kind == 5:
            u = x - a + .12
            while u < x + a - .14: w = .05 + .05 * R.random(); m.box(u + w / 2, y, z, w * .9, .24 + .12 * R.random(), .14, P[R.integers(7)] if R.random() < .5 else ['#5a3a2a', '#2f4a5a', '#6a2a2a', '#d8c8a0'][R.integers(4)], glow=.16); u += w
        elif kind == 6: [m.lathe(u, y, z, [(.05, 0), (.055, .16), (.03, .22), (.03, .27)], 7, ['#e8761a', '#c8302c', '#e8c22e', '#6f9a3a', '#d8327a'][(i + k) % 5], .34) for i, u in enumerate(X(7))]
        elif kind == 7: [(m.lathe(u, y, z, [(.07, 0), (.09, .13)], 6, '#a85a36', .12), marigolds(m, u, y + .19, z, .16, .12, 4, .08)) for u in X(5)]
        elif kind == 8: [(m.lathe(u, y + .02, z + .02, [(.12, 0), (.13, .02), (.12, .06), (0, .061)], 9, ['#c07a3a', '#8a4a26'][(i + k) % 2], .2, .3, axis=(0, 0, -1)), m.box(u, y + .10, z - .02, .035, .34, .03, '#3a2418', glow=.1)) for i, u in enumerate(X(4))]
        else: [m.lathe(u, y, z, [(.05, 0), (.075, .10), (.065, .10), (.05, .02)], 7, ['#a8583a', '#f3ead8', '#2f5fa8'][(i + k) % 3], .22) for i, u in enumerate(X(6))]
