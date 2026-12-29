#!/usr/bin/env python3
"""The second round's models (28 Dec 2026), three levels each, lit windows apart ("-glow"): fishing cabins on stilts in red, ochre and white, a fish landing with its crane, a length of timber quay, a wrecked trawler, surfboards in the sand, a rescue boat's shed.
    python3 tools/atlantic/kit3.py      → models/atlantic/village.json      Front −z; y 0 the sea for all that stands on piles and for the wreck."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apostles.kit import Mesh, rgb, mix, ROOT, SCALE

WHITE, WOOD, WOOD2, PILE, SLATE, TIN, GLASS, LIT, WET, STONE = map(rgb, ('#e6e2d6', '#8b8375', '#6b6358', '#4c463e', '#474b4f', '#8d4a36', '#26323a', '#ffc97e', '#2c2b26', '#8a8780'))
RED, OCHRE, CREAM, BLUE = map(rgb, ('#8f2a20', '#c08a36', '#ded8c6', '#3f5e74'))


class M2(Mesh):
    def quad(s, a, b, c, d, col):
        a, b, c, d = (np.array(v, float) for v in (a, b, c, d)); n = np.cross(b - a, c - a); n /= np.linalg.norm(n) + 1e-9; s.tri([a, b, c, a, c, d], [n] * 6, [col] * 6 if np.ndim(col) == 1 else [col[i] for i in (0, 1, 2, 0, 2, 3)])


def window(m, g, x, y, z, w, h, ax, sg, lod, lit=True):
    """in a wall whose normal is ax (0 x, 2 z) times sg"""
    s = lambda a, b, c: (c, b, a) if ax == 0 else (a, b, c); at = lambda a, b, off: (x + sg * off, y + b, z + a) if ax == 0 else (x + a, y + b, z + sg * off)
    if lod < 2: m.box(at(0, 0, .03), s(w + .26, h + .26, .07), WHITE)
    (g if lit and g is not None else m).box(at(0, 0, .07), s(w, h, .05), LIT * (.92 if (x + z) % 2 > 1 else 1.) if lit and g is not None else GLASS)
    if lod == 0: m.box(at(0, 0, .11), s(.06, h, .04), WHITE); m.box(at(0, 0, .11), s(w, .06, .04), WHITE)


def house(m, g, cx, cz, w, d, y0, eave, rise, wall, lod, seed, roof=SLATE, door=True, lit=1., side_win=2, dormer=False):
    """boarded walls, a pitched roof with its ridge along z: gables to −z and +z"""
    R = np.random.default_rng(seed); n = (int(w / .32), int(w / .8), 1)[lod]; k = (int(d / .32), int(d / .8), 1)[lod]; hw, hd = w / 2, d / 2; top = lambda x: eave + rise * (1 - abs(x) / hw); shade = lambda: wall * R.uniform(.86, 1.06)
    for sg in (-1, 1):
        for i in range(n):
            a, b = -hw + w * i / n, -hw + w * (i + 1) / n; c = shade(); out = .03 * (i % 2) * (lod == 0); z = cz + sg * (hd + out); q = [(cx + a, y0, z), (cx + b, y0, z), (cx + b, y0 + top(b), z), (cx + a, y0 + top(a), z)]; mid = a < 0 < b
            if mid: m.quad(q[0], q[1], (cx + b, y0 + top(b), z), (cx + a, y0 + top(a), z), c) if sg > 0 else m.quad(q[1], q[0], (cx + a, y0 + top(a), z), (cx + b, y0 + top(b), z), c); T = [(cx + a, y0 + top(a), z), (cx + b, y0 + top(b), z), (cx, y0 + eave + rise, z)]; m.tri(T, [(0, 0, sg)] * 3, [c] * 3)
            else: m.quad(*(q if sg > 0 else [q[1], q[0], q[3], q[2]]), c)
        for i in range(k):
            a, b = -hd + d * i / k, -hd + d * (i + 1) / k; c = shade(); x = cx + sg * (hw + .03 * (i % 2) * (lod == 0)); q = [(x, y0, cz + b), (x, y0, cz + a), (x, y0 + eave, cz + a), (x, y0 + eave, cz + b)]; m.quad(*(q if sg > 0 else [q[1], q[0], q[3], q[2]]), c)
        e = .42; L = math.hypot(hw, rise); ux, uy = hw / L, rise / L; a, b = (cx, y0 + eave + rise + .12), (cx + sg * (hw + e * ux), y0 + eave - e * uy + .12); rows = (7, 3, 1)[lod]      # the roof, course by course
        for r in range(rows):
            p, q = [tuple(np.array(a) + (np.array(b) - np.array(a)) * t) for t in (r / rows, (r + 1) / rows)]; c = roof * R.uniform(.88, 1.08); lift = .035 * (lod == 0); Q = [(p[0], p[1], cz - hd - e), (p[0], p[1], cz + hd + e), (q[0], q[1] + lift, cz + hd + e), (q[0], q[1] + lift, cz - hd - e)]; m.quad(*(Q if sg > 0 else [Q[1], Q[0], Q[3], Q[2]]), c); m.quad(*[(u[0], u[1] - .16, u[2]) for u in (Q[::-1] if sg > 0 else [Q[2], Q[3], Q[0], Q[1]])], WOOD2)
        if lod < 2:
            for z in (cz - hd - e, cz + hd + e): m.rod((a[0], a[1] - .06, z), (b[0], b[1] - .06, z), .13, WHITE, 4)      # barge boards
            for z in (cz - hd, cz + hd): m.box((cx + sg * hw, y0 + eave / 2, z), (.22, eave, .22), WHITE)
        for j in range(side_win): window(m, g, cx + sg * (hw + .03), y0 + 1.55, cz - hd + d * (j + .5) / side_win, .95, 1.1, 0, sg, lod, R.random() < lit)
    for sg in (-1, 1):
        window(m, g, cx, y0 + eave + rise * .32, cz + sg * (hd + .03), .85, .95, 2, sg, lod, R.random() < lit)
        for x in ((-w * .27, w * .27) if sg > 0 or not door else (w * .25,)): window(m, g, cx + x, y0 + 1.55, cz + sg * (hd + .03), .95, 1.1, 2, sg, lod, R.random() < lit)
    if door: m.box((cx - w * .18, y0 + 1.05, cz - hd - .06), (1.0, 2.1, .1), WHITE); m.box((cx - w * .18, y0 + 1.02, cz - hd - .1), (.8, 1.9, .08), BLUE)
    m.box((cx + w * .16, y0 + eave + rise + .35, cz + d * .16), (.62, 1.5, .62), STONE); m.box((cx + w * .16, y0 + eave + rise + 1.12, cz + d * .16), (.78, .12, .78), WET)


def deck(m, x0, x1, z0, z1, y, lod, along='x', piles=2.6):
    n = (int((z1 - z0) / .22), 8, 1)[lod] if along == 'x' else (int((x1 - x0) / .22), 8, 1)[lod]; R = np.random.default_rng(int(x1 * 7 + z1))
    for i in range(n):
        c = mix(WOOD, WOOD2, R.uniform(0, .8)); g = .03 if lod < 2 else 0
        if along == 'x': d = (z1 - z0) / n; m.box(((x0 + x1) / 2, y, z0 + d * (i + .5)), (x1 - x0, .1, d - g), c)
        else: d = (x1 - x0) / n; m.box((x0 + d * (i + .5), y, (z0 + z1) / 2), (d - g, .1, z1 - z0), c)
    nx, nz = max(2, round((x1 - x0) / piles) + 1), max(2, round((z1 - z0) / piles) + 1)
    for z in np.linspace(z0 + .25, z1 - .25, nz): m.box(((x0 + x1) / 2, y - .2, z), (x1 - x0, .3, .2), WOOD2)
    for x in np.linspace(x0 + .25, x1 - .25, nx if lod < 2 else 2):
        for z in np.linspace(z0 + .25, z1 - .25, nz if lod < 2 else 2): m.rod((x, -3.4, z), (x, 1.1, z), .17, WET, (6, 4, 3)[lod]); m.rod((x, 1.1, z), (x, y - .1, z), .16, PILE, (6, 4, 3)[lod])
        if lod == 0: m.rod((x, .9, z0 + .3), (x, y - .3, z1 - .3), .07, PILE, 4)


def rail(m, pts, y, lod):
    if lod > 1: return
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.linalg.norm(b - a) / 1.7))
        for i in range(n + 1): p = a + (b - a) * i / n; m.box((p[0], y + .5, p[1]), (.09, 1.0, .09), WHITE)
        for h in (.52, .98): m.rod((a[0], y + h, a[1]), (b[0], y + h, b[1]), .045, WHITE, 4)


def cabin(lod, wall, seed, w=6.4, d=9.4, eave=2.7, rise=2.5):
    """one cabin on its piles: a deck to the land's side (−z), a gallery round to the water; things a fisherman leaves about"""
    m, g = M2(), M2(); y = 2.55; deck(m, -w / 2 - 1.5, w / 2 + 1.5, -d / 2 - 3.2, d / 2 + 1.7, y, lod); house(m, g, 0, 0, w, d, y + .05, eave, rise, wall, lod, seed, lit=.85); hw, z0, z1 = w / 2 + 1.4, -d / 2 - 3.1, d / 2 + 1.6; rail(m, [(-hw, z0 + 1), (-hw, z1), (hw, z1), (hw, z0 + 1)], y, lod); R = np.random.default_rng(seed)
    if lod < 2:
        for i in range(4): m.box((w / 2 + .6, y + .3 + .5 * (i // 2), -d / 2 + .9 + .8 * (i % 2)), (.75, .46, .72), rgb(('#c8752e', '#3c6f86', '#c9b23a', '#6f8a4a')[(i + seed) % 4]))
        for i in range(3): m.rod((-w / 2 - .16, y + .1, -1 + .5 * i), (-w / 2 - .1, y + 2.4, -.9 + .5 * i), .04, WOOD, 4)
        m.box((-w / 2 - .7, y + .28, d / 2 - 1), (.9, .5, 1.4), rgb('#4a6b52'))      # nets
    m.rod((w / 2 + 1.3, y, -d / 2 - 2.9), (w / 2 + 1.3, y + 3.1, -d / 2 - 2.9), .06, WET, 5); g.box((w / 2 + 1.3, y + 3.2, -d / 2 - 2.9), (.3, .34, .3), LIT); return m, g


def landing(lod):
    """the fish landing: a long white hall on the quay, wide doors, a crane, boxes stacked"""
    m, g = M2(), M2(); y = 2.6; deck(m, -14, 14, -8.5, 7.5, y, lod, piles=3.5); house(m, g, 0, .5, 9.6, 22, y + .05, 4.3, 3.0, CREAM, lod, 5, roof=TIN, door=False, side_win=6) if 0 else None
    a, b = M2(), M2(); house(a, b, 0, 0, 9.6, 22, y + .05, 4.4, 3.0, CREAM, lod, 5, roof=TIN, door=False, side_win=6, lit=.8)      # (its ridge along x: turned a quarter)
    for s_, t_ in ((a, m), (b, g)):
        for P, N, C in zip(s_.P, s_.N, s_.C): q = lambda A: np.stack([A[:, 2], A[:, 1], -A[:, 0]], 1); t_.tri(q(P) + [0, 0, 1], q(N), C)
    for x in (-6.5, 0, 6.5): m.box((x, y + 1.7, -3.9), (3.4, 3.4, .16), BLUE); lod < 2 and m.box((x, y + 3.5, -3.95), (3.8, .22, .24), WHITE)
    g.box((0, y + 3.9, -4.5), (5.5, .18, .3), LIT); m.box((0, y + 4.1, -4.4), (6, .1, .9), WHITE); m.rod((11.6, y, -5), (11.6, y + 5.4, -5), .22, rgb('#c9a22e'), 8); m.rod((11.6, y + 5.2, -5), (8.2, y + 7.2, -8.6), .14, rgb('#c9a22e'), 6); m.rod((8.2, y + 7.2, -8.6), (8.2, y + 3.6, -8.6), .03, WET, 3); R = np.random.default_rng(3)
    for i in range((22, 12, 5)[lod]): m.box((-12.8 + 1.15 * (i % 6), y + .3 + .44 * (i // 6), -7 + .1 * R.random()), (1.05, .4, .8), rgb(('#e2e0d6', '#d7a437', '#3f7089')[R.integers(3)]))
    return m, g


def quay(lod):
    """twelve metres of quay, five deep, tyres hung along its face, a bollard, a lamp"""
    m, g = M2(), M2(); y = 2.3; deck(m, -6.05, 6.05, -2.5, 2.5, y, lod, along='z', piles=3)
    for x in (-4.5, -1.5, 1.5, 4.5):
        if lod < 2: t = np.linspace(0, math.tau, 9); [m.rod((x + .42 * math.cos(p), 1.35 + .42 * math.sin(p), 2.66), (x + .42 * math.cos(q), 1.35 + .42 * math.sin(q), 2.66), .13, WET, 4) for p, q in zip(t[:-1], t[1:])]
    for x in (-5, 5): m.rod((x, y, 2.1), (x, y + .55, 2.1), .2, WET, 7); m.rod((x, y + .5, 2.1), (x, y + .62, 2.1), .3, WET, 7)
    m.rod((0, y, -2.2), (0, y + 3.4, -2.2), .06, WET, 5); g.box((0, y + 3.45, -2.2), (.34, .3, .34), LIT); return m, g


def wreck(lod):
    """a steel trawler, thirty-six metres, broken amidships on the rocks: the bow high, the stern half under; plates gone, frames bare. Bow at −z."""
    m = M2(); RUST, RUST2, HULL, OLD = map(rgb, ('#7d3f22', '#a2582c', '#2f3c46', '#b9b0a0')); R = np.random.default_rng(8)
    def part(z0, z1, place):
        n, k = ((22, 9), (13, 7), (7, 5))[lod]; z = np.linspace(z0, z1, n); t = (z + 18) / 36; half = 4.1 * np.clip(np.sin(np.pi * np.clip(t * .80 + .10, 0, 1)), 0, 1) ** .55 * np.clip((t + .015) * 4.2, .04, 1); keel = 0 + 2.4 * np.clip(.16 - t, 0, 1) ** 1.2 * 6; top = 5.6 + 3.0 * np.clip(.42 - t, 0, 1) ** 1.4 * 3.2 + .8 * np.clip(t - .8, 0, 1); v = np.linspace(0, 1, k)
        for sg in (-1, 1):
            X = sg * half[:, None] * np.sin(np.pi / 2 * v[None]) ** .62; Y = keel[:, None] + (top - keel)[:, None] * v[None] ** 1.25; Z = np.repeat(z[:, None], k, 1) - 2.2 * np.clip(.2 - t, 0, 1)[:, None] * v[None] * 4; P = place(np.stack([X, Y, Z], -1))
            for i in range(n - 1):
                for j in range(k - 1):
                    if lod < 2 and v[j] > .25 and R.random() < .11 + .25 * (abs(z[i]) < 3): continue
                    c = mix(HULL, RUST, np.clip(R.normal(.62, .28), 0, 1)) if v[j] < .75 else mix(OLD, RUST2, np.clip(R.normal(.6, .25), 0, 1)); q = [P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]; m.quad(*q, c); m.quad(*q[::-1], c * .55)
            if lod < 2: [m.rod(P[i, j], P[i, j + 1], .11, RUST, 4) for i in range(0, n, 2) for j in range(k - 1)]
        return z, half, top
    tilt = lambda a, b, off: (lambda P: (np.asarray(P, float) @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])) @ np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]]) + off)
    A, B = tilt(.20, -.13, (0, 1.2, -1.2)), tilt(-.32, .16, (1.6, -1.9, 2.2)); part(-18, .5, A); part(1.2, 18, B); bx = lambda pl, c, s, col: [m.rod(pl(np.array([c[0], c[1] - s[1] / 2, c[2] + dz])), pl(np.array([c[0], c[1] + s[1] / 2, c[2] + dz])), s[0] / 2, col, 4) for dz in np.linspace(-s[2] / 2 + s[0] / 2, s[2] / 2 - s[0] / 2, 3)]
    m.box(B(np.array([0, 7.2, 9.])), (5.2, 4.6, 6.5), mix(OLD, RUST2, .25), tilt=-.32); m.box(B(np.array([0, 8.2, 9.])), (5.26, 1.0, 5.6), WET, tilt=-.32); m.box(B(np.array([0, 9.6, 9.])), (6.0, .25, 7.2), RUST, tilt=-.32); m.rod(B(np.array([0, 9.4, 11.])), B(np.array([0, 12.6, 11.4])), .8, RUST2, 10)
    m.rod(A(np.array([0, 7, -7.])), A(np.array([0, 18, -7.5])), .22, RUST, 6); m.rod(A(np.array([0, 16.5, -7.4])), A(np.array([0, 9.5, -16.5])), .05, WET, 3); m.rod(A(np.array([0, 12, -7.2])), A(np.array([3.4, 14.5, -2.])), .12, RUST2, 5); m.box(B(np.array([0, 5.0, 10.])), (6.4, .2, 13), RUST * .75, tilt=-.32); m.box(A(np.array([0, 6.4, -7.5])), (6.2, .2, 14), RUST * .8, tilt=.2); return m, None


def boards(lod):
    """four surfboards stood up in the sand, a fire ring, a wet-suit rack"""
    m = M2()
    for i, (x, z, c, a) in enumerate(((-1.6, .2, '#e9d04a', .12), (-.7, 0, '#e8e6de', -.08), (.3, .25, '#d2553a', .1), (1.3, .05, '#3f8f9c', -.14))):
        n = (12, 7, 4)[lod]; t = np.linspace(0, 1, n); w = .29 * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .5; V = np.stack([np.stack([x + a * t * 2.2 + s * w, t * 2.25 - .25, z + .10 * t + d * 0 * t], 1) for s, d in ((-1, 0), (1, 0))], 1); C = np.tile(rgb(c), (n, 2, 1)); C[(t > .42) & (t < .5)] = WHITE; m.grid(V, C); m.grid(V + [0, 0, .06], C * .8, flip=True)
    return m, None


def mole(lod):
    """where the road ends: a stone mole seventy metres long, granite blocks with a coping, a rail of iron bollards, lamps, an anchor, benches that look over the water. Its zero the road's middle at the line, the way on −z."""
    m, g = M2(), M2(); R = np.random.default_rng(6); G1, G2 = rgb('#8f8d86'), rgb('#aaa79d'); w, L = 14., 70.; nx, nz = ((10, 26), (5, 13), (1, 1))[lod]
    for i in range(nx):
        for j in range(nz): x, z = -w + 2 * w * (i + .5) / nx, -.6 - L * (j + .5) / nz; m.box((x, -.09, z), (2 * w / nx - (.05 if lod < 2 else 0), .12, L / nz - (.05 if lod < 2 else 0)), mix(G1, G2, R.random()))
    m.box((0, -.2, -.6 - L / 2), (2 * w, .16, L), rgb('#5c5a54')); rows, k = (4, 26) if lod == 0 else (4, 9) if lod == 1 else (1, 1)
    for sg in (-1, 1):
        for r in range(rows):
            for j in range(k): z = -.6 - L * (j + .5 + .5 * (r % 2) * (rows > 1)) / k; z = max(z, -.6 - L + .5 * L / k); m.box((sg * (w - .2 + .16 * r), -.6 - 1.15 * r, z), (.9, 1.15, L / k - .05), mix(G1, WET, np.clip(.12 + .30 * r + .15 * R.random(), 0, .9)))
        m.box((sg * (w - .1), .14, -.6 - L / 2), (.9, .34, L), G2)
    for r in range(rows):
        q = max(1, k // 3)
        for i in range(q): m.box((-w + 2 * w * (i + .5) / q, -.6 - 1.15 * r, -.6 - L + .2 - .16 * r), (2 * w / q - .05, 1.15, .9), mix(G1, WET, np.clip(.12 + .30 * r + .15 * R.random(), 0, .9)))
    m.box((0, .14, -.6 - L + .1), (2 * w, .34, .9), G2)
    for sg in (-1, 1):
        for z in np.arange(-6, -L, -10.5): m.rod((sg * (w - 1.1), 0, z), (sg * (w - 1.1), .7, z), .19, WET, 8); m.rod((sg * (w - 1.1), .62, z), (sg * (w - 1.1), .78, z), .28, WET, 8)
        for z in (-14, -35, -56): m.rod((sg * (w - 1.6), 0, z), (sg * (w - 1.6), 4.2, z), .07, WET, 6); g.box((sg * (w - 1.6), 4.35, z), (.4, .42, .4), LIT); m.box((sg * (w - 1.6), 4.62, z), (.6, .1, .6), WET)
        for z in (-24, -45): m.box((sg * (w - 3.2), .46, z), (.5, .08, 1.9), WOOD); [m.box((sg * (w - 3.2), .22, z + d), (.44, .44, .12), WET) for d in (-.7, .7)]
    A = np.array([0, 0, -L + 8.]); m.box(A + [0, .3, 0], (3.2, .7, 2.2), G1); m.rod(A + [0, .6, 0], A + [0, 4.0, .3], .15, WET, 8); m.rod(A + [-1.1, 3.6, .3], A + [1.1, 3.6, .3], .11, WET, 6); t = np.linspace(-1.15, 1.15, 9); [m.rod(A + [1.7 * math.sin(p), 2.3 - 1.7 * math.cos(p), .1], A + [1.7 * math.sin(q), 2.3 - 1.7 * math.cos(q), .1], .15, WET, 6) for p, q in zip(t[:-1], t[1:])]      # the anchor
    for i in range(10): m.box((-w + 3 + .9 * (i % 5), .24 + .42 * (i // 5), -8.5 + .1 * R.random()), (.8, .4, .7), rgb(('#e2e0d6', '#d7a437', '#3f7089', '#b9533a')[i % 4]))
    return m, g


KIT = {'at_mole': mole, 'at_rorbu': lambda l: cabin(l, RED, 1), 'at_rorbuoc': lambda l: cabin(l, OCHRE, 2, 6.0, 8.4, 2.6, 2.3), 'at_rorbuhv': lambda l: cabin(l, CREAM, 3, 7.0, 10.4, 3.9, 2.7), 'at_landing': landing, 'at_quay': quay, 'at_trawler': wreck, 'at_boards': boards}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l in range(3):
            m, g = f(l); A[k + (f'-lod{l}' if l else '')] = m.out()
            if g is not None and g.P and l == 0: A[k + '-glow'] = f(1)[1].out()
        print(k, [A[k + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    p = os.path.join(ROOT, 'models/atlantic/village.json'); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'tools/atlantic/kit3.py', 'assets': A}, open(p, 'w'), separators=(',', ':')); import gzip; print(os.path.getsize(p) // 1024, 'KB', len(gzip.compress(open(p, 'rb').read(), 9, mtime=0)) // 1024, 'zipped')
