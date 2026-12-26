#!/usr/bin/env python3
"""[teide treatment, 26 Dec 2026] What stands beside the road up Teide, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/athens/kit.py, tools/masca/kit.py). Fronts look out along −z. The white houses, the church, palms, cactus and the lizard are Lanzarote's (tools/timanfaya/kit.py).
  td_paso… pavements and the square at the finish (pave.py) · td_muro 6 m of wall in dark lava stone · td_vista the look-out's balcony · td_estacion the cable car's station · td_taji the red tajinaste, a spire of flowers as tall as a man and a half, td_mata its young rosettes, td_retama the white broom of Teide, td_codeso the yellow ·
  td_refugio a forester's stone hut, td_lena a stack of logs, td_mesa a picnic table, td_torre the fire watch's tower, td_tronco a burnt trunk that lies, td_tocon a burnt stump, td_colmenas a row of beehives, td_catalejo a telescope on its post, td_letrero0–6 wooden boards with words, td_horno a pitch kiln, td_galeria the mouth of a water gallery, td_remate a wall's end pillar
  python3 tools/teide/kit.py → models/teide/street.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import masca.kit as K
from masca.kit import A, EXTRA, FOOT, GLOW, M, REACH, leaves, rgb, stones, thing, tiles, tint, two
from teide import pave
from wuling.kit import text as words
P = lambda *a: os.path.join(ROOT, *a)
for q in (EXTRA, REACH, FOOT, GLOW): q.clear()
LAVA = ['#5a4c46', '#6b5a50', '#4b403c', '#776457', '#625049', '#51453f']; JOINT = '#2f2826'; WHITE, WOOD, DARKW, GLASS, STEEL = '#efeae0', '#8a5f3c', '#4d3626', '#2a3238', '#8f979c'
for _n, _a, _b, _s, _f, _l in pave.sections(): thing(_n, 1500 if _a < 9000 else 1800, 0)(lambda far, q=(_a, _b, _s, _f, _l): pave.model(M(1), *q, far, rgb, tint))


@thing('td_muro', 700, 0)
def muro(far):
    m = M(3); [stones(m, (x0, z), (x1, z), -1.1, .82, far, sd, 1.15, LAVA, JOINT) for x0, x1, z, sd in ((3.02, -3.02, -.22, 5), (-3.02, 3.02, .22, 6))]
    for i in range(5 if not far else 2): n = 5 if not far else 2; m.box(-3 + 6 * (i + .5) / n, .80, 0, 6 / n - .03, .17, .60, tint('#8a7566', .9 + .2 * m.R.random()))
    for q in (-1, 1): m.quad((q * 3.02, -1.1, q * .22), (q * 3.02, -1.1, -q * .22), (q * 3.02, .82, -q * .22), (q * 3.02, .82, q * .22), LAVA[2])
    return m


@thing('td_remate', 200, 0)
def remate(far): m = M(25); [stones(m, a, b, -.8, 1.02, far, 9, 1.15, LAVA, JOINT) for a, b in (((.36, -.36), (-.36, -.36)), ((-.36, .36), (.36, .36)), ((.36, .36), (.36, -.36)), ((-.36, -.36), (-.36, .36)))]; m.box(0, 1.0, 0, .92, .16, .92, '#8a7566'); return m      # (the pillar a wall ends in)


@thing('td_vista', 1400, 0)
def vista(far):      # 14 m of parapet round a flagged bay, two benches; its open side to the road
    m = M(8); K.slabs(m, -7, 7, -5.5, 5, .06, 9, 8, far, 8, ['#8a7a6c', '#988777', '#7c6e62'], '#4a413b'); W_ = [((7, 5), (7, -2.5)), ((7, -2.5), (4.2, -5.5)), ((4.2, -5.5), (-4.2, -5.5)), ((-4.2, -5.5), (-7, -2.5)), ((-7, -2.5), (-7, 5))]
    for i, (a, b) in enumerate(W_): stones(m, a, b, -5, .92, far, 40 + i, 1.2, LAVA, JOINT); a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); n = np.array([u[1], -u[0]]); stones(m, tuple(b - n * .5), tuple(a - n * .5), -.1, .92, far, 50 + i, 1.2, LAVA, JOINT); c = (a + b) / 2 - n * .25; m.box(c[0], .90, c[1], float(np.hypot(*(b - a))) + .28, .17, .72, tint('#a08d7c', 1), yaw=math.atan2(-u[1], u[0]))
    for x in (-3.2, 3.2): m.box(x, .06, -3.9, 2.2, .42, .5, LAVA[1]); m.box(x, .48, -3.9, 2.3, .09, .6, WOOD)
    return m


@thing('td_catalejo', 160)
def catalejo(far): m = M(9); m.lathe(0, 0, 0, [(.20, 0), (.07, .12), (.07, 1.25)], 7, '#3f5a6a'); m.rod((0, 1.42, .28), (0, 1.52, -.42), .13, .10, 8, '#9aa4a8'); m.rod((0, 1.42, .28), (0, 1.39, .44), .06, .05, 6, '#20262a'); m.box(0, 1.2, 0, .16, .2, .16, '#3f5a6a'); return m


@thing('td_estacion', 5000, 0)
def estacion(far):
    """the valley station: a long low house of white walls and dark stone, a hall with one great opening towards the mountain (−x), a terrace under a flat roof on the side of the road (−z)"""
    m = M(11); L, D, H = 34, 15, 6.4; [stones(m, a, b, -5, 1.5, far, 60 + i, 1.5, LAVA, JOINT) for i, (a, b) in enumerate((((L / 2, 0), (-L / 2, 0)), ((-L / 2, D), (L / 2, D)), ((-L / 2, 0), (-L / 2, D)), ((L / 2, D), (L / 2, 0))))]
    m.box(0, 1.5, D / 2, L, H - 1.5, D, WHITE); m.box(0, H, D / 2, L + 2.6, .55, D + 2.6, '#51473f'); m.box(0, H + .5, D / 2, L + 2.0, .12, D + 2.0, '#7a6a5c'); m.box(-L / 2 + 6, H + .55, D / 2, 12.6, 5.2, D - 2, WHITE); m.box(-L / 2 + 5.4, H + 5.7, D / 2, 15.6, .6, D + .6, '#51473f')      # the hall
    m.box(-L / 2 - .02, 2.2, D / 2, .1, 8.6, D - 4.4, '#191c1f'); m.box(-L / 2 - .10, 2.0, D / 2, .3, .4, D - 3.8, '#c23a2c')
    for z in (3.2, D - 3.2): m.lathe(-L / 2 - .3, H + 3.6, z, [(1.5, -.2), (1.5, .2)], 14 if not far else 7, '#c23a2c', axis=(0, 1, 0))
    n = 9 if not far else 9
    for i in range(n): x = -L / 2 + 14 + (L - 16) * i / (n - 1); m.box(x, 1.7, -.03, 1.6, 3.2, .08, GLASS, gloss=.6); (m.box(x, 1.7, -.08, .08, 3.2, .05, STEEL), m.box(x, 3.6, -.08, 1.6, .08, .05, STEEL)) if not far else None
    m.box(4.5, 4.9, -2.6, 23, .28, 5.6, '#51473f'); [m.box(x, -.3, -5.0, .22, 5.2, .22, WOOD) for x in np.linspace(-6.5, 15.5, 6)]; m.box(4.5, -.6, -2.6, 23, .75, 5.8, '#8a7a6c')
    for i in range(4 if not far else 2): x = -3 + 5.2 * i; m.lathe(x, .15, -2.9, [(.35, 0), (.05, .05), (.05, .72), (.62, .74), (.62, .79)], 8, STEEL); [m.box(x + q, .15, -2.9, .45, .45, .45, '#b5452f') for q in (-1.05, 1.05)]
    for x in (-L / 2 + 14.2, 0, 9): m.box(x + 6, H + .6, D / 2, 1.6, 1.0, 1.6, STEEL)
    return m


@thing('td_taji', 520, .2)
def taji(far):
    """the red tajinaste in flower: a rosette of silver leaves and one spire of thousands of small red flowers"""
    m = M(12); H, W_ = 2.55, .23; form = lambda t: W_ * (1.12 - .15 * t) * (1 - max(0, (t - .72) / .28) ** 1.7 * .93) * (.55 + .45 * min(1, t * 7)); n = 9 if not far else 6; m.lathe(0, .12, 0, [(form(t) * .80, H * t, tint('#8a2420', .75 + .3 * t)) for t in np.linspace(0, 1, 9 if not far else 6)], n, '#8a2420')
    k = 430 if not far else 40
    for i in range(k):
        t = ((i + .5) / k) ** .92; a = i * 2.39996; r = form(t) * m.R.uniform(.92, 1.22); c = np.array([math.cos(a) * r, .12 + H * t, math.sin(a) * r]); d = np.array([math.cos(a), .55, math.sin(a)]); d /= np.linalg.norm(d); u = np.array([-math.sin(a), 0, math.cos(a)]); v = np.cross(d, u); s = (.036 if not far else .13) * m.R.uniform(.7, 1.3) * (1 - .4 * t); col = ('#b3262c', '#cc3a40', '#9c1c28', '#d9666a', '#c8303a')[int(m.R.integers(5))]; m.add([c + u * s - d * s * .4, c + v * s * 1.5 + d * s, c - u * s - d * s * .4, c - v * s], [d] * 4, rgb(tint(col, m.R.uniform(.7, 1.2))), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    rosette(m, .62, 34 if not far else 9, far); return m
def rosette(m, R_, n, far):
    for i in range(n): a = i * 2.39996; e = .25 + .75 * (i / n); d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); s = np.array([-math.sin(a), 0, math.cos(a)]) * (.035 if not far else .10); p = np.array([0, .10, 0]); q = p + d * R_ * m.R.uniform(.8, 1.1) + [0, -.10, 0]; h = (p + q) / 2 + [0, .06, 0]; c = rgb(tint('#93a08c', m.R.uniform(.8, 1.15))); m.add([p, h + s, q, h - s], [(d[0] * .3, 1, d[2] * .3)] * 4, c, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
@thing('td_mata', 300, .2)
def mata(far): m = M(13); rosette(m, .50, 40 if not far else 12, far); return m


def retama(m, col, bloom, far):
    """a dome of broom: hundreds of thin upright wands, a few of them in flower"""
    n = 120 if not far else 16
    m.lathe(0, -.1, 0, [(.62, 0), (.74, .35), (.60, .75), (.30, 1.0), (.01, 1.08)], 9 if not far else 6, tint(col, .55))
    for i in range(n): a = i * 2.39996; e = .16 + 1.34 * (i / n) ** .8; d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); L = m.R.uniform(.96, 1.28); q = d * L * [.98, 1.02, .98]; s = np.array([-math.sin(a), 0, math.cos(a)]) * (.035 if not far else .16); c = bloom if m.R.random() < .34 else col; m.add([d * .45 - s, d * .45 + s, q + s * .5, q - s * .5], [d * .7 + [0, .6, 0]] * 4, rgb(tint(c, m.R.uniform(.78, 1.2))), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
thing('td_retama', 420, .7)(lambda far: retama(M(22), '#6f7d45', '#f0ead2', far)); thing('td_codeso', 420, .7)(lambda far: retama(M(23), '#74793c', '#e2b92e', far))


@thing('td_refugio', 1600, 0)
def refugio(far):      # a forester's hut of dark stone under tiles
    m = M(14); w, d, h, r = 9, 6.5, 3.0, 1.9; g = lambda s: h + r * (1 - abs(2 * s - 1)); pal = ['#8a7666', '#7a675a', '#9a8674', '#6b5a4f', '#a08c79']
    stones(m, (w / 2, 0), (-w / 2, 0), -3, h, far, 71, 1.1, pal, '#4a3f39'); stones(m, (-w / 2, d), (w / 2, d), -3, h, far, 72, 1.1, pal, '#4a3f39'); stones(m, (-w / 2, 0), (-w / 2, d), -3, g, far, 73, 1.1, pal, '#4a3f39'); stones(m, (w / 2, d), (w / 2, 0), -3, g, far, 74, 1.1, pal, '#4a3f39')
    for z0, z1 in ((-.5, d / 2), (d + .5, d / 2)): tiles(m, -w / 2 - .35, w / 2 + .35, z0, z1, h - .16, h + r + .12, far, 7)
    K.hole(m, 'front', -.6, 0, 1.15, 2.1, w, d, far, 'door', col='#3f6a48'); K.hole(m, 'front', 2.4, 1.0, .9, 1.0, w, d, far, col='#3f6a48'); K.hole(m, 'left', 0, 1.0, .9, 1.0, w, d, far, col='#3f6a48'); K.hole(m, 'right', 0, 1.0, .9, 1.0, w, d, far, col='#3f6a48'); K.hole(m, 'back', 1, 1.0, .9, 1.0, w, d, far, col='#3f6a48'); m.box(-2.9, h + .5, d * .7, .8, 2.4, .8, pal[1]); m.box(-3.4, 0, -.45, 1.8, .45, .5, WOOD)
    return m


@thing('td_lena', 420, .2)
def lena(far):      # pine logs stacked between two posts
    m = M(15); L = 4.2
    for r in range(4 if not far else 3):
        n = 7 - r if not far else 4 - r
        for i in range(n): k = 1 if not far else 1.7; x = (i - (n - 1) / 2) * .42 * k; y = .21 * k + r * .37 * k; m.rod((x, y, -L / 2), (x, y, L / 2), .205 * k, .205 * k, 8 if not far else 5, tint('#8a4e34', m.R.uniform(.8, 1.15))); [m.lathe(x, y, z, [(.001, 0), (.20 * k, 0)], 8 if not far else 5, '#d2a878', axis=(0, 0, s)) or m.lathe(x, y, z, [(.20 * k, 0), (.001, .01)], 8 if not far else 5, '#d2a878', axis=(0, 0, s)) for z, s in ((-L / 2, -1), (L / 2, 1))]
    return m


@thing('td_mesa', 260, .4)
def mesa(far): m = M(16); m.box(0, .72, 0, 2.0, .08, .8, WOOD); [m.box(0, .42, z, 2.0, .07, .3, tint(WOOD, .9)) for z in (-.75, .75)]; [m.box(x, 0, 0, .14, .74, 1.5, DARKW) for x in (-.65, .65)]; return m


@thing('td_torre', 2600, 0)
def torre(far):
    """the fire watch: four braced legs, a stair, a cabin with windows all round"""
    m = M(17); H, b, t = 13.5, 2.5, 1.55; at = lambda q, r, y: (q * (b + (t - b) * y / H), y, r * (b + (t - b) * y / H)); C = '#7d4a30'
    for q in (-1, 1):
        for r in (-1, 1): m.rod((q * (b + .1), -2, r * (b + .1)), at(q, r, H), .16, .13, 6 if not far else 4, C)
    for k in range(4):
        y0, y1 = H * k / 4, H * (k + 1) / 4
        for a, c in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): m.rod(at(*a, y0), at(*c, y1), .07, .07, 4, C); m.rod(at(*c, y0), at(*a, y1), .07, .07, 4, C) if not far else None; m.rod(at(*a, y1), at(*c, y1), .08, .08, 4, C)
        if not far: s = 1 if k % 2 else -1; m.rod((-1.1 * s, y0 + .1, .3), (1.1 * s, y1, .3), .05, .05, 4, STEEL); m.rod((-1.1 * s, y0 + .1, -.3), (1.1 * s, y1, -.3), .05, .05, 4, STEEL); [m.box(1.1 * s * (2 * (i + .5) / 9 - 1), y0 + (y1 - y0) * (i + .5) / 9, 0, .28, .04, .6, STEEL) for i in range(9)]
    m.box(0, H, 0, 5.0, .22, 5.0, DARKW); m.box(0, H + .2, 0, 3.5, 1.05, 3.5, '#3f6a48'); m.box(0, H + 1.25, 0, 3.4, 1.15, 3.4, GLASS, gloss=.6); [m.box(q * 1.7, H + 1.25, r * 1.7, .16, 1.15, .16, '#3f6a48') for q in (-1, 1) for r in (-1, 1)]; [m.box(q * 1.72 if a else 0, H + 1.25, 0 if a else q * 1.72, .1, 1.15, .1, '#3f6a48') for a in (0, 1) for q in (-1, 1)]
    top = H + 3.3; e = 2.35; [m.quad(*(p[::-1] if s < 0 else p), '#8a3f2c', both=True) for s, p in ((1, ((-e, H + 2.35, -e), (e, H + 2.35, -e), (0, top, 0), (0, top, 0))), (1, ((e, H + 2.35, -e), (e, H + 2.35, e), (0, top, 0), (0, top, 0))), (1, ((e, H + 2.35, e), (-e, H + 2.35, e), (0, top, 0), (0, top, 0))), (1, ((-e, H + 2.35, e), (-e, H + 2.35, -e), (0, top, 0), (0, top, 0))))]
    for q in (-1, 1): m.box(q * 2.42, H + 1.1, 0, .06, .06, 4.9, C); m.box(0, H + 1.1, q * 2.42, 4.9, .06, .06, C)
    for q in (-1, 0, 1): [m.box(x, H + .2, z, .06, .95, .06, C) for x, z in ((q * 2.42, -2.42), (q * 2.42, 2.42), (-2.42, q * 2.42), (2.42, q * 2.42))]
    m.rod((0, top - .1, 0), (0, top + 1.8, 0), .04, .02, 4, STEEL); return m


@thing('td_tronco', 420, .3)
def tronco(far):      # a burnt trunk that came down, its limbs broken short
    m = M(18); n = 8 if not far else 5; m.rod((-5.2, .34, 0), (4.6, .30, .5), .44, .22, n, '#231f1d'); m.lathe(-5.2, .34, 0, [(.44, 0), (.62, -.35), (.30, -.5), (.001, -.42)], n, '#2c2624', axis=(1, 0, 0)); m.lathe(4.6, .30, .5, [(.22, 0), (.001, .02)], n, '#8a5a3c', axis=(1, 0, 0))
    for x, dy, dz, l in ((-1.4, .8, .6, 1.3), (.6, .9, -.4, 1.0), (2.1, .3, .95, 1.4), (3.2, .8, .1, .8)): m.rod((x, .34, .1 + x * .05), (x + .3 * l, .34 + dy * l, .1 + x * .05 + dz * l), .10, .03, 5 if not far else 3, '#1d1a18')
    return m
@thing('td_tocon', 260, .4)
def tocon(far): m = M(19); n = 9 if not far else 6; m.lathe(0, 0, 0, [(.62, -.3), (.46, .12), (.38, .55), (.36, .78)], n, '#28231f'); m.lathe(0, .78, 0, [(.36, 0), (.22, .16), (.05, .02)], n, '#6e4630'); leaves(m, .42, .05, .2, .34, '#6f9a3c', far, n=5); leaves(m, -.35, .1, -.3, .26, '#7aa844', far, n=4); return m


@thing('td_colmenas', 320, .5)
def colmenas(far):      # painted hives that wait for the broom to flower
    m = M(20)
    for i, c in enumerate(('#e8e2d0', '#5f93b0', '#e2bc4c', '#7da06a', '#d98a5a', '#e8e2d0', '#5f93b0')): x = (i - 3) * 1.15; m.box(x, .22, 0, .62, .42, .56, c); m.box(x, .64, 0, .62, .30, .56, tint(c, .93)); m.box(x, .94, 0, .72, .07, .66, STEEL); m.box(x, .30, -.29, .34, .05, .06, '#2b2624'); [m.box(x + q, 0, 0, .08, .22, .5, DARKW) for q in (-.22, .22)] if not far else None
    return m


@thing('td_letrero', 220, .3)
def letrero(far): m = M(21); [m.rod((x, -.4, 0), (x, 2.2, 0), .08, .08, 6, DARKW) for x in (-.9, .9)]; m.box(0, 1.25, 0, 2.2, .85, .10, '#6b4329'); m.box(0, 2.10, 0, 2.4, .07, .22, DARKW); return m
for _i, _w in enumerate(('MIRADOR', 'EL PINO GORDO', 'COLMENAS', 'TORRE DE FUEGO', 'ROQUE CINCHADO', 'HORNO DE BREA', 'GALERÍA')):      # (what stands there, in its own letters)
    thing(f'td_letrero{_i}', 900, .3)(lambda far, w=_w: (lambda m: (setattr(m, 'l', 0), words(m, w, 0, 1.68, -.09, min(.40, 1.9 / (len(w) * .98)), '#f0e6cc') if not far else None, m)[-1])(letrero(far)))


@thing('td_horno', 1500, 0)
def horno(far):
    """a kiln where resinous pine was baked for pitch: a round drum of lava stone, its black mouth, casks and split wood beside it"""
    m = M(23); n = 14 if not far else 8; m.lathe(0, 0, 0, [(3.0, -.8), (2.85, .6), (2.55, 2.2), (2.35, 2.9), (1.75, 2.95), (1.55, 2.3), (.01, 2.2)], n, LAVA[0])
    for k in range(5 if not far else 2): m.lathe(0, .1 + .58 * k, 0, [(2.93 - .115 * k, 0), (2.99 - .115 * k, .14), (2.87 - .115 * k, .30)], n, LAVA[(k * 2 + 1) % 6])
    m.box(0, 0, -2.75, 1.7, 1.75, .55, LAVA[3]); m.box(0, .0, -3.05, 1.0, 1.25, .06, '#0e0b0a'); m.box(0, 1.75, -2.80, 2.1, .22, .7, LAVA[1])
    for x, z in ((2.9, -2.6), (3.6, -2.1), (3.3, -3.2)): m.lathe(x, -.05, z, [(.30, 0), (.38, .42), (.30, .86), (.001, .86)], 9 if not far else 6, '#6e4a30'); m.lathe(x, .16, z, [(.365, 0), (.385, .07)], 9 if not far else 6, '#2b2624')
    for j in range(3):
        for i in range(5 - j): m.rod((-4.6 + .42 * i + .21 * j, .18 + .36 * j, -3.4), (-4.6 + .42 * i + .21 * j, .18 + .36 * j, -1.5), .19, .19, 6 if not far else 4, tint('#8a5636', .85 + .3 * m.R.random()))
    return m


@thing('td_galeria', 1500, 0)
def galeria(far):
    """the mouth of a water gallery: a portal of dressed stone before the bank, its dark drift, a channel that fills a trough"""
    m = M(24); m.l = 0; [stones(m, (x0, -.0), (x1, -.0), -1.2, h, far, 7 + int(x0 * 3) % 5, 1.15, LAVA, JOINT) for x0, x1, h in ((4.6, 1.25, 2.6), (-1.25, -4.6, 2.6))]; m.box(0, 2.15, .25, 3.4, .55, .7, LAVA[3]); m.box(0, 2.6, .3, 9.6, .22, .9, LAVA[1]); m.box(0, -1.2, 1.1, 2.6, 3.4, .1, '#0c0b0b'); [m.box(q * 1.32, -1.2, .55, .16, 3.4, 1.1, '#1d1918') for q in (-1, 1)]
    m.box(0, -.35, -1.6, .9, .45, 3.2, LAVA[4]); m.box(0, .06, -1.6, .55, .06, 3.2, '#476a6c'); m.box(0, -.6, -3.7, 4.2, .95, 1.4, LAVA[2]); m.box(0, .30, -3.7, 3.7, .07, 1.0, '#3f6266'); words(m, '1912', 0, 2.42, -.14, .34, '#e8dcc0') if not far else None
    return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); Q = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': T['format'], 'note': 'Teide: tools/teide/kit.py', 'sheet': T['sheet'], 'assets': Q, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/teide/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(base64.b64decode(q['j' if 'j' in q else 'i'])) // 6 for q in L] for n, L in Q.items() if 'paso' not in n}, os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__': main()
