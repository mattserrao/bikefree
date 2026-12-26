#!/usr/bin/env python3
"""[ninhbinh treatment, 25 Dec 2026] What stands on the plain of Ninh Bình, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): Tam Cốc's narrow houses, farms with a veranda under warm tiles, the communal hall,
Hoa Lư's gates, walls and temple, pavilions on the lakes, stone bridges, sampans rowed with the feet, buffaloes, farmers, ducks, lotus and rice in the water, needle rock and the stone dragon for the ridge. Plain colours, no real firm's name.
python3 tools/ninhbinh/kit.py [-v]      → models/ninhbinh/street.json
A model's front is −z; y up; metres; a house's front wall stands on its own origin and runs back from there."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import face, tint
from mapileng.street_kit import slab, gable, beast, nguoi, hat, limb
from hanoi.kit import hiproof, arch, around
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
N = lambda far, a, b: b if far else a
TILE, TILE2, TILE3 = '#9c6046', '#8a5642', '#ab6e50'; STONE, STONE2, STONE3 = '#a29d90', '#8a867b', '#b8b2a2'; BRICK, BRICK2, BRICK3 = '#97705a', '#84604e', '#b07a5c'; WOOD, WOOD2, WOOD3 = '#6a4228', '#7d5234', '#4a2d1c'; DARK = '#2a2420'; LAMP = '#ffc070'; GRASS = '#5f7f34'; SKIN = '#c99a72'; STRAW = '#d8c07a'
LIME = ('#e8c675', '#efe2c2', '#d99a5a', '#a9c4b4', '#e6d3a0', '#c98a6a'); SHUT = ('#2f6a5a', '#3f6a8a', '#7a3a2a', '#4a5a3a', '#2f5a6a', '#6a4a2a')


def thing(name, reach=160, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def saddle(m, x0, x1, z0, z1, y, rise, far, over=.8, side=.5, col=TILE, seed=0):
    """a roof of warm tiles, its ridge along x, a little hollow in its slopes, rows of tiles down them, the ridge's ends lifted"""
    a, b = x0 - side, x1 + side; zm = (z0 + z1) / 2; R = np.random.default_rng(seed + 9); n = 2 if far else 4
    for s in (-1, 1):
        ze = (z0 - over) if s < 0 else (z1 + over); ye = y - .28 * over; pts = [(zm + (ze - zm) * t, y + rise + (ye - y - rise) * (t * .9 + .1 * t ** .5) - .16 * math.sin(math.pi * t) * rise * .45) for t in np.linspace(0, 1, n + 1)]
        for (zA, yA), (zB, yB) in zip(pts, pts[1:]): slab(m, [(a, yA, zA), (b, yA, zA), (b, yB, zB), (a, yB, zB)], .10, tint(col, R.uniform(.95, 1.05)))
        step = 1.5 if far else .55
        for x in np.arange(a + step / 2, b, step):
            c = tint(col, R.uniform(.76, 1.16)); w = .10 if not far else .24
            for (zA, yA), (zB, yB) in zip(pts, pts[1:]): m.quad((x - w, yA + .015, zA), (x + w, yA + .015, zA), (x + w, yB + .05, zB), (x - w, yB + .05, zB), c, both=True)
    m.box((a + b) / 2, y + rise - .05, zm, b - a, .22, .26, tint(col, .78)); [m.box(q, y + rise + .10, zm, .7, .2, .24, tint(col, .74)) for q in (a + .35, b - .35)]


def door(m, x0, x1, y, h, z, far, n=4, col=WOOD, lit=0):
    """a shopfront of folding wooden leaves, some of them open"""
    face(m, x0, x1, y, y + h, z - .02, DARK, lit)
    if far: return
    w = (x1 - x0) / n
    for i in range(n):
        if i in (n // 2, n // 2 - 1) and n > 2: continue
        x = x0 + w * (i + .5); m.box(x, y, z - .05, w * .94, h, .06, col); [m.box(x, y + h * q, z - .085, w * .7, h * .30, .03, tint(col, 1.25)) for q in (.10, .55)]


def win(m, x, y, z, w, h, col, far, lit=0):
    face(m, x - w / 2, x + w / 2, y, y + h, z - .03, DARK, lit); m.box(x, y - .10, z - .06, w + .24, .10, .14, STONE3)
    if not far: [m.box(x + s * (w * .5 + w * .24), y, z - .05, w * .46, h, .05, col) for s in (-1, 1)]; [m.box(x, y + h * k, z - .05, w, .04, .04, col) for k in (.33, .66)]


def silk(m, x, y, z, r, col, far, glow=.75): s = N(far, 8, 5); m.lathe(x, y, z, [(r * .3, -r * .95), (r * .85, -r * .55), (r, 0), (r * .85, r * .55), (r * .3, r * .95)], s, col, glow); m.lathe(x, y + r * .9, z, [(r * .34, 0), (r * .30, r * .16)], s, '#5a2a1a')


def smooth(m, rings, cols, close=True):
    """a skin over rings of points (each as many), its light running smoothly over it; cols: a colour a point"""
    G = np.array(rings, float); L_, n, _ = G.shape; du = np.roll(G, -1, 1) - np.roll(G, 1, 1); dv = np.gradient(G, axis=0); nr = np.cross(dv, du); nr /= np.linalg.norm(nr, axis=2, keepdims=True) + 1e-9
    mid = G.mean(1, keepdims=True); nr *= np.sign(((G - mid) * nr).sum(2).mean() + 1e-9); I = [];
    for j in range(L_ - 1):
        for q in range(n): a, b = j * n + q, j * n + (q + 1) % n; c, d = a + n, b + n; I += [a, c, b, b, c, d]
    e1 = G[0, 1] - G[0, 0]; e2 = G[1, 0] - G[0, 0]
    if np.dot(np.cross(e2, e1), G[0, 0] - mid[0, 0]) < 0: I = [I[i + o] for i in range(0, len(I), 3) for o in (0, 2, 1)]
    m.add(G.reshape(-1, 3), nr.reshape(-1, 3), np.array(cols).reshape(-1, 3), I)


def tube(m, P_, seg, col, squash=1.0, shade=.35, cap=True):
    """a limb or a body: P_ [(x, y, z, r)…] rounded all along, darker below"""
    Q = np.array(P_, float); c = Q[:, :3]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; rings, cols = [], []; base = rgb(col) if isinstance(col, str) else col
    for i, (o, d) in enumerate(zip(c, T)):
        s = np.cross(d, [0, 1, 0]) if abs(d[1]) < .96 else np.cross(d, [1, 0, 0]); s /= np.linalg.norm(s) + 1e-9; u = np.cross(s, d); r = Q[i, 3]; ring = [o + s * math.cos(a) * r * squash + u * math.sin(a) * r for a in np.arange(seg) / seg * 6.28318]; rings.append(ring); cols.append([base * (1 - shade * .5 + shade * .5 * ((p_ - o)[1] / (r + 1e-6))) for p_ in ring])
    if cap: rings = [[c[0]] * seg] + rings + [[c[-1]] * seg]; cols = [cols[0]] + cols + [cols[-1]]; rings[0] = [c[0] - T[0] * Q[0, 3] * .45 + (np.array(p_) - c[0]) * .05 for p_ in rings[1]]; rings[-1] = [c[-1] + T[-1] * Q[-1, 3] * .45 + (np.array(p_) - c[-1]) * .05 for p_ in rings[-2]]
    smooth(m, rings, cols)


def buffalo(m, x, z, yaw, far, col, head=0., k=1., wet=0.):
    """a water buffalo, 2.7 m nose to tail: a barrel of a body with high withers and hip bones, a low neck, the wide swept horns, dark hooves; head 0 up … 1 grazing"""
    cy, sy = math.cos(yaw), math.sin(yaw); W = lambda a, b, d: (x + (a * cy + d * sy) * k, b * k - wet, z + (-a * sy + d * cy) * k); n = N(far, 14, 6); dk = tint(col, .72)
    tube(m, [(*W(a, y, 0), r * k) for a, y, r in ((-1.12, 1.06, .24), (-1.0, 1.08, .36), (-.72, 1.06, .44), (-.30, 1.00, .50), (.12, 1.00, .50), (.48, 1.07, .47), (.76, 1.10, .38), (.94, 1.08, .26))], n, col, .82)
    hx, hy = 1.62 - .10 * head, 1.18 - .86 * head; nk = [(.72, 1.12, .34), (1.02, 1.12 - .22 * head, .26), (1.30, 1.16 - .52 * head, .21)]; tube(m, [(*W(a, y, 0), r * k) for a, y, r in nk], N(far, 11, 5), col, .8)
    tube(m, [(*W(a, y, 0), r * k) for a, y, r in ((hx - .36, hy + .10, .17), (hx - .18, hy + .10, .185), (hx + .06, hy - .02, .13), (hx + .24, hy - .12, .115), (hx + .30, hy - .16, .10))], N(far, 11, 5), col, .86); m.ball(*W(hx + .30, hy - .16, 0), .095 * k, '#2e2a28', N(far, 8, 4))
    for q in (-1, 1):
        H_ = [(hx - .20, hy + .24, .10, .062), (hx - .26, hy + .30, .32, .060), (hx - .42, hy + .30, .56, .050), (hx - .66, hy + .32, .66, .034), (hx - .88, hy + .38, .60, .010)]; tube(m, [(*W(a, y, q * d), r * k) for a, y, d, r in H_], N(far, 7, 4), '#5c564c', 1., .2); tube(m, [(*W(hx - .22, hy + .12, q * .16), .035 * k), (*W(hx - .30, hy + .08, q * .30), .055 * k), (*W(hx - .34, hy + .03, q * .42), .015 * k)], N(far, 6, 4), dk, .45)
        (not far) and m.ball(*W(hx - .06, hy + .10, q * .135), .026 * k, '#161412', 6)
        for a, top, r in ((-.86, 1.0, .20), (.62, 1.0, .17)):
            f = .06 * q * (1 if a > 0 else -1); tube(m, [(*W(a, top, q * .26), r * k), (*W(a + (.05 if a < 0 else -.02), .66, q * .27), r * .66 * k), (*W(a + (-.06 if a < 0 else .02) + f * .5, .42, q * .27), .085 * k), (*W(a + f, .14, q * .27), .066 * k), (*W(a + f + .02, .07, q * .27), .085 * k)], N(far, 9, 4), col, 1., .25); m.lathe(*W(a + f + .03, 0, q * .27), [(.105 * k, 0), (.085 * k, .10 * k)], N(far, 8, 4), '#26221f')
    tube(m, [(*W(-1.18, 1.16, 0), .04 * k), (*W(-1.30, .92, .02), .028 * k), (*W(-1.30, .58, .04), .02 * k)], 5, dk, 1., .1); m.ball(*W(-1.30, .50, .04), .06 * k, '#2a2622', N(far, 7, 4), sy=1.8)


# ---------------------------------------------------------------------------------------------------------------- houses
def side_wall(m, s, x, D, hi, col, sh, far, k):
    """the wall that shows where the row ends: a painted foot, a band at the floors, two shuttered windows, rain stains under the eaves, a creeper"""
    X = s * (x + .02); q = lambda z0, z1, y0, y1, c, out=0: m.quad(*[(X + s * out, y, z) for y, z in (((y0, z0), (y0, z1), (y1, z1), (y1, z0)) if s < 0 else ((y0, z1), (y0, z0), (y1, z0), (y1, z1)))], c, both=True)
    q(.02, D, .22, 1.05, tint(col, .70)); q(.02, D, 3.02, 3.20, tint(col, 1.12), .02)
    for z in (3.0, 6.8): q(z - .5, z + .5, 1.45, 2.65, DARK, .02); [q(z + e * .72 - .24, z + e * .72 + .24, 1.4, 2.7, sh, .05) for e in (-1, 1)]; hi > 5 and (q(z - .5, z + .5, 4.0, 5.3, DARK, .02), [q(z + e * .72 - .24, z + e * .72 + .24, 3.95, 5.35, sh, .05) for e in (-1, 1)])
    if far: return
    R = np.random.default_rng(k * 7 + s + 60); [q(z, z + R.uniform(.12, .4), hi - R.uniform(.5, 1.9), hi, tint(col, R.uniform(.80, .93)), .01) for z in np.arange(.4, D - .5, .75)]
    for _ in range(170): z = 8.6 + R.normal(0, .55); y = R.uniform(.3, hi - .4) ; z += .35 * math.sin(y * 1.7); r = R.uniform(.12, .24); q(z - r, z + r, y - r * .7, y + r * .7, tint('#4f7a34', R.uniform(.7, 1.25)), R.uniform(.05, .20))


def pho(k):
    w = (5.0, 5.6, 4.8, 6.0, 5.2, 5.4)[k]; hi = (6.4, 3.7, 6.7, 6.3, 3.9, 6.5)[k]; col = LIME[k]; sh = SHUT[k]; D = 10.
    def f(far):
        m = M(500 + k); R = np.random.default_rng(k + 40); m.box(0, -1.2, D / 2, w, 1.42, D, STONE2); m.box(0, .22, D / 2, w, hi - .22, D, col); m.box(0, .22, D / 2 - .02, w + .03, .55, D + .03, tint(col, .72))
        if not far:      # worn plaster: a few paler and darker patches
            for _ in range(7): x, y = R.uniform(-w / 2 + .3, w / 2 - .3), R.uniform(.9, hi - .7); q = R.uniform(.25, .7); face(m, x - q, x + q * .7, y, y + q * .6, -.012, tint(col, R.uniform(.88, 1.07)))
        door(m, -w / 2 + .45, w / 2 - .45, .22, 2.45, 0, far, 4 + k % 2, (WOOD2, WOOD, tint(sh, .9))[k % 3], .30); two_ = hi > 5
        y0 = 2.95; slab(m, [(-w / 2, y0 + .42, .05), (w / 2, y0 + .42, .05), (w / 2, y0 - .02, -1.35), (-w / 2, y0 - .02, -1.35)], .09, (TILE, TILE2, TILE3)[k % 3])
        if not far: [m.quad((x - .08, y0 + .45, .04), (x + .08, y0 + .45, .04), (x + .08, y0 + .03, -1.36), (x - .08, y0 + .03, -1.36), tint(TILE, R.uniform(.75, 1.15)), both=True) for x in np.arange(-w / 2 + .2, w / 2, .5)]; [m.rod((x, .1, -1.25), (x, y0, -1.25), .06, .05, 6, WOOD3) for x in (-w / 2 + .2, w / 2 - .2)]
        if two_:
            n = 2 if w < 5.5 else 3; [win(m, -w / 2 + w * (i + .5) / n, 4.0, 0, .85, 1.45, sh, far, .22 if (i + k) % 2 else 0) for i in range(n)]
            if k in (0, 3): m.box(0, 3.62, -.45, w - .3, .10, .9, STONE3); m.box(0, 4.52, -.86, w - .3, .07, .07, sh); (not far) and [m.box(x, 3.7, -.86, .05, .85, .05, sh) for x in np.arange(-w / 2 + .3, w / 2 - .1, .28)]
        m.box(0, hi, .06, w + .16, .18, .34, tint(col, 1.08)); [side_wall(m, s, w / 2, D, hi, col, sh, far, k) for s in (-1, 1)]; saddle(m, -w / 2, w / 2, .3, D, hi + .1, 1.55, far, .1, .05, (TILE, TILE3, TILE2)[k % 3], k); [gable(m, s * w / 2, .3, D, hi + .1, 1.5, tint(col, .92), s) for s in (-1, 1)]
        if k in (1, 4): m.box(0, hi + .1, .1, w * .9, .55, .22, tint(col, 1.05)); m.lathe(0, hi + .65, .1, [(w * .28, 0), (w * .2, .28), (.02, .42)], N(far, 10, 6), tint(col, 1.05))
        # what a shop puts out
        if k % 2 == 0: silk(m, -w / 2 + .75, 2.45, -1.12, .24, '#d8442c', far); silk(m, w / 2 - .75, 2.45, -1.12, .24, '#e89a34', far)
        if not far:
            for i in range(3): m.lathe(w * (-.28 + .16 * i), .22, -.55, [(.17, 0), (.23, .16), (.20, .34), (.12, .42)], 8, ('#8a5a3a', '#a87a4a', '#6a7a5a')[(i + k) % 3])
            m.lathe(w / 2 - .5, .1, -.6, [(.22, 0), (.28, .36)], 8, '#b4694a'); [m.quad((w / 2 - .5 + math.cos(a) * .1, .5, -.6 + math.sin(a) * .1), (w / 2 - .5 + math.cos(a) * .6 - math.sin(a) * .2, 1.25, -.6 + math.sin(a) * .6 + math.cos(a) * .2), (w / 2 - .5 + math.cos(a) * .95, 1.05, -.6 + math.sin(a) * .95), (w / 2 - .5 + math.cos(a) * .6 + math.sin(a) * .2, 1.15, -.6 + math.sin(a) * .6 - math.cos(a) * .2), '#4f7f34', both=True) for a in np.arange(0, 6.28, .9)]
        return m
    return f
for k in range(6): thing(f'pho{k}', 420, 0)(pho(k))


def nha(k):
    """a farm of the plain: three or five bays behind a veranda of round posts, a deep tiled roof, a brick yard with jars and a mat of grain"""
    w = (11.0, 9.4, 12.6, 10.2)[k]; col = ('#ecd9a8', '#e2b46a', '#efe6d0', '#cfa07a')[k]; D = 7.
    def f(far):
        m = M(520 + k); R = np.random.default_rng(k + 60); m.box(0, -1.3, D / 2 - .9, w + .9, 1.62, D + 2.4, BRICK2); m.box(0, .32, D / 2 + .5, w, 2.9, D - 1., col); m.box(0, .32, D / 2 + .5, w + .04, .5, D - .96, tint(col, .74)); n = 5 if w > 10.5 else 3; bw = w / n
        for i in range(n):
            x = -w / 2 + bw * (i + .5)
            if i in (0, n - 1) and n == 5: win(m, x, 1.35, 1., 1.0, 1.15, SHUT[(k + i) % 6], far, .15)
            else: door(m, x - bw * .42, x + bw * .42, .34, 2.25, 1., far, 4, WOOD2 if k % 2 else WOOD, .22 if i == n // 2 else 0)
        [m.rod((x, .32, -.55), (x, 2.95, -.55), .12, .10, N(far, 7, 5), WOOD) for x in np.linspace(-w / 2 + .25, w / 2 - .25, n + 1)]; m.box(0, 2.85, -.55, w, .2, .16, WOOD3)
        saddle(m, -w / 2, w / 2, -.5, D, 3.2, 2.7, far, .75, .55, (TILE, TILE2, TILE3, TILE)[k], k); [gable(m, s * w / 2, -.4, D, 3.2, 2.6, tint(col, .92), s) for s in (-1, 1)]; [m.box(s * w / 2, .32, 0, .16, 2.9, 2., tint(col, .9)) for s in (-1, 1)]
        if k in (0, 2): silk(m, 0, 2.5, -.75, .26, '#d8442c', far)
        for i in range(4 if not far else 2): m.lathe(w / 2 + .1 - i * .05, .3 - .28 * (i > 1), 1. + i * .9, [(.28, 0), (.46, .30), (.42, .62), (.26, .78)], N(far, 9, 5), ('#7a5a44', '#8a6a4e', '#6a4c3a')[i % 3])
        m.box(-w * .12, -.02, -4.2, w * .8, .08, 5.0, BRICK3); m.box(-w * .2, .06, -4.3, w * .42, .05, 3.0, '#d9b04a')      # (the yard, rice drying on it)
        if not far: [m.box(-w * .12, .061 - .0005, -1.8 - i * 1.0, w * .8, .004, .05, tint(BRICK, .8)) for i in range(5)]; m.rod((-w * .02, .1, -3.0), (-w * .02 + .6, 1.5, -3.0), .02, .02, 4, WOOD2); beast(m, w * .36, -2.6, 1.1, .5, .34, '#a86a34', far)
        return m
    return f
for k in range(4): thing(f'nha{k}', 620, 0)(nha(k))


@thing('dinh', 900, 0)
def dinh(far):      # the communal hall: 21 m wide on a stone terrace, a great hipped roof whose corners turn up, red posts
    m = M(530); w, D = 21., 13.; m.box(0, -1.3, D / 2, w + 3, 2.1, D + 3, STONE2); [m.box(0, -1.3, -1.9 - .35 * i, 7, 1.85 - .28 * i, .4, STONE) for i in range(4)]; m.box(0, .8, D / 2 + .8, w - 3, 3.6, D - 4, '#7d4a34'); door(m, -5.5, 5.5, .8, 3.0, 2.78, far, 8, WOOD, .35)
    [m.rod((x, .8, z), (x, 4.6, z), .24, .21, N(far, 9, 5), '#9a3a28') for x in np.linspace(-w / 2 + .6, w / 2 - .6, 6) for z in (.5, D - .5)]; m.box(0, 4.35, .5, w - .8, .4, .3, WOOD3); m.box(0, 4.35, D - .5, w - .8, .4, .3, WOOD3); hiproof(m, 0, 4.7, D / 2, w, D, 4.9, TILE2, 1.7, 1.25, 1.1); m.box(0, 9.5, D / 2, 11, .35, .4, tint(TILE, .7)); [m.lathe(s * 5.6, 9.7, D / 2, [(.3, 0), (.42, .5), (.1, 1.2), (.01, 1.7)], N(far, 7, 4), TILE3) for s in (-1, 1)]; [silk(m, x, 3.9, .2, .34, '#d8442c', far) for x in (-6, -2, 2, 6)]; return m


@thing('ben', 700, 0)
def ben(far):      # the boat station: an open hall of posts under two roofs, benches, a counter, a rack of straw hats
    m = M(531); w, D = 13., 8.; m.box(0, -1.4, D / 2, w + 1, 1.75, D + 1, STONE); [m.rod((x, .35, z), (x, 3.5, z), .17, .15, N(far, 8, 5), WOOD) for x in np.linspace(-w / 2 + .5, w / 2 - .5, 5) for z in (.6, D - .6)]; hiproof(m, 0, 3.45, D / 2, w, D, 1.7, TILE, 1.3, .8, 1.4); m.box(0, 4.8, D / 2, w * .55, .9, D * .5, WOOD2); hiproof(m, 0, 5.6, D / 2, w * .58, D * .52, 1.9, TILE2, .9, .7, 1.)
    m.box(0, .35, D * .62, w * .5, 1.05, .7, WOOD2); [m.box(x, .35, 1.6, 2.4, .45, .5, WOOD2) for x in (-4, 0, 4)]; [silk(m, x, 3.0, .5, .32, c, far) for x, c in ((-4.4, '#e89a34'), (-1.5, '#d8442c'), (1.5, '#d8442c'), (4.4, '#e89a34'))]
    if not far: [hat(m, -3.2 + .5 * i, 1.6 + .02 * (i % 3), D * .62, far) for i in range(12)]; [nguoi(m, x, z, y, far, c, None, y=.35) for x, z, y, c in ((-2, 3.3, .3, '#2f6fa8'), (1.5, 2.8, -.5, '#c8402e'), (4.4, 3.5, .1, '#2f8a6a'))]
    return m


# ---------------------------------------------------------------------------------------------------------------- gates, walls, temples
def crenels(m, x0, x1, y, z, d, far, col): [m.box(x, y, z, .95, .8, d, col) for x in np.arange(x0 + .6, x1 - .3, 1.75)]
def courses(m, x0, x1, y0, y1, z, far, seed, col=BRICK):
    if far: return
    R = np.random.default_rng(seed); [face(m, x, x + R.uniform(.35, .9), y, y + .13, z, tint(col, R.uniform(.78, 1.2))) for y in np.arange(y0 + .1, y1 - .2, .42) for x in np.arange(x0 + .1 + R.uniform(0, .8), x1 - .9, R.uniform(1.3, 2.2))]


def bigarch(m, W_, H, w, h, z, col, far, y=0.):
    """a wall W_ wide and H high at depth z facing −z, with a round-headed opening w by h in its middle"""
    r = w / 2; s = h - r; n = N(far, 14, 8); face(m, -W_ / 2, -r, y, y + H, z, col); face(m, r, W_ / 2, y, y + H, z, col)
    T = np.linspace(math.pi, 0, n + 1)
    for a, b in zip(T, T[1:]): p, q = (r * math.cos(a), s + r * math.sin(a)), (r * math.cos(b), s + r * math.sin(b)); m.quad((p[0], y + H, z), (q[0], y + H, z), (q[0], y + q[1], z), (p[0], y + p[1], z), col)


def flip(m, fn):      # the same seen from behind
    t = M(1); fn(t); k = len(m.V); m.V += [np.array(v) * [-1, 1, -1] for v in t.V]; m.N += [np.array(v) * [-1, 1, -1] for v in t.N]; m.C += t.C; m.K += t.K; m.I += [k + j for j in t.I]


@thing('cong_hl', 1500, 0)
def cong_hl(far):      # Hoa Lư's gate over the road: a mass of old brick 24 m wide, one vault 10 m wide, a watch house of two roofs on top
    m = M(540); W_, H, D, w, h = 24., 9.6, 7.5, 10.4, 7.4; side = lambda t: (bigarch(t, W_, H, w, h, -D / 2, BRICK, far), courses(t, -W_ / 2, -w / 2, .3, H, -D / 2 - .012, far, 3), courses(t, w / 2, W_ / 2, .3, H, -D / 2 - .012, far, 4), courses(t, -w / 2, w / 2, h + .1, H, -D / 2 - .012, far, 5))
    side(m); flip(m, side); n = N(far, 14, 8); r = w / 2; T = np.linspace(math.pi, 0, n + 1); s = h - r
    [m.quad((r * math.cos(a), s + r * math.sin(a), -D / 2), (r * math.cos(b), s + r * math.sin(b), -D / 2), (r * math.cos(b), s + r * math.sin(b), D / 2), (r * math.cos(a), s + r * math.sin(a), D / 2), tint(BRICK, .62), both=True) for a, b in zip(T, T[1:])]; [m.quad((q * r, 0, -D / 2), (q * r, s, -D / 2), (q * r, s, D / 2), (q * r, 0, D / 2), tint(BRICK, .66), both=True) for q in (-1, 1)]
    for q in (-1, 1):
        m.quad((q * W_ / 2, 0, -D / 2), (q * W_ / 2, H, -D / 2), (q * W_ / 2, H, D / 2), (q * W_ / 2, 0, D / 2), tint(BRICK, .9), both=True)
        for z in (-D / 2, D / 2): sg = -1 if z < 0 else 1; [m.box(q * (w / 2 + (W_ - w) / 4), 0, z + sg * .12, (W_ - w) / 2 + .1, 1.25, .34, STONE)]; m.box(q * (r + .28), 0, z + sg * .16, .56, s, .4, STONE3)
    for z in (-D / 2, D / 2):      # a ring of pale stone round the vault
        sg = -1 if z < 0 else 1; [m.quad(*(lambda A, B: (A if sg < 0 else A[::-1]))([(r * math.cos(a), s + r * math.sin(a), z + sg * .16), ((r + .6) * math.cos(a), s + (r + .6) * math.sin(a), z + sg * .16), ((r + .6) * math.cos(b), s + (r + .6) * math.sin(b), z + sg * .16), (r * math.cos(b), s + r * math.sin(b), z + sg * .16)], 0), tint(STONE3, .92 + .12 * (i % 2)), both=True) for i, (a, b) in enumerate(zip(T, T[1:]))]
    m.quad((-W_ / 2, H, -D / 2), (-W_ / 2, H, D / 2), (W_ / 2, H, D / 2), (W_ / 2, H, -D / 2), STONE2, both=True); m.box(0, H - .5, 0, W_ + .5, .35, D + .5, STONE3); [crenels(m, -W_ / 2, W_ / 2, H, z, .5, far, BRICK2) for z in (-D / 2 + .25, D / 2 - .25)]
    m.box(0, H, 0, 13, 3.2, 4.4, '#7d4a34'); [m.rod((x, H, z), (x, H + 3.3, z), .2, .18, N(far, 8, 5), WOOD3) for x in np.linspace(-7.2, 7.2, 6) for z in (-2.9, 2.9)]; [face(m, x - .7, x + .7, H + .5, H + 2.6, -2.23, DARK, .4) for x in (-4.2, -1.4, 1.4, 4.2)]; hiproof(m, 0, H + 3.2, 0, 15.5, 6.6, 1.9, TILE, 1.4, 1.0, 1.5); m.box(0, H + 4.6, 0, 8, 1.6, 2.6, '#7d4a34'); hiproof(m, 0, H + 6.0, 0, 9.6, 4.0, 2.3, TILE2, 1.2, 1.0, 1.1)
    [silk(m, x, H - 1.6, -D / 2 - .7, .5, '#d8442c', far) for x in (-7.4, 7.4)]; [silk(m, x, H - 1.6, D / 2 + .7, .5, '#d8442c', far) for x in (-7.4, 7.4)]; return m


@thing('tuong', 900, 0)
def tuong(far):      # 8 m of the citadel's wall: brick on a stone foot, a walk behind its teeth, grass in its joints
    m = M(541); m.box(0, -1.5, 0, 8.05, 2.4, 2.6, STONE); m.box(0, .9, 0, 8.02, 3.5, 2.0, BRICK); courses(m, -4, 4, .9, 4.3, -1.012, far, 8); m.box(0, 4.4, 0, 8.04, .22, 2.3, STONE3); crenels(m, -4, 4, 4.6, -.8, .5, far, BRICK2)
    if not far: R = np.random.default_rng(7); [m.quad((x, y, -1.02), (x + .12, y + .5, -1.3), (x + .3, y + .42, -1.26), (x + .34, y, -1.02), '#6a8a3a', both=True) for x, y in ((R.uniform(-3.8, 3.5), R.uniform(1, 4.3)) for _ in range(12))]
    return m


@thing('den', 1200, 0)
def den(far):      # the kings' temple: a stone terrace with a railing, a hall under two sweeping roofs, bronze-coloured posts, doors open on lamplight
    m = M(542); w, D = 24., 15.; m.box(0, -1.4, D / 2, w + 5, 2.9, D + 5, STONE2); m.box(0, 1.2, D / 2, w + 5.4, .3, D + 5.4, STONE3); [m.box(0, -1.4, -2.7 - .42 * i, 8.5, 2.75 - .26 * i, .46, STONE3 if i % 2 else STONE) for i in range(7)]
    for q in (-1, 1): m.box(q * 4.7, -1.4, -4.1, .7, 2.6, 3.6, STONE); [m.box(q * x, 1.5, -2.3, .28, .95, .28, STONE3) for x in np.arange(5.4, w / 2 + 2.6, 1.9)]; m.box(q * (w / 2 + 8) / 2 * .93, 2.25, -2.3, w / 2 - 2.6, .16, .22, STONE3)
    m.box(0, 1.5, D / 2 + .8, w - 4, 4.2, D - 4.5, '#7d4a34'); door(m, -8, 8, 1.5, 3.5, 3.02, far, 10, '#7a4a24', .55); [m.rod((x, 1.5, z), (x, 5.9, z), .3, .27, N(far, 10, 6), '#96543a') for x in np.linspace(-w / 2 + .8, w / 2 - .8, 7) for z in (.7, D - .7)]; [m.lathe(x, 1.5, .7, [(.55, 0), (.5, .3), (.34, .42)], N(far, 10, 6), STONE3) for x in np.linspace(-w / 2 + .8, w / 2 - .8, 7)]
    m.box(0, 5.6, .7, w - 1, .5, .35, WOOD3); hiproof(m, 0, 6.0, D / 2, w, D, 3.4, TILE2, 1.9, 1.5, 1.5); m.box(0, 8.6, D / 2, 14, 1.8, 6.5, '#7d4a34'); [face(m, x - .8, x + .8, 9.1, 10.2, D / 2 - 3.27, LAMP, .5) for x in (-4.5, -1.5, 1.5, 4.5)]; hiproof(m, 0, 10.3, D / 2, 14.5, 7.6, 3.7, TILE, 1.7, 1.4, 1.2); m.box(0, 13.9, D / 2, 8.4, .4, .45, tint(TILE, .7)); [m.lathe(s * 4.3, 14.1, D / 2, [(.34, 0), (.5, .6), (.12, 1.5), (.01, 2.1)], N(far, 7, 4), TILE3) for s in (-1, 1)]; [silk(m, x, 5.0, .1, .44, '#d8442c', far) for x in (-9, -5.4, 5.4, 9)]; return m


@thing('lu', 260, .6)
def lu(far):      # a bronze urn for incense under a small roof, taller than a man
    m = M(543); m.box(0, 0, 0, 2.4, .5, 2.4, STONE); [m.rod((x, .5, z), (x * .8, 1.1, z * .8), .12, .16, 6, '#6a5a34') for x in (-.55, .55) for z in (-.55, .55)]; m.lathe(0, 1.0, 0, [(.6, 0), (1.0, .35), (1.05, .8), (.92, .98)], N(far, 14, 7), '#7a6a3c'); [m.rod((q * .8, 1.9, z), (q * .8, 3.3, z), .07, .07, 5, '#6a5a34') for q in (-1, 1) for z in (-.5, .5)]; hiproof(m, 0, 3.3, 0, 2.0, 1.5, .8, '#6a5a34', .4, .35, .8); m.lathe(0, 1.95, 0, [(.85, 0), (.8, .04)], 10, '#c9c0ac'); return m


def guardian(k):      # the court's stone animals: an elephant, a horse; each on its block
    def f(far):
        m = M(544 + k); c = '#a7a294'; m.box(0, 0, 0, 1.6, .55, 3.0, STONE2)
        if k == 0:
            n = N(far, 10, 6); m.ball(0, 1.75, .15, .78, c, n, sy=.95); m.ball(0, 1.8, .7, .72, c, n, sy=.92); m.ball(0, 2.0, -.85, .52, c, n); [m.rod((x, .5, z), (x, 1.5, z), .24, .27, N(far, 8, 5), tint(c, .92)) for x in (-.42, .42) for z in (-.35, .85)]; pts = [(0, 1.95, -1.25), (0, 1.4, -1.5), (0, .95, -1.45), (0, .75, -1.62)]; [m.rod(a, b, .2 - .05 * i, .16 - .05 * i, N(far, 7, 4), c) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
            for q in (-1, 1): m.quad((q * .45, 2.35, -.7), (q * 1.0, 2.25, -.45), (q * .95, 1.6, -.5), (q * .5, 1.7, -.75), tint(c, .88), both=True); m.rod((q * .25, 1.7, -1.2), (q * .32, 1.45, -1.65), .07, .02, 5, '#d8d2c0')
        else: beast(m, 0, .1, math.pi / 2, 2.6, 1.55, c, far); [setattr(m, 'V', [np.array(v) + ([0, .55, 0] if i >= 20 else [0, 0, 0]) for i, v in enumerate(m.V)])]; m.box(0, 2.0, .15, .75, .1, .8, tint(c, .8))
        return m
    return f
thing('voi', 260, .4)(guardian(0)); thing('ngua', 260, .4)(guardian(1))


@thing('cong', 800, 0)
def cong(far):      # a village gate over the road: two piers of old brick, a small tiled roof on a round arch
    m = M(547); w, h, W_, H, D = 9.6, 6.6, 13.4, 7.9, 1.7; side = lambda t: (bigarch(t, W_, H, w, h, -D / 2, '#c9b48a', far), courses(t, -W_ / 2, -w / 2, .4, H, -D / 2 - .012, far, 13, '#b89a70'), courses(t, w / 2, W_ / 2, .4, H, -D / 2 - .012, far, 14, '#b89a70')); side(m); flip(m, side); n = N(far, 14, 8); r = w / 2; s = h - r; T = np.linspace(math.pi, 0, n + 1)
    [m.quad((r * math.cos(a), s + r * math.sin(a), -D / 2), (r * math.cos(b), s + r * math.sin(b), -D / 2), (r * math.cos(b), s + r * math.sin(b), D / 2), (r * math.cos(a), s + r * math.sin(a), D / 2), '#8f7a5a', both=True) for a, b in zip(T, T[1:])]
    for q in (-1, 1): m.quad((q * r, 0, -D / 2), (q * r, s, -D / 2), (q * r, s, D / 2), (q * r, 0, D / 2), '#8f7a5a', both=True); m.quad((q * W_ / 2, 0, -D / 2), (q * W_ / 2, H, -D / 2), (q * W_ / 2, H, D / 2), (q * W_ / 2, 0, D / 2), '#b39c74', both=True); m.box(q * (W_ + w) / 4, 0, 0, (W_ - w) / 2 + .2, 1.0, D + .3, STONE); m.lathe(q * (W_ / 2 - .5), H + .1, 0, [(.5, 0), (.6, .35), (.3, .8), (.38, 1.15), (.02, 1.7)], N(far, 9, 5), '#d6c49a'); silk(m, q * 5.8, 5.2, -D / 2 - .5, .36, '#d8442c', far); silk(m, q * 5.8, 5.2, D / 2 + .5, .36, '#d8442c', far)
    m.box(0, H - .1, 0, W_ + .5, .3, D + .5, '#d6c49a'); m.box(0, H + .2, 0, 7.4, 1.5, 1.3, '#c9a46a'); [arch(m, x, H + .35, -.67, 1.1, 1.15, DARK, .35, 6) for x in (-2, 0, 2)]; hiproof(m, 0, H + 1.6, 0, 8.4, 2.6, 1.5, TILE, .8, .75, 1.1); return m


def lakehall(m, x, z, s, y, far, tiers=2, col='#7d4a34', turn=0):
    """a square pavilion of s metres on red posts, `tiers` roofs one over the other"""
    h = 3.4; m.box(x, y - 1.6, z, s + 1.6, 1.9, s + 1.6, STONE); [m.rod((x + a * s * .46, y + .3, z + b * s * .46), (x + a * s * .46, y + h, z + b * s * .46), .17, .15, N(far, 8, 5), '#96543a') for a in (-1, -.33, .33, 1) for b in (-1, 1)]; [m.rod((x + a * s * .46, y + .3, z), (x + a * s * .46, y + h, z), .17, .15, N(far, 8, 5), '#96543a') for a in (-1, 1)]; m.box(x, y + .3, z, s * .5, h - .4, s * .5, col); [m.box(x, y + 1.05, z + q * s * .46, s * .92, .09, .09, '#96543a') for q in (-1, 1)]
    hiproof(m, x, y + h, z, s, s, 1.5, TILE, 1.2, .95, 1.6); yy = y + h + 1.1
    for i in range(1, tiers): k = s * (1 - .30 * i); m.box(x, yy, z, k * .72, 1.35, k * .72, col); [face(m, x - k * .22, x + k * .22, yy + .3, yy + 1.05, z - k * .365, LAMP, .5)]; hiproof(m, x, yy + 1.2, z, k * .9, k * .9, 1.5 + .5 * (i == tiers - 1), (TILE2, TILE)[i % 2], .95, .85, 1.2 if i < tiers - 1 else .5); yy += 2.35
    m.lathe(x, yy + .5, z, [(.3, 0), (.38, .4), (.14, .9), (.2, 1.2), (.01, 2.0)], N(far, 8, 5), '#d0a03c'); [silk(m, x + a * s * .62, y + h - .5, z + b * s * .62, .30, '#e8602c', far) for a in (-1, 1) for b in (-1, 1)]
def crown(m, x, y, z, r, col, far, n=5, seed=1):
    R = np.random.default_rng(seed); [m.ball(x + R.uniform(-.55, .55) * r, y + R.uniform(-.2, .35) * r, z + R.uniform(-.55, .55) * r, r * R.uniform(.5, .72), tint(col, R.uniform(.82, 1.18)), N(far, 9, 5), sy=.8) for _ in range(n)]
def tree(m, x, z, h, r, far, seed=1, y=0., col='#41662c'): m.rod((x, y - .5, z), (x + .3, y + h * .7, z + .2), r * .10, r * .06, N(far, 7, 4), '#5a4632'); (not far) and [m.rod((x + .2, y + h * .5, z), (x + r * .6 * math.cos(a), y + h * .85, z + r * .6 * math.sin(a)), r * .05, r * .03, 5, '#5a4632') for a in (0.4, 2.3, 4.4)]; crown(m, x, y + h, z, r, col, far, 8, seed)
def islet(m, rx, rz, h, far, seed=3, x=0, z=0):
    """an island with a rim of rough stone and grass on it"""
    R = np.random.default_rng(seed); n = N(far, 26, 14); A = [i / n * 6.28318 for i in range(n)]; k = [R.uniform(.9, 1.08) for _ in A]; P_ = lambda i, q, y: (x + math.cos(A[i % n]) * rx * k[i % n] * q, y, z + math.sin(A[i % n]) * rz * k[i % n] * q)
    for i in range(n): c = tint(STONE2, R.uniform(.8, 1.15)); m.quad(P_(i, 1.04, -1.6), P_(i, 1.0, h * .7), P_(i + 1, 1.0, h * .7), P_(i + 1, 1.04, -1.6), c, both=True); m.quad(P_(i, 1.0, h * .7), P_(i, .93, h), P_(i + 1, .93, h), P_(i + 1, 1.0, h * .7), tint(c, 1.1), both=True); g = tint(GRASS, R.uniform(.92, 1.08)); m.add([P_(i, .93, h), P_(i + 1, .93, h), (x, h + .25, z)], [(0, 1, 0)] * 3, rgb(g), [0, 2, 1])


@thing('den_ho', 4200, 0)
def den_ho(far):      # the lake temple: an island 46 m long, a hall of three roofs, a slim tower, a gate at the water, old trees; the origin is the water's level
    m = M(550); islet(m, 25, 18, 1.5, far, 5); lakehall(m, 0, 1, 11, 3.0, far, 3); m.box(0, .5, -10, 4.4, 1.0, 9, STONE3); [m.box(0, .3 - .25 * i, -14.7 - .5 * i, 4.4, .5, .5, STONE) for i in range(4)]; [m.box(q * 2.6, 1.4, -9.5, .3, .9, 8, STONE3) for q in (-1, 1)]; [m.rod((q * 2.9, 1.3, -14), (q * 2.9, 5.2, -14), .24, .2, 7, '#96543a') for q in (-1, 1)]; hiproof(m, 0, 5.0, -14, 7, 2.2, 1.1, TILE, .7, .7, 1.2)
    y = 1.6
    for i in range(5): s = 4.6 - .55 * i; m.box(16, y, 3, s * .72, 2.0, s * .72, '#d8b87a'); [arch(m, 16, y + .3, 3 - s * .365, s * .3, 1.3, DARK, .4, 6)]; hiproof(m, 16, y + 1.9, 3, s * .78, s * .78, .8, TILE2, .62, .45, 1.6); y += 2.3
    m.lathe(16, y + .1, 3, [(.4, 0), (.5, .5), (.16, 1.2), (.01, 2.6)], N(far, 8, 5), '#d0a03c'); tree(m, -15, 3, 8.5, 5.5, far, 2, 1.4); tree(m, -10, 9, 7, 4.4, far, 3, 1.4); tree(m, 9.5, 10, 7.5, 4.6, far, 4, 1.4); tree(m, 21, -5, 5.5, 3.2, far, 5, 1.4, '#5a7a34'); return m


@thing('thuydinh', 2200, 0)
def thuydinh(far): m = M(551); islet(m, 8.5, 8.5, 1.0, far, 8); lakehall(m, 0, 0, 7, 2.0, far, 2); tree(m, 6.5, 3.5, 4.6, 2.6, far, 9, 1.0); return m      # a pavilion alone in the water


@thing('cau_go', 900, 0)
def cau_go(far):      # a curved wooden footbridge, 18 m along x, for a pavilion's shore
    m = M(552); n = N(far, 14, 7); X = np.linspace(-9, 9, n + 1); Y = lambda x: .9 + 1.5 * math.cos(x / 9 * math.pi / 2)
    for a, b in zip(X, X[1:]): m.quad((a, Y(a), -1.1), (a, Y(a), 1.1), (b, Y(b), 1.1), (b, Y(b), -1.1), WOOD2, both=True); [m.rod((a, Y(a) + .95, q), (b, Y(b) + .95, q), .06, .06, 5, '#96543a') for q in (-1.1, 1.1)]; [m.rod((a, Y(a) - .1, q), (a, Y(a) + .98, q), .06, .05, 5, '#96543a') for q in (-1.1, 1.1)]
    [m.rod((x, -2.2, q), (x, Y(x), q), .11, .10, 6, WOOD3) for x in (-5.5, 0, 5.5) for q in (-.9, .9)]; return m


def rampside(L_, crown_, base, arch_w, col, far, rail=.95):
    """the two sides of a hump bridge that lies along z: the road's own curve on top, an arch over the water; y 0 is the water"""
    def f(far):
        m = M(553); n = N(far, 24, 12); Z = np.linspace(-L_ / 2, L_ / 2, n + 1); top = lambda z: base + (crown_ - base) * (.5 + .5 * math.cos(z / (L_ / 2) * math.pi)); R = np.random.default_rng(4)
        def low(z): return -1.6 if abs(z) > arch_w else -.1 + (crown_ - .75) * math.sqrt(max(0, 1 - (z / arch_w) ** 2))
        for q in (-1, 1):
            x0, x1 = q * 4.75, q * 5.25
            for a, b in zip(Z, Z[1:]):
                ya, yb = top(a) + rail, top(b) + rail; m.quad((x1, low(a), a), (x1, ya, a), (x1, yb, b), (x1, low(b), b), tint(col, .74), both=True); m.quad((x0, top(a) - .5, a), (x0, ya, a), (x0, yb, b), (x0, top(b) - .5, b), tint(col, .74), both=True)
                x2, x3 = x0 - q * .10, x1 + q * .12; m.quad((x2, ya + .14, a), (x3, ya + .14, a), (x3, yb + .14, b), (x2, yb + .14, b), STONE3, both=True); [m.quad((x, ya - .04, a), (x, ya + .14, a), (x, yb + .14, b), (x, yb - .04, b), tint(STONE3, .92), both=True) for x in (x2, x3)]; m.quad((q * 3.9, top(a) + .05, a), (x0, top(a) + .09, a), (x0, top(b) + .09, b), (q * 3.9, top(b) + .05, b), tint('#8f897b', R.uniform(.92, 1.08)), both=True)
            h = .36 if not far else .72      # dressed blocks in courses, the joints left dark between them; a ring of long stones round the arch
            for x, lo, sd in ((x1 + q * .025, low, 1), (x0 - q * .025, lambda z: top(z) + .06, 0)):
                z = -L_ / 2
                for j, y in enumerate(np.arange(-1.5, crown_ + rail, h)):
                    z = -L_ / 2 + .06 + (j % 2) * .45
                    while z < L_ / 2 - .3:
                        w = min(R.uniform(.72, 1.25) * (1 if not far else 2.2), L_ / 2 - .06 - z); y0, y1 = max(y + .02, max(lo(z), lo(z + w)) + (.34 if sd and max(abs(z), abs(z + w)) < arch_w + .5 else .02)), min(y + h - .02, min(top(z), top(z + w)) + rail - .05)
                        if y1 - y0 > .08: m.quad((x, y0, z), (x, y1, z), (x, y1, z + w - .035), (x, y0, z + w - .035), tint(col, R.uniform(.88, 1.10)), both=True)
                        z += w
            for a in np.linspace(-.97, .97, N(far, 25, 13)):
                th = a * math.pi / 2; c1, s1 = math.sin(th), math.cos(th); e = .5 * math.pi / (24 if not far else 12) * .9; pt = lambda r, th_: (x1 + q * .05, -.1 + (crown_ - .75) * math.cos(th_) * r, arch_w * math.sin(th_) * (1 + (r - 1) * .5)); m.quad(pt(1.0, th - e), pt(1.17, th - e), pt(1.17, th + e), pt(1.0, th + e), tint(STONE3, R.uniform(.9, 1.06)), both=True)
            for z in (-L_ / 2 + .35, -arch_w - 1.6, arch_w + 1.6, L_ / 2 - .35): yt = top(z) + rail; m.box(q * 5.0, -1.6, z, .78, yt + 1.6 + .30, .78, tint(STONE3, .96)); m.box(q * 5.0, yt + .30, z, .96, .13, .96, STONE3); m.lathe(q * 5.0, yt + .43, z, [(.30, 0), (.16, .06), (.24, .16), (.30, .34), (.20, .52), (.05, .66), (.001, .70)], N(far, 12, 6), STONE3)
        A = [z for z in Z if abs(z) <= arch_w * 1.02]; [m.quad((-5.2, low(a), a), (5.2, low(a), a), (5.2, low(b), b), (-5.2, low(b), b), tint(col, .5), both=True) for a, b in zip(A, A[1:])]; return m
    return f
thing('cau_da', 900, 0)(rampside(44, 3.55, 1.72, 8.4, '#a8a294', False)); thing('cau_ben', 900, 0)(rampside(44, 2.98, 1.95, 7.6, '#b39a7a', False))


@thing('cau_dai', 1500, 0)
def cau_dai(far):      # 8 m of the long bridge over Tràng An's lake: a low deck on round piles, a railing of turned stone; y 0 is the road
    m = M(556); [m.box(q * 4.72, -.62, 0, .9, .72, 8.03, STONE3) for q in (-1, 1)]; m.box(0, -.9, 0, 10.0, .55, 1.3, STONE); [m.lathe(x, -4.2, 0, [(.42, 0), (.42, 3.4)], N(far, 10, 6), STONE2) for x in (-3.6, 0, 3.6)]; m.quad((-4.6, -.45, -4.01), (4.6, -.45, -4.01), (4.6, -.45, 4.01), (-4.6, -.45, 4.01), tint(STONE, .5), both=True)
    for q in (-1, 1):
        m.box(q * 4.85, .92, 0, .26, .15, 8.02, STONE3); [(m.box(q * 4.85, .08, z, .36, 1.15, .36, STONE), m.lathe(q * 4.85, 1.23, z, [(.2, 0), (.26, .14), (.05, .34)], N(far, 8, 4), STONE3)) for z in (-3.82,)]
        [m.lathe(q * 4.85, .1, z, [(.09, 0), (.13, .25), (.07, .55), (.10, .82)], N(far, 6, 3), '#c4beae') for z in np.arange(-3.3, 3.9, .55 if not far else 1.1)]
    return m


@thing('denkhom', 260, .5)
def denkhom(far):      # a lamp on a stone post, for the bridge and the quay
    m = M(557); m.box(0, 0, 0, .5, .4, .5, STONE); m.rod((0, .4, 0), (0, 2.7, 0), .10, .08, 7, WOOD3); m.box(0, 2.65, 0, .5, .08, .5, WOOD3); silk(m, 0, 2.25, -.42, .27, '#f0a040', far); m.rod((0, 2.7, 0), (0, 2.6, -.45), .03, .03, 4, WOOD3); hiproof(m, 0, 2.7, 0, .5, .5, .28, TILE2, .16, .1, .5); return m


@thing('daylong', 320, 0)
def daylong(far):      # lanterns on a line over the street, 13 m from side to side; its origin is the road
    m = M(558); C = ('#d8442c', '#e89a34', '#d8442c', '#f0c050', '#c83a5a', '#e89a34', '#d8442c'); X = np.linspace(-5.4, 5.4, 7); Y = lambda x: 5.9 + 1.0 * (x / 6.6) ** 2; Q = np.linspace(-6.6, 6.6, 13); [m.rod((a, Y(a) + .35, 0), (b, Y(b) + .35, 0), .018, .018, 3, '#3a2a20') for a, b in zip(Q, Q[1:])]; [silk(m, x, Y(x), 0, .32, c, far) for x, c in zip(X, C)]; return m


def ke(k):      # 6 m of quay: a wall of worn blocks to the water, coping, bollards; k 1: steps down to the boats
    def f(far):
        m = M(560 + k); R = np.random.default_rng(k)
        for i in range(6 if not far else 2): w = 6 / (6 if not far else 2); x = -3 + w * (i + .5); (k == 0 or abs(x) > 1.9) and m.box(x, -2.9, .5, w * .985, 2.95, 1.0, tint(STONE2, R.uniform(.86, 1.12)))
        if k == 0: m.box(0, .02, .42, 6.02, .20, 1.15, STONE3)
        else: [m.box(q * 2.5, .02, .42, 1.05, .20, 1.15, STONE3) for q in (-1, 1)]; [m.box(0, -2.9, .9 - .42 * i, 3.9, 2.9 - .24 * i, .44, STONE3 if i % 2 else STONE) for i in range(9)]
        [m.lathe(x, .2, .35, [(.16, 0), (.13, .45), (.2, .55), (.14, .66)], N(far, 8, 5), '#6a665c') for x in ((-2.2,) if k == 0 else (-2.5, 2.5))]; return m
    return f
thing('ke0', 420, 0)(ke(0)); thing('ke1', 420, 0)(ke(1))


def lat(k):      # 4 m of paving in warm brick, laid flat: 4 along x, 4.6 deep from the road's side; its origin the middle
    def f(far):
        m = M(564 + k); R = np.random.default_rng(k + 5); m.box(0, -.7, 0, 4.03, .70, 4.62, BRICK3 if k < 2 else STONE)
        if not far: [m.quad((x, .004, z), (x, .004, z + .55), (x + .97, .004, z + .55), (x + .97, .004, z), tint(BRICK3 if k < 2 else STONE3, R.uniform(.84, 1.10)), both=True) for z in np.arange(-2.28, 2.0, .575) for x in np.arange(-2., 1.9, 1.0)]
        m.box(0, -.7, -2.28, 4.03, .74, .16, STONE3); return m
    return f
for k in range(3): thing(f'lat{k}', 260, 0)(lat(k))


# ---------------------------------------------------------------------------------------------------------------- boats
def sampan(m, far, L_=5.6, col='#5e4128', x=0., z=0.):
    n = N(far, 10, 5); Z = np.linspace(-L_ / 2, L_ / 2, n + 1); w = lambda q: .74 * math.sqrt(max(.03, 1 - (q / (L_ * .53)) ** 2)); h = lambda q: .34 + .42 * (abs(q) / (L_ / 2)) ** 3
    for a, b in zip(Z, Z[1:]):
        for q in (-1, 1): m.quad((x + q * w(a), h(a), z + a), (x + q * w(b), h(b), z + b), (x + q * w(b) * .6, -.14, z + b), (x + q * w(a) * .6, -.14, z + a), col, both=True); m.quad((x + q * w(a), h(a) + .01, z + a), (x + q * w(b), h(b) + .01, z + b), (x + q * w(b) * .86, h(b) + .01, z + b), (x + q * w(a) * .86, h(a) + .01, z + a), '#a87e4e', both=True)
        m.quad((x - w(a) * .84, .10, z + a), (x - w(b) * .84, .10, z + b), (x + w(b) * .84, .10, z + b), (x + w(a) * .84, .10, z + a), '#8a6238', both=True)
    [m.box(x, .24, z + q, 1.15, .05, .3, '#9a7044') for q in (-1.2, .1, 1.3)]


def foot_rower(m, z, far, coat):
    """he leans back on a slant of cane and pushes the oars with the soles of his feet"""
    n = N(far, 8, 5); m.rod((0, .42, z), (0, 1.02, z + .42), .17, .20, n, coat); m.ball(0, 1.28, z + .52, .12, SKIN, n); hat(m, 0, 1.36, z + .52, far, .31); m.quad((-.3, .28, z + .1), (.3, .28, z + .1), (.3, 1.05, z + .75), (-.3, 1.05, z + .75), '#b08a50', both=True)
    for q in (-1, 1): m.rod((q * .10, .42, z), (q * .24, .74, z - .5), .08, .06, n, '#2c2a30'); m.rod((q * .24, .74, z - .5), (q * .42, .62, z - .95), .055, .045, n, SKIN); m.rod((q * .30, .74, z - .95), (q * 2.15, -.05, z - 1.25 + .5 * q), .028, .028, 5, '#c0a070'); m.box(q * 2.2, -.12, z - 1.26 + .5 * q, .5, .05, .2, '#c0a070', .15 * q); m.rod((q * .22, .98, z + .38), (q * .34, .60, z + .1), .05, .045, n, coat)


def do(k):
    def f(far):
        m = M(570 + k); sampan(m, far, 5.8)
        if k == 0: m.rod((.3, .2, 2.2), (-.2, .5, -2.4), .025, .025, 4, '#c0a070'); return m
        foot_rower(m, 1.5, far, ('#2f6a7a', '#7a3a34', '#3a4a6a', '#5a6a3a')[k % 4])
        if k in (1, 2): [nguoi(m, 0, z, 0, far, c, None, y=-.12, head=h, sit=True) for z, c, h in (((-.3, '#d8742c', 'hat'), (-1.35, '#efe6d0', '#c8402e')) if k == 1 else ((-.3, '#3f8a9a', 'hat'), (-1.35, '#d8a03a', 'hat')))]
        if k == 3: [m.ball(x, .42 + .12 * (i % 2), z, .17, ('#d86a94', '#e58aa8', '#4a7a34')[i % 3], N(far, 6, 4), sy=1.2) for i, (x, z) in enumerate((a, b) for a in (-.35, 0, .35) for b in (-1.9, -1.5, -1.1, -.7, -.3))]; [m.rod((x, .25, z), (x * 1.2, .95, z + .1), .015, .015, 3, '#4a7a34') for x in (-.3, .1, .3) for z in (-1.6, -.8)]
        if k == 4: [m.lathe(x, .12, z, [(.3, 0), (.38, .42), (.30, .5)], N(far, 9, 5), '#b08a50') for x, z in ((-.1, -1.9), (.15, -1.1), (-.1, -.3))]; [m.ball(x, .66, z, .22, c, N(far, 7, 4), sy=.7) for x, z, c in ((-.1, -1.9, '#6a9a3c'), (.15, -1.1, '#d8742c'), (-.1, -.3, '#e2c23c'))]
        return m
    return f
for k in range(5): thing(f'do{k}', 420, 0)(do(k))


# ---------------------------------------------------------------------------------------------------------------- people and animals
COATS = [('#2f6fa8', None, 'hat'), ('#c8402e', None, 'hat'), ('#2f8a6a', None, 'hat'), ('#e2b23c', None, '#c8508a'), ('#8a4a8a', None, 'hat'), ('#efe6d0', None, 'hat'), ('#d8742c', None, '#2f6fa8'), ('#4a5a6a', None, 'hat')]
for k, (a, b, h) in enumerate(COATS): thing(f'nguoi{k}', 230, .7)(lambda far, a=a, b=b, h=h, k=k: (lambda m: (nguoi(m, 0, 0, 0, far, a, b, head=h, arm=.95 if k in (1, 3, 6) else 0, load='#6a9a3c' if k == 4 else None), m)[1])(M(580 + k)))


def bent(m, x, z, yaw, far, coat, y=0., bunch=None):      # someone who plants or cuts, bowed from the hips, up to the shins in the field
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + a * c + d * s, y + b, z - a * s + d * c); n = N(far, 8, 5)
    [m.rod(w(q * .12, 0, .08 * q), w(q * .09, .78, .06), .055, .10, n, '#2c2a30') for q in (-1, 1)]; m.rod(w(0, .80, .08), w(0, .98, -.52), .19, .18, n, coat); m.ball(*w(0, .98, -.70), .115, SKIN, n); m.lathe(*w(0, .99, -.74), [(.31, 0), (.16, .10), (.001, .20)], N(far, 12, 6), '#e6d3a2', axis=(np.array(w(0, 1.4, -1.0)) - w(0, .99, -.74)))
    [m.rod(w(q * .18, .94, -.46), w(q * .14, .38, -.62), .055, .045, n, coat if q < 0 else tint(coat, .95)) for q in (-1, 1)]; m.lathe(*w(.12, .16, -.64), [(.02, 0), (.09, .30)], 5, bunch or '#7aa83a')


@thing('cay', 360, 0)
def cay(far):      # five who plant rice in a row, their bundles behind them
    m = M(590); [bent(m, -3.4 + 1.7 * i, .35 * (i % 2), .12 * (i - 2), far, COATS[(i * 3) % 8][0]) for i in range(5)]; [m.lathe(x, -.05, z, [(.12, 0), (.22, .34)], 6, '#7aa83a') for x, z in ((-2.6, 1.8), (-.4, 2.2), (1.6, 1.7), (3.0, 2.4))]; return m


@thing('gat', 360, 0)
def gat(far):      # harvesters: three who cut, one who carries two sheaves on a pole, sheaves in a row
    m = M(591); [bent(m, -2.6 + 1.9 * i, .3 * (i % 2), .15, far, COATS[(i * 2 + 1) % 8][0], 0, '#d8b04a') for i in range(3)]; nguoi(m, 3.4, 1.4, 1.2, far, '#2f6fa8', None); m.rod((2.6, 1.46, .4), (4.2, 1.46, 2.4), .03, .03, 5, WOOD2); [m.lathe(x, .55, z, [(.30, 0), (.14, .42), (.42, .85)], N(far, 9, 5), STRAW) for x, z in ((2.55, .35), (4.25, 2.45))]; [m.lathe(-3.4 + .95 * i, 0, 2.3 + .2 * (i % 2), [(.26, 0), (.13, .42), (.36, .80)], N(far, 8, 5), tint(STRAW, .92 + .05 * (i % 3))) for i in range(7)]; return m


@thing('ganh', 260, .7)
def ganh(far): m = M(592); nguoi(m, 0, 0, 0, far, '#8a4a8a', None); m.rod((-.1, 1.48, -1.0), (-.1, 1.48, 1.0), .03, .03, 5, WOOD2); [(m.lathe(-.1, .32, z, [(.24, 0), (.36, .26)], N(far, 10, 6), '#b08a50'), m.ball(-.1, .60, z, .30, c, N(far, 8, 5), sy=.5), [m.rod((-.1, 1.48, z), (-.1 + q * .3, .55, z), .012, .012, 3, WOOD3) for q in (-1, 1)]) for z, c in ((-.95, '#6a9a3c'), (.95, '#d8742c'))]; return m      # a woman with two baskets on her shoulder pole


@thing('xedap', 260, .6)
def xedap(far):      # someone wheeling a bicycle hung with straw hats and grass
    m = M(593); nguoi(m, -.55, .1, 0, far, '#3f8a9a', None); [m.ring(0, .36, z, .33, .025, N(far, 14, 8), '#2a2a2c', (1, 0, 0), 4) for z in (-.55, .52)]; [m.rod(a, b, .02, .02, 4, '#6a2a24') for a, b in (((0, .36, .52), (0, .85, .15)), ((0, .85, .15), (0, .88, -.42)), ((0, .36, -.55), (0, 1.02, -.42)), ((0, .4, 0), (0, .85, .15)), ((0, .4, 0), (0, .88, -.42)))]; m.rod((-.25, 1.02, -.42), (.25, 1.02, -.42), .018, .018, 4, '#3a3a3c'); [m.ball(q * .3, .75, .5, .32, '#7a9a3c', N(far, 8, 5), sy=.9) for q in (-1, 1)]; return m


BUF = ('#4c4844', '#5a544e', '#4a4642')
for k, (c, h) in enumerate((('#e6e0d2', 0), ('#4a4038', .1), ('#9a7a58', .9), ('#d8cdb8', .8))): thing(f'de{k}', 330, .6)(lambda far, c=c, h=h, k=k: (lambda m: (beast(m, 0, 0, .3 * k, 1.3, .84, c, far, True, h), m)[1])(M(700 + k)))      # the goats of the limestone
@thing('trau_be', 480, .7)
def trau_be(far):      # a boy asleep on a buffalo, stretched out on his belly along its back, his cheek on his arms, his hat pushed over his neck, bare feet hanging
    m = M(594); buffalo(m, 0, 0, 0, far, BUF[0], .12); n = N(far, 11, 5); shirt = '#2f78b4'; sh = '#b8862f'
    tube(m, [(-.42, 1.60, 0, .13), (-.20, 1.62, 0, .16), (.08, 1.63, 0, .165), (.30, 1.63, 0, .15), (.38, 1.62, 0, .08)], n, shirt, 1.15); tube(m, [(-.36, 1.60, 0, .145), (-.52, 1.60, 0, .14)], n, sh, 1.2)
    for q in (-1, 1):
        tube(m, [(-.48, 1.60, q * .08, .085), (-.74, 1.55, q * .26, .075), (-.88, 1.40, q * .42, .062)], n, sh); tube(m, [(-.86, 1.42, q * .41, .052), (-.90, 1.18, q * .50, .045), (-.86, .98, q * .52, .034)], n, SKIN); tube(m, [(-.86, .97, q * .52, .036), (-.72, .93, q * .53, .032), (-.66, .93, q * .53, .02)], N(far, 7, 4), SKIN)
        tube(m, [(.28, 1.64, q * .15, .058), (.42, 1.62, q * .30, .05), (.60, 1.60, q * .14, .042), (.66, 1.60, 0, .036)], N(far, 8, 4), SKIN)
    m.ball(.54, 1.73, .02, .125, SKIN, N(far, 10, 5), sy=1.05); m.ball(.51, 1.77, -.01, .128, '#241c18', N(far, 10, 5), sy=.95); m.lathe(.26, 1.80, 0, [(.33, -.02), (.30, .02), (.16, .12), (.001, .20)], N(far, 16, 7), '#e6d3a2', axis=np.array([-.45, 1., .12])); m.rod((.9, 1.15, .22), (.44, 1.60, .16), .012, .012, 4, '#c8a868'); return m


def egret(m, x, y, z, yaw, far, k=1.):
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); n = N(far, 7, 4); W_ = '#f6f4ec'; [m.rod(w(q * .05, 0, 0), w(q * .04, .42, 0), .014 * k, .014 * k, 3, '#3a3a34') for q in (-1, 1)]; m.rod(w(0, .44, .24), w(0, .58, -.12), .05 * k, .13 * k, n, W_); m.ball(*w(0, .57, -.10), .13 * k, W_, n); P_ = [(0, .62, -.18), (0, .80, -.30), (0, .96, -.20), (0, 1.08, -.26)]; [m.rod(w(*a), w(*b), .05 * k, .04 * k, n, W_) for a, b in zip(P_, P_[1:])]; m.ball(*w(0, 1.10, -.28), .06 * k, W_, n); m.rod(w(0, 1.10, -.32), w(0, 1.07, -.52), .02 * k, .004, 4, '#d8a030')
@thing('trau_co', 480, .7)
def trau_co(far): m = M(595); buffalo(m, 0, 0, .1, far, BUF[1], 1.); egret(m, -.35, 1.50, 0, 1.2, far, 1.15); egret(m, 1.4, 0, 1.6, 2.6, far, 1.1); return m      # a buffalo that grazes, a white egret on its back
thing('trau1', 420, .7)(lambda far: (lambda m: (buffalo(m, 0, 0, .2, far, BUF[2], .95), m)[1])(M(596)))
thing('trau2', 420, .7)(lambda far: (lambda m: (buffalo(m, 0, 0, -.1, far, BUF[0], 0.), m)[1])(M(597)))
@thing('trau_tam', 420, 0)
def trau_tam(far): m = M(598); buffalo(m, 0, 0, 0, far, BUF[0], 0.); buffalo(m, 2.6, 1.9, 2.2, far, BUF[1], .1); m.V = [np.array(v) - [0, .98, 0] for v in m.V]; return m      # two that bathe: backs, horns and noses over the water (y 0)
@thing('cayruong', 480, .5)
def cayruong(far):      # ploughing the wet field: a buffalo in its yoke, a wooden plough, the farmer behind it
    m = M(599); buffalo(m, 1.9, 0, 0, far, BUF[2], .25); m.rod((2.5, 1.45, -.5), (2.5, 1.45, .5), .06, .06, 5, WOOD2); [m.rod((2.5, 1.4, q * .45), (-.6, .45, q * .15), .025, .025, 4, WOOD2) for q in (-1, 1)]; m.rod((-.5, .1, 0), (-1.5, 1.15, 0), .05, .05, 5, WOOD); m.rod((-.6, .3, 0), (-.1, -.05, 0), .08, .05, 5, WOOD3); nguoi(m, -2.0, 0, -math.pi / 2, far, '#7a4a34', None, y=-.1); m.V = [np.array(v) - [0, .18, 0] for v in m.V]; return m


def duck(m, x, z, yaw, far, col, y=0., k=1.): c, s = math.cos(yaw) * k, math.sin(yaw) * k; w = lambda a, b, d: (x + a * c + d * s, y + b * k, z - a * s + d * c); n = N(far, 7, 4); m.rod(w(0, .10, .20), w(0, .14, -.12), .06 * k, .12 * k, n, col); m.ball(*w(0, .13, -.02), .13 * k, col, n, sy=.8); m.rod(w(0, .18, -.12), w(0, .34, -.20), .05 * k, .045 * k, n, tint(col, .8)); m.ball(*w(0, .36, -.21), .06 * k, tint(col, .72), n); m.box(*w(0, .33, -.31), .06 * k, .03 * k, .12 * k, '#e0a030', yaw)
def flock(k, n, r):
    def f(far): m = M(600 + k); R = np.random.default_rng(k); [duck(m, R.uniform(-r, r), R.uniform(-r, r) * .55, R.normal(0, .35), far, k=1.6, col= ('#e9e2cf', '#8a6a4a', '#b99a6e', '#efe9da')[i % 4]) for i in range(n)]; return m
    return f
thing('vit0', 260, 0)(flock(0, 22, 4.2)); thing('vit1', 260, 0)(flock(1, 13, 2.6))
@thing('chan_vit', 300, .6)
def chan_vit(far): m = M(603); nguoi(m, 0, 0, 0, far, '#4a5a6a', None, arm=.5); m.rod((.42, .2, -.3), (.9, 3.4, -.9), .03, .02, 5, '#c0a070'); m.quad((.9, 3.4, -.9), (1.5, 3.2, -.95), (1.45, 2.8, -.9), (.88, 3.05, -.86), '#d8442c', both=True); return m      # the duck farmer with his long cane
thing('co', 300, .4)(lambda far: (lambda m: (egret(m, 0, 0, 0, 0, far, 1.25), m)[1])(M(604)))
thing('co3', 340, .3)(lambda far: (lambda m: ([egret(m, x, 0, z, y, far, k) for x, z, y, k in ((0, 0, 0, 1.2), (1.3, .7, 2.2, 1.1), (-1.1, 1.2, -.9, 1.25), (.5, 2.0, 3.6, 1.05))], m)[1])(M(605)))
@thing('ga', 200, .5)
def ga(far): m = M(606); [duck(m, x, z, y, far, c) for x, z, y, c in ((0, 0, 0, '#a85a2c'), (.7, .5, 1.9, '#c98a3c'), (-.6, .6, 4., '#7a4a2c'), (.2, 1.1, 2.9, '#e2cfa0'))]; return m


# ---------------------------------------------------------------------------------------------------------------- what grows in the water, and the farmers' things
def shoots(k):
    """young rice in water, 12 by 7 m: rows of thin tufts; y 0 is the water"""
    def f(far):
        m = M(610 + k); R = np.random.default_rng(k); s = .42 if not far else .78
        for x in np.arange(-6, 6, s):
            for z in np.arange(-3.5, 3.5, s * 1.05):
                if R.random() < .06: continue
                a = R.uniform(0, 3.14); h = R.uniform(.26, .42); w = .07 if not far else .16; c = tint('#86b43c', R.uniform(.78, 1.12)); x_, z_ = x + R.uniform(-.06, .06), z + R.uniform(-.06, .06); u, v = math.cos(a) * w, math.sin(a) * w; t = R.uniform(-.08, .08)
                V = [(x_ - u * .3, -.06, z_ - v * .3), (x_ + u * .3, -.06, z_ + v * .3), (x_ + u + t, h, z_ + v), (x_ - u + t, h * .86, z_ - v)]; C = np.array([rgb(tint(c, .55))] * 2 + [rgb(c)] * 2); m.add(V, [(0, .9, .43)] * 4, C, [0, 1, 2, 0, 2, 3]); m.add(V, [(0, .9, -.43)] * 4, C, [0, 2, 1, 0, 3, 2])
        return m
    return f
for k in range(3): thing(f'ma{k}', 330, 0)(shoots(k))


@thing('bo', 900, 0)
def bo(far):      # 12 m of a low bank between two fields under water, grass on it; along x, y 0 the water
    m = M(613); R = np.random.default_rng(3); n = N(far, 12, 4); X = np.linspace(-6.05, 6.05, n + 1); g = lambda x: .05 * math.sin(x * 2.1)
    for a, b in zip(X, X[1:]): c = tint('#6d8a3a', R.uniform(.88, 1.1)); m.quad((a, .30, -.32 + g(a)), (a, .30, .32 + g(a)), (b, .30, .32 + g(b)), (b, .30, -.32 + g(b)), c, both=True); [m.quad((a, .30, q * .32 + g(a)), (a, -.4, q * .75 + g(a)), (b, -.4, q * .75 + g(b)), (b, .30, q * .32 + g(b)), tint(c, .62), both=True) for q in (-1, 1)]
    if not far:
        for _ in range(110): x, z, h, a = R.uniform(-6, 6), R.uniform(-.42, .42), R.uniform(.16, .42), R.uniform(0, 3.14); u, v = math.cos(a) * .05, math.sin(a) * .05; m.quad((x - u, .24, z - v), (x + u, .24, z + v), (x + u * .3 + .05, .3 + h, z), (x - u * .3 + .05, .3 + h * .9, z), tint('#7f9e42', R.uniform(.8, 1.15)), both=True)
    return m


def lotus(k):
    """lotus, 9 by 7 m: broad leaves lying on the water and held above it, pink flowers and buds between them; y 0 the water"""
    def f(far):
        m = M(620 + k); R = np.random.default_rng(k + 70); n = (46, 34, 26)[k] if not far else (24, 18, 14)[k]; seg = N(far, 9, 6)
        for i in range(n):
            x, z = R.uniform(-4.5, 4.5), R.uniform(-3.5, 3.5); up = R.random() < .62; r = R.uniform(.36, .62) * (1.25 if far else 1); y = R.uniform(.35, 1.0) if up else .03; tx, tz = (R.uniform(-.22, .22), R.uniform(-.22, .22)) if up else (0, 0); c = tint('#5d8f4a', R.uniform(.80, 1.16)) if up else tint('#4a7a3e', R.uniform(.85, 1.1)); A = [q / seg * 6.28318 for q in range(seg)]; rim = [(x + math.cos(a) * r, y + (.14 * r if up else 0) + tx * math.cos(a) * r + tz * math.sin(a) * r + (.05 * math.sin(a * 3 + i) if up else 0), z + math.sin(a) * r) for a in A]
            C = np.array([rgb(tint(c, .72))] + [rgb(c)] * seg); m.add([(x, y - (.05 if up else 0), z)] + rim, [(0, 1, 0)] * (seg + 1), C, [j for q in range(seg) for j in (0, 1 + (q + 1) % seg, 1 + q)]);
            if up: m.add([(x, y - .05, z)] + rim, [(0, -1, 0)] * (seg + 1), C * .6, [j for q in range(seg) for j in (0, 1 + q, 1 + (q + 1) % seg)]); (not far) and m.rod((x, -.2, z), (x, y - .05, z), .014, .012, 3, '#6a8a44')
        for i in range((17, 11, 7)[k] if not far else (10, 7, 5)[k]):
            x, z, y = R.uniform(-4.3, 4.3), R.uniform(-3.3, 3.3), R.uniform(.75, 1.35); c = ('#e87aa4', '#f09aba', '#e0608e', '#f6c2d2')[i % 4]; big = R.uniform(.9, 1.25) * (1.3 if far else 1.1); (not far) and m.rod((x, -.2, z), (x, y, z), .014, .012, 3, '#6a8a44')
            if i % 3 == 2: m.lathe(x, y, z, [(.03, 0), (.10 * big, .12), (.07 * big, .24), (.004, .34 * big)], 6, c); continue
            for ring, (np_, lean, L_) in enumerate(((7, .95, .30), (5, .50, .27)) if not far else ((5, .8, .32),)):
                for q in range(np_): a = q / np_ * 6.283 + ring * .5 + i; u = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-u[2], 0, u[0]]) * .085 * big; o = np.array([x, y, z]); mid = o + u * L_ * .55 * lean * big + [0, L_ * .30 * big, 0]; tip = o + u * L_ * lean * big + [0, L_ * (.95 - .45 * lean) * big, 0]; m.quad(o, mid - v, tip, mid + v, tint(c, 1.0 - .08 * ring), .04, both=True)
            m.ball(x, y + .10, z, .055 * big, '#e6c04a', 6)
        return m
    return f
for k in range(3): thing(f'sen{k}', 420, 0)(lotus(k))
@thing('sung', 260, 0)
def sung(far):      # water lilies flat on still water
    m = M(624); R = np.random.default_rng(9)
    for i in range(24 if not far else 12): x, z, r = R.normal(0, 1.9), R.normal(0, 1.3), R.uniform(.16, .34); a0 = R.uniform(0, 6.28); s = 8; A = [a0 + .25 + q / s * 5.8 for q in range(s + 1)]; m.add([(x, .03, z)] + [(x + math.cos(a) * r, .03, z + math.sin(a) * r) for a in A], [(0, 1, 0)] * (s + 2), rgb(tint(('#4f7f3a', '#6a8f3e', '#7a6a3e')[i % 3], R.uniform(.85, 1.1))), [j for q in range(s) for j in (0, q + 2, q + 1)])
    [m.lathe(x, .03, z, [(.03, 0), (.13, .10), (.02, .13)], 7, c) for x, z, c in ((.4, .2, '#f4eef0'), (-1.2, .6, '#e8a0bc'), (1.4, -.7, '#f4eef0'))]; return m


@thing('vo', 700, 0)
def vo(far):      # a lift net: four long canes bowed out from a pole, the wet net under them, its frame over the water; y 0 the water, the bank behind (+z)
    m = M(626); hub = np.array([0, 5.4, -4.5]); m.rod((0, .2, 2.4), (0, 6.6, -5.4), .10, .06, 6, '#a88a54'); [m.rod((q * 1.4, -1.5, .6), (0, 2.6, .2), .08, .07, 6, '#8a6a40') for q in (-1, 1)]; m.box(0, .5, 2.4, 1.8, .1, 1.6, '#8a6a40'); C = [(-3.6, 2.5, -8.1), (3.6, 2.5, -8.1), (3.6, 2.5, -.9), (-3.6, 2.5, -.9)]
    for c in C: a = hub; mid = (hub + c) / 2 + [0, .75, 0]; m.rod(a, mid, .05, .04, 5, '#b89a60'); m.rod(mid, c, .04, .025, 5, '#b89a60')
    n = N(far, 8, 4); g = lambda u, v: np.array([-3.6 + 7.2 * u, 2.5 - 1.5 * math.sin(math.pi * u) * math.sin(math.pi * v), -8.1 + 7.2 * v]); w = .022 if not far else .04
    for i in range(n + 1):
        for j in range(n): a, b = g(i / n, j / n), g(i / n, (j + 1) / n); m.quad(a - [w, 0, 0], a + [w, 0, 0], b + [w, 0, 0], b - [w, 0, 0], '#d8d2be', both=True); a, b = g(j / n, i / n), g((j + 1) / n, i / n); m.quad(a - [0, 0, w], a + [0, 0, w], b + [0, 0, w], b - [0, 0, w], '#d8d2be', both=True)
    (not far) and nguoi(m, .5, 2.6, math.pi, far, '#3a4a6a', None, y=.55); return m


@thing('rom', 420, .8)
def rom(far):      # a rick of rice straw round its pole: loose bundles laid over each other like thatch, trodden in at the foot
    m = M(627); R = np.random.default_rng(12); prof = [(1.35, 0), (1.72, .7), (1.60, 1.7), (1.08, 2.8), (.34, 3.6), (.08, 3.95)]; m.lathe(0, 0, 0, prof, N(far, 14, 7), tint(STRAW, .74)); m.rod((0, 3.5, 0), (0, 4.9, 0), .05, .04, 5, WOOD2); ys = [q[1] for q in prof]; rs = [q[0] for q in prof]
    for j in range(9 if not far else 4):
        y = 3.75 - j * (.43 if not far else .95); n = max(5, int((26 if not far else 8) * (.35 + np.interp(y, ys, rs) / 1.7)))
        for q in range(n): a = (q + .5 * (j % 2) + R.uniform(-.2, .2)) / n * 6.283; w = 3.9 / n * R.uniform(.9, 1.2); y0 = y + R.uniform(-.06, .06); y1 = max(.02, y0 - R.uniform(.55, .80) * (1 if not far else 1.7)); r0, r1 = np.interp(y0, ys, rs) + .03, np.interp(y1, ys, rs) + .13 + R.uniform(0, .07); P0 = lambda r, y_, d: (math.cos(a + d / 1.7) * r, y_, math.sin(a + d / 1.7) * r); m.quad(P0(r0, y0, -w * .32), P0(r0, y0, w * .32), P0(r1, y1, w * .5), P0(r1, y1 + R.uniform(-.05, .05), -w * .5), tint(STRAW, R.uniform(.80, 1.16)), both=True)
    return m
@thing('luabo', 260, .4)
def luabo(far): m = M(628); [m.lathe(-3.4 + .75 * i, 0, .35 * (i % 2), [(.25, 0), (.12, .40), (.36, .82)], N(far, 9, 5), tint(STRAW, .9 + .05 * (i % 4))) for i in range(10)]; return m      # sheaves in a row
@thing('phoi', 260, 0)
def phoi(far):      # rice drying on the road's edge, 7 m of it raked in rows, a rake lying on it
    m = M(629); m.box(0, -.02, 0, 7, .05, 1.5, '#d8a83c'); (not far) and [m.box(0, .03, -.62 + .155 * i, 6.9, .03, .06, '#e6bc54') for i in range(9)]; m.rod((-2, .08, .3), (0, .10, -.4), .02, .02, 4, WOOD2); return m
@thing('hang', 220, .3)
def hang(far):      # 5 m of a clipped hedge behind a low fence of split bamboo
    m = M(630); R = np.random.default_rng(2); [m.ball(x + R.uniform(-.1, .1), .42 + R.uniform(-.05, .12), .22 + R.uniform(-.16, .16), R.uniform(.34, .52), tint('#4d7a34', R.uniform(.8, 1.2)), N(far, 8, 5), sy=1.1) for x in np.arange(-2.4, 2.5, .3 if not far else .8)]; (not far) and [m.quad((x, y, z), (x + .16, y + .1, z), (x + .13, y + .30, z - .05), (x - .02, y + .2, z - .05), tint('#6a9a3e', R.uniform(.8, 1.25)), both=True) for x, y, z in ((R.uniform(-2.5, 2.4), R.uniform(.3, .85), R.uniform(-.25, .6)) for _ in range(90))]
    if not far: [m.rod((x, 0, -.32), (x + .02, .95, -.32), .025, .02, 4, '#b89a60') for x in np.arange(-2.45, 2.5, .22)]
    m.box(0, .72, -.34, 5, .05, .04, '#a88a50'); return m
def thatch(m, hw, hd, y, rise, far, seed=4):
    """a roof of palm thatch: ragged courses over each other, darker towards their feet"""
    R = np.random.default_rng(seed); n = N(far, 5, 2); g = N(far, 16, 3)
    for s in (-1, 1):
        for j in range(n):
            t0, t1 = j / n, min(1, (j + 1.35) / n); xs = np.linspace(-hw, hw, g + 1)
            for a, b in zip(xs, xs[1:]): d = R.uniform(-.05, .10); z0, z1 = s * hd * (1 - t0) + s * d, s * hd * (1 - t1); y0, y1 = y + rise * t0 - .02 + .03 * (n - j) - d * .6, y + rise * t1 + .03 * (n - j) - .03; c = tint('#a88b56', R.uniform(.74, 1.14)); m.quad((a, y0, z0), (b, y0, z0), (b * .97, y1, z1), (a * .97, y1, z1), c, both=True)
    m.box(0, y + rise - .02, 0, hw * 1.96, .14, .26, '#8a7044')


@thing('quan', 300, .6)
def quan(far):      # a stall for drinks: a thatched roof on canes, coconuts, two low tables
    m = M(631); [m.rod((x, 0, z), (x, 2.5, z), .05, .05, 5, '#a88a50') for x in (-1.8, 1.8) for z in (-1.1, 1.1)]; thatch(m, 2.3, 1.7, 2.4, 1.05, far); m.box(0, 0, .4, 3.0, .95, .7, WOOD2); [m.ball(-1.2 + .35 * i, 1.12, .35, .17, ('#7a9a3c', '#8a6a3c')[i % 2], N(far, 8, 5)) for i in range(8)]; [(m.box(x, .38, -1.9, .8, .05, .8, '#c8452e'), [m.box(x + a, 0, -1.9 + b, .28, .28, .28, '#3a7ab0') for a, b in ((-.7, 0), (.7, 0), (0, -.7))]) for x in (-1.4, 1.4)]; nguoi(m, .3, 1.1, 0, far, '#c8508a', None); silk(m, -1.8, 2.1, -1.3, .22, '#e89a34', far); return m
@thing('co_xi', 420, .5)
def co_xi(k_): m = M(632); far = k_; m.rod((0, 0, 0), (0, 6.6, 0), .06, .035, 6, '#d8cfae'); m.quad((.03, 6.4, 0), (.75, 6.1, .12), (.62, 2.6, .2), (.03, 2.4, 0), '#d8442c', both=True); m.quad((.03, 6.4, .01), (.26, 6.3, .05), (.22, 2.5, .08), (.03, 2.4, .01), '#f0c050', both=True); return m      # a tall plain pennant


@thing('da', 1600, .8)
def da(far):      # the old banyan by the village gate: a trunk of many stems grown together, boughs, hanging roots, a wide crown of leaf masses 22 m across with light between them
    m = M(634); R = np.random.default_rng(5); seg = N(far, 26, 10); lv = N(far, 7, 3); rings, cols = [], []; c0 = np.array(rgb('#7d6d58'))
    for j in range(lv + 1):
        t_ = j / lv; r = 1.05 + 1.35 * (1 - t_) ** 3.2 + .35 * t_ ** 3; f_ = [1 + .26 * math.sin(a * 6 + .7 + t_ * .9) * (1 - .35 * t_) + .10 * math.sin(a * 11 + 2 + t_ * 2) for a in (q / seg * 6.283 for q in range(seg))]; rings.append([(math.cos(q / seg * 6.283) * r * f_[q], -.6 + 6.4 * t_, math.sin(q / seg * 6.283) * r * f_[q]) for q in range(seg)]); cols.append([c0 * (.48 + .55 * max(0, f_[q] - .55)) for q in range(seg)])
    smooth(m, rings, cols); LUMP = []
    for i in range(8):
        a = i * .785 + R.uniform(-.2, .2); R1 = R.uniform(5.6, 7.6); b = np.array([math.cos(a) * R1, 9.2 + R.uniform(-.7, 1.0), math.sin(a) * R1]); k0 = np.array([math.cos(a) * .75, 4.6 + .25 * (i % 3), math.sin(a) * .75]); k1 = np.array([math.cos(a) * R1 * .48, 7.2 + .3 * (i % 2), math.sin(a) * R1 * .48]); m.rod(k0, k1, .52, .30, N(far, 8, 4), '#75654f'); m.rod(k1, b, .30, .12, N(far, 7, 4), '#75654f'); LUMP.append((*b, R.uniform(2.3, 2.9)))
        if not far:
            m.rod(k1, k1 + [math.cos(a + 1.0) * 2.2, 2.6, math.sin(a + 1.0) * 2.2], .20, .08, 6, '#75654f')
            for t_ in np.linspace(.15, .98, 9): p = k1 + (b - k1) * t_; e = p + [R.uniform(-.25, .25), 0, R.uniform(-.25, .25)]; e[1] = R.choice((-.2, R.uniform(1.5, 5), R.uniform(3, 6))); m.rod(p, e, .045, .022, 4, tint('#8a775c', R.uniform(.8, 1.1)))
    LUMP += [(math.cos(q * 1.05) * 3.3, 11.4 + .5 * (q % 2), math.sin(q * 1.05) * 3.3, 2.9) for q in range(6)] + [(0, 12.6, 0, 3.4)] + [(math.cos(q * .7 + .3) * 8.6, 9.6 + .8 * (q % 3 - 1), math.sin(q * .7 + .3) * 8.6, 2.5) for q in range(9)]
    for x, y, z, r in LUMP:
        m.ball(x, y + .2, z, r * .82, tint('#345c22', R.uniform(.85, 1.1)), N(far, 9, 6), sy=.60)
        for _ in range(165 if not far else 16):
            d = R.normal(size=3); d /= np.linalg.norm(d); d[1] = d[1] * .8 + .16; p = np.array([x, y + .3, z]) + d * [r, r * .68, r] * R.uniform(.80, 1.16); s = R.uniform(.40, .76) * (1 if not far else 3.0); e = np.cross(d, R.normal(size=3)); e /= np.linalg.norm(e) + 1e-9; w = np.cross(e, d) * .8 + d * R.uniform(-.1, .45); lit = .62 + .52 * max(0, d[1]) + .14 * R.random(); c = tint('#578a34' if R.random() < .7 else '#74a13c', lit); q0 = p - e * s * .5; m.add([q0, p + w * s * .42, p + e * s * .5, p - w * s * .42], [d * .8 + np.array([0, .25, 0])] * 4, rgb(c), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m


def chuoi(k):      # a clump of bananas: stout sheathed stems, great leaves that arch over and hang, folded along the middle, a few dry ones against the stem
    def f(far):
        m = M(636 + k); R = np.random.default_rng(k + 3)
        for i in range(3 + k):
            x, z, h = R.uniform(-1.2, 1.2), R.uniform(-1.1, 1.1), R.uniform(1.5, 2.9); top = np.array([x + R.normal(0, .12), h, z + R.normal(0, .12)]); m.rod((x, -.2, z), top, .17, .085, N(far, 8, 4), tint('#8d8a52', R.uniform(.85, 1.05))); (not far) and m.rod((x, h * .35, z), top + [0, .5, 0], .13, .05, 6, '#9aa75a')
            nl = N(far, 9, 5)
            for j in range(nl + (0 if far else 3)):
                dry = j >= nl; a = j * 2.4 + i + R.normal(0, .2); u = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-u[2], 0, u[0]]); young = (j % nl) / nl; L_ = R.uniform(1.9, 2.7) if not dry else 1.3; rise = 1.75 - 1.0 * young if not dry else -.1; fall = 2.1 * (.5 + young) if not dry else 1.5; c = tint('#5f9636', R.uniform(.82, 1.2)) if not dry else tint('#a08a4e', R.uniform(.8, 1.1)); ns = N(far, 7, 3); o = top + [0, .1 if not dry else -.15, 0]; pt = lambda s: o + u * L_ * (s ** .9) * (.92 if not dry else .32) + np.array([0, rise * s - fall * s * s * .95, 0]); wd = lambda s: (.05 if s < .12 else .40 * math.sin(math.pi * min(1, (s - .08) / .94) ** .62) + .03) * (1 if not dry else .45)
                for q in range(ns):
                    s0, s1 = q / ns, (q + 1) / ns; p0, p1 = pt(s0), pt(s1); w0, w1 = wd(s0), wd(s1) if q < ns - 1 else .02; tear = (0 if far else R.uniform(0, .05)); c1 = tint(c, .80 + .34 * s0)
                    for sd in (-1, 1): e0, e1 = p0 + v * sd * w0 + [0, w0 * .42, 0], p1 + v * sd * (w1 - tear) + [0, w1 * .42 - tear, 0]; m.quad(*((p0, e0, e1, p1) if sd > 0 else (p0, p1, e1, e0)), tint(c1, 1.0 if sd > 0 else .90), both=True)
        return m
    return f
for k in range(2): thing(f'chuoi{k}', 360, .6)(chuoi(k))


@thing('coc', 340, 0)
def coc(far): m = M(650); m.box(0, -.6, 0, .17, 1.28, .17, '#e6e1d4'); m.box(0, .68, 0, .175, .22, .175, '#b8483a'); (not far) and m.box(0, .90, 0, .11, .04, .11, '#b8483a'); return m      # a white kerb post with a red head, as every causeway of the delta has


def giay(k):
    """bougainvillea: a sprawling bush, or a heap that hangs over a wall; papery flowers in magenta, or orange, over dark leaves"""
    def f(far):
        m = M(656 + k); R = np.random.default_rng(k + 50); col = ('#d8286e', '#e2641f', '#c93a9a')[k]; big = (1.0, .9, 1.25)[k]
        for _ in range(5 if not far else 3): m.ball(R.normal(0, .55) * big, .55 * big + R.normal(0, .12), R.normal(0, .3) * big, .55 * big, '#35561f', N(far, 7, 5), sy=.8)
        for i in range(470 if not far else 46):
            d = R.normal(size=3); d /= np.linalg.norm(d); d[1] = abs(d[1]) * .9 - .15; p_ = np.array([d[0] * 1.25, .62 + d[1] * .85, d[2] * .8]) * big * R.uniform(.82, 1.15); s_ = R.uniform(.06, .125) * (1 if not far else 3.2); e = np.cross(d, R.normal(size=3)); e /= np.linalg.norm(e) + 1e-9; w = np.cross(e, d) + d * .4; fl = R.random() < .72; c = tint(col, R.uniform(.80, 1.20)) if fl else tint('#4f7a2c', R.uniform(.8, 1.2)); m.add([p_ - e * s_, p_ - w * s_, p_ + e * s_, p_ + w * s_], [d + [0, .3, 0]] * 4, rgb(c), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
        return m
    return f
for k in range(3): thing(f'giay{k}', 340, .2)(giay(k))


@thing('congtre', 700, 0)
def congtre(far):      # an arch of bent bamboo over the road, 11 m wide, three canes bound together, lanterns under it; its origin the road's middle
    m = M(660); n = N(far, 18, 8); A = np.linspace(0, math.pi, n + 1)
    for z, r, w in ((-.16, 0, .055), (.16, .02, .055), (0, .16, .045)):
        for a, b in zip(A, A[1:]): pt = lambda q: (math.cos(q) * (5.55 + r), (6.3 + r) * math.sin(q) ** .82, z); m.rod(pt(a), pt(b), w, w, N(far, 6, 4), tint('#b99a4e', .9 + .2 * (int(a * 9) % 2)))
    for q in np.linspace(.25, math.pi - .25, N(far, 13, 5)): x, y = math.cos(q) * 5.6, 6.35 * math.sin(q) ** .82; m.box(x, y - .05, 0, .16, .14, .46, '#8a6a34')
    for s in (-1, 1): m.rod((s * 5.6, -.4, -.5), (s * 5.5, 2.4, 0), .05, .04, 5, '#a88a44'); m.rod((s * 5.6, -.4, .5), (s * 5.5, 2.4, 0), .05, .04, 5, '#a88a44')
    for x, c in zip((-3.2, -1.65, 0, 1.65, 3.2), ('#e8a034', '#d8442c', '#f0c050', '#d8442c', '#e8a034')): y = 6.3 * math.sin(math.acos(x / 5.55)) ** .82; m.rod((x, y, 0), (x, y - .55, 0), .012, .012, 3, '#5a4a2a'); silk(m, x, y - .85, 0, .30, c, far)
    if not far:
        R = np.random.default_rng(4)
        for s in (-1, 1):
            for _ in range(46): q = R.uniform(.1, 1.0); x, y = s * math.cos(q) * 5.6, 6.35 * math.sin(q) ** .82; e = R.normal(size=3) * .22; w = R.normal(size=3) * .10; o = np.array([x, y, R.normal(0, .12)]); m.quad(o, o + e, o + e * 1.9 + w, o + w, tint('#7a9a3c', R.uniform(.8, 1.2)), both=True)
    return m


@thing('choi', 700, .5)
def choi(far):      # a fisherman's hut on stilts over the water, 4 by 3.4 m: thatch, woven walls, a lamp, a ladder, baskets and a net hung up to dry
    m = M(662); [m.rod((x, -2.2, z), (x, 1.2, z), .09, .08, N(far, 7, 4), '#7a5a34') for x in (-2.1, 0, 2.1) for z in (-1.8, 1.8)]; m.box(0, 1.2, 0, 5.0, .14, 4.4, '#8a6a40'); m.box(.3, 1.34, .5, 3.4, 1.95, 2.6, '#b7985c')
    if not far: [m.quad((x, 1.40, -.812), (x + .10, 1.40, -.812), (x + .10, 3.2, -.812), (x, 3.2, -.812), tint('#9a7c44', .9 + .2 * (i % 2)), both=True) for i, x in enumerate(np.arange(-1.3, 1.95, .26))]; [m.box(.3, y, -.83, 3.4, .06, .05, '#6a4a28') for y in (1.42, 2.3, 3.16)]
    face(m, -.55, .35, 1.36, 3.0, -.835, DARK, .35); [m.rod((x, 1.3, -2.0), (x, 3.0, -2.0), .05, .05, 6, '#8a6a34') for x in (-2.2, 2.2)]; thatch(m, 2.9, 2.5, 2.95, 1.7, far, 9); silk(m, 1.5, 2.6, -1.8, .24, '#f0a040', far)
    [m.rod((x, 1.35, -2.1), (x, 2.0, -2.1), .03, .03, 5, '#8a6a34') for x in np.arange(-2.3, 2.4, .92)]; m.box(0, 2.0, -2.1, 4.8, .06, .06, '#8a6a34'); [m.lathe(x, 1.34, -1.6, [(.18, 0), (.27, .28), (.20, .36)], N(far, 9, 5), '#c0a060') for x in (-1.6, -1.05)]; nguoi(m, 1.1, -1.55, .3, far, '#3a5a6a', None, y=1.34)
    m.rod((-2.45, 1.3, 2.0), (-2.45, 3.6, 2.0), .04, .03, 5, '#a88a50'); [m.quad((-2.46, 3.4 - .02 * i, 2.0 - .55 * i), (-2.46, 1.6 + .1 * i, 2.0 - .55 * i), (-2.46, 1.6 + .1 * i + .1, 1.96 - .55 * i), (-2.46, 3.38 - .02 * i, 1.96 - .55 * i), '#d8d2be', both=True) for i in range(6)]; return m


def say(k):
    """reeds at the water's edge: a stand 3 to 4 m long and head high, feathery tops leaning one way"""
    def f(far):
        m = M(652 + k); R = np.random.default_rng(k + 33)
        for i in range((90, 60)[k] if not far else (26, 18)[k]):
            x, z = R.normal(0, (1.5, .9)[k]), R.normal(0, .5); h = R.uniform(1.3, 2.5) * (1 - .10 * abs(x)); a = R.uniform(0, 3.14); w = R.uniform(.022, .04) * (1 if not far else 2.6); u = np.array([math.cos(a) * w, 0, math.sin(a) * w]); b = np.array([.16 + R.normal(0, .08), 0, R.normal(0, .10)]) * h; o = np.array([x, -.3, z]); c = tint('#7f9a44', R.uniform(.72, 1.18)); p1, p2 = o + [0, h * .62, 0] + b * .35, o + [0, h, 0] + b
            m.quad(o - u, o + u, p1 + u, p1 - u, tint(c, .72), both=True); m.quad(p1 - u, p1 + u, p2 + u * .2, p2 - u * .2, c, both=True)
            if i % 4 == 0: e = p2 + b * .35 + [0, .16, 0]; g = np.array([0, .10, 0]) * (1 if not far else 1.8); m.quad(p2 - g, e - g * .5, e + g * .3, p2 + g, tint('#cdbb8a', R.uniform(.85, 1.1)), both=True)
            if not far and i % 2: d = np.array([math.cos(a * 2), .55, math.sin(a * 2)]) * .55; q = o + (p1 - o) * R.uniform(.4, .95); m.quad(q, q + d * .5 + [0, .06, 0] + u, q + d - [0, .12, 0], q + d * .5 - u, c, both=True)
        return m
    return f
for k in range(2): thing(f'say{k}', 300, 0)(say(k))


# ---------------------------------------------------------------------------------------------------------------- the ridge
@thing('bac', 1200, 0)
def bac(far):      # 4 m of the stairs along the ridge, whitewashed walls each side; laid along the ground (scene "lie"), along x
    m = M(646); [m.box(-2 + (i + .5) * (4 / 8), -.5, 0, .5, .62 + .02 * (i % 2), 1.7, STONE3 if i % 2 else STONE) for i in range(8)]; [m.box(0, -.8, q * .98, 4.08, 1.72, .26, '#e4dfcf') for q in (-1, 1)]; [m.box(0, .90, q * .98, 4.1, .10, .34, '#cfc8b4') for q in (-1, 1)]; return m


@thing('tuongda', 420, 0)
def tuongda(far):      # 4 m of low wall for the climb's outer edge: squared limestone of many lengths, a pale coping, moss at its foot
    m = M(647); R = np.random.default_rng(6); m.box(0, -1.6, 0, 4.05, 2.15, .42, tint(STONE2, .80))
    if not far:
        for s, z in ((-1, -.232), (1, .232)):
            for j, (y, h) in enumerate(((-.42, .30), (-.10, .24), (.16, .20), (.38, .16))):
                x = -2.0 + (j % 2) * .22
                while x < 1.98:
                    w = min(R.uniform(.34, .86), 2.0 - x); c = tint('#aaa390', R.uniform(.90, 1.06) * (.90 if y < 0 else 1)); m.quad(*(((x + w - .025, y, z), (x, y, z), (x, y + h - .025, z), (x + w - .025, y + h - .025, z)) if s > 0 else ((x, y, z), (x + w - .025, y, z), (x + w - .025, y + h - .025, z), (x, y + h - .025, z))), c, both=True); x += w
    m.box(0, .54, 0, 4.07, .13, .56, '#c2bba8'); return m


@thing('vongcanh', 900, 0)
def vongcanh(far):      # a small round pavilion on the ridge, six posts, one roof
    m = M(648); s = 6; m.lathe(0, -2.2, 0, [(3.6, 0), (3.6, 2.4), (3.3, 2.5)], N(far, 18, 9), STONE); m.lathe(0, .3, 0, [(3.3, 0), (.01, .02)], N(far, 18, 9), STONE3); [m.rod((math.cos(a) * 2.6, .3, math.sin(a) * 2.6), (math.cos(a) * 2.6, 3.4, math.sin(a) * 2.6), .16, .14, N(far, 8, 5), '#96543a') for a in np.arange(s) / s * 6.283]; m.lathe(0, 3.3, 0, [(4.0, .25), (3.2, .2), (2.0, .9), (.8, 1.9), (.12, 2.7), (.2, 3.0), (.01, 3.6)], 6, TILE); [silk(m, math.cos(a) * 3.2, 3.0, math.sin(a) * 3.2, .24, '#e89a34', far) for a in np.arange(3) / 3 * 6.283]; return m


FEET = []      # where the dragon's four feet are, in the model
def dragon_line():
    """the way the stone dragon lies along the ridge: points (x along the ridge, y, z across it), its head at −x"""
    K = [(-31, 14.5, -1), (-27, 12.8, 0), (-22.5, 9.0, 1.2), (-18, 5.6, 1.6), (-12, 6.8, .2), (-6.5, 9.4, -1.6), (-1, 7.0, -1.8), (4.5, 2.6, -.2), (10, 3.0, 1.6), (15, 6.0, 1.4), (20, 5.4, -.4), (25, 1.8, -1.6), (30, 1.2, -.2), (35, 3.4, 1.0), (39, 5.6, .6), (42, 7.6, 0)]
    out = []
    for i in range(len(K) - 1):
        a, b, c, d = (np.array(K[max(0, min(len(K) - 1, j))], float) for j in (i - 1, i, i + 1, i + 2)); out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(12) / 12]
    return np.array(out + [np.array(K[-1], float)])


@thing('rong', 6000, 0)
def rong(far):
    """the dragon of stone on the ridge: 74 m from its brow to its tail, scales in rows, a crest of flames, four clawed feet on the rock, a maned head lifted to those who come up the road"""
    m = M(650); Q0 = dragon_line(); n = 60 if far else 250; s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q0, axis=0), axis=1))]; L_ = np.stack([np.interp(np.linspace(0, s0[-1], n), s0, Q0[:, q]) for q in range(3)], 1); sg = N(far, 32, 10); T = np.gradient(L_, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S_ = np.linspace(0, 1, n); rad = 1.75 * np.interp(S_, [0, .05, .12, .45, .72, .92, 1], [.80, .92, 1.05, 1.12, .92, .45, .08]); W_ = np.cross(T, [0, 1, 0]); W_ /= np.linalg.norm(W_, axis=1)[:, None]; U = np.cross(W_, T); c0, c1, belly = rgb('#b9b2a2'), rgb('#6d685c'), rgb('#cfc7b2'); V, Nn, C = [], [], []
    for i in range(n):      # scales like roof tiles, each proud at its hind edge and dark under it, in staggered rows; broad plates across the belly
        for j in range(sg):
            a = j / sg * 6.28318; ca, sa = math.cos(a), math.sin(a); d = W_[i] * ca + U[i] * sa * 1.08; low_ = sa < -.45; row = i / 4.; v = j / 4. + .5 * (int(row) % 2); fu, fv = row % 1, v % 1; up = (fu ** .8) * (1 - (2 * fv - 1) ** 2 * .75) if not low_ else ((i / 6.) % 1) ** .7
            scale = 0 if far else (.115 * up if not low_ else .06 * up); moss = max(0, sa) ** 3 * (.5 + .5 * math.sin(i * .31 + j)); V.append(L_[i] + d * rad[i] * (1 + scale)); Nn.append(d * .8 - T[i] * (.55 * (up - .4) if not far else 0)); col_ = belly * (.62 + .42 * up) if low_ else (c1 * (1 - up) + c0 * up) * (1 - .25 * moss) + rgb('#5f6f45') * .25 * moss; C.append(col_ if not far else (belly if low_ else c0 * .86))
    I = []; [I.extend((a, b, c, b, d, c)) for i in range(n - 1) for j in range(sg) for a, b, c, d in [(i * sg + j, i * sg + (j + 1) % sg, (i + 1) * sg + j, (i + 1) * sg + (j + 1) % sg)]]; I2 = [k for t in range(0, len(I), 3) for k in (I[t], I[t + 2], I[t + 1])]; m.add(V, Nn, np.array(C), I2)
    for i in range(4, n - 4, 4 if not far else 2):      # the crest: flames of stone that lean back
        b = L_[i] + U[i] * rad[i] * .95; h = rad[i] * (1.0 + .28 * (i % 4 == 1)); w = T[i] * rad[i] * .42; tip = b + U[i] * h + T[i] * rad[i] * .75; [m.quad(b - w + W_[i] * .16 * q, b + w + W_[i] * .16 * q, tip, b - w * .2 + U[i] * h * .55, '#a29c8e' if q < 0 else '#b9b3a4', both=True) for q in (-1, 1)]
    # legs with claws, a ball of cloud at each shoulder
    feet = []
    for t, q, reach in ((.20, -1, 1.), (.23, 1, 1.), (.60, -1, .9), (.63, 1, .9)):      # each foot grips a rock (scene.py stands one under it: FEET)

        i = int(t * (n - 1)); o = L_[i] + W_[i] * q * rad[i] * .75; knee = o + W_[i] * q * 2.3 * reach + np.array([-1.0, .9, 0]); foot = np.array([knee[0] - 1.6, max(1.4, knee[1] - 4.2), knee[2] + q * .7]); feet.append([round(float(v), 2) for v in foot]); g8 = N(far, 12, 6)
        tube(m, [(*o, rad[i] * .62), (*(o * .5 + knee * .5 + [0, .2, 0]), rad[i] * .50), (*knee, .62), (*(knee * .5 + foot * .5 + [.25, 0, 0]), .50), (*(foot + [0, .35, 0]), .42)], g8, '#aaa392'); m.ball(*foot, .72, '#aaa392', g8, sy=.62)
        for a in (2.35, 2.95, 3.55, .1): u = np.array([math.cos(a), 0, math.sin(a)]); tube(m, [(*(foot + u * .4), .24), (*(foot + u * 1.0 + [0, .22, 0]), .22), (*(foot + u * 1.5 + [0, -.08, 0]), .15), (*(foot + u * 1.8 + [0, -.62, 0]), .02)], N(far, 7, 4), '#d6cfbd')
        [m.quad(knee + [0, .3, 0], knee + [1.6 + .3 * k, .5 + .5 * k, q * .5 * k], knee + [2.3 + .3 * k, .9 + .7 * k, q * .4 * k], knee + [.9, .7 + .4 * k, 0], '#c2bcab', both=True) for k in range(3)]
    FEET[:] = FEET or feet
    # the head
    h, d = L_[0], -T[0]; d = np.array([-.93, .06, -.36]); d /= np.linalg.norm(d); s = np.cross(d, [0, 1, 0]); s /= np.linalg.norm(s); u = np.cross(s, d); A = lambda f, up, r: h + d * f + u * up + s * r; ns = N(far, 12, 6); stone, pale, dark = '#b3ada0', '#d2ccbc', '#6f6b61'
    m.ball(*A(.6, .3, 0), 1.95, stone, ns, sy=.92); m.rod(A(1.2, .35, 0), A(4.6, .15, 0), 1.45, .95, ns, stone); m.ball(*A(4.7, .30, 0), 1.0, stone, ns, sy=.8); [m.ball(*A(5.2, .85, q * .55), .42, pale, N(far, 8, 5)) for q in (-1, 1)]      # skull, snout, nostrils
    m.rod(A(.9, -1.15, 0), A(4.2, -1.95, 0), .95, .60, ns, tint(stone, .9)); m.ball(*A(4.25, -1.92, 0), .62, tint(stone, .9), N(far, 9, 5), sy=.7); m.rod(A(1.4, -.55, 0), A(4.6, -1.05, 0), .42, .16, N(far, 7, 4), '#a85a44'); m.rod(A(4.6, -1.05, 0), A(5.9, -.7, 0), .16, .03, N(far, 6, 4), '#a85a44')      # jaw, tongue
    for q in (-1, 1):
        [m.rod(A(f, -.35, q * .82 * k), A(f + .15, -1.25 * z, q * .74 * k), .17, .02, 5, '#efe9da') for f, k, z in ((4.7, .8, 1.15), (3.9, .95, .8), (3.1, 1.0, .75), (2.3, 1.1, .75))]; [m.rod(A(f, -1.7, q * .55), A(f + .12, -1.0, q * .6), .14, .02, 5, '#efe9da') for f in (4.2, 3.4, 2.6)]
        m.ball(*A(1.9, 1.35, q * 1.05), .56, '#efe9da', N(far, 10, 6)); m.ball(*A(2.22, 1.42, q * 1.28), .27, '#2a2622', N(far, 7, 5)); [m.quad(A(1.0, 1.75, q * .7), A(2.9, 1.95, q * 1.0), A(2.7, 2.35, q * 1.45), A(.8, 2.45, q * 1.3), dark if k else pale, both=True) for k in (0,)]
        P_ = [(.2, 1.7, .8), (-1.3, 3.2, 1.3), (-3.2, 3.9, 1.7), (-4.8, 5.1, 1.5)]; [m.rod(A(*np.array(a) * [1, 1, q]), A(*np.array(b) * [1, 1, q]), .36 - .09 * i, .28 - .09 * i, N(far, 8, 5), pale) for i, (a, b) in enumerate(zip(P_, P_[1:]))]; m.rod(A(-1.3, 3.2, q * 1.3), A(-1.6, 4.7, q * 1.9), .20, .04, 6, pale)      # antlers
        P_ = [(5.0, .5, .9), (6.4, .1, 1.9), (7.0, -1.3, 2.7), (6.4, -2.6, 3.1), (5.4, -3.1, 3.3)]; [m.rod(A(*np.array(a) * [1, 1, q]), A(*np.array(b) * [1, 1, q]), .15 - .03 * i, .12 - .03 * i, N(far, 6, 4), pale) for i, (a, b) in enumerate(zip(P_, P_[1:]))]      # whiskers
        for k in range(6): a = -.9 + .42 * k; r0 = A(-.3, .9 * math.sin(a) + .3, q * (1.5 * math.cos(a) + .25)); w = d * -.2 + u * .55; back = -d * (3.4 + .5 * (k % 2)) + s * q * (1.5 + .3 * k) * .8 + u * (1.5 * math.sin(a) + .7); [m.quad(r0 - w * z, r0 + w * z, r0 + back * .62 + w * .5 + s * q * .4, r0 + back, (pale, stone)[j], both=True) for j, z in ((0, 1.),)]      # the mane, locks that blow back
    [m.quad(A(3.6 - .5 * k, -2.4, .3 * (k % 3 - 1)), A(3.0 - .5 * k, -2.4, .3 * (k % 3 - 1) + .2), A(2.0 - .7 * k, -4.3 - .3 * (k % 2), .4 * (k % 3 - 1)), A(3.0 - .5 * k, -3.6, .3 * (k % 3 - 1)), pale, both=True) for k in range(5)]      # the beard
    # the tail's flame
    e, t = L_[-1], T[-1]; [m.quad(e - t * .8, e + t * 1.2 + np.array([0, .8 * k, .35 * k]), e + t * (3.6 - abs(k) * .7) + np.array([0, 2.4 * k + 1.0, .5 * k]), e + t * .6 + np.array([0, 1.2 * k + .3, 0]), pale, both=True) for k in (-1, 0, 1, 1.7)]; return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Ninh Bình: tools/ninhbinh/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/ninhbinh'), exist_ok=True); f = P('models/ninhbinh/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
