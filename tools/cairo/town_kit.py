"""[cairo, 25 Dec 2026] Old Cairo's models: lane houses with wooden lattice windows, arcades of shops, the twin-towered gate, domes and minarets over the roofs, the Citadel, stalls, lanterns and shades."""
from .models import *
from . import statues
K = 'town'; CLOTH = [['#c8452f', '#f0e2c4'], ['#2f6f8a', '#f0e2c4'], ['#d9942c', '#f0e2c4'], ['#4a7a4a', '#f0e2c4'], ['#8a3a4a', '#e8d4a8']]
WORDS = ['قهوة', 'بهارات', 'فوانيس', 'خبز', 'عصير', 'نحاس', 'سجاد', 'شاي', 'كتب', 'فواكه', 'حلويات', 'عطور']      # coffee, spices, lanterns, bread, juice, copper, carpets, tea, books, fruit, sweets, perfumes
BOARDS = ['#2f5a4a', '#7a2a2a', '#1f4a6a', '#6a4a1a', '#3a3a5a', '#2a5a5a']


def lattice(m, x, y0, y1, z, w, deep, far, lit=.5):
    """a mashrabiya: a box of turned wood hung on the wall, lamplight behind its lattice"""
    h = y1 - y0; m.box(x, y0, z - deep / 2, w, h, deep, WOOD); m.box(x, y0 - .14, z - deep / 2, w + .22, .14, deep + .16, WOOD2); m.box(x, y1, z - deep / 2, w + .26, .13, deep + .2, WOOD2)
    if far: m.F(x - w * .42, x + w * .42, y0 + h * .34, y1 - .12, z - deep - .012, '#c98a4a', lit * .55); return
    m.F(x - w / 2 + .09, x + w / 2 - .09, y0 + h * .34, y1 - .1, z - deep - .01, '#e09a4e', lit)
    for s in (-1, 1): X = x + s * (w / 2 + .01); a, b = (z - deep + .08, z - .06) if s < 0 else (z - .06, z - deep + .08); m.quad((X, y0 + h * .34, b), (X, y0 + h * .34, a), (X, y1 - .1, a), (X, y1 - .1, b), '#e09a4e', lit * .8, both=True)
    n = max(5, round(w / .17)); [m.box(x - w / 2 + (i + .5) * w / n, y0 + h * .34, z - deep - .03, .045, h * .62, .035, WOOD2) for i in range(n)]; [m.box(x, y0 + h * q, z - deep - .035, w, .045, .035, WOOD2) for q in np.linspace(.34, .94, 6)]
    [m.box(x - w / 2 + (i + .5) * w / 3, y0 + .1, z - deep - .02, w / 3 - .12, h * .24, .03, tint(WOOD, 1.25)) for i in range(3)]
    for s in (-1, 1): m.quad((x + s * w * .36, y0 - .14, z - deep), (x + s * w * .36 + .12, y0 - .14, z - deep), (x + s * w * .36 + .12, y0 - .8, z), (x + s * w * .36, y0 - .8, z), WOOD2, both=True)
def window(m, x, y0, y1, w, far, kind='r', lit=.6, z=0, frame=LIME, shut=None):
    """an arched window set in, a frame of pale stone, wooden shutters"""
    g = lit; P = outline(kind, x, y0, y1, w, 3 if far else 7); c = LIT if g else '#3a3230'
    if far: m.poly(outline(kind, x, y0 - .08, y1, w, 3, .14), z - .03, frame); m.poly(P, z - .06, c, g); return
    m.poly(P, z - .012, c, g, 0 if g else .3); m.band(P, outline(kind, x, y0, y1, w, 7, .17), z - .13, frame); [m.quad((*a, z - .012), (*a, z - .13), (*b, z - .13), (*b, z - .012), tint(frame, .7), both=True) for a, b in zip(P, P[1:])]
    m.box(x, y0 - .15, z - .13, w + .5, .15, .3, frame); m.box(x, y0, z - .05, .05, y1 - y0 + (w * .3 if kind != 's' else 0), .04, WOOD2); m.box(x, (y0 + y1) / 2, z - .05, w, .05, .04, WOOD2)
    if shut: [(m.box(x + s * (w * .76 + .2), y0, z - .06, w * .5, y1 - y0 + w * .1, .06, shut), [m.box(x + s * (w * .76 + .2), y0 + (y1 - y0) * q, z - .1, w * .42, .05, .03, tint(shut, .75)) for q in (.2, .45, .7, .95)]) for s in (-1, 1)]
def shop(m, x, w, h, far, i, lit=.9):
    """an open shop under the house: shelves of wares in lamplight, a cloth over it, its board"""
    R = m.R; c = CLOTH[i % 5]; m.F(x - w / 2, x + w / 2, 0, h, -.01, '#8a5a34', .42 * lit); m.box(x - w / 2 - .12, 0, -.08, .24, h + .1, .3, WOOD2); m.box(x + w / 2 + .12, 0, -.08, .24, h + .1, .3, WOOD2); m.box(x, h, -.08, w + .5, .22, .32, WOOD2)
    if far: [m.F(x - w * .4, x + w * .4, y, y + .3, -.03, k, .5) for y, k in ((.9, '#d98a3a'), (1.6, '#b8583a'), (2.2, '#e0b050'))]
    else:
        W = [['#d98a3a', '#e0b050', '#b8482a', '#c9a23a'], ['#c8743a', '#e6c27a', '#8a4a2a', '#d9b46a'], ['#3a8a9a', '#e08a3a', '#c83a4a', '#e8c04a'], ['#d9a441', '#b97a2e', '#e8c878', '#a8642a']][i % 4]
        for y in (.75, 1.35, 1.95, 2.5):
            if y > h - .3: break
            m.box(x, y - .06, -.16, w - .1, .05, .30, WOOD); n = int(w / .34); [m.lathe(x - w / 2 + (j + .7) * (w - .2) / n, y, -.18, [(.05, 0), (.13, .06), (.12, .22), (.05, .32)], 6, W[(j * 7 + int(y * 10)) % 4], .30) for j in range(n)]
        lantern(m, x - w * .28, h - .1, -.55, .9, far, i=i); lantern(m, x + w * .28, h - .3, -.6, 1.05, far, i=i + 2)
    awning(m, x, h + .30, -.12, w + .7, 1.35, .62, c, far); board(m, WORDS[i % 12], x, h + .78, -.14, min(w, 3.0), .74, far, BOARDS[i % 6])
def top(m, W, D, H, far, i):
    """the roof and what lives on it: a stepped parapet, a pigeon loft, a tank, washing, a dish"""
    R = m.R; m.box(0, H - .05, D / 2, W, .1, D, '#c2a27c'); s = .9
    if i % 3 == 0 and not far: n = int(W / 1.1); [(m.box(-W / 2 + (j + .5) * W / n, H, .14, W / n * .72, .55, .28, LIME), m.box(-W / 2 + (j + .5) * W / n, H + .55, .14, W / n * .36, .34, .28, LIME)) for j in range(n)]
    else: m.paint(lambda: m.box(0, H, .13, W, s, .26, WHITE))
    m.paint(lambda: [m.box(q * (W / 2 - .12), H, D / 2, .24, s, D, '#efe6da') for q in (-1, 1)] + [m.box(0, H, D - .13, W, s, .26, '#efe6da')])
    if i % 4 == 1: [m.rod((W * .2 + a, H, D * .4 + b), (W * .2 + a * .8, H + 3.4, D * .4 + b * .8), .06, .05, 4, WOOD) for a in (-.9, .9) for b in (-.9, .9)]; m.box(W * .2, H + 3.3, D * .4, 2.2, 1.5, 2.2, '#a9764a'); m.lathe(W * .2, H + 4.8, D * .4, [(1.7, 0), (.02, 1.0)], 4, '#8a5a3a')
    if i % 4 == 2: m.lathe(-W * .22, H, D * .5, [(.7, 0), (.72, 1.3), (.3, 1.5)], 6 if far else 10, '#c9c2b4'); m.box(W * .2, H, D * .55, 3.0, 2.3, 2.6, '#cfae88'); m.F(W * .2 - .4, W * .2 + .4, H + .2, H + 1.9, D * .55 - 1.31, LIT, .6)
    if i % 4 == 3: m.box(-W * .1, H, D * .5, 3.4, 2.5, 3.0, '#d4b48c'); [m.rod((q, H, D * .28), (q, H + 2.1, D * .28), .04, .04, 4, WOOD) for q in (-W * .36, W * .36)]; [m.quad((-W * .33 + j * W * .66 / 6 + .75, H + 2.0, D * .28), (-W * .33 + j * W * .66 / 6, H + 2.0, D * .28), (-W * .33 + j * W * .66 / 6 + .05, H + .95, D * .28 + .1), (-W * .33 + j * W * .66 / 6 + .7, H + .9, D * .28 + .1), ['#f0e6d6', '#c8604a', '#4f86a8', '#e8c878'][j % 4], both=True) for j in range(6)]
def house(W, D, hs, seed, style, shops=0, stone=False):
    """hs: storey heights; style 'm' lattice boxes, 'a' arched windows, 'b' both"""
    def f(far):
        m = V(seed); H = sum(hs); lo, hi = ('#d8c09a', '#f2e2c4') if stone else ('#cbb9a8', WHITE); i = seed % 12
        def w():
            m.grad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), lo, hi, up=.12)
            for s in (-1, 1): x = s * W / 2; a, b = (0, D) if s > 0 else (D, 0); m.grad((x, 0, b), (x, 0, a), (x, H, a), (x, H, b), tint(lo, .97), tint(hi, .95), up=.04)
            m.grad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H, D), (-W / 2, H, D), lo, hi)
        m.paint(w); m.box(0, -1.2, D / 2, W + .1, 1.35, D + .1, LIME2)
        if stone:      # courses of red and cream
            for j in range(int(hs[0] / .62)): j % 2 or m.F(-W / 2 - .01, W / 2 + .01, .3 + j * .62, .92 + j * .62, -.015, '#b86a48')
        y = hs[0]; m.box(0, y - .12, -.06, W + .1, .22, .22, LIME)
        if shops: n = shops; sw = (W - .6) / n - .7; [shop(m, -W / 2 + .3 + (j + .5) * (W - .6) / n, sw, hs[0] - 1.35, far, i + j) for j in range(n)]
        else:
            c = -W * .2; P = outline('r', c, 0, 2.3, 1.7, 3 if far else 9); m.poly(P, -.02, WOOD, .06); m.band(P, outline('r', c, 0, 2.3, 1.7, 3 if far else 9, .34), -.14, LIME)
            if not far: [m.box(c + s * .42, .25 + k * .9, -.05, .62, .72, .05, tint(WOOD, 1.3)) for s in (-1, 1) for k in (0, 1)]; [m.ball(c + s * .1, 1.3, -.1, .05, BRASS, 5) for s in (-1, 1)]; lantern(m, c + 1.45, 3.4, -.4, .9, far, i=i)
            for x in (W * .12, W * .36): window(m, x, 1.5, 2.7, .8, far, 's', .5 if m.R.random() < .6 else 0); far or [m.box(x + q, 1.5, -.09, .04, 1.2, .04, DARK) for q in (-.26, 0, .26)]
        for k, h in enumerate(hs[1:]):
            n = max(2, round(W / 3.1)); L = 'mab'.index(style)
            for j in range(n):
                x = -W / 2 + (j + .5) * W / n; big = (style == 'm' and (j + k) % 2 == 0) or (style == 'b' and j == n // 2)
                if big: lattice(m, x, y + .55, y + h - .45, 0, min(2.3, W / n * .74), .72, far, .6 if m.R.random() < .7 else .22)
                else: window(m, x, y + .95, y + h * .60, 1.0, far, 'r' if style != 'm' or k % 2 else 's', .65 if m.R.random() < .5 else 0, shut=['#3f6a5a', '#5a7a8a', '#7a5a3a'][seed % 3] if (j + k) % 3 == 1 else None)
            y += h; k < len(hs) - 2 and m.box(0, y - .1, -.04, W + .06, .16, .16, LIME)
        for s in (-1, 1):      # its ends: never bare
            for zz in np.linspace(D * .2, D * .8, max(2, round(D / 4))):
                for yy in np.cumsum(hs)[:-1] if len(hs) > 1 else ():
                    X = s * (W / 2 + .02); a, b = zz - .5, zz + .5; q = (a, b) if s > 0 else (b, a); g = .6 if m.R.random() < .4 else 0; m.quad((X, yy + .9, q[1]), (X, yy + .9, q[0]), (X, yy + 2.1, q[0]), (X, yy + 2.1, q[1]), LIT if g else '#4a3c34', g, both=True); far or m.box(X, yy + .74, zz, .2, .14, 1.4, LIME); far or m.box(X, yy + 2.1, zz, .2, .16, 1.4, LIME)
        for yy in np.cumsum(hs)[:-1]: m.F(-W * .3, -W * .3 + 1, yy + .9, yy + 2.0, D + .02, '#4a3c34')
        top(m, W, D, H, far, i); return m
    return f
for n, W, D, hs, st, sh, ab in (('ca_h1', 9.2, 10, (4.4, 3.5, 3.3), 'm', 2, 0), ('ca_h2', 8.0, 9, (4.4, 3.4, 3.4, 3.2), 'b', 1, 0), ('ca_h3', 11.4, 11, (4.6, 3.6, 3.4), 'a', 3, 1), ('ca_h4', 7.2, 9, (4.2, 3.4, 3.2), 'm', 0, 0), ('ca_h5', 10.0, 10, (4.4, 3.6, 3.4, 3.4), 'm', 2, 1), ('ca_h6', 8.6, 9, (4.4, 3.3), 'b', 2, 0), ('ca_h7', 12.4, 12, (4.8, 3.8, 3.6), 'b', 3, 1), ('ca_h8', 7.6, 9, (4.3, 3.5, 3.3, 3.0), 'a', 0, 0), ('ca_h9', 9.6, 10, (4.4, 3.5, 3.2), 'b', 0, 1)): thing(n, K, W, D, 700, glow=[9, '#ffb868', .5, 3.2])(house(W, D, hs, 11 + int(n[-1]) * 7, st, sh, ab))


def block(W, D, H, seed):      # what lies behind the lanes: seen only over the roofs
    def f(far):
        m = V(seed); m.paint(lambda: m.box(0, 0, 0, W, H, D, WHITE)); m.box(0, H - .6, 0, W + .3, .3, D + .3, LIME)
        for s in (-1, 1):
            for j in range(int(W / 3.4)):
                for y in np.arange(H - 3.0, H - 9.5, -3.2): x = -W / 2 + (j + .6) * 3.4; g = .6 if m.R.random() < .42 else 0; (m.F(x - .5, x + .5, y, y + 1.4, -D / 2 - .02, LIT if g else '#5a4a40', g) if s < 0 else m.quad((x - .5, y, D / 2 + .02), (x + .5, y, D / 2 + .02), (x + .5, y + 1.4, D / 2 + .02), (x - .5, y + 1.4, D / 2 + .02), LIT if g else '#5a4a40', g))
            for j in range(int(D / 3.6)):
                for y in np.arange(H - 3.0, H - 9.5, -3.2): z = -D / 2 + (j + .6) * 3.6; X = s * (W / 2 + .02); g = .6 if m.R.random() < .42 else 0; m.quad((X, y, z - .5), (X, y, z + .5), (X, y + 1.4, z + .5), (X, y + 1.4, z - .5), LIT if g else '#5a4a40', g, both=True)
        m.box(W * .2, H, D * .1, 3.4, 2.4, 3.2, '#d2b189'); m.lathe(-W * .25, H, 0, [(.8, 0), (.8, 1.5), (.02, 1.8)], 7, '#c9c0b0'); seed % 2 and (m.box(-W * .1, H + 2.6, -D * .25, 2.4, 1.6, 2.4, '#a9764a'), [m.rod((-W * .1 + a, H, -D * .25 + b), (-W * .1 + a, H + 2.6, -D * .25 + b), .07, .07, 4, WOOD) for a in (-1, 1) for b in (-1, 1)]); return m
    return f
for i, (W, D, H) in enumerate(((16, 14, 13.5), (20, 15, 16), (14, 13, 11), (18, 18, 18.5))): thing(f'ca_block{i}', K, W, D, 1500)(block(W, D, H, 90 + i))


def balconyring(m, x, y, z, r, far, col=LIME):
    s = 10 if far else 20; m.lathe(x, y - .9, z, [(r * .74, 0), (r * .92, .4), (r * 1.28, .9), (r * 1.28, 1.05), (r * .8, 1.06)], s, col)
    if far: m.lathe(x, y + .1, z, [(r * 1.24, 0), (r * 1.24, .9)], s, tint(col, .86)); return
    [m.box(x + r * 1.22 * math.cos(a), y + .12, z + r * 1.22 * math.sin(a), .1, .85, .1, col) for a in np.linspace(0, 6.283, 17)[:-1]]; m.lathe(x, y + .95, z, [(r * 1.28, 0), (r * 1.28, .14), (r * 1.14, .14)], s, col)
def finial(m, x, y, z, k): m.lathe(x, y, z, [(.05 * k, 0), (.14 * k, .3 * k), (.05 * k, .55 * k), (.10 * k, .8 * k), (.03 * k, 1.05 * k), (.03 * k, 1.5 * k)], 6, GOLD, .2, .6)
def minaret(m, x, z, y, H, r, far, kind=0):
    """0: Mamluk, square, eight-sided, round, a carved bulb on columns; 1: a pencil"""
    s = 8 if far else 16
    if kind: m.lathe(x, y, z, [(r * 1.25, 0), (r * 1.2, H * .12), (r, H * .16), (r * .94, H * .5)], s, LIME); balconyring(m, x, y + H * .5, z, r * .94, far); m.lathe(x, y + H * .5, z, [(r * .86, 0), (r * .82, H * .24)], s, LIME); balconyring(m, x, y + H * .73, z, r * .82, far); m.lathe(x, y + H * .73, z, [(r * .7, 0), (r * .68, H * .08), (r * .8, H * .085), (.05, H * .26)], s, LEAD, 0, .3); finial(m, x, y + H * .985, z, 1.6); return
    q = r * 1.7; m.box(x, y, z, q, H * .34, q, LIME)
    far or [m.box(x, y + H * .34 * k, z, q + .1, .5, q + .1, '#b8704e') for k in (.2, .45, .7)]
    m.box(x, y + H * .34, z, q * 1.1, .4, q * 1.1, LIME); m.lathe(x, y + H * .34, z, [(r * .86, .4), (r * .80, H * .28)], 8, tint(LIME, .97)); balconyring(m, x, y + H * .62, z, r * .82, far); m.lathe(x, y + H * .62, z, [(r * .62, 0), (r * .58, H * .16)], s, LIME); balconyring(m, x, y + H * .78, z, r * .60, far)
    [m.rod((x + r * .42 * math.cos(a), y + H * .78, z + r * .42 * math.sin(a)), (x + r * .42 * math.cos(a), y + H * .87, z + r * .42 * math.sin(a)), .11, .11, 4 if far else 6, LIME) for a in np.linspace(0, 6.283, 9)[:-1]]; m.lathe(x, y + H * .87, z, [(r * .62, 0), (r * .62, .35), (r * .36, .5), (r * .52, H * .035), (r * .46, H * .06), (.08, H * .10)], s, LIME); finial(m, x, y + H * .965, z, 1.4)
def dome(m, x, y, z, r, h, far, col=LIME, ribs=24):
    P = [(r * f, h * g) for f, g in ((1, 0), (1.02, .16), (.98, .36), (.86, .58), (.62, .79), (.32, .93), (.03, 1.0))]; m.lathe(x, y, z, P, 12 if far else 28, col); finial(m, x, y + h, z, r * .16 + .5)
    if not far and ribs:
        for i in range(ribs):
            a = i / ribs * 6.2832; c, s = math.cos(a), math.sin(a)
            for (r0, y0), (r1, y1) in zip(P, P[1:-1]): w = .035 * r * (r0 / r); w1 = .035 * r * (r1 / r); m.quad((x + c * r0 * 1.02 + s * w, y + y0, z + s * r0 * 1.02 - c * w), (x + c * r0 * 1.02 - s * w, y + y0, z + s * r0 * 1.02 + c * w), (x + c * r1 * 1.02 - s * w1, y + y1, z + s * r1 * 1.02 + c * w1), (x + c * r1 * 1.02 + s * w1, y + y1, z + s * r1 * 1.02 - c * w1), tint(col, 1.1))
def merlons(m, x0, x1, y, z, far, col=LIME, k=1.0, d=.5):
    n = max(1, int((x1 - x0) / (1.7 * k)))
    if far: m.box((x0 + x1) / 2, y, z, x1 - x0, .8 * k, d, tint(col, .95)); return
    [(m.box(x0 + (j + .5) * (x1 - x0) / n, y, z, 1.1 * k, .8 * k, d, col), m.box(x0 + (j + .5) * (x1 - x0) / n, y + .8 * k, z, .5 * k, .5 * k, d, col)) for j in range(n)]
@thing('ca_dome', K, 26, 26, 5000, glow=[20, '#ffc27a', .5, 6])
def mosque(far):      # a domed tomb and its minaret, striped in red and cream
    m = V(140); m.box(0, 0, 12, 24, 13, 22, LIME); [m.box(0, .8 + 1.8 * j, 12, 24.1, .9, 22.1, '#bf7a58') for j in range(7)] if not far else [m.box(0, 3 + 4 * j, 12, 24.1, 1.4, 22.1, '#c58a66') for j in range(3)]; merlons(m, -12, 12, 13, 1.2, far); P = outline('r', 0, 0, 6, 4.2, 9); m.poly(P, -.03 + 1, WOOD2, .2); m.band(P, outline('r', 0, 0, 6, 4.2, 9, .9), .86, LIME)
    for x in (-8, 8): window(m, x, 4, 7, 1.6, far, 'r', .7, z=1)
    m.lathe(3.5, 13, 13, [(6.6, 0), (6.6, 1.2), (6.1, 1.5), (6.1, 4.6)], 12 if far else 28, LIME); dome(m, 3.5, 17.4, 13, 6.2, 8.6, far); minaret(m, -8, 6, 0, 41, 2.6, far); return m
for i, (H, r) in enumerate(((36, 2.3), (44, 2.7))): thing(f'ca_minaret{i}', K, 6, 6, 5000)(lambda far, H=H, r=r, i=i: (lambda m: (m.box(0, 0, 0, 7, 8, 7, LIME), minaret(m, 0, 0, 7, H, r, far), m)[-1])(V(150 + i)))


@thing('ca_gate', K, 34, 16, 3000, glow=[16, '#ffb060', 1.0, 6])
def gate(far):
    """the great stone gate: the road runs through under a round arch between two round towers, a minaret on each"""
    m = V(160); s = 14 if far else 36; r, H = 6.6, 21; A, top_, D = 4.7, 8.2, 15; C = '#dcc094'
    for q in (-1, 1):
        x = q * (A + r - .5); m.lathe(x, -1, r - 1.2, [(r * 1.06, 0), (r * 1.06, 2.2), (r, 2.5), (r, H + 1)], s, C); m.box(x, -1, r + 4.4, 2 * r - 1, H + 2, 9, C)
        if not far:
            for y in np.arange(1.6, H, 1.55): m.lathe(x, y, r - 1.2, [(r + .035, 0), (r + .035, .10)], s, tint(C, .72))
            for y in (6, 12): [m.F(x + e - .22, x + e + .22, y, y + 1.9, -1.22 + (r - math.sqrt(r * r - e * e)) - .06, DARK) for e in (-2.6, 0, 2.6)]
        for a in np.linspace(0, 6.283, (9 if far else 17))[:-1]: m.box(x + (r - .25) * math.cos(a), H, r - 1.2 + (r - .25) * math.sin(a), 1.25, 1.5, .6, C, yaw=-a + 1.571)
        minaret(m, x, r - 1.2, H, 32, 2.35, far)
        for z in (-1.9, D - .2): m.box(q * (A + .1), 3.6, z, .16, .8, .16, DARK); fire(m, q * (A + .1), 4.4, z, .34, 1.0, far)
    W = 2 * A; n = 5 if far else 14; P = outline('r', 0, -.6, top_ - A + 1.4, W, n)
    for z, sg in ((.6, -1), (D - 1, 1)):      # both faces of the wall over the arch
        Q = [(-A - 1.5, -.6), (-A - 1.5, H - 2)] + [(-A - 1.5 + (W + 3) * i / (len(P) - 5), H - 2) for i in range(1, len(P) - 5)] + [(A + 1.5, H - 2), (A + 1.5, -.6)]; Q = Q[:len(P)] if len(Q) >= len(P) else Q + [Q[-1]] * (len(P) - len(Q))
        for (a, b), (c, d) in zip(zip(P, P[1:]), zip(Q, Q[1:])): F = [(*a, z), (*b, z), (*d, z), (*c, z)]; m.quad(*F, C, both=True)
        for j, (a, b) in enumerate(zip(P[1:-1], P[2:-1])): u = lambda p, o: (p[0] * (1 + o / A), (top_ - A + 1.4) + (p[1] - (top_ - A + 1.4)) * (1 + o / A), z + sg * .12); m.quad(u(a, .02), u(b, .02), u(b, 1.1), u(a, 1.1), '#b8684a' if j % 2 else '#ecd9b2', both=True)
        board(m, 'خان الخليلي', 0, H - 7.6, z + .02, 6.6, 1.7, far, '#1f4a4a', '#f2d48a', .55) if sg < 0 else None
        merlons(m, -A - 1.4, A + 1.4, H - 2, z, far, C)
    for a, b in zip(P, P[1:]): m.quad((*a, .6), (*a, D - 1), (*b, D - 1), (*b, .6), tint(C, .78), .05, both=True)
    m.box(0, H - 2.2, D / 2, W + 2, .3, D - 2, C); [lantern(m, x, 9.0 - abs(x) * .25, z, 2.4, far, i=i) for i, (x, z) in enumerate(((0, 3), (-1.8, 7), (1.8, 7), (0, 11)))]; return m
@thing('ca_citadel', K, 230, 120, 12000)
def citadel(far):
    """the Citadel on its hill: walls with round towers, and over them the great mosque's domes and its two pencils"""
    m = V(170); S = '#d2b48c'; A = '#ddd0bc'; s = 10 if far else 20; P = [(-112, 18), (-70, -6), (-24, -16), (26, -16), (72, -4), (112, 22)]
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        L = math.hypot(x1 - x0, z1 - z0); yaw = -math.atan2(z1 - z0, x1 - x0); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; m.box(cx, -22, cz, L, 36, 3, S, yaw=yaw)
        n = int(L / 3.2); [m.box(x0 + (x1 - x0) * (j + .5) / n, 14, z0 + (z1 - z0) * (j + .5) / n, 1.9, 1.7, 1.6, S, yaw=yaw) for j in range(n)]
        far or [m.box(cx, y, cz, L + .1, .35, 3.2, tint(S, .8), yaw=yaw) for y in (-10, -3, 4, 10)]
    for x, z in P: m.lathe(x, -24, z, [(8.6, 0), (7.6, 20), (7.4, 41)], s, S); m.lathe(x, 17, z, [(8.2, 0), (8.2, 1.2), (7.0, 1.2)], s, S); [m.box(x + 7.6 * math.cos(a), 18.2, z + 7.6 * math.sin(a), 1.7, 1.6, .7, S, yaw=1.571 - a) for a in np.linspace(0, 6.283, 13)[:-1]]
    m.box(0, -10, 50, 200, 24, 70, S); z = 34; m.box(0, 12, z, 46, 22, 46, A); [m.box(0, 12 + y, z, 46.4, .6, 46.4, LIME) for y in (7, 14, 21.4)]
    for q in (-1, 1): [m.poly(outline('r', q * x, 16 + k * 7.4, 18.6 + k * 7.4, 2.4, 3 if far else 6), z - 23.1, LIT, .55) for x in (4, 11, 18) for k in (0, 1)]; [m.lathe(q * 16.5, 34, z + e * 16.5, [(5.4, 0), (5.4, 2)], s, A) or dome(m, q * 16.5, 36, z + e * 16.5, 5.4, 6.2, far, LEAD, 0) for e in (-1, 1)]
    for a in range(4): c, d = math.cos(a * 1.5708), math.sin(a * 1.5708); m.lathe(c * 13, 34, z + d * 13, [(9.6, 0), (9.2, 4.6), (7.2, 8.0), (4, 10), (.1, 10.6)], s, LEAD, 0, .25)
    m.lathe(0, 34, z, [(12.6, 0), (12.6, 10)], s + 6, A); [m.F(12.7 * math.sin(t) - .5, 12.7 * math.sin(t) + .5, 40, 42.6, z - 12.8 * math.cos(t) - .1, LIT, .7) for t in np.linspace(-1.1, 1.1, 9)]; dome(m, 0, 44, z, 12.8, 14.5, far, LEAD, 0)
    for q in (-1, 1): minaret(m, q * 25, z - 20, 12, 76, 2.5, far, 1)
    return m
@thing('ca_sabil', K, 9, 9, 700, glow=[10, '#ffc27a', .8, 3])
def sabil(far):      # the corner fountain house: bowed bronze grilles below, an open loggia above
    m = V(180); r = 4.3; s = 12 if far else 24; m.lathe(0, 0, 4.5, [(r + .3, 0), (r + .3, .5), (r, .5), (r, 4.6), (r + .5, 5.0), (r + .5, 5.2), (r - .2, 5.2)], s, '#ecdcbc'); m.box(0, 0, 7.5, 8.4, 10.4, 4, '#e2cda6')
    for t in (-.95, 0, .95): x, z = r * math.sin(t), 4.5 - r * math.cos(t); m.turned(lambda: (m.poly(outline('r', 0, 1.0, 3.2, 1.7, 3 if far else 8), -.04, '#c98a3a', .55), m.band(outline('r', 0, 1.0, 3.2, 1.7, 3 if far else 8), outline('r', 0, 1.0, 3.2, 1.7, 3 if far else 8, .26), -.14, '#f4e8cc'), far or [m.box(e, 1.0, -.09, .05, 2.6, .05, WOOD2) for e in (-.55, -.28, 0, .28, .55)]), x, z, -math.degrees(t))
    for t in np.linspace(-1.5, 1.5, 7): m.rod((3.7 * math.sin(t), 5.2, 4.5 - 3.7 * math.cos(t)), (3.7 * math.sin(t), 8.2, 4.5 - 3.7 * math.cos(t)), .16, .14, 5 if far else 8, '#f0e4c8')
    m.lathe(0, 8.2, 4.5, [(r, 0), (r, .5), (r + 1.4, .7), (r + 1.4, .85), (.3, 2.3)], s, WOOD); m.lathe(0, 5.3, 4.5, [(3.0, 0), (3.0, 2.9)], s, '#8a5a34', .35); return m


# ---------------------------------------------------------------- what stands and hangs in the lanes
@thing('ca_strings', K, reach=260, glow=[10, '#ffb45a', .9, 5])
def strings(far):      # across the lane, wall to wall (11.6 m): nine lanterns on two sagging lines
    m = V(200); y = lambda x: 6.6 - .9 * (1 - (x / 5.8) ** 2)
    for z in (-.8, .8): X = np.linspace(-5.8, 5.8, 9 if not far else 5); [m.rod((a, y(a), z), (b, y(b), z), .014, .014, 3, DARK) for a, b in zip(X, X[1:])]
    [lantern(m, x, y(x) - .05, z, 1.15 + .4 * (i % 3 == 1), far, i=i) for i, (x, z) in enumerate(((-4.6, -.8), (-3.2, .8), (-2.0, -.8), (-.9, .8), (.2, -.8), (1.4, .8), (2.6, -.8), (3.7, .8), (4.8, -.8)))]; return m
for i in range(3):
    @thing(f'ca_shade{i}', K, reach=320)
    def shade(far, i=i):      # cloth over the lane from roof to roof, 11.8 m wide, 7 m long, in plain stripes
        m = V(205 + i); c = CLOTH[(0, 2, 1)[i]]; cloth(m, ((5.9, 7.6, -3.5), (-5.9, 7.2, -3.5), (-5.9, 7.5, 3.5), (5.9, 7.1, 3.5)), 6 if far else 14, 2 if far else 5, c, .55, .06); return m
def stall(name, seed, w, fn, glow=[7, '#ffb868', .7, 2]):
    def f(far):
        m = V(seed); c = CLOTH[seed % 5]; [m.rod((x, 0, z), (x, 2.7 + (z > 0) * .3, z), .05, .05, 4, WOOD) for x in (-w / 2, w / 2) for z in (-.7, .8)]; cloth(m, ((w / 2 + .25, 2.65, -1.0), (-w / 2 - .25, 2.65, -1.0), (-w / 2 - .25, 3.05, .95), (w / 2 + .25, 3.05, .95)), 4 if far else 8, 1 if far else 3, c, .12, .08); m.box(0, 0, .1, w, .78, 1.2, WOOD); m.F(-w / 2, w / 2, .06, .72, -.52, tint(WOOD, 1.35)); fn(m, w, far); lantern(m, 0, 2.6, -.5, 1.0, far, i=seed); return m
    thing(name, K, reach=230, glow=glow, foot=.6)(f)
def cone(m, x, y, z, r, h, col, far): m.lathe(x, y, z, [(r * 1.08, -.16), (r * 1.1, 0)], 6 if far else 10, '#c9a878'); m.lathe(x, y, z, [(r, 0), (r * .55, h * .55), (.01, h)], 6 if far else 12, col, .05)
stall('st_spice', 220, 3.2, lambda m, w, far: [cone(m, -w / 2 + .32 + .52 * i, .94 + .16 * j, -.22 + .52 * j, .24, .36, ['#d8431f', '#f0b020', '#8a4a1a', '#d97a1a', '#a83a1a', '#c9a23a', '#5a7a2a'][(i * 3 + j * 2) % 7], far) for i in range(6) for j in range(2)])
def fruit(m, w, far): [(m.box(-w / 2 + .4 + .76 * i, .74 + .14 * j, -.2 + .56 * j, .68, .16, .5, '#b98a54'), [m.ball(-w / 2 + .18 + .76 * i + .15 * a, .96 + .14 * j, -.36 + .56 * j + .15 * b, .085, ['#f08a1e', '#c8322a', '#e8c02a', '#6a9a3a', '#7a2a4a'][(i + j * 2) % 5], 4 if far else 6) for a in range(4) for b in range(3)] if not far else m.box(-w / 2 + .4 + .76 * i, .9 + .14 * j, -.2 + .56 * j, .6, .1, .42, ['#f08a1e', '#c8322a', '#e8c02a', '#6a9a3a', '#7a2a4a'][(i + j * 2) % 5])) for i in range(4) for j in range(2)]
stall('st_fruit', 221, 3.2, fruit)
def copper(m, w, far): [m.lathe(-w / 2 + .3 + .46 * i, .78, -.2 + .5 * (i % 2), [(.13, 0), (.19, .14), (.10, .34), (.05, .42), (.09, .52)] if i % 3 else [(.05, 0), (.26, .06), (.28, .22), (.26, .22), (.05, .1)], 6 if far else 12, ['#d98a3a', '#e8b04a', '#c06a3a'][i % 3], .12, .7) for i in range(7)]; [m.lathe(-w / 2 + .5 + .72 * i, 2.0, .62, [(.02, 0), (.27, .02), (.29, .05), (.02, .04)], 8 if far else 16, '#e0a040', .15, .7, axis=(0, 0, -1)) for i in range(4)]
stall('st_copper', 222, 3.2, copper)
def lamps_(m, w, far): [lantern(m, -w / 2 + .25 + .38 * i, 2.62 - .22 * (i % 3), -.6 + .5 * (i % 2), .85, far, i=i) for i in range(8)]; [m.lathe(-w / 2 + .3 + .5 * i, .78, .1, [(.16, 0), (.19, .1), (.17, .34), (.05, .46)], 5 if far else 8, GLASS4[i % 5], .9) for i in range(6)]
stall('st_lamps', 223, 3.2, lamps_, [10, '#ffb060', 1.0, 2])
def bread(m, w, far): [m.lathe(-w / 2 + .28 + .30 * i, .80 + .07 * j, -.15 + .4 * (i % 2), [(.01, 0), (.14, .0), (.15, .03), (.01, .07)], 5 if far else 8, tint('#dba65e', .9 + .05 * j)) for i in range(9) for j in range(2 if far else 4)]
stall('st_bread', 224, 3.0, bread)
def cloths(m, w, far): [m.box(-w / 2 + .3 + .5 * i, .78, .0, .44, .16 + .1 * ((i * 3) % 4), .8, ['#b8322a', '#1f6a7a', '#e0a030', '#5a3a6a', '#3a7a4a', '#d9d0bc'][i % 6]) for i in range(6)]; [m.quad((-w / 2 + .6 + .7 * i, 2.7, .7), (-w / 2 + .05 + .7 * i, 2.7, .7), (-w / 2 + .05 + .7 * i, 1.0, .66), (-w / 2 + .6 + .7 * i, 1.0, .66), ['#c8452f', '#2f7a8a', '#e0b050', '#7a3a5a'][i % 4], both=True) for i in range(5)]
stall('st_cloth', 225, 3.4, cloths)
@thing('st_tea', K, reach=200, foot=.8, glow=[6, '#ffc27a', .6, 2])
def tea(far):      # a coffee house's table on the lane: brass tray, glasses, three rush chairs
    m = V(230); m.lathe(0, 0, 0, [(.24, 0), (.05, .06), (.05, .60), (.40, .62), (.42, .66), (.02, .66)], 6 if far else 14, BRASS, .1, .5)
    for i in range(3 if not far else 2): a = i * 2.09 + .5; x, z = .95 * math.cos(a), .95 * math.sin(a); m.turned(lambda: (m.box(0, .40, 0, .44, .06, .44, '#c9a058'), m.box(0, .46, .2, .44, .5, .05, WOOD), [m.box(p, 0, q, .05, .42, .05, WOOD) for p in (-.19, .19) for q in (-.19, .19)]), x, z, math.degrees(-a) - 90)
    m.lathe(0, .66, 0, [(.06, 0), (.10, .07), (.07, .16), (.02, .22)], 8, '#d9d9d4', 0, .8); far or [m.lathe(.2 * math.cos(b), .66, .2 * math.sin(b), [(.028, 0), (.035, .09)], 6, '#a8481a', .25) for b in (.4, 2.3, 4.4)]; return m
@thing('st_rugs', K, reach=240, foot=.6)
def rugs(far):      # rolled and hung carpets in plain bands
    m = V(231); [m.rod((x, 0, .2), (x, 2.5, .2), .05, .05, 4, WOOD) for x in (-1.6, 1.6)]; m.rod((-1.7, 2.45, .2), (1.7, 2.45, .2), .045, .045, 4, WOOD)
    for i, (x, c) in enumerate(((-1.05, ('#a8322a', '#e8c98a', '#2a3a5a')), (0, ('#2f5f6a', '#e8d4a8', '#b8582a')), (1.05, ('#7a2a3a', '#e0a850', '#f0e4cc')))): [m.quad((x + .46, 2.42 - .28 * j, .16), (x - .46, 2.42 - .28 * j, .16), (x - .46, 2.14 - .28 * j, .15), (x + .46, 2.14 - .28 * j, .15), c[(0, 1, 0, 2, 0, 1, 0)[j]], both=True) for j in range(7)]
    [m.lathe(-1.2 + .34 * i, .02 + .0 * i, -.5, [(.15, -.8), (.15, .8)], 6 if far else 10, ['#b8482a', '#3a6a7a', '#d9a03a', '#8a3a4a'][i % 4], axis=(0, 0, 1)) for i in range(7)]; return m
@thing('st_pots', K, reach=180, foot=.5)
def pots(far): m = V(232); [m.lathe(x, 0, z, [(.12 * k, 0), (.30 * k, .24 * k), (.27 * k, .52 * k), (.13 * k, .70 * k), (.18 * k, .78 * k)], 7 if far else 12, c) for x, z, k, c in ((-.7, 0, 1.2, '#b8683e'), (0, .15, 1.0, '#c98a5a'), (.55, -.1, 1.35, '#a85a36'), (-.2, -.5, .7, '#d9a06a'), (.95, .4, .8, '#c07a4a'))]; return m
@thing('st_cart', K, reach=230, foot=.9)
def cart(far):      # a painted barrow heaped with oranges
    m = V(233); [m.lathe(q * .72, .42, .1, [(.02, 0), (.42, 0), (.42, .06), (.02, .06)], 9 if far else 18, '#7a4a2a', axis=(1, 0, 0)) for q in (-1, 1)]; m.box(0, .62, 0, 1.3, .36, 2.1, '#c8452f'); m.box(0, .72, 0, 1.33, .12, 2.13, '#f0c84a'); [m.rod((q * .5, .75, 1.0), (q * .45, .85, 1.95), .035, .03, 4, WOOD) for q in (-1, 1)]; R = m.R
    for i in range(12 if far else 46): a, r = R.uniform(0, 6.28), math.sqrt(R.random()); m.ball(.52 * r * math.cos(a), .98 + .34 * (1 - r * r), .88 * r * math.sin(a), .095, tint('#f08a1e', R.uniform(.85, 1.15)), 4 if far else 6)
    return m
@thing('st_tree', K, reach=300, foot=1.2)
def tree(far):      # a small shade tree in a ring of stone
    m = V(234); m.lathe(0, 0, 0, [(.9, 0), (.9, .42), (.7, .42), (.7, .3), (.02, .3)], 8 if far else 16, LIME); m.rod((0, .2, 0), (.12, 2.2, .05), .14, .10, 6, '#6a5038'); R = m.R; [m.ball(R.uniform(-.9, .9), 3.1 + R.uniform(-.5, .8), R.uniform(-.9, .9), R.uniform(.55, .95), tint('#5d7a38', R.uniform(.8, 1.2)), 5 if far else 8, sy=.8) for _ in range(5 if far else 11)]; return m
@thing('ca_wallv', K, 6.2, .6, 420)
def wallv(far):      # a garden wall, vines and flowers over it: it closes a gap between two houses
    m = V(240); m.paint(lambda: m.box(0, -1, .3, 6.2, 5.4, .5, WHITE)); m.box(0, 4.4, .3, 6.3, .22, .7, LIME); P = outline('r', 0, 0, 2.2, 1.6, 3 if far else 8); m.poly(P, .02, WOOD, .05); m.band(P, outline('r', 0, 0, 2.2, 1.6, 3 if far else 8, .3), -.06, LIME); R = m.R
    for i in range(10 if far else 34): x = R.uniform(-3, 3); m.ball(x, 4.7 - R.random() ** 2 * 1.9, .0 + R.uniform(-.2, .3), R.uniform(.2, .42), ['#4f6e30', '#5f7e3a', '#d0407a', '#e0609a'][int(R.integers(0, 4))], 4 if far else 6, sy=.8)
    lantern(m, -1.6, 3.2, -.3, 1.0, far); return m
@thing('ca_lamp', K, reach=380, foot=.4, glow=[13, '#ffc27a', 1.0, 4.4])
def lamp(far): m = V(241); m.lathe(0, 0, 0, [(.24, 0), (.24, .2), (.12, .5), (.07, .9), (.05, 4.0)], 6 if far else 10, '#2f3a38'); [m.rod((0, 3.9, 0), (q * .62, 4.35, 0), .035, .03, 4, '#2f3a38') for q in (-1, 1)]; [lantern(m, q * .62, 4.4, 0, 1.25, far, '#ffc060') for q in (-1, 1)]; return m
for i, w in enumerate((('البداية', '#1f5a6a'), ('النهاية', '#8a2a2a'))):
    @thing(f'ca_arch{i}', K, reach=600, glow=[14, '#ffd08a', .9, 6])
    def arch(far, i=i, w=w):      # the start and the finish: a stone lintel on two lotus columns, the word in Arabic, the English one under it
        m = V(245 + i); C = '#ead6ae'
        for q in (-1, 1): m.lathe(q * 6.4, -.4, 0, [(1.0, 0), (1.0, .6), (.74, .7), (.66, 1.4), (.72, 5.4), (.62, 5.9), (.70, 6.1), (1.15, 7.1), (1.2, 7.3), (.8, 7.3)], 10 if far else 20, C); far or [m.lathe(q * 6.4, y, 0, [(.76, 0), (.76, .22)], 20, c) for y, c in ((5.0, '#2f6f9a'), (5.3, '#c8452f'), (5.6, '#e0a83a'))]
        m.box(0, 6.9, 0, 15.4, 1.9, 1.3, C); m.box(0, 8.8, 0, 16.0, .4, 1.8, '#e0a83a'); m.box(0, 7.0, 0, 13.6, 1.6, 1.36, w[1]); far or (write(m, w[0], 2.9, 7.8, -.70, 1.25, '#fbe9b8', .7, 5.2), write(m, ('START', 'FINISH')[i], -3.4, 7.75, -.70, .85, '#fbe9b8', .7, 4.6)); return m
