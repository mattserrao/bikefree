"""Pictures of one building model, all three levels side by side, from a rider's eye (route QC, 20 Dec 2026).
    python3 tools/qc/view_model.py models/homes/homes-st.json st_larga out.jpg [bearing 30] [eye 1.5] [dist 14]"""
import json, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'polish'))
import roof_check as R
from PIL import Image, ImageDraw
def colours(d, n, l):
    import base64; A = d['assets']
    if 'lods' in A[n]: lod = A[n]['lods'][l]; c = np.frombuffer(base64.b64decode(lod['c']), np.uint8).reshape(-1, 4)[:, :3] / 255; i = np.frombuffer(base64.b64decode(lod['i']), np.uint16); return c[i]
    a = A[[n, n + '-lod1', n + '-lod2'][l]]; nv = len(base64.b64decode(a['position'])) // 6; c = np.frombuffer(base64.b64decode(a['color']), np.uint8); c = c.reshape(nv, -1)[:, :3] / 255
    if a.get('index'): raw = base64.b64decode(a['index']); c = c[np.frombuffer(raw, np.uint32 if len(raw) == a['triangles'] * 12 else np.uint16)]
    return c
def persp(T, C, N, eye, look, W=640, H=420, f=1.1):
    fw = look - eye; fw /= np.linalg.norm(fw); r = np.cross(fw, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, fw)
    P = T.reshape(-1, 3) - eye; x, y, z = P @ r, P @ u, P @ fw; z = np.maximum(z, .05); X = W / 2 + x / z * f * W / 2; Y = H / 2 - y / z * f * W / 2
    im = np.ones((H, W, 3)) * [.62, .74, .9]; zb = np.full((H, W), 1e9); L = np.array([.4, .8, .45]); L /= np.linalg.norm(L)
    for t in range(len(T)):
        i = slice(3 * t, 3 * t + 3); xx, yy, zz = X[i], Y[i], z[i]
        a0, b0, a1, b1 = int(max(0, xx.min())), int(max(0, yy.min())), int(min(W - 1, xx.max() + 1)), int(min(H - 1, yy.max() + 1))
        D = (yy[1] - yy[2]) * (xx[0] - xx[2]) + (xx[2] - xx[1]) * (yy[0] - yy[2])
        if a1 < a0 or b1 < b0 or abs(D) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(a0, a1 + 1), np.arange(b0, b1 + 1)); l0 = ((yy[1] - yy[2]) * (gx - xx[2]) + (xx[2] - xx[1]) * (gy - yy[2])) / D; l1 = ((yy[2] - yy[0]) * (gx - xx[2]) + (xx[0] - xx[2]) * (gy - yy[2])) / D; l2 = 1 - l0 - l1
        d = l0 * zz[0] + l1 * zz[1] + l2 * zz[2]; w = zb[b0:b1 + 1, a0:a1 + 1]; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0) & (d < w); w[m] = d[m]
        back = (N[t] @ (T[t].mean(0) - eye)) > 0
        im[b0:b1 + 1, a0:a1 + 1][m] = [1, 0, .6] if back else C[i].mean(0) * (.6 + .4 * max(0, N[t] @ L))
    return (np.clip(im, 0, 1) * 255).astype('uint8')
if __name__ == '__main__':
    f, n, out = sys.argv[1:4]; brg = float(sys.argv[4]) if len(sys.argv) > 4 else 30; eh = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5; dist = float(sys.argv[6]) if len(sys.argv) > 6 else 14
    d = json.load(open(f)); L = R.levels(d, n); sheet = Image.new('RGB', (640 * len(L), 420))
    for l, T, N in L:
        C = colours(d, n, l); c = T.reshape(-1, 3).mean(0); a = math.radians(brg)
        eye = np.array([c[0] + math.sin(a) * dist, T[:, :, 1].min() + eh, c[2] + math.cos(a) * dist]); im = Image.fromarray(persp(T, C, N, eye, c + [0, 1, 0])); ImageDraw.Draw(im).text((6, 5), f'{n} L{l}  (magenta = inside showing)', fill=(0, 0, 0)); sheet.paste(im, (640 * l, 0))
    sheet.save(out, quality=88)
