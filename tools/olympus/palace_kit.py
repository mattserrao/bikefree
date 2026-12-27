"""The gods' own building, as wide as a mountain's crown: marble podiums in steps with a stair of light up the middle, a great temple under a roof of gold, a higher temple behind it on a pillared hall, a golden sun over all, lower temples on the wings, twelve columns that carry golden figures.
Corners (metres: right, up, towards the rider), colours, triangles; written into models/olympus/rock.bin.gz by mountain.py. One marble, one gold: MARBLE, SHADE, GOLD are the look of everything the gods made (kit.py uses them too)."""
import math
import numpy as np
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
MARBLE, WARM, SHADE, DEEP, GOLD, GOLD2, LIGHT = '#f3ecdf', '#e6dac4', '#b9ad9c', '#5f5a62', '#e3ab35', '#c98a22', '#fff3cf'


class Geo:
    def __init__(s, fine=1.): s.V, s.C, s.I, s.n, s.fine = [], [], [], 0, fine
    def add(s, v, c, i): v = np.asarray(v, float); s.V.append(v); s.C.append(np.broadcast_to(rgb(c) if isinstance(c, str) else np.asarray(c, float), (len(v), 3))); s.I.append(np.asarray(i) + s.n); s.n += len(v)
    def quad(s, a, b, c, d, col): s.add([a, b, c, d], col, [0, 1, 2, 0, 2, 3])
    def tri(s, a, b, c, col): s.add([a, b, c], col, [0, 1, 2])
    def box(s, x, y, z, w, h, d, col, top=None, side=None):      # x, z the middle, y the foot; +z looks at the rider
        W, D = w / 2, d / 2; p = lambda i, j, k: (x + i * W, y + j * h, z + k * D); side = side or col
        s.quad(p(-1, 0, 1), p(1, 0, 1), p(1, 1, 1), p(-1, 1, 1), col); s.quad(p(1, 0, 1), p(1, 0, -1), p(1, 1, -1), p(1, 1, 1), side); s.quad(p(-1, 0, -1), p(-1, 0, 1), p(-1, 1, 1), p(-1, 1, -1), side); s.quad(p(1, 0, -1), p(-1, 0, -1), p(-1, 1, -1), p(1, 1, -1), side); s.quad(p(-1, 1, 1), p(1, 1, 1), p(1, 1, -1), p(-1, 1, -1), top or col)
    def round(s, x, y, z, prof, seg, col):      # prof [(radius, height[, colour])]
        seg = max(4, round(seg * s.fine))
        for (r0, h0, *c0), (r1, h1, *c1) in zip(prof, prof[1:]):
            a = np.arange(seg + 1) / seg * 2 * math.pi; lo = np.stack([x + np.sin(a) * r0, np.full(seg + 1, y + h0), z + np.cos(a) * r0], 1); hi = np.stack([x + np.sin(a) * r1, np.full(seg + 1, y + h1), z + np.cos(a) * r1], 1); n = seg + 1; i = np.arange(seg); s.add(np.r_[lo, hi], np.r_[np.tile(rgb(c0[0] if c0 else col), (n, 1)), np.tile(rgb(c1[0] if c1 else col), (n, 1))], np.stack([i, i + 1, i + n + 1, i, i + n + 1, i + n], 1).ravel())
    def column(s, x, y, z, r, h, seg=10, col=MARBLE, gold=True): c = GOLD if gold else WARM; s.round(x, y, z, [(r * 1.35, 0, WARM), (r * 1.35, h * .03, WARM), (r, h * .04, WARM), (r * 1.02, h * .4, col), (r * .84, h * .90, col), (r * .95, h * .91, c), (r * 1.45, h * .955, c), (r * 1.5, h, c)], seg, col)
    def out(s): return np.concatenate(s.V), np.concatenate(s.C), np.concatenate(s.I)


def temple(g, x, y, z, w, d, h, n, m, seg=9, roof=GOLD):
    """steps, columns all round (n in front, m along), a dark hall behind them, a pediment with a sun, a roof"""
    for k in range(3): g.box(x, y + k * h * .035, z, w * (1.12 - .04 * k), h * .035, d + w * (.12 - .04 * k), WARM, MARBLE)
    y += h * .105; H = h * .62; r = w / n * .235; g.box(x, y, z, w - 7.5 * r, H, d - 7.5 * r, DEEP, DEEP); g.box(x, y, z + (d - 7.5 * r) / 2 + .4, w * .16, H * .78, 1, LIGHT)      # (its door stands open: light)
    X = np.linspace(-w / 2 + r * 1.6, w / 2 - r * 1.6, n); Z = np.linspace(-d / 2 + r * 1.6, d / 2 - r * 1.6, m)
    for a in X: g.column(x + a, y, z + Z[-1], r, H, seg); g.column(x + a, y, z + Z[0], r, H, 5)
    for b in Z[1:-1]: g.column(x + X[0], y, z + b, r, H, 6); g.column(x + X[-1], y, z + b, r, H, 6)
    y += H; g.box(x, y, z, w, h * .055, d, MARBLE, side=SHADE); g.box(x, y + h * .055, z, w * 1.01, h * .045, d * 1.005, GOLD2, side=GOLD2); g.box(x, y + h * .10, z, w * 1.05, h * .025, d * 1.02, MARBLE); y += h * .125; W, D, T = w * .525, d * .51, h * .20
    for e in (1, -1): a, b, c = (x - e * W, y, z + e * D), (x + e * W, y, z + e * D), (x, y + T, z + e * D); g.tri(a, b, c, WARM); q = .80; g.tri((x - e * W * q, y + T * .06, z + e * (D + 1.2)), (x + e * W * q, y + T * .06, z + e * (D + 1.2)), (x, y + T * .85, z + e * (D + 1.2)), GOLD2)
    g.round(x, y + T * .36, z + D + 2, [(T * .26, -0.01, LIGHT), (0.01, 0, LIGHT)], 14, LIGHT); sun = np.arange(15) / 14 * 2 * math.pi; g.add([(x, y + T * .38, z + D + 3)] + [(x + math.sin(a) * T * .25, y + T * .38 + math.cos(a) * T * .25, z + D + 3) for a in sun], LIGHT, [v for k in range(14) for v in (0, k + 2, k + 1)])
    lip = 1.03; g.quad((x + W * lip, y, z + D * 1.02), (x + W * lip, y, z - D * 1.02), (x, y + T * 1.05, z - D * 1.02), (x, y + T * 1.05, z + D * 1.02), roof); g.quad((x - W * lip, y, z - D * 1.02), (x - W * lip, y, z + D * 1.02), (x, y + T * 1.05, z + D * 1.02), (x, y + T * 1.05, z - D * 1.02), roof)
    for a, t in ((-1, 0), (1, 0), (0, 1)): g.round(x + a * W * .98, y + T * 1.05 * t, z + D, [(h * .018, 0), (h * .03, h * .05), (0.01, h * .13)], 6, GOLD)


def podium(g, y, w, d, h, z, bays, stair):
    """a terrace: an arcade of tall niches along its front, gold along the edge, the stair cut into its middle"""
    g.box(0, y, z, w, h, d, WARM, MARBLE, SHADE); f = z + d / 2; g.box(0, y + h, z, w * 1.012, h * .07, d + w * .012, GOLD2, MARBLE, GOLD2); b = w / bays
    for k in range(bays):
        x = -w / 2 + b * (k + .5)
        if abs(x) < stair * .62: continue
        g.box(x, y + h * .06, f + .5, b * .56, h * .74, 1.2, DEEP); g.box(x - b * .5, y, f + 1.5, b * .20, h, 5, MARBLE)
    n = 9; D = h * 1.5
    for k in range(n): g.box(0, y, f + D * (1 - k / n) / 2, stair, h * (k + 1) / n, D * (1 - k / n), MARBLE if k % 2 else WARM, LIGHT)
    for e in (-1, 1): g.box(e * stair * .56, y, f + D * .5, stair * .10, h * 1.10, D * 1.02, MARBLE, GOLD)


def palace(fine=1.):
    g = Geo(fine); podium(g, 0, 1260, 620, 74, -10, 26, 190); podium(g, 74, 860, 470, 74, -60, 18, 160); podium(g, 148, 540, 380, 66, -90, 12, 130)
    temple(g, 0, 214, -80, 360, 330, 300, 8, 8, 10)
    # behind and above it the great hall: a pillared storey, on that the highest temple, its gable to the rider, a golden sun over it
    y, z = 148, -330; g.box(0, y, z, 560, 60, 330, WARM, MARBLE, SHADE); g.box(0, y + 60, z, 566, 8, 334, GOLD2); g.box(0, y + 68, z, 420, 235, 250, DEEP, DEEP, DEEP); X = np.linspace(-255, 255, 14)
    for x in X: g.column(x, y + 68, z + 140, 14, 235, 8)
    for x in (-255, 255): [g.column(x, y + 68, z + b, 14, 235, 6) for b in (-130, -65, 0, 70)]
    g.box(0, y + 303, z, 548, 22, 318, MARBLE, side=SHADE); g.box(0, y + 325, z, 554, 14, 322, GOLD2); temple(g, 0, y + 339, z, 440, 270, 345, 10, 7, 9)
    top = y + 339 + 345 * 1.045; g.round(0, top, z + 120, [(26, 0, MARBLE), (18, 30, GOLD), (30, 44, GOLD), (8, 52, GOLD)], 10, GOLD); a = np.arange(29) / 28 * 2 * math.pi; g.add([(0, top + 98, z + 126)] + [(math.sin(q) * (46 if k % 2 else 74), top + 98 + math.cos(q) * (46 if k % 2 else 74), z + 120) for k, q in enumerate(a)], LIGHT, [v for k in range(28) for v in (0, k + 2, k + 1)]); g.add([(0, top + 98, z + 114)] + [(math.sin(q) * (46 if k % 2 else 74), top + 98 + math.cos(q) * (46 if k % 2 else 74), z + 120) for k, q in enumerate(a)], GOLD, [v for k in range(28) for v in (0, k + 1, k + 2)])
    for e in (-1, 1):
        temple(g, e * 330, 148, -40, 150, 230, 165, 6, 7, 8); temple(g, e * 520, 74, 40, 170, 250, 150, 6, 7, 8)
        for k, a in enumerate((130, 226, 322, 418, 514, 600)):      # twelve columns, a golden figure on each
            x = e * a; g.column(x, 79, 268, 11, 150, 9); y0 = 229; g.box(x, y0, 268, 26, 8, 26, GOLD2); g.round(x, y0 + 8, 268, [(10, 0), (11, 8), (7, 26), (10, 38), (4, 46), (6, 52), (0.1, 60)], 7, GOLD); arm = 1 if (k + (e > 0)) % 2 else -1; g.box(x + arm * 13, y0 + 30, 268, 3, 48, 3, GOLD)
        for x, zz, h in ((e * 612, -230, 250), (e * 415, -260, 330)):      # watch towers over the drop
            g.box(x, 74, zz, 62, h, 62, MARBLE, side=SHADE); g.box(x, 74 + h, zz, 74, 12, 74, GOLD2); [g.column(x + i * 24, 86 + h, zz + j * 24, 6, 52, 6) for i in (-1, 1) for j in (-1, 1)]; g.box(x, 138 + h, zz, 70, 8, 70, MARBLE); g.round(x, 146 + h, zz, [(38, 0), (20, 22), (0.1, 60)], 4, GOLD)
    V, C, I = g.out(); return V, C, I


if __name__ == '__main__': V, C, I = palace(); print(len(V), len(I) // 3, V.min(0), V.max(0))
