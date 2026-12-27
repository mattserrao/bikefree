#!/usr/bin/env python3
"""[merzouga treatment, 26 Dec 2026] The colours of the plain, painted from above (textures/land/merzouga.webp, scene landPaint): ochre gravel, a pale pan, the black hammada, dry rivers of sand, cracked mud round the lake, and the sand of the erg (the picture's blue) with its streaks on the wind.
And what the map says grows there (routes/scenes/merzouga-places.bin.gz): nothing any more, past the last palms, but by the dry rivers.
    python3 tools/merzouga/paint.py      (after ground.py)"""
import gzip, json, math, os, struct, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from merzouga import plan as P, way as W
SM, noise = P.SM, P.noise; OUT = os.path.join(W.ROOT, 'textures/land/merzouga.webp'); PLACES = os.path.join(W.ROOT, 'routes/scenes/merzouga-places.bin.gz')
X0, X1, Z0, Z1, CELL = -13200., 17000., -12600., 15600., 16.
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
BOX = [round(W.latlon(0, Z0)[0], 6), round(W.latlon(0, Z1)[0], 6), round(W.latlon(X0, 0)[1], 6), round(W.latlon(X1, 0)[1], 6)]
WADIS = ((5010, 150, 22), (P.RIVER, 112, 32), (P.WADI, 128, 20), (P.WADI2, 138, 24))      # the dry rivers: where they cross, how they run, how wide


def wadi(x, z, at, ang, wide):
    cx, cz = W.plan(at); a = math.radians(ang); u, v = (x - cx) * math.cos(a) + (z - cz) * math.sin(a), -(x - cx) * math.sin(a) + (z - cz) * math.cos(a); v = v + 46 * np.sin(u / 170) * np.minimum(1, abs(u) / 120); return np.abs(v) / wide, np.abs(u)


def picture():
    nx, nz = int((X1 - X0) / CELL), int((Z1 - Z0) / CELL); x, z = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Z0 + (np.arange(nz) + .5) * CELL); r, m, side, _ = W.near(x, z); one = np.ones(x.shape + (3,)); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]
    a, b, c = noise(x, z, 1500, 1), noise(x, z, 420, 2), noise(x, z, 130, 3); g = np.random.default_rng(3); f = ndimage.gaussian_filter(g.standard_normal(x.shape), 2.0); f /= f.std() * 2.2; mw = m + 240 * b + 110 * c; S2 = lambda p, q, e=160: SM(p - e, p + e, mw) * SM(q + e, q - e, mw)
    w = math.radians(118); al, ac = x * math.sin(w) - z * math.cos(w), x * math.cos(w) + z * math.sin(w); streak = noise(al / 7, ac, 95, 7) * .7 + noise(al / 5, ac, 37, 8) * .4 + .25 * b      # (drawn out along the wind)
    C = mix(one * rgb('#bb8558'), rgb('#a56d47'), SM(-.1, .5, a + .5 * c)); C = mix(C, rgb('#cfa57a'), SM(.15, .6, b + .3 * f)); C = mix(C, mix(one * rgb('#e0c39a'), rgb('#cda678'), SM(-.2, .5, c)), S2(8900, 10300) * SM(-.35, .1, b + .3 * c + .25))      # (the pale pan)
    C = mix(C, mix(one * rgb('#93664a'), rgb('#7a5440'), SM(-.3, .4, b)), S2(10700, 13150) * .85); black = mix(one * rgb('#594a43'), rgb('#735a4c'), SM(0, .55, b + .5 * c)); black = mix(black, rgb('#463a35'), SM(.1, .5, f + .4 * c) * .7); far = SM(5200, 2500, r)
    kb = np.maximum(S2(14250, 20000), S2(20800, 22450, 90)); hole = SM(.38, .62, streak + .12 * f); C = mix(C, black, kb * (1 - .8 * hole * (mw > 17200)) * (.35 + .65 * far)); C = mix(C, mix(one * rgb('#c98f62'), rgb('#b0744c'), SM(-.2, .5, c)), S2(22600, 60000, 90) * (1 - far * 0))
    q = P.in_lake(x, z); mud = SM(-95, -55, q + 14 * c) ; C = mix(C, mix(one * rgb('#dcc099'), rgb('#c9a67c'), SM(-.2, .4, f + c)), mud); C = mix(C, rgb('#8c6547'), SM(-14, -5, q + 4 * c)); C = mix(C, rgb('#6a4c37'), SM(-2, 4, q))
    D = P.look(P.raster(), x, z); D = np.maximum(D, 0); near = ndimage.gaussian_filter(np.maximum(D > .25, 0).astype(float), 3.2); s = SM(.10, .55, near + .18 * f); part = P.sandy(m); s = np.maximum(s, SM(1.02 - 1.02 * part, 1.42 - 1.02 * part, .55 + .5 * streak + .12 * f) * SM(12500, 13500, m)); s = np.where(P.HASSI[0] - 100 < m, np.maximum(s * 1., 0), s)
    for i, (at, ang, wide) in enumerate(WADIS): v, u = wadi(x, z, at, ang, wide); k = SM(1.15, .8, v + .12 * c) * SM(2600, 1900, u); C = mix(C, mix(one * rgb('#e2c49c'), rgb('#cda57a'), SM(-.1, .4, f)), k); s = np.maximum(s * (1 - SM(2.2, 1.4, v) * SM(2600, 1900, u) * .7), k * .62)
    s = s * (1 - SM(-40, -8, q)); town = SM(P.HASSI[0] - 40, P.HASSI[0] + 40, m) * SM(P.HASSI[1] + 40, P.HASSI[1] - 40, m) * SM(170, 110, r); s = s * (1 - .75 * town); C = mix(C, rgb('#c2946a'), town); C = mix(C, mix(one * rgb('#dd9a6a'), rgb('#cf8757'), SM(-.3, .4, b)), s)
    C *= (1 + .07 * c + .07 * f * (1 - s))[..., None]; paint = SM(5900, 6900, m + 260 * b) * (1 - 0 * r); paint = np.maximum(paint, SM(2300, 3400, r)); edge = np.minimum(np.minimum(x - X0, X1 - x), np.minimum(z - Z0, Z1 - z)); paint *= SM(30, 160, edge)
    M = np.zeros((nz * 2, nx, 3), np.uint8); M[:nz] = np.clip(C, 0, 255); M[nz:, :, 0] = 255 * paint; M[nz:, :, 2] = 255 * np.clip(s, 0, 1) * paint; os.makedirs(os.path.dirname(OUT), exist_ok=True); Image.fromarray(M).save(OUT, quality=58, method=6); print('picture', (nx, nz * 2), os.path.getsize(OUT) // 1024, 'KB', BOX)


def cover():
    b = gzip.open(PLACES).read(); n = struct.unpack('<I', b[4:8])[0]; o = 8 + n + (4 - (8 + n) % 4) % 4; H = json.loads(b[8:8 + n]); body = b[o:]; L = H['landcover']; g = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); la = L['north'] - (np.arange(L['ny']) + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (np.arange(L['nx']) + .5) * L['cellM'] / L['mlon']; x, z = W.xz(*np.meshgrid(la, lo, indexing='ij')); r, m, side, _ = W.near(x, z)
    bare = (m > 6300 + 260 * noise(x, z, 420, 2)) | (r > 2600); g[bare] = 8
    for at, ang, wide in WADIS[1:]: v, u = wadi(x, z, at, ang, wide); on = (u < 1500) & (v > 1.1) & (v < 2.3) & (noise(x, z, 60, 11) > .12); g[on] = 6
    for a, b_, w in ((*P.HASSI, 330), (P.MERZ - 100, P.TURN - 60, 200)): g[(m > a) & (m < b_) & (r < w) & (side < 0) & (r > 40) & (noise(x, z, 90, 12) > -.1)] = 5      # (the villages' gardens under their palms)
    g[P.in_lake(x, z) > 0] = 11; H['buildings'] = [q for q in H['buildings'] if float(W.near(*W.xz(q[0], q[1]))[1].max() if hasattr(W.near(*W.xz(q[0], q[1]))[1], 'max') else 0) < 6000]; H.setdefault('provenance', {}); js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); pad = (4 - (8 + len(js)) % 4) % 4; rest = body[L['nx'] * L['ny']:]
    open(PLACES, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + b'\0' * pad + g.tobytes() + rest, 9, mtime=0)); print('cover', os.path.getsize(PLACES) // 1024, 'KB', dict(zip(*[v.tolist() for v in np.unique(g, return_counts=True)])))


if __name__ == '__main__': picture(); cover()
