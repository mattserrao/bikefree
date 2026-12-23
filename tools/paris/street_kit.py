#!/usr/bin/env python3
"""[paris treatment, 23 Dec 2026] What stands in Paris's streets, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py).
Cars, bicycles and benches come from Tokyo's and Central Park's kits; the city's own things are modelled here: cast-iron lamps with one and two lanterns, kiosks, advertising columns, green benches, drinking
fountains, a metro entrance, flower stalls, box hedges, and wooden shopfronts with a door, a base and an invented name (road.py sets them against the houses' own walls).
  python3 tools/paris/street_kit.py [-v]      → models/paris/street.json"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, STRINGS, GLOW, REACH, FOOT = {}, {}, {}, {}, {}
IRON, GREEN, DEEP, WARM, AMBER, STONE, GILT = '#27332e', '#24513b', '#173a2a', '#ffe0a8', '#ffb45a', '#c9bfa9', '#c9a24e'
def tint(c, k): return '#%02x%02x%02x' % tuple(int(max(0, min(255, v * k))) for v in rgb(c))


# ---------------------------------------------------------------------------------------------------------------- letters
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
_T = {}
def runs(t, px=11):
    """a word as few rectangles: [(x0, x1, y0, y1)] in units of its height, and its width"""
    if (t, px) in _T: return _T[t, px]
    f = ImageFont.truetype(FONT, px * 4); w = int(f.getlength(t)) + 8; im = Image.new('L', (w, px * 6), 0); ImageDraw.Draw(im).text((4, 0), t, fill=255, font=f); a = np.array(im); rows = np.nonzero(a.max(1) > 90)[0]; a = a[rows[0]:rows[-1] + 1]; H = max(px, round(a.shape[0] / 4)); a = np.array(Image.fromarray(a).resize((max(1, round(w / 4)), H), Image.BOX)) > 105; out, used = [], np.zeros_like(a)
    for x in range(a.shape[1]):
        for y in range(H):
            if not a[y, x] or used[y, x]: continue
            y1 = y
            while y1 + 1 < H and a[y1 + 1, x] and not used[y1 + 1, x]: y1 += 1
            x1 = x
            while x1 + 1 < a.shape[1] and a[y:y1 + 1, x1 + 1].all() and not used[y:y1 + 1, x1 + 1].any(): x1 += 1
            used[y:y1 + 1, x:x1 + 1] = 1; out.append((x / H, (x1 + 1) / H, 1 - (y1 + 1) / H, 1 - y / H))
    _T[t, px] = out, a.shape[1] / H; return _T[t, px]
def write(m, t, x, y, z, h, col, glow=0, most=9, px=11):
    """letters on a face looking along −z, their middle at x (seen from the front, left is +x)"""
    B, w = runs(t, px); k = min(1, most / (w * h)); o = x + w * h * k / 2; c = rgb(col)
    for a, b, lo, hi in B: m.add([(o - a * h * k, y + lo * h, z), (o - b * h * k, y + lo * h, z), (o - b * h * k, y + hi * h, z), (o - a * h * k, y + hi * h, z)], [(0, 0, -1)] * 4, c, [0, 1, 2, 0, 2, 3], glow)
def face(m, x0, x1, y0, y1, z, col, glow=0, gloss=0):      # a plane looking along −z
    m.add([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], [(0, 0, -1)] * 4, rgb(col) if isinstance(col, str) else col, [0, 1, 2, 0, 2, 3], glow, gloss)
def tbox(m, x, y, z, w, h, d, col, glow=0, gloss=0):      # a box without its back and foot
    X0, X1, Z0, Z1 = x - w / 2, x + w / 2, z - d / 2, z + d / 2; face(m, X0, X1, y, y + h, Z0, col, glow, gloss); c = rgb(col)
    m.add([(X0, y, Z0), (X0, y, Z1), (X0, y + h, Z1), (X0, y + h, Z0)], [(-1, 0, 0)] * 4, c * .9, [0, 1, 2, 0, 2, 3], glow, gloss); m.add([(X1, y, Z1), (X1, y, Z0), (X1, y + h, Z0), (X1, y + h, Z1)], [(1, 0, 0)] * 4, c * .9, [0, 1, 2, 0, 2, 3], glow, gloss)
    m.add([(X0, y + h, Z0), (X0, y + h, Z1), (X1, y + h, Z1), (X1, y + h, Z0)], [(0, 1, 0)] * 4, c, [0, 1, 2, 0, 2, 3], glow, gloss)


# ---------------------------------------------------------------------------------------------------------------- lamps
def lantern(m, x, y, z, k, s):
    """the city's lantern: a tapered glass on a cup, a hooded cap, a finial"""
    m.lathe(x, y, z, [(.03 * k, -.10 * k), (.09 * k, -.02 * k), (.12 * k, .02 * k)], s, IRON); m.lathe(x, y, z, [(.12 * k, .02 * k), (.215 * k, .46 * k)], s, WARM, .95); m.lathe(x, y, z, [(.25 * k, .45 * k), (.24 * k, .49 * k), (.15 * k, .60 * k), (.10 * k, .62 * k), (.09 * k, .70 * k), (.02 * k, .74 * k), (.025 * k, .84 * k), (.001, .88 * k)], s, IRON)
    if s > 6:
        for i in range(4): a = i * math.pi / 2 + .785; m.rod((x + math.cos(a) * .125 * k, y + .02 * k, z + math.sin(a) * .125 * k), (x + math.cos(a) * .222 * k, y + .46 * k, z + math.sin(a) * .222 * k), .011 * k, .011 * k, 3, IRON)
def post(m, H, s, k=1):
    m.lathe(0, 0, 0, [(.27 * k, 0), (.27 * k, .10), (.21 * k, .16), (.22 * k, .42), (.17 * k, .52), (.15 * k, .86), (.19 * k, .92), (.10 * k, 1.02), (.085 * k, 1.5), (.10 * k, 1.56), (.075 * k, 1.64), (.055 * k, H - .3), (.085 * k, H - .24), (.05 * k, H - .14)], s, IRON)
    if s > 6: m.lathe(0, 0, 0, [(.105 * k, 1.55), (.105 * k, 1.60)], s, GILT); m.lathe(0, 0, 0, [(.088 * k, H - .26), (.088 * k, H - .21)], s, GILT)
def lamp_double(far):
    m = M(1); s = 10 if not far else 5; H = 4.75; post(m, H, s, 1.12)
    for q in (-1, 1):
        n = 7 if not far else 3; pts = [(q * .62 * math.sin(t * 1.5708), H - .55 + .62 * t ** 1.4, 0) for t in np.linspace(0, 1, n)]      # (the arm swings out and up)
        for a, b in zip(pts, pts[1:]): m.rod(a, b, .036, .03, 5 if not far else 3, IRON)
        if not far: [m.rod((q * (.18 + .13 * math.cos(a)), H - .22 + .13 * math.sin(a), 0), (q * (.18 + .13 * math.cos(b)), H - .22 + .13 * math.sin(b), 0), .016, .016, 3, IRON) for a, b in zip(np.linspace(-1.2, 3.6, 8), np.linspace(-1.2, 3.6, 8)[1:])]
        lantern(m, q * .62, H + .17, 0, 1.18, s)
    m.lathe(0, H - .14, 0, [(.05, 0), (.08, .1), (.03, .3), (.05, .38), (.001, .52)], s, IRON); return m
def lamp_single(far): m = M(2); s = 10 if not far else 5; post(m, 3.7, s, .95); lantern(m, 0, 3.68, 0, 1.25, s); return m
EXTRA.update(lamp_double=lamp_double, lamp_single=lamp_single, sidelamp=lamp_single); REACH.update(lamp_double=330, lamp_single=270, sidelamp=200); FOOT.update(lamp_double=.5, lamp_single=.5, sidelamp=.5)
GLOW.update(lamp_double=[18, '#ffd092', .95], lamp_single=[14, '#ffcc8a', .85], sidelamp=[12, '#ffc884', .7])
def sig_fr(far):      # traffic lights, green for the race
    m = M(3); s = 8 if not far else 4; m.lathe(0, 0, 0, [(.13, 0), (.13, .25), (.065, .3), (.06, 3.0)], s, '#4b5450'); m.box(0, 2.35, -.12, .30, .86, .20, '#1b1f1e'); m.box(0, 1.55, -.09, .16, .40, .12, '#1b1f1e')
    for i, c in enumerate(('#52ffb8', '#6a4a12', '#5a1614')): m.lathe(0, 2.47 + i * .27, -.225, [(.095, 0), (.001, .004)], 10 if not far else 5, c, 0 if i else 1, axis=(0, 0, -1))
    m.lathe(0, 1.63, -.155, [(.045, 0), (.001, .004)], 6, '#52ffb8', 1, axis=(0, 0, -1)); return m
EXTRA['sig_fr'] = sig_fr; REACH['sig_fr'] = 220; FOOT['sig_fr'] = .4; GLOW['sig_fr'] = [4, '#49ffb0', .35]


# ---------------------------------------------------------------------------------------------------------------- the pavement's things
def dome(m, y, r, h, s, col): m.lathe(0, y, 0, [(r * 1.12, 0), (r * 1.12, .10), (r, .14)] + [(r * math.cos(t) * .98 + .01, .14 + h * math.sin(t)) for t in np.linspace(.12, 1.45, 5 if s > 6 else 3)] + [(.06, h + .16), (.10, h + .26), (.02, h + .40), (.001, h + .62)], s, col)
def poster(m, i, x0, x1, y0, y1, z):
    """an invented bill: a sun and a few lines in three flat colours"""
    A, B, C = [('#d8452e', '#f3d9a2', '#2b2f45'), ('#1f4e6b', '#f0b84a', '#f4ead2'), ('#e9c04c', '#b3322c', '#24344a'), ('#2e6b56', '#f4e6c8', '#d8452e'), ('#f1e4c8', '#2b4a78', '#d8452e')][i % 5]; g = .30; face(m, x0, x1, y0, y1, z, A, g); w, h, cx = x1 - x0, y1 - y0, (x0 + x1) / 2
    r = w * .30; n = 12; cy = y0 + h * .58; a = np.linspace(0, 6.283, n + 1)[:-1]; m.add([(cx, cy, z - .006)] + [(cx + math.cos(t) * r, cy + math.sin(t) * r, z - .006) for t in a], [(0, 0, -1)] * (n + 1), rgb(B), [k for j in range(n) for k in (0, 1 + (j + 1) % n, 1 + j)], g)
    for u, v, q in ((.10, .16, .12), (.20, .24, .22), (.86, .93, .10)): face(m, x0 + w * q, x1 - w * q, y0 + h * u, y0 + h * v, z - .006, C, g)
def turned(m, f, yaw):      # what f draws, turned about the middle
    k = len(m.V); f(); c, s = math.cos(yaw), math.sin(yaw)
    for L in (m.V, m.N):
        for i in range(k, len(L)): x, y, z = L[i]; L[i] = np.array([x * c + z * s, y, z * c - x * s])
def colonne(far):      # the advertising column
    m = M(4); s = 16 if not far else 8; m.lathe(0, 0, 0, [(.80, 0), (.80, .14), (.74, .2), (.74, .42), (.80, .48), (.68, .56), (.68, 3.0), (.80, 3.08), (.84, 3.3), (.90, 3.36)], s, GREEN); dome(m, 3.36, .84, .62, s, DEEP)
    for i in range(6): turned(m, (lambda: poster(m, (0, 1, 2, 3, 4, 1)[i], -.33, .33, .78, 2.86, -.685)) if not far else (lambda: face(m, -.34, .34, .78, 2.86, -.70, ('#d8452e', '#d9b45a', '#1f4e6b')[i % 3], .3)), i * math.pi / 3)
    if not far: m.lathe(0, 3.12, 0, [(.815, 0), (.835, .12)], s, WARM, .55)
    return m
def kiosque(far):      # a news stand: eight sides, papers in rows, a scalloped roof with a dome
    m = M(5); s = 8; m.lathe(0, 0, 0, [(1.42, 0), (1.42, .12), (1.36, .16), (1.36, .8), (1.40, .85)], s, GREEN); m.lathe(0, .85, 0, [(1.30, 0), (1.30, 1.62)], s, '#e9b66a', .5)
    for i in range(8): a = i / 8 * 6.283; m.rod((math.cos(a) * 1.36, .1, math.sin(a) * 1.36), (math.cos(a) * 1.36, 2.6, math.sin(a) * 1.36), .055, .055, 4, GREEN)
    m.lathe(0, 2.45, 0, [(1.38, 0), (1.40, .32), (1.86, .20), (1.90, .24), (1.2, .52), (1.05, .60)], 16 if not far else 8, GREEN); dome(m, 3.05, .92, .62, 12 if not far else 8, DEEP)
    def shelf():
        for r in range(3):
            tbox(m, 0, .86 + r * .5, -1.29, .90, .05, .16, DEEP)
            for j in range(5): poster(m, int(m.R.integers(5)), -.44 + j * .18, -.28 + j * .18, .93 + r * .5, 1.17 + r * .5 + .03 * (j % 2), -1.30)
    if not far:
        for i in (0, 1, 7, 3, 5): turned(m, shelf, (i + .5) * math.pi / 4)
        for i in (0, 2, 4, 6): turned(m, lambda: (tbox(m, 0, 2.47, -1.42, 1.0, .26, .05, DEEP), write(m, 'PRESSE', 0, 2.52, -1.452, .16, '#f4e2b0', .5, .9)), i * math.pi / 4)
    return m
def bench(far):      # the green slatted bench, iron feet
    m = M(6)
    for q in (-.78, .78): tbox(m, q, 0, 0, .06, .42, .42, IRON); m.box(q, .42, .20, .05, .42, .05, IRON)
    if far: tbox(m, 0, .42, -.02, 1.9, .05, .40, GREEN); m.box(0, .60, .20, 1.9, .26, .04, GREEN); return m
    for z in (-.18, -.05, .08): m.box(0, .42, z, 1.9, .045, .10, GREEN, gloss=.2)
    for y in (.55, .70): m.box(0, y, .19, 1.9, .10, .035, GREEN, gloss=.2)
    return m
def wallace(far):      # the drinking fountain: four figures hold up a scaled dome
    m = M(7); s = 12 if not far else 6; m.lathe(0, 0, 0, [(.52, 0), (.52, .10), (.42, .16), (.36, .5), (.44, .62), (.33, .74), (.36, 1.0), (.46, 1.06), (.46, 1.14), (.30, 1.18)], s, GREEN); dome(m, 2.12, .44, .42, s, GREEN); m.lathe(0, 1.15, 0, [(.05, 0), (.03, 1.0)], 5, '#bcd6d8', gloss=.6)
    for i in range(4): a = i * 1.5708 + .785; x, z = math.cos(a) * .31, math.sin(a) * .31; m.lathe(x, 1.14, z, [(.10, 0), (.075, .3), (.055, .46), (.085, .62), (.075, .72), (.03, .78), (.055, .84), (.058, .91), (.07, .96), (.05, 1.0)], 7 if not far else 4, GREEN)
    return m
def metro(far):      # the way down to the trains: a green iron rail round the stair, two stems that bend over with amber buds, the sign between them
    m = M(8); s = 6 if not far else 3; W, L = 1.5, 4.6; G = '#3f6b4c'
    m.quad((-W, .02, 0), (W, .02, 0), (W, .02, L), (-W, .02, L), '#1a1a1c', both=True); [tbox(m, 0, .02, .3 + i * .5, 2 * W - .2, max(.01, .14 - i * .02), .3, tint('#8d8578', 1 - i * .11)) for i in range(8 if not far else 3)]
    for q in (-1, 1): m.box(q * W, 0, L / 2, .22, .22, L, STONE)
    m.box(0, 0, L, 2 * W + .22, .22, .22, STONE)
    for q in (-1, 1):
        for z in np.linspace(.1, L, 6 if not far else 3): m.rod((q * W, .2, z), (q * W, 1.12, z), .035, .03, s, G)
        m.rod((q * W, 1.10, .1), (q * W, 1.10, L), .035, .035, s, G); m.rod((q * W, .34, .1), (q * W, .34, L), .025, .025, s, G)
    m.rod((-W, 1.1, L), (W, 1.1, L), .035, .035, s, G)
    if not far:
        for q in (-1, 1):
            for z in np.linspace(.5, L - .45, 5): m.ring(q * W, .72, z, .27, .024, 12, G, axis=(1, 0, 0), sides=3)
        for x in (-.9, 0, .9): m.ring(x, .72, L, .27, .024, 12, G, sides=3)
    for q in (-1, 1):
        T = np.linspace(0, 1, 9 if not far else 5); pts = [(q * (W + .10 * math.sin(t * 3.0) - .34 * max(0, t - .7) / .3), .2 + 3.3 * t - .10 * max(0, t - .85) / .15, .05 - .28 * max(0, t - .72) / .28) for t in T]
        for i, (a, b) in enumerate(zip(pts, pts[1:])): m.rod(a, b, .095 - .055 * T[i], .095 - .055 * T[i + 1], s + 1, G)
        x, y, z = pts[-1]; m.ball(x, y - .06, z - .08, .17, AMBER, 9 if not far else 5, 1, sy=1.25); m.lathe(x, y + .03, z - .05, [(.15, 0), (.12, .08), (.02, .14)], s + 2, G)
    m.box(0, 2.42, .02, 2.62, .56, .07, G); face(m, -1.24, 1.24, 2.47, 2.93, -.022, '#f0d58c', .55); write(m, 'MÉTROPOLITAIN', 0, 2.57, -.032, .26, '#1f4a35', 0, 2.25, px=12 if not far else 7); return m
def fleurs(far):      # a flower stall: steps of buckets under a striped awning
    m = M(9); W = 3.2
    for q in (-1, 1): m.rod((q * (W / 2 - .05), 0, -.95), (q * (W / 2 - .05), 2.15, -.95), .03, .03, 4, DEEP); m.rod((q * (W / 2 - .05), 0, .75), (q * (W / 2 - .05), 2.65, .75), .03, .03, 4, DEEP)
    n = 8 if not far else 4
    for i in range(n): x0, x1 = -W / 2 - .1 + (W + .2) * i / n, -W / 2 - .1 + (W + .2) * (i + 1) / n; c = '#2f7a52' if i % 2 else '#f2ecdc'; m.quad((x0, 2.12, -1.25), (x0, 2.7, .85), (x1, 2.7, .85), (x1, 2.12, -1.25), c, both=True, glow=.06); m.quad((x0, 1.9, -1.25), (x0, 2.12, -1.25), (x1, 2.12, -1.25), (x1, 1.9, -1.25), c, both=True, glow=.06)
    m.quad((-W / 2, 0, .8), (-W / 2, 2.6, .8), (W / 2, 2.6, .8), (W / 2, 0, .8), '#3a2f26', both=True); C = ['#e23d4f', '#f2a2b8', '#f6d24a', '#f7f1e6', '#b65ac0', '#ef7a34', '#7a62c8']
    for r in range(3):
        y, z = .02 + r * .36, -.72 + r * .52; tbox(m, 0, 0, z, W - .2, y + .05, .5, '#5a4632')
        for j in range(8 if not far else 4):
            x = -W / 2 + .3 + j * (W - .6) / (7 if not far else 3); m.lathe(x, y + .05, z, [(.10, 0), (.135, .26)], 6 if not far else 4, ('#8f9b9b', '#2f5c4a', '#b56a42')[(j + r) % 3]); c = C[(j * 3 + r * 2) % 7]; m.ball(x, y + .43, z, .19, '#3f6b36', 6 if not far else 4, sy=.8)
            if not far: [m.ball(x + m.R.uniform(-.15, .15), y + .47 + m.R.uniform(0, .15), z + m.R.uniform(-.14, .14), .062, tint(c, m.R.uniform(.88, 1.1)), 4, .06) for _ in range(5)]
            else: m.ball(x, y + .52, z, .16, c, 5, .06)
    m.ball(0, 2.1, -.2, .10, WARM, 6, 1); return m
def grille(far):      # the iron grate at a tree's foot
    m = M(10); n = 20 if not far else 8
    if not far: m.lathe(0, .010, 0, [(1.1, 0), (.3, .001)], n, '#2b2620')
    for r0, r1 in (((.42, .56), (.62, .74), (.80, .92), (.98, 1.10)) if not far else ((.42, 1.1),)): m.lathe(0, .018, 0, [(r1, 0), (r0, .004)], n, '#3d3a34')
    return m
def hedge(kind):      # clipped box in a low stone kerb, 4 m of it
    def f(far):
        m = M(11 + kind); W, L, H = .95, 4.0, .62; g = ['#3f6233', '#466b38', '#3a5a30'][kind]; n = 10 if not far else 2; m.box(0, 0, 0, L, .16, W + .34, STONE)
        for i in range(n):
            x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; c = tint(g, m.R.uniform(.86, 1.14)); q = m.R.uniform(-.02, .02); tbox(m, (x0 + x1) / 2, .16, 0, x1 - x0, H + q, W - .1, c); m.add([(x0, .16, W / 2 - .05), (x1, .16, W / 2 - .05), (x1, .16 + H + q, W / 2 - .05), (x0, .16 + H + q, W / 2 - .05)], [(0, .2, 1)] * 4, rgb(c), [0, 1, 2, 0, 2, 3])
        if kind:
            C = [None, ('#d84a58', '#f0a0ae', '#f4efe4'), ('#f0c446', '#ef8a3a', '#f4efe4')][kind]
            for i in range(64 if not far else 9): c = C[m.R.integers(3)]; x, z = m.R.uniform(-L / 2 + .1, L / 2 - .1), m.R.uniform(-W / 2 + .12, W / 2 - .12); m.lathe(x, .16 + H - .01, z, [(.075 if not far else .22, 0), (.06 if not far else .18, .07), (.001, .10)], 5, tint(c, m.R.uniform(.9, 1.08)), .03)
        return m
    return f
def oranger(far):      # an orange tree in its white and green box
    m = M(15); m.box(0, .06, 0, .74, .68, .74, '#e9e4d6')
    for x in (-.37, .37):
        for z in (-.37, .37): m.box(x, 0, z, .09, .86, .09, GREEN)
    m.rod((0, .7, 0), (0, 1.45, 0), .035, .03, 5, '#5b4634'); m.ball(0, 1.92, 0, .56, '#3d6433', 10 if not far else 6, sy=.95)
    if not far:
        for _ in range(26): a, t = m.R.uniform(0, 6.283), m.R.uniform(-.7, 1.0); m.ball(math.cos(a) * math.cos(t) * .55, 1.92 + math.sin(t) * .52, math.sin(a) * math.cos(t) * .55, .05, '#ef8a2e', 5, .04)
    return m
def borne(far): m = M(16); m.lathe(0, 0, 0, [(.075, 0), (.075, .08), (.055, .12), (.05, .82), (.075, .86), (.07, .98), (.001, 1.04)], 8 if not far else 5, IRON); return m
def viarail(far):      # the viaduct's side: riveted plate below, a lattice, a broad rail; 4 m
    m = M(17); c = '#5c7a76'; m.box(0, -.5, 0, 4.0, .72, .12, tint(c, .8)); m.box(0, 1.16, 0, 4.0, .10, .16, c); m.box(0, .22, 0, 4.0, .07, .14, c); m.box(-1.96, .1, 0, .14, 1.2, .16, tint(c, .92))
    if far: [m.quad((-1.9 + i * .95, .28, 0), (-1.1 + i * .95, 1.16, 0), (-1.0 + i * .95, 1.16, 0), (-1.8 + i * .95, .28, 0), c, both=True) for i in range(4)]; return m
    for i in range(8):
        x = -1.75 + i * .5
        for q in (-1, 1): m.rod((x - q * .25, .28, q * .015), (x + q * .25, 1.16, q * .015), .022, .022, 3, c)
        m.ball(x, .72, 0, .05, GILT, 5); m.ball(x, .0, -.07, .035, c, 4)
    return m
def guirlande(far):      # across the street: two poles, coloured paper lanterns and bulbs on a line, 17 m
    m = M(18); W = 8.6; C = ['#e0493c', '#f1c24a', '#3a78c0', '#f3ead6', '#4a9a68']
    for q in (-1, 1): m.lathe(q * W, 0, 0, [(.10, 0), (.06, .3), (.05, 5.6), (.09, 5.66), (.001, 5.8)], 6 if not far else 4, IRON)
    y = lambda x: 4.55 + 1.0 * (x / W) ** 2; X = np.linspace(-W, W, 25 if not far else 9); [m.rod((a, y(a), 0), (b, y(b), 0), .012, .012, 3, '#2b2b2b') for a, b in zip(X, X[1:])]
    for i, x in enumerate(np.linspace(-W + .5, W - .5, 27 if not far else 14)):
        if i % 3 == 1 or far: m.ball(x, y(x) - .24, 0, .19, C[i // (3 if not far else 1) % 5], 8 if not far else 5, .62, sy=1.1)
        else: m.ball(x, y(x) - .07, 0, .05, WARM, 5, 1)
    return m
EXTRA.update(colonne=colonne, kiosque=kiosque, bench=bench, wallace=wallace, metro=metro, fleurs=fleurs, grille=grille, buis=hedge(0), buis_rouge=hedge(1), buis_or=hedge(2), oranger=oranger, borne=borne, viarail=viarail, guirlande=guirlande)
REACH.update(colonne=240, kiosque=240, bench=110, wallace=150, metro=240, fleurs=170, grille=60, buis=190, buis_rouge=190, buis_or=190, oranger=140, borne=90, viarail=260, guirlande=280); FOOT.update(grille=0, viarail=0, guirlande=0, buis=.6, buis_rouge=.6, buis_or=.6)
GLOW.update(colonne=[6, '#ffd9a0', .45], kiosque=[8, '#ffc67a', .8], metro=[9, '#ffb45a', .8], fleurs=[7, '#ffd9a0', .7], guirlande=[13, '#ffc07a', .6])


# ---------------------------------------------------------------------------------------------------------------- shopfronts
# name on the board, wood, letters, the awning's two colours or None, what is in the window; all invented. 5.6 m wide, 3.72 high; the back stands at the wall
SHOPS = {
    'boulangerie': ('BOULANGERIE LUCETTE', '#e8dcc0', '#8a5a1e', ('#d9a441', '#f4ecd8'), 'bread'), 'fleuriste': ('AU JARDIN DE ROSE', '#2f5a45', '#f0dca8', None, 'flowers'), 'librairie': ('LIBRAIRIE DU SOIR', '#1f3a55', '#e9c46a', ('#1f3a55', '#1f3a55'), 'books'),
    'fromagerie': ('FROMAGERIE BLANCHET', '#e9e2cc', '#2b4a6a', ('#2b4a6a', '#f4ecd8'), 'cheese'), 'cafe_front': ('CAFÉ DES TILLEULS', '#6b1f24', '#f0d58c', ('#8f2a2c', '#8f2a2c'), 'cafe'), 'bistrot': ('LE PETIT PELOTON', '#28452f', '#f0d58c', ('#28603c', '#f1ead6'), 'cafe'),
    'epicerie': ('ÉPICERIE FINE MARCEAU', '#7a4a26', '#f4e2b0', ('#a34a2a', '#f4ecd8'), 'jars'), 'pharmacie': ('PHARMACIE DU PARC', '#e6e3d8', '#1f7a4a', None, 'jars'), 'velos': ('CYCLES GASTON', '#d8a02e', '#2b2f38', None, 'bikes'), 'mode': ('MAISON ODETTE', '#23262d', '#e6d3a8', ('#23262d', '#23262d'), 'mode'),
    'jouets': ('JOUETS PIROUETTE', '#c23f32', '#fbe7b0', ('#e9c04c', '#c23f32'), 'toys'), 'papeterie': ('LA PLUME D’OR', '#3d5a6b', '#f0d58c', None, 'books'), 'vins': ('VINS ET BULLES', '#5a1f33', '#e8cf9a', ('#5a1f33', '#5a1f33'), 'bottles'), 'poisson': ('LA VAGUE BLEUE', '#d9e6e8', '#1f5672', ('#2f7a9a', '#f1f4ee'), 'fish'),
    'horloger': ('L’HEURE EXACTE', '#2c3a2f', '#e6c878', None, 'clocks'), 'resto': ('CHEZ MARGUERITE', '#e6c5b4', '#7a2a3a', ('#c96a7a', '#f7ece2'), 'cafe'), 'the': ('THÉS DE MINUIT', '#1f4a4a', '#f0dca8', ('#1f4a4a', '#e8dcc0'), 'jars'), 'salon': ('SALON CÉLESTINE', '#e9dfe6', '#6a3a62', None, 'mode'),
    'croissant': ('AU BON CROISSANT', '#a8683a', '#fbe9c4', ('#7a4a2a', '#f4e2c0'), 'bread'), 'tissus': ('TISSUS COLOMBE', '#4a4f7a', '#f0e2c4', ('#6a70a4', '#f2ecdf'), 'cloth'), 'disques': ('DISQUES AZUR', '#f0b23c', '#22303f', None, 'books'), 'glacier': ('GLACES SORBETTE', '#f3d3d6', '#a33a56', ('#ef9fb0', '#fff4ec'), 'toys'),
    'brasserie': ('BRASSERIE DE LA BUTTE', '#7a2320', '#f4d99a', ('#b3392f', '#b3392f'), 'cafe'), 'chocolat': ('CHOCOLATS HORTENSE', '#4a2c24', '#e9c890', ('#b88a5a', '#f1e4cc'), 'jars'),
}
def goods(m, what, x0, x1, y, z, n):
    """what stands in the window, small and bright, on two shelves"""
    R = m.R; C = {'bread': ['#c98a42', '#b87432', '#e0b26a'], 'flowers': ['#e23d4f', '#f2a2b8', '#f6d24a', '#f7f1e6', '#b65ac0'], 'books': ['#a33a36', '#2f5c7a', '#d8b45a', '#3a5a40', '#e9e2cc', '#6b4a7a'], 'cheese': ['#f0cf6a', '#f4ead0', '#e8b84a'], 'jars': ['#a33a36', '#d8a02e', '#4a7a4a', '#8a5a36', '#e9d9b8'], 'mode': ['#2f3a55', '#8f2a3c', '#d9c9a8'], 'toys': ['#e0493c', '#f1c24a', '#3a78c0', '#f3ead6', '#4a9a68'], 'bottles': ['#1f4a2e', '#4a1a26', '#c9a24e', '#2a3a22'], 'fish': ['#9fb8c4', '#e8907a', '#c9d6da'], 'clocks': ['#e9dcc0', '#c9a24e', '#f4efe2'], 'cloth': ['#c23b2e', '#2f5c7a', '#e9c04c', '#5b8f7a', '#e79aa6', '#f1e8d8']}[what]
    if what == 'mode':
        for x in np.linspace(x0 + .35, x1 - .35, 3 if x1 - x0 > 1.5 else 1): m.lathe(x, y, z, [(.05, 0), (.03, .5), (.24, .52), (.12, .95), (.17, 1.2), (.05, 1.3), (.04, 1.38), (.09, 1.5), (.001, 1.62)], 7, C[R.integers(3)], .22)
        return
    for r in (0, 1):
        yy = y + r * .72; tbox(m, (x0 + x1) / 2, yy - .04, z, x1 - x0, .04, .24, '#6b4a30', .10)
        for x in np.linspace(x0 + .1, x1 - .1, n):
            c = tint(C[R.integers(len(C))], R.uniform(.85, 1.12)); h = R.uniform(.14, .30)
            if what == 'bread': m.ball(x, yy + .07, z, .085, c, 5, .38, sy=.8)
            elif what == 'cheese': m.lathe(x, yy, z, [(.09, 0), (.09, .09), (.001, .092)], 7, c, .38)
            elif what == 'bottles': m.lathe(x, yy, z, [(.045, 0), (.045, .2), (.018, .27), (.018, .36)], 5, c, .3)
            elif what == 'toys': (m.ball(x, yy + .09, z, .09, c, 6, .38) if R.random() < .5 else tbox(m, x, yy, z, .13, h, .12, c, .36))
            elif what == 'fish': m.lathe(x - .1, yy + .05, z, [(.001, 0), (.05, .07), (.03, .19), (.05, .24)], 5, c, .34, axis=(1, .1, 0))
            elif what == 'clocks': m.lathe(x, yy + .16, z - .05, [(.10, 0), (.001, .012)], 9, c, .42, axis=(0, 0, -1)); m.lathe(x, yy + .16, z - .03, [(.12, 0), (.10, .01)], 9, '#5a3a22', .2, axis=(0, 0, -1))
            elif what == 'cloth': m.lathe(x, yy, z, [(.07, 0), (.07, .52)], 6, c, .32)
            elif what == 'flowers': m.lathe(x, yy, z, [(.05, 0), (.07, .14)], 5, '#8f9b9b', .2); m.ball(x, yy + .24, z, .12, c, 6, .3)
            else: tbox(m, x, yy, z, .07 if what == 'books' else .11, h + .08, .12, c, .36)
def shop(key, seed):
    name, wood, ink, awn, what = SHOPS[key]; W, H, D = 5.6, 3.72, .34; dk, lt = tint(wood, .78), tint(wood, 1.1)
    def f(far):
        m = M(seed); door = (-1 if seed % 2 else 1) * 1.72; Z = -D; face(m, -W / 2, W / 2, 0, H, -.05, {'cafe': '#e09a4a', 'mode': '#e6c48c'}.get(what, '#eeb465'), .42)      # (the lit room)
        for u, v in ((-W / 2, door - .5), (door + .5, W / 2)):      # the base, panelled
            tbox(m, (u + v) / 2, 0, Z / 2 - .02, v - u, .62, D - .04, wood)
            if not far: k = max(1, round((v - u) / 1.1)); [tbox(m, u + (v - u) * (i + .5) / k, .12, Z + .01, (v - u) / k - .16, .38, .05, dk) for i in range(k)]
        tbox(m, 0, 2.86, Z / 2 - .03, W, .72, D + .06, wood); tbox(m, 0, H - .16, Z / 2 - .08, W + .16, .16, D + .16, lt); face(m, -W / 2 + .16, W / 2 - .16, 2.95, 3.48, Z - .062, dk)
        for x in (-W / 2 + .13, W / 2 - .13): tbox(m, x, 0, Z / 2 - .04, .26, 2.9, D + .06, lt)
        for x in (door - .56, door + .56): tbox(m, x, 0, Z / 2, .13, 2.88, D, wood)
        for u, v in ((-W / 2 + .26, door - .62), (door + .62, W / 2 - .26)):
            k = max(1, round((v - u) / 1.25)); [tbox(m, u + (v - u) * i / k, .62, Z + .04, .06, 2.26, .07, wood) for i in range(1, k)]; tbox(m, (u + v) / 2, 2.30, Z + .04, v - u, .06, .07, wood)
            if not far and what not in ('cafe', 'bikes') and v - u > .35: goods(m, what, u + .05, v - .05, .72, Z + .19, max(3, int((v - u) / .19)))
            if what == 'cafe' and v - u > .8: tbox(m, (u + v) / 2, .62, -.09, v - u, .5, .05, '#7a3a24', .15); [m.ball(x, 1.9, -.12, .10, '#fff0cc', 6 if not far else 4, 1) for x in np.linspace(u + .4, v - .4, max(1, int((v - u) / .9)))]
            if what == 'bikes' and not far and v - u > 1.3:
                for x in np.linspace(u + .7, v - .7, max(1, int((v - u) / 1.4))):
                    for q in (-1, 1): m.ring(x + q * .33, 1.02, -.2, .27, .02, 14, '#2b2f38', sides=3)
                    for a, b in (((-.33, 1.02), (-.05, 1.42)), ((.33, 1.02), (.22, 1.48)), ((-.05, 1.42), (.22, 1.42)), ((-.02, 1.02), (.22, 1.42))): m.rod((x + a[0], a[1], -.2), (x + b[0], b[1], -.2), .018, .018, 3, '#c8382e')
        # the door, set back a little: a panel below, glass above, a brass handle, a stone step
        z = Z + .12; tbox(m, door, 0, z, .98, .82, .06, dk); [tbox(m, door + q * .44, .82, z, .10, 1.46, .06, dk) for q in (-1, 1)]; tbox(m, door, 2.22, z, .98, .12, .06, dk); tbox(m, door, 0, Z - .08, 1.2, .07, .34, STONE)
        if far: face(m, -W * .33, W * .33, 3.13, 3.30, Z - .07, ink, .15)
        else:
            tbox(m, door, .14, z - .03, .62, .5, .03, wood); m.rod((door + .34, .98, z - .07), (door + .34, 1.42, z - .07), .018, .018, 4, GILT); write(m, name, 0, 3.05, Z - .07, .33, ink, .28, W - .7, px=12)
            for x in (-1.7, 0, 1.7): m.rod((x, 3.62, Z - .05), (x, 3.72, Z - .34), .014, .014, 3, IRON); m.lathe(x, 3.62, Z - .36, [(.10, 0), (.03, .10)], 6, IRON); m.ball(x, 3.61, Z - .36, .045, WARM, 5, 1)
        if awn:      # the awning, drawn out over the pavement
            n = 1 if awn[0] == awn[1] else 14 if not far else 7; y0, y1, o = 2.92, 2.30, 1.25
            for i in range(n): x0, x1 = -W / 2 + .1 + (W - .2) * i / n, -W / 2 + .1 + (W - .2) * (i + 1) / n; c = awn[i % 2]; m.quad((x0, y1, Z - o), (x0, y0, Z), (x1, y0, Z), (x1, y1, Z - o), c, both=True, glow=.05); m.quad((x0, y1 - .2, Z - o), (x0, y1, Z - o), (x1, y1, Z - o), (x1, y1 - .2, Z - o), tint(c, .94), both=True, glow=.05)
        if key == 'pharmacie':
            for w, h in ((.62, .2), (.2, .62)): m.box(2.35, 3.95 - h / 2 - .1, Z - .35, w, h, .14, '#35d07a', glow=.95)
        return m
    return f
for i, k in enumerate(SHOPS): EXTRA[f'sh_{k}'] = shop(k, 40 + i); REACH[f'sh_{k}'] = 230; FOOT[f'sh_{k}'] = 0; GLOW[f'sh_{k}'] = [8.5, '#ffc67e', .8]
def porte(far):      # a carriage door in its stone arch: between the shops, the way into the houses
    m = M(60); s = 10 if not far else 4; W, H = 2.0, 3.3; c = '#2f5560'
    tbox(m, 0, 0, -.10, W + .7, H + .55, .14, STONE); face(m, -W / 2, W / 2, 0, H - .7, -.175, c); T = np.linspace(0, math.pi, s + 1); m.add([(0, H - .7, -.175)] + [(math.cos(t) * W / 2, H - .7 + math.sin(t) * .7, -.175) for t in T], [(0, 0, -1)] * (s + 2), rgb('#e9c07a'), [k for j in range(s) for k in (0, j + 2, j + 1)], .35)
    if not far:
        for q in (-1, 1):
            for y0, h in ((.15, .7), (1.0, 1.35)): tbox(m, q * W / 4, y0, -.19, W / 2 - .2, h, .04, tint(c, 1.25)); tbox(m, q * W / 4, y0 + .08, -.20, W / 2 - .36, h - .16, .04, tint(c, .85))
            m.ball(q * .12, 1.15, -.23, .045, GILT, 6)
        tbox(m, 0, H - .1, -.2, .34, .42, .1, tint(STONE, 1.08))
    return m
EXTRA['porte'] = porte; REACH['porte'] = 200; FOOT['porte'] = 0


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); C = json.load(open(P('models/nyc/park-street.json')))['assets']; A = {n: T['assets'][n] for n in ('sedan', 'suv', 'hatch', 'truck', 'bus', 'motobike', 'bikes', 'cafe', 'scooter') if n in T['assets']}
    A['parkbench'] = C['parkbench']
    for n, f in EXTRA.items(): A[n] = two(f)
    json.dump({'format': T['format'], 'note': 'Paris: tools/paris/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(P('models/paris/street.json'), 'w'), separators=(',', ':'))
    print(len(A), 'things,', os.path.getsize(P('models/paris/street.json')) // 1024, 'KB')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
