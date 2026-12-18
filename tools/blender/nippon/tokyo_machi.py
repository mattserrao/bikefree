"""Tokyo's streets and moat side (models/nippon/machi.json). [route polish, 18 Dec 2026]

In a file of its own beside nippon.py, whose helpers it borrows, so that the row's four kits stay as they are. Front +Y; a lit part goes to `<name>-glow`.

  Streets   jp_ofisu, jp_ofisub (office blocks), jp_neon, jp_neonb, jp_neonc (narrow blocks of bars and eating places, a stack of lit signs up the edge), jp_entou (the round glass
            corner with its rings of light), jp_depato (a department store), jp_yoko (24 m of eating places under awnings and lanterns),
            jp_oudan (a zebra crossing under its signals: lies in the road), jp_takunori (a cab rank)
            jp_hodo, jp_hodob, jp_hodoc, jp_sakub (12 m of raised pavement: ginkgo and hedge, bicycles and machines, park side, moat side)
            jp_sakura, jp_sakurab (cherries in full flower)
  Railway   jp_koka (24 m of red-brick viaduct, bars in its arches), jp_gado (the girder bridge over the street), jp_densha (a train)
  Station   jp_hiroba (24 m of plaza lawn in granite, benches, a lamp)
  Palace    jp_ishiga (8 m of moat wall), jp_dobei (12 m of white plaster wall, tiled, on the stone), jp_hakucho (swans), jp_boto (rowing boats), jp_saku (12 m of the moat's
            railing and kerb), jp_matsu (three clipped pines on their lawn)

    python3 tools/blender/nippon/tokyo_machi.py
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nippon as N
from nippon import K, bar, bx, cyl, seg, tyre, GLASS, IRON, WHITE, DARK, SUMI, ISHI, ISHI_L, ISHI_D, RENGA, RENGA_D, LAMP, KAWARA, KI, SHIKKUI, bxf, lantern, person, niwaki, kawara

N.KANJI.update({
    '山': [(.5, 1, .5, .08), (.1, .6, .1, .05), (.9, .6, .9, .05), (.1, .05, .9, .05)], '川': [(.15, .95, .1, 0), (.5, .9, .5, .1), (.88, .97, .88, 0)],
    '口': [(.15, .85, .15, .1), (.85, .85, .85, .1), (.15, .85, .85, .85), (.15, .12, .85, .12)], '日': [(.2, 1, .2, 0), (.8, 1, .8, 0), (.2, .97, .8, .97), (.2, .5, .8, .5), (.2, .03, .8, .03)],
    '中': [(.1, .78, .1, .34), (.9, .78, .9, .34), (.1, .78, .9, .78), (.1, .36, .9, .36), (.5, 1, .5, 0)], '田': [(.12, .95, .12, .05), (.88, .95, .88, .05), (.12, .95, .88, .95), (.12, .5, .88, .5), (.12, .06, .88, .06), (.5, .95, .5, .05)],
    '木': [(.06, .68, .94, .68), (.5, 1, .5, 0), (.48, .66, .05, .12), (.52, .66, .95, .12)], '月': [(.25, 1, .2, .3), (.2, .3, .06, 0), (.8, 1, .8, 0), (.25, .97, .8, .97), (.24, .66, .8, .66), (.22, .36, .8, .36)],
    '酒': [(.05, .95, .16, .82), (.02, .62, .13, .5), (.03, .03, .18, .34), (.3, .95, .98, .95), (.36, .72, .36, 0), (.92, .72, .92, 0), (.36, .72, .92, .72), (.54, .95, .5, .42), (.74, .95, .76, .42), (.36, .25, .92, .25), (.36, .02, .92, .02)],
    '花': [(.05, .88, .95, .88), (.32, 1, .32, .76), (.68, 1, .68, .76), (.36, .74, .08, .36), (.24, .52, .24, 0), (.86, .62, .52, .44), (.54, .74, .54, .08), (.54, .08, .94, .08), (.94, .08, .94, .22)]})
NEON = ('#ff3d5a', '#3fd0ff', '#ffc53a', '#ff7ad0', '#59f0a8', '#f4f4ff', '#ff8a2e', '#8f7bff')
tri = lambda M, q, c: M.face(q, c)


def glow(*a, **k): N.G is not None and bx(N.G, *a, **k)


def kx(M, text, X, y, z, s, col, d=1, w=.1):
    """Writing down a board that stands out from a wall: on its face toward ±X (d), read from the top; flat strokes."""
    for j, ch in enumerate(text):
        for a, b, c, e in N.KANJI[ch]:
            p, q = (y - d * (a - .5) * s, z - j * 1.18 * s + b * s), (y - d * (c - .5) * s, z - j * 1.18 * s + e * s); u, v = q[0] - p[0], q[1] - p[1]; L = math.hypot(u, v) or 1; nx, ny = -v / L * w * s * .5, u / L * w * s * .5
            f = [(X, p[0] + nx, p[1] + ny), (X, p[0] - nx, p[1] - ny), (X, q[0] - nx, q[1] - ny), (X, q[0] + nx, q[1] + ny)]
            a0, b0 = f[1], f[2]; n = (a0[1] - f[0][1]) * (b0[2] - f[0][2]) - (a0[2] - f[0][2]) * (b0[1] - f[0][1]); M.face(f if n * d > 0 else f[::-1], col)


def boards(M, x, y0, out, zs, cols, texts, lod):
    """A stack of lit boards out over the pavement at x."""
    for k, ((z0, z1), c) in enumerate(zip(zs, cols)):
        bx(M, x - .16, x + .16, y0, y0 + out + .06, z0 - .06, z1 + .06, '#3a3d42')
        for s in (-1, 1):
            if N.G is not None: bxf(N.G, y0 + .05, y0 + out, x, z0, z1, c, 'x', s, .17)
            else: bxf(M, y0 + .05, y0 + out, x, z0, z1, c, 'x', s, .17)
            if lod == 0 and texts[k]: kx(N.G or M, texts[k], x + s * .19, y0 + out / 2 + .02, z1 - out * .95, out * .74, '#23202a' if c in ('#ffc53a', '#f4f4ff', '#59f0a8', '#3fd0ff') else '#fff6e8', s)


def shops(M, x0, x1, Y, lod, seed, awn=True):
    """The ground floor of a narrow block: a lit front, its door curtain or awning, a menu board, lanterns."""
    R = random.Random(seed); bx(M, x0, x1, Y, Y + .12, 0, 3.9, '#2b2724', skip=('s', 'b')); n = max(1, round((x1 - x0) / 4.6)); w = (x1 - x0) / n
    for k in range(n):
        a, b = x0 + k * w + .2, x0 + (k + 1) * w - .2; kind = (seed + k) % 3
        glow(a + .1, b - .1, Y + .12, Y + .14, .5 if kind else .1, 2.75, ('#ffdf9e', '#ffe9c0', '#ffcf86')[kind], skip=('s', 'e', 'w', 't', 'b')); glow(a, b, Y + .16, Y + .2, 3.05, 3.75, R.choice(NEON[:7]), skip=('s', 'e', 'w', 't', 'b'))
        if lod < 2:
            for j in range(1, 4): u = a + (b - a) * j / 4; bx(M, u - .04, u + .04, Y + .12, Y + .2, 0, 2.8, '#3a2a20', skip=('s', 'b', 't'))
            if lod == 0: N.kanji(M, ('酒', '山田', '花', '月', '川口', '中')[(seed + k * 2) % 6], a + (b - a) * .5 + .5, Y + .24, 3.14, .52, '#fffaf0' if k % 2 else '#2a2024', .12)
            if kind == 0:
                for j in range(5): u = a + .2 + j * (b - a - .4) / 5; bx(M, u, u + (b - a - .4) / 5 - .05, Y + .3, Y + .33, 1.9, 2.75, ('#29406e', '#7a2a30', '#3f5a44')[(seed + k) % 3])
            elif awn:
                c = ('#b3342e', '#2f5f52', '#e0a13a', '#33507f')[(seed + k) % 4]; m = 6 if lod == 0 else 1
                for j in range(m): u, v = a + (b - a) * j / m, a + (b - a) * (j + 1) / m; q = [(u, Y + .15, 3.0), (v, Y + .15, 3.0), (v, Y + 1.25, 2.5), (u, Y + 1.25, 2.5)]; cc = c if j % 2 == 0 else '#efe7d6'; M.face(q[::-1], cc); M.face(q, cc); bx(M, u, v, Y + 1.23, Y + 1.26, 2.25, 2.5, cc)
            if lod == 0: bx(M, a + .1, a + .7, Y + .7, Y + .8, 0, 1.0, '#33404a'); bx(M, a + .16, a + .64, Y + .8, Y + .82, .25, .92, '#e9e2d0')
        if kind == 0:
            for u in (a + .05, b - .05): lantern(u, Y + .55, 1.5, .24, '#ff6a3c', max(lod, 1), M, 1.7)


def block(name, lod, W, D, floors, wall, seed, band='#d8d2c4', side=1, roof=True, glassy=False):
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed); fh = 3.45; H = 4.2 + floors * fh; Y = D / 2
    bx(M, -W / 2, W / 2, -Y, Y, -2.8, H, wall, skip=('b',)); bx(M, -W / 2 - .12, W / 2 + .12, -Y - .12, Y + .12, H, H + .9, band, skip=('b',)); bx(M, -W * .25, W * .2, -Y * .6, Y * .2, H + .9, H + 3.4, '#8b8f90', skip=('b',))
    shops(M, -W / 2 + .1, W / 2 - .1, Y, lod, seed)
    for f in range(floors):
        z = 4.2 + f * fh; n = 1 if lod == 2 else max(2, round(W / (1.9 if glassy else 2.5))); lit = R.random() < .62
        if lod < 2: bx(M, -W / 2, W / 2, Y, Y + .16, z - .16, z + .22, band, skip=('s', 'b' if f else 't'))
        a0, b0 = -W / 2 + .5, W / 2 - .5
        bxf(M, a0, b0, Y, z + .7, z + 2.9, '#2e3c46', 'y', 1, .03)
        for j in range(n if lod < 2 else 0): u = a0 + (b0 - a0) * j / n; bx(M, u - .06, u + .06, Y, Y + .12, z + .7, z + 2.9, band if not glassy else '#c9cdcf', skip=('s', 'b', 't'))
        if N.G is not None:
            m = max(2, round(W / 2.5)); c = R.choice(('#ffd9a0', '#ffe9c4', '#f2e6ff', '#ffc98a', '#cfe8ff'))
            for j in range(m):
                if lit and R.random() < .85 or R.random() < .25: u = a0 + (b0 - a0) * j / m; bxf(N.G, u + .12, u + (b0 - a0) / m - .1, Y, z + .78, z + 2.82, c, 'y', 1, .06)
        for s in (-1, 1):
            if lod < 2: bxf(M, -Y + 1.2, Y - 1.2, s * W / 2, z + 1.0, z + 2.5, '#36444d', 'x', s, .04)
            if N.G is not None and R.random() < .5: p = R.uniform(-Y + 1.4, 0); bxf(N.G, p, p + R.choice((1.6, 2.6, 3.4)), s * W / 2, z + 1.05, z + 2.45, '#ffd9a0', 'x', s, .07)
    n = max(3, floors - 1); zs = [(4.9 + k * fh * .98, 4.9 + k * fh * .98 + 2.9) for k in range(n)]; C = [NEON[(seed * 3 + k * (3 if seed % 2 else 5)) % 8] for k in range(n)]
    boards(M, side * (W / 2 - .5), Y, 1.25, zs, C, [('山田', '酒', '花', '日', '川口', '月', '中', '木')[(seed + k * 3) % 8][:2] for k in range(n)], lod)
    if roof:
        for s in (-W * .36, 0, W * .36): bar(M, (s, Y - 1.4, H + .8), (s, Y - .6, H + 5.2), .09, '#5a5f64', 4)
        bx(M, -W * .42, W * .42, Y - .7, Y - .5, H + 1.6, H + 5.4, '#3a3d42'); c = NEON[(seed + 2) % 8]
        if N.G is not None:
            bxf(N.G, -W * .41, W * .41, Y - .5, H + 1.7, H + 5.3, c, 'y', 1, .02)
            for k in range(4): bxf(N.G, -W * .41, W * .41, Y - .5, H + 1.9 + k * .85, H + 2.3 + k * .85, NEON[(seed + 4 + k) % 8], 'y', 1, .05)
    return M


def neon(lod): return block('neon', lod, 11, 12, 7, '#c9beac', 3, '#e4dccb')
def neonb(lod): return block('neonb', lod, 9, 12, 9, '#6d5a52', 6, '#8d776b', side=-1)
def neonc(lod): return block('neonc', lod, 13, 12, 6, '#dfe0dc', 8, '#f2f0ea', glassy=True, roof=False)


def ofisu(lod, name='ofisu', W=34, D=18, floors=11, stone='#cfc6b4', glassy=False, seed=2):
    """An office block of the business quarter: a tall lit lobby behind stone piers, a cornice at the old height limit, floors still at work."""
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed); Y = D / 2; fh = 3.9; H = 7 + floors * fh; g = '#45606c' if glassy else '#3a4750'
    bx(M, -W / 2, W / 2, -Y, Y, -2.8, H, stone, skip=('b',)); bx(M, -W / 2 - .5, W / 2 + .5, -Y - .5, Y + .5, H - .9, H + .5, '#b8af9c'); bx(M, -W * .3, W * .3, -Y * .6, Y * .3, H + .5, H + 4, '#8b9294', skip=('b',)); bx(M, -W / 2 - .3, W / 2 + .3, Y, Y + .5, 6.2, 7.0, '#b8af9c')
    n = round(W / 4.2); w = W / n
    for k in range(n):
        a, b = -W / 2 + k * w + .55, -W / 2 + (k + 1) * w - .55
        bxf(M, a, b, Y, .1, 5.9, '#39434a', 'y', 1, .04); bxf(M, a, b, Y, 7.6, H - 1.4, g, 'y', 1, .04)
        if N.G is not None: bxf(N.G, a + .1, b - .1, Y, .3, 5.0, '#ffe3b0' if k % 4 else '#fff2d8', 'y', 1, .07)
        if lod < 2:
            bx(M, b, b + 1.1, Y, Y + .42, -.6, H - .9, stone, skip=('s', 'b', 't')) if k < n - 1 else None; [bxf(M, a, b, Y, 7.0 + f * fh - .25, 7.0 + f * fh + .45, '#c9cfd0' if glassy else '#a89f8c', 'y', 1, .1) for f in range(1, floors)]
            lod == 0 and bx(M, (a + b) / 2 - .05, (a + b) / 2 + .05, Y, Y + .12, 0, 5.9, '#22282c', skip=('s', 'b', 't'))
        if N.G is not None: [R.random() < (.62 if f % 3 else .3) and bxf(N.G, a + .12, b - .12, Y, 7.0 + f * fh + .7, 7.0 + (f + 1) * fh - .5, R.choice(('#ffe0ac', '#fff0d0', '#f2f2ea')), 'y', 1, .08) for f in range(floors)]
    for s in (-1, 1):
        for f in range(floors if lod < 2 else 0): bxf(M, -Y + 1, Y - 1, s * W / 2, 7.0 + f * fh + .7, 7.0 + (f + 1) * fh - .5, g, 'x', s, .04)
        if N.G is not None: [R.random() < .5 and bxf(N.G, -Y + 1.4 + j * 5.4, -Y + 5.6 + j * 5.4, s * W / 2, 7.0 + f * fh + .8, 7.0 + (f + 1) * fh - .6, '#ffe0ac', 'x', s, .07) for f in range(floors) for j in range(3)]
        if lod < 2: bx(M, s * (W / 2 - 2.2), s * (W / 2 - .6), Y + 1.6, Y + 2.8, 0, .55, '#8f8b82'); cyl(M, s * (W / 2 - 1.4), Y + 2.2, .5, 1.7, .62, '#5a7a48', 6, .3)
    return M


def ofisub(lod): return ofisu(lod, 'ofisub', 28, 18, 14, '#aab4b6', True, 5)


def entou(lod):
    """The corner's round tower: glass, floor upon floor, each ringed with light; a lit crown."""
    M = K.Mesh(f'entou-{lod}'); n = seg(lod, 24, 14, 8); H = 44; cyl(M, 0, 0, -.6, H, 8.2, '#3b5566', n); bx(M, -11, -3, -11, 4, -.6, H - 5, '#c4c8c8', skip=('b',)); bx(M, -3, 9, -11, -2, -.6, H - 9, '#aeb5b6', skip=('b',))
    ring = lambda T, r, z0, z1, c: [T.face([(math.cos(a) * r, math.sin(a) * r, z0), (math.cos(b) * r, math.sin(b) * r, z0), (math.cos(b) * r, math.sin(b) * r, z1), (math.cos(a) * r, math.sin(a) * r, z1)], c) for a, b in ((k / n * math.tau, (k + 1) / n * math.tau) for k in range(n))]
    for f in range(11):
        z = 5 + f * 3.4; lod < 2 and ring(M, 8.5, z - .22, z + .22, '#dfe4e6')
        if N.G is not None: ring(N.G, 8.56, z + .24, z + .5, ('#ff5f8f', '#ff9f4a', '#ffd24a', '#7adf8a', '#4ac8ff', '#8a8aff')[f % 6]); f % 3 and ring(N.G, 8.26, z + 1.0, z + 2.9, ('#ffdca6', '#f7e9cf')[f % 2])
    if N.G is not None: ring(N.G, 8.35, .6, 3.7, '#ffe4b0'); ring(N.G, 6.2, H + 1.2, H + 4.6, '#ff4f6a')
    cyl(M, 0, 0, H, H + 1, 8.6, '#dfe4e6', n); cyl(M, 0, 0, H + 1, H + 5, 6, '#5a6a74', n); cyl(M, 0, 0, 3.8, 4.4, 9.6, '#e9ecec', n); return M


def depato(lod):
    """A department store: pale stone, tall bays, show windows under round awnings, long spring banners."""
    M = K.Mesh(f'depato-{lod}'); W, D, H = 40, 22, 31; Y = D / 2; S, S2 = '#d9cfba', '#b9ad95'; R = random.Random(5)
    bx(M, -W / 2, W / 2, -Y, Y, -2.8, H, S, skip=('b',)); bx(M, -W / 2 - .6, W / 2 + .6, -Y - .6, Y + .6, H - 1.2, H, S2); bx(M, -W / 2 - .35, W / 2 + .35, Y, Y + .35, 5.2, 6.0, S2); bx(M, -14, 14, -8, 6, H, H + 4, '#c5bca8', skip=('b',))
    for k in range(9):
        x = -W / 2 + 2.4 + k * 4.4; a, b = x - 1.5, x + 1.5
        bxf(M, a, b, Y, 7.2, H - 3, '#3a4650', 'y', 1, .04)
        if lod < 2: [bx(M, a - .05, b + .05, Y, Y + .14, z, z + .5, '#a3977f', skip=('s',)) for z in (11.2, 15.6, 20, 24.4)]; bx(M, x + 1.9, x + 2.5, Y, Y + .4, 6, H - 1.2, S, skip=('s', 'b', 't'))
        if N.G is not None: [R.random() < .8 and bxf(N.G, a + .1, b - .1, Y, z, z + 3.1, '#ffe0aa', 'y', 1, .07) for z in (7.5, 12, 16.3, 20.8, 25)]; bxf(N.G, a - .3, b + .3, Y, .7, 3.9, ('#fff0cf', '#ffe2b4', '#ffeadf')[k % 3], 'y', 1, .08)
        if lod < 2:
            m = 6 if lod == 0 else 3
            for j in range(m): t0, t1 = math.pi * j / m, math.pi * (j + 1) / m; P = lambda t: (x - math.cos(t) * 1.9, Y + .1 + math.sin(t) * 1.3); (p, q), (r, s) = P(t0), P(t1); c = '#8f2f3a' if j % 2 == 0 else '#b04a52'; M.face([(x, Y + .05, 5.0), (p, q, 4.0), (r, s, 4.0)], c); M.face([(x, Y + .05, 5.0), (r, s, 4.0), (p, q, 4.0)], c)
            if lod == 0: cyl(M, x - .6, Y + .02, .7, 2.6, .18, ('#c8505a', '#4f6fa0', '#e2b04a')[k % 3], 6, .1); bx(M, x + .3, x + 1.0, Y, Y + .1, .7, 1.5, ('#f2c8d4', '#9fc7b0')[k % 2])
    for x, c in ((-11, '#e98fae'), (0, '#f4efe2'), (11, '#e98fae')):
        bx(M, x - 1.0, x + 1.0, Y + .5, Y + .56, 10, 26, c)
        if lod < 2: [cyl(M, x + (-.35 if k % 2 else .35), Y + .55, 12 + k * 3.2, 12.5 + k * 3.2, .5, '#fff2f5' if c != '#f4efe2' else '#e98fae', 5, .1) for k in range(4)]
    return M


def yoko(lod):
    """Twenty-four metres of eating places: awnings, lanterns, crates and stools out on the pavement."""
    M = K.Mesh(f'yoko-{lod}'); R = random.Random(9); x = -12
    for k, (w, h, c) in enumerate(((6, 6.6, '#8a6a52'), (5, 9.4, '#cfc4b0'), (7, 7.2, '#5f6b70'), (6, 8.6, '#a4503c'))):
        a, b = x, x + w; x = b; bx(M, a, b, -5, 3.2, -2.8, h, c, skip=('b',)); bx(M, a - .05, b + .05, 3.2, 3.4, h - .5, h, '#3a3531'); shops(M, a + .1, b - .1, 3.2, lod, 12 + k * 2 + (k > 1))
        if h > 7: z = 4.5; bxf(M, a + .6, b - .6, 3.2, z, z + 1.7, '#33424c', 'y', 1, .05); N.G is not None and bxf(N.G, a + .8, b - .8, 3.2, z + .1, z + 1.6, '#ffcf8a', 'y', 1, .08)
        boards(M, b - .4, 3.2, .95, [(4.2, 6.2)], [NEON[(k * 3 + 1) % 8]], [('酒', '花', '月', '山')[k]], lod)
        if lod == 0:
            for j in range(3): u = a + .8 + j * 1.3; cyl(M, u, 5.0, 0, .45, .18, ('#c8343a', '#e2a82e', '#3f6f9a')[j], 6); 
            bx(M, a + .6, a + 1.2, 4.2, 4.7, 0, .7, '#e2b52e'); bx(M, b - 1.4, b - .7, 4.9, 5.4, .62, .7, KI)
            for u in (a + 1.2, b - 1.1): person(M, u, 5.1, .1, R.choice(('#c8505a', '#4f6fa0', '#e9e0cc', '#3f5a44')), n=5)
    return M


def oudan(lod):
    """A crossing: white bars over the road, the tactile strips, and the signals' arms over it, green for the ride. Lies along the road; x across it."""
    M = K.Mesh(f'oudan-{lod}'); z = 0.
    for k in range(8): x = -3.4 + k * .97; M.face([(x - .24, -2.2, z), (x + .24, -2.2, z), (x + .24, 2.2, z), (x - .24, 2.2, z)], '#e9e6dc')
    M.face([(-3.3, -4.6, z), (0, -4.6, z), (0, -4.15, z), (-3.3, -4.15, z)], '#e9e6dc'); M.face([(0, 4.15, z), (3.3, 4.15, z), (3.3, 4.6, z), (0, 4.6, z)], '#e9e6dc')
    for s in (-1, 1):
        X, Y = s * 5.9, -s * 3.0; bar(M, (X, Y, -.4), (X, Y, 6.3), .11, '#6a7278', 6 if lod < 2 else 4); bar(M, (X, Y, 6.0), (s * 1.0, Y, 6.25), .07, '#6a7278', 4)
        a, b = sorted((s * 1.0, s * 2.9)); bx(M, a, b, Y - .14, Y + .14, 5.75, 6.4, '#3f4a48')
        for d in (-1, 1):
            for k, c in enumerate(('#3df0c0', '#4a4024', '#4a2420')):
                u = b - .34 - k * .62 if d > 0 else a + .34 + k * .62; q = [(u + math.cos(t / 8 * math.tau) * .23, Y + d * .17, 6.08 + math.sin(t / 8 * math.tau) * .23) for t in range(8)]; (N.G if k == 0 and N.G is not None else M).face(q[::-1] if d > 0 else q, c)
        bx(M, *sorted((s * 3.4, s * 5.0)), Y - .05, Y + .05, 5.2, 5.75, '#2456a0'); bx(M, *sorted((s * 3.6, s * 4.8)), Y - .06, Y + .06, 5.42, 5.54, WHITE); bx(M, X - .18, X + .18, Y + .1, Y + .3, 2.3, 3.0, '#3f4a48'); glow(X - .12, X + .12, Y + .3, Y + .31, 2.36, 2.62, '#3df0c0')
    return M


def takunori(lod):
    """A cab rank: four cabs nose to tail (green, black, yellow, black) and the waiting line at its sign. Along X."""
    M = K.Mesh(f'takunori-{lod}')
    for k, c in enumerate(('#2f7a52', '#23262c', '#e0a92e', '#23262c')):
        T = K.Mesh('t'); cab(T, lod, c); N.stamp(M, T, -8.5 + k * 5.6, 0, 0, 90)
    if lod < 2:
        bar(M, (10.6, 2, -.2), (10.6, 2, 2.6), .05, '#6a7278', 5); bx(M, 10.1, 11.1, 1.95, 2.05, 2.0, 2.6, '#2456a0')
        for k in range(4): person(M, 9.6 - k * .9, 2.5 + .12 * (k % 2), .05, ('#c8505a', '#3f4a5a', '#e9e0cc', '#5f8a6a')[k], sit=False, n=5)
    return M


def cab(M, lod, c):
    w = .86; prof = [(-2.15, .4), (-2.15, 1.0), (-1.9, 1.68), (.5, 1.75), (1.15, 1.12), (2.1, .95), (2.15, .4)]; g = N.G; N.G = None
    N.body(M, 2.15, w, prof, c, lod, (1, 3), (-1.3, 1.35), .31); N.panes(M, w, [((-1.85, 1.08), (-1.75, 1.58), (-.75, 1.62), (-.75, 1.05)), ((-.67, 1.05), (-.67, 1.62), (.42, 1.65), (.95, 1.05))]); bx(M, -.25, .25, -.3, -.1, 1.75, 1.92, '#ffcf70'); N.G = g


# ------------------------------------------------------------------ the railway
DECK = 6.6


def arch_wall(M, y, s, x0, x1, r, spring, lod, col, rim):
    """A brick face with one round arch in it, at y, facing s."""
    n = seg(lod, 10, 6, 4); c = (x0 + x1) / 2; P = [(c + math.cos(math.pi * (1 - k / n)) * r, spring + math.sin(math.pi * k / n) * r) for k in range(n + 1)]; f = lambda q, cc: M.face(q if s < 0 else q[::-1], cc)
    for a, b in ((x0, c - r), (c + r, x1)): f([(a, y, -.6), (b, y, -.6), (b, y, DECK - .6), (a, y, DECK - .6)], col)
    for (a, b), (e, g) in zip(P, P[1:]):
        f([(a, y, b), (e, y, g), (e, y, DECK - .6), (a, y, DECK - .6)], col)
        if lod < 2: u = 1 + .42 / r; o = lambda q, z: (c + (q - c) * u, y + s * .07, spring + (z - spring) * u); f([(a, y + s * .07, b), (e, y + s * .07, g), o(e, g), o(a, b)], rim)


def koka(lod):
    """Red-brick viaduct, 24 m: three arches, a bar or a workshop in each, lanterns, a concrete parapet over a stone band, the wires' mast."""
    M = K.Mesh(f'koka-{lod}'); Y = 5.5
    for k in range(3):
        x0, x1 = -12 + k * 8, -4 + k * 8; c = x0 + 4
        for s in (-1, 1):
            arch_wall(M, s * Y, s, x0, x1, 3.0, 2.2, lod, RENGA if k % 2 else '#9c4a38', '#c98a6a'); bx(M, x0 - .45, x0 + .45, *sorted((s * Y, s * (Y + .3))), -.6, DECK - .6, RENGA_D, skip=('b',))
            q = s * (Y - 1.0); bxf(M, c - 3, c + 3, q, -.2, 5.2, '#3a2c26', 'y', s, 0)
            if N.G is not None:
                bxf(N.G, c - 2.6, c + 2.6, q, .9 if k != 1 else .2, 2.5, ('#ffc877', '#ffe2ae', '#ffb866')[k], 'y', s, .05); bxf(N.G, c - 2.2, c + 2.2, q, 2.9, 3.7, ('#ff5a44', '#ffd24a', '#f4f4ff')[k], 'y', s, .06)
            if lod < 2:
                for j in range(5): u = c - 2.4 + j * 1.2; lantern(u, s * (Y + .15), 2.55, .2, '#ff7a44' if j % 2 else '#fff0cc', 2, M, 1.6)
                for u in (-1.7, 0, 1.7): bx(M, c + u - .3, c + u + .3, *sorted((s * (Y + .7), s * (Y + 1.3))), .68, .74, KI); cyl(M, c + u, s * (Y + 1.0), 0, .68, .09, IRON, 4)
            if lod == 0: [person(M, c + u, s * (Y + 1.75), .02, cc, n=5) for u, cc in ((-1.7, '#4f6fa0'), (.2, '#c8505a'))]; N.kanji(M, ('酒', '山', '月')[k], c + .35 * s, s * (Y - .88), 2.95, .66 * s if s > 0 else .66, '#2a2024', .12) if s > 0 else None
    bx(M, -12, 12, -Y - .35, Y + .35, DECK - .6, DECK - .15, '#cdbfa6'); [bx(M, -12, 12, *sorted((s * (Y - .05), s * (Y + .25))), DECK - .15, DECK + .9, '#b7b1a4') for s in (-1, 1)]; M.face([(-12, -Y, DECK), (12, -Y, DECK), (12, Y, DECK), (-12, Y, DECK)], '#7a7064')
    for s in (-1, 1): bar(M, (0, s * 5.2, DECK), (0, s * 5.2, DECK + 7), .12, '#8a9498', 5)
    bar(M, (0, -5.2, DECK + 6.6), (0, 5.2, DECK + 6.6), .09, '#8a9498', 4); [bar(M, (-12, y, DECK + 5.3), (12, y, DECK + 5.3), .025, IRON, 3) for y in (-2.3, 2.3) if lod == 0]; return M


def gado(lod):
    """The railway's bridge over the street, 24 m between brick piers: riveted green girders, yellow height bar, lamps under it. x along the rails."""
    M = K.Mesh(f'gado-{lod}'); Y = 5.5; g, gd = '#4f7f72', '#3b6459'
    for s in (-1, 1):
        bx(M, s * 8.2, s * 12, -Y - .2, Y + .2, -.6, DECK - 1.2, RENGA); bx(M, s * 7.9, s * 12.0, -Y - .4, Y + .4, DECK - 1.2, DECK - .9, '#cdbfa6'); N.G is not None and [bxf(N.G, -Y + 1 + k * 3.4, -Y + 2.6 + k * 3.4, s * 8.2, 2.2, 3.4, '#ffd58e', 'x', -s, .03) for k in range(3)]
        bx(M, -12, 12, *sorted((s * (Y - .1), s * (Y + .3))), DECK - .95, DECK + 1.15, g); bx(M, -12, 12, *sorted((s * (Y - .25), s * (Y + .5))), DECK - 1.05, DECK - .9, gd); bx(M, -12, 12, *sorted((s * (Y - .25), s * (Y + .5))), DECK + 1.1, DECK + 1.25, gd)
        if lod < 2: [bx(M, -12 + k * 1.5, -11.85 + k * 1.5, *sorted((s * (Y + .3), s * (Y + .48))), DECK - .9, DECK + 1.1, gd) for k in range(17)]
        for k in range(10): x = -4 + k * .8; bx(M, x, x + .8, *sorted((s * (Y + .5), s * (Y + .6))), DECK - 1.35, DECK - 1.0, '#e2b02e' if k % 2 else '#2c2a2a')
        if N.G is not None: bxf(N.G, 5.2, 7.6, Y * s, DECK - .4, DECK + .7, '#f4f4ff', 'y', s, .36)
    bx(M, -12, 12, -Y, Y, DECK - .9, DECK - .6, '#6d6a62'); M.face([(-12, -Y, DECK), (12, -Y, DECK), (12, Y, DECK), (-12, Y, DECK)], '#7a7064'); return M


def densha(lod):
    """A commuter train, three steel cars with a spring-green band, lit within. Stands on rails at 0."""
    M = K.Mesh(f'densha-{lod}'); G, S = '#8cc63f', '#cfd4d6'
    for k in range(3):
        a, b = -30 + k * 20.1, -30 + k * 20.1 + 19.7; bx(M, a, b, -1.45, 1.45, 1.0, 3.55, S); bx(M, a + .1, b - .1, -1.2, 1.2, 3.55, 3.8, '#a9b0b3'); bx(M, a + 1, b - 1, -1.2, 1.2, .25, 1.0, '#3a3f43'); lod < 2 and bx(M, a + 6, b - 6, -.9, .9, 3.8, 4.15, '#b9bfc2')
        for s in (-1, 1):
            bxf(M, a, b, s * 1.45, 1.75, 2.0, G, 'y', s, .015); bxf(M, a, b, s * 1.45, 3.2, 3.4, G, 'y', s, .015)
            for j in range(4):
                d = a + 2.2 + j * 4.75; lod < 2 and bxf(M, d - .7, d + .7, s * 1.45, 1.05, 3.1, '#b4babd', 'y', s, .025)
                for u, v in ((d - .6, d + .6), (d + 1.1, d + 3.4)):
                    if v < b: bxf(N.G or M, u, v, s * 1.45, 2.1, 3.0, '#fff2cf' if N.G else GLASS, 'y', s, .035)
    for s in (-1, 1): X = s * 30.05 - .15; bx(M, *sorted((X, X + s * .3)), -1.4, 1.4, 1.0, 3.5, '#2c3236'); glow(*sorted((X + s * .3, X + s * .32)), -1.1, -.7, 1.4, 1.65, '#fff0cc' if s > 0 else '#ff4a3a'); glow(*sorted((X + s * .3, X + s * .32)), .7, 1.1, 1.4, 1.65, '#fff0cc' if s > 0 else '#ff4a3a')
    return M


# ------------------------------------------------------------------ the station's plaza, the palace
def hiroba(lod):
    """The station plaza, 24 m of it: a lawn in a granite kerb, clipped hedge, benches, tulip beds, a tall lamp."""
    M = K.Mesh(f'hiroba-{lod}'); bx(M, -12, 12, -5, 5, -1.3, .42, '#d6d0c2', skip=('b',)); m = 12 if lod == 0 else 4; R = random.Random(4)
    for i in range(m):
        for j in range(2): a, b = -11.5 + 23 * i / m, -11.5 + 23 * (i + 1) / m; c, d = (-4.5, 0) if j == 0 else (0, 4.5); M.face([(a, c, .45), (b, c, .45), (b, d, .45), (a, d, .45)], R.choice(('#7f9f4c', '#8aa854', '#769646', '#93ad5c')))
    for x0, x1 in ((-11.3, -3.5), (3.5, 11.3)):
        n = 5 if lod == 0 else 2
        for k in range(n): a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; bx(M, a, b - .06, -4.3, -3.2, .42, 1.25 + .08 * (k % 2), ('#4f7040', '#587a46', '#476838')[k % 3], skip=('b',))
        if lod < 2:
            for k in range(22 if lod == 0 else 8): cyl(M, R.uniform(x0, x1), R.uniform(2.9, 4.2), .45, .95, .16, R.choice(('#e0405a', '#f6c23a', '#f3a0bc', '#fff4ea')), 5, .1)
        bx(M, x0 + 1.6, x1 - 1.6, 5.3, 5.8, .42, .5, KI); [bx(M, x, x + .15, 5.35, 5.75, 0, .42, '#8f8b82') for x in (x0 + 2, x1 - 2.2)]
    cyl(M, 0, 0, .4, 7.2, .1, '#3f4a44', 6 if lod < 2 else 4, .07); N.glowcyl(0, 0, 7.2, 8.0, .3, '#fff0cc', 6, .42) if N.G is not None else cyl(M, 0, 0, 7.2, 8, .3, '#fff0cc', 6, .42)
    if lod == 0: [person(M, x, 5.45, .5, c, n=5) for x, c in ((-8, '#4f6fa0'), (-7.2, '#e9a3b8'), (6.4, '#3f5a44'))]
    return M


def dobei(lod):
    """White plaster wall on the stone, 12 m: loopholes, a small tiled roof."""
    M = K.Mesh(f'dobei-{lod}'); bx(M, -6, 6, -.3, .3, -.5, 2.3, SHIKKUI, skip=('b',)); bx(M, -6, 6, -.36, .36, -.5, .5, '#8a8378', skip=('b',))
    for s in (-1, 1): q = [(-6, s * 1.0, 2.15), (6, s * 1.0, 2.15), (6, 0, 2.95), (-6, 0, 2.95)]; M.face(q if s < 0 else q[::-1], KAWARA); bx(M, -6, 6, *sorted((s * .9, s * 1.0)), 2.02, 2.18, '#e6dfd0')
    M.face([(-6, -1, 2.1), (-6, 1, 2.1), (6, 1, 2.1), (6, -1, 2.1)], '#6b5a48'); bx(M, -6, 6, -.14, .14, 2.9, 3.14, '#474d52')
    for k in range(5 if lod == 0 else 0): x = -4.8 + k * 2.4; bx(M, x - .17, x + .17, .3, .33, 1.1, 1.1 + (.75 if k % 2 else .34), SUMI)
    for k in range(13 if lod == 0 else 0): x = -6 + k; bar(M, (x, 1.0, 2.2), (x, 0, 3.0), .06, '#474d52', 3)
    return M


def hakucho(lod):
    """Three swans on the moat, their ripples."""
    M = K.Mesh(f'hakucho-{lod}')
    for x, y, d, s in ((-2.4, 0, 20, 1), (.6, 1.4, -30, .9), (3.0, -1.2, 60, 1)):
        T = K.Mesh('s'); W = '#f7f5ee'; n = 6; cyl(T, 0, 0, -.1, .3, .34, W, n, .42); cyl(T, 0, 0, .3, .5, .42, W, n, .12); bx(T, -.22, .22, -.95, -.2, .12, .5, '#efece2'); P = [(0, .35, .3), (0, .62, .7), (0, .55, 1.1), (0, .78, 1.28)]
        for p, q in zip(P, P[1:]): bar(T, p, q, .08, W, 5)
        bar(T, (0, .76, 1.28), (0, 1.08, 1.2), .05, '#e58a2e', 4); N.stamp(M, T, x * s, y, 0, d, s)
        if lod == 0:
            for r in (1.0, 1.7):
                for k in range(0, 12, 1): a, b = k / 12 * math.tau, (k + 1) / 12 * math.tau; M.face([(x + math.cos(a) * r, y + math.sin(a) * r, .04), (x + math.cos(a) * (r + .07), y + math.sin(a) * (r + .07), .04), (x + math.cos(b) * (r + .07), y + math.sin(b) * (r + .07), .04), (x + math.cos(b) * r, y + math.sin(b) * r, .04)], '#a9c4c8')
    return M


def boto(lod):
    """Rowing boats under the blossom: five, two people in each, oars out."""
    M = K.Mesh(f'boto-{lod}'); R = random.Random(3)
    for k, (x, y, d) in enumerate(((-9, 1, 20), (-3, -4, 100), (2, 3, -15), (8, -2, 60), (13, 4, 160))):
        T = K.Mesh('b'); c = ('#f2f0e8', '#3f7fa8', '#f2f0e8', '#c8505a', '#e2b04a')[k]; L, B = 2.1, .68; P = [(-L, .42), (-L * .4, B), (L * .4, B * .92), (L, .06)]
        for (a, u), (b, v) in zip(P, P[1:]):
            for s in (-1, 1): q = [(s * u, a, .5), (s * u * .7, a, -.1), (s * v * .7, b, -.1), (s * v, b, .5)]; T.face(q, c); T.face(q[::-1], '#a58a64')
            T.face([(-u * .8, a, .12), (u * .8, a, .12), (v * .8, b, .12), (-v * .8, b, .12)], '#b59a70')
        T.face([(-.42, -L, .5), (.42, -L, .5), (.3, -L, -.1), (-.3, -L, -.1)], c); bx(T, -.6, .6, -.15, .15, .3, .38, '#a58a64')
        person(T, 0, -.1, .38, R.choice(('#f4efe2', '#4f6fa0', '#5f8a6a')), n=5); person(T, 0, -1.4, .3, R.choice(('#e9a3b8', '#e2b04a', '#c8505a')), n=5)
        lod < 2 and [bar(T, (s * .5, 0, .55), (s * 2.1, -.5, .02), .035, KI, 3) for s in (-1, 1)]; N.stamp(M, T, x, y, 0, d)
    return M


PAVE = ('#bfb29a', '#b5a88f', '#c8bca4', '#baad95', '#b0a38b')


def walk(M, lod, y0=-2.2, y1=2.3, seed=1, x0=-6.25, x1=6.25):
    """Twelve metres of raised pavement: a granite kerb to the road (+Y), slabs in broken tones, a line of yellow tactile tiles. Its top at 0."""
    R = random.Random(seed); bx(M, x0, x1, y0, y1, -1.9, -.01, '#8f8a80', skip=('b', 't')); bx(M, x0, x1, y1 - .28, y1 + .02, -1.0, .02, '#a2a29f', skip=('b',)); n, m = ((10, 3), (3, 1))[lod > 0]; w, d = (x1 - x0) / n, (y1 - .28 - y0) / m
    for i in range(n):
        for j in range(m): a, b, c, e = x0 + i * w, x0 + (i + 1) * w, y0 + j * d, y0 + (j + 1) * d; M.face([(a, c, 0), (b, c, 0), (b, e, 0), (a, e, 0)], R.choice(PAVE))
    if lod == 0: M.face([(x0, .28, .008), (x1, .28, .008), (x1, .58, .008), (x0, .58, .008)], '#cfae4a')


def icho(M, x, y, lod, h=7.6, seed=1):
    """A street ginkgo in its iron-framed pit: a pale trunk, the narrow crown in April's yellow-green."""
    R = random.Random(seed); lod == 0 and bx(M, x - .7, x + .7, y - .7, y + .7, .005, .04, '#6b5a45', skip=('b',)); cyl(M, x, y, 0, h * .62, .15, '#8d8272', 6 if lod == 0 else 3, .07); n = 9 if lod == 0 else 6; C = ('#68823a', '#748f40', '#809a48', '#8ca552', '#97ae5c')
    B = ((0, 0, .46, 1.35, .13), (.62, .3, .5, .95, .11), (-.55, -.35, .56, 1.0, .12), (.15, -.5, .64, 1.05, .12), (-.3, .45, .7, .95, .12), (.3, .1, .78, .95, .12), (-.05, 0, .91, .62, .1)) if lod == 0 else ((0, 0, .5, 1.35, .15), (0, 0, .75, 1.1, .16))
    for k, (dx, dy, z, rr, hh) in enumerate(B):      # rounded tufts, the crown narrow and a little ragged
        c = C[min(4, 1 + k // 2 if k % 2 else k // 2 + 1)]; a0 = R.uniform(0, 1)
        for (z0, r0), (z1, r1), q in (((-1, .35), (-.35, .95), 0), ((-.35, .95), (.35, .85), 0), ((.35, .85), (1, .2), 1)) if lod == 0 else (((-1, .4), (0, 1), 0), ((0, 1), (1, .1), 1)):
            P0 = [(x + dx + math.cos((i + a0) / n * math.tau) * rr * r0, y + dy + math.sin((i + a0) / n * math.tau) * rr * r0, h * (z + hh * z0)) for i in range(n)]; P1 = [(x + dx + math.cos((i + a0) / n * math.tau) * rr * r1, y + dy + math.sin((i + a0) / n * math.tau) * rr * r1, h * (z + hh * z1)) for i in range(n)]
            for i in range(n): j = (i + 1) % n; M.face([P0[i], P0[j], P1[j], P1[i]], c if not q else C[min(4, C.index(c) + 1)])
            q and M.face(P1, C[4])


def tuft(M, x, y, z, rx, rz, n, C, R, flat=False):
    """A rounded cloud of leaves or blossom: shaded below, its top the lightest."""
    a0 = R.uniform(0, 1); ring = lambda r, h, j: [(x + math.cos((i + a0) / n * math.tau) * rx * r * (1 + .12 * math.sin(i * 2.3 + j + a0 * 9)), y + math.sin((i + a0) / n * math.tau) * rx * r * (1 + .12 * math.sin(i * 2.3 + j + a0 * 9)), z + rz * h) for i in range(n)]
    P = [ring(*q, j) for j, q in enumerate(((.45, -.8), (.98, -.3), (.9, .35), (.42, .88)) if not flat else ((.5, -.8), (1, 0), (.4, .85)))]
    for j, (A, B) in enumerate(zip(P, P[1:])):
        for i in range(n): k = (i + 1) % n; M.face([A[i], A[k], B[k], B[i]], C[min(len(C) - 1, j)])
    M.face(P[-1], C[-1]); M.face(P[0][::-1], C[0])


def sakura(lod, name='sakura', seed=4, H=6.6, W=4.6):
    """A Somei-yoshino cherry in full flower: one pale pink, darker within, the boughs wide and low over the water."""
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed); T = '#4b3f3c'; bar(M, (0, 0, -3), (.15, .1, 1.5), .3, T, 6 if lod == 0 else 4); B = []; m = 5 if lod == 0 else 3
    for k in range(m):
        a = (k + R.uniform(-.2, .2)) / m * math.tau; e = (math.cos(a) * W * .62, math.sin(a) * W * .62, H * R.uniform(.5, .66)); q = (e[0] * .45 + .1, e[1] * .45, H * .42); lod == 0 and bar(M, (.15, .1, 1.4), q, .17, T, 5); lod == 0 and bar(M, q, e, .1, T, 4); B.append((e[0], e[1], e[2], W * .42, H * .15))
        if lod == 0: B.append((math.cos(a + .55) * W * .86, math.sin(a + .55) * W * .86, H * R.uniform(.38, .5), W * .27, H * .1)); B.append((e[0] * .6, e[1] * .6, H * R.uniform(.7, .78), W * .36, H * .13))
    P = (('#e6cfe2', '#f1d4e0', '#f9e1e7', '#fdeff1'), ('#ead6e6', '#f4dbe6', '#fbe6eb', '#fff4f5'), ('#e2c8de', '#eecddb', '#f7dce3', '#fceaed'))
    if lod: B.append((0, 0, H * .84, W * .46, H * .15)); [tuft(M, x, y, z, a, b * 1.35, 6, P[k % 3], R, True) for k, (x, y, z, a, b) in enumerate(B)]; return M
    # many small round clouds over a dome that comes low at its rim, uneven
    N2 = 34; B = []
    for k in range(N2):
        t = (k + .5) / N2; r = W * math.sqrt(t) * R.uniform(.82, 1.08); a = k * 2.39996 + R.uniform(-.3, .3); z = H * (.93 - .5 * (r / W) ** 2 + R.uniform(-.07, .06)); B.append((math.cos(a) * r, math.sin(a) * r, z, R.uniform(.85, 1.35), R.uniform(.65, .95)))
    for k, (x, y, z, a, b) in enumerate(B): tuft(M, x, y, z, a, b, 6, P[k % 3], R)
    return M


def sakurab(lod): return sakura(lod, 'sakurab', 9, 5.8, 5.2)


def guard(M, x0, x1, y, lod):
    """The white guard pipe between pavement and road."""
    n = max(1, round((x1 - x0) / 2)); [bar(M, (x0 + (x1 - x0) * k / n, y, 0), (x0 + (x1 - x0) * k / n, y, .85), .045, '#e6e6e0', 5 if lod == 0 else 3) for k in range(n + 1)]
    for z in (.82, .45): bar(M, (x0, y, z), (x1, y, z), .035, '#e6e6e0', 4 if lod == 0 else 3)


def hedge(M, x0, x1, y0, y1, lod, h=.75, seed=1, flower=False):
    R = random.Random(seed); n = max(1, round((x1 - x0) / .8)) if lod == 0 else 1
    for k in range(n): a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; bx(M, a, b, y0 + R.uniform(0, .07), y1 - R.uniform(0, .07), 0, h * R.uniform(.9, 1.08), R.choice(('#4f7040', '#5a7c46', '#466836')), skip=('b',))
    if flower and lod == 0: [cyl(M, R.uniform(x0, x1), R.uniform(y0, y1), h * .95, h * 1.12, .12, R.choice(('#f08fb0', '#f9c6d6', '#fff0f4')), 4, .05) for k in range(int((x1 - x0) * 3))]


def hodo(lod):
    """A pavement: ginkgo, azalea hedge, guard pipe, two people out for the evening."""
    M = K.Mesh(f'hodo-{lod}'); walk(M, lod); icho(M, -3.4, .7, lod, 7.8, 2); hedge(M, -2.4, 1.6, .55, 1.3, lod, .7, 3, True); guard(M, 2.3, 5.9, 1.45, lod)
    if lod == 0: person(M, 3.4, -.8, .0, '#4f6fa0', sit=False, n=5); person(M, 4.1, -.75, .0, '#e9a3b8', sit=False, n=5)
    return M


def hodob(lod):
    """The next twelve metres: ginkgo, bicycles at a rack, two drinks machines against the wall, a letter box."""
    M = K.Mesh(f'hodob-{lod}'); walk(M, lod, seed=5); icho(M, 3.2, .7, lod, 7.0, 7); hedge(M, 4.2, 5.9, .55, 1.3, lod, .7, 4, True); guard(M, -5.9, -2.6, 1.45, lod)
    for x, c in ((-4.6, '#c8343a'), (-3.5, '#e9ecec')): bx(M, x - .5, x + .5, -2.1, -1.4, 0, 1.85, c, skip=('b',)); (glow if N.G is not None else lambda *a, **k: None)(x - .42, x + .42, -1.39, -1.37, .95, 1.74, '#dff2f6', skip=('s', 'e', 'w', 't', 'b'))
    if lod == 0:
        for k in range(4):
            x = -1.7 + k * .85; c = ('#3f6f9a', '#c8505a', '#dfe0dc', '#2f5f52', '#e2a82e')[k]
            for y in (.35, 1.35): P = [(x, y + math.cos(t / 8 * math.tau) * .32, .34 + math.sin(t / 8 * math.tau) * .32) for t in range(8)]; [bar(M, a, b, .025, DARK, 3) for a, b in zip(P, P[1:] + P[:1])]
            for a, b in (((x, .35, .34), (x, .7, .8)), ((x, .7, .8), (x, 1.2, .85)), ((x, 1.35, .34), (x, 1.2, .95)), ((x, .75, .3), (x, 1.2, .85)), ((x, .35, .34), (x, .75, .3)), ((x - .25, 1.2, .98), (x + .25, 1.2, .98))): bar(M, a, b, .03, c, 3)
            bx(M, x - .08, x + .08, .55, .85, .84, .9, DARK)
        cyl(M, 1.9, -1.6, 0, 1.25, .28, '#c03a30', 8); cyl(M, 1.9, -1.6, 1.25, 1.42, .34, '#c03a30', 8, .1); person(M, .3, -1.0, 0, '#e2b04a', sit=False, n=5)
    return M


def hodoc(lod):
    """A quiet pavement beside a park: slabs, a long clipped hedge at the back, guard pipe."""
    M = K.Mesh(f'hodoc-{lod}'); walk(M, lod, seed=8); hedge(M, -5.9, 5.9, -2.15, -1.35, lod, 1.0, 6); guard(M, -5.8, -2.0, 1.45, lod); hedge(M, -1.4, 5.8, .8, 1.45, lod, .6, 9, True); return M


def hodoe(lod):
    """Where a pavement ends: it runs out in a long flat ramp toward +x, kerbs either side."""
    M = K.Mesh(f'hodoe-{lod}'); R = random.Random(2); n = 4; q = lambda x: -.02 - .86 * x / 5.
    for k in range(n):
        a, b = 5. * k / n, 5. * (k + 1) / n; M.face([(a, -2.25, q(a)), (b, -2.25, q(b)), (b, 2.25, q(b)), (a, 2.25, q(a))], R.choice(PAVE))
        for s in (-1, 1): f = [(a, s * 2.3, q(a) + .03), (b, s * 2.3, q(b) + .03), (b, s * 2.3, -1.6), (a, s * 2.3, -1.6)]; M.face(f[::-1] if s < 0 else f, '#a2a29f'); M.face([(a, s * 2.3 - .14, q(a) + .03), (b, s * 2.3 - .14, q(b) + .03), (b, s * 2.3 + .02, q(b) + .03), (a, s * 2.3 + .02, q(a) + .03)], '#b4b4b1')
    return M


def ishiga(lod):
    """Eight metres of the palace's moat wall, its foot well under the water: fitted blocks leaning back, grass on the top. Face +Y, the top at 9.5."""
    M = K.Mesh(f'ishiga-{lod}'); R = random.Random(9); H, Z = 9.5, -4.5; y = lambda z: (H - z) * .26; C = ('#9a968c', '#aaa69b', '#85817a', '#b5b0a3', '#918b80', '#a29c90'); rows = 9 if lod == 0 else 6
    for k in range(rows):
        z0, z1 = H * k / rows, H * (k + 1) / rows; x = -4.05
        while x < 4.04:
            w = min(4.05 - x, R.uniform(.9, 2.0) if lod == 0 else R.choice((2.2, 3.1, 4.1))); d = R.uniform(-.07, .07) if lod == 0 else 0; zz = Z if k == 0 else z0; M.quad((x + w, y(zz) + d, zz), (x, y(zz) + d, zz), (x, y(z1) + d, z1), (x + w, y(z1) + d, z1), R.choice(C)); x += w
    M.quad((-4.05, .1, H), (-4.05, -7, H), (4.05, -7, H), (4.05, .1, H), '#7f9350'); return M


def sakub(lod):
    """The moat's pavement: slabs to the edge, the stone posts and iron rails at its back."""
    M = K.Mesh(f'sakub-{lod}'); walk(M, lod, seed=11); bx(M, -6, 6, -2.5, -2.1, -1.9, .22, '#c2bbab', skip=('b',)); n = 5 if lod == 0 else 2
    for k in range(n): x = -5.7 + k * 11.7 / n; bx(M, x - .2, x + .2, -2.5, -2.1, .22, 1.06, '#b3ab9b', skip=('b',)); lod == 0 and bx(M, x - .25, x + .25, -2.55, -2.05, 1.06, 1.16, '#cfc8b8')
    for z in (.56, .92): bx(M, -6, 6, -2.335, -2.265, z, z + .06, '#3f4a44')
    for k in range(24 if lod == 0 else 0): x = -5.8 + k * .5; bx(M, x - .012, x + .012, -2.31, -2.29, .24, .92, '#3f4a44', skip=('t', 'b'))
    return M


def saku(lod):
    """The moat's edge, 12 m: a granite kerb and a low iron railing, stone posts between."""
    M = K.Mesh(f'saku-{lod}'); bx(M, -6, 6, -.3, .3, -1.7, .28, '#c2bbab'); n = {0: 5, 1: 3, 2: 2}[lod]
    for k in range(n): x = -6 + .3 + k * 11.7 / n; bx(M, x - .2, x + .2, -.2, .2, .28, 1.12, '#b3ab9b'); lod == 0 and bx(M, x - .25, x + .25, -.25, .25, 1.12, 1.22, '#cfc8b8')
    for z in (.62, .98): bx(M, -6, 6, -.035, .035, z, z + .06, '#3f4a44')
    for k in range(24 if lod == 0 else 0): x = -5.8 + k * .5; bx(M, x - .012, x + .012, -.012, .012, .3, .98, '#3f4a44', skip=('t', 'b'))
    return M


def matsu(lod):
    """The Outer Garden's black pines, three on a lawn of their own."""
    M = K.Mesh(f'matsu-{lod}')
    for k, (x, y, h) in enumerate(((-5.5, 0, 6.4), (1, 2.4, 5.2), (6, -1.6, 7))): niwaki(M, x, y, h, lod, 3 + k)
    return M


KIT = {f: 2 for f in ()} | {f: 1 for f in (neon, neonb, neonc, ofisu, ofisub, yoko, oudan, koka, hodo, hodob, hodoc, hodoe, ishiga, sakub, sakura, sakurab, entou, depato, takunori, gado, densha, hiroba, dobei, hakucho, boto, saku, matsu)}


def main():
    assets = {}
    for f, kind in KIT.items():
        lods = []
        for l in (0, 1, 2) if kind == 2 else (0,) if f in (oudan, dobei, hodoe) else (0, 2):
            N.G = K.Mesh('g'); lods.append([f(l).obj()])
            if l == 0: g = N.G
        N.G = None; assets[f'jp_{f.__name__}'] = tuple(lods)
        if getattr(g, 'F', None) or getattr(g, 'faces', None) or getattr(g, 'f', None): assets[f'jp_{f.__name__}-glow'] = ([g.obj()],)
    K.export_lods('models/nippon/machi.json', assets, scale=50, note='The Japan row (Tokyo\u2019s streets and moat side) \u2014 tools/blender/nippon/tokyo_machi.py')
    plain()


def plain():
    """The pavements, railings and cherries stay in their own colours: an osTrim of zeros. (Without one the loader guesses surfaces, and the trim sheet's stone put rust on the kerbs.)"""
    import json, base64
    f = os.path.join(K.ROOT, 'models/nippon/machi.json'); d = json.load(open(f))
    for n, a in d['assets'].items():
        if n.split('-')[0] in ('jp_hodo', 'jp_hodob', 'jp_hodoc', 'jp_hodoe', 'jp_sakub', 'jp_saku', 'jp_hiroba', 'jp_sakura', 'jp_sakurab', 'jp_ishiga') and not n.endswith('-glow'): a['osTrim'] = base64.b64encode(bytes(a['triangles'] * 3)).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
