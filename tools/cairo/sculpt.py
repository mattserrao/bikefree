"""[cairo, 25 Dec 2026] Sculpture for the street kits: a figure is written as a distance field (rounded boxes, limbs, melted together), turned into a skin, thinned, and coloured corner by corner with the shade that its own hollows cast.
Used by tools/cairo/statues.py. Needs scikit-image and fast-simplification, only here, when the models are built; the scene scripts don't."""
import numpy as np
from pittsburgh_kit import rgb


def ln(p): return np.sqrt((p * p).sum(-1))
def ball(p, c, r):
    r = np.asarray(r, float); q = p - np.asarray(c, float)
    if r.ndim == 0: return ln(q) - r
    k0 = ln(q / r); k1 = ln(q / (r * r)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def box(p, c, h, r=0.0, yaw=0, pitch=0, roll=0):
    q = p - np.asarray(c, float)
    for a, (i, j) in ((yaw, (0, 2)), (pitch, (1, 2)), (roll, (0, 1))):
        if a: t = np.radians(a); u, v = q[..., i].copy(), q[..., j].copy(); q = q.copy(); q[..., i] = u * np.cos(t) + v * np.sin(t); q[..., j] = -u * np.sin(t) + v * np.cos(t)
    d = np.abs(q) - (np.asarray(h, float) - r); return ln(np.maximum(d, 0)) + np.minimum(d.max(-1), 0) - r
def limb(p, a, b, r0, r1=None):
    a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return ln(p - a - t[..., None] * ab) - (r0 + (r1 - r0) * t)
def melt(*d, k=.3):
    o = d[0]
    for q in d[1:]: h = np.clip(.5 + .5 * (q - o) / k, 0, 1); o = q * (1 - h) + o * h - k * h * (1 - h)
    return o
def cut(a, b, k=.05): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a * (1 - h) + (-b) * h + k * h * (1 - h)
def mirror(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q


def skin(f, lo, hi, cell, tris, colour, m, dark=.55, ao=(1.0, 4), at=(0, 0, 0), scale=1, yaw=0, floor=True):
    """f(points) → distance, meshed in cells of `cell`, thinned to `tris`, laid into the kit model m. colour(points, normals) → 0–255 rgb by corner. One whole skin that shares its corners."""
    from skimage.measure import marching_cubes
    import fast_simplification as fs
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / cell).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * cell for i in range(3)]; D = np.empty(n, np.float32)
    for i in range(n[0]): Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij'); D[i] = f(np.stack([np.full(Y.shape, ax[0][i]), Y, Z], -1))
    D[0] = D[-1] = np.maximum(D[0], .01); D[:, -1] = np.maximum(D[:, -1], .01); D[:, :, 0] = np.maximum(D[:, :, 0], .01); D[:, :, -1] = np.maximum(D[:, :, -1], .01)
    if floor: pass
    else: D[:, 0] = np.maximum(D[:, 0], .01)
    V, F, _, _ = marching_cubes(D, 0); V = V * cell + lo
    if len(F) > tris: V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=1 - tris / len(F), agg=4)
    V = np.asarray(V, float); F = np.asarray(F); e = cell * .7; N = np.stack([f(V + np.eye(3)[i] * e) - f(V - np.eye(3)[i] * e) for i in range(3)], -1); N /= ln(N)[:, None] + 1e-9
    a = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = N[F].mean(1)
    if (np.einsum('ij,ij->i', a, g) < 0).mean() > .5: F = F[:, ::-1]
    occ = np.zeros(len(V)); step = ao[0]
    for k in range(1, ao[1] + 1): h = step * k; occ += np.clip((h - f(V + N * h)) / h, 0, 1) / 2 ** (k - 1)
    shade = np.clip(1 - occ * .62, dark, 1); C = np.clip(colour(V, N) * shade[:, None], 0, 255); t = np.radians(yaw); c, s = np.cos(t), np.sin(t); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); used = np.unique(F); remap = np.zeros(len(V), int); remap[used] = np.arange(len(used)); m.add((V[used] @ R.T) * scale + np.array(at, float), N[used] @ R.T, C[used], remap[F].ravel().tolist()); return len(F)
def facet(m, n0=0):
    """from corner list place n0 on, every face its own plane: cut stone, not clay"""
    I = m.I[n0:]; V, C, K = [m.V[i] for i in I], [m.C[i] for i in I], [m.K[i] for i in I]; N = []
    for k in range(0, len(V), 3): n = np.cross(np.subtract(V[k + 1], V[k]), np.subtract(V[k + 2], V[k])); N += [n / (np.linalg.norm(n) + 1e-9)] * 3; C[k] = C[k + 1] = C[k + 2] = np.mean(C[k:k + 3], 0)
    b = len(m.V); m.V += V; m.N += N; m.C += C; m.K += K; m.I = m.I[:n0] + list(range(b, b + len(V))); used = sorted(set(m.I)); at = {j: i for i, j in enumerate(used)}; m.V, m.N, m.C, m.K = ([L[j] for j in used] for L in (m.V, m.N, m.C, m.K)); m.I = [at[i] for i in m.I]
def beds(f, lo, hi, m, cols, thick=(.5, 1.2), step=.4, tol=.42, scale=1, seed=20, out=.0, at=(0, 0, 0), vary=.03):
    """weathered rock in its layers: every bed of f(points) is cut out by itself with an upright face, the hard ones standing further out (out), each in a colour of its own"""
    from skimage.measure import approximate_polygon, find_contours
    import mapbox_earcut as ec
    from paris.street_kit import tint
    R = np.random.default_rng(seed); y = lo[1]; ax, az = np.arange(lo[0], hi[0] + .01, step), np.arange(lo[2], hi[2] + .01, step); X, Z = np.meshgrid(ax, az, indexing='ij'); n = 0; at = np.array(at, float); G = lambda x, y, z: (x * scale + at[0], y * scale + at[1], z * scale + at[2])
    while y < hi[1]:
        h = R.uniform(*thick); D = f(np.stack([X, 0 * X + y + h / 2, Z], -1)) - (out if n % 3 == 1 else 0); D[0] = D[-1] = 1; D[:, 0] = D[:, -1] = 1; base = cols[int(R.integers(0, len(cols)))]; n += 1
        for c in find_contours(D, 0):
            P_ = approximate_polygon(c, tol)[:-1] * step + (lo[0], lo[2])
            if len(P_) < 4: continue
            if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P_, np.roll(P_, -1, 0))) < 0: P_ = P_[::-1]
            for a, b in zip(P_, np.roll(P_, -1, 0)): m.quad(G(b[0], y, b[1]), G(a[0], y, a[1]), G(a[0], y + h, a[1]), G(b[0], y + h, b[1]), tint(base, R.uniform(1 - vary, 1 + vary)))
            T = ec.triangulate_float64(P_, np.array([len(P_)], np.uint32)).reshape(-1, 3); V_ = np.array([G(p[0], y + h, p[1]) for p in P_]); q = np.cross(V_[T[:, 1]] - V_[T[:, 0]], V_[T[:, 2]] - V_[T[:, 0]])[:, 1]; m.add(V_, [(0, 1, 0)] * len(V_), rgb(tint(base, 1.06)), np.where(q[:, None] > 0, T, T[:, ::-1]).ravel().tolist())
        y += h
def stone(col, vary=.10, seed=3, bed=1.6, foot=None):
    """weathered stone: beds, blotches, darker at the foot"""
    base = rgb(col).astype(float)
    def f(V, N): y = V[:, 1]; k = 1 + vary * (.5 * np.sin(y * 6.283 / bed + np.sin(V[:, 0] * .7 + seed) + np.sin(V[:, 2] * .5)) + .5 * np.sin(V[:, 0] * 1.9 + V[:, 2] * 1.3 + seed) * np.sin(y * 1.7)); k = k * (1 if foot is None else .74 + .26 * np.clip(y / foot, 0, 1)); return base[None] * k[:, None]
    return f
