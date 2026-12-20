#!/usr/bin/env python3
"""The shared rock: one picture a kind, drawn by the ground on steep faces and by the crags standing on them. [shared rocks, 19 Dec 2026]
(owner: "develop the shared rocks"; natural, slightly stylised; on every mountain route)

    python3 tools/rock_textures.py [kind …]      → models/rocks/rock-<kind>.webp (1024 × 1024: red and green the slope of its relief, blue light and dark)

kinds: karst (pale limestone: beds, fluted by rain, round hollows) · bedded (limestone and sandstone in thick beds) · granite (big sheets, joints, boulders) · schist (thin slanting leaves) ·
volcanic (rough blocks, rubble) · gneiss (banded, smooth ice-worn swells). Everything wraps at the edges. Drawn by js/world/toolbox/materials/rock.js.
"""
import os, sys
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); N = 1024; Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N      # Y grows downward: row 0 is the top


def noise(fx, fy, seed):
    """smooth noise of fx × fy cells that wraps"""
    g = np.random.default_rng(seed).random((fy, fx), np.float32); x, y = X * fx, Y * fy; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); i1, j1 = (i + 1) % fx, (j + 1) % fy; i, j = i % fx, j % fy
    return (g[j, i] * (1 - u) + g[j, i1] * u) * (1 - v) + (g[j1, i] * (1 - u) + g[j1, i1] * u) * v
def fbm(fx, fy, seed, n=5, k=.5): a, t, w = 0, 0, 1; return sum((w := k ** o) * noise(fx << o, fy << o, seed + o * 17) for o in range(n)) / sum(k ** o for o in range(n))
def at(im, x, y): return cv2.remap(im.astype(np.float32), ((x % 1) * N).astype(np.float32), ((y % 1) * N).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def cells(nx, ny, seed, jx=.8, warp=.05):
    """as blocks(), the cracks wandering, opening and closing along their way"""
    e, w = blocks(nx, ny, seed, jx); x, y = X + (fbm(5, 5, seed + 50, 5, .6) - .5) * warp * 2, Y + (fbm(5, 5, seed + 90, 5, .6) - .5) * warp * 2; return at(e, x, y) + .16 * st(.5, .66, fbm(6, 6, seed + 70, 3)), cv2.remap(w, ((x % 1) * N).astype(np.float32), ((y % 1) * N).astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)


def blocks(nx, ny, seed, jx=.8):
    """cracked blocks: distance to the nearest edge between two blocks, and each block's own number"""
    r = np.random.default_rng(seed); P = [(i, j, (i + .5 + (r.random() - .5) * jx) / nx, (j + .5 + (r.random() - .5) * jx) / ny, r.random()) for j in range(ny) for i in range(nx)]; d1 = np.full((N, N), 9., np.float32); d2 = d1.copy(); who = np.zeros((N, N), np.float32)
    for _, _, px, py, k in P:
        dx = np.abs(X - px); dx = np.minimum(dx, 1 - dx) * nx; dy = np.abs(Y - py); dy = np.minimum(dy, 1 - dy) * ny; d = np.sqrt(dx * dx + dy * dy); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, k, who); d1 = np.where(near, d, d1)
    return d2 - d1, who


def beds(seed, n, wander=.03, thin=.35):
    """layers of uneven thickness that wander: the place within the layer (0 its foot, 1 its top) and the layer's own number"""
    r = np.random.default_rng(seed); t = np.cumsum(thin + r.random(n) ** 1.5); t = np.concatenate([[0], t / t[-1]]); k = r.random(n).astype(np.float32); y = (1 - Y + (fbm(2, 2, seed + 3, 4) - .5) * wander * 4) % 1; i = np.clip(np.searchsorted(t, y, 'right') - 1, 0, n - 1)
    return ((y - t[i]) / (t[i + 1] - t[i])).astype(np.float32), k[i], i


def karst():
    f, k, i = beds(5, 7, .05); lip = st(0, .12, f) * (1 - st(.86, 1, f)); sh = (i * .137) % 1; flute = np.abs(2 * at(noise(34, 3, 8), X + (fbm(6, 3, 2, 3) - .5) * .05 + sh, Y) - 1); flute = 1 - np.sqrt(flute); pit = st(.62, .8, fbm(16, 18, 31, 3)); e, w = cells(7, 6, 12)
    h = .42 * lip + .16 * k + .5 * fbm(4, 4, 21, 8, .6) - .2 * flute * st(.1, .5, f) - .16 * pit - .3 * (1 - st(0, .06, e)) * (w > .35)
    return h, .5 + .2 * (fbm(5, 5, 44) - .5) - .16 * st(.55, .8, at(fbm(26, 2, 61, 3), X, Y)) + .1 * (k - .5)
def bedded():
    f, k, i = beds(9, 11, .03); lip = st(0, .1, f) * (1 - st(.8, 1, f) * .6); sh = (i * .31) % 1; v = np.abs(at(noise(11, 1, 3), X + sh + (fbm(6, 9, 77, 4) - .5) * .05, Y) - .5); joint = (1 - st(.0, .05, v)) * st(.42, .55, fbm(5, 11, 78, 2))
    h = .5 * lip + .34 * k + .42 * fbm(6, 8, 21, 7, .58) - .3 * joint; return h, .5 + .22 * (k - .5) + .16 * (fbm(6, 6, 9) - .5) - .14 * st(.55, .8, fbm(30, 2, 8, 3))
def granite():
    e, w = cells(4, 3, 4, 1.0); e2, w2 = cells(9, 7, 14, 1.0); sheet = fbm(2, 3, 7, 8, .6); crack = 1 - st(0, .05, np.abs(fbm(3, 2, 19, 5) - .5) * 2)
    h = .75 * sheet + .2 * w + .1 * w2 - .34 * (1 - st(0, .07, e)) - .16 * (1 - st(0, .08, e2)) * (w > .4) - .22 * crack + .08 * fbm(40, 40, 2, 3); return h, .5 + .16 * (w - .5) + .12 * (fbm(60, 60, 3, 2) - .5) - .2 * st(.52, .8, fbm(22, 2, 8, 3))
def schist():
    q = X * 2 + Y * 5 + (fbm(3, 3, 5, 5) - .5) * .9; g = np.random.default_rng(3).random(64); a = q * 4; i = np.floor(a).astype(int); f = a - i; k = g[i % 20].astype(np.float32); f2 = (q * 13) % 1; e, w = cells(6, 4, 8)
    h = .36 * (1 - f) * (.4 + k) + .06 * (1 - f2) + .5 * fbm(4, 4, 22, 8, .6) + .14 * k - .26 * (1 - st(0, .06, e)); return h, .5 + .3 * (k - .5) + .1 * (fbm(7, 7, 3) - .5) - .12 * st(.55, .8, fbm(24, 2, 8, 3))
def volcanic():
    e, w = cells(9, 8, 6, 1.0, .02); e2, w2 = cells(22, 20, 16, 1.0, .006); h = .22 * w * st(0, .18, e) + .1 * w2 * st(0, .2, e2) + .7 * fbm(4, 4, 8, 8, .62) - .18 * st(.6, .75, fbm(44, 44, 5, 2)); return h, .5 + .12 * (w - .5) + .06 * (w2 - .5) + .2 * (fbm(3, 3, 2) - .5)
def gneiss():
    q = Y * 7 + (fbm(2, 2, 6, 5) - .5) * 2.4; band = .5 + .5 * np.sin(q * 2 * np.pi); band = band * .6 + .4 * noise(2, 40, 8); e, w = cells(5, 3, 24, 1.0); h = .85 * fbm(2, 3, 12, 8, .58) + .16 * w - .3 * (1 - st(0, .05, e)) + .07 * band + .06 * fbm(30, 30, 4, 3); return h, .5 + .2 * (band - .5) + .1 * (w - .5) - .2 * st(.52, .8, fbm(20, 2, 8, 3))


KINDS = {f.__name__: f for f in (karst, bedded, granite, schist, volcanic, gneiss)}
def main():
    for name in sys.argv[1:] or KINDS:
        h, c = KINDS[name](); h = (h - h.min()) / (h.max() - h.min()); b = cv2.GaussianBlur(np.tile(h, (3, 3)), (0, 0), 1.0)[N:2 * N, N:2 * N]; wide = cv2.GaussianBlur(cv2.resize(np.tile(h, (3, 3)), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 9); wide = cv2.resize(wide, (3 * N, 3 * N))[N:2 * N, N:2 * N]
        k = 9.; gx = (np.roll(b, -1, 1) - np.roll(b, 1, 1)) * k; gy = (np.roll(b, 1, 0) - np.roll(b, -1, 0)) * k      # (up the face)
        light = np.clip(c + (h - wide) * .75 + (h - .5) * .14, .06, .98); light += .5 - light.mean(); enc = lambda v: np.clip(v * 127.5 + 127.5, 0, 255).astype(np.uint8); left = np.dstack([(np.clip(light, 0, 1) * 255).astype(np.uint8), enc(-gy), enc(-gx)])
        p = os.path.join(ROOT, f'models/rocks/rock-{name}.webp'); cv2.imwrite(p, left, [cv2.IMWRITE_WEBP_QUALITY, 82]); print(name, os.path.getsize(p) >> 10, 'KB', round(float(light.std()), 3))
if __name__ == '__main__': main()
