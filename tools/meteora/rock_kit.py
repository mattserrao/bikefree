#!/usr/bin/env python3
"""[meteora treatment, 25 Dec 2026] The rock towers of Meteora and the monasteries on them, in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, metres, a model's front −z).
A tower is one closed smooth skin: its own plan and outline, a few deep clefts that run its height, shallow runnels, soft long beds, a rounded head with holm oak in the hollows; never blocks. Its surface: js/engine/weathered-rock.js.
A monastery is built to its tower's edge: walls that go on from the cliff, galleries of timber hung over the drop, tiled roofs, an eight-sided dome, cypresses, a winch house.
  python3 tools/meteora/rock_kit.py [--look out.jpg]      → models/meteora/rock.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SCALE = 50
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
GREY, WARM, PALE, DARK, TURF, OAK, OAK2 = (rgb(q) for q in ('#968d80', '#a8967c', '#b8ab97', '#5d5a58', '#8a8250', '#46522b', '#59612f'))

# a, b: half its width and depth (x, z); h: how high it stands over the ground (18 m more go into it); out: its outline [(share of the height, share of its width)]; p: round 2 … square 4;
# cuts: clefts [(degrees round, 0 = front; how deep m; how wide degrees; from which share of the height; to which)]; knobs: separate heads [(x, z, r, more height)]; flat: how flat the head is
SHAPES = {
    'a': dict(a=30, b=25, h=118, p=2.5, seed=3, lean=(3, -2), out=((0, 1.22), (.10, 1.06), (.30, .98), (.52, 1.05), (.74, 1.02), (.88, .90), (.96, .70), (1, .40)), cuts=((-34, 9, 16, .10, 1), (52, 6, 12, .34, 1), (150, 8, 18, 0, .9), (-120, 6, 14, .2, 1))),
    'b': dict(a=15, b=14, h=104, p=2.1, seed=8, lean=(-4, 2), out=((0, 1.5), (.08, 1.12), (.22, .92), (.36, .84), (.55, .98), (.74, 1.10), (.88, 1.02), (.96, .78), (1, .42)), cuts=((20, 3.6, 18, .3, 1), (-70, 3, 16, .05, .7), (130, 4, 20, .2, 1))),
    'c': dict(a=46, b=30, h=92, p=3.0, seed=13, lean=(2, 3), out=((0, 1.16), (.14, 1.04), (.36, 1.0), (.62, 1.03), (.82, .97), (.93, .84), (1, .58)), cuts=((-18, 12, 11, .0, 1), (30, 8, 10, .2, 1), (-58, 7, 12, .3, 1), (80, 9, 14, 0, 1), (170, 10, 20, 0, 1), (-140, 8, 14, .1, 1))),
    'd': dict(a=20, b=17, h=72, p=2.4, seed=21, lean=(5, 0), out=((0, 1.35), (.12, 1.10), (.32, 1.0), (.55, 1.08), (.78, 1.06), (.90, .88), (1, .46)), cuts=((8, 5, 16, .2, 1), (95, 4, 16, 0, .8), (-110, 5, 18, .1, 1))),
    'e': dict(a=62, b=34, h=132, p=3.2, seed=34, lean=(-3, 2), out=((0, 1.12), (.12, 1.03), (.40, 1.0), (.66, 1.02), (.86, .94), (.95, .78), (1, .50)), cuts=((-40, 14, 9, 0, 1), (-8, 10, 8, .25, 1), (24, 16, 10, .08, 1), (58, 9, 10, .3, 1), (110, 12, 14, 0, 1), (-160, 12, 14, 0, 1), (-88, 10, 12, .1, 1))),
    'f': dict(a=11, b=10, h=62, p=2.0, seed=43, lean=(-3, -3), out=((0, 1.6), (.10, 1.14), (.26, .86), (.44, .80), (.62, 1.02), (.80, 1.16), (.92, .96), (1, .48)), cuts=((40, 2.4, 22, .3, 1), (-100, 2.6, 22, .1, .9))),
    # the gate: great uneven bellies and hollows, one cleft you could walk into, others that peter out, a lip that hangs over the road
    'g': dict(a=46, b=25, h=98, p=2.5, seed=71, lobe=1.9, plain=.35, lean=(4, -5), out=((0, 1.10), (.08, .96), (.20, .92), (.36, 1.08), (.52, 1.16), (.66, 1.05), (.80, 1.0), (.92, .80), (1, .46)), cuts=((-46, 7, 30, .0, .55), (-14, 15, 13, .0, 1), (17, 5, 34, .38, 1), (48, 11, 17, .16, 1), (140, 9, 20, 0, 1), (-120, 10, 18, .1, 1))),
    # the monks' own: broad heads to build on
    'megalo': dict(a=66, b=44, h=190, p=3.0, seed=55, lean=(0, 0), flat=1, out=((0, 1.20), (.10, 1.05), (.34, .97), (.60, 1.00), (.84, 1.03), (.96, 1.0), (1, .95)), cuts=((-30, 13, 9, 0, .80), (12, 9, 8, .2, .76), (44, 14, 10, 0, .82), (100, 10, 14, 0, .8), (-95, 12, 12, 0, .8), (175, 12, 16, 0, .8))),
    'finger': dict(a=31, b=28, h=170, p=2.6, seed=67, lean=(0, 0), flat=1, out=((0, 1.42), (.08, 1.14), (.24, .94), (.44, .86), (.64, .92), (.84, 1.03), (.96, 1.02), (1, .95)), cuts=((-24, 7, 13, .06, .80), (36, 6, 12, .28, .78), (120, 6, 16, 0, .8), (-120, 7, 16, .1, .8))),
}


def noise(x, y, cell, seed):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); i, j = np.floor(x / cell), np.floor(y / cell); f, g = x / cell - i, y / cell - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    def h(a, b): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + seed * 1442695041) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def skin(q, nu, nv):
    """The tower's skin: points (nv + 1, nu, 3), colours. u goes round (0 = front, −z), rows go up."""
    a, b, H, sd = q['a'], q['b'], q['h'], q['seed']; p = q['p']; flat = q.get('flat'); th = np.arange(nu) / nu * math.tau
    v = np.r_[np.linspace(0, .80, nv - max(5, nv // 3) + 1)[:-1], np.linspace(.80, 1, max(5, nv // 3) + 1)] if not flat else np.linspace(0, 1, nv + 1); T, V = np.meshgrid(th, v); s, c = np.sin(T), np.cos(T); r0 = (np.abs(s / a) ** p + np.abs(c / b) ** p) ** (-1 / p); rm = (a + b) / 2; run = T * rm
    hs, ws = np.array(q['out'], float).T; w = np.interp(V, hs, ws); w = sum(np.interp(np.clip(V + d, 0, 1), hs, ws) for d in (-.03, -.015, 0, .015, .03)) / 5 if not flat else w      # (its outline without corners)
    hang = np.cos(T * 2 + sd) * .5 + np.cos(T * 3 + sd * 2.3) * .5      # (each side bulges at heights of its own)
    r = r0 * w * (1 + .055 * hang * np.sin(V * 7 + sd + T)) ; z = V * H
    ring = lambda cell, hc, k: sum(noise(np.cos(T + o) * rm + 500, np.sin(T + o) * rm + z / hc * cell + 900, cell, sd + k) for o in (0,))      # (no seam where the ring closes)
    lb = q.get('lobe', 1); r = r + ring(rm * .9, 60, 1) * rm * .10 * lb + ring(rm * .42, 90 / lb ** 1.5, 2) * rm * .045 * lb
    cut = np.zeros_like(r)
    for g, dp, wd, lo, hi in q['cuts']:
        g0 = math.radians(g) + .16 * np.sin(V * 5 + g) + .05 * noise(V * 100, 0 * V, 18, sd + int(abs(g))); d = (T - g0 + math.pi) % math.tau - math.pi; k = np.exp(-np.abs(d / math.radians(wd) * 1.7) ** 1.35) * S(lo - .1, lo + .12, V) * (1 - S(hi - .02, hi + (.13 if flat else .06), V)) * (.75 + .5 * noise(z, 0 * z + g, 30, sd + 5)); cut = np.maximum(cut, dp * k)
    flute = ring(rm * .13 + 1.2, 260, 7) * min(1.5, rm * .035) * S(.05, .3, V) * q.get('plain', 1); beds = -np.clip(noise(0 * T + 7, z + 5 * np.sin(T + sd), 15, sd + 9) - .25, 0, 1) * min(3.2, rm * .085) * lb      # (soft level hollows, the same all round)
    r = np.maximum(r - cut + flute + beds * (1 - S(.9, 1, V)), rm * .16)
    lx, lz = q['lean']; x, zz = r * s + lx * V ** 2, -r * c + lz * V ** 2; y = z.copy()
    if not flat: y = y - (1 - (1 - V) ** 0) + 0 * y; y += S(.84, 1, V) * (noise(x, zz, rm * .8, sd + 11) * H * .035 - cut * .45)
    else: y += S(.95, 1, V) * noise(x, zz, 26, sd + 11) * 1.6
    y = np.where(V < .001, -34, y); P = np.dstack([x, y, zz])
    warm = np.clip(.5 + .8 * ring(rm * .8, 40, 21), 0, 1)[..., None]; C = GREY * (1 - warm) + WARM * warm; pale = np.clip(noise(0 * T, z + 6 * np.sin(T * 2), 19, sd + 23) * 1.2 - .1, 0, 1)[..., None]; C = C * (1 - .5 * pale) + PALE * .5 * pale
    st = np.clip(ring(rm * .16 + 2, 900, 27) * 1.9 - .25, 0, 1) * S(.1, .7, V) * (.55 + .45 * ring(rm * .7, 50, 29)); C = C * (1 - .55 * st[..., None]) + DARK * .55 * st[..., None]; C = C * (1 - .42 * np.clip(cut / (rm * .22), 0, 1))[..., None] * (.90 + .12 * S(0, .25, V))[..., None]
    return P, C


def blob(m, x, y, z, r, col, n, seed):
    """a round bush: a ball drawn out of shape, darker below"""
    R = np.random.default_rng(seed); nu, nv = (10, 6) if n == 0 else (6, 4) if n == 1 else (5, 3); g = []
    for j in range(nv + 1):
        t = j / nv * math.pi * .92 + .08
        g.append([(x + r * math.sin(t) * math.cos(i / nu * math.tau) * R.uniform(.82, 1.15), y + r * .78 * math.cos(t) * R.uniform(.9, 1.1), z + r * math.sin(t) * math.sin(i / nu * math.tau) * R.uniform(.82, 1.15)) for i in range(nu)])
    g = np.array(g); o = np.array([x, y - r * .2, z]); N = (g - o) / np.linalg.norm(g - o, axis=2, keepdims=True); C = col * (.62 + .5 * np.clip((g[..., 1:2] - y) / r + .5, 0, 1)); k = [t for j in range(nv) for i in range(nu) for t in (j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i)]; m.add(g.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3), k)


def tower(m, q):
    l = m.l; P, C = skin(q, *((64, 40), (36, 22), (20, 12))[l]); nv, nu = P.shape[0] - 1, P.shape[1]; du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; mid = P.mean(1, keepdims=True); N *= np.sign(((P - mid) * N)[nv // 3:nv * 2 // 3].sum())
    k = [t for j in range(nv) for i in range(nu) for t in (j * nu + i, (j + 1) * nu + i, j * nu + (i + 1) % nu, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu)]; V, NN = P.reshape(-1, 3), N.reshape(-1, 3); A = np.array(k).reshape(-1, 3); w = (np.cross(V[A[:, 1]] - V[A[:, 0]], V[A[:, 2]] - V[A[:, 0]]) * NN[A].mean(1)).sum(1) < 0; A[w] = A[w][:, ::-1]; m.add(V, NN, C.reshape(-1, 3), list(A.reshape(-1)))
    # the head: rings that close on a low crown
    top, sd = P[-1], q['seed']; cx = top.mean(0); prev = top; rm = (q['a'] + q['b']) / 2; rise = (.5 if q.get('flat') else rm * .16); steps = (.72, .4, .12) if l < 2 else (.5, .1)
    for f in steps:
        ring = cx + (top - cx) * f; ring[:, 1] = cx[1] + (top[:, 1] - cx[1]) * f + rise * (1 - f ** 2) + noise(ring[:, 0], ring[:, 2], rm * .5, sd + 31) * rise * .5; g = np.vstack([prev, ring]); n = np.tile([0., 1, 0], (2 * nu, 1)); d = (prev - cx) * (1 / rm) * (.25 if not q.get('flat') else .05); n[:nu] += d; n /= np.linalg.norm(n, axis=1, keepdims=True); col = np.tile(TURF, (2 * nu, 1)) * (.85 + .2 * noise(g[:, 0], g[:, 2], 7, sd))[:, None]; m.add(g, n, col, [t for i in range(nu) for t in (i, nu + i, (i + 1) % nu, (i + 1) % nu, nu + i, nu + (i + 1) % nu)]); prev = ring
    m.add(np.vstack([prev, prev.mean(0)]), np.tile([0., 1, 0], (nu + 1, 1)), np.tile(TURF * .95, (nu + 1, 1)), [t for i in range(nu) for t in (i, nu, (i + 1) % nu)])
    # holm oak: on the head, and low in the clefts where soil gathers
    R = np.random.default_rng(sd + 77); n = max(4, round(rm * .34)) if not q.get('flat') else 0
    for i in range(n):
        t, f = R.uniform(0, math.tau), R.uniform(.05, .85); u = int(t / math.tau * nu) % nu; p = cx + (top[u] - cx) * f; r = R.uniform(1.6, 3.2); blob(m, p[0], p[1] + rise * (1 - f * f) - r * .05, p[2], r, (OAK, OAK2)[i % 2], l, sd * 31 + i)
    for g, dp, wd, lo, hi in q['cuts']:
        if dp < rm * .16: continue
        for h in R.uniform(max(lo + .1, .3), min(hi, .9), 2):
            u = int((math.radians(g) % math.tau) / math.tau * nu) % nu; p = P[int(h * nv), u] - N[int(h * nv), u] * .9; [blob(m, p[0] + R.uniform(-1.5, 1.5), p[1] + R.uniform(-1.5, 1.5), p[2] + R.uniform(-1, 1), R.uniform(1.1, 2.0), OAK, l, sd * 57 + int(h * 999) + e) for e in range(2)]


KIT = {f'gr_vrachos{n}': (lambda m, q=q: tower(m, q)) for n, q in SHAPES.items()}


def shade(A, path, names, W=1500, H=760, dist=260, eye=30, fov=60, step=95):
    """A quick drawing without the game, for shaping."""
    import cv2
    im = np.full((H, W, 3), (205, 170, 130), np.uint8); f = W / 2 / math.tan(math.radians(fov / 2)); sun = np.array([-.75, .42, -.52]); sun /= np.linalg.norm(sun); TT = []
    for k, n in enumerate(names): V, N, C = A[n]; TT.append((V.reshape(-1, 3, 3) + np.array([(k - (len(names) - 1) / 2) * step, 0, 0]), N.reshape(-1, 3, 3).mean(1), C.reshape(-1, 3, 3).mean(1)))
    T, n, c = (np.concatenate(q) for q in zip(*TT)); P = T - np.array([0, eye, -dist]); X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; ok = Z.min(1) > 4
    for i in np.argsort(-Z.mean(1)):
        if not ok[i] or n[i] @ P[i, 0] > 0: continue
        s = .45 + .8 * max(0, float(n[i] @ sun)); cv2.fillConvexPoly(im, np.round(np.c_[W / 2 + f * X[i] / Z[i], H * (.62 if 'moni' in names[0] else .74) - f * Y[i] / Z[i]] * 16).astype(np.int32), tuple(float(v) for v in np.clip(c[i] * s, 0, 255)[::-1]), cv2.LINE_AA, 4)
    cv2.imwrite(path, im)


def right(m):
    """every triangle turned the way its corners' normals look"""
    V, N, A = np.array(m.V, float), np.array(m.N, float), np.array(m.I).reshape(-1, 3); w = (np.cross(V[A[:, 1]] - V[A[:, 0]], V[A[:, 2]] - V[A[:, 0]]) * N[A].mean(1)).sum(1) < 0; A[w] = A[w][:, ::-1]; m.I = list(A.reshape(-1)); return m


def flat(m): right(m); I = m.I; return np.array(m.V, float)[I], np.array(m.N, float)[I], np.array(m.C, float)[I]


def paving(m):
    """the square's floor: rings of slabs, two tones, a dark band round the fountain; its edge keeps to the pavement of the road that runs round it (x east, z south: it is set down unturned)"""
    from meteora import Road, SQUARE
    W = Road(); cx, cy = W.pos(*SQUARE); s = (96, 60, 36)[m.l]; far = np.arange(3, 58.1, .5); rim = []
    for i in range(s): a = i / s * math.tau; r = np.array(W.near(*W.ll(cx + np.sin(a) * far, cy + np.cos(a) * far))[0]); ok = np.where(r < 6.1)[0]; rim.append(far[ok[0] - 1] if len(ok) else 58.)
    for r0, r1, c in ((0, 5.6, '#94866c'), (5.6, 10, '#b3a588'), (10, 10.8, '#7a6e58'), (10.8, 19, '#ac9e82'), (19, 19.8, '#7a6e58'), (19.8, 34, '#a39579'), (34, 34.8, '#7a6e58'), (34.8, 58, '#a89a7e')):
        for i in range(s):
            a, b = i / s * math.tau, (i + 1) / s * math.tau; p0, p1, q0, q1 = min(r0, rim[i]), min(r1, rim[i]), min(r0, rim[(i + 1) % s]), min(r1, rim[(i + 1) % s]); P = lambda t, r: (math.sin(t) * r, 0, -math.cos(t) * r)
            if p1 - p0 < .01 and q1 - q0 < .01: continue
            m.add([P(a, p0), P(a, p1), P(b, q1), P(b, q0)], [(0, 1, 0)] * 4, rgb(c), [0, 1, 2, 0, 2, 3])


def main():
    try: from meteora.monastery import KIT as K2
    except ImportError: K2 = {}
    ALL = {**KIT, **K2, 'mt_squarepaving': paving}
    if '--look' in sys.argv:
        out = sys.argv[sys.argv.index('--look') + 1]; pick = sys.argv[sys.argv.index('--look') + 2:] or list(KIT); A = {}
        for n in pick:
            m = M(7); m.l = 0; ALL[n](m); A[n] = flat(m)
            if n[:7] == 'mt_moni': t = M(7); t.l = 0; q = SHAPES['megalo' if n in ('mt_monimegalo', 'mt_monibroad') else 'finger']; tower(t, q); f = flat(t); A[n] = tuple(np.concatenate([a, b + ((0, -q['h'], 0) if i == 0 else 0)]) for i, (a, b) in enumerate(zip(A[n], f)))
        big = max(np.abs(v[0]).max() for v in A.values()); shade(A, out, pick, dist=170 if 'moni' in pick[0] else 330, eye=-22 if 'moni' in pick[0] else 45, step=150 if 'moni' in pick[0] else 95); return
    A = {}
    for n, f in ALL.items():
        T = []
        for l in range(3):
            m = M(7); m.l = l; f(m); q = right(m).out(); 
            if 'vrachos' in n or 'paving' in n: q['osTrim'] = base64.b64encode(bytes(q['triangles'] * 3)).decode()
            A[n + ('' if not l else f'-lod{l}')] = q; T.append(q['triangles'])
            if l == 0 and getattr(m, 'glow', None): g = M(7); g.l = 0; m.glow(g); A[n + '-glow'] = right(g).out()
        print(f'{n:22}', *T)
    # the chapels and olives of the first scene, taken over, so that its own kit (8 MB, most of it the old rocks) need not be loaded
    old = json.load(open(os.path.join(ROOT, 'models/ellada/meteora.json')))['assets']; A.update({k: v for k, v in old.items() if k.split('-')[0] in ('gr_xoklisi', 'gr_naos', 'gr_elies')})
    out = os.path.join(ROOT, 'models/meteora/rock.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Meteora (meteora treatment, 25 Dec 2026) — tools/meteora/rock_kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
