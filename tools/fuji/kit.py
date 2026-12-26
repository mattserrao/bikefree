#!/usr/bin/env python3
"""[fuji treatment, 26 Dec 2026] What stands along Mount Fuji's road, as one street kit (format and helpers: tools/pittsburgh_kit.py; timber, tiles and lattices: tools/tokyo/oldtown_kit.py).
fu_…: a provincial shopping street of about 1960: wooden houses behind flat fronts of copper, mortar and tile, awnings, painted boards, lily-of-the-valley lamps, wires; the copper gate over the road; pavement in ten-metre lengths.
fg_…: the Fifth Station: low timber lodges under steep metal roofs, its small shrine, banners, cairns, posts and ropes, lava; the small finds.
The boards say what a shop sells (bread, sake, medicine …), nobody's name; their letters are cut from Noto Sans CJK (SIL Open Font License) into flat faces.
  python3 tools/fuji/kit.py [-v]      → models/fuji/street.json      a model's front is −z, a house's front stands at z 0; y up; metres"""
import functools, gzip, json, math, os, random, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
from tokyo import oldtown_kit as ot
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
def thing(name, reach=110, foot=0, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
WOOD, WOOD2, DARK, COPPER, COPPER2, MORTAR, TILE, IRON, PAPER, STONE = '#5a4232', '#7b5b41', '#3a2c24', '#5f8f7c', '#4b7566', '#d6cab2', '#4a5660', '#2c3032', '#ffd08a', '#8e8a83'


# ---------------------------------------------------------------------------------------------------------------- letters
@functools.lru_cache(None)
def glyphs(text, bold=True):
    """[(x, y) ×3 …] faces of a word 1 m high, letters under each other or side by side as asked by sign()"""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    import shapely
    from shapely.geometry import Polygon
    out = []
    for ch in text:
        p = TextPath((0, 0), ch, size=1, prop=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')); R = [Polygon(q).buffer(0) for q in p.to_polygons(closed_only=True) if len(q) > 3]; g = Polygon()
        for q in sorted(R, key=lambda q: -q.area): g = g.symmetric_difference(q)
        g = g.simplify(.012); T = [t for part in getattr(g, 'geoms', [g]) if part.area > 1e-4 for t in shapely.constrained_delaunay_triangles(part).geoms]; out.append([np.array(t.exterior.coords)[:3] for t in T])
    return out
def word(m, text, x, y, z, size, col, glow=.5, down=False, face=-1):
    """letters round x, their middle at y, on a board that looks along −z (face 1: +z; 'l'/'r': a board across the pavement, seen from either end of the street)"""
    n = len(text); G = glyphs(text)
    for i, T in enumerate(G):
        u0, v0 = (0, (n / 2 - i - .5) * size * 1.06) if down else ((i - n / 2 + .5) * size * 1.04, 0)
        for t in T:
            q = [(u0 + (a - .5) * size, v0 + (b - .38) * size) for a, b in t]
            if face == -1: v, nn = [(x - u, y + w, z) for u, w in q], (0, 0, -1)
            elif face == 1: v, nn = [(x + u, y + w, z) for u, w in q], (0, 0, 1)
            elif face == 'l': v, nn = [(x, y + w, z + u) for u, w in q], (-1, 0, 0)
            else: v, nn = [(x, y + w, z - u) for u, w in q], (1, 0, 0)
            a, b, c = (np.array(k) for k in v); flip = np.dot(np.cross(b - a, c - a), nn) < 0; m.add(v, [nn] * 3, rgb(col), [0, 2, 1] if flip else [0, 1, 2], glow)
def fr(m, x0, x1, y0, y1, z, col, glow=0, gloss=0): m.quad((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), col, glow, gloss)


# ---------------------------------------------------------------------------------------------------------------- the shops
def panes(m, x0, x1, y0, y1, z, far, glow=.75, cols=2, rows=3, col=WOOD2, light=PAPER):
    fr(m, x0, x1, y0, y1, z, tint(light, .86 + .2 * m.R.random()), glow, .2)
    if far: return
    for i in range(cols + 1): x = x0 + (x1 - x0) * i / cols; m.box(x, y0, z - .03, .05, y1 - y0, .05, col, glow=.04)
    for j in range(rows + 1): m.box((x0 + x1) / 2, y0 + (y1 - y0) * j / rows - .025, z - .03, x1 - x0, .05, .05, col, glow=.04)
def awning(m, x0, x1, y, out, far, a, b):
    n = 1 if far else max(4, round((x1 - x0) / .38)); w = (x1 - x0) / n
    for i in range(n):
        c = (a if i % 2 == 0 else b) if not far else tint(a, 1.1); u, v = x0 + i * w, x0 + (i + 1) * w; m.quad((v, y - .62, -out), (u, y - .62, -out), (u, y, -.02), (v, y, -.02), c, .06, both=True); fr(m, u, v, y - .84, y - .62, -out, c, .08)
    if not far: [m.rod((x, y - .62, -out), (x, y - .7, -.05), .018, .018, 4, IRON) for x in (x0 + .05, x1 - .05)]
def shop(W, D, bays, seed, skin, face=MORTAR, H=6.9, sign=('', '#1f3b57', '#f6efe0'), blade=None, awn=None, roof=TILE, up='sash', top='flat', wares=0, extra=None):
    """a wooden house of two floors behind its street front. bays: g glazed doors, o open to the street, s a shutter still down, t show window, d a house door"""
    def f(far):
        m = M(seed); n = len(bays); bw = W / n; h1 = 3.0; yr = 5.5
        # the house behind: weatherboards, a tiled roof along the street
        for s in (-1, 1):
            x = s * (W / 2 - .02); A, B = ((x, 0, D), (x, 0, .3)) if s < 0 else ((x, 0, .3), (x, 0, D)); m.quad(A, B, (B[0], yr, B[2]), (A[0], yr, A[2]), tint(DARK, 1.12), .03); mid = (D + .3) / 2; tri = [(x, yr, .3), (x, yr, D), (x, yr + 1.75, mid)]; m.add(tri, [(s, 0, 0)] * 3, rgb(tint(DARK, 1.2)), [0, 1, 2] if s > 0 else [0, 2, 1], .03)
            if not far:
                for y in np.arange(.5, yr, .5): m.box(x + s * .02, y, (D + .3) / 2, .04, .035, D - .3, tint(DARK, .8))
                m.box(x + s * .04, 1.5, D * .55, .06, 1.1, 1.2, WOOD2, glow=.04); m.quad(*(((x + s * .08, 1.6, D * .55 + s * -.5), (x + s * .08, 1.6, D * .55 + s * .5), (x + s * .08, 2.5, D * .55 + s * .5), (x + s * .08, 2.5, D * .55 + s * -.5))[::1 if s > 0 else 1]), '#ffce86', .62, both=True); m.box(x + s * .1, 2.52, D * .55, .08, .06, 1.2, WOOD2); m.box(x + s * .1, 2.03, D * .55, .05, .04, 1.0, WOOD2); m.box(x + s * .1, 1.6, D * .55, .05, .92, .04, WOOD2)
        m.quad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, yr, D), (-W / 2, yr, D), tint(DARK, 1.1), .03)
        ot.tiles(m, W + .3, -.05 if top == 'eaves' else .25, yr - .1, (D + .3) / 2, yr + 1.75, far, roof); ot.tiles(m, W + .3, D + .5, yr - .22, (D + .3) / 2, yr + 1.75, True, roof); ot.ridge(m, W + .3, yr + 1.75, (D + .3) / 2, far, roof)
        # the front: one flat face, its foot tiled, its head finished
        c2 = tint(face, .86); HH = yr if top == 'eaves' else H; fr(m, -W / 2, W / 2, h1, HH, 0, face, .05); [m.quad((s * W / 2, 0, .34 if s < 0 else 0), (s * W / 2, 0, 0 if s < 0 else .34), (s * W / 2, HH, 0 if s < 0 else .34), (s * W / 2, HH, .34 if s < 0 else 0), c2, .04) for s in (-1, 1)]; m.quad((-W / 2, HH, .34), (W / 2, HH, .34), (W / 2, HH, 0), (-W / 2, HH, 0), c2); m.quad((-W / 2, yr, .34), (W / 2, yr, .34), (W / 2, HH, .34), (-W / 2, HH, .34), c2, .02)
        if top == 'flat': m.box(0, HH - .02, .14, W + .16, .16, .5, tint(face, 1.08), glow=.05); m.box(0, HH - .55, -.03, W + .02, .09, .1, tint(face, .8), glow=.03)
        if top == 'step': m.box(0, HH, .17, W * .56, .5, .34, face, glow=.05); m.box(0, HH + .5, .15, W * .56 + .14, .12, .48, tint(face, 1.1), glow=.05); [m.box(s * W * .39, HH, .17, W * .2, .14, .42, tint(face, 1.1), glow=.05) for s in (-1, 1)]
        if top == 'round' and not far:
            k = 12; r = W * .24; pts = [(r * math.cos(t), HH + .72 * math.sin(t)) for t in np.linspace(0, math.pi, k + 1)]
            for (a, b), (c, d) in zip(pts, pts[1:]): m.quad((a, HH, 0), (c, HH, 0), (c, d, 0), (a, b, 0), face, .06, both=True); m.quad((a, b, -.03), (c, d, -.03), (c, d, .3), (a, b, .3), tint(face, 1.1), .05, both=True)
        if skin == 'copper' and not far:      # sheets laid in rows of diamonds: their seams
            for y in np.arange(h1 + .3, HH - .3, .55): m.box(0, y, -.012, W, .025, .03, COPPER2)
            for i in range(round(W / .7)): m.box(-W / 2 + (i + .5) * W / round(W / .7), h1 + .1, -.01, .025, HH - h1 - .3, .025, COPPER2)
        if skin == 'tile' and not far:
            for y in np.arange(h1 + .2, HH - .2, .3): m.box(0, y, -.004, W, .012, .016, tint(face, .78))
        # upstairs
        if up == 'sash':
            k = 2 if W < 8 else 3
            for i in range(k): x = (i - (k - 1) / 2) * W / k; w = W / k * .33; m.box(x, 4.35, -.02, w * 2 + .2, 1.5, .1, tint(WOOD2, 1.05), glow=.04); panes(m, x - w, x + w, 4.45, 5.75, -.08, far, .62 if (i * 5 + seed) % 3 else .10, 4 if w > .8 else 3, 3, light=PAPER if (i * 5 + seed) % 3 else '#55606a'); m.box(x, 4.27, -.12, w * 2 + .34, .08, .3, tint(face, .75), glow=.04)
        elif up == 'rail': ot.up_slats(m, W, 3.95, yr - .25, far, seed)
        # downstairs
        m.box(0, 0, .12, W, .10, .5, STONE); m.box(0, -1.1, D / 2, W, 1.12, D, '#6c6862')
        for i, b in enumerate(bays):
            x0, x1 = -W / 2 + i * bw + .10, -W / 2 + (i + 1) * bw - .10
            if far: fr(m, x0, x1, .1, 2.45, .02, '#7e8a90' if b == 's' else '#ffc67e', .03 if b == 's' else .7); continue
            if b == 'o': ot.goods(m, x0, x1, 1.6, seed + wares); m.quad((x0, .1, 1.6), (x0, .1, 0), (x0, 2.5, 0), (x0, 2.5, 1.6), '#a87a4a', .35, both=True); m.quad((x1, .1, 0), (x1, .1, 1.6), (x1, 2.5, 1.6), (x1, 2.5, 0), '#a87a4a', .35, both=True); m.quad((x0, 2.48, 0), (x1, 2.48, 0), (x1, 2.48, 1.6), (x0, 2.48, 1.6), '#e0b070', .55, both=True); m.quad((x0, .1, 0), (x0, .1, 1.6), (x1, .1, 1.6), (x1, .1, 0), '#6a5a4a', .15, both=True)
            elif b == 'g':
                for j in (0, 1): a, c = x0 + (x1 - x0) * j / 2, x0 + (x1 - x0) * (j + 1) / 2; m.box((a + c) / 2, .1, .06 - .05 * j, c - a, .5, .05, WOOD2, glow=.05); panes(m, a + .03, c - .03, .6, 2.42, .04 - .05 * j, far, .85, 2, 4)
            elif b == 't':      # a show window: a tiled sill, wares on two shelves in the light
                m.box((x0 + x1) / 2, .1, .1, x1 - x0, .62, .3, tint(face, .72), glow=.03); m.quad((x1, .72, .9), (x0, .72, .9), (x0, 2.42, .9), (x1, 2.42, .9), '#ffd99a', .85); [m.quad((x, .72, 0), (x, .72, .9), (x, 2.42, .9), (x, 2.42, 0), '#e6b878', .5, both=True) for x in (x0, x1)]
                for y in (.74, 1.45):
                    m.box((x0 + x1) / 2, y - .03, .5, x1 - x0, .04, .5, '#e9dcc0', glow=.4); x = x0 + .15
                    while x < x1 - .15: w = m.R.uniform(.12, .28); m.box(x + w / 2, y, .5, w, m.R.uniform(.14, .42), .2, ['#c8402e', '#3f6f8a', '#e8b84a', '#f2ead8', '#5a7a4a', '#d98a9a'][m.R.integers(6)], glow=.45); x += w + .09
                for x in (x0, (x0 + x1) / 2, x1): m.box(x, .72, -.02, .05, 1.7, .05, tint(face, .6))
            elif b == 's':
                fr(m, x0, x1, .1, 2.45, .03, '#8d989c', .02, .15); [m.box((x0 + x1) / 2, y, .015, x1 - x0, .02, .03, '#737e82') for y in np.arange(.2, 2.45, .16)]
            elif b == 'd': m.box((x0 + x1) / 2, .1, .06, x1 - x0, 2.35, .06, WOOD2, glow=.04); ot.slats(m, x0 + .1, x1 - .1, .7, 2.3, .01, far, .12, glow=.6)
        for i in range(n + 1): m.box(-W / 2 + i * bw, .1, .0, .2, 2.5, .2, tint(face, .82) if skin != 'wood' else WOOD, glow=.04)
        m.box(0, 2.5, .0, W, .5, .22, tint(face, .9) if skin != 'wood' else WOOD, glow=.05)
        if awn: awning(m, -W / 2 + .1, W / 2 - .1, 3.02, 1.25, far, *awn)
        # the board over the shop, a lit strip under its hood; a blade across the pavement
        t, bg, ink = sign
        if t: w = min(W - .5, len(t) * .86 + .7); m.box(0, 3.16, -.13, w, .92, .16, bg, glow=.10); m.box(0, 4.08, -.2, w + .16, .07, .34, tint(bg, .7)); word(m, t, 0, 3.62, -.255, .72 if not far else .72, ink, .62) if not far else fr(m, -w * .36, w * .36, 3.38, 3.86, -.22, ink, .35)
        if blade: tx, bg2, ink2 = blade; L = len(tx) * .5 + .3; x = W / 2 - .35; m.box(x, 5.9 - L, -.62, .12, L, .62, bg2, glow=.28); [word(m, tx, x + s * .105, 5.9 - L / 2, -.62, .46, ink2, .75, True, 'r' if s > 0 else 'l') for s in (-1, 1)] if not far else None; [m.box(x, y, -.2, .04, .04, .4, IRON) for y in (5.7, 6.1 - L)]
        if extra and not far: extra(m, W)
        return m
    return f
def pots(m, W): ot.pots(m, W)
def crates(m, W):
    for i in range(3):
        x = -W / 2 + .6 + i * .62; m.box(x, .12, -.62, .56, .3, .44, '#a8804e', glow=.05); [m.ball(x - .18 + .12 * (j % 4), .45, -.76 + .13 * (j // 4), .07, ['#d8562e', '#7a9a3a', '#e6b83a'][i], 6, glow=.12) for j in range(12)]
def pole(m, W):      # the barber's
    x = -W / 2 + .3; m.lathe(x, 1.2, -.3, [(.13, 0), (.13, .1), (.10, .1), (.10, .95), (.13, .95), (.13, 1.05), (.02, 1.15)], 12, '#dfe5e8', .1, .3)
    for i in range(9): a = i * .7; m.box(x + math.cos(a) * .1, 1.32 + i * .09, -.3 + math.sin(a) * .1, .1, .06, .1, ('#c22f35', '#2f55a0', '#f4f4f0')[i % 3], yaw=-a, glow=.4)
def jars(m, W): ot.barrels(m, W)
G = [7, '#ffc684', .5, 1.6]
thing('fu_pan', 420, 0, G)(shop(7.4, 9, 'tgt', 11, 'mortar', '#e4d3ac', sign=('パン', '#b8452f', '#fff3dc'), blade=('牛乳', '#f3efe2', '#28558a'), awn=('#c8483a', '#f4ecd9'), extra=pots, top='round'))
thing('fu_sake', 420, 0, G)(shop(9.6, 10, 'oogd', 12, 'wood', '#6d5240', sign=('酒', '#2b2a2c', '#f0d68e'), blade=('地酒', '#2d3f56', '#f6efe0'), up='rail', top='eaves', extra=jars, wares=2))
thing('fu_meshi', 420, 0, G)(shop(6.8, 9, 'gg', 13, 'copper', COPPER, sign=('食堂', '#f2e7cc', '#a5281f'), blade=('うどん', '#b03a2c', '#fff3dc'), extra=ot.bench, top='step'))
thing('fu_tabako', 420, 0, G)(shop(4.6, 7, 'og', 14, 'mortar', '#c9b9a0', H=6.3, sign=('たばこ', '#a5281f', '#fff3dc'), awn=('#3d6f5c', '#efe6cf'), wares=1))
thing('fu_rihatsu', 420, 0, G)(shop(5.6, 8, 'tg', 15, 'tile', '#a9c3c6', sign=('理容', '#f4f0e6', '#2f55a0'), extra=pole))
thing('fu_shashin', 420, 0, G)(shop(7.0, 9, 'tg', 16, 'mortar', '#d5bda6', sign=('写真館', '#3a4a42', '#f3e6c4'), up='sash', top='step', extra=pots))
thing('fu_kusuri', 420, 0, G)(shop(6.6, 9, 'gt', 17, 'copper', '#6f9a86', sign=('くすり', '#f3efe2', '#1d6a4c'), blade=('薬', '#1d6a4c', '#f3efe2'), top='flat'))
thing('fu_yaoya', 420, 0, G)(shop(7.8, 9, 'ooo', 18, 'wood', '#7a5d46', sign=('青果', '#2f6a3e', '#fff3dc'), up='rail', top='eaves', awn=('#3f7f52', '#f1ead6'), extra=crates))
thing('fu_denki', 420, 0, G)(shop(6.2, 8, 'tt', 19, 'tile', '#d9d2bf', sign=('電器', '#28558a', '#ffe9a8'), blade=('ラジオ', '#e6b83a', '#3a2c24')))
thing('fu_jitensha', 420, 0, G)(shop(8.2, 9, 'ogs', 20, 'mortar', '#bfae92', sign=('自転車', '#f0e6cc', '#28558a'), awn=('#2f5f8f', '#efe6cf')))
thing('fu_ryokan', 420, 0, G)(shop(11.0, 11, 'dgdd', 21, 'wood', '#6a4e3b', sign=('旅館', '#e9dcc0', '#2b2a2c'), up='rail', top='eaves', extra=pots))
thing('fu_shimete', 420, 0, G)(shop(6.0, 9, 'sg', 22, 'mortar', '#b7b3a4', sign=('金物', '#4a3a30', '#f3e6c4')))
thing('fu_soba', 420, 0, G)(shop(5.8, 8, 'dg', 23, 'wood', '#75573f', sign=('そば', '#efe2c2', '#3a2c24'), up='rail', top='eaves', extra=ot.pots))
for i, (W, D, b, c) in enumerate(((8, 8, 'wld', '#8b7a63'), (9.5, 8.5, 'lwdl', '#a2927a'), (7, 7.5, 'wd', '#77664f'))): thing(f'fu_ie{i}', 420, 0)(ot.house(W, D, b, ot.up_slats, 40 + i, c, h1=2.8, h2=2.2, lamps='none', rise=2.0))      # plain houses: the back streets


@thing('fu_kado', 400, 0, G)
def kado(far):      # what closes the end of a side lane: a garden wall and a pine behind it, a lamp
    m = M(5); m.box(0, 0, .3, 8, 1.9, .24, '#b9a888', glow=.03); m.box(0, 1.9, .3, 8.1, .10, .6, TILE); m.box(0, 2.0, .3, 8.1, .12, .3, tint(TILE, 1.15)); m.rod((1.5, 0, 1.6), (.9, 3.6, 1.7), .16, .09, 6, '#5d4334')
    for x, y, z, r in ((.6, 3.9, 1.6, 1.0), (1.7, 3.3, 1.9, .8), (-.3, 3.2, 1.8, .7), (.9, 4.6, 1.8, .7)): m.ball(x, y, z, r, '#2f4a30', 7 if far else 10, sy=.38)
    m.box(-2.2, 0, .1, 1.2, 2.1, .2, WOOD, glow=.05); m.box(-2.2, 2.1, .1, 1.7, .1, .9, TILE); return m


# ---------------------------------------------------------------------------------------------------------------- the street
@thing('fu_hodo', 1600)
def hodo(far):      # ten metres of pavement: kerb, gutter lids, slabs. x along the road, −z the road's side (its kerb at z −1.7)
    m = M(6); top = '#8d8a84'; m.quad((-5, .0, 1.75), (5, .0, 1.75), (5, .0, -1.5), (-5, .0, -1.5), top); m.box(0, -.5, -1.6, 10, .52, .2, '#a5a29b'); m.quad((5, -.5, -1.7), (-5, -.5, -1.7), (-5, .02, -1.7), (5, .02, -1.7), '#77746e')
    if not far:
        for i in range(10): m.box(-4.5 + i, .004, -1.26, .96, .012, .42, '#76736d' if i % 3 else '#6b6963')
        for i in range(11): m.quad((-5 + i + .012, .006, 1.7), (-5 + i + .012, .006, -1.02), (-5 + i - .012, .006, -1.02), (-5 + i - .012, .006, 1.7), '#6f6c66')
        for z in (-.4, .5): m.quad((-5, .006, z + .012), (5, .006, z + .012), (5, .006, z - .012), (-5, .006, z - .012), '#6f6c66')
    return m
for _n, _s in (('fu_hodo_owari', 1), ('fu_hodo_owari2', -1)):
    @thing(_n, 240)
    def owari(far, s=_s):      # where the pavement ends: five metres that run down into the grass, the kerb swinging out with them
        m = M(6); n = 6; e = [(-2.5 + 5 * i / n) for i in range(n + 1)]; y = [-.24 * (i / n) ** 1.6 for i in range(n + 1)]; z0 = [-1.5 + 1.7 * (i / n) ** 2 for i in range(n + 1)]
        for i in range(n):
            q = [(e[i], y[i], 1.75), (e[i + 1], y[i + 1], 1.75), (e[i + 1], y[i + 1], z0[i + 1]), (e[i], y[i], z0[i])]; k = [(e[i], y[i] + .02, z0[i]), (e[i + 1], y[i + 1] + .02, z0[i + 1]), (e[i + 1], y[i + 1] + .02, z0[i + 1] - .2), (e[i], y[i] + .02, z0[i] - .2)]; w = [k[3], k[2], (e[i + 1], -.6, z0[i + 1] - .2), (e[i], -.6, z0[i] - .2)]
            for v, c in ((q, '#8d8a84'), (k, '#a5a29b'), (w, '#77746e')): v = [(s * a, b, d) for a, b, d in v]; m.quad(*(v if s > 0 else v[::-1]), c, both=True)
        return m
@thing('fg_sodekabe', 420, .3)
def sodekabe(far):      # a wing wall of dark dressed stone, nine metres wide, stepping down from the gallery (x −4.5) to the hill
    m = M(77); R = random.Random(5); H_ = 6.1
    for j in range(15):
        y = -1.8 + j * .56; x = -4.5 + (.35 if j % 2 else 0); end = 4.9 if y < 2.4 else 4.9 - (y - 2.4) * 1.15
        m.box((end - 4.5) / 2, y, .15, end + 4.5, .56, .5, '#2f2a29')
        while x < end - .3 and not far: w = min(R.uniform(.8, 1.5), end - x); m.box(x + w / 2, y + .02, -.12, w - .05, .52, .22, tint('#4c4542' if R.random() > .3 else '#584a44', R.uniform(.82, 1.12))); x += w
        if j == 14 or y + .56 >= 2.4: m.box(end - .32, y + .56, 0, .8, .1, .7, '#8b8078')
    return m
@thing('fu_roji', 1600)
def roji(far):      # the floor of a side lane: 5 m wide, 16 m deep
    m = M(7); m.quad((-3.4, .0, 16), (3.4, .0, 16), (3.4, .0, -1.4), (-3.4, .0, -1.4), '#7c7973'); m.quad((-.02, .008, 16), (.02, .008, 16), (.02, .008, 0), (-.02, .008, 0), '#66635e'); [m.box(s * 3.2, .0, 7.5, .3, .05, 15, '#66635e') for s in (-1, 1)]; return m
@thing('fu_suzuran', 330, .3, [7, '#ffe0ae', .8, 4.2])
def suzuran(far):      # the shopping street's lamp: three glass bells on curved arms
    m = M(8); s = 5 if far else 9; m.lathe(0, 0, 0, [(.16, 0), (.16, .35), (.085, .5), (.06, 4.4), (.03, 5.0)], s, '#4f6f66', gloss=.1)
    for k, a in enumerate((0, 2.09, 4.19)):
        dx, dz = math.sin(a), -math.cos(a); pts = [(0, 4.3, 0), (dx * .3, 4.85, dz * .3), (dx * .62, 4.95, dz * .62), (dx * .8, 4.72, dz * .8)]; [m.rod(p, q, .025, .022, 4, '#4f6f66') for p, q in zip(pts, pts[1:])]; m.lathe(dx * .8, 4.36, dz * .8, [(.17, 0), (.20, .08), (.17, .24), (.08, .36), (.03, .40)], s, '#fff0d0', .98)
    return m
def wires(m, x0, x1, zs, y, sag, far):
    n = 3 if far else 8
    for z in zs:
        q = [(x0 + (x1 - x0) * t, y - sag * 4 * t * (1 - t) + 1.72 * t, z) for t in np.linspace(0, 1, n + 1)]
        for a, b in zip(q, q[1:]): m.quad((a[0], a[1] - .012, a[2]), (b[0], b[1] - .012, b[2]), (b[0], b[1] + .012, b[2]), (a[0], a[1] + .012, a[2]), '#23262a', both=True)
@thing('fu_denchu', 400, .3)
def denchu(far):      # a concrete pole, its crossarms, a transformer, and the wires to the next one 30 m on (+x)
    m = M(9); s = 6 if far else 10; m.lathe(0, 0, 0, [(.17, 0), (.11, 9.2), (.0, 9.25)], s, '#8d8c86'); [m.box(0, y, 0, .09, .09, w, '#5f625f') for y, w in ((8.6, 1.9), (7.9, 1.5))]; wires(m, 0, 30, (-.85, -.3, .3, .85), 8.72, .55, far); wires(m, 0, 30, (-.6, .6), 8.02, .6, far); wires(m, 0, 30, (0,), 6.3, .5, far)
    m.lathe(.0, 6.7, .34, [(.02, 0), (.21, .04), (.21, .75), (.02, .8)], s, '#9ba19f')
    if not far: [m.lathe(0, y, z, [(.05, .0), (.06, .06), (.03, .12)], 6, '#e6e2d6') for y, z in ((8.68, -.85), (8.68, -.3), (8.68, .3), (8.68, .85), (7.98, -.6), (7.98, .6))]; [m.box(.17, y, 0, .2, .025, .03, '#5f625f') for y in np.arange(2.2, 6.4, .55)]
    return m
@thing('fu_post', 150, .5)
def post(far):      # the round red pillar box
    m = M(10); s = 8 if far else 18; m.lathe(0, 0, 0, [(.24, 0), (.24, .12), (.20, .14), (.20, 1.05), (.25, 1.08), (.25, 1.14), (.18, 1.26), (.06, 1.34), (.01, 1.35)], s, '#c22a22', .05, .25); m.box(0, .92, -.2, .26, .05, .03, '#2a1a18'); m.box(0, .5, -.2, .2, .28, .02, '#efe6d2'); return m
@thing('fu_denwa', 170, .4, [4, '#ffe6b8', .5, 1.4])
def denwa(far):      # a phone box: a red cap, glass
    m = M(12); [m.box(x, 0, z, .07, 2.1, .07, '#e8e2d2') for x in (-.42, .42) for z in (-.42, .42)]; m.box(0, 2.1, 0, 1.0, .22, 1.0, '#c22a22', glow=.06); m.box(0, 0, 0, .92, .12, .92, '#77746e')
    for a, b, c, d in (((-.4, -.42), (.4, -.42), (.4, -.42), (-.4, -.42)),): fr(m, -.38, .38, .3, 2.05, -.40, '#c9c2a8', .22, .3); [m.box(0, y, -.42, .8, .05, .05, '#e8e2d2') for y in (.3, .9, 1.5)]
    m.quad((.38, .3, .4), (-.38, .3, .4), (-.38, 2.05, .4), (.38, 2.05, .4), '#c9c2a8', .2, .3, both=True); [m.quad((x, .3, -.38), (x, .3, .38), (x, 2.05, .38), (x, 2.05, -.38), '#c9c2a8', .2, .3, both=True) for x in (-.41, .41)]; [m.box(x, y, 0, .05, .05, .8, '#e8e2d2') for x in (-.42, .42) for y in (.3, .9, 1.5)]; m.ball(0, 2.0, 0, .1, '#fff0d0', 8, glow=1); m.box(0, 1.1, .2, .26, .34, .16, '#b3202a', glow=.1); return m
def wheel(m, x, y, z, r, far): m.ring(x, y, z, r, .022, 8 if far else 18, '#26282a', sides=3 if far else 4); [m.rod((x - math.cos(a) * r, y - math.sin(a) * r, z), (x + math.cos(a) * r, y + math.sin(a) * r, z), .006, .006, 3, '#aab0b2') for a in ((0, 1.05, 2.1) if not far else ())]; m.lathe(x, y - r, z, [(.02, r - .02), (.02, r + .02)], 4, '#888888')
@thing('fu_chari', 130, .4)
def chari(far):      # a tradesman's bicycle on its stand, along the kerb
    m = M(13); c = '#2f4a5c'; wheel(m, -.55, .33, 0, .33, far); wheel(m, .55, .33, 0, .33, far); F = [((-.55, .33, 0), (-.18, .80, 0)), ((-.18, .80, 0), (.42, .82, 0)), ((-.10, .30, 0), (.40, .72, 0)), ((-.55, .33, 0), (-.10, .30, 0)), ((-.10, .30, 0), (-.20, .92, 0)), ((.55, .33, 0), (.40, .98, 0))]
    [m.rod(a, b, .018, .018, 4, c) for a, b in F]; m.box(-.21, .92, 0, .24, .05, .13, '#3a2a20'); m.rod((.36, 1.0, -.26), (.36, 1.0, .26), .014, .014, 4, '#aab0b2'); m.box(-.62, .70, 0, .42, .03, .3, '#33383a'); m.box(-.62, .73, 0, .38, .26, .28, '#8a6a42', glow=.03); return m
@thing('fu_baiku', 150, .5)
def baiku(far):      # a small motorcycle of the time, step-through
    m = M(14); wheel(m, -.6, .28, 0, .28, far); wheel(m, .6, .28, 0, .28, far); m.box(-.32, .45, 0, .6, .2, .2, '#c8d2d2', glow=.02, gloss=.3); m.box(-.3, .66, 0, .62, .09, .24, '#2a2422'); m.rod((.1, .42, 0), (.44, .84, 0), .06, .05, 6, '#4f8a9a'); m.box(.40, .36, 0, .07, .5, .34, '#4f8a9a', gloss=.3); m.rod((.6, .28, 0), (.45, .98, 0), .025, .025, 5, '#9aa2a4'); m.rod((.42, 1.0, -.28), (.42, 1.0, .28), .016, .016, 4, '#9aa2a4'); m.ball(.52, .86, 0, .09, '#ffe6b0', 8, glow=.3); m.box(-.05, .22, 0, .3, .2, .2, '#8d9597'); return m
@thing('fu_ueki', 90, .6)
def ueki(far):      # pots before a door
    m = M(15)
    for x, r, h, c in ((-.5, .2, .5, '#4a6b3c'), (0, .16, .34, '#6b8a45'), (.42, .22, .62, '#3f6238'), (.86, .14, .3, '#5b7f45')): m.lathe(x, 0, 0, [(r * .6, 0), (r, .28), (r * .9, .3)], 6 if far else 10, '#7a5442', .02); m.ball(x, .3 + h * .5, 0, h * .46, c, 6 if far else 9); (not far) and [m.ball(x + .12 * math.cos(k), .34 + h * .7, .12 * math.sin(k), .05, ('#d9607a', '#f2efe6')[int(x > 0)], 4, glow=.1) for k in (0, 2.1, 4.2)]
    return m
@thing('fu_yatai', 200, 0, [7, '#ffb870', .8, 1.7])
def yatai(far):      # the noodle stall: a cart under a lit roof, red curtain, lantern, pots steaming (the steam: groundSteam), stools
    m = M(16); m.box(0, .62, .1, 2.6, .40, 1.0, WOOD2, glow=.06); m.box(0, 1.02, -.1, 2.8, .07, 1.3, '#a87a4a', glow=.12); [m.rod((x, 0 if z < 0 else .6, z), (x, 2.3, z), .035, .035, 5, WOOD) for x in (-1.3, 1.3) for z in (-.5, .6)]; [m.ring(x, .42, .1, .42, .04, 8 if far else 16, '#3a2c24', axis=(1, 0, 0), sides=4) for x in (-1.42, 1.42)]
    ot.tiles(m, 3.2, -.95, 2.28, .1, 2.72, True, '#7a3a30'); ot.tiles(m, 3.2, 1.1, 2.28, .1, 2.72, True, '#7a3a30'); m.quad((1.25, 1.1, .58), (-1.25, 1.1, .58), (-1.25, 2.2, .58), (1.25, 2.2, .58), '#ffcf90', .75, both=True)
    n = 5
    for i in range(n): x = -1.25 + i * .5; m.quad((x + .48, 1.72, -.72), (x, 1.72, -.72), (x, 2.26, -.70), (x + .48, 2.26, -.70), '#b3322a', .30, both=True)
    if not far: [word(m, c, 1.02 - i * .5, 1.98, -.765, .34, '#fff3dc', .7) for i, c in enumerate('ラーメン') if True]; [m.lathe(x, 1.09, .15, [(.2, 0), (.22, .3), (.02, .31)], 12, '#9aa2a4', .05, .3) for x in (-.7, -.1)]; [m.lathe(.5 + .2 * (i % 3), 1.09, -.3 + .2 * (i // 3), [(.05, 0), (.10, .08)], 8, '#f2ead8', .2) for i in range(6)]
    ot.lantern(m, -1.5, 1.95, -.7, .2, '#ff5a3c', far, 1.4); [m.lathe(x, 0, -1.25, [(.16, 0), (.14, .42), (.18, .46), (.01, .47)], 8, '#6d4a34') for x in (-.8, 0, .8)]; return m
@thing('fu_fuda', 200)
def fuda(far):      # paper streamers and small flags from eave to eave, 13 m over the road (x across)
    m = M(17); n = 22; pts = [(-6.5 + 13 * i / n, 5.9 - 1.1 * 4 * (i / n) * (1 - i / n), 0) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): m.quad((a[0], a[1] - .012, 0), (b[0], b[1] - .012, 0), (b[0], b[1] + .012, 0), (a[0], a[1] + .012, 0), '#2a2624', both=True); c = ('#c8402e', '#f3efe2', '#28558a', '#e6b83a', '#4f8a5c')[i % 5]; x = (a[0] + b[0]) / 2; y = (a[1] + b[1]) / 2; m.add([(x - .19, y, 0), (x + .19, y, 0), (x, y - .46, .05)], [(0, 0, -1)] * 3, rgb(c), [0, 1, 2, 0, 2, 1], .16)
    return m


@thing('fu_kanadorii', 1500, 0)
def kanadorii(far):      # the copper gate over the street: 13.2 m between its feet, 11.6 m high; the mountain's name on its board
    m = M(18); s = 10 if far else 22; C, C2 = '#4d7568', '#3f6156'
    for q in (-1, 1): m.lathe(q * 6.6, -.6, 0, [(.98, 0), (.98, 1.0), (.90, 1.1), (.80, 1.15)], s, '#8a857c'); m.lathe(q * 6.6, .5, 0, [(.62, 0), (.62, .45, C2), (.56, .5), (.50, 9.0), (.50, 9.1)], s, C, .03, .25, axis=(-q * .035, 1, 0))
    m.box(0, 7.5, 0, 15.4, .72, .42, C, glow=.03, gloss=.2); [m.box(q * 5.0, 7.66, 0, .22, .4, .62, C2, glow=.03) for q in (-1, 1)]
    n = 8 if far else 18; X = np.linspace(-8.6, 8.6, n + 1); lift = lambda x: .55 * (abs(x) / 8.6) ** 2.6
    for a, b in zip(X, X[1:]):
        for y0, h, d, c in ((9.45, .62, .62, C), (10.07, .52, .94, tint(C, 1.08)), (10.59, .16, 1.24, C2)):
            p = lambda x, y, z: (x, y + lift(x), z); A, B = y0, y0 + h; z = d / 2; m.quad(p(b, A, -z), p(a, A, -z), p(a, B, -z), p(b, B, -z), c, .03, .2); m.quad(p(a, A, z), p(b, A, z), p(b, B, z), p(a, B, z), c, .03, .2); m.quad(p(a, B, z), p(b, B, z), p(b, B, -z), p(a, B, -z), c, .02, .2); m.quad(p(b, A, z), p(a, A, z), p(a, A, -z), p(b, A, -z), tint(c, .8), .03)
    for q in (-1, 1): x = q * 8.6; m.quad(*[(x, y, z) for y, z in (((9.45 + .55, -.5), (9.45 + .55, .5), (11.3, .6), (11.3, -.6)) if q > 0 else ((9.45 + .55, .5), (9.45 + .55, -.5), (11.3, -.6), (11.3, .6)))], C2, .03, both=True)
    for f in (-1, 1): m.box(0, 8.0, f * .34, 1.75, 1.75 if False else 1.62, .16, '#2f463f', glow=.04); [m.box(x, 7.92, f * .36, .14, 1.8, .24, '#a08a4a', glow=.12) for x in (-.9, .9)]; [m.box(0, y, f * .36, 1.94, .14, .24, '#a08a4a', glow=.12) for y in (7.9, 9.58)]; word(m, '富士山', 0, 8.84, f * .475, .50, '#e6c877', .45, True, f) if not far else m.box(0, 8.2, f * .43, .3, 1.2, .02, '#e6c877', glow=.4)
    return m


# ---------------------------------------------------------------------------------------------------------------- the Fifth Station
def lodge(W, D, seed, wall, roof, sign, bays, H1=3.0, H2=2.5, rise=4.2, gable=False, snow=.0):
    """a mountain lodge: dark boards on a stone foot, a steep metal roof with deep eaves, a gallery upstairs, shops below"""
    def f(far):
        m = M(seed); Y = H1 + H2; n = len(bays); bw = W / n; ot.shell(m, W, D, Y, wall, '#5c5652'); fr(m, -W / 2, W / 2, 2.7, Y, .02, wall, .05); m.box(0, -1.6, D / 2, W + .3, 1.72, D + .5, '#59524d')
        for i, b in enumerate(bays):
            x0, x1 = -W / 2 + i * bw + .12, -W / 2 + (i + 1) * bw - .12
            if far: fr(m, x0, x1, .3, 2.6, -.01, '#ffc67e', .62); continue
            if b == 'o': ot.goods(m, x0, x1, 1.6, seed + i); [m.quad((x, .1, 0), (x, .1, 1.6), (x, 2.6, 1.6), (x, 2.6, 0), '#a87a4a', .35, both=True) for x in (x0, x1)]; m.quad((x0, 2.6, 0), (x1, 2.6, 0), (x1, 2.6, 1.6), (x0, 2.6, 1.6), '#e0b070', .5, both=True)
            elif b == 'g': [panes(m, x0 + (x1 - x0) * j / 2 + .03, x0 + (x1 - x0) * (j + 1) / 2 - .03, .16, 2.6, .0 - .04 * j, far, .8, 2, 4) for j in (0, 1)]
            else: ot.slats(m, x0, x1, .9, 2.55, 0, far, .2, glow=.55); m.box((x0 + x1) / 2, .12, .02, x1 - x0, .78, .1, WOOD2, glow=.04)
        for i in range(n + 1): m.box(-W / 2 + i * bw, .1, -.05, .24, Y - .1, .24, WOOD, glow=.04)
        for s in (-1, 1):      # …and in its end walls
            for zc in (D * .28, D * .7):
                for y0, h_ in ((1.05, 1.35), (H1 + .6, H2 - 1.1)):
                    if h_ < .6: continue
                    x = s * (W / 2 + .05); q = [(x, y0, zc - s * .8), (x, y0, zc + s * .8), (x, y0 + h_, zc + s * .8), (x, y0 + h_, zc - s * .8)]; m.quad(*q, PAPER, .5, both=True); m.box(x, y0 - .1, zc, .12, .1, 1.9, WOOD2, glow=.05); m.box(x, y0 + h_, zc, .12, .1, 1.9, WOOD2, glow=.05)
                    if not far: [m.box(x + s * .03, y0, zc + u, .06, h_, .06, WOOD2) for u in (-.8, -.27, .27, .8)]; m.box(x + s * .03, y0 + h_ / 2, zc, .06, .05, 1.6, WOOD2)
        k = max(3, round(W / 2.1)); w = W / k
        for i in range(k): x = -W / 2 + (i + .5) * w; panes(m, x - w * .34, x + w * .34, H1 + .55, Y - .45, -.02, far, .55 if (i * 7 + seed) % 3 else .12, 3, 2, light=PAPER if (i * 7 + seed) % 3 else '#5a6670')
        m.box(0, H1 - .08, -.62, W + .5, .14, 1.35, WOOD, glow=.04); m.box(0, H1 + .92, -1.22, W + .5, .08, .08, WOOD2, glow=.05); q = round(W / (.5 if not far else 2.4)); [m.box(-W / 2 - .2 + (W + .4) * i / q, H1, -1.22, .06, .94, .06, WOOD2, glow=.05) for i in range(q + 1)]; [m.box(-W / 2 + W * i / n, 0, -1.2, .2, H1, .2, WOOD, glow=.04) for i in range(n + 1)]
        # the roof: along the front, or its gable to the front
        R = '#6a3a34' if roof == 'red' else '#3e5a50' if roof == 'green' else '#474c52'
        if gable:
            ov = 1.1
            for s in (-1, 1):
                e, r0 = (s * (W / 2 + 1.0), Y - .75), (0, Y + rise); A, B = (e[0], e[1], -1.6), (e[0], e[1], D + .8); C_, D_ = (0, r0[1], D + .8), (0, r0[1], -1.6 - .5); q = (A, D_, C_, B) if s > 0 else (B, C_, D_, A); m.quad(*q, R, .02, .25); m.quad(*[(x, y - .12, z) for x, y, z in q[::-1]], tint(WOOD, .9), .04)
                m.quad((e[0], e[1] - .25, -1.62), (0, r0[1] - .25, -2.12), (0, r0[1] + .1, -2.12), (e[0], e[1] + .1, -1.62), WOOD2, .06, both=True)
                if not far: [m.quad(*[(e[0] * (1 - t) , e[1] + (r0[1] - e[1]) * t + .05, z + d) for t, d in ((0, 0), (1, 0), (1, .07), (0, .07))], tint(R, .8), both=True) for z in np.arange(-1.4, D + .7, .62)]
            tri = [(-W / 2, Y, .02), (W / 2, Y, .02), (0, Y + rise * .93, .02)]; m.add(tri, [(0, 0, -1)] * 3, rgb(wall), [0, 1, 2, 0, 2, 1], .05); fr(m, -W * .16, W * .16, Y + .35, Y + 1.75, -.02, PAPER, .6); m.box(0, Y + .28, -.06, W * .36, .1, .12, WOOD); m.box(0, Y - .02, -.04, W, .16, .12, WOOD, glow=.04)
        else:
            for z0, y0, z1 in ((-1.7, Y - .85, D / 2), (D + 1.0, Y - .5, D / 2)):
                s = 1 if z1 > z0 else -1; A, B, C_, D_ = (s * (W / 2 + .8), y0, z0), (-s * (W / 2 + .8), y0, z0), (-s * (W / 2 + .8), Y + rise, z1), (s * (W / 2 + .8), Y + rise, z1); m.quad(A, B, C_, D_, R, .02, .25); m.quad(*[(x, y - .13, z) for x, y, z in (D_, C_, B, A)], tint(WOOD, .9), .04)
                if not far: [m.quad(*[(x + d, y0 + (Y + rise - y0) * t + .05, z0 + (z1 - z0) * t) for t, d in ((0, 0), (1, 0), (1, .07), (0, .07))], tint(R, .8), both=True) for x in np.arange(-W / 2 - .7, W / 2 + .7, .62)]
                m.box(0, y0 - .1, z0, W + 1.6, .16, .08, WOOD2, glow=.05)
            m.box(0, Y + rise - .08, D / 2, W + 1.7, .22, .4, tint(R, .8)); [m.add([(s * W / 2, Y, .0), (s * W / 2, Y, D), (s * W / 2, Y + rise * .96, D / 2)], [(s, 0, 0)] * 3, rgb(tint(wall, .85)), [0, 1, 2, 0, 2, 1], .04) for s in (-1, 1)]
            if not far: [m.quad((s * (W / 2 + .8), Y - .85 - .25, -1.72), (s * (W / 2 + .8), Y + rise - .25, D / 2), (s * (W / 2 + .8), Y + rise + .1, D / 2), (s * (W / 2 + .8), Y - .85 + .1, -1.72), WOOD2, .05, both=True) for s in (-1, 1)]
        if snow:      # what has not slid off yet
            y0, z0, z1 = Y - .85, -1.7, D / 2
            for a, b, t0, t1 in ((-W * .34, W * .02, .55, .93), (W * .1, W * .4, .66, .95)): m.quad(*[(x, y0 + (Y + rise - y0) * t + .12, z0 + (z1 - z0) * t) for x, t in ((b, t0), (a, t0 + .06), (a + .4, t1), (b - .2, t1 - .03))], '#e9eef6', .02)
        t, bg, ink = sign; w = len(t) * 1.0 + .7; m.box(0, H1 + 1.12, -1.32, w, 1.15, .14, bg, glow=.08); word(m, t, 0, H1 + 1.69, -1.44, .86, ink, .5) if not far else fr(m, -w * .36, w * .36, H1 + 1.4, H1 + 2.0, -1.40, ink, .3)
        [ot.lantern(m, x, 2.3, -.95, .2, '#ff5a3c' if i % 2 else ot.LAMP, far) for i, x in enumerate(np.linspace(-W / 2 + .8, W / 2 - .8, max(2, round(W / 2.4))))]; return m
    return f
L_ = [9, '#ffc684', .4, 1.8]
thing('fg_koya0', 700, 0, L_)(lodge(18, 10, 31, '#5d4636', 'red', ('五合目', '#e9dcc0', '#2b2a2c'), 'ogoogo', snow=1))
thing('fg_koya1', 700, 0, L_)(lodge(13, 11, 32, '#4f3d32', 'grey', ('山小屋', '#2f3f4a', '#f3e6c4'), 'lggl', gable=True, rise=5.6))
thing('fg_koya2', 700, 0, L_)(lodge(15, 9, 33, '#6b5140', 'green', ('食堂', '#a5281f', '#fff3dc'), 'ogggo', rise=3.8, snow=1))
thing('fg_koya3', 700, 0, L_)(lodge(9, 8, 34, '#574134', 'red', ('茶屋', '#e9dcc0', '#7a2a20'), 'ogo', H2=.5, rise=3.0))


@thing('fg_yashiro', 500, 0, [6, '#ffc684', .4, 1.6])
def yashiro(far):      # the small shrine: a red hall on a stone terrace under a curved bark roof
    m = M(35); m.box(0, -1.2, 3, 8, 1.9, 7.4, '#77706a'); [m.box(0, -.1 + .2 * i, -1.0 + .34 * i, 2.8, .22, .36, '#8a837b') for i in range(4)]; V = '#a8382c'
    for x in (-2.4, -.8, .8, 2.4): [m.rod((x, .7, z), (x, 3.5, z), .13, .13, 5 if far else 9, V) for z in (.6, 5.0)]
    m.box(0, .7, 2.9, 5.6, .18, 5.4, WOOD2); fr(m, -2.4, 2.4, .9, 3.4, 1.4, '#ece2cc', .12); ot.slats(m, -.75, .75, .95, 2.9, 1.34, far, .16, glow=.75); [ot.slats(m, s * 1.6 - .65, s * 1.6 + .65, 1.5, 2.9, 1.34, far, .16, glow=.5) for s in (-1, 1)]; [m.quad((s * 2.4, .9, 1.4), (s * 2.4, .9, 4.8), (s * 2.4, 3.4, 4.8), (s * 2.4, 3.4, 1.4), '#ece2cc', .06, both=True) for s in (-1, 1)]
    n = 4 if far else 9; prof = [(z, 3.35 + 2.9 * ((z + 1.6) / 4.5) ** 1.55) for z in np.linspace(-1.6, 2.9, n + 1)]
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]): m.quad((3.9, y0, z0), (-3.9, y0, z0), (-3.9, y1, z1), (3.9, y1, z1), '#4b4038', .02); m.quad((-3.9, y0 - .22, z0), (3.9, y0 - .22, z0), (3.9, y1 - .22, z1), (-3.9, y1 - .22, z1), V, .06); [m.quad((s * 3.9, y0 - .22, z0), (s * 3.9, y1 - .22, z1), (s * 3.9, y1, z1), (s * 3.9, y0, z0), '#6a5a4c', .03, both=True) for s in (-1, 1)]; z2, z3 = 5.8 - z0, 5.8 - z1; m.quad((-3.9, y0, z2), (3.9, y0, z2), (3.9, y1, z3), (-3.9, y1, z3), '#4b4038', .02)
    m.box(0, prof[0][1] - .24, -1.62, 7.8, .26, .08, '#6a5a4c', glow=.03); m.box(0, 6.2, 2.9, 8.2, .34, .5, '#3a322c'); [ot.lantern(m, s * 1.9, 2.7, -.3, .2, ot.LAMP, far) for s in (-1, 1)]; [m.add([(s * 2.6, 3.4, 1.4), (s * 2.6, 3.4, 4.5), (s * 2.6, 6.0, 2.9)], [(s, 0, 0)] * 3, rgb('#ece2cc'), [0, 1, 2, 0, 2, 1], .05) for s in (-1, 1)]; return m
def gate(m, W, H, r, far, c='#b03a2c'):
    s = 6 if far else 12; [m.lathe(q * W / 2, -.3, 0, [(r * 1.3, 0), (r * 1.3, .55, '#2f2a28'), (r, .6), (r * .92, H)], s, c, .05, axis=(-q * .04, 1, 0)) for q in (-1, 1)]; m.box(0, H * .74, 0, W * 1.22, r * 1.4, r * 1.1, c, glow=.05); m.box(0, H * .97, 0, W * 1.42, r * 1.5, r * 1.6, c, glow=.05); m.box(0, H * .97 + r * 1.5, 0, W * 1.52, r * .7, r * 2.3, '#2f2a28')
@thing('fg_torii', 500)
def torii(far): m = M(36); gate(m, 4.6, 5.0, .23, far); m.box(0, 3.95, -.05, .55, .7, .1, '#2f463f', glow=.05); return m
@thing('fg_kotorii', 200)
def kotorii(far):      # a wayside shrine no bigger than a cupboard, its red gate, a stone fox on either side
    m = M(37); gate(m, 1.5, 2.1, .09, far); m.box(0, 0, 1.5, 1.3, .5, 1.0, '#77706a'); m.box(0, .5, 1.5, .9, .9, .7, '#8a5a3c', glow=.05); ot.slats(m, -.3, .3, .6, 1.25, 1.12, far, .08, glow=.6); [m.quad((.75, 1.32, z0), (-.75, 1.32, z0), (-.75, 1.85, 1.5), (.75, 1.85, 1.5), '#4b4038', .02, both=True) for z0 in (.85, 2.15)]
    for q in (-1, 1): x = q * .95; m.box(x, 0, .9, .34, .42, .4, '#8a837b'); W_ = '#d6d2c8'; m.lathe(x, .42, .95, [(.15, 0), (.13, .2), (.08, .38), (.05, .46)], 7, W_); m.ball(x, .95, .84, .085, W_, 7); m.rod((x, .94, .8), (x, .90, .66), .04, .012, 5, W_); [m.rod((x + s * .05, .99, .86), (x + s * .07, 1.13, .88), .03, .003, 4, W_) for s in (-1, 1)]; m.rod((x, .48, 1.08), (x, .86, 1.26), .05, .02, 5, W_); m.box(x, .74, .82, .16, .05, .14, '#b3322a', glow=.06)
    return m
@thing('fg_kitsune', 160, .5)
def kitsune(far):      # a red fox, sitting, looking at the road
    m = M(38); C, W_, K = '#b8642e', '#efe6d8', '#33251e'; s = 6 if far else 10; m.lathe(0, 0, .12, [(.17, 0), (.19, .12), (.15, .34), (.10, .52), (.07, .60)], s, C, axis=(0, 1, -.22)); m.ball(0, .30, -.03, .10, W_, s, sy=1.5); m.ball(0, .70, -.06, .105, C, s); m.rod((0, .68, -.13), (0, .64, -.29), .055, .014, 6, W_); m.ball(0, .645, -.295, .017, K, 5)
    for q in (-1, 1): m.rod((q * .06, .77, -.05), (q * .085, .93, -.04), .045, .004, 5, C); m.rod((q * .068, .80, -.075), (q * .082, .90, -.06), .022, .002, 4, K); m.rod((q * .07, .36, -.10), (q * .07, 0, -.15), .034, .026, 6, K); m.ball(q * .042, .72, -.15, .013, '#1c1512', 4); m.ball(q * .13, .11, .10, .11, C, s, sy=1.1)
    T = [(.14, .07, .26), (.30, .08, .22), (.40, .10, .06), (.38, .12, -.10)]; [m.rod(a, b, r0, r1, 7, c) for a, b, r0, r1, c in ((T[0], T[1], .06, .085, C), (T[1], T[2], .085, .08, C), (T[2], T[3], .078, .012, W_))]; return m


for i in range(3):
    @thing(f'fg_koke{i}', 260)
    def koke(far, i=i):      # humps of old lava under the pines: dark flanks, moss on everything that looks up
        m = M(170 + i); R = np.random.default_rng(400 + i); L = [(0, .1, 0, 1.9), (2.1, -.1, .5, 1.3), (-1.9, -.15, -.4, 1.35)][: 3 if i != 1 else 2] + ([] if far else [(R.uniform(-3, 3), -.05, R.uniform(-1.9, 1.9), R.uniform(.3, .6)) for _ in range(4)])
        for k, (x, y, z, r) in enumerate(L):
            a = len(m.C); bomb(m, x, y + r * .25, z, r, 420 + i * 9 + k, '#26221f', '#3a342e', (1 if r < 1 else 2) if far else 3 if r > 1.5 else 2 if r > 1 else 1)
            for q in range(a, len(m.C)):
                if m.N[q][1] > .12: t = min(1, (m.N[q][1] - .12) / .55); m.C[q] = np.array(m.C[q]) * (1 - t) + rgb(('#3c4a27', '#46532b', '#354426')[i]) * t * R.uniform(.85, 1.12)
        return m
@thing('fg_ootorii', 900)
def ootorii(far):      # a great weathered gate over the road, deep in the cloud wood: straw rope and paper
    m = M(180); gate(m, 12.4, 9.4, .46, far, '#a63a2a'); m.box(0, 7.45, -.05, .9, 1.3, .16, '#2f463f', glow=.05); n = 8 if far else 22; q = [(-5.9 + 11.8 * t, 6.75 - 1.05 * 4 * t * (1 - t) * .62, -.55) for t in np.linspace(0, 1, n + 1)]
    for k, (a, b) in enumerate(zip(q, q[1:])): m.rod(a, b, .13 + .09 * math.sin(math.pi * (k + .5) / n), .13 + .09 * math.sin(math.pi * (k + 1) / n), 5 if far else 8, '#cdb98a')
    for t in (.2, .4, .6, .8): x = -5.9 + 11.8 * t; y = 6.55 - 1.05 * 4 * t * (1 - t) * .62; [m.quad((x + .14 * (j % 2) + .13, y - .30 * (j + 1), -.58), (x + .14 * (j % 2) - .13, y - .30 * (j + 1), -.58), (x + .14 * ((j + 1) % 2) - .13, y - .30 * j, -.56), (x + .14 * ((j + 1) % 2) + .13, y - .30 * j, -.56), '#f2efe6', .12, both=True) for j in range(3)]
    return m
@thing('fg_toro', 200, .5, [5, '#ffc684', .5, 1.5])
def toro(far):      # an old stone lantern, moss on its hat, a small light in it
    m = M(181); s = 6; St = '#7d7a70'; m.lathe(0, 0, 0, [(.42, 0), (.42, .14), (.30, .2), (.13, .26), (.12, 1.1), (.28, 1.2), (.28, 1.3)], s, St); m.lathe(0, 1.3, 0, [(.19, 0), (.19, .34)], s, '#ffcf8a', .85); [m.box(math.cos(a) * .19, 1.3, math.sin(a) * .19, .07, .34, .07, St, yaw=-a) for a in np.arange(0, 6.2, 1.047)]; m.lathe(0, 1.64, 0, [(.50, 0), (.42, .08), (.12, .30), (.10, .36), (.12, .46), (.01, .58)], s, '#66703f'); return m
@thing('fg_machiai', 320, 0, [7, '#ffc684', .6, 1.8])
def machiai(far):      # the bus stop's wooden shelter, a lamp and a bench in it
    m = M(182); W_, D = 4.2, 2.0; [m.box(x, -.3, z, .16, 2.9, .16, WOOD, glow=.03) for x in (-W_ / 2, W_ / 2) for z in (.1, D)]; m.box(0, -.3, D, W_, 2.6, .1, '#b0804f', glow=.42); [m.box(s * W_ / 2, -.3, D / 2 + .1, .1, 2.6, D - .2, '#9a7048', glow=.28) for s in (-1, 1)]; m.box(0, .45, D - .4, W_ - .5, .07, .42, '#a87a4a', glow=.14); m.box(0, -.4, D / 2, W_ + .4, .45, D + .5, '#77706a')
    m.quad((W_ / 2 + .5, 2.35, -.6), (-W_ / 2 - .5, 2.35, -.6), (-W_ / 2 - .5, 3.0, D + .5), (W_ / 2 + .5, 3.0, D + .5), '#4a5a3a', .02); m.quad((-W_ / 2 - .5, 2.27, -.6), (W_ / 2 + .5, 2.27, -.6), (W_ / 2 + .5, 2.92, D + .5), (-W_ / 2 - .5, 2.92, D + .5), '#9a7450', .30); m.box(0, 2.27, -.62, W_ + 1.0, .14, .06, WOOD2); m.ball(0, 2.15, .8, .13, '#ffe6b0', 8, glow=1); m.rod((W_ / 2 + .9, -.2, -.2), (W_ / 2 + .9, 2.2, -.2), .03, .03, 5, '#d9d4c6'); m.lathe(W_ / 2 + .9, 2.4, -.24, [(.30, 0), (.30, .04)], 14, '#c22f35', .2, axis=(0, 0, 1)); return m
@thing('fg_maruta', 260)
def maruta(far):      # cedar logs stacked by the road
    m = M(183); R = np.random.default_rng(8)
    for j in range(4):
        for i in range(7 - j): x = -1.7 + i * .58 + j * .29; r = R.uniform(.24, .29); y = .22 + j * .48; z0 = -2.2 + R.uniform(-.2, .2); m.lathe(x, y, z0, [(r, 0), (r, 4.4)], 6 if far else 9, '#6d4632', axis=(0, 0, 1)); [m.lathe(x, y, z, [(r * .98, 0), (.01, .012)], 6 if far else 9, '#d8b58a', .03, axis=(0, 0, q)) for z, q in ((z0, -1), (z0 + 4.4, 1))]
    [m.rod((x, -.3, z), (x, 2.0, z), .06, .05, 5, '#5a4030') for x in (-2.05, 2.15) for z in (-1.3, 1.3)]; return m
@thing('fu_michi', 300)
def michi(far):      # the street behind the start line, 24 m of it: asphalt, kerbs
    m = M(184); R = np.random.default_rng(7); X, Z = np.linspace(-4.0, 4.0, 2 if far else 13), np.linspace(-12, 12, 2 if far else 31); a, b = len(X), len(Z); V = np.array([(x, 0, z) for z in Z for x in X])
    m.add(V, [(0, 1, 0)] * len(V), np.outer(R.uniform(.86, 1.12, len(V)), rgb('#515155')), [q for j in range(b - 1) for i in range(a - 1) for k in [j * a + i] for q in (k, k + a, k + 1, k + 1, k + a, k + a + 1)]); return m
@thing('fg_fuchi', 260)
def fuchi(far): m = M(185); m.box(0, -.7, 0, 8.02, .92, .8, '#8f8c86'); m.box(0, .22, .05, 8.02, .05, .7, '#a19e97'); return m      # eight metres of kerb along a gallery's wall
@thing('fg_kamoshika', 260, .8)
def kamoshika(far):      # a serow: stocky, grey-brown, a pale mane, two short horns; it stands and looks
    m = M(186); C, C2, L_, K = '#5b4d43', '#4a3e37', '#b9ab98', '#241d1a'; s = 7 if far else 14
    m.lathe(0, .78, .46, [(.02, -.02), (.17, .02), (.235, .16), (.25, .42), (.235, .70), (.22, .88), (.14, 1.02), (.02, 1.06)], s, C, axis=(0, .05, -1)); m.lathe(0, .84, -.42, [(.20, -.05), (.17, .16), (.125, .34), (.10, .44)], s, L_, axis=(0, .72, -.62)); m.ball(0, 1.24, -.76, .115, C, s, sy=.95); m.rod((0, 1.22, -.82), (0, 1.13, -1.03), .080, .048, s, C2); m.ball(0, 1.125, -1.04, .05, K, 7)
    for q in (-1, 1):
        m.rod((q * .045, 1.33, -.74), (q * .06, 1.50, -.64), .020, .004, 5, K); m.rod((q * .09, 1.29, -.70), (q * .20, 1.35, -.66), .035, .008, 5, L_); m.ball(q * .083, 1.25, -.85, .017, '#0e0b0a', 5)
        for z, k in ((-.40, 1.0), (.42, 1.06)): m.rod((q * .125, .74, z), (q * .125, .38, z + (.05 if z > 0 else -.01)), .088 * k, .050, 7, C2); m.rod((q * .125, .38, z + (.05 if z > 0 else -.01)), (q * .125, .05, z), .046, .034, 7, K); m.box(q * .125, 0, z - .02, .07, .07, .10, K)
    m.rod((0, .86, .56), (0, .74, .64), .04, .02, 5, C2); return m
@thing('fg_nobori', 200, .3)
def nobori(far):      # a tall banner on its pole
    m = M(39); m.rod((0, 0, 0), (0, 5.2, 0), .035, .025, 5, '#d9d4c6'); m.rod((0, 5.05, 0), (.8, 5.05, 0), .015, .015, 4, '#d9d4c6'); C = '#b03a2c'
    for i in range(6): y0, y1 = 1.4 + i * .6, 2.0 + i * .6; w = lambda y: .05 * math.sin(y * 2.3); m.quad((.78, y0, w(y0) * 2), (.03, y0, 0), (.03, y1, 0), (.78, y1, w(y1) * 2), C, .10, both=True)
    if not far: word(m, '富士山', .4, 3.3, -.16, .56, '#fff3dc', .3, True); word(m, '富士山', .4, 3.3, .16, .56, '#fff3dc', .3, True, 1)
    return m
def rockball(m, x, y, z, r, seed, c0, c1, n=9):
    R = np.random.default_rng(seed); N0 = 52 if r > .9 else 26; P0 = R.normal(size=(N0, 3)); P0 /= np.linalg.norm(P0, axis=1)[:, None]; P0 *= (r * R.uniform(.86, 1.06, N0))[:, None] * np.array((1.15, .82, 1.0))
    from scipy.spatial import ConvexHull
    h = ConvexHull(P0)
    for t, e in zip(h.simplices, h.equations): v = P0[t]; nn = e[:3]; o = [0, 1, 2] if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), nn) > 0 else [0, 2, 1]; k = .5 + .5 * nn[1]; U = v / np.linalg.norm(v, axis=1)[:, None]; U = U * .62 + nn * .38; m.add(v + [x, y, z], U, rgb(c0) * (1 - k) + rgb(c1) * k * (.93 + .12 * R.random()), o)
def ico(k):      # a ball of even triangles, k times divided
    g = (1 + 5 ** .5) / 2; V = [np.array(v, float) / np.hypot(1, g) for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(k):
        mid, G = {}, []
        def h(a, b):
            q = (min(a, b), max(a, b))
            if q not in mid: v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); mid[q] = len(V) - 1
            return mid[q]
        for a, b, c in F: x, y, z = h(a, b), h(b, c), h(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), np.array(F)
def bomb(m, x, y, z, r, seed, c0, c1, k=3):      # a bomb of lava: a lumpy body broken flat in a few places, a scabbed, pitted crust, dark in its hollows
    R = np.random.default_rng(seed); U, F = ico(k)
    def noise(f, n=7): q = np.zeros(len(U)); [q.__iadd__(np.sin(U @ (d / np.linalg.norm(d)) * f * R.uniform(.7, 1.3) + R.uniform(0, 6.283))) for d in R.normal(size=(n, 3))]; return q / n ** .5
    big, crust, pit, fine = noise(2.4), noise(7), noise(15), noise(29 if k > 3 else 15)
    d = 1 + .12 * big + .10 * (np.abs(crust) - .8) + .045 * pit - .035 * (fine > .75)
    for q in R.normal(size=(6, 3)): q /= np.linalg.norm(q); t = U @ q; cut = R.uniform(.80, .95); over = t * d > cut; d = np.where(over, d + (cut / np.maximum(t, .2) - d) * .8, d)
    P0 = U * (d * r)[:, None] * np.array((1.18, .84, 1.0)); fn = np.cross(P0[F[:, 1]] - P0[F[:, 0]], P0[F[:, 2]] - P0[F[:, 0]]); N = np.zeros_like(P0)
    for j in range(3): np.add.at(N, F[:, j], fn)
    N /= np.linalg.norm(N, axis=1)[:, None]; t = np.clip(.18 + .30 * N[:, 1] + .24 * (np.abs(crust) - .4) + .08 * pit, 0, 1)[:, None]; own = (.80 + .10 * np.clip(big, -1, 1) + .11 * np.clip(pit, -1, 1) - .22 * (fine > .75) + .10 * np.clip(P0[:, 1] / r, -1, 1))[:, None]
    m.add(P0 + [x, y, z], N, (rgb(c0) * (1 - t) + rgb(c1) * t) * own, F.ravel().tolist())
for i, (c0, c1) in enumerate((('#211c1b', '#443a37'), ('#211715', '#6a4034'), ('#1e1b1c', '#3a3536'))):
    @thing(f'fg_yogan{i}', 300)
    def yogan(far, i=i, c0=c0, c1=c1):      # bombs of lava, black and rust-red, half sunk in the slag
        m = M(50 + i); bomb(m, 0, .35, 0, 1.35, 60 + i, c0, c1, 2 if far else 4 if i == 1 else 3); bomb(m, 1.7, .1, .5, .7, 70 + i, c0, c1, 1 if far else 3); (not far) and [bomb(m, *q, 80 + i * 5 + k, c0, c1, 1) for k, q in enumerate(((-1.6, .05, -.4, .45), (.5, .0, -1.7, .38), (2.3, 0, -.8, .3), (-1.0, 0, 1.3, .34)))]; return m
for i, (n, H_, c0, c1) in enumerate(((7, 7.2, '#241e1d', '#4a3a35'), (5, 5.4, '#2e201c', '#74402f'), (9, 6.2, '#1f1b1b', '#3e3533'))):
    @thing(f'fg_ganmyaku{i}', 700)
    def ganmyaku(far, i=i, n=n, H_=H_, c0=c0, c1=c1):      # a dyke of lava the weather has left standing: leaning blades, a broken crest, its own rubble at the foot
        m = M(150 + i); R = np.random.default_rng(210 + i); x = -n * .95; K_ = 7 if far else 11; Y = [-1.6, -.2, .12, .26, .40, .55, .70, .84, .95, 1.0]
        for j in range(n):      # stumps and blades, each built up in beds that step in and out; the tops broken off
            w = R.uniform(1.6, 2.7); t = (j + .5) / n; hh = H_ * (.34 + .72 * math.sin(math.pi * min(1, t * 1.25)) ** 1.2) * R.uniform(.7, 1.05); ln, tw = R.uniform(-.05, .20), R.uniform(0, 1); ang = np.linspace(0, 6.283, K_, endpoint=False) + tw; own = R.uniform(.78, 1.18, K_); rings = []
            for q, y in enumerate(Y):
                yy = y if q < 1 else y * hh; k = (1.30, 1.18, 1.06, 1.0, .90, .84, .70, .58, .42, .20)[q] * R.uniform(.90, 1.10); rr = own * R.uniform(.88, 1.12, K_) * k; jag = R.uniform(-.22, .22, K_) * (0 if q < 1 else 1) + (R.uniform(-.5, .25, K_) if q > 7 else 0)
                rings.append(np.c_[x + np.cos(ang) * w * .60 * rr + ln * max(0, yy), yy + jag, np.sin(ang) * w * .50 * rr + .3 * math.sin(j * 1.7)])
            top = rings[-1].mean(0) + (0, R.uniform(-.1, .25), 0)
            for q, (A, B) in enumerate(zip(rings, rings[1:])):
                band = .84 + .30 * R.random()
                for e in range(K_):
                    f = (e + 1) % K_
                    for tri in ((A[e], B[e], B[f]), (A[e], B[f], A[f])): v = np.array(tri); nn = np.cross(v[1] - v[0], v[2] - v[0]); nn /= np.linalg.norm(nn) + 1e-9; g = .5 + .5 * nn[1]; c = (rgb(c0) * (1 - g) + rgb(c1) * g) * band * (.93 + .14 * R.random()); m.add(v, [nn] * 3, np.array([c * (.68 + .32 * min(1, max(0, p[1] / 2.2))) for p in v]), [0, 1, 2])
            for e in range(K_): v = np.array((rings[-1][e], top, rings[-1][(e + 1) % K_])); nn = np.cross(v[1] - v[0], v[2] - v[0]); nn /= np.linalg.norm(nn) + 1e-9; m.add(v, [nn] * 3, rgb(c1) * .95, [0, 1, 2])
            x += w * .74
        for k in range(4 if far else 11): rockball(m, R.uniform(-n * 1.1, n * .9), R.uniform(-.1, .25), R.uniform(-3.4, -1.3) if k % 3 else R.uniform(1.6, 3.2), R.uniform(.3, .95), 300 + i * 20 + k, c0, c1)
        return m
@thing('fg_kerun', 220, .5)
def kerun(far):      # a cairn, a worn stick in it
    m = M(53)
    for j in range(7): R = 1.0 - j * .13; [rockball(m, math.cos(a) * R * .6, .16 + j * .27, math.sin(a) * R * .6, .30 - j * .018, 90 + j * 9 + k, '#2b2422', '#5a4a44') for k, a in enumerate(np.linspace(0, 6.283, max(1, 6 - j), endpoint=False) + j * .5)]
    m.rod((.05, 1.4, 0), (.16, 2.9, .05), .03, .022, 5, '#a58d6a'); return m
@thing('fg_rope', 170)
def rope(far):      # ten metres of the climbers' path: weathered posts and two ropes
    m = M(54); [m.rod((x, -.5, 0), (x + .03, 1.05, 0), .06, .05, 5 if far else 7, '#8a7762') for x in (-5, -2.5, 0, 2.5)]
    for h in (.5, .92):
        for a in (-5, -2.5, 0, 2.5):
            q = [(a + 2.5 * t, h - .10 * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, 3 if far else 6)]; [m.rod(p, r, .018, .018, 3 if far else 4, '#c9b48c') for p, r in zip(q, q[1:])]
    return m
@thing('fg_yukiboo', 260, .2)
def yukiboo(far):      # the snow plough's marker: a red and white pole
    m = M(55); [m.rod((0, .4 * i, 0), (0, .4 * i + .4, 0), .035, .035, 5 if far else 7, '#c8322a' if i % 2 else '#eeeae0') for i in range(8)]; return m
@thing('fg_dan', 420)
def dan(far):      # six metres of low wall in lava stone, its coping
    m = M(56); R = np.random.default_rng(5)
    if far: m.box(0, -.8, 0, 6, 1.6, .7, '#453b38'); return m
    for j in range(4):
        x = -3 + (.0 if j % 2 else -.0)
        while x < 2.99: w = min(3 - x, R.uniform(.45, .95)); c = tint('#4a3f3b' if R.random() > .25 else '#603a30', R.uniform(.8, 1.15)); m.box(x + w / 2, -.6 + j * .35, 0, w - .03, .33, .62 + R.uniform(0, .08), c); x += w
    m.box(0, .8, 0, 6.02, .14, .8, '#6a5f59'); return m
@thing('fg_hiroba', 1600)
def hiroba(far):      # the square's floor, 12 by 12: dark asphalt slabs (a reach of 1600: floors never dissolve between near and far)
    m = M(57); m.quad((-6, 0, 6), (6, 0, 6), (6, 0, -6), (-6, 0, -6), '#5d5854')
    if not far: [m.quad((x + .02, .008, 6), (x + .02, .008, -6), (x - .02, .008, -6), (x - .02, .008, 6), '#4c4845') for x in (-3, 0, 3)]; [m.quad((-6, .008, z + .02), (6, .008, z + .02), (6, .008, z - .02), (-6, .008, z - .02), '#4c4845') for z in (-3, 0, 3)]
    return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': T['format'], 'note': "Mount Fuji: tools/fuji/kit.py. Letters cut from Noto Sans CJK, SIL Open Font License 1.1", 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; out = P('models/fuji/street.json'); json.dump(d, open(out, 'w'), separators=(',', ':'))
    from pack_kit import pack
    pack(out); b = open(out, 'rb').read(); print(len(A), 'things,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
