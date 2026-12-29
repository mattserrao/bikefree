"""What the feast brings into the streets, and what stands there all year: altars, marigold arches, stalls, paper banners, lamps, clipped laurels, a donkey, musicians in cloaks, the great lady of bones in her flowered hat (after the prints of the 1910s: long in the public domain, drawn anew here). [guanajuato, 28 Dec 2026]"""
from .forms import *
IR = '#26302c'


def lantern(m, x, y, z, k=1, far=False):
    m.lathe(x, y, z, [(.10 * k, 0), (.17 * k, .06 * k), (.21 * k, .46 * k)], 6, '#ffb452', .92); far or [m.rod((x + .10 * k * math.cos(a), y, z + .10 * k * math.sin(a)), (x + .22 * k * math.cos(a), y + .47 * k, z + .22 * k * math.sin(a)), .012, .012, 3, IR) for a in np.linspace(0, 6.283, 7)[:-1]]; m.lathe(x, y + .46 * k, z, [(.26 * k, 0), (.16 * k, .16 * k), (.05 * k, .22 * k), (.02, .34 * k)], 6, IR); m.box(x, y - .05 * k, z, .2 * k, .05 * k, .2 * k, IR)
@thing('st_farol', reach=520, glow=[15, '#ffd29a', 1.0, 3.7])
def farol(far):      # an iron post, a lantern on a scrolled arm to each side
    m = V(801); m.lathe(0, 0, 0, [(.24, 0), (.24, .3), (.13, .42), (.10, 1.0), (.06, 1.15), (.055, 3.5), (.10, 3.6), (0, 3.95)], 6 if far else 9, IR); [(m.rod((0, 3.3, 0), (s * .55, 3.62, 0), .03, .022, 4, IR), lantern(m, s * .58, 3.08, 0, 1, far)) for s in (-1, 1)]; return m
@thing('st_wall', reach=460, glow=[12, '#ffcf96', .9, 3.4])
def wallamp(far): m = V(802); m.rod((0, 3.7, 0), (0, 3.85, -.62), .026, .02, 4, IR); m.rod((0, 3.35, 0), (0, 3.8, -.5), .018, .018, 4, IR); lantern(m, 0, 3.3, -.62, 1, far); return m
@thing('tn_lamp', reach=700, glow=[14, '#ffc584', .95, 3.2])
def tunnel_lamp(far): m = V(803); m.rod((0, 3.4, .1), (0, 3.55, -.42), .03, .02, 4, IR); lantern(m, 0, 2.95, -.44, 1.15, far); m.lathe(0, 3.2, .02, [(.34, 0), (0, .01)], 9, '#e8b070', .8, axis=(0, 0, -1)); return m
@thing('tn_glow', reach=500, glow=[8.5, '#ffb45c', .85, .8])
def tunnel_glow(far):      # a nest of candles on the stone kerb of the second tunnel: it lights the road
    m = V(804); [candle(m, (i - 2) * .15, 0, .05 * (i % 2), .16 + .12 * m.R.random(), .035, far) for i in range(5)]; marigolds(m, 0, .02, .1, .9, .22, 5 if far else 16, .06); return m
@thing('st_string', reach=900, glow=[7, '#ffcf90', .5, 5.4])
def string(far):      # lamps on a wire over the street, wall to wall
    m = V(805); W = 14.2; P = [(-W / 2 + W * t, 6.4 - 3.2 * t * (1 - t), 0) for t in np.linspace(0, 1, 13)]; [m.rod(a, b, .012, .012, 3, '#2a2622') for a, b in zip(P, P[1:])]; [m.ball(p[0], p[1] - .14, 0, .13 if far else .085, '#ffb75a', 4 if far else 7, .95) for p in P[1:-1]]; return m
for i, off_ in enumerate((0, 3, 5)):
    @thing(f'st_papel{i}', reach=900)
    def papel(far, o=off_):      # cut paper over the street
        m = V(806 + o); W = 14.4; k = PAPER[o:] + PAPER[:o]; keep = list(PAPER); PAPER[:] = k
        if far:
            for j in range(12): u = (j + .5) / 12; x = -W / 2 + W * u; y = 6.5 - 4 * .75 * u * (1 - u); m.quad((x - .5, y - .62, 0), (x + .5, y - .62, 0), (x + .5, y, 0), (x - .5, y, 0), PAPER[j % 7], .05, both=True)
        else: bunting(m, -W / 2, W / 2, 6.5, 0, 12, .75, 1.15)
        PAPER[:] = keep; return m


@thing('fe_arch', reach=1200, foot=1)
def flowerarch(far):      # a great arch of marigolds over the way
    m = V(811); R0 = 5.3; n = 40 if far else 100
    for s in (-1, 1): m.box(s * R0, 0, 0, .7, .5, .9, '#8a5a34'); [m.rod((s * R0 + e, 0, 0), (s * R0 + e, 3.2, 0), .05, .05, 4, '#7a5a3a') for e in (-.16, .16)]
    for i in range(n):
        t = i / (n - 1); a = t * 2 - 1; s = 1 if a > 0 else -1; q = abs(a)
        x, y = (s * R0, (1 - q) / .42 * 3.2) if q > .58 else (R0 * math.sin(a / .58 * math.pi / 2), 3.2 + 3.3 * math.cos(a / .58 * math.pi / 2)); r = .40 if far else .21 + .07 * m.R.random()
        for j in range(1 if far else 2): b = m.R.random() * 6.283; m.ball(x + math.cos(b) * .19 * (not far), y + math.sin(b) * .19 * (not far), (0 if far else (j - 1) * .27), r, [MARI, MARI2, '#e8761a', MARI, MAGENTA][m.R.integers(5)], 4 if far else 6, .07)
    return m
def altar(W, steps, seed, name, reach):
    @thing(name, W, 2.2, reach, foot=1, glow=[9, '#ffb45c', .95, 1.2])
    def f(far):
        """an altar for the family's dead: cloths, candles, marigolds, bread, fruit, framed portraits, an arch of flowers over it"""
        m = V(seed); C = ['#b0205c', '#f3ead8', '#6a3f9a', '#f0901c']
        for i in range(steps):
            y, z, w = .5 * (i + 1), -1.0 + .55 * i, W - .5 * i; m.box(0, 0, z + .28, w, y, .56, C[(seed + i) % 4]); far or [m.quad((-w / 2 + w * j / 9, y - .26, z - .012), (-w / 2 + w * (j + .82) / 9, y - .26, z - .012), (-w / 2 + w * (j + .82) / 9, y, z - .012), (-w / 2 + w * j / 9, y, z - .012), '#f7f2e8') for j in range(9)]
            for j in range(3 if far else round(w / .32)): candle(m, -w / 2 + .2 + (w - .4) * (j + .5) / (3 if far else round(w / .32)), y, z + .12, .12 + .2 * m.R.random(), .032, far)
            if not far: marigolds(m, 0, y + .03, z + .36, w - .2, .2, round(w * 9), .10); [m.ball(-w * .3 + w * .3 * j, y + .10, z + .30, .11, ['#d8a45a', '#d8702a', '#c83a2a'][(i + j) % 3], 7) for j in range(3)]
        y = .5 * steps; z = -1.0 + .55 * steps
        for j, x in enumerate(np.linspace(-W * .24, W * .24, 3)): h = .75 if j == 1 else .55; m.box(x, y + .05, z - .1, h * .78, h, .05, GOLD, gloss=.4); m.F(x - h * .30, x + h * .30, y + .13, y + h - .03, z - .14, '#d8c8a8', .12); far or (m.ball(x, y + .05 + h * .60, z - .14, h * .14, '#8a6a50', 7, .05), m.lathe(x, y + .12, z - .145, [(h * .24, 0), (h * .18, h * .26)], 7, '#4a4038'))
        n = 14 if far else 46
        for i in range(n): a = math.pi * i / (n - 1); m.ball(-W * .52 * math.cos(a), .3 + (y + 1.5) * max(0, math.sin(a)) ** .7, z + .05, .24 if far else .15, [MARI, MARI2, '#e8761a', MAGENTA][i % 4], 5, .08)
        return m
altar(3.2, 4, 820, 'fe_altar1', 700); altar(2.2, 3, 821, 'fe_altar2', 600); altar(5.4, 5, 822, 'fe_altar3', 1000)


def stall(kind, seed, cloth):
    @thing(f'fe_stall{kind}', 3.4, 2.4, 700, foot=1, glow=[9, '#ffd09a', .9, 2.3])
    def f(far):
        m = V(seed); [m.box(sx * 1.55, 0, z, .07, 2.4 if z > 0 else 2.75, .07, '#6a4a30') for sx in (-1, 1) for z in (-.9, .9)]; n = 1 if far else 8
        for i in range(n): a, b = -1.8 + 3.6 * i / n, -1.8 + 3.6 * (i + 1) / n; c = cloth if i % 2 == 0 else '#f7f0e2'; m.quad((b, 2.78, -1.35), (a, 2.78, -1.35), (a, 2.42, 1.0), (b, 2.42, 1.0), c, both=True); m.quad((b, 2.52, -1.36), (a, 2.52, -1.36), (a, 2.78, -1.35), (b, 2.78, -1.35), tint(c, .9), both=True)
        m.box(0, 0, -.35, 3.0, .85, .95, '#8a5a38'); m.quad((1.5, .25, -.84), (-1.5, .25, -.84), (-1.5, .86, -.84), (1.5, .86, -.84), cloth); [m.ball(x, 2.25, -.9, .10, '#ffe0a0', 6, 1.0) for x in (-1, 0, 1)]
        if kind == 1:      # buckets and heaps of marigolds, cockscomb
            for i, x in enumerate(np.linspace(-1.25, 1.25, 5)): m.lathe(x, .85, -.4, [(.20, 0), (.25, .32)], 7, ['#3f73a8', '#d9d2c2'][i % 2]); marigolds(m, x, 1.18, -.4, .50, .5, 5 if far else 16, .24) if i % 2 == 0 else [m.ball(x + (m.R.random() - .5) * .4, 1.25 + .2 * m.R.random(), -.4 + (m.R.random() - .5) * .4, .11, MAGENTA, 5) for _ in range(4 if far else 12)]
            for x in (-1.2, -.4, .5, 1.25): marigolds(m, x, .12, -1.35, .75, .5, 5 if far else 20, .40)
        elif kind == 2:      # bread of the dead, sugar skulls in rows
            for i in range(4 if far else 14): m.lathe(-1.3 + 2.6 * (i % 7) / 6, .86, -.2 - .3 * (i // 7), [(.16, 0), (.15, .08), (.07, .13), (0, .15)], 7, '#c98a48')
            for i in range(3 if far else 9): x = -1.3 + 2.6 * i / (2 if far else 8); m.ball(x, 1.0, -.72, .095, '#f7f2ea', 7, .05); far or [m.ball(x + e * .036, 1.01, -.80, .022, ['#d8327a', '#2f8f8a', '#6a3f9a'][i % 3], 4) for e in (-1, 1)]
        elif kind == 3:      # paper, toys, pottery
            for i in range(4 if far else 12): m.lathe(-1.3 + 2.6 * (i % 6) / 5, .86, -.15 - .38 * (i // 6), [(.06, 0), (.14, .12), (.12, .24), (.06, .30), (.08, .34)], 7, PAPER[i % 7])
            far or bunting(m, -1.6, 1.6, 2.4, -1.0, 7, .1, .6)
        else:      # hot chocolate and tamales, a pot that steams
            m.lathe(-.8, .86, -.35, [(.26, 0), (.36, .2), (.34, .42), (.22, .52)], 10, '#a8583a'); m.lathe(.2, .86, -.35, [(.30, 0), (.30, .45), (.32, .47)], 10, '#b8bcc0', 0, .4); [m.lathe(.9 + .16 * (i % 3), .86, -.6 + .18 * (i // 3), [(.05, 0), (.06, .11)], 6, '#a8583a') for i in range(9)] if not far else None
        figure(m, .3, 0, .35, 1.02, ['#d8327a', '#f3ead8', '#2f8f8a', '#e8a12e'][kind % 4], skirt='#3a2a4a', shawl=None, turn=0, far=far); return m
    return f
for k, c in ((1, '#d8327a'), (2, '#2f8f8a'), (3, '#6a3f9a'), (4, '#c8302c')): stall(k, 830 + k, c)


@thing('tr_laurel', reach=700, foot=1)
def laurel(far):      # an Indian laurel clipped into a drum, as they stand round the garden
    m = V(841); m.lathe(0, 0, 0, [(.24, 0), (.17, .5), (.15, 2.3)], 6, '#8a7a66'); m.lathe(0, 2.1, 0, [(.2, 0), (2.0, .12), (2.15, .5), (2.15, 1.75), (1.9, 2.1), (.1, 2.25)], 9 if far else 18, '#3f5a2c')
    if not far:
        for i in range(130): a, y = m.R.random() * 6.283, 2.35 + 1.75 * m.R.random(); m.ball(2.06 * math.cos(a), y, 2.06 * math.sin(a), .24 + .10 * m.R.random(), tint('#48662f', .75 + .55 * m.R.random()), 4)
        for i in range(50): a, r = m.R.random() * 6.283, 1.95 * math.sqrt(m.R.random()); m.ball(r * math.cos(a), 4.28, r * math.sin(a), .26, tint('#54743a', .85 + .4 * m.R.random()), 4)
    return m
@thing('pl_nopal', reach=420, foot=1)
def nopal(far):      # prickly pear
    m = V(844); R = m.R
    def pad(p, d, r, lv):
        d = N8(d); c = np.array(p) + d * r * .9; s = N8(np.cross(d, (R.random() - .5, .1, R.random() - .5))); q = [c + d * r * math.cos(a) * 1.05 + s * r * .74 * math.sin(a) for a in np.linspace(0, 6.283, 9)[:-1]]; n = N8(np.cross(d, s)); col = tint('#7a9150', .8 + .4 * R.random())
        for sg in (-1, 1): m.add([c + n * sg * .09 * r / .3] + q, [n * sg] * 9, rgb(col), [v for i in range(8) for v in ((0, 1 + i, 1 + (i + 1) % 8) if sg > 0 else (0, 1 + (i + 1) % 8, 1 + i))])
        if lv: [pad(c + d * r * .8, d + np.array((R.random() - .5, .15, R.random() - .5)) * 1.7, r * .9, lv - 1) for _ in range(2 if R.random() < .7 else 1)]
        elif not far: [m.ball(*(c + d * r + s * r * e), .05, ['#c8405a', '#e0a03a'][R.integers(2)], 4) for e in (-.3, 0, .3)]
    [pad((R.random() - .5, -.05, R.random() - .5), (R.random() - .5, 1.6, R.random() - .5), .30, 1 if far else 3) for _ in range(3 if far else 4)]; return m
@thing('pl_agave', reach=360, foot=1)
def agave(far):
    m = V(845)
    for i in range(9 if far else 24): a, t = i * 2.4, .25 + 1.05 * (i / (9 if far else 24)); L = 1.25 - .35 * t; p = np.array((math.cos(a) * math.cos(t), math.sin(t), math.sin(a) * math.cos(t))); s = np.array((-math.sin(a), 0, math.cos(a))) * .11; b, q, e = p * .05, p * L * .5 + s * 0, p * L; m.quad(b - s * .7, b + s * .7, q + s, q - s, tint('#7f9a86', .85 + .3 * m.R.random()), both=True); m.quad(q - s, q + s, e + s * .05, e - s * .05, tint('#8aa690', .85 + .3 * m.R.random()), both=True)
    return m
@thing('st_pots', reach=300, foot=1)
def potrow(far): m = V(846); [(m.lathe(x, 0, 0, [(.18, 0), (.26, .42), (.28, .46)], 7, '#a8583a'), marigolds(m, x, .55, 0, .5, .5, 4 if far else 14, .22)) for x in (-.9, 0, .9)]; return m
@thing('st_bench', reach=260, foot=1)
def bench(far): m = V(847); [m.box(x, 0, .1, .1, .45, .5, IR) for x in (-.8, .8)]; [m.box(0, .45, z, 2, .05, .12, '#3f5a48') for z in (-.05, .1, .25)]; [m.box(0, y, .38, 2, .1, .05, '#3f5a48') for y in (.65, .82)]; return m
@thing('st_table', reach=300, foot=1, glow=[4, '#ffc070', .5, .9])
def table(far):
    m = V(848); m.lathe(0, 0, 0, [(.24, 0), (.04, .06), (.04, .70), (.46, .72), (.46, .75), (0, .76)], 6 if far else 12, '#e8dcc4'); candle(m, 0, .76, 0, .16, .035, far); marigolds(m, .15, .78, .1, .2, .2, 3 if far else 8, .05)
    for a, c in ((25, '#c8302c'), (155, '#2f8f8a'), (270, '#e8a12e')): m.turned(lambda: seat(m, c, far), .95 * math.sin(math.radians(a)), .95 * math.cos(math.radians(a)), a)
    return m
def seat(m, c, far):
    m.box(0, .42, 0, .42, .05, .42, '#8a5a34'); m.box(0, .47, .2, .42, .45, .05, '#8a5a34'); far or [m.box(x, 0, z, .04, .42, .04, '#8a5a34') for x in (-.18, .18) for z in (-.18, .18)]
    s = SKIN[m.R.integers(4)]; m.lathe(0, .46, .02, [(.18, 0), (.19, .2), (.19, .46), (.06, .60)], 7, c); m.box(0, .44, -.22, .32, .15, .42, '#2f3446'); m.box(0, 0, -.40, .28, .46, .13, '#2f3446'); m.ball(0, 1.17, 0, .115, s, 7, sy=1.12); m.ball(0, 1.21, .03, .12, '#1e1816', 7)
@thing('st_fuente', reach=500, foot=1)
def fuente(far): m = V(849); m.lathe(0, 0, 0, [(1.9, 0), (1.9, .6), (1.65, .62), (1.6, .45), (0, .45)], 10 if far else 20, CANT, 0, CUT); m.lathe(0, .5, 0, [(1.58, 0), (0, .01)], 14, '#3a6a72', 0, .8); m.lathe(0, .4, 0, [(.3, 0), (.2, .9), (.9, 1.25), (.95, 1.35), (.15, 1.38), (.12, 2.1), (.4, 2.3), (0, 2.6)], 8 if far else 14, CANT); return m
@thing('dm_boat', reach=600)
def boat(far): m = V(850); [m.quad((s * .1, .1, -1.9), (s * .75, .5, -.6), (s * .75, .5, 1.5), (s * .5, 0, 1.4), ['#c8302c', '#c8302c'][0], both=True) for s in (-1, 1)]; m.box(0, .02, .2, 1.1, .1, 2.6, '#8a5a34'); [m.box(0, .3, z, 1.3, .06, .3, '#a87848') for z in (-.3, .8)]; m.box(0, .1, 1.55, 1.3, .42, .06, '#c8302c'); return m


# ---- who is out tonight
def donkey(m, k=1, far=False):
    c, d = '#8a7a6c', '#d8cfc2'; n = 6 if far else 11
    m.lathe(0, .92, .62, [(.12, 0), (.27, .12), (.31, .5), (.29, .95), (.22, 1.22), (.08, 1.32)], n, c, axis=(0, .02, -1)); m.rod((0, 1.05, -.52), (0, 1.48, -.92), .17, .12, n - 2, c); m.lathe(0, 1.50, -.80, [(.12, 0), (.14, .14), (.10, .42), (.085, .52), (0, .56)], n - 1, c, axis=(0, -.52, -1)); m.lathe(0, 1.27, -1.23, [(.092, 0), (.085, .09), (0, .10)], n - 2, d, axis=(0, -.52, -1))
    [m.lathe(s * .07, 1.58, -.86, [(.035, 0), (.06, .14), (.012, .34)], 5, tint(c, .85), axis=(s * .35, 1, .12)) for s in (-1, 1)]; [m.lathe(s * .15, 0, z, [(.055, 0), (.045, .1), (.05, .42), (.085, .75), (.10, .95)], 6, tint(c, .92)) for s in (-1, 1) for z in (-.38, .44)]; m.rod((0, 1.05, .66), (.03, .55, .78), .025, .04, 5, tint(c, .7)); far or [m.ball(s * .105, 1.46, -.95, .022, '#1a1412', 5) for s in (-1, 1)]; m.box(0, 1.16, .05, .66, .07, .62, '#b0205c')
@thing('fi_burro', reach=420, foot=1, glow=[5, '#ffc070', .5, 1.4])
def burro(far):
    """an old man leads a donkey under two heaped baskets of marigolds"""
    m = V(860); donkey(m, 1, far)
    for s in (-1, 1): m.lathe(s * .48, .72, .05, [(.20, 0), (.28, .22), (.30, .48)], 6 if far else 10, '#b08448'); marigolds(m, s * .48, 1.20, .05, .55, .6, 6 if far else 30, .28)
    figure(m, .55, 0, -1.35, 1.02, '#f3ead8', hat='#d8b878', hair='#c8c4bc', turn=8, hold='candle', arms='hold', far=far); m.rod((.4, 1.1, -1.4), (.05, 1.3, -1.25), .012, .012, 3, '#6a4a30'); return m
def tuno(m, x, z, turn, k, far, seed=0, play=True):
    """a student singer: black doublet and breeches, a cloak with coloured ribbons, white at the neck"""
    def f():
        figure(m, 0, 0, 0, 1.04, '#1e1c20', arms='play' if play else 'up', hold='guitar' if play else None, far=far); m.lathe(0, .42, .06, [(.40, 0), (.34, .5), (.23, .96), (.12, 1.06)], 6 if far else 11, '#17161a'); m.lathe(0, 1.44, 0, [(.13, 0), (.15, .05), (.08, .08)], 7, '#f7f2e8')
        far or [m.quad((-.26 + .11 * i, .62, .385), (-.20 + .11 * i, .62, .385), (-.13 + .07 * i, 1.36, .25), (-.17 + .07 * i, 1.36, .25), PAPER[(i + seed) % 7], .06, both=True) for i in range(5)]; m.box(.0, 1.0, -.19, .38, .1, .03, ['#c8302c', '#e8c22e', '#2f8f8a'][seed % 3])
    m.turned(f, x, z, turn, 0, k)
@thing('fi_tuna', reach=520, foot=1, glow=[8, '#ffd09a', .7, 2.0])
def tuna(far):      # five of them in a half circle, one with a lantern held high
    m = V(861); [tuno(m, 1.75 * math.sin(a), -1.0 * math.cos(a) + .6, -math.degrees(a) * .6, 1, far, i, i != 2) for i, a in enumerate(np.linspace(-1.3, 1.3, 5))]; lantern(m, .28, 1.95, -.52, 1.1, far); return m
def lady(m, far, H=5.4):
    """the great lady of bones: a long lilac dress, lace, gloves, a wide hat heaped with flowers and plumes; a calm painted smile"""
    k = H / 5.4; n = 9 if far else 20; m.lathe(0, 0, 0, [(1.35 * k, 0), (1.28 * k, .3 * k), (.78 * k, 1.9 * k), (.36 * k, 2.9 * k)], n, '#7a4a9a'); far or [m.lathe(0, y * k, 0, [((1.36 - y * .30) * k, 0), ((1.42 - y * .30) * k, .10 * k), ((1.32 - y * .30) * k, .22 * k)], n, '#e8d8f0') for y in (.05, .7, 1.35)]
    m.lathe(0, 2.85 * k, 0, [(.34 * k, 0), (.40 * k, .4 * k), (.50 * k, .85 * k), (.36 * k, 1.05 * k), (.12 * k, 1.12 * k)], n - 2, '#9a5ab0'); m.lathe(0, 3.88 * k, 0, [(.20 * k, 0), (.26 * k, .08 * k), (.10 * k, .16 * k), (.085 * k, .36 * k)], n - 4, '#f7f2e8')
    c = 4.52 * k; m.ball(0, c, 0, .33 * k, '#f4efe4', n, .06, sy=1.05); m.box(0, c - .46 * k, -.09 * k, .30 * k, .22 * k, .28 * k, '#f4efe4', glow=.06)
    if not far:
        [m.lathe(s * .125 * k, c + .02 * k, -.285 * k, [(.098 * k, 0), (.085 * k, .03), (0, .035)], 11, '#2a2030', axis=(0, 0, -1)) for s in (-1, 1)]; [m.ball(s * .125 * k + .115 * k * math.cos(a), c + .02 * k + .115 * k * math.sin(a), -.295 * k, .028 * k, [MAGENTA, MARI][i % 2], 5) for s in (-1, 1) for i, a in enumerate(np.linspace(0, 6.283, 9)[:-1])]; m.quad((-.035 * k, c - .16 * k, -.325 * k), (.035 * k, c - .16 * k, -.325 * k), (0, c - .07 * k, -.335 * k), (0, c - .07 * k, -.335 * k), '#2a2030'); [m.box(x * k, c - .345 * k, -.245 * k, .008 * k, .10 * k, .01, '#5a4a4a') for x in np.linspace(-.11, .11, 8)]; m.box(0, c - .30 * k, -.24 * k, .27 * k, .012 * k, .01, '#5a4a4a')
        [m.ball(s * .21 * k, c - .14 * k, -.24 * k, .04 * k, '#e87aa0', 6) for s in (-1, 1)]
    m.lathe(0, c + .16 * k, .02, [(1.02 * k, 0), (1.04 * k, .05 * k), (.42 * k, .10 * k), (.38 * k, .36 * k), (0, .42 * k)], n, '#2f6a72'); m.lathe(0, c + .27 * k, .02, [(.42 * k, 0), (.42 * k, .09 * k)], n, MAGENTA)
    for i in range(10 if far else 34): a = i / (10 if far else 34) * 6.283; m.ball(.56 * k * math.cos(a), c + .32 * k, .56 * k * math.sin(a), (.20 if far else .125) * k, [MARI, MAGENTA, '#f3ead8', '#c8302c'][i % 4], 5 if far else 7, .05)
    [m.lathe(.2 * k * s, c + .45 * k, .1 * k, [(.03 * k, 0), (.13 * k, .3 * k), (.10 * k, .7 * k), (.01, .95 * k)], 5, ['#f3ead8', '#d8327a', '#e8c22e'][j], axis=(s * .5, 1, .4 - .2 * j)) for j, s in enumerate((-1, .2, 1.1))]
    for s in (-1, 1): e, h = (s * .86 * k, 3.1 * k, -.35 * k), (s * 1.0 * k, 3.75 * k if s > 0 else 2.5 * k, -.9 * k); m.rod((s * .46 * k, 3.7 * k, 0), e, .13 * k, .10 * k, 6, '#9a5ab0'); m.rod(e, h, .095 * k, .07 * k, 6, '#f7f2e8'); m.ball(*h, .11 * k, '#f7f2e8', 6); far or [m.rod(h, (h[0] + (i - 1.5) * .06 * k, h[1] + .24 * k, h[2] - .10 * k), .02 * k, .015 * k, 3, '#f7f2e8') for i in range(4)]
@thing('fi_lady', reach=1100, foot=1, glow=[9, '#ffd0a0', .8, 3])
def bigLady(far): m = V(862); lady(m, far); return m
@thing('fi_lady2', reach=1100)
def leaning(far):      # the same lady looks over a wall: only from the waist up
    m = V(863); lady(m, far, 6.2); return m
FAM = [('#d8327a', '#3a2a5a', None), ('#f3ead8', None, None), ('#2f8f8a', '#6a2f2a', None), ('#1e1c20', None, '#1e1c20'), ('#e8a12e', '#7a2f5a', None)]
for i in range(4):
    @thing(f'fi_kin{i}', reach=380, foot=1, glow=[4.5, '#ffb860', .6, 1.2])
    def kin(far, i=i):      # a family with painted faces, candles in their hands
        m = V(870 + i); R = m.R
        for j in range(3 + i % 2): t, sk, h = FAM[(i * 2 + j) % 5]; x = -.75 + .62 * j; figure(m, x, 0, .18 * (j % 2), [1.04, .98, .66, 1.0][j], t, skirt=sk, hat=h, shawl=['#6a3f9a', '#b0205c', None][(i + j) % 3] if sk else None, face=(i + j) % 3 != 2, arms='hold', hold=['candle', 'flowers', 'candle', 'candle'][(i + j) % 4], turn=R.uniform(-22, 22), far=far)
        return m
@thing('fi_vela', reach=320, foot=1, glow=[5, '#ffb860', .7, 1.0])
def nest(far): m = V(880); [candle(m, m.R.uniform(-.7, .7), 0, m.R.uniform(-.35, .35), .12 + .3 * m.R.random(), .04, far) for _ in range(6 if far else 16)]; marigolds(m, 0, .02, 0, 1.6, .9, 8 if far else 34, .08); return m
@thing('fi_balcon', reach=420)
def balconies(far):      # two balconies that nearly touch across an alley, a couple leaning out to each other
    m = V(881)
    for s in (-1, 1): m.turned(lambda: (balc(m, 0, 0, 2.4, far, 1.0), pane(m, 0, 0, 1.3, 2.4, far, .9, z=.02), figure(m, 0, .02, -.55, 1.0, ['#d8327a', '#1e1c20'][s > 0], skirt='#3a2a5a' if s < 0 else None, arms='hold' if s < 0 else 'down', hold='flowers' if s < 0 else None, face=True, far=far)), s * 1.35, 0, 90 * s)
    return m


@thing('fe_ring', reach=1100, foot=1, glow=[8, '#ffb45c', .9, .7])
def candlering(far):      # a pattern on the paving, seven metres across: rings of candles, marigold petals between them
    m = V(890); n1 = 12 if far else 46
    for r, n, c in ((3.3, n1, MARI), (2.3, n1 * 2 // 3, MAGENTA), (1.2, n1 // 3, MARI2)):
        for i in range(n): a = i / n * 6.283; candle(m, r * math.cos(a), 0, r * math.sin(a), .12 + .14 * m.R.random(), .045 if far else .038, far)
        k = 10 if far else 30; [m.quad(*[((r - o) * math.cos(b), .02, (r - o) * math.sin(b)) for o, b in ((.12, a), (.12, a + 6.283 / k), (.72, a + 6.283 / k), (.72, a))], c, .10, both=True) for a in np.arange(k) / k * 6.283]
    candle(m, 0, 0, 0, .7, .09, far); return m


@thing('fe_carpet', reach=1300, foot=1, glow=[7, '#ffb45c', .8, .6])
def carpet(far):      # a carpet of petals and dyed sawdust laid over the paving for the evening, candles along both sides
    m = V(897); W, L = 2.5, 6.4; FL = lambda pts, c, y: m.quad(*[(x, y, z) for x, z in pts], c, .09, both=True)
    FL(((-W, -L), (W, -L), (W, L), (-W, L)), MARI, .022); FL(((-W + .28, -L + .28), (W - .28, -L + .28), (W - .28, L - .28), (-W + .28, L - .28)), '#8a1f4e', .034)
    for i, z in enumerate(np.linspace(-L + 1.75, L - 1.75, 4)):
        for r, c, y in ((1.75, MARI2, .046), (1.25, '#6a3f9a', .058), (.78, '#f3ead8', .070), (.40, MARI, .082)): FL(((0, z - r * .8), (r, z), (0, z + r * .8), (-r, z)), c, y)
    for z in np.linspace(-L + .6, L - .6, 3 if far else 5):
        for s in (-1, 1): FL(((s * (W - .75), z - .3), (s * (W - .42), z), (s * (W - .75), z + .3), (s * (W - 1.08), z)), '#f0901c', .05)
    for z in np.linspace(-L, L, 7 if far else 17): [candle(m, s * (W + .18), 0, z, .13 + .13 * m.R.random(), .05 if far else .04, far) for s in (-1, 1)]
    return m


# ---- the ridge: fields of the feast's own flowers, in rows along the road, and those who cut them
def field(name, cols, seed):
    @thing(name, reach=480, foot=1)
    def f(far):      # five hedges of flowers: green below, the colour laid over them bloom by bloom
        m = V(seed); m.quad((-5.3, .05, -2.6), (5.3, .05, -2.6), (5.3, .05, 2.6), (-5.3, .05, 2.6), '#57503a', both=True); X = np.linspace(-5.3, 5.3, 3 if far else 11); U = m.R.uniform
        for i in range(5):
            z = -2.05 + 1.02 * i; H = [.62 if far else U(.40, .74) for _ in X]; Z = [z + (0 if far else U(-.11, .11)) for _ in X]; c0 = cols[i % len(cols)]
            for sg, x_, h_, z_ in ((-1, X[0], H[0], Z[0]), (1, X[-1], H[-1], Z[-1])): m.quad((x_, .02, z_ - .40), (x_, .02, z_ + .40), (x_, h_, z_ + .10), (x_, h_, z_ - .10), '#4a5f2a', both=True)      # (a row's end is shut)
            for a, b, p, q, u, v in zip(X, X[1:], H, H[1:], Z, Z[1:]):
                c = c0 if far else tint(c0, U(.72, 1.12)) if U(0, 1) > .16 else '#5a6a2e'
                for s in (-1, 1):
                    A, B, C, D = (a, .02, u + s * .40), (b, .02, v + s * .40), (b, q * .6, v + s * .36), (a, p * .6, u + s * .36); m.quad(*((B, A, D, C) if s < 0 else (A, B, C, D)), '#4a5f2a' if not far else tint(c, .5))
                    C2, D2 = (b, q, v + s * .10), (a, p, u + s * .10); m.quad(*((C, D, D2, C2) if s < 0 else (D, C, C2, D2)), tint(c, .80 if not far else .95), .03)
                m.quad((b, q, v - .10), (a, p, u - .10), (a, p, u + .10), (b, q, v + .10), tint(c, .9), .03)
                for _ in range(0 if far else 6):
                    k = U(0, 1); s = U(-1, 1); x = a + (b - a) * k; y = (p + (q - p) * k) * (1.04 - .42 * s * s); w = z + s * .40; r = U(.07, .13); e = np.array((U(-.5, .5), 1, s * 1.3 + U(-.3, .3))); e /= np.hypot(*e[[0, 2]]) + 1; g = np.cross(e, (0, 0, 1)); g = g / np.linalg.norm(g) * r; h = np.cross(e, g); h = h / np.linalg.norm(h) * r; o = np.array((x, y + .03, w)); m.quad(o - g, o - h, o + g, o + h, tint(cols[m.R.integers(len(cols))], U(.86, 1.22)), .05, both=True)
        return m
@thing('pl_orla', reach=420, foot=1)
def fringe(far):      # where a field ends: its rows run out in single bushes, each smaller than the last
    m = V(915); U = m.R.uniform
    for i in range(5):
        for j in range(2 if far else 4):
            x = -1.1 + (1.5 if far else .95) * (j + U(-.25, .25)) * (1 + .15 * (i % 2)); k = 1 - .5 * max(0, x + 1.1) / 3.2; z = -2.05 + 1.02 * i + U(-.14, .14); r = .36 * k; m.ball(x, r * .7, z, r, tint('#c86a12' if j == 0 else '#55662c', U(.85, 1.15)), 4)
            for _ in range(0 if far else 9): a, e = U(0, 6.283), U(.3, 1.5); q = np.array((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))); g = np.cross(q, (0, 0, 1)); g /= np.linalg.norm(g) + 1e-6; h = np.cross(q, g); o = np.array((x, r * .7, z)) + q * r * 1.06; s = U(.07, .12); m.quad(o - g * s, o - h * s, o + g * s, o + h * s, tint(['#d9730e', '#d99a14', '#cf6408'][m.R.integers(3)], U(.85, 1.2)), .05, both=True)
    return m
@thing('fe_palo', reach=900, foot=1)
def flowerpole(far):      # a tall pole wound with marigolds: from pair to pair cut paper hangs over the open road
    m = V(916); m.rod((0, -.3, 0), (0, 6.7, 0), .075, .055, 5 if far else 8, '#7a5a3a'); n = 12 if far else 60
    for i in range(n): t = i / n; a = t * 26; m.ball(.12 * math.cos(a), .5 + 5.9 * t, .12 * math.sin(a), .19 if far else .085 + .03 * m.R.random(), [MARI, MARI2, MARI, MAGENTA][i % 4], 4, .06)
    m.ball(0, 6.8, 0, .24, MARI, 6, .08); return m
@thing('fe_craneo', 5, 5, 1600, foot=1, glow=[12, '#ffc070', .8, 1.2])
def sugarskull(far):      # a sugar skull as tall as a house, made for the evening on the edge of the fields: marigolds for eyes, painted flowers, candles at its feet
    m = V(917); W_ = '#f0e8da'; q = 9 if far else 22; F_ = -1
    m.ball(0, 3.55, .2, 2.05, W_, q, .05); m.ball(0, 2.75, -.35, 1.45, W_, q, .05); [m.ball(s * .98, 2.35, -.75, .78, W_, max(6, q // 2), .05) for s in (-1, 1)]; m.box(0, .62, -.55, 1.9, 1.5, 1.7, W_, 0, .05); m.box(0, 0, .1, 3.4, .5, 3.0, '#6a3f9a')
    def rosette(x, y, z, r, cs):
        m.ball(x, y, z + r * .55, r * .92, '#2a1a2a', 7 if far else 12)
        for k, c in enumerate(cs):
            n = 9 - 2 * k; R_ = r * (1 - .32 * k)
            for i in range(n): a = 6.283 * i / n + k * .3; m.ball(x + R_ * math.cos(a), y + R_ * math.sin(a), z - .10 * k, r * (.36 - .06 * k), c, 5 if far else 7, .08)
        m.ball(x, y, z - .28, r * .24, '#ffd070', 5, .2)
    for s in (-1, 1): rosette(s * .80, 3.10, -1.72, .52, ('#d9730e', '#e8a01e'))
    [m.box(s * .13, 2.22, -1.78, .15, .42, .12, '#2a1a2a', yaw=0) for s in (-1, 1)]
    for i in range(7): x = -.78 + .26 * i; m.box(x, 1.42, -1.44 - .05 * (3 - abs(i - 3)) / 3, .20, .42, .10, '#fffaf0', 0, .08); m.box(x, .96, -1.44 - .05 * (3 - abs(i - 3)) / 3, .20, .40, .10, '#fffaf0', 0, .08)
    rosette(0, 4.62, -1.36, .34, ('#b0205c', '#e85a9a'))
    if not far:
        for s in (-1, 1):
            for i in range(9): a = .5 + i * .2; m.ball(s * (.55 + .95 * math.sin(a)), 4.05 + .75 * math.cos(a * .9), -1.38 + .42 * a, .085, ['#2f8f8a', '#6a3f9a', '#b0205c'][i % 3], 5)
            for i in range(6): a = i * 1.047; m.ball(s * 1.32 + .17 * math.cos(a), 2.30 + .17 * math.sin(a), -1.43, .075, '#b0205c', 5)
        [candle(m, m.R.uniform(-2.2, 2.2), 0, m.R.uniform(-2.5, -1.75), .16 + .35 * m.R.random(), .04, far) for _ in range(26)]
    marigolds(m, 0, .04, -1.75, 4.4, .7, 14 if far else 90, .11)
    for i in range(12 if far else 44): a = math.pi * i / (11 if far else 43); m.ball(-1.75 * math.cos(a), 4.55 + 1.05 * math.sin(a), -.15, .26 if far else .19, [MARI, MARI2, MAGENTA, '#e8761a'][i % 4], 5, .08)
    return m
field('pl_cempa', ['#cf6408', '#d9730e', '#c85a08'], 910); field('pl_oro', ['#d99a14', '#e0a51e', '#cc8c10'], 911); field('pl_tercio', ['#8f1846', '#a02050', '#7c123c'], 912)
@thing('fi_pick', reach=520, foot=1, glow=[6, '#ffc070', .5, 1.4])
def pickers(far):      # two who cut the flowers, baskets heaped with them, a lantern for the evening
    m = V(913); figure(m, -.9, 0, .1, 1.0, '#f3ead8', skirt='#6a3f9a', shawl='#b0205c', hat='#e2cf9a', arms='hold', hold='flowers', turn=20, far=far); figure(m, 1.0, 0, .2, 1.04, '#2f8f8a', hat='#e2cf9a', arms='down', turn=-25, far=far)
    for x, z in ((-.1, -.5), (.55, .0), (1.8, -.2), (-1.7, .3)): m.lathe(x, 0, z, [(.26, 0), (.36, .34), (.38, .36)], 6 if far else 10, '#b88a4c'); m.ball(x, .38, z, .34, MARI, 6 if far else 9, .06, sy=.55); far or marigolds(m, x, .50, z, .5, .5, 14, .14)
    lantern(m, .15, .06, .3, 1.0, far); return m


@thing('fe_panteon', 24, 13, 1500, foot=1, glow=[16, '#ffb45c', 1.0, 1.4])
def panteon(far):
    """the churchyard on the evening the families keep it company: small white and painted tombs under marigolds and candles, a low wall behind, an arch of flowers for a gate"""
    m = V(914); m.quad((-12, .06, -6), (12, .06, -6), (12, .06, 6.5), (-12, .06, 6.5), '#a08a6a', both=True); m.box(0, -.6, 6.4, 24.4, 2.2, .4, '#f0e6d2'); [m.box(s * 12, -.6, 2.6, .4, 2.2, 7.8, '#f0e6d2') for s in (-1, 1)]; m.box(0, 1.6, 6.4, 24.6, .12, .56, '#c9705a')
    C = ['#f3ead8', '#7fb0c8', '#f0e6d2', '#e8a8a0', '#f3ead8', '#a8c8a0']
    for r, z in enumerate((-3.6, .2, 3.9)):
        for i in range(8):
            x = -10.4 + 2.9 * i + (.6 if r % 2 else 0) + m.R.uniform(-.2, .2)
            if r == 0 and i in (3, 4): continue
            c = C[(i * 2 + r) % 6]; m.box(x, 0, z, 1.0, .42, 1.9, c); m.box(x, .42, z, .84, .08, 1.7, tint(c, .92)); h = .9 + .5 * ((i + r) % 3) / 2; m.box(x, 0, z + 1.05, .86, h, .28, c); m.F(x - .22, x + .22, h * .55, h * .85, z + .90, '#6a5444')
            if (i + r) % 3 == 0: m.box(x, h, z + 1.05, .10, .62, .10, c); m.box(x, h + .34, z + 1.05, .42, .10, .10, c)
            else: m.lathe(x, h, z + 1.05, [(.40, 0), (.30, .22), (0, .34)], 5 if far else 9, c)
            m.ball(x, .50, z - .1, .36, [MARI, MARI2, MAGENTA][(i + r) % 3], 5, .07, sy=.45) if far else marigolds(m, x, .50, z, .8, 1.4, 18, .12)
            [candle(m, x + e, 0, z - 1.12, .16 + .14 * m.R.random(), .055 if far else .042, far) for e in (-.42, 0, .42)]; [candle(m, x + e, .50, z + .8, .14, .05 if far else .036, far) for e in (-.3, .3)]
    for i in range(12 if far else 44): a = math.pi * i / (11 if far else 43); m.ball(-1.7 * math.cos(a), 3.3 * max(0, math.sin(a)) ** .7, -5.6, .30 if far else .19, [MARI, MARI2, '#e8761a', MAGENTA][i % 4], 5, .08)
    for x, z, t, sk in ((-6.2, -1.8, '#1e1c20', '#6a3f9a'), (3.4, -1.7, '#d8327a', '#3a2a4a'), (7.6, 1.9, '#f3ead8', '#1e1c20'), (-2.0, 2.0, '#2f8f8a', '#5a2a3a'), (-8.8, 2.0, '#e8a12e', None)): figure(m, x, 0, z, 1.0, t, skirt=sk, shawl='#b0205c' if sk == '#1e1c20' else None, arms='hold', hold='candle', turn=m.R.uniform(-150, 150), far=far)
    return m


@thing('dm_vela', reach=900, foot=1, glow=[7, '#ffb45c', .9, .5])
def floats(far):      # little paper boats, each with a candle, let out on the old lake in the evening
    m = V(931)
    for i in range(5):
        a = i * 2.4; r = .35 + .42 * i; x, z = r * math.cos(a), r * math.sin(a); c = PAPER[i % len(PAPER)]; m.box(x, .0, z, .34, .10, .34, c, yaw=a); m.box(x, .10, z, .20, .30, .20, '#ffd9a0', yaw=a, glow=.95); far or m.box(x, .40, z, .24, .03, .24, c, yaw=a)
    return m


@thing('fe_meta', reach=1800, glow=[22, '#ffd09a', 1.0, 7])
def finisharch(far):      # the finish: a great arch of marigolds over road and pavements, cut paper under its crown, META in lamps above, a chequered line on the setts
    m = V(940); R0, TOP = 7.7, 12.4; n = 54 if far else 176
    for s in (-1, 1): m.box(s * R0, -.2, 0, 1.3, 1.1, 1.3, '#c2a688', gloss=CUT); m.box(s * R0, .9, 0, 1.46, .14, 1.46, PALE); [m.rod((s * R0 + e, .9, 0), (s * R0 + e, 5.2, 0), .07, .07, 4, '#7a5a3a') for e in (-.22, .22)]
    for i in range(n):
        a = i / (n - 1) * 2 - 1; s = 1 if a > 0 else -1; q = abs(a); x, y = (s * R0, 1.0 + (1 - q) / .36 * 5.4) if q > .64 else (R0 * math.sin(a / .64 * math.pi / 2), 6.4 + (TOP - 6.4) * math.cos(a / .64 * math.pi / 2)); r = .42 if far else .20 + .09 * m.R.random()
        for j in range(1 if far else 3): b = m.R.random() * 6.283; m.ball(x + math.cos(b) * .20 * (not far), y + math.sin(b) * .20 * (not far), 0 if far else (j - 1) * .24, r, [MARI, MARI2, '#e8761a', MARI, MAGENTA][m.R.integers(5)], 4 if far else 6, .09)
    m.box(0, TOP + .38, 0, 5.9, 1.52, .14, '#2a1a30'); F = {'M': ['10001', '11011', '10101', '10001', '10001'], 'E': ['11111', '10000', '11110', '10000', '11111'], 'T': ['11111', '00100', '00100', '00100', '00100'], 'A': ['01110', '10001', '11111', '10001', '10001']}
    for sd in (-1, 1):
        for k, ch in enumerate('META'):
            for r, line in enumerate(F[ch]):
                for c, v in enumerate(line):
                    if v == '1': x = sd * (-2.12 + k * 1.42 + (c - 2) * .24); m.box(x, TOP + 1.62 - r * .26, sd * .10, .19, .21, .05, '#ffc860', glow=.95)
    bunting(m, -5.9, 5.9, 10.6, 0, 8 if far else 11, .55, 1.15)
    for i in range(20):
        for j in range(3): m.quad((-4 + .4 * i, .030, -.6 + .4 * j), (-3.6 + .4 * i, .030, -.6 + .4 * j), (-3.6 + .4 * i, .030, -.2 + .4 * j), (-4 + .4 * i, .030, -.2 + .4 * j), '#f4efe6' if (i + j) % 2 else '#26222a', both=True)
    return m
@thing('st_farolito', reach=520, glow=[13, '#ffdcb8', .62, 3.7])
def farolito(far): return farol(far)      # the same lamp out of town: a weaker, whiter light, or the grass under it glares
def creeper(m, x, y, z, w, drop, far, cols=(MAGENTA, '#c83a7a', '#8a1f5a')):
    """bougainvillea that spills over a wall's top: leaves first, bracts thick over them, long trails here and there"""
    n = 7 if far else 95; tr = [m.R.uniform(-w / 2, w / 2) for _ in range(5)]
    for i in range(n):
        u = tr[i % 5] + m.R.normal() * w * .07 if i % 3 else m.R.uniform(-w / 2, w / 2); u = max(-w / 2, min(w / 2, u)); d = drop * m.R.random() ** (1.4 if i % 3 else 3); r = (.46 if far else .115) + .10 * m.R.random() * (1 - .6 * d / drop)
        m.ball(x + u, y + .16 - d + .22 * m.R.random() * (d < .3), z - .06 - .22 * m.R.random() * (1 - d / drop), r, tint(LEAF, m.R.uniform(.7, 1.2)) if i % 5 < 2 else tint(cols[i % 3], m.R.uniform(.85, 1.15)), 4 if not far else 5, .04 if i % 5 >= 2 else 0)
@thing('st_buga', 3.2, .6, 700, foot=1)
def buga(far):      # one that climbs a blank side wall from a tub
    m = V(944); m.lathe(0, 0, -.35, [(.34, 0), (.46, .5), (.48, .56)], 7 if far else 11, '#a85a36'); [m.rod((.06 * s, .4, -.3), (.25 * s, 2.6, -.08), .05, .03, 4, '#6a4a34') for s in (-1, 1)]
    for i in range(12 if far else 150):
        t = m.R.random() ** .8; y = 1.1 + 3.6 * t; w = .35 + 1.3 * math.sin(min(1, t * 1.25) * math.pi * .62); m.ball(m.R.normal() * w * .5, y, -.10 - .22 * m.R.random(), (.42 if far else .12) + .10 * m.R.random(), tint(LEAF, m.R.uniform(.65, 1.15)) if i % 5 < 2 else tint([MAGENTA, '#c83a7a', '#8a1f5a'][i % 3], m.R.uniform(.85, 1.15)), 5 if far else 4, .04 if i % 5 >= 2 else 0)
    return m
for _k, (_a, _b) in enumerate((('#d9780e', '#7a4a9a'), ('#8f1846', '#d99a14'))):
    @thing(f'jd_bed{_k}', 8.2, 3.6, 900, foot=1, glow=[6, '#ffc070', .45, .8])
    def bed(far, a=_a, b=_b, k=_k):      # a raised bed of the garden by the dam: cut stone round it, hedges of flowers, clipped globes, an agave, a candle at each corner
        m = V(950 + k); m.box(0, -.8, 1.8, 8.2, 1.25, 3.6, '#c2a688', 0, 0, CUT); m.box(0, .45, 1.8, 8.4, .10, 3.8, PALE); m.quad((3.9, .57, .2), (-3.9, .57, .2), (-3.9, .57, 3.4), (3.9, .57, 3.4), '#5a4630', both=True)
        for z, c, h in ((.55, a, .34), (1.35, b, .46), (3.0, a, .55)):
            for i in range(9 if far else 74): m.ball(m.R.uniform(-3.75, 3.75), .60 + h * (.35 + .65 * m.R.random()), z + m.R.normal() * .15, (.30 if far else .10) + .05 * m.R.random(), tint(LEAF, m.R.uniform(.7, 1.1)) if i % 3 == 0 else tint(c, m.R.uniform(.85, 1.15)), 5 if far else 4, .03)
        for x in (-2.7, 0, 2.7): m.ball(x, 1.35, 2.25, .66, '#4a6a32', 7 if far else 12); far or [m.ball(x + .62 * math.cos(q) * math.cos(e), 1.35 + .62 * math.sin(e), 2.25 + .62 * math.sin(q) * math.cos(e), .13, tint('#54783a', m.R.uniform(.75, 1.2)), 4) for q, e in ((m.R.random() * 6.283, m.R.uniform(-.6, 1.5)) for _ in range(34))]
        [lantern(m, x, .55, .32, .9, far) for x in (-3.8, 3.8)]; return m
@thing('jd_steps', 5.0, 4.2, 900, foot=1, glow=[7, '#ffc070', .6, 1.6])
def gardensteps(far):      # between two beds: a stone stair up to the upper walk, urns on its piers, a bench beside
    m = V(953); [m.box(0, -.8, .4 + .42 * i, 3.4, .8 + .15 * (i + 1), .44, tint('#c9b394', .94 + .06 * (i % 2)), 0, 0, CUT) for i in range(8)]
    for s in (-1, 1): m.box(s * 2.05, -.8, 2.0, .62, 2.1, 3.9, '#c2a688', 0, 0, CUT); m.box(s * 2.05, 1.3, 2.0, .78, .12, 4.0, PALE); m.lathe(s * 2.05, 1.42, .45, [(.18, 0), (.10, .12), (.34, .42), (.38, .62), (.30, .66)], 7 if far else 12, '#c9886a'); marigolds(m, s * 2.05, 2.12, .45, .6, .6, 5 if far else 26, .26); lantern(m, s * 2.05, 1.42, 3.6, 1.0, far)
    return m
@thing('st_tapia', 6, .8, 1200, foot=1)
def gardenwall(far):      # a garden wall between two houses: limewash, a tiled cap, bougainvillea and trees looking over it
    m = V(942); m.paint(lambda: m.box(0, -1.2, .3, 6.04, 3.9, .4, '#ffffff')); m.box(0, -1.2, .3, 6.08, 1.7, .5, CANT2, 0, 0, CUT); m.box(0, 2.7, .3, 6.1, .16, .62, '#b8603c')
    creeper(m, 0, 2.9, .02, 5.8, 1.5, far)
    for x in (-1.9, 1.6): m.rod((x, 0, 1.6), (x + .2, 3.4, 1.7), .10, .07, 5, '#6a4a34'); [m.ball(x + m.R.normal() * .62, 4.0 + m.R.normal() * .42, 1.7 + m.R.normal() * .45, (.75 if far else .30) + .2 * m.R.random(), tint(LEAF, m.R.uniform(.62, 1.18)), 5) for _ in range(3 if far else 22)]
    return m
@thing('gs_callejon', 4.6, 15, 900, glow=[10, '#ffc888', 1.0, 3.2])
def alley(far):      # a stepped alley up between two houses: lamps on wires, pots, two balconies that nearly touch, a small altar at its end
    m = V(943); n = 12
    for i in range(n): z = 1.15 * i; m.box(0, -2.5, z + .6, 4.7, 2.5 + .24 * i + .02, 1.2, tint('#a89680', .94 + .05 * (i % 3)), 0, 0, CUT)
    m.paint(lambda: m.box(0, 0, 14.2, 4.8, 9.2, .5, '#ffffff')); m.F(-.75, .75, 2.75, 5.0, 13.88, '#5a3422'); m.F(-.6, .6, 5.9, 7.4, 13.88, GLOW_, .85)
    for z, y in ((2.4, 5.4), (6.0, 6.0), (9.6, 6.6)): m.rod((-2.2, y + .3, z), (2.2, y + .3, z), .012, .012, 3, '#2a2622'); [m.ball(x, y, z, .10, '#ffb75a', 4 if far else 6, .95) for x in np.linspace(-1.7, 1.7, 5)]
    for i, z in enumerate((.8, 3.4, 5.6, 8.0, 10.4, 12.2)): s = 1 if i % 2 else -1; h = .24 * int(z / 1.15) + .02; m.lathe(s * 1.85, h, z, [(.18, 0), (.26, .4)], 6, '#a85a36'); far and m.ball(s * 1.85, h + .6, z, .32, [MARI, MAGENTA][i % 2], 5, .05); far or marigolds(m, s * 1.85, h + .45, z, .5, .5, 14, .22)
    for s in (-1, 1): m.turned(lambda: (balc(m, 0, 0, 2.4, far, 1.0), figure(m, 0, .02, -.55, 1.0, ['#d8327a', '#f3ead8'][s > 0], skirt='#3a2a5a' if s < 0 else None, arms='hold', hold='flowers' if s < 0 else None, far=far)), s * 2.25, 4.4, 90 * s, 4.1)
    marigolds(m, 0, 2.7, 13.2, 1.6, .8, 6 if far else 26, .2); [candle(m, x, 2.66, 12.9, .3, .045, far) for x in (-.7, -.35, 0, .35, .7)]; return m
