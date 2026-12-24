#!/usr/bin/env python3
"""[chicamocha treatment, 24 Dec 2026] The canyon's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z), three levels each: red pillars with a cap of harder stone, the two halves of a
rock gate, a white hermitage, the wind sock and a paraglider's wing laid out for the launch, the canyon's name in tall painted letters, market awnings, hammocks and hats for sale, sacks of fique, and small things for scale far below: a river's trees, a hamlet.
  python3 tools/chicamocha/kit.py      → models/chicamocha/canyon.json"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, circ, SCALE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RED, BRICK, OCHRE, CREAM, WHITE, TILE, WOOD, GREEN = '#a8583a', '#8a4632', '#bd7d50', '#d2a67a', '#efe8da', '#a9583a', '#6d4c34', '#3f6b4c'


def pillar(H, R, seed, lean=.5, cap=1.35):
    """A pillar left standing by the rain: beds that stand out and beds that are eaten in, a cap of harder stone."""
    rs = np.random.default_rng(seed); ph = rs.uniform(0, 6.3, 6); K = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 15), rs.uniform(-.13, .13, 15))
    def f(u, v):
        a = u * 6.28318; r = R * (1.75 - 1.15 * v ** .55) * (1 + K[min(59, int(v * 59))]); r *= 1 + .13 * math.sin(a * 2 + ph[0] + v * 1.4) + .09 * math.sin(a * 3 + ph[1]) + .05 * math.sin(a * 7 + ph[2] + v * 3)
        if v > .86: r = R * cap * (.72 + .10 * math.sin(a * 2 + ph[3])) * math.sqrt(max(.03, 1 - ((v - .93) / .075) ** 2))
        return r * math.cos(a) + lean * v * v * H * .12, -2.5 + (H + 2.5) * v, r * math.sin(a) * .9
    return lambda m: m.solid(f, 26, 34, RED, .15, seed)


def gate(q):
    """One half of the rock gate: a wall of beds with its broken face to the road (toward −z), higher away from it."""
    rs = np.random.default_rng(40 + q); K = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 18), rs.uniform(-.55, .55, 18))
    def f(u, v): a = u * 6.28318; x, z = circ(u, 11 * (1 - .22 * v), 5.2 * (1 - .20 * v), 3.4); k = K[min(79, int(v * 79))]; return x + .5 * math.sin(v * 9 + a * 2) + q * 2.4 * v * v, -3 + (16.5 + 1.6 * math.sin(a + q) + 1.2 * math.sin(3 * a)) * v, z + 1.6 * v + k + .5 * math.sin(a * 5 + v * 4) + .22 * math.sin(x * 1.9)
    return lambda m: m.solid(f, 40, 30, RED, .16, 9 + q)


def hermitage(m):
    m.box(0, -2.5, 1.5, 9.4, 2.62, 12.4, '#b98a68'); m.box(0, 0, -5.4, 5.0, .16, 1.6, '#c9a585')
    for a, b, h in (((-3, -3.6), (3, -3.6), [(2.25, 3.75, .1, 2.7, 1)]), ((3, -3.6), (3, 6), [(3.2, 3.9, 1.5, 3, 0), (6.4, 7.1, 1.5, 3, 0)]), ((3, 6), (-3, 6), []), ((-3, 6), (-3, -3.6), [(2.5, 3.2, 1.5, 3, 0), (5.7, 6.4, 1.5, 3, 0)])): m.wall(a, b, -.2, 3.9, WHITE, .34, [(q[0], q[1], q[2], q[3]) + tuple(q[4:]) for q in h] if h else ())
    for s in (-1, 1): m.box(s * 3.02, -.1, -3.62, .5, 4.1, .5, WHITE); m.box(s * 3.02, 0, -3.66, .56, .6, .56, '#3f6d7c')
    m.box(0, 0, 6, 6.2, .55, .5, '#3f6d7c'); m.box(3.1, 0, 1.2, .3, .55, 9.4, '#3f6d7c'); m.box(-3.1, 0, 1.2, .3, .55, 9.4, '#3f6d7c')
    m.box(0, .1, -3.5, 1.4, 2.5, .1, '#4d6f63')      # (the green door)
    for z in (-3.6, 6):      # (the gables)
        for i in range(8): y0 = 3.9 + i * .235; w = 6.2 * (1 - (i + .5) / 8); m.box(0, y0, z, w, .24, .34, WHITE)
    for s in (-1, 1):
        a, b = (0, 5.85), (s * 3.7, 3.7); n = 10 if m.l == 0 else 4 if m.l == 1 else 1
        for i in range(n): z0, z1 = -4.1 + 10.6 * i / n, -4.1 + 10.6 * (i + 1) / n; m.quad((a[0], a[1], z0), (a[0], a[1], z1), (b[0], b[1], z1), (b[0], b[1], z0), np.array([169, 88, 58]) * (.90 + .16 * (i % 2)), both=True)
    for s in (-1, 1): m.box(s * .95, 5.2, -3.6, .5, 2.4, .6, WHITE)      # (the bell's little gable)
    m.box(0, 7.6, -3.6, 2.6, .34, .8, WHITE); m.box(0, 7.94, -3.6, 1.5, .4, .6, WHITE); m.lathe(0, 6.0, -3.6, [(.46, 0), (.40, .25), (.24, .75), (.06, .95)], 10, '#8c6d36'); m.box(0, 8.3, -3.6, .1, 1.3, .1, '#2c2a28'); m.box(0, 9.0, -3.6, .62, .1, .1, '#2c2a28')
def manga(m):      # the wind sock
    m.rod((0, -.4, 0), (0, 5.2, 0), .05, .04, 8, '#e8e6e0')
    for i in range(5): x0, x1 = .1 + i * .52, .1 + (i + 1) * .52; r0, r1 = .30 - i * .035, .30 - (i + 1) * .035; m.rod((x0, 5.05 - .03 * i * i, 0), (x1, 5.05 - .03 * (i + 1) ** 2, 0), r0, r1, 10 if m.l == 0 else 5, ('#e2592c', WHITE)[i % 2])
def wing(c1, c2):
    def f(m):      # a paraglider's wing laid out on the ground, its lines gathered at the harness
        n = (22, 12, 6)[m.l]; P = lambda t, k: (5.4 * t, .10 + .30 * math.sin(k * 3.14) * (1 - t * t * .6) + .05 * math.sin(t * 34), 3.2 - 1.5 * t * t - 2.3 * k * math.sqrt(max(.05, 1 - t * t * .85)))
        for i in range(n):
            a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
            for k in range(3): m.quad(P(a, k / 3), P(b, k / 3), P(b, (k + 1) / 3), P(a, (k + 1) / 3), c2 if abs(i - n / 2 + .5) > n * .33 or k == 0 else c1, both=True)
        if m.l < 2:
            for i in range(9): t = -.9 + i * .225; m.rod(P(t, 1), (.25 * (1 if t > 0 else -1), .35, -3.6), .012, .012, 3, '#d9d6cf')
        m.box(0, 0, -3.9, .55, .7, .45, '#26303a')
    return f
FONT = {'C': ['.##', '#..', '#..', '#..', '.##'], 'H': ['#.#', '#.#', '###', '#.#', '#.#'], 'I': ['#', '#', '#', '#', '#'], 'A': ['.#.', '#.#', '###', '#.#', '#.#'], 'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'], 'O': ['###', '#.#', '#.#', '#.#', '###']}
def letters(m):      # CHICAMOCHA, two metres high, each letter its own colour, on a low stone sill
    x = -9.6; m.box(0, -.8, 0, 21, 1.2, 1.5, '#b98a68'); cols = ('#d9482f', '#eab02c', '#2f8f8a', '#e2752d', '#3c6fae', '#c93f5c', '#5a9a45', '#eab02c', '#2f8f8a', '#d9482f'); u = .44
    for k, ch in enumerate('CHICAMOCHA'):
        G = FONT[ch]; w = len(G[0])
        for r, line in enumerate(G):      # (seen from the front the writing runs toward −x)
            i = 0
            while i < w:
                if line[i] == '#':
                    j = i
                    while j < w and line[j] == '#': j += 1
                    m.box(-(x + (i + j) / 2 * u), .4 + (4 - r) * .46, 0, (j - i) * u, .47, .42, cols[k]); i = j
                else: i += 1
        x += (w + .8) * u + (.25 if w == 1 else 0)
def awning(c, goods):
    def f(m):
        for x in (-1.7, 1.7): m.rod((x, -.3, -1.2), (x, 2.25, -1.2), .04, .04, 6, WOOD); m.rod((x, -.3, 1.2), (x, 2.75, 1.2), .04, .04, 6, WOOD)
        n = 8 if m.l < 2 else 2
        for i in range(n): a, b = -2 + 4 * i / n, -2 + 4 * (i + 1) / n; q = c if i % 2 or n < 8 else WHITE; m.quad((a, 2.12, -1.6), (b, 2.12, -1.6), (b, 2.85, 1.35), (a, 2.85, 1.35), q, both=True); m.quad((a, 1.88, -1.62), (b, 1.88, -1.62), (b, 2.12, -1.6), (a, 2.12, -1.6), q, both=True)
        m.box(0, 0, -.5, 3.3, .78, 1.1, '#8a6544'); R = np.random.default_rng(len(goods))
        if goods == 'fruit':
            for i in range(5 if m.l < 2 else 3):
                x = -1.35 + i * .67; m.box(x, .78, -.5, .6, .12, 1.0, '#a37b52'); col = ('#e58a2a', '#d8b52c', '#7f9a3a', '#c8452e', '#e0a03a')[i]
                if m.l == 0:
                    for k in range(12): m.lathe(x - .2 + .13 * (k % 4), .86 + .08 * (k // 8), -.85 + .3 * (k // 4) * 1.1, [(.02, 0), (.09, .05), (.09, .12), (.02, .17)], 6, col)
                else: m.box(x, .88, -.5, .5, .12, .9, col)
        elif goods == 'hats':
            for i in range(10 if m.l < 2 else 4): x = -1.45 + (i % 5) * .72; z = -.8 + .5 * (i // 5); m.lathe(x, .80, z, [(.27, 0), (.27, .03), (.14, .05), (.12, .18), (.01, .20)], 10 if m.l == 0 else 5, ('#e4d2a0', '#d2b678', '#efe6cc')[i % 3])
        else:      # hammocks and woven bags, hung on a line
            for i in range(9 if m.l < 2 else 4): x = -1.6 + 3.2 * i / (8 if m.l < 2 else 3); m.box(x, 1.05, .9, .26, 1.25, .10, ('#c8452e', '#e0a43a', '#2f7f86', '#7d3f6d', '#e7ddc6', '#4b7a3d')[i % 6])
            for i in range(5): m.box(-1.3 + i * .65, .78, -.55, .5, .30, .6, ('#e7ddc6', '#c8452e', '#c9a262', '#2f7f86', '#d8b52c')[i])
    return f
def fique(m):      # sacks and coils of fique, a basket
    for i, (x, z, h) in enumerate(((-.55, 0, .8), (.05, .12, .9), (.62, -.05, .75), (-.2, -.5, .6))): m.solid(lambda u, v, x=x, z=z, h=h: (lambda c, k: (x + c[0] * k, h * v, z + c[1] * k))(circ(u, .30, .25, 2.8), (.86 + .3 * math.sin(v * 3.1)) * (1 if v < .85 else .5)), 12, 7, ('#cdb88c', '#d8c69c', '#bfa878', '#c9a262')[i], .05, i)
def alameda(m):      # the trees along the river, seen from a kilometre away: crowns in a row 150 m long
    R = np.random.default_rng(17)
    for i in range((34, 22, 13)[m.l]):
        x = -75 + 150 * R.random(); z = 5 * math.sin(x / 21) + R.normal(0, 4); r = R.uniform(3.2, 6.2) * (1, 1.1, 1.3)[m.l]; m.solid(lambda u, v, x=x, z=z, r=r: (x + r * math.sin(max(.02, v * 3.1)) * math.cos(u * 6.283), .6 + r * .85 * (1 - math.cos(v * 3.1)), z + r * math.sin(max(.02, v * 3.1)) * math.sin(u * 6.283)), 10, 6, ('#4d6a34', '#5d7a3c', '#415a2e')[i % 3], .10, i)
def hamlet(m):      # a few white houses with red roofs and their trees, seen from afar
    for x, z, w, d, r in ((0, 0, 11, 7, 0), (17, 6, 9, 7, 1), (-15, 9, 10, 6, 0), (6, 20, 8, 7, 1), (-9, -13, 9, 6, 0)):
        m.box(x, -4, z, w, 7.2, d, WHITE); h = 3.1; e = .7
        for s in (-1, 1): m.quad((x - w / 2 - e, h, z + s * (d / 2 + e)), (x + w / 2 + e, h, z + s * (d / 2 + e)), (x + w / 2 + e, h + 1.9, z), (x - w / 2 - e, h + 1.9, z), TILE, both=True)
        if m.l < 2: m.box(x - w * .2, 0, z - d / 2 - .03, 1.1, 2.1, .1, '#4d6f63'); m.box(x + w * .22, 1, z - d / 2 - .03, 1, 1, .1, '#4d6f63')
    for i, (x, z, r) in enumerate(((9, -9, 4), (-22, -3, 4.6), (25, -6, 3.8), (-4, 28, 4.4), (19, 22, 4))): m.solid(lambda u, v, x=x, z=z, r=r: (x + r * math.sin(max(.02, v * 3.1)) * math.cos(u * 6.283), .4 + r * .85 * (1 - math.cos(v * 3.1)), z + r * math.sin(max(.02, v * 3.1)) * math.sin(u * 6.283)), 10, 6, ('#4d6a34', '#5d7a3c')[i % 2], .1, i)
def climber(m):      # the goat that stands on top of a pillar (its feet at the height of ch_hoodoo0's cap)
    y = 9.42; x = .55; w = '#e9e2d2'; e = lambda cx, cy, cz, a, b, c, col, s=0: m.solid(lambda u, v: (cx + a * math.sin(max(.02, v * 3.1)) * math.cos(u * 6.283), cy - b * math.cos(v * 3.1), cz + c * math.sin(max(.02, v * 3.1)) * math.sin(u * 6.283)), 10, 7, col, .03, s)
    for dx, dz in ((-.28, -.10), (-.28, .10), (.28, -.10), (.28, .10)): m.rod((x + dx, y - .08, dz), (x + dx * .9, y + .5, dz), .035, .05, 5, '#5b4a3a')
    e(x, y + .66, 0, .50, .21, .19, w); m.rod((x + .36, y + .72, 0), (x + .60, y + 1.04, 0), .12, .09, 6, w); e(x + .70, y + 1.10, 0, .19, .10, .09, '#8a6a4c'); m.rod((x - .48, y + .74, 0), (x - .60, y + .86, 0), .03, .02, 4, w)
    for dz in (-.05, .05): m.rod((x + .62, y + 1.18, dz), (x + .50, y + 1.42, dz * 2.2), .025, .01, 4, '#3b322a')
def lowwall(m):      # a look-out's low wall of red stone, 6 m
    m.wall((-3, 0), (3, 0), -2.2, .62, '#b07a58', .45, (), .10, 3); m.box(0, .62, 0, 6.1, .12, .58, '#c9a07c')
KIT = {'ch_hoodoo0': pillar(9.5, 1.9, 3), 'ch_hoodoo1': pillar(6.8, 1.6, 8, -.7, 1.6), 'ch_hoodoo2': pillar(13.5, 2.3, 21, .3, 1.2), 'ch_hoodoo3': gate(1), 'ch_hoodoo4': gate(-1), 'ch_ermita': hermitage, 'ch_manga': manga, 'ch_vela0': wing('#e2592c', '#f2e4c4'), 'ch_vela1': wing('#2f7fa8', '#f0c23a'), 'ch_letras': letters,
       'ch_toldo0': awning('#c8452e', 'fruit'), 'ch_toldo1': awning('#2f7f86', 'hats'), 'ch_toldo2': awning('#d79a2c', 'bags'), 'ch_fique': fique, 'ch_alameda': alameda, 'ch_caserio': hamlet, 'ch_murete': lowwall, 'ch_chivo': climber}


def main():
    A = {}
    for n, f in KIT.items():
        T = []
        for l in range(3): m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
        print(f'{n:12}', *T)
    out = os.path.join(ROOT, 'models/chicamocha/canyon.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Chicamocha (chicamocha treatment, 24 Dec 2026) — tools/chicamocha/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
