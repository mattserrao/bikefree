"""The larger things: the pits and the stands as they are today, shut on a Sunday in October; the old scoreboard; the farm with its brick lattices; the little temple; ruins at the banking. [monza, 28 Dec 2026]"""
import math
import numpy as np
from circuit import parts
from .forms import *
IVY = ['#5a6a2c', '#6e7a34', '#7c4030', '#8a5a34', '#7a5a28']


def ivy(m, x0, x1, y0, y1, z, n, seed=4, side=0):
    """creeper on a face: overlapping leaves of five colours"""
    R = np.random.default_rng(seed)
    for i in range(int(n * 1.7)):
        x, y, r = R.uniform(x0, x1), y0 + (y1 - y0) * R.random() ** 1.5, R.uniform(.07, .17); a = R.uniform(0, 6.28); P = [(x + r * math.cos(a + t) * (1, .7, 1, .6, .9)[j], y + r * math.sin(a + t) * (1, .7, 1, .6, .9)[j]) for j, t in enumerate(np.linspace(0, 5.03, 5))]; m.poly(P, z - .04 - .05 * R.random(), IVY[int(R.integers(5))])
@thing('bd_pit', 9.0, 14, 1500, glow=[9, '#ffe2b8', .8, 3.4])
def pit(far, k=0):
    """one bay of the pit building, 9 m: a garage behind a shutter (some stand half open, a lamp on inside), a glass storey, a terrace under a white wing"""
    m = M(20); w = 9.0; W, S = '#ece6da', ('#4a7a5c', '#d8d2c4', '#a83a30')[k % 3]; m.hut(-w / 2, w / 2, 0, 13, 4.3, W)
    for s in (-1, 1): m.box(s * 4.35, 0, -.12, .3, 4.3, .3, '#c8c0b0')
    up = (0, 1.5, 0, 2.4)[k % 4]; m.F(-4.1, 4.1, 0, 3.4, .5 - .52, '#3a3e44' if not up else '#e8a858', 0 if not up else .26)
    for i in range(3 if far else 11): h = (3.4 - up) / (3 if far else 11); m.box(0, up + h * i, -.06, 8.2, h * .92, .05, tint(S, 1.0 - .05 * (i % 2)))
    if up and not far: m.cycle(-1.4, 0, -.35, '#c8a040'); m.box(2.4, 0, -.3, 1.4, .8, .5, '#5a4a3c'); m.person(.7, 0, -.55, '#5a6a80', '#33363c', yaw=30)
    m.box(0, 3.4, -.15, w, .9, .25, tint(S, .95)); far or m.text(str(12 + 3 * k), -3.7, 3.55, -.29, .55, '#f4eee0')
    m.F(-w / 2, w / 2, 4.3, 7.4, .6, '#54707c', .10, .75); [m.F(-4.44 + 1.5 * i, -3.06 + 1.5 * i, 4.4, 7.3, .57, '#d9b27c', .34) for i in ((0, 1, 3), (2, 3, 5), (1, 4), (0, 2, 4, 5))[k % 4]]; [m.box(-4.5 + 1.5 * i, 4.3, .55, .09, 3.1, .12, '#e4ded2') for i in range(7)]; m.box(0, 4.25, -.5, w, .18, 1.6, W); m.box(0, 7.4, -.2, w, .22, 2.0, W)
    for y in (4.45, 7.62): m.box(0, y + .85, -1.12, w, .06, .06, '#b8bcc0'); far or [m.box(-4.5 + .75 * i, y, -1.12, .035, .88, .035, '#b8bcc0') for i in range(12)]
    m.F(-w / 2, w / 2, 7.6, 10.0, 3.2, '#46606c', .05, .7); m.box(0, 10.0, 2.6, w, .30, 9.0, '#f4f0e6'); m.quad((w / 2, 9.98, -1.8), (-w / 2, 9.98, -1.8), (-w / 2, 9.98, 6.8), (w / 2, 9.98, 6.8), '#d8d2c4', .14, both=True); [m.rod((x, 7.6, -1.0), (x * .92, 10.0, -1.5), .06, .06, 5, '#e4ded2') for x in (-3.6, 3.6)]; return m
for _k in range(4): THINGS[f'bd_pit{_k}'] = (lambda k: lambda far: pit(far, k))(_k); REACH[f'bd_pit{_k}'] = 2600; FOOT[f'bd_pit{_k}'] = 0; SIZE[f'bd_pit{_k}'] = (9.0, 14); GLOW[f'bd_pit{_k}'] = GLOW['bd_pit']
for _d in (THINGS, REACH, FOOT, SIZE, GLOW): _d.pop('bd_pit')
def _stand(cols):
    def f(far): m = M(21); parts.stand(m, far, seats=cols, frame='#b0aa9c', roof='#f2eee4', back='#d8d0c0', high=True); return m
    return f
for _n, _c in (('g', ('#3f7a56', '#4a8a62')), ('w', ('#ece6d8', '#ddd6c6')), ('r', ('#b03a30', '#c24a3c'))): THINGS['bd_stand' + _n] = _stand(_c); REACH['bd_stand' + _n] = 2400; FOOT['bd_stand' + _n] = 0; SIZE['bd_stand' + _n] = (12.0, 8.6)
@thing('bd_gantry', 14.5, 1.2, 900)
def gantry(far):
    """the start: two white masts and a beam with the place's name"""
    m = M(22)
    for s in (-1, 1): x = s * 7.4; [m.box(x + a, 0, b, .13, 7.6, .13, '#e8e4da') for a in (-.35, .35) for b in (-.35, .35)]; [m.box(x, .6 + .95 * i, 0, .8, .07, .8, '#d0ccc0') for i in range(0 if far else 8)]
    m.box(0, 6.1, 0, 15.6, 1.5, .8, '#f4f0e6'); m.box(0, 6.0, 0, 15.7, .12, .9, '#3f7a56'); m.box(0, 7.6, 0, 15.7, .12, .9, '#b03a30'); m.text('MONZA', 0, 6.42, -.42, .92, '#2c3a34'); m.text('MONZA', 0, 6.42, .42, .92, '#2c3a34', back=True)
    for i in range(5): m.lathe(-2 + i, 5.72, -.2, [(.16, 0), (.18, .20), (.02, .22)], 8, '#30343a')
    return m
@thing('bd_score', 9.0, 4.0, 2200, glow=[16, '#ffdca8', .5, 6])
def score(far):
    """the old scoreboard: a tall slab of concrete with rows of hand-hung numbers, some of them gone; swifts' nests and creeper"""
    m = M(23); H = 27; m.box(0, 0, 0, 1.7, H, 2.2, '#b4aa98'); m.box(0, 0, .2, 6.4, 1.1, 5.0, '#a89f8e'); m.box(0, H, 0, 2.3, .4, 2.8, '#a09684')
    for f in (0, 1):
        def side():
            for r in range(10):
                y = 5.2 + 2.0 * r
                for s in (-1, 1):
                    m.box(s * 2.15, y, -.2, 2.6, 1.7, .30, '#26302c'); m.box(s * 2.15, y - .10, -.2, 2.75, .10, .42, '#8c8474'); t = ('4 1922 7 16 30 2 11 44 9 25'.split() + '61 8 13 5 27 3 18 6 52 10'.split())[(r + 10 * (s > 0) + 5 * f) % 20]
                    if (r * 3 + s + f) % 7 != 0: far or m.text(t[:2], s * 2.15 + .55, y + .42, -.37, .95, '#efe8d4', glow=.04); far or m.text(t[-1], s * 2.15 - .75, y + .42, -.37, .95, '#e0b050', glow=.04); far and m.box(s * 2.15, y + .5, -.36, 1.7, .75, .02, '#a8a28e')
        m.turned(side, 0, 0, 180 * f)
    m.box(0, 25.3, -1.12, 1.5, 1.5, .1, '#f0ead8'); m.lathe(0, 26.05, -1.19, [(.62, 0), (.60, .03), (.01, .03)], 16, '#f8f4e8', .35, axis=(0, 0, -1)); m.rod((0, 26.05, -1.24), (0, 26.5, -1.24), .03, .03, 4, '#23262a'); m.rod((0, 26.05, -1.24), (.30, 25.9, -1.24), .03, .03, 4, '#23262a'); ivy(m, -.85, .85, 0, 9, -1.1, 30 if far else 230); return m
@thing('bd_cascina', 34, 18, 1500, glow=[15, '#ffc078', .8, 3])
def cascina(far):
    """a Lombard farm: the house in faded ochre with green shutters, the barn with its brick pillars and lattices, a loggia between them"""
    m = M(24); W = '#dcb878'; x0, x1 = -16, -1; m.hut(x0, x1, 0, 8, 6.6, W); m.roof(x0, x1, 0, 8, 6.6, 2.3, .7, hip=3.2, rows=9); m.box((x0 + x1) / 2, 3.2, -.05, x1 - x0, .16, .12, '#e8cc94')
    for i in range(5):
        x = x0 + 1.7 + 2.9 * i; lit = .75 if i in (1, 3) else 0
        for y, h in ((.95, 1.5), (4.15, 1.45)):
            if y < 2 and i == 2: m.F(x - .7, x + .7, 0, 2.5, -.03, '#5a4030'); m.box(x, 2.5, -.1, 1.8, .2, .2, STONE); continue
            m.F(x - .5, x + .5, y, y + h, -.03, LIT if lit and y < 2 or (i == 4 and y > 2) else '#34444c', lit if y < 2 else (.7 if i == 4 else 0), .4); m.box(x, y - .12, -.08, 1.25, .12, .2, STONE)
            for s in (-1, 1): m.box(x + s * .82, y, -.07, .58, h, .06, '#4a6a4c')
    for x in (-12.4, -4.6): m.box(x, 8.0, 4.6, .8, 1.9, .8, BRICK); m.box(x, 9.9, 4.6, 1.0, .12, 1.0, TILE)
    # the barn: pillars of brick, lattice above, hay behind
    a, b = 0, 16; B = '#97674f'; m.roof(a, b, -.4, 9, 6.0, 2.6, .7, rows=9, gable=B); m.quad((b, 0, 8.6), (a, 0, 8.6), (a, 6, 8.6), (b, 6, 8.6), '#7a4a34'); m.quad((a, 0, 0), (a, 0, 9), (a, 6, 9), (a, 6, 0), B, both=True); m.quad((b, 0, 9), (b, 0, 0), (b, 6, 0), (b, 6, 9), B, both=True); m.quad((b, .02, 0), (a, .02, 0), (a, .02, 8.6), (b, .02, 8.6), '#8c7454')
    for i in range(5):
        x = a + .5 + 3.75 * i; m.box(x, 0, 0, .95, 6.0, .95, tint(B, .95 + .06 * (i % 2))); m.box(x, 0, 0, 1.15, .5, 1.15, STONE)
        if i < 4:
            c = x + 1.875
            if i in (0, 3):
                for r in range(4 if far else 9):
                    for q in range(3 if far else 7): (r + q) % 2 or m.box(x + .55 + (2.7 / (3 if far else 7)) * (q + .5), 2.9 + r * (3.0 / (4 if far else 9)), 0, 2.7 / (3 if far else 7) * .98, 3.0 / (4 if far else 9) * .98, .3, tint(B, .9 + .12 * ((r * 3 + q) % 3) / 2))
            else: [m.box(c - .9 + 1.0 * (j % 3) * .9, .02 + 1.05 * (j // 3), 3.2 + .3 * (j % 2), .95, 1.0, 1.6, ('#c8a458', '#b8944a')[j % 2]) for j in range(8)]
    m.box(8, 5.9, 0, 16, .35, .5, tint(WOOD, .8)); m.lathe(-17.6, 0, -2.2, [(.9, 0), (.9, .8), (.75, .8), (.7, .3), (.01, .3)], 8 if far else 14, STONE); m.lathe(-17.6, .55, -2.2, [(.72, 0), (.01, .01)], 8, '#4a6468', gloss=.8); ivy(m, -16, -12.5, 0, 6, 0, 30 if far else 230, 8); return m
@thing('bd_shed', 9.0, 5.5, 900, glow=[12, '#ffc684', .9, 2.8])
def shed(far):
    """an open cart shed; the old car stands in it"""
    m = M(25); B = '#946650'; m.roof(-4.5, 4.5, 0, 5.4, 3.2, 1.5, .6, rows=7, gable=B); m.quad((4.4, 0, 5.2), (-4.4, 0, 5.2), (-4.4, 3.3, 5.2), (4.4, 3.3, 5.2), '#c08c5c', .22); [m.quad((x, 0, a), (x, 0, b), (x, 3.3, b), (x, 3.3, a), '#a8704a', .14, both=True) for x, a, b in ((-4.4, 0, 5.2), (4.4, 5.2, 0))]; m.quad((4.4, .04, -.2), (-4.4, .04, -.2), (-4.4, .04, 5.2), (4.4, .04, 5.2), '#a89478', .10)
    for x in (-4.3, 4.3): m.box(x, 0, 0, .55, 3.2, .55, B)
    m.box(0, 3.0, 0, 9, .28, .35, tint(WOOD, .75)); m.rod((0, 3.2, 2.2), (0, 2.75, 2.2), .012, .012, 3, IRON); m.lathe(0, 2.5, 2.2, [(.26, 0), (.12, .16), (.03, .26)], 8, '#3c6a54'); m.ball(0, 2.48, 2.2, .09, '#fff0cc', 6, 1.0)
    for i in range(0 if far else 6): m.box(-3.9 + .55 * i, 1.9 + .08 * (i % 3), 5.05, .05, .7, .05, '#4a4e52')
    m.box(2.9, 2.0, 5.0, 1.6, .06, .3, WOOD); [m.lathe(2.3 + .3 * i, 2.06, 5.0, [(.09, 0), (.09, .22), (.03, .28)], 6, ('#c83c34', '#3f7a56', '#e8c060', '#4a6a8c')[i]) for i in range(4)]; return m
@thing('bd_temple', 10, 10, 1500, glow=[14, '#ffd8a0', .5, 1.6])
def temple(far):
    """a round temple on three steps, as princes set them in their parks"""
    m = M(26); n = 14 if far else 28; S = '#e8dfcc'
    for i in range(3): m.lathe(0, .22 * i, 0, [(5.0 - .42 * i, -.6 if not i else 0), (5.0 - .42 * i, .22), (.01, .22)], n, tint(S, .9 + .05 * i))
    for i in range(10):
        a = 6.2832 * i / 10; x, z = 3.5 * math.cos(a), 3.5 * math.sin(a); m.lathe(x, .66, z, [(.42, 0), (.42, .16), (.34, .22), (.31, .4), (.27, 4.0), (.40, 4.2), (.44, 4.36)], 7 if far else 12, S)
    m.lathe(0, 5.0, 0, [(3.95, 0), (4.0, .5), (4.15, .56), (4.15, .74), (3.7, .86), (3.4, 1.6), (2.4, 2.6), (1.0, 3.15), (.35, 3.25), (.30, 3.7), (.02, 3.95)], n, S); m.lathe(0, 5.0, 0, [(3.05, .02), (3.95, 0)], n, tint(S, .8), .10)
    m.lathe(0, .66, 0, [(.7, 0), (.7, .9), (.85, 1.0), (.01, 1.0)], 10, tint(S, .92)); m.lathe(0, 1.66, 0, [(.24, 0), (.30, .7), (.22, 1.1), (.30, 1.4), (.10, 1.6)], 9, '#d8d0bc'); m.ball(0, 3.42, 0, .20, '#d8d0bc', 8); return m
@thing('bd_stable', 36, 9, 1500, glow=[14, '#ffc684', .8, 2.4])
def stable(far):
    """the royal stables: a long low house of rose and ochre, seven arches with their doors open on lamplight, a clock over the middle one"""
    m = M(29); W = '#d8a878'; m.hut(-18, 18, 0, 9, 5.0, W); m.roof(-18, 18, 0, 9, 5.0, 2.2, .7, hip=3.0, rows=9); m.box(0, 0, -.06, 36, .7, .14, STONE); m.box(0, 4.7, -.10, 36.2, .26, .24, '#ecd8b0'); m.hut(-3.2, 3.2, -.9, 4.5, 7.2, '#e2b888'); m.roof(-3.2, 3.2, -.9, 4.5, 7.2, 1.7, .5, rows=5)
    for i in range(7):
        x = -15 + 5 * i; z = -.96 if i == 3 else -.05; w, y = (1.7, 3.2) if i == 3 else (1.25, 2.5); arc = [(x + w * math.cos(a), y + w * math.sin(a)) for a in np.linspace(0, math.pi, 7 if far else 13)]
        rim = [(x + (w + .24) * math.cos(a), y + (w + .24) * math.sin(a)) for a in np.linspace(0, math.pi, 7 if far else 13)]; m.poly([(x + w + .24, 0)] + rim + [(x - w - .24, 0)], z, '#ecd8b0'); m.poly([(x + w, 0)] + arc + [(x - w, 0)], z - .03, '#c88a48' if i % 2 else '#4a3a2c', .30 if i % 2 else 0)
        if not far and i != 3: [m.box(x + s * (w + .62), 0, z - .30, .10, 2.4, .8, '#4a6a4c') for s in (-1, 1)]
        i == 3 or (m.F(x - .55, x + .55, 3.98, 4.5, z - .02, '#34444c'), None)
    m.lathe(0, 6.05, -.98, [(.62, 0), (.58, .05), (.01, .05)], 18, '#f4eedc', .25, axis=(0, 0, -1)); m.rod((0, 6.05, -1.06), (0, 6.42, -1.06), .03, .03, 4, '#23262a'); m.rod((0, 6.05, -1.06), (.26, 5.95, -1.06), .03, .03, 4, '#23262a'); m.box(0, 8.5, 1.8, 1.5, 1.5, 1.5, '#e2b888'); m.roof(-.75, .75, 1.05, 2.55, 10.0, .8, .25, rows=2)
    for x in (-9.9, 9.9): m.box(x, 0, -1.6, 2.2, .55, .7, STONE); m.box(x, .5, -1.6, 1.9, .06, .45, '#4a6468')
    return m
@thing('bd_fountain', 9, 9, 1000, glow=[9, '#ffd8a0', .4, 1.4])
def fountain(far):
    """an old garden fountain: a round basin, a stem with two bowls, water running over their rims"""
    m = M(30); n = 16 if far else 30; S = '#cfc4ac'; m.lathe(0, 0, 0, [(4.4, -.5), (4.4, .18), (3.9, .18), (3.8, .75), (4.0, .82), (4.0, .95), (3.45, .95), (3.4, .60), (.01, .60)], n, S); m.lathe(0, .62, 0, [(3.38, 0), (.01, .01)], n, '#50747c', .05, .9)
    m.lathe(0, .6, 0, [(.7, 0), (.5, .3), (.34, 1.2), (.5, 1.5), (1.9, 1.95), (1.95, 2.08), (1.7, 2.06), (.3, 1.9), (.24, 2.8), (.95, 3.15), (.98, 3.25), (.2, 3.12), (.13, 3.6), (.02, 3.9)], n, S)
    for r, y0, y1, k in ((1.92, 2.6, .7, 26), (.96, 3.8, 2.7, 16)):
        for i in range(k if not far else k // 2): a = 6.283 * i / (k if not far else k // 2); m.rod((r * math.cos(a), y0, r * math.sin(a)), ((r + .28) * math.cos(a), y1, (r + .28) * math.sin(a)), .012, .03, 3, '#c4d8de')
    return m
@thing('bd_ruin', 24, 9, 1200)
def ruin(far):
    """the old concrete steps where thousands once stood; now moss, young birches and leaves"""
    m = M(27); R = m.R; C = '#a39a88'
    for r in range(8):
        for i in range(4 if far else 8):
            w = 24 / (4 if far else 8); x = -12 + w * (i + .5)
            if r > 5 and (i * 7 + r) % 5 == 0: continue
            q = float(R.uniform(.82, 1.08)); m.box(x, -.4, 1.05 * r + .5, w * .985, .42 * (r + 1) + .4, 1.06, tint(C, q)); m.quad((x + w / 2, .42 * (r + 1) + .012, 1.05 * r), (x - w / 2, .42 * (r + 1) + .012, 1.05 * r), (x - w / 2, .42 * (r + 1) + .012, 1.05 * r + .42), (x + w / 2, .42 * (r + 1) + .012, 1.05 * r + .42), tint(['#6a7434', '#8a6a34', '#a07a3c'][int(R.integers(3))], q))
    m.quad((-12, 0, 8.9), (12, 0, 8.9), (12, 3.4, 8.9), (-12, 3.4, 8.9), tint(C, .8)); [m.box(x, 3.0, 8.4, .5, 2.6 + (x > 0) * 1.2, .5, tint(C, .9)) for x in (-11, -4, 4, 11)]; m.box(7.5, 6.7, 6.6, 9.5, .28, 4.6, tint(C, .95)); ivy(m, -12, 12, .02, .38, 0, 14 if far else 60, 11); [ivy(m, x - 1.6, x + 1.6, .42 * r + .02, .42 * (r + 1) - .02, 1.05 * r - .03, 6 if far else 16, 12 + r) for r, x in ((1, -9), (2, -10), (3, -9.5), (1, 10), (2, 9.4), (4, -10.6), (3, 10.8))]; return m
@thing('bd_hut', 4.4, 4.0, 900, glow=[10, '#ffc88c', .7, 4])
def hut(far):
    """the timekeepers' cabin on four legs beside the banking, long shut; a swallow's flight above the rail"""
    m = M(28); C = '#b0a693'; [m.box(x, -.6, z, .35, 3.6, .35, tint(C, .9)) for x in (-1.8, 1.8) for z in (.3, 3.4)]; m.box(0, 2.9, 1.85, 4.4, .25, 4.1, C); m.hut(-2.0, 2.0, 0, 3.6, 2.5, '#c8bca4', 3.15 + .6); m.box(0, 5.9, 1.8, 5.2, .22, 5.0, tint(C, .95))
    m.F(-1.7, 1.7, 4.2, 5.3, -.04, '#2f3c42', 0, .6); [m.box(-1.7 + 1.13 * i, 4.2, -.07, .08, 1.1, .07, '#d8ceb8') for i in range(4)]; far or m.text('CRONO', 0, 5.42, -.05, .34, '#8c3a2c'); m.rod((1.9, 0, -.3), (1.9, 3.1, .1), .04, .04, 4, IRON); m.rod((1.4, 0, -.3), (1.4, 3.1, .1), .04, .04, 4, IRON); [m.box(1.65, .3 + .4 * i, -.26 + .05 * i, .5, .04, .04, IRON) for i in range(0 if far else 7)]; ivy(m, -2.0, -1.6, 0, 3.4, .10, 10 if far else 44, 14); ivy(m, 1.6, 2.0, 0, 3.0, .10, 8 if far else 30, 15); ivy(m, -2.0, -.6, 3.2, 4.1, -.03, 8 if far else 40, 16); return m
@thing('bd_gate', 12, 1.4, 700)
def gate(far):
    """brick gate posts with stone balls and a piece of the park's long wall"""
    m = M(29); B = '#9a6a54'
    for s in (-1, 1): m.box(s * 3.0, -.3, 0, 1.1, 4.0, 1.1, B); m.box(s * 3.0, 3.7, 0, 1.4, .22, 1.4, STONE); m.ball(s * 3.0, 4.28, 0, .38, STONE, 7 if far else 12); m.box(s * 5.6, -.3, .1, 4.1, 2.5, .5, tint('#c89c70', .95)); m.box(s * 5.6, 2.2, .1, 4.2, .16, .75, TILE); [m.box(s * (2.35 - .22 * i), .15, .35 * i * .3, .035, 2.5 - .05 * i, .035, IRON) for i in range(0 if far else 9)]
    return m
@thing('bd_bridge', 16, .5, 700)
def bridge(far):
    """one side of the little canal bridge: a brick arch and its parapet with stone on top, 16 m; it looks out over the water"""
    m = M(30); B = '#97674f'; m.box(0, 0, .25, 16, 1.0, .42, B); m.box(0, 1.0, .25, 16.2, .16, .62, STONE); [m.box(s * 8.0, -.2, .25, .8, 1.6, .8, B) or m.box(s * 8.0, 1.4, .25, 1.0, .18, 1.0, STONE) for s in (-1, 1)]
    P = [(-4.2 + 8.4 * i / 12, -2.6 + 2.0 * math.sin(math.pi * i / 12)) for i in range(13)]
    for (a, b), (c, d) in zip(P, P[1:]): m.quad((c, d, 0), (a, b, 0), (a, .05, 0), (c, .05, 0), tint(B, .92)); m.quad((a, b, 0), (c, d, 0), (c, d, 3), (a, b, 3), tint(B, .6), both=True)
    for s in (-1, 1): m.quad(*[(x, y, 0) for x, y in ([(-4.2, -3.2), (-8, -3.2), (-8, .05), (-4.2, .05)] if s < 0 else [(8, -3.2), (4.2, -3.2), (4.2, .05), (8, .05)])], tint(B, .92))
    return m
