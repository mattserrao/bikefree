"""A human body to pose: MakeHuman's base mesh (CC0; tools/people/mh/extract.py) in one shape, moved part by part into a pose. [riders and fans, 1 Jan 2027]
(owner: riders and spectators "do not look good at all"; chose soft realism from a CC0 base, reshaped in Blender.) The rider (tools/build_rider.py) and the fans
(tools/people/build_fans.py) are both made of it, so they are one family.

    B = Body({'male-young': 1, 'male-max-avg': .3})        B.v corners (metres; x the figure's right, y forward, z up; feet on z = 0) · B.quads · B.w weights by part · B.j joints
    B.scale(k)                                 the whole figure
    M = aim(a, b, pole, a2, b2, pole2, wide)   the move that takes the bone a→b (and the side `pole`) to a2→b2 (and pole2): 4 × 4; its length follows, its girth × wide
    P = B.posed({part: M})                     the corners, every one moved by its parts' moves in the shares of its weights
    B.relax(P, where, turns)                   the skin eased where `where` (a share per corner) is above 0: the creases a bend leaves
"""
import os, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = np.load(os.path.join(HERE, 'mh', 'body.npz'))
PARTS = [str(p) for p in D['parts']]
TARGETS = sorted(k[2:-2] for k in D.files if k.startswith('t_') and k.endswith('_i'))


def unit(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)


def frame(d, pole):
    x = unit(d); y = unit(np.asarray(pole, float) - x * np.dot(pole, x)); return np.stack([x, y, np.cross(x, y)], 1)      # columns


def aim(a, b, pole, a2, b2, pole2, wide=None, long=None):
    """4 × 4: the bone a→b with `pole` beside it, to a2→b2 with pole2. Its length scales with the bone's unless `long` says; across, by `wide` (default: the root of that)."""
    a, b, a2, b2 = (np.asarray(q, float) for q in (a, b, a2, b2)); k = long if long is not None else np.linalg.norm(b2 - a2) / np.linalg.norm(b - a); w = np.sqrt(k) if wide is None else wide
    R = frame(b2 - a2, pole2) @ np.diag([k, w, w]) @ frame(b - a, pole).T; M = np.eye(4); M[:3, :3] = R; M[:3, 3] = a2 - R @ a; return M


def blend(M1, M2, t):
    """Between two moves: the turn by the shortest way, the rest straight."""
    from mathutils import Matrix
    def split(M): U, S, Vt = np.linalg.svd(M[:3, :3]); R = U @ Vt; return R, R.T @ M[:3, :3]
    R1, S1 = split(M1); R2, S2 = split(M2); q = Matrix(R1.tolist()).to_quaternion().slerp(Matrix(R2.tolist()).to_quaternion(), t); R = np.array(q.to_matrix())
    M = np.eye(4); M[:3, :3] = R @ (S1 * (1 - t) + S2 * t); M[:3, 3] = M1[:3, 3] * (1 - t) + M2[:3, 3] * t; return M


def at(M, p): return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]


def pinned(M, rest, to):
    """The same move, shifted so that the point `rest` lands on `to`."""
    M = M.copy(); M[:3, 3] += np.asarray(to, float) - at(M, rest); return M


class Body:
    def __init__(self, shape=None, face=None):
        """shape: {target: share}; face: {'male-1' … 'female-3': share}: one of MakeHuman's three faces, on the head only."""
        v = D['v'].astype(float).copy()
        for k, x in (shape or {}).items(): v[D[f't_{k}_i']] += x * D[f't_{k}_d'].astype(float)
        hw = D['w'][:, PARTS.index('head')].astype(float) / 255 + D['w'][:, PARTS.index('neck3')].astype(float) / 255 * .5
        for k, x in (face or {}).items():
            d = D[f'f_{k}'].astype(float); h = np.clip(hw, 0, 1)[:, None]; d = d - (d * h).sum(0) / h.sum()      # (its shape only: not how much taller or shorter that one stands)
            v += x * d * h
        self.v = np.stack([-v[:, 0], v[:, 2], v[:, 1]], 1) * .1; self.quads = D['body']; self.eyes = D['eyes']; self.w = D['w'].astype(float) / 255; self.w /= np.maximum(self.w.sum(1, keepdims=True), 1e-9)
        self.used = np.unique(self.quads); self.v[:, 2] -= self.v[self.used, 2].min(); self._joints(); self._ring = None; self.mark = {k[2:]: D[k].astype(float) for k in D.files if k.startswith('m_')}

    def _joints(self): self.j = {k[2:]: self.v[D[k]].mean(0) for k in D.files if k.startswith('j_')}

    def scale(self, k): self.v *= k; self._joints(); return self

    def part(self, name): return self.w[:, PARTS.index(name)]

    def posed(self, moves, v=None):
        v = self.v if v is None else v; out = np.zeros_like(v); h = np.concatenate([v, np.ones((len(v), 1))], 1)
        for i, p in enumerate(PARTS):
            w = self.w[:, i]
            if w.any(): out += w[:, None] * (h @ moves[p].T)[:, :3]
        return out

    def neighbours(self):
        if self._ring is None:
            n = len(self.v); A = [[] for _ in range(n)]
            for q in self.quads:
                for i in range(4): A[q[i]].append(q[(i + 1) % 4]); A[q[i]].append(q[(i + 3) % 4])
            m = max(len(a) for a in A); R = np.full((n, m), -1)
            for i, a in enumerate(A): a = list(set(a)); R[i, :len(a)] = a
            self._ring = R
        return self._ring

    def relax(self, P, where, turns=8, keep=.5):
        """Each corner towards the middle of its neighbours, by where × keep a turn."""
        R = self.neighbours(); ok = R >= 0; n = np.maximum(ok.sum(1), 1)[:, None]; P = P.copy(); w = np.clip(where, 0, 1)[:, None] * keep
        for _ in range(turns):
            mid = (P[np.where(ok, R, 0)] * ok[..., None]).sum(1) / n; P += w * (mid - P)
        return P

    def tris(self, faces=None):
        q = self.quads if faces is None else faces; return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def picture(P, T, view='side', size=700, box=None, light=(.4, -.5, .75)):
    """A plain shaded picture for checking a shape: view 'side' (from the figure's right), 'front', 'back', 'top' or 'q' (three quarters from behind, the saddle's view). → an array h × w × 3 (0–255)."""
    ax = {'side': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 'front': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), 'back': ((1, 0, 0), (0, 0, 1), (0, -1, 0)), 'top': ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
          'q': (unit((1, .45, 0)), (0, 0, 1), unit((.45, -1, .35)))}[view]
    U, Vv, N = (np.array(a, float) for a in ax); Vv = unit(Vv - N * np.dot(Vv, N) * (view == 'q')); U = unit(np.cross(Vv, N)) if view == 'q' else U; x = P @ U; y = P @ Vv; z = P @ N
    used = np.unique(T); lo = np.array([x[used].min(), y[used].min()]) if box is None else np.array(box[:2], float); hi = np.array([x[used].max(), y[used].max()]) if box is None else np.array(box[2:], float); s = (size - 20) / max(hi - lo)
    W, H = int((hi[0] - lo[0]) * s) + 20, int((hi[1] - lo[1]) * s) + 20; px = (x - lo[0]) * s + 10; py = H - ((y - lo[1]) * s + 10); img = np.full((H, W, 3), 236.); zb = np.full((H, W), -1e9)
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); face = n @ N; L = unit(light); sh = .30 + .70 * np.clip(n @ L, 0, 1) + .12 * np.clip(n @ unit((-.6, .3, .2)), 0, 1)
    for t in np.nonzero(face > 0)[0]:
        i, j, k = T[t]; X = px[[i, j, k]]; Y = py[[i, j, k]]; x0, x1 = int(max(0, np.floor(X.min()))), int(min(W - 1, np.ceil(X.max()))); y0, y1 = int(max(0, np.floor(Y.min()))), int(min(H - 1, np.ceil(Y.max())))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); d = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        if abs(d) < 1e-9: continue
        l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / d; l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / d; l2 = 1 - l0 - l1; m = (l0 >= -1e-3) & (l1 >= -1e-3) & (l2 >= -1e-3)
        zz = l0 * z[i] + l1 * z[j] + l2 * z[k]; sub = zb[y0:y1 + 1, x0:x1 + 1]; m &= zz > sub; sub[m] = zz[m]; img[y0:y1 + 1, x0:x1 + 1][m] = np.array([205, 170, 150]) * sh[t]
    return np.clip(img, 0, 255).astype(np.uint8)
