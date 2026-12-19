"""Tokyo's railway, and what stands along the palace moats (models/nippon/machi.json). [route polish, 18 Dec 2026; tokyo marquee, 19 Dec 2026]

In a file of its own beside nippon.py, whose helpers it borrows. Front +Y; a lit part goes to `<name>-glow`. The street fronts, pavements, block-built trees and the pegs for people that
were here until 19 Dec are gone: buildings come from the map's outlines (js/world/toolbox/city/city-blocks.js), streets from roadside/avenue.js, trees from the grown-tree kit, people from
life/street-people.js. Don't build people or near trees into a model: fix or add the shared one.

  Railway   jp_koka (24 m of red-brick viaduct, bars in its arches), jp_gado (the girder bridge over the street), jp_densha (a train)
  Palace    jp_ishiga (8 m of moat wall), jp_dobei (12 m of white plaster wall, tiled, on the stone), jp_hakucho (swans), jp_boto (rowing boats), jp_saku (12 m of the moat's railing and kerb)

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
            if lod == 0: N.kanji(M, ('酒', '山', '月')[k], c + .35 * s, s * (Y - .88), 2.95, .66 * s if s > 0 else .66, '#2a2024', .12) if s > 0 else None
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
    """Rowing boats under the blossom: five, oars out (the people in them are the game's own figures: js/world/toolbox/city/tokyo-landmarks.js "boaters")."""
    M = K.Mesh(f'boto-{lod}'); R = random.Random(3)
    for k, (x, y, d) in enumerate(((-9, 1, 20), (-3, -4, 100), (2, 3, -15), (8, -2, 60), (13, 4, 160))):
        T = K.Mesh('b'); c = ('#f2f0e8', '#3f7fa8', '#f2f0e8', '#c8505a', '#e2b04a')[k]; L, B = 2.1, .68; P = [(-L, .42), (-L * .4, B), (L * .4, B * .92), (L, .06)]
        for (a, u), (b, v) in zip(P, P[1:]):
            for s in (-1, 1): q = [(s * u, a, .5), (s * u * .7, a, -.1), (s * v * .7, b, -.1), (s * v, b, .5)]; T.face(q, c); T.face(q[::-1], '#a58a64')
            T.face([(-u * .8, a, .12), (u * .8, a, .12), (v * .8, b, .12), (-v * .8, b, .12)], '#b59a70')
        T.face([(-.42, -L, .5), (.42, -L, .5), (.3, -L, -.1), (-.3, -L, -.1)], c); bx(T, -.6, .6, -.15, .15, .3, .38, '#a58a64')
        lod < 2 and [bar(T, (s * .5, 0, .55), (s * 2.1, -.5, .02), .035, KI, 3) for s in (-1, 1)]; N.stamp(M, T, x, y, 0, d)
    return M


PAVE = ('#bfb29a', '#b5a88f', '#c8bca4', '#baad95', '#b0a38b')


def ishiga(lod):
    """Eight metres of the palace's moat wall, its foot well under the water: fitted blocks leaning back, grass on the top. Face +Y, the top at 9.5."""
    M = K.Mesh(f'ishiga-{lod}'); R = random.Random(9); H, Z = 9.5, -4.5; y = lambda z: (H - z) * .26; C = ('#9a968c', '#aaa69b', '#85817a', '#b5b0a3', '#918b80', '#a29c90'); rows = 9 if lod == 0 else 6
    for k in range(rows):
        z0, z1 = H * k / rows, H * (k + 1) / rows; x = -4.05
        while x < 4.04:
            w = min(4.05 - x, R.uniform(.9, 2.0) if lod == 0 else R.choice((2.2, 3.1, 4.1))); d = R.uniform(-.07, .07) if lod == 0 else 0; zz = Z if k == 0 else z0; M.quad((x + w, y(zz) + d, zz), (x, y(zz) + d, zz), (x, y(z1) + d, z1), (x + w, y(z1) + d, z1), R.choice(C)); x += w
    M.quad((-4.05, .1, H), (-4.05, -7, H), (4.05, -7, H), (4.05, .1, H), '#7f9350'); return M


def saku(lod):
    """The moat's edge, 12 m: a granite kerb and a low iron railing, stone posts between."""
    M = K.Mesh(f'saku-{lod}'); bx(M, -6, 6, -.3, .3, -1.7, .28, '#c2bbab'); n = {0: 5, 1: 3, 2: 2}[lod]
    for k in range(n): x = -6 + .3 + k * 11.7 / n; bx(M, x - .2, x + .2, -.2, .2, .28, 1.12, '#b3ab9b'); lod == 0 and bx(M, x - .25, x + .25, -.25, .25, 1.12, 1.22, '#cfc8b8')
    for z in (.62, .98): bx(M, -6, 6, -.035, .035, z, z + .06, '#3f4a44')
    for k in range(24 if lod == 0 else 0): x = -5.8 + k * .5; bx(M, x - .012, x + .012, -.012, .012, .3, .98, '#3f4a44', skip=('t', 'b'))
    return M


KIT = {f: 1 for f in (koka, gado, densha, ishiga, dobei, hakucho, boto, saku)}


def main():
    assets = {}
    for f, kind in KIT.items():
        lods = []
        for l in (0, 1, 2) if kind == 2 else (0,) if f is dobei else (0, 2):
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
        if n.split('-')[0] in ('jp_saku', 'jp_ishiga') and not n.endswith('-glow'): a['osTrim'] = base64.b64encode(bytes(a['triangles'] * 3)).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
