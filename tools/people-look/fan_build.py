"""Look test: a fan for the game: three levels of one body, a cap and sunglasses he may wear, his poses as loops, one sheet and its dye areas.
  python3 fan_build.py a <body.npz> <textures prefix> <out>      → models/look/<out>.bin, -color, -normal, -mask.webp"""
import sys, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
from lib import *
from fan_pose import *
import helmet as H, quick
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SW = {'cap': (.44, .955), 'brim': (.47, .955), 'lens': (.50, .955), 'frame': (.53, .955)}

SWB = {k: (1.95, .05 + .06 * i) for i, k in enumerate(SW)}

def cap(hp, C, room=0.):
    """A cotton cycling-style cap on his own skull."""
    q = hp - C; up = q[q[:, 1] > .035]; rx, top = np.abs(up[:, 0]).max() + .010 + room, q[:, 1].max() + .013 + room; zf, zb = up[:, 2].max() + .010 + room, -up[:, 2].min() + .010 + room
    def crown(a, t):
        al = a * 2 * np.pi; c, s = np.cos(al), np.sin(al); low = .040 - .030 * S(.3, -1, c); ph = t * np.pi / 2; sn, cs = np.sin(ph) ** .82, np.cos(ph) ** .95; return np.stack([rx * s * sn, low + (top - low) * cs, np.where(c > 0, zf, zb) * c * sn], 1)
    v, f, _ = H.grid(crown, 22, 8); f = f if (normals(v, f) * v).sum() > 0 else f[:, ::-1]; parts = [('cap', dict(v=v, f=f))]
    def brim(u, t): a = (u - .5) * 2.05; r = t * .062 * np.cos(a * .78) ** .6; x = rx * np.sin(a) * (1 + .02 * t); z = zf * np.cos(a); return np.stack([x, .043 - .012 * t - .020 * np.abs(x / rx) ** 2 * (.4 + t), z + r], 1)
    v, f, _ = H.grid(brim, 12, 3, False); f = f if normals(v, f)[:, 1].mean() > 0 else f[:, ::-1]; v2 = v - [0, .003, 0]; parts.append(('brim', dict(v=np.concatenate([v, v2]), f=np.concatenate([f, f[:, ::-1] + len(v)])))); return parts

def smile(b):
    """A friendlier rest face: the mouth's corners up and out, the cheeks with them."""
    for k, d in ((('LMouthCorner',), (.004, .0055, -.002)), (('RMouthCorner',), (-.004, .0055, -.002)), (('LCheek', 'LMasseter'), (.001, .0028, .001)), (('RCheek', 'RMasseter'), (-.001, .0028, .001))): b.v += b.weight(*k)[:, None] * np.array(d)

def build(kind, src, tex, out, W=2048, levels=(None, 1700, 620)):
    global SW
    if kind == 'b': SW = SWB
    Hh = W // 2; b = Body(src)
    if kind == 'a': smile(b)
    ps = Poser(b); WT = ps.weights(); uv = b.uv.copy(); uv[..., 1] = 1 - uv[..., 1]; uv = np.clip(uv, .0005, .9995); uv[..., 0] = uv[..., 0] * .5 + .5 * b.mat[:, None] if kind == 'a' else uv[..., 0]; b.uvA = uv
    M = dict(v=b.v.copy(), f=b.f, c_uv=uv, a_w=WT, a_acc=np.zeros((len(b.v), 1))); 
    if kind == 'b': import sculpt; from rider_build import Place; M = sculpt.dress(b, WT, Place(b)); M = decimate(M, 7200)
    hw = WT[:, ps.at[B + 'Head']] + WT[:, ps.at[B + 'MJaw']]; hp = b.v[hw > .9]; e = (b.j[B + 'LEye'] + b.j[B + 'REye']) / 2; C = np.array([0, e[1] + .012, (hp[:, 2].max() + hp[:, 2].min()) / 2 - .006]); acc = []
    def add(z, m, k, off): w = np.zeros((len(m['v']), WT.shape[1])); w[:, ps.at[B + 'Head']] = 1; acc.append(dict(v=m['v'] + off, f=m['f'], c_uv=np.tile(np.array(SW[z]) * [.5, 1], (len(m['f']), 3, 1)), a_w=w, a_acc=np.full((len(m['v']), 1), k)))
    for z, m in cap(hp, C, .008 if kind == 'b' else 0): add(z, m, 1., C)
    tm = np.abs(hp[(np.abs(hp[:, 1] - e[1]) < .015) & (hp[:, 2] > e[2] - .09) & (hp[:, 2] < e[2] - .045)][:, 0]).max(); nz = hp[(np.abs(hp[:, 1] - e[1]) < .02)][:, 2].max()
    for z, m in H.glasses(np.array([0, e[1] - .006, max(nz - .013, e[2] + .013)]), tm, .80): add(z, simplerG(m, .4), 2., 0)
    R0 = raster(uv, W, Hh); on = R0[0] >= 0; pos = texels(R0, b.v.astype(np.float32), b.f); col, nrm, k3 = tex(W, Hh, dict(pos=pos, on=on, body=b, raster=R0, mat=np.where(on, b.mat[np.maximum(R0[0], 0)], 0), w=lambda *n: texels(R0, b.weight(*n)[:, None].astype(np.float32), b.f)[..., 0])); col = bleed(col, on, 10); k3 = bleed(k3, on, 10); nrm = bleed(nrm, on, 10)
    for z, c3, mk in (('cap', (.80,) * 3, (0, 0, 1)), ('brim', (.72,) * 3, (0, 0, 1)), ('lens', (.04, .045, .06), (0, 0, 0)), ('frame', (.08, .08, .085), (0, 0, 0))): u, v = SW[z]; r = 9; y, x = int(v * Hh), int(u * W / 2); col[y - r:y + r, x - r:x + r] = c3; k3[y - r:y + r, x - r:x + r] = mk; nrm[y - r:y + r, x - r:x + r] = [0, 0, 1]
    d = os.path.join(ROOT, 'models', 'look'); im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im(col).save(f'{d}/{out}-color.webp', quality=84, method=6); im(nrm * .5 + .5).resize((W // 2, Hh // 2), Image.LANCZOS).save(f'{d}/{out}-normal.webp', quality=80, method=6); im(k3).resize((W // 2, Hh // 2), Image.BILINEAR).save(f'{d}/{out}-mask.webp', quality=90, method=6)
    names, mats = bake(ps); A = {}; tris = []; Hd = dict(kind='fan', tex=out, bones=len(ps.bones), frames=FR, clips=names, levels=[])
    for L, n in enumerate(levels):
        m = M if n is None else decimate({k: M[k] for k in ('v', 'f', 'c_uv', 'a_w', 'a_acc')}, n); a2 = acc if L < 2 else [a for a in acc if a['a_acc'][0, 0] == 1]; a2 = [a if L == 0 else decimate(a, max(24, int(len(a['f']) * (.45 if L == 1 else .2)))) for a in a2]; m = join([{k: m[k] for k in ('v', 'f', 'c_uv', 'a_w', 'a_acc')}] + a2); nn = normals(m['v'], m['f'])
        bare = m['f'][(np.round(m['a_acc'][m['f'], 0]) == 0).all(1)]; occ = occlusion(m['v'], nn, bare, 28, .4); vi, tu, f = weld(m, None); si, sw = top4(m['a_w'][vi]); tris.append(len(f)); Hd['levels'].append(len(f))
        A.update({f'pos{L}': np.round(m['v'][vi] * 8000).astype(np.int16), f'nrm{L}': np.concatenate([np.round(nn[vi] * 127).astype(np.int8), np.zeros((len(vi), 1), np.int8)], 1), f'uv{L}': np.round(tu * 65535).astype(np.uint16), f'si{L}': si, f'sw{L}': sw, f'misc{L}': np.stack([np.round((.4 + .6 * occ[vi]) * 255).astype(np.uint8), np.round(m['a_acc'][vi, 0]).astype(np.uint8)], 1), f'idx{L}': f.astype(np.uint16)})
    A['anim'] = np.concatenate([mats.reshape(len(mats), -1)]).astype(np.float32); pack(f'{d}/{out}.bin', Hd, A); print('fan levels', tris, 'bones', len(ps.bones)); return M, ps, mats

def simplerG(m, r): q = decimate(dict(v=m['v'], f=m['f'], c_uv=np.zeros((len(m['f']), 3, 2))), int(len(m['f']) * r)); return dict(v=q['v'], f=q['f'])

def photo(prefix, print_box=None):
    """The avatar's own sheets; its shirt and trousers turned to plain cloth (the folds kept) for the game to dye."""
    def tex(W, Hh, X):
        g = lambda q: np.asarray(Image.open(f'{prefix}_{q}.tga').convert('RGB').resize((W // 2, Hh), Image.LANCZOS), np.float32) / 255
        col = np.concatenate([g('body_color'), g('head_color')], 1); n = unit(np.concatenate([g('body_normal'), g('head_normal')], 1) * 2 - 1); p, on = X['pos'], X['on']; r, gg, bl = col[..., 0], col[..., 1], col[..., 2]; legw = X['w']('Thigh', 'Calf', 'Pelvis') ; arm = X['w']('UpperArm', 'Forearm', 'Hand', 'Finger'); u = np.arange(W)[None] / W * 2; torso = (u > .32) & (u < .68) & (X['mat'] == 0) & (np.arange(Hh)[:, None] / Hh < .86)
        blue = gf((bl > r * 1.08).astype(np.float32), 1.5) > .5; shirt = on & (X['mat'] == 0) & (torso | (blue & (arm > .2) & (p[..., 1] > 1.15))); jean = on & (X['mat'] == 0) & ~torso & (legw > .5) & (p[..., 1] > .09) & (p[..., 1] < 1.1); k = np.zeros((Hh, W, 3), np.float32); k[shirt, 0] = 1; k[jean, 1] = 1
        lum = col @ np.array([.3, .59, .11], np.float32)
        for m, to, keep in ((shirt, .74, 1.7), (jean, .74, 1.1)):
            if m.any():
                l = lum.copy()
                if print_box is not None and m is shirt: x0, y0, x1, y1 = [int(q * s) for q, s in zip(print_box, (W / 2, Hh, W / 2, Hh))]; B2 = np.zeros_like(on); B2[y0:y1, x0:x1] = True; B2 &= m; w = (m & ~B2).astype(np.float32); base = gf(l * w, W / 40) / np.maximum(gf(w, W / 40), 1e-4); s = gf(B2.astype(np.float32), 3); l = l * (1 - s) + base * s
                mean = l[m].mean(); q = np.clip(to * (l / mean) ** keep, .12, 1); col[m] = q[m][:, None]
        hair = on & (X['mat'] == 1) & (p[..., 1] > X['body'].j[B + 'LEye'][1] - .06) & (lum < 2); return col, n.astype(np.float32), k
    return tex

if __name__ == '__main__':
    k, src, t, out = sys.argv[1:5]
    if k == 'a': build(k, src, photo(t, (.42, .52, .58, .74)), out)
    else: import sculpt; build(k, src, sculpt.paintFan(t), out)
