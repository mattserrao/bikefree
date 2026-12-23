#!/usr/bin/env python3
"""[paris treatment, 23 Dec 2026] The Champs-Élysées' own things, a street kit (format and helpers: tools/pittsburgh_kit.py; placed by tools/paris/champs.py).
  ch_arc the Arc de Triomphe, floodlit · ch_star the Étoile's island · ch_eiffel, ch_sparkle · ch_palais the Grand Palais · ch_hotel the twin palaces · ch_wheel
  ch_obelisk, ch_fountain, ch_isles (Concorde's kerbed islands), ch_lines (its lanes), ch_city a city's statue, ch_rostral its column lamps · ch_lamp, ch_flag, ch_bed, ch_terrace, ch_banner, ch_chairs
All look out along −z. The two grounds (ch_star, ch_isles, ch_lines) are cut to the land's own height: rebuild them if the terrain is rebuilt.
  python3 tools/paris/champs_kit.py      → models/paris/champs.json"""
import base64, gzip, json, math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb, ROOT
from pghoakland.oakland_kit import R, bx
LIME, LIMD, LIMS, LIML = '#cdb795', '#a78f69', '#6f5a40', '#e2cfaa'      # limestone: face, joints, deep shade, lit edge
GRANI, KERB, PAVE, PAVD, SLAB = '#8f8a84', '#c4bcae', '#b4aa9a', '#9d9385', '#cbbfa9'
IRON, BRONZE, GILT, GREEN = '#23302c', '#3f5a4c', '#d9a83e', '#2f4d3c'
WARM, AMBER, BLUE, WHITE, RED = '#ffe0a8', '#ffb760', '#23418f', '#f4f1ea', '#c8283a'
ASSETS, REACH, FOOT, GLOW = {}, {}, {}, {}
ETOILE, AXIS = (-1775.4, 125.0), 25.7      # local metres; the bearing of Concorde's long side
def slim(m):      # packed, its numbers rounded (a centimetre or less, colours in steps of four), and like points shared: a third of the download
    q = m.pack(); V = np.array(m.V); s = min(q['s'], 60 if np.abs(V).max() > 60 else 120 if np.abs(V).max() > 6 else 320); N = np.array(m.N, float); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    A = np.concatenate([np.round(V * s), np.round(N * 15) * 8, np.round(np.array(m.C) / 5) * 5, np.round(np.array(m.K)[:, :3] / 6) * 6], 1).astype(int); _, first, inv = np.unique(A, axis=0, return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(order), int); rank[order] = np.arange(len(order)); A = A[first[order]]; I = rank[inv.ravel()][np.array(m.I)].reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    n = len(A); pad = lambda a, v: np.concatenate([np.clip(a, -127 if v == 0 and np.abs(a).max() < 129 else -32000, 32000), np.full((n, 1), v)], 1); b = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode()
    return {'s': s, 'n': n, 'p': b(np.concatenate([A[:, :3], np.zeros((n, 1), int)], 1), np.int16), 'm': b(np.clip(np.concatenate([A[:, 3:6], np.zeros((n, 1), int)], 1), -127, 127), np.int8), 'c': b(np.clip(pad(A[:, 6:9], 255), 0, 255), np.uint8), 'k': b(np.clip(np.concatenate([A[:, 9:12], np.zeros((n, 1), int)], 1), 0, 255), np.uint8), 'u': '', 'i': b(I.ravel(), np.uint16)}
def keep(name, f, reach=300, foot=0, glow=None):
    ASSETS[name] = [slim(f(0)), slim(f(1))]; REACH[name] = reach; FOOT[name] = foot
    if glow: GLOW[name] = glow


# ---------------------------------------------------------------------------------------------------------------- helpers
def turn(m, n, deg=0, x=0, y=0, z=0, k=(1, 1, 1)):      # what was added since vertex n: scaled, turned about y, moved
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    for i in range(n, len(m.V)): u, v, w = np.array(m.V[i]) * k; m.V[i] = np.array([u * c + w * s + x, v + y, w * c - u * s + z]); u, v, w = m.N[i]; m.N[i] = np.array([u * c + w * s, v, w * c - u * s])
def light(m, f, n=0, warm='#ffb25c', tint=.48, high=None):      # light thrown on stone from lamps at its foot: f(x, y, z) → glow. What looks down or to one side takes more, what looks up or away less, so that carving reads; the foot amber, the top pale
    w, c = rgb(warm), rgb('#ffe6c4'); top = high or max(1, max(v[1] for v in m.V[n:]))
    for i in range(n, len(m.V)):
        if m.K[i][0] > 60: continue
        u, v, q = m.N[i]; g = max(0, min(1, f(*m.V[i]))) * max(.12, min(1.5, .78 + .46 * u - .42 * v - .16 * q * (1 if m.V[i][2] < 0 else -1))); t = min(1, max(0, m.V[i][1] / top)) ** .8; h = w * (1 - t) + c * t; m.K[i] = (round(255 * min(1, g)), m.K[i][1], m.K[i][2], 0); m.C[i] = np.clip(m.C[i] * (1 - tint) + h * (np.mean(m.C[i]) / 200) * tint, 0, 255) if g > .02 else m.C[i]
def lx(m, x0, x1, y0, y1, z0, z1, c, glow=0): m.box((x0 + x1) / 2, y0, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, c, glow=glow)
def disc(m, x, y, z, r, c, seg, glow=0, gloss=0): m.lathe(x, y, z, [(r, 0), (.01, .001)], seg, c, glow, gloss)
def archface(m, half, spr, top, z, col, n, W=None):      # the wall over a round arch, looking out along −z
    A = np.linspace(0, np.pi, n + 1); X, Y = -np.cos(A) * half, spr + np.sin(A) * half
    for i in range(n): m.add([(X[i + 1], Y[i + 1], z), (X[i], Y[i], z), (X[i], top, z), (X[i + 1], top, z)], [(0, 0, -1)] * 4, rgb(col), [0, 1, 2, 0, 2, 3])
def archring(m, half, w, spr, z0, z1, col, n):      # its moulding, standing out from z1 to z0
    A = np.linspace(0, np.pi, n + 1)
    for a, b in zip(A, A[1:]):
        p = lambda t, r, z: (-math.cos(t) * r, spr + math.sin(t) * r, z)
        m.quad(p(b, half, z0), p(a, half, z0), p(a, half + w, z0), p(b, half + w, z0), col); m.quad(p(b, half + w, z0), p(a, half + w, z0), p(a, half + w, z1), p(b, half + w, z1), col)
def barrel(m, half, spr, z0, z1, n, rows, col, dk, far):      # a coffered vault from z0 to z1, seen from below
    A = np.linspace(0, np.pi, n + 1); p = lambda t, r, z: (-math.cos(t) * r, spr + math.sin(t) * r, z)
    for a, b in zip(A, A[1:]):
        m.quad(p(a, half, z0), p(b, half, z0), p(b, half, z1), p(a, half, z1), col)
        if far: continue
        for k in range(rows):
            u, v = z0 + (z1 - z0) * (k + .16) / rows, z0 + (z1 - z0) * (k + .84) / rows; c, d = a + (b - a) * .16, a + (b - a) * .84; r = half - .03; m.quad(p(c, r, u), p(d, r, u), p(d, r, v), p(c, r, v), dk)
            t, w = (c + d) / 2, (u + v) / 2; e = (d - c) * .2; q = (v - u) * .2; m.quad(p(t - e, r - .1, w - q), p(t + e, r - .1, w - q), p(t + e, r - .1, w + q), p(t - e, r - .1, w + q), LIML)
def fig(m, x, y, z, h, col=LIME, arms=((-.24, .42, -.1), (.24, .42, -.1)), wings=0, lean=(0, 1, 0), s=7, hat=None):      # a draped figure: arms are the hands' places in heights from the shoulder's middle
    if s < 5:      # (one of a crowd in relief: a body, a head, no arms)
        u = np.array(lean, float); u /= np.linalg.norm(u); m.lathe(x, y, z, [(.19 * h, 0), (.12 * h, .45 * h), (.17 * h, .7 * h), (.03 * h, .85 * h)], 5, col, axis=u); m.lathe(*(np.array([x, y, z]) + u * h * .84), [(.03 * h, 0), (.09 * h, .07 * h), (.01 * h, .16 * h)], 5, col); s = 3
        for q, a in zip((-1, 1), arms):
            if a is not None and (wings or a[1] > .3): o = np.array([x + q * .14 * h, y + .74 * h, z]); m.rod(o, np.array([x, y + .36 * h, z]) + np.array(a) * h, .045 * h, .03 * h, 3, col)
        if not wings: return
    u = np.array(lean, float); u /= np.linalg.norm(u); at = lambda t: np.array([x, y, z]) + u * h * t
    if s > 3: m.lathe(x, y, z, [(.17 * h, 0), (.15 * h, .18 * h), (.115 * h, .42 * h), (.085 * h, .54 * h), (.125 * h, .68 * h), (.115 * h, .78 * h), (.04 * h, .84 * h)], s, col, axis=u); c = at(.915); s > 3 and m.ball(*c, .075 * h, col, s if s > 5 else 5)
    if hat: m.lathe(*at(.96), [(.085 * h, 0), (.06 * h, .05 * h), (.01 * h, .12 * h)], 6, hat)
    for q, a in zip((-1, 1), arms):
        if a is None or s == 3: continue
        o = at(.76) + [q * .11 * h, 0, 0]; e = at(.36) + np.array(a) * h; k = (o + e) / 2 + [q * .03 * h, -.03 * h, 0]; m.rod(o, k, .042 * h, .036 * h, 5, col); m.rod(k, e, .036 * h, .026 * h, 5, col)
    if wings:
        for q in (-1, 1):
            o = at(.74) + [0, 0, .08 * h]
            for i in range(4): a = 1.15 - i * .38; L = wings * h * (1 - .13 * i); e = o + [q * math.cos(a) * L, math.sin(a) * L, .1 * h]; f = o + [q * math.cos(a - .42) * L * .82, math.sin(a - .42) * L * .82, .12 * h]; m.quad(o, e, f, o + [q * .05 * h, -.12 * h, 0], col, both=True)
def flagcloth(m, x, y, z, w, h, n, stripes, axis=0, amp=.12, glow=.12, seed=0):      # a waving flag along +x, hung from (x, y) down
    for i in range(n):
        a, b = i / n, (i + 1) / n; Z = lambda t: z + math.sin(t * 7 + seed) * amp * w * t; D = lambda t: -.10 * h * t + math.sin(t * 5 + seed) * .03 * h; c = stripes[min(len(stripes) - 1, int((i + .5) / n * len(stripes)))]; k = rgb(c) * (.86 + .14 * math.cos(a * 7 + seed)); m.quad((x + a * w, y - h + D(a), Z(a)), (x + b * w, y - h + D(b), Z(b)), (x + b * w, y + D(b), Z(b)), (x + a * w, y + D(a), Z(a)), k, glow, both=True)
def top(m, pts, col, glow=0):      # a flat piece that looks up, whichever way round its corners come
    (ax, _, az), (bx_, _, bz), (cx, _, cz) = pts[:3]; m.quad(*(pts if (bx_ - ax) * (cz - az) - (bz - az) * (cx - ax) < 0 else pts[::-1]), col, glow); m.N[-4:] = [np.array([0, 1., 0])] * 4
class Land:      # the ground's height, from the scene as built
    def __init__(s):
        t = os.path.join(tempfile.mkdtemp(), 'w.json'); subprocess.run(['node', P('tools/polish/world.mjs'), 'paris', t], check=True, capture_output=True); W = s.W = json.load(open(t)); s.H = np.fromfile(t.replace('.json', '.bin'), np.float32).reshape(W['nz'], W['nx'])
    def __call__(s, x, z):
        u, v = (x - s.W['x0']) / s.W['c'], (z - s.W['z0']) / s.W['c']; i, j = int(u), int(v); a, b = u - i, v - j; return float((s.H[j, i] * (1 - a) + s.H[j, i + 1] * a) * (1 - b) + (s.H[j + 1, i] * (1 - a) + s.H[j + 1, i + 1] * a) * b)


# ---------------------------------------------------------------------------------------------------------------- the Arc
def group(m, cx, y, z, kind, far):      # a group in high relief on its pedestal: warriors below, a winged figure over them
    bx(m, cx - 4.7, cx + 4.7, 3.2, y, z - 2.0, z + .1, LIMD); bx(m, cx - 5, cx + 5, y - .55, y, z - 2.3, z + .1, LIML)
    G = np.random.default_rng(40 + kind); s = 7 if not far else 4; m.lathe(cx, y, z + 2.7, [(4.6, 0), (4.2, 5), (3.6, 9), (2.7, 11.4)], 9, LIMD)
    n = 7
    for i in range(n):
        x = cx - 3.5 + i * 7.0 / (n - 1); h = 5.3 + 1.3 * (1 - abs(i - 3) / 3) + G.uniform(-.25, .25); zz = z - 1.25 + (i % 2) * .6; up = .35 + .3 * G.random(); d = np.sign(cx) * .12
        fig(m, x, y, zz, h, (LIML, LIME)[i % 2], ((-.16, .1 + .3 * G.random(), -.22), (.16, up, -.12)), 0, (d * (1 if kind % 2 else -1), 1, 0), s, LIMD if i % 2 else None)
        if i in (0, 2, 4, 6) and not far: a = G.uniform(-.25, .25); m.rod((x + .8, y + .4, zz - .1), (x + .8 + a * 8, y + 8.4 + G.random() * 2, zz + .5), .09, .06, 4, LIML)
        if i in (1, 4): m.lathe(x, y + h * .42, zz - .75, [(.85, 0), (.7, .14), (.25, .3), (.01, .34)], 9 if not far else 5, LIML, axis=(0, .15, -1))
    top = y + 5.9
    if kind == 0: fig(m, cx, top, z - 1.0, 6.2, LIML, ((-.42, .72, -.12), (.40, .30, -.2)), .72, (.16, 1, -.05), s); m.rod((cx - 2.6, top + 6.0, z - 1.3), (cx - 4.0, top + 8.6, z - 1.6), .13, .04, 4, LIML)
    elif kind == 1: fig(m, cx, y + 3.4, z - 1.3, 6.8, LIML, ((-.3, .35, -.2), (.3, .5, -.1)), 0, (0, 1, 0), s); fig(m, cx + .9, top + 2.6, z - .7, 4.8, LIML, ((-.36, .62, -.2), (.3, .2, -.1)), .7, (-.45, 1, 0), s)
    else: fig(m, cx, top - .6, z - 1.0, 7.2, LIML, ((-.36, .58, -.1), (.36, .58, -.1)), .55 if kind == 2 else .0, (0, 1, 0), s); m.ring(cx, top + 7.2, z - 1.0, 1.0, .16, 10 if not far else 6, LIML)
def relief(m, x0, x1, y0, y1, z, seed, far, n=9):      # a framed panel full of small figures
    bx(m, x0, x1, y0, y1, z - .22, z, LIML, under=True); R(m, x0 + .35, x1 - .35, y0 + .35, y1 - .35, z - .24, LIMS)
    if far: R(m, x0 + .7, x1 - .7, y0 + .35, y0 + (y1 - y0) * .72, z - .27, LIMD); return
    G = np.random.default_rng(seed % 997); h = (y1 - y0) * .74
    for i in range(n): x = x0 + .9 + (x1 - x0 - 1.8) * i / (n - 1); fig(m, x, y0 + .4, z - .34, h * G.uniform(.82, 1.08), (LIME, LIMD, LIML)[i % 3], ((-.2, G.uniform(0, .5), -.05), (.2, G.uniform(0, .5), -.05)), 0, (G.uniform(-.15, .15), 1, 0), 4)
def arcside(m, W, D, half, spr, far, big):      # one side of it: 2W wide, D from the middle; an arch `half` wide
    z, n = -D, 16 if not far else 8
    for q in (-1, 1):
        a, b = sorted((q * half, q * W))
        for y0, y1 in ((3.2, 12), (12, 22), (22, 31)): R(m, a, b, y0, y1, z, LIME)
        e0, e1 = (a - .0, b + .55) if q > 0 else (a - .55, b + .0); bx(m, e0, e1, -3, 2.7, z - .6, z, LIMD); bx(m, e0, e1, 2.7, 3.2, z - .75, z, LIML)
    archface(m, half, spr, 31, z, LIME, n); archring(m, half, 1.15 if big else .9, spr, z - .3, z, LIML, n); bx(m, -.95, .95, spr + half - .2, 31, z - .75, z, LIML)
    for q in (-1, 1): bx(m, *sorted((q * half, q * (W + .3))), 21.4, 22.2, z - .4, z, LIML, under=True) if big else None
    if not big:
        for q in (-1, 1): bx(m, *sorted((q * half, q * (W + .3))), 21.4, 22.2, z - .4, z, LIML, under=True); bx(m, *sorted((q * half, q * W)), 14.0, 14.6, z - .25, z, LIML)
    if not far:      # courses of stone, drawn as fine shadows
        for y in np.arange(4.8, 31, 1.6):
            for q in (-1, 1):
                if big and y > 22.3 or not big and y > 13: continue
                R(m, *sorted((q * (half + .3), q * W)), y, y + .07, z - .02, LIMD)
    for q in (-1, 1):      # Victories in the corners of the arch
        x = q * (half * .78 + (.6 if big else .1)); fig(m, x, spr + half * (.62 if big else .7), z - .35, 5.4 if big else 3.6, LIML, ((-.4, .5, -.05), (.4, .5, -.05)), .55, (-q * .55, 1, 0), 6 if not far else 4)
    bx(m, -W - .8, W + .8, 31, 32.1, z - .8, z, LIML, under=True); bx(m, -W - .2, W + .2, 32.1, 34.9, z - .2, z, LIMD)
    k = int(W * 2 / 1.3)
    for i in range(k if not far else 0): x = -W + .5 + (2 * W - 1) * i / (k - 1); fig(m, x, 32.15, z - .38, 2.35 + .2 * math.sin(i * 2.3), (LIML, LIME)[i % 2], ((-.2, .25 * (i % 3), -.05), (.2, .2 * (i % 2), -.05)), 0, (.06 * (i % 3 - 1), 1, 0), 4)
    bx(m, -W - 1.0, W + 1.0, 34.9, 35.6, z - 1.0, z, LIME, under=True); bx(m, -W - 1.6, W + 1.6, 35.6, 36.5, z - 1.6, z, LIML, under=True)
    if not far:
        for i in range(int(W * 2 / 1.1)): x = -W - .6 + i * 1.13; bx(m, x, x + .55, 35.0, 35.58, z - 1.45, z - 1.0, LIML, under=True)
    R(m, -W, W, 36.5, 44.2, z, LIME); s = 7 if big else 4; S = np.linspace(-W + 2.4, W - 2.4, s + (4 if big else 1))
    for x in S:
        bx(m, x - 1.25, x + 1.25, 37.4, 43.4, z - .16, z, LIMD); m.lathe(x, 40.4, z - .16, [(1.15, 0), (1.05, .22), (.8, .25), (.35, .5), (.01, .55)], 14 if not far else 7, LIML, axis=(0, 0, -1))
    for a, b in zip(S, S[1:]): bx(m, (a + b) / 2 - .22, (a + b) / 2 + .22, 36.6, 44.2, z - .28, z, LIML)
    bx(m, -W - .9, W + .9, 44.2, 45.3, z - .9, z, LIML, under=True); R(m, -W + .3, W - .3, 45.3, 49.2, z + .3, LIME); bx(m, -W - .1, W + .1, 49.2, 49.8, z - .1, z + 1.0, LIML)
    if not far:
        for i in range(int(W * 1.0)): x = -W + .9 + i * (2 * W - 1.8) / (int(W) - 1); m.lathe(x, 49.8, z + .3, [(.3, 0), (.42, .35), (.2, .7), (.02, .95)], 5, LIML); bx(m, x - .55, x + .55, 46.2, 48.4, z + .16, z + .3, LIMD)
def arc(far):
    m = M(11); X, Y, A, B, SA, SB = 22.4, 11.1, 7.3, 4.2, 21.9, 14.5; n = 16 if not far else 8
    arcside(m, X, Y, A, SA, far, True)
    for q in (-1, 1): group(m, q * 14.85, 6.4, -Y, 0 if q > 0 else 1, far); relief(m, *sorted((q * 9.6, q * 20.2)), 23.2, 28.9, -Y, 20 + q, far)
    turn(m, 0, 180); k = len(m.V); arcside(m, X, Y, A, SA, far, True)
    for q in (-1, 1): group(m, q * 14.85, 6.4, -Y, 2 if q > 0 else 3, far); relief(m, *sorted((q * 9.6, q * 20.2)), 23.2, 28.9, -Y, 24 + q, far)
    for d in (90, -90):
        k = len(m.V); arcside(m, Y, X, B, SB, far, False); [relief(m, *sorted((q * 4.9, q * 10.4)), 23.2, 28.9, -X, 30 + q + d, far, 5) for q in (-1, 1)]; relief(m, -4.4, 4.4, 23.2, 28.9, -X, 36 + d, far, 8); turn(m, k, d)
    k = len(m.V)      # inside: the great vault, the cross vault, the piers' inner faces with their columns of names
    barrel(m, A, SA, -Y, Y, 14 if not far else 7, 7, LIME, LIMS, far)
    for d in (90, -90):
        j = len(m.V); z = A      # (a pier's inner face, looking at the middle: laid out looking along −z at z = −A … seen from within)
        for q in (-1, 1):
            R(m, *sorted((q * B, q * Y)), -3, 14.5, z, LIME); R(m, *sorted((q * B, q * Y)), 14.5, SA, z, LIME)
            if not far:
                G = np.random.default_rng(d + q + 200)
                for c in range(3):
                    for r_ in range(16): x = q * (B + 1.0 + c * 2.1); w = G.uniform(.45, .8); R(m, x - w, x + w, 5.6 + r_ * .5, 5.74 + r_ * .5, z - .03, '#8d7552')
        archface(m, B, SB, SA, z, LIME, n); archring(m, B, .8, SB, z - .2, z, LIML, n); bx(m, -Y, Y, SA - .9, SA, z - .35, z, LIML, under=True); turn(m, j, d)
        j = len(m.V); barrel(m, B, SB, -X, -A, 9 if not far else 5, 4, LIME, LIMS, far)
        for q in (-1, 1): e = q * B; z0, z1 = (-X, -A) if q < 0 else (-A, -X); m.quad((e, -3, z1), (e, -3, z0), (e, SB, z0), (e, SB, z1), LIME)
        turn(m, j, d)
    inside = len(m.V)
    m.quad((-X, 49.2, Y), (X, 49.2, Y), (X, 49.2, -Y), (-X, 49.2, -Y), LIMD)
    for i in range(k, inside):      # the vaults hold the most light
        y = m.V[i][1]; u = m.N[i]; g = (.62 if y > 14 else .30 + .30 * max(0, y) / 14) * (1 + .22 * u[0] + .15 * u[2]); m.K[i] = (round(255 * min(1, max(.25, g))), 0, 0, 0); m.C[i] = m.C[i] * .5 + rgb('#ffae4e') * (np.mean(m.C[i]) / 205) * .5
    light(m, lambda x, y, z: (.50 - .30 * min(1, max(0, y - 3) / 28)) if y < 31 else .40 - .12 * (y - 31) / 5 if y < 36.4 else .30 - .14 * (y - 36.4) / 13, 0)
    for i in range(len(m.V)): m.C[i] = m.C[i] * [1.04, 1.0, .92]
    if far:      # (from down the avenue: deeper gold against the evening, or the haze takes it)
        for i in range(len(m.V)): m.C[i] = np.clip(m.C[i] * [1.12, .95, .72], 0, 255); m.K[i] = (min(255, round(m.K[i][0] * 1.5 + 20)), 0, 0, 0)
    # the flag of a July evening, hung in the great arch, and the flame under it
    for i in range(12 if not far else 3):
        n_ = 12 if not far else 3; a, b = -4.8 + 9.6 * i / n_, -4.8 + 9.6 * (i + 1) / n_; c = (RED, WHITE, BLUE)[int((i + .5) / n_ * 3)]; f = lambda u: .35 * math.sin(u * 1.4)
        for y0, y1 in ((12.5, 18), (18, 23), (23, 27.4)): m.quad((b, y0, f(b) * 1.4), (a, y0, f(a) * 1.4), (a, y1, f(a)), (b, y1, f(b)), c, .55, both=True)
    lx(m, -5.2, 5.2, 27.4, 27.65, -.12, .12, IRON); lx(m, -2.2, 2.2, 0, .45, -7.2, -3.6, '#6a645c'); lx(m, -1.7, 1.7, .45, .55, -6.8, -4, GILT, .4); m.lathe(0, .5, -7.6, [(.7, 0), (.62, .25), (.3, .3)], 9, BRONZE); m.lathe(0, .75, -7.6, [(.34, 0), (.42, .35), (.2, .9), (.02, 1.5)], 7, '#ffa640', 1)
    if not far:
        for i in range(16): a = i / 16 * 6.283; m.ball(math.cos(a) * 3.3, .3, -5.4 + math.sin(a) * 2.9, .36, (RED, WHITE, BLUE, '#e6b13c')[i % 4], 5, .15)
    return m


# ---------------------------------------------------------------------------------------------------------------- the Étoile's island
TILT = lambda x, z: -.0080 * x      # it leans a little with the ride round it (58.4 m in the west, 57.3 m in the east)
def band(m, r0, r1, dy0, dy1, col, seg, glow=0):      # a ring of paving: col(i) → colour
    for i in range(seg):
        a, b = i / seg * 2 * math.pi, (i + 1) / seg * 2 * math.pi; p = lambda r, t, d: (math.sin(t) * r, TILT(math.sin(t) * r, 0) + d, -math.cos(t) * r)
        m.quad(p(r0, a, dy0), p(r0, b, dy0), p(r1, b, dy1), p(r1, a, dy1), col(i), glow)
def star(far):
    m = M(21); s = 72 if not far else 36; q = s // 12; G = np.random.default_rng(4); T = lambda c: (lambda i: rgb(c) * (.95 + .1 * ((i * 7) % 5) / 4))
    ray = lambda f: (lambda i: rgb(SLAB if abs((i % q) + .5 - q / 2) < f * q / 2 else PAVE) * (.96 + .08 * ((i * 5) % 3) / 2))      # (a star of pale stone, a ray towards each avenue)
    band(m, 56, 56, .0, -1.6, T(KERB), s); band(m, 55.4, 56, .02, 0, T(KERB), s)
    for r0, r1, f in ((54.2, 55.4, None), (53.6, 54.2, 0), (51, 53.6, .12), (48.4, 51, .3)): band(m, r0, r1, .02, .02, T(PAVD) if f is None else T(SLAB) if f == 0 else ray(f), s)
    band(m, 48.0, 48.4, .17, .17, T(LIML), s); band(m, 48.4, 48.4, .17, 0, T(LIMD), s); band(m, 47.6, 48.0, .34, .34, T(LIML), s); band(m, 48.0, 48.0, .34, .16, T(LIMD), s)
    for r0, r1, f in ((43.6, 47.6, .4), (42.8, 43.6, 0), (33, 42.8, .7), (0.01, 33, 1)): band(m, r0, r1, .34, .34, T(SLAB) if f == 0 else ray(f), s, .05)
    light(m, lambda x, y, z: .04 + .22 * max(0, 1 - max(0, math.hypot(x, z) - 34) / 18), 0, AMBER, .4)
    n = 64      # bollards and chains round the monument's own ground; low lights in the pavement
    for i in range(n):
        a, b = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi; x, z = math.sin(a) * 46.4, -math.cos(a) * 46.4; X, Z = math.sin(b) * 46.4, -math.cos(b) * 46.4; y, Y = TILT(x, z) + .34, TILT(X, Z) + .34
        if (i % 8) in (3, 4): (m.lathe(x, y, z, [(.17, 0), (.15, .7), (.19, .78), (.02, 1.0)], 6 if not far else 4, '#5a5248')) if i % 8 == 3 else None; continue
        m.lathe(x, y, z, [(.17, 0), (.15, .7), (.19, .78), (.02, 1.0)], 6 if not far else 4, '#5a5248')
        if not far: mid = ((x + X) / 2, (y + Y) / 2 + .42, (z + Z) / 2); m.rod((x, y + .72, z), mid, .035, .035, 3, IRON); m.rod(mid, (X, Y + .72, Z), .035, .035, 3, IRON)
    for i in range(48): a = (i + .5) / 48 * 2 * math.pi; x, z = math.sin(a) * 54.8, -math.cos(a) * 54.8; m.lathe(x, TILT(x, z), z, [(.13, 0), (.13, .62), (.15, .64), (.15, .86), (.01, .92)], 6 if not far else 4, '#3a3f42'); m.lathe(x, TILT(x, z) + .64, z, [(.155, 0), (.155, .16)], 6 if not far else 4, WARM, 1)
    return m
def bed(far):      # a bed of flowers in a low box hedge, 9 m long, a little curved
    m = M(22); G = np.random.default_rng(8)
    for i in range(6): x = -4.5 + 1.5 * i; lx(m, x, x + 1.5, -.3, .42, -1.5, -1.15, GREEN); lx(m, x, x + 1.5, -.3, .42, 1.15, 1.5, '#35583f')
    for q in (-4.5, 4.2): lx(m, q, q + .3, -.3, .42, -1.2, 1.2, GREEN)
    m.quad((-4.3, .2, 1.2), (4.3, .2, 1.2), (4.3, .2, -1.2), (-4.3, .2, -1.2), '#3b5a34')
    for i in range(110 if not far else 30): x, z = G.uniform(-4.1, 4.1), G.uniform(-1.0, 1.0); c = (BLUE, WHITE, RED)[min(2, int((z + 1.0) / 2.0 * 3))]; c = '#4a62c0' if c == BLUE else c; m.lathe(x, .2, z, [(.05, 0), (.17 if not far else .3, .22), (.02, .34)], 5 if not far else 4, c, .06)
    return m


# ---------------------------------------------------------------------------------------------------------------- lamps and flags
def globe(m, x, y, z, r, s): m.lathe(x, y, z, [(.05, 0), (r * .5, .05), (r * .55, .1)], s, GILT); m.ball(x, y + .1 + r, z, r, '#fff0cc', s, 1); m.lathe(x, y + .1 + 2 * r, z, [(r * .4, -.03), (.02, .16)], 5, IRON)
def lamp(far):      # a candelabrum of five globes, nine metres
    m = M(31); s = 9 if not far else 5; m.lathe(0, 0, 0, [(.62, -.4), (.62, .25), (.42, .4), (.4, 1.2), (.24, 1.45), (.13, 1.9), (.10, 6.6), (.17, 6.7), (.07, 6.95), (.06, 7.9)], s, IRON); m.lathe(0, 1.45, 0, [(.27, 0), (.27, .12)], s, GILT); globe(m, 0, 7.9, 0, .34, s)
    for i in range(4): a = i * math.pi / 2; c, d = math.cos(a), math.sin(a); m.rod((0, 6.5, 0), (c * .55, 6.35, d * .55), .05, .045, 4, IRON); m.rod((c * .55, 6.35, d * .55), (c * .95, 6.75, d * .95), .045, .04, 4, IRON); globe(m, c * .95, 6.75, d * .95, .29, s)
    return m
def rostral(far):      # Concorde's column with a ship's prow on it, two lanterns: green bronze and gold
    m = M(32); s = 10 if not far else 6; m.box(0, -.8, 0, 2.0, 1.7, 2.0, LIMD); m.box(0, .9, 0, 2.3, .22, 2.3, LIML); m.lathe(0, 1.1, 0, [(.66, 0), (.66, .3), (.5, .5), (.44, 6.2), (.62, 6.5), (.72, 6.9)], s, BRONZE); m.box(0, 8.0, 0, 1.5, .22, 1.5, GILT)
    for y in (1.6, 4.6): m.lathe(0, y, 0, [(.56, 0), (.56, .22)], s, GILT)
    for q in (-1, 1): m.lathe(q * .3, 3.6, 0, [(.42, 0), (.34, .6), (.05, 1.35)], 6, GILT, .1, axis=(q, .25, 0)); m.rod((0, 6.2, 0), (q * 1.45, 6.5, 0), .08, .06, 4, GILT); m.lathe(q * 1.45, 6.5, 0, [(.13, 0), (.34, .5), (.38, .95)], 6, '#fff0cc', 1); m.lathe(q * 1.45, 7.45, 0, [(.46, 0), (.2, .3), (.03, .62)], 6, BRONZE)
    m.lathe(0, 8.22, 0, [(.5, 0), (.58, .3), (.2, .6), (.36, 1.0), (.02, 1.4)], s, GILT, .15); light(m, lambda x, y, z: .26 * max(0, 1 - y / 7), 0); return m
def flag(far):      # a tricolour on a white pole
    m = M(33); m.lathe(0, 0, 0, [(.3, -.4), (.26, .25), (.12, .35), (.06, 12.6)], 6 if not far else 4, '#e9e6df'); m.ball(0, 12.75, 0, .17, GILT, 6, .3); flagcloth(m, .08, 12.4, 0, 5.0, 3.3, 15 if not far else 6, (BLUE, WHITE, RED), glow=.3); return m
def banner(far):      # two flags crossed on a lamp post, at three metres
    m = M(34); m.lathe(0, 4.0, 0, [(.13, 0), (.13, .3)], 6, IRON)
    for q in (-1, 1):
        k = len(m.V); m.rod((0, 4.1, 0), (1.5, 5.9, 0), .035, .03, 4, GILT); flagcloth(m, 0, 0, 0, 1.7, 1.15, 9 if not far else 3, (BLUE, WHITE, RED), amp=.08, glow=.28, seed=q)
        j = len(m.V); [m.V.__setitem__(i, np.array([m.V[i][0] * .95 + .55 + (m.V[i][1] + .6) * .5, m.V[i][1] + 5.5 + m.V[i][0] * -.1, m.V[i][2]])) for i in range(j - 0 if j == k else k + 8, j)]; turn(m, k, 0 if q > 0 else 180)
    return m


# ---------------------------------------------------------------------------------------------------------------- cafés
def chair(m, x, z, deg, c, far):
    k = len(m.V); lx(m, -.22, .22, .42, .47, -.22, .22, c); lx(m, -.22, .22, .47, .9, .18, .22, c)
    if not far: [m.rod((a * .19, 0, b * .19), (a * .19, .43, b * .19), .02, .02, 3, '#7a5732') for a in (-1, 1) for b in (-1, 1)]
    turn(m, k, deg, x, 0, z)
def sitter(m, x, z, deg, c, skin, hair, s): k = len(m.V); m.lathe(0, .44, .03, [(.2, 0), (.19, .15), (.15, .3), (.21, .52), (.08, .6)], s, c); m.ball(0, 1.17, 0, .125, skin, s); m.ball(0, 1.21, .03, .13, hair, s); m.rod((-.1, .52, -.05), (-.1, .5, -.45), .08, .07, 4, '#39414f'); m.rod((.1, .52, -.05), (.1, .5, -.45), .08, .07, 4, '#39414f'); m.rod((-.1, .5, -.45), (-.1, .03, -.45), .06, .05, 4, '#39414f'); m.rod((.1, .5, -.45), (.1, .03, -.45), .06, .05, 4, '#39414f'); m.rod((.2, .88, 0), (.16, .74, -.38), .05, .04, 4, c); turn(m, k, deg, x, 0, z)
def terrace(kind):
    red, name = '#ffffff', 5 + kind      # (white stripes that take the paint they are placed with)
    def f(far):      # nine metres of a café: a canopy on brass posts, lamps under it, tables, people, box trees
        m = M(40 + kind); paint = lambda k: [m.K.__setitem__(i, (m.K[i][0], 255, m.K[i][2], 0)) for i in range(k, len(m.V))]; G = np.random.default_rng(name); s = 7 if not far else 4; W, D = 9.0, 4.2
        for x in (-W / 2 + .2, 0, W / 2 - .2): m.lathe(x, 0, -D / 2 + .15, [(.09, 0), (.05, .12), (.045, 2.75)], 5, GILT); m.lathe(x, 0, D / 2 - .15, [(.05, 0), (.045, 3.2)], 4, GILT)
        n = 12
        for i in range(n):
            a, b = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n; c = red if i % 2 else '#efe6d3'; k_ = len(m.V); m.quad((b, 2.75, -D / 2), (a, 2.75, -D / 2), (a, 3.3, D / 2), (b, 3.3, D / 2), c, .16); i % 2 and paint(k_); m.quad((a, 2.73, -D / 2), (b, 2.73, -D / 2), (b, 3.27, D / 2), (a, 3.27, D / 2), '#ffcf8a', .62)
            m.quad((b, 2.35 + .05 * (i % 2), -D / 2), (a, 2.35 + .05 * (i % 2), -D / 2), (a, 2.75, -D / 2), (b, 2.75, -D / 2), c, .34, both=True); i % 2 and paint(len(m.V) - 8)
        B = D / 2 - .1; bx(m, -W / 2 + .1, W / 2 - .1, 0, 3.2, B, B + .1, '#4a2f20'); bx(m, -W / 2 + .5, W / 2 - .5, 0, 1.12, B - .42, B, '#6b4429'); bx(m, -W / 2 + .45, W / 2 - .45, 1.12, 1.2, B - .5, B, '#c9b08a', under=True)      # behind the tables: the bar, shelves of bottles before a dim mirror, a door at each end
        for i in range(4):
            a = -W / 2 + 1.45 + i * 1.53; b = a + 1.43; R(m, a, b, 1.35, 2.85, B - .02, '#a8713a', .34, .2, '#d99a52'); [bx(m, a, b, y, y + .05, B - .2, B, '#7a5030') for y in (1.42, 1.92, 2.42)]; bx(m, b, b + .1, 1.2, 3.05, B - .16, B, '#7a5030')
            for y in (1.47, 1.97, 2.47):
                for u in range(7 if not far else 3): x = a + .12 + u * (1.2 / (6 if not far else 2)); h = .26 + .10 * G.random(); c = ('#2f6b4a', '#8a3a20', '#c98a2f', '#d8d2c0', '#27507a', '#5a2a3a')[G.integers(6)]; (m.lathe(x, y, B - .1, [(.045, 0), (.045, h * .6), (.018, h * .75), (.018, h)], 5, c, .22, .4)) if not far else bx(m, x - .05, x + .05, y, y + h, B - .14, B - .06, c, .2)
        for q in (-1, 1): x = q * (W / 2 - .75); R(m, x - .42, x + .42, .1, 2.5, B - .03, '#c98a48', .42, .3, '#e8b064'); [bx(m, x + e * .42 - .05, x + e * .42 + .05, 0, 2.6, B - .1, B, '#5a3a26') for e in (-1, 0, 1)]
        for i in range(7): x = -W / 2 + .7 + i * (W - 1.4) / 6; m.ball(x, 2.5, -D / 2 + .5, .12, '#fff0cc', 6 if not far else 4, 1); m.ball(x, 2.75, .7, .12, '#fff0cc', 5 if not far else 4, 1)
        for i in range(4):
            x = -W / 2 + 1.25 + i * 2.17
            for z in (-.95, 1.0):
                m.lathe(x, 0, z, [(.24, 0), (.04, .05), (.035, .68), (.36, .7), (.36, .74), (.01, .75)], s, '#e9e2d2' if z < 0 else '#d8c8a8'); m.lathe(x, .75, z, [(.05, 0), (.06, .13), (.01, .15)], 5, '#ffcf7a', 1)
                for q in (-1, 1):
                    chair(m, x + q * .62, z, 90 if q < 0 else -90, ('#c9a061', '#b98a4a')[i % 2], far)
                    if G.random() < .74: sitter(m, x + q * .62, z, -90 if q < 0 else 90, ('#2f4f8a', '#e8e1d2', '#8a2f3a', '#d8a53c', '#3f7a5c', '#3a3a44', '#c9704a')[G.integers(7)], ('#e8b98f', '#c98d62', '#8a5a3a', '#f0c8a4')[G.integers(4)], ('#3a2718', '#171310', '#8a5a2c', '#b98a4a')[G.integers(4)], s if not far else 4)
                    if not far: m.lathe(x + q * .16, .75, z + .12, [(.03, 0), (.045, .15)], 5, ('#d8a53c', '#8a2030', '#f4f1ea')[G.integers(3)], .3)
        for x in (-W / 2 - .35, W / 2 + .35): m.box(x, 0, -D / 2 + .4, .56, .55, .56, '#4d5a50'); m.ball(x, .95, -D / 2 + .4, .4, GREEN, s); m.ball(x, 1.5, -D / 2 + .4, .26, '#3b6248', s)
        for i in range(3): x = -W / 2 + 1.6 + i * 2.9; lx(m, x - .95, x + .95, 0, .5, -D / 2 - .12, -D / 2 + .2, '#4d5a50'); lx(m, x - .92, x + .92, .5, .82, -D / 2 - .1, -D / 2 + .18, GREEN)
        light(m, lambda x, y, z: .22 if .1 < y < 2.2 else 0, 0, tint=.3); return m
    return f


# ---------------------------------------------------------------------------------------------------------------- Concorde
def obelisk(far):      # twenty-three metres of rose granite, a tip of gold leaf
    m = M(51); w = lambda y: 1.25 - .43 * y / 21.6; Y0 = 9.4; k = len(m.V)
    for r, y0, y1, c in ((5.2, -.9, .5, LIML), (4.5, .5, .95, LIMD), (2.75, .95, 4.2, '#a98872'), (3.05, 4.2, 4.75, '#bd9a82'), (1.95, 4.75, 8.7, '#b08c75'), (2.2, 8.7, 9.4, '#c4a088')): m.box(0, y0, 0, 2 * r, y1 - y0, 2 * r, c)
    for d in range(4):
        j = len(m.V); a, b = w(0), w(21.6); G = np.random.default_rng(60 + d)
        for t in range(4): y0, y1 = 21.6 * t / 4, 21.6 * (t + 1) / 4; p, q = w(y0), w(y1); m.quad((p, Y0 + y0, -p), (-p, Y0 + y0, -p), (-q, Y0 + y1, -q), (q, Y0 + y1, -q), '#d6a384')
        m.add([(b, Y0 + 21.6, -b), (-b, Y0 + 21.6, -b), (0, Y0 + 24.4, 0)], [(0, .4, -1)] * 3, rgb('#ffc94f'), [0, 1, 2], .8, .6)
        if not far:
            for r_ in range(22):
                y = .7 + r_ * .93; p = w(y) + .015
                for c in (-1, 0, 1): x = c * p * .56; h = G.uniform(.35, .7); u = G.uniform(.14, .26); m.quad((x + u, Y0 + y, -p), (x - u, Y0 + y, -p), (x - u, Y0 + y + h, -p + .02 * h), (x + u, Y0 + y + h, -p + .02 * h), '#9a6a50')
            for y in (5.2, 7.6): R(m, -1.4, 1.4, y, y + .3, -1.97, GILT, .3)
            m.quad((1.6, 1.7, -2.77), (-1.6, 1.7, -2.77), (-1.6, 3.4, -2.77), (1.6, 3.4, -2.77), GILT, .3)
        turn(m, j, d * 90)
    light(m, lambda x, y, z: .52 - .34 * min(1, max(0, y) / 34), k, tint=.35)
    n = 24
    for i in range(n): a = i / n * 6.283; x, z = math.cos(a) * 7.4, math.sin(a) * 7.4; m.lathe(x, -.5, z, [(.09, 0), (.07, 1.5), (.13, 1.6), (.02, 2.0)], 5 if not far else 3, GILT); b = (i + 1) / n * 6.283; [m.rod((x, y, z), (math.cos(b) * 7.4, y, math.sin(b) * 7.4), .03, .03, 3, IRON) for y in ((.1, 1.0) if not far else (1.0,))]
    return m
def jet(m, a, b, top, r, far, glow=.9, n=7):      # a rope of water from a to b, over the height `top`
    a, b = np.array(a, float), np.array(b, float); n = n if not far else 4; q = [a + (b - a) * t + [0, 4 * (top - max(a[1], b[1])) * t * (1 - t) + 0, 0] for t in np.linspace(0, 1, n + 1)]
    for i, (u, v) in enumerate(zip(q, q[1:])): m.rod(u, v, r * (1 + .5 * i / n), r * (1 + .5 * (i + 1) / n), 4 if not far else 3, '#eaf6ff')
    for i in range(1): pass
def fountain(far):      # basin, two dishes on a drum of figures, gold on green, thirty ropes of water, all lit from below
    m = M(52); s = 32 if not far else 16; g = 16 if not far else 9
    m.lathe(0, 0, 0, [(9.2, -.9), (9.2, .25), (9.4, .35), (9.4, .95), (8.7, .95), (8.6, .4)], s, LIME); m.lathe(0, .55, 0, [(8.65, 0, '#3fa7b5'), (5, .02, '#7fd6d2'), (2.2, .03, '#ffe9b8')], s, WHITE, .62, .5); light(m, lambda x, y, z: .22, 0)
    k = len(m.V); m.lathe(0, .4, 0, [(1.75, 0), (1.75, .5), (1.2, .8), (1.0, 2.6), (1.3, 3.1)], g, BRONZE); m.lathe(0, 3.4, 0, [(.8, 0), (2.4, .35), (3.75, .75), (3.8, .98), (3.6, .98), (3.4, .85)], s // 2 * 2 if not far else 12, BRONZE); m.lathe(0, 4.36, 0, [(3.8, 0), (3.82, .09)], s, GILT, .35); m.lathe(0, 4.25, 0, [(3.6, 0, '#9fe0dc'), (.6, .02, '#fff0c8')], g, WHITE, .75, .5)
    m.lathe(0, 4.2, 0, [(.95, 0), (.7, .4), (.55, 1.7), (.8, 2.1)], g, BRONZE); m.lathe(0, 6.2, 0, [(.5, 0), (1.4, .28), (1.95, .55), (1.98, .7), (1.8, .7)], g, BRONZE); m.lathe(0, 6.85, 0, [(1.98, 0), (2.0, .08)], g, GILT, .4); m.lathe(0, 6.8, 0, [(1.8, 0), (.2, .02)], g, '#fff0c8', .8, .4); m.lathe(0, 6.8, 0, [(.4, 0), (.28, .9), (.5, 1.2), (.05, 1.4)], g, GILT, .35)
    for i in range(6):
        a = i / 6 * 6.283; c, d = math.cos(a), math.sin(a); j = len(m.V); fig(m, 0, 0, 0, 2.7, BRONZE, ((-.2, .3, -.1), (.2, .3, -.1)), 0, (0, 1, 0), 7 if not far else 4, GILT); turn(m, j, 90 - math.degrees(a) - 180 + 0, c * 1.95, .85, d * 1.95)
        if i % 1 == 0: j = len(m.V); fig(m, 0, 0, 0, 1.9, GILT, ((-.25, .5, -.1), (.25, .5, -.1)), 0, (0, 1, 0), 6 if not far else 4); m.lathe(0, 0, 0, [(.5, -.3), (.42, .1), (.1, .3)], 6, BRONZE); jet(m, (0, 1.1, 0), (0, 3.55, 4.0), 4.6, .07, far); turn(m, j, -90 - math.degrees(a + .52), math.cos(a + .52) * 6.6, .75, math.sin(a + .52) * 6.6)
    light(m, lambda x, y, z: .30, k, tint=.2); w = len(m.V)
    for i in range(18 if not far else 10): a = i / (18 if not far else 10) * 6.283; jet(m, (math.cos(a) * 3.7, 4.3, math.sin(a) * 3.7), (math.cos(a) * 5.6, .6, math.sin(a) * 5.6), 4.75, .075, far)
    for i in range(12 if not far else 7): a = i / (12 if not far else 7) * 6.283; jet(m, (math.cos(a) * 1.9, 6.85, math.sin(a) * 1.9), (math.cos(a) * 3.0, 4.3, math.sin(a) * 3.0), 7.1, .06, far)
    for i in range(5): a = i / 5 * 6.283; jet(m, (0, 8.0, 0), (math.cos(a) * 1.3, 6.9, math.sin(a) * 1.3), 9.8, .07, far)
    m.lathe(0, 8.0, 0, [(.1, 0), (.16, 1.4), (.03, 2.4)], 6, '#ffffff')
    for i in range(w, len(m.V)): m.K[i] = (218, 0, 0, 0)
    for i in range(20 if not far else 10): a = i / (20 if not far else 10) * 6.283; m.ball(math.cos(a) * 5.6, .62, math.sin(a) * 5.6, .42, '#f4fbff', 5, .8, 0, .5)
    return m
def city(far):      # a great city of France: a seated lady with a crown of towers on a small stone house
    m = M(53); m.box(0, -.9, 0, 5.6, 1.4, 5.6, LIMD); m.box(0, .5, 0, 4.7, 4.3, 4.7, LIME); m.box(0, 4.8, 0, 5.5, .35, 5.5, LIML); m.box(0, 5.15, 0, 4.6, .7, 4.6, LIME); s = 9 if not far else 5
    for d in range(4):
        k = len(m.V); R(m, -.8, .8, .5, 3.4, -2.37, LIMS); bx(m, -1.05, 1.05, 3.4, 3.75, -2.55, -2.35, LIML)
        if not far: [R(m, -2.35, 2.35, y, y + .08, -2.36, LIMS) for y in np.arange(1.1, 4.7, .62)]
        turn(m, k, d * 90)
    m.box(0, 5.85, .55, 2.4, 2.2, 1.9, LIMD); m.lathe(0, 5.85, -.2, [(1.45, 0), (1.3, 1.0), (1.05, 1.9), (.8, 2.3)], s, LIML); m.lathe(0, 7.5, .35, [(.95, 0), (.8, .6), (.62, 1.0), (.8, 1.8), (.7, 2.2), (.25, 2.5)], s, LIML); m.ball(0, 10.45, .3, .5, LIML, s); m.lathe(0, 10.75, .3, [(.5, 0), (.5, .45), (.42, .45)], 8, LIMD)
    m.rod((.8, 9.4, .3), (1.5, 8.4, -.5), .22, .17, 5, LIML); m.rod((1.6, 6.2, -.8), (1.6, 11.2, -.6), .08, .06, 5, GILT); m.rod((-.8, 9.4, .3), (-1.25, 8.0, -.6), .22, .17, 5, LIML); m.lathe(-1.3, 7.2, -1.0, [(.75, 0), (.6, .15), (.01, .25)], 9, LIMD, axis=(-.3, .1, -1)); light(m, lambda x, y, z: .42 - .26 * min(1, max(0, y) / 11), 0); return m

OB = (105.7, 1036.0); SHIFT = 62.5 * 1.045      # the obelisk, drawn thirty metres up the avenue's own axis so that it stands nearer the ride; a fountain that far each side of it
AX = np.array([math.sin(math.radians(AXIS)), -math.cos(math.radians(AXIS))])
RUNS = [((45, 1038), (25, 1084)), ((32, 1118), (68, 1136)), ((102, 1170), (140, 1187)), ((94, 938), (72, 983)), ((130, 921), (166, 938)), ((209, 948), (245, 966)), ((247, 1012), (217, 1070)), ((202, 1100), (174, 1160)), ((-22, 1131), (-11, 1149)), ((21, 1179), (36, 1187))]      # the old ditches' railings: an island each, a city at both ends
RISE = .34
RIVER = (4.0, 1167.0)      # where the ride turns to the river: a third fountain on a round island, a balustrade with two cities each side of it (the last two of RUNS)
HOTELS = ((175.6, 856.4), (270.1, 901.9))      # the twin palaces: the middle of each front
# (their floor: 37.3 m)
GREENS = (((88, 884), (56, 907)), ((34, 917), (-6, 922)))
class Ride:      # the ridden line, in the same metres: at(s, lat) → x, z; ele(s); level(x, z) the pavement's height beside its nearest point
    def __init__(s): from paris.seine import Ground; s.g = Ground(ROOT); s.at = s.g.at; s.ele = s.g.ele; s.q = np.array(s.g.q); s.e = np.array([p[2] for p in s.g.p])
    def level(s, x, z): return float(s.e[int(np.hypot(s.q[:, 0] - x, s.q[:, 1] - z).argmin())]) + .24
def isle(m, a, b, hw, L, far, up=0, step=3.0, e_=0):      # a kerbed island from a to b, round at its ends, cut to the land
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]); T = np.linalg.norm(b - a); n = max(4, int((T + 2 * hw) / (step if not far else step * 2))); S = []
    for i in range(n + 1): t = -hw + (T + 2 * hw) * (.5 - .5 * math.cos(math.pi * i / n)); e = min(hw, max(0, -t, t - T)); S.append((t, max(.02, hw * (1 - (e / hw) ** (e_ or (2 if hw < 6 else 3))) ** .5)))
    pt = lambda t, s, d=0: (lambda q: (q[0] - OB[0], L(*q) + RISE + up + d, q[1] - OB[1]))(a + u * t + v * s)
    k = 3 if hw > 6 else 1; G = np.random.default_rng(int(T * 7))
    for (t0, w0), (t1, w1) in zip(S, S[1:]):
        for q in (-1, 1):
            p = [pt(t0, q * w0), pt(t1, q * w1)]; m.quad(p[0], p[1], *[(x, y - 1.3, z) for x, y, z in p[::-1]], KERB, both=True); i0, i1 = q * max(0, w0 - .35), q * max(0, w1 - .35); A = [p[0], p[1], pt(t1, i1), pt(t0, i0)]; top(m, A, '#d6cebf')
        F = np.linspace(-1, 1, 2 * k + 1)
        for f0, f1 in zip(F, F[1:]):
            A = [pt(t0, f0 * max(0, w0 - .35)), pt(t1, f0 * max(0, w1 - .35)), pt(t1, f1 * max(0, w1 - .35)), pt(t0, f1 * max(0, w0 - .35))]; mid = abs(f0 + f1) / 2; top(m, A, rgb(SLAB if hw < 6 or mid < .3 else (PAVE, PAVD)[int(mid * 3 + t0 / 6) % 2]) * G.uniform(.95, 1.05), .03)
def isles(L):
    ride = Ride(); L2 = lambda x, z: max(L(x, z), ride.level(x, z) - .1)      # (on the wide pavements the stone lies at the road's height)
    def f(far):
        m = M(54); a, b = np.array(OB) - AX * (SHIFT + 24), np.array(OB) + AX * (SHIFT + 24); isle(m, a + AX * 20, b - AX * 20, 21, L, far, step=5)
        for p, q in RUNS:
            isle(m, p, q, 4.3, L, far)
        isle(m, (RIVER[0] - .5, RIVER[1]), (RIVER[0] + .5, RIVER[1]), 13.5, L2, far, step=1.5, e_=2)
        for p, q in GREENS: isle(m, p, q, 6.2, L2, far)
        for r in ((60, 1010), (170, 1090), (215, 1040), (165, 1010 - 45), (120, 1150)): isle(m, (r[0] - 3, r[1] - 1.4), (r[0] + 3, r[1] + 1.4), 2.6, L, far)      # refuges with a lamp
        return m
    return f
def rail(far):      # two and a half metres of stone balustrade
    m = M(57); lx(m, -1.27, 1.27, -.15, .24, -.24, .24, LIMD); lx(m, -1.3, 1.3, .9, 1.12, -.22, .22, LIML); lx(m, -1.3, -1.02, .24, .9, -.2, .2, LIME)
    for i in range(5 if not far else 2): x = -.72 + i * .43 if not far else -.4 + i * .9; m.lathe(x, .24, 0, [(.1, 0), (.17, .22), (.07, .5), (.12, .66)] if not far else [(.3, 0), (.2, .66)], 6 if not far else 3, LIME)
    light(m, lambda x, y, z: .2, 0); return m
REFUGE = ((60, 1010), (170, 1090), (215, 1040), (165, 965), (120, 1150))
WEDGE = [(11932 + 6.5 * i, 14914 - 9.5 * i) for i in range(11)]      # metres of the ride down and of the ride up that face each other where the avenue opens on the square
def wedge_at(ride, i, t): (a, b) = WEDGE[i]; p, q = np.array(ride.at(a, -10.4)), np.array(ride.at(b, -10.4)); u, v = ride.ele(a) + .30, ride.ele(b) + .30; e = p + (q - p) * t; return e[0], u + (v - u) * t, e[1]
def wedge(L):      # between the two ways of the avenue at the square's mouth: one long planted island, a kerb and paving round it, grass, a hedge and flowers down its middle
    ride = Ride()
    def f(far):
        m = M(58); G = np.random.default_rng(5); T = (0, .02, .16, .30, .42, .58, .70, .84, .98, 1); C = (KERB, SLAB, '#55753a', '#4d6b34', '#55753a', '#4d6b34', '#55753a', SLAB, KERB)
        W = lambda i, t, y=0: (lambda q: (q[0] - OB[0], q[1] + y, q[2] - OB[1]))(wedge_at(ride, i, t))
        n = len(WEDGE)
        for i in range(n - 1):
            for k in range(9): c = SLAB if i in (0, n - 2) and 0 < k < 8 else C[k]; top(m, [W(i, T[k]), W(i + 1, T[k]), W(i + 1, T[k + 1]), W(i, T[k + 1])], rgb(c) * G.uniform(.96, 1.04), .06)
            for t in (0, 1): a, b = W(i, t), W(i + 1, t); m.quad(a, b, (b[0], b[1] - 1.8, b[2]), (a[0], a[1] - 1.8, a[2]), KERB, .05, both=True)
            if not 0 < i < n - 2: continue
            for t in (.30, .70):      # hedges, flowers before them
                a, b = np.array(W(i, t)), np.array(W(i + 1, t)); w = .35
                for j in range(4 if not far else 2):
                    k = 4 if not far else 2; u, v = a + (b - a) * j / k, a + (b - a) * (j + 1) / k; c = (u + v) / 2; yaw = math.atan2(-(v - u)[2], (v - u)[0]); m.box(c[0], c[1] - .2, c[2], np.linalg.norm(v - u) + .05, .8, .7, GREEN if j % 2 else '#35583f', yaw=yaw)
                    for q in (-1, 1):
                        for e in (range(4) if not far else (1.5,)): z = u + (v - u) * (e + .5) / 4 + np.array([math.sin(yaw), 0, math.cos(yaw)]) * q * (.72 + .16 * (int(e) % 2)); m.lathe(z[0], z[1], z[2], [(.1, 0), (.27 if not far else .5, .22), (.03, .42)], 5 if not far else 4, ('#4a62c0', WHITE, '#d8404a')[i % 3], .16)
        for i, e in ((0, W(0, 0)), (n - 1, W(n - 1, 0))): a, b = W(i, 0), W(i, 1); m.quad(a, b, (b[0], b[1] - 1.8, b[2]), (a[0], a[1] - 1.8, a[2]), KERB, .05, both=True)
        return m
    return f
def rider(far):      # a gilded rider with a banner, on a tall plinth
    from paris.seine_kit import horse
    m = M(59); m.box(0, -.6, 0, 3.6, 1.0, 5.2, LIMD); m.box(0, .4, 0, 2.5, 3.3, 4.2, LIME); m.box(0, 3.7, 0, 2.9, .3, 4.6, LIML); light(m, lambda x, y, z: .40 - .06 * y, 0); k = len(m.V); horse(m, 0, 4.0, 0, 1.75, GILT, far, 1)
    fig(m, 0, 6.6, .1, 3.1, GILT, ((-.22, .3, -.2), (.2, .75, -.12)), 0, (0, 1, 0), 8 if not far else 5); m.rod((.62, 7.9, -.35), (.75, 13.4, -.1), .07, .05, 5, GILT); flagcloth(m, .75, 13.3, -.1, 2.0, 1.1, 6 if not far else 3, ('#e8c25a', '#d9a83e'), glow=.3)
    for i in range(k, len(m.V)): m.K[i] = (max(m.K[i][0], 88), 0, 170, 0)
    return m
def lines(L):      # lanes painted over the setts: round the middle, and out to the avenue, the bridge and the Tuileries
    def f(far):
        m = M(55); O = np.array(OB); V = np.array([-AX[1], AX[0]])
        def dash(p, q, w, on=3.2, off=5.5, col='#cfcabd'):
            p, q = np.array(p, float), np.array(q, float); T = np.linalg.norm(q - p); u = (q - p) / T; v = np.array([-u[1], u[0]]) * w / 2; t = 0
            while t < T - on: A = [p + u * t - v, p + u * (t + on) - v, p + u * (t + on) + v, p + u * t + v]; top(m, [(x - O[0], L(x, z) + .055, z - O[1]) for x, z in A], col); t += on + off
        for s in (-1, 1):
            for d in (26.5, 31): dash(O - AX * 96 + V * s * d, O + AX * 96 + V * s * d, .16)
            dash(O + AX * s * 98 - V * 34, O + AX * s * 98 + V * 34, .16)
        for s in (-1, 1): [dash(O - V * 60 + AX * (s * 4.5 + i * .0), O - V * 24 + AX * (s * 4.5), .16) for i in (0,)]; dash(O + V * 24 + AX * s * 4.5, O + V * 78 + AX * s * 4.5, .16)
        for c in (-1, 1):      # crossings to the obelisk's island
            for i in range(9): p = O + V * c * 22.2 + AX * (i - 4) * 1.05; dash(p, p + V * c * 11.9, .5, 11.5, 1)
        return m
    return f
def hotel(far):      # one of the twin palaces: an arcade, a colonnade over it, a pavilion with a pediment at each end, light behind the columns
    m = M(56); L, H1, H2, H3 = 48.0, 8.4, 19.6, 23.2; n = 8 if not far else 4; s = 10 if not far else 6
    lx(m, -L, L, -3, .3, -1.0, 26, LIMD); m.quad((-L, H3 - .4, 26), (L, H3 - .4, 26), (L, H3 + 1.6, 9), (-L, H3 + 1.6, 9), '#59616b'); m.quad((-L, H3 + 1.6, 9), (L, H3 + 1.6, 9), (L, H3 - .4, 3), (-L, H3 - .4, 3), '#59616b'); m.quad((-L, 0, 26), (L, 0, 26), (L, H3 - .4, 26), (-L, H3 - .4, 26), LIMD, both=True); [m.quad((e * L, 0, 0), (e * L, 0, 26), (e * L, H3, 26), (e * L, H3, 0), LIME, both=True) for e in (-1, 1)]
    N = 11; bay = 64 / N
    for i in range(N):
        x = -32 + bay * (i + .5); w = 1.75; k = len(m.V); archface(m, w, 5.2, H1, 0, LIME, n); [R(m, *sorted((q * w, q * bay / 2)), 0, H1, 0, LIME) for q in (-1, 1)]; R(m, -w, w, .2, 5.2, 1.6, WARM, .8, 0, AMBER); archface_glow(m, w, 5.2, 1.6, n)
        for q in (-1, 1): z = (1.6, 0) if q < 0 else (0, 1.6); m.quad((q * w, 0, z[0]), (q * w, 0, z[1]), (q * w, 5.2, z[1]), (q * w, 5.2, z[0]), LIML, .35)
        if not far: [R(m, *sorted((q * w, q * bay / 2)), y, y + .09, -.02, LIMS) for q in (-1, 1) for y in np.arange(.9, H1 - .4, .78)]
        R(m, -bay / 2, bay / 2, H1, H2, 3.2, '#e8a955', .50, 0, '#d98f3e'); R(m, -1.05, 1.05, 9.6, 13.6, 3.1, WARM, .95); R(m, -.95, .95, 14.9, 17.6, 3.1, WARM, .8)
        if not far: bx(m, -1.4, 1.4, 13.6, 14.1, 2.8, 3.2, LIML); R(m, -.04, .04, 9.6, 17.6, 3.05, LIMS); [R(m, -1.05, 1.05, y, y + .07, 3.05, LIMS) for y in (10.9, 12.2, 16.2)]
        turn(m, k, 0, x)
    for i in range(N + 1): x = -32 + bay * i; m.lathe(x, H1 + .5, .75, [(.82, 0), (.82, .3), (.64, .5), (.6, 6), (.52, 9.3), (.8, 9.8), (.95, 10.5)], s, LIML); bx(m, x - .9, x + .9, H1, H1 + .5, -.1, 1.7, LIML)
    for i in range(N if not far else 0): x = -32 + bay * i; [m.lathe(x + bay * (j + 1) / 6, H1 + .3, .1, [(.1, 0), (.15, .25), (.07, .5), (.11, .75)], 4, LIML) for j in range(5)]; bx(m, x + .8, x + bay - .8, H1 + 1.05, H1 + 1.25, -.05, .3, LIML)
    m.quad((-32, H2, 3.2), (-32, H2, 0), (32, H2, 0), (32, H2, 3.2), '#ffdc9c', .7, both=True)
    for q in (-1, 1):      # the pavilions
        k = len(m.V); W = 7.9; Z = -1.4; R(m, -W, W, 0, H1, Z, LIME); R(m, -W, W, H1, H2, Z, LIME); [m.quad((e * W, 0, a), (e * W, 0, b), (e * W, H2, b), (e * W, H2, a), LIME, both=True) for e, a, b in ((1, Z, 26), (-1, 26, Z))]
        for x in (-4.7, 0, 4.7):
            for y0, y1, g in ((1.0, 5.4, .8), (9.8, 13.8, .95), (15, 17.6, .7)): R(m, x - 1.05, x + 1.05, y0, y1, Z - .03, WARM, g, 0, AMBER); bx(m, x - 1.35, x + 1.35, y1, y1 + .4, Z - .35, Z, LIML); (R(m, x - .04, x + .04, y0, y1, Z - .06, LIMS), R(m, x - 1.05, x + 1.05, (y0 + y1) / 2, (y0 + y1) / 2 + .08, Z - .06, LIMS)) if not far else None
        for x in (-7, -2.35, 2.35, 7): m.lathe(x, H1 + .5, Z - .75, [(.82, 0), (.64, .5), (.6, 6), (.52, 9.3), (.8, 9.8), (.95, 10.5)], s, LIML); bx(m, x - .9, x + .9, H1, H1 + .5, Z - 1.6, Z, LIML)
        if not far: [R(m, -W, W, y, y + .09, Z - .02, LIMS) for y in np.arange(.9, H1 - .4, .78)]
        bx(m, -W - .3, W + .3, H1 - .3, H1, Z - 1.7, Z, LIML, under=True); bx(m, -W - .2, W + .2, H2, H3 - 1.1, Z - 1.6, 4, LIME, under=True); bx(m, -W - .8, W + .8, H3 - 1.1, H3 - .3, Z - 2.2, 4, LIML, under=True)
        m.add([(W + .8, H3 - .3, Z - 1.7), (-W - .8, H3 - .3, Z - 1.7), (0, H3 + 3.6, Z - 1.7)], [(0, 0, -1)] * 3, rgb(LIMD), [0, 1, 2]); [m.quad((e * (W + .9), H3 - .3, Z - 2.3), (0, H3 + 3.9, Z - 2.3), (0, H3 + 3.9, 6), (e * (W + .9), H3 - .3, 6), LIML, both=True) for e in (-1, 1)]; [m.quad((e * (W + .9), H3 - .3, Z - 2.3), (e * (W + .9), H3 + .3, Z - 2.3), (0, H3 + 4.5, Z - 2.3), (0, H3 + 3.7, Z - 2.3), LIML, both=True) for e in (-1, 1)]
        for i in range(5): fig(m, -3.8 + i * 1.9, H3 - .3, Z - 1.9, 1.5 + 1.5 * (1 - abs(i - 2) / 2), LIML, s=5)
        turn(m, k, 0, q * 40)
        k = len(m.V)      # its end: the same windows, courses, a cornice
        for x in (-9, -4.5, 0, 4.5, 9):
            for y0, y1, g in ((1.0, 5.4, .7), (9.8, 13.8, .8), (15, 17.6, .55)): R(m, x - 1.05, x + 1.05, y0, y1, -L - .06, WARM, g, 0, AMBER); bx(m, x - 1.35, x + 1.35, y1, y1 + .4, -L - .4, -L, LIML); bx(m, x - .05, x + .05, y0, y1, -L - .1, -L, LIMS)
        bx(m, -14, 13, H1 - .3, H1, -L - .5, -L, LIML, under=True); bx(m, -14, 13, H2, H2 + .5, -L - .5, -L, LIML, under=True); bx(m, -14, 13, H3 - 1.1, H3 - .3, -L - .9, -L, LIML, under=True)
        if not far: [R(m, -14, 13, y, y + .09, -L - .03, LIMS) for y in np.arange(.9, H1 - .4, .78)]
        turn(m, k, -90 if q > 0 else 90, 0, 0, 12)
    bx(m, -32, 32, H2, H3 - 1.1, -.2, 4, LIME, under=True); bx(m, -32, 32, H3 - 1.1, H3 - .3, -.9, 4, LIML, under=True); bx(m, -32, 32, H3 + .9, H3 + 1.15, -.3, .2, LIML); bx(m, -32, 32, H3 - .3, H3, -.3, .2, LIML)
    for i in range(64 if not far else 22): m.lathe(-31.5 + i * 63 / (63 if not far else 21), H3, -.05, [(.14, 0), (.2, .3), (.09, .6), (.15, .9)], 4, LIML)
    if not far: [bx(m, -32 + i * 1.0, -31.5 + i * 1.0, H3 - 1.55, H3 - 1.1, -.65, -.2, LIML, under=True) for i in range(64)]
    m.quad((-32, H1, 0), (-32, H1, 3.2), (32, H1, 3.2), (32, H1, 0), LIML, .5, both=True)
    k = 6      # flags over the arcade
    for i in range(k): x = -32 + 64 * (i + .5) / k * 1.0; m.rod((x, H1 + .9, -.2), (x, H1 + 3.4, -2.2), .05, .04, 4, GILT); [m.quad((x, H1 + 3.3 - j * .7, -2.1 + j * .5), (x, H1 + 3.3 - (j + 1) * .7, -2.1 + (j + 1) * .5), (x, H1 + .9 - (j + 1) * .6, -2.1 + (j + 1) * .5), (x, H1 + .9 - j * .6, -2.1 + j * .5), (RED, WHITE, BLUE)[j], .25, both=True) for j in range(3)]
    lx(m, -L - 1, L + 1, -4, .02, -4.6, 1, LIMD); [lx(m, a, b, .02, .95, -4.6, -4.2, LIML) for a, b in ((-L - 1, -34), (-30, -4), (4, 30), (34, L + 1))]
    light(m, lambda x, y, z: (.36 - .22 * min(1, max(0, y) / 8)) if y < 8.4 else (.34 - .18 * min(1, (y - 8.4) / 11)) if y < 19.7 else .20 - .08 * (y - 19.7) / 6 if z < 8 else .03, 0); return m
def archface_glow(m, half, spr, z, n):
    A = np.linspace(0, np.pi, n + 1); X, Y = -np.cos(A) * half, spr + np.sin(A) * half
    for i in range(n): m.add([(X[i + 1], Y[i + 1], z), (X[i], Y[i], z), (X[i], spr, z), (X[i + 1], spr, z)], [(0, 0, -1)] * 4, rgb(AMBER), [0, 2, 1, 0, 3, 2], .8)


# ---------------------------------------------------------------------------------------------------------------- the skyline
def eiffel(far):      # 330 m (placed 1.6 times that): never nearer than a mile, so its ironwork is few, stout members; lit from within
    m = M(61); half = lambda z: 62.5 * math.exp(-z / 78) + 2.2 * (1 - z / 330) + .8; leg = lambda z: max(.1, 12.5 * (1 - z / 118)) if z < 115 else 0; s = 4
    C = lambda z: ('#f2a94c', '#ffbd62', '#ffcf80')[0 if z < 57 else 1 if z < 200 else 2]
    def bar(a, b, r, z, g=.62): k = len(m.V); m.rod((a[0], a[2], a[1]), (b[0], b[2], b[1]), r, r, s, C(z)); [m.K.__setitem__(i, (round(255 * g), 0, 0, 0)) for i in range(k, len(m.V))]
    lv = (0, 14, 28, 42, 57, 72, 86, 101, 115, 133, 152, 172, 192, 212, 232, 254, 276) if far else (0, 57, 115, 192, 276); s = 4 if far else 3      # (the full model is the one for afar: nobody comes nearer)
    for z0, z1 in zip(lv, lv[1:]):
        a0, a1, l0, l1 = half(z0), half(z1), leg(z0), leg(z1); w = 1.15 if z0 < 115 else .95 if z0 < 200 else .8
        for sx in (-1, 1):
            for sy in (-1, 1):
                if l0 > 1:
                    Q = lambda h, l, z: [(sx * h, sy * h, z), (sx * (h - 2 * l), sy * h, z), (sx * (h - 2 * l), sy * (h - 2 * l), z), (sx * h, sy * (h - 2 * l), z)]
                    p, q = Q(a0, l0, z0), Q(a1, max(l1, .6), z1)
                    for k in range(4): bar(p[k], q[k], w, z0, .6); bar(p[k], q[(k + 1) % 4], w * .5, z0, .78); bar(p[(k + 1) % 4], q[k], w * .5, z0, .78); bar(q[k], q[(k + 1) % 4], w * .5, z0)
                else: bar((sx * a0, sy * a0, z0), (sx * a1, sy * a1, z1), w, z0, .66)
        if l0 <= 1:
            p = [(a0, a0, z0), (-a0, a0, z0), (-a0, -a0, z0), (a0, -a0, z0)]; q = [(a1, a1, z1), (-a1, a1, z1), (-a1, -a1, z1), (a1, -a1, z1)]
            for k in range(4): bar(p[k], q[(k + 1) % 4], .55, z0, .82); bar(p[(k + 1) % 4], q[k], .55, z0, .82); bar(q[k], q[(k + 1) % 4], .5, z0, .82)
            m.lathe(0, z0, 0, [(a0 * .5, 0), (a1 * .5, z1 - z0)], 5, '#e8963a', .42)      # (the lamps inside)
    for z, o, t in ((57, 5, 5), (115, 3, 4), (276, 3.5, 3.4)): h = half(z) + o; m.box(0, z - t * .4, 0, 2 * h, t, 2 * h, '#b87f3c', glow=.45); m.box(0, z + t * .6, 0, 2 * h + .8, 1.1, 2 * h + .8, '#ffe2a4', glow=.95)
    for ax in range(4):      # the great arches
        k = len(m.V); A = [(math.cos(i / 12 * math.pi) * 37, 13 + math.sin(i / 12 * math.pi) * 36) for i in range(13)]
        for (a, b), (c, d) in zip(A, A[1:]): h0, h1 = half(b), half(d); bar((a, -h0, b), (c, -h1, d), .9, 0, .85); bar((a * 1.09, -h0, b * 1.06 + 1), (c * 1.09, -h1, d * 1.06 + 1), .6, 0, .7)
        turn(m, k, ax * 90)
    h = half(276); m.box(0, 278, 0, 9, 8, 9, '#e8a24a', glow=.7); m.lathe(0, 286, 0, [(4.2, 0), (3.4, 4), (1.6, 8), (1.0, 14), (.7, 30), (.3, 44)], 7, '#ffcf80', .8); m.ball(0, 300, 0, 2.2, '#ffffff', 7, 1); return m
def sparkle(far):      # the hour's glitter: small stars all over the tower, as a piece of its own (not placed: whoever makes the moment shows and hides it, at ch_eiffel's place and scale)
    m = M(62); half = lambda z: 62.5 * math.exp(-z / 78) + 2.2 * (1 - z / 330) + .8; G = np.random.default_rng(9)
    for i in range(170 if far else 12): z = 300 * G.random() ** 1.5; h = half(min(z, 276)); lg = max(3, 25 * (1 - z / 118)) if z < 112 else h * 2; a = h - G.random() * min(2 * h, lg); b = (h + .8) * G.choice((-1, 1)); a *= G.choice((-1, 1)); x, y = (a, b) if G.random() < .5 else (b, a); m.lathe(x, z, y, [(.02, -1.3), (1.0, 0), (.02, 1.3)], 4, '#ffffff', 1)
    return m
def palais(far):      # the Grand Palais: a stone front with columns, a nave of iron and glass lit from inside, the dome, the flag
    m = M(63); L, W, H = 100, 27, 18; lx(m, -L, L, -4, H, -W, W, LIME); lx(m, -L - .7, L + .7, H - .8, H + 1, -W - .7, W + .7, LIML)
    for d in (0, 180):
        k = len(m.V); lx(m, -22, 22, -4, 20, -W - 8, -W, LIME); lx(m, -23, 23, 20, 21.6, -W - 9, -W, LIML); n = 30 if not far else 12
        for i in range(n):
            x = -97 + i * 194 / (n - 1)
            if abs(x) > 24: m.lathe(x, .6, -W - 2.4, [(1.05, 0), (.85, .5), (.72, 12), (1.1, 13.4)], 8 if not far else 5, LIML); R(m, x + 1.4, x + 4.4, 2, 11.6, -W - .06, WARM, .8, 0, AMBER)
        for a, b in ((-100, -23), (23, 100)): lx(m, a, b, -4, .6, -W - 3.8, -W, LIMD); lx(m, a, b, 14, H, -W - 3.6, -W, LIME)
        for x in (-13, 0, 13): j = len(m.V); R(m, -4.2, 4.2, 0, 11, 0, WARM, .85, 0, AMBER); archface_glow(m, 4.2, 11, 0, 8); archring(m, 4.2, .9, 11, -.5, 0, LIML, 8); turn(m, j, 0, x, 0, -W - 8.05)
        turn(m, k, d)
    for d in (90, -90):      # its ends: a portal between columns under the glass
        k = len(m.V); Z = -L - .05
        for x in np.linspace(-24, 24, 8): m.lathe(x, .6, Z - 1.6, [(1.1, 0), (.9, .5), (.76, 12), (1.15, 13.4)], 8 if not far else 5, LIML)
        lx(m, -26.5, 26.5, -4, .6, Z - 3, Z, LIMD); lx(m, -26.5, 26.5, 14, 17.6, Z - 2.8, Z, LIME); lx(m, -27.4, 27.4, 17.6, 18.8, Z - 3.6, Z, LIML)
        for x in np.linspace(-20.6, 20.6, 7): R(m, x - 2, x + 2, 1.5, 12.4, Z - .05, WARM, .8, 0, AMBER); bx(m, x - .12, x + .12, 1.5, 12.4, Z - .2, Z, '#3f6a5c'); bx(m, x - 2, x + 2, 8.2, 8.5, Z - .2, Z, '#3f6a5c')
        for i in range(1, 12): a = i / 12 * math.pi; m.rod((-math.cos(a) * 7, 19 + math.sin(a) * 5.4, -97.2), (-math.cos(a) * 24.4, 19 + math.sin(a) * 18.9, -97.2), .32, .32, 3, '#3f6a5c')
        for q in (.29, .64, 1): A = [(-math.cos(i / 12 * math.pi) * 24.5 * q, 19 + math.sin(i / 12 * math.pi) * 19 * q, -97.25) for i in range(13)]; [m.rod(u, v, .34, .34, 3, '#3f6a5c') for u, v in zip(A, A[1:])]
        turn(m, k, d)
    light(m, lambda x, y, z: .30 - .14 * min(1, max(0, y) / 20), 0); n = 12 if not far else 7; q = 24 if not far else 10
    P_ = [(-math.cos(i / n * math.pi) * 24.5, 19 + math.sin(i / n * math.pi) * 19) for i in range(n + 1)]; k0 = len(m.V)
    for (a, b), (c, d) in zip(P_, P_[1:]):
        for i in range(q):
            x0, x1 = -97 + i * 194 / q, -97 + (i + 1) * 194 / q; u = min(1, ((b + d) / 2 - 19) / 19); col = rgb('#ffd894') * (1 - u) + rgb('#8fd0c4') * u; m.quad((x1, b, a), (x0, b, a), (x0, d, c), (x1, d, c), col * (.93 if i % 2 else 1), .85 - .3 * u, .2, both=False)
    for e in (-1, 1):
        for (a, b), (c, d) in zip(P_, P_[1:]): m.add([(e * 97, b, a), (e * 97, d, c), (e * 97, 19, 0)], [(e, 0, 0)] * 3, rgb('#ffd894'), [0, 2, 1] if e < 0 else [0, 1, 2], .8)
    for i in range(q + 1):      # the ribs
        x = -97 + i * 194 / q
        for (a, b), (c, d) in zip(P_, P_[1:]): m.rod((x, b + .1, a * 1.006), (x, d + .1, c * 1.006), .3 if not far else .5, .3 if not far else .5, 3, '#3f6a5c')
    for a, b in P_[1:-1]: m.rod((-97, b + .1, a), (97, b + .1, a), .2 if not far else .32, .2 if not far else .32, 3, '#3f6a5c')
    s = 18 if not far else 10; D = [(19, 0), (18.4, 4), (16.6, 9), (12.8, 14), (7.4, 17.6), (2.4, 19)]; m.lathe(0, 35, 0, [(20, 0), (20, 2.2), (19, 2.2)], s, '#3f6a5c'); m.lathe(0, 37, 0, [(r, h, c) for (r, h), c in zip(D, ('#ffdf9c', '#ffd894', '#f0d8a0', '#c8dcb8', '#a0d4c4', '#8fd0c4'))], s, WHITE, .8, .2)
    for i in range(s):
        a = i / s * 6.283
        for (r, h), (r1, h1) in zip(D, D[1:]): m.rod((math.cos(a) * r * 1.01, 37 + h, math.sin(a) * r * 1.01), (math.cos(a) * r1 * 1.01, 37 + h1, math.sin(a) * r1 * 1.01), .26, .26, 3, '#3f6a5c')
    m.lathe(0, 56, 0, [(2.6, 0), (2.6, 3), (1.4, 5), (.2, 6), (.16, 17)], 8, LIML, .4); flagcloth(m, .2, 72.6, 0, 9, 6, 9, (BLUE, WHITE, RED), glow=.35); return m
def wheel(far):      # the big wheel at the Tuileries' gate: seventy metres of white light, forty-two cabins
    m = M(64); R0, Y = 31.5, 36.0; n = 42 if not far else 28; t = .34 if not far else .75
    for q in (-1, 1):
        for s in (-1, 1): m.rod((s * 13, -1.5, q * 5.2), (s * .5, Y, q * 2.6), .75, .5, 6, '#dfe6ee')
        m.rod((-7, 17, q * 3.95), (7, 17, q * 3.95), .3, .3, 4, '#dfe6ee')
    light(m, lambda x, y, z: .22 + .25 * max(0, 1 - y / 36), 0, '#cfe4ff', .3); m.lathe(0, Y, -3.4, [(1.6, 0), (1.6, 6.8)], 12 if not far else 8, '#ffffff', .8, axis=(0, 0, 1)); m.lathe(0, Y, -3.5, [(3.4, 0, '#ffe6b0'), (.1, -.1, '#ffffff')], 16 if not far else 8, WHITE, 1, axis=(0, 0, 1))
    p = lambda i, r, z: (math.sin(i / n * 6.28318) * r, Y + math.cos(i / n * 6.28318) * r, z); K = len(m.V)
    for z in (-1.5, 1.5):
        for i in range(n): m.rod(p(i, R0, z), p(i + 1, R0, z), t, t, 4 if not far else 3, '#ffffff'); (m.rod(p(i, R0 - 2.8, z), p(i + 1, R0 - 2.8, z), .16, .16, 3, '#bcd8ff'), m.rod(p(i, R0 - 2.8, z), p(i + 1, R0, z), .1, .1, 3, '#bcd8ff')) if not far else None
        for i in range(0, n, 2): m.rod(p(i, 1.6, z * 1.4), p(i, R0, z), .12 if not far else .3, .12 if not far else .3, 3, ('#9fc4ff', '#ffffff', '#ffb9b9')[i // 2 % 3])
    for i in range(K, len(m.V)): m.K[i] = (round(255 * .9), 0, 0, 0)
    for i in range(42 if not far else 21):
        a = i / (42 if not far else 21) * 6.28318; x, y = math.sin(a) * (R0 + .4), Y + math.cos(a) * (R0 + .4) - 2.1; m.box(x, y, 0, 1.7, 1.0, 2.1, '#f2f4f6', glow=.2); m.box(x, y + .95, 0, 1.6, .9, 2.0, '#ffe2a8', glow=.85); m.lathe(x, y + 1.85, 0, [(1.25, 0), (.1, .5)], 6 if not far else 4, WHITE, .3)
    lx(m, -15, 15, -1.2, 1.1, -7, 7, '#8a2430'); lx(m, -15.3, 15.3, 1.1, 1.4, -7.3, 7.3, GILT, .5); return m


def main():
    L = Land(); only = sys.argv[1:]
    keep('ch_arc', arc, 2600, 0, [44, '#ffcf8a', 1.0]); keep('ch_star', star, 700); keep('ch_bed', bed, 260, .3); keep('ch_lamp', lamp, 420, .5, [19, '#ffe0b0', 1.1]); keep('ch_rostral', rostral, 460, .8, [17, '#ffe0b0', 1.05]); keep('ch_flag', flag, 380, .1); keep('ch_banner', banner, 220)
    keep('ch_terrace', terrace(0), 260, .7, [9, '#ffc88a', 1.0]); keep('ch_rail', rail, 330); keep('ch_wedge', lambda far: wedge(L)(0), 500)      # (its middle lies far from it: the full model at every distance)
    keep('ch_rider', rider, 420, .7, [8, '#ffcf8a', .9])
    keep('ch_obelisk', obelisk, 1300, 0, [15, '#ffcf8a', 1.0]); keep('ch_fountain', fountain, 640, 0, [19, '#bfeee6', .9]); keep('ch_city', city, 520, .8, [8, '#ffcf8a', .8]); keep('ch_isles', isles(L), 700); keep('ch_lines', lines(L), 420); keep('ch_hotel', hotel, 1000, 0, [34, '#ffcf8a', .8])
    keep('ch_eiffel', eiffel, 9000); keep('ch_sparkle', sparkle, 9000); keep('ch_palais', palais, 1500); keep('ch_wheel', wheel, 2600, 0, [30, '#dfe9ff', .8])
    out = P('models/paris/champs.json'); json.dump({'format': 'street-kit-2', 'note': 'Paris, the Champs-Élysées: tools/paris/champs_kit.py', 'assets': ASSETS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, q in ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(w['i'])) // 6 for w in q], 'triangles', len(gzip.compress(json.dumps(q).encode(), mtime=0)) // 1024, 'KB')
    print(len(ASSETS), 'things,', os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
