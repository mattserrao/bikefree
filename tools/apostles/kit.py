#!/usr/bin/env python3
"""The Twelve Apostles' own models, made in numpy, three levels each: the look-out, the jetty, the anchor, the echidna, the boat (the rock is rock_kit.py's).
    python3 tools/apostles/kit.py      → models/apostles/coast.json ("bikefree-scenery-1", as js/world/toolbox/city/kit-loader.js reads it)
"""
import base64, gzip, json, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SCALE = 100
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); mix = lambda a, b, k: a + (b - a) * k; st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
PALE, GOLD, OCHRE, BROWN, SOIL, WET, TURF, WOOD, WOOD2, STEEL = map(rgb, ('#e2c898', '#cfa468', '#b98548', '#8f6438', '#a8623a', '#5f5140', '#8a8f52', '#8f8069', '#75675a', '#6b6f70'))


class Mesh:
    def __init__(s): s.P, s.N, s.C = [], [], []
    def tri(s, p, n, c): s.P.append(np.asarray(p, float).reshape(-1, 3)); s.N.append(np.asarray(n, float).reshape(-1, 3)); s.C.append(np.asarray(c, float).reshape(-1, 3))
    def grid(s, V, C, wrap=False, flip=False):
        """A sheet of points V[j, i] with colours C[j, i], its light smooth over the sheet."""
        W = np.concatenate([V, V[:, :1]], 1) if wrap else V; K = np.concatenate([C, C[:, :1]], 1) if wrap else C
        du = np.roll(V, -1, 1) - np.roll(V, 1, 1) if wrap else np.gradient(V, axis=1); n = np.cross(du, np.gradient(V, axis=0)); n = n if flip else -n; n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; n = np.concatenate([n, n[:, :1]], 1) if wrap else n
        a, b, c, d = np.s_[:-1, :-1], np.s_[:-1, 1:], np.s_[1:, 1:], np.s_[1:, :-1]; o = (a, b, c, a, c, d) if flip else (a, c, b, a, d, c); q = lambda A: np.stack([A[k].reshape(-1, 3) for k in o], 1).reshape(-1, 3); s.tri(q(W), q(n), q(K))
    def box(s, c, size, col, yaw=0, tilt=0):
        w, h, d = np.array(size) / 2; ca, sa, ct, sn = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt); T = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) @ np.array([[ct, -sn, 0], [sn, ct, 0], [0, 0, 1]])
        for ax in range(3):
            for sg in (-1, 1):
                n = np.zeros(3); n[ax] = sg; u, v = np.roll(np.eye(3), 1, 0)[ax] if 0 else np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]; H = np.array([w, h, d]); f = [n * H + (i * u + j * v) * H for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = f if sg > 0 else f[::-1]
                p = [T @ q + np.array(c, float) for q in f]; s.tri([p[0], p[1], p[2], p[0], p[2], p[3]], [T @ n] * 6, [col] * 6)
    def rod(s, a, b, r, col, n=6, r2=None):
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, [0, 1, .01] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); r2 = r if r2 is None else r2
        t = np.linspace(0, math.tau, n, endpoint=False); ring = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v; V = np.stack([a + ring * r, b + ring * r2]); s.sweep(V, np.tile(col, (2, n, 1)), ring)
    def sweep(s, V, C, ring): n = np.stack([ring, ring]); W, K, N = (np.concatenate([A, A[:, :1]], 1) for A in (V, C, n)); o = (np.s_[:-1, :-1], np.s_[1:, 1:], np.s_[:-1, 1:], np.s_[:-1, :-1], np.s_[1:, :-1], np.s_[1:, 1:]); q = lambda A: np.stack([A[k].reshape(-1, 3) for k in o], 1).reshape(-1, 3); s.tri(q(W)[:, :], q(N), q(K))
    def out(s):
        P, N, C = np.concatenate(s.P), np.concatenate(s.N), np.concatenate(s.C); t = P.reshape(-1, 3, 3); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); keep = np.linalg.norm(f, axis=1) > 1e-6; bad = (f * N.reshape(-1, 3, 3).mean(1)).sum(1) < 0      # (each face the way its light says)
        for A in (P, N, C): B = A.reshape(-1, 3, 3); B[bad] = B[bad][:, [0, 2, 1]]
        P, N, C = (A.reshape(-1, 3, 3)[keep].reshape(-1, 3) for A in (P, N, C)); b = lambda a: base64.b64encode(a.tobytes()).decode(); assert abs(P).max() * SCALE < 32767, abs(P).max()
        return {'position': b(np.round(P * SCALE).astype(np.int16)), 'normal': b(np.round(N * 127).clip(-127, 127).astype(np.int8)), 'color': b(np.round(C).clip(0, 255).astype(np.uint8)), 'triangles': len(P) // 3}


def lookout(lod):
    """A timber deck out over the slope, a path of boards to it. Its front (−z) to the road; the ground may fall 6 m under it. The path's end goes down into the turf."""
    M = Mesh(); R = np.random.default_rng(3); pl = lambda: mix(WOOD, WOOD2, R.uniform(0, .8)); rise = lambda z: max(0, .4 - z) * .085 - 1.15 * float(st(-6.5, -11, z)); n = (22, 11, 3)[lod]
    for i in range(n): M.box((0, .32, 1 + 7 * (i + .5) / n), (9, .08, 7 / n - (.04 if lod < 2 else 0)), pl())
    k = (24, 12, 6)[lod]
    for i in range(k): M.box((0, .24 + rise(1 - 12 * (i + .5) / k), 1 - 12 * (i + .5) / k), (2.2, .07, 12 / k - (.05 if lod < 2 else 0)), pl())
    for x in (-4.3, -1.4, 1.4, 4.3):
        for z in (1.4, 4.4, 7.6): M.box((x, -3, z), (.22, 6.6, .22), WOOD2)
    post = lambda x, z: M.box((x, .95 + rise(z), z), (.11, 1.25, .11), WOOD2)
    if lod < 2:
        for x in np.linspace(-4.4, 4.4, 7): post(x, 7.9)
        for z in np.linspace(1.2, 7.9, 5)[:-1]: post(-4.4, z); post(4.4, z)
        for z in np.linspace(-9, .6, 5): post(-1.1, z); post(1.1, z)
    for y, h in ((1.52, .10), (1.08, .05), (.72, .05))[:3 if lod < 2 else 1]:
        M.box((0, y, 7.9), (8.9, h, .13), WOOD); [M.box((sx * 4.4, y, 4.5), (.13, h, 6.8), WOOD) for sx in (-1, 1)]; [M.box((sx * 2.75, y, 1.1), (3.3, h, .13), WOOD) for sx in (-1, 1)]; [M.rod((sx * 1.1, y, .7), (sx * 1.1, y + rise(-9.1), -9.1), h * .55, WOOD, 4) for sx in (-1, 1)]
    M.box((2.9, .78, 5.6), (2.2, .09, .5), WOOD); [M.box((2.9 + d, .55, 5.6), (.1, .45, .4), WOOD2) for d in (-.8, .8)]; M.box((-3.1, 1.15, 7.2), (1.3, .06, .75), rgb('#3f6a7a'), 0, .0); M.box((-3.1, .75, 7.2), (.12, .8, .12), WOOD2); return M


def jetty(lod, L=74):
    """Port Campbell's jetty: a deck on piles, its bent end, a small crane. Shore end at −z; y 0 is the sea."""
    M = Mesh(); n = (37, 18, 4)[lod]; R = np.random.default_rng(6); Y = 3.4
    for i in range(n): M.box((0, Y, -L / 2 + L * (i + .5) / n), (4.4, .22, L / n - (.05 if lod < 2 else 0)), mix(WOOD, WOOD2, R.uniform(0, .9)))
    for i in range(9): M.box((5.2, Y, L / 2 - 4.4 + 0.0 * i), (6.2, .22, 8.2), WOOD) if i == 0 else None
    for z in np.linspace(-L / 2 + 2, L / 2 - 1, (12, 12, 5)[lod]):
        for x in (-1.9, 1.9): M.rod((x, -4, z), (x, Y, z), .2, mix(WOOD2, WET, .4), (7, 5, 4)[lod])
        if lod < 2: M.box((0, Y - .4, z), (4.6, .3, .3), WOOD2); M.rod((-1.9, .8, z), (1.9, Y - .5, z), .09, WOOD2, 4)
    for x, z in ((8, L / 2 - 1), (8, L / 2 - 8), (3, L / 2 - 8)): M.rod((x, -4, z), (x, Y + .6, z), .22, WOOD2, 6)
    for sx in (-2.1, 2.1):
        M.box((sx, Y + 1.05, -4), (.1, .1, L - 10), WOOD)
        if lod < 2: [M.box((sx, Y + .55, z), (.1, 1.05, .1), WOOD2) for z in np.arange(-L / 2 + 1.5, L / 2 - 8, 3.2)]
    M.rod((6, Y, L / 2 - 4), (6, Y + 4.2, L / 2 - 4), .16, rgb('#d9a32e'), 6); M.rod((6, Y + 4.1, L / 2 - 4), (9.4, Y + 4.9, L / 2 - 3), .12, rgb('#d9a32e'), 5); M.rod((9.4, Y + 4.9, L / 2 - 3), (9.4, Y + 1.8, L / 2 - 3), .03, STEEL, 3); return M


def anchor(lod):
    """A wreck's anchor, rust red, on a low wall of limestone."""
    M = Mesh(); s = (9, 6, 4)[lod]; I = rgb('#7a4630'); D = rgb('#5e3526')
    for i in range(5): M.box((-1.5 + i * .75, .3, 0), (.72, .62 + .06 * (i % 2), 1.5), mix(PALE, OCHRE, .2 + .15 * (i % 3)))
    a, b = np.array((-1.5, .75, -.1)), np.array((1.3, 3.5, .1)); M.rod(a, b, .15, I, s, .12); d = (b - a) / np.linalg.norm(b - a); q = b - d * .5; M.rod(q + np.array((-.9, .85, .3)), q + np.array((.9, -.85, -.3)), .09, D, s)
    arc = [a + np.array((-d[1], d[0], 0)) * math.sin(t) * 1.35 + d * (1 - math.cos(t)) * 1.15 for t in np.linspace(-1.2, 1.2, (11, 7, 4)[lod])]; [M.rod(p, r, .13, I, s) for p, r in zip(arc, arc[1:])]
    for e in (0, -1): M.box(arc[e], (.5, .55, .12), D, .3, .8)
    ring = [b + np.array((math.cos(t) * .28, math.sin(t) * .28 + .2, 0)) for t in np.linspace(0, 6.283, (13, 8, 5)[lod])]; [M.rod(p, r, .05, D, 4) for p, r in zip(ring, ring[1:])]; return M


def boat(lod):
    """A small crayfish boat at its mooring: a full bow, the wheelhouse forward, pots on the deck. Bow at −z; y 0 is the water."""
    M = Mesh(); n = (9, 7, 5)[lod]; z = np.linspace(-4.6, 4.2, n); w = 1.55 * np.sqrt(np.clip(1 - (np.maximum(0, -(z + .6)) / 4.05) ** 2, .0, 1)); top = 1.05 + .55 * st(1, -4.6, z)
    for sg in (-1, 1): V = np.stack([np.stack([sg * w * k, np.full(n, y) if y < .4 else top, z], 1) for k, y in ((.55, -.5), (.9, .15), (1, 9))]); M.grid(V, np.stack([np.tile(c, (n, 1)) for c in (rgb('#8a2f26'), rgb('#e9e4d6'), rgb('#f2eee2'))]), flip=sg < 0)
    M.grid(np.stack([np.stack([sg * w, top - .12, z], 1) for sg in (-1, 0, 1)]), np.tile(rgb('#9a8f78'), (3, n, 1))); M.box((0, .4, 4.2), (3.05, 1.3, .1), rgb('#2f6f8a')); M.box((0, 1.95, -1.1), (1.9, 1.9, 2), rgb('#f2eee2')); M.box((0, 2.2, -1.1), (1.96, .6, 1.6), rgb('#26323a')); M.box((0, 2.95, -1.05), (2.2, .1, 2.4), rgb('#2f6f8a')); M.rod((0, 3, -.6), (0, 5.2, -.6), .05, STEEL, 4)
    [M.box((x, 1.2, q), (.8, .45, .8), rgb(c)) for x, q, c in ((-.7, 2, '#c98a3a'), (.3, 2.6, '#8a7a52'), (-.5, 3.1, '#c98a3a'), (.8, 1.5, '#8a7a52'))]; return M


def ball(M, c, r, col, n=10, f=None):
    a, t = np.meshgrid(np.linspace(0, math.tau, n, endpoint=False), np.linspace(-math.pi / 2, math.pi / 2, max(4, n // 2 + 1))); V = np.stack([np.cos(a) * np.cos(t), np.sin(t), np.sin(a) * np.cos(t)], 2) * np.array(r) + np.array(c); C = np.tile(col, (*a.shape, 1)); M.grid(V, C if f is None else f(V, C), wrap=True)


def echidna(lod):
    M = Mesh(); R = np.random.default_rng(2); ball(M, (0, .17, 0), (.17, .16, .26), rgb('#4a3526'), (10, 7, 5)[lod]); ball(M, (0, .13, -.27), (.06, .06, .09), rgb('#5a4230'), 6); M.rod((0, .12, -.32), (0, .09, -.47), .02, rgb('#2a2220'), 4, .012)
    for _ in range((130, 50, 0)[lod]):
        a, b = R.uniform(-.2, math.pi + .2), R.uniform(-1.1, 1.3); n = np.array((math.cos(a) * math.cos(b), max(.05, math.sin(a) * math.cos(b)), math.sin(b))); p = np.array((0, .17, 0)) + n * np.array((.16, .15, .25)); M.rod(p, p + (n + np.array((0, .1, .5))) * .10, .012, mix(rgb('#e8d2a0'), rgb('#3a2a20'), R.random() * .6), 3, .002)
    for x in (-.12, .12):
        for z in (-.14, .15): M.box((x, .04, z), (.07, .08, .11), rgb('#3a2a20'))
    return M


def reeds(lod):
    """A clump of reed at the marsh's edge, 3 m across: bent stems, brown heads."""
    M = Mesh(); R = np.random.default_rng(7); G1, G2, HD = map(rgb, ('#6f7a3c', '#a9a05e', '#7a5a38'))
    for _ in range((64, 30, 14)[lod]):
        a, r, h, b = R.uniform(0, 6.28), 1.6 * math.sqrt(R.random()), R.uniform(1.3, 2.5), R.uniform(.1, .5); p = np.array((math.cos(a) * r, -.5, math.sin(a) * r)); q = p + (b * .4, h * .6 + .5, b * .1); e = p + (b * 1.3, h + .5, b * .3); c = mix(G1, G2, R.random()); w = (.022, .035, .06)[lod]; M.rod(p, q, w, c * .8, 3); M.rod(q, e, w, c, 3, w * .4)
        if lod < 2 and R.random() < .6: M.rod(e, e + (.08, .26, .02), .05, HD, 4, .015)
    return M


def bent(lod, L=6.0):
    """One bay of the timber bridge's side, 6 m along z, its face to +x: rail, kerb beam, the deck's edge, a raking pile with its braces down into the river. y 0 is the road."""
    M = Mesh(); W1, W2 = rgb('#8d7a60'), rgb('#6d5c48')
    for y, h, d in ((1.12, .16, .12), (.66, .12, .07)): M.box((0, y, 0), (d, h, L + .02), W1)
    for z in ((-3, -1, 1) if lod < 2 else (-3,)): M.box((0, .5, z), (.15, 1.35, .15), W2)
    M.box((.05, -.10, 0), (.34, .30, L + .02), W1); M.box((.10, -.95, 0), (.22, 1.35, L + .02), W2)
    for z in (-2.2, 1.0): M.rod((.25, -1.4, z), (1.5, -16, z), .27, W2 * .9, (8, 6, 4)[lod], .32)
    if lod < 2: M.rod((.45, -3, -2.2), (1.0, -9.5, 1.0), .13, W2, 5); M.rod((.45, -3, 1.0), (1.0, -9.5, -2.2), .13, W2, 5); M.box((.45, -2.6, -.6), (.24, .28, 4.4), W2)
    return M


def stair(lod, H=44.):
    """Gibson Steps: flights cut and timbered back and forth down the cliff's face, a landing at every turn. The wall behind it is at −z, y 0 the beach, H the top."""
    M = Mesh(); W1, W2, ST_ = rgb('#a08a68'), rgb('#7a6850'), rgb('#e0c79a'); n = 6; run = 17.; up = H / n
    for i in range(n):
        s = 1 if i % 2 else -1; y0, y1 = i * up, (i + 1) * up; k = (22, 11, 4)[lod]; z = 2.2 + .5 * (n - i)
        for j in range(k): u = (j + .5) / k; M.box((s * (u - .5) * run * -1, y0 + up * u, z), (run / k * 1.1, .26, 3.2), mix(W1, ST_, .3 * (j % 2)))
        for e in (-1.6, 1.6): M.rod((s * .5 * run, y0 + 1.35, z + e), (-s * .5 * run, y1 + 1.35, z + e), .13, W1, 4); M.rod((s * .5 * run, y0 - .2, z + e), (-s * .5 * run, y1 - .2, z + e), .30, W2, 4)
        if lod < 2: [M.box((s * (u - .5) * run * -1, y0 + up * u + .55, z + 1.6), (.16, 1.4, .16), W1) for u in np.linspace(.04, .96, 8)]
        M.box((-s * (run * .5 + 1.2), y1 - .05, z - .3), (4.0, .34, 4.6), W1)
        for x in (-s * (run * .5 + .2), -s * (run * .5 + 2.9)): M.rod((x, y1, z + 1.0), (x, y1 - up * 1.02 - 1, z + 1.2), .26, W2, 5)
        for q in (1.15, .65)[:2 - (lod > 0)]: M.box((-s * (run * .5 + 1.2), y1 + q, z + 1.9), (4.0, .16, .16), W1)
    return M


def wreck(lod):
    """The Loch Ard, driven on the rocks in 1878: an iron clipper on her side, her back broken, frames showing where the plates are gone, one mast down. Bow at −z, y 0 the sea."""
    M = Mesh(); H1, H2, RUST, DECK, SPAR, WHITE = map(rgb, ('#3a332e', '#54443a', '#8a4a2a', '#8c7c62', '#8a7658', '#d9d0ba')); R = np.random.default_rng(1878); n, m = ((110, 19), (44, 15), (16, 10))[lod]; heel = .30
    sec = lambda t: (5.7 * max(0., 1 - abs(2 * t - 1.06) ** 3.4) ** .55 + .15, 8.6 + 2.6 * abs(2 * t - 1) ** 2.2)      # (half her width, her depth)
    def half(t0, t1, off, yaw, trim, drop):
        T = np.linspace(t0, t1, max(4, int(n * (t1 - t0)))); ca, sa = math.cos(yaw), math.sin(yaw)
        def put(x, y, z): X = x * math.cos(heel) - y * math.sin(heel); Y = x * math.sin(heel) + y * math.cos(heel) - drop + (z - off) * trim; return (X * ca + (z - off) * sa, Y, -X * sa + (z - off) * ca + off)
        for sg in (-1, 1):
            V, C = [], []
            for a in np.linspace(0, 1, m):
                rowv, rowc = [], []
                for t in T:
                    w, d = sec(t); bow, tail = max(0., (.17 - t) / .17), max(0., (t - .86) / .14); x = sg * w * math.sin(min(1, a * 1.12) * math.pi / 2) ** .62; keel = -d * .42 + 5.2 * bow ** 2.2 + 5.6 * tail ** 1.6; y = keel + (d * .58 - keel) * a ** 1.35; rowv.append(put(x, y, (t - .5) * 72 - 7.5 * bow * a ** 1.3 + 4.5 * tail * a))
                    k = .5 + .5 * math.sin(t * 41 + a * 9) * math.sin(t * 17 - a * 5); port = .60 < a < .80; c = mix(mix(H1, H2, k), RUST, float(st(.35, .9, k * (1.25 - a * .5)))); c = mix(WHITE, RUST, float(st(.55, .95, k)) * .8) if port else c; c = H1 * .6 if .64 < a < .76 and math.sin(t * 150) > .35 else c; rowc.append(c if a < .95 else mix(RUST, DECK, .5))
                V.append(rowv); C.append(rowc)
            V, C = np.array(V), np.array(C); M.grid(V, C, flip=sg < 0); M.grid(V - np.array([0, .12, 0]), C * .55, flip=sg > 0)
        D = np.array([[put(sg * sec(t)[0] * .985, sec(t)[1] * .46, (t - .5) * 72) for t in T] for sg in (-1, 0, 1)]); M.grid(D, np.tile(DECK * .8, (3, len(T), 1)))
        return put
    p1 = half(.02, .56, -6., .10, .035, .4); p2 = half(.66, .985, 14., -.34, -.05, 2.2)
    for t in np.linspace(.555, .665, (7, 5, 3)[lod]):      # (her ribs across the break)
        w, d = sec(t)
        for sg in (-1, 1): Q = [p1(sg * w * math.sin(a * math.pi / 2) ** .62, -d * .42 + d * (a ** 1.35) * R.uniform(.55, 1.0), (t - .5) * 72) for a in np.linspace(.12, 1, 6)]; [M.rod(a, b, .17, RUST, 4) for a, b in zip(Q, Q[1:])]
    a = np.array(p1(0, 4.2, -15.)); b = np.array(p1(1.5, 34., -13.)); M.rod(a, b, .55, SPAR, (8, 6, 4)[lod], .30); d = (b - a) / np.linalg.norm(b - a); [M.rod(a + d * h + (-r, -r * .26, -r * .3), a + d * h + (r, r * .34, r * .3), .26, SPAR, 5, .18) for h, r in ((11, 9.), (19, 7.2), (26, 5.2))]; q = np.array(p1(0, 4.2, -30.)); M.rod(q, q + d * 17, .50, SPAR, 6, .40)
    a = np.array(p1(1., 4.2, 0.)); M.rod(a, a + (15., -1.6, 9.), .38, SPAR, 6, .22); M.rod(np.array(p2(0, 4., 20.)), np.array(p2(.4, 10.5, 20.5)), .36, SPAR, 6, .33); M.rod(np.array(p1(0, 4.4, -34.)), np.array(p1(0, 9.4, -56.)), .42, SPAR, 5, .12)
    if lod < 2:
        for e in ((-6, 2), (5, -3), (7, 9)): M.rod(b * .92, p1(e[0] * .85, 4., e[1] - 12.), .035, rgb('#4a4238'), 3)
    for _ in range((26, 12, 4)[lod]): q, r = R.uniform(0, 6.28), R.uniform(9, 17); s = R.uniform(1.2, 3.4); M.box((math.cos(q) * r * .9, R.uniform(-.4, .5), math.sin(q) * r * 2.4), (s * 1.5, s, s * 1.2), mix(WET, OCHRE, R.uniform(0, .45)), R.uniform(0, 3), R.uniform(-.4, .4))
    return M


def marshwalk(lod, L=46.):
    """A boardwalk out over the marsh to a birdwatchers' hide, two rowing boats tied to it. −z to the road, y 0 the bank."""
    M = Mesh(); W1, W2, TIN, RED, BLUE = map(rgb, ('#b39d78', '#7d6b54', '#7f8f8a', '#b5432e', '#2f6f8a')); R = np.random.default_rng(4); n = (46, 20, 6)[lod]
    for i in range(n): M.box((0, .55, L * (i + .5) / n), (2.6, .12, L / n - (.06 if lod < 2 else 0)), mix(W1, W2, R.uniform(0, .55)))
    for z in np.arange(.4, L + .1, (2.3, 4.6, 11.5)[lod]):
        for x in (-1.25, 1.25): M.box((x, .2, z), (.16, 3.4 if x < 0 or lod > 1 else 2.2, .16), W2)
    for y in (1.72, 1.2): M.box((-1.25, y, L / 2), (.09, .13, L), W1)
    z = L + 2.8; M.box((0, .55, z), (7.4, .14, 5.8), W1); [M.box((x, 1.1, q), (.22, 5.2, .22), W2) for x in (-3.4, 3.4) for q in (z - 2.6, z + 2.6)]
    M.box((0, 1.35, z + 2.7), (7.0, 1.5, .14), W2); M.box((0, 3.1, z + 2.7), (7.0, .8, .14), W2); [M.box((x, 2.0, z + .6), (.14, 2.9, 4.2), W2) for x in (-3.4, 3.4)]
    for sg in (-1, 1): M.box((sg * 2.05, 4.15, z), (4.5, .12, 6.8), TIN, 0, -sg * .30)
    for (x, q), c, yaw in zip(((2.9, 18.), (3.1, 25.)), (RED, BLUE), (.12, -.2)):
        m = (10, 7, 5)[lod]; t = np.linspace(-2.2, 2.2, m); w = .80 * np.sqrt(np.clip(1 - (t / 2.35) ** 4, 0, 1)); ca, sa = math.cos(yaw), math.sin(yaw)
        for sg in (-1, 1): V = np.stack([np.stack([x + sg * w * k * ca + t * sa, np.full(m, y), q - sg * w * k * sa + t * ca], 1) for k, y in ((.5, -.95), (.9, -.70), (1., -.30))]); C = np.stack([np.tile(e, (m, 1)) for e in (c * .7, c, rgb('#efe8d6'))]); M.grid(V, C, flip=sg < 0); M.grid(V, C * .6, flip=sg > 0)
        [M.box((x + d * sa, -.52, q + d * ca), (1.45, .06, .32), W1, yaw) for d in (-.9, .6)]
    return M


def surfpost(lod):
    """The surf patrol's tower on the beach, its red and yellow flags, a rack of boards. −z to the road."""
    M = Mesh(); W1, W2, RED, YEL, WHITE = map(rgb, ('#e8e0cc', '#8a7a62', '#c8372c', '#f0bf2c', '#f4f1e8'))
    for x in (-1.5, 1.5):
        for z in (-1.5, 1.5): M.rod((x * 1.35, -1, z * 1.35), (x, 3.2, z), .13, W2, (6, 5, 4)[lod])
    M.box((0, 3.2, 0), (4.2, .18, 4.2), W2); M.box((0, 4.35, .3), (2.9, 2.1, 2.6), YEL); M.box((0, 4.75, .3), (2.96, .75, 2.66), rgb('#26323a')); M.box((0, 5.6, .2), (4.2, .18, 4.0), RED); M.box((0, 3.75, -1.04), (2.7, .5, .06), RED)
    for x in (-2.05, 2.05): M.box((x, 4.1, 0), (.08, .10, 4.1), WHITE)
    for i in range((9, 5, 0)[lod]): u = i / 8; M.box((0, 3.1 * (1 - u) + .05, -2.2 - 2.2 * u), (1.1, .08, .30), W1)
    for x in (-9., 9.5): M.rod((x, -.5, 1), (x, 4.6, 1), .05, WHITE, 5); M.box((x + .95, 4.15, 1), (1.8, .5, .04), RED); M.box((x + .95, 3.65, 1), (1.8, .5, .04), YEL)
    for i, c in enumerate(('#2f86a8', '#f2f0e6', '#e0672e', '#f0bf2c', '#5aa08a', '#c8372c')):
        x = 4.2 + i * .75; m = (9, 6, 4)[lod]; y = np.linspace(-.2, 2.35, m); w = .29 * np.sqrt(np.clip(1 - ((y - 1.05) / 1.32) ** 4, 0, 1)); V = np.stack([np.stack([x + e * w, y, -.6 + .22 * y], 1) for e in (-1, 0, 1)]); C = np.tile(rgb(c), (3, m, 1)); M.grid(V, C); M.grid(V + np.array([0, 0, .07]), C, flip=True)
    M.box((6.1, 1.35, -.18), (5.2, .10, .10), W2); [M.box((x, .6, -.12), (.12, 1.9, .12), W2) for x in (3.6, 8.6)]; return M


FONT = {'H': '10001 10001 10001 11111 10001 10001 10001', 'O': '01110 10001 10001 10001 10001 10001 01110', 'T': '11111 00100 00100 00100 00100 00100 00100', 'E': '11111 10000 10000 11110 10000 10000 11111', 'L': '10000 10000 10000 10000 10000 10000 11111'}


def pub(q):
    """the southern kit's pub (tools/blender/southern) with HOTEL on its yellow board"""
    A = json.load(open(os.path.join(ROOT, 'models/southern/apostles.json'))); k = A['positionScale'] if 'positionScale' in A else 100; A = A['assets']['au_pub' + q]; g = lambda n, t: np.frombuffer(base64.b64decode(A[n]), t).reshape(-1, 3); M = Mesh(); px = .072; x = 5 * 6 * px / 2
    for ch in 'HOTEL':
        for j, row in enumerate(FONT[ch].split()):
            for i, on in enumerate(row):
                if on == '1': M.box((x - (i + .5) * px, 3.30 + (3 - j) * px, -7.17), (px * 1.04, px * 1.04, .05), rgb('#3a2418'))
        x -= 6 * px
    for sg in (-1, 1):      # (windows in its two bare ends)
        for z in (-1.4, 4.2):
            for y in (2.0, 5.4): e = 10.02; M.box((sg * e, y, z), (.10, 1.75, 1.15), rgb('#efe9da')); M.box((sg * (e + .04), y, z), (.10, 1.5, .90), rgb('#2b3640')); M.box((sg * (e + .08), y, z), (.06, .08, .92), rgb('#efe9da')); M.box((sg * (e + .08), y, z), (.06, 1.5, .07), rgb('#efe9da'))
    B = M.out(); d = lambda n, t: base64.b64decode(B[n]); P = np.round(g('position', np.int16) * (SCALE / k)).astype(np.int16); return {**A, 'position': base64.b64encode(P.tobytes() + d('position', 0)).decode(), 'normal': base64.b64encode(g('normal', np.int8).tobytes() + d('normal', 0)).decode(), 'color': base64.b64encode(g('color', np.uint8).tobytes() + d('color', 0)).decode(), 'triangles': A['triangles'] + B['triangles']}


KIT = {'ap_marshwalk': marshwalk, 'ap_surfpost': surfpost, 'ap_bent': bent, 'ap_stair': stair, 'ap_wreck': wreck, 'ap_reeds': reeds, 'ap_lookout': lookout, 'ap_jetty': jetty, 'ap_anchor': anchor, 'ap_echidna': echidna, 'ap_boat': boat}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l in (0, 1, 2): A[k + ('', '-lod1', '-lod2')[l]] = f(l).out()
        print(k, [A[k + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    C = json.load(open(os.path.join(ROOT, 'models/chapmans/coast.json')))['assets']      # (the whale that leaps at Chapman's Peak: tools/chapmans/kit.py)
    for q in ('', '-lod1', '-lod2'): A['ap_leaper' + q] = {**C['cp_whale' + q], 'position': base64.b64encode((np.frombuffer(base64.b64decode(C['cp_whale' + q]['position']), np.int16) * (SCALE // 50)).astype(np.int16).tobytes()).decode()}
    for q in ('', '-lod1', '-lod2'): A['ap_pub' + q] = pub(q)
    d = os.path.join(ROOT, 'models/apostles'); os.makedirs(d, exist_ok=True); t = json.dumps({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'The Twelve Apostles — tools/apostles/kit.py', 'assets': A}, separators=(',', ':')); open(os.path.join(d, 'coast.json'), 'w').write(t); print(len(t) // 1024, 'KB,', len(gzip.compress(t.encode(), 6, mtime=0)) // 1024, 'KB zipped')
