"""The shared rocks: outcrops, ledges, buttresses and boulders that stand out of steep ground on every mountain route. [shared rocks, 19 Dec 2026]

    python3.11 tools/blender/rocks/rocks.py      → models/rocks/rocks.json (three levels of detail each; the shade in their hollows baked in)

Three families, each for the rock it is made of: bed (limestone, sandstone: steps), mass (granite, gneiss: round joints), blade (schist, volcanic: broken plates). Made as a ball cut by planes, its sides stepped,
split and roughened, then thinned by Blender's decimation. Axes here: x across the face, y out of the hill, z up (the file's: y up, z out); 1 = a metre, the foot and the back are buried by the one who places them
(js/world/toolbox/landscape/crags.js). Their surface is the rock's own picture (tools/rock_textures.py), laid on in the shader.
"""
import base64, json, math, os, random, struct, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
LEVELS = (1500, 420, 110)


class Noise:
    def __init__(s, seed): s.g = np.random.default_rng(seed).random((32, 32, 32))
    def __call__(s, p):
        i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); i &= 31; j = (i + 1) & 31; g = s.g; a = lambda x, y, z: g[x[:, 0], y[:, 1], z[:, 2]]
        l = lambda u, v, t: u + (v - u) * t; fx, fy, fz = f.T
        return l(l(l(a(i, i, i), a(j, i, i), fx), l(a(i, j, i), a(j, j, i), fx), fy), l(l(a(i, i, j), a(j, i, j), fx), l(a(i, j, j), a(j, j, j), fx), fy), fz)
    def fbm(s, p, n=4): return sum(s(p * 2 ** o + o * 7.3) * .5 ** o for o in range(n)) / sum(.5 ** o for o in range(n)) - .5


def ball(level=6):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=level, radius=1); o = bpy.context.object; V = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', V); return o, V.reshape(-1, 3)


def rock(kind, W, D, H, seed, planes=16, lean=.0):
    o, U = ball(); R = np.random.default_rng(seed); N = Noise(seed); U /= np.linalg.norm(U, axis=1)[:, None]
    # a ball cut by planes: the facets of a broken block; blades are cut mostly along one slant
    P = R.normal(size=(planes, 3)); P /= np.linalg.norm(P, axis=1)[:, None]
    if kind == 'bed': P[:, 2] *= .35; P /= np.linalg.norm(P, axis=1)[:, None]; P[0] = (0, 0, 1); P[1] = (.12, .2, .97)
    if kind == 'blade': q = np.array([.75, .1, .65]); P[:planes // 2] = P[:planes // 2] * .35 + np.where(R.random((planes // 2, 1)) < .5, -1, 1) * q; P /= np.linalg.norm(P, axis=1)[:, None]
    d = .68 + .3 * R.random(planes); r = np.min(np.where(U @ P.T > .05, d / np.maximum(U @ P.T, .05), 9), axis=1); r = np.minimum(r, 1.25)
    if kind == 'mass': r = -np.log(np.sum(np.exp(-9 * np.where(U @ P.T > .05, np.minimum(d / np.maximum(U @ P.T, .05), 3), 3)), axis=1)) / 9 + .12
    p = U * r[:, None] * (W / 2, D / 2, H / 2)
    s = max(W, H)
    if kind == 'bed':      # steps: each bed set back or out by its own amount, a notch between two
        z = p[:, 2] + N.fbm(p / s * 1.6 + 5, 3) * H * .16; t = np.cumsum(.35 + R.random(40) ** 1.6 * 1.1) * H / 11; t -= t[20] if False else H * .7; i = np.clip(np.searchsorted(t, z) - 1, 0, 38); f = (z - t[i]) / (t[i + 1] - t[i]); k = (R.random(40) - .5)[i]
        out = 1 + .26 * k - .16 * np.exp(-((f - .02) / .1) ** 2) + .05 * (1 - f); p[:, 0] *= out; p[:, 1] *= out
        a = np.arctan2(p[:, 1], p[:, 0]) * 5 + i * 2.3; p[:, :2] *= (1 - .1 * np.exp(-(((a / 1.1) % 1 - .5) / .09) ** 2))[:, None]
    if kind == 'blade':    # plates of uneven thickness, each slipped along its slant
        n = np.array([.75, .1, .65]); n /= np.linalg.norm(n); q = p @ n + N.fbm(p / s * 2, 3) * s * .05; w = s * .085; i = np.floor(q / w).astype(int); k = (R.random(200) - .5)[i % 200]; e = np.array([-.65, .1, .75]); p += (e * (k * s * .16)[:, None]) ; p += np.array([0, 1, 0]) * (k * D * .12)[:, None]
    if kind == 'mass':     # two or three deep joints, round edges
        for _ in range(3): n = R.normal(size=3) * (1, .4, .5); n /= np.linalg.norm(n); q = p @ n - (R.random() - .5) * s * .5 + N.fbm(p / s * 1.5, 3) * s * .12; p *= (1 - .13 * np.exp(-(q / (s * .025)) ** 2))[:, None]
    p += U * (N.fbm(p / s * 3.2 + 9, 5) * s * (.11 if kind != 'mass' else .07))[:, None]; p[:, 0] += lean * p[:, 2]
    o.data.vertices.foreach_set('co', p.ravel()); o.data.update(); out = []
    total = len(o.data.polygons)
    for l, want in enumerate(LEVELS):
        c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); m = c.modifiers.new('d', 'DECIMATE'); m.ratio = want / total; g = bpy.context.evaluated_depsgraph_get(); e = c.evaluated_get(g).to_mesh(); e.calc_loop_triangles(); out.append(([Vector(v.co) for v in e.vertices], [tuple(t.vertices) for t in e.loop_triangles])); bpy.data.objects.remove(c)
    return out


DIRS = [Vector((math.cos(a * 2.39996) * math.sqrt(1 - z * z), math.sin(a * 2.39996) * math.sqrt(1 - z * z), z)) for a in range(40) for z in [(a + .5) / 40]]
def pack(V, F, size):
    V = [Vector((-v.x, v.z, v.y)) for v in V]      # (the game's axes: y up, z out of the hill)
    T = BVHTree.FromPolygons(V, F); fn = []; nv = [Vector() for _ in V]
    for a, b, c in F: n = (V[b] - V[a]).cross(V[c] - V[a]); fn.append(n.normalized()); nv[a] += n; nv[b] += n; nv[c] += n
    ao = []
    for v, n in zip(V, nv):
        n = n.normalized(); t = n.orthogonal().normalized(); b = n.cross(t); hit = 0; w = 0
        for d in DIRS: q = t * d.x + b * d.y + n * d.z; h = T.ray_cast(v + n * size * .01, q, size * .5); w += d.z; hit += d.z * (0 if h[0] is None else 1 - h[3] / (size * .5))
        ao.append(1 - .95 * hit / w)
    P, N, A, I, seen = [], [], [], [], {}      # (edges sharper than 32° stay sharp)
    for (a, b, c), n in zip(F, fn):
        for i in (a, b, c):
            m = nv[i].normalized(); m = m if m.dot(n) > .85 else (m * .4 + n).normalized(); k = (i, round(m.x, 1), round(m.y, 1), round(m.z, 1))
            if k not in seen: seen[k] = len(P) // 4; P += [round(x * 1000) for x in V[i]] + [0]; N += [round(x * 127) for x in m] + [0]; A += [round(255 * max(.05, min(1, ao[i])))]
            I.append(seen[k])
    e = lambda f, x: base64.b64encode(struct.pack(f'<{len(x)}{f}', *x)).decode(); return {'n': len(P) // 4, 'p': e('h', P), 'm': e('b', N), 'a': e('B', A), 'i': e('H', I)}


SET = {'bed_face': ('bed', 11, 7, 7, 1), 'bed_ledge': ('bed', 14, 6, 3.6, 2), 'bed_stack': ('bed', 6, 5.5, 8, 3), 'bed_block': ('bed', 4.2, 3.6, 2.6, 4), 'mass_face': ('mass', 11, 7, 8, 11), 'mass_slab': ('mass', 13, 7, 4, 12), 'mass_dome': ('mass', 7, 6, 6, 13), 'mass_block': ('mass', 3.8, 3.4, 2.8, 14),
       'blade_face': ('blade', 10, 6, 8, 21), 'blade_rib': ('blade', 12, 5, 5, 22), 'blade_tooth': ('blade', 4.5, 4, 8, 23), 'blade_block': ('blade', 3.8, 3, 2.6, 24)}
if __name__ == '__main__':
    out = {}
    for name, (kind, W, D, H, seed) in SET.items():
        L = rock(kind, W, D, H, seed, {'bed': 13, 'mass': 14, 'blade': 18}[kind]); out[name] = {'size': [W, D, H], 'triangles': [len(f) for _, f in L], 'lods': [pack(v, f, max(W, H)) for v, f in L]}; print(name, out[name]['triangles'], flush=True)
    p = os.path.join(ROOT, 'models/rocks/rocks.json'); json.dump({'format': 'bikefree-rocks-1', 'note': 'Shared rocks of the mountain routes: tools/blender/rocks/rocks.py', 'assets': out}, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p) >> 10, 'KB')
