#!/usr/bin/env python3
"""Death Road's own models, in numpy: plain crosses with flowers, a roadside shrine, a deck hung over the edge, mountain bikes, a lorry the forest has taken back, mossy blocks at the wall's foot. Three levels each, in the placed models' format.
The spectacled bear is Alto de Letras' own (models/letras/road.json), taken over as it is.
  python3 tools/deathroad/kit.py      → models/deathroad/ledge.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'falls'))
from pittsburgh_kit import M
from kit import lump, cards, pack, hexed, mix, SCALE      # Falls Creek's helpers (tools/falls/kit.py)

WHITE, WOOD, WOODD, PALE, IRON, ROCK, MOSS, MOSSL, RUST = '#e6e2d6', '#7b6248', '#54422f', '#a89274', '#3b3f3f', '#5b5e53', '#4a6a26', '#7d983c', '#8a4e2e'
BLOOM = ('#d8324a', '#e8b72c', '#c14f9a', '#e9e4d8', '#e0702a')


def bunch(m, x, y, z, r, n, seed, far):      # flowers tied together, a few leaves behind them
    g = np.random.default_rng(seed)
    for k in range(n if far < 2 else max(3, n // 3)):
        a, d = k * 2.4, r * math.sqrt((k + .5) / n); m.ball(x + math.cos(a) * d, y + math.sin(a) * d * .9, z - .05 - .03 * g.random(), r * .36, BLOOM[int(g.integers(0, 5))], (8, 6, 5)[far])
    for k in range(5 if far < 2 else 0): a = -.5 - k * .55; cards(m, [(x, y, z - .02), (x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6, z - .06)], [.05, .01], MOSS, (0, 0, -1))


def stones(m, n, r, seed, far, h=.3):
    g = np.random.default_rng(seed)
    for k in range(n): a = k * 2.4; d = r * math.sqrt((k + .3) / n); s = .13 + .11 * g.random(); lump(m, (math.cos(a) * d, h * (1 - d / r) * .8 + .04, math.sin(a) * d), (s * 1.3, s, s * 1.1), 40 + k + seed, (10, 7, 5)[far], hexed(mix(ROCK, '#8a8c80', g.random() * .7)), MOSS if k % 3 == 0 else None, .14)


def cruz(far, seed=1, H=1.75, W=.95, t=.105, col=WHITE, lean=.03):      # a white wooden cross in a heap of stones, a wreath on it; front −z
    m = M(seed); m.box(0, -.35, 0, t, H + .35, t, col); m.box(0, H * .68, 0, W, t, t * .92, col)
    if far < 2: m.box(0, H - .01, 0, t * 1.25, .035, t * 1.25, PALE); [m.box(e * W / 2, H * .68 - .01, 0, .03, t * 1.2, t * 1.1, PALE) for e in (-1, 1)]
    m.ring(0, H * .68 + .05, -.09, .25, .06, (16, 10, 7)[far], MOSS, (0, 0, 1), 5 if far < 2 else 3, .25); bunch(m, .0, H * .68 - .20, -.12, .17, 9, seed, far); stones(m, 11 if far < 2 else 6, .52, seed, far); bunch(m, .30, .34, -.26, .13, 6, seed + 3, far)
    return m


def cruzb(far):      # an older one, bare grey wood, dried by the sun; smaller beside it a second
    m = M(7); m.box(0, -.35, 0, .12, 1.85, .10, '#9a9384', .05); m.box(0, 1.04, -.06, .82, .11, .07, '#8d8677', .05); m.rod((-.09, 1.02, -.10), (.09, 1.18, -.10), .02, .02, 5, '#c8b890'); m.rod((.09, 1.02, -.10), (-.09, 1.18, -.10), .02, .02, 5, '#c8b890'); stones(m, 9 if far < 2 else 5, .46, 17, far, .24)
    m.box(.78, -.3, .10, .08, 1.22, .08, WHITE, -.15); m.box(.78, .62, .06, .56, .08, .07, WHITE, -.15); bunch(m, .78, .56, -.02, .13, 7, 12, far); return m


def cruzc(far):      # three together on one low wall
    m = M(9); m.box(0, -.4, .02, 2.7, .72, .52, '#8b8a7e'); m.box(0, .32, .02, 2.8, .07, .60, '#a3a196')
    for k, (x, h) in enumerate(((-.86, 1.30), (0, 1.75), (.86, 1.20))): m.box(x, .3, 0, .10, h, .10, WHITE); m.box(x, .3 + h * .64, 0, h * .54, .10, .09, WHITE); bunch(m, x, .3 + h * .58, -.10, .15, 8, 20 + k, far)
    for x in (-.45, .45): m.lathe(x, .39, -.12, [(.05, 0), (.065, .10), (.06, .2)], 8 if far < 2 else 5, '#b04a34'); bunch(m, x, .68, -.12, .13, 6, 30 + int(x * 10), far)
    return m


def gruta(far):      # a niche of white-washed stone with a tin roof, candles and flowers in it; no figure
    m = M(11); W, D, H = 1.35, 1.0, 1.55; m.box(0, -.5, 0, W + .5, .95, D + .4, '#8f8e82'); m.box(0, .45, .38, W, H, .22, '#e9e4d8')
    for e in (-1, 1): m.box(e * (W / 2 - .1), .45, 0, .2, H, D, '#e9e4d8'); m.quad((e * .92, .45 + H - .10, -.66), (0, .45 + H + .46, -.66), (0, .45 + H + .46, .66), (e * .92, .45 + H - .10, .66), '#a9583a', both=True)
    m.quad((-W / 2, .45 + H, .27), (W / 2, .45 + H, .27), (0, .45 + H + .42, .27), (0, .45 + H + .42, .27), '#e9e4d8', both=True); m.box(0, .45, .24, W - .4, .30, .30, '#d8d2c2'); m.box(0, 1.02, .24, .09, .62, .06, '#c9a24a'); m.box(0, 1.40, .23, .36, .08, .06, '#c9a24a')
    for k, x in enumerate((-.36, -.2, .24, .38)): m.lathe(x, .75, .12, [(.028, 0), (.028, .13 + .05 * (k % 2)), (.001, .15 + .05 * (k % 2))], 6, '#f2ead2', .35)
    for x, y, z in ((-.42, .62, -.40), (.40, .60, -.42), (0, .56, -.52)): bunch(m, x, y, z, .17, 9, int(50 + x * 10), far)
    return m


def balcon(far, L=9.5, D=3.7):      # a deck hung out over the drop: x along the road, its back edge at z 0 on the road's side, out to −z; y 0 the planks' top
    m = M(13); n = (26, 13, 5)[far]
    for k in range(n): m.box(-L / 2 + (k + .5) * L / n, -.07, -D / 2, L / n * (.93 if far < 2 else 1), .07, D, hexed(mix(WOOD, PALE, ((k * 37) % 10) / 13)))
    for x in np.linspace(-L / 2 + .3, L / 2 - .3, 4): m.box(x, -.30, -D / 2, .16, .22, D, WOODD); m.rod((x, -.2, -D + .25), (x, -3.4, .15), .085, .085, 6 if far < 2 else 4, WOODD); m.rod((x, -.2, -D / 2), (x, -2.2, .15), .07, .07, 6 if far < 2 else 4, WOODD)
    P = [(x, -D + .06) for x in np.linspace(-L / 2 + .06, L / 2 - .06, 6 if far < 2 else 4)] + [(e * (L / 2 - .06), z) for e in (-1, 1) for z in (-D / 2, -.35)]
    for x, z in P: m.box(x, 0, z, .11, 1.14, .11, WOODD)
    for y in (.52, 1.08):
        m.box(0, y, -D + .06, L, .09, .06, WOOD)
        for e in (-1, 1): m.box(e * (L / 2 - .06), y, -D / 2 - .1, .06, .09, D - .5, WOOD)
    return m


def bici(far, col='#1f7fb8', turn=0):      # a mountain bike on its stand: broad tyres, a sloping frame, wide bars; along x, front +x
    m = M(15); s = (18, 11, 7)[far]; T = '#1d1f20'
    for x in (-.56, .56):
        m.ring(x, .36, 0, .33, .034, s, T, (0, 0, 1), 5 if far < 2 else 3); m.lathe(x, .36, -.05, [(.035, 0), (.035, .10)], 6, IRON, axis=(0, 0, 1))
        for k in range(8 if far < 1 else 4 if far < 2 else 0): a = k * math.pi / (4 if far < 1 else 2); m.rod((x, .36, 0), (x + math.cos(a) * .32, .36 + math.sin(a) * .32, 0), .004, .004, 3, '#9a9c9c')
    B, S, H = (-.10, .33, 0), (-.26, .80, 0), (.36, .84, 0); r = 6 if far < 2 else 4
    for a, b, w in ((B, S, .021), (S, H, .024), (B, (.40, .72, 0), .029), (B, (-.56, .36, .05), .014), (S, (-.56, .36, .05), .012), (H, (.42, .66, 0), .026)): m.rod(a, b, w, w, r, col)
    m.rod((.42, .68, .05), (.56, .36, .05), .021, .018, r, IRON); m.rod((.42, .68, -.05), (.56, .36, -.05), .021, .018, r, IRON); m.rod(S, (-.29, .95, 0), .015, .015, r, IRON); m.box(-.31, .95, 0, .27, .05, .13, T); m.rod(H, (.33, .97, 0), .018, .018, r, IRON); m.rod((.33, .98, -.37), (.33, .98, .37), .014, .014, r, T)
    m.lathe(-.10, .33, -.04, [(.09, 0), (.09, .02)], 10 if far < 2 else 6, '#6a6c6c', axis=(0, 0, 1)); m.rod((-.05, .36, .02), (-.12, .0, .26), .012, .012, 4, IRON); return m


def bicis(far):      # four of them side by side, their front wheels to the rail; along x, front −z
    m = M(16)
    for k, c in enumerate(('#c8352c', '#1f7fb8', '#e2a51e', '#3f8f4a')):
        b = bici(far, c); a = math.pi / 2 + (-.12, .10, .02, -.06)[k]; ca, sa = math.cos(a), math.sin(a); V = np.array(b.V); N = np.array(b.N); r = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); m.V += list(V @ r.T + [(k - 1.5) * .82, 0, (.06, -.05, .08, 0)[k]]); m.N += list(N @ r.T); m.C += b.C; m.K += b.K; o = len(m.V) - len(b.V); m.I += [o + i for i in b.I]
    return m


def chatarra(far):      # an old lorry on its side among the ferns, rusted through, moss on whatever faces up; along x
    m = M(19); B, F = '#7a5a3a', '#54422f'; s = (12, 8, 5)[far]
    m.box(-.9, .15, 0, 4.4, .16, 2.1, F)
    for k in range(9): m.box(-3.0 + k * .52, .3, -1.02, .10, 1.35, .07, hexed(mix(B, RUST, (k % 3) / 3))); m.box(-3.0 + k * .52, .3, 1.02, .10, .8 + .5 * ((k * 7) % 5) / 5, .07, hexed(mix(B, RUST, (k % 4) / 4)))
    for y in (.55, .95, 1.4): m.box(-.95, y, -1.03, 4.2, .20, .05, B); m.box(-1.4, y - .1, 1.03, 3.2, .18, .05, B)
    CAB, OLD = '#8c4630', '#6a3a28'; m.box(2.15, .25, 0, 1.5, .95, 2.0, CAB); m.box(2.0, 1.2, 0, 1.2, .80, 1.86, CAB); m.box(2.0, 2.0, 0, 1.3, .09, 1.96, OLD); m.box(3.35, .25, 0, .95, .80, 1.5, OLD); m.box(3.84, .34, 0, .05, .56, 1.2, '#2a2b28'); m.box(3.9, .18, 0, .12, .16, 2.0, '#8b8d86')
    m.box(2.62, 1.28, 0, .06, .58, 1.6, '#141a1b'); [m.box(2.05, 1.28, e * .94, .74, .56, .05, '#141a1b') for e in (-1, 1)]; [m.box(3.35, .22, e * .92, 1.15, .34, .42, CAB) for e in (-1, 1)]; [m.ball(3.86, .86, e * .62, .15, '#d8d3bc', s) for e in (-1, 1)]
    for x, z in ((3.35, -1.02), (3.35, 1.02), (-1.6, -1.06), (-1.6, 1.06), (-2.6, -1.06)): m.lathe(x, .08, z, [(.05, -.13), (.24, -.14, '#77756a'), (.26, -.12), (.50, -.13), (.52, 0), (.50, .13), (.05, .13)], s + 4, '#1d1d1b', axis=(0, 0, 1))
    for k, (x, y, z, r) in enumerate(((1.8, 2.05, .3, .5), (-1.6, .35, .1, 1.1), (-.2, .35, -.3, .9))): lump(m, (x, y, z), (r, r * .34, r * .8), 60 + k, s, MOSS, MOSSL, .3, topfrom=.2)
    if far < 2:
        for k, (x, z) in enumerate(((-3.1, -1.5), (.4, 1.4), (3.0, -1.6))): [cards(m, [(x, 0, z), (x + math.cos(j * 1.1 + k) * .5, .8, z + math.sin(j * 1.1 + k) * .5), (x + math.cos(j * 1.1 + k) * 1.1, .55, z + math.sin(j * 1.1 + k) * 1.1)], [.10, .14, .02], hexed(mix(MOSS, MOSSL, (j % 3) / 3))) for j in range(6)]
    t = .30; R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); m.V = list(np.array(m.V) @ R.T); m.N = list(np.array(m.N) @ R.T)      # (it leans into the slope)
    return m


def bloque(far, seed=5):      # what has come off the wall: a block as high as a wheel or a rider, moss on it, smaller ones round it
    m = M(seed); s = (18, 11, 7)[far]; lump(m, (0, .55, 0), (1.15, .85, .95), seed, s, ROCK, MOSS, .24, topfrom=.25); lump(m, (1.25, .18, .35), (.52, .38, .45), seed + 3, s, ROCK, MOSSL, .22, topfrom=.3); lump(m, (-1.05, .12, -.42), (.40, .30, .36), seed + 6, s, '#6b6e62', MOSS, .22, topfrom=.4); return m


def ruina(far):      # a roadhouse without a roof: two walls and a gable of rough stone, a doorway, ferns on its sills; front −z
    m = M(33); g = np.random.default_rng(8); C = lambda: hexed(mix('#34392f', '#5d5f50', g.random())); W, D = 7.6, 5.0
    def wall(x0, z0, x1, z1, tops, holes=()):      # courses of stone between two corners, as high as tops says along it
        n = (15, 8, 4)[far]; L = math.hypot(x1 - x0, z1 - z0); yaw = -math.atan2(z1 - z0, x1 - x0)
        for k in range(n):
            t = (k + .5) / n; h = float(np.interp(t, *zip(*tops))); rows = max(1, int(h / (.42 if far < 2 else .9)))
            for r in range(rows):
                y = r * h / rows
                if any(a < t < b and c < y + .2 < d for a, b, c, d in holes): continue
                m.box(x0 + (x1 - x0) * t, y - (.6 if r == 0 else 0), z0 + (z1 - z0) * t, L / n * 1.02, h / rows + (.6 if r == 0 else 0), .52 + .10 * g.random(), C(), yaw)
    wall(-W / 2, -D / 2, W / 2, -D / 2, [(0, 2.7), (.3, 2.9), (.62, 2.5), (.8, 1.3), (1, .7)], ((.40, .56, -1, 2.0), (.12, .26, .9, 2.0))); wall(-W / 2, D / 2, W / 2, D / 2, [(0, 2.8), (.5, 2.2), (1, 1.4)]); wall(-W / 2, -D / 2, -W / 2, D / 2, [(0, 2.7), (.5, 4.3), (1, 2.8)], ((.40, .60, 1.0, 2.1),)); wall(W / 2, -D / 2, W / 2, D / 2, [(0, .7), (.6, 1.2), (1, 1.4)])
    m.box(-.15, 2.0, -D / 2, 1.7, .22, .62, WOODD)
    for k, (x, y, z, r) in enumerate(((-3.0, 2.8, -D / 2, .6), (-1.4, 2.8, -D / 2, .5), (2.2, 1.2, -D / 2, .7), (-W / 2, 3.9, .2, .5), (1.5, .3, .5, 1.1), (3.6, .7, 1.2, .6))): lump(m, (x, y, z), (r, r * .42, r * .7), 80 + k, (12, 8, 5)[far], MOSS, MOSSL, .3, topfrom=.2)
    if far < 2:
        for k in range(12): a = k * 2.4; x, y, z = -3.4 + (k * .67) % 7, (2.6, .4, 1.2)[k % 3], (-D / 2, .8, D / 2)[k % 3]; [cards(m, [(x, y, z), (x + math.cos(a + j) * .45, y + .5, z + math.sin(a + j) * .45), (x + math.cos(a + j) * .9, y + .25, z + math.sin(a + j) * .9)], [.08, .12, .02], hexed(mix(MOSS, MOSSL, (j % 3) / 3))) for j in range(6)]
    return m


def pretil(far, L=3.0):      # a low wall of river stones beside the road, three metres of it; along x
    m = M(27); g = np.random.default_rng(5); m.box(0, -.7, 0, L, .95, .42, '#5a5c52')
    for r in range(3):
        n = (6, 5, 6)[r]
        for k in range(n if far < 2 else 3): w = L / (n if far < 2 else 3); lump(m, (-L / 2 + (k + .5 + (.25 if r == 1 else 0)) * w, .10 + r * .25, 0), (w * .56, .17, .30), 70 + r * 9 + k, (9, 6, 4)[far], hexed(mix('#3d4037', '#606357', g.random())), MOSS if r == 2 and k % 2 else None, .12)
    return m


KIT = {'dr_cruz': cruz, 'dr_cruzb': cruzb, 'dr_cruzc': cruzc, 'dr_gruta': gruta, 'dr_balcon': balcon, 'dr_bicis': bicis, 'dr_chatarra': chatarra, 'dr_pretil_wornrock': pretil, 'dr_ruina_wornrock': ruina, 'dr_bloque_wornrock': bloque, 'dr_bloqueb_wornrock': lambda f: bloque(f, 23)}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    B = json.load(open(os.path.join(ROOT, 'models/letras/road.json'))); assert B['positionScale'] == SCALE
    for tail in ('', '-lod1', '-lod2'): A['dr_oso' + tail] = B['assets']['lt_oso' + tail]
    p = os.path.join(ROOT, 'models', 'deathroad', 'ledge.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Death Road: what stands on the ledge — tools/deathroad/kit.py', 'assets': A}, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB', {k: v['triangles'] for k, v in A.items() if '-lod' not in k})
