"""The spectators: clothed Rocketbox people brought to the rest of js/engine/fans.js's own figure (standing, arms straight down; the shader poses them: fans.js POSE), three levels each, and one sheet of their faces and folds.
  python3 folk_build.py <rocketbox folder> <npz folder>   → models/look/folk.bin, folk.webp
Each corner: its joint (0 body, ±1 arm, ±2 hand, ±7 fingers, 3 head, ±4 leg), its region (what wears what: fans.js folk()), how far along its part. The sheet: what the paint does to a plain tone (128 = nothing)."""
import sys, os, numpy as np, cv2
from PIL import Image
from lib import *
import faces as F, quick
from rider_pose import proportion, root_is, ROOT
from scipy.ndimage import gaussian_filter as gf
B = 'Bip01 '
# region: 0 shirt body, 1 sleeve (upper arm), 2 forearm, 3 hand, 4 trousers (thigh), 5 shin, 6 shoe, 7 skin of neck and face, 8 hair, 9 eyes and mouth, 10 skirt
FOLK = [('cap', 'Male_Adult_16', {}), ('skirt', 'Female_Party_02', dict(skirt=1)), ('hat', 'Male_Adult_01', dict(shorts=1)), ('man', 'Male_Adult_11', {}), ('woman', 'Female_Adult_01', {}), ('stout', 'Male_Adult_05', dict(belly=.050)), ('hood', 'Female_Adult_12', dict(shorts=1)), ('old', 'Male_Adult_03', {}), ('boy', 'Male_Child_01', {}), ('girl', 'Female_Child_01', {})]
AXM, SHY, ELY, WRY, HIPY, HX, KNY, ANY = .205, 1.405, 1.105, .843, .90, .098, .485, .075
CELL = (1024, 512)

def one(b):
    """A child's bones are numbered otherwise."""
    import re; fix = lambda k: re.sub(r'^Bip\d+', 'Bip01', str(k)) if k else k; b.names = [fix(k) for k in b.names]; b.j = {fix(k): p for k, p in b.j.items()}; b.par = {fix(k): fix(p) for k, p in b.par.items()}; b.par['Bip01 L Clavicle'] = b.par['Bip01 R Clavicle'] = 'Bip01 Spine2'; b.par['Bip01 L Thigh'] = b.par['Bip01 R Thigh'] = 'Bip01 Pelvis'; return b

def stand(b, woman, kid):
    bare = b.w.sum(1) < .5; b.w[bare, b.names.index(B + 'Head')] = 1      # (an earring has no bone of its own)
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

def sheets(rb, name, kid):
    """→ (512 × 512 body, 512 × 512 head): the folds under a light from above; the face's own paint, brows and lips and all."""
    p = F.prefix(rb, name); g = lambda q: np.asarray(Image.open(f'{p}_{q}.tga').convert('RGB').resize((1024, 1024), Image.LANCZOS), np.float32) / 255; n = g('body_normal') * 2 - 1; n = np.stack([gf(n[..., i], 2.2) for i in range(3)], -1); fold = 1 + 1.15 * n[..., 1] * .6 + .25 * (n[..., 2] - gf(n[..., 2], 24)); body = np.repeat(np.clip(fold, .45, 1.6)[..., None], 3, -1)
    c, nn, m = F.paint(rb, name, name, 1024); L = F.toLin(c); head = L / F.REF; hair = m[..., :1]; lum = (L @ [.2126, .7152, .0722])[..., None] / .33; head = np.where(m[..., 2:] > .5, L * 2 * .55, head * (1 - hair) + lum * hair); return body, head, hair[..., 0], m[..., 2]

def build(rb, npz):
    sheet = np.full((5 * CELL[1], 2 * CELL[0], 3), 128, np.uint8); out, H = {}, {}; at = [0, 0]; A = {k: [] for k in ('pos', 'nrm', 'uv', 'kind', 'shade')}; I = []; nv = ni = 0; views = []
    for i, (key, name, o) in enumerate(FOLK):
        kid = 'Child' in name; woman = 'Female' in name; b = Body(f'{npz}/{name}_0.npz'); b = one(b); import copy; raw = copy.deepcopy(b); b = stand(b, woman, kid); W = b.w; idx = {k: n for n, k in enumerate(b.names)}; g = lambda *q: sum(W[:, n] for k, n in idx.items() if any(x in k for x in q)); v = b.v; y = v[:, 1]
        def belly(v, tr): bb = np.exp(-((v[:, 1] - 1.05) / .15) ** 2); return v + (np.stack([v[:, 0] * .10, 0 * v[:, 1], o['belly'] * S(-.02, .09, v[:, 2]) + v[:, 2] * .15], 1) * bb[:, None]) * tr[:, None]
        if o.get('belly'): v = belly(v, g('Spine', 'Pelvis') > .4); b.v = v
        body, head, hairM, inner = sheets(rb, name, kid); uv = F.sheetUV(b); x0, y0 = (i % 2) * CELL[0], (i // 2) * CELL[1]; S8 = lambda im: np.asarray(Image.fromarray((np.clip(im * .5, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)); sheet[y0:y0 + 512, x0:x0 + 512] = S8(body); sheet[y0:y0 + 512, x0 + 512:x0 + 1024] = S8(head)
        M = dict(v=v, f=b.f, c_uv=uv, t_m=b.mat, a_n=b.normals(v))
        hw = sum(W[:, n] for k, n in idx.items() if root_is(b, k, B + 'Head')); M['a_w'] = np.stack([g('L UpperArm', 'L Forearm', 'L Hand', 'L Finger'), g('R UpperArm', 'R Forearm', 'R Hand', 'R Finger'), g('L Thigh', 'L Calf', 'L Foot', 'L Toe'), g('R Thigh', 'R Calf', 'R Foot', 'R Toe'), hw], 1)
        def joint(v, w):
            J = np.zeros(len(v)); y = v[:, 1]
            for s, sg in ((0, 1), (1, -1)): J = np.where(w[:, s] > .5, sg * np.where(y > WRY + .004, 1, np.where(y > .775, 2, 7)), J); J = np.where((w[:, 2 + s] > .45) & (y < .9051), sg * 4, J)
            return np.where(w[:, 4] > .5, 3, J).astype(int)
        import gear as Q, helmet as HM; hp = b.v[hw > .95]; e = (b.j[B + 'LEye'] + b.j[B + 'REye']) / 2; C = np.array([0, e[1] + .012, (hp[:, 2].max() + hp[:, 2].min()) / 2 - .006]); hh = Q.headOf(hp[hp[:, 1] > e[1] - .12] - C, e - C); extra = []
        def sunhat():
            rx, tp, zf, zb = hh['half'] + .006, hh['top'] + .012, hh['front'] + .008, hh['back'] + .008
            def f1(a, t): al = a * 2 * np.pi; cc, ss = np.cos(al), np.sin(al); ph = t * np.pi / 2; sn, cs = np.sin(ph) ** .7, np.cos(ph) ** .9; zz = np.where(cc > 0, zf, zb); return np.stack([rx * ss * sn, .030 + (tp - .030) * cs, zz * cc * sn], 1)
            def f2(a, t): al = a * 2 * np.pi; cc, ss = np.cos(al), np.sin(al); zz = np.where(cc > 0, zf, zb); r = t * .070; return np.stack([(rx + r) * ss, .032 - .016 * t ** 1.5, (zz + r) * cc], 1)
            va, fa, _ = HM.grid(f1, 28, 7); vb, fb, _ = HM.grid(f2, 28, 2); fb = fb if normals(vb, fb)[:, 1].mean() > 0 else fb[:, ::-1]; vb, fb = Q.both(vb, fb, .004); return [dict(v=va, f=Q.outward(va, fa)), dict(v=vb, f=fb)]
        if key == 'cap': extra += [(11, p, (260, 90, 22)) for p in Q.cap(hh)['cap'][:1]] + [(11, Q.cap(hh)['cap'][2], (60, 24, 8)), (11, Q.cap(hh)['cap'][1], (60, 16, 4))] + [(12, p, (90, 30, 8) if n == 0 else (60, 14, 0)) for n, p in enumerate(Q.glasses(hh)['glasses-shield'][:2])]
        if key == 'hat': extra += [(11, p, q) for p, q in zip(sunhat(), ((230, 80, 20), (200, 70, 22)))]
        def wool(sg, rn):
            rx, tp, zf, zb = hh['half'] + .009, hh['top'] + .022, hh['front'] + .010, hh['back'] + .009; pr = [(.86, .030), (1.06, .022), (1.09, .040), (1.03, .054)] + [(np.cos(t) ** .62, .054 + (tp - .054) * np.sin(t)) for t in np.linspace(.12, 1.5, rn)] + [(.24, tp + .004), (.30, tp + .024), (.05, tp + .044)]
            def f(a, t): al = a * 2 * np.pi; cc, ss = np.cos(al), np.sin(al); i = np.round(t * (len(pr) - 1)).astype(int); k, y = np.array(pr)[i].T; low = -.026 * S(.3, -1, cc) * (i < 4); return np.stack([rx * ss * k, y + low, np.where(cc > 0, zf, zb) * cc * k], 1)
            va, fa, _ = HM.grid(f, sg, len(pr) - 1); return dict(v=va, f=Q.outward(va, fa))
        extra += [(13, [wool(20, 5), wool(11, 3), wool(6, 2)], (9999,) * 3)]
        lp = g('MouthCorner'); my = float((v[:, 1] * lp).sum() / lp.sum())
        slv, hem = 1.215, .50; tot = []; five = M['a_w']; M0 = dict(v=raw.v, f=raw.f, c_uv=uv + np.stack([2. * b.mat, 0 * b.mat], 1)[:, None], a_s=v, a_W=raw.w, a_w=five, a_o=occlusion(v, M['a_n'], raw.f, 24, .35)[:, None])      # (made simpler as the avatar stands, arms clear of the body, then stood up like the whole)
        nape = lambda q: np.minimum(q['a_s'][:, 1] - 1.49, .09 - np.abs(q['a_s'][:, 0])); top, low_ = cut(M0, nape(M0) + .010), cut(M0, nape(M0) - .010, -1)      # (head and body each by itself, a little over each other in the neck)
        for Lv, (nh, nb) in enumerate(((1200, 1500), (230, 340), (46, 72))):
            D = join([decimate(top, nh), decimate(low_, nb)]); bb = copy.deepcopy(raw); bb.v, bb.f, bb.w = D['v'], D['f'], D['a_W'] / D['a_W'].sum(1, keepdims=True); bb = stand(bb, woman, kid); bv = belly(bb.v, D['a_w'].sum(1) < .6) if o.get('belly') else bb.v; M = dict(v=bv, f=D['f'], c_uv=D['c_uv'], a_n=bb.normals(bv), a_o=D['a_o'], a_w=D['a_w']); M['t_m'] = np.floor(M['c_uv'][:, :, 0].mean(1) / 2 + 1e-6).astype(int); M['c_uv'] = M['c_uv'] - np.stack([2. * M['t_m'], 0 * M['t_m']], 1)[:, None]; M['c_uv'] = np.clip(M['c_uv'], 0, 1)
            for field in (lambda q: q[:, 1] - slv, lambda q: q[:, 1] - .862, lambda q: q[:, 1] - .905, lambda q: q[:, 1] - hem, lambda q: q[:, 1] - .088, *([lambda q: q[:, 1] - .60] if o.get('skirt') else []))[2 if Lv == 2 else 0:]:      # (cut where a colour may end: sleeve, cuff, shorts, shoe)
                m1, m2 = cut(M, field(M['v'])), cut(M, field(M['v']), -1); M = join([m1, m2]); 
            # triangles by region
            v, f, uv = M['v'], M['f'], M['c_uv']; c = v[f].mean(1); jt = np.sort(joint(M['v'], M['a_w'])[f], 1); jt = np.where(jt[:, 0] * jt[:, 2] < 0, jt[:, np.arange(3)][np.arange(len(jt)), np.abs(jt).argmax(1)], jt[:, 1]); ju = np.abs(jt); mat = M['t_m']; cu = uv.mean(1); px = lambda im: im[np.clip((cu[:, 1] * 1023).astype(int), 0, 1023), np.clip((cu[:, 0] * 1023).astype(int), 0, 1023)]
            reg = np.zeros(len(f), int); reg[(ju == 1) & (c[:, 1] > slv)] = 1; reg[(ju == 1) & (c[:, 1] <= slv)] = 2; reg[(ju == 2) | (ju == 7)] = 3; reg[(ju == 1) & (c[:, 1] < .862)] = 3; low = (c[:, 1] < .905) & (ju != 1) & (ju != 2) & (ju != 7); reg[low] = 4; reg[low & (c[:, 1] < hem)] = 5; reg[c[:, 1] < .088] = 6
            if o.get('skirt'): sk = low & (c[:, 1] > .60); reg[sk] = 10; reg[low & ~sk & (c[:, 1] > hem)] = 5
            hd = mat >= 1; nk = hd & (c[:, 1] > 1.40); reg[nk] = 7; reg[nk & (px(hairM) > .5) & (mat == 1)] = 8; reg[(mat == 1) & (cu[:, 1] > .64) & (cu[:, 0] > .42) & (c[:, 1] > 1.42) & (c[:, 2] < -.03)] = 8; reg[(mat == 1) & (px(inner) > .5) & (c[:, 1] > 1.5)] = 9; reg[(mat == 2)] = 8; reg[hd & (c[:, 1] <= 1.40) & (ju != 1)] = 0
            jj = np.where(reg == 10, 0, jt); jj = np.where(np.isin(reg, (8, 9)), 3, jj); U = uv.copy(); U[..., 0] = (x0 + 4 + U[..., 0] * 504 + 512 * (mat[:, None] >= 1)) / (2 * CELL[0]); U[..., 1] = (y0 + 4 + U[..., 1] * 504) / (5 * CELL[1]); U[mat == 2] = [(x0 + 512 + 40) / (2 * CELL[0]), (y0 + 60) / (5 * CELL[1])]
            ix, a0 = ni, nv; n = 0
            for r in range(11):
                for q in (0,):
                    sel = reg == r
                    if not sel.any(): continue
                    m = tidy(dict(v=v, f=f[sel], c_uv=U[sel], a_n=M['a_n'], a_o=M['a_o'], a_w=M['a_w'])); vi, tu, t = weld(m, None); w = m['v'][vi]; nn = unit(m['a_n'][vi]); k = len(vi)
                    q = np.zeros(k) if r == 10 else np.where(np.isin(r, (8, 9)), 3, joint(w, m['a_w'][vi])); along = np.where(np.abs(q) == 1, np.clip((SHY - w[:, 1]) / (SHY - WRY), 0, 1), np.where(q == 3, (my - 1.5) / .2, .5))      # (on the head: how high the mouth is)
                    A['pos'].append(np.round(w * 8000).astype(np.int16)); A['nrm'].append(np.concatenate([np.round(nn * 127), np.zeros((k, 1))], 1).astype(np.int8)); A['uv'].append(np.round(tu * 65535).astype(np.uint16)); A['kind'].append(np.stack([np.full(k, r), q + 8, np.round(along * 255), np.round((.42 + .58 * m['a_o'][vi, 0]) * 255)], 1).astype(np.uint8)); I.append((t + nv - a0).astype(np.uint16)); nv += k; ni += t.size; n += len(t)
            for r, p, q in extra:
                if not q[Lv]: continue
                p = p[Lv] if isinstance(p, list) else p; m = decimate(dict(v=p['v'] + C, f=p['f'], c_uv=np.zeros((len(p['f']), 3, 2))), q[Lv]); nn = normals(m['v'], m['f']); k = len(m['v']); A['pos'].append(np.round(m['v'] * 8000).astype(np.int16)); A['nrm'].append(np.concatenate([np.round(nn * 127), np.zeros((k, 1))], 1).astype(np.int8)); A['uv'].append(np.full((k, 2), 65535, np.uint16)); A['kind'].append(np.tile(np.array([r, 11, 128, 245], np.uint8), (k, 1))); I.append((m['f'] + nv - a0).astype(np.uint16)); nv += k; ni += m['f'].size; n += len(m['f']) if r != 13 else 0
            H[f'{key}{Lv}'] = [a0, nv - a0, ix, ni - ix]; tot.append(n)
        H[f'{key}m'] = dict(eye=[round(float(q), 4) for q in (b.j[B + 'LEye'] + b.j[B + 'REye']) / 2], top=round(float(v[np.isin(np.arange(len(v)), f[reg == 7])][:, 1].max()), 4)); print(key, name, tot, 'eye', H[f'{key}m'])
        col = {0: (.85, .3, .25), 1: (.85, .3, .25), 2: (.8, .6, .5), 3: (.8, .6, .5), 4: (.25, .35, .55), 5: (.3, .4, .6), 6: (.2, .2, .2), 7: (.8, .6, .5), 8: (.25, .15, .1), 9: (.9, .9, .9), 10: (.2, .2, .5)}; vc = np.array([col[r] for r in reg]).repeat(3, 0); vv = v[f].reshape(-1, 3); views += [quick.view(vv, M['a_n'][f].reshape(-1, 3), np.arange(len(vv)).reshape(-1, 3), az, 4, (0, .92, 0), 1.95, 200, 380, c=vc) for az in (20, 200)]
    quick.sheet(views, 10, '/tmp/look/folk.png'); d = f'{ROOT}/models/look'; Image.fromarray(sheet).save(f'{d}/folk.webp', quality=86, method=6); pack(f'{d}/folk.bin', dict(kind='folk', people=[k for k, _, _ in FOLK], at=H), dict(pos=np.concatenate(A['pos']), nrm=np.concatenate(A['nrm']), uv=np.concatenate(A['uv']), part=np.concatenate(A['kind']), idx=np.concatenate([q.ravel() for q in I])))

if __name__ == '__main__': build(*sys.argv[1:3])
