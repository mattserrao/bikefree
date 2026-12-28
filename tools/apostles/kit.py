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


KIT = {'ap_reeds': reeds, 'ap_lookout': lookout, 'ap_jetty': jetty, 'ap_anchor': anchor, 'ap_echidna': echidna, 'ap_boat': boat}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l in (0, 1, 2): A[k + ('', '-lod1', '-lod2')[l]] = f(l).out()
        print(k, [A[k + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    C = json.load(open(os.path.join(ROOT, 'models/chapmans/coast.json')))['assets']      # (the whale that leaps at Chapman's Peak: tools/chapmans/kit.py)
    for q in ('', '-lod1', '-lod2'): A['ap_leaper' + q] = {**C['cp_whale' + q], 'position': base64.b64encode((np.frombuffer(base64.b64decode(C['cp_whale' + q]['position']), np.int16) * (SCALE // 50)).astype(np.int16).tobytes()).decode()}
    d = os.path.join(ROOT, 'models/apostles'); os.makedirs(d, exist_ok=True); t = json.dumps({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'The Twelve Apostles — tools/apostles/kit.py', 'assets': A}, separators=(',', ':')); open(os.path.join(d, 'coast.json'), 'w').write(t); print(len(t) // 1024, 'KB,', len(gzip.compress(t.encode(), 6, mtime=0)) // 1024, 'KB zipped')
