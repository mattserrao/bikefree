"""Old Kyoto's forms for the kits: clay walls and dark lattice, plaster-slat windows, reed blinds, bamboo fenders, roofs of grey tile. A front looks along −z and stands at z 0; y 0 is the pavement, a stone footing goes on below it.
Built on the shared kit helpers (tools/pittsburgh_kit.py, tools/venice/forms.py) and on Tokyo's old town (tools/tokyo/oldtown_kit.py: tiles, lanterns, curtains, open shops). Metres."""
import math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from venice.forms import V, tint, rgb
import tokyo.oldtown_kit as ot
from tokyo.oldtown_kit import lantern, tiles, ridge, slats, crest, goods, cloth
WOOD, WOOD2, DARK, BENGARA, CLAY, CLAY2, OCHRE, WHITE, TILE, PAPER, LAMP, RED, STONE, REED, BAMBOO, MOSS = '#46301f', '#6a4a31', '#2c211a', '#7d3b28', '#c9ad7c', '#b58f5e', '#c2934f', '#ece4d2', '#474f58', '#ffd08a', '#ffe2ae', '#ff5a3c', '#98928a', '#c9a662', '#a8a25a', '#566a34'
VERM = '#d2452a'
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=300, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f
def noren(m, x0, x1, y1, drop, z, k, far=False):      # shop curtains in the scene's colour, a white mark on every other length
    n = max(2, round((x1 - x0) / .62)); w = (x1 - x0) / n; a, b = x0, x1
    if far: cloth(m, lambda: m.quad((b, y1 - drop, z), (a, y1 - drop, z), (a, y1, z), (b, y1, z), '#ffffff', .2)); return
    def f():
        for i in range(n): p, q = x0 + i * w + .02, x0 + (i + 1) * w - .02; o = .03 * math.sin(i * 2.1); m.quad((q, y1 - drop, z - .05 + o), (p, y1 - drop, z - .05 - o), (p, y1, z), (q, y1, z), '#ffffff', .2, both=True)
    cloth(m, f); m.rod((x0 - .08, y1 + .01, z), (x1 + .08, y1 + .01, z), .025, .025, 5, WOOD2); [crest(m, x0 + (i + .5) * w, y1 - drop * .5, z - .1, min(.2, drop * .3), k) for i in range(n) if (i + k) % 2 == 0]
def fender(m, x0, x1, far, h=.95, out=.5):      # the curved bamboo fender at a wall's foot
    P = [(-.06, h), (-.10, h * .72), (-out * .55, h * .32), (-out, .02)]; n = 1 if far else max(2, round((x1 - x0) / .11)); w = (x1 - x0) / n
    for i in range(n):
        c = tint(REED, .78 + .34 * m.R.random()) if not far else tint(REED, .92)
        for (z0, y0), (z1, y1) in zip(P, P[1:]): m.quad((x0 + (i + 1) * w - .008, y1, z1), (x0 + i * w + .008, y1, z1), (x0 + i * w + .008, y0, z0), (x0 + (i + 1) * w - .008, y0, z0), c, .06)
    if not far: [m.box((x0 + x1) / 2, y, z - .03, x1 - x0, .05, .05, '#8a6a38', glow=.05) for y, z in ((h - .04, -.09), (h * .5, -out * .36))]
def blind(m, x0, x1, y0, y1, z, far, glow=.34):      # a reed blind let down before a lit room
    m.quad((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), tint(REED, .9 + .2 * m.R.random()), glow, both=not far)
    if far: return
    [m.quad((x1, y, z - .012), (x0, y, z - .012), (x0, y + .035, z - .012), (x1, y + .035, z - .012), '#8d7038', glow * .7) for y in np.arange(y0 + .1, y1 - .05, .17)]; [m.box(x, y0, z - .01, .06, y1 - y0, .03, '#6a5a2a', glow=.12) for x in (x0, x1)]; m.box((x0 + x1) / 2, y0 - .03, z - .01, x1 - x0, .06, .05, '#6a5a2a', glow=.1)
def fine(m, x0, x1, y0, y1, z, far, col=BENGARA, glow=.62, step=.105, box=.28):      # the red-brown lattice of a teahouse, standing out from the wall like a bay
    if far: slats(m, x0, x1, y0, y1, z - box, True, glow=glow * .8, col=col); return
    slats(m, x0, x1, y0, y1, z - box, far, step, col, glow, tint(PAPER, .92), 1)
    for x, s in ((x0, -1), (x1, 1)): m.quad((x, y0, z), (x, y0, z - box), (x, y1, z - box), (x, y1, z), col, .1, both=True)
    m.box((x0 + x1) / 2, y0 - .1, z - box / 2, x1 - x0 + .08, .1, box + .1, col, glow=.07); m.box((x0 + x1) / 2, y1, z - box / 2, x1 - x0 + .1, .08, box + .14, tint(col, .8), glow=.07)
def footing(m, W, D, deep=1.4): m.box(0, -deep, D / 2 - .06, W, deep + .06, D + .1, tint(STONE, .8))

# ---- upper floors
def up_mushiko(m, W, y, t, far, q, col=CLAY):      # low plaster-slat windows
    n = max(2, round(W / 2.3)); w = W / n; h0, h1 = y + .32, min(t - .16, y + 1.12)
    for i in range(n):
        x0, x1 = -W / 2 + i * w + .3, -W / 2 + (i + 1) * w - .3; g = (.75, .3, .6)[(i + m.seed) % 3]; m.quad((x1, h0, -.012), (x0, h0, -.012), (x0, h1, -.012), (x1, h1, -.012), '#ffbf6e', g)
        if far: continue
        k = max(4, round((x1 - x0) / .2)); [m.box(x0 + (x1 - x0) * j / k, h0, -.03, .085, h1 - h0, .08, tint(col, 1.04), glow=.10) for j in range(k + 1)]
        m.box((x0 + x1) / 2, h0 - .07, -.03, x1 - x0 + .16, .08, .1, tint(col, .9), glow=.08); m.box((x0 + x1) / 2, h1, -.03, x1 - x0 + .16, .08, .1, tint(col, .9), glow=.08)
def up_blinds(m, W, y, t, far, q):      # reed blinds over lit screens, a rail before them
    n = max(2, round(W / 1.7)); w = W / n
    for i in range(n):
        x0, x1 = -W / 2 + i * w + .1, -W / 2 + (i + 1) * w - .1; slats(m, x0, x1, y + .14, t - .06, -.02, far, .4, WOOD2, .8, '#ffd79a', 2); d = (.62, .4, .8, .5)[(i + m.seed) % 4]; blind(m, x0 - .04, x1 + .04, y + (t - y) * (1 - d), t - .04, -.34, far)
    m.box(0, y - .02, -.26, W + .06, .08, .56, WOOD, glow=.06); m.box(0, y + .6, -.5, W + .06, .06, .06, WOOD2, glow=.08); m.box(0, y + .32, -.5, W + .06, .04, .04, WOOD2, glow=.08)
    k = round(W / (.32 if not far else 1.7)); [m.box(-W / 2 + i * W / k, y, -.5, .045, .62, .045, WOOD2, glow=.08) for i in range(k + 1)]
def up_fine(m, W, y, t, far, q):      # the same red-brown lattice upstairs
    n = max(2, round(W / 2.0)); w = W / n
    for i in range(n): slats(m, -W / 2 + i * w + .12, -W / 2 + (i + 1) * w - .12, y + .26, t - .1, -.03, far, .12, BENGARA, (.6, .75, .34)[(i + m.seed) % 3]); m.box(-W / 2 + i * w, y, -.02, .13, t - y, .13, BENGARA, glow=.05)
    m.box(0, y + .14, -.05, W, .12, .16, BENGARA, glow=.05)
def up_store(m, W, y, t, far, q): ot.up_small(m, W, y, t, far, q)
UPS = dict(m=up_mushiko, b=up_blinds, f=up_fine, s=up_store, l=ot.up_slats, r=ot.up_round)


def machiya(W, D, bays, up, seed, wall=CLAY, h1=2.75, h2=1.95, wood=WOOD, lamps='two', roof=TILE, extra=None, rise=1.7, fend=True, low=None):
    """a town house, long side to the street. bays from left: o open shop · l lattice · k teahouse lattice, standing out · d sliding doors · w clay wall with a fender · g a dark entry passage"""
    def f(far):
        m = V(seed); H = h1 + .3 + h2; ot.shell(m, W, D, H, wall, WOOD if low is None else low); footing(m, W, D); n = len(bays); bw = W / n; m.box(0, 0, -.1, W, .13, .46, STONE)
        m.quad((W / 2, h1 - .35, .12), (-W / 2, h1 - .35, .12), (-W / 2, H, .12), (W / 2, H, .12), wall, .09); open_ = [i for i, b in enumerate(bays) if b == 'o']; T = h1 - .42
        for i, b in enumerate(bays):
            x0, x1 = -W / 2 + i * bw + .08, -W / 2 + (i + 1) * bw - .08
            if b == 'o':
                if far: m.quad((x1, .3, -.02), (x0, .3, -.02), (x0, T, -.02), (x1, T, -.02), '#ffc67e', .7); continue
                goods(m, x0, x1, 1.6, seed + i); [m.quad((x, .13, 1.6), (x, .13, 0), (x, T + .1, 0), (x, T + .1, 1.6), '#a87a4a', .35, both=True) for x in (x0, x1)]; m.quad((x0, T + .08, 0), (x1, T + .08, 0), (x1, T + .08, 1.6), (x0, T + .08, 1.6), '#c89a5a', .45, both=True)
            elif b == 'l': m.box((x0 + x1) / 2, .13, .02, x1 - x0, .5, .1, wood, glow=.05); slats(m, x0, x1, .63, T, 0, far, .13, wood, .7)
            elif b == 'k': m.quad((x1, .13, .01), (x0, .13, .01), (x0, T, .01), (x1, T, .01), tint(wood, .8), .05); fine(m, x0 + .04, x1 - .04, .62, T - .1, 0, far, wood)
            elif b == 'd':
                if far: m.quad((x1, .2, -.02), (x0, .2, -.02), (x0, T, -.02), (x1, T, -.02), '#ffd08c', .8); continue
                for j in (0, 1): a, c = x0 + (x1 - x0) * j / 2, x0 + (x1 - x0) * (j + 1) / 2; z = .1 - .06 * j; m.box((a + c) / 2, .13, z, c - a, .42, .05, wood, glow=.06); slats(m, a + .03, c - .03, .55, T - .02, z - .02, far, .24, wood, .9, '#ffe0a8', 3)
            elif b == 'g': m.quad((x1, .13, 1.4), (x0, .13, 1.4), (x0, T, 1.4), (x1, T, 1.4), '#ffb468', .34); [m.quad((x, .13, 1.4), (x, .13, 0), (x, T, 0), (x, T, 1.4), DARK, .06, both=True) for x in (x0, x1)]; far or lantern(m, (x0 + x1) / 2, T - .55, .8, .16, LAMP, far)
            elif b == 'w':
                m.box((x0 + x1) / 2, .13, .04, x1 - x0, .85, .06, wood, glow=.05); m.quad((x1, .98, .01), (x0, .98, .01), (x0, T, .01), (x1, T, .01), wall, .12)
                if not far: slats(m, (x0 + x1) / 2 - .5, (x0 + x1) / 2 + .5, 1.25, 1.95, -.01, far, .12, wood, .6)
            if fend and b in 'wlk' and (b != 'l' or (i + seed) % 2): fender(m, x0 + .04, x1 - .04, far, out=.5 if b != 'k' else .62)
        for i in range(n + 1): m.box(-W / 2 + i * bw, .1, -.03, .16, T, .19, wood, glow=.05)
        m.box(0, T, -.03, W + .08, .2, .2, wood, glow=.06)
        if open_:
            for a, b in runs(open_): noren(m, -W / 2 + a * bw + .1, -W / 2 + (b + 1) * bw - .1, T - .04, .7, -.2, seed + a, far)
        tiles(m, W + .16, -1.0, h1 - .24, .1, h1 + .28, far, roof)
        if not far: [m.box(x, h1 - .32, -.44, .06, .09, .98, wood, glow=.06) for x in np.linspace(-W / 2 + .2, W / 2 - .2, round(W / .8))]
        y = h1 + .34; UPS[up](m, W, y, H - .24, far, 1) if up != 'm' else up_mushiko(m, W, y, H - .24, far, 1, wall); m.box(0, H - .24, -.02, W + .04, .18, .16, wood, glow=.06)
        tiles(m, W + .34, -.85, H - .16, D / 2, H + rise, far, roof); tiles(m, W + .34, D + .8, H - .16, D / 2, H + rise, True, roof); ot.gables(m, W, D, H, rise, wall); ridge(m, W + .3, H + rise, D / 2, far, roof)
        if lamps == 'two': [lantern(m, s * (W / 2 - .3), T - .28, -.62, .18, LAMP, far) for s in (-1, 1)]
        elif lamps == 'red': [lantern(m, x, h1 + .1 - .42, -.92, .17, RED, far, 1.45) for x in np.linspace(-W / 2 + .5, W / 2 - .5, max(2, round(W / 1.5)))]
        elif lamps == 'row': [lantern(m, x, T - .12, -.9, .15, RED if i % 2 == 0 else LAMP, far) for i, x in enumerate(np.linspace(-W / 2 + .4, W / 2 - .4, max(3, round(W / .8))))]
        elif lamps == 'one': lantern(m, W / 2 - .5, T - .5, -.7, .28, RED, far, 1.5)
        elif lamps == 'andon': m.box(-W / 2 + .5, .1, -.62, .36, .8, .36, '#ffdc9c', glow=.95); m.box(-W / 2 + .5, .88, -.62, .42, .06, .42, wood)
        if extra and not far: extra(m, W)
        return m
    return f
def runs(L):
    o = []
    for i in L:
        if o and o[-1][1] == i - 1: o[-1][1] = i
        else: o.append([i, i])
    return o
def bowl(m, W):      # a maple or a little pine in a pot, a stool
    x = W / 2 - .45; m.lathe(x, 0, -.62, [(.16, 0), (.25, .26), (.22, .3)], 8, '#5d7a86', .06); m.rod((x, .28, -.62), (x + .1, .8, -.6), .035, .02, 5, '#4a3426'); [m.ball(x + a, .85 + b, -.6 + c, .22, '#4f6d38', 6, .07, sy=.6) for a, b, c in ((-.12, 0, 0), (.22, .14, .05), (.05, .34, -.05))]
def sticks(m, W):      # umbrellas in a stand, one open as a sign
    x = -W / 2 + .6; umbrella(m, x, 1.0, -.72, .62, '#c23a2a', .4, lean=(0, .5, -1)); m.lathe(x + .8, 0, -.5, [(.2, 0), (.22, .5)], 8, '#7a5a34', .08); [m.rod((x + .8, .1, -.5), (x + .8 + a, 1.15, -.5 + b), .03, .02, 4, c) for a, b, c in ((-.12, .05, '#2f5a7a'), (.1, .08, '#c9702e'), (.02, -.1, '#7a2f5a'))]
def umbrella(m, x, y, z, r, col, glow=.5, lean=(0, 1, 0), ribs=16, far=False):
    """a paper umbrella, open: its paper lit through, dark ribs and a pale ring"""
    u = np.array(lean, float); u /= np.linalg.norm(u); w = np.cross(u, [0, 0, 1] if abs(u[2]) < .9 else [1, 0, 0]); w /= np.linalg.norm(w); q = np.cross(w, u); c = np.array((x, y, z), float); n = 8 if far else ribs; at = lambda k, t: c + (w * math.cos(k) + q * math.sin(k)) * r * t - u * r * .42 * t ** 1.3
    for i in range(n):
        a, b = i / n * 6.2832, (i + 1) / n * 6.2832
        for t0, t1, cc in ((.03, .5, col), (.5, .66, '#f6ecd6'), (.66, 1, col)): m.quad(at(a, t0), at(b, t0), at(b, t1), at(a, t1), tint(cc, .94 if i % 2 else 1.08), glow, both=True)
    m.rod(c - u * r * 1.2, c + u * .08, .018, .018, 4, '#4a3626')
