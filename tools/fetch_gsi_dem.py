#!/usr/bin/env python3
"""[japan, 16 Dec 2026] Surveyed ground for a route in Japan, in the cache every map tool reads.

AWS Terrain Tiles read Tokyo's roofs (Ginza 24 m; the street is at 4). Japan's survey (GSI, 国土地理院) publishes the bare ground:
5 m laser tiles near the road (dem5a, z15), its 10 m model beyond (dem_png, z14). This writes them over the AWS tile of the same
place as tools/.cache/dem-14-<x>-<y>.png (terrarium), so build_park_routes.py, build_terrain_grid.py and the rest use them as they
are; the sea and any hole keep the AWS height. Run it before those, on a fresh cache too.

    python3 tools/fetch_gsi_dem.py shimanami kyoto fuji tokyo [--pad 9000] [--laser 2500]

Data: GSI Tiles (地理院タイル, 標高タイル), https://maps.gsi.go.jp/development/ichiran.html, used under the GSI terms with attribution.
"""
import io, json, math, os, re, sys, time, urllib.error, urllib.request
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citylib import dem, net

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GSI = os.path.join(ROOT, 'tools', '.cache', 'gsi'); UA = {'User-Agent': 'bikefree-route-builder/0.6 (personal project)'}


def gsi(layer, z, x, y):
    """Heights of one GSI tile (NaN: none), or None where the layer has no tile."""
    p = os.path.join(GSI, f'{layer}-{z}-{x}-{y}.png'); no = p + '.none'
    if os.path.exists(no): return None
    if not os.path.exists(p):
        try:
            time.sleep(.06)
            raw = urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png', headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            open(no, 'w').close(); return None
        net.write_atomic(p, raw)
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float64); v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24) * .01
    return np.where(v == 2 ** 23, np.nan, h)


def px(la, lo, z=14): n = 2 ** z; r = math.radians(la); return (lo + 180) / 360 * n, (1 - math.asinh(math.tan(r)) / math.pi) / 2 * n


def main(ids, pad, laser):
    os.makedirs(GSI, exist_ok=True)
    for rid in ids:
        P = [(float(a), float(b)) for a, b in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', open(os.path.join(ROOT, 'routes', 'parks', f'{rid}.gpx')).read())]
        ky, kx = 111320, 111320 * math.cos(math.radians(P[0][0]))
        s, n, w, e = min(p[0] for p in P) - pad / ky, max(p[0] for p in P) + pad / ky, min(p[1] for p in P) - pad / kx, max(p[1] for p in P) + pad / kx
        (x0, y0), (x1, y1) = px(n, w), px(s, e); tile_m = 40075017 * math.cos(math.radians(P[0][0])) / 2 ** 14; Q = [px(*p) for p in P[::10]]; done = fine = 0
        for tx in range(int(x0), int(x1) + 1):
            for ty in range(int(y0), int(y1) + 1):
                near = min(math.hypot(max(tx - a, 0, a - tx - 1), max(ty - b, 0, b - ty - 1)) for a, b in Q) * tile_m
                path = dem.fetch_tile(14, tx, ty, headers=UA); side = path + '.gsi'
                want = 'laser' if near <= laser else 'model'
                if os.path.exists(side) and open(side).read() in (want, 'laser'): done += 1; continue
                a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64); H = dem.decode(a[..., 0], a[..., 1], a[..., 2])
                g = gsi('dem_png', 14, tx, ty)
                if g is not None: H = np.where(np.isnan(g), H, g)
                if want == 'laser':
                    for i in (0, 1):
                        for j in (0, 1):
                            f = gsi('dem5a_png', 15, tx * 2 + i, ty * 2 + j)
                            if f is None: continue
                            q = f.reshape(128, 2, 128, 2).transpose(0, 2, 1, 3).reshape(128, 128, 4); ok = ~np.isnan(q).all(-1)
                            m = np.where(ok, np.nansum(np.where(np.isnan(q), 0, q), -1) / np.maximum((~np.isnan(q)).sum(-1), 1), 0)
                            H[j * 128:j * 128 + 128, i * 128:i * 128 + 128][ok] = m[ok]; fine += 1
                v = np.round((H + 32768) * 256).astype(np.int64); out = np.stack([v >> 16, (v >> 8) & 255, v & 255], -1).astype(np.uint8)
                b = io.BytesIO(); Image.fromarray(out).save(b, 'PNG'); net.write_atomic(dem.tile_path(14, tx, ty), b.getvalue())
                open(dem.tile_path(14, tx, ty) + '.gsi', 'w').write(want); done += 1
        print(f'{rid}: {done} tiles, {fine} laser quarters')


if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda k, d: int(A[A.index(k) + 1]) if k in A else d
    main([a for i, a in enumerate(A) if not a.startswith('--') and (i == 0 or not A[i - 1].startswith('--'))], opt('--pad', 9000), opt('--laser', 2500))
