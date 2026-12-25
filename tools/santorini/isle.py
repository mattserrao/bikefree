"""What the island has beside its white houses: the quay, lava, cave houses, vines, windmills, boats, donkeys, small finds. The same rules as houses.py."""
from .forms import *
from .houses import sun_bed
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f
RED, RED2, BLACK, BLACK2, PUMICE, THATCH = '#9c4632', '#7d382b', '#3b3331', '#4d4340', '#c7b295', '#a88a5e'


# ---------------------------------------------------------------------------------------------------------------- windmills
@thing('myl', 7, 7, 2600)
def myl(far):
    m = V(1); n = 12 if far else 30; m.lathe(0, -8, 0, [(3.9, 0), (3.6, 8), (3.05, 14.2)], n, WHITE); m.lathe(0, 6.15, 0, [(3.05, 0), (3.2, .12), (3.05, .22)], n, WHITE2); m.lathe(0, 6.3, 0, [(3.5, 0), (3.2, .5), (1.7, 2.1), (.12, 3.3)], n, THATCH); m.lathe(0, 6.2, 0, [(3.0, 0), (3.5, .1)], n, tint(THATCH, .6))
    if not far:
        for i in range(30): a = i / 30 * 6.2832; m.quad((math.cos(a) * 3.52, 6.3, math.sin(a) * 3.52), (math.cos(a + .1) * 3.52, 6.3, math.sin(a + .1) * 3.52), (math.cos(a + .1) * 1.6, 8.3, math.sin(a + .1) * 1.6), (math.cos(a) * 1.6, 8.3, math.sin(a) * 1.6), tint(THATCH, .82 + .3 * m.R.random()), both=True)
    m.turned(lambda: door(m, 0, 1.1, 2.3, far, col=BLUE), .9, -3.5, -14); [m.turned(lambda: pane(m, 0, 0, .9, .6, far, g=.8), x, z, dg, y) for x, z, dg, y in ((-1.2, -3.2, 20, 3.4), (3.3, 0, -90, 3.4), (-3.3, .4, 90, 3.0), (0, 3.3, 180, 3.2))]
    m.rod((0, 7.0, 0), (0, 7.0, -4.7), .16, .13, 6, WOOD); return m
@thing('myld', 7, 7, 2600)
def myld(far):      # the same against the light, in its own shade
    m = myl(far); m.C = [np.asarray(c, float) * (.30, .27, .33) if k[0] == 0 else c for c, k in zip(m.C, m.K)]; return m
@thing('mylsaild', reach=2600)
def mylsaild(far): m = mylsail(far); m.C = [np.asarray(c, float) * (.34, .28, .32) for c in m.C]; return m
def edge(w, seed, L=2.5):
    def f(far):      # a strip of pale flagstones at the foot of a wall, level with the road, 5 m of it
        m = V(seed); i = .08 if far else .30; up(m, [(-L - .03, 0, i), (L + .03, 0, i), (L + .03, 0, w), (-L - .03, 0, w)], '#d3c8b5' if far else '#e4dccd')
        if far: return m
        z = .30
        m.quad((L + .03, -.16, .06), (-L - .03, -.16, .06), (-L - .03, .012, .08), (L + .03, .012, .08), '#b9ab95'); up(m, [(-L - .03, .012, .08), (L + .03, .012, .08), (L + .03, .012, .30), (-L - .03, .012, .30)], '#ddd3c1')      # its inner edge: one plain line of kerb
        for r, d in enumerate(((w - .3) * .36, (w - .3) * .30, (w - .3) * .34)):
            x = -L
            while x < L - .05: l = min(L - x, m.R.uniform(.6, 1.25)); l = L - x if L - x - l < .4 else l; e = m.R.uniform(0, .07, 4); up(m, [(x + .03 + e[0], .012, z + .02), (x + l - .03 - e[1], .012, z + .02), (x + l - .03 - e[2], .012, z + d - .07), (x + .03 + e[3], .012, z + d - .07)], tint(['#cdbfa8', '#c2b39b', '#d6cab5', '#bbaa90'][int(m.R.integers(4))], m.R.uniform(.95, 1.05))); x += l
            z += d
        return m
    return f
thing('gut', 5, 2.2, 420)(edge(2.18, 141)); thing('guth', 2.5, 2.2, 420)(edge(2.18, 145, 1.25)); thing('gut2', 5, 2.2, 420)(edge(2.18, 142)); thing('gut3', 5, 2.2, 420)(edge(2.18, 143)); thing('gut4', 5, 2.2, 420)(edge(2.18, 144))
def town(seed):      # Oia from half the island away: 120 m of it in large forms, for the eye at three to five kilometres only
    def f(far):
        m = V(seed); R = np.random.default_rng(seed)
        for k in range(6):
            x = -60.; z = 40 - k * 15; y = -k * 12.5
            while x < 58:
                w = R.uniform(9, 17); h = R.choice((8, 10, 14, 19 if k < 2 else 11)); c = OCHRE if R.random() < .07 else '#e8b9a4' if R.random() < .06 else (WHITE, WHITE2, WHITE)[int(R.integers(3))]; cube(m, x + w / 2, z, w - .6, 14, y - 18, y + h, c, .05, False); q = R.random()
                if q < .22: vault(m, x + w / 2, z, w - 1, 14, y + h, 3.6, n=5)
                elif q < .34: dome(m, x + w / 2, y + h - 1, z + 6, 5.2, True, cross=False)
                for j in range(2):
                    if R.random() < .8: g = R.random() < .6; a = x + w * (.2 + .42 * j); m.F(a, a + 2.4, y + h - 6.4, y + h - 3.2, z - .1, LIT if g else BLUE, .9 if g else 0)
                x += w + R.choice((0, .5, 5))
        return m
    return f
thing('oia1', reach=9000)(town(151)); thing('oia2', reach=9000)(town(152))
@thing('oiam', reach=9000)
def oiam(far):      # a mill to be seen over the water from half the island away, its wheel standing still
    m = myl(True); m.turned(lambda: [m.rod((0, 0, 0), (math.cos(t) * 4.6, math.sin(t) * 4.6, 0), .12, .08, 4, WOOD) or m.poly([(math.cos(t) * 1.2, math.sin(t) * 1.2), (math.cos(t) * 4.4, math.sin(t) * 4.4), (math.cos(t + .38) * 3.6, math.sin(t + .38) * 3.6)], -.05, '#f4eee0') for t in np.arange(12) / 12 * 6.2832], 0, -4.6, 0, 7.0); return m
@thing('mylsail', reach=2600)
def mylsail(far):      # its wheel: twelve spars, a ring, triangles of cloth furled to a half; turns about z
    m = V(2); R_ = 4.6; m.ball(0, 0, 0, .32, WOOD, 6)
    for i in range(12):
        a = i / 12 * 6.2832; c, s = math.cos(a), math.sin(a); m.rod((0, 0, 0), (c * R_, s * R_, 0), .055, .035, 3 if far else 5, '#5a4432'); b = a + .42; m.quad((c * .9, s * .9, .02), (c * R_ * .97, s * R_ * .97, .02), (math.cos(b) * R_ * .80, math.sin(b) * R_ * .80, .10), (c * .9, s * .9, .02), '#d9d0bc', 0, both=True) if i % 2 == 0 else None
        d = a + 6.2832 / 12; m.rod((c * R_, s * R_, 0), (math.cos(d) * R_, math.sin(d) * R_, 0), .02, .02, 3, '#4a3a2c')
    m.rod((0, 0, 0), (0, 0, -1.5), .07, .04, 5, '#5a4432'); far or [m.rod((math.cos(i / 6 * 6.2832) * R_, math.sin(i / 6 * 6.2832) * R_, 0), (0, 0, -1.5), .012, .012, 3, '#4a3a2c') for i in range(6)]; return m


# ---------------------------------------------------------------------------------------------------------------- lava
BANDS = [(-400, RED2), (-170, BLACK2), (-150, PUMICE), (-141, RED), (-112, BLACK), (-92, RED2), (-80, PUMICE), (-74, RED), (-60, BLACK), (-38, RED2), (-30, PUMICE), (-24, RED), (-10, BLACK2), (-4, PUMICE), (0, RED), (9, BLACK), (15, RED2), (22, PUMICE), (25, RED), (40, BLACK2)]
def band(y, t=0.):
    y = y + t; c = BANDS[0][1]
    for h, k in BANDS: c = k if y >= h else c
    return c
def rock(m, P, levels, seed, jag=1.0, close=True, tone=1., dy=0., n=26, pal=None):
    """a stack of level beds: P(t, y) → (x, z) outline at height y; each bed stands out or back a little; flat faces, broken edges"""
    R = np.random.default_rng(seed); T = np.linspace(0, 2 * math.pi, n + 1)[:-1]; ring = []
    for k, y in enumerate(levels):
        o = 1 + .05 * jag * R.uniform(-1, 1); ring.append([(lambda q: (q[0] * o * (1 + .045 * jag * R.uniform(-1, 1)), y + .35 * jag * R.uniform(-1, 1), q[1] * o * (1 + .045 * jag * R.uniform(-1, 1))))(P(t, y)) for t in T])
    for k in range(len(levels) - 1):
        for i in range(n):
            j = (i + 1) % n; a, b, c, d = ring[k][j], ring[k][i], ring[k + 1][i], ring[k + 1][j]; col = band((a[1] + c[1]) / 2 + dy, 1.6 * math.sin(i * .5)); col = '#%02x%02x%02x' % tuple(int(v) for v in (np.array(rgb(col)) * .62 + np.array(rgb('#8a4a38')) * .38)) if n > 30 else col; a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); mid = (a + b + c + d) / 4; hub = np.mean(ring[k] + ring[k + 1], 0); q4 = (a, b, c, d) if np.dot(np.cross(b - a, d - a), (mid - hub) * (1, 0, 1)) > 0 else (b, a, d, c); m.quad(*q4, tint(col, tone * R.uniform(.84, 1.12)))
    if close:
        c = np.mean(ring[-1], 0) + (0, .6 * jag, 0)
        for i in range(n): p, q = np.array(ring[-1][i]), np.array(ring[-1][(i + 1) % n]); up_ = np.cross(p - c, q - c)[1] > 0; m.add([c, p, q] if up_ else [c, q, p], [(0, 1, 0)] * 3, rgb(tint(band(levels[-1] + dy), 1.05)), [0, 1, 2])
@thing('skaros', 90, 90, 6000)
def skaros(far):      # the rock castle off Imerovigli, y 0 at the road's height; its foot in the sea far below
    m = V(3); f = lambda t, a, b: (a * math.cos(t) * (1 + .12 * math.sin(3 * t + 1) + .07 * math.sin(5 * t)), b * math.sin(t) * (1 + .10 * math.cos(2 * t + .5) + .06 * math.sin(7 * t)))
    rock(m, lambda t, y: f(t, 30 + (12 - y) * .33 + (6 if y < -40 else 0), 24 + (12 - y) * .30), [-300, -215, *np.arange(-180, -100, 9), *np.arange(-100, -40, 5.5), *np.arange(-42, -3, 3.4)], 5, .55, n=20 if far else 46); rock(m, lambda t, y: (f(t, 21 + (9 - y) * .22, 15 + (9 - y) * .2)[0] - 2, f(t, 21 + (9 - y) * .22, 15 + (9 - y) * .2)[1] + 1), list(np.arange(-8, 10.5, 2.3)), 6, .5, n=18 if far else 40); rock(m, lambda t, y: (f(t, 12 + (22 - y) * .16, 9 + (22 - y) * .16)[0] - 4, f(t, 12 + (22 - y) * .16, 9 + (22 - y) * .16)[1] + 1.5), list(np.arange(8, 25, 2.4)), 7, .5, n=16 if far else 34)
    # what is left of the castle's walls, and a white chapel on its shoulder
    [m.box(x, y, z, w, h, d, tint('#a08a72', .9 + .2 * m.R.random()), yaw) for x, y, z, w, h, d, yaw in ((-9, 24, -3, 6, 3.4, 1.2, .2), (-2, 24, 5, 1.2, 2.6, 5, .1), (3, 24, -2, 3, 4.6, 3, .3), (-12, 23, 4, 1.4, 2.2, 6, -.2))]
    m.turned(lambda: (cube(m, 0, 0, 5, 7, -3, 3, foot=False), vault(m, 0, .1, 4.9, 6.8, 2.95, 1.6, BLUE), bells(m, 0, 4.4, .1, far, 1, 1.5, .9), door(m, 0, 1.1, 2.2, far)), 17, -6, 200, 9.4); return m
def stone(name, seed, w, h, black=True):
    @thing(name, reach=500)
    def f(far):
        m = V(seed); from scipy.spatial import ConvexHull
        c = rgb(BLACK2 if black else RED); R = np.random.default_rng(seed + 100); far_ = 1.
        for cx, cz, k in ((0, 0, 1.), (w * .42, w * .10, .55), (-w * .38, w * .16, .42)):      # a big block and two smaller ones against it
            P = R.normal(size=(15, 3)); P /= np.linalg.norm(P, axis=1)[:, None]; P = P * (w * .34 * k, h * .72 * k, w * .30 * k) * R.uniform(.86, 1.1, (15, 1)) + (cx, h * .22 * k, cz); H = ConvexHull(P)
            for t, e in zip(H.simplices, H.equations): a, b, d = P[t]; a, b, d = (a, b, d) if np.dot(np.cross(b - a, d - a), e[:3]) > 0 else (a, d, b); m.add([a, b, d], [e[:3]] * 3, c * R.uniform(.78, 1.16), [0, 1, 2])
        return m
for a in (('lv1', 11, 4.4, 2.2), ('lv2', 12, 7, 3.4), ('lv3', 13, 3.2, 1.3), ('lr1', 14, 5, 2.4, False), ('lr2', 15, 8, 4, False)): stone(*a)


# ---------------------------------------------------------------------------------------------------------------- cave houses: the front stands 1.6 m before the rock, the rest lies in it
def cave(W, seed, holes, blue=BLUE, col=WHITE, lamp=True, yard=True, bell=False):
    def f(far):
        m = V(seed); H = 4.2; n = 6 if far else 14; T = np.linspace(0, math.pi, n + 1); r = W / 2
        # the front: a wall with a round head, its back 5 m into the rock
        cube(m, 0, 0, W, 5, -3, H - .9, col, .12, top=False); m.poly([(-r * math.cos(t), H - 1.0 + 1.7 * math.sin(t)) for t in T], 0, col); vault(m, 0, 0, W, 5, H - 1.0, 1.7, col, n, front=False)
        far or m.band([(-(r - .28) * math.cos(t), H - 1.0 + 1.42 * math.sin(t)) for t in T], [(-(r + .04) * math.cos(t), H - 1.0 + 1.76 * math.sin(t)) for t in T], -.14, blue if seed % 2 else WHITE2)
        for x, k in holes: door(m, x, 1.15, 2.4, far, col=blue, light=.85) if k == 'd' else pane(m, x, 1.0, 2.35, .95, far, g=.85, shut=None if far else blue) if k == 'w' else pane(m, x, 3.05, 4.05, .85, far, g=.85)
        cube(m, W * .30, 2.0, .9, .9, H, H + 1.9, col, .08, foot=False); lamp and not far and lantern(m, holes[0][0] + .95, 2.15, 0, far, 1.2)
        if yard: m.box(0, -.6, -1.0, W + .6, .74, 2.0, '#d8cfc0'); (far or pot(m, -r + .5, -.8, far, 1.0), far or pot(m, r - .5, -.9, far, .8, plant=BOUG)); boug(m, [(-r + .3, 2.9, -.1, .8, .8), (-r + .9, 3.6, 0, .7, .7), (-r - .1, 2.0, -.1, .55, 1.1)], far, 230) if seed % 3 == 0 else None
        if bell: bells(m, 0, H + .6, .1, far, 1, 1.6, 1.0)
        return m
    return f
for n, W, a in (('cv1', 6.4, dict(seed=21, holes=[(0, 'd'), (-1.9, 'w'), (1.9, 'w'), (0, 'l')])), ('cv2', 5.4, dict(seed=22, holes=[(-1.0, 'd'), (1.2, 'w'), (0, 'l')], blue=TURQ, col='#f2dfc0')), ('cv3', 8.2, dict(seed=23, holes=[(1.6, 'd'), (-2.4, 'w'), (-.4, 'w'), (0, 'l')], blue='#7a4a36', col='#f0d2c0')), ('cv4', 6.0, dict(seed=24, holes=[(.8, 'd'), (-1.4, 'w'), (0, 'l')], blue=BLUE2)), ('cvk', 6.0, dict(seed=25, holes=[(0, 'd'), (0, 'l')], bell=True))): thing(n, W, 5, 900)(cave(W, **a))


# ---------------------------------------------------------------------------------------------------------------- vines, walls of dry stone, a winery, a threshing floor
@thing('amp', 9, 6.6, 300)
def amp(far):      # vines woven into baskets on the ground, as the wind makes them here
    m = V(31)
    for i in range(4):
        for j in range(3):
            x, z = -3.4 + i * 2.25 + .35 * (j % 2), 1.0 + j * 2.2
            if not far: m.ring(x, .16, z, .52, .11, 9, '#6a5038', (0, 1, 0), 4, .5)
            leaves(m, [(x + .52 * math.cos(q), .34, z + .52 * math.sin(q), .30, .7) for q in np.arange(0, 6.28, 1.26)], 6 if far else 15, ['#3f5024', '#4c5f2b', '#36451f', '#5f642f'], .34 if far else .19, '#55702e', inner=not far)
    return m
@thing('pez', 5, .7, 420)
def pez(far):      # 5 m of dry black stones
    m = V(32); m.box(0, -1.2, .3, 5.0, 2.0, .5, BLACK2)
    if not far:
        for y, h in ((0, .30), (.3, .28), (.58, .26)):
            x = -2.55
            while x < 2.5: w = m.R.uniform(.28, .6); m.box(x + w / 2, y, .3 + m.R.uniform(-.05, .05), w - .03, h - .02, .66, tint(['#454140', '#514b49', '#383434', '#5a4a45'][m.R.integers(4)], .9 + .3 * m.R.random()), m.R.uniform(-.06, .06)); x += w
    return m
@thing('oin', 24, 14, 1500)
def oin(far):      # a cave winery: three barrel vaults, a yard with barrels under a vine
    m = V(33)
    for x, w in ((-8, 7.4), (0, 8.0), (8, 7.4)): cube(m, x, 5, w, 9, DEEP, 3.0, WHITE, .1, top=False); vault(m, x, 5, w, 9, 2.95, 2.3); door(m, x, 1.7, 3.0, far, z=5, col='#7a4a36', light=.8); [pane(m, x + s * w * .32, 1.2, 2.4, .8, far, z=5, g=.8) for s in (-1, 1)]; pane(m, x, 3.7, 4.7, .8, far, z=5, g=.8)
    m.box(0, DEEP, 2.5, 25, .04 - DEEP, 5, '#d8cfc0'); pergola(m, -11, -3, .8, 4.4, 0, far, 2.7); [m.lathe(x, .55, z, [(.42, -.5), (.54, 0), (.42, .5)], 7 if far else 12, '#7a5232', axis=(1, 0, 0)) for x, z in ((3.4, 1.2), (4.7, 1.2), (6.0, 1.2), (4.0, 2.4), (5.3, 2.4))]; far or [table(m, x, 2.6, 0, far, '#f4f0e6') for x in (-9, -5)]
    far or [m.ball(x, 2.5, .8, .10, '#ffd08a', 6, .95) for x in np.linspace(-11, -3, 8)]; [pot(m, x, .5, far, 1.4) for x in (-1.8, 1.8, 10.5)]; return m
@thing('alon', 13, 13, 500)
def alon(far):      # a round threshing floor of white stones
    m = V(34); n = 16 if far else 34; m.lathe(0, -.8, 6.5, [(6.2, 0), (6.2, .86), (5.6, .90), (.01, .92)], n, '#d9cfbe'); [m.box(6.1 * math.cos(a), 0, 6.5 + 6.1 * math.sin(a), .55, .62 + .1 * (i % 3), .9, tint('#efe9dd', .9 + .1 * (i % 2)), -a) for i, a in enumerate(np.linspace(0, 6.28, 27)[:-1])]; m.lathe(0, 0, 6.5, [(.13, 0), (.10, 1.6)], 6, WOOD); return m


# ---------------------------------------------------------------------------------------------------------------- the ferry quay
@thing('tick', 16, 8, 900)
def tick(far):      # ticket hall and café in one white block
    m = V(41); block(m, 0, 1.5, 16, 6.5, -1.5, 4.0, far=far); [pane(m, x, .05 if i % 2 else .9, 2.9, 1.6, far, z=1.5, g=.7, shut=None, frame=WHITE) for i, x in enumerate(np.linspace(-6.6, 6.6, 6))]; m.box(0, 3.05, .6, 16.4, .14, 2.2, BLUE); [m.box(x, 0, -.3, .16, 3.05, .16, WHITE) for x in np.linspace(-7.8, 7.8, 5)]; m.box(0, 4.55, 1.45, 7, .8, .12, BLUE); block(m, 5, 3, 5, 5, 4, 6.8, far=far, foot=False); pane(m, 5, 4.9, 6.1, .9, far, z=3, g=.7); [m.turned(lambda: pane(m, 0, 1, 2.3, 1, far, g=.6), s * 8, 4.6, -90 * s) for s in (-1, 1)]; return m
@thing('stern', 30, 60, 3000)
def stern(far):      # a white ferry, her stern to the quay at z 0, bow at +z; y 0 is the water
    m = V(42); W = 21; L = 104; white, blue = '#f6f5f0', '#2a5fae'
    H = [(-W / 2, 0), (-W / 2, L * .72), (-W * .36, L * .86), (-W * .12, L * .97), (0, L), (W * .12, L * .97), (W * .36, L * .86), (W / 2, L * .72), (W / 2, 0)]
    for (x0, z0), (x1, z1) in zip(H, H[1:]):
        for y0, y1, c in ((-2, 1.0, '#8a3a34'), (1.0, 4.6, blue), (4.6, 9.4, white)): m.quad((x0, y0, z0), (x0, y0, z0 + .0) if False else (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), c, both=True)
    up(m, [(x, 9.4, z) for x, z in H], '#cfd6d2')
    for k, (z0, z1, w, y, h) in enumerate(((3, 84, 20, 9.4, 3.0), (6, 80, 19, 12.4, 3.0), (10, 74, 17, 15.4, 3.0), (52, 72, 15, 18.4, 3.0))):
        cube(m, 0, z0, w, z1 - z0, y, y + h, white, .1, foot=False); far or [m.turned(lambda: [m.F(q - .55, q + .55, y + 1.0, y + 2.1, -.03, '#3a4a58' if (int(q * 7) + k) % 3 else LIT, 0 if (int(q * 7) + k) % 3 else .7) for q in np.arange(-(z1 - z0) / 2 + 2, (z1 - z0) / 2 - 1.5, 2.4)], s * w / 2, (z0 + z1) / 2, -90 * s) for s in (-1, 1)]; far and [m.turned(lambda: m.F(-(z1 - z0) / 2 + 2, (z1 - z0) / 2 - 2, y + 1.1, y + 2.0, -.03, '#4a5a68'), s * w / 2, (z0 + z1) / 2, -90 * s) for s in (-1, 1)]
        for zz in (z0 - 2.4,) if k < 3 else (): rail(m, -w / 2, w / 2, y, zz, True, white, 1.1); up(m, [(-w / 2, y + .02, zz), (w / 2, y + .02, zz), (w / 2, y + .02, z0), (-w / 2, y + .02, z0)], '#7f9a8a')
    cube(m, 0, 30, 6.5, 9, 18.4, 25, blue, .5, foot=False); m.box(0, 25, 34.5, 6.0, .9, 8, '#22282e'); m.box(0, 22.2, 34.5, 6.62, 1.2, 9.1, white); m.box(0, 21.4, 58, .3, 8, .3, white); m.box(0, 26, 58, 5, .3, .3, white); [m.F(q - .7, q + .7, 19.5, 20.7, 52 - .05, '#3a4a58') for q in np.linspace(-6, 6, 7)]
    for s in (-1, 1): m.turned(lambda: [m.poly([(q + .42 * math.cos(t), 6.6 + .42 * math.sin(t)) for t in np.linspace(0, 6.28, 7 if far else 11)[:-1]], -.05, LIT if int(q) % 3 == 0 else '#2f3b48', .7 if int(q) % 3 == 0 else 0) for q in np.arange(-34, 34, 3.4)] + [m.F(-37, 37, 5.0, 5.35, -.04, '#7fb0de')], s * W / 2, L * .36, -90 * s)
    # the stern: two car doors, one down on the quay, lit hold
    m.F(-W / 2, W / 2, .0, 9.4, -.02, white); m.F(-7.6, -.8, .9, 7.4, -.06, '#1f262c', 0); m.F(.8, 7.6, .9, 7.4, -.06, '#1f262c'); [m.F(q - .5, q + .5, 5.8, 6.4, -.1, LIT, .9) for q in (-5.8, -2.6, 2.6, 5.8)]; m.quad((-.9, 1.2, -.1), (-7.5, 1.2, -.1), (-7.5, 1.9, -7.5), (-.9, 1.9, -7.5), '#6f767a', both=True); m.F(1.2, 7.2, 1.2, 7.4, -.35, '#dfe3df'); [m.box(q, 1.3, -.42, .18, 5.9, .1, '#9aa2a4') for q in (2.4, 4.2, 6.0)]; m.F(-W / 2, W / 2, 7.9, 8.9, -.07, blue)
    [m.box(s * (W / 2 + .2), 13.2, z, 1.6, 1.5, 5, '#f07a24') for s in (-1, 1) for z in (18, 28, 40, 50)]; return m
@thing('kaik', 3.4, 8, 700)
def kaik(far):      # a fisherman's boat, blue and white; y 0 is the water
    m = V(43); n = 7 if far else 12; T = np.linspace(-1, 1, n); w = [1.45 * (1 - abs(t) ** 2.6) + .02 for t in T]; s = [.75 + .55 * t * t for t in T]
    for (t0, w0, s0), (t1, w1, s1) in zip(zip(T, w, s), list(zip(T, w, s))[1:]):
        z0, z1 = t0 * 4, t1 * 4
        for q in (-1, 1):
            for (a, ya, b, yb, c) in ((.35, -.6, .82, .15, '#8a3a34'), (.82, .15, 1.0, None, '#f4f0e6')): y0, y1 = (yb if yb is not None else s0), (yb if yb is not None else s1); m.quad((q * w0 * a, ya, z0), (q * w1 * a, ya, z1), (q * w1 * b, y1, z1), (q * w0 * b, y0, z0), c, both=True)
            m.quad((q * w0, s0 - .14, z0 * 1.004), (q * w1, s1 - .14, z1 * 1.004), (q * (w1 + .05), s1 + .05, z1 * 1.004), (q * (w0 + .05), s0 + .05, z0 * 1.004), BLUE, both=True)
        m.quad((w0 * .9, .42, z0), (-w0 * .9, .42, z0), (-w1 * .9, .42, z1), (w1 * .9, .42, z1), '#c9a878', both=True)
    cube(m, 0, .6, 1.5, 1.9, .4, 2.0, WHITE, .08, foot=False); m.F(-.5, .5, 1.25, 1.75, .56, GLASS); m.box(0, 2.0, 1.55, 1.7, .1, 2.1, BLUE); m.rod((0, .4, -1.6), (0, 3.6, -1.6), .05, .03, 4, WOOD); far or [m.ball(-.4 + .3 * i, .6, -2.4 + .2 * (i % 2), .22, ['#e8c040', '#d8622f'][i % 2], 6) for i in range(4)]; return m
@thing('nets', reach=220, foot=.7)
def nets(far): m = V(44); leaves(m, [(0, .25, 0, .8, .45), (.9, .2, .2, .6, .45), (-.7, .2, .3, .6, .4)], 20 if far else 190, ['#d8a83a', '#e0b850', '#c8862f', '#e8d8b0'], .2, '#b8862f'); [m.ball(-1 + .5 * i, .45, .5 * math.sin(i * 2.2), .12, '#f4f0e6', 6) for i in range(5)]; return m
@thing('octo', reach=200, foot=.3)
def octo(far):      # octopus drying on a line (1.6 times life)
    m = V(45); [m.box(x, 0, 0, .12, 2.9, .12, '#f0ebe0') for x in (-2.6, 2.6)]; m.rod((-2.6, 2.75, 0), (2.6, 2.75, 0), .02, .02, 3, '#d8d0c0')
    for i, x in enumerate(np.linspace(-1.9, 1.9, 5)):
        m.ball(x, 2.52, 0, .20, '#a8506a', 8, sy=1.3)
        for k in range(8 if not far else 4): a = k / (8 if not far else 4) * 6.28; e = (x + .32 * math.cos(a), 1.35 + .16 * math.sin(3 * k + i), .22 * math.sin(a)); m.rod((x + .10 * math.cos(a), 2.4, .08 * math.sin(a)), e, .055, .02, 4, ['#a8506a', '#b8607a', '#8f3f58'][k % 3])
    return m
@thing('kai', 22, 30, 900)
def kai(far):      # the quay's apron, 22 m of it, over the water
    m = V(47); m.box(0, -6, 15, 22, 6.03, 30, '#b9ad99'); m.box(0, -.3, 29.8, 22, .55, .6, '#efe9dc'); return m
@thing('boll', reach=200, foot=.6)
def boll(far): m = V(46); m.lathe(0, 0, 0, [(.30, 0), (.24, .1), (.20, .45), (.34, .55), (.30, .72), (.05, .76)], 7 if far else 12, '#2f3438'); return m


# ---------------------------------------------------------------------------------------------------------------- the lane in Oia, the rim, small finds
@thing('arch', 11.6, 1.6, 900)
def arch(far):      # over the lane from wall to wall, bells on top, bougainvillea at one foot; its middle at x 0
    m = V(51); arch_wall(m, 0, 0, 11.6, 7.4, 1.5, [(0, 0, 8.4, 2.3)], y0=0, far=far); m.box(0, 7.4, .75, 11.9, .22, 1.8, WHITE); bells(m, 0, 7.6, .5, far, 3, k=.95); boug(m, [(-4.9, 3.2, -.2, .9, 1.0), (-4.6, 4.5, -.2, .9, .9), (-3.7, 5.5, -.15, .85, .8), (-2.6, 6.2, -.15, .7, .7), (-5.2, 1.9, -.2, .7, 1.1)], far, 620); far or [lantern(m, s * 4.6, 2.9, 0, far, 1.4) for s in (1,)]; return m
@thing('arch2', 11.6, 3, 900)
def arch2(far):      # a house's room built across the lane
    m = V(52); arch_wall(m, 0, 0, 11.6, 5.0, 4.0, [(0, 0, 8.2, .75)], y0=0, far=far, capd=False); block(m, 0, 0, 11.6, 4.0, 4.98, 7.9, far=far, foot=False); [pane(m, x, 5.7, 7.0, .85, far, g=.85, shut=BLUE2) for x in (-3.2, 0, 3.2)]; m.turned(lambda: [pane(m, x, 5.7, 7.0, .85, far, g=.85, shut=BLUE2) for x in (-3.2, 0, 3.2)], 0, 4.0, 180); m.quad((-5.8, 4.98, 0), (5.8, 4.98, 0), (5.8, 4.98, 4), (-5.8, 4.98, 4), WHITE2); chimney(m, 3.5, 2, 7.9, far); return m
@thing('wed', reach=260, foot=.4)
def wed(far):      # bride and groom, half as large again as life
    m = V(53); k = 1.45; n = 8 if far else 16
    m.lathe(-.42 * k, 0, 0, [(.62 * k, 0), (.50 * k, .25 * k), (.26 * k, .85 * k), (.17 * k, 1.02 * k), (.21 * k, 1.28 * k), (.10 * k, 1.42 * k)], n, '#fbf8f2'); m.ball(-.42 * k, 1.60 * k, 0, .125 * k, '#e0b090', 10, sy=1.15); m.ball(-.42 * k, 1.66 * k, .04 * k, .14 * k, '#5a3a26', 9); m.quad((-.60 * k, 1.72 * k, .1 * k), (-.24 * k, 1.72 * k, .1 * k), (-.10 * k, .3 * k, .75 * k), (-.95 * k, .3 * k, .75 * k), '#fdfbf6', both=True)
    m.lathe(.28 * k, 0, 0, [(.15 * k, 0), (.16 * k, .85 * k), (.21 * k, 1.05 * k), (.23 * k, 1.36 * k), (.09 * k, 1.46 * k)], n, '#26303c'); m.ball(.28 * k, 1.66 * k, 0, .125 * k, '#d8a480', 10, sy=1.15); m.ball(.28 * k, 1.72 * k, .03 * k, .13 * k, '#2a201a', 9); m.F(.22 * k, .34 * k, 1.12 * k, 1.42 * k, -.215 * k, '#f4f0e6'); m.rod((-.24 * k, 1.28 * k, -.05), (.10 * k, 1.05 * k, -.22 * k), .05 * k, .04 * k, 6, '#e0b090'); m.rod((.10 * k, 1.32 * k, 0), (.0, 1.05 * k, -.22 * k), .06 * k, .05 * k, 6, '#26303c'); leaves(m, [(-.02, 1.12 * k, -.30 * k, .15 * k)], 10 if far else 60, ['#f4f0e6', '#e88aa0', '#d43a86', '#6f8f48'], .07, '#5c7a3c'); return m
def donkey(m, x, z, far, c='#8f7f70', saddle=RED, k=1.25):
    d = tint(c, .7); m.lathe(x, 1.02 * k, z + .62 * k, [(.05, 0), (.25 * k, .08 * k), (.30 * k, .45 * k), (.28 * k, .95 * k), (.20 * k, 1.22 * k), (.03, 1.28 * k)], 7 if far else 12, c, axis=(0, 0, -1)); [(m.rod((x + a * k, 1.0 * k, z + b * k), (x + a * 1.05 * k, .48 * k, z + (b + (.07 if b > 0 else -.02)) * k), .125 * k, .062 * k, 6, c), m.rod((x + a * 1.05 * k, .50 * k, z + (b + (.07 if b > 0 else -.02)) * k), (x + a * 1.05 * k, .10 * k, z + b * k), .062 * k, .048 * k, 6, d), m.lathe(x + a * 1.05 * k, 0, z + b * k, [(.075 * k, 0), (.055 * k, .11 * k)], 6, '#2c2624')) for a in (-.15, .15) for b in (.45, -.42)]
    m.rod((x, 1.18 * k, z - .55 * k), (x, 1.62 * k, z - .92 * k), .16 * k, .12 * k, 7, c); m.rod((x, 1.66 * k, z - .82 * k), (x, 1.42 * k, z - 1.30 * k), .13 * k, .075 * k, 7, c); m.ball(x, 1.40 * k, z - 1.30 * k, .085 * k, '#d8cfc4', 6); [m.lathe(x + s * .065 * k, 1.70 * k, z - .82 * k, [(.028 * k, 0), (.058 * k, .12 * k), (.045 * k, .24 * k), (.008, .31 * k)], 6, d, axis=(s * .32, 1, .12)) for s in (-1, 1)]; m.rod((x, 1.28 * k, z - .52 * k), (x, 1.74 * k, z - .86 * k), .05 * k, .035 * k, 4, tint(c, .5)); m.rod((x, 1.05 * k, z + .64 * k), (x + .04, .5 * k, z + .74 * k), .03 * k, .04 * k, 4, d)
    m.lathe(x, 1.05 * k, z + .30 * k, [(.33 * k, 0), (.34 * k, .55 * k)], 7 if far else 12, saddle, axis=(0, 0, -1)); far or [m.ball(x + s * .34 * k, .92 * k, z + .06 * k + .16 * j * k, .035 * k, ['#f0c23c', BLUE2][j % 2], 5) for s in (-1, 1) for j in range(-2, 3)]
@thing('train', 3, 14, 420, .35)
def train(far):      # four donkeys one behind the other, a man before them; they look along −z
    m = V(54); [donkey(m, .12 * math.sin(i * 2.1), -2.2 + i * 3.2, far, ['#8f7f70', '#6a5a50', '#a89a8a', '#7a6a60'][i], [RED, BLUE, '#d8a83a', RED][i]) for i in range(4)]; k = 1.2; z = -5.0; m.lathe(-.1, 0, z, [(.16 * k, 0), (.17 * k, .8 * k), (.24 * k, 1.05 * k), (.22 * k, 1.38 * k), (.08 * k, 1.46 * k)], 8, '#e8e2d4'); m.lathe(-.1, 0, z, [(.18 * k, 0), (.19 * k, .86 * k)], 8, '#3a4450'); m.ball(-.1, 1.62 * k, z, .12 * k, '#c8946e', 8, sy=1.15); m.lathe(-.1, 1.70 * k, z, [(.27 * k, 0), (.14 * k, .03), (.12 * k, .12 * k), (.02, .15 * k)], 10, '#e0cfa0'); m.rod((.1, 1.2 * k, z), (.14, 1.35 * k, z + 1.3), .015, .015, 3, '#5a4432'); return m
@thing('scope', reach=160, foot=.6)
def scope(far): m = V(55); m.lathe(0, 0, 0, [(.22, 0), (.10, .1), (.07, 1.15)], 7, BLUE); m.lathe(0, 1.32, .35, [(.10, 0), (.16, .85), (.16, .9)], 8, '#d8d4c8', axis=(0, .12, -1)); return m
@thing('bnch', reach=200, foot=.7)
def bnch(far): m = V(56); m.box(0, 0, .3, 2.6, .46, .6, WHITE); m.box(0, .46, .3, 2.66, .07, .66, '#b7a88e'); m.box(0, .5, .62, 2.6, .5, .14, WHITE); return m
@thing('tuna', reach=300, foot=.6)
def tuna(far):      # prickly pear
    m = V(57)
    def pad(p, a, tilt, r, k):
        p = np.array(p, float); u = np.array((math.cos(a) * math.sin(tilt), math.cos(tilt), math.sin(a) * math.sin(tilt))); w = np.array((-math.sin(a), 0, math.cos(a))); n = np.cross(u, w); N = 6 if far else 9; c = p + u * r; o = [c + u * r * 1.05 * math.cos(t) + w * r * .74 * math.sin(t) for t in np.linspace(0, 6.283, N + 1)[:-1]]; col = tint(['#6f8a4a', '#7f9a56', '#5f7a40'][m.R.integers(3)], .95 + .1 * m.R.random())
        for s in (-1, 1): q = c + n * r * .13 * s; [m.add(([q, o[i], o[(i + 1) % N]] if s < 0 else [q, o[(i + 1) % N], o[i]]), [n * s, n * s * .4 + (o[i] - c) / r, n * s * .4 + (o[(i + 1) % N] - c) / r], rgb(col), [0, 1, 2]) for i in range(N)]; m.I[-3 * N:] = m.I[-3 * N:] if True else m.I
        if k: [pad(c + u * r * .8 + w * r * .35 * s, a + m.R.uniform(-.7, .7), tilt + s * m.R.uniform(.2, .6), r * .86, k - 1) for s in (-1, 1)[: 2 if m.R.random() < .8 else 1]]
        elif not far: [m.ball(*(c + u * r * 1.02 + w * r * .3 * s), .07, '#c8402f', 5) for s in (-1, 1)]
    [pad((x, -.1, z), a, .15, .36, 3) for x, z, a in ((0, 0, .3), (.7, .2, 1.9), (-.6, .15, 3.6))]; return m
@thing('ketch', 6, 18, 2600)
def ketch(far):      # a wooden two-master under cream sails; y 0 is the water, she sails along −z
    m = V(58); L = 11; n = 9 if far else 15; T = np.linspace(-1, 1, n); w = [2.5 * (1 - abs(t) ** 2.4) + .03 for t in T]; s = [1.5 + .9 * max(0, -t) ** 2 + .35 * max(0, t) ** 2 for t in T]
    for i in range(n - 1):
        for q in (-1, 1): z0, z1 = T[i] * L, T[i + 1] * L; m.quad((q * w[i] * .5, -.8, z0), (q * w[i + 1] * .5, -.8, z1), (q * w[i + 1], s[i + 1], z1), (q * w[i], s[i], z0), '#5a3626', both=True); m.quad((q * w[i] * 1.01, s[i] - .3, z0), (q * w[i + 1] * 1.01, s[i + 1] - .3, z1), (q * w[i + 1] * 1.02, s[i + 1], z1), (q * w[i] * 1.02, s[i], z0), '#f0e8d4', both=True)
        m.quad((w[i], s[i] - .3, T[i] * L), (-w[i], s[i] - .3, T[i] * L), (-w[i + 1], s[i + 1] - .3, T[i + 1] * L), (w[i + 1], s[i + 1] - .3, T[i + 1] * L), '#b08a5e', both=True)
    m.rod((0, 1.8, -L), (0, 3.4, -L - 4.6), .14, .07, 5, WOOD); S = '#f6e6c4'
    for z, h, b in ((-3.2, 17, 7.4), (4.6, 14, 5.6)): m.rod((0, 1, z), (0, h, z), .17, .09, 6, WOOD); m.rod((0, 2.7, z), (.9, 2.9, z + b), .10, .08, 5, WOOD); m.quad((.05, 3.0, z + .2), (.9, 3.1, z + b - .3), (.9, h * .74, z + b * .62), (.05, h * .66, z + .2), S, .10, both=True); m.quad((.05, h * .66, z + .2), (.9, h * .74, z + b * .62), (.1, h * .97, z + .3), (.05, h * .97, z + .2), S, .10, both=True)
    for a, b, c in (((0, 3.2, -L - 4.3), (0, 14.5, -3.5), (1.2, 3.0, -4.2)), ((0, 2.4, -L - 1.5), (0, 11, -3.4), (1.3, 2.7, -3.9))): m.add([a, b, c], [(1, 0, 0)] * 3, rgb(S), [0, 1, 2], .10); m.add([a, b, c], [(-1, 0, 0)] * 3, rgb(S), [0, 2, 1], .10)
    cube(m, 0, 1.4, 1.9, 4.2, 1.2, 2.5, '#e8dcc0', .08, foot=False); return m
