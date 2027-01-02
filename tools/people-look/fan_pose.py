"""Look test: what a fan does, as loops of bone matrices. Every pose is written as where the hands, feet, chest and eyes go; the arms and legs are solved. For any body with the avatars' bone names."""
import numpy as np
from lib import *
from rider_pose import hand_frame
B = 'Bip01 '; FR = 16
def Ry(a): return rotAxis([0, 1, 0], a)
def Rx(a): return rotAxis([1, 0, 0], a)
def Rz(a): return rotAxis([0, 0, 1], a)
def ik(a, t, l1, l2, pole):
    d = t - a; L = np.clip(np.linalg.norm(d), abs(l1 - l2) + .01, (l1 + l2) * .995); d = unit(d); k = np.arccos(np.clip((l1 ** 2 + L ** 2 - l2 ** 2) / (2 * l1 * L), -1, 1)); p = np.array(pole, float); p = unit(p - d * np.dot(p, d)); return a + d * np.cos(k) * l1 + p * np.sin(k) * l1, a + d * L

class Poser:
    def __init__(s, b):
        s.b, s.j, s.k = b, b.j, b.v[:, 1].max() / 1.80; s.names = [n for n in b.names if b.weight(n).max() > 0 or 'Finger' not in n]
        from rider_pose import root_is
        s.face = {n for n in b.j if root_is(b, n, B + 'Head') and n not in (B + 'Head', B + 'MJaw')}; s.bones = [n for n in b.j if n not in s.face and not root_is(b, b.par.get(n) or '', B + 'MJaw')] + ['TwistL', 'TwistR']; s.at = {n: i for i, n in enumerate(s.bones)}
    def weights(s):
        b = s.b; W = np.zeros((len(b.v), len(s.bones)))
        for i, n in enumerate(b.names):
            from rider_pose import root_is
            q = n if n in s.at else (B + 'MJaw' if root_is(b, n, B + 'MJaw') else B + 'Head'); W[:, s.at[q]] += b.w[:, i]
        for sd in 'LR':      # the forearm's turn, in two halves
            e, w = b.j[f'{B}{sd} Forearm'], b.j[f'{B}{sd} Hand']; t = np.clip((b.v - e) @ (w - e) / np.dot(w - e, w - e), 0, 1); k = W[:, s.at[f'{B}{sd} Forearm']]; x = k * S(.25, .95, t); W[:, s.at['Twist' + sd]] += x; W[:, s.at[f'{B}{sd} Forearm']] -= x
        return W
    def solve(s, q):
        """q: hip [x,y,z] shift, yaw, pitch, roll (of the chest, spread up the spine), hipyaw, head [pitch, yaw, roll], jaw, L/R: dict(at, pole, fwd, up, curl), feet [(x, z, yaw)] L, R"""
        J, k, R, P = s.j, s.k, {}, {}; hy = q.get('hipyaw', 0); R[B + 'Pelvis'] = Ry(hy) @ Rz(q.get('hiproll', 0)) @ Rx(q.get('hippitch', 0)); P[B + 'Pelvis'] = J[B + 'Pelvis'] + np.array(q.get('hip', (0, -.012, 0))) * k; par = B + 'Pelvis'
        for i, n in enumerate(('Spine', 'Spine1', 'Spine2')): P[B + n] = P[par] + R[par] @ (J[B + n] - J[par]); R[B + n] = R[par] @ Ry(q.get('yaw', 0) / 3) @ Rz(q.get('roll', 0) / 3) @ Rx(q.get('pitch', 0) / 3); par = B + n
        hp, hyw, hr = q.get('head', (0, 0, 0))
        for n, f in (('Neck', .4), ('Head', .6)): P[B + n] = P[par] + R[par] @ (J[B + n] - J[par]); R[B + n] = R[par] @ Ry(hyw * f) @ Rz(hr * f) @ Rx(hp * f); par = B + n
        j = B + 'MJaw'; P[j] = P[B + 'Head'] + R[B + 'Head'] @ (J[j] - J[B + 'Head']); R[j] = R[B + 'Head'] @ Rx(q.get('jaw', .05) * .62); T2 = B + 'Spine2'; body = R[T2]
        for sd, sg in (('L', 1), ('R', -1)):
            a = q[sd]; c, u, e, w = (f'{B}{sd} {n}' for n in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); frm = Ry(hy + q.get('yaw', 0) * .7); base = np.array([0, 0, 0]) if a.get('world') else P[B + 'Pelvis'] * [1, 0, 1]; tgt = base + (frm @ (np.array(a['at']) * k))
            P[c] = P[T2] + body @ (J[c] - J[T2]); sh0 = P[c] + body @ (J[u] - J[c]); up = S(-.15, .75, (tgt[1] - sh0[1]) / (.55 * k)); fw = S(.1, .5, np.dot(tgt - sh0, frm[:, 2]) / k); R[c] = body @ Rz(sg * .55 * up) @ Ry(-sg * .28 * fw); P[u] = P[c] + R[c] @ (J[u] - J[c]); l1, l2 = np.linalg.norm(J[e] - J[u]), np.linalg.norm(J[w] - J[e]); el, wr = ik(P[u], tgt, l1, l2, frm @ np.array(a['pole'], float)); P[e], P[w] = el, wr
            n0 = np.cross(J[e] - J[u], J[w] - J[e]); n1 = np.cross(P[e] - P[u], P[w] - P[e]); n1 = n1 if np.linalg.norm(n1) > 1e-5 else np.cross(P[e] - P[u], [0, 0, 1]); R[u] = rotTo(J[e] - J[u], n0, P[e] - P[u], n1); R[e] = rotTo(J[w] - J[e], n0, P[w] - P[e], n1)
            h, r, p, cs = hand_frame(J, sd); f1 = a.get('fwd'); f1 = unit(P[w] - P[e]) if f1 is None else unit(frm @ np.array(f1, float)); r1 = frm @ np.array(a['thumb'], float); r1 = unit(r1 - f1 * np.dot(r1, f1)); p1 = np.cross(f1, r1) * cs; R[w] = np.stack([f1, r1, p1], 1) @ np.stack([h, r, p], 1).T
            d = unit(P[w] - P[e]); rel = quat(R[w] @ R[e].T); tw = 2 * np.arctan2(np.dot(rel[1:], d), rel[0]); tw = (tw + np.pi) % (2 * np.pi) - np.pi; R['Twist' + sd] = rotAxis(d, tw * .62) @ R[e]; P['Twist' + sd] = P[e]; cu = a.get('curl', .25)
            for f in range(5):
                pr = w
                for l, n in enumerate((f'{f}', f'{f}1', f'{f}2')):
                    n = f'{B}{sd} Finger{n}'; kid = [x for x in J if s.b.par.get(x) == n]; d = unit(J[kid[0]] - J[n]) if kid else unit(J[n] - J[pr]); ax = unit(np.cross(d, p)); g = (cu * (.35, .5, .5)[l] if f == 0 else cu * (1.25, 1.45, .9)[l] * (1 if f > 1 else a.get('index', 1))) + (0 if f else -a.get('splay', 0)); R[n] = R[pr] @ rotAxis(ax, g); P[n] = P[pr] + R[pr] @ (J[n] - J[pr]); pr = n
        for sd, sg, (x, z, yw) in zip('LR', (1, -1), q.get('feet', ((.11, .02, .18), (-.11, -.02, -.18)))):
            t, c, f, o = (f'{B}{sd} {n}' for n in ('Thigh', 'Calf', 'Foot', 'Toe0')); P[t] = P[B + 'Pelvis'] + R[B + 'Pelvis'] @ (J[t] - J[B + 'Pelvis']); lift = q.get('lift', (0, 0))[0 if sd == 'L' else 1]; ank = np.array([x * k, J[f][1] + lift * k, z * k + J[f][2]]); P[c], P[f] = ik(P[t], ank, np.linalg.norm(J[c] - J[t]), np.linalg.norm(J[f] - J[c]), [np.sin(yw) * .9, 0, 1]); sx = Ry(yw) @ np.array([1., 0, 0])
            R[t] = rotTo(J[c] - J[t], [1, 0, 0], P[c] - P[t], sx); R[c] = rotTo(J[f] - J[c], [1, 0, 0], P[f] - P[c], sx); R[f] = Ry(yw) @ Rx(lift * 2.2); R[o] = R[f] @ Rx(-lift * 2); P[o] = P[f] + R[f] @ (J[o] - J[f])
        return R, P
    def matrices(s, q):
        R, P = s.solve(q); M = np.zeros((len(s.bones), 3, 4))
        for i, n in enumerate(s.bones): j = s.j[n if n in s.j else f'{B}{n[-1]} Forearm']; M[i, :, :3] = R[n]; M[i, :, 3] = P[n] - R[n] @ j
        return M

# hands: at is from the ground under the hips (x his left, y up, z ahead), for a body 1.80 m tall; thumb: which way the thumb's side of the hand looks
def L_(at, pole=(.6, -1, -.3), thumb=(0, .3, 1), **k): return dict(at=at, pole=pole, thumb=thumb, **k)
def R_(at, pole=(.6, -1, -.3), thumb=(0, .3, 1), fwd=None, **k): m = lambda v: None if v is None else (-v[0], v[1], v[2]); return dict(at=m(at), pole=m(pole), thumb=m(thumb), fwd=m(fwd), **k)
SIDE = dict(at=(.24, .86, .06), pole=(.5, -.2, -1), thumb=(-.15, .1, 1), curl=.45); HIP = dict(at=(.215, 1.02, .02), pole=(1, .1, -.6), thumb=(.2, .5, -1), fwd=(-.75, -.25, .6), curl=.35)
def clips():
    s, c = (lambda t, n=1: np.sin(2 * np.pi * n * t)), (lambda t, n=1: np.cos(2 * np.pi * n * t)); b = lambda t, n=1: .5 - .5 * np.cos(2 * np.pi * n * t)
    return {
        'cheer': lambda t: dict(hip=(0, -.045 + .045 * b(t, 2), 0), lift=(.03 * b(t, 2),) * 2, pitch=-.16, yaw=.12, head=(-.10, .10, 0), jaw=.34, L=L_((.36, 2.03 + .07 * b(t, 2), .12), (1, -.2, .2), (-.3, 0, 1), curl=.12, splay=.1, fwd=(.25, 1, .1)), R=R_((.33, 1.98 + .08 * b(t, 2), .16), (1, -.2, .2), (-.3, 0, 1), curl=1.0, fwd=(.1, 1, .1)), feet=((.15, .05, .25), (-.13, -.05, -.2))),
        'clap': lambda t: dict(hip=(.02, -.014, 0), hiproll=.03, pitch=.06, yaw=-.15, head=(.02, -.25, .05), jaw=.10, L=L_((.045 + .085 * b(t, 2), 1.33, .345), (.9, -1, -.2), (-.25, .65, .1), fwd=(-.25, .62, .75), curl=.10), R=R_((.045 + .085 * b(t, 2), 1.31, .35), (.9, -1, -.2), (-.25, .65, .1), fwd=(-.30, .55, .8), curl=.14), feet=((.12, .03, .3), (-.12, -.02, -.12))),
        'shout': lambda t: dict(hip=(0, -.02, -.03), pitch=.20 + .03 * s(t), head=(-.20, .22, 0), jaw=.30 + .06 * s(t, 2), L=L_((.110, 1.480, .215), (1, -.7, .25), (-.2, .9, -.2), fwd=(-.18, .80, -.10), curl=.22), R=R_((.110, 1.480, .215), (1, -.7, .25), (-.2, .9, -.2), fwd=(-.18, .80, -.10), curl=.22), feet=((.10, .16, .15), (-.12, -.10, -.3))),
        'reach': lambda t: dict(hip=(-.02, -.02, .03), pitch=.18, yaw=.30, head=(-.04, -.30, 0), jaw=.22, L=dict(HIP), R=R_((.28, 1.36 + .02 * s(t), .60), (.6, -1, 0), (-1, .2, 0), fwd=(-.05, .18, 1), curl=.10, splay=.08), feet=((.11, -.08, .35), (-.10, .14, -.05))),
        'look': lambda t: dict(hip=(.05, -.016, 0), hiproll=-.05, hipyaw=.15, yaw=.38, roll=-.04, head=(-.02, .62 + .05 * s(t), .03), jaw=.04, L=dict(SIDE), R=R_((.055, 1.66, .175), (1, -.15, .35), (-.1, .35, .9), fwd=(-1, .22, .15), curl=.12), feet=((.10, .0, .5), (-.14, .05, -.05))),
        'fist': lambda t: dict(hip=(0, -.03 + .015 * b(t, 2), 0), pitch=-.05, yaw=-.25, roll=.05, head=(-.06, .18, -.05), jaw=.36, L=L_((.25, 1.14, .24), (.7, -.6, -.7), (-.2, .9, .2), curl=1.0), R=R_((.29, 1.80 + .11 * b(t, 2), .20), (1, -.5, .1), (-.9, 0, -.3), curl=1.05, fwd=(0, 1, .05)), feet=((.14, .10, .2), (-.12, -.10, -.35))),
        'head': lambda t: dict(hip=(0, -.014, .01), pitch=-.10, head=(.06, -.12 + .08 * s(t), 0), jaw=.24, L=L_((.150, 1.715, .030), (1, .1, .15), (.1, -.5, 1), fwd=(-.85, .45, -.25), curl=.28), R=R_((.150, 1.715, .030), (1, .1, .15), (.1, -.5, 1), fwd=(-.85, .45, -.25), curl=.28), feet=((.13, 0, .2), (-.13, .03, -.2))),
        'wave': lambda t: dict(hip=(-.04, -.014, 0), hiproll=.05, yaw=.10, roll=.06, head=(0, -.18, .08), jaw=.15, L=dict(SIDE), R=R_((.36 + .10 * s(t, 1), 1.84, .18), (1, -.6, .1), (-1, .1, .1), fwd=(.18 * s(t, 1), 1, .05), curl=.10, splay=.07), feet=((.13, -.03, .35), (-.10, .04, -.1))),
    }
def bake(ps):
    C = clips(); return list(C), np.stack([ps.matrices(C[n](i / FR)) for n in C for i in range(FR)])
def skinned(v, W, M): return np.einsum('nb,bij,nj->ni', W, M[:, :, :3], v) + np.einsum('nb,bi->ni', W, M[:, :, 3])
