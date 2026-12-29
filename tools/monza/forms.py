"""Forms for Monza's kits, on top of Venice's V. A front looks along -z and stands at z 0; y 0 is the grass; whoever looks at it sees +x on the left. Metres. [monza, 28 Dec 2026]"""
import math
import numpy as np
from shapely import constrained_delaunay_triangles as cdt
from venice.forms import V as _V, tint, rgb, window, outline
from monaco import art
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
OCHRE, BRICK, TILE, STONE, GREEN, WOOD, IRON, CONC, LIT, WARM = '#d8b070', '#96664e', '#a06a50', '#cfc4ac', '#3f5c42', '#86745a', '#2e3432', '#a89f8e', '#ffc070', '#ffb45c'


def thing(name, W=0, D=0, reach=700, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot; SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f


class M(_V):
    def box(s, x, y, z, w, h, d, col, glow=0, gloss=0, yaw=0): super().box(x, y, z, w, h, d, col, **{k: v for k, v in (('glow', glow), ('gloss', gloss), ('yaw', yaw)) if v})      # (the older form reads the first number after the colour as a turn)
    def text(s, t, x, y, z, high, col, font='black', glow=0, wide=None, back=False):
        """painted letters on a face at z, their middle at x, their foot at y; back: they look along +z"""
        g, w = art.words(t, high, font); k = -1 if not back else 1
        if wide and w > wide: from shapely import affinity; g = affinity.scale(g, wide / w, wide / w, origin=(0, 0)); w = wide
        for q in art.parts(g.simplify(high * .015)):
            for tr in cdt(q).geoms:
                P = [(x + k * (a - w / 2), y + b, z) for a, b in tr.exterior.coords[:3]]; n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); P = P if n[2] * k > 0 else P[::-1]; s.add(P, [(0, 0, k)] * 3, rgb(col), [0, 1, 2], glow)
    def roof(s, x0, x1, z0, z1, y, rise, over=.5, col=TILE, hip=0, gable=OCHRE, rows=6):
        """a tiled roof, its ridge along x: courses of tiles in slightly different reds; hip: how far its ends lean in"""
        zm = (z0 + z1) / 2; a, b = x0 - over, x1 + over; drop = rise * over / ((z1 - z0) / 2); n = 1 if s.flat else rows; R = np.random.default_rng(int(abs(x0 * 7 + z1 * 3 + y * 11)) + 5)
        for sg, zz in ((1, z0 - over), (-1, z1 + over)):
            for i in range(n):
                t, u = i / n, (i + 1) / n; A = lambda q: (y - drop + (rise + drop) * q, zz + (zm - zz) * q, hip * q)
                (ya, za, ha), (yb, zb, hb) = A(t), A(u); P = [(b - ha, ya, za), (a + ha, ya, za), (a + hb, yb, zb), (b - hb, yb, zb)]; s.quad(*(P if sg > 0 else [P[1], P[0], P[3], P[2]]), tint(col, float(R.uniform(.84, 1.10))))
            s.box((a + b) / 2, y - drop - .10, zz, b - a, .10, .10, tint(col, .6))
        s.box((a + b) / 2, y + rise - .02, zm, b - a - 2 * hip, .16, .30, tint(col, .82))
        for x, sg in ((x0, -1), (x1, 1)):
            if hip: P = [(x + sg * over, y - drop, z0 - over), (x + sg * over, y - drop, z1 + over), (x + sg * over - sg * hip, y + rise, zm)]
            else: P = [(x, y, z0), (x, y, z1), (x, y + rise, zm)]
            P = P if sg < 0 else P[::-1]; n_ = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); n_ = n_ / np.linalg.norm(n_); s.add(P, [n_] * 3, rgb(tint(col, .92) if hip else gable), [0, 1, 2]); hip or s.add(P[::-1], [-n_] * 3, rgb(gable), [0, 1, 2])
    def hut(s, x0, x1, z0, z1, h, col, y=0):      # four walls, a little darker at the foot
        lo = tint(col, .74)
        for a, b in (((x1, z0), (x0, z0)), ((x0, z1), (x1, z1)), ((x0, z0), (x0, z1)), ((x1, z1), (x1, z0))): s.grad((a[0], y - .6, a[1]), (b[0], y - .6, b[1]), (b[0], y + h, b[1]), (a[0], y + h, a[1]), lo, col)
    def person(s, x, y, z, coat='#4a5a6c', legs='#3a3632', skin='#d8a582', hat=None, sit=False, k=1.0, yaw=0, arm=None):
        """a simple figure for a small scene, facing -z; arm: where its right hand is (x, y, z from its foot)"""
        def draw():
            h = .50 if sit else .86
            for a in (-.10, .10): s.lathe(a, 0 if not sit else .0, -.42 if sit else 0, [(.075, 0), (.085, .45)], 7, legs) if sit else s.lathe(a, 0, 0, [(.07, 0), (.085, .45), (.105, .88)], 7, legs); sit and s.rod((a, .48, -.42), (a, .52, 0), .09, .11, 7, legs)
            for a in (-.10, .10): s.box(a, 0, -.06 if not sit else -.48, .10, .08, .26, '#2c2622')
            s.lathe(0, h - .04, 0, [(.17, 0), (.18, .22), (.215, .46), (.16, .58), (.07, .63)], 10, coat); s.lathe(0, h + .56, 0, [(.055, 0), (.055, .10)], 7, skin); s.ball(0, h + .78, -.01, .118, skin, 10, sy=1.18); s.lathe(0, h + .80, .015, [(.124, 0), (.118, .07), (.07, .13), (.01, .15)], 9, hat or '#4a3626')
            if hat: s.lathe(0, h + .81, -.02, [(.20, 0), (.20, .02), (.10, .03)], 10, hat)
            for sg in (-1, 1): sh = (sg * .20, h + .50, 0); hand = arm if arm and sg > 0 else (sg * .27, h - .02, -.10); el = ((sh[0] + hand[0]) / 2 + sg * .05, (sh[1] + hand[1]) / 2 - .05, (sh[2] + hand[2]) / 2 + .03); s.rod(sh, el, .062, .052, 7, coat); s.rod(el, hand, .052, .040, 7, coat); s.ball(*hand, .048, skin, 6)
        s.turned(draw, x, z, yaw, y, k)
    def cycle(s, x, y, z, col, yaw=0, lean=0):
        """a bicycle standing along x"""
        if s.flat:
            for a in (-.52, .52): s.turned(lambda: s.ring(a, .34, 0, .32, .03, 8, '#23262a', sides=3), x, z, yaw, y)
            s.turned(lambda: [s.rod((-.10, .32, 0), (.36, .85, 0), .025, .025, 3, col), s.rod((-.24, .9, 0), (-.10, .32, 0), .025, .025, 3, col), s.rod((-.22, .8, 0), (.34, .84, 0), .025, .025, 3, col)], x, z, yaw, y); return
        def draw():
            for a in (-.52, .52): s.ring(a, .34, 0, .325, .022, 16, '#23262a', sides=5); s.ring(a, .34, 0, .30, .010, 12, '#b8bcc0', sides=4); [s.rod((a, .34, 0), (a + .30 * math.cos(t), .34 + .30 * math.sin(t), 0), .006, .006, 3, '#b8bcc0') for t in np.linspace(0, 5.5, 7)]
            for p, q in (((-.52, .34), (-.10, .32)), ((-.52, .34), (-.22, .80)), ((-.10, .32), (-.24, .90)), ((-.10, .32), (.36, .80)), ((-.22, .80), (.34, .84)), ((.36, .92), (.52, .34))): s.rod((*p, 0), (*q, 0), .018, .018, 5, col)
            s.box(-.26, .90, 0, .26, .05, .12, '#3a2a20'); s.rod((.33, .98, -.22), (.33, .98, .22), .014, .014, 5, '#3a2a20'); s.ring(-.10, .32, .05, .09, .012, 10, '#8c9298', sides=4)
        s.turned(draw, x, z, yaw, y)
    def mound(s, x, y, z, r, h, cols, seg=11, rings=4, seed=2, rough=.18):
        """a heap: leaves, chestnuts, earth"""
        R = np.random.default_rng(seed); P = [[(x + r * (1 - i / rings) ** .8 * math.cos(a) * (1 + rough * R.uniform(-1, 1)), y + h * math.sin(math.pi / 2 * i / rings) * (1 + rough * .5 * R.uniform(-1, 1) * (i > 0)), z + r * (1 - i / rings) ** .8 * math.sin(a) * (1 + rough * R.uniform(-1, 1))) for a in np.linspace(0, 6.2832, seg + 1)[:-1]] for i in range(rings)] + [[(x, y + h, z)] * seg]
        for i in range(rings):
            for j in range(seg):
                a, b, c, d = P[i][j], P[i][(j + 1) % seg], P[i + 1][(j + 1) % seg], P[i + 1][j]; col = cols[int(R.integers(len(cols)))]; n = np.array(((a[0] + b[0]) / 2 - x, h * .9, (a[2] + b[2]) / 2 - z), float); n /= np.linalg.norm(n); s.add([a, b, c, d], [n] * 4, rgb(tint(col, float(R.uniform(.85, 1.1)))), [0, 2, 1, 0, 3, 2])
