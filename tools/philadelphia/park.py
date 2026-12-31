"""What lines the Parkway and the river: bare winter trees, flags on their poles, old lamps, benches, the pale palaces, plain blocks of flats. [philadelphia, 30 Dec 2026]"""
from .forms import *
BARK = '#5a4d42'
def bare(name, seed, H, spread, col=BARK, white=0):
    @thing(f'tr_{name}', reach=1500, foot=1)
    def f(far):
        m = V(5000 + seed); R = m.R
        def limb(p, d, L, r, k):
            d = d / np.linalg.norm(d); q = p + d * L; m.rod(tuple(p), tuple(q), r, r * .62, 3 if far or k > 1 else 6, tint(col, .9 + .1 * k + .1 * R.random()))
            if k >= (2 if far else 4): return
            n = (3 if k else 4) if not far else 3
            for i in range(n): a = R.uniform(0, 6.28) if k else i * 6.28 / n + R.uniform(-.4, .4); s = np.array((math.cos(a), 0, math.sin(a))); e = d * .8 + s * spread * R.uniform(.55, 1.05) + np.array((0, .25, 0)); limb(p + d * L * (1 - .28 * i / n), e, L * R.uniform(.55, .76), r * .55, k + 1)
        limb(np.zeros(3), np.array((R.uniform(-.05, .05), 1, R.uniform(-.05, .05))), H * .34, H * .020, 0); return m
bare('oak', 1, 13, .75); bare('plane', 2, 15, .62, '#8a8272'); bare('elm', 3, 14, .9); bare('small', 4, 8, .8)
@thing('tr_pine', reach=1600, foot=1)
def pine(far):
    """a dark evergreen, broad to the ground"""
    m = V(5010); m.rod((0, 0, 0), (0, 3, 0), .28, .2, 5, BARK); n = 7 if far else 12
    for i in range(4 if far else 9): t = i / (4 if far else 9); y = .8 + 13 * t; r = 3.9 * (1 - t) ** .8 + .3; m.lathe(0, y, 0, [(r, 0), (r * .55, 1.3), (.1, 3.4 * (1 - t * .5))], n, tint(['#33493a', '#3b5241'][i % 2], .85 + .3 * m.R.random())); far or i % 2 or m.lathe(.12, y + .10, .1, [(r * .70, .72), (r * .52, 1.38), (.08, 3.3 * (1 - t * .5))], n, '#c4ced8')
    return m
FLAGS = [('#c8202c', '#f0ece0', '#2a3f7a', 'v'), ('#1f6a3f', '#f0ece0', '#c8302a', 'v'), ('#2a4f9a', '#f0ece0', '#2a4f9a', 'v'), ('#c8202c', '#f0ece0', '#c8202c', 'h'), ('#2a4f9a', '#e8c32a', '#2a4f9a', 'h'), ('#f0ece0', '#c8202c', '#f0ece0', 'h')]
def flag(i):
    @thing(f'st_flag{i}', reach=900, foot=1)
    def f(far):
        """a flag on a tall pole, streaming along the road"""
        m = V(5020 + i); a, b, c, way = FLAGS[i]; H = 9.5; m.rod((0, 0, 0), (0, H, 0), .07, .04, 4 if far else 7, '#c9c6bc'); m.ball(0, H + .08, 0, .11, '#d8b04a', 5); W, D = 2.9, 1.8; n = 3 if far else 9; X = lambda t: (.22 * math.sin(t * 7 + i) * t, H - .15 - .5 * t * t, W * t)
        for j in range(n):
            for k in range(3):
                t0, t1 = j / n, (j + 1) / n; p, q = X(t0), X(t1); y0, y1 = -D * k / 3, -D * (k + 1) / 3; col = (a, b, c)[k] if way == 'h' else (a, b, c)[min(2, int((j + .5) / n * 3))]; s = 1 + .16 * math.cos(t0 * 7 + i); m.quad((p[0], p[1] + y0, p[2]), (q[0], q[1] + y0, q[2]), (q[0], q[1] + y1, q[2]), (p[0], p[1] + y1, p[2]), tint(col, s), both=True)
        return m
for _i in range(len(FLAGS)): flag(_i)
@thing('st_bench', reach=300, foot=1)
def bench(far): m = V(5040); [m.box(0, .42, z, 1.7, .04, .11, '#4a5a48') for z in (-.16, 0, .16)]; [m.box(0, y, .24, 1.7, .11, .04, '#4a5a48') for y in (.58, .75)]; [m.box(s * .7, 0, .02, .06, .44, .44, '#2a2d2f') for s in (-1, 1)]; m.box(.1, .465, 0, 1.2, .02, .3, SNOW); return m
def palace(name, W, D, H, n, seed, attic=True):
    @thing(f'pa_{name}', W, D, 2600, foot=0)
    def f(far):
        """a pale palace of the twenties: an arcaded base, tall columns between the windows, a balustrade"""
        m = V(5050 + seed); c, c2 = '#d9cfba', '#c6bba4'; a, b = -W / 2, W / 2; g = H * .28
        m.quad((b, 0, D), (b, 0, 0), (b, H, 0), (b, H, D), c2); m.quad((a, 0, 0), (a, 0, D), (a, H, D), (a, H, 0), c2); m.quad((a, 0, D), (b, 0, D), (b, H, D), (a, H, D), c2); m.quad((b, H, 0), (a, H, 0), (a, H, D), (b, H, D), '#b8b4aa'); m.F(a, b, 0, g, 0, tint(c2, .96)); m.F(a, b, g, H, .9, tint(c, .86)); m.quad((b, g, 0), (a, g, 0), (a, g, .9), (b, g, .9), c); m.quad((b, H - 2.6, 0), (a, H - 2.6, 0), (a, H - 2.6, .9), (b, H - 2.6, .9), tint(c, .6), both=True); m.F(a, b, H - 2.6, H, 0, c)
        w = W / n
        for i in range(n):
            x = a + w * (i + .5); k = i < n * .16 or i >= n * .84
            m.F(x - w * .24, x + w * .24, .8, g * .78, -.04, '#39464e', 0, .4); far or m.poly([(x + w * .24 * math.cos(t), g * .78 + w * .24 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], -.04, '#39464e')
            m.F(x - w * .22, x + w * .22, g + .8, g + (H - g) * .42, .85, '#43525c', 0, .5); m.F(x - w * .22, x + w * .22, g + (H - g) * .5, H - 3.6, .85, '#43525c', 0, .5)
            if k: m.box(a + w * i + .4, g, .35, .8, H - g - 2.6, .7, c)
            else: m.lathe(a + w * i, g, .3, [(.62, 0), (.52, .3), (.46, H - g - 3.5), (.72, H - g - 2.7)], 5 if far else 10, tint(c, 1.05))
        m.box(0, g - .3, -.15, W + .5, .45, .6, c); m.box(0, H - 1.0, -.3, W + 1.2, .5, 1.2, tint(c, 1.05)); m.box(0, H, .4, W, 1.1, .3, c)
        for s in (-1, 1): q = [(s * W / 2 * 1.001, y0, z) for y0 in (0,) for z in (0,)]; [m.quad(*(lambda x, z, y0, y1: [(x, y0, z - 1.1), (x, y0, z + 1.1), (x, y1, z + 1.1), (x, y1, z - 1.1)])(s * (W / 2 + .03), D * (j + .5) / 5, y0, y1), '#43525c', gloss=.4, both=True) for j in range(5) for y0, y1 in ((1, g * .8), (g + 1, H * .62), (H * .68, H - 3.4))]
        return m
palace('library', 92, 46, 24, 19, 1); palace('court', 92, 46, 24, 19, 2); palace('school', 58, 34, 21, 12, 3); palace('hall', 44, 30, 18, 9, 4)
def flats(name, W, D, floors, seed, wall_, bay=3.2):
    @thing(f'fl_{name}', W, D, 3200, foot=0)
    def f(far):
        """a plain block of flats or offices, brick or stone, of no particular name"""
        m = V(5080 + seed); H = 4.2 + 3.2 * floors; a, b = -W / 2, W / 2; [m.quad(*q, tint(wall_, k)) for q, k in ((((b, 0, 0), (a, 0, 0), (a, H, 0), (b, H, 0)), 1), (((b, 0, D), (b, 0, 0), (b, H, 0), (b, H, D)), .94), (((a, 0, 0), (a, 0, D), (a, H, D), (a, H, 0)), .94), (((a, 0, D), (b, 0, D), (b, H, D), (a, H, D)), .9))]; m.quad((b, H, 0), (a, H, 0), (a, H, D), (b, H, D), '#a8a6a0'); R = m.R
        for fl in range(floors):
            y = 4.9 + 3.2 * fl
            for L, P in ((W, lambda u, y: (u, y, -.04)), (D, lambda u, y: (b + .04, y, D / 2 + u)), (D, lambda u, y: (a - .04, y, D / 2 - u))):
                n = max(2, int(L / bay))
                if far: q = L / 2 - .8; m.quad(P(q, y), P(-q, y), P(-q, y + 1.7), P(q, y + 1.7), tint(wall_, .55), 0, .25, both=True); continue
                for i in range(n): u = -L / 2 + L * (i + .5) / n; lit_ = R.random() < .10; m.quad(P(u + .62, y), P(u - .62, y), P(u - .62, y + 1.75), P(u + .62, y + 1.75), '#c9a878' if lit_ else tint('#4c5860', .8 + .5 * R.random()), .12 if lit_ else 0, 0 if lit_ else .5, both=True)
        k_ = max(3, int(W / (bay * 2))); c_ = tint(wall_, 1.10)
        for i in range(k_ + 1): x = a + W * i / k_; m.box(x, 0, -.06, .7, H, .5, c_)
        for i in range(0 if far else max(2, int(D / (bay * 2))) + 1): z_ = D * i / max(2, int(D / (bay * 2))); [m.box(s * W / 2, 0, z_, .5, H, .7, tint(wall_, 1.04)) for s in (-1, 1)]
        for y_ in (4.2, 4.2 + 3.2 * (floors // 2), H - 3.4): m.box(0, y_, D / 2, W + .7, .34, D + .7, tint(wall_, 1.18))
        m.box(0, H + 1, D * .5, W * .62, 4.4, D * .62, tint(wall_, .97)); m.box(0, H + 5.4, D * .5, W * .66, .4, D * .66, tint(wall_, 1.14)); m.box(0, H + 1.0, D / 2, W, .1, D, SNOW); m.F(a + .6, b - .6, .4, 3.4, -.05, '#3c4448', 0, .4); m.box(0, 3.7, D / 2, W + .5, .45, D + .5, tint(wall_, 1.15)); m.box(0, H, D / 2, W + .4, 1.0, D + .4, tint(wall_, 1.1)); m.box(W * .1, H + 1, D * .5, W * .3, 3.6, D * .4, tint(wall_, .85)); return m
flats('a', 26, 18, 12, 1, '#75625a'); flats('b', 34, 20, 14, 2, '#8e8a80'); flats('c', 22, 20, 9, 3, '#6c5650'); flats('d', 40, 22, 17, 4, '#87827a'); flats('e', 28, 22, 20, 5, '#959085'); flats('f', 30, 18, 7, 6, '#665049')
