"""Paint for flat boards: lettering, invented sponsors, old race posters and bikefree's own mark, as coloured shapes in metres (u from left to right as it is read, v up). Whatever lies under another shape is cut out of it, so nothing flickers. No real brand, no real race's poster. [monaco polish, 28 Dec 2026]"""
import json, math, os
from functools import lru_cache
from shapely import affinity, constrained_delaunay_triangles as cdt
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
_G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glyphs.json')))
RED, CREAM, NAVY, GOLD, SEA, PINE, SKY, CORAL, WHITE, INK, LEMON, PINK = '#c8202c', '#f3e6c8', '#1e3354', '#e2a63c', '#2f8fa8', '#1f4a3c', '#8fc4cf', '#e0705a', '#f7f5f0', '#24282c', '#f0c83c', '#e8a0a8'


@lru_cache(None)
def _glyph(font, c):
    w, rings = _G[font][c]; g = Polygon()
    for r in rings: g = g.symmetric_difference(Polygon(r).buffer(0))
    return w, g
def words(t, h, font='poster', track=.03):
    """the words as one shape, h m tall from its baseline, its left end at 0; and how wide"""
    x, L = 0, []
    for c in t:
        w, g = _glyph(font, c)
        if not g.is_empty: L.append(affinity.translate(affinity.scale(g, h, h, origin=(0, 0)), x, 0))
        x += (w + track) * h
    g = unary_union(L); return affinity.translate(g, -g.bounds[0], 0), g.bounds[2] - g.bounds[0]
def fit(t, L, H, font='poster', high=.62, x=.5, y=None, track=.03):
    """words set in a board L by H: as tall as asked, or as the width allows"""
    g, w = words(t, H * high, font, track); k = min(1, L * .92 / w); g = affinity.scale(g, k, k, origin=(0, 0)); w *= k; h = H * high * k
    return affinity.translate(g, L * x - w / 2, (H - h) / 2 if y is None else H * y)
def flatten(L, H, shapes, tol=.006):
    """[(shape, colour)] from the back to the front -> what of each is seen, simplified"""
    up, out = Polygon(), []; B = box(0, 0, L, H)
    for g, c in reversed(shapes):
        g = g.intersection(B).simplify(tol); q = g.difference(up).simplify(tol * .5); up = up.union(g)
        if q.area > 1e-4: out.append((q.buffer(0), c))
    return out[::-1]
def parts(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 2e-4]
def cells(shapes, L, step=3.0):
    """each colour's triangles, cut where the board's straight pieces meet: (piece, colour, [(u, v)] * 3)"""
    for i in range(max(1, round(L / step))):
        B = box(i * step, -1, i * step + step, 9)
        for g, c in shapes:
            for q in parts(g.intersection(B)):
                for t in cdt(q).geoms: yield i, c, q.area, list(t.exterior.coords)[:3]

disc = lambda x, y, r, n=6: Point(x, y).buffer(r, n)
def stroke(P, w, cap='round'): return LineString(P).buffer(w / 2, 3, cap_style=cap)
def wave(L, y, a, n, low=-1): return Polygon([(0, low)] + [(L * i / (n * 6), y + a * math.sin(i / 6 * 2 * math.pi)) for i in range(n * 6 + 1)] + [(L, low)])
def rays(x, y, L, n, c, a0=0, a1=math.pi): return [(Polygon([(x, y), (x + L * math.cos(a), y + L * math.sin(a)), (x + L * math.cos(b), y + L * math.sin(b))]), c) for i in range(0, n, 2) for a, b in [(a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n)]]


def rider(x, y, k, body, bike, skin='#c98f68', wheel=None):
    """a cyclist bent over the bars, looking to the right; wheels 2 * .34 k tall, all in all about 1.6 k by 1.5 k"""
    p = lambda a, b: (x + a * k, y + b * k); R = .335; W = wheel or bike; o = []
    for cx in (-.5, .52): o.append((disc(*p(cx, R), R * k).difference(disc(*p(cx, R), (R - .055) * k)), W))
    bb, st, hd = (-.05, .30), (-.18, .86), (.40, .86)
    for a, b in ((bb, st), (st, hd), (bb, hd), ((-.5, R), bb), ((-.5, R), st), ((.52, R), hd)): o.append((stroke([p(*a), p(*b)], .05 * k), bike))
    o.append((stroke([p(.40, .90), p(.56, .92), p(.62, .82), p(.54, .74)], .045 * k), bike)); o.append((stroke([p(-.26, .92), p(-.08, .93)], .07 * k), bike))
    o.append((stroke([p(-.17, .98), p(.16, .68), p(.02, .24)], .13 * k), INK if body != INK else RED)); o.append((stroke([p(.16, .68), p(.02, .24), p(.14, .20)], .085 * k), skin)); o.append((stroke([p(-.02, .20), p(.15, .19)], .08 * k), WHITE))
    o.append((stroke([p(-.17, 1.0), p(.02, 1.22), p(.30, 1.26)], .25 * k), body)); o.append((stroke([p(.30, 1.24), p(.38, .98), p(.56, .92)], .085 * k), skin)); o.append((disc(*p(.48, 1.40), .115 * k), skin)); o.append((Polygon([p(.34, 1.42), p(.40, 1.54), p(.52, 1.555), p(.62, 1.46), p(.62, 1.42)]).buffer(.012 * k), RED if body != RED else WHITE))
    return o
def boat(x, y, k, sail, hull): return [(Polygon([(x - .36 * k, y), (x + .40 * k, y), (x + .28 * k, y - .13 * k), (x - .26 * k, y - .13 * k)]), hull), (Polygon([(x - .02 * k, y + .05 * k), (x - .02 * k, y + .98 * k), (x + .34 * k, y + .07 * k)]), sail), (Polygon([(x - .07 * k, y + .05 * k), (x - .07 * k, y + .80 * k), (x - .32 * k, y + .08 * k)]), sail)]
def palm(x, y, h, trunk, leaf):
    o = [(stroke([(x, y), (x + .04 * h, y + .5 * h), (x + .02 * h, y + h)], .055 * h), trunk)]
    for a in (-.5, .1, .75, math.pi - .75, math.pi - .1, math.pi + .5): c, s = math.cos(a), math.sin(a); t = (x + .02 * h, y + h); m = (t[0] + .26 * h * c, t[1] + .26 * h * s + .08 * h); e = (t[0] + .50 * h * c, t[1] + .42 * h * s - .10 * h); o.append((Polygon([t, (m[0], m[1] + .055 * h), e, (m[0], m[1] - .055 * h)]), leaf))
    return o
def lemon(x, y, k, a=0): g = affinity.rotate(affinity.scale(disc(x, y, .3 * k), 1.35, 1).union(disc(x + .42 * k, y, .07 * k)), a, origin=(x, y)); q = affinity.rotate(Polygon([(x - .38 * k, y + .04 * k), (x - .62 * k, y + .26 * k), (x - .80 * k, y + .16 * k), (x - .60 * k, y + .02 * k)]), a, origin=(x, y)); return [(q, '#4f7a3a'), (g, LEMON)]


# ---- boards of 3 m and of 6 m: old posters, each a small scene
H = 1.04
def sunset(L): r = .40; x = L * .30; return [(box(0, 0, L, H), GOLD), *rays(x, .30, 7, 26, '#f0c060'), (disc(x, .30, r, 8), RED), (wave(L, .34, .035, round(L * 1.2)), SEA), (wave(L, .17, .03, round(L * 1.2)), NAVY), *boat(L * .68, .34, .62, CREAM, INK), *([*boat(L * .86, .30, .40, CREAM, INK)] if L > 4 else [])]
def racers(L, body=RED, back=CREAM): n = 2 if L < 4 else 4; return [(box(0, 0, L, H), back), *[(Polygon([(L * i / 9 * 1.2 - .5, 0), (L * i / 9 * 1.2 - .3, 0), (L * i / 9 * 1.2 + .1, H), (L * i / 9 * 1.2 - .1, H)]), SKY if back == CREAM else '#2f4a72') for i in range(10)], (box(0, 0, L, .11), INK if back == CREAM else GOLD), *[s for i in range(n) for s in rider(L * (i + .5) / n + .02, .11, .58, [body, NAVY if back == CREAM else CREAM, GOLD, PINE][i], INK if back == CREAM else WHITE)]]
def riviera(L): return [(box(0, 0, L, H), SKY), (disc(L * .5, .62, .24), WHITE), (Polygon([(0, 0), (0, .62), (L * .16, .84), (L * .30, .55), (L * .52, .42), (L * .7, .30), (L, .26), (L, 0)]), '#6f8f6a'), *[(box(L * .05 + .17 * i, .10, L * .05 + .17 * i + .13, .34 + .10 * ((i * 7) % 4)), [CREAM, CORAL, GOLD, PINK][i % 4]) for i in range(int(L * 1.7))], (wave(L, .15, .025, round(L * 1.4)), SEA), *palm(L * .78, .08, .62, '#8a5a3a', PINE), *palm(L * .92, .08, .48, '#8a5a3a', PINE)]
def lemons(L): return [(box(0, 0, L, H), '#2f6a86'), *[s for i in range(round(L * 1.3)) for s in lemon(.45 + i / 1.3, .30 + .44 * (i % 2), .78, 24 if i % 2 else -18)]]
def speed(L, a=NAVY, b=RED, c=WHITE): return [(box(0, 0, L, H), a), *[(Polygon([(u, 0), (u + w, 0), (u + w + .55, H), (u + .55, H)]), k) for u, w, k in ((L * .12, .22, b), (L * .12 + .34, .10, c), (L * .55, .34, b), (L * .55 + .46, .14, c), (L * .55 + .70, .06, c))]]
def chequer(L, a=INK, b=WHITE): s = H / 4; return [(box(0, 0, L, H), b), (unary_union([box(i * s, j * s, i * s + s, j * s + s) for i in range(math.ceil(L / s)) for j in range(4) if (i + j) % 2]), a)]
def regatta(L): return [(box(0, 0, L, H), '#f0b8a0'), (disc(L * .82, .78, .17, 8), CREAM), (wave(L, .30, .03, round(L * 1.3)), SEA), *[s for i in range(round(L * .8)) for s in boat(.62 + 1.25 * i, .32 + .05 * (i % 2), .60 + .12 * (i % 2), [RED, WHITE, GOLD, NAVY][i % 4], INK)], (wave(L, .13, .025, round(L * 1.3)), NAVY)]
def cards(L):
    o = [(box(0, 0, L, H), PINE)]; heart = lambda x, y, k: unary_union([disc(x - .13 * k, y + .08 * k, .16 * k), disc(x + .13 * k, y + .08 * k, .16 * k), Polygon([(x - .275 * k, y + .02 * k), (x + .275 * k, y + .02 * k), (x, y - .34 * k)])]); dia = lambda x, y, k: Polygon([(x, y + .32 * k), (x + .23 * k, y), (x, y - .32 * k), (x - .23 * k, y)])
    for i in range(round(L * 1.15)): x = .48 + i / 1.15; a = (-12, 8, -5, 14)[i % 4]; T = lambda g: affinity.rotate(g, a, origin=(x, H / 2)); o += [(T(box(x - .30, .10, x + .30, H - .10)), WHITE), (T([heart(x, .54, .8), dia(x, .52, .9)][i % 2]), RED if i % 3 else INK)]
    return o
def dive(L):
    o = [(box(0, 0, L, H), LEMON), (disc(L * .5, .62, .30, 9), '#f7dc7a')]
    for i in range(round(L / 1.5)):
        x = .18 + 1.5 * i; P = lambda *q: [(x + a, b) for a, b in q]; o += [(stroke(P((0, .86), (.30, .84), (.52, .76)), .085), '#b86a3c'), (stroke(P((.50, .77), (.62, .69), (.74, .58)), .17), [RED, NAVY, PINE, CORAL][i % 4]), (stroke(P((.76, .58), (.88, .44), (1.02, .27)), .06), '#b86a3c'), (disc(x + .89, .49, .085, 5), '#b86a3c'), (disc(x + .905, .505, .08, 5), WHITE)]
    return o + [(wave(L, .22, .035, round(L * 1.2)), SEA), (wave(L, .10, .03, round(L * 1.2)), NAVY)]
def wheel(L): return [(box(0, 0, L, H), NAVY), *[q for i in range(round(L / 1.5)) for x in (.75 + 1.5 * i,) for q in ((disc(x, .54, .44, 8).difference(disc(x, .54, .39, 8)), CREAM), (unary_union([stroke([(x, .54), (x + .41 * math.cos(a), .54 + .41 * math.sin(a))], .025) for a in [j * math.pi / 4 for j in range(8)]]), CREAM), *[(disc(x + .415 * math.cos(a), .54 + .415 * math.sin(a), .075, 4), [RED, GOLD, CORAL, SKY][j % 4]) for j, a in enumerate([j * math.pi / 4 for j in range(8)])])], (box(0, 0, L, .07), GOLD)]
POSTERS = [sunset, racers, riviera, lemons, lambda L: racers(L, GOLD, NAVY), speed, regatta, cards, dive, wheel]


# ---- sponsors: names made up for this race
def _mark(kind, x, y, r, a, b):
    if kind == 'wheel': return [(disc(x, y, r).difference(disc(x, y, r * .78)), a), *[(stroke([(x, y), (x + r * .85 * math.cos(q), y + r * .85 * math.sin(q))], r * .09), a) for q in [i * math.pi / 4 for i in range(8)]], (disc(x, y, r * .2), a)]
    if kind == 'cup': return [(Polygon([(x - r * .8, y + r * .35), (x + r * .55, y + r * .35), (x + r * .35, y - r * .7), (x - r * .6, y - r * .7)]), a), (disc(x + r * .62, y, r * .34).difference(disc(x + r * .62, y, r * .18)), a), *[(stroke([(x - r * .4 + r * .4 * i, y + r * .55), (x - r * .28 + r * .4 * i, y + r * .75), (x - r * .4 + r * .4 * i, y + r * .98)], r * .13), a) for i in range(2)]]
    if kind == 'cone': return [(Polygon([(x - r * .55, y + .1 * r), (x + r * .55, y + .1 * r), (x, y - r)]), b), (disc(x - r * .28, y + r * .28, r * .36), PINK), (disc(x + r * .30, y + r * .28, r * .36), CREAM), (disc(x, y + r * .62, r * .36), a)]
    if kind == 'sail': return boat(x, y - r * .6, r * 1.7, a, b)
    if kind == 'sun': return [(unary_union([stroke([(x + r * .62 * math.cos(q), y + r * .62 * math.sin(q)), (x + r * math.cos(q), y + r * math.sin(q))], r * .15) for q in [i * math.pi / 5 for i in range(10)]]), a), (disc(x, y, r * .48), a)]
    if kind == 'fish': return [(affinity.scale(disc(x - r * .1, y, r * .55, 7), 1.35, .8), a), (Polygon([(x + r * .45, y), (x + r * 1.0, y + r * .5), (x + r * .85, y), (x + r * 1.0, y - r * .5)]), a), (disc(x - r * .5, y + r * .12, r * .10, 4), b)]
    if kind == 'plane': return [(Polygon([(x - r, y - r * .1), (x + r * .9, y + r * .12), (x + r, y), (x + r * .9, y - r * .14), (x - r * .9, y - r * .28)]), a), (Polygon([(x - r * .1, y), (x - r * .45, y + r * .85), (x - r * .15, y + r * .85), (x + r * .4, y)]), b), (Polygon([(x - r * .1, y - r * .1), (x - r * .45, y - r * .8), (x - r * .15, y - r * .8), (x + r * .4, y - r * .1)]), b)]
    if kind == 'lemon': return lemon(x, y, r * 1.6, 20)
    if kind == 'watch': return [(disc(x, y, r * .86), a), (disc(x, y, r * .68), b), (stroke([(x, y + r * .45), (x, y), (x + r * .3, y - r * .1)], r * .12), a), (box(x - r * .1, y + r * .84, x + r * .1, y + r * 1.05), a)]
    return []
SPONSORS = [("CAFÉ MISTRELLO", 'swing', '#5a2f22', CREAM, 'cup', GOLD), ("VÉLOS GARRIVANE", 'black', LEMON, INK, 'wheel', RED), ("GELATI ORSOLLO", 'round', '#f2b8c0', RED, 'cone', GOLD), ("YACHTS VELMARO", 'poster', WHITE, NAVY, 'sail', RED), ("LIMONADE CITRELUNE", 'swing', '#3f8f5a', WHITE, 'lemon', LEMON), ("HOTEL MIRELUNA", 'poster', NAVY, GOLD, 'sun', GOLD), ("MONTRES TIQUELLE", 'black', INK, WHITE, 'watch', RED),
            ("SARDINES PICOLETTE", 'round', '#8fc4cf', NAVY, 'fish', CORAL), ("AÉRO VALDERIS", 'black', '#e0705a', WHITE, 'plane', NAVY), ("THÉ MARIVELLE", 'poster', PINE, CREAM, 'cup', GOLD), ("BISCUITS FANTOLET", 'swing', CREAM, '#8a4a2a', 'sun', CORAL), ("SAVON LUMORINE", 'swing', '#b8a4d0', '#3a2a5a', 'sun', WHITE)]
def sponsor(i, L):
    t, font, ground, ink, mark, second = SPONSORS[i % len(SPONSORS)]; r = .33; g, w = words(t, H * .50, font); k = min(1, (L - 1.35) / w); g = affinity.scale(g, k, k, origin=(0, 0)); w *= k; h = H * .50 * k; x0 = (L - (w + .95)) / 2
    return [(box(0, 0, L, H), ground), (box(0, 0, L, .07), second), (box(0, H - .07, L, H), second), *_mark(mark, x0 + r, H / 2, r, ink, second), (affinity.translate(g, x0 + .95, (H - h) / 2), ink)]
def bikefree(L, ground='#f07a24', ink=WHITE): r = .30; g, w = words('bikefree', H * .56, 'round', .0); k = min(1, (L - 1.1) / w); g = affinity.scale(g, k, k, origin=(0, 0)); w *= k; x0 = (L - (w + .78)) / 2; return [(box(0, 0, L, H), ground), *_mark('wheel', x0 + r, H / 2, r, ink, ink), (affinity.translate(g, x0 + .78, H * .5 - H * .28 * k), ink)]
def name(t, L, ground, ink): return [(box(0, 0, L, H), ground), (box(0, 0, L, .08), ink), (fit(t, L, H, 'poster', .60, y=.21), ink)]


if __name__ == '__main__':      # every board on one sheet, to look at: python3 -m monaco.art out.png (in tools/)
    import sys
    from PIL import Image, ImageDraw
    S = [(9, name('LA RASCASSE', 9, '#e8c33c', '#a8202a')), (12, name('CRITERIUM DU ROCHER', 12, RED, WHITE)), *[(9, sponsor(i, 9)) for i in range(len(SPONSORS))], (6, bikefree(6)), *[(L, p(L)) for p in POSTERS for L in (3, 6)], (3, chequer(3))]; k = 110; im = Image.new('RGB', (1960, 1500), '#888'); d = ImageDraw.Draw(im); x = y = 12; n = 0
    for L, s in S:
        if x + L * k > 1950: x = 12; y += 130
        for i, c, a, t in cells(flatten(L, H, s), L): d.polygon([(x + u * k, y + (H - v) * k) for u, v in t], fill=c); n += 1
        x += L * k + 14
    im.save(sys.argv[1]); print('triangles', n, 'boards', len(S))
