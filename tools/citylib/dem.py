"""The elevation tiles every map tool reads (code review P8): AWS Terrain Tiles, terrarium PNGs, one shared cache.

    tile_url(z, x, y)                 the tile's URL
    decode(r, g, b)                   metres: r·256 + g + b/256 − 32768 (scalars or numpy arrays)
    fetch_tile(z, x, y, …)            the cached file's path (tools/.cache/dem-<z>-<x>-<y>.png; also takes one from the
                                      old ~/.cache/bikefree-dem/<z>-<x>-<y>.png that build_terrain_grid.py used);
                                      downloads it once (citylib/net.py: offline mode refuses), notes it for provenance
    tile_heights(z, x, y, dtype)      the decoded 256 × 256 numpy array
    Sampler(z, …)(lat, lon)           bilinear height at a point (pixel centres at +0.5), as build_pgh.py,
                                      build_city.py and build_park_routes.py sampled it; nodata_fallback: a hole (a
                                      corner under NODATA_M) reads the next coarser zoom
"""
import math, os
from . import net, provenance, sources
from .geo import global_px

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(ROOT, 'tools', '.cache')
LEGACY = os.path.join(os.path.expanduser('~'), '.cache', 'bikefree-dem')
Z = 14
URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
NODATA_M = -1000   # Terrain Tiles has holes: whole z14 tiles of -32768 m (near Valbonnais, France)
SOURCE = provenance.DEM_SOURCE


def tile_url(z, x, y):
    return URL.format(z=z, x=x, y=y)


def decode(r, g, b):
    return r * 256 + g + b / 256 - 32768


def tile_path(z, x, y, cache=None):
    return os.path.join(cache or CACHE, f'dem-{z}-{x}-{y}.png')


def fetch_tile(z, x, y, pause=0.0, timeout=60, headers=None, cache=None):
    path = tile_path(z, x, y, cache)
    if not os.path.exists(path):
        legacy = os.path.join(LEGACY, f'{z}-{x}-{y}.png')
        if cache is None and os.path.exists(legacy): path = legacy
        else: net.download(tile_url(z, x, y), path, pause=pause, timeout=timeout, headers=headers)
    provenance.used(path)
    return path


# [new regions, 22 Dec 2026] Iceland's land in these tiles stands on the ellipsoid, not on the sea: 64 m too high (Skógafoss's plain 89 m for 25, the shore at
# Dynjandi 65–80 for 1–15), while the sea floor round it is right. One place, so the road, the ground and the far land agree. (box: south, west, north, east; metres)
DATUM = [((63.2, -24.8, 66.7, -13.2), 64.0)]


def datum(z, x, y, h):
    """A tile's heights with its country's known offset taken off the land; the low band between sea floor and shore becomes sea level."""
    lon = (x + .5) / 2 ** z * 360 - 180; lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + .5) / 2 ** z))))
    for (s, w, n, e), off in DATUM:
        if s < lat < n and w < lon < e:
            import numpy as np
            if z <= 10: return h      # (another source: no offset)
            if np.ndim(h) == 2:      # the fine tiles have false peaks in them, needles and whole blocks up to kilometres high, also out at sea; the coarse ones (z 10) are clean
                import cv2
                from PIL import Image
                k = 2 ** (z - 10); q = 256 / k; a = np.asarray(Image.open(fetch_tile(10, x // k, y // k)).convert('RGB'), dtype=np.float64)
                P = np.pad(decode(a[..., 0], a[..., 1], a[..., 2]), 2, mode='edge').astype('float32'); t = (np.arange(h.shape[0]) + .5) / k - .5 + 2
                mx, my = np.meshgrid((t + (x % k) * q).astype('float32'), (t + (y % k) * q).astype('float32')); lo = cv2.remap(P, mx, my, cv2.INTER_LINEAR)
                bad = cv2.dilate((h - off - lo > np.where(lo < 60, 22, 70)).astype('uint8'), np.ones((5, 5), 'uint8')) > 0; h = np.where(bad, np.minimum(h, np.where(lo > .5, lo + off, lo)), h)
            return np.where(h > off, h - off, np.minimum(h, 0))
    return h


def tile_heights(z, x, y, dtype='float64', **kw):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(fetch_tile(z, x, y, **kw)).convert('RGB'), dtype=np.float64)
    return datum(z, x, y, decode(a[..., 0], a[..., 1], a[..., 2])).astype(dtype, copy=False)


def bare_earth(H, cell_m, open_m, gauss_m=45):
    """[france] The ground under a city: the elevation model reads Paris's roofs (the Louvre +10 m, the Arc +7 m). An opening
    (min, then max) over `open_m` shaves everything narrower than that, then a Gaussian joins the steps. Terrain grids
    (terrainBuild.bareEarthM) and the route builder (profile_opts' sibling routing.bareEarthM) both use it, so road and land agree."""
    from scipy import ndimage
    w = max(3, int(round(open_m / cell_m)) | 1)
    return ndimage.gaussian_filter(ndimage.grey_opening(H, (w, w)), gauss_m / cell_m)


def to_spots(H, LA, LO, spots, reach_m=420):
    """Known spot heights [[lat, lon, m], …]: what the shaved model still has too high (or a hilltop the opening cut) is taken
    out around each spot, fading over `reach_m`."""
    import numpy as np
    from scipy import ndimage
    ky = 111320.0; kx = ky * math.cos(math.radians(spots[0][0])); num = np.zeros_like(H, dtype='float64'); den = np.zeros_like(num)
    for la, lo, e in spots:
        d2 = ((LA - la) * ky) ** 2 + ((LO - lo) * kx) ** 2
        w = np.exp(-d2 / reach_m ** 2); num += w * (e - H.flat[int(d2.argmin())]); den += w
    return H + num / np.maximum(den, .6)


def walled_river(H, LA, LO, r):
    """A city's river between its quays: {"line": [[lat, lon], …], "halfM", "levelM", "quayM"}: flat water within halfM of the
    line, the quays beyond held at quayM for 45 m, then easing into the land as it was."""
    import numpy as np
    ky = 111320.0; kx = ky * math.cos(math.radians(r['line'][0][0])); d = np.full(H.shape, 1e9)
    for (a0, o0), (a1, o1) in zip(r['line'], r['line'][1:]):
        ux, uy = (o1 - o0) * kx, (a1 - a0) * ky; L2 = ux * ux + uy * uy; px, py = (LO - o0) * kx, (LA - a0) * ky
        t = np.clip((px * ux + py * uy) / L2, 0, 1); d = np.minimum(d, np.hypot(px - t * ux, py - t * uy))
    f = np.clip((d - r['halfM'] - 45) / 70, 0, 1)
    return np.where(d < r['halfM'], r['levelM'], r['quayM'] * (1 - f) + H * f)


def bare_sampler(points, open_m, pad_m=400, cell_m=10, spots=None, river=None):
    """(lat, lon) -> bare_earth height, rastered over the points' own box."""
    import numpy as np
    D = Sampler(Z, nodata_fallback=True)
    la0, la1, lo0, lo1 = min(p[0] for p in points), max(p[0] for p in points), min(p[1] for p in points), max(p[1] for p in points)
    ky = 111320.0; kx = ky * math.cos(math.radians((la0 + la1) / 2))
    s, w = la0 - pad_m / ky, lo0 - pad_m / kx
    ny, nx = int((la1 - s + pad_m / ky) * ky / cell_m) + 2, int((lo1 - w + pad_m / kx) * kx / cell_m) + 2
    H = bare_earth(np.array([[D(s + j * cell_m / ky, w + i * cell_m / kx) for i in range(nx)] for j in range(ny)]), cell_m, open_m)
    if spots: H = to_spots(H, *np.meshgrid(s + np.arange(ny) * cell_m / ky, w + np.arange(nx) * cell_m / kx, indexing='ij'), spots)
    if river: H = walled_river(H, *np.meshgrid(s + np.arange(ny) * cell_m / ky, w + np.arange(nx) * cell_m / kx, indexing='ij'), river)
    def at(lat, lon):
        y, x = (lat - s) * ky / cell_m, (lon - w) * kx / cell_m
        j, i = min(ny - 2, int(y)), min(nx - 2, int(x)); fy, fx = y - j, x - i
        return float((H[j, i] * (1 - fx) + H[j, i + 1] * fx) * (1 - fy) + (H[j + 1, i] * (1 - fx) + H[j + 1, i + 1] * fx) * fy)
    return at


class Sampler:
    def __init__(self, z=Z, pause=0.0, timeout=60, headers=None, nodata_fallback=False, min_z=10, kept=False):
        self.kept = kept   # (the heights kept in tools/sources first: the scene scripts', citylib/sources.py)
        self.z, self.kw = z, {'pause': pause, 'timeout': timeout, 'headers': headers}
        self.nodata_fallback, self.min_z = nodata_fallback, min_z
        self.tiles = {}

    def rgb(self, z, tx, ty):
        key = (z, tx, ty)
        if key not in self.tiles:
            from PIL import Image
            self.tiles[key] = Image.open(fetch_tile(z, tx, ty, **self.kw)).convert('RGB').load()
        return self.tiles[key]

    def px(self, gx, gy, z=None):
        z = self.z if z is None else z
        if self.kept and (h := sources.height(z, gx, gy)) is not None: return h
        r, g, b = self.rgb(z, int(gx // 256), int(gy // 256))[int(gx % 256), int(gy % 256)]; h = float(datum(z, gx // 256, gy // 256, decode(r, g, b)))
        if self.kept: sources.note(z, gx, gy, h)
        return h

    def __call__(self, lat, lon, z=None):
        z = self.z if z is None else z
        fx, fy = global_px(lat, lon, z)
        x0, y0 = math.floor(fx - .5), math.floor(fy - .5)
        ax, ay = fx - .5 - x0, fy - .5 - y0
        h = [self.px(x0, y0, z), self.px(x0 + 1, y0, z), self.px(x0, y0 + 1, z), self.px(x0 + 1, y0 + 1, z)]
        if self.nodata_fallback and min(h) < NODATA_M and z > self.min_z:
            return self(lat, lon, z - 1)   # a hole in this zoom: the coarser tile has the ground
        return (h[0] * (1 - ax) * (1 - ay) + h[1] * ax * (1 - ay)
                + h[2] * (1 - ax) * ay + h[3] * ax * ay)
