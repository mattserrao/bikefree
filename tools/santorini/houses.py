"""The white towns' houses: street houses (front to the road), the terraces that hang over the caldera (front to the sea, seen from behind and above by the rider), churches, lanes, walls. SIZE[name] = (width, depth)."""
from .forms import *
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f


def sides(m, W, D, ys, far, shut, x0=0., p=.35):
    """small windows in both side walls and the back: no wall is blank"""
    for y in ys:
        for q, dg in ((-1, 90), (1, -90)):
            for z in ((D * .5,) if far or D < 7 else (D * .3, D * .72)): m.turned(lambda: pane(m, 0, 0, 1.05, .62, far, g=lit(m, p), kind='s', shut=shut if not far else None), x0 + q * (W / 2), z, dg, y)
        for x in np.linspace(-W / 2 + 1.5, W / 2 - 1.5, max(1, int(W / 3.4))): m.turned(lambda: pane(m, 0, 0, 1.05, .62, far, g=lit(m, p), kind='s'), x0 + x, D, 180, y)
def body(m, W, D, H, far, col=WHITE, par=.5): block(m, 0, 0, W, D, DEEP, H, col, par, far)


def townhouse(W, D, seed, floors=2, cols=3, col=WHITE, blue=BLUE, balcony=True, chapel=False, vaulted=False, h0=3.3, h=3.0):
    def f(far):
        m = V(seed); H = h0 + h * (floors - 1); body(m, W, D, H, far, col); X = list(np.linspace(-W / 2 + 1.35, W / 2 - 1.35, cols)); dx = X[seed % cols]; door(m, dx, 1.15, 2.45, far, col=blue)
        for x in X:
            if x != dx: pane(m, x, .95, 2.35, .85, far, g=lit(m, .5), shut=blue)
        for q in range(1, floors):
            y = h0 + h * (q - 1)
            if balcony and q == 1: bx = X[(seed + 1) % cols]; m.box(bx, y + .02, -.5, 2.3, .14, 1.0, WHITE2); rail(m, bx - 1.1, bx + 1.1, y + .16, -.95, far, blue); far or [m.box(bx + s * 1.1, y + .16, -.5, .04, .95, .95, blue) for s in (-1, 1)]; door(m, bx, .95, 2.2, far, y=y + .12, col=blue, step=False, light=lit(m, .6)); far or pot(m, bx - .8, -.6, far, .55, y + .16)
            for x in X:
                if not (balcony and q == 1 and x == X[(seed + 1) % cols]): pane(m, x, y + .75, y + 2.05, .78, far, g=lit(m, .5), shut=blue)
        if vaulted: vault(m, 0, .7, W * .62, D - 1.4, H + 1.2, W * .26, col); cube(m, 0, .7, W * .62, D - 1.4, H - .1, H + 1.2, col, .02, False, False); pane(m, 0, H + 1.0, H + 1.9, .7, far, z=.7, g=lit(m, .7))
        else: chimney(m, W * .28, D * .45, H, far); far or pot(m, -W * .3, 1.0, far, .8, H)
        if not far: lantern(m, dx + .95, 2.1, 0, far)
        sides(m, W, D, [1.0 + h * q if q == 0 else h0 + h * (q - 1) + .8 for q in range(floors)], far, blue); return m
    return f
for n, W, D, a in (('th1', 8.4, 8.5, dict(seed=1, cols=3)), ('th2', 6.6, 8.5, dict(seed=2, cols=2, blue=TURQ, vaulted=True)), ('th3', 9.8, 9, dict(seed=3, cols=4, floors=2, blue='#2f6f9e')), ('th4', 7.4, 8.5, dict(seed=4, cols=3, floors=3, h=2.9, blue=BLUE2)), ('th6', 9.2, 8.5, dict(seed=6, cols=3, floors=1, blue='#4c7f8c', vaulted=True, balcony=False)), ('th7', 8.0, 8.5, dict(seed=7, cols=3, floors=2, blue='#7a4a36', col='#f3e8d6')), ('th5', 6.2, 8, dict(seed=5, cols=2, floors=1, vaulted=True, balcony=False))): thing(n, W, D)(townhouse(W, D, **a))


@thing('st1', 8.2, 8.5)
def st1(far):      # a house with its stair outside, up over an arch
    m = V(21); block(m, 1.35, 0, 5.5, 8.5, DEEP, 3.3, far=far); block(m, 1.35, 2.6, 5.5, 5.9, 3.3, 6.2, far=far, foot=False); door(m, .3, 1.1, 2.4, far); pane(m, 2.7, .95, 2.3, .85, far, g=.85, shut=BLUE)
    door(m, .2, 1.0, 2.2, far, z=2.6, y=3.3, col=BLUE, step=False); pane(m, 2.5, 4.1, 5.3, .8, far, z=2.6, g=lit(m, .6), shut=BLUE)
    n = 5 if far else 11
    for i in range(n): r = 3.3 / n; m.box(-2.85, 0 if i else DEEP, .3 + (i + .5) * 4.4 / n, 1.9, (i + 1) * r + (0 if i else -DEEP), 4.4 / n, WHITE); far or m.F(-3.8, -1.9, (i + 1) * r - .05, (i + 1) * r, .3 + i * 4.4 / n - .008, BLUE2)
    block(m, -2.75, 4.7, 2.7, 3.8, DEEP, 3.3, far=far); m.box(-3.9, 0, 2.6, .22, .6, 4.6, WHITE)
    for i in range(3 if far else 8): m.box(-3.9, .4 + i * 3.3 / 8, .5 + i * .55, .22, .85, .56, WHITE)
    if not far: [pot(m, -2.2, .6 + 1.6 * i, far, .55, .3 + 1.2 * i) for i in range(3)]; pot(m, 3.4, -.45, far, .8); lantern(m, 1.25, 2.15, 0, far); pergola(m, -.9, 1.0, .5, 2.3, 3.3, far, 2.3)
    chimney(m, 3.2, 6, 6.2, far); sides(m, 5.5, 8.5, [1.0, 4.1], far, BLUE, 1.35); return m
def shop(W, seed, goods, blue=BLUE, upper=True, awn='#f2ead8', D=8.5):
    def f(far):
        m = V(seed); H = 3.5; k = max(2, int(W / 3.0)); X = np.linspace(-W / 2 + W / k / 2, W / 2 - W / k / 2, k); body(m, W, D, H, far)
        for i, x in enumerate(X):      # broad arches, lit inside, goods in them and on the step
            w = W / k - .85; pane(m, x, .05, 2.75, w, far, g=.62, col='#e8a860', bars=False, frame=WHITE, o=.16)
            if far: continue
            if goods == 'pots':
                for y in (.55, 1.15, 1.7): m.box(x, y, -.1, w * .9, .04, .2, '#8a6440', glow=.25); [m.lathe(x - w * .4 + j * w * .8 / 5, y + .04, -.14, [(.05, 0), (.10, .1), (.04, .2), (.08, .27)], 6, ['#2f6fb0', '#f4f0e6', '#c86a40', '#3f9aa4', '#e8c060'][m.R.integers(5)], .32, .4) for j in range(6)]
            elif goods == 'cloth': [m.quad((x - w * .42 + j * w * .28 + .24, 1.1, -.17), (x - w * .42 + j * w * .28, 1.1, -.17), (x - w * .42 + j * w * .28, 2.25, -.17), (x - w * .42 + j * w * .28 + .24, 2.25, -.17), ['#f8f4ea', '#3f7cc4', '#e8a0a0', '#f0d890'][j % 4], .3, both=True) for j in range(4)]
            elif goods == 'hats':
                for y in (.75, 1.35, 1.95): [m.lathe(x - w * .36 + j * w * .24, y, -.16, [(.24, 0), (.13, .02), (.12, .14), (.02, .17)], 9, ['#e8d8a8', '#f4f0e6', '#d8a860', '#7fb0de'][(j + int(y * 5)) % 4], .3) for j in range(4)]; m.box(x, y - .05, -.12, w * .9, .04, .22, '#8a6440', glow=.25)
            elif goods == 'art':
                for j in range(3):
                    for y in (.7, 1.55): px = x - w * .30 + j * w * .30; m.box(px, y, -.09, w * .26, .7, .05, '#f8f4ea', glow=.3); m.F(px - w * .10, px + w * .10, y + .08, y + .36, -.125, ['#2f6fb0', '#e08a4a', '#2a5fae'][(j + int(y)) % 3], .35); m.F(px - w * .10, px + w * .10, y + .36, y + .62, -.125, ['#f0c070', '#7fb0de', '#f4e8d0'][(j + int(y)) % 3], .35)
            elif goods == 'food': m.box(x, .1, -.32, w * .9, .62, .46, WOOD); [m.box(x - w * .3 + j * w * .3, .72, -.32, w * .28, .10, .44, '#a8804f') or [m.ball(x - w * .3 + j * w * .3 + dx, .84 + .03 * ((dx > 0) + (dz > 0)), -.32 + dz, .062, ['#d8422f', '#f0a02c', '#7f9a3a', '#f2d050', '#8a3a5a'][(j + i * 3) % 5], 6) for dx in np.linspace(-w * .10, w * .10, 5) for dz in (-.14, 0, .14)] for j in range(3)]
        a, b = -W / 2 + .3, W / 2 - .3; m.quad((b, 3.05, -.1), (a, 3.05, -.1), (a, 2.65, -1.45), (b, 2.65, -1.45), awn, .04, both=True); m.quad((b, 2.45, -1.45), (a, 2.45, -1.45), (a, 2.65, -1.45), (b, 2.65, -1.45), blue, .02, both=True)
        far or [m.quad((a + (j + 1) * .55, 3.06, -.1), (a + j * .55 + .27, 3.06, -.1), (a + j * .55 + .27, 2.66, -1.46), (a + (j + 1) * .55, 2.66, -1.46), blue, .03) for j in range(int((b - a) / .55))]
        if upper: block(m, 0, 2.4, W, D - 2.4, H, H + 2.8, far=far, foot=False); [pane(m, x, H + .85, H + 2.1, .8, far, z=2.4, g=lit(m, .5), shut=blue) for x in X]; pergola(m, -W * .4, W * .4, .5, 2.1, H, far, 2.2); chimney(m, W * .3, D * .6, H + 2.8, far)
        else: pergola(m, -W * .4, W * .4, .8, 4.2, H, far); far or [table(m, x, 2.2, H, far) for x in (-W * .22, W * .22)]
        sides(m, W, D, [1.0, H + .9] if upper else [1.0], far, blue); return m
    return f
for n, W, a in (('sh1', 9.2, dict(seed=31, goods='pots')), ('sh2', 7.4, dict(seed=32, goods='cloth', blue=TURQ, upper=False)), ('sh3', 10.4, dict(seed=33, goods='food', blue='#2f6f9e')), ('sh4', 8.2, dict(seed=34, goods='pots', upper=False, awn='#dfe8ee')), ('sh5', 8.8, dict(seed=35, goods='hats', blue='#4f8f7a', awn='#f0dcb0')), ('sh6', 9.6, dict(seed=36, goods='art', blue='#2a4f8a', upper=False, awn='#f6f2e8'))): thing(n, W, 8.5)(shop(W, **a))


def captain(W, seed, col, blue, D=9):      # a sea captain's house: even, pilasters, fanlights, a colour of its own
    def f(far):
        m = V(seed); H = 6.9; body(m, W, D, H, far, col, .25); m.box(0, H + .02, D / 2, W + .45, .28, D + .45, WHITE); m.box(0, 3.45, -.02, W + .12, .2, .16, WHITE); X = np.linspace(-W / 2 + 1.7, W / 2 - 1.7, 3)
        for s in (-1, 0, 1) if not far else (-1, 1): [m.box(x, 0, -.02, .42, H, .16, WHITE) for x in ((s * (W / 2 - .3),) if s else ())]
        door(m, X[1], 1.35, 2.9, far, col=blue, light=.8); [pane(m, x, .95, 2.6, .95, far, g=lit(m, .6), shut=blue, frame=WHITE, o=.18) for x in (X[0], X[2])]; [pane(m, x, 4.25, 6.0, .95, far, g=lit(m, .6), shut=blue, frame=WHITE, o=.18) for x in X]
        if not far:
            m.box(X[1], 3.62, -.5, 2.2, .12, .95, WHITE); rail(m, X[1] - 1.05, X[1] + 1.05, 3.74, -.93, far, '#33383e'); [lantern(m, X[1] + s * 1.1, 2.3, 0, far) for s in (-1, 1)]; [pot(m, X[1] + s * 1.25, -.5, far, .9) for s in (-1, 1)]; m.box(X[1], -.02, -.5, 2.6, .2, 1.0, '#d8cfc0')
        P = [(-W * .24, H + .3), (0, H + 1.5), (W * .24, H + .3)]; m.poly(P, -.05, WHITE); m.poly([(x * .72, H + .3 + (y - H - .3) * .72 + .1) for x, y in P], -.08, col); sides(m, W, D, [1.0, 4.4], far, blue); return m
    return f
for n, W, a in (('cp1', 10.2, dict(seed=41, col=OCHRE, blue='#5a3a2c')), ('cp2', 9.4, dict(seed=42, col=ROSE, blue='#3f6a7a')), ('cp3', 10.8, dict(seed=43, col='#f0e4c8', blue=BLUE))): thing(n, W, 9)(captain(W, **a))
@thing('gt1', 7, 6)
def gt1(far):      # a garden gate in a white wall, bougainvillea over it
    m = V(51); arch_wall(m, 0, 0, 7, 2.3, .4, [(-2.4, .9, .5, .5), (2.4, .9, .5, .5)] if not far else [], far=far); cube(m, 0, -.12, 2.4, .7, DEEP, 3.0, bev=.1); door(m, 0, 1.2, 2.3, far, z=-.12, col=BLUE2); bells(m, 0, 2.95, .0, far, 1, 1.5, .8); m.box(0, DEEP, .2, 7, -DEEP, .4, SHADE); m.box(0, -.6, 3.2, 7, .55, 5.6, '#cfc4b2')
    boug(m, [(-2.5, 2.5, .5, 1.0, .8), (-1.4, 2.9, .5, .75, .8), (-3.0, 1.7, .1, .6, 1.2)], far, 330); leaves(m, [(2.4, 2.6, 2.6, 1.3, .9), (1.4, 2.0, 3.0, 1.0, .9)], 26 if far else 240, ['#5c7a3c', '#6f8f48', '#46622e'], .3 if far else .2); return m
@thing('yd1', 9, 7)
def yd1(far):      # a taverna's terrace under a vine
    m = V(52); m.box(0, DEEP, 3.5, 9, .02 - DEEP, 7, '#d8cfc0'); arch_wall(m, 0, 6.6, 9, 3.4, .4, [(-2.8, 0, 1.2, 1.7), (2.8, 1.0, .8, .6)], far=far); pergola(m, -4.2, 4.2, .5, 6.0, 0, far, 2.6)
    [table(m, x, z, 0, far, ['#3f7cc4', '#f4f0e6'][(i + j) % 2]) for i, x in enumerate((-3, 0, 3)) for j, z in enumerate((1.5, 4.3))]; far or [m.ball(x, 2.35, z, .10, '#ffd08a', 6, .95) for x in np.linspace(-4, 4, 9) for z in (.6, 5.8)]; [pot(m, x, .15, far, .8) for x in (-4.1, 4.1)]; m.box(0, 0, 6.2, 9, .02, .1, WHITE); return m


# ---------------------------------------------------------------------------------------------------------------- over the caldera: z runs inland, the sea lies at −z; y 0 is the flat roof on top
def sun_bed(m, x, z, y): m.box(x, y + .18, z, .62, .10, 1.7, '#f4eee0'); m.quad((x + .31, y + .28, z + .5), (x - .31, y + .28, z + .5), (x - .31, y + .62, z + .95), (x + .31, y + .62, z + .95), '#f4eee0', both=True)
def cascade(W, seed, plan, blue=BLUE):
    """steps of terraces: plan = [(x, width, depth, kind)] for each of three levels, the highest first; kind: flat, vault, dome, pool, tables"""
    def f(far):
        m = V(seed); y, z1 = 0., 0.
        for L, row in enumerate(plan):
            dmax = max(q[2] for q in row)
            for x, w, d, kind in row:
                z0 = z1 - d; yb = -14 if L else -9
                if kind in ('vault', 'dome'): block(m, x, z0, w, d, yb, y - (1.2 if kind == 'vault' else 0), par=.1 if kind == 'vault' else .35, far=far, foot=False)
                else: block(m, x, z0, w, d, yb, y, par=.45 if kind != 'pool' else .3, far=far, foot=False)
                if kind == 'vault': vault(m, x, z0 + .02, w - .3, d - .04, y - 1.1, min(1.9, w * .36))
                if kind == 'dome': dome(m, x, y, z0 + d / 2, min(w, d) * .36, far, blue, .8, glow=.7)
                if kind == 'pool': up(m, [(x - w * .36, y + .06, z0 + .8), (x + w * .36, y + .06, z0 + .8), (x + w * .36, y + .06, z0 + d * .55), (x - w * .36, y + .06, z0 + d * .55)], '#3fb8c8', .28); far or [sun_bed(m, x + q, z0 + d * .75, y) for q in (-w * .28, -w * .08, w * .18)]; far or parasol(m, x + w * .34, z0 + d * .74, y, far)
                if kind == 'tables': far or [table(m, x + q, z0 + d * .5, y, far, '#f4f0e6', 2) for q in (-w * .26, w * .22)]; parasol(m, x + w * .1, z0 + d * .62, y, far); far or boug(m, [(x - w * .42, y + .5, z0 + d * .85, .7, .8)], far, 120)
                if kind == 'flat' and not far: chimney(m, x + w * .3, z0 + d * .6, y, far); pot(m, x - w * .32, z0 + .8, far, .8, y + 0); m.R.random() < .5 and boug(m, [(x - w * .4, y + .3, z0 + d * .8, .65, .8), (x - w * .28, y + .2, z0 + d * .9, .5, .8)], far, 130)
                # the fronts, out over the water: seen from the next bend and from the sea
                n = max(1, int(w / 2.6)); X = np.linspace(x - w / 2 + 1.1, x + w / 2 - 1.1, n) if n > 1 else [x]
                for i, xx in enumerate(X): (door(m, xx, 1.0, 2.2, far, z=z0, y=y - 3.0, col=blue, step=False) if i == seed % n else pane(m, xx, y - 2.3, y - 1.1, .8, far, z=z0, g=lit(m, .55), shut=blue if not far else None))
            if L == 0:      # its back, to the road: a door, small lit windows, a lamp
                for j, (x, w, d, kind) in enumerate(row): m.turned(lambda: (door(m, -.9, .95, 2.1, far, y=-3.0, col=blue, step=False), pane(m, 1.0, -2.1, -1.0, .7, far, g=.85), far or lantern(m, 0, -.9, 0, far)), x, 0, 180)
            z1 -= dmax * .92; y -= 3.05
        return m
    return f
P3 = lambda a, b, c: [a, b, c]
for n, W, seed, plan, bl in (('kd1', 15, 61, P3([(-4.2, 6.4, 5.4, 'flat'), (3.4, 7.6, 5.0, 'vault')], [(-3.6, 7.6, 5.4, 'tables'), (4.2, 6.4, 5.4, 'flat')], [(-4.6, 5.6, 5, 'vault'), (2.0, 7.6, 5, 'pool')]), BLUE),
                             ('kd2', 17, 62, P3([(-5.0, 7, 5.6, 'dome'), (3.4, 9.4, 5.0, 'flat')], [(-4.4, 8, 5.2, 'flat'), (4.6, 7.4, 5.4, 'pool')], [(-3, 9, 5, 'tables'), (5.4, 5.4, 5, 'vault')]), BLUE2),
                             ('kd3', 13, 63, P3([(-3.2, 6.4, 5, 'pool'), (3.4, 6.2, 5.4, 'flat')], [(-2.6, 7.6, 5.2, 'vault'), (4.0, 5, 5.2, 'tables')], [(0, 12, 5, 'flat')]), TURQ),
                             ('kd4', 16, 64, P3([(-4.6, 6.6, 5.2, 'vault'), (2.6, 4.6, 5.2, 'vault'), (6.4, 3.2, 4.6, 'flat')], [(-2, 11, 5.4, 'flat'), (6, 4, 5, 'tables')], [(-4, 7, 5, 'pool'), (4, 7.4, 5, 'dome')]), BLUE),
                             ('kd5', 14, 65, P3([(-3.4, 7, 5, 'tables'), (3.8, 6.2, 5.2, 'dome')], [(-3.8, 6, 5.2, 'flat'), (2.8, 7.4, 5.2, 'vault')], [(-2, 9, 5, 'flat'), (5, 4, 5, 'flat')]), '#2f6f9e')): thing(n, W, 15, 1500)(cascade(W, seed, plan, bl))


# ---------------------------------------------------------------------------------------------------------------- churches
@thing('ch1', 11, 15, 1600)
def ch1(far):      # the blue-domed church with its bell gable: the picture everyone knows
    m = V(71); block(m, 0, 0, 10, 14.5, DEEP - 3, 5.2, par=.4, far=far); vault(m, 0, .3, 5.2, 14, 5.2, 2.0); block(m, 0, 4.2, 7.4, 7.4, 5.0, 7.0, par=.2, far=far, foot=False); dome(m, 0, 7.1, 7.9, 3.35, far, drum=1.7, glow=.8)
    door(m, 0, 1.7, 3.4, far, col=BLUE, light=.85); [pane(m, s * 3.2, 1.6, 3.3, .9, far, g=.8, shut=None) for s in (-1, 1)]; pane(m, 0, 5.4, 6.4, .8, far, z=.3, g=.8); bells(m, -3.0, 5.4, .1, far, 3, k=.95)
    [m.turned(lambda: pane(m, 0, 2.2, 3.8, .8, far, g=.8), s * 5, z, -90 * s) for s in (-1, 1) for z in (3.4, 7.2, 11)]; m.box(0, DEEP, 14.8, 5, 4.6 - DEEP, 1.4, WHITE); far or [lantern(m, s * 1.5, 2.6, 0, far, 1.2) for s in (-1, 1)]; return m
@thing('ch2', 7, 10, 1200)
def ch2(far):      # a small one: a blue vault, a single bell
    m = V(72); cube(m, 0, 0, 6, 9.5, DEEP - 3, 3.6, bev=.12); vault(m, 0, .2, 5.8, 9.1, 3.55, 1.9, BLUE); m.poly([(-3.1 * math.cos(t), 3.5 + 2.15 * math.sin(t)) for t in np.linspace(0, math.pi, 11)], .06, WHITE); m.turned(lambda: m.poly([(-3.1 * math.cos(t), 3.5 + 2.15 * math.sin(t)) for t in np.linspace(0, math.pi, 11)], .06, WHITE), 0, 9.5, 180)
    door(m, 0, 1.3, 2.6, far, col=BLUE, light=.8); pane(m, 0, 3.3, 4.2, .6, far, g=.8); bells(m, 0, 5.4, .05, far, 1, 1.7, .95); [m.turned(lambda: pane(m, 0, 1.5, 2.7, .6, far, g=.7), s * 3, z, -90 * s) for s in (-1, 1) for z in (3, 6.5)]; far or [pot(m, s * 1.5, -.4, far, .9) for s in (-1, 1)]; return m
@thing('ch3', 26, 26, 2200)
def ch3(far):      # the great church of Fira: arcades, a wide dome, a tall bell tower
    m = V(73); block(m, 0, 4, 22, 20, DEEP - 3, 8.5, par=.5, far=far); arch_wall(m, 0, 0, 24, 5.6, .6, [(x, 0, 2.6, 2.7) for x in np.linspace(-9.6, 9.6, 7)], far=far); m.box(0, 5.5, 2.2, 24, .3, 4.6, WHITE); m.box(0, DEEP, 2, 24, -DEEP, 4, SHADE); block(m, 0, 7.5, 13, 13, 8.4, 11, par=.3, far=far, foot=False); dome(m, 0, 11.1, 14, 5.8, far, drum=2.6, col=WHITE2 if False else BLUE, glow=.8)
    [dome(m, s * 8.4, 8.9, z, 1.9, far, drum=.9, glow=.6) for s in (-1, 1) for z in (7, 20.6)]; [door(m, x, 1.8, 3.6, far, z=4, col=BLUE, light=.85) for x in (-6.4, 0, 6.4)]; [m.turned(lambda: pane(m, 0, 2.4, 5.2, 1.1, far, g=.75), s * 11, z, -90 * s) for s in (-1, 1) for z in (8, 13, 18)]; [pane(m, x, 6.4, 7.9, .8, far, z=4, g=.7) for x in np.linspace(-9, 9, 7)]
    for k, (y, w) in enumerate(((0, 4.6), (9.5, 4.0), (14.5, 3.4))): cube(m, -14.6, 6 + k * .3, w, w, DEEP if k == 0 else y - .2, y + (9.5 if k == 0 else 5), bev=.12); m.box(-14.6, y + (9.5 if k == 0 else 5) - .12, 6 + k * .3 + w / 2, w + .5, .24, w + .5, WHITE)
    [m.turned(lambda: pane(m, 0, y, y + 3.2, 1.5, far, z=0, g=.5, bars=False), -14.6 + dx * w / 2, 6 + k + w / 2 + dz * w / 2, dg) for y, w, k in ((10.6, 4.0, .3), (15.4, 3.4, .6)) for dx, dz, dg in ((0, -1, 0), (-1, 0, 90), (1, 0, -90), (0, 1, 180))]; dome(m, -14.6, 19.5, 8.3, 1.6, far, drum=.5, win=False); return m


# ---------------------------------------------------------------------------------------------------------------- lanes, walls, small street things
@thing('lnup', 2.6, 8.5, 700)
def lnup(far):      # a stepped lane between two houses, uphill
    m = V(81); steps(m, 0, .2, 2.6, 6 if far else 13, 3.0 / (6 if far else 13), 8.2 / (6 if far else 13)); m.box(0, DEEP, 4.2, 2.6, -DEEP, 8.4, SHADE); arch_wall(m, 0, 6.8, 2.6, 6.2, .4, [(0, 2.4, 1.7, 1.9)], y0=0, far=far)
    if not far: [pot(m, s * 1.05, .7 + i * 1.5, far, .62, .2 + i * .55) for i in range(4) for s in ((-1,) if i % 2 else (1,))]; lantern(m, -.9, 3.0, 6.8, far)
    boug(m, [(1.0, 4.4, 6.6, .75, .8), (.4, 5.2, 6.7, .6, .8)], far, 160); return m
@thing('lndn', 2.8, 8.5, 700)
def lndn(far):      # and one down towards the water
    m = V(82); m.box(0, -.12, .5, 2.8, .12, 1.0, '#d8cfc0'); steps(m, 0, 1.0, 2.8, 5 if far else 14, .28 * (14 / 5 if far else 1), .54 * (14 / 5 if far else 1), down=True); [m.box(s * 1.5, -5, 4.4, .24, 5.75, 8.6, WHITE) for s in (-1, 1)]; far or [pot(m, s * 1.1, 1.4 + 1.9 * i, far, .6, -.35 - i) for i in range(3) for s in (-1, 1)]
    return m
@thing('bal', 5, .4, 420)
def bal(far):      # a white balustrade, 5 m
    m = V(83); cube(m, 0, -.16, 5.02, .32, -3.5, .16, bev=.03); m.box(0, .82, 0, 5.02, .16, .36, WHITE)
    if far: m.F(-2.5, 2.5, .16, .82, 0, SHADE); m.turned(lambda: m.F(-2.5, 2.5, .16, .82, 0, SHADE), 0, 0, 180)
    else: [m.lathe(x, .16, 0, [(.075, 0), (.10, .18), (.05, .36), (.075, .66)], 6, WHITE) for x in np.arange(-2.3, 2.4, .31)]
    m.box(-2.4, 0, 0, .34, 1.12, .4, WHITE); return m
@thing('wal', 5, .4, 420)
def wal(far): m = V(84); cube(m, 0, -.2, 5.06, .4, -1.3, .84, bev=.09); return m
@thing('walb', 5, .4, 420)
def walb(far): m = V(85); cube(m, 0, -.18, 5.02, .36, -3.5, .92, bev=.09); boug(m, [(-1.2, .95, 0, .6, .7), (-.3, 1.05, .05, .7, .75), (.7, .9, 0, .55, .7)], far, 260); return m
@thing('lamp', reach=320, foot=.5, glow=[13, '#ffd08a', 1, 3.6])
def lamp(far):
    m = V(86); m.lathe(0, 0, 0, [(.16, 0), (.13, .3), (.055, .5), (.045, 3.3)], 5 if far else 9, '#2c3036'); m.lathe(0, 3.3, 0, [(.10, 0), (.19, .40)], 6, '#ffdca4', .95); m.lathe(0, 3.7, 0, [(.24, 0), (.05, .22), (.02, .34)], 6, '#2c3036'); return m
@thing('potb', reach=170, foot=.8)
def potb(far): m = V(87); pot(m, 0, 0, far, 1.7); return m
@thing('potw', reach=170, foot=.8)
def potw(far): m = V(88); pot(m, 0, 0, far, 1.5, col='#f0ebe0', plant=BOUG); pot(m, .75, .2, far, 1.0, col='#c0714a'); return m
@thing('bush', reach=300, foot=.8)
def bush(far): m = V(89); boug(m, [(0, .9, 0, .95, .95), (.6, 1.6, 0, .8, .9), (-.5, 1.9, .1, .8, .9), (.1, 2.5, 0, .6, .8)], far, 480); m.lathe(0, 0, 0, [(.10, 0), (.07, .9)], 6, WOOD); return m
@thing('olive', reach=420, foot=.8)
def olive(far): m = V(90); m.lathe(0, 0, 0, [(.24, 0), (.17, .8), (.20, 1.7)], 7, '#7a6a55'); leaves(m, [(0, 2.9, 0, 1.25, .8), (.5, 3.2, -.6, .7, .8), (-.5, 2.5, .7, .75, .8), (.9, 2.5, .3, .85, .8), (-.85, 2.6, -.2, .9, .8), (.1, 3.5, .1, .8, .8)], 80 if far else 900, ['#5a6644', '#68734e', '#485437', '#78815a'], .34 if far else .16, '#465236'); return m
@thing('tables', reach=220, foot=.6)
def tables(far): m = V(91); [table(m, x, 0, 0, far, c, 2) for x, c in ((-1.7, '#3f7cc4'), (1.7, '#f4f0e6'))]; parasol(m, 0, .1, 0, far, r=1.7); return m
@thing('cat', reach=90, foot=0)
def cat(far):      # two on a wall (1.8 times life, or nobody sees them)
    m = V(92)
    for x, c, s in ((-.45, '#e8a050', 1), (.45, '#3a3434', -1)): m.ball(x, .30, 0, .22, c, 9, sy=1.25); m.ball(x + .05 * s, .68, -.05, .15, c, 9); [m.lathe(x + .05 * s + q, .77, -.05, [(.055, 0), (.004, .13)], 4, c) for q in (-.08, .08)]; m.rod((x - .12 * s, .10, .14), (x - .5 * s, .0, .16), .05, .035, 5, c); [m.ball(x + .05 * s + q, .70, -.185, .024, '#d8e070', 5, .3) for q in (-.055, .055)]
    return m


# ---------------------------------------------------------------------------------------------------------------- far villages
def village(seed, n, W):
    def f(far):
        m = V(seed); R = np.random.default_rng(seed)
        for i in range(n):
            x, z = R.uniform(-W, W), R.uniform(-W * .7, W * .7); w, d, h = R.uniform(5, 8.5), R.uniform(5, 8), R.choice((3.2, 3.4, 6.1)); cube(m, x, z, w, d, -9, h, bev=.02, foot=False)
            k = i % 5; k == 1 and vault(m, x, z, w * .9, d, h, 1.6, n=5); k == 3 and i == 3 and dome(m, x, h, z + d / 2, 2.0, True)
            [m.F(x + q - .4, x + q + .4, h - 2.2, h - 1.0, z - .05, LIT if R.random() < .5 else GLASS, .8 if R.random() < .5 else 0) for q in (-w * .25, w * .25)]
        return m
    return f
def slope(seed, W):      # a town's lower rows on the cliff, 40 m of it: always drawn, so that it is seen over the water
    def f(far):
        m = V(seed); R = np.random.default_rng(seed)
        for k in range(4):
            x = -W / 2
            while x < W / 2: w = R.uniform(4, 7.5); h = R.choice((3, 3.2, 5.6)); z = 13 - k * 8 + R.uniform(-1, 1); y = -k * 6.2; cube(m, x + w / 2, z, w - .3, 6, y - 9, y + h, OCHRE if R.random() < .07 else WHITE, .02, False); R.random() < .3 and vault(m, x + w / 2, z, w - .5, 6, y + h, 1.5, n=5); R.random() < .09 and dome(m, x + w / 2, y + h, z + 3, 1.9, True); g = R.random() < .5; m.F(x + w * .3, x + w * .3 + .9, y + h - 2.3, y + h - 1.0, z - .05, LIT if g else GLASS, .85 if g else 0); m.F(x + w * .62, x + w * .62 + .9, y + h - 2.3, y + h - .6, z - .05, BLUE); x += w + R.choice((0, .2, 2.5))
        return m
    return f
thing('slp1', 40, 26, reach=7000)(slope(121, 40)); thing('slp2', 40, 26, reach=7000)(slope(122, 40))
thing('vil1', reach=6000)(village(101, 10, 19)); thing('vil2', reach=6000)(village(102, 14, 26)); thing('vil3', reach=6000)(village(103, 6, 13))


# ---------------------------------------------------------------------------------------------------------------- pavements, 5 m long, their kerb at z 0
def walk(w, seed, L=2.5):
    def f(far):
        m = V(seed); m.box(0, -.9, w / 2, 2 * L + .06, 1.07, w, '#c9c1b3'); m.F(-L - .03, L + .03, -.5, .17, -.004, '#efeae0'); y = .172
        if far: up(m, [(-L - .03, y, .0), (L + .03, y, .0), (L + .03, y, w), (-L - .03, y, w)], '#c4b9a6'); return m
        up(m, [(-L - .03, y, .0), (L + .03, y, .0), (L + .03, y, w), (-L - .03, y, w)], '#e6e0d4'); z = .16; k = 0
        while z < w - .2:
            d = min(w - .06 - z, (.72, .95, .82)[k % 3]); x = -L
            while x < L - .05: l = min(L - x, m.R.uniform(.7, 1.35)); l = L - x if L - x - l < .4 else l; up(m, [(x + .04, y + .012, z + .04), (x + l - .04, y + .012, z + .04), (x + l - .04, y + .012, z + d - .02), (x + .04, y + .012, z + d - .02)], tint(['#c2b6a2', '#b8ad9c', '#cbc0ad', '#b3a999'][m.R.integers(4)], .95 + .1 * m.R.random())); x += l
            z += d; k += 1
        return m
    return f
thing('wk', 5, 3.8, 600)(walk(3.8, 111)); thing('wkn', 5, 1.95, 600)(walk(1.95, 112)); thing('wkh', 2.5, 3.8, 600)(walk(3.8, 113, 1.25)); thing('wknh', 2.5, 1.95, 600)(walk(1.95, 114, 1.25))
