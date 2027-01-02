"""Look test, method B: a skeleton for a bare sculpted body, found from its own shape: rings of the skin at known distances from the fingertips, and slices of the legs and trunk; then Blender's own heat weights.
  python3 fit.py <body from extract_hbm.npz> <out.npz>"""
import sys, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from lib import *
B = 'Bip01 '
d = np.load(sys.argv[1]); v, f, nb = d['v'].astype(float), d['f'], int(d['nb']); eyeT = d['eye'] > 0; fb = f[~eyeT]; H = v[:nb, 1].max(); k = H / 1.80; V = v[:nb]
e = np.concatenate([fb[:, [0, 1]], fb[:, [1, 2]], fb[:, [2, 0]]]); g = coo_matrix((np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1), (e[:, 0], e[:, 1])), shape=(nb, nb)).tocsr(); J, par = {}, {}
def put(n, p, q): J[B + n] = np.asarray(p, float); par[B + n] = B + q if q else ''
def slice_(y, sel=None, w=.012): m = (abs(V[:, 1] - y) < w) & (sel if sel is not None else True); q = V[m]; return (q.min(0) + q.max(0)) / 2
trunk = abs(V[:, 0]) < .16 * k
for n, y, back, q in (('Pelvis', .497, .0, None), ('Spine', .565, .018, 'Pelvis'), ('Spine1', .650, .022, 'Spine'), ('Spine2', .735, .026, 'Spine1'), ('Neck', .845, .010, 'Spine2'), ('Head', .882, .004, 'Neck')): c = slice_(y * H, trunk if y < .8 else abs(V[:, 0]) < .07); put(n, [0, y * H, c[2] - back * k], q)
eyes = [v[np.unique(f[eyeT])]]; E = eyes[0]
for s, sg in (('L', 1), ('R', -1)):
    q = E[E[:, 0] * sg > 0]; put(s + 'Eye', (q.min(0) + q.max(0)) / 2, 'Head'); side = V[:, 0] * sg > 0; leg = side & (V[:, 1] < .50 * H)
    hip = slice_(.455 * H, leg & (abs(V[:, 0]) < .25)); put(f'{s} Thigh', [sg * .090 * k, .497 * H, J[B + 'Pelvis'][2]], 'Pelvis'); put(f'{s} Calf', slice_(.277 * H, leg), f'{s} Thigh'); put(f'{s} Foot', slice_(.052 * H, leg & (V[:, 2] < J[B + 'Pelvis'][2] + .03)) * [1, 1, 1], f'{s} Calf'); toe = V[leg & (V[:, 1] < .04)]; put(f'{s} Toe0', [J[f'{B}{s} Foot'][0] + sg * .012, .018, toe[:, 2].max() - .065 * k], f'{s} Foot')
    # the hand: the five fingertips are the far ends of the skin from the elbow
    cand = np.where(side & (abs(V[:, 0]) > .30 * k))[0]; tip0 = cand[np.argmin(V[cand, 1])]; D0 = dijkstra(g, False, tip0); wr = lambda r, D=D0: V[side & (abs(D - r) < .008)]
    q0 = wr(.262 * k).mean(0); src = np.where(side)[0][np.argmin(np.linalg.norm(V[side] - q0, axis=1))]; fromW = dijkstra(g, False, src); hand = side & (D0 < .30 * k) & (abs(V[:, 0]) > .2) & (fromW > .03 * k); m = side & (abs(D0 - .190 * k) < .010) & (fromW < .095 * k); W0 = V[m]; W0 = (W0.min(0) + W0.max(0)) / 2; el = wr(.440 * k); el = (el.min(0) + el.max(0)) / 2; idx = np.where(hand & (fromW > .09 * k))[0]; tips = []
    for t in idx[np.argsort(-fromW[idx])]:      # a fingertip: nothing near it on the skin lies farther from the forearm
        Dt = dijkstra(g, False, t, limit=.035 * k); near = np.isfinite(Dt)
        if fromW[t] >= fromW[near].max() - 1e-9: tips.append(t)
        if len(tips) == 5: break
    Ts = V[tips]; th = np.argmin(fromW[tips]); four = [t for i, t in enumerate(tips) if i != th]; four.sort(key=lambda t: np.linalg.norm(V[t] - V[tips[th]])); order = [tips[th]] + four; put(f'{s} Clavicle', [sg * .065 * k, .808 * H, J[B + 'Spine2'][2] + .01], 'Spine2')
    sh = [sg * .178 * k, .800 * H, 0]; near = V[side & (abs(V[:, 0]) > .15 * k) & (V[:, 1] > .76 * H)]; sh[2] = (near[:, 2].min() + near[:, 2].max()) / 2; put(f'{s} UpperArm', sh, f'{s} Clavicle'); put(f'{s} Forearm', el, f'{s} UpperArm'); put(f'{s} Hand', W0, f'{s} Forearm')
    print(s, 'tips', V[order].round(3).tolist())
    for i, t in enumerate(order):
        Dt = dijkstra(g, False, t); ring = lambda r: (lambda q: (q.min(0) + q.max(0)) / 2)(V[(abs(Dt - r * k) < .005) & hand]); r = (.088, .052, .028) if i == 0 else (.098, .054, .029) if i < 4 else (.080, .043, .024); p = f'{s} Hand'; tip = V[t]; ch = [ring(r[2]), ring(r[1])]; dirn = unit(ch[1] - ch[0]); base = ch[1] + unit(unit(W0 - ch[1]) + dirn) * (r[0] - r[1]) * k
        for n, c in ((f'{s} Finger{i}', base), (f'{s} Finger{i}1', ch[1]), (f'{s} Finger{i}2', ch[0])): put(n, c, p); p = n
        J['tip' + s + str(i)] = tip
put('MJaw', J[B + 'Head'] + [0, .02, .03], 'Head')
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('m'); z = lambda p: (p[0], -p[2], p[1]); me.from_pydata([z(p) for p in V], [], fb.tolist()); o = bpy.data.objects.new('o', me); sc = bpy.context.scene.collection; sc.objects.link(o); ar = bpy.data.armatures.new('a'); A = bpy.data.objects.new('a', ar); sc.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT'); skip = {B + x for x in ('LEye', 'REye', 'MJaw')}; tail = {B + 'Head': [0, H - .01, J[B + 'Head'][2] + .01], B + 'Pelvis': J[B + 'Spine'], B + 'Spine2': J[B + 'Neck'], B + 'L Hand': J[B + 'L Finger2'], B + 'R Hand': J[B + 'R Finger2'], B + 'L Toe0': J[B + 'L Toe0'] + [0, 0, .05], B + 'R Toe0': J[B + 'R Toe0'] + [0, 0, .05]}
for n in J:
    if n.startswith('tip') or n in skip: continue
    b = ar.edit_bones.new(n); b.head = z(J[n]); kid = [m for m in J if par.get(m) == n and m not in skip]; t = tail.get(n); q = n.split('Finger')
    if t is None: t = J[kid[0]] if kid else J['tip' + n[6] + q[1][0]] if len(q) > 1 else J[n] + [0, .05, 0]
    b.tail = z(t)
bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(True); A.select_set(True); bpy.context.view_layer.objects.active = A; print('weights', bpy.ops.object.parent_set(type='ARMATURE_AUTO')); names = [g.name for g in o.vertex_groups] ; W = np.zeros((len(v), len(names)))
for q in me.vertices:
    for gr in q.groups: W[q.index, gr.group] = gr.weight
iH = names.index(B + 'Head'); yb = H * (.866 + .024 * np.clip((.09 - v[:, 2]) / .12, 0, 1)); hw = S(yb - .026 - .040 * S(.06, -.02, v[:, 2]), yb + .004 + .022 * S(.06, -.02, v[:, 2]), v[:, 1]) * (abs(v[:, 0]) < .12); W *= (1 - hw)[:, None]; W[:, iH] += hw; W[nb:] = 0;      # (the jaw belongs to the skull)
empty = W[:nb].sum(1) < 1e-4; print('corners without a bone', empty.sum())
names = [str(n) for n in names] + [B + 'MJaw', B + 'LEye', B + 'REye']; W = np.concatenate([W, np.zeros((len(v), 3))], 1); W[nb:, -2] = v[nb:, 0] > 0; W[nb:, -1] = v[nb:, 0] <= 0; jn = [n for n in J if not n.startswith('tip')]
# one sheet: the body's islands on the left 94 %, a strip on the right for the eyes and the flat patches
uv = d['uv'].copy(); uv[..., 0] *= .94; c = {s: J[f'{B}{s}Eye'] for s in 'LR'}; et = f[eyeT]; ev = v[et]; cc = np.where(ev[:, :1, :1] > 0, c['L'], c['R']); rel = (ev - cc) / .0135; uv[eyeT] = np.stack([.971 + rel[..., 0] * .020, .90 + rel[..., 1] * .040 * (rel[..., 2] > -2)], -1)
np.savez_compressed(sys.argv[2], v=v, f=f, uv=uv, mat=np.zeros(len(f), int), w=W.astype(np.float32), names=np.array(names), jn=np.array(jn), j=np.array([J[n] for n in jn]), jp=np.array([par[n] for n in jn]), eye=eyeT)
for n in ('Neck', 'Head', 'L UpperArm', 'L Forearm', 'L Hand', 'L Finger0', 'L Finger1', 'L Finger11', 'L Finger2', 'L Finger3', 'L Finger4', 'L Thigh', 'L Calf', 'L Foot', 'LEye'): print(n, J[B + n].round(3))
