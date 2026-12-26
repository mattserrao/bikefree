"""[cairo, 25 Dec 2026] What the shops of old Cairo sell, as each one's board says (town_kit.py WORDS): coffee, spices in heaps, lamps, bread, juice, copper, carpets, books, fruit, sweets, scent."""
from .models import *


def wares(m, k, x, w, h, i):
    R = np.random.default_rng(i * 13 + int(w * 10)); g = .26; L, B = x - w / 2 + .14, w - .28; Y = [y for y in (.75, 1.35, 1.95, 2.5) if y < h - .3]
    shelf = lambda y, d=.30: m.box(x, y - .06, -.16, w - .1, .05, d, WOOD); along = lambda n: [L + (j + .5) * B / n for j in range(n)]
    disc = lambda cx, cy, z, r, c, n=9, gl=.35: m.poly([(cx + r * math.cos(q), cy + r * math.sin(q)) for q in np.linspace(0, 6.2832, n + 1)[:-1]], z, c, g, gl)
    if k == 1:      # spices: three rising rows of sacks, each with its cone; peppers hung over them
        for r, (y, z) in enumerate(((.25, -.62), (.70, -.38), (1.2, -.16))):
            m.box(x, 0 if r == 0 else y - .3, z + .06, w - .1, .22 if r == 0 else .3, .36, WOOD)
            for j, c in enumerate(along(max(2, round(B / .52)))): m.lathe(c, y - .04, z, [(.20, 0), (.24, .22), (.24, .28)], 7, '#cdb48a', g * .5); m.lathe(c, y + .22, z, [(.23, 0), (.015, .30)], 8, ['#c8482a', '#e0a52a', '#8a3a22', '#d9742a', '#6f7f3a', '#e8cf8a', '#a8502a'][(j * 3 + r * 2 + i) % 7], g)
        for j, c in enumerate(along(round(B / .45))): m.lathe(c, h - .85 - .2 * (j % 2), -.3, [(.01, 0), (.07, .5), (.03, .73 + .2 * (j % 2))], 5, ['#b8342a', '#8a9a4a', '#d9942c'][j % 3], g)
    elif k == 2:      # lamps, from great to small
        for r in range(3):
            for j, c in enumerate(along(max(3, round(B / .62)))): lantern(m, c, h - .1 - .75 * r - .14 * (j % 2), -.22 - .06 * r, 1.25 - .2 * r, False, i=j + r * 2 + i)
    elif k == 5:      # copper: great dishes on the wall, jugs under them
        for r, y in enumerate((1.45, 2.25)):
            for j, c in enumerate(along(max(2, round(B / .72)))): disc(c, y, -.10, .32 - .05 * ((j + r) % 2), ['#d98a4a', '#e0a850', '#b8683a'][(j + r) % 3], 12, .7); disc(c, y, -.12, .17, ['#f0b46a', '#f4c870', '#d9884a'][(j + r) % 3], 10, .7)
        shelf(.85, .5); m.F(x - B / 2, x + B / 2, 0, .8, -.4, '#7a4a2c')
        for j, c in enumerate(along(round(B / .42))): m.lathe(c, .86, -.2, [(.12, 0), (.16, .10), (.07, .28), (.09, .40), (.01, .48)], 8, ['#d98a4a', '#e8b050'][j % 2], .15, .7)
    elif k == 6:      # carpets, hung and rolled
        for j, c in enumerate(along(max(2, round(B / .95)))):
            a = ['#a8322a', '#2f4f7a', '#8a3a4a', '#2f6a5a'][(j + i) % 4]; b = ['#e8cf9a', '#d9942c', '#f0e2c4'][(j + i) % 3]; v = .40; m.F(c - v, c + v, .5, h - .15, -.08, a, g); m.F(c - v + .08, c + v - .08, .6, h - .25, -.09, b, g); m.F(c - v + .13, c + v - .13, .66, h - .31, -.10, a, g)
            for yy in np.arange(1.0, h - .5, .56): m.poly([(c, yy + .24), (c + .2, yy), (c, yy - .24), (c - .2, yy)], -.11, b, g); m.poly([(c, yy + .12), (c + .1, yy), (c, yy - .12), (c - .1, yy)], -.12, '#1f3a4a', g)
        for j in range(max(2, int(B / .7))): t = 1.15 + .2 * (j % 2); m.lathe(L + .3 + .30 * j, 0, -.42, [(.13, 0), (.13, t), (.05, t)], 7, ['#a8322a', '#d9942c', '#2f6f8a', '#e8d4a8'][j % 4], .1)
    elif k == 8:      # books
        for y in Y:
            shelf(y); q = L + .04
            while q < L + B - .1: t = R.uniform(.05, .11); m.F(q, q + t, y, y + R.uniform(.26, .42), -.26, ['#7a2a2a', '#2f5a4a', '#c9a45a', '#2f4f7a', '#e0cfa8', '#5a3a2a'][int(R.integers(0, 6))], g); q += t + .012 + (.12 if R.random() < .06 else 0)
    elif k in (3, 9, 10):      # bread, fruit, sweets: sloping trays that come out to the street
        C = {3: ['#d9a45a', '#c98a42', '#e0b46a'], 9: ['#f08a1e', '#c8322a', '#8ab03a', '#e8c02a', '#7a2a4a', '#e85a2a'], 10: ['#e8b04a', '#f0e0c0', '#c86a8a', '#8a4a2a', '#9ab85a']}[k]; nt = max(2, round(B / .7)); v = B / nt / 2 - .03; na = 4 if k == 10 else 3
        for r, (y, z) in enumerate(((.55, -.68), (.98, -.44), (1.42, -.20))):
            for j, c in enumerate(along(nt)):
                e = C[(j + r * 2 + i) % len(C)]; m.box(c, y - .12, z, 2 * v, .12, .42, '#a8763f')
                for a in range(na):
                    for b in range(2):
                        u = c - v + (a + .5) * 2 * v / na; zz = z - .10 + .2 * b; t = tint(e, .9 + .2 * R.random())
                        if k == 3: m.lathe(u, y + .03 * b, zz, [(.11, 0), (.11, .03), (.01, .07)], 7, t, g)
                        elif k == 9: m.ball(u, y + .08 + .04 * b, zz, .098, t, 4, g)
                        else: m.box(u, y, zz, .12, .10, .14, t, g)
        m.box(x, 0, -.5, w - .2, .45, .5, WOOD2)
        for y in Y[2:]:
            shelf(y)
            for j, c in enumerate(along(round(B / .38))): m.lathe(c, y, -.2, [(.08, 0), (.12, .16), (.05, .3)], 6, ['#e8d4a8', '#c8743a'][j % 2], g) if k == 9 else m.box(c, y, -.2, .24, .26, .2, C[j % len(C)], g)
    elif k in (4, 11):      # bottles: juice in tall ones, scent in small ones with gilt stoppers
        C = ['#f0922a', '#c8322a', '#8ab03a', '#e8c43a', '#8a2a4a'] if k == 4 else ['#5ab0b8', '#c86a9a', '#e0b050', '#7a5ab0', '#6ab07a']; F = [(.07, 0), (.08, .20), (.03, .30), (.03, .38)] if k == 4 else [(.07, 0), (.075, .15), (.022, .19), (.022, .25), (.045, .26), (.01, .34)]
        for r, y in enumerate(Y):
            shelf(y)
            for j, c in enumerate(along(round(B / (.21 if k == 4 else .27)))): (j + r) % 7 and m.lathe(c, y, -.2, F, 6, C[(j // 3 + r + i) % 5], g * 1.5, .8)
    else:      # coffee and tea: a counter with tall pots, tins and glasses behind
        m.F(x - B / 2, x + B / 2, 1.05, 1.80, -.03, '#c98a4a', .4); m.box(x, 0, -.45, w - .3, .95, .5, '#6a3a22'); m.box(x, .95, -.45, w - .2, .06, .6, '#d9b070')
        for j, c in enumerate(along(max(2, round(B / .6)))): m.lathe(c, 1.0, -.45, [(.10, 0), (.15, .12), (.06, .30), (.08, .42), (.01, .56)], 8, ['#e0a850', '#d98a4a', '#c9c2b4'][j % 3], .15, .7)
        for r, y in enumerate(Y[2:]):
            shelf(y)
            for j, c in enumerate(along(round(B / .27))): m.box(c, y, -.18, .20, .30, .18, ['#a8322a', '#2f5a4a', '#e0b050', '#2f4f7a'][(j + r) % 4], g) if (j + r) % 3 else m.lathe(c, y, -.18, [(.05, 0), (.07, .16)], 6, '#cfe0dc', g, .6)
FAR = {1: ('#c8582a', '#d9a03a', '#8a4a2a'), 2: ('#e0a040', '#5a9ab0', '#c85a4a'), 3: ('#d9a45a', '#c98a42', '#a8763f'), 5: ('#d98a4a', '#e0a850', '#b8683a'), 6: ('#a8322a', '#2f4f7a', '#d9b070'), 8: ('#7a4a3a', '#4a5a5a', '#b89a62'), 9: ('#d9822a', '#a8a03a', '#c8452a'), 11: ('#5a9aa0', '#b87a90', '#d0a850')}
def far_wares(k): return zip((.9, 1.6, 2.2), FAR.get(k, ('#b87a42', '#a8523a', '#d0a050')))
