"""What a rider wears on his head: three helmets, three pairs of glasses, a cap, and hair that is more than paint. One set for men and one for women (the cast shares a skull each): models/look/gear-m.bin, gear-f.bin.
  python3 gear.py <rocketbox folder> <npz folder>
Head's own axes: x left, y up, z ahead, origin at the skull's middle, standing. Each piece is a range of one mesh; its corners' part says what colours it (rider-look.js)."""
import sys, os, numpy as np
from lib import *
import helmet as H
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
P = dict(wool=53, wall=54, shell=6, accent=48, liner=49, lens=50, frame=51, hair=44, top=52, cap=45, brim=46)

def headOf(hp, eye):
    """The measures gear is built to."""
    tm = np.abs(hp[(np.abs(hp[:, 1] - eye[1]) < .015) & (hp[:, 2] > eye[2] - .09) & (hp[:, 2] < eye[2] - .045)][:, 0]).max()
    return dict(top=hp[:, 1].max(), half=np.percentile(np.abs(hp[hp[:, 1] > .03][:, 0]), 98), back=-np.percentile(hp[hp[:, 1] > .02][:, 2], 1), front=np.percentile(hp[hp[:, 1] > .055][:, 2], 99), eye=np.array([0, eye[1], eye[2]]), temple=tm, nose=hp[np.abs(hp[:, 1] - eye[1]) < .02][:, 2].max(), hp=hp)

def band(pts, w=.0055):
    from scipy.interpolate import CubicSpline
    pts = np.array(pts); t = np.linspace(0, 1, 11); c = CubicSpline(np.linspace(0, 1, len(pts)), pts)(t); tg = unit(np.gradient(c, axis=0)); out = unit(c * np.array([1, .15, 0])); sd = unit(np.cross(tg, out)); vv = np.stack([c + sd * w * s + out * o for o, s in ((.0014, -1), (.0014, 1), (-.0004, 1), (-.0004, -1))], 1).reshape(-1, 3); ff = []
    for i in range(len(t) - 1):
        for j in range(4): a, b2 = i * 4 + j, i * 4 + (j + 1) % 4; ff += [[a, a + 4, b2], [b2, a + 4, b2 + 4]]
    return vv, np.array(ff)

def outward(v, f, c=0): return f if ((v - c) * normals(v, f)).sum() > 0 else f[:, ::-1]
def piece(v, f, part, tone=1., gloss=.12): return dict(v=np.asarray(v, float), f=np.asarray(f), part=np.full(len(v), P[part]), tone=np.full(len(v), float(tone)) if np.isscalar(tone) else tone, gloss=np.full(len(v), gloss))
def both(v, f, d=.003): n = normals(v, f); return np.concatenate([v, v - n * d]), np.concatenate([f, f[:, ::-1] + len(v)])
def less(p, n):
    if len(p['f']) <= n: return p
    q = decimate(dict(v=p['v'], f=p['f'], c_uv=np.zeros((len(p['f']), 3, 2)), a_t=np.stack([p['tone'], p['gloss']], 1)), n); return dict(v=q['v'], f=q['f'], part=np.full(len(q['v']), p['part'][0]), tone=q['a_t'][:, 0], gloss=q['a_t'][:, 1])

def helmets(h):
    """road: three rows of open vents · aero: a smooth closed shell with a few slots, a longer tail · trail: rounder and deeper, broad vents, a peak"""
    out = {}
    for kind in ('road', 'aero', 'trail'):
        g, th = .007, .019; tail = dict(road=2.0, aero=3.1, trail=1.5)[kind]; rx, ry, zf, zb = h['half'] + g + th * dict(road=.92, aero=.80, trail=1.0)[kind], h['top'] + g + th * dict(road=.80, aero=.72, trail=.95)[kind], h['front'] + g + th * 1.15, h['back'] + g + th * tail
        drop = dict(road=0, aero=.004, trail=.016)[kind]
        def outer(a, t):
            al = a * 2 * np.pi; c, s = np.cos(al), np.sin(al); low = .008 + np.where(c > 0, .026 * np.abs(c) ** 1.5, -.040 * np.abs(c) ** 1.3) - .004 * np.abs(s) ** 4 - drop * S(.2, -1, c); ph = t * np.pi / 2; sn, cs = np.sin(ph) ** .88, np.cos(ph) ** .92; z = np.where(c > 0, zf, zb) * np.sign(c) * np.abs(c) ** .94 * sn; x = rx * np.sign(s) * np.abs(s) ** .94 * sn; y = low + (ry - low) * cs; r = np.clip(-z / zb, 0, 1)
            lift = dict(road=.012, aero=.020, trail=.002)[kind]; y += .006 * S(.15, .9, r) * (1 - cs) * (r < 1) + lift * S(.55, 1, r) * (1 - cs); y -= dict(road=.010, aero=.016, trail=.004)[kind] * S(.35, .95, r) * cs; x *= 1 - dict(road=.16, aero=.24, trail=.08)[kind] * S(.45, 1., r); return np.stack([x, y, z], 1)
        slots = dict(road=((13, 6.8, -.02, .90), (13, 6.8, -.88, -.16), (38, 7.4, -.10, .84), (37, 7, -.90, -.26), (63, 6.5, -.06, .68), (62, 6.5, -.82, -.20)), aero=((9, 5.2, .52, .93), (30, 5.6, .46, .88), (12, 6, -.96, -.62)), trail=((15, 9, .05, .86), (15, 9, -.84, -.12), (46, 9.5, -.02, .78), (45, 9.5, -.84, -.20)))[kind]
        def vents(p):
            fi = np.degrees(np.arctan2(np.abs(p[:, 0]) / rx, np.maximum(p[:, 1], 0) / ry)); z = p[:, 2]; zn = np.where(z > 0, z / zf, z / zb); L = []
            for c, w, z0, z1 in slots: m, k = (z0 + z1) / 2, (z1 - z0) / 2; t = (zn - m) / k; r = np.sqrt(np.clip(1 - zn ** 2, .05, 1)); wd = np.radians(w) * rx * r; d = np.radians(np.abs(fi - c)) * rx * r; e = np.maximum(np.abs(t) - .55, 0) / .45; L.append(np.hypot(d / wd, e) * wd - wd)
            return np.min(L, 0)
        v, f, q = H.grid(lambda a, t: outer(a, t * .985 + .015), 168, 58); f = outward(v, f); n = normals(v, f); d = vents(v); fi = np.degrees(np.arctan2(np.abs(v[:, 0]) / rx, np.maximum(v[:, 1], 0) / ry)); zn = np.where(v[:, 2] > 0, v[:, 2] / zf, v[:, 2] / zb)
        ribs = dict(road=((0, 25.5, 50), .0034, 4.), aero=((0,), .0030, 9.), trail=((0, 30), .0040, 6.))[kind]; rib = sum(np.exp(-((fi - c) / ribs[2]) ** 2) for c in ribs[0]) * S(.96, .80, np.abs(zn)); v = v + n * (.0012 * np.exp(-((d - .003) / .004) ** 2) + ribs[1] * rib)[:, None]
        if kind == 'aero': low = S(.030, .004, v[:, 1]) * S(.05, -.05, v[:, 2]); v = v + n * (.004 * np.exp(-((v[:, 1] - .028 + .12 * v[:, 2]) / .006) ** 2))[:, None]      # (a crease along its side)
        M = dict(v=v, f=f, c_uv=q[f]); M = cut(M, vents(v)); M['v'] = rim(M, 30); n0 = len(M['v']); ids = np.unique([[a, b] for a, b, _, _ in border(M)]); M = hem(M, lambda p: np.ones(len(p), bool), depth=.015); q0 = M['v'][ids]; M['v'][n0:] = q0 - .015 * unit(q0 / np.stack([np.full(len(q0), rx), np.full(len(q0), ry), np.where(q0[:, 2] > 0, zf, zb)], 1) ** 2); wall = M['f'][(M['f'] >= n0).any(1)]; M['f'] = M['f'][(M['f'] < n0).all(1)]; M['c_uv'] = M['c_uv'][:len(M['f'])]; WV, M = dict(v=M['v'], f=wall), tidy(dict(v=M['v'], f=M['f'], c_uv=M['c_uv'])); WV = tidy(WV)      # (the vents' walls, square to the shell)
        # two colours: the second at the back and sides (road), a broad band over the crown (aero), the lower half (trail)
        two = dict(road=lambda v: np.minimum(-(v[:, 2] + .020 + .6 * (v[:, 1] - .05)), np.abs(v[:, 0]) - rx * .60), aero=lambda v: rx * .30 - np.abs(v[:, 0]) + .012 * v[:, 2] / zf, trail=lambda v: .040 - .16 * v[:, 2] - v[:, 1])[kind]; fa = two(M['v']); A, D = cut(M, -fa + 1e-5), cut(M, fa)
        ps = [less(piece(A['v'], A['f'], 'shell', gloss=.62), 3900), less(piece(D['v'], D['f'], 'accent', gloss=.62), 1700)]; ps += [less(piece(WV['v'], WV['f'], 'wall', gloss=.3), 1200)]
        lv, lf, _ = H.grid(lambda a, t: outer(a, t * .985 + .015), 40, 14); lf = outward(lv, lf); ln = normals(lv, lf); lin = lv - ln * .0150; ps += [piece(lin, lf, 'liner', .5, .05), piece(lin - ln * .002, lf[:, ::-1], 'liner', .35, .05)]
        if kind == 'trail':      # the peak
            def peak(u, t): a = (u - .5) * 1.75; r = t * .070 * np.cos(a * .72) ** .7; x = (rx + .002) * np.sin(a); z = (zf + .003) * np.cos(a); return np.stack([x * (1 + .05 * t), .062 + .010 * t - .030 * (x / rx) ** 2, z * .97 + r], 1)
            v, f, _ = H.grid(peak, 24, 5, False); f = f if normals(v, f)[:, 1].mean() > 0 else f[:, ::-1]; v, f = both(v, f, .0035); ps.append(piece(v, f, 'accent', gloss=.4))
        out[f'helmet-{kind}'] = ps
    return out

def tube(c, rx, ry, seg=8, closed=False):
    c = np.array(c); tg = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)) if closed else unit(np.gradient(c, axis=0)); up = np.array([0, 0, 1.]) if closed else np.array([0, 1., 0]); sd = unit(np.cross(tg, up)); u2 = np.cross(sd, tg); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); rx, ry = np.broadcast_to(rx, len(c)), np.broadcast_to(ry, len(c)); v = (c[:, None] + sd[:, None] * (np.cos(a)[None] * rx[:, None])[:, :, None] + u2[:, None] * (np.sin(a)[None] * ry[:, None])[:, :, None]).reshape(-1, 3); ff = []; n = len(c)
    for i in range(n if closed else n - 1):
        for j in range(seg): A, B = i * seg + j, i * seg + (j + 1) % seg; C, D = ((i + 1) % n) * seg + j, ((i + 1) % n) * seg + (j + 1) % seg; ff += [[A, B, C], [B, D, C]]
    return v, outward(v, np.array(ff), np.repeat(c, seg, 0))

def glasses(h):
    """shield: one wide lens · sport: two lenses under half frames · round: full frames"""
    e = h['eye']; nz = max(h['nose'] - .004, e[2] + .018); eye = np.array([0, e[1], nz]); half = h['temple']; out = {}
    out['glasses-shield'] = [piece(m['v'], m['f'], z, gloss=1. if z == 'lens' else .35) for z, m in H.glasses(eye, half, None)]
    wrap = lambda x: eye[2] + .012 - .052 * np.abs(x / half) ** 2.2
    arms = lambda x, y: [piece(*tube(np.linspace([s * x, y, wrap(np.array(x))], [s * (half + .004), eye[1] + .004, eye[2] - .125], 12) + np.array([0, -.016, 0]) * S(.75, 1, np.linspace(0, 1, 12))[:, None], .0018, .0032), 'frame', gloss=.35) for s in (-1, 1)]
    for kind in ('sport', 'round'):
        ps = []
        for s in (-1, 1):
            a = np.linspace(0, 2 * np.pi, 36, endpoint=False); ca, sa = np.cos(a), np.sin(a)
            if kind == 'sport': cx, w, hh = .0365, .0290, .0165; x = cx + w * np.sign(ca) * np.abs(ca) ** .78; y = eye[1] - .001 + hh * np.sign(sa) * np.abs(sa) ** .80 + .005 * (x - cx) / w * (sa < .2) + .0025 * (x - cx) / w
            else: cx, w, hh = .0335, .0235, .0215; x = cx + w * ca; y = eye[1] - .002 + hh * sa
            ring = np.stack([s * x, y, wrap(x)], 1); mid = np.array([s * cx, eye[1] - .001, wrap(np.array(cx)) + .003]); rings = [mid + (ring - mid) * k + [0, 0, 0] for k in (1, .66, .33)]; v = np.concatenate(rings + [mid[None]]); n = len(a); f = []
            for r in range(2):
                for i in range(n): p, q = r * n + i, r * n + (i + 1) % n; f += [[p, q, p + n], [q, q + n, p + n]]
            f += [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]; f = np.array(f); f = f if normals(v, f)[3 * n][2] > 0 else f[:, ::-1]; ps.append(piece(v, f, 'lens', gloss=1.))
            if kind == 'sport': top = np.argsort(a)[(a > .0) & (a < np.pi * 1.02)]; ps.append(piece(*tube(ring[top], .0021, .0026), 'frame', gloss=.35))
            else: ps.append(piece(*tube(ring, .0024, .0024, 6, True), 'frame', gloss=.35))
        bx = .0085 if kind == 'sport' else .0105; t = np.linspace(-1, 1, 7); ps.append(piece(*tube(np.stack([t * bx, eye[1] + (.006 if kind == 'sport' else .004) + .003 * (1 - t ** 2), wrap(t * bx) + .001], 1), .0020, .0024, 6), 'frame', gloss=.35)); out[f'glasses-{kind}'] = ps + arms(.0365 + .028 if kind == 'sport' else .0335 + .0235, eye[1] + .004)
    return out

def cap(h):
    """A cotton racing cap, its short peak turned down; a band of the second colour over the crown."""
    rx, top, zf, zb = h['half'] + .0085, h['top'] + .012, h['front'] + .016, h['back'] + .010; E = lambda x, k: np.sign(x) * np.abs(x) ** k
    def crown(a, t): al = a * 2 * np.pi; c, s = np.cos(al), np.sin(al); low = .024 - .040 * S(.3, -1, c); ph = t * np.pi / 2; sn, cs = np.sin(ph) ** .66, np.cos(ph) ** .92; slump = 1 + .020 * np.sin(ph * 2) * S(.6, -.6, c); return np.stack([rx * E(s, .90) * sn * slump, low + (top - low) * cs - .006 * np.exp(-((ph - .55) / .25) ** 2), np.where(c > 0, zf, zb) * E(c, .88) * sn * slump], 1)
    v, f, q = H.grid(crown, 72, 24); f = outward(v, f); n = normals(v, f); fold = .0015 * np.sin(np.arctan2(v[:, 0], v[:, 2]) * 9 + v[:, 1] * 40) * S(.10, .05, v[:, 1]); v = v + n * fold[:, None]; M = dict(v=v, f=f, c_uv=q[f]); g = .019 - np.abs(v[:, 0]); A, D = cut(M, -g + 1e-6), cut(M, g); ps = []
    for m, z in ((A, 'cap'), (D, 'brim')): ps.append(piece(m['v'], m['f'], z, gloss=.08))
    def brim(u, t): a = (u - .5) * 1.9; r = t * .056 * np.cos(a * .80) ** .6; x = rx * np.sign(a) * np.abs(np.sin(a)) ** .90 * (1 + .02 * t); z = zf * np.cos(a) ** .88; return np.stack([x, .027 - .012 * t - .016 * (x / rx) ** 2 * (.4 + t), z + r], 1)
    v, f, _ = H.grid(brim, 24, 4, False); f = f if normals(v, f)[:, 1].mean() > 0 else f[:, ::-1]; ps.append(piece(*both(v, f), 'cap', gloss=.08)); return {'cap': ps}

def woolly(h):
    """A knitted hat: ribs up to a bobble, a rolled brim over the tips of the ears."""
    rx, top, zf, zb = h['half'] + .011, h['top'] + .028, h['front'] + .018, h['back'] + .012; E = lambda x, k: np.sign(x) * np.abs(x) ** k
    def body(a, t): al = a * 2 * np.pi; c, s = np.cos(al), np.sin(al); low = .020 - .030 * S(.3, -1, c); ph = t * np.pi / 2; sn, cs = np.sin(ph) ** .60, np.cos(ph) ** .95; rib = 1 + .016 * np.cos(al * 36) * np.minimum(1, t * 4); return np.stack([rx * E(s, .90) * sn * rib, low + (top - low) * cs, np.where(c > 0, zf, zb) * E(c, .88) * sn * rib], 1)
    v, f, q = H.grid(body, 216, 12); ps = [piece(v, outward(v, f), 'wool', .86 + .22 * np.cos(q[:, 0] * 2 * np.pi * 36), .05)]
    def brim(a, t): al = a * 2 * np.pi; c, s = np.cos(al), np.sin(al); low = .020 - .030 * S(.3, -1, c); b = t * 2 * np.pi; r = .0075 * np.cos(b); rib = 1 + .010 * np.cos(al * 36); return np.stack([(rx + .004 + r) * E(s, .90) * rib, low + .006 + .021 * np.sin(b), (np.where(c > 0, zf, zb) + .004 + r) * E(c, .88) * rib], 1)
    v, f, q = H.grid(brim, 216, 8); cv = v.copy(); cv[:, [0, 2]] *= .5; n = normals(v, f); out = n[:, [0, 2]] * v[:, [0, 2]]; side = np.cos(q[:, 1] * 2 * np.pi); ps.append(piece(v, f if (out.sum(1) * side).sum() > 0 else f[:, ::-1], 'wool', 1.0 + .22 * np.cos(q[:, 0] * 2 * np.pi * 36), .05))
    def ball(a, t): al, b = a * 2 * np.pi, t * np.pi; r = .030 * (1 + .10 * np.sin(al * 5 + b * 7) + .06 * np.sin(al * 9 - b * 11)); return np.stack([r * np.sin(b) * np.sin(al), top + .016 + r * np.cos(b), -.008 + r * np.sin(b) * np.cos(al)], 1)
    v, f, q = H.grid(ball, 26, 14); ps.append(piece(v, outward(v, f, np.array([0, top + .016, -.008])), 'wool', 1 + .25 * np.sin(q[:, 0] * 31 + q[:, 1] * 22), .05)); return {'woolly': ps}

def hair(h, scalp):
    """scalp: the head's own corners where hair grows { v, n, f, uv, hair: 0–1, rim: above 0 under a helmet }. Shells grown from it keep its painted strands; hanging hair is js/world/rider-hair.js's."""
    v, n, k, y, z = scalp['v'], scalp['n'], scalp['hair'], scalp['v'][:, 1], scalp['v'][:, 2]; ax = np.abs(v[:, 0]); out = {}; edge = S(.15, .9, smooth(k[:, None], scalp['f'], 1., 6)[:, 0]); up = S(.02, .09, y)
    def shell(thick, bump=0., lay=None):
        t = thick * edge; p = v + n * t[:, None] + (lay if lay is not None else 0) * edge[:, None]; 
        if bump: q = v * np.array([1, 1, 1]); b = noise3(q * 95, 3) * .6 + noise3(q * 55, 8) * .7; p = p + n * (bump * b * edge)[:, None]
        m = dict(v=p, f=scalp['f'], c_uv=scalp['uv'], a_k=edge[:, None], a_r=scalp['rim'][:, None], a_t=(1 + (.35 * b * edge if bump else 0 * edge))[:, None]); m = cut(m, m['a_k'][:, 0] - .04); R = []
        for sg, part in ((-1, 'hair'), (1, 'top')):
            q = cut(m, m['a_r'][:, 0], sg)
            if len(q['f']): R.append(dict(v=q['v'], f=q['f'], part=np.full(len(q['v']), P[part]), tone=np.clip(q['a_t'][:, 0], .4, 1.5), gloss=np.full(len(q['v']), .12), uv=q['c_uv']))
        return R
    front = S(.0, .08, z); sides = S(.055, .075, ax)
    out['hair-short'] = shell(.004 + .013 * up + .010 * up * front, .0012, np.stack([0 * y, .004 * up * front, .004 * up * front], 1))
    out['hair-curls'] = shell(.012 + .016 * up + .006 * S(.03, -.05, y) * S(0, -.05, z), .0062)
    out['hair-afro'] = shell(.020 + .034 * up + .010 * S(0, -.06, z), .0040)
    def curtain(low, a0, flare, top=.045, seg=64, lev=14):
        """Hair falling round the sides and back from a0 (radians from ahead), to `low`; drawn in under the nape or out."""
        def at(a, t, o):
            al = (a * 2 - 1) * (np.pi - a0) + np.pi; c, s = np.cos(al), np.sin(al); ends = S(0, .10, np.minimum(a, 1 - a)); yy = top + (low + .012 * np.sin(al * 13) * .6 + .016 * (1 - ends) - top) * t; r0 = np.sqrt(np.clip(1 - ((yy - .02) / (h['top'] + .012)) ** 2, .05, 1)) ; w = S(.03, -.04, yy); R = (r0 * (1 - w) + .97 * w); wave = 1 + (.022 * np.cos(al * 21 + 3 * t) + .012 * np.cos(al * 47)) * S(.0, .3, t); th = (.014 * S(0, .25, t) * (1 - .55 * S(.7, 1, t)) + .003) * (.5 + .5 * ends); rx, rz = h['half'] + .002 + flare * t ** 1.5, np.where(c > 0, h['front'] - .01, h['back'] + .004 - (.018 * S(-.02, -.10, yy)) + flare * t ** 1.5); return np.stack([(rx * R * wave + th * o) * -s, yy, (rz * R * wave + th * o) * c], 1)
        P0 = []
        for o in (1, 0):
            p, f, q = H.grid(lambda a, t: at(a, t, o), seg, lev, False); f = outward(p, f, np.array([0, -.02, 0])); P0.append((p, f if o else f[:, ::-1], q))
        p, f = np.concatenate([P0[0][0], P0[1][0]]), np.concatenate([P0[0][1], P0[1][1] + len(P0[0][0])]); q = np.concatenate([P0[0][2], P0[1][2]]); al = q[:, 0] * 2 * np.pi; tone = (1 + .20 * np.cos(al * 21 + 3 * q[:, 1]) + .10 * np.sin(al * 60 + 5 * q[:, 1])) * (1 - .25 * q[:, 1] * 0) * np.r_[np.ones(len(P0[0][0])), np.full(len(P0[1][0]), .55)]; return piece(p, f, 'hair', np.clip(tone, .4, 1.4), .16)
    def crownOf(a0, top=.045, seg=64, lev=14):
        """The same hair from the parting down to where the curtain starts (no helmet on): its front edge lies into the hair on the brow."""
        T = h['top'] + .0135
        def at(a, t):
            a1 = a0 * (1 - .80 * S(0, .8, t)); al = (a * 2 - 1) * (np.pi - a1) + np.pi; c, s = np.cos(al), np.sin(al); yy = top + (T - top) * np.sin(t * np.pi / 2); R = np.sqrt(np.clip(1 - ((yy - .02) / (T - .02 + .0)) ** 2, 0, 1)); R0 = np.sqrt(1 - ((top - .02) / (h['top'] + .012)) ** 2) / np.sqrt(1 - ((top - .02) / (T - .02)) ** 2); R = R * (R0 + (1 - R0) * S(0, .5, t))
            sink = 1 - .10 * (1 - S(0, .16, np.minimum(a, 1 - a))) * S(0, .4, t); part = 1 - .035 * np.exp(-(R * s / .10) ** 2) * S(.55, .9, t); wave = 1 + .010 * np.cos(al * 21) * S(0, .25, t) * (1 - t); rx, rz = h['half'] + .005, np.where(c > 0, h['front'] - .007, h['back'] + .007); return np.stack([rx * R * wave * sink * -s, .01 + (yy - .01) * sink * part, rz * R * wave * sink * c], 1)
        p, f, q = H.grid(at, seg, lev, False); f = outward(p, f, np.array([0, -.02, 0])); al = q[:, 0] * 2 * np.pi; return piece(p, f, 'top', np.clip(1 + .20 * np.cos(al * 21) * (1 - .6 * q[:, 1]) + .10 * np.sin(al * 60), .4, 1.4), .16)
    out['hair-bob'] = shell(.004 + .009 * up, .0008) + [curtain(-.098, 1.42, .004), crownOf(1.42)]
    out['hair-long'] = shell(.004 + .008 * up, .0008) + [curtain(-.175, 1.36, .012, lev=18), crownOf(1.36)]
    # a bun low at the back: a coil
    c0 = np.array([0, -.022, -h['back'] - .004]); u, w = np.meshgrid(np.linspace(0, 2 * np.pi, 40, endpoint=False), np.linspace(0, np.pi, 18), indexing='ij'); g = 1 + .07 * np.cos(3 * w * 2.2 + u) + .025 * np.cos(u * 5 + w * 9); r = .031 * g; p = np.stack([np.sin(w) * np.cos(u) * r * 1.06, np.sin(w) * np.sin(u) * r, -np.cos(w) * r * .82 - .008], -1).reshape(-1, 3) + c0; f = []
    for i in range(40):
        for j in range(17): A, B2 = i * 18 + j, ((i + 1) % 40) * 18 + j; f += [[A, B2, A + 1], [A + 1, B2, B2 + 1]]
    f = np.array(f); tone = (1 + .30 * np.cos(3 * w * 2.2 + u) + .12 * np.cos(u * 5 + w * 9)).ravel(); out['hair-bun'] = [piece(p, outward(p, f, c0), 'hair', np.clip(tone, .45, 1.3), .16)]; return out

def build(sex, rb, npz):
    import faces as F, rider_pose as RP
    from rider_build import girth
    B = 'Bip01 '; b, c = F.person(rb, npz, sex + '1'); RP.neck(b); RP.proportion(b, (RP.RIG['thigh'], RP.RIG['shin']), (RP.RIG['upperArm'], RP.RIG['forearm']), spine=.95, head=1. if sex == 'm' else .98)
    hb = sum(b.w[:, i] for i, k in enumerate(b.names) if RP.root_is(b, k, B + 'Head')); p0 = b.v; hp = p0[hb > .95]; e = (b.j[B + 'LEye'] + b.j[B + 'REye']) / 2; C = np.array([0, e[1] + .012, (hp[:, 2].max() + hp[:, 2].min()) / 2 - .006]); h = headOf(hp - C, e - C)
    # his scalp
    m = (b.mat == 1) & (hb[b.f].min(1) > .6); uv = F.sheetUV(b); hl = np.zeros(len(b.v)); cn = np.zeros(len(b.v)); hv = F.hairline(uv[m][..., 0], uv[m][..., 1]) * (1 - np.exp(-(((np.abs(uv[m][..., 0] - .5) - .262) / .034) ** 2 + ((uv[m][..., 1] - .355) / .078) ** 2) ** 2)) * S(.47, .43, uv[m][..., 1]); np.add.at(hl, b.f[m], hv); np.add.at(cn, b.f[m], 1); hl /= np.maximum(cn, 1); M = tidy(dict(v=p0 - C, f=b.f[m], c_uv=uv[m], a_h=hl[:, None], a_n=b.normals())); M['v'] = smooth(M['v'], M['f'], 0, 1); y, z = M['v'][:, 1], M['v'][:, 2]; rim_ = y - .030 - .040 * S(.02, .10, z) + .022 * S(-.02, -.08, z) + .012
    sc = dict(v=M['v'], n=M['a_n'], f=M['f'], uv=M['c_uv'] * [.5, 1] + [.5, 0], hair=M['a_h'][:, 0], rim=rim_); G = {**helmets(h), **glasses(h), **cap(h), **woolly(h), **hair(h, sc)}; lod = {}
    for k, ps in G.items():
        if k.startswith('glasses'): r = .22
        elif k.startswith('helmet'): r = .11
        else: r = .18
        q = [less(p, max(24, int(len(p['f']) * r))) if 'uv' not in p else p for p in ps if not (k.startswith('helmet') and p is ps[4])]; lod[k + '-lod'] = q
    V, N, U, T, Q, I, head, at, it = [], [], [], [], [], [], {}, 0, 0
    for k, ps in {**G, **lod}.items():
        a0, i0 = at, it
        for p in ps:
            f, v, nn = p['f'], p['v'], normals(p['v'], p['f']); light = k.endswith('-lod')
            if 'uv' in p:
                if light and len(f) > 700:
                    d = decimate(dict(v=v, f=f, c_uv=p['uv'], a_t=np.stack([p['tone'], p['gloss']], 1)), 700); f, v, nn = d['f'], d['v'], normals(d['v'], d['f']); p = dict(p, uv=d['c_uv'], tone=d['a_t'][:, 0], gloss=d['a_t'][:, 1], part=np.full(len(v), p['part'][0]))
                vi, tu, f = weld(dict(f=f, c_uv=p['uv']), None)
            else: vi = np.arange(len(v)); tu = np.zeros((len(v), 2)) + [.445 * .5, .88]
            V.append(v[vi]); N.append(nn[vi]); U.append(tu); T.append(np.stack([np.clip(p['tone'][vi] * .5, 0, 1), p['gloss'][vi]], 1)); Q.append(p['part'][vi]); I.append(f + at - a0); at += len(vi); it += f.size
        head[k] = [a0, at - a0, i0, it - i0]
    V, N, U, T, Q, I = (np.concatenate(x) for x in (V, N, U, T, Q, I)); print(sex, {k: v[3] // 3 for k, v in head.items()})
    pack(f'{ROOT}/models/look/gear-{sex}.bin', dict(kind='gear', pieces=head, eye=[round(float(x), 5) for x in h['eye']], nose=round(float(h['nose']), 5), size=[round(float(h[k]), 5) for k in ('half', 'top', 'front', 'back')]), dict(pos=np.round(V * 64000).clip(-32767, 32767).astype(np.int16), nrm=np.concatenate([np.round(N * 127).astype(np.int8), np.zeros((len(V), 1), np.int8)], 1), uv=np.round(U * 65535).astype(np.uint16), shade=np.round(T * 255).astype(np.uint8), part=Q.astype(np.uint8), idx=I.astype(np.uint16)))

if __name__ == '__main__':
    for s in 'mf': build(s, *sys.argv[1:3])
