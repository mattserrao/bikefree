"""The old town's surfaces: twelve tiling pictures, colour on the left, height on the right. [finish pilot, 19 Dec 2026]
(owner: the picture of an Italian street at low sun as "the end graphics finality goal")

    python3 tools/town_textures.py            → models/town/town-surfaces.webp

Each layer is 512 × 512 px and tiles; the colour is a ratio round 0.5 (the house's own colour × 2 × the picture), the height is how far the surface stands out. Read by js/world/toolbox/city/old-town.js.
Layers: 0 lime plaster · 1 thin Tuscan brick · 2 cut stone blocks · 3 stone grain (surrounds, steps, kerbs) · 4 boards · 5 pantiles · 6 street slabs · 7 iron, cloth, leaves (nearly plain) · 8 adobe · 9 fitted Inca stone ·
  10 hollow clay block, roughly laid · 11 corrugated zinc
"""
import os
import numpy as np
from PIL import Image
N = 512; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = np.random.default_rng(19); yy, xx = np.mgrid[0:N, 0:N] / N
fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)


def noise(lo, hi, p=1.0, ax=1.0, ay=1.0, seed=None):
    """tiling noise with waves between lo and hi to the tile, 0 mean, 1 spread; ax, ay: drawn out"""
    r = np.random.default_rng(seed) if seed is not None else R; f = np.hypot(fx * ax, fy * ay); w = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, .5) ** p, 0)
    n = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * w).real; return (n - n.mean()) / n.std()


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def cells(n, seed, jitter=.9, sx=1.0):
    """tiling cell pattern: distance to the nearest and second-nearest seed, and the nearest's number"""
    r = np.random.default_rng(seed); g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1) + .5 + (r.random((n, n, 2)) - .5) * jitter) / n; d1 = np.full((N, N), 9.); d2 = d1.copy(); k = np.zeros((N, N), int)
    for j in range(n):
        for i in range(n):
            dx = np.abs(xx - g[j, i, 0]); dy = np.abs(yy - g[j, i, 1]); d = np.hypot(np.minimum(dx, 1 - dx) * sx, np.minimum(dy, 1 - dy)); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); k[m] = j * n + i
    return d1 * n, d2 * n, k


def courses(rows, cols, joint, seed, wob=.0015, bond=.5, uneven=0, run=0):
    """blocks in courses: (how far inside its block, 0 at the joint … 1; the block's number)"""
    r = np.random.default_rng(seed); Y = yy + noise(2, 12, 1, seed=seed + 1) * wob; X = xx + noise(2, 12, 1, seed=seed + 2) * wob
    cut = np.linspace(0, 1, rows + 1); cut[1:-1] += (r.random(rows - 1) - .5) * uneven / rows; Y = Y % 1; row = np.clip(np.searchsorted(cut, Y, 'right') - 1, 0, rows - 1); lo, hi = cut[row], cut[row + 1]
    e = np.minimum(Y - lo, hi - Y); ident = np.zeros((N, N), int); d = np.full((N, N), 9.)
    for q in range(rows):
        c = np.linspace(0, 1, cols + 1); c[1:-1] += (r.random(cols - 1) - .5) * run / cols; off = (q * bond / cols + (r.random() * run / cols if run else 0)) % 1; m = row == q; x = (X[m] - off) % 1; i = np.clip(np.searchsorted(c, x, 'right') - 1, 0, cols - 1); d[m] = np.minimum(x - c[i], c[i + 1] - x); ident[m] = q * 97 + i
    return ss(joint * .35, joint, np.minimum(e, d)), ident


def per(ident, seed): t = np.random.default_rng(seed).random(ident.max() + 1); return t[ident]
def tone(v, warm=0, cool=0): return np.stack([v * (1 + warm), v, v * (1 - warm)], -1)


def plaster():
    big, mid, fine = noise(1, 5, 1.2), noise(5, 30, 1.2), noise(40, 200, .6); trowel = noise(6, 60, 1, ax=.35, ay=1.6); d1, d2, _ = cells(5, 31, 1.0); warp = noise(8, 40, 1) * .04; crack = 1 - ss(.0, .035, (d2 - d1) + warp); crack *= ss(.2, 1.1, noise(1, 4, 1, seed=77))
    h = .6 + .045 * mid + .05 * trowel + .03 * fine - .12 * crack; v = .5 + .030 * big + .030 * mid + .014 * trowel + .012 * fine - .05 * crack; return tone(v, .018 * big), h


def brick():
    a, k = courses(32, 7, .0075, 41, .0012, .5, .12, .12); g = noise(30, 220, .5); p = per(k, 5); q = per(k, 6); v = .44 + .2 * (p - .5) + .02 * g; c = np.stack([v * 1.16, v * (.86 + .1 * q), v * (.72 + .12 * q)], -1); dark = (q > .9)[..., None]; c = np.where(dark, c * .62, c)
    mort = tone(.60 + .03 * g, .05); chip = noise(20, 90, .8); e = np.clip(a - .28 * ss(.9, 2, chip), 0, 1); return c * e[..., None] + mort * (1 - e[..., None]), .25 + .55 * e * (1 - .12 * p) + .03 * g


def blocks():
    a, k = courses(5, 3, .006, 51, .001, .5, .25, .35); g, m, pit = noise(40, 220, .5), noise(4, 25, 1), noise(25, 90, .4); p = per(k, 8); pits = ss(1.3, 2.2, pit); v = .5 + .1 * (p - .5) + .025 * m + .018 * g - .1 * pits; c = tone(v, .03 + .05 * (p - .5)); return c * (a[..., None] * .55 + .45), .2 + .6 * a + .03 * m + .03 * g - .2 * pits


def grain(): g, m, pit = noise(60, 250, .3), noise(3, 25, 1.1), noise(25, 100, .4); pits = ss(1.4, 2.3, pit); v = .5 + .035 * m + .028 * g - .10 * pits; return tone(v, .012 * m), .6 + .06 * m + .05 * g - .25 * pits


def boards():
    n = 14; x = xx * n; k = np.floor(x).astype(int) % n; f = x % 1; e = ss(.02, .09, np.minimum(f, 1 - f)); g = noise(2, 120, .7, ax=.06, ay=1) * 0 + noise(14, 200, .7, ax=1, ay=18); m = noise(1, 8, 1, ax=1, ay=5); p = per(k, 12); v = .5 + .09 * (p - .5) + .035 * g + .03 * m; return tone(v * (.55 + .45 * e), .02), .3 + .5 * e + .05 * g


def pantiles():
    cols, rows = 10, 5; x = xx * cols; y = yy * rows; i = np.floor(x).astype(int) % cols; f = x % 1; cover = np.sqrt(np.clip(1 - ((f - .5) / .34) ** 2, 0, 1)); under = .35 * (1 - np.sqrt(np.clip(1 - ((np.minimum(f, 1 - f)) / .22) ** 2, 0, 1))); up = cover > .05
    yy2 = (y + .5 * 0 + .08 * per(i, 3)) % rows; j = np.floor(yy2).astype(int); g = yy2 % 1; k = (j * cols + i) * 2 + up; p, q = per(k, 21), per(k, 22); lip = ss(0, .06, g); taper = .75 + .25 * g; h = np.where(up, .35 + .55 * cover * taper, under) * (.82 + .18 * lip)
    n, m, li = noise(40, 220, .5), noise(3, 20, 1), noise(10, 60, .9); v = .47 + .22 * (p - .5) + .02 * n + .03 * m; c = np.stack([v * 1.12, v * (.9 + .08 * q), v * (.78 + .14 * q)], -1); lich = ss(1.0, 1.9, li)[..., None] * .6; c = c * (1 - lich) + np.array([.56, .56, .48]) * lich
    sh = np.where(up, .75 + .25 * cover, .42 + .3 * np.abs(f - .5) * 0); sh *= .55 + .45 * ss(0, .1, g); return c * sh[..., None], h


def slabs():
    a, k = courses(7, 4, .0035, 61, .0012, .5, .3, .55); g, m, w, pit = noise(60, 250, .35), noise(4, 30, 1), noise(1, 5, 1), noise(30, 110, .4); p = per(k, 14); chis = noise(10, 120, .5, ax=.5, ay=1.4); v = .5 + .13 * (p - .5) + .028 * m + .02 * w + .028 * g + .014 * chis - .05 * ss(1.5, 2.4, pit)
    return tone(v, .02 * (p - .5)) * (a[..., None] * .6 + .4), .25 + .5 * a * (1 - .1 * p) + .035 * m + .03 * g + .03 * chis


def plain(): g, m = noise(40, 220, .6), noise(3, 20, 1); return tone(.5 + .012 * g + .02 * m), .5 + .03 * g


def adobe():
    a, k = courses(13, 5, .010, 81, .0035, .5, .18, .12); g, m, straw = noise(40, 220, .5), noise(4, 25, 1), noise(20, 200, .5, ax=.25, ay=1.6); p = per(k, 31); v = .47 + .09 * (p - .5) + .03 * m + .02 * g + .02 * straw; c = np.stack([v * 1.06, v * .97, v * .84], -1); mort = np.stack([np.full((N, N), .40) + .02 * g] * 3, -1) * np.array([1.05, .96, .84]); e = np.clip(a - .2 * ss(.8, 2, noise(10, 50, .9)), 0, 1)
    return c * e[..., None] + mort * (1 - e[..., None]), .25 + .5 * e + .05 * m + .04 * g


def inca():
    d1, d2, k = cells(5, 91, .95, 1.25); w = noise(4, 20, 1) * .02; e = ss(.0, .085, d2 - d1 + w); dome = ss(0, .6, d2 - d1); g, m, pit = noise(40, 220, .5), noise(4, 25, 1), noise(25, 100, .4); p = per(k, 33); v = .5 + .10 * (p - .5) + .03 * m + .022 * g - .06 * ss(1.4, 2.3, pit); c = tone(v, .03 * (p - .5)); return c * (.42 + .58 * e)[..., None], .15 + .35 * e + .4 * dome + .03 * g


def hollow():
    a, k = courses(11, 6, .012, 101, .002, .5, .05, .05); g = noise(40, 220, .5); p, q = per(k, 35), per(k, 36); grooves = .5 + .5 * np.cos(yy * 11 * 5 * 2 * np.pi); v = .47 + .10 * (p - .5) + .02 * g + .018 * grooves; c = np.stack([v * 1.2, v * (.84 + .08 * q), v * (.66 + .1 * q)], -1); blob = np.clip(a - .5 * ss(.6, 1.8, noise(8, 60, .9)), 0, 1); mort = tone(.50 + .04 * g, .01)
    return c * blob[..., None] + mort * (1 - blob[..., None]), .3 + .4 * a + .03 * grooves * a + .05 * (1 - blob) + .03 * g


def zinc():
    w = np.cos(xx * 14 * 2 * np.pi); m, g, r = noise(2, 14, 1), noise(40, 200, .5), noise(4, 40, 1, ax=1.6, ay=.5); lap = ss(0, .02, yy % .5); v = .5 + .07 * w + .025 * m + .012 * g; c = tone(v); rust = ss(.9, 2.0, r)[..., None] * .7; c = c * (1 - rust) + np.array([.50, .36, .26]) * rust; return c * (.7 + .3 * lap)[..., None], .5 + .3 * w


if __name__ == '__main__':
    out = np.zeros((N * 12, N * 2, 3), np.uint8)
    for i, f in enumerate((plaster, brick, blocks, grain, boards, pantiles, slabs, plain, adobe, inca, hollow, zinc)):
        c, h = f(); out[i * N:(i + 1) * N, :N] = np.clip(c, 0, 1) * 255; out[i * N:(i + 1) * N, N:] = (np.clip(h, 0, 1) * 255)[..., None]
    p = os.path.join(ROOT, 'models/town/town-surfaces.webp'); Image.fromarray(out).save(p, quality=86, method=6); print(os.path.getsize(p) // 1024, 'KB')
