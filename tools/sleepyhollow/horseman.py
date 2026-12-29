"""[sleepy hollow, 28 Dec 2026] The Headless Horseman on his great dark horse, sculpted as soft shapes that run into each other (so no joint shows), cut to triangles, and skinned to bones that js/world/toolbox/life/pursuer.js moves. His look is our own, from Irving's words alone:
a tall trooper in an old greatcoat, "mounted on a black horse of powerful frame". No blood, nothing torn: an empty collar. Metres; y up, z the way he rides, x to his left. The lantern he carries and the cloak are made in pursuer.js.
  python3 tools/sleepyhollow/horseman.py        → models/sleepyhollow/horseman.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = lambda *a: np.array(a, float)

# ---- the bones: name, parent, where its joint lies when he stands square
BONES = [('body', None, (0, 1.36, 0)), ('chest', 'body', (0, 1.36, .22)), ('hips', 'body', (0, 1.42, -.30)), ('neck1', 'chest', (0, 1.44, .58)), ('neck2', 'neck1', (0, 1.76, .86)), ('head', 'neck2', (0, 2.06, 1.10)),
         ('tail1', 'hips', (0, 1.55, -.92)), ('tail2', 'tail1', (0, 1.36, -1.10)), ('tail3', 'tail2', (0, 1.02, -1.18))]
for s, x in (('l', 1), ('r', -1)):
    BONES += [(f'f{s}1', 'chest', (.165 * x, 1.14, .47)), (f'f{s}2', f'f{s}1', (.165 * x, .56, .47)), (f'f{s}3', f'f{s}2', (.165 * x, .165, .455)), (f'h{s}1', 'hips', (.17 * x, 1.24, -.56)), (f'h{s}2', f'h{s}1', (.17 * x, .60, -.80)), (f'h{s}3', f'h{s}2', (.17 * x, .165, -.76))]
BONES += [('seat', 'body', (0, 1.72, -.02)), ('trunk', 'seat', (0, 1.90, -.03)), ('armr1', 'trunk', (-.215, 2.30, -.01)), ('armr2', 'armr1', (-.41, 2.10, .02)), ('handr', 'armr2', (-.60, 2.13, .25)), ('arml1', 'trunk', (.215, 2.30, -.01)), ('arml2', 'arml1', (.275, 2.02, .03)), ('handl', 'arml2', (.09, 1.93, .30))]
NAMES = [b[0] for b in BONES]; AT = {b[0]: V(*b[2]) for b in BONES}

# ---- soft shapes: signed distances, joined smoothly
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ell(p, c, r): q = (p - c) / r; l = np.sqrt((q ** 2).sum(-1)); g = np.sqrt((q ** 2 / np.asarray(r) ** 2).sum(-1)) + 1e-9; return l * (l - 1) / g
def cone(p, a, b, ra, rb, sx=1.0):
    """a rounded cone from a to b; sx: how wide sideways against its height"""
    s = np.array((1 / sx, 1, 1)); a, b, p = a * s, b * s, p * s; d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return (np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)) * min(1, sx)
def tube(p, pts, rs, k=.03, sx=1.0):
    o = None
    for (a, b), (ra, rb) in zip(zip(pts, pts[1:]), zip(rs, rs[1:])): d = cone(p, V(*a), V(*b), ra, rb, sx); o = d if o is None else smin(o, d, k)
    return o
def both(f, p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return f(q)      # left and right alike


def horse(p):
    d = ell(p, V(0, 1.33, .02), V(.295, .345, .62)); d = smin(d, ell(p, V(0, 1.31, .40), V(.265, .375, .34)), .12); d = smin(d, ell(p, V(0, 1.44, -.52), V(.275, .285, .40)), .14)
    d = smin(d, ell(p, V(0, 1.62, .30), V(.085, .125, .30)), .11); d = smin(d, ell(p, V(0, 1.24, .62), V(.17, .22, .15)), .09)      # withers, breast
    d = smin(d, tube(p, [(0, 1.40, .50), (0, 1.66, .76), (0, 1.90, .97), (0, 2.045, 1.10)], [.235, .185, .138, .105], .05, .62), .11)      # the neck, thin from the front
    d = smin(d, tube(p, [(0, 1.62, .54), (0, 1.90, .80), (0, 2.12, 1.03)], [.09, .075, .05], .04, .55), .07)      # its crest
    head = tube(p, [(0, 2.02, 1.10), (0, 1.90, 1.26), (0, 1.70, 1.47), (0, 1.60, 1.57)], [.118, .112, .075, .066], .04, .74); head = smin(head, both(lambda q: ell(q, V(.052, 1.86, 1.17), V(.052, .115, .10)), p), .035); head = smin(head, tube(p, [(0, 2.07, 1.16), (0, 1.78, 1.47), (0, 1.67, 1.60)], [.05, .042, .045], .03), .04)      # cheeks, the bridge of the nose
    head = np.maximum(head, -both(lambda q: ell(q, V(.055, 1.655, 1.612), V(.018, .026, .020)), p)); head = smin(head, both(lambda q: ell(q, V(.082, 1.955, 1.255), V(.018, .030, .034)), p), .02)      # nostrils, the ridge over the eye
    head = smin(head, both(lambda q: cone(q, V(.055, 2.10, 1.055), V(.078, 2.265, 1.075), .036, .008), p), .025); d = smin(d, head, .05)
    def fore(q):
        o = ell(q, V(.155, 1.27, .42), V(.115, .29, .185)); o = smin(o, tube(q, [(.165, 1.16, .47), (.165, .88, .475), (.165, .60, .478)], [.125, .078, .054], .05), .08); o = smin(o, ell(q, V(.165, .56, .482), V(.054, .068, .058)), .03)
        o = smin(o, tube(q, [(.165, .52, .47), (.165, .23, .458)], [.040, .034], .03), .03); o = smin(o, ell(q, V(.165, .185, .452), V(.043, .050, .052)), .025); return smin(o, cone(q, V(.165, .16, .46), V(.165, .075, .50), .036, .046), .02)
    def hind(q):
        o = ell(q, V(.15, 1.27, -.60), V(.145, .30, .255)); o = smin(o, tube(q, [(.165, 1.12, -.55), (.168, .92, -.58), (.17, .74, -.71), (.17, .61, -.785)], [.165, .118, .070, .054], .06), .09); o = smin(o, ell(q, V(.17, .605, -.805), V(.048, .075, .062)), .03)
        o = smin(o, tube(q, [(.17, .56, -.785), (.17, .24, -.762)], [.045, .038], .03), .03); o = smin(o, ell(q, V(.17, .185, -.765), V(.045, .050, .054)), .025); return smin(o, cone(q, V(.17, .16, -.755), V(.17, .075, -.715), .037, .047), .02)
    d = smin(d, both(fore, p), .055); d = smin(d, both(hind, p), .06)
    def hoof(q, z): y = q[..., 1]; r = .066 - .22 * (y - .0) * .16; e = np.hypot(q[..., 0] - .168, (q[..., 2] - z - (.055 - y) * .35) * .88) - r; return np.maximum(e, np.maximum(-y, y - .085)) - .004
    d = smin(d, both(lambda q: np.minimum(hoof(q, .505), hoof(q, -.712)), p), .010); d = smin(d, tube(p, [(0, 1.60, -.86), (0, 1.50, -1.00), (0, 1.34, -1.10)], [.06, .045, .03], .03), .05); return d


def rider(p):
    d = tube(p, [(0, 1.80, -.03), (0, 2.02, -.045), (0, 2.24, -.03)], [.185, .175, .20], .06, 1.22); d = smin(d, both(lambda q: ell(q, V(.13, 2.31, -.025), V(.135, .075, .10)), p), .07)      # his coat's body, its shoulders
    def skirt(q): return np.maximum(tube(q, [(.13, 1.80, -.04), (.30, 1.66, -.10), (.335, 1.47, -.20), (.345, 1.33, -.28)], [.15, .15, .175, .20], .06, .30), 1.30 + .10 * q[..., 2] - q[..., 1])
    d = smin(d, both(skirt, p), .08); d = smin(d, tube(p, [(0, 1.84, -.20), (0, 1.74, -.42), (0, 1.60, -.70)], [.15, .15, .13], .06, 1.35), .09)      # the skirts of the coat over his thighs and behind him
    def leg(q): o = tube(q, [(.17, 1.77, .06), (.325, 1.60, .30)], [.105, .088], .04); o = smin(o, tube(q, [(.325, 1.60, .30), (.375, 1.36, .20), (.375, 1.08, .06)], [.092, .080, .060], .04), .04); return smin(o, tube(q, [(.375, 1.06, .04), (.38, 1.00, .13), (.385, .985, .245)], [.055, .05, .040], .03), .035)
    d = np.minimum(d, both(leg, p)); boot = both(lambda q: np.maximum(np.abs(np.linalg.norm((q - V(.345, 1.555, .27)) * V(1, .5, 1), axis=-1) - .108) - .012, np.abs(q[..., 1] - 1.555 + .3 * (q[..., 2] - .27)) - .055), p); d = smin(d, boot, .015)      # the turned-down tops of his boots
    for x in (1, -1):
        S, E, W = ((.215, 2.30, -.01), (.275, 2.02, .03), (.09, 1.93, .30)) if x > 0 else ((-.215, 2.30, -.01), (-.41, 2.10, .02), (-.60, 2.13, .25)); d = smin(d, tube(p, [S, E], [.088, .072], .04), .05); d = smin(d, tube(p, [E, W], [.072, .058], .04), .035)
        S, E, W = V(*S), V(*E), V(*W); u = (W - E) / np.linalg.norm(W - E); t = (p - W) @ u; r = np.linalg.norm(p - W - t[..., None] * u, axis=-1); d = np.minimum(d, np.maximum(np.abs(r - .078 - .10 * np.maximum(0, -t)) - .010, np.abs(t + .075) - .060)); d = smin(d, ell(p, W + u * .045, V(.043, .043, .062)), .02)      # wide cuffs, gloves
    # the empty collar: a high standing ring, open, dark inside; two capes over the shoulders
    y = p[..., 1]; r = np.hypot(p[..., 0], (p[..., 2] + .03) * 1.12); ring = np.maximum(np.abs(r - .098 - .16 * np.maximum(0, y - 2.38)) - .013, np.abs(y - 2.425 + .10 * (p[..., 2] + .03)) - .075) - .004; cape = np.maximum(np.abs(r - (.12 + .62 * np.clip(2.39 - y, 0, 1) ** .8)) - .011, np.maximum(2.215 - y, y - 2.385)) - .003
    d = smin(d, cape, .018); hole = np.maximum(r - .092, 2.33 - y); d = np.maximum(d, -hole); return np.minimum(d, ring)


def cut(f, lo, hi, h, tris):
    from skimage import measure; import fast_simplification as fs
    n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; D = np.empty(n, np.float32)
    for i in range(0, n[0], 24): D[i:i + 24] = f(np.stack(np.meshgrid(ax[0][i:i + 24], ax[1], ax[2], indexing='ij'), -1))
    v, t, _, _ = measure.marching_cubes(D, 0, spacing=(h, h, h)); v += np.array(lo); t = t[:, ::-1]; v, t = fs.simplify(v.astype(np.float32), t.astype(np.int32), target_reduction=1 - tris / len(t), agg=4)
    for _ in range(2): v = v - f(v.astype(float))[:, None].astype(np.float32) * grad(f, v)      # (back onto the true shape)
    n = grad(f, v); e = v[t]; g = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); t = t if (g * n[t].sum(1)).sum() > 0 else t[:, ::-1]; print('  ', len(v), 'corners', len(t), 'triangles'); return v.astype(float), t, n
def grad(f, v, e=.004): v = np.asarray(v, float); g = np.stack([f(v + d) - f(v - d) for d in np.eye(3) * e], -1); return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)


# ---- which bones carry a corner: nearness to each bone's own stretch, only among those that may
SEG = {'body': ((0, 1.40, -.12), (0, 1.40, .10)), 'chest': ((0, 1.38, .28), (0, 1.38, .52)), 'hips': ((0, 1.44, -.40), (0, 1.44, -.80)), 'neck1': ((0, 1.50, .64), (0, 1.72, .83)), 'neck2': ((0, 1.80, .90), (0, 1.98, 1.04)), 'head': ((0, 2.06, 1.14), (0, 1.62, 1.58)), 'tail1': ((0, 1.55, -.95), (0, 1.40, -1.08))}
for s, x in (('l', 1), ('r', -1)):
    SEG.update({f'f{s}1': ((.165 * x, 1.12, .47), (.165 * x, .60, .475)), f'f{s}2': ((.165 * x, .52, .47), (.165 * x, .21, .457)), f'f{s}3': ((.165 * x, .13, .47), (.165 * x, .02, .51)), f'h{s}1': ((.17 * x, 1.16, -.56), (.17 * x, .66, -.76)), f'h{s}2': ((.17 * x, .55, -.785), (.17 * x, .21, -.762)), f'h{s}3': ((.17 * x, .13, -.745), (.17 * x, .02, -.71))})
SEGR = {'seat': ((0, 1.76, -.03), (0, 1.80, -.03)), 'trunk': ((0, 1.96, -.03), (0, 2.42, -.03)), 'armr1': ((-.235, 2.28, 0), (-.39, 2.12, .015)), 'armr2': ((-.425, 2.10, .04), (-.585, 2.125, .23)), 'handr': ((-.61, 2.13, .265), (-.64, 2.135, .30)), 'arml1': ((.225, 2.27, 0), (.272, 2.05, .025)), 'arml2': ((.265, 2.01, .05), (.11, 1.94, .27)), 'handl': ((.085, 1.93, .32), (.06, 1.92, .36))}
def carry(v, seg, k, away):
    N = list(seg); D = np.stack([cone(v, V(*seg[n][0]), V(*seg[n][1]) + 1e-4, 0, 0) + away(n, v) for n in N], -1)
    w = np.exp(-k * (D - D.min(1, keepdims=True))); o = np.argsort(-w, axis=1)[:, :3]; q = np.take_along_axis(w, o, 1); q /= q.sum(1, keepdims=True); return np.array([NAMES.index(n) for n in N])[o], q
P_ = lambda a: np.maximum(0, a)
def horse_away(n, v):
    """how much farther off a bone counts where it has no business: no hard border anywhere"""
    x, y, z = v.T
    if len(n) == 3 and n[0] in 'fh' and n[1] in 'lr': s = 1 if n[1] == 'l' else -1; return 4 * P_(-x * s) + (3 * P_(.20 - z) + 1.6 * P_(y - 1.02) if n[0] == 'f' else 3 * P_(z + .24) + 1.3 * P_(y - 1.12))
    if n in ('neck1', 'neck2', 'head'): return 3 * P_(.52 - z) + 3 * P_(1.34 - y)
    if n == 'tail1': return 4 * P_(z + .93)
    return 1.6 * P_(1.02 - y)
def rider_away(n, v):
    x, y, z = v.T
    if n[:3] == 'arm' or n[:4] == 'hand': s = 1 if 'l' in n[3:5] else -1; s = {'arml1': 1, 'arml2': 1, 'handl': 1}.get(n, -1); return 4 * np.minimum(P_(.18 - x * s), P_(.20 - z)) + 5 * P_(1.84 - y) + 4 * P_(-x * s - .02)
    return 0 * x

C = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def paint_horse(v, n):
    x, y, z = v.T; c = np.tile(C('#2b2c33'), (len(v), 1)); r = np.random.default_rng(5); k = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1)[:, None]
    dap = np.sin(x * 31 + 3 * np.sin(z * 9)) * np.sin(y * 29 + 2) * np.sin(z * 27 + 2 * np.sin(y * 11)); c = c * (1 + .16 * np.clip(dap, -1, 1)[:, None]); c = c + (C('#3b3d47') - c) * .55 * k(1.35, 1.62, y) * k(.9, .2, np.abs(z)); c = c + (C('#17181d') - c) * .8 * k(.62, .40, y)      # paler over the back, dark legs
    c[y < .088] = C('#1c1917'); c = c + (C('#4c4b50') - c) * .7 * k(1.52, 1.64, z) * k(1.86, 1.72, y); eye = np.linalg.norm(np.c_[np.abs(x), y, z] - V(.088, 1.925, 1.262), axis=1) < .022; c[eye] = C('#ff8a2e')
    strap = (z > 1.0) & (y > 1.55) & ((np.abs((y - 2.02) - 1.05 * (z - 1.16)) < .013) | (np.abs((y - 1.74) - 1.05 * (z - 1.45)) < .012) | (np.abs((y - 1.90) + .92 * (z - 1.27) - .012) < .010) & (np.abs(x) > .05)); c[strap] = C('#6f5a3d'); return c
def paint_rider(v, n):
    x, y, z = v.T; a = np.abs(x); c = np.tile(C('#3a4650'), (len(v), 1)); bone = C('#a89a7c'); boot = C('#1c1a1a'); leg = (y < 1.79) & (a > .13) & ((z > .13) | (y < 1.42) & (a > .30) & (z > -.02)); c[leg] = C('#8f8468'); c[leg & (y < 1.60)] = boot; c[leg & (y < 1.615) & (y > 1.49) & (z > .14)] = C('#5a4630'); c[(y < 1.12)] = boot
    front = (z > .06) & (a < .115) & (y > 1.84) & (y < 2.30) & (n[:, 2] > .3); c[front & (a > .028)] = bone; c[front & (a <= .028)] = C('#59513f'); but = front & (np.abs(a - .085) < .014) & (np.abs((y * 9) % 1 - .5) < .13); c[but] = C('#d9b25a')
    belt = (np.abs((y - 2.06) - 1.05 * x) < .030) & (np.abs(x) < .20) & (z > .02) & (y > 1.86) & (y < 2.33); c[belt] = C('#cfc4a4'); waist = (np.abs(y - 1.865) < .022) & (z > -.3) & (a < .26); c[waist] = C('#5a4630')
    for W, E in ((V(.09, 1.93, .30), V(.275, 2.02, .03)), (V(-.60, 2.13, .25), V(-.41, 2.10, .02))): u = (W - E) / np.linalg.norm(W - E); t = (v - W) @ u; r = np.linalg.norm(v - W - t[:, None] * u, axis=1); c[(t > -.142) & (t < -.012) & (r < .13) & (r > .055)] = bone; c[(t >= -.012) & (r < .09) & (t < .13)] = C('#3b2f26')
    r = np.hypot(x, z + .03); c[(y > 2.352) & (r < .135)] = C('#544c3c'); c[(y > 2.31) & (r < .096)] = C('#07070a'); hem = (y < 2.245) & (y > 2.205) & (a < .34) & (r > .19); c[hem] = c[hem] * .75; return c


def locks():
    """mane, forelock and tail: tapering locks, three-sided; the fourth number of each corner says how far it may blow"""
    r = np.random.default_rng(11); P, T, C_, B, W, F = [], [], [], [], [], []
    def lock(pts, rad, bones, col, flow):
        n = len(pts); pts = np.array(pts, float); base = len(P); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
        for i in range(n):
            a = np.cross(d[i], V(.2, .1, 1)); a /= np.linalg.norm(a); b = np.cross(d[i], a); t = i / (n - 1); q = rad * (1 - t ** 1.6) * (.75 + .5 * math.sin(math.pi * min(1, t * 1.5))) + .0015
            for j in range(3): g = j * 2.094 + .4; P.append(pts[i] + (a * math.cos(g) * 1.5 + b * math.sin(g) * .6) * q); C_.append(C(col) * (.85 + .4 * r.random())); bn, bw = bones(t); B.append(bn); W.append(bw); F.append(flow * t)
        for i in range(n - 1):
            for j in range(3): a, b, c, e = base + i * 3 + j, base + i * 3 + (j + 1) % 3, base + (i + 1) * 3 + j, base + (i + 1) * 3 + (j + 1) % 3; T.extend([(a, b, c), (b, e, c)])
    ix = NAMES.index; crest = [V(0, 1.72, .60), V(0, 1.93, .765), V(0, 2.10, .95), V(0, 2.17, 1.04)]; at = lambda u: np.array([np.interp(u, np.linspace(0, 1, 4), [q[k] for q in crest]) for k in range(3)])
    for q in range(34):
        u = q / 33; s = at(u) - V(0, .035, 0); side = 1 if q % 3 else -1; long = .30 + .12 * r.random(); w = max(0, min(1, (u - .15) / .5)); p = [s + V(side * (.03 + .05 * math.sin(t * 2.4)), .035 * math.sin(t * 3.1) - long * .62 * t ** 1.3, -long * .60 * t + .03 * (r.random() - .5)) for t in np.linspace(0, 1, 6)]
        hb = max(0, (u - .72) / .28); lock(p, .026, lambda t: ((ix('neck1'), ix('neck2'), ix('head')), ((1 - w) * (1 - hb), w * (1 - hb), hb)), '#1d1e24', .20)
    for q in range(5): lock([V((q - 2) * .018, 2.17, 1.08) + V((q - 2) * .014 * t, .02 * math.sin(3 * t) - .20 * t, .15 * t) for t in np.linspace(0, 1, 5)], .016, lambda t: ((ix('head'), 0, 0), (1, 0, 0)), '#1d1e24', .06)
    for q in range(26):
        g = q * 2.4; o = .055 * math.sqrt(q / 26); e = V(math.cos(g) * o, 0, math.sin(g) * o); L = .92 + .25 * r.random(); p = []
        for t in np.linspace(0, 1, 9): y = 1.53 - L * t ** 1.15 * .98; z = -.95 - .19 * math.sin(min(1, t * 1.5) * math.pi / 2) - .05 * t; p.append(V(0, y, z) + e * (1 + 1.6 * math.sin(t * 2.6)))
        def tb(t): a = np.interp(t, [0, .25, .6, 1], [0, 1, 2, 2]); i = int(min(1, a)); f = a - i; return ((ix('tail1') + i, ix('tail1') + i + 1, 0), (1 - f, f, 0))
        lock(p, .030, tb, '#191a20', .34)
    # the reins: from his left hand to the bit; and the stirrups' leathers
    for x in (1, -1):
        a, b = V(.07, 1.915, .33), V(.066 * x, 1.70, 1.485); mid = lambda t: a + (b - a) * t - V(0, .10 * math.sin(math.pi * t), 0) + V(.10 * x * math.sin(math.pi * t), 0, 0); n = 9; pts = [mid(t) for t in np.linspace(0, 1, n)]; base = len(P)
        for i, q in enumerate(pts):
            t = i / (n - 1)
            for j in range(3): g = j * 2.094; P.append(q + V(math.cos(g) * .010, math.sin(g) * .010, 0)); C_.append(C('#6f5a3d')); B.append((ix('handl'), ix('head'), 0)); W.append((1 - t, t, 0)); F.append(0)
        for i in range(n - 1):
            for j in range(3): a_, b_, c_, e_ = base + i * 3 + j, base + i * 3 + (j + 1) % 3, base + (i + 1) * 3 + j, base + (i + 1) * 3 + (j + 1) % 3; T.extend([(a_, b_, c_), (b_, e_, c_)])
    P, T = np.array(P), np.array(T); n = np.zeros_like(P); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3): np.add.at(n, T[:, k], g)
    return P, T, n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9), np.array(C_), np.array(B), np.array(W, float), np.array(F, float)


def write(tris=(16000, 20000), far=(2600, 1900), name='horseman'):
    parts = []; b64 = lambda a: base64.b64encode(a.tobytes()).decode(); out = {'format': 'bikefree-skinned-1', 'note': 'GENERATED by tools/sleepyhollow/horseman.py', 'scale': 8192, 'bones': [{'name': n, 'parent': NAMES.index(p) if p else -1, 'at': [round(v, 4) for v in a]} for n, p, a in BONES]}
    hair = locks()
    for lod, (a, b) in (('near', tris), ('far', far)):
        S = []; h = .0105 if lod == 'near' else .016
        v, t, n = cut(horse, (-.44, -.03, -1.2), (.44, 2.33, 1.75), h, a); B, W = carry(v, SEG, 20, horse_away); S.append((v, t, n, paint_horse(v, n), B, W, np.zeros(len(v))))
        v, t, n = cut(rider, (-.80, .90, -.95), (.56, 2.56, .50), h, b); B, W = carry(v, SEGR, 34, rider_away); S.append((v, t, n, paint_rider(v, n), B, W, np.zeros(len(v)))); S.append(hair)
        o = 0; T = []
        for q in S: T.append(q[1] + o); o += len(q[0])
        v, n, c, B, W, F = (np.concatenate([q[i] for q in S]) for i in (0, 2, 3, 4, 5, 6)); T = np.concatenate(T); w = np.round(W * 255).astype(int); w[:, 0] += 255 - w.sum(1)
        out[lod] = {'n': len(v), 'tris': len(T), 'p': b64(np.round(v * 8192).astype('<i2')), 'm': b64(np.round(np.clip(n, -1, 1) * 127).astype(np.int8)), 'c': b64(np.clip(np.round(c), 0, 255).astype(np.uint8)), 'b': b64(B.astype(np.uint8)), 'w': b64(np.clip(w, 0, 255).astype(np.uint8)), 'f': b64(np.round(F * 255).astype(np.uint8)), 'i': b64(T.astype('<u2'))}; assert len(v) < 65536; print(lod, len(v), 'corners', len(T), 'triangles')
    f = os.path.join(ROOT, f'models/sleepyhollow/{name}.json'); os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(out, open(f, 'w'), separators=(',', ':')); import gzip; print(os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), 9, mtime=0)) // 1024, 'KB zipped')
if __name__ == '__main__': write()
