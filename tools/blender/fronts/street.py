"""Street furniture by region for the sidewalks of the towns (models/fronts/street.json; js/world/toolbox/roadside/street-furniture.js places it).
[18 Dec 2026, route polish: "Cities and building models are the weak points"]

    python3 tools/blender/fronts/street.py            (a Python with the Blender module)
    python3 tools/blender/fronts/street.py --sheet    a picture of all of them (out/fronts/street1–3.png)

The front (+Y) faces the road; the origin is on the walk. Two levels of detail matter (0 near, 1 beyond); budgets: 700 / 160 triangles.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frontlib import *

K = {}
def item(fn): K['sf_' + fn.__name__] = fn; return fn
def cyl(m, x, y, z0, z1, r, col, n=8, cap=True):
    n = n if m.l == 0 else max(4, n // 2); m.bar((x, y, z0), (x, y, z1), r, col, n); cap and m.quad([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z1) for i in range(n)], (0, 0, 1), shade(col, 1.1))
def dome(m, x, y, z, r, col, h=.6, n=8):
    n = n if m.l == 0 else 5; [m.quad([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z), (x + r * math.cos(2 * math.pi * (i + 1) / n), y + r * math.sin(2 * math.pi * (i + 1) / n), z), (x, y, z + r * h)], (math.cos(2 * math.pi * (i + .5) / n), math.sin(2 * math.pi * (i + .5) / n), .8), col) for i in range(n)]
def plant(m, x, y, z, r, flower=None):
    if m.l: return m.ball((x, y, z + r * .6), r, '#4f7a3a', 5)
    for i in range(7): a = i * 2.4; oct8(m, (x + math.cos(a) * r * .55 * (i > 0), y + math.sin(a) * r * .55 * (i > 0), z + r * .25 + (i % 3) * .06), r * .55, flower if flower and i % 2 else ('#4f7a3a', '#5f8a44', '#44692f')[i % 3])
def wheel(m, x, y, r, t=.03, col='#23262a', hub='#9aa0a4'):
    """A wheel standing along X."""
    n = 10 if m.l == 0 else 6; P = lambda i, k, o: (x + k * math.cos(2 * math.pi * i / n), y + o, r + k * math.sin(2 * math.pi * i / n))
    for i in range(n):
        for o in (-t, t): m.quad([P(i, r, o), P(i + 1, r, o), P(i + 1, r * .78, o), P(i, r * .78, o)], (0, o, 0), col)
        m.quad([P(i, r, -t), P(i + 1, r, -t), P(i + 1, r, t), P(i, r, t)], (math.cos(2 * math.pi * (i + .5) / n), 0, math.sin(2 * math.pi * (i + .5) / n)), col)
    if m.l == 0: [m.bar((x, y, r), P(i, r * .8, 0), .008, hub, 3) for i in range(0, n, 2)]


# ---- benches
def bench(m, W, slat, leg, back=True, arms=True, iron=False):
    for i in range(3 if m.l == 0 else 1): y = -.2 + i * .15; m.box(-W / 2, W / 2, y, y + (.12 if m.l == 0 else .42), .42, .46, slat)
    if back: [m.box(-W / 2, W / 2, -.3 - i * .03, -.26 - i * .03, .56 + i * .15, .67 + i * .15, slat) for i in (range(3) if m.l == 0 else (1,))]
    for x in (-W / 2 + .15, W / 2 - .15): m.box(x - .03, x + .03, -.24, .2, 0, .42, leg); back and m.box(x - .03, x + .03, -.4, -.3, .4, 1.0, leg); arms and m.l == 0 and (m.box(x - .03, x + .03, -.3, .24, .64, .68, leg), m.box(x - .03, x + .03, .18, .23, .42, .66, leg))
@item
def bench_wood(m): bench(m, 1.7, '#8a6440', '#2f3436')
@item
def bench_paris(m): bench(m, 2.2, '#3f5f48', '#2c4234'); m.l == 0 and [m.box(-1.1, 1.1, -.42 - i * .15, -.3 - i * .15, .42, .46, '#3f5f48') for i in range(3)]
@item
def bench_steel(m): bench(m, 1.8, '#9aa3a6', '#6b7376')
@item
def bench_stone(m): m.box(-.9, .9, -.22, .24, .38, .5, '#cdbf9f', 'stone' if m.l == 0 else 0); [m.box(x - .14, x + .14, -.18, .2, 0, .38, '#b5a78a') for x in (-.6, .6)]
@item
def bench_blue(m): bench(m, 1.6, '#3f78a8', '#e8e6de')

# ---- bins
@item
def bin_green(m): cyl(m, 0, 0, .12, .95, .27, '#2f4f3a', 10); m.box(-.2, .2, -.2, .2, 0, .14, '#23262a'); dome(m, 0, 0, .95, .3, '#263f30', .45, 10); m.l == 0 and [m.bar((.275 * math.cos(a * .63), .275 * math.sin(a * .63), .16), (.275 * math.cos(a * .63), .275 * math.sin(a * .63), .9), .012, '#466a52', 3) for a in range(10)]
@item
def bin_hoop(m): cyl(m, 0, 0, 0, 1.0, .03, '#4f7a5a', 5); cyl(m, 0, .24, .18, .84, .2, '#9fc2a8', 8, False); cyl(m, 0, .24, .84, .9, .23, '#4f7a5a', 8); m.box(-.12, .12, .05, .4, .9, .93, '#4f7a5a')
@item
def bin_grey(m): m.box(-.26, .26, -.2, .2, 0, 1.05, '#5d666b'); m.box(-.3, .3, -.24, .24, 1.05, 1.12, '#3a4146'); m.box(-.18, .18, .2, .215, .78, .95, '#23262a'); m.l == 0 and m.box(-.12, .12, .2, .212, .35, .6, '#d9dcd8')
@item
def bins_wheelie(m):
    for x, c in ((-.38, '#c23b30'), (.3, '#d9b92e')): m.box(x - .28, x + .28, -.3, .3, .1, .95, '#3f5a44'); m.box(x - .3, x + .3, -.34, .33, .95, 1.03, c); m.l == 0 and [m.bar((x + s * .26, -.34, .12), (x + s * .2, -.34, .12), .12, '#23262a', 8) for s in (-1, 1)]

# ---- bollards, posts, boards
@item
def bollards(m): [(cyl(m, x, 0, 0, .9, .06, '#3a4146', 7), m.l == 0 and cyl(m, x, 0, .78, .83, .068, '#d9dcd8', 7, False), dome(m, x, 0, .9, .06, '#3a4146', .8, 6)) for x in (-1.6, 0, 1.6)]
@item
def bollards_iron(m): [(cyl(m, x, 0, 0, .85, .05, '#3f3a34', 6), m.ball((x, 0, .92), .09, '#3f3a34', 6)) for x in (-1.5, 0, 1.5)]
@item
def bollards_stone(m): [(cyl(m, x, 0, 0, .6, .16, '#c2b596', 8), dome(m, x, 0, .6, .16, '#cdbf9f', .6, 8)) for x in (-1.6, 0, 1.6)]
@item
def cabinet(m): m.box(-.45, .45, -.2, .2, .08, 1.25, '#8f9a92'); m.box(-.48, .48, -.23, .23, 1.25, 1.31, '#78837b'); m.box(-.42, .42, -.18, .18, 0, .08, '#8d8a82'); m.l == 0 and (m.box(-.005, .005, .2, .205, .14, 1.2, '#5f6a62'), m.box(.06, .1, .2, .23, .6, .78, '#3a4146'))
@item
def aboard(m): [m.quad([(-.32, s * .3, 0), (.32, s * .3, 0), (.32, s * .04, 1.05), (-.32, s * .04, 1.05)], (0, s, .25), '#6b4a33') or m.quad([(-.26, s * .292 - s * .0 + s * .01, .1), (.26, s * .302, .1), (.26, s * .075, .98), (-.26, s * .075, .98)], (0, s, .25), '#2b302e') for s in (-1, 1)]; m.l == 0 and [m.quad([(-.2, .31 - .245 * z, z), (.2 - .1 * (i % 3), .31 - .245 * z, z), (.2 - .1 * (i % 3), .31 - .245 * (z + .05), z + .05), (-.2, .31 - .245 * (z + .05), z + .05)], (0, 1, .25), c) for i, (z, c) in enumerate(((.25, '#e9e4d6'), (.4, '#e9e4d6'), (.55, '#e2b83c'), (.75, '#e9e4d6')))]
@item
def meter(m): cyl(m, 0, 0, 0, 1.05, .035, '#6b7376', 6); m.box(-.1, .1, -.07, .07, 1.05, 1.4, '#3a4146'); dome(m, 0, 0, 1.4, .12, '#3a4146', .6, 6); m.box(-.06, .06, .07, .076, 1.2, 1.32, '#a9c2b4')
@item
def rack(m):
    for x in (-.8, 0, .8): m.bar((x, -.3, 0), (x, -.3, .75), .025, '#9aa3a6', 5); m.bar((x, .3, 0), (x, .3, .75), .025, '#9aa3a6', 5); m.bar((x, -.3, .75), (x, .3, .75), .025, '#9aa3a6', 5)

# ---- post boxes (plain: no marks)
@item
def post_red(m): m.box(-.26, .26, -.24, .24, .3, 1.2, '#c22a26'); dome(m, 0, 0, 1.2, .34, '#c22a26', .4, 4 if m.l else 8); m.box(-.1, .1, -.1, .1, 0, .3, '#7a1f1c'); m.box(-.18, .18, .24, .25, 1.02, 1.08, '#2b1512'); m.l == 0 and m.box(-.14, .14, .24, .248, .6, .85, '#f2ede2')
@item
def post_round(m): cyl(m, 0, 0, 0, .12, .25, '#8a1f1c', 10); cyl(m, 0, 0, .12, 1.25, .21, '#c9302a', 10); cyl(m, 0, 0, 1.25, 1.31, .25, '#c9302a', 10); dome(m, 0, 0, 1.31, .24, '#c9302a', .4, 10); m.box(-.12, .12, .19, .215, 1.05, 1.1, '#2b1512')
@item
def post_yellow(m): m.box(-.28, .28, -.2, .2, .55, 1.3, '#f0bf22'); m.box(-.06, .06, -.05, .05, 0, .55, '#4a5054'); m.box(-.3, .3, -.22, .24, 1.3, 1.36, '#d9a81a'); m.box(-.2, .2, .2, .21, 1.1, 1.16, '#2b2a22'); m.l == 0 and m.box(-.15, .15, .2, .208, .7, .95, '#24407a')
@item
def post_drum(m): cyl(m, 0, 0, 0, 1.2, .25, '#f0bf22', 10); dome(m, 0, 0, 1.2, .27, '#f0bf22', .5, 10); m.box(-.13, .13, .22, .255, 1.0, 1.05, '#2b2a22')

# ---- shelters and kiosks
@item
def shelter(m):
    g = '#9fb8c0'; [m.box(x - .05, x + .05, y - .05, y + .05, 0, 2.4, '#4a5358') for x in (-1.9, 1.9) for y in (-.65, .45)]; m.box(-2.05, 2.05, -.8, .85, 2.4, 2.52, '#4a5358'); [m.quad([(-1.85, -.65 + s * .012, .15), (1.85, -.65 + s * .012, .15), (1.85, -.65 + s * .012, 2.25), (-1.85, -.65 + s * .012, 2.25)], (0, s, 0), g, 0, 0, 255) for s in (-1, 1)]; bench_(m)
    m.box(1.86, 1.96, -.6, .4, .3, 2.2, '#4a5358'); [m.quad([(x, -.55, .4), (x, .35, .4), (x, .35, 2.1), (x, -.55, 2.1)], (s, 0, 0), '#d9c9a1', 0, 12) for x, s in ((1.855, -1), (1.965, 1))]
def bench_(m): m.box(-1.4, 1.2, -.5, -.12, .44, .49, '#8a6440'); [m.box(x - .03, x + .03, -.45, -.2, 0, .44, '#4a5358') for x in (-1.1, .9)]
@item
def shelter_wood(m):
    [m.box(x - .07, x + .07, y - .07, y + .07, 0, 2.2, '#7a5a3c') for x in (-1.6, 1.6) for y in (-.7, .5)]; m.box(-1.6, 1.6, -.74, -.68, .1, 2.1, '#9c7850', 0, 5); [m.box(x - .03, x + .03, -.7, .1, .1, 1.9, '#9c7850', 0, 5) for x in (-1.6, 1.6)]
    [slab(m, (-1.95, s * .95 - .1, 2.1), (1.95, s * .95 - .1, 2.1), (1.95, -.1, 2.75), (-1.95, -.1, 2.75), (0, s * .6, 1), '#5d5348', 'slate', 0, .08) for s in (-1, 1)]; bench_(m)
@item
def stop(m): cyl(m, 0, 0, 0, .1, .2, '#8d8a82', 8); cyl(m, 0, 0, .1, 2.3, .035, '#8d9294', 6); m.bar((0, -.02, 2.45), (0, .02, 2.45), .26, '#2f5f8a', 12 if m.l == 0 else 6); [m.quad([(.26 * math.cos(i * .5236), s * .022, 2.45 + .26 * math.sin(i * .5236)) for i in range(12)], (0, s, 0), '#f2ede2') for s in (-1, 1)]; m.box(-.2, .2, -.02, .02, 1.2, 1.9, '#e9e4d6')
@item
def kiosk_paris(m):
    c = '#2c4a3a'; n = 8 if m.l == 0 else 6; cyl(m, 0, 0, 0, .35, 1.15, c, n); cyl(m, 0, 0, .35, 2.3, 1.0, '#38584a', n); cyl(m, 0, 0, 2.3, 2.6, 1.25, c, n); dome(m, 0, 0, 2.6, 1.3, '#35564a', .65, n); m.ball((0, 0, 3.6), .12, c, 5)
    m.l == 0 and [m.box(-.6 + i * .42, -.25 + i * .42, 1.0, 1.06, z, z + .42, k) for z, ks in ((1.1, ('#c9503a', '#e9dcc0', '#4a7a94')), (1.6, ('#e2b83c', '#5f8a6a', '#d9d2c2'))) for i, k in enumerate(ks)]; m.box(-.7, .7, .95, 1.4, .8, .9, '#6b4a33')
@item
def column(m):
    n = 10 if m.l == 0 else 6; c = '#2c4a3a'; cyl(m, 0, 0, 0, .5, .72, c, n); cyl(m, 0, 0, .5, 3.0, .6, '#e2d8c2', n, False); cyl(m, 0, 0, 3.0, 3.2, .78, c, n); dome(m, 0, 0, 3.2, .78, '#35564a', .9, n); m.ball((0, 0, 4.0), .12, c, 5)
    for i, (a, z, h, k) in enumerate(((1.57, 1.0, 1.3, '#c9503a'), (.6, .8, 1.5, '#3f6f8a'), (2.5, .9, 1.4, '#e2b83c'), (4.0, .8, 1.4, '#8a5a78'), (5.2, 1.0, 1.3, '#5f8a6a'))):
        u = Vector((-math.sin(a), math.cos(a), 0)); N = Vector((math.cos(a), math.sin(a), 0)); p = N * .625; m.quad([p - u * .28 + Vector((0, 0, z)), p + u * .28 + Vector((0, 0, z)), p + u * .28 + Vector((0, 0, z + h)), p - u * .28 + Vector((0, 0, z + h))], N, k); m.l == 0 and m.quad([p + N * .01 - u * .2 + Vector((0, 0, z + h * .62)), p + N * .01 + u * .2 + Vector((0, 0, z + h * .62)), p + N * .01 + u * .2 + Vector((0, 0, z + h * .85)), p + N * .01 - u * .2 + Vector((0, 0, z + h * .85))], N, '#f2ede2')
@item
def kiosk(m):
    c = '#8f9a8c'; m.box(-1.3, 1.3, -1, .7, 0, 2.4, c); m.box(-1.5, 1.5, -1.15, .9, 2.4, 2.6, '#5d685c'); F = Face(m, (-1.3, .7, 0), (1, 0, 0), (0, 1, 0), 2.6); F.q(.2, 2.4, 1.0, 2.1, .01, '#d9b878', 0, 9); F.bx(.1, 2.5, .85, .95, 0, .35, '#6b4a33'); m.quad([(-1.4, .72, 2.35), (1.4, .72, 2.35), (1.4, 1.7, 2.1), (-1.4, 1.7, 2.1)], (0, .3, 1), '#2f6f8a'); m.quad([(-1.4, .72, 2.34), (1.4, .72, 2.34), (1.4, 1.7, 2.09), (-1.4, 1.7, 2.09)], (0, -.3, -1), '#24566c')
    m.l == 0 and [F.bx(.2 + i * .36, .5 + i * .36, .95, 1.25 + .1 * (i % 2), .05, .2, k) for i, k in enumerate(('#c9503a', '#e2b83c', '#5f8a6a', '#e9dcc0', '#4a7a94', '#b8456a'))]; m.l == 0 and [(m.box(x - .3, x + .3, .75, 1.1, 0, .6, k)) for x, k in ((-1.7, '#c9302a'), (1.7, '#3f78a8'))]
@item
def vending(m):
    for x, c in ((-.55, '#c9302a'), (.55, '#f2f0ea')):
        m.box(x - .5, x + .5, -.35, .35, 0, 1.85, c); F = Face(m, (x - .5, .35, 0), (1, 0, 0), (0, 1, 0), 1.0); F.q(.08, .92, .85, 1.75, .008, '#dfe8ea', 0, 10); F.q(.2, .8, .22, .42, .008, '#23262a'); F.q(.7, .9, .55, .78, .008, '#8d9294')
        if m.l == 0: [F.bx(.12 + i * .13, .2 + i * .13, z, z + .2, .01, .04, ('#c9503a', '#4a7a94', '#e2b83c', '#5f8a6a', '#f2ede2', '#7a4a30')[(i + int(z * 10)) % 6]) for z in (.92, 1.2, 1.48) for i in range(6)]
@item
def stall(m):
    [m.box(x - .04, x + .04, y - .04, y + .04, 0, 2.2 if y > 0 else 2.5, '#7a5a3c') for x in (-1.2, 1.2) for y in (-.6, .7)]; n = 6 if m.l == 0 else 3
    for i in range(n): a, b = -1.35 + 2.7 * i / n, -1.35 + 2.7 * (i + 1) / n; [m.quad([(a, -.75, 2.55), (b, -.75, 2.55), (b, .95, 2.1), (a, .95, 2.1)], (0, s * .3, s), ('#b8593a', '#e8d9b0')[i % 2]) for s in (-1, 1)]
    m.box(-1.1, 1.1, -.4, .6, .55, .7, '#8a6440'); [m.box(x - .33, x + .33, -.3, .55, .7, .85, '#9c7850') for x in (-.72, 0, .72)]; [[oct8(m, (x - .2 + .14 * (j % 4), -.12 + .2 * (j // 4), .86), .11, c) for j in range(12)] if m.l == 0 else m.box(x - .28, x + .28, -.25, .5, .85, 1.0, c) for x, c in ((-.72, '#e08a2a'), (0, '#c23b30'), (.72, '#7a9a3a'))]
@item
def rugs(m): m.bar((-1.3, 0, 1.9), (1.3, 0, 1.9), .03, '#6b4a33', 5); [m.bar((x, 0, 0), (x, 0, 1.9), .03, '#6b4a33', 5) for x in (-1.3, 1.3)]; [(m.box(x - .36, x + .36, -.02, .03, .35, 1.92, c), m.l == 0 and [m.box(x - .3, x + .3, .03, .036, z, z + .1, d) for z in (.5, .9, 1.3, 1.65)], m.l == 0 and [m.quad([(x - .16, .034, z), (x, .034, z - .12), (x + .16, .034, z), (x, .034, z + .12)], (0, 1, 0), d) for z in (.75, 1.15)]) for x, c, d in ((-.82, '#a8322a', '#e8c98a'), (0, '#2f5f8a', '#e8dcc0'), (.82, '#b8702e', '#5a2420'))]

# ---- cafés
def cafe(m, top, leg, chair, shade_=None, sets=2):
    for i in range(sets):
        x = (i - (sets - 1) / 2) * 2.1; cyl(m, x, 0, .72, .75, .36, top, 10); m.bar((x, 0, 0), (x, 0, .72), .03, leg, 5); cyl(m, x, 0, 0, .03, .2, leg, 6)
        for s in (-1, 1):
            c = x + s * .68; m.box(c - .2, c + .2, -.2, .2, .43, .47, chair); m.box(c + s * .17, c + s * .21, -.2, .2, .47, .9, chair); [m.bar((c + a * .17, b * .17, 0), (c + a * .17, b * .17, .43), .014, leg, 3) for a in (-1, 1) for b in (-1, 1)] if m.l == 0 else m.box(c - .15, c + .15, -.15, .15, .1, .43, shade(chair, .5), 0, 0, 'tu')
        if m.l == 0: cyl(m, x - .1, .08, .75, .85, .035, '#f2ede2', 6); cyl(m, x + .12, -.05, .75, .83, .04, '#b8482f', 6)
    if shade_: cyl(m, 0, -.5, 0, 2.6, .035, '#e8e2d2', 6); n = 8; r = 1.6; [[m.quad([(r * math.cos(2 * math.pi * i / n), -.5 + r * math.sin(2 * math.pi * i / n), 2.15), (r * math.cos(2 * math.pi * (i + 1) / n), -.5 + r * math.sin(2 * math.pi * (i + 1) / n), 2.15), (0, -.5, 2.7)], (math.cos(2 * math.pi * (i + .5) / n) * s * .4, math.sin(2 * math.pi * (i + .5) / n) * s * .4, s), shade_[i % 2] if s > 0 else shade(shade_[i % 2], .7)) for s in (1, -1)] for i in range(n)]
@item
def cafe_bistro(m): cafe(m, '#e9e4d6', '#2b2c2e', '#b8452f')
@item
def cafe_white(m): cafe(m, '#e2ddd0', '#8d9294', '#c9a06a', ('#f2ede2', '#f2ede2'))
@item
def cafe_red(m): cafe(m, '#8a6440', '#3a3a3a', '#7a5a3c', ('#b8322a', '#f2ead8'))
@item
def cafe_blue(m): cafe(m, '#f2f0e8', '#3f78a8', '#3f78a8', ('#f2ede2', '#3f78a8'))

# ---- two wheels
@item
def scooter(m, c='#b8452f'):
    wheel(m, -.62, 0, .23, .05); wheel(m, .62, 0, .23, .05); m.box(-.85, -.1, -.16, .16, .35, .62, c); m.box(-.1, .4, -.14, .14, .24, .32, c); m.quad([(.38, -.2, .3), (.38, .2, .3), (.56, .2, .95), (.56, -.2, .95)], (-1, 0, .2), c); m.quad([(.4, -.2, .3), (.4, .2, .3), (.58, .2, .95), (.58, -.2, .95)], (1, 0, -.2), shade(c, .9)); m.box(-.8, -.1, -.14, .14, .62, .72, '#2b2624'); m.bar((.6, 0, .25), (.5, 0, 1.05), .03, '#8d9294', 5); m.bar((.48, -.3, 1.03), (.48, .3, 1.03), .02, '#23262a', 4); m.box(.52, .64, -.08, .08, .92, 1.06, '#e8e2d2')
@item
def scooter_green(m): scooter(m, '#7fa894')
@item
def bike(m, c='#3f5f7a'):
    wheel(m, -.52, 0, .33, .018); wheel(m, .52, 0, .33, .018); B = lambda a, b, r=.016, k=c: m.bar((a[0], 0, a[1]), (b[0], 0, b[1]), r, k, 4); B((-.52, .33), (-.1, .3)); B((-.1, .3), (-.2, .78)); B((-.52, .33), (-.18, .7)); B((-.1, .3), (.36, .72)); B((-.18, .72), (.34, .78)); B((.52, .33), (.33, .92)); m.box(-.33, -.08, -.06, .06, .82, .87, '#2b2624'); m.bar((.3, -.26, .95), (.3, .26, .95), .014, '#23262a', 4); m.l == 0 and (m.box(.42, .72, -.16, .16, .72, .95, '#8a6a44'), m.box(-.8, -.35, -.07, .07, .68, .71, '#23262a'))

# ---- plants
@item
def planter(m): m.box(-.75, .75, -.3, .3, 0, .5, '#8d8a82', 'stone' if m.l == 0 else 0); [plant(m, x, 0, .5, .3, c) for x, c in ((-.48, '#c8322e'), (0, '#e2b83c'), (.48, '#d8456a'))]
@item
def planter_wood(m): m.box(-.7, .7, -.28, .28, .06, .5, '#8a6440', 0, 5); [plant(m, x, 0, .5, .28, c) for x, c in ((-.42, '#c8322e'), (0, '#f2ede2'), (.42, '#c8322e'))]
@item
def pots_clay(m):
    for x, y, r, c in ((-.5, 0, .24, '#c8322e'), (.05, -.1, .3, None), (.55, .05, .2, '#d8456a')): cyl(m, x, y, 0, r * 1.5, r * .85, '#b0603c', 8, False); cyl(m, x, y, r * 1.5, r * 1.75, r, '#b8663f', 8); plant(m, x, y, r * 1.7, r * 1.1, c)
@item
def pots_japan(m):
    for x, r, c in ((-.5, .18, '#d8456a'), (-.1, .15, None), (.25, .2, '#8f6fb0'), (.62, .14, None)): cyl(m, x, 0, 0, r * 1.6, r * .9, ('#4a5a6a', '#8a8378')[r > .16], 7); plant(m, x, 0, r * 1.5, r * 1.15, c)
@item
def tubs_olive(m): cyl(m, 0, 0, 0, .55, .36, '#b8663f', 10); cyl(m, 0, 0, .55, 1.3, .05, '#7a6a54', 5); m.ball((0, 0, 1.65), .5, '#7f8f62', 8 if m.l == 0 else 5); m.l == 0 and [m.ball((.3 * math.cos(a), .3 * math.sin(a), 1.55 + .2 * (a % 2)), .3, '#8a9a6c', 6) for a in (0, 1.6, 3.1, 4.7)]
@item
def fountain(m): m.box(-.5, .5, -.35, .5, 0, .55, '#b8b0a0', 'stone' if m.l == 0 else 0); m.box(-.42, .42, -.27, .42, .56, .565, '#5f8a94'); m.box(-.22, .22, -.5, -.3, 0, 1.35, '#a8a090', 'stone' if m.l == 0 else 0); m.box(-.28, .28, -.54, -.26, 1.35, 1.45, '#c2b9a8'); m.bar((0, -.3, 1.0), (0, -.05, .95), .025, '#8d7a4a', 5)


def run():
    stats = export('models/fronts/street.json', K, 'tools/blender/fronts/street.py'); M0 = {}
    js = os.path.join(ROOT, 'js/world/toolbox/city/street-models.js')
    for n, fn in K.items(): m = M(1, 1); fn(m); P = [q for p, *_ in m.f for q in p]; M0[n] = [round(max(abs(q.x) for q in P), 2), round(min(q.y for q in P), 2), round(max(q.y for q in P), 2), stats[n][1], stats[n][0][0], stats[n][0][1]]
    open(js, 'w').write('// Generated by tools/blender/fronts/street.py — the street furniture in models/fronts/street.json: [half its length along the road, back, front, height, triangles near, far]\nexport const STREET_MODELS = {\n' + ',\n'.join(f'  {json.dumps(n)}: {json.dumps(v)}' for n, v in M0.items()) + '\n};\n')


if __name__ == '__main__':
    if '--sheet' not in sys.argv: run()
    else:
        import fronts
        names = list(K); [fronts.META.__setitem__(n, dict(size=[1.2, 2], tints=[])) for n in K]
        for i in range(3): k = f'street{i + 1}'; fronts.SETS[k] = {n: K[n] for n in names[i * 14:i * 14 + 14]}; fronts.sheet([k])
