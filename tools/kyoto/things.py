"""What stands in the streets, on the rivers, in the gardens and the bamboo."""
from .forms import *
import tokyo.oldtown_kit as ot
R3 = lambda s: np.random.default_rng(s)
# ---- from Tokyo's old town: four stalls, the timber bamboo and its floor, the lamps at its foot
for k, (a, b, w) in enumerate((('#c8342a', '#f4eee0', 'grill'), ('#2f5f9a', '#f4eee0', 'mask'), ('#e09a2a', '#f4eee0', 'fruit'), ('#2f7a5f', '#f4eee0', 'cups'))): thing(f'st_stall{k}', 0, 0, 230, .6, [8, '#ffc27a', .9, 1.7])(ot.stall(k, a, b, w))
for k in range(5): thing(f'ba_take{k}', 0, 0, 270)(ot.EXTRA[f'ot_take{k}'])
for n in ('moss', 'thicket', 'spot'): thing(f'ba_{n}', 0, 0, dict(moss=150, thicket=360, spot=170)[n], 0, ot.GLOW.get(f'ot_{n}'))(ot.EXTRA[f'ot_{n}'])


# ---- lamps and lanterns
@thing('la_andon', 0, 0, 260, .3, [11, '#ffcf90', .85, .8])
def andon(far):      # a low paper lamp in a dark frame
    m = V(400); m.box(0, 0, 0, .44, .1, .44, DARK); m.box(0, .1, 0, .34, .74, .34, '#ffdc9c', glow=.95); m.box(0, .84, 0, .46, .07, .46, DARK)
    if not far: [m.box(a * .19, .1, b * .19, .045, .76, .045, DARK) for a in (-1, 1) for b in (-1, 1)]; [m.box(0, y, 0, .37, .03, .37, DARK) for y in (.33, .58)]
    return m
@thing('la_post', 0, 0, 420, .4, [14, '#ffcb8c', .95, 3.0])
def lapost(far):      # the lanes' lamp: a leaning-roofed box of light on a dark post, a red lantern under its arm
    m = V(401); m.box(0, 0, 0, .3, .3, .3, STONE); m.box(0, .3, 0, .13, 2.55, .13, WOOD); m.box(0, 2.7, 0, .44, .58, .44, '#ffdc9c', glow=.95); m.box(0, 3.28, 0, .7, .08, .6, DARK); m.box(0, 2.42, -.28, .06, .06, .6, WOOD); lantern(m, 0, 2.08, -.5, .19, RED, far, 1.5)
    if not far: [m.box(a * .22, 2.68, b * .22, .045, .62, .045, WOOD) for a in (-1, 1) for b in (-1, 1)]; m.box(0, 2.97, 0, .47, .03, .47, WOOD)
    return m
def stringed(k, W=5.4, H=6.2, n=8, r=.24):      # from eave to eave: lanterns on a line
    def f(far):
        m = V(410 + k); w = lambda t: H - 2.6 * t * (1 - t); N = 10 if not far else 4; [m.rod((-W + 2 * W * i / N, w(i / N), 0), (-W + 2 * W * (i + 1) / N, w((i + 1) / N), 0), .012, .012, 3, '#2a2624') for i in range(N)]
        for i in range(n): t = (i + .5) / n; lantern(m, -W + 2 * W * t, w(t) - .34, 0, r * (1.15 if i % 3 == k % 3 else .92), (LAMP, RED, '#ffd2dc', '#fff0d0')[(i * (k + 1) + k) % 4 if k else 0 if i % 2 else 1], far, (1.25, 1.5, 1.0)[(i + k) % 3])
        return m
    return f
for k in range(3): thing(f'la_string{k}', 0, 0, 360, 0, [11, '#ffb988', .5, 5.2])(stringed(k))
@thing('la_ropes', 0, 0, 420, 0, [16, '#ffbe84', .8, 4])
def laropes(far):      # over the wide market street: three lines of lanterns close together
    m = V(414)
    for z, h in ((-1.2, 6.6), (0, 7.0), (1.2, 6.6)): q = stringed(int(z + 2) % 3, 6.6, h, 11, .26)(far); i0 = len(m.V); m.V += [np.array(v) + (0, 0, z) for v in q.V]; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [i0 + i for i in q.I]
    return m
@thing('la_stone', 0, 0, 300, .5, [9, '#ffc98a', .6, 1.6])
def lastone(far):      # a stone lantern with a light in it
    m = V(415); n = 8 if not far else 6; m.lathe(0, 0, 0, [(.42, 0), (.40, .18), (.17, .26), (.15, 1.0), (.36, 1.12), (.38, 1.24)], n, '#9c958a', .04); m.box(0, 1.24, 0, .4, .4, .4, '#ffcf8c', glow=.8); [m.box(a * .2, 1.24, b * .2, .1, .42, .1, '#9c958a') for a in (-1, 1) for b in (-1, 1)]; m.lathe(0, 1.64, 0, [(.62, 0), (.55, .08), (.2, .34), (.12, .4), (.13, .52), (.01, .66)], n, '#8f887e', .04); return m
@thing('la_rack', 0, 0, 460, .5, [14, '#ffc890', 1.0, 2.6])
def larack(far):      # a wall of paper lanterns in a red frame
    return ot.EXTRA['ot_lanterns'](far)
@thing('br_lamp', 0, 0, 420, 0, [12, '#ffd09a', .8, 2.0])
def brlamp(far):      # the timber bridge's lamp: a squat post with a paper light
    m = V(416); m.box(0, 0, 0, .26, 1.35, .26, '#5a4030'); m.box(0, 1.35, 0, .42, .5, .42, '#ffdc9c', glow=.95); m.box(0, 1.85, 0, .6, .08, .6, DARK); (not far) and [m.box(a * .2, 1.35, b * .2, .04, .5, .04, DARK) for a in (-1, 1) for b in (-1, 1)]; return m


# ---- the street
@thing('st_nodate', 0, 0, 240, .7)
def nodate(far):      # tea in the open: a bench under red cloth, a great red umbrella
    m = V(420); m.box(0, .32, 0, 2.3, .1, .95, '#b32a22', glow=.14); m.quad((1.15, .1, -.48), (-1.15, .1, -.48), (-1.15, .42, -.48), (1.15, .42, -.48), '#b32a22', .14); [m.box(a, 0, b, .08, .34, .08, WOOD2) for a in (-1, 1) for b in (-.35, .35)]; m.rod((1.35, 0, .4), (1.35, 2.75, .4), .045, .035, 6, '#3a2a20'); umbrella(m, 1.35, 2.75, .4, 1.45, '#d0342a', .32, ribs=20, far=far)
    if not far: m.box(-.5, .42, 0, .5, .04, .34, DARK); [m.lathe(-.6 + .2 * i, .46, 0, [(.05, 0), (.06, .09)], 6, '#7f9a6a', .1) for i in range(2)]
    return m
@thing('st_kasa', 0, 0, 380, .4, [12, '#ffb88a', .95, 1.2])
def kasa(far):      # the umbrella maker's yard at night: open umbrellas with lights in them
    m = V(421); R = R3(421); C = ['#d8402f', '#f0e2c4', '#7a4aa0', '#e8a83a', '#2f7a8a', '#e87a9a', '#f4ead2', '#c23a2a', '#4a8a5a']
    for i, (x, z, r) in enumerate(((-2.6, 0, .85), (-1.0, .25, .95), (.75, -.05, .9), (2.4, .2, .85), (-1.9, 1.5, 1.0), (0, 1.7, 1.05), (1.8, 1.6, .95))): umbrella(m, x, r * .95 + (.0 if z < 1 else .55), z, r, C[(i * 2 + 1) % 9], .22, lean=(R.uniform(-.3, .3), .75 if z > 1 else .55, -1), ribs=16, far=far)
    return m
def sky(k):      # paper umbrellas hung across a street, a light in each
    def f(far):
        m = V(490 + k); R = R3(490 + k); C = ['#d8402f', '#f0e2c4', '#7a4aa0', '#e8a83a', '#2f7a8a', '#e87a9a', '#4a8a5a']; Y = lambda x: 6.35 + .028 * x * x
        for i, x in enumerate((-3.9, -1.95, 0, 1.95, 3.9)): umbrella(m, x, Y(x) + R.uniform(-.12, .12), R.uniform(-.35, .35), .98, C[(i * 3 + k * 2) % 7], .72, lean=(R.uniform(-.16, .16), 1, R.uniform(-.16, .16)), ribs=10, far=far)
        X = np.linspace(-6.4, 6.4, 9); [m.rod((a, Y(a) + .1, 0), (b, Y(b) + .1, 0), .014, .014, 3, '#2a221c') for a, b in zip(X, X[1:])]; return m
    return f
for k in range(3): thing(f'um_sky{k}', 0, 0, 700, 0, [15, '#ffc9a0', .7, 6])(sky(k))
@thing('st_ricksha', 0, 0, 220, .8)
def ricksha(far):
    m = V(422); BL, RD = '#1f1c1e', '#a8261e'
    for s in (-1, 1): m.ring(s * .52, .62, .1, .6, .035, 18 if not far else 9, '#2a2624', axis=(1, 0, 0), sides=4); [m.rod((s * .52, .62, .1), (s * .52, .62 + .58 * math.sin(a), .1 + .58 * math.cos(a)), .012, .012, 3, '#c9a662') for a in np.linspace(0, 6.28, 9 if not far else 5)[:-1]]; m.rod((s * .36, .62, .2), (s * .34, .95, -1.7), .03, .025, 5, BL)
    m.rod((-.34, .95, -1.7), (.34, .95, -1.7), .025, .025, 5, BL); m.box(0, .62, .25, .86, .42, .8, BL, gloss=.4); m.box(0, 1.04, .2, .78, .12, .6, RD, glow=.08); m.box(0, 1.1, .55, .8, .62, .14, RD, glow=.08)
    for i in range(5): a, b = i / 5 * 1.7, (i + 1) / 5 * 1.7; f = lambda t: (1.25 + .85 * math.sin(t), .62 - .95 * (1 - math.cos(t)) * .9); (y0, z0), (y1, z1) = f(a), f(b); m.quad((.46, y0, z0), (-.46, y0, z0), (-.46, y1, z1), (.46, y1, z1), BL, .02, .3, both=True)
    return m
@thing('st_cat', 0, 0, 110, .3)
def cat(far):      # a cat on a wall's cap, looking down at the road
    m = V(423); c, d = '#e8e2d6', '#c8762e'; m.lathe(0, 0, .05, [(.17, 0), (.19, .12), (.13, .34), (.09, .42)], 8, c, .06); m.ball(0, .5, -.02, .12, c, 8, .06); [m.add([(s * .10, .57, -.02), (s * .02, .60, -.02), (s * .08, .70, 0)], [(0, 0, -1)] * 3, rgb(d), [0, 1, 2, 0, 2, 1], .06) for s in (-1, 1)]; m.ball(.05, .28, .12, .12, d, 6, .05); m.rod((.1, .05, .2), (.34, .02, .12), .035, .03, 5, d); m.rod((.34, .02, .12), (.40, -.2, .05), .03, .02, 5, c); [m.ball(s * .045, .52, -.135, .018, '#2a3a1a', 4, .5) for s in (-1, 1)]; return m
@thing('st_barrels', 0, 0, 260, .6)
def casks(far):      # a wall of straw-wrapped sake casks in a rack
    m = V(424); R = R3(424)
    for j in range(3):
        m.box(0, .02 + j * .72, .1, 4.2, .06, .62, WOOD2, glow=.08)
        for i in range(6): x = -1.8 + i * .72; m.lathe(x, .08 + j * .72, .1, [(.27, 0), (.31, .3), (.28, .62)], 8 if not far else 5, '#ead9ae', .24); (not far) and crest(m, x, .40 + j * .72, -.225, .17, i + j, ['#b3302a', '#27406b', '#2f5a48'][(i + 2 * j) % 3], .3)
    m.box(0, 2.24, .1, 4.5, .1, .8, WOOD, glow=.08); [m.box(s * 2.14, 0, .1, .1, 2.3, .6, WOOD, glow=.07) for s in (-1, 1)]; return m
@thing('st_pots', 0, 0, 170, .5)
def pots(far):      # azaleas and a small maple before a wall
    m = V(425); R = R3(425)
    for i, x in enumerate((-1.0, -.35, .35, 1.05)): h = (.3, .42, .34, .5)[i]; m.lathe(x, 0, 0, [(.17, 0), (.24, h * .8), (.22, h)], 8 if not far else 5, ['#6a7f8c', '#8a5a40', '#5d7a86', '#7a6a58'][i], .05); [m.ball(x + R.uniform(-.12, .12), h + .16 + .12 * k, R.uniform(-.1, .1), .21 - .02 * k, ['#557a3c', '#d8568a', '#4f6d38', '#c23b5a'][i] if k else '#4f6d38', 6 if not far else 4, .07) for k in range(3 if not far else 2)]
    return m
@thing('gi_willow', 0, 0, 420, .5)
def willow(far):      # a willow in its first green, its strands hanging to the water
    m = V(426); R = R3(426); m.rod((0, -.5, 0), (.25, 2.6, 0), .26, .19, 8 if not far else 5, '#4f4334'); L = []
    for i in range(7): a = i * .9; e = np.array((.25 + 1.5 * math.cos(a), 4.6 + .5 * math.sin(i * 2.1), 1.5 * math.sin(a))); m.rod((.25, 2.5, 0), e, .12, .05, 5 if not far else 3, '#4f4334'); L.append(e)
    for i in range(230 if not far else 60):
        e = L[i % 7] + np.array((R.uniform(-1.0, 1.0), R.uniform(-.2, .9), R.uniform(-1.0, 1.0))); a = math.atan2(e[2], e[0] - .25) + R.uniform(-.5, .5); o = np.array((math.cos(a), 0, math.sin(a))); H = R.uniform(2.0, 4.6); H = min(H, e[1] - .5); w = np.array((-o[2], 0, o[0])) * (.052 if not far else .2); c = tint(['#7f9446', '#6d853c', '#93a758'][R.integers(3)], R.uniform(.75, 1.1)); k = 4 if not far else 2; P = [e + o * (.55 * math.sin(t * 1.6)) + np.array((0, .15 * (1 - (2 * t - .3) ** 2) - H * t ** 1.25, 0)) for t in np.linspace(0, 1, k + 1)]
        for p, q in zip(P, P[1:]): m.quad(p - w, p + w, q + w, q - w, c, .06, both=True)
    return m


# ---- the Kamo: decks over the water, turtles to step on, a heron
@thing('ka_yuka', 0, 0, 700, 0, [13, '#ffc284', .8, 2.4])
def yuka(far):      # a dining deck on posts: its front (−z) is the road's side, the river behind
    m = V(430); W, D = 9.4, 6.0; m.box(0, -.12, D / 2, W, .16, D, '#a8845a', glow=.16)
    for x in np.linspace(-W / 2 + .2, W / 2 - .2, 4): [m.box(x, -5.4, z, .24, 5.3, .24, '#5a4030', glow=.05) for z in (.3, D / 2, D - .3)]
    for y in (.42, .86): m.box(0, y, D - .06, W, .08, .08, '#8a4a30', glow=.16); [m.box(s * (W / 2 - .04), y, D / 2, .08, .08, D, '#8a4a30', glow=.16) for s in (-1, 1)]
    for i in range(10 if not far else 4): m.box(-W / 2 + W * i / (9 if not far else 3), 0, D - .06, .07, .9, .07, '#8a4a30', glow=.14)
    for z in (.2, D - .2): [lantern(m, x, 2.75 - .25 * (1 - (2 * x / W) ** 2), z, .2, RED if (i % 2) else LAMP, far) for i, x in enumerate(np.linspace(-W / 2 + .5, W / 2 - .5, 7))]; m.rod((-W / 2, 3.0, z), (W / 2, 3.0, z), .015, .015, 3, '#2a2624')
    [m.rod((s * W / 2, 0, z), (s * W / 2, 3.1, z), .05, .04, 5, '#6a4a31') for s in (-1, 1) for z in (.2, D - .2)]
    for x in (-3, 0, 3):
        m.box(x, .1, D / 2, 1.5, .3, .9, '#6a3a26', glow=.2); m.ball(x, .56, D / 2, .13, '#ffdc9c', 7, .95)
        for k, (a, b) in enumerate(((-.55, -.95), (.5, -.95), (-.5, .95), (.55, .95))):      # guests on their cushions
            if (k + int(x)) % 5 == 0: continue
            c = ['#3a5a8a', '#b8465a', '#e2d6bc', '#4a7a6a', '#c98a3a', '#6a4a8a'][(k * 2 + int(x) + 3) % 6]; m.box(x + a, .04, D / 2 + b, .55, .08, .55, '#8a2a3a', glow=.15); m.lathe(x + a, .1, D / 2 + b, [(.29, 0), (.27, .2), (.2, .5), (.09, .62)], 7 if not far else 5, c, .2); m.ball(x + a, .86, D / 2 + b, .13, '#e0b48e', 7 if not far else 5, .2); m.ball(x + a, .93, D / 2 + b + (.03 if b > 0 else -.03), .135, '#241c18', 6 if not far else 4, .02)
    return m
@thing('ka_turtle', 0, 0, 420)
def turtle(far):      # one of the great stone turtles across the shallows
    m = V(431); c = '#8d887c'; m.lathe(0, -.8, 0, [(1.0, 0), (1.05, .9), (.86, 1.16), (.45, 1.34), (.01, 1.4)], 9 if not far else 6, c, .06); m.rod((0, .2, -.8), (0, .52, -1.45), .24, .2, 7, c); m.ball(0, .58, -1.5, .25, c, 7, .06); [m.rod((s * .75, .1, z), (s * 1.15, .02, z * 1.5), .22, .14, 5, c) for s in (-1, 1) for z in (-.6, .6)]; return m
@thing('ka_heron', 0, 0, 260)
def heron(far):
    m = V(432); g, w = '#a9b4bc', '#e8ecec'; [m.rod((s * .07, 0, 0), (s * .05, .75, .02), .014, .014, 4, '#8a7a4a') for s in (-1, 1)]; m.lathe(0, .72, .3, [(.02, 0), (.13, .18), (.17, .45), (.08, .7)], 8, g, .1, axis=(0, .35, -1)); m.rod((0, 1.0, -.3), (0, 1.32, -.22), .06, .045, 6, w); m.rod((0, 1.32, -.22), (0, 1.6, -.36), .045, .04, 6, w); m.ball(0, 1.63, -.4, .065, w, 6, .15); m.rod((0, 1.63, -.45), (0, 1.60, -.72), .022, .004, 4, '#d8a83a'); m.rod((0, 1.68, -.36), (0, 1.62, -.12), .014, .004, 3, '#22262c'); return m


@thing('ca_bridge', 0, 0, 420, 0)
def cabridge(far):      # a little bridge over a canal, 11 m from bank to bank (along z), two slabs of stone and a low red rail
    m = V(433); n = 8 if not far else 3; Z = np.linspace(0, 11.2, n + 1); y = lambda z: .10 + .62 * math.sin(math.pi * z / 11.2)
    for a, b in zip(Z, Z[1:]):
        m.quad((1.1, y(a), a), (-1.1, y(a), a), (-1.1, y(b), b), (1.1, y(b), b), '#a39c8e', .08); m.quad((-1.1, y(a) - .3, a), (1.1, y(a) - .3, a), (1.1, y(b) - .3, b), (-1.1, y(b) - .3, b), '#6f695e', .04)
        for s in (-1, 1): m.quad((s * 1.12, y(a) - .3, a), (s * 1.12, y(b) - .3, b), (s * 1.12, y(b) + .02, b), (s * 1.12, y(a) + .02, a), '#8f887a', .06, both=True); m.rod((s * 1.0, y(a) + .78, a), (s * 1.0, y(b) + .78, b), .05, .05, 5, '#b8402c'); m.rod((s * 1.0, y(a) + .4, a), (s * 1.0, y(b) + .4, b), .03, .03, 4, '#b8402c'); m.box(s * 1.0, y(a), a, .1, .84, .1, '#b8402c', glow=.1)
    return m


# ---- the weavers' street: lengths of dyed silk hung over the road from house to house, lit from below
def silk(k):
    def f(far):
        m = V(440 + k); W = 5.6; H = 7.6; DYES = [['#2f4f9a', '#7a3f9a', '#c23a6a', '#e8a83a', '#2f8a7a', '#f0e6d2'], ['#c8322a', '#f0b040', '#f0e6d2', '#d8587a', '#7a2f5a', '#3a6ab0'], ['#2f7a8a', '#8ac0b0', '#f0e6d2', '#5a4aa0', '#2a3f7a', '#e87a9a'], ['#e8a0b0', '#f0e6d2', '#b04a8a', '#6a3a8a', '#d84a3a', '#f0c060']][k]; m.rod((-W, H, 0), (W, H, 0), .035, .035, 5, '#8a6a42'); n = 7
        for i in range(n):
            x0, w = -W + .55 + i * (2 * W - 1.1) / n, (2 * W - 1.1) / n - .14; L = (2.1, 2.7, 1.8, 2.5, 2.9, 2.0, 2.4)[(i + k) % 7]; c0, c1 = rgb(DYES[(i + k) % 6]), rgb(DYES[(i + k) % 6]) * .55 + rgb('#fff2dc') * .45; s = 6 if not far else 2; sw = lambda t: .16 * math.sin(t * 3 + i) * t
            for j in range(s):
                t0, t1 = j / s, (j + 1) / s
                for a, b in (((x0, x0 + w)),) if far else ((x0, x0 + w * .5), (x0 + w * .5, x0 + w)):
                    q = lambda x, t: (x, H - L * t, sw(t) + (.05 if not far and abs(x - x0 - w * .5) < .01 else 0)); V_ = [q(b, t1), q(a, t1), q(a, t0), q(b, t0)]; cc = np.array([c0 * (1 - t) + c1 * t for t in (t1, t1, t0, t0)]); g = .30 + .34 * t1
                    m.add(V_, [(0, -.2, -1)] * 4, cc, [0, 1, 2, 0, 2, 3], g); m.add(V_, [(0, -.2, 1)] * 4, cc, [0, 2, 1, 0, 3, 2], g)
            if not far: m.rod((x0, H - L, sw(1)), (x0 + w, H - L, sw(1)), .022, .022, 4, '#c9a662'); (i + k) % 2 == 0 and crest(m, x0 + w / 2, H - L * .5, sw(.5) - .08, w * .3, i + k, '#fff4de', .5)
        return m
    return f
for k in range(4): thing(f'we_silk{k}', 0, 0, 460, 0, [10, '#ffc9a0', .35, 5])(silk(k))
@thing('we_wheel', 0, 0, 200, .6)
def wheel(far):      # a spinning wheel and skeins hung to dry
    m = V(445); m.ring(-.7, .85, 0, .62, .035, 18 if not far else 9, '#8a6a42', sides=4); [m.rod((-.7, .85, 0), (-.7 + .6 * math.cos(a), .85 + .6 * math.sin(a), 0), .014, .014, 3, '#8a6a42') for a in np.linspace(0, 6.28, 9)[:-1]]; [m.box(-.7, 0, z, .08, .9, .08, WOOD2) for z in (-.18, .18)]; m.box(-.2, .2, 0, 1.9, .1, .4, WOOD2, glow=.06); m.rod((.2, 1.75, 0), (2.6, 1.75, 0), .03, .03, 4, '#8a6a42'); [m.box(x, 0, 0, .08, 1.8, .08, WOOD2) for x in (.2, 2.6)]
    for i, c in enumerate(('#c23a6a', '#e8a83a', '#2f8a7a', '#5a4aa0', '#f0e6d2', '#c8322a')): m.lathe(.5 + i * .38, .75, 0, [(.10, 0), (.14, .3), (.13, .8), (.05, 1.0)], 6, c, .28)
    return m


# ---- gardens
def rockset(k):
    def f(far):
        m = V(450 + k); R = R3(450 + k); m.lathe(0, -.1, 0, [(2.3, 0), (2.1, .16), (1.2, .22), (.01, .24)], 14 if not far else 7, '#4f6a34', .08)
        for i in range(4):
            a, r = R.uniform(0, 6.28), R.uniform(0, 1.0); x, z, s, h = r * math.cos(a), r * math.sin(a), R.uniform(.35, .8), R.uniform(.5, 1.6) * (1.3 if i == 0 else .7); n = 7; T = R.uniform(-.25, .25, 2)
            m.lathe(x, -.05, z, [(s, 0), (s * R.uniform(.9, 1.05), h * .35), (s * R.uniform(.6, .85), h * .75), (s * .3, h), (.01, h * 1.02)], n, ['#8a8478', '#7a7468', '#969082'][i % 3], .07, axis=(T[0], 1, T[1]))
        return m
    return f
for k in range(3): thing(f'ga_rocks{k}', 0, 0, 260)(rockset(k))
@thing('ga_gravel', 0, 0, 260, 0)
def gravel(far):      # raked white gravel, 12 by 8
    m = V(455); W, D = 12.0, 8.0; m.quad((W / 2, .03, 0), (-W / 2, .03, 0), (-W / 2, .03, D), (W / 2, .03, D), '#dcd6c6', .16)
    n = 26 if not far else 0
    for i in range(n): z = D * (i + .5) / n; m.quad((W / 2, .035, z - .06), (-W / 2, .035, z - .06), (-W / 2, .09, z), (W / 2, .09, z), '#efeadc', .2); m.quad((W / 2, .09, z), (-W / 2, .09, z), (-W / 2, .035, z + .06), (W / 2, .035, z + .06), '#b8b2a2', .10)
    return m
@thing('fa_rice', 0, 0, 280, 0)
def rice(far):      # young rice set out in rows, 9 by 6 m of a flooded field
    m = V(463); R = R3(463)
    if far: [m.quad((x + .36, -.05, z), (x - .36, -.05, z), (x - .4, .3, z), (x + .4, .3, z), '#7fa04a', .06, both=True) for x in np.arange(-4, 4.1, 1.6) for z in np.arange(-2.7, 2.8, 1.35)]; return m
    for i in range(12):
        for k in range(9):
            x, z, a, h = -4.4 + i * .8 + R.uniform(-.06, .06), -2.9 + k * .7 + R.uniform(-.05, .05), R.uniform(0, 3.1), R.uniform(.42, .62); col = tint('#7fa04a', R.uniform(.85, 1.15))
            for j in range(3): c, s = math.cos(a + j * 2.1), math.sin(a + j * 2.1); m.quad((x - s * .035, -.05, z + c * .035), (x + s * .035, -.05, z - c * .035), (x + c * .2 + s * .012, h, z + s * .2 - c * .012), (x + c * .2 - s * .012, h, z + s * .2 + c * .012), col, .06, both=True)      # (a tuft of three fine blades)
    return m
@thing('fa_rape', 0, 0, 420, 0)
def rape(far):      # rape in flower, 10 by 7 m of it
    m = V(464); R = R3(464); n = 520 if not far else 60; k = .5 if not far else 1.7
    if far: m.quad((5, .45, -3.5), (-5, .45, -3.5), (-5, .5, 3.5), (5, .5, 3.5), '#a8a02c', .05)
    else: m.quad((5, .3, -3.5), (-5, .3, -3.5), (-5, .32, 3.5), (5, .32, 3.5), '#4f6a2c', .04)
    for i in range(n):
        x, z, a, h = R.uniform(-4.9, 4.9), R.uniform(-3.4, 3.4), R.uniform(0, 3.1), R.uniform(.7, 1.05); c, s = math.cos(a) * .24 * k, math.sin(a) * .24 * k
        if not far: m.quad((x - c * .4, 0, z - s * .4), (x + c * .4, 0, z + s * .4), (x + c * .6, h - .2, z + s * .6), (x - c * .6, h - .2, z - s * .6), '#5f7a34', .05, both=True)
        m.quad((x - c, h - (.17 if not far else .26), z - s), (x + c, h - (.17 if not far else .26), z + s), (x + c * .8, h, z + s * .8), (x - c * .8, h, z - s * .8), tint(['#e8c92c', '#f0d640', '#d8b820'][i % 3], R.uniform(.9, 1.08)), .12, both=True)
    return m
@thing('st_stair', 0, 0, 420)
def ststair(far):      # three steps of a stone stair, sunk in the slope
    m = V(481); [m.box(0, -1.6 + .19 * k, -.4 + .42 * k, 3.1, 1.6, .5, tint(STONE, .62 + .05 * k), glow=.04) for k in range(3)]; return m
@thing('te_house', 0, 0, 1500, 0, [22, '#ffcb86', 1.1, 2.6])
def tehouse(far):      # the tea house on its knoll: paper walls lit from inside on four sides, a gallery round it, a deep thatch, lanterns under the eaves
    m = V(480); n = 8 if not far else 3; T1, T2 = '#7c6844', '#92794e'
    m.box(0, -2.2, 0, 11.4, 2.7, 9.4, STONE, glow=.12); m.box(0, .5, 0, 10.4, .3, 8.4, '#7a5838', glow=.2)
    for a in (0, 1, 2, 3):
        W, D = (7.6, 5.6) if a % 2 == 0 else (5.6, 7.6); an = a * math.pi / 2; ca, sa = round(math.cos(an)), round(math.sin(an)); Q = lambda x, y, z: (x * ca + z * sa, y, -x * sa + z * ca); z = -D / 2
        m.quad(Q(W / 2, .8, z), Q(-W / 2, .8, z), Q(-W / 2, 3.1, z), Q(W / 2, 3.1, z), '#ffdc9c', .95)
        for x in np.linspace(-W / 2, W / 2, n + 1): w = .1 if abs(x) > W / 2 - .1 else .045; m.quad(Q(x + w, .8, z - .04), Q(x - w, .8, z - .04), Q(x - w, 3.1, z - .04), Q(x + w, 3.1, z - .04), WOOD, .1)
        for y in ((1.5, 2.3) if not far else ()): m.quad(Q(W / 2, y, z - .05), Q(-W / 2, y, z - .05), Q(-W / 2, y + .06, z - .05), Q(W / 2, y + .06, z - .05), WOOD, .1)
        o = z - 1.35; m.quad(Q(W / 2 + 1.35, 1.25, o), Q(-W / 2 - 1.35, 1.25, o), Q(-W / 2 - 1.35, 1.38, o), Q(W / 2 + 1.35, 1.38, o), VERM, .35, both=True); far or [m.box(*(lambda v: (v[0], .8, v[2]))(Q(x, 0, o)), .09, .58, .09, VERM, glow=.3) for x in np.linspace(-W / 2 - 1.3, W / 2 + 1.3, 7)]
        [m.box(*(lambda v: (v[0], .8, v[2]))(Q(x, 0, o + .1)), .2, 2.6, .2, WOOD2, glow=.2) for x in (-W / 2 - 1.2, W / 2 + 1.2)]; [lantern(m, *(lambda v: (v[0], 2.75, v[2]))(Q(x, 0, o - .2)), .24, RED if i % 2 else LAMP, far, 1.4) for i, x in enumerate(np.linspace(-W / 2, W / 2, 5 if a % 2 == 0 else 4))]
        k = 5 if not far else 1; A, B = W / 2 + 2.3, D / 2 + 2.3; r = 1.6 if a % 2 == 0 else 0
        for j in range(k): t0, t1 = j / k, (j + 1) / k; h = lambda t: 3.0 + 3.9 * t ** .85; w = lambda t: A + (r - A) * t; e = lambda t: -B * (1 - t); m.quad(Q(w(t0), h(t0), e(t0)), Q(-w(t0), h(t0), e(t0)), Q(-w(t1), h(t1), e(t1)), Q(w(t1), h(t1), e(t1)), T1 if j % 2 else T2, .1, both=True)
        m.quad(Q(A, 2.72, -B), Q(-A, 2.72, -B), Q(-A, 3.02, -B), Q(A, 3.02, -B), '#5a4a30', .16, both=True)
    m.box(0, 6.75, 0, 3.7, .5, .7, '#5a4a30', glow=.08); far or [m.box(x, 6.6, 0, .22, .9, 1.1, WOOD2, glow=.08) for x in (-1.3, 0, 1.3)]; return m
@thing('st_court', 0, 0, 260, 0)
def court(far):      # a court of big flags, 12 by 8, round its middle
    m = V(462); R = R3(462); W, D = 12.0, 8.0; nx, nz = (8, 6) if not far else (1, 1)
    for i in range(nx):
        for k in range(nz):
            x0, x1, z0, z1 = -W / 2 + W * i / nx, -W / 2 + W * (i + 1) / nx, -D / 2 + D * k / nz, -D / 2 + D * (k + 1) / nz; j = .0 if far else .03; m.quad((x1 - j, .04, z0 + j), (x0 + j, .04, z0 + j), (x0 + j, .04, z1 - j), (x1 - j, .04, z1 - j), tint('#8f8778', R.uniform(.92, 1.08)), .06)
    m.quad((W / 2, .02, -D / 2), (-W / 2, .02, -D / 2), (-W / 2, .02, D / 2), (W / 2, .02, D / 2), '#6b6456', .05)
    for x, z, w, d in ((0, D / 2, W, 0), (0, -D / 2, W, 0), (W / 2, 0, 0, D), (-W / 2, 0, 0, D)): m.box(x, -.6, z, w + .06, .66, d + .06, '#7d7667', glow=.05)
    return m
@thing('ga_hall', 0, 0, 700, 0, [20, '#ffc27c', .9, 2.4])
def gahall(far):      # the abbot's hall: screens thrown open on gold-leafed rooms, a broad wooden porch
    from .sights import hips
    m = V(456); W, D = 26.0, 9.0; m.box(0, -1, D / 2, W + 3, 1.6, D + 4.4, '#8a6848', glow=.12); c = '#4f3524'
    for i in range(10): x = -W / 2 + W * i / 9; m.box(x, .6, 0, .24, 3.3, .24, c, glow=.1); m.box(x, .6, -2.0, .2, 2.9, .2, c, glow=.1)
    m.quad((W / 2, .62, 3.4), (-W / 2, .62, 3.4), (-W / 2, 3.7, 3.4), (W / 2, 3.7, 3.4), '#e0b45a', .62); m.quad((W / 2, .62, 0), (-W / 2, .62, 0), (-W / 2, .62, 3.4), (W / 2, .62, 3.4), '#c9b06a', .4); m.quad((-W / 2, 3.7, 0), (W / 2, 3.7, 0), (W / 2, 3.7, 3.4), (-W / 2, 3.7, 3.4), '#a87a4a', .4)
    if not far:      # painted pines and cloud on the gold
        R = R3(456)
        for i in range(8): x = -W / 2 + 1.6 + i * 3.2; m.rod((x - .8, .7, 3.3), (x + .5, 2.4, 3.3), .09, .05, 4, '#5a3a24'); [m.box(x + R.uniform(-1.2, 1.3), 1.7 + .5 * R.random() * k, 3.3, R.uniform(.7, 1.3), .2, .05, '#3f6a3a', glow=.4) for k in range(4)]
        for i in range(9): x = -W / 2 + W * i / 9; i % 3 == 1 and slats(m, x + .15, x + W / 9 - .15, .7, 3.4, .05, far, .4, c, .85, '#ffe0a8', 3)
    m.box(0, 3.6, 0, W, .5, .3, '#e8dcc4', glow=.3); i0 = len(m.V); hips(m, W, D, 4.2, 3.0, 4.4, far, '#454d56', .6, W * .78)
    for j in range(i0, len(m.V)): m.V[j] = np.array(m.V[j]) + (0, 0, D / 2)
    return m
@thing('ga_fence', 0, 0, 230, 0)
def gafence(far):      # crossed bamboo at a garden path's edge, 4 m
    m = V(457); n = 13 if not far else 5; c = '#b09a58'
    for i in range(n): x = -2 + 4 * i / (n - 1); [m.rod((x - s * .45, 0, 0), (x + s * .45, .82, 0), .022, .02, 4 if not far else 3, c) for s in (-1, 1)]
    m.rod((-2.02, .80, 0), (2.02, .80, 0), .035, .035, 5, tint(c, 1.1)); return m
@thing('ba_fence', 0, 0, 240, 0)
def bafence(far):      # the grove's fence of bound twigs, 4 m
    m = V(458); R = R3(458); m.quad((2, 0, -.05), (-2, 0, -.05), (-2, 1.35, -.05), (2, 1.35, -.05), '#7a6240', .08, both=True); m.box(0, 1.3, 0, 4.02, .12, .2, '#8d7448', glow=.08)
    if not far: [m.box(-2 + 4 * (i + .5) / 40, 0, -.08, .05, 1.32, .05, tint('#8d7448', R.uniform(.65, 1.15)), glow=.08) for i in range(40)]; [m.rod((-2, y, -.13), (2, y, -.13), .025, .025, 4, '#b09a58') for y in (.35, .85, 1.22)]
    return m
@thing('te_row', 0, 0, 420, 0)
def terow(far):      # a clipped row of tea, 9 m, new leaves on top, its two ends rounded off
    m = V(459); R = R3(459); W = 9.4; P = [(.62 * math.cos(a), .24 + .62 * math.sin(a)) if 0 < a < math.pi else (.55 * (1 if a <= 0 else -1), -.3) for a in [math.pi + .01, *np.linspace(math.pi - .02, .02, 11), -.01]] if not far else [(-.6, -.2), (-.42, .8), (.42, .8), (.6, -.2)]
    X = [(-4.7, .55), (-4.55, .82), (-4.2, .97)] + [(x, 1) for x in np.linspace(-3.4, 3.4, 9)] + [(4.2, .97), (4.55, .82), (4.7, .55)] if not far else [(-4.7, .7), (-4.2, 1), (4.2, 1), (4.7, .7)]
    col = lambda y: ['#2f4a22', '#3f5c28', '#577232', '#6d8838'][0 if y < .2 else 1 if y < .6 else 2 if y < .8 else 3]
    for (x0, a), (x1, b) in zip(X, X[1:]):
        for (z0, y0), (z1, y1) in zip(P, P[1:]): m.quad((x1, y0 * b, z0 * b), (x0, y0 * a, z0 * a), (x0, y1 * a, z1 * a), (x1, y1 * b, z1 * b), tint(col((y0 + y1) / 2), R.uniform(.98, 1.02)), .05)
    for x, k, s in ((X[0][0], X[0][1], -1), (X[-1][0], X[-1][1], 1)):
        for (z0, y0), (z1, y1) in zip(P[1:-1], P[2:]): m.add([(x, -.2, 0), (x, y0 * k, z0 * k), (x, y1 * k, z1 * k)], [(s, .2, 0)] * 3, rgb('#3a5526'), [0, 1, 2, 0, 2, 1], .05)
        m.quad((x, -.3, P[1][0] * k), (x, -.3, -P[1][0] * k), (x, P[1][1] * k, -P[1][0] * k), (x, P[1][1] * k, P[1][0] * k), '#34501f', .05, both=True)
    return m
@thing('fa_rack', 0, 0, 420, 0)
def farack(far):      # sheaves hung over a pole
    m = V(465); [m.rod((x - s * .45, 0, 0), (x + s * .1, 1.75, 0), .04, .035, 4, '#7a5a38') for x in (-3, 0, 3) for s in (-1, 1)]; m.rod((-3.6, 1.6, 0), (3.6, 1.6, 0), .045, .045, 5, '#8a6a42'); n = 17 if not far else 7
    for i in range(n): x = -3.4 + 6.8 * i / (n - 1); [m.quad(*(((x + .22, .55, s * .34), (x - .22, .55, s * .34), (x - .1, 1.66, s * .04), (x + .1, 1.66, s * .04)) if s < 0 else ((x - .22, .55, s * .34), (x + .22, .55, s * .34), (x + .1, 1.66, s * .04), (x - .1, 1.66, s * .04))), tint('#c9a850', .82 + .3 * ((i * 7) % 5) / 5), .06, both=True) for s in (-1, 1)]
    return m
# ---- the farms under the moon
def farm(k, W, D):
    def f(far):      # a farmhouse under a steep thatch
        m = V(460 + k); ot.shell(m, W, D, 3.0, '#d8c49a', WOOD); footing(m, W, D); m.quad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, 3.0, 0), (W / 2, 3.0, 0), '#d8c49a', .1); n = 5; bw = W / n
        for i in range(n): x0 = -W / 2 + i * bw; (i != 4 - k) and slats(m, x0 + .12, x0 + bw - .12, .35, 2.3, -.02, far, .34, WOOD, .85 if i % 2 == 0 else .55, '#ffd89a', 3); m.box(x0, 0, -.02, .2, 3.0, .2, WOOD, glow=.07)
        m.box(0, .15, -.6, W, .16, 1.2, WOOD2, glow=.14); m.box(0, 2.4, -.02, W, .22, .2, WOOD, glow=.08); T, y, r, o = '#8a7450', 2.7, D * .62, 1.3
        A, B = W / 2 + o, D / 2 + o; q = W / 2 - 1.2; C = lambda x, yy, z: (x, yy, z + D / 2); k_ = 3 if not far else 1
        for j in range(k_):
            t0, t1 = j / k_, (j + 1) / k_; P = lambda sx, sz, t: C(sx * (A + (q - A) * t), y + r * t, sz * B * (1 - t)); c = tint(T, .8 + .16 * j + .06 * (k_ == 1))
            m.quad(P(1, -1, t0), P(-1, -1, t0), P(-1, -1, t1), P(1, -1, t1), c, .04); m.quad(P(-1, 1, t0), P(1, 1, t0), P(1, 1, t1), P(-1, 1, t1), c, .04); [m.quad(P(s, s, t0) if False else P(s, -1, t0), P(s, 1, t0), P(s, 1, t1), P(s, -1, t1), tint(c, .85), .04, both=True) for s in (-1, 1)]
        m.quad(C(A, y, -B), C(-A, y, -B), C(-A, y + .5, -B + .02), C(A, y + .5, -B + .02), tint(T, 1.2), .1); m.quad(C(-A, y, -B), C(A, y, -B), C(W / 2, y + .1, -D / 2), C(-W / 2, y + .1, -D / 2), '#7a5638', .24, both=True); m.box(0, y + r - .1, D / 2, 2 * q + .5, .55, .9, tint(T, .72), glow=.04)
        for i in range(6 if not far else 3): x = -q + 2 * q * i / (5 if not far else 2); [m.rod((x, y + r + .75, D / 2 - .1), (x + 0, y + r - .3, D / 2 + s * .85), .09, .07, 4, '#6a5638') for s in (-1, 1)]
        lantern(m, W / 2 - bw * .5, 1.9, -.9, .2, LAMP, far)
        if not far: [m.box(-W / 2 - 1.0, .1 + .22 * j, D * .3 + .28 * (i % 2), .4, .2, D * .5, tint('#8a6a42', .8 + .1 * j), glow=.04) for j in range(5) for i in (0,)]; [m.ball(-W / 2 + .8 + .17 * i, 2.2 - .16 * (i % 5), -.35, .07, '#e8822a', 5, .3) for i in range(22)]
        return m
    return f
thing('fa_house0', 13, 8.5, 900, 0, [12, '#ffc684', .7, 1.8])(farm(0, 13, 8.5)); thing('fa_house1', 10.5, 7.5, 900, 0, [12, '#ffc684', .7, 1.8])(farm(1, 10.5, 7.5))
@thing('fa_rack', 0, 0, 420, 0)
def farack(far):      # sheaves hung over a pole
    m = V(465); [m.rod((x - s * .45, 0, 0), (x + s * .1, 1.75, 0), .04, .035, 4, '#7a5a38') for x in (-3, 0, 3) for s in (-1, 1)]; m.rod((-3.6, 1.6, 0), (3.6, 1.6, 0), .045, .045, 5, '#8a6a42'); n = 17 if not far else 7
    for i in range(n): x = -3.4 + 6.8 * i / (n - 1); [m.quad(*(((x + .22, .55, s * .34), (x - .22, .55, s * .34), (x - .1, 1.66, s * .04), (x + .1, 1.66, s * .04)) if s < 0 else ((x - .22, .55, s * .34), (x + .22, .55, s * .34), (x + .1, 1.66, s * .04), (x - .1, 1.66, s * .04))), tint('#c9a850', .82 + .3 * ((i * 7) % 5) / 5), .06, both=True) for s in (-1, 1)]
    return m
@thing('fa_wheel', 0, 0, 500, 0)
def fawheel(far):      # a water wheel on its trestle, the trough that feeds it (turns: a mover of kind spin sets the wheel alone)
    m = V(466); [m.box(x, 0, z, .24, 2.6, .24, WOOD2, glow=.05) for x in (-.9, .9) for z in (-1.2, 1.2)]; [m.box(x, 2.0, 0, .22, .22, 2.8, WOOD2, glow=.05) for x in (-.9, .9)]; m.box(0, 4.4, 3.2, .7, .1, 4.6, WOOD2, glow=.05); [m.box(s * .35, 4.4, 3.2, .08, .4, 4.6, WOOD2, glow=.05) for s in (-1, 1)]; [m.box(0, 0, z, .3, 4.4, .2, WOOD2) for z in (2.8, 5.2)]; m.box(0, 4.52, 3.2, .6, .06, 4.6, '#8fb0c0', glow=.25, gloss=.6); m.quad((.3, .3, .8), (-.3, .3, .8), (-.3, 4.5, .85), (.3, 4.5, .85), '#7f9fb4', .12, both=True); return m
@thing('fa_rota', 0, 0, 500, 0)
def farota(far):
    m = V(467); n = 14 if not far else 8; R_ = 2.0
    for s in (-1, 1): m.ring(s * .42, 0, 0, R_, .09, n * 2, WOOD2, axis=(1, 0, 0), sides=4); [m.rod((s * .42, 0, 0), (s * .42, R_ * math.sin(a), R_ * math.cos(a)), .05, .05, 4, WOOD2) for a in np.linspace(0, 6.283, n // 2 + 1)[:-1]]
    [m.quad((-.42, (R_ - .4) * math.sin(a), (R_ - .4) * math.cos(a)), (.42, (R_ - .4) * math.sin(a), (R_ - .4) * math.cos(a)), (.42, (R_ + .15) * math.sin(a), (R_ + .15) * math.cos(a)), (-.42, (R_ + .15) * math.sin(a), (R_ + .15) * math.cos(a)), tint(WOOD2, 1.1), .06, both=True) for a in np.linspace(0, 6.283, n + 1)[:-1]]; m.rod((-1.0, 0, 0), (1.0, 0, 0), .1, .1, 6, WOOD); m.V = [np.array((v[2], v[1], -v[0])) for v in m.V]; m.N = [np.array((v[2], v[1], -v[0])) for v in m.N]; return m      # (a mover spins about its z)


# ---- the river at Arashiyama: roofed pleasure boats, the cormorant fishers with their fire
@thing('bo_yakata', 0, 0, 900, 0, [14, '#ffbe7c', .9, 1.4])
def yakata(far):
    m = V(470); L, W = 9.5, 2.0; X = np.linspace(-L / 2, L / 2, 9); hw = lambda x: W / 2 * (1 - abs(2 * x / L) ** 3 * .72); sh = lambda x: .55 + .55 * abs(2 * x / L) ** 3
    for a, b in zip(X, X[1:]):
        for s in (-1, 1): m.quad((s * hw(a) * .7, -.25, a), (s * hw(b) * .7, -.25, b), (s * hw(b), sh(b), b), (s * hw(a), sh(a), a), '#6a4630', .10, both=True)
        m.quad((-hw(a) * .85, .15, a), (hw(a) * .85, .15, a), (hw(b) * .85, .15, b), (-hw(b) * .85, .15, b), '#c9905a', .4, both=True)
    for z in np.linspace(-2.9, 2.9, 4): [m.box(s * .92, .5, z, .08, 1.6, .08, '#7a3a26', glow=.2) for s in (-1, 1)]
    for s in (-1, 1): m.quad((0, 2.55, -3.3), (0, 2.55, 3.3), (s * 1.3, 2.1, 3.3), (s * 1.3, 2.1, -3.3), '#5a4a3a', .1, both=True); [lantern(m, s * 1.12, 1.78, z, .17, RED if i % 2 else LAMP, far) for i, z in enumerate(np.linspace(-2.9, 2.9, 7))]
    for i, z in enumerate((-2.2, -1.1, 0, 1.1, 2.2)): c = ['#3a5a8a', '#b8465a', '#e2d6bc', '#4a7a6a', '#c98a3a'][i]; s = -1 if i % 2 else 1; m.lathe(s * .4, .2, z, [(.27, 0), (.22, .4), (.09, .58)], 6, c, .25); m.ball(s * .4, .9, z, .13, '#e0b48e', 6, .25); m.ball(s * .4, .97, z, .13, '#241c18', 5)
    m.lathe(0, .9, L / 2 - 1.0, [(.2, 0), (.24, .4), (.1, .75)], 6, '#27406b', .15); m.ball(0, 1.8, L / 2 - 1.0, .13, '#d8a880', 6, .2); m.lathe(0, 1.86, L / 2 - 1.0, [(.34, 0), (.02, .2)], 8, '#c9a662', .15); m.rod((.3, 1.4, L / 2 - 1.0), (1.3, -1.0, L / 2 + .6), .025, .025, 4, '#a8a25a'); return m
@thing('bo_ukai', 0, 0, 1100, 0, [20, '#ff9a48', 1.2, 2.2])
def ukai(far):      # the cormorant master in his straw skirt, birds on their lines, a fire basket over the bow
    m = V(471); L, W = 10.5, 1.5; X = np.linspace(-L / 2, L / 2, 9); hw = lambda x: W / 2 * (1 - abs(2 * x / L) ** 3 * .8); sh = lambda x: .5 + .7 * abs(2 * x / L) ** 3
    for a, b in zip(X, X[1:]): [m.quad((s * hw(a) * .7, -.25, a), (s * hw(b) * .7, -.25, b), (s * hw(b), sh(b), b), (s * hw(a), sh(a), a), '#4f3828', .12, both=True) for s in (-1, 1)]; m.quad((-hw(a) * .85, .12, a), (hw(a) * .85, .12, a), (hw(b) * .85, .12, b), (-hw(b) * .85, .12, b), '#8a5a38', .3, both=True)
    m.rod((0, .8, -4.2), (0, 2.6, -6.2), .05, .04, 5, '#3a2a20'); m.lathe(0, 1.5, -6.2, [(.16, 0), (.4, .42), (.42, .5)], 8, '#2a2220', .3)
    for i in range(9): a = i * 2.4; r = .28 * (i % 3) / 3; h = .6 + .6 * ((i * 7) % 5) / 5; m.lathe(math.cos(a) * r, 1.9, -6.2 + math.sin(a) * r, [(.14, 0), (.2, h * .3), (.09, h * .7), (.005, h)], 5, ['#ff8a2a', '#ffc04a', '#ffe08a'][i % 3], 1)
    for z, c, h in ((-2.8, '#22304a', 1.75), (3.6, '#3a4a5a', 1.7)): m.lathe(0, .15, z, [(.34, 0), (.30, .5), (.2, .75), (.24, 1.1), (.09, 1.35)], 7, c if z < 0 else c, .2); z < 0 and m.lathe(0, .3, z, [(.42, 0), (.22, .62)], 8, '#c9a662', .3); m.ball(0, h - .08, z, .14, '#d8a880', 7, .3); m.lathe(0, h - .02, z, [(.17, 0), (.12, .16), (.01, .26)], 7, '#22304a', .15)
    for i, (x, z) in enumerate(((-1.6, -5.2), (1.5, -5.6), (-2.3, -3.8), (2.4, -4.2), (-1.2, -7.4), (1.1, -7.8))): m.lathe(x, -.05, z, [(.16, 0), (.12, .16), (.05, .22)], 6, '#1c2024', .08, axis=(0, 1, 0)); m.rod((x, .12, z), (x, .46, z - .1), .045, .035, 5, '#1c2024'); m.rod((x, .46, z - .1), (x, .45, z - .3), .03, .008, 4, '#d8a83a'); (not far) and m.rod((x, .4, z), (0, 1.1, -3.0), .008, .008, 3, '#e8d8b0')
    return m


# ---- the finish: two festival towers of lanterns, a beam between them
@thing('fi_towers', 0, 0, 1600, 0, [26, '#ffc484', 1.2, 5])
def towers(far):
    m = V(480); X = 8.2
    for s in (-1, 1):
        x = s * X; m.box(x, -1, 0, 3.4, 2.5, 3.4, '#8a3226', glow=.16); m.box(x, 1.5, 0, 3.9, .2, 3.9, WOOD, glow=.2)
        for z in (-1, 1): m.quad(*(((x + 1.7, .1, z * 1.72), (x - 1.7, .1, z * 1.72), (x - 1.7, 1.4, z * 1.72), (x + 1.7, 1.4, z * 1.72)) if z < 0 else ((x - 1.7, .1, z * 1.72), (x + 1.7, .1, z * 1.72), (x + 1.7, 1.4, z * 1.72), (x - 1.7, 1.4, z * 1.72))), '#c9a048', .34)
        m.rod((x, 1.5, 0), (x, 17.5, 0), .16, .08, 7, '#c9a878')
        for j, n in enumerate((7, 7, 6, 5, 4, 3, 2)):      # rows of lanterns, each shorter than the one below
            y = 3.6 + j * 1.75; w = n * .78; m.rod((x - w / 2, y + .5, 0), (x + w / 2, y + .5, 0), .04, .04, 4, '#c9a878')
            for i in range(n): lantern(m, x - w / 2 + (i + .5) * .78, y, 0, .33, LAMP if (i + j) % 4 else RED, far, 1.4)
        m.box(x, 15.9, 0, 2.4, .1, 2.4, '#a8261e', glow=.3); m.lathe(x, 16.0, 0, [(1.5, 0), (.1, .9)], 10, '#c23a2a', .35); m.ball(x, 17.6, 0, .3, '#ffe2a0', 7, glow=1)
    m.box(0, 6.6, 0, 2 * X, .3, .3, '#8a3226', glow=.3); m.box(0, 8.3, 0, 2 * X, .3, .3, '#8a3226', glow=.3); m.box(0, 6.9, .02, 2 * X - 1, 1.4, .08, '#23305a', glow=.35)
    for i in range(9): crest(m, -6.4 + 1.6 * i, 7.6, -.1, .52, i, '#ffe6b0', .8)
    n = 15; [lantern(m, -X + 1.2 + (2 * X - 2.4) * i / (n - 1), 6.15, 0, .27, (LAMP, RED)[i % 2], far, 1.3) for i in range(n)]; return m
