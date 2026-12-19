"""[region toolbox, 18 Dec 2026] A great mountain as one model on its real ground, for the peaks that people ride to see. The far land (300 m cells, smoothed tiles) lowers
and rounds them, and towers stood on it alone look like pencils. Here the survey's own ground at 90-130 m is raised a little, drawn up into shoulders under each
named peak, and the towers grow out of those; the rim dips under the far land, so nothing joins.

  import massif
  def macizo(lod): M = new('macizo', lod); g = massif.ground(M, -50.975, -73.02, 8500, 120, peaks=[(-50.9765, -73.0242, 2600, 900)], raised=1.15, snow=1500); needle(M, *g.at(-50.9765, -73.0242), …); return M
Place it: pinned('xx_macizo', lat, lon, 0, yAbs=0, scale=20, clearM=0): drawn at a twentieth of its size (a kit holds 655 m), its heights above the sea, +Y north."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

S = 20


class Ground:
    def __init__(self, lat, lon, f): self.lat, self.lon, self.f, self.k = lat, lon, f, math.cos(math.radians(lat)) * 111320
    def xy(self, lat, lon): return (lon - self.lon) * self.k / S, (lat - self.lat) * 111000 / S
    def at(self, lat, lon, sink=0): """(x, y, z) in the model of a place, `sink` m under the raised ground."""; x, y = self.xy(lat, lon); return x, y, (self.f(x * S, y * S) - sink) / S


def ground(M, lat, lon, half, cell, peaks=(), raised=1.15, snow=1600, base=None, rock=('#8d8680', '#7f7974', '#99918a', '#86807c'), low=('#7d7a52', '#8a8258'), screes=('#a39a8e', '#958d82'), ice=('#f3f7fa', '#dbe7f0', '#e8f0f6'), dark=None, seed=1, z=12, floor=None, lower=()):
    """Draws the ground into M and returns a Ground. peaks: (lat, lon, the height its shoulder reaches, m, how far that carries, m). dark(x, y, z) → colours, for a range of another rock; floor: nothing is drawn below it, m; lower: (lat, lon, how far, m, to what share of its height): a near summit that hides the famous ones."""
    from citylib import dem
    D = dem.Sampler(z, nodata_fallback=True); k = math.cos(math.radians(lat)) * 111320; n = int(half / cell); R = random.Random(seed); memo = {}
    h0 = lambda x, y: memo.setdefault((round(x), round(y)), D(lat + y / 111000, lon + x / k))
    if base is None: base = sorted(h0(i * half / 6, j * half / 6) for i in range(-6, 7) for j in range(-6, 7))[40]
    P = [((b - lon) * k, (a - lat) * 111000, top, r) for a, b, top, r in peaks]
    def f(x, y):
        h = h0(x, y); h = base + (h - base) * raised if h > base else h
        for a, b, r, share in lower: d = math.hypot(x - (b - lon) * k, y - (a - lat) * 111000) / r; h = base + (h - base) * (1 - (1 - share) * math.exp(-d ** 2)) if h > base else h
        for px, py, top, r in P:
            d = math.hypot(x - px, y - py) / r
            if d < 3: rib = 1 + .16 * math.sin(math.atan2(y - py, x - px) * 5 + px) * min(1, d); h = max(h, h + (top - h) * math.exp(-(d * rib) ** 1.35 * 1.1))
        e = max(abs(x), abs(y)) / half; return h - max(0, e - .8) / .2 * 260 + 18
    Q = [[(i * cell + (R.uniform(-.3, .3) * cell if abs(i) < n else 0), j * cell + (R.uniform(-.3, .3) * cell if abs(j) < n else 0)) for j in range(-n, n + 1)] for i in range(-n, n + 1)]
    Z = [[f(*q) for q in row] for row in Q]
    for i in range(2 * n):
        for j in range(2 * n):
            c = [(*Q[a][b], Z[a][b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; alt = abs(c[0][2] - c[2][2]) > abs(c[1][2] - c[3][2])
            for t in (((c[0], c[1], c[3]), (c[1], c[2], c[3])) if alt else ((c[0], c[1], c[2]), (c[0], c[2], c[3]))):
                u, v = [t[1][m] - t[0][m] for m in range(3)], [t[2][m] - t[0][m] for m in range(3)]; nx, ny, nz = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]; s = math.hypot(nx, ny) / (abs(nz) or 1); m = sum(p[2] for p in t) / 3; x, y = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
                if floor is not None and m < floor: continue      # (the far land shows there)
                line = snow + 170 * math.sin(x / 640) * math.sin(y / 530) - (220 if ny < 0 else 0)      # (the shaded side keeps it lower)
                C = ice if m > line and s < 1.15 else (dark(x, y, m) if dark and dark(x, y, m) else rock) if s > .62 else screes if m > line - 620 else low
                _tri(M, t, C[R.randrange(len(C))])
    return Ground(lat, lon, f)


def _tri(M, t, c):
    from kaap import poly
    poly(M, [(p[0] / S, p[1] / S, p[2] / S) for p in t], c)
