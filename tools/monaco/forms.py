"""Forms for Monaco's kits, on top of Venice's (tools/venice/forms.py): iron balconies, mansards, awnings, plain walls that go down into a slope. A front looks along -z and stands at z 0; y 0 is the pavement. Metres. [monaco, 27 Dec 2026]"""
from venice.forms import *
from venice.forms import V, tint, rgb, head, outline, window, loggia, door, rail, dome, LIT, GLASS
CREAM, STONE, SLATE, COPPER, ZINC, STEEL, RED_, WHITE_ = '#f3ead8', '#e6dac2', '#6d7882', '#7fae9a', '#aab2b6', '#c3c9cc', '#c8202c', '#f7f5f0'
GLOWW = '#d9a868'      # a lit window: calm by day, warm once the lamps come on
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f
def lit(m, p=.5): return .78 if m.R.random() < p else 0


def shell(m, W, D, H, foot=-5, base=STONE, baseh=.5, back=True):
    """four walls that take the scene's colour, their foot going down into the slope"""
    def f():
        m.quad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), '#ffffff')
        for s in (-1, 1): x = s * W / 2; a, b = (0, D) if s > 0 else (D, 0); m.quad((x, 0, b), (x, 0, a), (x, H, a), (x, H, b), '#f1ece4')
        if back: m.quad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H, D), (-W / 2, H, D), '#f1ece4')
    m.paint(f); w, d = W / 2 + .08, .08
    for a, b, c, e in (((w, -d), (-w, -d), 0, 0), ((-w, -d), (-w, D + d), 0, 0), ((-w, D + d), (w, D + d), 0, 0), ((w, D + d), (w, -d), 0, 0)): m.quad((a[0], foot, a[1]), (b[0], foot, b[1]), (b[0], baseh, b[1]), (a[0], baseh, a[1]), base, 0, .05)      # (cut stone, kit-stone.js: many a foot stands bare on the slope)
def iron(m, x0, x1, y, far, deep=.9, h=1.0, col='#3a4046', slab=STONE, step=.32, belly=False):
    """a balcony with an iron railing"""
    m.box((x0 + x1) / 2, y - .16, -deep / 2, x1 - x0, .16, deep, slab)
    if far: m.F(x0, x1, y + .05, y + h, -deep, tint(col, 1.9)); return
    m.box((x0 + x1) / 2, y + h - .05, -deep + .03, x1 - x0, .05, .06, col); m.box((x0 + x1) / 2, y + .1, -deep + .03, x1 - x0, .035, .035, col)
    for x in np.linspace(x0 + .03, x1 - .03, max(2, round((x1 - x0) / step) + 1)): m.quad((x - .022, y, -deep + .02), (x + .022, y, -deep + .02), (x + .022, y + h, -deep + .02), (x - .022, y + h, -deep + .02), col, both=True)
    for x in (x0 + .03, x1 - .03): m.box(x, y + h - .05, -deep / 2, .05, .05, deep, col); [m.quad((x, y, -deep * k), (x, y, -deep * k - .04), (x, y + h, -deep * k - .04), (x, y + h, -deep * k), col, both=True) for k in (.25, .5, .75)]
    for x in np.linspace(x0 + .5, x1 - .5, max(2, round((x1 - x0) / 2.2))): m.box(x, y - .5, -.24, .2, .36, .48, tint(slab, .92))
def awning(m, x, y, w, far, col='#ffffff', stripe=None, deep=1.5, drop=.55):
    """a cloth over a window or a shop; its colour is the scene's when white"""
    def f():
        n = 1 if far or not stripe else max(3, round(w / .42) | 1)
        for i in range(n):
            a, b = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n; c = col if i % 2 == 0 or not stripe else stripe
            m.quad((b, y - drop, -deep), (a, y - drop, -deep), (a, y, -.04), (b, y, -.04), c, both=True); m.quad((b, y - drop - .24, -deep), (a, y - drop - .24, -deep), (a, y - drop, -deep), (b, y - drop, -deep), tint(c, .92), both=True)
    if col == '#ffffff' and not stripe: m.paint(f)
    else: f()
def win(m, x, y, w, h, far, lit_=0, z=0, frame=WHITE_, shut=None, o=.12):
    """a plain french window; far: one pane"""
    c, g = (tint(GLOWW, .9 + .2 * m.R.random()), lit_) if lit_ else (GLASS, 0)
    if far: m.F(x - w / 2, x + w / 2, y, y + h, z - .06, c if lit_ else '#46565f', g, 0 if g else .45); return
    m.F(x - w / 2 - o, x + w / 2 + o, y - .06, y + h + o, z - .04, frame); m.F(x - w / 2, x + w / 2, y, y + h, z - .07, c, g, 0 if g else .55); m.box(x, y, z - .08, .05, h, .03, frame); m.box(x, y + h * .7, z - .08, w, .05, .03, frame)
    if shut: [m.box(x + s * (w * .75 + o), y, z - .05, w * .5, h, .05, shut) for s in (-1, 1)]
def leafs(m, s, W, D, y, h, n, far, p=.3, z0=1.4):      # windows down a side wall
    x = s * (W / 2 + .05)
    for z in np.linspace(z0, D - z0, n) if n > 1 else [D / 2]:
        g = lit(m, p); c = GLOWW if g else '#46565f'; a, b = (z - .5, z + .5)[::s]; m.quad((x, y, b), (x, y, a), (x, y + h, a), (x, y + h, b), c, g, 0 if g else .45)
        if not far: a, b = (z - .64, z + .64)[::s]; q = s * (W / 2 + .025); m.quad((q, y - .1, b), (q, y - .1, a), (q, y + h + .14, a), (q, y + h + .14, b), WHITE_)
def backs(m, W, D, y, h, n, p=.3):
    for x in np.linspace(-W / 2 + 1.5, W / 2 - 1.5, n): g = lit(m, p); m.quad((x - .5, y, D + .05), (x + .5, y, D + .05), (x + .5, y + h, D + .05), (x - .5, y + h, D + .05), GLOWW if g else '#46565f', g, 0 if g else .45)
def cornice_(m, W, D, y, o=.45, h=.42, col=STONE): m.box(0, y, D / 2, W + 2 * o, h, D + 2 * o, col); m.box(0, y - .22, D / 2, W + o, .22, D + o, tint(col, .94))
def mansard(m, W, D, H, far, h=3.0, slope=.9, col=SLATE, n=4, p=.4):
    """a steep slate roof with dormers, flat on top"""
    a, b, c, e = -W / 2, W / 2, 0, D; k = slope; lo = [(a, H, c), (b, H, c), (b, H, e), (a, H, e)]; hi = [(a + k, H + h, c + k), (b - k, H + h, c + k), (b - k, H + h, e - k), (a + k, H + h, e - k)]
    for i in range(4): j = (i + 1) % 4; m.quad(lo[j], lo[i], hi[i], hi[j], tint(col, (1, .9, .86, .94)[i]), 0, .12)
    m.quad(hi[1], hi[0], hi[3], hi[2], tint(col, 1.15)); m.box(0, H + h - .05, D / 2, W - 2 * k + .2, .16, D - 2 * k + .2, ZINC)
    for x in np.linspace(a + W / n / 2, b - W / n / 2, n):
        g = lit(m, p); z = k * .28; m.box(x, H + .25, z + .55, 1.35, 2.05, 1.3, CREAM); m.F(x - .42, x + .42, H + .55, H + 1.95, z - .13, GLOWW if g else '#46565f', g, 0 if g else .45)
        if far: continue
        m.poly([(x - .8, H + 2.3), (x + .8, H + 2.3), (x + .5, H + 2.75), (x, H + 2.92), (x - .5, H + 2.75)], z - .16, ZINC); m.box(x, H + 2.3, z + .5, 1.6, .12, 1.5, ZINC)
def flat(m, W, D, H, far, rail_=True, col=CREAM):
    """a flat roof behind a balustrade, a stair house, a few plants"""
    m.quad((W / 2, H + .04, 0), (-W / 2, H + .04, 0), (-W / 2, H + .04, D), (W / 2, H + .04, D), '#c9bba6')
    if rail_:
        if far: m.box(0, H, .1, W, .95, .16, col); m.box(0, H, D - .1, W, .95, .16, col); [m.box(s * (W / 2 - .1), H, D / 2, .16, .95, D, tint(col, .95)) for s in (-1, 1)]
        else: rail(m, -W / 2, W / 2, H, .1, False, col=col, step=.42); m.box(0, H, D - .1, W, .95, .16, col); [m.box(s * (W / 2 - .1), H, D / 2, .16, .95, D, tint(col, .95)) for s in (-1, 1)]
    m.box(W * .22, H, D * .62, W * .28, 2.3, D * .28, tint(col, .97))
    if not far:
        for x, z in ((-W * .3, D * .3), (-W * .12, D * .34), (W * .1, D * .25)): m.box(x, H, z, .8, .5, .8, '#b5694a'); mound(m, x, H + 1.0, z, .66, 14)
def tiles(m, W, D, H, far, rise=None, col='#c9805a'): from venice.forms import roof; roof(m, W, D, H, True, rise=rise, over=.4, col=col) if far else roof(m, W, D, H, False, rise=rise, over=.4, col=col)


def weld(m, T, n, col, glow=0):
    """triangles of one colour in one plane, their shared corners stored once"""
    at_, V, I = {}, [], []
    for t in T:
        for p in t:
            k = tuple(round(float(v), 3) for v in p)
            if k not in at_: at_[k] = len(V); V.append(p)
            I.append(at_[k])
    if V: m.add(V, [n] * len(V), rgb(col), I, glow)


# ---- plants: leaves and petals, not balls
def mound(m, x, y, z, r, n, cols=('#4c6b38', '#5f8243', '#6f9450', '#3f5c2f'), sy=.85, long=.55, core=True):
    """a bush: pointed leaves that stand out of a dark round middle"""
    if core: m.ball(x, y, z, r * .74, tint(cols[-1], .82), 6, sy=sy)
    for i in range(n):
        t = 1 - 1.72 * (i + .5) / n; a = i * 2.39996; c = math.sqrt(max(0, 1 - t * t)); d = np.array((c * math.cos(a), t * sy, c * math.sin(a))); d /= np.linalg.norm(d); u = np.cross(d, (0, 1, .01)); u /= np.linalg.norm(u) + 1e-9; v = np.cross(u, d); q = m.R.uniform(-.5, .5); u, v = u * math.cos(q) + v * math.sin(q), v * math.cos(q) - u * math.sin(q)
        p = np.array((x, y, z)) + d * r * m.R.uniform(.66, .84); L = r * long * m.R.uniform(.8, 1.25); tip = p + (v * .75 + d * .62) * L; w = u * L * .34; mid = (p + tip) / 2 + d * L * .10; col = tint(cols[i % len(cols)], .82 + .30 * (t + 1) / 2)
        m.add([p, mid + w, tip, mid - w], [d] * 4, rgb(col), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
def bloom(m, p, d, r, col, eye='#f4d46a', lite=False):
    """a flower of five petals at p that looks along d"""
    d = np.array(d, float); d /= np.linalg.norm(d); u = np.cross(d, (0, 1, .02)); u /= np.linalg.norm(u) + 1e-9; v = np.cross(u, d); p = np.array(p, float); a0 = m.R.uniform(0, 1.2)
    if lite: m.add([p + d * r * .3] + [p + (u * math.cos(a0 + i * 1.2566) + v * math.sin(a0 + i * 1.2566)) * r for i in range(5)], [d] * 6, np.array([rgb(tint(col, .8))] + [rgb(col)] * 5), [k for i in range(5) for k in (0, 1 + i, 1 + (i + 1) % 5)] + [k for i in range(5) for k in (0, 1 + (i + 1) % 5, 1 + i)]); return
    V, C = [p + d * r * .10], [rgb(eye)]
    for i in range(10): a = a0 + i * math.pi / 5; k = 1 if i % 2 == 0 else .74; V.append(p + (u * math.cos(a) + v * math.sin(a)) * r * k + d * r * (.22 if i % 2 == 0 else 0)); C.append(rgb(tint(col, 1.04 if i % 2 == 0 else .90)))
    m.add(V, [d] * 11, np.array(C), [k for i in range(10) for k in (0, 1 + i, 1 + (i + 1) % 10)] + [k for i in range(10) for k in (0, 1 + (i + 1) % 10, 1 + i)])
def flowers(m, x, y, z, r, n, cols, size=.075, sy=.85, low=-.25, lite=False):
    """n flowers over a round bush"""
    for i in range(n):
        t = 1 - (1 - low) * (i + .5) / n; a = i * 2.39996 + .7; c = math.sqrt(max(0, 1 - t * t)); d = np.array((c * math.cos(a), t * sy + .12, c * math.sin(a))); bloom(m, np.array((x, y, z)) + d * r * m.R.uniform(.96, 1.08), d, size * m.R.uniform(.8, 1.25), cols[i % len(cols)], lite=lite)
def board(m, shapes, L, H, x0, y0, z, k=1, glow=0, step=3.0):
    """painted shapes (art.py: u, v in metres, u read from left to right) on a front that looks along -z; x0 its left end as it is read, k how much larger"""
    from . import art
    for _, c, _, t in art.cells(art.flatten(L, H, shapes), L, step): q = [(x0 - u * k, y0 + v * k, z) for u, v in t]; a = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]); m.add(q if a < 0 else [q[0], q[2], q[1]], [(0, 0, -1)] * 3, rgb(c), [0, 1, 2], glow)
