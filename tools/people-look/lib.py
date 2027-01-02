"""Look test: the shared geometry kit — re-proportion and pose a body by its bones, cut it along a field, rasterise its texture space, folds to normals, occlusion, export.
Axes: three.js (x the figure's left, y up, z ahead), metres."""
import numpy as np, json, struct
from numba import njit

def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def frame(d, n): x = unit(d); y = unit(np.asarray(n, float) - x * np.dot(n, x)); return np.stack([x, y, np.cross(x, y)], 1)
def rotTo(d0, n0, d1, n1): return frame(d1, n1) @ frame(d0, n0).T
def rotAxis(a, t): a = unit(a); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def S(a, b, x): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)

def quat(R):
    K = np.array([[R[0,0]-R[1,1]-R[2,2], 0, 0, 0], [R[0,1]+R[1,0], R[1,1]-R[0,0]-R[2,2], 0, 0], [R[0,2]+R[2,0], R[1,2]+R[2,1], R[2,2]-R[0,0]-R[1,1], 0], [R[2,1]-R[1,2], R[0,2]-R[2,0], R[1,0]-R[0,1], R[0,0]+R[1,1]+R[2,2]]]) / 3
    w, V = np.linalg.eigh(K); q = V[[3, 0, 1, 2], np.argmax(w)]; return q if q[0] >= 0 else -q
def qmul(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2], -1)
def qrot(q, v): u = q[..., 1:]; w = q[..., :1]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)

class Body:
    def __init__(self, path):
        d = np.load(path, allow_pickle=False); self.v = d['v'].astype(float); self.f = d['f']; self.uv = d['uv'].astype(float); self.mat = d['mat']; self.w = d['w'].astype(float); self.names = list(d['names']); self.w /= self.w.sum(1, keepdims=True) + 1e-9
        self.j = {k: p.astype(float) for k, p in zip(d['jn'], d['j'])}; self.par = {k: p for k, p in zip(d['jn'], d['jp'])}; self.par['Bip01 L Clavicle'] = self.par['Bip01 R Clavicle'] = 'Bip01 Spine2'; self.par['Bip01 L Thigh'] = self.par['Bip01 R Thigh'] = 'Bip01 Pelvis'
    def normals(self, v=None): return normals(self.v if v is None else v, self.f)
    def weight(self, *keys): return sum(self.w[:, i] for i, n in enumerate(self.names) if any(k in n for k in keys))

def normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v)
    for i in range(3): np.add.at(n, f[:, i], fn)
    return unit(n)

def skin(v, n, W, names, R, j0, j1, mix=.5):
    """Linear and dual-quaternion skinning, half and half (elbows and knees keep their volume). R[name]: rotation, j0 → j1: where the bone's joint goes."""
    V1 = np.zeros_like(v); N1 = np.zeros_like(v); Q = np.zeros((len(v), 4)); D = np.zeros((len(v), 4)); ref = None
    for i, k in enumerate(names):
        w = W[:, i]
        if w.max() < 1e-4: continue
        r = R[k]; t = j1[k] - r @ j0[k]; V1 += w[:, None] * (v @ r.T + t); N1 += w[:, None] * (n @ r.T)
        q = quat(r); d = .5 * qmul(np.array([0, *t]), q)
        if ref is None: ref = q
        s = np.sign((Q @ q)); s[s == 0] = np.sign(ref @ q) or 1; Q += (w * s)[:, None] * q; D += (w * s)[:, None] * d
    L = np.linalg.norm(Q, axis=1, keepdims=True); Q /= L; D /= L; T = 2 * qmul(D, Q * np.array([1, -1, -1, -1]))[:, 1:]
    return V1 * (1 - mix) + (qrot(Q, v) + T) * mix, unit(N1)

def cut(M, field, keep=1):
    """Keep where field > 0 (keep 1) or < 0 (−1): triangles crossing zero are cut on the line. M: dict v, f, and per-corner arrays c_* (T,3,…), per-vertex a_* (n,…)."""
    g = field * keep; f = M['f']; v_keys = ['v'] + [k for k in M if k.startswith('a_')]; c_keys = [k for k in M if k.startswith('c_')]; t_keys = [k for k in M if k.startswith('t_')]
    V = {k: [M[k]] for k in v_keys}; n = len(M['v']); edge = {}; F = []; C = {k: [] for k in c_keys}; T = {k: [] for k in t_keys}; add = []
    ins = g[f] > 0; cnt = ins.sum(1); whole = np.where(cnt == 3)[0]
    for t in np.where((cnt == 1) | (cnt == 2))[0]:
        poly = []
        for i in range(3):
            a, b = f[t, i], f[t, (i + 1) % 3]
            if g[a] > 0: poly.append((a, {k: M[k][t, i] for k in c_keys}))
            if (g[a] > 0) != (g[b] > 0):
                u = g[a] / (g[a] - g[b]); key = (min(a, b), max(a, b))
                if key not in edge: edge[key] = n + len(add); add.append((a, b, u))
                poly.append((edge[key], {k: M[k][t, i] * (1 - u) + M[k][t, (i + 1) % 3] * u for k in c_keys}))
        for i in range(1, len(poly) - 1):
            q = (poly[0], poly[i], poly[i + 1]); F.append([p[0] for p in q])
            for k in c_keys: C[k].append([p[1][k] for p in q])
            for k in t_keys: T[k].append(M[k][t])
    o = {}
    if add: a, b, u = np.array([x[0] for x in add]), np.array([x[1] for x in add]), np.array([x[2] for x in add])
    for k in v_keys: x = M[k]; o[k] = np.concatenate([x, x[a] * (1 - u).reshape(-1, *[1] * (x.ndim - 1)) + x[b] * u.reshape(-1, *[1] * (x.ndim - 1))]) if add else x
    o['f'] = np.concatenate([f[whole], np.array(F, int).reshape(-1, 3)]); 
    for k in c_keys: o[k] = np.concatenate([M[k][whole], np.array(C[k]).reshape(-1, *M[k].shape[1:])])
    for k in t_keys: o[k] = np.concatenate([M[k][whole], np.array(T[k], M[k].dtype)])
    return tidy(o)

def tidy(M):
    used = np.unique(M['f']); m = -np.ones(len(M['v']), int); m[used] = np.arange(len(used)); o = {k: (x[used] if k == 'v' or k.startswith('a_') else x) for k, x in M.items()}; o['f'] = m[M['f']]; return o

def border(M):
    """Directed border edges (a, b, triangle, corner)."""
    E = {}
    for t, tri in enumerate(M['f']):
        for i in range(3): E[(tri[i], tri[(i + 1) % 3])] = (t, i)
    return [(a, b, t, i) for (a, b), (t, i) in E.items() if (b, a) not in E]

def hem(M, where, depth=.006, tuck=.004):
    """An edge turned in: the border of a shell goes inward (against its normal) so cloth has a thickness. where(points) → bool."""
    n = normals(M['v'], M['f']); B = [e for e in border(M) if where(M['v'][e[0]][None])[0] and where(M['v'][e[1]][None])[0]]
    if not B: return M
    ids = np.unique([[a, b] for a, b, _, _ in B]); base = len(M['v']); m = {q: base + i for i, q in enumerate(ids)}; o = dict(M); new = M['v'][ids] - n[ids] * depth
    o['v'] = np.concatenate([M['v'], new]); 
    for k in M:
        if k.startswith('a_'): o[k] = np.concatenate([M[k], M[k][ids]])
    F = []; C = {k: [] for k in M if k.startswith('c_')}; T = {k: [] for k in M if k.startswith('t_')}
    for a, b, t, i in B:
        F += [[b, a, m[a]], [b, m[a], m[b]]]; j = (i + 1) % 3
        for k in C: ca, cb = M[k][t, i], M[k][t, j]; C[k] += [[cb, ca, ca], [cb, ca, cb]]
        for k in T: T[k] += [M[k][t]] * 2
    o['f'] = np.concatenate([M['f'], np.array(F)])
    for k in C: o[k] = np.concatenate([M[k], np.array(C[k])])
    for k in T: o[k] = np.concatenate([M[k], np.array(T[k], M[k].dtype)])
    return o

def join(Ms):
    o = {}; keys = set.intersection(*[set(m) for m in Ms]); b = np.cumsum([0] + [len(m['v']) for m in Ms])
    for k in keys: o[k] = np.concatenate([m[k] + b[i] if k == 'f' else m[k] for i, m in enumerate(Ms)])
    return o

def smooth(v, f, k, turns, lam=.5):
    """k: how much each corner gives (0–1)."""
    import scipy.sparse as sp
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),) * 2).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); d[d == 0] = 1; v = v.copy(); k = (np.ones(len(v)) * k)[:, None] * lam
    for _ in range(turns): v += k * ((A @ v) / d[:, None] - v)
    return v

@njit(cache=True)
def _raster(uv, H, W, tid, bar):
    for t in range(len(uv)):
        x0, y0, x1, y1, x2, y2 = uv[t, 0, 0], uv[t, 0, 1], uv[t, 1, 0], uv[t, 1, 1], uv[t, 2, 0], uv[t, 2, 1]; d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(y0, y1, y2) - .5)), min(H - 1, int(max(y0, y1, y2) + .5)) + 1):
            for x in range(max(0, int(min(x0, x1, x2) - .5)), min(W - 1, int(max(x0, x1, x2) + .5)) + 1):
                a = ((y1 - y2) * (x + .5 - x2) + (x2 - x1) * (y + .5 - y2)) / d; b = ((y2 - y0) * (x + .5 - x2) + (x0 - x2) * (y + .5 - y2)) / d; c = 1 - a - b
                if a >= -1e-4 and b >= -1e-4 and c >= -1e-4: tid[y, x] = t; bar[y, x, 0] = a; bar[y, x, 1] = b; bar[y, x, 2] = c
def raster(uv, W, H):
    tid = -np.ones((H, W), np.int32); bar = np.zeros((H, W, 3), np.float32); _raster(uv * np.array([W, H]), H, W, tid, bar); return tid, bar
def texels(R, x, f):
    """A per-vertex array at every texel covered."""
    tid, bar = R; m = tid >= 0; o = np.zeros((*tid.shape, x.shape[1]), np.float32); o[m] = (x[f[tid[m]]] * bar[m][:, :, None]).sum(1); return o
def bleed(img, mask, turns=12):
    """Colours run past the islands' edges, so small mips stay clean."""
    img = img.astype(np.float32).copy(); m = mask.copy()
    for _ in range(turns):
        s = np.zeros_like(img); c = np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(img * m[..., None], (dy, dx), (0, 1)); c += np.roll(m, (dy, dx), (0, 1))
        g = ~m & (c > 0); img[g] = s[g] / c[g][:, None]; m |= g
    return img
def bump(h, pos, mask):
    """A height in metres over the texture → a tangent-space normal (+u, +v down the image), by the texel's own size on the body."""
    du = np.gradient(pos, axis=1); dv = np.gradient(pos, axis=0); lu = np.maximum(np.linalg.norm(du, axis=2), 1e-5); lv = np.maximum(np.linalg.norm(dv, axis=2), 1e-5); gu = np.gradient(h, axis=1) / lu; gv = np.gradient(h, axis=0) / lv
    e = ~(mask & np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1)); gu[e] = gv[e] = 0; return unit(np.stack([-np.clip(gu, -1.5, 1.5), -np.clip(gv, -1.5, 1.5), np.ones_like(h)], -1))

def noise3(p, seed=0):
    """Smooth value noise, −1 … 1."""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); u = p - i; u = u * u * (3 - 2 * u); o = 0
    def h(q): x = (q[..., 0] * 374761393 + q[..., 1] * 668265263 + q[..., 2] * 2147483647 + seed * 974634777) & 0xffffffff; x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff; return ((x ^ (x >> 16)) & 0xffff) / 32767.5 - 1
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + h(i + np.array([a, b, c])) * (u[..., 0] if a else 1 - u[..., 0]) * (u[..., 1] if b else 1 - u[..., 1]) * (u[..., 2] if c else 1 - u[..., 2])
    return o

def occlusion(v, n, f, rays=40, far=.5, extra=None, floor=True):
    import bpy  # (mathutils comes with it)
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    b = BVHTree.FromPolygons(v.tolist(), f.tolist()); i = np.arange(rays) + .5; ph = np.arccos(1 - i / rays); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); o = np.zeros(len(v))
    for k in range(len(v)):
        z = n[k]; a = np.array([0, 1., 0]) if abs(z[1]) < .9 else np.array([1., 0, 0]); x = unit(np.cross(a, z)); y = np.cross(z, x); dd = D @ np.stack([x, y, z]); p = Vector(v[k] + z * .003); s = 0; W = 0
        for d, c in zip(dd, D[:, 2]): W += c; h = b.ray_cast(p, Vector(d), far); s += c * (1 if h[0] is None else min(1, h[3] / far) ** .7)
        o[k] = s / W
    return o

def weld(M, n):
    """Corners with one uv each → (vertex arrays, index)."""
    T = len(M['f']); ci = M['f'].ravel(); uv = np.round(M['c_uv'].reshape(-1, 2) * 65535).astype(np.int64); key = ci.astype(np.int64) * (1 << 34) + uv[:, 0] * (1 << 17) + uv[:, 1]; _, first, inv = np.unique(key, return_index=True, return_inverse=True)
    return ci[first], uv[first] / 65535, inv.reshape(T, 3)
def order(idx, nv):
    try:
        from scipy.sparse import coo_matrix
    except ImportError: pass
    return idx

def top4(W):
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w = w / w.sum(1, keepdims=True); q = np.floor(w * 255 + .5).astype(int); q[:, 0] += 255 - q.sum(1); return i.astype(np.uint8), q.astype(np.uint8)

def pack(path, meta, arrays):
    """One binary: 'BFPL', the header's length, a JSON header, then each array on a 4-byte edge."""
    at = 0; H = dict(meta, arrays={}); blob = b''
    for k, a in arrays.items(): b = a.tobytes(); H['arrays'][k] = [str(a.dtype), list(a.shape), at]; b += b'\0' * (-len(b) % 4); blob += b; at += len(b)
    h = json.dumps(H, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); open(path, 'wb').write(b'BFPL' + struct.pack('<I', len(h)) + h + blob); print(path, round((8 + len(h) + at) / 1024), 'KB')

def rim(M, turns=14):
    """The cut edges themselves, drawn smooth along their own line."""
    import scipy.sparse as sp
    E = np.array([[a, b] for a, b, _, _ in border(M)]); n = len(M['v']); A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr(); d = np.asarray(A.sum(1)).ravel(); v = M['v'].copy(); m = d > 0
    for _ in range(turns): v[m] += .5 * ((A @ v)[m] / d[m][:, None] - v[m])
    return v


def simpler(M, tris):
    """Fewer triangles (Blender's collapse), flat-coloured pieces only: the uv of the nearest old triangle's corner."""
    import bpy
    me = bpy.data.meshes.new('m'); me.from_pydata(M['v'].tolist(), [], M['f'].tolist()); zone = np.unique(M['c_uv'][:, 0], axis=0, return_inverse=True); me.polygons.foreach_set('material_index', zone[1].ravel())
    for _ in range(len(zone[0])): me.materials.append(bpy.data.materials.new('z'))
    o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / len(M['f'])); d.use_collapse_triangulate = True; g = bpy.context.evaluated_depsgraph_get(); m2 = o.evaluated_get(g).to_mesh(); v = np.zeros(len(m2.vertices) * 3); m2.vertices.foreach_get('co', v); m2.calc_loop_triangles(); f = np.zeros(len(m2.loop_triangles) * 3, int); m2.loop_triangles.foreach_get('vertices', f); z = np.zeros(len(m2.loop_triangles), int); m2.loop_triangles.foreach_get('material_index', z); bpy.data.objects.remove(o); n = len(v) // 3
    out = dict(v=v.reshape(-1, 3), f=f.reshape(-1, 3), c_uv=np.repeat(zone[0][z][:, None], 3, 1))
    for k in M:
        if k.startswith('a_'): out[k] = np.repeat(M[k][:1], n, 0)
    return out

def decimate(M, tris):
    """Fewer triangles with the texture kept (Blender's collapse); weights and the rest come from the nearest old corner."""
    import bpy
    from scipy.spatial import cKDTree
    if len(M['f']) <= tris: return M
    me = bpy.data.meshes.new('m'); me.from_pydata(M['v'].tolist(), [], M['f'].tolist()); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', M['c_uv'].reshape(-1)); o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / len(M['f']); d.use_collapse_triangulate = True
    m2 = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.zeros(len(m2.vertices) * 3); m2.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m2.calc_loop_triangles(); n = len(m2.loop_triangles); f = np.zeros(n * 3, int); m2.loop_triangles.foreach_get('vertices', f); l = np.zeros(n * 3, int); m2.loop_triangles.foreach_get('loops', l); uv = np.zeros(len(m2.loops) * 2); m2.uv_layers[0].data.foreach_get('uv', uv); out = dict(v=v, f=f.reshape(-1, 3), c_uv=uv.reshape(-1, 2)[l].reshape(-1, 3, 2)); bpy.data.objects.remove(o)
    w, k = cKDTree(M['v']).query(v, 3); w = 1 / (w + 1e-6); w /= w.sum(1, keepdims=True)
    for q in M:
        if q.startswith('a_'): out[q] = (M[q][k] * w[:, :, None]).sum(1)
    return out
