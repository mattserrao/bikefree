"""The spectators: clothed Rocketbox people brought to the rest of js/engine/fans.js's own figure (standing, arms straight down; the shader poses them: fans.js POSE), three levels each, and one sheet of their folds.
  python3 folk_build.py <rocketbox folder> <npz folder>   → models/look/folk.bin, folk.webp
The heads are modelled (folk_head.py); the clothes are Rocketbox's, a little smoother.
Each corner: its joint (0 body, ±1 arm, ±2 hand, ±7 fingers, 3 head, ±4 leg), its region (what wears what: fans.js folk()), how far along its part. The sheet: what the paint does to a plain tone (128 = nothing)."""
import sys, os, numpy as np, cv2
from PIL import Image
from lib import *
import faces as F, quick
from rider_pose import proportion, root_is, ROOT
from scipy.ndimage import gaussian_filter as gf
B = 'Bip01 '
# region: 0 shirt body, 1 sleeve (upper arm), 2 forearm, 3 hand, 4 trousers (thigh), 5 shin, 6 shoe, 7 skin of neck and face, 8 hair (and beard), 9 spectacles, 10 skirt, 11 hat, 12 its dark parts, 13 woollen hat, 14 the hair a hat covers
FOLK = [('cap', 'Male_Adult_16', {}), ('skirt', 'Female_Party_02', dict(skirt=1)), ('hat', 'Male_Adult_01', dict(shorts=1)), ('man', 'Male_Adult_11', {}), ('woman', 'Female_Adult_01', {}), ('stout', 'Male_Adult_02', {}), ('hood', 'Female_Adult_12', dict(shorts=1)), ('old', 'Male_Adult_03', dict(specs=1)),
        ('afro', 'Female_Adult_17', {}), ('gran', 'Female_Adult_05', dict(specs=1)), ('lad', 'Male_Adult_20', {}), ('big', 'Female_Adult_08', {}), ('boy', 'Male_Child_02', dict(shorts=1)), ('girl', 'Female_Child_01', {})]
# each one's head (folk_head.py)
HEADS = {
    'cap': dict(hair='short', beard='full', wide=1.02, jaw=1.05, nose=1.1), 'skirt': dict(hair='long', jaw=.90, chin=.86, nose=.84, cheek=1.04, neck=.86), 'hat': dict(hair='curls', wide=.97, nose=1.15, chin=1.05), 'man': dict(hair='side', jaw=1.08, chin=1.16, nose=1.05, brow=1.2),
    'woman': dict(hair='pony', jaw=.92, chin=.88, nose=.88, neck=.86), 'stout': dict(hair='bald', beard='tache', wide=1.06, jaw=1.20, cheek=1.22, nose=1.25, neck=1.16), 'hood': dict(hair='bob', jaw=.94, chin=.86, nose=.84, cheek=1.08, neck=.86), 'old': dict(hair='bald', wide=.98, jaw=.98, chin=1.10, nose=1.3, brow=1.2),
    'afro': dict(hair='afro', jaw=.93, chin=.90, nose=1.0, cheek=1.06, neck=.88), 'gran': dict(hair='perm', jaw=1.04, chin=.95, nose=1.02, cheek=1.18, neck=.92), 'lad': dict(hair='buzz', wide=.97, jaw=1.0, chin=1.05, nose=1.0), 'big': dict(hair='bun', wide=1.04, jaw=1.12, chin=.92, nose=.92, cheek=1.22, neck=1.02),
    'boy': dict(hair='short', wide=1.03, jaw=.96, chin=.72, nose=.70, cheek=1.24, neck=.80), 'girl': dict(hair='bunches', wide=1.03, jaw=.94, chin=.70, nose=.66, cheek=1.24, neck=.78),
}
AXM, SHY, ELY, WRY, HIPY, HX, KNY, ANY = .205, 1.405, 1.105, .843, .90, .098, .485, .075
CELL, COLS = 512, 4

def one(b):
    """A child's bones are numbered otherwise."""
    import re; fix = lambda k: re.sub(r'^Bip\d+', 'Bip01', str(k)) if k else k; b.names = [fix(k) for k in b.names]; b.j = {fix(k): p for k, p in b.j.items()}; b.par = {fix(k): fix(p) for k, p in b.par.items()}; b.par['Bip01 L Clavicle'] = b.par['Bip01 R Clavicle'] = 'Bip01 Spine2'; b.par['Bip01 L Thigh'] = b.par['Bip01 R Thigh'] = 'Bip01 Pelvis'; return b

def stand(b, woman, kid):
    bare = b.w.sum(1) < .5; b.w[bare, b.names.index(B + 'Head')] = 1
    j = b.j; hip, sh = j[f'{B}L Thigh'], j[f'{B}L UpperArm']; sp = (SHY - HIPY) / (sh[1] - hip[1]); k = (HIPY - ANY) / (hip[1] - j[f'{B}L Foot'][1]); g = k if kid else 1.
    if g != 1: b.v = b.v * g; b.j = {q: p * g for q, p in j.items()}; sp /= g      # (a child as tall as everyone here: the game makes him small again)
    proportion(b, (HIPY - KNY, KNY - ANY), (SHY - ELY, ELY - WRY), spine=sp, head=.93 if kid else 1.); d = HIPY - b.j[f'{B}L Thigh'][1]; b.v[:, 1] += d
    for q in b.j: b.j[q] = b.j[q] + [0, d, 0]
    R, P = {}, {}; ax = .196 if woman else AXM
    for q in b.j: R[q], P[q] = np.eye(3), b.j[q]
    dz = -b.j[B + 'L UpperArm'][2]
    for q in P: P[q] = P[q] + [0, 0, dz * .6]
    for s, sg in (('L', 1), ('R', -1)):
        u, e, w = (f'{B}{s} {q}' for q in ('UpperArm', 'Forearm', 'Hand')); J = [np.array([sg * ax, SHY, 0]), np.array([sg * ax, ELY, 0]), np.array([sg * ax, WRY, 0])]; n = np.array([0, 0, 1.])
        for a, c, p in ((u, e, 0), (e, w, 1)): R[a] = rotTo(b.j[c] - b.j[a], n, J[p + 1] - J[p], n); P[a] = J[p]
        h = b.j[f'{B}{s} Finger2'] - b.j[w]; R[w] = rotTo(h, n, [0, -1, .06], n); P[w] = J[2]
        for q in b.j:
            if f'{s} Finger' in q: R[q] = R[w]; P[q] = P[w] + R[w] @ (b.j[q] - b.j[w])
        c = f'{B}{s} Clavicle'; P[c] = P[c] + (P[u] - b.j[u] - [0, 0, dz * .6]) * .5
        t, k2, f = (f'{B}{s} {q}' for q in ('Thigh', 'Calf', 'Foot')); L = [np.array([sg * HX, y, 0]) for y in (HIPY, KNY, ANY)]
        for a, c2, p in ((t, k2, 0), (k2, f, 1)): R[a] = rotTo(b.j[c2] - b.j[a], n, L[p + 1] - L[p], n); P[a] = L[p]
        P[f] = L[2]; o = f'{B}{s} Toe0'; P[o] = P[f] + b.j[o] - b.j[f]
    b.v, b.n = skin(b.v, b.normals(), b.w, b.names, R, b.j, P); b.j = P; b.v[:, 1] -= max(b.v[:, 1].min(), -9) - .0; return b

def folds(rb, name):
    """→ 512 × 512: the folds of the clothes under a light from above."""
    n = np.asarray(Image.open(f'{F.prefix(rb, name)}_body_normal.tga').convert('RGB').resize((1024, 1024), Image.LANCZOS), np.float32) / 255 * 2 - 1; n = np.stack([gf(n[..., i], 2.6) for i in range(3)], -1); f = 1 + 1.15 * n[..., 1] * .6 + .25 * (n[..., 2] - gf(n[..., 2], 24))
    return np.asarray(Image.fromarray((np.clip(np.clip(f, .55, 1.5) * .5, 0, 1) * 255).astype(np.uint8)).resize((CELL, CELL), Image.LANCZOS))

def specs():
    """Thin round frames, and their arms back to the ears."""
    def ring(c, r, t, n=16): a = np.arange(n) / n * 2 * np.pi; b = np.arange(4) / 4 * 2 * np.pi; A, Q = np.meshgrid(a, b, indexing='ij'); v = np.stack([c[0] + (r + t * np.cos(Q)) * np.cos(A), c[1] + (r + t * np.cos(Q)) * np.sin(A) * .92, c[2] + t * np.sin(Q)], -1).reshape(-1, 3); f = []; [f.extend([[i * 4 + j, (i + 1) % n * 4 + j, i * 4 + (j + 1) % 4], [i * 4 + (j + 1) % 4, (i + 1) % n * 4 + j, (i + 1) % n * 4 + (j + 1) % 4]]) for i in range(n) for j in range(4)]; return v, np.array(f)
    def bar(a, b, t): a, b = np.array(a, float), np.array(b, float); d = unit(b - a); x = unit(np.cross(d, [0, 1, .3])); y = np.cross(d, x); v = np.array([q + t * (i * x + j * y) for q in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); return v, np.array([t for i in range(4) for t in ([i, (i + 1) % 4, i + 4], [(i + 1) % 4, (i + 1) % 4 + 4, i + 4])])
    P = [ring((s * .0355, .000, .104), .0205, .0015) for s in (-1, 1)] + [bar((-.015, .003, .105), (.015, .003, .105), .0015)] + [bar((s * .056, .003, .102), (s * .094, .004, -.004), .0015) for s in (-1, 1)]; o, at = [[], []], 0
    for v, f in P: f = f if ((v[f].mean(1) - v.mean(0)) * np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])).sum() > 0 else f[:, ::-1]; o[0].append(v); o[1].append(f + at); at += len(v)
    return np.concatenate(o[0]), np.concatenate(o[1])

def slim(v, arm):
    """Sleeves kept near the arm: a wide cuff or a flap does not stand off it when he lifts it."""
    s = np.where(v[:, 0] < 0, -1, 1); q = np.stack([v[:, 0] - s * AXM, v[:, 2]], 1); r = np.linalg.norm(q, axis=1); m = np.interp(v[:, 1], [.80, .88, 1.0, 1.10, 1.20, 1.30, 1.36], [.05, .044, .052, .058, .064, .074, .2]); k = np.where(arm & (r > m * .85), (m * .85 + .15 * m * np.tanh((r - m * .85) / (.15 * m + 1e-9))) / np.maximum(r, 1e-6), 1); o = v.copy(); o[:, 0] = s * AXM + q[:, 0] * k; o[:, 2] = q[:, 1] * k; return o

NEAR, MID, FAR = dict(skin=620, hair=460, beard=130, specs=150, body=1500), dict(skin=170, hair=120, beard=34, specs=0, body=360), dict(skin=26, hair=20, beard=6, specs=0, body=64)
def build(rb, npz):
    import copy, folk_head as FH, gear as Q, helmet as HM
    rows = -(-len(FOLK) // COLS); sheet = np.full((rows * CELL, COLS * CELL), 128, np.uint8); H = {}; A = {k: [] for k in ('pos', 'nrm', 'uv', 'kind')}; I = []; nv = ni = 0; views = []; C = FH.O
    hh = dict(half=.1005, top=.139, front=.100, back=.122, eye=np.array([0, .002, .096]), temple=.086, nose=.113)
    def put(pos, nrm, uv, r, q, along, shade, f, a0):
        nonlocal nv, ni
        k = len(pos); g = lambda x: np.full(k, x) if np.isscalar(x) else x; A['pos'].append(np.round(pos * 8000).astype(np.int16)); A['nrm'].append(np.concatenate([np.round(nrm * 127), np.zeros((k, 1))], 1).astype(np.int8)); A['uv'].append(np.full((k, 2), 65535, np.uint16) if uv is None else np.round(uv * 65535).astype(np.uint16)); A['kind'].append(np.stack([g(r), g(q) + 8, np.round(g(along) * 255), np.round(g(shade) * 255)], 1).astype(np.uint8)); I.append((f + nv - a0).astype(np.uint16)); nv += k; ni += f.size; return len(f)
    def sunhat(n1=(28, 7), n2=(28, 2)):
        rx, tp, zf, zb = hh['half'] + .006, hh['top'] + .012, hh['front'] + .008, hh['back'] + .006
        def f1(a, t): al = a * 2 * np.pi; cc, ss = np.cos(al), np.sin(al); ph = t * np.pi / 2; sn, cs = np.sin(ph) ** .7, np.cos(ph) ** .9; zz = np.where(cc > 0, zf, zb); return np.stack([rx * ss * sn, .042 + (tp - .042) * cs, zz * cc * sn], 1)
        def f2(a, t): al = a * 2 * np.pi; cc, ss = np.cos(al), np.sin(al); zz = np.where(cc > 0, zf, zb); r = t * .066; return np.stack([(rx + r) * ss, .044 - .020 * t ** 1.5 + .010 * ss ** 2 * t, (zz + r) * cc], 1)
        va, fa, _ = HM.grid(f1, *n1); vb, fb, _ = HM.grid(f2, *n2); fb = fb if normals(vb, fb)[:, 1].mean() > 0 else fb[:, ::-1]; vb, fb = Q.both(vb, fb, .004); return [dict(v=va, f=Q.outward(va, fa)), dict(v=vb, f=fb)]
    def wool(sg, rn):
        rx, tp, zf, zb = hh['half'] + .007, hh['top'] + .020, hh['front'] + .008, hh['back'] + .005; pr = [(.86, .036), (1.05, .030), (1.08, .046), (1.02, .060)] + [(np.cos(t) ** .62, .060 + (tp - .060) * np.sin(t)) for t in np.linspace(.12, 1.5, rn)] + [(.20, tp + .001), (.29, tp + .010), (.29, tp + .026), (.16, tp + .038), (.01, tp + .041)]
        if rn < 3: pr = [(1.04, .032), (1.02, .060), (.72, .110), (.01, tp + .01)]
        def f(a, t): al = a * 2 * np.pi; cc, ss = np.cos(al), np.sin(al); i = np.round(t * (len(pr) - 1)).astype(int); k, y = np.array(pr)[i].T; low = -.030 * S(.3, -1, cc) * (i < 4); return np.stack([rx * ss * k, y + low, np.where(cc > 0, zf, zb) * cc * k], 1)
        va, fa, _ = HM.grid(f, sg, len(pr) - 1); return dict(v=va, f=Q.outward(va, fa))
    for i, (key, name, o) in enumerate(FOLK):
        kid = 'Child' in name; woman = 'Female' in name; b = one(Body(f'{npz}/{name}_0.npz')); keep = (b.mat == 0) | ((b.mat == 1) & (b.v[b.f][:, :, 1].mean(1) < 1.0 * b.j[B + 'Neck'][1] - .005)); b.f, b.uv, b.mat = b.f[keep], b.uv[keep], b.mat[keep]
        raw = copy.deepcopy(b); hand = b.weight('Hand', 'Finger'); raw.v = smooth(raw.v, raw.f, .7 * (1 - np.clip(hand * 2, 0, 1)), 2); b = copy.deepcopy(raw); b = stand(b, woman, kid); W = b.w; idx = {k: n for n, k in enumerate(b.names)}; g = lambda *q: sum(W[:, n] for k, n in idx.items() if any(x in k for x in q)); v = b.v
        x0, y0 = i % COLS * CELL, i // COLS * CELL; sheet[y0:y0 + CELL, x0:x0 + CELL] = folds(rb, name); uv = F.sheetUV(b)
        five = np.stack([g('L UpperArm', 'L Forearm', 'L Hand', 'L Finger'), g('R UpperArm', 'R Forearm', 'R Hand', 'R Finger'), g('L Thigh', 'L Calf', 'L Foot', 'L Toe'), g('R Thigh', 'R Calf', 'R Foot', 'R Toe')], 1)
        def joint(v, w):
            J = np.zeros(len(v)); y = v[:, 1]
            for s, sg in ((0, 1), (1, -1)): J = np.where(w[:, s] > .5, sg * np.where(y > WRY + .004, 1, np.where(y > .775, 2, 7)), J); J = np.where((w[:, 2 + s] > .45) & (y < .9051), sg * 4, J)
            return J.astype(int)
        # ---- his head, its hair and what may stand on it
        P = {k: tidy(dict(v=x[0], f=x[1], c_uv=np.zeros((len(x[1]), 3, 2)))) for k, x in FH.head(HEADS[key]).items()}
        if o.get('specs'): q = specs(); P['specs'] = dict(v=q[0], f=q[1], c_uv=np.zeros((len(q[1]), 3, 2)))
        extra = []
        if key == 'cap': G = Q.cap(hh)['cap']; far1 = sunhat((9, 3), (9, 1))[0]; extra = [(11, G[0], (260, 54, 0)), (11, [None, None, far1], (0, 0, 9999)), (11, G[2], (60, 16, 0)), (11, G[1], (60, 10, 0))] + [(12, p, (90, 20, 0) if n == 0 else (60, 0, 0)) for n, p in enumerate(Q.glasses(hh)['glasses-shield'][:2])]
        if key == 'hat': extra = [(11, [a, a, b], (q[0], q[1], 9999)) for a, b, q in zip(sunhat(), sunhat((9, 3), (9, 1)), ((230, 80), (200, 70)))]
        extra += [(13, [wool(20, 5), wool(11, 3), wool(6, 2)], (9999,) * 3)]
        slv, hem = 1.215, .50; tot = []; M0 = dict(v=raw.v, f=raw.f, c_uv=uv + np.stack([2. * b.mat, 0 * b.mat], 1)[:, None], a_s=v, a_W=raw.w, a_w=five, a_o=occlusion(v, b.normals(v), raw.f, 24, .35)[:, None])
        for Lv, num in enumerate((NEAR, MID, FAR)):
            D = decimate(M0, num['body']); bb = copy.deepcopy(raw); bb.v, bb.f, bb.w = D['v'], D['f'], D['a_W'] / D['a_W'].sum(1, keepdims=True); bb = stand(bb, woman, kid); bv = slim(bb.v, D['a_w'][:, :2].max(1) > .5); M = dict(v=bv, f=D['f'], c_uv=D['c_uv'], a_n=normals(bv, D['f']), a_o=D['a_o'], a_w=D['a_w']); M['t_m'] = np.floor(M['c_uv'][:, :, 0].mean(1) / 2 + 1e-6).astype(int); M['c_uv'] = np.clip(M['c_uv'] - np.stack([2. * M['t_m'], 0 * M['t_m']], 1)[:, None], 0, 1)
            for field in (lambda q: q[:, 1] - slv, lambda q: q[:, 1] - .862, lambda q: q[:, 1] - .905, lambda q: q[:, 1] - hem, lambda q: q[:, 1] - .088, *([lambda q: q[:, 1] - .60] if o.get('skirt') else []))[2 if Lv == 2 else 0:]:      # (cut where a colour may end: sleeve, cuff, shorts, shoe)
                M = join([cut(M, field(M['v'])), cut(M, field(M['v']), -1)])
            v, f, uv2 = M['v'], M['f'], M['c_uv']; c = v[f].mean(1); jt = np.sort(joint(M['v'], M['a_w'])[f], 1); jt = np.where(jt[:, 0] * jt[:, 2] < 0, jt[:, np.arange(3)][np.arange(len(jt)), np.abs(jt).argmax(1)], jt[:, 1]); ju = np.abs(jt); mat = M['t_m']
            reg = np.zeros(len(f), int); reg[(ju == 1) & (c[:, 1] > slv)] = 1; reg[(ju == 1) & (c[:, 1] <= slv)] = 2; reg[(ju == 2) | (ju == 7)] = 3; reg[(ju == 1) & (c[:, 1] < .862)] = 3; low = (c[:, 1] < .905) & (ju != 1) & (ju != 2) & (ju != 7); reg[low] = 4; reg[low & (c[:, 1] < hem)] = 5; reg[c[:, 1] < .088] = 6
            if o.get('skirt'): sk = low & (c[:, 1] > .60); reg[sk] = 10; reg[low & ~sk & (c[:, 1] > hem)] = 5
            reg[(mat >= 1) & (c[:, 1] > 1.30) & (ju == 0)] = 7; U = (uv2 * (CELL - 8) + 4 + [x0, y0]) / [COLS * CELL, rows * CELL]; ix, a0 = ni, nv; n = 0
            for r in range(11):
                sel = reg == r
                if not sel.any(): continue
                m = tidy(dict(v=v, f=f[sel], c_uv=U[sel], a_n=M['a_n'], a_o=M['a_o'], a_w=M['a_w'])); vi, tu, t = weld(m, None); w = m['v'][vi]; nn = unit(m['a_n'][vi]); q = np.zeros(len(vi)) if r == 10 else joint(w, m['a_w'][vi]); along = np.where(np.abs(q) == 1, np.clip((SHY - w[:, 1]) / (SHY - WRY), 0, 1), .5)
                n += put(w, nn, None if r == 7 else tu, r, q, along, .42 + .58 * m['a_o'][vi, 0], t, a0)
            # the head: about one number for all of it (who he is: fans.js FACE)
            who = (.9 if kid else .6 if key == 'old' else .8 if key == 'gran' else .3 if woman else .0) + .02; hp = {k: decimate(x, num[k]) for k, x in P.items() if num[k]}; hp = {k: dict(x, n=normals(x['v'], x['f'])) for k, x in hp.items()}; allv = np.concatenate([x['v'] for x in hp.values()]); off = np.cumsum([0] + [len(x['v']) for x in hp.values()]); allf = np.concatenate([x['f'] + off[j] for j, x in enumerate(hp.values())]); ao = occlusion(allv, np.concatenate([x['n'] for x in hp.values()]), allf, 28, .10)
            for j, (k, x) in enumerate(hp.items()):
                sh = .50 + .50 * ao[off[j]:off[j + 1]]; w = x['v'] + C; q = np.where(w[:, 1] < 1.512, 0, 3) if k == 'skin' else 3; cy = x['v'][x['f']].mean(1)[:, 1]; up = cy > .040 if k == 'hair' else np.zeros(len(cy), bool)
                for part, z in (({'skin': 7, 'hair': 8, 'beard': 8, 'specs': 9}[k], ~up), (14, up)):
                    if not z.any(): continue
                    t = x['f'][z]; u, inv = np.unique(t, return_inverse=True); n += put(w[u], x['n'][u], None, part, q if np.isscalar(q) else q[u], who, sh[u], inv.reshape(-1, 3), a0)
            for r, p, q in extra:
                if not q[Lv]: continue
                p = p[Lv] if isinstance(p, list) else p; m = decimate(dict(v=p['v'] + C, f=p['f'], c_uv=np.zeros((len(p['f']), 3, 2))), q[Lv]); t = put(m['v'], normals(m['v'], m['f']), None, r, 3, .5, .96, m['f'], a0); n += t if r != 13 else 0
            H[f'{key}{Lv}'] = [a0, nv - a0, ix, ni - ix]; tot.append(n)
        print(key, name, tot, flush=True)
    d = f'{ROOT}/models/look'; Image.fromarray(sheet).convert('RGB').save(f'{d}/folk.webp', quality=86, method=6); pack(f'{d}/folk.bin', dict(kind='folk', people=[k for k, _, _ in FOLK], at=H), dict(pos=np.concatenate(A['pos']), nrm=np.concatenate(A['nrm']), uv=np.concatenate(A['uv']), part=np.concatenate(A['kind']), idx=np.concatenate([q.ravel() for q in I])))

if __name__ == '__main__': build(*sys.argv[1:3])
