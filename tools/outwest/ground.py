"""Out West's built ground (tools/sources/outwest/outwest-ground.grid.bin.gz: the free-ride map is gone, the routes Kanab Canyon and Butte Valley stand on its country, the "BFTG" container of js/terrain-grid.js, rows
delta-coded): heights at (lat, lon), for tools/kanab_source.py."""
import gzip, json, os, struct
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


class Ground:
    def __init__(self, path='tools/sources/outwest/outwest-ground.grid.bin.gz'):
        b = gzip.decompress(open(os.path.join(ROOT, path), 'rb').read())
        n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); pad = (4 - (8 + n) % 4) % 4
        c = h['coarse']; off, ln = c['h']['$bin']; nx, ny = c['nx'], c['ny']
        d = np.frombuffer(b[8 + n + pad + off: 8 + n + pad + off + ln], '<u2').astype(np.int64).reshape(ny, nx)
        q = np.cumsum(d, axis=1) & 0xFFFF
        self.h = h['base'] + q * h['scale']
        self.n, self.s, self.w, self.e = h['north'], h['south'], h['west'], h['east']
        self.nx, self.ny = nx, ny

    def at(self, lat, lon):
        """Bilinear height (m); rows run north → south."""
        fx = (np.asarray(lon) - self.w) / (self.e - self.w) * (self.nx - 1)
        fy = (self.n - np.asarray(lat)) / (self.n - self.s) * (self.ny - 1)
        fx = np.clip(fx, 0, self.nx - 1.001); fy = np.clip(fy, 0, self.ny - 1.001)
        x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int); tx, ty = fx - x0, fy - y0
        H = self.h
        return (H[y0, x0] * (1 - tx) * (1 - ty) + H[y0, x0 + 1] * tx * (1 - ty) + H[y0 + 1, x0] * (1 - tx) * ty + H[y0 + 1, x0 + 1] * tx * ty)
