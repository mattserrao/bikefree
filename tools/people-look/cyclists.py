"""The other cyclists, from cyclists.mjs's pedalling: two levels of a man and a woman on a bike, each corner with its place at every moment, what colours it, and its own shade. → models/look/cyclists.bin
  python3 cyclists.py <folder>"""
import sys, os, json, numpy as np
from PIL import Image
from lib import *
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); toLin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
# what colours a corner (js/world/toolbox/life/figures/cyclists.js): 0 itself, 1 shirt, 2 second colour, 3 trousers, 4 skin, 5 helmet, 6 frame, 7 arm (skin, or the shirt's sleeve), 8 leg (skin, or trousers), 9 sock or trousers, 10 hair
OWN, SHIRT, SECOND, PANTS, SKIN, HELM, FRAME, ARM, LEG, SOCK, HAIR = range(11)
def less(v, f, n, a):      # v: first frame; a: per-corner arrays carried over
    from scipy.spatial import cKDTree
    if len(f) <= n: return f, {k: x for k, x in a.items()}
    q = decimate(dict(v=v, f=f, c_uv=np.zeros((len(f), 3, 2))), n); w, k = cKDTree(v).query(q['v'], 3); w = 1 / (w + 1e-5); w /= w.sum(1, keepdims=True); return q['f'], {n2: (x[k] * w.reshape(*w.shape, *[1] * (x.ndim - 1))).sum(1) if x.dtype.kind == 'f' else x[k[:, 0]] for n2, x in a.items()}
def build(folder):
    atlas = np.asarray(Image.open(next(f'{ROOT}/models/{n}' for n in os.listdir(f'{ROOT}/models') if n.startswith('rider') and n.endswith(('.webp', '.png', '.jpg')) and 'pacer' not in n)).convert('RGB'), float) / 255; col = np.asarray(Image.open(f'{ROOT}/models/look/riders-color.webp').convert('RGB'), float) / 255; mask = np.asarray(Image.open(f'{ROOT}/models/look/riders-mask.webp').convert('RGB'), float) / 255
    at = lambda im, uv: im[np.clip((uv[:, 1] * im.shape[0]).astype(int), 0, im.shape[0] - 1), np.clip((uv[:, 0] * im.shape[1]).astype(int), 0, im.shape[1] - 1)]; A, head = {}, {}
    for name in 'mf':
        J = json.load(open(f'{folder}/{name}.json')); part, uv, idx = np.array(J['part']), np.array(J['uv']).reshape(-1, 2), np.array(J['idx']).reshape(-1, 3); F = np.array(J['frames']).reshape(len(J['frames']), -1, 3).transpose(1, 0, 2); k = at(mask, uv); c = at(col, uv); ca = toLin(at(atlas, uv)); zone = np.zeros(len(part), int); shade = np.ones((len(part), 3)) * .5; when = np.zeros(len(part), int)      # (when: 1 only with a helmet, 2 only without)
        lum = toLin(c) @ [.2126, .7152, .0722]; bike = part < 20
        bike &= ~np.isin(part, (4, 5, 6, 7, 8, 9, 10)); shade[bike] = ca[bike]; zone[bike & (part == 0)] = FRAME; fl = ca @ [.2126, .7152, .0722]; shade[bike & (part == 0)] = .5
        cl = part == 4; zone[cl] = np.where(k[cl, 2] > .5, PANTS, np.where(k[cl, 1] > .5, SECOND, SHIRT)); shade[cl] = (lum[cl] / .506 * .5)[:, None]
        for q in (9, 10): m = part == q; gl = np.minimum(k[:, 1], k[:, 2]) > .4; zone[m & ~gl] = SKIN; zone[m & gl] = OWN; shade[m & gl] = .02; shade[m & ~gl] = (lum[m & ~gl] / .386 * .5)[:, None]
        m = part == 40; zone[m] = ARM; shade[m] = np.clip(lum[m] / .386 * .5, .2, .62)[:, None]; m = part == 41; zone[m] = np.where(k[m, 0] * .96 + 1 > 1.6, SOCK, LEG); shade[m] = np.clip(lum[m] / .386 * .5, .2, .62)[:, None]
        m = np.isin(part, (42, 43, 143)); zone[m] = np.where(k[m, 0] > .5, HAIR, np.where(k[m, 2] > .5, OWN, SKIN)); shade[m] = np.where((k[m, 2] > .5)[:, None], toLin(c[m]) * .7, (lum[m] / np.where(k[m, 0] > .5, .30, .386) * .5)[:, None]); m = np.isin(part, (144, 152, 300)); zone[m] = HAIR
        for q, z, s in ((6, HELM, .5), (48, HELM, .26), (49, OWN, .012), (50, OWN, .02), (51, OWN, .02), (54, HELM, .28)): m = part == q; zone[m] = z; shade[m] = s
        when[np.isin(part, (6, 48, 49, 50, 51, 54))] = 1; when[part >= 100] = 2
        groups = [('bike', bike & np.isin(part, (0, 16, 17, 13)), (900, 190)), ('wheelR', bike & np.isin(part, (1, 15)), (760, 170)), ('wheelF', bike & np.isin(part, (2, 14)), (760, 170)), ('crank', bike & (part == 3), (160, 30)), ('feet', bike & np.isin(part, (11, 12)), (220, 60)), ('cloth', cl, (900, 190)), ('arms', part == 40, (420, 90)), ('hands', np.isin(part, (9, 10)), (220, 40)), ('legs', part == 41, (420, 110)), ('head', part == 42, (620, 110)), ('helmet', np.isin(part, (6, 48, 54, 49)), (380, 70)), ('glasses', np.isin(part, (50, 51)), (110, 20)), ('hair', part >= 100, (520, 110))]
        for L in range(2):
            V, T, Z, H, WH, n = [], [], [], [], [], 0
            for g, m, want in groups:
                f = idx[m[idx].all(1)]
                if not len(f): continue
                u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); xyz, w1, i1 = np.unique(np.round(np.concatenate([F[u, 0], zone[u, None] * 10.], 1), 5), axis=0, return_index=True, return_inverse=True); f = i1.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; u = u[w1]; f2, a = less(F[u, 0], f, want[L], dict(p=F[u].astype(float), z=zone[u], s=shade[u].astype(float), w=when[u])); tz = np.sort(a['z'][f2], 1)[:, 1]; key2 = (f2 * 16 + tz[:, None]).ravel(); uq, inv2 = np.unique(key2, return_inverse=True); vi2 = uq // 16; f2 = inv2.reshape(-1, 3); a = {k2: x[vi2] for k2, x in a.items()}; a['z'] = uq % 16      # (one colour a triangle: no run of one into the next)
                V.append(a['p']); Z.append(a['z']); H.append(a['s']); WH.append(a['w']); T.append(f2 + n); n += len(a['p'])
            V, T, Z, H, WH = map(np.concatenate, (V, T, Z, H, WH)); _, same = np.unique(np.round(V[:, 0], 5), axis=0, return_inverse=True); same = same.ravel()
            def nn(x):
                n = normals(x, T); g = np.zeros((same.max() + 1, 3)); np.add.at(g, same, n); return unit(g)[same]
            N = np.nan_to_num(np.stack([nn(V[:, i]) for i in range(V.shape[1])], 1)); N[np.abs(N).sum(-1) < .1] = [0, 1, 0]; occ = occlusion(V[:, 0], N[:, 0], T, 24, .4) if L == 0 else .55 + .45 * S(.2, 1.2, V[:, 0, 1]); H = np.clip(H * (.45 + .55 * occ)[:, None], 0, 1)
            q = N / np.abs(N).sum(-1, keepdims=True); o = q[..., [0, 2]].copy(); neg = q[..., 1] < 0; o[neg] = ((1 - np.abs(q[..., [2, 0]])) * np.where(q[..., [0, 2]] >= 0, 1, -1))[neg]; o8 = np.round((o * .5 + .5) * 255).astype(int); pk = (o8[..., 0] * 256 + o8[..., 1]).astype(np.uint16); pos = np.round(V * 8000).astype(np.int16)
            key = f'{name}{L}'; head[key] = [len(V), len(T)]; A[f'pos-{key}'] = pos; A[f'nrm-{key}'] = pk; A[f'idx-{key}'] = T.astype(np.uint16); A[f'mat-{key}'] = np.concatenate([np.round(np.sqrt(H) * 255), (Z * 4 + WH)[:, None]], 1).astype(np.uint8); print(key, len(V), len(T))
    pack(f'{ROOT}/models/look/cyclists.bin', dict(kind='cyclists', frames=V.shape[1] // 2, poses=['seated', 'standing'], levels=head), A)
build(sys.argv[1])
