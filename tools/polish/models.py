"""Quick pictures of models, without Blender or a browser (a few seconds). [route polish, 18 Dec 2026]
   python3 tools/polish/models.py models/nippon/fuji.json out.jpg jp_osawa,40,15 jp_gate,-30,10 …     name, turn, height of the eye (degrees)
   python3 tools/polish/models.py models/nippon/fuji.json --list                                       every model: triangles per level, size in metres
Colours are the kit's own, before the game's light: a warm colour gets warmer in golden light."""
import base64, json, math, sys
import numpy as np

class Kit:
    def __init__(self, path):
        d = json.load(open(path)); self.S, self.A = d.get('positionScale', 1), d['assets']
    def load(self, n, glow=True):
        a = self.A[n]; p = np.frombuffer(base64.b64decode(a['position']), np.int16).reshape(-1, 3) / self.S; c = np.frombuffer(base64.b64decode(a['color']), np.uint8).reshape(len(p), -1)[:, :3] / 255
        if a.get('index'):
            raw = base64.b64decode(a['index']); i = np.frombuffer(raw, np.uint32 if len(raw) // 4 * 4 == len(raw) and len(raw) // 4 == a['triangles'] * 3 else np.uint16); p, c = p[i], c[i]
        if glow and n + '-glow' in self.A: q, e = self.load(n + '-glow', False); p, c = np.vstack([p, q]), np.vstack([c, e])
        return p, c
    def names(self): return [n for n in self.A if not n.endswith(('-glow', '-lod1', '-lod2', '-lod3'))]

def picture(p, c, az, el, W=600, H=400):
    a, e = math.radians(az), math.radians(el); f = np.array([-math.sin(a) * math.cos(e), -math.sin(e), -math.cos(a) * math.cos(e)]); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    x, y, z = p @ r, p @ u, p @ f; s = min(W / (np.ptp(x) + 1e-6), H / (np.ptp(y) + 1e-6)) * .9; X = (x - (x.max() + x.min()) / 2) * s + W / 2; Y = H / 2 - (y - (y.max() + y.min()) / 2) * s
    im = np.ones((H, W, 3)) * [.75, .8, .9]; zb = np.full((H, W), 1e9); P = p.reshape(-1, 3, 3); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9); L = np.array([.5, .6, .62])
    for t in np.nonzero((N @ f) < 0)[0]:
        i = slice(3 * t, 3 * t + 3); xx, yy, zz = X[i], Y[i], z[i]; a0, b0, a1, b1 = int(max(0, xx.min())), int(max(0, yy.min())), int(min(W - 1, xx.max() + 1)), int(min(H - 1, yy.max() + 1))
        D = (yy[1] - yy[2]) * (xx[0] - xx[2]) + (xx[2] - xx[1]) * (yy[0] - yy[2])
        if a1 < a0 or b1 < b0 or abs(D) < 1e-6: continue
        gx, gy = np.meshgrid(np.arange(a0, a1 + 1), np.arange(b0, b1 + 1)); l0 = ((yy[1] - yy[2]) * (gx - xx[2]) + (xx[2] - xx[1]) * (gy - yy[2])) / D; l1 = ((yy[2] - yy[0]) * (gx - xx[2]) + (xx[0] - xx[2]) * (gy - yy[2])) / D; l2 = 1 - l0 - l1
        d = l0 * zz[0] + l1 * zz[1] + l2 * zz[2]; w = zb[b0:b1 + 1, a0:a1 + 1]; m = (l0 >= -.01) & (l1 >= -.01) & (l2 >= -.01) & (d < w); w[m] = d[m]; im[b0:b1 + 1, a0:a1 + 1][m] = c[i].mean(0) * (.55 + .45 * max(0, N[t] @ L))
    return (np.clip(im, 0, 1) * 255).astype('uint8')

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    K = Kit(sys.argv[1])
    if sys.argv[2] == '--list':
        for n in K.names():
            p, _ = K.load(n); s = np.ptp(p, 0); print(f"{n:24} {'/'.join(str(K.A[n + k]['triangles']) for k in ('', '-lod1', '-lod2') if n + k in K.A):>18} tris  {s[0]:.1f} x {s[2]:.1f}, {s[1]:.1f} m high{'  + glow' if n + '-glow' in K.A else ''}")
    else:
        V = [(v.split(',') + ['35', '12'])[:3] if v.count(',') != 2 else v.split(',') for v in sys.argv[3:]]; co = 3; sheet = Image.new('RGB', (600 * co, 400 * -(-len(V) // co)))
        for i, (n, az, el) in enumerate(V): t = Image.fromarray(picture(*K.load(n), float(az), float(el))); ImageDraw.Draw(t).text((6, 5), n, fill=(0, 0, 0)); sheet.paste(t, (i % co * 600, i // co * 400))
        sheet.save(sys.argv[2])
