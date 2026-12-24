#!/usr/bin/env python3
"""[amalfi treatment, 24 Dec 2026] The towns as they are seen from over the water: the map's own houses, a third larger than life and in the coast's colours, each on its real place on the slope, with the sights that tell one town from another.
One model a town, in the map's own directions (x east, z south, y the height over the sea), pinned with yAbs 0. The houses beside the road stay the map's: this one stands behind them. The houses it stands for go out of the places file (ground.py does that).
    python3 tools/amalfi/towns.py      → models/amalfi/towns.json, tools/amalfi/towns-at.json"""
import base64, gzip, json, math, os, struct, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
from citylib.grid_edit import Grid
from amalfi import way as W, ground
SCALE = 25; b64 = lambda a: base64.b64encode(a.tobytes()).decode(); UP = np.array([0, 1., 0])
# box: south, north, west, east; keep off the road by so much; how large; walls; how many flat white roofs; the way its fronts look where the ground is level
TOWNS = {
    'positano': dict(box=(40.6262, 40.6362, 14.4785, 14.4935), clear=34, k=1.45, tall=1.3, look=150, vault=.5, walls=['#f3ede0', '#f6f1e6', '#efd9b8', '#eebf9c', '#e9a98c', '#e7b6a8', '#f0cf96', '#df9a78', '#f4e3c4', '#ecc6b4', '#f7f3ea', '#d98f72'], tiles=.22),
    'amalfi': dict(box=(40.6325, 40.6395, 14.5975, 14.6085), clear=34, k=1.6, tall=1.45, look=170, vault=.4, walls=['#f5f0e4', '#f2e9d6', '#efe2c6', '#f7f3ea', '#ecd2ac', '#e8bfa0', '#f3e6cc', '#e6c79a'], tiles=.38),
    'ravello': dict(box=(40.6425, 40.6525, 14.6060, 14.6165), clear=40, k=1.65, tall=1.45, look=170, vault=.3, walls=['#f3ead8', '#efe0c4', '#e9d3ae', '#f5efe2', '#dcc6a2', '#e4b996'], tiles=.62)}
FAR = {'positano': dict(k=3.0, tall=2.7)}      # (from past 420 m on, larger still: over the bay it is 3.3 km off, and a house of true size is three points on a screen)
GREEN = ['#3f6a4a', '#4a7a6a', '#6a4a34', '#54707a', '#3d5a48']; TILE = ['#b8694a', '#a85c40', '#c4785a']


VIEW = (23150, 130)      # (what the finish looks at: from this metre, this way)
def in_view(la, lo, wide=44, far=230): d, a = W.off(la, lo, VIEW[0]); a = (a + W.head(VIEW[0]) - VIEW[1] + 180) % 360 - 180; return 7 < d < far and abs(a) < wide


def buildings():
    raw = gzip.decompress(subprocess.run(['git', 'show', f'{ground.BASE}:routes/scenes/amalfi-places.bin.gz'], cwd=ROOT, capture_output=True, check=True).stdout); n = struct.unpack('<I', raw[4:8])[0]; return json.loads(raw[8:8 + n])['buildings']


def chosen(far=False):
    """{town: [(index of the map's house, x east, z south, turn, front, depth)]} and the set of all the houses a town's model stands for."""
    B = buildings(); out, gone = {}, set()
    for name, T in TOWNS.items():
        if far and name not in FAR: continue
        T = {**T, **(FAR[name] if far else {})}; a, b, c, d = T['box']; la0, lo0 = (a + b) / 2, (c + d) / 2; L = [(i, q) for i, q in enumerate(B) if a < q[0] < b and c < q[1] < d and W.near(q[0], q[1])[0][0] > T['clear']]; gone |= {i for i, _ in L}; put = []
        L = sorted(L, key=lambda t: -t[1][7] if len(t[1]) > 7 else 0); area = lambda q: abs(sum(q[2][j] * q[2][(j + 3) % len(q[2])] - q[2][(j + 2) % len(q[2])] * q[2][j + 1] for j in range(0, len(q[2]), 2))) / 200
        for i, q in sorted(L, key=lambda t: -area(t[1])):
            x, z = (q[1] - lo0) * W.KX, -(q[0] - la0) * W.R; s = math.sqrt(max(30, min(190, area(q)))) * T['k']; P = np.array(q[2], float).reshape(-1, 2); e = np.roll(P, -1, 0) - P; j = np.argmax((e ** 2).sum(1)); turn = math.atan2(e[j][1], e[j][0])
            if any(abs(x - p[1]) < (s + p[4]) * .46 and abs(z - p[2]) < (s + p[4]) * .46 for p in put): continue
            put.append((i, x, z, turn, s * 1.08, s * .9))
        out[name] = (la0, lo0, put)
    return out, gone


def face(m, p, f, w, h, col, out=.0):
    """An upright rectangle on a wall: its foot's middle p, looking along f."""
    r = np.cross(UP, f); a = p + f * out - r * w / 2; b = a + r * w; m.quad(a, b, b + UP * h, a + UP * h, col)


def house(m, x, z, turn, w, d, low, base, H, T, R, plain=False):
    """A tall narrow house on a slope: its walls down to the lowest ground under it, windows with shutters on the three sides that see the water, an arcade or a terrace below, a vaulted or a flat roof."""
    f = np.array([math.sin(turn), 0, -math.cos(turn)]); r = np.cross(UP, f); c = np.array([x, 0, z]); wall = rgb(T['walls'][R.integers(len(T['walls']))]) * R.uniform(.95, 1.03); top = base + H; P = lambda a, b, y: c + r * a + f * b + UP * y; W2, D2 = w / 2, d / 2
    for fx, L, D in ((f, w, D2), (-f, w, D2), (r, d, W2), (-r, d, W2)): face(m, c + fx * D + UP * low, fx, L, top - low, wall)
    n = max(1, round(H / (3.9 if not plain else 6.5))); sh = GREEN[R.integers(len(GREEN))]; arc = R.random() < .45 and w > 8
    for fx, L, D, front in ((f, w, D2, 1), (r, d, W2, 0), (-r, d, W2, 0)):
        rr = np.cross(UP, fx); k = max(1, int(L / (3.7 if not plain else 6.4)))
        for s in range(n):
            y = base + H * s / n
            for i in range(k):
                q = c + fx * D + rr * (L * ((i + .5) / k - .5)) + UP * y
                if front and s == 0 and arc: face(m, q, fx, min(2.7, L / k * .72), 2.9, '#6b5b4c', .04); face(m, q + UP * 2.9, fx, min(1.8, L / k * .5), .55, '#6b5b4c', .04); continue
                if R.random() < .12: continue
                if plain: face(m, q + UP * .9, fx, 2.6, 3.0, '#4a5550', .2) if front or s % 2 else None; continue
                if front: face(m, q + UP * .95, fx, 2.2, 2.0, sh, .05); face(m, q + UP * .95, fx, 1.05, 2.0, '#2f3336', .09)
                else: face(m, q + UP * 1.0, fx, 1.15, 1.8, sh if R.random() < .5 else '#33383a', .05)
    if R.random() < .5 and n > 1:      # a terrace or a balcony along the front
        y = base + H / n; q = P(0, D2 + .65, y); g = lambda a, b, h: q + r * a + f * b + UP * h; e = w * .42; m.quad(g(-e, -.65, .02), g(e, -.65, .02), g(e, .65, .02), g(-e, .65, .02), '#d9cdb6', both=True); face(m, q + UP * .0, f, 2 * e, .9, '#efe6d3', .65)
    k = R.random()
    if k < T['tiles']:      # a low hipped roof of tiles
        o = .45; A = [P(-W2 - o, -D2 - o, top), P(W2 + o, -D2 - o, top), P(W2 + o, D2 + o, top), P(-W2 - o, D2 + o, top)]; hh = min(w, d) * .24; e = max(0, W2 - D2 * .9); a, b = P(-e, 0, top + hh), P(e, 0, top + hh); t = rgb(TILE[R.integers(3)])
        for q, sh_ in (((A[2], A[3], a, b), 1.06), ((A[0], A[1], b, a), .9), ((A[1], A[2], b, b), 1.), ((A[3], A[0], a, a), .96)): q = [np.array(v) for v in q]; q[3] = q[3] + (1e-3 * r if np.allclose(q[2], q[3]) else 0); m.quad(q[0], q[1], q[2], q[3], t * sh_, both=True)
    elif k < T['tiles'] + T['vault']:      # a barrel vault, whitewashed
        n_ = 5; rr = D2; Z = [(-math.cos(math.pi * i / n_) * rr, math.sin(math.pi * i / n_) * rr * .5) for i in range(n_ + 1)]
        for i in range(n_): (b0, h0), (b1, h1) = Z[i], Z[i + 1]; m.quad(P(W2, b0, top + h0), P(-W2, b0, top + h0), P(-W2, b1, top + h1), P(W2, b1, top + h1), rgb('#e9e2d2') * (.9 + .12 * math.sin(math.pi * (i + .5) / n_)), both=True)
        for s in (-1, 1): [m.quad(P(s * W2, Z[i][0], top - .02), P(s * W2, Z[i + 1][0], top - .02), P(s * W2, Z[i + 1][0], top + Z[i + 1][1]), P(s * W2, Z[i][0], top + Z[i][1] + 1e-3), wall, both=True) for i in range(n_)]
    else:
        m.quad(P(-W2, D2, top), P(W2, D2, top), P(W2, -D2, top), P(-W2, -D2, top), '#cfc3ad', both=True)
        for fx, L, D in ((f, w, D2), (-f, w, D2), (r, d, W2), (-r, d, W2)): face(m, c + fx * D + UP * top, fx, L, .9, wall); face(m, c + fx * (D - .02) + UP * top, -fx, L, .9, wall * .93)
        if R.random() < .5: m.box(*(P(w * .1, 0, top)), w * .5, 2.7, d * .5, wall * .98, -turn)


RINGS = ['#3f8a5c', '#e3c04a', '#3f8a5c', '#d8a83a', '#2f7a6a', '#e3c04a', '#3f8a5c', '#c9ad4c', '#347c55', '#e0ba45']
def dome(m, x, y, z, r, drum, seg=18):
    m.lathe(x, y, z, [(r * 1.04, 0, '#f1e9d8'), (r * 1.04, drum, '#f1e9d8')], seg, '#f1e9d8'); m.lathe(x, y + drum, z, [(r * 1.12, 0, '#d9cbb0'), (r * 1.12, r * .07, '#e8dcc4'), (r * 1.0, r * .07, '#e8dcc4')], seg, '#e8dcc4'); n = 10
    for i in range(n): a, b = math.pi / 2 * i / n, math.pi / 2 * (i + 1) / n; m.lathe(x, y + drum + r * .07, z, [(r * math.cos(a), r * 1.05 * math.sin(a)), (r * math.cos(b) + .01, r * 1.05 * math.sin(b))], seg, RINGS[i], gloss=.5)
    m.lathe(x, y + drum + r * 1.1, z, [(r * .16, 0), (r * .16, r * .3), (r * .22, r * .32), (.02, r * .56)], 8, '#efe6d2')
    for i in range(8): a = i / 8 * 6.283 + .2; f = np.array([math.sin(a), 0, math.cos(a)]); face(m, np.array([x, y + drum * .3, z]) + f * r * 1.05, f, r * .24, drum * .5, '#4a4a48', .03)


def tower(m, x, y, z, w, h, turn, wall='#efe4cc', cap=True):
    """A campanile: storeys with paired arches, a round top in green and yellow tiles between four small turrets."""
    m.box(x, y - 14, z, w, h + 14, w, wall, turn); n = 4
    for i in range(1, n + 1): m.box(x, y + h * i / n - .5, z, w + .7, .55, w + .7, '#d8c9ab', turn)
    for q in range(4):
        a = -turn + q * math.pi / 2; f = np.array([math.sin(a), 0, -math.cos(a)]); r = np.cross(UP, f)
        for i in range(1, n):
            for s in (-1, 1): p = np.array([x, y + h * (i + .28) / n, z]) + f * w / 2 + r * s * w * .2; face(m, p, f, w * .22, h / n * .42, '#4a453e', .05)
    if cap:
        m.lathe(x, y + h, z, [(w * .40, 0, '#dcc98f'), (w * .40, w * .55, '#3f8a5c'), (w * .43, w * .58, '#e3c04a'), (w * .33, w * .88, '#3f8a5c'), (w * .16, w * 1.12, '#e3c04a'), (.02, w * 1.3, '#3f8a5c')], 12, '#3f8a5c', gloss=.4)
        for a in range(4): t = turn + math.pi / 4 + a * math.pi / 2; m.lathe(x + math.sin(t) * w * .52, y + h, z + math.cos(t) * w * .52, [(w * .13, 0, '#e3c04a'), (w * .13, w * .34, '#3f8a5c'), (.02, w * .58, '#e3c04a')], 8, '#e3c04a', gloss=.4)


def umbrellas(m, G, la0, lo0, line, rows, cols, gap, tones):
    """A beach of parasols in rows; line: (lat, lon) of its two ends, the rows go uphill from it."""
    a, b = [np.array([(lo - lo0) * W.KX, -(la - la0) * W.R]) for la, lo in line]; u = (b - a) / np.linalg.norm(b - a); v = np.array([u[1], -u[0]]); v = v if v[1] < 0 else -v
    for j in range(rows):
        for i in range(cols):
            p = a + u * gap * i + v * gap * .95 * j; y = G(la0 - p[1] / W.R, lo0 + p[0] / W.KX)
            if y > .4: m.lathe(p[0], y + 2.6, p[1], [(1.9, 0), (.02, .8)], 6, tones[(j // 2) % len(tones)]); m.box(p[0], y, p[1], .1, 2.7, .1, '#e8e2d2')


def build(name, la0, lo0, put, G, far=False):
    T = {**TOWNS[name], **(FAR[name] if far else {})}; m = M(5); R = np.random.default_rng(11); g = lambda x, z: G(la0 - z / W.R, lo0 + x / W.KX); keep = []; sights = []
    if name == 'positano': la, lo = 40.62822, 14.48735; sights = [(la, lo, 22)]
    if name == 'amalfi': la, lo = 40.63445, 14.60305; sights = [(la, lo, 30)]
    if name == 'ravello': sights = [(40.64890, 14.61165, 20)]
    S = [((lo - lo0) * W.KX, -(la - la0) * W.R, r) for la, lo, r in sights]
    for i, x, z, turn, w, d in put:
        if any(math.hypot(x - a, z - b) < r + w * .5 for a, b, r in S): continue
        if name == 'ravello' and in_view(la0 - z / W.R, lo0 + x / W.KX): continue
        r_, m_, sd_, z_ = (v[0] for v in W.near(la0 - z / W.R, lo0 + x / W.KX))
        if name == 'ravello' and r_ < 95 and (m_ > 23050 or sd_ > 0 and 22450 < m_ < 22760): continue      # (blank boxes on a bare slope, seen from the road and at the finish)
        if name == 'positano' and sd_ > 0 and 585 < m_ < 930 and r_ < 58: continue      # (the belvedere looks over the roofs)
        e = 9.; gx, gz = (g(x + e, z) - g(x - e, z)) / (2 * e), (g(x, z + e) - g(x, z - e)) / (2 * e); sl = math.hypot(gx, gz); want = math.atan2(-gx, gz) if sl > .08 else math.radians(T['look']); turn = min((turn + q * math.pi / 2 for q in range(4)), key=lambda t: -math.cos(t - want))      # (it keeps its own street's line, and looks down the slope)
        f, r = np.array([math.sin(turn), -math.cos(turn)]), np.array([math.cos(turn), math.sin(turn)]); C = [g(*(np.array([x, z]) + r * a * w / 2 + f * b * d / 2)) for a in (-1, 1) for b in (-1, 1)]; mid = g(x, z)
        if mid < 2 or sl > 1.25: continue
        H = (R.choice([2, 3, 3, 4]) * 3.3 + .5) * T['tall']; house(m, x, z, turn, w, d, min(C) - 1.2, max(min(C), mid - d * .3), H, T, R, far or W.near(la0 - z / W.R, lo0 + x / W.KX)[0][0] > 260); keep.append(i)
    if name == 'positano':
        x, z, _ = S[0]; y = g(x, z); m.box(x, y - 8, z + 2, 26, 21, 20, '#f3ecdc'); m.box(x, y - 8, z + 17, 13, 17, 12, '#f1e8d4'); dome(m, x, y + 13, z, 10.5, 5.5); tower(m, x + 24, y, z + 6, 7.5, 27, 0)
        umbrellas(m, G, la0, lo0, ((40.62748, 14.48665), (40.62775, 14.48905)), 5, 38, 4.6, ['#e8873a', '#f1e6cf', '#e8873a']); umbrellas(m, G, la0, lo0, ((40.6266, 14.4822), (40.6268, 14.4838)), 3, 24, 4.6, ['#3f8fb0', '#f1e6cf'])
    if name == 'amalfi':
        x, z, _ = S[0]; y = g(x, z); m.box(x, y - 6, z, 24, 26, 34, '#efe5d0'); f = np.array([0., 0, 1.]); n = 11      # the cathedral: bands of dark and light stone, a gold gable, its stairs
        for i in range(n): face(m, np.array([x, y + 1.8 * i, z + 17.05]), f, 24, 1.8, '#f3ecda' if i % 2 else '#7d6f5e')
        for a in (-8, 0, 8): face(m, np.array([x + a, y + 7, z + 17.05]), f, 5.2, 6.4, '#4c4338', .1)
        m.quad((x - 12.6, y + 20, z + 17.2), (x + 12.6, y + 20, z + 17.2), (x + .01, y + 29.5, z + 17.2), (x - .01, y + 29.5, z + 17.2), '#e0b24a', gloss=.6, both=True)
        for s in (-1, 1): m.quad((x + s * 12.8, y + 19.8, z + 17.4), (x + s * 12.8, y + 19.8, z - 17), (x, y + 29.2, z - 17), (x, y + 29.2, z + 17.4), '#b0684c', both=True)
        for i in range(12): m.box(x, y - 4 + 7 - i * .62 - 6, z + 18.2 + i * 1.1, 17, 6, 1.2, '#d9ceb8' if i % 2 else '#cbbfa8')
        tower(m, x - 19, y, z + 10, 9.5, 40, 0)
    if name == 'ravello': x, z, _ = S[0]; y = g(x, z); m.box(x, y - 5, z, 18, 18, 30, '#efe4ce'); m.quad((x - 9.6, y + 13, z + 15.5), (x + 9.6, y + 13, z + 15.5), (x + .01, y + 18.5, z + 15.5), (x - .01, y + 18.5, z + 15.5), '#f3ead8', both=True); [m.quad((x + s * 9.8, y + 12.8, z + 15.8), (x + s * 9.8, y + 12.8, z - 15.4), (x, y + 18.4, z - 15.4), (x, y + 18.4, z + 15.8), '#b0684c', both=True) for s in (-1, 1)]; tower(m, x + 16, y, z - 6, 8.5, 34, 0, '#d9c6a0', cap=False)
    return m, len(keep)


def pack(m):
    V, N, C = np.array(m.V), np.array(m.N, float), np.array(m.C); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; I = np.array(m.I); q = np.round(V[I] * SCALE); assert np.abs(q).max() < 32700, np.abs(V).max(); return {'position': b64(q.astype('<i2')), 'normal': b64(np.round(N[I] * 16) .astype(int).clip(-16, 16).__mul__(127).__floordiv__(16).astype('i1')), 'color': b64(np.clip(np.round(C[I] / 6) * 6, 0, 255).astype('u1')), 'triangles': len(I) // 3}


if __name__ == '__main__':
    G = ground.sampler(Grid(os.path.join(ROOT, ground.GRID))); A, at = {}, {}; towns, _ = chosen()
    for name, (la0, lo0, put) in towns.items(): m, n = build(name, la0, lo0, put, G); A[f'am_{name}'] = pack(m); at[name] = [round(la0, 6), round(lo0, 6)]; print(name, n, 'houses', A[f'am_{name}']['triangles'], 'triangles')
    for name, (la0, lo0, put) in chosen(True)[0].items(): m, n = build(name, la0, lo0, put, G, True); A[f'am_{name}-lod2'] = pack(m); print(name, 'from afar:', n, 'houses', A[f'am_{name}-lod2']['triangles'], 'triangles')
    os.makedirs(os.path.join(ROOT, 'models/amalfi'), exist_ok=True); p = os.path.join(ROOT, 'models/amalfi/towns.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/falls/bush.json')))['format'], 'positionScale': SCALE, 'note': 'The Amalfi Coast: Positano, Amalfi and Ravello as seen from over the water (tools/amalfi/towns.py)', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(at, open(os.path.join(HERE, 'towns-at.json'), 'w')); print(os.path.getsize(p) // 1024, 'KB,', len(gzip.compress(open(p, 'rb').read(), 6, mtime=0)) // 1024, 'zipped')
