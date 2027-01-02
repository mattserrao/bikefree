"""Look test: a standing body → the game's rider at rest on his bike (models/rider.json's joints), with weights for the rider's own 19 bones."""
import json, os, numpy as np
from scipy.optimize import least_squares
from lib import *
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
RIG = json.load(open(os.path.join(ROOT, 'models', 'rider.json')))['rig']; RJ = {k: np.array(v) for k, v in RIG['joints'].items()}; BONES = [b['name'] for b in RIG['bones']] + ['neckA', 'neckB']
B = 'Bip01 '

HUNCH = np.array([-.004, .026, .024])      # his shoulders ride up and forward on the bars (x: in)
SH1 = {s: RJ['SH' + s] + HUNCH * [1 if s == 'L' else -1, 1, 1] for s in 'LR'}
def elbow(s):
    a, t, p = SH1[s], RJ['WR' + s], np.array(RIG['elbowPole'][s], float); d = t - a; L = min(np.linalg.norm(d), RIG['upperArm'] + RIG['forearm'] - 1e-4); d = unit(d); k = np.arccos(np.clip((RIG['upperArm'] ** 2 + L ** 2 - RIG['forearm'] ** 2) / (2 * RIG['upperArm'] * L), -1, 1)); return a + d * np.cos(k) * RIG['upperArm'] + unit(p - d * np.dot(p, d)) * np.sin(k) * RIG['upperArm']
EL1 = {s: elbow(s) for s in 'LR'}
def shoulders(k):
    """How wide the shoulders are of the rig's own (a woman's are narrower)."""
    for s in 'LR': SH1[s] = (RJ['SH' + s] * [k, 1, 1]) + HUNCH * [1 if s == 'L' else -1, 1, 1]
    for s in 'LR': EL1[s] = elbow(s)

def neck(b):
    """A neck of its own: the base at the collar, a joint half way, and the skull turning at its own base (behind the ear lobe), in place of one hinge. Call it before proportion()."""
    k = b.v[:, 1].max() / 1.80; N, H = B + 'Neck', B + 'Head'; y0, z0 = b.j[N][1], b.j[N][2]; J = [np.array([0, y0 - .028 * k, z0 - .030 * k]), np.array([0, y0 + .036 * k, z0 - .012 * k]), np.array([0, y0 + .098 * k, z0 + .010 * k])]; b.j[N], b.j[B + 'NeckB'], b.j[H] = J; b.par[B + 'NeckB'] = N; b.par[H] = B + 'NeckB'
    i, s2 = b.names.index(N), b.names.index(B + 'Spine2'); clav = [b.names.index(f'{B}{q} Clavicle') for q in 'LR']; iH = b.names.index(H); v = b.v; near = np.exp(-(np.hypot(v[:, 0], v[:, 2] - z0) / (.105 * k)) ** 4)
    h = (v[:, 1] - y0) / k + .30 * (v[:, 2] - z0) / k      # (the neck's rings lean: low at the throat, high at the nape)
    pool = b.w[:, i].copy(); take = near * S(-.065, .0, h); 
    for c in [s2, *clav]: pool += b.w[:, c] * take; b.w[:, c] *= 1 - take
    a = S(-.060, .010, h); m = S(.005, .065, h); b.w[:, s2] += pool * (1 - a); b.w[:, i] = pool * a * (1 - m); b.w = np.concatenate([b.w, (pool * a * m)[:, None]], 1); b.names.append(B + 'NeckB')

def hand_frame(J, s):
    h = unit(J[f'{B}{s} Finger2'] - J[f'{B}{s} Hand']); r = J[f'{B}{s} Finger1'] - J[f'{B}{s} Finger4']; r = unit(r - h * np.dot(r, h)); p = np.cross(h, r); c = 1. if p[0] * (-1 if s == 'L' else 1) > 0 else -1.; return h, r, p * c, c

def proportion(b, legs, arms, spine=1., head=1.):
    """Limbs to the rig's lengths: each bone stretched along itself, its children carried."""
    J, J0 = {}, b.j; sc = {}
    for s in 'LR':
        sc[f'{B}{s} Thigh'] = legs[0] / np.linalg.norm(J0[f'{B}{s} Calf'] - J0[f'{B}{s} Thigh']); sc[f'{B}{s} Calf'] = legs[1] / np.linalg.norm(J0[f'{B}{s} Foot'] - J0[f'{B}{s} Calf'])
        sc[f'{B}{s} UpperArm'] = arms[0] / np.linalg.norm(J0[f'{B}{s} Forearm'] - J0[f'{B}{s} UpperArm']); sc[f'{B}{s} Forearm'] = arms[1] / np.linalg.norm(J0[f'{B}{s} Hand'] - J0[f'{B}{s} Forearm'])
    for k in ('Spine', 'Spine1', 'Spine2', 'Pelvis'): sc[B + k] = spine
    for k in ('Neck', 'NeckB'): sc[B + k] = .80 if B + 'NeckB' in J0 else 1      # (sunk between the hunched shoulders)
    nxt = {'Thigh': 'Calf', 'Calf': 'Foot', 'UpperArm': 'Forearm', 'Forearm': 'Hand'}; A = {}
    for k in J0:
        q = k.split()[-1]
        if k in sc: d = np.array([0, 1., 0]) if q.startswith(('Spine', 'Pelvis', 'Neck')) else unit(J0[k.replace(q, nxt[q])] - J0[k]); A[k] = np.eye(3) + (sc[k] - 1) * np.outer(d, d)
        else: A[k] = np.eye(3) * (head if 'Neck' not in k and root_is(b, k, B + 'Head') else 1)
    def at(k):
        if k not in J: p = b.par.get(k) or ''; J[k] = J0[k].copy() if p not in J0 else at(p) + A[p] @ (J0[k] - J0[p])
        return J[k]
    for k in J0: at(k)
    v = np.zeros_like(b.v)
    for i, k in enumerate(b.names): v += b.w[:, i:i + 1] * ((b.v - J0[k]) @ A[k].T + J[k])
    b.v0, b.j0 = b.v.copy(), dict(J0); b.v, b.j = v, J

def root_is(b, k, r):
    while k: 
        if k == r: return True
        k = b.par.get(k) or ''
    return False

# the line of the owner's photo (a racer, side on): the upper back rounded and nearly level, the neck on in line with it, the face tipped down and only the eyes up the road
PITCH = dict(Pelvis=.47, Spine=.68, Spine1=1.13, Spine2=1.47, Neck=1.42, NeckB=1.34, Head=.35)
def seat(b, pitch=PITCH, curl=((.55, .75, .5), (.85, .95, .6), (.95, 1.0, .6), (1.0, 1.0, .6)), mix=.55):
    """→ posed corners, normals, {bone: rotation}, {joint: place}"""
    mid = (RJ['SHR'] + RJ['SHL']) / 2; spine0 = dict(b.j); chain = ['Pelvis', 'Spine', 'Spine1', 'Spine2']
    def trunk(x):
        R, P = {}, {B + 'Pelvis': RJ['HC'].copy()}
        for i, k in enumerate(chain):
            R[B + k] = rotAxis([1, 0, 0], pitch[k] + x[0])
            if i: p = B + chain[i - 1]; P[B + k] = P[p] + R[p] @ (b.j[B + k] - b.j[p])
        return R, P, (P[B + 'Spine2'] + R[B + 'Spine2'] @ ((b.j[f'{B}L UpperArm'] + b.j[f'{B}R UpperArm']) / 2 - b.j[B + 'Spine2']))
    base = {k: b.j[B + k][1] for k in chain}
    x = least_squares(lambda x: (trunk(x)[2] - mid)[1:], [0., 0.]).x; R, P, got = trunk(x); miss = mid - got      # (what the turn alone leaves is spread along the spine)
    for i, k in enumerate(chain): P[B + k] += miss * i / 4
    for k, p in (('Neck', 'Spine2'), ('NeckB', 'Neck'), ('Head', 'NeckB')): R[B + k] = rotAxis([1, 0, 0], pitch[k]); P[B + k] = P[B + p] + R[B + p] @ (b.j[B + k] - b.j[B + p]) + (miss if k == 'Neck' else 0)
    for s, sg in (('L', 1), ('R', -1)):
        c, u, e, w = (f'{B}{s} {q}' for q in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); S2 = B + 'Spine2'; P[c] = P[S2] + miss + R[S2] @ (b.j[c] - b.j[S2]); d0 = R[S2] @ (b.j[u] - b.j[c]); d1 = SH1[s] - P[c]; ax = np.cross(unit(d0), unit(d1)); a = np.arcsin(min(1, np.linalg.norm(ax))); R[c] = (rotAxis(ax, a) if a > 1e-4 else np.eye(3)) @ R[S2]; P[u] = SH1[s]; P[e] = EL1[s]; P[w] = RJ['WR' + s]
        n0 = np.cross(b.j[e] - b.j[u], b.j[w] - b.j[e]); n1 = np.cross(P[e] - P[u], P[w] - P[e]); R[u] = rotTo(b.j[e] - b.j[u], n0, P[e] - P[u], n1); R[e] = rotTo(b.j[w] - b.j[e], n0, P[w] - P[e], n1)
        h, r, p, cs = hand_frame(b.j, s); h1 = unit([-.06 * sg, -.20, 1]); r1 = unit(np.array([-.62 * sg, .78, .05])); r1 = unit(r1 - h1 * np.dot(r1, h1)); p1 = np.cross(h1, r1) * cs; R[w] = np.stack([h1, r1, p1], 1) @ np.stack([h, r, p], 1).T
        for k in b.j:
            if f'{s} Finger' not in k: continue
            q = k.split('Finger')[1]; f, l = int(q[0]), len(q) - 1 and int(q[1]) ; par = b.par[k]; d = None
            kids = [c2 for c2 in b.j if b.par.get(c2) == k]; d = unit(b.j[kids[0]] - b.j[k]) if kids else unit(b.j[k] - b.j[par]); ax = unit(np.cross(d, p)); a = (curl[f - 1][l] if f else (.10, .25, .30)[l]); R[k] = None; b.__dict__.setdefault('curls', {})[k] = (ax, a, par)
        def turn(k):
            if R.get(k) is None: ax, a, par = b.curls[k]; R[k] = turn(par) @ rotAxis(ax, a); P[k] = P[par] + R[par] @ (b.j[k] - b.j[par])
            return R[k]
        for k in [k for k in b.j if f'{s} Finger' in k]: turn(k)
        t, c, f, o = (f'{B}{s} {q}' for q in ('Thigh', 'Calf', 'Foot', 'Toe0')); P[t], P[c], P[f] = RJ['HIP' + s], RJ['KNEE' + s], RJ['ANKLE' + s]
        x1 = np.array([1., 0, 0]); R[t] = rotTo(b.j[c] - b.j[t], x1, P[c] - P[t], x1); R[c] = rotTo(b.j[f] - b.j[c], x1, P[f] - P[c], x1); fd = RJ['TOE' + s] - RJ['ANKLE' + s]; R[f] = rotTo([0, -.33, .94], x1, fd, x1); R[o] = R[f]; P[o] = P[f] + R[f] @ (b.j[o] - b.j[f])
    for k in b.j:
        if k in R: continue
        r = B + 'Head'; R[k] = R[r] @ (rotAxis([1, 0, 0], -.24) if k.endswith('Eye') else np.eye(3)); P[k] = P[r] + R[r] @ (b.j[k] - b.j[r])      # (the face)
    # the forearm turns along its length, not at the wrist
    v = b.v; n = b.normals(); V, N = skin(v, n, b.w, b.names, R, b.j, P, mix)
    for s in 'LR':
        e, w = f'{B}{s} Forearm', f'{B}{s} Hand'; d = unit(P[w] - P[e]); rel = R[w] @ R[e].T; L = np.linalg.norm(P[w] - P[e]); q = quat(rel); tw = 2 * np.arctan2(np.dot(q[1:], d), q[0]); tw = (tw + np.pi) % (2 * np.pi) - np.pi
        t = np.clip((V - P[e]) @ d / L, 0, 1); k = b.w[:, b.names.index(e)]; a = (tw * S(.1, 1.0, t) * k)[:, None]; x = V - P[e]; c = np.cos(a); V = P[e] + x * c + np.cross(d, x) * np.sin(a) + np.outer(x @ d, d) * (1 - c); N = N * c + np.cross(d, N) * np.sin(a) + np.outer(N @ d, d) * (1 - c)
    return V, N, R, P

def throat(b, V, R):
    """Head back on a level neck the throat is drawn up behind the jaw, and the cord from the ear to the collarbone stands out."""
    N = b.j0[B + 'Neck']; p = b.v0; h = p[:, 1] - N[1]; z = p[:, 2] - N[2]; jaw = 1 - S(.35, .9, b.w[:, b.names.index(B + 'Head')]); up = R[B + 'NeckB'] @ np.array([0, 0, -1.]); a = np.abs(p[:, 0])
    k = .017 * S(.045, .085, z) * S(-.02, .03, h) * S(.125, .07, h) * jaw * np.exp(-(a / .050) ** 4); V = V + k[:, None] * up
    n = normals(V, b.f); t = np.clip((h - .0) / .11, 0, 1); cx = .016 + .046 * t; cz = .080 - .055 * t; d = np.hypot(a - cx, (z - cz) * .8); return V + n * (.0042 * np.exp(-(d / .011) ** 2) * S(-.02, .01, h) * S(.12, .09, h) * jaw)[:, None]

def rig_weights(b):
    """The avatar's 81 bones onto the rider's: the pelvis and the waist, the chest, the head, the limbs."""
    W = np.zeros((len(b.v), len(BONES))); I = {k: i for i, k in enumerate(BONES)}
    for i, k in enumerate(b.names):
        q = k.replace(B, ''); w = b.w[:, i]; side = q[0] if q[:2] in ('L ', 'R ') else ''; q = q[2:] if side else q
        if q == 'Pelvis': W[:, I['pelvis']] += w
        elif q == 'Spine': y = S(b.j0[B + 'Spine'][1] - .05, b.j0[B + 'Spine1'][1], b.v0[:, 1]); W[:, I['pelvis']] += w * (1 - y); W[:, I['chest']] += w * y
        elif q in ('Spine1', 'Spine2', 'Clavicle'): W[:, I['chest']] += w
        elif q == 'Neck': W[:, I['neckA']] += w
        elif q == 'NeckB': W[:, I['neckB']] += w
        elif q == 'UpperArm': W[:, I['upperArm' + side]] += w
        elif q == 'Forearm': W[:, I['forearm' + side]] += w
        elif q == 'Hand' or q.startswith('Finger'): W[:, I['hand' + side]] += w
        elif q == 'Thigh': W[:, I['thigh' + side]] += w
        elif q == 'Calf': W[:, I['shin' + side]] += w
        elif q in ('Foot', 'Toe0'): W[:, I['foot' + side]] += w
        else: W[:, I['head']] += w
    return W
