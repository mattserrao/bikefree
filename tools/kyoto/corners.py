"""What breaks the rows of houses: taller and lower houses, a storehouse end-on, a sake brewery, a bathhouse, a fire-watch tower, a garden behind its gate, a side lane, a small shrine. Fronts look along −z at z 0, like the houses (houses.py)."""
from .forms import *
from . import forms
G, GR = [8, '#ffc27c', .62, 1.7], [8, '#ff9a62', .66, 2.1]
NIGHT, PLASTER = '#26364f', '#efe7d6'


def pine(m, x, z, H, far, seed=1, k=1.0):      # a garden pine: a leaning trunk, needles in flat clouds
    R = np.random.default_rng(seed); P = [np.array((x, 0, z)), np.array((x + .35 * k, H * .34, z + .1)), np.array((x - .15 * k, H * .66, z - .1)), np.array((x + .2 * k, H * .9, z))]; r = [.2, .16, .12, .06]
    for a, b, p, q in zip(P, P[1:], r, r[1:]): m.rod(a, b, p * k, q * k, 7 if not far else 4, '#5a4030')
    for i, (h, dx, dz, w) in enumerate(((.46, 1.25, .2, 1.25), (.56, -1.2, -.3, 1.3), (.68, .85, -.5, 1.15), (.76, -.75, .4, 1.1), (.88, .35, .1, 1.05), (.98, .1, 0, .75))):
        c = np.array((x + dx * k, H * h, z + dz * k)); far or m.rod((x + .08 * k * (-1) ** i, H * (h - .06), z), c, .07 * k, .04 * k, 5, '#5a4030'); m.ball(c[0], c[1], c[2], w * k, tint('#2f4a2c', R.uniform(.9, 1.15)), 12 if not far else 7, glow=.05, sy=.34); far or m.ball(c[0] + .25 * k, c[1] + .16 * k, c[2] - .1, w * .66 * k, tint('#46663a', R.uniform(.95, 1.1)), 10, glow=.06, sy=.36)


def gablefront(m, W, y0, H, rise, z, col, glow=.1): m.quad((W / 2, y0, z), (-W / 2, y0, z), (-W / 2, H, z), (W / 2, H, z), col, glow); m.add([(-W / 2, H, z), (W / 2, H, z), (0, H + rise, z)], [(0, 0, -1)] * 3, rgb(col), [0, 1, 2, 0, 2, 1], glow)
def endroof(m, W, D, H, rise, far, out=.6, col=TILE):      # a roof whose ridge runs away from the street
    for s in (-1, 1):
        n = 1 if far else 9; o = W / 2 + .7
        for i in range(n):
            a, b = i / n, (i + 1) / n; f = lambda t: (s * (o * (1 - t)), H - .25 + (rise + .25) * t); (xa, ya), (xb, yb) = f(a), f(b); q = [(xa, ya, -out), (xa, ya, D + .5), (xb, yb + (0 if far else -.05), D + .5), (xb, yb + (0 if far else -.05), -out)]; m.quad(*q, tint(col, .92 + .16 * (i % 2)), .03, .25, both=True)
        m.quad((s * o, H - .48, -out - .02), (0, H + rise - .22, -out - .02), (0, H + rise + .1, -out - .02), (s * o, H - .14, -out - .02), '#5a4332', .1, both=True)
    m.box(0, H + rise - .1, D / 2, .5, .4, D + 1.3, tint(col, 1.15), glow=.04)
    for z in (-out - .1,): m.box(0, H + rise - .2, z, .7, .75, .2, tint(col, 1.2), glow=.06)


# ---- higher and lower than the row
thing('ky_h12', 6.0, 8, 420, glow=G)(ot.house(6.0, 8, 'dol', ot.up_rail, 212, wall=CLAY, h1=2.9, h2=2.2, floors=3, lamps='two', rise=1.7)); thing('ky_h13', 7.4, 8, 420, glow=GR)(ot.house(7.4, 8, 'lodl', ot.up_slats, 213, wall=OCHRE, h1=2.9, h2=2.25, floors=3, lamps='row', rise=1.9)); thing('gi_t5', 7.8, 8, 420, glow=GR)(ot.house(7.8, 8, 'ldll', ot.up_rail, 214, wall='#a8482c', h1=2.85, h2=2.25, floors=3, lamps='row', rise=1.8))
@thing('ky_h14', 6.6, 7, 420, glow=G)
def lowshop(far):      # one floor under a great roof
    m = V(215); W, D, H = 6.6, 7.0, 2.85; ot.shell(m, W, D, H, CLAY2, WOOD); footing(m, W, D); m.box(0, 0, -.1, W, .13, .46, STONE)
    for i, (x0, x1) in enumerate(((-3.2, -1.1), (-1.0, 1.0), (1.1, 3.2))):
        if i == 1: goods(m, x0, x1, 1.5, 3) if not far else m.quad((x1, .3, 0), (x0, .3, 0), (x0, 2.2, 0), (x1, 2.2, 0), '#ffc67e', .7)
        else: m.box((x0 + x1) / 2, .13, .02, x1 - x0, .5, .1, WOOD, glow=.05); slats(m, x0, x1, .63, 2.3, 0, far, .13, WOOD, .75)
    noren(m, -1.0, 1.0, 2.3, .7, -.2, 4, far); m.box(0, 2.3, -.03, W, .55, .18, WOOD, glow=.06); [lantern(m, s * 1.6, 2.0, -.6, .2, LAMP, far) for s in (-1, 1)]
    tiles(m, W + .5, -1.15, H - .3, D / 2, H + 2.5, far); tiles(m, W + .5, D + .8, H - .1, D / 2, H + 2.5, True); ot.gables(m, W, D, H, 2.5, CLAY2); ridge(m, W + .5, H + 2.5, D / 2, far); return m
@thing('ky_kura3', 6.4, 9, 480, glow=G)
def kuraend(far):      # a white storehouse, its gable to the street
    m = V(216); W, D, H = 6.4, 9.0, 5.6; ot.shell(m, W, D, H, WHITE, '#33383e'); footing(m, W, D); gablefront(m, W, 0, H, 2.6, 0, PLASTER, .16); m.quad((W / 2, 0, -.02), (-W / 2, 0, -.02), (-W / 2, 1.9, -.02), (W / 2, 1.9, -.02), '#33383e', .05); m.box(0, 1.9, -.03, W + .06, .12, .12, '#d8d0be', glow=.1)
    m.box(0, 0, -.06, 1.9, 2.7, .2, '#d8d0be', glow=.12); m.quad((.7, .15, -.18), (-.7, .15, -.18), (-.7, 2.35, -.18), (.7, 2.35, -.18), '#ffbe74', .55); m.box(0, 3.9, -.06, 1.3, 1.5, .18, '#d8d0be', glow=.12); m.quad((.42, 4.1, -.17), (-.42, 4.1, -.17), (-.42, 5.2, -.17), (.42, 5.2, -.17), '#ffc987', .6)
    if not far: [m.box(s * 1.05, 3.95, -.12, .75, 1.4, .1, '#efe8d8', yaw=s * .5, glow=.12) for s in (-1, 1)]; crest(m, 0, 6.6, -.06, .5, 2, '#33383e', .06); [m.box(x, .15, -.2, .05, 2.2, .04, WOOD) for x in (-.35, 0, .35)]
    endroof(m, W, D, H, 2.6, far, .5); [lantern(m, s * 1.7, 2.2, -.4, .2, LAMP, far) for s in (-1, 1)]; return m


# ---- the streets' landmarks
@thing('ev_brew', 13.0, 12, 900, glow=[14, '#ffc27c', .8, 2.4])
def brewery(far):      # the sake brewery: a great dark hall end-on, a ball of cedar twigs over its door, barrels in a wall, a chimney
    m = V(230); W, D, H = 9.0, 11.0, 5.2; x0 = -2.0
    def hall():
        ot.shell(m, W, D, H, PLASTER, '#3a2c22'); footing(m, W, D); gablefront(m, W, 0, H, 3.5, 0, PLASTER, .2); m.quad((W / 2, 0, -.02), (-W / 2, 0, -.02), (-W / 2, 3.0, -.02), (W / 2, 3.0, -.02), '#3a2c22', .08); [m.box(x, 0, -.05, .2, H + 3.3 * (1 - abs(x) / (W / 2)), .14, '#4a3829', glow=.08) for x in (-3, -1.5, 0, 1.5, 3)]; [m.box(0, y, -.05, w, .22, .16, '#4a3829', glow=.08) for y, w in ((3.0, W), (5.1, W), (6.7, 4.8))]
        m.quad((1.5, .1, -.1), (-1.5, .1, -.1), (-1.5, 2.5, -.1), (1.5, 2.5, -.1), '#ffc67e', .75); noren(m, -1.55, 1.55, 2.6, 1.0, -.3, 1, far); [slats(m, a, a + 1.7, .8, 2.5, -.08, far, .16, '#4a3829', .8) for a in (-3.9, 2.2)]; [slats(m, a, a + 1.1, 3.5, 4.6, -.06, far, .16, '#4a3829', .7) for a in (-2.7, 1.6)]
        endroof(m, W, D, H, 3.5, far, 1.0); m.ball(0, 3.75, -.75, .72, '#6a5a34', 14 if not far else 8, glow=.16); m.quad((1.1, 4.55, -1.3), (-1.1, 4.55, -1.3), (-1.1, 4.95, -.05), (1.1, 4.95, -.05), TILE, .05, both=True); far or m.rod((0, 4.4, -.75), (0, 4.9, -.75), .03, .03, 4, WOOD); [lantern(m, s * 2.0, 2.45, -.7, .3, LAMP, far, 1.4) for s in (-1, 1)]
    m.turned(hall, x0, 0, 0)
    for i, n in enumerate((4, 3, 2, 1)):      # barrels wound in straw, a mark on each
        for j in range(n): x, y = 4.6 + (j - (n - 1) / 2) * .92, i * .8; m.lathe(x, y, .5, [(.36, 0), (.42, .12), (.42, .68), (.36, .78)], 12 if not far else 6, '#e8dcc0', .2); far or crest(m, x, y + .4, .06, .24, i + j, '#b3362a' if (i + j) % 2 else '#2f4f7a', .2)
    m.box(4.6, -.6, .5, 4.0, .6, 1.2, STONE); m.lathe(4.2, -1, 9.2, [(.95, 0), (.62, 14.5), (.74, 14.6), (.74, 15.2), (.5, 15.2)], 10 if not far else 6, '#8a5a44', .07); [m.lathe(4.2, y, 9.2, [(.93 - y * .021, 0), (.93 - y * .021, .14)], 10, '#4a3a32') for y in (4, 8, 12)] if not far else None; return m
@thing('ev_bath', 10.0, 11, 900, glow=[13, '#ffc890', .85, 2.6])
def bath(far):      # the bathhouse: a curved gable over the door, blue curtains, a tall thin chimney
    m = V(231); W, D, H = 9.4, 10.0, 4.4; ot.shell(m, W, D, H, PLASTER, WOOD); footing(m, W, D); m.quad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), PLASTER, .18); m.quad((W / 2, 0, -.02), (-W / 2, 0, -.02), (-W / 2, 1.1, -.02), (W / 2, 1.1, -.02), '#4f7f8a', .14)
    [slats(m, a, a + 2.0, 1.5, 3.1, -.03, far, .2, WOOD2, .9) for a in (-4.3, 2.3)]; tiles(m, W + .6, -1.0, H - .2, D / 2, H + 2.5, far); tiles(m, W + .6, D + .8, H - .2, D / 2, H + 2.5, True); ot.gables(m, W, D, H, 2.5, PLASTER); ridge(m, W + .5, H + 2.5, D / 2, far)
    c = lambda t: 4.15 + .95 * (.5 + .5 * math.cos(math.pi * t)) + .16 * t ** 6; T = np.linspace(-1, 1, 17 if not far else 7); w = 2.5      # the curved gable
    for a, b in zip(T, T[1:]): m.quad((w * b, c(b), -2.2), (w * a, c(a), -2.2), (w * a, c(a), .4), (w * b, c(b), .4), tint(TILE, 1.05), .04, .2, both=True); m.quad((w * b, c(b) - .34, -2.22), (w * a, c(a) - .34, -2.22), (w * a, c(a) + .06, -2.22), (w * b, c(b) + .06, -2.22), '#7a4a30', .16, both=True); m.quad((w * .86 * b, 3.6, -2.0), (w * .86 * a, 3.6, -2.0), (w * .86 * a, c(a) - .2, -2.0), (w * .86 * b, c(b) - .2, -2.0), PLASTER, .3, both=True)
    [m.box(s * 2.0, 0, -1.9, .26, 3.7, .26, WOOD2, glow=.12) for s in (-1, 1)]; m.box(0, 3.35, -1.95, 4.5, .28, .24, WOOD2, glow=.14); m.quad((1.7, .1, -.06), (-1.7, .1, -.06), (-1.7, 3.0, -.06), (1.7, 3.0, -.06), '#ffd294', .85); crest(m, 0, 4.05, -2.06, .38, 1, '#c89a4a', .5)
    n = 6 if not far else 1
    for i in range(n): a, b = -1.8 + 3.6 * i / n + .03, -1.8 + 3.6 * (i + 1) / n - .03; m.quad((b, 1.75, -1.78), (a, 1.75, -1.78), (a, 3.3, -1.78), (b, 3.3, -1.78), '#27508a', .3, both=True); far or crest(m, (a + b) / 2, 2.5, -1.83, .19, i, '#f4efe2', .4)
    [lantern(m, s * 2.7, 2.7, -1.6, .3, LAMP, far, 1.3) for s in (-1, 1)]; m.box(0, 0, -1.2, 4.4, .16, 2.2, STONE); m.lathe(3.0, 0, 8.6, [(.46, 0), (.38, 17), (.46, 17.05), (.46, 17.4)], 10 if not far else 5, '#a8a49a', .06); [m.lathe(3.0, y, 8.6, [(.5, 0), (.5, .16)], 10, '#6a6660') for y in (5, 9.5, 14)] if not far else None; return m
@thing('ev_yagura', 4.6, 5.0, 1000, glow=[12, '#ffb36a', .8, 2.4])
def yagura(far):      # the fire watch: a slim timber tower, a bell under its roof, a lit guard room at its foot
    m = V(232); H = 12.6; c = '#5e4532'; q = lambda s, y: s * (1.65 - .85 * y / H)
    for a in (-1, 1):
        for b in (-1, 1): m.rod((q(a, 0), 0, 2.2 + q(b, 0)), (q(a, H), H, 2.2 + q(b, H)), .15, .12, 6 if not far else 4, c)
    for i, y in enumerate((2.9, 5.2, 7.5, 9.8)):
        r = q(1, y); m.box(0, y, 2.2, 2 * r + .3, .16, .16, c, glow=.06); [m.box(0, y, 2.2 + s * r, 2 * r + .3, .18, .14, c, glow=.07) for s in (-1, 1)]; [m.box(s * r, y, 2.2, .14, .18, 2 * r + .3, c, glow=.07) for s in (-1, 1)]
        if not far and i < 3: r2 = q(1, y + 2.3); [m.rod((s * r, y + .1, 2.2 - r), (-s * r2, y + 2.3, 2.2 - r2), .05, .05, 4, c) for s in (-1, 1)]
    m.box(0, 0, 2.2, 3.1, 2.7, 3.1, PLASTER, glow=.14); m.box(0, 0, .62, 3.2, .9, .08, WOOD, glow=.06); slats(m, -1.2, 1.2, 1.0, 2.3, .62, far, .16, WOOD, .9); tiles(m, 3.9, .1, 2.6, 2.2, 3.5, far); tiles(m, 3.9, 4.3, 2.6, 2.2, 3.5, True)
    m.box(0, H - 2.5, 2.2, 2.7, .16, 2.7, WOOD2, glow=.1); [m.box(0, H - 1.7, 2.2 + s * 1.28, 2.6, .12, .08, VERM, glow=.2) for s in (-1, 1)]; [m.box(s * 1.28, H - 1.7, 2.2, .08, .12, 2.6, VERM, glow=.2) for s in (-1, 1)]; [m.box(a * 1.25, H - 2.4, 2.2 + b * 1.25, .12, 2.6, .12, c, glow=.08) for a in (-1, 1) for b in (-1, 1)]
    m.lathe(0, H - 1.25, 2.2, [(.42, 0), (.38, .12), (.3, .6), (.05, .78)], 10 if not far else 6, '#8a7a3a', .3); lantern(m, .75, H - .7, 1.5, .24, RED, far, 1.4); lantern(m, -.75, H - .7, 1.5, .24, RED, far, 1.4)
    for k in range(4): a = k * math.pi / 2; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); P = lambda r, s, y: (u[0] * r + v[0] * s, y, 2.2 + u[1] * r + v[1] * s); m.quad(P(2.1, -2.1, H), P(2.1, 2.1, H), P(0, 0, H + 1.9), P(0, 0, H + 1.9), tint(TILE, .95 + .1 * (k % 2)), .05, .2, both=True)
    m.ball(0, H + 1.95, 2.2, .2, '#c89a4a', 8, glow=.3); lantern(m, 1.9, 2.1, .3, .22, LAMP, far); return m


# ---- openings in the row
@thing('ev_garden', 10.0, 9.0, 520, glow=[11, '#ffc684', .8, 2.4])
def garden(far):      # a garden over its wall: a roofed gate standing open, a pine, stones, a lit room at the back
    m = V(233)
    for x, w in ((-3.35, 3.3), (3.35, 3.3)): m.box(x, -1.0, .2, w, 1.35, .4, STONE); m.box(x, .35, .2, w, 1.35, .28, '#d3ae72', glow=.12); tiles(m, w, -.34, 1.62, .2, 2.0, far); tiles(m, w, .74, 1.62, .2, 2.0, True); m.box(x, 1.98, .2, w, .13, .2, tint(TILE, 1.1), glow=.04)
    [m.box(s * 1.45, 0, .3, .3, 2.9, .3, WOOD2, glow=.12) for s in (-1, 1)]; m.box(0, 2.6, .3, 3.9, .26, .34, WOOD2, glow=.12); tiles(m, 4.5, -.8, 2.8, .3, 3.7, far); tiles(m, 4.5, 1.4, 2.8, .3, 3.7, True); ridge(m, 4.4, 3.7, .3, far); lantern(m, 0, 2.1, .1, .26, LAMP, far, 1.4)
    m.quad((5, .02, .4), (-5, .02, .4), (-5, .02, 8.8), (5, .02, 8.8), '#5a6a3a', .07); [m.lathe(x, .0, z, [(.42, 0), (.4, .08), (.001, .09)], 9, '#a39c8e', .1) for x, z in ((0, .9), (.25, 1.9), (-.1, 2.9), (.3, 3.9), (0, 4.9))] if not far else None
    m.box(0, 0, 7.6, 9.2, .4, .2, STONE); m.quad((4.5, .4, 7.4), (-4.5, .4, 7.4), (-4.5, 2.7, 7.4), (4.5, 2.7, 7.4), '#ffcf8c', .75); slats(m, -4.5, 4.5, .4, 2.7, 7.36, far, .45, WOOD, .8); tiles(m, 10, 6.3, 2.7, 9.0, 4.3, far)
    pine(m, -2.7, 3.4, 6.4, far, 5, 1.15); pine(m, 3.3, 4.6, 4.6, far, 6, .85); [m.ball(x, .25, z, r, '#4f6a3a', 9 if not far else 6, glow=.08, sy=.7) for x, z, r in ((2.2, 2.2, .7), (3.2, 2.6, .55), (-3.9, 2.0, .6))]; return m
@thing('ev_lane', 5.2, 18, 460, glow=[10, '#ff9a62', .75, 2.6])
def sidelane(far):      # a lane going off between two houses: flags underfoot, lanterns overhead, a lit door at its end
    m = V(234); n = 12 if not far else 1; W = 4.9
    for i in range(n):
        for s in ((-1, 1) if not far else (0,)): x, w = (s * W / 4, W / 2 - .05) if s else (0, W); m.quad((x + w / 2, .05, 18 * i / n + .03), (x - w / 2, .05, 18 * i / n + .03), (x - w / 2, .05, 18 * (i + 1) / n - .03), (x + w / 2, .05, 18 * (i + 1) / n - .03), tint('#6e675c', m.R.uniform(.9, 1.1)), .06)
    m.box(0, -.8, 9, W, .83, 18, '#4a453d')
    for s in (-1, 1): m.box(s * (W / 2 - .06), 0, 9, .12, 3.4, 18, '#6a4c34', glow=.12); [slats(m, 0, 0, 0, 0, 0, True) for _ in ()]; [m.quad(*[(s * (W / 2 - .14), y, z) for y, z in (((.9, z0), (.9, z0 + 1.5), (2.3, z0 + 1.5), (2.3, z0)) if s < 0 else ((.9, z0 + 1.5), (.9, z0), (2.3, z0), (2.3, z0 + 1.5)))], '#ffc987', .8, both=True) for z0 in (2.2, 6.2, 10.4)]
    for i, z in enumerate((1.4, 5.0, 8.6, 12.2, 15.6)): far or m.rod((-W / 2, 3.35, z), (W / 2, 3.35, z), .02, .02, 3, '#2a2624'); [lantern(m, x, 2.72, z, .22, RED if (i + j) % 2 else LAMP, far, 1.4) for j, x in enumerate((-1.3, 0, 1.3))]
    m.box(0, 0, 17.8, W, 4.6, .2, '#7a5838', glow=.1); m.quad((1.1, .1, 17.6), (-1.1, .1, 17.6), (-1.1, 2.4, 17.6), (1.1, 2.4, 17.6), '#ffd294', .95); noren(m, -1.1, 1.1, 2.5, .8, 17.4, 2, far); tiles(m, W, 16.4, 3.2, 17.8, 3.9, far); far or [m.box(s * 1.7, .05, 16.6, .4, .85, .4, '#ffdc9c', glow=.95) for s in (-1, 1)]; return m
@thing('ev_shrine', 7.6, 10, 620, glow=[12, '#ffb070', .85, 2.2])
def wayside(far):      # a small shrine set back from the street: a red gate, white gravel, a hall no bigger than a cart, a cherry over it
    m = V(235); n = 10 if not far else 6; m.quad((3.8, .04, 0), (-3.8, .04, 0), (-3.8, .04, 10), (3.8, .04, 10), '#cfc6b2', .14); m.box(0, 0, 4.2, 1.5, .1, 8.2, '#a39c8e', glow=.1)
    for s in (-1, 1): m.lathe(s * 1.75, 0, 1.0, [(.26, 0), (.26, .5), (.2, .52), (.18, 3.6)], n, VERM, .3); m.lathe(s * 1.75, 0, 1.0, [(.28, 0), (.28, .45)], n, '#22201e'); m.box(s * 3.72, 0, 5, .16, 1.5, 10, VERM, glow=.2); m.box(s * 3.72, 1.5, 5, .26, .1, 10, '#2c2622')
    m.box(0, 3.0, 1.0, 4.1, .24, .2, VERM, glow=.32); m.box(0, 3.55, 1.0, 4.9, .3, .3, VERM, glow=.32); m.box(0, 3.85, 1.0, 5.2, .12, .42, '#2c2622'); m.box(0, 3.22, .98, .5, .36, .1, '#e0b04a', glow=.4)
    m.box(0, 0, 7.6, 3.6, .9, 2.8, STONE, glow=.06); m.box(0, .9, 7.6, 2.7, 2.1, 2.2, '#e9dcc4', glow=.2); m.quad((.95, 1.0, 6.46), (-.95, 1.0, 6.46), (-.95, 2.7, 6.46), (.95, 2.7, 6.46), '#ffcf86', .95); [m.box(x, .9, 6.42, .16, 2.1, .16, VERM, glow=.3) for x in (-1.3, -.45, .45, 1.3)]; tiles(m, 4.4, 5.2, 2.9, 7.6, 4.6, far, '#6a3a2a'); tiles(m, 4.4, 9.8, 2.9, 7.6, 4.6, True, '#6a3a2a'); ridge(m, 4.3, 4.6, 7.6, far); [m.box(0, h, 5.6 + .35 * i, 1.7, .3, .4, STONE, glow=.08) for i, h in ((0, 0), (1, .3), (2, .6))]
    for s in (-1, 1): m.lathe(s * 2.6, 0, 3.6, [(.34, 0), (.3, .2), (.14, .28), (.13, 1.1), (.3, 1.2), (.32, 1.3)], 8, '#9c958a', .06); m.box(s * 2.6, 1.3, 3.6, .36, .38, .36, '#ffcf8c', glow=.9); m.lathe(s * 2.6, 1.68, 3.6, [(.52, 0), (.16, .34), (.02, .5)], 8, '#8f887e', .05)
    lantern(m, 0, 2.55, 5.4, .3, RED, far, 1.4); m.rod((2.9, 0, 8.8), (2.5, 3.6, 8.4), .2, .13, 7, '#4a3a30'); [m.ball(2.4 + dx, 4.6 + dy, 8.3 + dz, r, tint('#eeb0c4', q), 11 if not far else 7, glow=.1, sy=.72) for dx, dy, dz, r, q in ((0, 0, 0, 1.7, 1), (-1.3, -.4, -.5, 1.25, 1.15), (1.1, -.2, .3, 1.2, .9), (-.3, 1.0, 0, 1.2, 1.2))]; return m
